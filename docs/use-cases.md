# Use Cases

These use cases describe what the current Django system supports for each seeded role.

## Admin
- Log in with the seeded admin account.
- View all modules through role-aware navigation.
- Create, view, edit, deactivate, and reactivate users.
- Create/edit/delete Django groups used as roles.
- Manage membership plans, memberships, statuses, and payment records.
- Manage facilities and venue bookings.
- Manage coach profiles, appointments, appointment completion, and session reports.
- Create/edit/delete attendance logs.
- Manage inventory items and low-stock data.
- Review/respond/delete feedback.
- Create/delete notifications.
- View Analytics dashboard.
- Export Analytics PDF report.
- View Gym Actions/Audit Log records.
- Filter audit records by module, action, actor, and date.
- Use Django admin at `/admin/`.

## Staff
- Log in with the seeded staff account.
- Manage membership plans, memberships, and payment records.
- Manage facilities and venue bookings.
- Manage coach profiles and appointments.
- Create/edit/delete attendance logs.
- Manage inventory items.
- Create/delete notifications.
- View Analytics dashboard.
- Export Analytics PDF report.

Current access limits:
- Staff does not manage Accounts.
- Staff does not access the Feedback review module in the current route permissions.
- Staff does not access Gym Actions or Audit Log.

## Coach
- Log in with the seeded coach account.
- View assigned coaching appointments.
- Complete assigned appointment where allowed.
- Create/update session report for assigned work where allowed.
- View attendance context.
- View feedback context.
- View and mark notifications read/unread.

Current access limits:
- Coach does not manage users, roles, membership plans, facilities, inventory, analytics, Gym Actions, or Audit Log.

## Member
- Log in with the seeded member account.
- View active membership plans.
- Apply for membership.
- View own membership and payment history.
- View active facilities.
- Create pending venue booking request.
- View active coaches.
- Create pending coach appointment request.
- View own attendance history.
- Submit feedback.
- View and mark notifications read/unread.

Current access limits:
- Member cannot access Accounts, Inventory, Analytics, Gym Actions, Audit Log, or admin-only CRUD routes.
- Member payments are visible as records but are not processed through a real gateway.

## System / Demo Setup
- Create the local MySQL database.
- Copy `.env.example` to `.env` and set local database credentials.
- Run `python manage.py migrate`.
- Run `python manage.py seed_demo --reset-passwords`.
- Log in as each seeded role to demonstrate role-specific navigation and workflows.
