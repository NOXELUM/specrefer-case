# Use Cases Catalog — Cross-Border Racehorse Transport System
## Cross-Border Racehorse Transport System (`swp391-cross-border-racehorse-transport-system`)

> **Project Code / In charge**: `2 — <MEMBER_1>`  
> **Project**: Cross-Border Racehorse Transport System  
> **Data Source**: Excel `UC List Brainstorm (1).xlsx`  
| **UC-77** | View transport history audit | Export and view transport audit history | Logistics Manager |
| **UC-78** | Manage Price List | Manage system Price Lists: create draft, clone active list, edit metadata, activate price list with single-active and active-lock policies | Logistics Manager, Administrator |
| **UC-79** | Manage Price List Items | Manage rate items within draft price list: base distance, per-horse fee, ferry/tunnel surcharges, customs clearance fees. Non-negative unit prices, automatic snapshot to quotation invoice | Logistics Manager, Administrator |

---

## 👥 Matrix of 2 Main Actor Groups (Actors & Responsibilities)

| Actor | Vietnamese Name | Core Responsibility Scope |
|---|---|---|
| **Guest** | Khách | Access public pages including homepage, login, and registration pages to view basic information about the system and available services. |
| **Logged-in User** | Người dùng đã đăng nhập | Access system features and tools based on allocated roles and permissions to execute business processes, manage data, and perform authorized actions. |

*(Note: **Logged-in User** is the parent actor of 6 specific roles: Customer, Logistics Manager, Transport Specialist, Fleet & Route Coordinator, Driver, and Escort).*

---

## Flow 1 - Account and Booking Management

### Use Case List

