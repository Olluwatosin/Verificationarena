# VeriFlow Database Schema - ERD Summary

## Entity Relationship Diagram

```
┌─────────────────────┐
│      Company        │ (Root tenant entity)
│─────────────────────│
│ id (UUID) PK        │
│ name                │
│ slug (unique)       │
│ email               │
│ phone               │
│ address             │
│ is_active           │
│ created_at          │
│ updated_at          │
└─────────────────────┘
         │
         │ 1:N
         ├──────────────────────────────────────────────────────┐
         │                                                       │
         ▼                                                       ▼
┌──────────────────────────┐                    ┌──────────────────────────┐
│ RequestingOrganization   │                    │         User             │
│──────────────────────────│                    │──────────────────────────│
│ id (UUID) PK             │                    │ id (UUID) PK             │
│ company_id FK            │                    │ username (unique)        │
│ name                     │                    │ email                    │
│ code                     │                    │ company_id FK (nullable) │
│ contact_person           │                    │ first_name               │
│ email                    │                    │ last_name                │
│ phone                    │                    │ phone                    │
│ address                  │                    │ is_active                │
│ is_active                │                    │ created_at               │
│ created_at               │                    │ updated_at               │
│ updated_at               │                    └──────────────────────────┘
└──────────────────────────┘                              │
         │                                                │
         │                                                │ 1:N
         │                                                ▼
         │                                    ┌──────────────────────────┐
         │                                    │ UserCompanyPermission    │
         │                                    │──────────────────────────│
         │                                    │ id (UUID) PK             │
         │                                    │ user_id FK               │
         │                                    │ company_id FK            │
         │                                    │ role                     │
         │                                    │ can_create_cases         │
         │                                    │ can_edit_cases           │
         │                                    │ can_delete_cases         │
         │                                    │ can_assign_cases         │
         │                                    │ can_view_financial       │
         │                                    │ can_manage_users         │
         │                                    │ can_view_reports         │
         │                                    │ can_export_data          │
         │                                    │ is_active                │
         │                                    │ created_at               │
         │                                    │ updated_at               │
         │                                    └──────────────────────────┘
         │
         │ 1:N
         ▼
┌──────────────────────────┐
│         Case             │ (Main entity)
│──────────────────────────│
│ id (UUID) PK             │
│ company_id FK            │◄────────────────┐
│ case_id (unique, indexed)│                 │
│ requesting_org_id FK     │                 │
│ verification_type_id FK  │                 │
│ subject_name             │                 │
│ subject_email            │                 │
│ subject_phone            │                 │
│ status (FSM)             │                 │
│ assigned_to FK           │                 │
│ sla_deadline (indexed)   │                 │
│ is_overdue               │                 │
│ completed_at             │                 │
│ priority                 │                 │
│ notes                    │                 │
│ is_deleted               │                 │
│ deleted_at               │                 │
│ created_at (indexed)     │                 │
│ updated_at               │                 │
└──────────────────────────┘                 │
         │                                   │
         │ 1:N                               │
         ├───────────────┬───────────────────┼──────────────┐
         │               │                   │              │
         ▼               ▼                   ▼              ▼
┌─────────────────┐ ┌─────────────────┐ ┌──────────────┐ ┌──────────────────┐
│ CaseSubmission  │ │    Document     │ │ PaymentLog   │ │ NotificationLog  │
│─────────────────│ │─────────────────│ │──────────────│ │──────────────────│
│ id (UUID) PK    │ │ id (UUID) PK    │ │ id (UUID) PK │ │ id (UUID) PK     │
│ case_id FK      │ │ case_id FK      │ │ company_id FK│ │ company_id FK    │
│ submitted_by FK │ │ uploaded_by FK  │ │ case_id FK   │ │ recipient_id FK  │
│ submission_date │ │ file            │ │ transaction_id│ │ type             │
│ issuing_auth FK │ │ file_name       │ │ type         │ │ subject          │
│ reference_number│ │ file_size       │ │ amount       │ │ message          │
│ external_ref    │ │ file_type       │ │ currency     │ │ recipient_email  │
│ notes           │ │ document_type   │ │ payment_method│ │ recipient_phone  │
│ created_at      │ │ description     │ │ status       │ │ status           │
│ updated_at      │ │ is_verified     │ │ reference    │ │ sent_at          │
└─────────────────┘ │ verified_at     │ │ description  │ │ delivered_at     │
                    │ verified_by FK  │ │ processed_by │ │ read_at          │
                    │ is_deleted      │ │ processed_at │ │ related_case FK  │
                    │ deleted_at      │ │ metadata     │ │ error_message    │
                    │ created_at      │ │ created_at   │ │ retry_count      │
                    │ updated_at      │ │ updated_at   │ │ metadata         │
                    └─────────────────┘ └──────────────┘ │ created_at       │
                                                          │ updated_at       │
                                                          └──────────────────┘

┌──────────────────────────┐                    ┌──────────────────────────┐
│   VerificationType       │ (Global)           │   IssuingAuthority       │ (Global)
│──────────────────────────│                    │──────────────────────────│
│ id (UUID) PK             │                    │ id (UUID) PK             │
│ name (unique)            │                    │ name                     │
│ code (unique, indexed)   │                    │ code (unique, indexed)   │
│ description              │                    │ authority_type           │
│ default_sla_hours        │                    │ country                  │
│ is_active                │                    │ contact_email            │
│ created_at               │                    │ contact_phone            │
│ updated_at               │                    │ website                  │
└──────────────────────────┘                    │ is_active                │
                                                │ created_at               │
                                                │ updated_at               │
                                                └──────────────────────────┘

┌──────────────────────────┐
│       AuditLog           │ (Tenant-scoped)
│──────────────────────────│
│ id (UUID) PK             │
│ company_id FK            │
│ user_id FK               │
│ action (indexed)         │
│ entity_type              │
│ entity_id                │
│ old_value (JSON)         │
│ new_value (JSON)         │
│ description              │
│ ip_address               │
│ user_agent               │
│ created_at (indexed)     │
│ updated_at               │
└──────────────────────────┘
```

