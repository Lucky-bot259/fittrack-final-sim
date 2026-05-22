from datetime import datetime, time, timedelta
from decimal import Decimal

from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand
from django.utils import timezone


DEMO_PASSWORD = "FitTrack@123"

DEMO_ROLES = ["Admin", "Staff", "Coach", "Member"]

DEMO_USERS = [
    {
        "username": "admin",
        "first_name": "Ari",
        "last_name": "Admin",
        "email": "admin@fittrack.test",
        "role": "Admin",
        "is_staff": True,
        "is_superuser": True,
    },
    {
        "username": "staff",
        "first_name": "Sam",
        "last_name": "Staff",
        "email": "staff@fittrack.test",
        "role": "Staff",
        "is_staff": True,
        "is_superuser": False,
    },
    {
        "username": "coach",
        "first_name": "Cora",
        "last_name": "Coach",
        "email": "coach@fittrack.test",
        "role": "Coach",
        "is_staff": False,
        "is_superuser": False,
    },
    {
        "username": "member",
        "first_name": "Mia",
        "last_name": "Member",
        "email": "member@fittrack.test",
        "role": "Member",
        "is_staff": False,
        "is_superuser": False,
    },
]

DEMO_PLANS = [
    {
        "name": "Basic Monthly",
        "description": "Gym floor access for regular members.",
        "price": Decimal("999.00"),
        "duration_days": 30,
        "is_active": True,
    },
    {
        "name": "Premium Quarterly",
        "description": "Gym access with booking priority and coach consultation.",
        "price": Decimal("2499.00"),
        "duration_days": 90,
        "is_active": True,
    },
    {
        "name": "Student Monthly",
        "description": "Discounted monthly membership for student members.",
        "price": Decimal("699.00"),
        "duration_days": 30,
        "is_active": True,
    },
]

DEMO_FACILITIES = [
    {
        "name": "Main Strength Floor",
        "location": "Ground Floor",
        "capacity": 30,
        "description": "Free weights, racks, and resistance machines.",
        "opens_at": time(6, 0),
        "closes_at": time(22, 0),
        "is_active": True,
    },
    {
        "name": "Cardio Studio",
        "location": "Second Floor",
        "capacity": 20,
        "description": "Treadmills, bikes, ellipticals, and warm-up space.",
        "opens_at": time(6, 0),
        "closes_at": time(21, 0),
        "is_active": True,
    },
    {
        "name": "Functional Training Room",
        "location": "Annex Wing",
        "capacity": 12,
        "description": "Open training area for circuits, mobility, and small group sessions.",
        "opens_at": time(8, 0),
        "closes_at": time(20, 0),
        "is_active": True,
    },
]


