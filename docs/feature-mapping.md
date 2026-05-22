# Feature Mapping

This file maps the current FitTrack Final Sim implementation to the Django modules that provide it.

| Current Feature | Django Module | Status | Notes |
| --- | --- | --- | --- |
| Accounts and roles | `accounts`, `core` | Working | Uses Django `User` and `Group`; user list can filter by role; no custom role hierarchy. |
| Membership plans | `memberships` | Working | Plan CRUD is implemented. |
| Member membership application | `memberships` | Working | Member can view available plans and create pending membership when no pending/active membership already exists. |
| Membership assignment/status | `memberships` | Working | Admin/Staff can manage membership records and status; duplicate open memberships are blocked. |
| Manual payments | `memberships` | Working / simplified | Manual `PaymentRecord`; no external gateway. |
| Coach management | `coaching` | Working | Coach profiles are implemented. |
| Coach appointments | `coaching` | Working | Appointment CRUD/status/report flow exists. |
| Session reporting | `coaching` | Working | `SessionReport` links one-to-one with appointment. |
| Facilities | `facilities` | Working | Facility CRUD is implemented. |
| Venue booking | `facilities` | Working | Booking CRUD/status flow exists. |
| Attendance/activity | `attendance` | Working / simplified | Manual attendance logs. |
| Inventory/equipment tracking | `inventory` | Working / simplified | Item CRUD and low-stock state. |
| Feedback | `feedbacks` | Working | Member submission, coach-targeted coaching feedback, Staff/Admin filtering/review, and Coach-scoped visibility are implemented. |
| Notifications | `notifications_app` | Working / simplified | In-app database records. |
| MySQL database | `config` | Working config | Primary database backend is MySQL using env vars. |
| Analytics dashboard | `analytics_app` | Working | Aggregated counts and summaries. |
| Analytics PDF export | `analytics_app` | Working | ReportLab PDF response uses dashboard data and creates an audit entry. |
| Gym Actions | `gym_actions` | Working | Admin-only audit review page with filters. |
| Audit Log | `gym_actions` | Working | `AuditLog` records important demo actions. |

## Simplification Rule
When a real-world gym-management feature would require external services or production infrastructure, this simulation keeps the business intent inside a simple Django workflow.
