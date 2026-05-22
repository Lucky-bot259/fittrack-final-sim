from io import BytesIO

from django.db.models import Count, Sum
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from apps.attendance.models import AttendanceLog
from apps.coaching.models import Appointment, CoachProfile
from apps.core.permissions import role_required
from apps.facilities.models import Facility, VenueBooking
from apps.feedbacks.models import Feedback
from apps.gym_actions.services import log_audit_event
from apps.inventory.models import InventoryItem
from apps.memberships.models import Membership, MembershipPlan, PaymentRecord
from apps.notifications_app.models import Notification


def _analytics_context():
    inventory_items = list(InventoryItem.objects.all())
    low_stock_items = [item for item in inventory_items if item.is_low_stock]
    appointment_statuses = Appointment.objects.values("status").annotate(total=Count("id")).order_by("status")
    booking_statuses = VenueBooking.objects.values("status").annotate(total=Count("id")).order_by("status")

    return {
        "title": "Analytics Dashboard",
        "totals": {
            "plans": MembershipPlan.objects.count(),
            "memberships": Membership.objects.count(),
            "active_memberships": Membership.objects.filter(status=Membership.Status.ACTIVE).count(),
            "payments": PaymentRecord.objects.aggregate(total=Sum("amount"))["total"] or 0,
            "facilities": Facility.objects.count(),
            "bookings": VenueBooking.objects.count(),
            "coaches": CoachProfile.objects.count(),
            "appointments": Appointment.objects.count(),
            "completed_sessions": Appointment.objects.filter(status=Appointment.Status.COMPLETED).count(),
            "attendance": AttendanceLog.objects.count(),
            "inventory": len(inventory_items),
            "low_stock": len(low_stock_items),
            "feedback": Feedback.objects.count(),
            "notifications": Notification.objects.count(),
            "unread_notifications": Notification.objects.filter(is_read=False).count(),
        },
        "appointment_statuses": appointment_statuses,
        "booking_statuses": booking_statuses,
        "low_stock_items": low_stock_items,
        "recent_feedback": Feedback.objects.select_related("submitted_by")[:5],
    }


@role_required("Admin", "Staff")
def index(request):
    context = _analytics_context()
    return render(request, "analytics_app/index.html", context)


@role_required("Admin", "Staff")
def export_pdf(request):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    context = _analytics_context()
    totals = context["totals"]
    generated_at = timezone.localtime(timezone.now())
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
        title="FitTrack Final Sim Analytics Report",
    )
    styles = getSampleStyleSheet()

    def section_title(text):
        return Paragraph(text, styles["Heading2"])

    def build_table(rows, widths=None):
        table = Table(rows, colWidths=widths, hAlign="LEFT")
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4f46")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#d0d7de")),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f6f8fa")]),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        return table

    summary_rows = [
        ["Metric", "Value"],
        ["Membership plans", totals["plans"]],
        ["Membership records", totals["memberships"]],
        ["Active memberships", totals["active_memberships"]],
        ["Payment total", f"PHP {totals['payments']}"],
        ["Facilities", totals["facilities"]],
        ["Venue bookings", totals["bookings"]],
        ["Coach profiles", totals["coaches"]],
        ["Appointments", totals["appointments"]],
        ["Completed sessions", totals["completed_sessions"]],
        ["Attendance logs", totals["attendance"]],
        ["Inventory items", totals["inventory"]],
        ["Low-stock items", totals["low_stock"]],
        ["Feedback entries", totals["feedback"]],
        ["Notifications", totals["notifications"]],
        ["Unread notifications", totals["unread_notifications"]],
    ]
    appointment_rows = [["Status", "Total"]] + [[item["status"].title(), item["total"]] for item in context["appointment_statuses"]]
    booking_rows = [["Status", "Total"]] + [[item["status"].title(), item["total"]] for item in context["booking_statuses"]]
    low_stock_rows = [["Item", "Quantity", "Reorder Level"]]
    low_stock_rows.extend(
        [[item.name, f"{item.quantity} {item.unit}", item.reorder_level] for item in context["low_stock_items"][:10]]
    )
    if len(low_stock_rows) == 1:
        low_stock_rows.append(["No low-stock items", "-", "-"])

    feedback_rows = [["Subject", "Submitted By", "Status", "Rating"]]
    feedback_rows.extend(
        [
            [feedback.subject, feedback.submitted_by.username, feedback.get_status_display(), f"{feedback.rating}/5"]
            for feedback in context["recent_feedback"]
        ]
    )
    if len(feedback_rows) == 1:
        feedback_rows.append(["No recent feedback", "-", "-", "-"])

    elements = [
        Paragraph("FitTrack Final Sim Analytics Report", styles["Title"]),
        Paragraph(f"Generated: {generated_at:%B %d, %Y %I:%M %p}", styles["Normal"]),
        Spacer(1, 16),
        section_title("Membership, Payment, and Operations Summary"),
        build_table(summary_rows, [260, 180]),
        Spacer(1, 14),
        section_title("Facility Booking Status Summary"),
        build_table(booking_rows, [260, 180]),
        Spacer(1, 14),
        section_title("Coaching Appointment Status Summary"),
        build_table(appointment_rows, [260, 180]),
        Spacer(1, 14),
        section_title("Recent Low-Stock Items"),
        build_table(low_stock_rows, [220, 120, 120]),
        Spacer(1, 14),
        section_title("Recent Feedback"),
        build_table(feedback_rows, [210, 110, 90, 60]),
    ]
    document.build(elements)

    log_audit_event(
        actor=request.user,
        action="export_pdf",
        module="Analytics",
        target_label="Analytics Report",
        message="Generated Analytics PDF report.",
        metadata={"generated_at": generated_at.isoformat()},
    )

    response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="fittrack-analytics-report.pdf"'
    return response

# Create your views here.
