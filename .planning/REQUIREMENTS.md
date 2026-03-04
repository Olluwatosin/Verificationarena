# VeriFlow: Requirements

## 1. Core Workflow (Multi-Tier Approval)
- **CEO/Admin**: Create verification cases.
- **Admin**: Claim and prepare cases for assignment.
- **Operation**: Assign cases to Freelancers.
- **Freelancer**: Execute verification tasks, upload evidence, and submit for review.
- **Operation**: First-level review (Approve/Return to Freelancer).
- **Admin**: Final-level review (Approve/Complete).
- **CEO**: Mark as sent to client.

## 2. Case Management
- **FSM-driven States**: NEW, READY_FOR_ASSIGNMENT, ASSIGNED, IN_PROGRESS, PENDING_OPERATION_APPROVAL, PENDING_ADMIN_APPROVAL, COMPLETED, SENT, PAID, REOPENED.
- **Geography**: Support for Subject Country and State validation.
- **Metadata**: JSON-based findings for flexible data capture during verification.

## 3. Role-Based Access Control (RBAC)
- **CEO**: Global override, case creation, final delivery.
- **Admin**: Case management, final approval, system settings.
- **Operation**: Assignment and quality control.
- **Freelancer**: Task execution and submission.

## 4. Multi-Tenancy
- All data must be scoped by **Company**.
- Isolation at the database and API levels.

## 5. Audit & History
- Full audit trail for case status changes and financial modifications.
- Historical tracking for all major entities.
