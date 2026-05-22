# FitTrack Final Sim Project Prompt

You are working on `fittrack-final-sim`.

This repository is a working, web-only Django simulation of the original FitTrack capstone project. It is a separate academic deliverable and must not try to reproduce the original FitTrack monorepo architecture.

## Core Goal
Maintain and refine a responsive Python/Django web app that demonstrates the main FitTrack business workflows with strong CRUD coverage, a real MySQL database, seeded demo data, understandable business logic, audit visibility, Analytics PDF export, and presentation-ready documentation.

## Hard Constraints
- Web only
- Python only
- Django as the main framework
- MySQL as the primary database
- Django templates and Bootstrap for UI
- No mobile app
- No Expo or React Native
- No unnecessary multi-service architecture
- No production-scale overengineering
- Prioritize clarity, responsiveness, CRUD, seeded data, auditability, and presentation readiness

## Current Implemented Modules
- Accounts and Roles
- Memberships
- Coach Management
- Facilities and Venue Booking
- Attendance
- Inventory
- Feedback and Notifications
- Analytics Dashboard
- Analytics PDF Export
- Gym Actions
- Audit Log

## Current Implementation Notes
- Accounts and roles use Django `User` and `Group`.
- Accounts focuses on user management and role filtering; seeded Django Groups remain the role source for the demo.
- Data-owning modules have models, forms, views, urls, admin registration, templates, and migrations.
- Member-facing request flows generally create pending records.
- Membership flows prevent duplicate pending/active memberships for the same member.
- Feedback supports type filtering, coach-targeted coaching feedback, and Coach-scoped feedback visibility.
- Analytics reads from the current database records rather than a separate analytics model.
- Analytics PDF export uses ReportLab and logs an audit event.
- Gym Actions is Admin-only and displays `AuditLog` records.
- Staff can manage normal operational modules but cannot access Gym Actions/Audit Log.
- `python manage.py seed_demo --reset-passwords` prepares demo users and records.

## Simplified Areas
- Payments are manual records only.
- Notifications are in-app database records only.
- Booking and appointment overlap validation remains planned hardening.
- Attendance is manual entry only.
- Inventory has no movement ledger or equipment status map.
- Analytics has no AI insights.
- Automated tests are still a next priority.

## Additional Planned Hardening
1. Add booking and appointment overlap validation.
2. Add focused automated tests for route permissions, CRUD flows, audit logging, and PDF export.
3. Capture final screenshots and polish the demo script.

## Deliverable Style
The system should be easy to explain in a recorded presentation and should clearly demonstrate:
- what the app is
- what is working now
- how each major module maps to the FitTrack idea
- how CRUD actions support the business flow
- how Audit Log/Gym Actions support accountability
- how Analytics PDF export supports reporting
