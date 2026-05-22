# Business Process Flows

This document describes the current `fittrack-final-sim` Django implementation using role/module labels and arrow-style business flows. It is meant for developer handoff, QA, and presentation planning.

Status labels:
- **Working**: route, model/form/view/template flow exists in the current codebase.
- **Partial**: works for the academic demo with intentional simplification.
- **Blocked**: intentionally blocked by server-side role checks or validation.
- **Future**: not implemented in the current codebase.

## Shared System Flow

ROLE: Guest  
MODULE: Authentication / Portal Shell (`core`, `templates/base.html`)
- [Working] Open `/` -> FitTrack Operations Portal loads -> horizontal module launcher is visible for public context.
- [Working] Click Log in -> Django login form opens -> user submits username/password -> Django session is created.
- [Working] Successful login -> `LOGIN_REDIRECT_URL` sends user to `/start/` -> `core.role_landing` resolves first allowed module from `NAV_MODULES`.
- [Working] Failed login -> login form re-renders with error message -> no session is created.

ROLE: Any Authenticated User  
MODULE: Role-Aware Navigation (`core`)
- [Working] User logs in -> primary role is read from Django `Group` or superuser status -> allowed modules are calculated.
- [Working] Header renders role badge and logout button -> sidebar renders only allowed modules.
- [Working] Sidebar module link clicked -> Django app route opens -> active sidebar state highlights the current app.
- [Working] Logout clicked -> custom Bootstrap confirmation modal opens -> user confirms -> logout POST with CSRF ends session.
- [Blocked] User opens restricted route directly -> `role_required` checks role -> blocked user redirects home with message.

ROLE: Any Mutating User  
MODULE: UI / Safety (`templates`, `static/css/app.css`)
- [Working] Create/edit form submitted -> Django form validates required fields, choices, dates, times, and numeric rules -> valid data saves.
- [Working] Invalid form submitted -> same form re-renders -> validation errors are displayed.
- [Working] Delete/deactivate/complete action opened -> custom confirmation modal is shown -> confirm button submits POST with CSRF.
- [Working] Notification read/unread action -> POST form submits -> GET mutation is rejected with 405.
- [Blocked] Native browser `confirm()` usage -> not used in current templates/app code.

## Admin Flows

ROLE: Admin  
MODULE: Accounts (`accounts`)
- [Working] Login as `admin` -> `/start/` redirects to Accounts because it is the first Admin module.
- [Working] Accounts opens -> user list, role list, user metrics, and role filter dropdown render.
- [Working] Select role filter -> submit GET `?role=RoleName` -> user table filters to users assigned to that Django Group.
- [Working] Click Create User -> user form opens -> Admin enters account data and role -> `UserCreateForm` saves Django `User` -> assigned `Group` is stored -> audit event logs `Accounts/create`.
- [Working] Click View -> user detail opens -> profile fields and assigned role display.
- [Working] Click Edit -> user form opens -> Admin updates profile/group/status fields -> `UserUpdateForm` saves -> audit event logs `Accounts/update`.
- [Working] Click Deactivate -> confirmation modal opens -> Admin confirms -> user `is_active=False` -> audit event logs `Accounts/deactivate`.
- [Blocked] Admin tries to deactivate own account -> server rejects with message -> account remains active.
- [Working] Click Reactivate -> confirmation modal opens -> Admin confirms -> user `is_active=True` -> audit event logs `Accounts/reactivate`.
- [Working] Role list displays existing Django Groups and assigned user counts.
- [Working] Role Edit/Delete routes still exist for maintenance -> delete is blocked when users are assigned to the role.
- [Current UI Decision] The visible `Create Role` button is removed because seeded roles are the intended academic-demo roles.

ROLE: Admin  
MODULE: Memberships (`memberships`)
- [Working] Open Memberships -> all plans, memberships, and recent payment records render.
- [Working] Create Plan -> `MembershipPlanForm` validates name, positive price, and duration >= 1 -> plan saves -> audit event logs `Memberships/create`.
- [Working] Edit Plan -> form updates plan -> audit event logs `Memberships/update`.
- [Working] Delete Plan -> confirmation modal opens -> delete succeeds only when no membership protects the plan -> audit event logs `Memberships/delete`.
- [Working] Assign Membership -> `MembershipForm` validates member, plan, status, date range, and duplicate open membership rule.
- [Blocked] Admin/Staff assigns pending/active membership to member who already has pending/active membership -> form error: `Existing plan already`.
- [Working] Edit Membership -> status/date/notes update -> audit event logs `Memberships/update` or `Memberships/status_change`.
- [Working] Delete Membership -> confirmation modal opens -> membership and related payment rows are deleted -> audit event logs `Memberships/delete`.
- [Working] Create Payment -> `PaymentRecordForm` validates amount > 0 and method choice -> payment saves -> audit event logs `Payments/create`.
- [Working] Edit/Delete Payment -> payment changes or deletes -> audit event logs `Payments/update` or `Payments/delete`.
- [Partial] Payment is manual record only -> no PayMongo/gateway checkout.

