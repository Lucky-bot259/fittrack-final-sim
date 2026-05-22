# QA Checklist

Use this checklist before screenshots, demo recording, or submission. This checklist only covers the current implemented Django system.

## Runtime and Setup
- [x] App loads through root `manage.py`.
- [x] MySQL is configured as the primary Django database backend.
- [x] PyMySQL driver fallback is configured.
- [x] ReportLab is installed for Analytics PDF export.
- [x] `python manage.py check` passes.
- [x] Data-owning app migrations exist, including `gym_actions`.
- [x] Local MySQL database `fittrack_final_sim` is running on the demo machine.
- [x] `python manage.py migrate --check` reports no unapplied migrations.
- [x] `python manage.py seed_demo --reset-passwords` seeds roles, users, and demo records into MySQL.

## Login and Role Access
- [ ] Admin demo login works: `admin` / `FitTrack@123`.
- [ ] Staff demo login works: `staff` / `FitTrack@123`.
- [ ] Coach demo login works: `coach` / `FitTrack@123`.
- [ ] Member demo login works: `member` / `FitTrack@123`.
- [x] Admin login lands on Accounts as the first allowed module.
- [x] Staff login lands on Memberships as the first allowed module.
- [x] Coach login lands on Coaching as the first allowed module.
- [x] Member login lands on Memberships as the first allowed module.
- [ ] Admin can access all modules, including Gym Actions.
- [ ] Staff can access operational modules and Analytics.
- [ ] Staff cannot see Gym Actions in navigation.
- [x] Staff direct access to `/gym-actions/` redirects/blocks.
- [x] Coach direct access to `/gym-actions/` redirects/blocks.
- [x] Member direct access to `/gym-actions/` redirects/blocks.

## Accounts and Roles
- [ ] Admin can view user list.
- [ ] Admin can filter users by role.
- [ ] Admin can create user.
- [ ] Admin can view user detail.
- [ ] Admin can edit user profile and assigned group.
- [ ] Admin can deactivate/reactivate user.
- [ ] Role list shows existing Django groups and assigned user counts.
- [ ] Visible Accounts page does not show a Create Role button.
- [ ] User/role actions create audit log entries.

## Memberships
- [ ] Admin/Staff can create/edit/delete membership plan.
- [ ] Member can view available active plans.
- [ ] Member can apply for membership.
- [ ] Member with existing pending/active membership sees duplicate protection / "Existing plan already" behavior.
- [ ] Admin/Staff cannot assign a second pending/active membership to the same member.
- [ ] Admin/Staff can assign membership directly.
- [ ] Admin/Staff can update membership status.
- [ ] Admin/Staff can create/edit/delete payment records.
- [ ] Member can view own membership/payment history.
- [ ] Membership and payment actions create audit log entries.

## Facilities and Venue Booking
- [ ] Admin/Staff can create/edit/delete facility.
- [ ] Member can view active facilities.
- [ ] Member can create pending booking request.
- [ ] Admin/Staff can create/edit/delete booking.
- [ ] Admin/Staff can update booking status.
- [ ] Facility and booking actions create audit log entries.

## Coaching
- [ ] Admin/Staff can create/edit/delete coach profile.
- [ ] Member can create pending appointment request.
- [ ] Admin/Staff can create/edit/delete appointment.
- [ ] Coach can view assigned appointments.
- [ ] Coach/Admin/Staff can mark appointment completed.
- [ ] Coach/Admin/Staff can create/update session report.
- [ ] Member can view appointment/report details where allowed.
- [ ] Coaching actions create audit log entries.

## Attendance
- [ ] Admin/Staff can create/edit/delete attendance log.
- [ ] Member can view own attendance history.
- [ ] Coach can view attendance context.
- [ ] Attendance actions create audit log entries.

## Inventory
- [ ] Admin/Staff can add/edit/delete inventory item.
- [ ] Low-stock state is visible when `quantity <= reorder_level`.
- [ ] Low-stock count feeds Analytics.
- [ ] Inventory actions create audit log entries.

## Feedback and Notifications
- [ ] Member can submit feedback.
- [x] Coaching feedback requires selecting a target coach.
- [x] Coach can only see coaching feedback targeted to their coach profile.
- [x] Staff can access Feedback and filter by feedback type.
- [ ] Feedback submission creates Admin/Staff notification row.
- [ ] Admin/Staff can review/respond to feedback.
- [ ] Admin can delete feedback.
- [ ] Admin/Staff can view all coach-targeted feedback.
- [ ] Users can view notifications visible to their role/account.
- [ ] Users can mark notifications read/unread through POST forms.
- [x] Notification read/unread URLs reject direct GET mutation.
- [ ] Admin/Staff can create/delete notifications.
- [ ] Feedback and notification actions create audit log entries.

## Analytics and PDF Export
- [ ] Admin/Staff can open Analytics dashboard.
- [ ] Counts are aggregated from module models.
- [ ] Payment total is calculated from payment records.
- [ ] Booking and appointment statuses are summarized.
- [ ] Low-stock inventory appears in the dashboard.
- [ ] Recent feedback appears in the dashboard.
- [x] Export PDF returns `application/pdf`.
- [ ] PDF includes generated date/time, summaries, low-stock items, and recent feedback.
- [x] PDF export creates an audit log entry.

## Gym Actions and Audit Log
- [x] Admin can open Gym Actions.
- [ ] Admin can view Audit Log rows.
- [ ] Admin can filter by module.
- [ ] Admin can filter by action.
- [ ] Admin can filter by actor.
- [ ] Admin can filter by date.
- [x] Staff cannot access Gym Actions/Audit Log.

## UI, Theme, and Confirmation Modals
- [x] Shared CSS uses dark operational dashboard styling with orange primary accent.
- [x] Header is thicker and more visible than the default Bootstrap navbar.
- [x] Role-aware modules render in a collapsible sidebar.
- [x] Home page modules render as a horizontal module launcher.
- [x] Home portal header is centered and does not include a signed-in role card.
- [x] Login page does not show the demo password hint.
- [x] Native browser `confirm()` is not used in templates or app code.
- [x] Reusable confirmation modal is present on destructive confirmation pages.
- [ ] Confirm modal appears and cancels/submits correctly for account status, delete, and completion flows during manual browser QA.
- [ ] Tables remain readable in all implemented modules.
- [ ] Forms remain compact and usable in all implemented modules.
- [ ] No obvious horizontal overflow on desktop or mobile widths.

## Validation and Sanitation
- [x] Membership plan price must be greater than zero.
- [x] Membership duration must be at least one day.
- [x] Membership end date cannot be before start date.
- [x] Payment amount must be greater than zero.
- [x] Facility capacity must be at least one.
- [x] Facility opening time must be earlier than closing time.
- [x] Booking start time must be earlier than end time.
- [x] Appointment start time must be earlier than end time.
- [x] Attendance check-out must be later than check-in.
- [x] Coach years of experience cannot be negative.
- [x] Inventory quantity and reorder level cannot be negative.

## Responsive and Demo Readiness
- [x] Base layout uses Bootstrap and shared CSS.
- [ ] Module pages display cleanly on desktop.
- [ ] Module pages display cleanly on mobile.
- [ ] Capture final desktop screenshots.
- [ ] Capture final mobile/responsive screenshots.