| ID | Use case | actor(s) | description |
|:---:|---|---|---|
| **UC-01** | Register Customer Account | Guest | Allow external users to register via Email/Password (Name, Email, Password, Phone, Address, EU/UK Country — verified via 6-digit Redis OTP with 5-minute TTL) or Google OAuth 2.0 to create an Account and Customer profile (`CUS-XXXX-XXX`). (Note: Internal Employees cannot self-register and are provisioned by Logistics Manager in UC-05-b). |
| **UC-02** | Login and Authorization | Guest, Logged-in User | Allow users to log in using Email/Password or Google OAuth 2.0. The system verifies email confirmation, account/employment status (`ACTIVE` & `is_active = true`), locks temporarily for 15 minutes after 5 failed attempts, issues JWT tokens (`accessToken`/`refreshToken`), and routes to the workspace for the user's role (`CUSTOMER`, `LOGISTICS_MANAGER`, `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`). |
| **UC-03** | Forgot / Recover Password | Guest | Allow unauthenticated users (Customers or Employees) to reset a forgotten password via Email using a 6-digit Redis OTP (5-minute TTL, max 5 failed attempts, 60s resend cooldown). Upon reset, all active RefreshTokens are revoked. |
| **UC-04** | Change Password | Logged-in User | Allow authenticated users with local password credentials to change their password (`PUT /accounts/me/password`) by providing the current password and confirming the new password. |
| **UC-05-a** | Update Profile | Logged-in User | Allow Logged-in Users to view and edit profile fields (`fullName`, `phone`, `address`, `country`, `avatar`, plus `dateOfBirth`/`identityNumber` for Customers). Changing Email keeps the current email until the `pendingEmail` is verified via 6-digit OTP. |
| **UC-05-b** | Manage Employee Accounts | Logistics Manager | Exclusively for `LOGISTICS_MANAGER` on `EMPLOYEE` accounts only: view list, create new Employee (`EMP-XXXX-XXX`), update `role`/`isActive`, and change account status (`ACTIVE`/`INACTIVE`/`SUSPENDED` soft-delete). Other roles receive `403 FORBIDDEN`. |
| **UC-06** | Logout | Logged-in User | Allow users to terminate the current session. The system revokes the session RefreshToken on the server, wipes client tokens (`Cache-Control: no-store`), and redirects back to Login. |
| **UC-07** | Create new Booking | Customer | Allow Customer to create a Booking within 27 EU countries + UK (`GB`, ISO 3166-1 alpha-2). Customer provides origin/destination addresses & `decimal(10,4)` coordinates, requested departure/arrival dates (`YYYY-MM-DD`, min 21d domestic / 60d international lead time, no upper max), up to 9 owned horses, special requirements, and notes. Generates `REQ-YYYYMMDD-XXXX` in `PENDING` status and logs `SUBMIT`. |
| **UC-08-a** | Manage Owned Racehorses | Customer | Allow Customer to add, view, edit, and soft-delete owned racehorses (`PassportNumber` & `MicrochipNumber` mandatory and read-only on edit; `sex`: `MALE`/`FEMALE`/`GELDING`; avatar supported). Blocks both editing and deletion when the horse belongs to an active (`PENDING` or `APPROVED`) Booking. |
| **UC-08-b** | Manage Booking Racehorses & Special Requirements | Customer | Allow Customer to select **1–9 horses** from their owned list to add/remove on a `PENDING` Booking, and enter per-horse `specialHandlingNotes` and trip-level `specialRequirements`. |
| **UC-09** | Update Booking information | Customer | Allow Customer to update Booking details (addresses/`decimal(10,4)` coordinates, `requestedDepartureDate`/`requestedArrivalDate`, special requirements, notes) while `PENDING` using optimistic locking (`lastUpdatedAt`), preserving `PENDING` status without creating a `DRAFT` state or status history row. |
| **UC-10** | Cancel Booking | Customer, Logistics Manager | Allow Customer to cancel a `PENDING` Booking directly (reason >= 10 chars). For `APPROVED` Bookings not yet `IN_TRANSIT`/`COMPLETED`, Logistics Manager can execute negotiated cascade cancellation (B12) closing Transport, TransportPlan, RoutePlan, ComplianceDossier (`CLOSED`), DocumentRequest, Handover, unpaid Invoices, and releasing Vehicles (no refund on paid amounts). |
| **UC-11** | View Booking list | Customer, Logistics Manager | Allow Customer (own) and Logistics Manager (all) to view and filter the Booking list (`TS`/`RC` view assigned Bookings via Flow 3 UC-32). |
| **UC-12** | View Booking details | Customer, Logistics Manager | Allow Customer (own; cross-customer returns `404`) and Logistics Manager (all) to view full Booking details (`decimal(10,4)` coordinates, `YYYY-MM-DD` dates, horses, notes/requirements) and navigate to cross-flow tabs/actions when `APPROVED`. |
| **UC-13** | Approve Booking | Logistics Manager | Allow Logistics Manager to approve a `PENDING` Booking (with 1–9 horses) to `APPROVED`, recording `assigned_employee_id`, `approved_at`, `APPROVE` history, and automatically creating ONLY `Transport` (`TR-YYYYMMDD-XXXX`, status `CREATED`). `TransportPlan` is subsequently created manually by LM in UC-34. |
| **UC-14** | Reject Booking | Logistics Manager | Allow Logistics Manager to reject a `PENDING` Booking with a mandatory reason (>= 10 chars). Sets status to `REJECTED`, saves `rejection_reason` and logs `REJECT` in `BookingStatusHistory`. |
| **UC-15** | View BookingStatusHistory | Customer, Logistics Manager | Allow Customer (own; cross-customer returns `404`) and Logistics Manager (all) to view immutable status transitions (`SUBMIT`: `null -> PENDING`, `APPROVE`: `PENDING -> APPROVED`, `REJECT`: `PENDING -> REJECTED`, `CANCEL`: `PENDING/APPROVED -> CANCELLED`) in `BookingStatusHistory`. |

---

## Flow 2 - Compliance & Legal Dossier Management

### Use Case List

