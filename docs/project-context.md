# Project Context

## What Is FitTrack?
FitTrack is a gym management information system concept for a fitness facility. The original capstone scope includes member accounts, memberships, coach appointments, facilities, attendance, inventory, analytics, notifications, and operational accountability.

## What Is This Repository?
`fittrack-final-sim` is a working, web-only Django simulation of FitTrack for an academic final project. It is intentionally separate from the original FitTrack monorepo and does not use Expo, React Native, mobile services, queues, cloud storage, or a multi-service architecture.

## Why This Version Exists
The original FitTrack idea is larger than what is practical to implement and defend in a short final-project demo. This repository focuses on the operational spine that can be shown clearly in a browser:
- role-based access
- CRUD-heavy module coverage
- MySQL-backed data
- seeded demo records
- responsive templates
- analytics summary and PDF export
- Admin-only Gym Actions/Audit Log
- documentation and presentation readiness

## Current Implemented Scope
- Accounts and roles through Django `User` and `Group`
- Membership plans, memberships, duplicate-protected member applications, and manual payment records
- Coach profiles, appointments, appointment completion, and session reports
- Facilities and venue bookings
- Attendance logs
- Inventory items and low-stock indicators
- Feedback with type filtering, coach-targeted coaching feedback, and in-app database notifications
- Analytics dashboard over current database records
- Analytics PDF export with ReportLab
- Admin-only Gym Actions page over `AuditLog` records
- Audit logging for important demo actions

## Non-Goals
This repository does not aim to fully implement:
- mobile app
- Expo or React Native client
- nutrition
- workout/exercise lab
- muscle mastery/gamification
- Brodigy AI / gym chatbot
- AI pose estimation
- PayMongo or other full payment gateway integration
- notification reminders or background jobs
- cloud file storage
- coach payout/commission workflows
- production-grade distributed architecture

## Documentation Rule
Docs should describe what the Django codebase currently does. Future-scope ideas should stay in `context.md` and `docs/scoped-features.md`.
