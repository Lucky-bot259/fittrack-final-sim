# Module List

This list reflects the current Django apps and model responsibilities in `fittrack-final-sim`.

## `core`
Purpose:
- Home page, role-aware navigation context, and shared access helpers.

Models:
- No custom model.

## `accounts`
Purpose:
- Manage users and roles for the demo.
- Seed realistic demo users and records.

Models:
- Uses Django `User`.
- Uses Django `Group` as the role model.
- No custom account model.

Working responsibilities:
- Admin user CRUD-like management with deactivate/reactivate instead of hard delete.
- Admin user filtering by Django Group/role.
- Seeded Django Group roles remain visible with assigned user counts.
- User/role changes create audit entries.

## `memberships`
Purpose:
- Define available plans, assign memberships, allow member applications, and record manual payments.

Models:
- `MembershipPlan`
- `Membership`
- `PaymentRecord`

Working responsibilities:
- Plan CRUD.
- Membership CRUD/status updates.
- Member plan application.
- Duplicate open membership validation: one pending/active membership per member.
- Manual payment record CRUD.
- Membership/payment actions create audit entries.

## `facilities`
Purpose:
- Manage gym facilities and member venue booking requests.

Models:
- `Facility`
- `VenueBooking`

Working responsibilities:
- Facility CRUD.
- Booking CRUD/status updates.
- Member booking requests.
- Facility/booking actions create audit entries.

## `coaching`
Purpose:
- Manage coach profiles, appointments, and session reports.

Models:
- `CoachProfile`
- `Appointment`
- `SessionReport`

Working responsibilities:
- Coach profile CRUD.
- Appointment CRUD/status updates.
- Member appointment requests.
- Coach/Admin/Staff session completion and report upsert.
- Coaching actions create audit entries.

## `attendance`
Purpose:
- Record attendance history for members.

Models:
- `AttendanceLog`

Working responsibilities:
- Admin/Staff attendance log CRUD.
- Member own-history view.
- Coach attendance context view.
- Attendance actions create audit entries.

## `inventory`
Purpose:
- Track inventory items and low-stock state.

Models:
- `InventoryItem`

Working responsibilities:
- Inventory item CRUD.
- Low-stock visibility based on quantity and reorder level.
- Inventory totals feed Analytics.
- Inventory actions create audit entries.

## `feedbacks`
Purpose:
- Collect member feedback, support coach-targeted feedback, and support review workflow.

Models:
- `Feedback`

Working responsibilities:
- Member feedback submission with optional coach target for coaching feedback.
- Admin/Staff type filter and review/response workflow.
- Admin delete workflow.
- Coach view is scoped to coaching feedback targeted to that coach profile.
- Feedback submission creates Admin/Staff notification records.
- Feedback actions create audit entries.

## `notifications_app`
Purpose:
- Store and display in-app notification records.

Models:
- `Notification`

Working responsibilities:
- User notification list.
- Read/unread toggles.
- Admin/Staff notification create/delete.
- Notification create/delete actions create audit entries.

## `analytics_app`
Purpose:
- Present a summary dashboard using records from the other modules.
- Export the same summary data as a PDF report.

Models:
- No custom model.

Working responsibilities:
- Aggregates memberships, payments, bookings, appointments, attendance, inventory, feedback, and notifications.
- Shows counts, status summaries, low-stock items, recent feedback, and payment total.
- Exports ReportLab PDF response from dashboard data.
- PDF export creates an audit entry.

## `gym_actions`
Purpose:
- Provide Admin-only visibility into important system actions.

Models:
- `AuditLog`

Working responsibilities:
- Store actor, action, module, target, message, metadata, and timestamp.
- Register audit logs in Django admin.
- Show recent audit entries in a Bootstrap table.
- Filter audit entries by module, action, actor, and date.
- Block Staff, Coach, and Member access through `role_required("Admin")`.