| ID | Use case | actor(s) | description |
|:---:|---|---|---|
| **UC-16** | Manage ComplianceRequirement catalog ** | Transport Specialist, Logistics Manager (Read) | Allow Transport Specialist to add, edit, deactivate, view, and soft-delete the catalog of ComplianceRequirement (legal regulations, quarantine, customs, and mandatory documents) by country, border gate, or category. Logistics Manager has read-only access. |
| **UC-17** | Manage DossierTemplate | Transport Specialist, Logistics Manager (Read) | Allow Transport Specialist to manage DossierTemplate corresponding to each transport scenario, pre-defining DossierTemplateItem entries (mandatory/optional, per-horse or trip-level). Logistics Manager has read-only access. |
| **UC-18** | Apply DossierTemplate to Booking/Transport | Transport Specialist | Allow Transport Specialist to select and apply a suitable DossierTemplate (or custom items) for an approved TransportPlan (`POST /transports/{transportId}/compliance-dossier`). Initializes `MAIN` ComplianceDossier in `DRAFT` (hidden from Customer until RP7 confirms RoutePlan and transitions dossier to `IN_PREPARATION`) and expands per-horse `DossierRequirement` items. |
| **UC-19** | Manage ComplianceDossier requirements | Transport Specialist | Allow Transport Specialist to add arising `DossierRequirement` items, edit unsubmitted requirements, waive non-applicable requirements (`WAIVED`), or soft-delete optional unsubmitted requirements directly on a `ComplianceDossier` (not on master `Route`). |
| **UC-20** | View ComplianceDossier of the Transport | Transport Specialist, Logistics Manager, Customer | Allow users to view the overall status of the `ComplianceDossier` (`MAIN` and `EXTRA` on `RETURN`), progress %, available/missing/pending/satisfied/rejected/waived requirements, and referenced `QuarantineProof`/`CustomsClearanceProof` summaries. Customer cannot see `DRAFT` dossiers and views own Bookings only. |
| **UC-21** | Upload ComplianceDocument / Medical records | Customer | Allow Customer to upload ComplianceDocument requested for each Horse or for the Transport, e.g., horse passport, health certificate, vaccination certificate, or ownership documents. Customer can provide additional info like DocumentVersion, issue date, expiration date, and issuing authority. |
| **UC-22** | Update or replace uploaded ComplianceDocument | Customer | Allow Customer to provide a new DocumentVersion when the old ComplianceDocument is incorrect, expired, invalid, or requested to be re-supplied. The system keeps old DocumentVersion to ensure DocumentReview traceability. |
| **UC-23** | Confirm valid ComplianceDocument | Transport Specialist | Allow Transport Specialist to confirm a ComplianceDocument is valid after full DocumentReview and meeting requirements. Once confirmed, the document is marked as complete in the Transport's ComplianceDossier checklist. |
| **UC-24** | DocumentRequest for revision / re-supply * | Transport Specialist | Allow Transport Specialist to send a DocumentRequest to Customer to re-supply an uploaded but invalid ComplianceDocument, such as being expired, missing signature, incorrect info, unclear file, or wrong subject. Transport Specialist must state the reason for Customer to know what to edit. |
| **UC-25** | DocumentRequest for missing ComplianceDocument * | Transport Specialist | Allow Transport Specialist to identify mandatory ComplianceDocument that Customer hasn't provided and send a DocumentRequest for supplement. The request may include the missing document list, deadline, and instructions for Customer. |
| **UC-26** | Record AuthoritySubmission ** | Transport Specialist | Allow Transport Specialist to record that the ComplianceDossier has been submitted to quarantine, customs, or external competent authorities via AuthoritySubmission. Can save submission date, reference code, receiving agency, and confirmation file. |
| **UC-27** | Update AuthoritySubmission review result *** | Transport Specialist | Allow Transport Specialist to update the official authority decision (`APPROVED`, `RETURNED`, `REJECTED`). `APPROVED` across all required authorities transitions the dossier to `APPROVED` (unlocking `Transport READY` / `PICKUP`); `RETURNED` sends the dossier back to `IN_PREPARATION` for resubmission; permanent `REJECTED` on a required authority transitions the dossier to `CLOSED`. |
| **UC-28a** | Submit BCP quarantine proof | Horse Escort, Driver | Allow Horse Escort or Driver to take a photo of BCP clearance sheet and flag holdback status (`isHoldback`) at quarantine station on mobile Responsive Web UI for immediate TS verification alert. |
| **UC-28b** | Verify & record quarantine result | Transport Specialist | Allow Transport Specialist to verify BCP clearance sheet, cross-check 100% Horse Microchip list, and record immutable quarantine result (`PASSED`, `PASSED_WITH_CONDITIONS`, `FAILED`, or `REJECT_PROOF`) in `QuarantineProof` on Web App without altering `ComplianceDossier.status` (sends URGENT alert to LM on `FAILED`). |
| **UC-29a** | Submit customs clearance proof | Driver | Allow Driver to take a photo of stamped customs declaration/ATA Carnet and flag held status (`isHeld`) at border on mobile Responsive Web UI for TS verification alert. |
| **UC-29b** | Verify & record customs clearance result | Transport Specialist | Allow Transport Specialist to verify customs document, cross-check MRN code and ATA Carnet expiry, and record immutable customs clearance result (`CLEARED`, `HELD`, `REJECTED`, or `REJECT_PROOF`) in `CustomsClearanceProof` on Web App without altering `ComplianceDossier.status` (sends URGENT alert to LM on finalized `REJECTED`). |
| **UC-30** | Track ComplianceDossier completion progress | Transport Specialist, Logistics Manager | Allow Transport Specialist and Logistics Manager to monitor the overall Completion progress of ComplianceDossier across multiple Transports, identifying trips missing ComplianceDocument, with rejected documents, approaching departure dates, or pending AuthoritySubmission review. |
| **UC-31** | View ComplianceDossier processing history | Transport Specialist, Logistics Manager | Allow viewing the entire DocumentReview history and status changes of the ComplianceDossier, including who uploaded, who checked, confirmation time, DocumentRequest, AuthoritySubmission, and review result updates. The goal is to ensure traceability and control of the processing. |

