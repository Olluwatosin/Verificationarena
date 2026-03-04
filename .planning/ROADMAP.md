# VeriFlow: Roadmap

## Phase 1: Core Foundation (COMPLETED)
- [x] Initial project setup (Django + PostgreSQL + Redis)
- [x] Multi-tenancy implementation (Company scoping)
- [x] Authentication & Authorization (JWT, RBAC)
- [x] Case FSM states (NEW to COMPLETED)

## Phase 2: Refined Workflow & Geography (COMPLETED)
- [x] CEO/Admin case creation logic
- [x] Global Geography/Country logic (Subject country/state validation)
- [x] Enhanced Role-Based Access Control (CEO override)

## Phase 3: Database Architecture (IN PROGRESS)
- [ ] Add `JSONField` for `findings` in `CaseSubmission` model
- [ ] Run migrations for CaseSubmission updates
- [ ] Implement findings validation and storage logic
- [ ] Refine data-rich case captures

## Phase 4: Frontend Development
- [ ] React UI for all core features
- [ ] Integrated Dashboard for CEOs/Admins
- [ ] Case assignment interface for Operation
- [ ] Submission interface for Freelancers

## Phase 5: Production Readiness
- [ ] Performance optimization
- [ ] Security hardening
- [ ] Final end-to-end integration testing
