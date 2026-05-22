from django.contrib import messages
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.permissions import primary_role, role_required
from apps.gym_actions.services import log_audit_event

from .forms import InventoryItemForm
from .models import InventoryItem


@role_required("Admin", "Staff")
def index(request):
    items = InventoryItem.objects.order_by("name")
    low_stock_items = [item for item in items if item.is_low_stock]
    context = {
        "title": "Inventory",
        "current_role": primary_role(request.user),
        "items": items,
        "item_count": items.count(),
        "total_quantity": items.aggregate(total=Sum("quantity"))["total"] or 0,
        "low_stock_items": low_stock_items,
        "low_stock_count": len(low_stock_items),
    }
    return render(request, "inventory/index.html", context)


@role_required("Admin", "Staff")
def item_create(request):
    form = InventoryItemForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_audit_event(
            actor=request.user,
            action="create",
            module="Inventory",
            target=item,
            target_label=item.name,
            message=f"Added inventory item {item.name}.",
            metadata={"quantity": item.quantity, "reorder_level": item.reorder_level},
        )
        messages.success(request, f"{item.name} was added to inventory.")
        return redirect("inventory:index")
    return render(request, "inventory/item_form.html", {"form": form, "title": "Add Inventory Item"})


@role_required("Admin", "Staff")
def item_update(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk)
    form = InventoryItemForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        log_audit_event(
            actor=request.user,
            action="update",
            module="Inventory",
            target=item,
            target_label=item.name,
            message=f"Updated inventory item {item.name}.",
            metadata={"quantity": item.quantity, "reorder_level": item.reorder_level},
        )
        messages.success(request, f"{item.name} was updated.")
        return redirect("inventory:index")
    return render(request, "inventory/item_form.html", {"form": form, "title": "Edit Inventory Item", "item": item})


@role_required("Admin", "Staff")
def item_delete(request, pk):
    item = get_object_or_404(InventoryItem, pk=pk)
    if request.method == "POST":
        item_name = item.name
        item_pk = item.pk
        item.delete()
        log_audit_event(
            actor=request.user,
            action="delete",
            module="Inventory",
            target_label=item_name,
            target_reference=item_pk,
            message=f"Deleted inventory item {item_name}.",
        )
        messages.success(request, "Inventory item was deleted.")
        return redirect("inventory:index")
    return render(request, "inventory/item_delete_confirm.html", {"item": item})