## Multi-Tenancy Strategy

### Tenant-Scoped Models (Have `company` FK)
- RequestingOrganization
- Case
- UserCompanyPermission
- PaymentAuditLog
- AuditLog
- NotificationLog

### Global Models (No `company` FK)
- Company (root tenant entity)
- User (has optional `company` FK)
- VerificationType
- IssuingAuthority

### Indirect Tenant-Scoping (Through relationships)
- CaseSubmission (via Case)
- Document (via Case)

## Key Indexes

### Performance Indexes
```sql
-- Company lookups
CREATE INDEX idx_company_slug ON companies_company(slug);
CREATE INDEX idx_company_active ON companies_company(is_active);

-- Case queries (most critical)
CREATE INDEX idx_case_company_status ON cases_case(company_id, status);
CREATE INDEX idx_case_company_case_id ON cases_case(company_id, case_id);
CREATE INDEX idx_case_company_verification ON cases_case(company_id, verification_type_id);
CREATE INDEX idx_case_company_sla ON cases_case(company_id, sla_deadline);
CREATE INDEX idx_case_company_created ON cases_case(company_id, created_at);
CREATE INDEX idx_case_assigned_status ON cases_case(assigned_to_id, status);

-- User permissions
CREATE INDEX idx_permission_user_company ON permissions_usercompanypermission(user_id, company_id);
CREATE INDEX idx_permission_company_role ON permissions_usercompanypermission(company_id, role);

-- Audit trail
CREATE INDEX idx_audit_company_created ON audit_auditlog(company_id, created_at);
CREATE INDEX idx_audit_company_action ON audit_auditlog(company_id, action);
CREATE INDEX idx_audit_entity ON audit_auditlog(entity_type, entity_id);

-- Financial
CREATE INDEX idx_payment_company_created ON financial_paymentauditlog(company_id, created_at);
CREATE INDEX idx_payment_transaction ON financial_paymentauditlog(transaction_id);

-- Notifications
CREATE INDEX idx_notification_company_created ON notifications_notificationlog(company_id, created_at);
CREATE INDEX idx_notification_recipient ON notifications_notificationlog(recipient_id, created_at);
```

## Unique Constraints

```sql
-- Company
UNIQUE(slug)

-- RequestingOrganization
UNIQUE(company_id, code)

-- User
UNIQUE(username)
UNIQUE(email)

-- UserCompanyPermission
UNIQUE(user_id, company_id)

-- Case
UNIQUE(case_id)

-- VerificationType
UNIQUE(name)
UNIQUE(code)

-- IssuingAuthority
UNIQUE(code)

-- PaymentAuditLog
UNIQUE(transaction_id)
```

## Soft Delete Fields

Models with soft delete capability:
- Case (is_deleted, deleted_at)
- Document (is_deleted, deleted_at)

## FSM (Finite State Machine)

### Case Status Transitions
```
DRAFT → SUBMITTED → IN_PROGRESS → COMPLETED
                         ↓
                    PENDING_INFO
                         ↓
                    IN_PROGRESS

Any state → CANCELLED
```

## Data Isolation Rules

1. **Every query must filter by company_id** for tenant-scoped models
2. **Middleware attaches company_id** to request from authenticated user
3. **Service layer enforces** company scoping
4. **No cross-company data** should ever be returned
5. **Superusers can access all companies** for admin purposes

## Seed Data

Default data created by `python manage.py seed_data`:

### Verification Types
- Employment Verification (72h SLA)
- Education Verification (120h SLA)
- Criminal Record Check (168h SLA)
- Reference Check (48h SLA)
- Identity Verification (24h SLA)
- Professional License Verification (96h SLA)

### Issuing Authorities
- University of Lagos (EDUCATIONAL)
- National Youth Service Corps (GOVERNMENT)
- Nigerian Police Force (GOVERNMENT)
- Medical and Dental Council of Nigeria (PROFESSIONAL)

### Test Companies
- Test Company 1, 2, 3
- Each with 2 requesting organizations
- Each with 2 users (1 ADMIN, 1 AGENT)

### Users
- Superadmin: admin / admin123
- Company users: user1_1, user1_2, etc. / password123

## Migration Commands

```bash
# Create migrations
docker-compose exec backend python manage.py makemigrations

# Apply migrations
docker-compose exec backend python manage.py migrate

# Seed data
docker-compose exec backend python manage.py seed_data

# Generate ERD (requires django-extensions + graphviz)
docker-compose exec backend python manage.py graph_models -a -o erd.png
```
