from django.contrib import messages
from django.db.models import Count
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from apps.core.permissions import primary_role, role_required, user_has_role
from apps.gym_actions.services import log_audit_event

from .forms import FacilityForm, MemberVenueBookingForm, VenueBookingForm
from .models import Facility, VenueBooking


def _is_manager(user):
    return user_has_role(user, ["Admin", "Staff"])


def _booking_queryset_for(user):
    queryset = VenueBooking.objects.select_related("member", "facility")
    if _is_manager(user):
        return queryset
    return queryset.filter(member=user)


@role_required("Admin", "Staff", "Member")
def index(request):
    is_manager = _is_manager(request.user)
    facilities = Facility.objects.annotate(booking_count=Count("bookings")).order_by("name")
    if not is_manager:
        facilities = facilities.filter(is_active=True)
    bookings = _booking_queryset_for(request.user)

    context = {
        "title": "Facilities and Venue Booking",
        "current_role": primary_role(request.user),
        "is_manager": is_manager,
        "facilities": facilities,
        "bookings": bookings,
        "facility_count": facilities.count(),
        "pending_booking_count": bookings.filter(status=VenueBooking.Status.PENDING).count(),
        "approved_booking_count": bookings.filter(status=VenueBooking.Status.APPROVED).count(),
    }
    return render(request, "facilities/index.html", context)


@role_required("Admin", "Staff")
def facility_create(request):
    form = FacilityForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        facility = form.save()
        log_audit_event(
            actor=request.user,
            action="create",
            module="Facilities",
            target=facility,
            target_label=facility.name,
            message=f"Created facility {facility.name}.",
        )
        messages.success(request, f"{facility.name} was created.")
        return redirect("facilities:index")
    return render(request, "facilities/facility_form.html", {"form": form, "title": "Create Facility"})


@role_required("Admin", "Staff")
def facility_update(request, pk):
    facility = get_object_or_404(Facility, pk=pk)
    form = FacilityForm(request.POST or None, instance=facility)
    if request.method == "POST" and form.is_valid():
        facility = form.save()
        log_audit_event(
            actor=request.user,
            action="update",
            module="Facilities",
            target=facility,
            target_label=facility.name,
            message=f"Updated facility {facility.name}.",
        )
        messages.success(request, f"{facility.name} was updated.")
        return redirect("facilities:index")
    return render(request, "facilities/facility_form.html", {"form": form, "title": "Edit Facility", "facility": facility})


@role_required("Admin", "Staff")
def facility_delete(request, pk):
    facility = get_object_or_404(Facility, pk=pk)
    if request.method == "POST":
        try:
            name = facility.name
            facility_pk = facility.pk
            facility.delete()
            log_audit_event(
                actor=request.user,
                action="delete",
                module="Facilities",
                target_label=name,
                target_reference=facility_pk,
                message=f"Deleted facility {name}.",
            )
            messages.success(request, f"{name} was deleted.")
        except ProtectedError:
            messages.error(request, f"{facility.name} has bookings and cannot be deleted.")
        return redirect("facilities:index")
    return render(request, "facilities/facility_delete_confirm.html", {"facility": facility})


@role_required("Admin", "Staff", "Member")
def booking_create(request):
    is_manager = _is_manager(request.user)
    form_class = VenueBookingForm if is_manager else MemberVenueBookingForm
    form = form_class(request.POST or None)
    if request.method == "POST" and form.is_valid():
        booking = form.save(commit=False)
        if not is_manager:
            booking.member = request.user
            booking.status = VenueBooking.Status.PENDING
        booking.save()
        log_audit_event(
            actor=request.user,
            action="create",
            module="Bookings",
            target=booking,
            target_label=f"{booking.facility.name} for {booking.member.username}",
            message=f"Created venue booking for {booking.facility.name}.",
            metadata={"status": booking.status},
        )
        messages.success(request, f"Booking for {booking.facility.name} was created.")
        return redirect("facilities:index")
    return render(request, "facilities/booking_form.html", {"form": form, "title": "Create Booking", "is_manager": is_manager})


@role_required("Admin", "Staff")
def booking_update(request, pk):
    booking = get_object_or_404(VenueBooking.objects.select_related("member", "facility"), pk=pk)
    old_status = booking.status
    form = VenueBookingForm(request.POST or None, instance=booking)
    if request.method == "POST" and form.is_valid():
        booking = form.save()
        action = "status_change" if old_status != booking.status else "update"
        log_audit_event(
            actor=request.user,
            action=action,
            module="Bookings",
            target=booking,
            target_label=f"{booking.facility.name} for {booking.member.username}",
            message=f"Updated booking for {booking.member.username}.",
            metadata={"old_status": old_status, "new_status": booking.status},
        )
        messages.success(request, f"Booking for {booking.member.username} was updated.")
        return redirect("facilities:index")
    return render(request, "facilities/booking_form.html", {"form": form, "title": "Edit Booking", "booking": booking, "is_manager": True})


@role_required("Admin", "Staff")
def booking_delete(request, pk):
    booking = get_object_or_404(VenueBooking.objects.select_related("member", "facility"), pk=pk)
    if request.method == "POST":
        booking_label = f"{booking.facility.name} for {booking.member.username}"
        booking_pk = booking.pk
        booking.delete()
        log_audit_event(
            actor=request.user,
            action="delete",
            module="Bookings",
            target_label=booking_label,
            target_reference=booking_pk,
            message="Deleted venue booking.",
        )
        messages.success(request, "Booking was deleted.")
        return redirect("facilities:index")
    return render(request, "facilities/booking_delete_confirm.html", {"booking": booking})