ROLE: Admin  
MODULE: Coaching (`coaching`)
- [Working] Open Coaching -> coach profile table and appointment table render.
- [Working] Create Coach Profile -> form lists active Coach-role users not already assigned to a profile -> profile saves -> audit event logs `Coaching/create`.
- [Blocked] No unassigned Coach users exist -> form warns that a Coach user must be created or an existing profile edited.
- [Working] Edit/Delete Coach Profile -> profile updates/deletes when not protected by related appointments -> audit events log update/delete.
- [Working] Create Appointment -> form validates member, coach, date, start/end time, status, focus, notes -> appointment saves -> audit event logs `Appointments/create`.
- [Working] Edit Appointment -> status/time/details update -> audit logs update or status change.
- [Working] Complete Appointment -> confirmation modal opens -> status becomes completed -> audit event logs `Appointments/complete`.
- [Working] Session Report -> report form creates or updates one report for the appointment -> appointment is completed if needed -> audit event logs `SessionReports/create` or `SessionReports/update`.
- [Working] Delete Appointment -> confirmation modal opens -> appointment deletes -> audit event logs `Appointments/delete`.
- [Partial] Appointment overlap validation is not implemented yet.

ROLE: Admin  
MODULE: Facilities (`facilities`)
- [Working] Open Facilities -> facility table and venue booking table render.
- [Working] Create Facility -> form validates name, location, capacity >= 1, opening time before closing time -> facility saves -> audit event logs `Facilities/create`.
- [Working] Edit/Delete Facility -> facility updates/deletes when not protected -> audit events log update/delete.
- [Working] Create Booking -> form validates member, facility, date, start/end time, status, purpose, notes -> booking saves -> audit event logs `Bookings/create`.
- [Working] Edit Booking -> status/time/details update -> audit logs update or status change.
- [Working] Delete Booking -> confirmation modal opens -> booking deletes -> audit event logs `Bookings/delete`.
- [Partial] Venue overlap validation is not implemented yet.

ROLE: Admin  
MODULE: Attendance (`attendance`)
- [Working] Open Attendance -> attendance metrics and table render.
- [Working] Create Attendance Log -> form validates member, check-in, optional check-out after check-in, source choice, notes -> log saves -> audit event logs `Attendance/create`.
- [Working] Edit Attendance Log -> log updates -> audit event logs `Attendance/update`.
- [Working] Delete Attendance Log -> confirmation modal opens -> log deletes -> audit event logs `Attendance/delete`.
- [Partial] Attendance is manual entry only -> no QR/scanner/biometric/device sync.

ROLE: Admin  
MODULE: Inventory (`inventory`)
- [Working] Open Inventory -> item metrics, low-stock panel, and inventory table render.
- [Working] Add Item -> form validates category choice, quantity >= 0, reorder level >= 0 -> item saves -> audit event logs `Inventory/create`.
- [Working] Edit Item -> item updates -> low-stock state recalculates from `quantity <= reorder_level` -> audit event logs `Inventory/update`.
- [Working] Delete Item -> confirmation modal opens -> item deletes -> audit event logs `Inventory/delete`.
- [Partial] Inventory tracks current stock only -> no stock movement ledger, purchase orders, or supplier automation.

ROLE: Admin  
MODULE: Feedback (`feedbacks`)
- [Working] Open Feedback -> all feedback entries render.
- [Working] Use Feedback Type filter -> GET `?category=value` filters by category.
- [Working] View Feedback -> detail page shows member, category, rating, optional target coach, message, response.
- [Working] Review Feedback -> Admin updates status/response -> audit event logs `Feedback/review`.
- [Working] Delete Feedback -> confirmation modal opens -> feedback deletes -> audit event logs `Feedback/delete`.

