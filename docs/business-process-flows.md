# Business Process Flows

This document describes the current FitTrack Final Sim business flows using arrow notation for presentation and developer handoff.

Status labels:
- **Working**: route, model/form/view/template flow exists in the current Django codebase.
- **Partial**: works for the academic demo but intentionally simplifies the original FitTrack behavior.

## Working Flows

### Authentication and Role Access (`core`, `accounts`)
- [Working] User opens app -> clicks login -> Django authenticates `User` -> primary role is read from `Group` -> navbar shows allowed modules.
- [Working] User logs in -> `/start/` resolves the first allowed sidebar module -> user lands on Accounts, Memberships, or Coaching depending on role.
- [Working] Authenticated user opens restricted route -> `role_required` checks allowed roles -> allowed user continues -> blocked user redirects home with a message.
- [Working] Admin opens Accounts -> creates/updates/deactivates/reactivates user -> audit entry is stored -> Gym Actions can show the action.
- [Working] Admin creates/updates/deletes role group -> audit entry is stored.

### Shared UI and Safety (`templates`, `static/css/app.css`)
- [Working] User opens the app -> thicker portal header loads -> role-aware collapsible sidebar lists allowed modules -> active module is highlighted.
- [Working] User opens home -> horizontal module launcher shows available workflow cards -> module card opens the selected Django app.
- [Working] User opens any module -> shared dark dashboard shell loads -> orange-accent Bootstrap controls render consistently across cards, tables, forms, alerts, and badges.
- [Working] User opens destructive/important confirmation page -> project confirmation modal appears -> user cancels or submits POST form -> server-side view performs the action.
- [Working] User submits invalid numeric/date/time form data -> Django form validation blocks save -> error message is shown in the same form flow.

### Memberships (`memberships`)
- [Working] Admin/Staff creates plan -> form validates price/duration -> `MembershipPlan` is saved -> active plan appears to members -> audit entry is stored.
- [Working] Member opens Memberships -> views available plans -> clicks Apply -> pending `Membership` is created -> audit entry is stored.
- [Working] Admin/Staff opens membership record -> form validates date range -> updates status -> member history reflects state -> audit entry records update/status change.
- [Working] Admin/Staff records payment -> form validates amount -> `PaymentRecord` links to membership -> member can view payment history -> Analytics includes payment total -> audit entry is stored.
- [Partial] Payment record is stored manually -> no gateway checkout -> no PayMongo settlement or automatic receipt.

### Facilities and Venue Booking (`facilities`)
- [Working] Admin/Staff creates facility -> form validates capacity/open-close time -> `Facility` appears in table -> active facility appears to members -> audit entry is stored.
- [Working] Member opens Facilities -> creates booking request -> form validates start/end time -> pending `VenueBooking` is saved -> audit entry is stored.
- [Working] Admin/Staff opens booking -> updates status -> booking moves through pending/approved/cancelled/completed -> audit entry records update/status change.
- [Partial] Booking stores start/end time -> no overlapping venue conflict check yet.

### Coach Management (`coaching`)
- [Working] Admin/Staff creates coach profile -> `CoachProfile` links to a Coach user -> coach appears in list -> audit entry is stored.
- [Working] Member opens Coaching -> creates appointment request -> form validates start/end time -> pending `Appointment` is saved -> audit entry is stored.
- [Working] Coach/Admin/Staff completes appointment -> status becomes completed -> audit entry is stored -> session report form is available.
- [Working] Coach/Admin/Staff saves report -> `SessionReport` links one-to-one with appointment -> audit entry is stored.
- [Partial] Appointment stores start/end time -> no coach schedule conflict check yet.

### Attendance (`attendance`)
- [Working] Admin/Staff creates/updates/deletes attendance log -> form validates check-in/check-out order -> `AttendanceLog` changes -> audit entry is stored.
- [Working] Member opens Attendance -> sees own logs only.
- [Working] Coach opens Attendance -> sees attendance context.
- [Partial] Attendance is manual database entry -> no scanner, QR code, biometric, or device sync.

### Inventory (`inventory`)
- [Working] Admin/Staff creates/updates/deletes inventory item -> form prevents negative quantity/reorder level -> audit entry is stored.
- [Working] Quantity/reorder level changes -> low-stock property recalculates -> low-stock badges/panel appear.
- [Partial] Inventory tracks current quantity only -> no stock movement ledger, purchase orders, supplier automation, gym layout, or equipment status map.

### Feedback and Notifications (`feedbacks`, `notifications_app`)
- [Working] Member submits feedback -> `Feedback` is saved -> admin `Notification` row is created -> audit entry is stored.
- [Working] Admin reviews feedback -> status/response update -> audit entry is stored.
- [Working] User opens Notifications -> sees visible notification list -> can mark read/unread through POST forms.
- [Working] Admin/Staff creates/deletes notification -> audit entry is stored.
- [Partial] Notifications are database records only -> delivery is shown inside the web app.

### Analytics (`analytics_app`)
- [Working] Admin/Staff opens Analytics -> dashboard queries module models -> totals render from MySQL records.
- [Working] Admin/Staff clicks Export PDF -> ReportLab generates `application/pdf` response -> audit entry is stored.
- [Working] Low-stock inventory and recent feedback appear in Analytics and the PDF report.
- [Partial] Analytics is count-based and presentation-friendly -> no forecasting or AI insight engine.

### Gym Actions and Audit Log (`gym_actions`)
- [Working] Admin opens Gym Actions -> audit log table appears -> Admin can filter by module/action/actor/date.
- [Working] Staff/Coach/Member opens Gym Actions URL directly -> `role_required("Admin")` blocks access using the existing redirect pattern.
- [Working] Important module actions -> `log_audit_event` creates `AuditLog` row -> Admin reviews it in Gym Actions.

## Seeded Demo Flow

- [Working] Run `python manage.py seed_demo --reset-passwords` -> roles/users and module demo records are created or updated.
- [Working] Login as `admin` -> review all modules -> perform one CRUD action -> open Gym Actions to see audit history.
- [Working] Login as `member` -> view plans -> apply for membership -> create booking/appointment -> submit feedback.
- [Working] Login as `coach` -> view assigned coaching work -> complete session/report flow.
- [Working] Login as `staff` -> manage operational modules and Analytics -> confirm Gym Actions is not visible in Staff navigation.