class Command(BaseCommand):
    help = "Seed demo roles and login accounts for the FitTrack final simulation."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset-passwords",
            action="store_true",
            help="Reset demo user passwords to the documented demo password.",
        )

    def handle(self, *args, **options):
        roles = {}
        for role_name in DEMO_ROLES:
            role, created = Group.objects.get_or_create(name=role_name)
            roles[role_name] = role
            status = "created" if created else "exists"
            self.stdout.write(f"Role {role_name}: {status}")

        users = {}
        for user_data in DEMO_USERS:
            role = roles[user_data["role"]]
            user, created = User.objects.get_or_create(username=user_data["username"])
            user.first_name = user_data["first_name"]
            user.last_name = user_data["last_name"]
            user.email = user_data["email"]
            user.is_active = True
            user.is_staff = user_data["is_staff"]
            user.is_superuser = user_data["is_superuser"]
            if created or options["reset_passwords"]:
                user.set_password(DEMO_PASSWORD)
            user.save()
            user.groups.set([role])
            users[user.username] = user
            status = "created" if created else "updated"
            self.stdout.write(f"User {user.username}: {status} as {role.name}")

        self._seed_memberships(users)
        self._seed_facilities(users)
        self._seed_coaching(users)
        self._seed_attendance(users)
        self._seed_inventory()
        self._seed_feedback_notifications(users)
        self.stdout.write(self.style.SUCCESS(f"Demo seed complete. Password: {DEMO_PASSWORD}"))

    def _seed_memberships(self, users):
        from apps.memberships.models import Membership, MembershipPlan, PaymentRecord

        plans = {}
        for plan_data in DEMO_PLANS:
            plan, created = MembershipPlan.objects.update_or_create(
                name=plan_data["name"],
                defaults={
                    "description": plan_data["description"],
                    "price": plan_data["price"],
                    "duration_days": plan_data["duration_days"],
                    "is_active": plan_data["is_active"],
                },
            )
            plans[plan.name] = plan
            status = "created" if created else "updated"
            self.stdout.write(f"Plan {plan.name}: {status}")

        member = users["member"]
        today = timezone.localdate()

        active_membership, created = Membership.objects.update_or_create(
            member=member,
            plan=plans["Premium Quarterly"],
            start_date=today - timedelta(days=15),
            defaults={
                "status": Membership.Status.ACTIVE,
                "end_date": today + timedelta(days=75),
                "notes": "Seeded active membership for the member demo account.",
            },
        )
        status = "created" if created else "updated"
        self.stdout.write(f"Membership {active_membership}: {status}")

        expired_membership, created = Membership.objects.update_or_create(
            member=member,
            plan=plans["Basic Monthly"],
            start_date=today - timedelta(days=70),
            defaults={
                "status": Membership.Status.EXPIRED,
                "end_date": today - timedelta(days=40),
                "notes": "Past membership kept to demonstrate membership history.",
            },
        )
        status = "created" if created else "updated"
        self.stdout.write(f"Membership {expired_membership}: {status}")

        payments = [
            {
                "membership": active_membership,
                "amount": active_membership.plan.price,
                "paid_on": today - timedelta(days=15),
                "method": PaymentRecord.Method.GCASH,
                "reference_number": "GCASH-DEMO-001",
                "notes": "Initial payment for active premium membership.",
            },
            {
                "membership": expired_membership,
                "amount": expired_membership.plan.price,
                "paid_on": today - timedelta(days=70),
                "method": PaymentRecord.Method.CASH,
                "reference_number": "CASH-DEMO-001",
                "notes": "Historical cash payment for expired basic membership.",
            },
        ]
        for payment_data in payments:
            payment, created = PaymentRecord.objects.update_or_create(
                reference_number=payment_data["reference_number"],
                defaults=payment_data,
            )
            status = "created" if created else "updated"
            self.stdout.write(f"Payment {payment.reference_number}: {status}")

    def _seed_facilities(self, users):
        from apps.facilities.models import Facility, VenueBooking

        facilities = {}
        for facility_data in DEMO_FACILITIES:
            facility, created = Facility.objects.update_or_create(
                name=facility_data["name"],
                defaults={
                    "location": facility_data["location"],
                    "capacity": facility_data["capacity"],
                    "description": facility_data["description"],
                    "opens_at": facility_data["opens_at"],
                    "closes_at": facility_data["closes_at"],
                    "is_active": facility_data["is_active"],
                },
            )
            facilities[facility.name] = facility
            status = "created" if created else "updated"
            self.stdout.write(f"Facility {facility.name}: {status}")

        member = users["member"]
        today = timezone.localdate()
        bookings = [
            {
                "member": member,
                "facility": facilities["Main Strength Floor"],
                "booking_date": today + timedelta(days=1),
                "start_time": time(9, 0),
                "end_time": time(10, 30),
                "status": VenueBooking.Status.APPROVED,
                "purpose": "Strength training",
                "notes": "Seeded approved booking for demo walkthrough.",
            },
            {
                "member": member,
                "facility": facilities["Functional Training Room"],
                "booking_date": today + timedelta(days=3),
                "start_time": time(15, 0),
                "end_time": time(16, 0),
                "status": VenueBooking.Status.PENDING,
                "purpose": "Mobility workout",
                "notes": "Seeded pending booking for status update demo.",
            },
        ]
        for booking_data in bookings:
            booking, created = VenueBooking.objects.update_or_create(
                member=booking_data["member"],
                facility=booking_data["facility"],
                booking_date=booking_data["booking_date"],
                start_time=booking_data["start_time"],
                defaults={
                    "end_time": booking_data["end_time"],
                    "status": booking_data["status"],
                    "purpose": booking_data["purpose"],
                    "notes": booking_data["notes"],
                },
            )
            status = "created" if created else "updated"
            self.stdout.write(f"Booking {booking.facility.name} for {booking.member.username}: {status}")

    def _seed_coaching(self, users):
        from apps.coaching.models import Appointment, CoachProfile, SessionReport

        today = timezone.localdate()
        coach_profile, created = CoachProfile.objects.update_or_create(
            user=users["coach"],
            defaults={
                "specialization": "Strength and Conditioning",
                "phone": "0917-555-0123",
                "years_experience": 5,
                "bio": "Helps members build safe strength routines and measurable training habits.",
                "is_active": True,
            },
        )
        status = "created" if created else "updated"
        self.stdout.write(f"Coach profile {coach_profile}: {status}")

        appointments = [
            {
                "member": users["member"],
                "coach": coach_profile,
                "appointment_date": today + timedelta(days=2),
                "start_time": time(10, 0),
                "end_time": time(11, 0),
                "status": Appointment.Status.CONFIRMED,
                "focus_area": "Strength program review",
                "notes": "Seeded upcoming appointment for demo scheduling.",
            },
            {
                "member": users["member"],
                "coach": coach_profile,
                "appointment_date": today - timedelta(days=2),
                "start_time": time(14, 0),
                "end_time": time(15, 0),
                "status": Appointment.Status.COMPLETED,
                "focus_area": "Movement assessment",
                "notes": "Seeded completed session for report walkthrough.",
            },
        ]
        completed_appointment = None
        for appointment_data in appointments:
            appointment, created = Appointment.objects.update_or_create(
                member=appointment_data["member"],
                coach=appointment_data["coach"],
                appointment_date=appointment_data["appointment_date"],
                start_time=appointment_data["start_time"],
                defaults={
                    "end_time": appointment_data["end_time"],
                    "status": appointment_data["status"],
                    "focus_area": appointment_data["focus_area"],
                    "notes": appointment_data["notes"],
                },
            )
            if appointment.status == Appointment.Status.COMPLETED:
                completed_appointment = appointment
            status = "created" if created else "updated"
            self.stdout.write(f"Appointment {appointment.focus_area}: {status}")

        if completed_appointment:
            report, created = SessionReport.objects.update_or_create(
                appointment=completed_appointment,
                defaults={
                    "authored_by": users["coach"],
                    "summary": "Member completed baseline movement assessment and showed good control.",
                    "progress_notes": "Squat pattern is stable; shoulder mobility needs warm-up focus.",
                    "recommendations": "Continue two strength sessions weekly and add mobility work before upper-body days.",
                },
            )
            status = "created" if created else "updated"
            self.stdout.write(f"Session report {report.pk}: {status}")

    def _seed_attendance(self, users):
        from apps.attendance.models import AttendanceLog

        today = timezone.localdate()
        tz = timezone.get_current_timezone()

        def at(day_offset, hour, minute):
            value = datetime.combine(today + timedelta(days=day_offset), time(hour, minute))
            return timezone.make_aware(value, tz)

        logs = [
            {
                "member": users["member"],
                "check_in_at": at(0, 8, 30),
                "check_out_at": at(0, 10, 5),
                "source": AttendanceLog.Source.FRONT_DESK,
                "notes": "Morning training visit.",
            },
            {
                "member": users["member"],
                "check_in_at": at(-1, 17, 10),
                "check_out_at": at(-1, 18, 25),
                "source": AttendanceLog.Source.KIOSK,
                "notes": "Evening cardio session.",
            },
            {
                "member": users["member"],
                "check_in_at": at(-3, 9, 0),
                "check_out_at": at(-3, 10, 15),
                "source": AttendanceLog.Source.MANUAL,
                "notes": "Manual entry for demo history.",
            },
        ]

        for log_data in logs:
            log, created = AttendanceLog.objects.update_or_create(
                member=log_data["member"],
                check_in_at=log_data["check_in_at"],
                defaults={
                    "check_out_at": log_data["check_out_at"],
                    "source": log_data["source"],
                    "notes": log_data["notes"],
                },
            )
            status = "created" if created else "updated"
            self.stdout.write(f"Attendance {log.member.username} at {log.check_in_at:%Y-%m-%d %H:%M}: {status}")

    def _seed_inventory(self):
        from apps.inventory.models import InventoryItem

        today = timezone.localdate()
        items = [
            {
                "name": "Yoga Mats",
                "category": InventoryItem.Category.EQUIPMENT,
                "quantity": 18,
                "reorder_level": 5,
                "unit": "pcs",
                "supplier": "FitSupply PH",
                "last_restocked": today - timedelta(days=10),
                "notes": "Used for mobility and group sessions.",
                "is_active": True,
            },
            {
                "name": "Disinfectant Spray",
                "category": InventoryItem.Category.CLEANING,
                "quantity": 3,
                "reorder_level": 8,
                "unit": "bottles",
                "supplier": "CleanGym Trading",
                "last_restocked": today - timedelta(days=18),
                "notes": "Low-stock example for demo.",
                "is_active": True,
            },
            {
                "name": "Protein Bars",
                "category": InventoryItem.Category.MERCHANDISE,
                "quantity": 42,
                "reorder_level": 12,
                "unit": "bars",
                "supplier": "Nutrition Hub",
                "last_restocked": today - timedelta(days=5),
                "notes": "Front desk retail item.",
                "is_active": True,
            },
            {
                "name": "Kinesiology Tape",
                "category": InventoryItem.Category.SUPPLIES,
                "quantity": 2,
                "reorder_level": 6,
                "unit": "rolls",
                "supplier": "Sports Care Supply",
                "last_restocked": today - timedelta(days=30),
                "notes": "Low-stock coaching support item.",
                "is_active": True,
            },
        ]

        for item_data in items:
            item, created = InventoryItem.objects.update_or_create(
                name=item_data["name"],
                defaults=item_data,
            )
            status = "created" if created else "updated"
            self.stdout.write(f"Inventory {item.name}: {status}")

    def _seed_feedback_notifications(self, users):
        from apps.coaching.models import CoachProfile
        from apps.feedbacks.models import Feedback
        from apps.notifications_app.models import Notification

        coach_profile = CoachProfile.objects.filter(user=users["coach"]).first()
        feedback_entries = [
            {
                "submitted_by": users["member"],
                "category": Feedback.Category.FACILITY,
                "rating": 4,
                "subject": "Cardio studio is clean",
                "message": "The cardio studio was organized and machines were available.",
                "status": Feedback.Status.REVIEWED,
                "response": "Thanks for the feedback. Staff will keep monitoring the area.",
            },
            {
                "submitted_by": users["member"],
                "category": Feedback.Category.COACHING,
                "rating": 5,
                "coach": coach_profile,
                "subject": "Coach session helped",
                "message": "The movement assessment made my routine easier to understand.",
                "status": Feedback.Status.RESOLVED,
                "response": "Glad the session helped. Your coach added recommendations to your report.",
            },
        ]
        for feedback_data in feedback_entries:
            feedback, created = Feedback.objects.update_or_create(
                submitted_by=feedback_data["submitted_by"],
                subject=feedback_data["subject"],
                defaults=feedback_data,
            )
            status = "created" if created else "updated"
            self.stdout.write(f"Feedback {feedback.subject}: {status}")

        notifications = [
            {
                "recipient": users["member"],
                "title": "Membership active",
                "message": "Your Premium Quarterly membership is active in the demo database.",
                "level": Notification.Level.SUCCESS,
                "is_read": False,
            },
            {
                "recipient": users["coach"],
                "title": "Upcoming appointment",
                "message": "You have a confirmed strength program review appointment.",
                "level": Notification.Level.INFO,
                "is_read": False,
            },
            {
                "recipient": users["admin"],
                "title": "Low stock review",
                "message": "Inventory contains low-stock items that need attention.",
                "level": Notification.Level.WARNING,
                "is_read": False,
            },
        ]
        for notification_data in notifications:
            notification, created = Notification.objects.update_or_create(
                recipient=notification_data["recipient"],
                title=notification_data["title"],
                defaults=notification_data,
            )
            status = "created" if created else "updated"
            self.stdout.write(f"Notification {notification.title}: {status}")