---

## Flow 3 - Route Planning & Vehicle Coordination

### Use Case List

| ID | Use case | actor(s) | description |
|:---:|---|---|---|
| **UC-32** | View approved Booking list | Fleet & Route Coordinator | View Bookings that have been approved by Logistics Manager and are eligible to start planning. Information may include Customer, BookingHorse list, departure Location, destination Location, desired departure date, special requests, and domestic/international transport type. |
| **UC-33** | Create Route | Fleet & Route Coordinator | Build an optimal Route, identifying rest Locations, quarantine stations, and refueling Locations for an approved Booking. |
| **UC-34** | Create TransportPlan | Logistics Manager | Create an overall TransportPlan based on an approved Booking. The TransportPlan synthesizes the RoutePlan, Vehicle, schedule, and expected arrival date; while determining a suitable transport method based on Horse quantity, Vehicle capacity, and readiness at the expected time. |
| **UC-35** | Edit TransportPlan | Logistics Manager | Change the overall TransportPlan created by the Manager. |
| **UC-36** | Assign Employee to EmployeeTransportPlan | Logistics Manager | Assign internal Employee (Logistics Manager, Transport Specialist, Fleet & Route Coordinator, Driver, Escort) to EmployeeTransportPlan to execute the Transport and each Route segment based on role, task, and time defined in the TransportPlan; track assignment status and Employee availability. |
| **UC-37** | Manage backup RoutePlan | Fleet & Route Coordinator | Fleet & Route Coordinator can create, view, update, or delete one or more backup RoutePlan for the main Route during planning. Backup RoutePlan is optional, can apply to the whole Route or a specific risky segment, and is used when the main Route cannot proceed. If no suitable backup or all are unfeasible during Transport, manual Route replacement will be handled. |
| **UC-38** | View RoutePlan | Fleet & Route Coordinator, Logistics Manager | View all information of the RoutePlan, including Route, Vehicle (RoutePlanRouteVehicle), Locations (stops), expected schedule, TransportProvider (airlines) if any, and assigned Employee in EmployeeTransportPlan. |
| **UC-39** | Update RoutePlan | Fleet & Route Coordinator | Edit RoutePlan info when it's unapproved, or rejected/requested for adjustment by Logistics Manager, or when Coordinator actively detects changes needed before departure, or when detecting an IncidentReport along the way. After updating, the system automatically requests Logistics Manager's re-approval. |
| **UC-40** | Cancel drafting RoutePlan | Fleet & Route Coordinator | Cancel an unapproved RoutePlan when created by mistake or no longer used. Canceling does not mean canceling the Booking or approved Transport. |
| **UC-41** | Manage TransportProvider | Logistics Manager | Manage external TransportProvider that the company can partner with, including airlines and outsourced road transport units, along with the service types provided. |
| **UC-42** | Select outsourced TransportProvider service | Logistics Manager | Select a suitable TransportProvider for TransportPlanProvider (segments not using internal Vehicle), based on Route, schedule, capacity, and ability to transport Horses. |
| **UC-43** | View specialized Vehicle | Fleet & Route Coordinator | Manage specialized Vehicle used to transport Horses like specialized trucks and aircraft holds. Managed info includes Vehicle type, capacity, and readiness status. |
| **UC-44** | Add specialized Vehicle | Fleet & Route Coordinator | Add a new Vehicle to the system for use in future Transports. |
| **UC-45** | Update Vehicle info | Fleet & Route Coordinator | Update info like capacity, license plate, Vehicle type, operational notes, or related technical info. |
| **UC-46** | Update Vehicle status | Fleet & Route Coordinator | Manually change Vehicle status among: ready, maintenance, temporarily suspended. Statuses "assigned" and "in transit" are automatically updated by the system, not manually here. |
| **UC-47** | Approve RoutePlan for a Booking before departure | Logistics Manager | Approve the RoutePlan created by the Coordinator for a Booking, or reject and request further adjustments before departure. |
| **UC-48** | Approve RoutePlan change for a Booking during Transport | Logistics Manager | Approve RoutePlan change (BACKUP/RETURN) proposed by RC or directly activated by LM. If RC assesses that BACKUP cannot resolve a serious incident, RC requests RETURN; LM approval activates RETURN with ComplianceDossier (EXTRA) under BR-048. If LM rejects, Driver/Escort receive Hold & Wait instructions following LM Note. LM can also directly activate RETURN independently upon alert. |

