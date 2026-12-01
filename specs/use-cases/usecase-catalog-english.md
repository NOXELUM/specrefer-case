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

*(Note: **Logged-in User** is the parent actor of 6 specific roles: Customer, Logistics Manager, Transport Specialist, Fleet & Route Coordinator, Vehicle Driver, and Escort).*

---

## Flow 1 - Account and Booking Management

### Use Case List

| ID | Use case | actor(s) | description |
|:---:|---|---|---|
| **UC-01** | Register Customer Account | Guest | Allow external users (Horse owners, Clubs) to provide information (Name, Email, Password, Club Name) to create a new Account. The system checks for duplicates, sends a verification code/link via Email and initializes a Customer profile in the system. (Note: Internal Employee cannot register themselves but will be granted an Account). |
| **UC-02** | Login and Authorization | Guest, Logged-in User | Allow users to enter credentials (Email and Password). The system verifies the data, issues a session (RefreshToken) and navigates to the interface corresponding to the user's role (Customer, Logistics Manager, Transport Specialist, Fleet & Route Coordinator, Vehicle Driver, Escort...). |
| **UC-03** | Forgot / Recover Password | Guest | Allow users to request access recovery when forgetting their password. Users enter their Email, the system sends a verification code or recovery link via Email. Upon successful verification, users can set a new password for their Account. |
| **UC-04** | Change Password | Logged-in User | Allow users in an active session to change their Account password to increase security. Users must enter the correct old password and confirm the new password. |
| **UC-05-a** | Update Profile | Logged-in User | Allow users to view and edit basic personal information in their Account. If Email is changed, the system requires verification before saving. |
| **UC-05-b** | Manage User Accounts | Logistics Manager, Manager | Allow Logistics Manager (LM) and Managers to view and edit employee and customer accounts. LM has full rights, including changing account status (Active/Disable). |
| **UC-06** | Logout | Logged-in User | Allow users to actively terminate the current session. The system deletes the RefreshToken, revokes access, and navigates the user back to the Login screen. |
| **UC-07** | Create new Booking | Customer | Allow Customer to initiate a new Booking for Horse transport. Customer must enter full information: departure Location, destination Location, and desired departure time. The system creates a Booking code, sets the default status to "Pending Approval" and automatically records the creation time. |
| **UC-08-a** | Manage Owned Racehorses | Customer | Allow Customer to manage (add, view, edit, delete) the list of owned racehorse profiles for reuse in Bookings. |
| **UC-08-b** | Manage Booking Racehorses & Special Requirements | Customer | Allow Customer to select horses from the saved list to add to a Booking and set special requests for each horse or the entire trip. The system automatically calculates the total number of horses. |
| **UC-09** | Update Booking information | Customer | Allow Customer to change Booking information (departure Location, destination Location, time, BookingHorse list, special requests) provided the Booking is still in "Pending Approval" status. The system will record the edit time and update the latest data version. |
| **UC-10** | Cancel Booking | Customer | Allow Customer to actively cancel a Booking before the system processes it. Customer must enter a cancellation reason. The system will change the status to "Canceled", record the reason and action time in the BookingStatusHistory. |
| **UC-11** | View Booking list | Customer, Logistics Manager | Allow users to view the list of Bookings with basic information. Customer can only view Bookings created by themselves. Logistics Manager can view the entire Booking list on the system for sorting, tracking, and processing. |
| **UC-12** | View Booking details | Customer, Logistics Manager | Allow users to retrieve all detailed information of a specific Booking. Displayed data may include: Customer information, desired schedule, total number of Horses, details of each BookingHorse, special requests, current status, and approver (if any). |
| **UC-13** | Approve Booking | Logistics Manager | Allow Logistics Manager to check the feasibility of the Booking and proceed with approval. Upon action, the system changes the Booking status from "Pending Approval" to "Approved", while saving the approver's identifier and approval time in BookingStatusHistory. |
| **UC-14** | Reject Booking | Logistics Manager | Allow Logistics Manager to refuse receiving a Booking if it does not meet requirements. Logistics Manager must enter a rejection reason as feedback. The Booking status changes to "Rejected", the system records the actor's info, specific reason, and action time in BookingStatusHistory. |
| **UC-15** | View BookingStatusHistory | Customer, Logistics Manager | Allow viewing and tracking the entire status progression of a Booking (Created -> Pending Approval -> Approved). The system records and displays details of each status change milestone in BookingStatusHistory including: change time, performed action, and actor, ensuring clear data traceability. |