ROLE: Admin  
MODULE: Notifications (`notifications_app`)
- [Working] Open Notifications -> all visible notification records render.
- [Working] Create Notification -> form validates recipient/title/message/level -> row saves -> audit event logs `Notifications/create`.
- [Working] Mark Read/Unread -> POST toggles notification state.
- [Working] Delete Notification -> confirmation modal opens -> row deletes -> audit event logs `Notifications/delete`.
- [Partial] Notifications are in-app database rows only -> no email/SMS/push delivery.

ROLE: Admin  
MODULE: Analytics (`analytics_app`)
- [Working] Open Analytics -> dashboard queries memberships, payments, bookings, appointments, attendance, inventory, feedback, notifications.
- [Working] Metrics render -> active memberships, bookings, appointments, attendance, inventory, low stock, feedback, payment totals.
- [Working] Export PDF -> ReportLab builds PDF from the same dashboard data -> response content type is `application/pdf` -> audit event logs `Analytics/export_pdf`.
- [Partial] Analytics is count-based and explainable -> no AI insights/forecasting.

ROLE: Admin  
MODULE: Gym Actions / Audit Log (`gym_actions`)
- [Working] Open Gym Actions -> Admin-only audit table renders.
- [Working] Filter by module/action/actor/date -> GET filters `AuditLog` rows.
- [Working] Review actions -> rows show actor, action, module, target, message, timestamp.
- [Blocked] Staff/Coach/Member direct URL access -> server redirects/blocks through `role_required("Admin")`.

## Staff Flows

ROLE: Staff  
MODULE: Memberships (`memberships`)
- [Working] Login as `staff` -> `/start/` redirects to Memberships.
- [Working] Staff can create/edit/delete membership plans, assign/edit/delete memberships, update statuses, and record/edit/delete manual payments.
- [Blocked] Staff duplicate open membership assignment -> `MembershipForm` rejects if member already has pending/active membership.
- [Blocked] Staff cannot access Accounts or Gym Actions.

ROLE: Staff  
MODULE: Facilities (`facilities`)
- [Working] Staff manages facilities and venue bookings using the same CRUD/status flow as Admin.
- [Blocked] Venue time order invalid -> form rejects start time greater than/equal to end time.

ROLE: Staff  
MODULE: Coaching (`coaching`)
- [Working] Staff manages coach profiles and appointments.
- [Working] Staff can complete appointments and create/update session reports.
- [Blocked] Appointment time order invalid -> form rejects start time greater than/equal to end time.

ROLE: Staff  
MODULE: Attendance (`attendance`)
- [Working] Staff creates/updates/deletes attendance logs.
- [Blocked] Check-out before/equal check-in -> form rejects.

ROLE: Staff  
MODULE: Inventory (`inventory`)
- [Working] Staff creates/updates/deletes inventory items.
- [Blocked] Negative quantity/reorder level -> form rejects.

ROLE: Staff  
MODULE: Feedback (`feedbacks`)
- [Working] Staff opens Feedback -> all feedback entries render.
- [Working] Staff filters by feedback type.
- [Working] Staff reviews/responds to feedback.
- [Blocked] Staff cannot delete feedback because delete remains Admin-only.

ROLE: Staff  
MODULE: Notifications (`notifications_app`)
- [Working] Staff creates/deletes notifications and marks visible records read/unread.

ROLE: Staff  
MODULE: Analytics (`analytics_app`)
- [Working] Staff opens dashboard and exports PDF report.
- [Blocked] Staff direct Gym Actions URL -> blocked.

## Coach Flows

ROLE: Coach  
MODULE: Coaching (`coaching`)
- [Working] Login as `coach` -> `/start/` redirects to Coaching.
- [Working] Coach sees only appointments assigned to their `CoachProfile`.
- [Working] Coach views appointment details.
- [Working] Coach edits/completes assigned appointment where allowed.
- [Working] Coach creates/updates session report for assigned appointment.
- [Blocked] Coach cannot manage coach profiles, delete appointments, or access other coaches' appointments.

ROLE: Coach  
MODULE: Attendance (`attendance`)
- [Working] Coach opens Attendance -> sees attendance context table.
- [Blocked] Coach cannot create/edit/delete attendance logs.

ROLE: Coach  
MODULE: Feedback (`feedbacks`)
- [Working] Coach opens Feedback -> only coaching feedback targeted to their `CoachProfile` is visible.
- [Working] Coach views feedback detail for assigned coaching feedback.
- [Blocked] Coach cannot see facility/membership/service feedback that is not targeted to them.
- [Blocked] Coach cannot review/respond/delete feedback.