---

## Flow 4 - Status Update & Journey Log

### Use Case List

| ID | Use case | actor(s) | description |
|:---:|---|---|---|
| **UC-49a** | View journey progress - Back Office | Fleet & Route Coordinator, Logistics Manager, Transport Specialist | View comprehensive journey progress on Desktop with full 4 tabs (Overview, Route Leg Tracking & History, Horse Health, Real-time GPS Map), monitor emergency incident alerts, and dispatch vehicles. |
| **UC-49b** | View journey progress - Field Staff | Driver, Escort | View quick journey progress on mobile (Mobile-first, optimized 3 tabs, heavy GPS map hidden), check active leg, view companion personnel, direct call, and support offline cache. |
| **UC-49c** | Track transport journey progress - Customer | Customer | Track owned horse shipment journey on Customer Portal, view estimated time of arrival (ETA), milestone timeline progress, simplified route map, and general animal welfare status. Customer is strictly excluded from incident notifications and internal incident alert cards. |
| **UC-50** | [NOT USED] Update Route segment status | — | *(Deprecated / Unused)* Manual route segment status update and LegStatusHistory were removed. Journey progress is tracked dynamically via real-time 15s GPS streaming and HandoverRecord milestones; active leg is the Active RoutePlanRoute per BR-045, BR-046. |
| **UC-51** | Record HorseHealthLog | Escort | Record the condition of each Horse during the journey in the HorseHealthLog, including Stable, Anorexia, Stressed, or Affected by climate change. The system saves the recording time. |
| **UC-52** | Add notes and images of Horse condition | Escort | Add descriptions and actual images to the HorseHealthLog as evidence of the Horse's condition at the time of inspection. |
| **UC-53** | Track real-time Location | Driver, Fleet & Route Coordinator, Logistics Manager, Customer | Record and display the current Location of the Transport based on GPS coordinates shared from the Driver's mobile device (via Web Responsive) when real-time tracking is enabled (no hardware IoT sensors used). |
| **UC-54** | View Horse status | Escort, Fleet & Route Coordinator, Logistics Manager, Customer | View the health status of each Horse on the journey (HorseHealthLog), the recorder, and recording time. |

---

## Flow 5 - Incident & Emergency Route Adjustment

### Use Case List