---

## Flow 2 - Compliance & Legal Dossier Management

### Use Case List

| ID | Use case | actor(s) | description |
|:---:|---|---|---|
| **UC-16** | Manage ComplianceRequirement catalog ** | Transport Specialist | Allow managing the catalog of ComplianceRequirement (legal regulations, quarantine, customs, and mandatory documents) by country, border gate, or Route. Transport Specialist can add, edit, view, and delete catalogs. |
| **UC-17** | Manage DossierTemplate | Transport Specialist | Allow Transport Specialist to manage DossierTemplate corresponding to each transport scenario, pre-defining the mandatory DossierTemplateItem. For example, a domestic template includes quarantine and origin certificates; a cross-border template includes horse passport, quarantine, customs, and origin certificates. Transport Specialist can create, view, update, activate/deactivate, and delete DossierTemplate. |
| **UC-18** | Apply DossierTemplate to Booking/Transport | Transport Specialist | Allow Transport Specialist to select and apply a suitable DossierTemplate for the Transport. The system automatically creates a DossierRequirement list for the Transport based on the selected template and marks the DossierTemplateItem as mandatory. |
| **UC-19** | Manage ComplianceDossier of the Route | Transport Specialist / System | Allow Transport Specialist to manage ComplianceRequirement applied to each Route. The system saves specific document requirements of the Route to automatically add to the ComplianceDossier when a TransportPlan uses that Route. Transport Specialist can add arising documents, specific requirements of the trip, edit or delete documents not in the mandatory template. |
| **UC-20** | View ComplianceDossier of the Transport | Transport Specialist, Logistics Manager, Customer | Allow users to view the overall status of the ComplianceDossier, including available ComplianceDocument, missing ones, pending DocumentReview, requiring supplement, confirmed ones, and approval status from authorities. Detailed viewing rights are restricted by actor. |
| **UC-21** | Upload ComplianceDocument / Medical records | Customer | Allow Customer to upload ComplianceDocument requested for each Horse or for the Transport, e.g., horse passport, health certificate, vaccination certificate, or ownership documents. Customer can provide additional info like DocumentVersion, issue date, expiration date, and issuing authority. |
| **UC-22** | Update or replace uploaded ComplianceDocument | Customer | Allow Customer to provide a new DocumentVersion when the old ComplianceDocument is incorrect, expired, invalid, or requested to be re-supplied. The system keeps old DocumentVersion to ensure DocumentReview traceability. |
| **UC-23** | Confirm valid ComplianceDocument | Transport Specialist | Allow Transport Specialist to confirm a ComplianceDocument is valid after full DocumentReview and meeting requirements. Once confirmed, the document is marked as complete in the Transport's ComplianceDossier checklist. |
| **UC-24** | DocumentRequest for revision / re-supply * | Transport Specialist | Allow Transport Specialist to send a DocumentRequest to Customer to re-supply an uploaded but invalid ComplianceDocument, such as being expired, missing signature, incorrect info, unclear file, or wrong subject. Transport Specialist must state the reason for Customer to know what to edit. |
| **UC-25** | DocumentRequest for missing ComplianceDocument * | Transport Specialist | Allow Transport Specialist to identify mandatory ComplianceDocument that Customer hasn't provided and send a DocumentRequest for supplement. The request may include the missing document list, deadline, and instructions for Customer. |
| **UC-26** | Record AuthoritySubmission ** | Transport Specialist | Allow Transport Specialist to record that the ComplianceDossier has been submitted to quarantine, customs, or external competent authorities via AuthoritySubmission. Can save submission date, reference code, receiving agency, and confirmation file. |
| **UC-27** | Update AuthoritySubmission review result *** | Transport Specialist | Allow Transport Specialist to update the review status of the AuthoritySubmission, e.g., submitted, under review, approved, or rejected. If rejected, the system saves the reason and requested edits to continue processing. |
| **UC-28a** | Submit BCP quarantine proof | Horse Escort, Driver | Allow Horse Escort or Driver to take a photo of BCP clearance sheet and select preliminary result at quarantine station on Mobile App for immediate verification alert. |
| **UC-28b** | Verify & record quarantine result | Transport Specialist | Allow Transport Specialist to verify BCP clearance sheet, cross-check Microchip list, and record immutable quarantine result into ComplianceDossier on Web App. |
| **UC-29a** | Submit customs clearance proof | Vehicle Driver | Allow Vehicle Driver to take a photo of stamped customs declaration/ATA Carnet and select preliminary status at border on mobile responsive UI for verification alert. |
| **UC-29b** | Verify & record customs clearance result | Transport Specialist | Allow Transport Specialist to verify customs document, cross-check MRN code, and record immutable customs clearance result into ComplianceDossier on Web App. |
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
| **UC-36** | Assign Employee to EmployeeTransportPlan | Logistics Manager | Assign internal Employee (Logistics Manager, Transport Specialist, Fleet & Route Coordinator, Vehicle Driver, Escort) to EmployeeTransportPlan to execute the Transport and each Route segment based on role, task, and time defined in the TransportPlan; track assignment status and Employee availability. |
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
| **UC-49b** | View journey progress - Field Staff | Vehicle Driver, Escort | View quick journey progress on mobile (Mobile-first, optimized 3 tabs, heavy GPS map hidden), check active leg, view companion personnel, direct call, and support offline cache. |
| **UC-49c** | Track transport journey progress - Customer | Customer | Track owned horse shipment journey on Customer Portal, view estimated time of arrival (ETA), milestone timeline progress, simplified route map, and general animal welfare status. Customer is strictly excluded from incident notifications and internal incident alert cards. |
| **UC-50** | Update Route segment status | Vehicle Driver | Update the status of each Route segment to Departed, Arrived at Location, Cleared customs, or Delivered. The system records the time and the updater. |
| **UC-51** | Record HorseHealthLog | Escort | Record the condition of each Horse during the journey in the HorseHealthLog, including Stable, Anorexia, Stressed, or Affected by climate change. The system saves the recording time. |
| **UC-52** | Add notes and images of Horse condition | Escort | Add descriptions and actual images to the HorseHealthLog as evidence of the Horse's condition at the time of inspection. |
| **UC-53** | Track real-time Location | Vehicle Driver, Fleet & Route Coordinator, Logistics Manager, Customer | Record and display the current Location of the Transport based on GPS coordinates shared from the Vehicle Driver's mobile device (via Web Responsive) when real-time tracking is enabled (no hardware IoT sensors used). |
| **UC-54** | View Horse status | Escort, Fleet & Route Coordinator, Logistics Manager, Customer | View the health status of each Horse on the journey (HorseHealthLog), the recorder, and recording time. |