ROLE: Coach  
MODULE: Notifications (`notifications_app`)
- [Working] Coach views own notifications and marks them read/unread through POST forms.
- [Blocked] Coach cannot create/delete notifications.

## Member Flows

ROLE: Member  
MODULE: Memberships (`memberships`)
- [Working] Login as `member` -> `/start/` redirects to Memberships.
- [Working] Member opens Memberships -> active plans are visible.
- [Working] No pending/active membership exists -> Apply button opens confirmation -> POST creates pending membership -> audit event logs `Memberships/apply`.
- [Blocked] Existing pending/active membership exists -> plan cards show Existing Plan or Applied -> direct apply route shows existing-plan message -> POST redirects to current membership and does not create duplicate.
- [Working] Member opens own membership detail -> sees status, dates, notes, and payment history.
- [Blocked] Member cannot view or mutate other members' memberships/payments.

ROLE: Member  
MODULE: Facilities (`facilities`)
- [Working] Member opens Facilities -> active venues render.
- [Working] Member creates booking request -> form excludes member/status fields -> server assigns current member and pending status -> audit event logs `Bookings/request`.
- [Blocked] Member cannot update booking status or manage facilities.

ROLE: Member  
MODULE: Coaching (`coaching`)
- [Working] Member opens Coaching -> available coaches render.
- [Working] Member creates appointment request -> server assigns current member and pending status -> audit event logs `Appointments/request`.
- [Working] Member views own appointment/report details where route allows.
- [Blocked] Member cannot complete/delete appointments or manage coach profiles.

ROLE: Member  
MODULE: Attendance (`attendance`)
- [Working] Member opens Attendance -> own attendance logs render.
- [Blocked] Member cannot create/edit/delete attendance logs.

ROLE: Member  
MODULE: Feedback (`feedbacks`)
- [Working] Member submits general feedback -> `Feedback` saves with no coach target -> Admin/Staff notifications are created -> audit event logs `Feedback/submit`.
- [Working] Member submits coaching feedback -> coach selection is required -> feedback links to `CoachProfile` -> targeted Coach, Admin, and Staff can see it.
- [Blocked] Coaching feedback without selected coach -> `FeedbackSubmitForm` rejects with field error.
- [Working] Member views own feedback and responses.
- [Blocked] Member cannot view other members' feedback or review/delete feedback.

ROLE: Member  
MODULE: Notifications (`notifications_app`)
- [Working] Member views notifications addressed to their account.
- [Working] Member marks notifications read/unread through POST.
- [Blocked] Member cannot create/delete notifications.

## Reporting and Accountability Flow

ROLE: System / Admin / Staff  
MODULE: Analytics and Audit
- [Working] Operational records are created/updated across modules -> counts and summaries update in Analytics.
- [Working] Important create/update/delete/status/export actions call `log_audit_event` -> `AuditLog` rows are available to Admin in Gym Actions.
- [Working] Analytics PDF export reads the same data source as dashboard -> PDF includes summaries, low stock, recent feedback, and payment totals.
- [Partial] Audit logging covers the main demo flows, not every possible admin/Django internal action.

## Seeded Demo Flow

ROLE: Developer / Presenter  
MODULE: Demo Setup
- [Working] Run `python manage.py migrate` -> MySQL schema is created/updated.
- [Working] Run `python manage.py seed_demo --reset-passwords` -> roles, users, plans, memberships, payments, facilities, bookings, coach profile, appointments, session report, attendance, inventory, feedback, and notifications are created/updated.
- [Working] Login as `admin` -> Accounts opens -> full sidebar is visible.
- [Working] Login as `staff` -> Memberships opens -> operational sidebar is visible without Gym Actions.
- [Working] Login as `coach` -> Coaching opens -> coach sidebar is visible without Admin/Staff modules.
- [Working] Login as `member` -> Memberships opens -> member-facing sidebar is visible.

## Future / Not Current Scope

ROLE: Any  
MODULE: Future Scope
- [Future] Mobile app, Expo, React Native, AI pose estimation, Brodigy AI/chatbot, nutrition, exercise lab, muscle mastery/gamification, PayMongo, background jobs, email/SMS/push, cloud storage, equipment layout map, coach payout/commission workflows.
- [Future] Booking and appointment overlap validation.
- [Future] Broader automated test coverage for route permissions, CRUD flows, audit logging, PDF export, and validation rules.