| ID | Use case | actor(s) | description |
|:---:|---|---|---|
| **UC-55** | Report Vehicle / Traffic Incident | Driver, Escort | Driver or Escort reports vehicle or traffic incidents; incident status (DB v9: REPORTED -> PENDING -> RESOLVED/CANCELLED; UI: In Progress) moves to PENDING automatically and is closed or cancelled by LM. Every severity (including LOW and MEDIUM) generates notifications to LM, and to the RC and TS assigned to the transport plan. Customer receives a sanitized notification only for HIGH+ incidents and can open a read-only detail view (costs, action buttons and phone numbers hidden). Driver or Escort can mark RESOLVED on-site for zero-cost fixes or self-cancel mistaken reports when REPORTED without cost; severity can be raised (LM, RC, DRV, ESC) or lowered (LM only). Vehicle is only locked to OUT_OF_SERVICE when LM approves replacement cost. |
| **UC-56** | Report Emergency Horse Health Incident | Escort, Driver | Escort or Driver reports horse health incidents (initial vitals immutable for audit); incident status (DB v9: REPORTED -> PENDING -> RESOLVED/CANCELLED; UI: In Progress) moves to PENDING automatically and is closed or cancelled by LM. Every severity (including LOW and MEDIUM) generates notifications to LM, and to the RC and TS assigned to the transport plan. Customer receives a sanitized notification only for HIGH+ incidents and can open a read-only detail view (costs, action buttons and phone numbers hidden). Escort or Driver can mark RESOLVED on-site for zero-cost fixes or self-cancel mistaken reports when REPORTED without cost; severity can be raised (LM, RC, DRV, ESC) or lowered (LM only). |
| **UC-57** | Receive Emergency Alert Notification | Logistics Manager, Fleet & Route Coordinator, Transport Specialist, Driver, Escort | Internal operational roles receive real-time incident alerts via Web/Push Notifications at every severity level (including LOW). Customer receives only a sanitized notification for HIGH+ incidents (read-only detail view, costs, action buttons and phone numbers hidden) and no internal technical notifications. Assigned TS also receives alerts. Driver and Escort receive Hold & Wait directive notifications containing LM Note when RETURN is not approved. |
| **UC-58** | Manual Route Decision during Incident (BACKUP / RETURN) | Fleet & Route Coordinator, Logistics Manager | Coordinator proposes BACKUP or RETURN route when incident occurs. If BACKUP is unviable, RC requests RETURN; LM approval activates RETURN (generating EXTRA dossier per BR-048), while LM rejection sends Hold & Wait notification instructing Driver/Escort to follow LM Note. LM can also independently activate RETURN directly upon receiving incident alerts. |
| **UC-59** | Create EmergencyCostRequest | Fleet & Route Coordinator, Driver, Escort | Submit an EmergencyCostRequest for on-site emergency needs (Driver) or route changes (Coordinator) linked to an IncidentReport for Logistics Manager approval. |
| **UC-60** | Confirm Emergency Cost Settlement & Incident Resolution | Logistics Manager, Driver, Escort | LM confirms all emergency costs are settled and closes incident (status = RESOLVED). Additionally, Driver and Escort are authorized to mark incident as RESOLVED on-site directly if resolved with zero additional cost (emergency_settlement_required = false) without waiting for upper management approval. |
| **UC-61-a** | Approve or Reject Emergency Cost Request | Logistics Manager | Make a CostApprovalDecision (APPROVED / REJECTED) for an EmergencyCostRequest, establishing the official approved amount for financial reporting. Approving REPLACEMENT_VEHICLE cost automatically locks damaged vehicle to OUT_OF_SERVICE and activates vehicle replacement workflow for RC in UC-61-b. |
| **UC-61-b** | Mid-trip Vehicle Change During Incident | Fleet & Route Coordinator | When a vehicle breaks down and LM has approved REPLACEMENT_VEHICLE cost, Route Coordinator changes vehicles for the active and future legs on the ACTIVE Route Plan via RP8 API. System automatically propagates replacement to downstream legs (including BACKUP/RETURN). |

---

## Flow 6 - Handover, Claim, Finance & Management Reporting

### Use Case List