---

## Flow 5 - Incident & Emergency Route Adjustment

### Use Case List

| ID | Use case | actor(s) | description |
|:---:|---|---|---|
| **UC-55** | Report Vehicle / Traffic Incident | Vehicle Driver, Escort | Driver or Escort reports vehicle or traffic incidents; incident status (DB v9: REPORTED -> PENDING -> RESOLVED/CANCELLED; UI: In Progress) moves to PENDING automatically and is closed or cancelled by LM. Every severity (including LOW and MEDIUM) generates notifications to LM, and to the RC and TS assigned to the transport plan. Customer receives a sanitized notification only for HIGH+ incidents and can open a read-only detail view (costs, action buttons and phone numbers hidden). Driver or Escort can mark RESOLVED on-site for zero-cost fixes or self-cancel mistaken reports when REPORTED without cost; severity can be raised (LM, RC, DRV, ESC) or lowered (LM only). Vehicle is only locked to OUT_OF_SERVICE when LM approves replacement cost. |
| **UC-56** | Report Emergency Horse Health Incident | Escort, Vehicle Driver | Escort or Driver reports horse health incidents (initial vitals immutable for audit); incident status (DB v9: REPORTED -> PENDING -> RESOLVED/CANCELLED; UI: In Progress) moves to PENDING automatically and is closed or cancelled by LM. Every severity (including LOW and MEDIUM) generates notifications to LM, and to the RC and TS assigned to the transport plan. Customer receives a sanitized notification only for HIGH+ incidents and can open a read-only detail view (costs, action buttons and phone numbers hidden). Escort or Driver can mark RESOLVED on-site for zero-cost fixes or self-cancel mistaken reports when REPORTED without cost; severity can be raised (LM, RC, DRV, ESC) or lowered (LM only). |
| **UC-57** | Receive Emergency Alert Notification | Logistics Manager, Fleet & Route Coordinator, Transport Specialist, Vehicle Driver, Escort | Internal operational roles receive real-time incident alerts via Web/Push Notifications at every severity level (including LOW). Customer receives only a sanitized notification for HIGH+ incidents (read-only detail view, costs, action buttons and phone numbers hidden) and no internal technical notifications. Assigned TS also receives alerts. Driver and Escort receive Hold & Wait directive notifications containing LM Note when RETURN is not approved. |
| **UC-58** | Manual Route Decision during Incident (BACKUP / RETURN) | Fleet & Route Coordinator, Logistics Manager | Coordinator proposes BACKUP or RETURN route when incident occurs. If BACKUP is unviable, RC requests RETURN; LM approval activates RETURN (generating EXTRA dossier per BR-048), while LM rejection sends Hold & Wait notification instructing Driver/Escort to follow LM Note. LM can also independently activate RETURN directly upon receiving incident alerts. |
| **UC-59** | Create EmergencyCostRequest | Fleet & Route Coordinator, Vehicle Driver, Escort | Submit an EmergencyCostRequest for on-site emergency needs (Driver) or route changes (Coordinator) linked to an IncidentReport for Logistics Manager approval. |
| **UC-60** | Confirm Emergency Cost Settlement & Incident Resolution | Logistics Manager, Vehicle Driver, Escort | LM confirms all emergency costs are settled and closes incident (status = RESOLVED). Additionally, Driver and Escort are authorized to mark incident as RESOLVED on-site directly if resolved with zero additional cost (emergency_settlement_required = false) without waiting for upper management approval. |
| **UC-61-a** | Approve or Reject Emergency Cost Request | Logistics Manager | Make a CostApprovalDecision (APPROVED / REJECTED) for an EmergencyCostRequest, establishing the official approved amount for financial reporting. Approving REPLACEMENT_VEHICLE cost automatically locks damaged vehicle to OUT_OF_SERVICE and activates vehicle replacement workflow for RC in UC-61-b. |
| **UC-61-b** | Mid-trip Vehicle Change During Incident | Fleet & Route Coordinator | When a vehicle breaks down and LM has approved REPLACEMENT_VEHICLE cost, Route Coordinator changes vehicles for the active and future legs on the ACTIVE Route Plan via RP8 API. System automatically propagates replacement to downstream legs (including BACKUP/RETURN). |

---

## Flow 6 - Handover, Claim, Finance & Management Reporting

### Use Case List

| ID | Use case | actor(s) | description |
|:---:|---|---|---|
| **UC-62** | Process Route Leg HandoverRecord | Vehicle Driver, Escort, Customer | Record HandoverRecord, signatures, Horse condition, documents, and equipment across pickup, intermediate segment transfers (Transfer/Border/Carrier), and final delivery. |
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
