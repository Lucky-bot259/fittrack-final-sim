# Presentation Outline

## 1. Title and Team
- Project title: FitTrack Final Sim
- Team members and roles
- Short statement: web-only Django simulation of the original FitTrack capstone

## 2. Project Context
- This repository is a simplified Django deliverable for the final project.
- Goal: demonstrate the core gym operations clearly in a browser.
- Database requirement: MySQL.

## 3. Current Stack
- Python
- Django
- MySQL
- PyMySQL
- ReportLab
- Django templates
- Bootstrap
- Seeded demo data

## 4. Current Modules
- Accounts and Roles
- Memberships
- Facilities and Venue Booking
- Coach Management
- Attendance
- Inventory
- Feedback and Notifications
- Analytics Dashboard and PDF Export
- Gym Actions and Audit Log

## 5. Role-Based Demo Setup
- Login as Admin -> show full navigation, including Gym Actions.
- Login as Staff -> show operational modules and Analytics, with no Gym Actions navigation.
- Login as Coach -> show assigned coaching/context modules.
- Login as Member -> show member-facing workflows.

## 6. Suggested Live Demo Flow
1. Start at home page -> explain role-aware navigation.
2. Admin: open Accounts -> filter users by role -> create/edit/deactivate/reactivate a user.
3. Admin/Staff: open Memberships -> show plans -> show member application and status/payment records.
4. Member: open Memberships -> show available plans -> demonstrate existing-plan duplicate protection or apply for a plan.
5. Member: open Facilities -> create a pending booking request.
6. Admin/Staff: open Facilities -> approve/update booking status.
7. Member: open Coaching -> request appointment.
8. Coach: open Coaching -> complete assigned appointment -> save session report.
9. Admin/Staff: open Attendance -> show attendance log CRUD.
10. Admin/Staff: open Inventory -> update quantity -> show low-stock state.
11. Member: open Feedback -> submit general feedback or coach-targeted coaching feedback.
12. Admin/Staff: open Notifications/Feedback -> filter feedback by type -> show notification row and review response.
13. Admin/Staff: open Analytics -> show totals from MySQL records.
14. Admin/Staff: click Export PDF -> show PDF response.
15. Admin: open Gym Actions -> filter audit records and show the actions generated during the demo.

## 7. CRUD and Business Logic Emphasis
- Accounts: create, read, update, deactivate/reactivate users.
- Memberships: plan/member/payment CRUD and duplicate open-membership validation.
- Facilities: facility and booking CRUD/status updates.
- Coaching: coach, appointment, completion, and report flows.
- Attendance: log CRUD.
- Inventory: item CRUD and low-stock state.
- Feedback/Notifications: type filter, coach-targeted feedback, review, and notification workflow.
- Analytics: PDF export uses the same data source as the dashboard.
- Gym Actions: Admin-only audit review.

## 8. Talking Points
- Roles are Django groups.
- Member-facing create flows default to pending status.
- Low stock is calculated from quantity and reorder level.
- Feedback submission creates Admin/Staff notification records.
- Coach users only see coaching feedback targeted to their coach profile.
- Audit entries are created by important demo actions.
- Analytics reads from current MySQL records and exports a PDF report.

## 9. Closing
- Summarize what is working now.
- Explain how the simulation covers the main operational spine of FitTrack.
- Mention that the system stays intentionally web-only and Django-based.
