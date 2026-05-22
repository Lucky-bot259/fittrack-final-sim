# FitTrack Final Sim Context

## Project Summary
FitTrack Final Sim is a runnable, web-only Django simulation of the original FitTrack capstone project. It is a separate academic deliverable, not a rebuild of the original FitTrack monorepo.

The current system demonstrates gym-management workflows in a browser with CRUD modules, a MySQL-backed Django database configuration, seeded demo data, role-based access, Bootstrap templates, an Admin-only audit view, and Analytics PDF export.

## Current Repository Status
- Status: functionally complete for the scoped academic demo, with intentional simplifications.
- Runtime entrypoint: `manage.py`
- Settings package: `config`
- Main app directory: `apps`
- Templates: `templates`
- Static CSS: `static/css/app.css`
- Database: MySQL through Django migrations
- Local database config: environment variables loaded from `.env` when present
- Seed command: `python manage.py seed_demo --reset-passwords`

Repository note:
- `static/README.md`, `static/requirements.txt`, and `static/manage.py` exist but are not the active Django entrypoint. Use root-level `manage.py` and root-level `requirements.txt`.

## Current Stack
- Python 3.11
- Django 5.2.x
- MySQL
- PyMySQL driver fallback for Windows-friendly setup
- ReportLab for Analytics PDF export
- Django templates
- Bootstrap 5 via CDN
- Custom CSS in `static/css/app.css`
- Dark, FitTrack-inspired dashboard theme with orange primary accent

## Existing Django Apps
- `core` -> home page, role helpers, role-aware navigation context
- `accounts` -> Django `User` and `Group` management, plus the `seed_demo` command
- `memberships` -> plans, member memberships, manual payment records
- `facilities` -> facilities and venue bookings
- `coaching` -> coach profiles, appointments, session reports
- `attendance` -> attendance logs
- `inventory` -> inventory items and low-stock state
- `feedbacks` -> member feedback, optional coach-targeted feedback, Admin/Staff review, and Coach-scoped feedback visibility
- `notifications_app` -> database-backed notifications
- `analytics_app` -> dashboard plus PDF export
- `gym_actions` -> Admin-only Gym Actions/Audit Log page

## Demo Users
All seeded demo users use this password:

```text
FitTrack@123
```

- `admin` -> Admin group, superuser, can access all modules including Gym Actions/Audit Log
- `staff` -> Staff group, can manage operational modules and Analytics, but cannot access Gym Actions/Audit Log
- `coach` -> Coach group, can view coaching/attendance/feedback context and notifications
- `member` -> Member group, can use member-facing workflows

Roles are implemented with Django `Group`, not a custom role model. The app treats the user's first group as the primary role for navigation and access checks.

## Implemented Models
Accounts uses Django built-ins:
- `django.contrib.auth.models.User`
- `django.contrib.auth.models.Group`

Project models:
- `memberships.MembershipPlan`
- `memberships.Membership`
- `memberships.PaymentRecord`
- `facilities.Facility`
- `facilities.VenueBooking`
- `coaching.CoachProfile`
- `coaching.Appointment`
- `coaching.SessionReport`
- `attendance.AttendanceLog`
- `inventory.InventoryItem`
- `feedbacks.Feedback`
- `notifications_app.Notification`
- `gym_actions.AuditLog`

No custom models are currently defined in:
- `core`
- `accounts`
- `analytics_app`

## Working Features by Module
- Core: home page, role-aware collapsible sidebar, post-login redirect to the first allowed module, route protection through `role_required`.
- UI shell: shared Bootstrap layout, thicker dark portal header, role-aware module sidebar, horizontal module launcher, responsive tables/cards/forms, status badges, and reusable custom confirmation modal for destructive/important confirmation pages.
- Accounts: Admin can list/filter users by role, create, view, edit, deactivate, and reactivate users; Django groups remain the role system, with seeded roles used for the primary demo.
- Memberships: Admin/Staff can manage plans, memberships, statuses, and payment records; Members can view active plans and apply only when they do not already have a pending/active membership.
- Facilities: Admin/Staff can manage facilities and booking records; Members can create pending booking requests.
- Coaching: Admin/Staff can manage coach profiles and appointments; Members can request appointments; Coaches can view assigned work and complete sessions with reports.
- Attendance: Admin/Staff can create/edit/delete logs; Members can view their own logs; Coaches can view attendance context.
- Inventory: Admin/Staff can create/edit/delete inventory items; low-stock items are calculated from `quantity <= reorder_level`.
- Feedback: Members can submit feedback and choose a coach for coaching feedback; Admin/Staff can view and filter feedback by type; Admin/Staff can review/respond; Admin can delete; Coaches only see coaching feedback targeted to their coach profile.
- Notifications: Users can view and mark visible notifications read/unread; Admin/Staff can create/delete notifications.
- Analytics: Admin/Staff can view aggregated counts, payment totals, booking/appointment statuses, low-stock inventory, recent feedback, and export a PDF report.
- Gym Actions/Audit Log: Admin can review recent audit entries with module, action, actor, and date filters.

## Validation and Safety Guardrails
- Mutating flows use POST with CSRF-protected forms.
- Destructive/important confirmation pages use a project Bootstrap modal instead of browser-native `confirm()`.
- Membership plan price and payment amount must be greater than zero.
- Membership duration must be at least one day.
- Membership end date must be on or after the start date.
- A member can only have one pending/active membership at a time; duplicate open membership attempts show an "Existing plan already" validation/error message.
- Facility capacity must be at least one, and facility opening time must be earlier than closing time.
- Venue booking and coaching appointment start times must be earlier than end times.
- Coach years of experience, inventory quantity, and inventory reorder level cannot be negative.
- Notification mark read/unread actions require POST.
- Member-facing querysets and views are scoped so members operate on their own records where the current app exposes member workflows.

