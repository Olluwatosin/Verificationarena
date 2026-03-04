# VeriFlow: Project State

## Current Stage
- **Stage 3: Database Architecture** (Active)
- **Current Goal**: Enhancing the `CaseSubmission` model to support data-rich verification findings through a `JSONField`.

## Completed Milestones
- [x] Multi-tenant Django backend configured.
- [x] Case FSM for the Global Verification Workflow (CEO → Admin → Operation → Freelancer) implemented.
- [x] CEO role override for feature flags implemented.
- [x] **Global Geography/Country Logic**: Country and State fields added to Case model for global subject validation.
- [x] Planning files migrated to `.planning/` directory.

## Known Constraints
- CEO/Admin can create cases.
- Admins claim cases.
- Operation assigns cases.
- Freelancers execute and submit cases.
- Case status must strictly follow the defined FSM transitions.