| ID | Use case | actor(s) | description |
|:---:|---|---|---|
| **UC-62** | Process Route Leg HandoverRecord | Driver, Escort, Customer | Record HandoverRecord, signatures, Horse condition, documents, and equipment across pickup, intermediate segment transfers (Transfer/Border/Carrier), and final delivery. |
| **UC-63** | Submit Claim upon receiving | Customer | Customer submits a Claim if they discover the Horse is injured, severely stressed, or deviates from the commitment upon HandoverRecord. |
| **UC-64** | Process ClaimResolution | Logistics Manager | Receive, verify, and respond/resolve the Claim or compensation request from the Customer via ClaimResolution. |
| **UC-65** | Send automated completion Notification | System | Automatically send Email and system Notification (AccountNotification) informing the Transport is complete and the Horse arrived safely to Customer and internal Employee. |
| **UC-66** | Manage actual revenue and expenditure summary | System, Logistics Manager | The system synthesizes the costs of a completed Booking: freight by Route, fee by Horse quantity, ComplianceDossier/quarantine fee, and approved EmergencyCostRequest. The result is a list of proposed InvoiceItem to create an Invoice. |
| **UC-67** | Create Invoice | Logistics Manager | Logistics Manager directly items and creates Invoices for Customer across multiple types (Quotation, Deposit, Final, Supplementary, Credit Note). Automatically offsets paid deposit into Final Invoice; enforces that Final Invoice must be paid before creating claim/compensation invoice. |
| **UC-68** | Issue Invoice to Customer | Logistics Manager | Change the Invoice status from "Draft" to "Issued", lock the Invoice content, and send a Notification to the Customer. The system records the issuer and issuing time. |
| **UC-69** | View Invoice list / details | Customer, Logistics Manager | Allow viewing Invoice along with each InvoiceItem, total amount due, and due date. Customer can only view Invoice belonging to their Booking; Logistics Manager views all. |
| **UC-70** | Record Receipt / payment | Logistics Manager | Allow Logistics Manager to record Customer's payment (amount, method, time, matching transaction code). The system updates and automatically changes the Invoice status to "Paid" (InvoiceStatusHistory), while generating a corresponding Receipt sent to Customer. |
| **UC-71** | Adjust / Cancel Invoice | Logistics Manager | Allow canceling an incorrectly created Invoice before any Receipt is generated, or adjusting when there are discrepancies. Entering a reason is mandatory. The system logs the actor and time in InvoiceStatusHistory. |
| **UC-72** | View InvoiceStatusHistory | Customer, Logistics Manager | View the entire status progression of an Invoice along with the actor and time, ensuring FinancialReport traceability. |
| **UC-73** | View On-Time Delivery report (FinancialReport) | Logistics Manager | View statistical report on the rate of Transports completed within the committed time. |
| **UC-74** | View Incident & Claim frequency report | Logistics Manager | View statistics on the number, types, and cost of incidents during Transports, along with the percentage of transports with claims (% Claim Rate). |
| **UC-75** | View transit time & delay benchmark report | Logistics Manager | View comparison between actual and estimated duration ratio, and average delay in days (including negative values for early arrivals) by Route. |
| **UC-77** | View Transport history | Logistics Manager | To ensure the safety of Horses participating in races and comply with legal ComplianceRequirement, this function allows storing and exporting all related info: time, TransportProvider/Employee, Route, HorseHealthLog at that time, and related ComplianceDocument. (Reason: To ensure compensation liability and legal transparency in case of incidents when transporting high-value Horses abroad).


---

## Flow 7 - AI Assistant & Training Plan Suggestion (Gemini Assistant)

### Use Case List

| ID | Use case | actor(s) | description |
|:---:|---|---|---|
| **AI-001** | AI Assistant and Training Plan Suggestion | Member, Coach, Receptionist | Integrate Gemini Assistant for members, coaches, and receptionists to query schedules, classes, courts, member profiles, attendance, and support requests; prepare up to 3 action cards for user confirmation without direct mutations; and assist coaches in generating structured training plan drafts from class/student progress data while maintaining strict PII protection and human-in-the-loop validation. |

---