## Audit Coverage
Audit events are logged for the main demo actions:
- user create/update/deactivate/reactivate
- role create/update/delete
- membership plan create/update/delete
- member membership application, assignment, update/status change, delete
- payment create/update/delete
- facility create/update/delete
- venue booking create/update/status change/delete
- coach profile create/update/delete
- appointment create/update/status change/complete/delete
- session report create/update
- attendance log create/update/delete
- inventory item create/update/delete
- feedback submit/review/delete, including coach-targeted coaching feedback
- notification create/delete
- Analytics PDF export

## Partial / Demo-Simple Features
- Payments are manual records only. There is no PayMongo or payment gateway integration.
- Notifications are synchronous database rows only. There is no email, SMS, push, queue, or scheduled reminder system.
- Venue bookings store start/end times but do not enforce overlap validation.
- Coach appointments store start/end times but do not enforce overlap validation.
- Attendance is manually entered by Admin/Staff. There is no scanner, QR code, biometric, or device integration.
- Inventory tracks current quantity and reorder level only. There is no stock movement ledger, purchase order workflow, supplier automation, gym layout, or equipment status map.
- Analytics is count-based and explainable. PDF export is implemented, but there is no AI insight engine or advanced BI layer.
- User deletion is represented by deactivate/reactivate for demo safety.
- Automated test files exist but are still mostly scaffold placeholders.

## Original FitTrack Scope Mapping
- Accounts and roles -> implemented with Django `User` and `Group`.
- Memberships and payments -> implemented with membership records and manual payment records.
- Facilities and venue booking -> implemented with facility and booking CRUD.
- Coach appointments -> implemented with coach profiles, appointments, completion, and session reports.
- Attendance/activity history -> implemented as manual attendance logs.
- Inventory/equipment tracking -> implemented as inventory item CRUD and low-stock visibility.
- Feedback and notifications -> implemented as feedback records, optional coach targets, type filtering, and database notification records.
- Audit logs/gym actions -> implemented as Admin-only Audit Log/Gym Actions page.
- Analytics -> implemented as a dashboard plus PDF export over current database records.
- Mobile member app -> excluded/future scope.
- Nutrition -> excluded/future scope.
- Workout/exercise lab -> excluded/future scope.
- Muscle mastery/gamification -> excluded/future scope.
- Brodigy AI / gym chatbot -> excluded/future scope.
- PayMongo/payment gateway -> excluded/future scope.
- Notification reminders/background jobs -> excluded/future scope.
- Cloud file storage -> excluded/future scope.
- Coach payout/commission workflows -> excluded/future scope.

## Business Process Summary
- Admin creates users and roles -> users log in -> first allowed module opens by role -> navigation changes by role -> audit entries record key account actions.
- Admin/Staff create membership plans -> member applies -> Admin/Staff updates membership status -> payment record can be stored manually -> audit entries track changes.
- Admin/Staff create facilities -> member requests venue booking -> Admin/Staff updates booking status -> audit entries track booking changes.
- Admin/Staff create coach profiles -> member requests appointment -> coach completes session -> report is saved -> audit entries track coaching actions.
- Admin/Staff create attendance logs -> member/coach views history -> analytics totals update.
- Admin/Staff manage inventory -> low-stock state appears -> analytics low-stock count updates.
- Member submits feedback -> coaching feedback can target a coach -> Admin/Staff notification is created -> Admin/Staff reviews feedback -> Coach sees only feedback targeted to them -> audit entries track feedback review.
- Admin/Staff open Analytics -> dashboard reads current database records -> PDF export generates a report and audit entry.
- Admin opens Gym Actions -> filters audit entries by module, action, actor, or date.

## Seed Data Status
`python manage.py seed_demo --reset-passwords` creates or updates:
- 4 roles: Admin, Staff, Coach, Member
- 4 demo users: `admin`, `staff`, `coach`, `member`
- Membership plans, memberships, and payment records
- Facilities and venue bookings
- Coach profile, appointments, and a session report
- Attendance logs
- Inventory items, including low-stock examples
- Feedback entries, including coach-targeted coaching feedback
- Notification records

The seed command is intended to be repeatable for demo setup. It does not need to pre-seed audit logs because audit logs are created by user actions.

## How to Run
Create the MySQL database first:

```sql
CREATE DATABASE fittrack_final_sim CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Then from the project root:

```powershell
cd C:\Users\Khristiane\Documents\GitHub\fittrack-final-sim
python -m pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_demo --reset-passwords
python manage.py runserver 127.0.0.1:8000
```

Open:

```text
http://127.0.0.1:8000/
```

Django admin:

```text
http://127.0.0.1:8000/admin/
```

Stop the server:

```text
Ctrl + C
```

## Verification Commands
Useful local checks:

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py seed_demo --reset-passwords
```

Route smoke testing can be done with Django's test client or by logging in as each seeded role and opening the main module pages.

## Known Gaps / Next Priorities
1. Start/configure local MySQL before running migrations and seed data.
2. Add booking and appointment overlap validation.
3. Add focused automated tests for model rules, route permissions, audit logging, PDF export, and CRUD flows.
4. Capture final screenshots for the paper and presentation.
5. Write a short demo script aligned with `docs/presentation-outline.md`.
6. Decide whether to remove or ignore the misplaced legacy files under `static/`.
7. Consider local Bootstrap assets if offline demo reliability is required.
