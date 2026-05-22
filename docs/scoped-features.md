# Scoped Features

This project is a web-only Django simulation of the original FitTrack capstone. Scope decisions favor a clear academic demo over production-scale architecture.

## Included and Working
1. Accounts and roles through Django `User` and `Group`
2. Membership plans, member memberships, member plan applications with duplicate open-membership protection, and manual payment records
3. Coach profiles, appointments, appointment completion, and session reports
4. Facilities and venue bookings
5. Attendance logs
6. Inventory items and low-stock visibility
7. Feedback with type filtering, coach-targeted coaching feedback, and in-app database notifications
8. Analytics dashboard with simple aggregate counts and summaries
9. Analytics PDF export using ReportLab
10. Admin-only Gym Actions page
11. Audit Log model and helper-based audit logging
12. MySQL as the primary database backend
13. Seeded demo users and sample records
14. Responsive Bootstrap templates
15. Dark FitTrack-inspired Bootstrap theme with orange accent, thicker portal header, role-aware collapsible sidebar, and horizontal home module launcher
16. Reusable custom confirmation modal for destructive/important confirmation pages
17. Basic form validation for non-negative quantities, positive prices/amounts, and logical date/time order

## Included but Simplified
1. Payments are manual records, not gateway transactions.
2. Notifications are database rows, not email/SMS/push messages.
3. Attendance is manual entry, not scanner/QR/biometric integration.
4. Inventory tracks current stock only, not stock movement history.
5. Analytics is count-based, not advanced BI.
6. Roles are Django groups, not a custom hierarchy/permission engine.
7. Delete flows are conservative where useful, such as user deactivate/reactivate.
8. Booking and appointment times are stored, but overlap validation is not implemented yet.
9. Validation focuses on clear demo business rules, not exhaustive production policy.

## Planned Hardening
1. Booking and appointment overlap validation
   - Reason: strengthens business logic without expanding the system too much.
2. Focused automated tests for role access, CRUD flows, audit logging, and PDF export
   - Reason: improves confidence before final submission.

## Excluded or Future Scope
1. Mobile app
2. Expo or React Native client
3. Nutrition module
4. Workout/exercise lab
5. Muscle mastery/gamification
6. Brodigy AI / gym chatbot
7. AI pose estimation
8. Advanced AI-generated insights
9. PayMongo or full payment gateway integration
10. Notification reminders and background jobs
11. Email, SMS, or push delivery
12. Cloud file storage
13. Gym layout/equipment status map
14. Coach payout and commission workflows
15. Production-grade distributed or multi-service architecture

## Scope Rule
Every included module should visibly demonstrate CRUD where practical. When an original FitTrack feature is too mobile-dependent, AI-heavy, or production-integrated, this simulation should preserve the business intent with a simpler Django workflow instead of reproducing the original architecture.
