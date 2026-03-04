# VeriFlow: Global Verification Workflow

## Project Overview
VeriFlow is a comprehensive verification management system designed to streamline the lifecycle of verification requests through a structured, multi-tier approval process.

## Global Verification Workflow (CEO → Admin → Operation → Freelancer)

The system follows a strict state-machine driven workflow to ensure accountability and quality control at every stage:

1.  **Initiation (CEO/Admin)**:
    -   A new case is created (Status: `NEW`).
    -   Cases can be created by users with CEO or ADMIN roles.

2.  **Claiming (Admin)**:
    -   An Admin claims the case and prepares it for assignment.
    -   Status transitions to: `READY_FOR_ASSIGNMENT`.

3.  **Assignment (Operation)**:
    -   Operation managers assign the case to a specific **Freelancer**.
    -   Status transitions to: `ASSIGNED`.

4.  **Execution (Freelancer)**:
    -   The Freelancer starts working on the case.
    -   Status transitions to: `IN_PROGRESS`.
    -   Upon completion, the Freelancer submits the work for review.
    -   Status transitions to: `PENDING_OPERATION_APPROVAL`.

5.  **Quality Control (Operation)**:
    -   Operation reviews the Freelancer's submission.
    -   If satisfactory, Operation approves it.
    -   Status transitions to: `PENDING_ADMIN_APPROVAL`.
    -   If rework is needed, it is returned to the Freelancer (Status: `IN_PROGRESS`).

6.  **Final Validation (Admin)**:
    -   Admin performs the final review of the case.
    -   If approved, the case is marked as finished.
    -   Status transitions to: `COMPLETED`.

7.  **Delivery (CEO)**:
    -   The CEO (or authorized user) marks the case as officially sent to the client.
    -   Status transitions to: `SENT`.

8.  **Financial Settlement**:
    -   The case is marked as paid once financial obligations are met.
    -   Status transitions to: `PAID`.

## Key Roles
-   **CEO**: Overall oversight, case creation, and final delivery to client.
-   **Admin**: Case setup, final approval, and system administration.
-   **Operation**: Resource assignment and primary quality review of freelancer work.
-   **Freelancer**: Execution of the actual verification tasks.
