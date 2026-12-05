# Spec Index
<!-- specrefer-index v1 | indexed_commit: ce449b8fa1ab2c19bdb15252c0d7fa5a3aded245 | files: 242 -->

| Path | IDs | Role |
|---|---|---|
| specs/00-overview/entities.md | OV-03 | Entity overview: identifies domain and supporting tables; open when locating the main data concepts. |
| specs/00-overview/memo.md | OV-04 | Cross-flow memo: records shared constraints and operational notes; open when a workflow spans multiple flows. |
| specs/00-overview/overall.md | OV-01 | System overview: defines actors, business workflows, and scope; open when orienting a feature or requirement. |
| specs/00-overview/personas.md | OV-02 | Persona report: describes user groups and responsibilities; open when designing role-specific behavior. |
| specs/api/flow1/API-F1-HOA-DON-THANH-TOAN.md | IV1, IV2, IV3, IV4, IV5, IV6, IV7, IV8, IV11, IV12 | API contract: invoice drafting, issuing, retrieval, and SePay payments; open when implementing Flow 1 billing endpoints. |
| specs/api/flow1/API-F1-NGUA-CUA-KHACH-HANG.md | H1, H2, H3, H4, H5 | API contract: customer horse CRUD endpoints; open when implementing Flow 1 horse management requests or responses. |
| specs/api/flow1/API-F1-TAI-KHOAN.md | A1, A1b, A2, A3, A4, A5, A6, A7, A8, A9, A10a, A10b, A11, A12, A13, A14, A15, A16 | API contract: auth, OTP, password, profile, and staff account endpoints; open when implementing Flow 1 account flows. |
| specs/api/flow1/API-F1-YEU-CAU-VAN-CHUYEN.md | B1, B2, B3, B4, B5, B6, B7, B8, B9, B10, B11, B12 | API contract: booking submission, updates, approval, rejection, and history endpoints; open when implementing Flow 1 booking APIs. |
| specs/api/flow2/API-F2-DANH-MUC-COMPLIANCEREQUIREMENT.md | C1, C2, C3, C4, C5, C6 | API contract: compliance requirement catalog endpoints; open when implementing Flow 2 regulatory catalog management. |
| specs/api/flow2/API-F2-DASHBOARD-THEO-DOI-TIEN-DO.md | K1, K2 | API contract: dossier completion dashboard endpoints; open when implementing Flow 2 compliance progress views. |
| specs/api/flow2/API-F2-DOSSIERTEMPLATE.md | T1, T2, T3, T4, T5, T6 | API contract: dossier template CRUD endpoints; open when implementing Flow 2 template administration. |
| specs/api/flow2/API-F2-KHOI-TAO-COMPLIANCEDOSSIER-TU-TEMPLATE.md | D1, D2 | API contract: initializing a booking compliance dossier from templates; open when implementing Flow 2 dossier creation. |
| specs/api/flow2/API-F2-KIEM-DICH-BCP.md | Q1, Q1b, Q2, Q3 | API contract: BCP quarantine proof submission and verification endpoints; open when implementing Flow 2 border quarantine APIs. |
| specs/api/flow2/API-F2-LICH-SU-KIEM-TOAN.md | K3 | API contract: compliance dossier audit history endpoint; open when implementing Flow 2 audit trail queries. |
| specs/api/flow2/API-F2-NHAC-NOP-BO-SUNG.md | V5 | API contract: missing-document reminder endpoint; open when implementing Flow 2 customer follow-up notifications. |
| specs/api/flow2/API-F2-NOP-CAP-NHAT-COMPLIANCEDOCUMENT.md | U1, U2, U2b, U3, U4 | API contract: uploading and replacing compliance documents; open when implementing Flow 2 customer document submission. |
| specs/api/flow2/API-F2-NOP-CAP-NHAT-KET-QUA-CO-QUAN-CHUC-NANG.md | S1, S2, S3 | API contract: recording authority submissions and review outcomes; open when implementing Flow 2 external submission APIs. |
| specs/api/flow2/API-F2-QUAN-LY-DOSSIERREQUIREMENT-TRONG-CDOS.md | D3, D4, D5, D6 | API contract: managing requirements inside a compliance dossier; open when implementing Flow 2 trip requirement APIs. |
| specs/api/flow2/API-F2-THAM-DINH-GIAY-TO.md | V1, V2, V4 | API contract: document review and revision request endpoints; open when implementing Flow 2 specialist verification. |
| specs/api/flow2/API-F2-THONG-QUAN-HAI-QUAN.md | X1, X2, X3, X4 | API contract: customs clearance proof submission and review endpoints; open when implementing Flow 2 customs APIs. |
| specs/api/flow2/API-F2-XEM-COMPLIANCEDOSSIER.md | D7, D8 | API contract: retrieving compliance dossier details and lists; open when implementing Flow 2 dossier read views. |
| specs/api/flow3/API-F3-BOOKING-DA-DUYET.md | AB1, AB2 | API contract: listing and viewing approved bookings for dispatch; open when implementing Flow 3 intake endpoints. |
| specs/api/flow3/API-F3-CHUYEN-LO-TRINH-CHI-PHI-KHAN-CAP-KHI-CO-SU-CO.md | RT1, RT2, RT3, CO1, CO2, CO3, CO4, CO5 | API contract: incident rerouting and emergency cost approval endpoints; open when implementing Flow 3 incident response APIs. |
| specs/api/flow3/API-F3-LOCATION-ROUTE-MASTER-MAP.md | LOC1, LOC2, LOC3, LOC4, LOC5, ROT1, ROT2, ROT3, ROT4, ROT5 | API contract: master locations, routes, and map lookup endpoints; open when implementing Flow 3 master-data APIs. |
| specs/api/flow3/API-F3-PHAN-CONG-NHAN-SU.md | PS6, PS1, PS5, PS2, PS3, PS4 | API contract: two-phase personnel assignment endpoints; open when implementing Flow 3 crew scheduling. |
| specs/api/flow3/API-F3-ROUTE-PLAN.md | RP1, RP2, RP3, RP4, RP5, RP6, RP8 | API contract: route plan lifecycle and vehicle swap endpoints; open when implementing Flow 3 route planning. |
| specs/api/flow3/API-F3-THAY-DOI-LO-TRINH-KHAN-CAP.md | EC1, EC2, EC3, EC4 | API contract: mid-transit emergency route change endpoints; open when implementing Flow 3 reroute approvals. |
| specs/api/flow3/API-F3-TRANSPORT-PLAN.md | TP1, TP2, TP3, TP4 | API contract: overall transport plan creation and editing endpoints; open when implementing Flow 3 trip planning. |
| specs/api/flow3/API-F3-TRANSPORT-PROVIDER-THUE-NGOAI.md | PV1, PV2, PV3, PV4, PV5, PV6, OS1 | API contract: transport provider catalog and outsourcing endpoints; open when implementing Flow 3 provider APIs. |
| specs/api/flow3/API-F3-VEHICLE.md | VH1, VH2, VH3, VH4, VH5 | API contract: specialized fleet vehicle management endpoints; open when implementing Flow 3 vehicle APIs. |
| specs/api/flow3/API-F3-XAC-NHAN-PHAP-LY-CUA-TS.md | RP7 | API contract: specialist legal feasibility confirmation endpoint; open when implementing Flow 3 route-plan legal sign-off. |
| specs/api/flow4/API-F4-BAO-CAO-XU-LY-SU-CO.md | IN1, IN2, IN3, IN4, IN5, IN6, IN12, IN7, IN8, IN9, IN10, IN11 | API contract: incident reporting, alerts, resolution, and cost settlement endpoints; open when implementing Flow 4 incident APIs. |
| specs/api/flow4/API-F4-BIEN-BAN-BAN-GIAO-CHANG.md | HO1, HO2, HO3, HO4, HO5, HO6, HO7, EP1 | API contract: leg handover record endpoints; open when implementing Flow 4 pickup and delivery handovers. |
| specs/api/flow4/API-F4-GHI-NHAT-KY-SUC-KHOE-ANH.md | HL1, HL2, HL3 | API contract: horse health logging and photo upload endpoints; open when implementing Flow 4 field checkups. |
| specs/api/flow4/API-F4-THEO-DOI-VI-TRI-GPS.md | GP1, GP2, GP3 | API contract: live GPS tracking ingestion and query endpoints; open when implementing Flow 4 location tracking. |
| specs/api/flow4/API-F4-XEM-SUC-KHOE-NGUA.md | HH1, HH2, HH3 | API contract: viewing horse health status and history; open when implementing Flow 4 health monitoring views. |
| specs/api/flow4/API-F4-XEM-TIEN-DO-HANH-TRINH.md | OT1, OT2, OT3, OT4 | API contract: viewing active journey progress endpoints; open when implementing Flow 4 trip tracking views. |
| specs/business-rules/BR-001.md | BR-001 | Business rule: customer Google OAuth and email/OTP registration, login, and CUS-CODE generation; open when implementing customer auth. |
| specs/business-rules/BR-002.md | BR-002 | Business rule: internal employee provisioning by manager and EMP-CODE assignment; open when implementing staff account creation. |
| specs/business-rules/BR-003.md | BR-003 | Business rule: role-based access control across system actors; open when enforcing endpoint or UI permissions. |
| specs/business-rules/BR-004.md | BR-004 | Business rule: responsive web application platform constraint; open when checking supported client platforms. |
| specs/business-rules/BR-005.md | BR-005 | Business rule: 27 EU plus UK geographic scope and English UI policy; open when validating locations or localization. |
| specs/business-rules/BR-006.md | BR-006 | Business rule: temporary account lockout after repeated failed logins; open when implementing login throttling. |
| specs/business-rules/BR-007.md | BR-007 | Business rule: generic login error messages hiding failure cause; open when implementing auth error responses. |
| specs/business-rules/BR-008.md | BR-008 | Business rule: active account status check on login; open when validating account eligibility during authentication. |
| specs/business-rules/BR-009.md | BR-009 | Business rule: password recovery using 6-digit OTP stored in Redis; open when implementing forgot-password flows. |
| specs/business-rules/BR-010.md | BR-010 | Business rule: OTP request rate limiting to prevent spam; open when enforcing OTP cooldowns and caps. |
| specs/business-rules/BR-011.md | BR-011 | Business rule: password strength and current-password verification rules; open when validating password changes. |
| specs/business-rules/BR-012.md | BR-012 | Business rule: read-only identity fields in user profiles; open when handling profile update payloads. |
| specs/business-rules/BR-013.md | BR-013 | Business rule: avatar image format and file size limits; open when validating profile or horse avatar uploads. |
| specs/business-rules/BR-014.md | BR-014 | Business rule: logout session revocation and client token wipe; open when implementing sign-out handling. |
| specs/business-rules/BR-015.md | BR-015 | Business rule: preventing browser back-button access after logout; open when configuring auth cache headers. |
| specs/business-rules/BR-016.md | BR-016 | Business rule: auto-generated codes and booking status lifecycle; open when generating IDs or transitioning booking statuses. |
| specs/business-rules/BR-017.md | BR-017 | Business rule: minimum departure lead time from booking creation; open when validating requested pickup dates. |
| specs/business-rules/BR-018.md | BR-018 | Business rule: origin, destination, and Geoapify coordinate constraints; open when validating booking or route locations. |
| specs/business-rules/BR-019.md | BR-019 | Business rule: horse passport and microchip format and uniqueness rules; open when validating horse registration. |
| specs/business-rules/BR-020.md | BR-020 | Business rule: editing pending bookings without status reset and post-approval locks; open when updating bookings. |
| specs/business-rules/BR-021.md | BR-021 | Business rule: customer booking cancellation conditions and reason requirements; open when implementing booking cancel. |
| specs/business-rules/BR-022.md | BR-022 | Business rule: manager booking approval permissions and preconditions; open when implementing booking approval. |
| specs/business-rules/BR-023.md | BR-023 | Business rule: manager booking rejection conditions and mandatory reasons; open when implementing booking rejection. |
| specs/business-rules/BR-024.md | BR-024 | Business rule: customer booking data isolation and access scoping; open when enforcing multi-tenant booking queries. |
| specs/business-rules/BR-025.md | BR-025 | Business rule: immutable append-only booking status history logging; open when recording booking state transitions. |
| specs/business-rules/BR-030.md | BR-030 | Business rule: minimum advance lead time policy before departure; open when validating scheduled booking lead times. |
| specs/business-rules/BR-031.md | BR-031 | Business rule: customer edit and cancel rules for pending versus approved bookings; open when handling booking changes. |
| specs/business-rules/BR-032.md | BR-032 | Business rule: legal document review and expiry date hard-blocks; open when validating or reviewing compliance files. |
| specs/business-rules/BR-033.md | BR-033 | Business rule: 24-hour continuous driving limit and 45-minute rest stops; open when planning or checking route legs. |
| specs/business-rules/BR-034.md | BR-034 | Business rule: mandatory 24-hour horse rest at approved control posts for trips over 24h; open when validating long routes. |
| specs/business-rules/BR-035.md | BR-035 | Business rule: periodic driver health checkups and geotagged photo logging; open when enforcing field check intervals. |
| specs/business-rules/BR-036.md | BR-036 | Business rule: minor driver detour tolerance versus manager approval for major reroutes; open when handling route deviations. |
| specs/business-rules/BR-038.md | BR-038 | Business rule: multi-device concurrency control and transactional locking; open when handling concurrent state mutations. |
| specs/business-rules/BR-039.md | BR-039 | Business rule: multi-file attachment support per document version; open when implementing compliance document uploads. |
| specs/business-rules/BR-040.md | BR-040 | Business rule: document version increment versus edit-in-place triggers; open when updating submitted compliance documents. |
| specs/business-rules/BR-041.md | BR-041 | Business rule: route plan statuses, dossier linkage, and phase-2 driver/escort assignment; open when transitioning route plans. |
| specs/business-rules/BR-042.md | BR-042 | Business rule: entity cardinality across Booking, Transport, TransportPlan, and RoutePlan; open when modeling or canceling trips. |
| specs/business-rules/BR-043.md | BR-043 | Business rule: internal specialized fleet vehicle ownership scope; open when managing company vehicles. |
| specs/business-rules/BR-044.md | BR-044 | Business rule: transport creation on booking approval decoupled from quotation; open when starting post-approval dispatch. |
| specs/business-rules/BR-045.md | BR-045 | Business rule: actual trip timestamps and 500m geofence auto-arrival; open when tracking arrivals and departures. |
| specs/business-rules/BR-046.md | BR-046 | Business rule: route leg status tracking and ephemeral 15-second GPS streaming; open when handling live leg telemetry. |
| specs/business-rules/BR-047.md | BR-047 | Business rule: external transport provider party extensions in handover records; open when handling outsourced leg handovers. |
| specs/business-rules/BR-048.md | BR-048 | Business rule: immutable compliance dossier lifecycle and EXTRA dossier creation on return; open when handling return reroutes. |
| specs/business-rules/BR-049.md | BR-049 | Business rule: multi-photo URLs for horse condition and incident records; open when storing field condition photos. |
| specs/business-rules/BR-050.md | BR-050 | Business rule: valid physiological ranges for horse vital signs; open when validating horse health log inputs. |
| specs/business-rules/BR-051.md | BR-051 | Business rule: high-priority emergency alert triggers for critical horse status; open when processing critical health logs. |
| specs/business-rules/BR-052.md | BR-052 | Business rule: two-phase personnel assignment workflow across transport plans; open when assigning planners, drivers, and escorts. |
| specs/business-rules/BR-053.md | BR-053 | Business rule: exclusive Logistics Manager RBAC for invoice operations; open when authorizing billing actions. |
| specs/business-rules/BR-054.md | BR-054 | Business rule: five valid invoice types and applicability conditions; open when creating or classifying invoices. |
| specs/business-rules/BR-055.md | BR-055 | Business rule: single active FINAL invoice constraint per booking; open when issuing settlement invoices. |
| specs/business-rules/BR-056.md | BR-056 | Business rule: automatic deposit deduction into FINAL settlement invoices; open when calculating final invoice totals. |
| specs/business-rules/BR-058.md | BR-058 | Business rule: VND currency, V9 schema fields, and server-side invoice totals; open when computing invoice amounts. |
| specs/business-rules/BR-059.md | BR-059 | Business rule: invoice status catalog and lifecycle transitions; open when transitioning invoice states. |
| specs/business-rules/BR-060.md | BR-060 | Business rule: auto-canceling unpaid invoices when a booking is canceled; open when cascading booking cancellations. |
| specs/business-rules/BR-061.md | BR-061 | Business rule: 100% full-payment-only policy without partial payments; open when validating payment amounts. |
| specs/business-rules/BR-062.md | BR-062 | Business rule: automated payment confirmation via SePay IPN webhook; open when implementing payment webhook settlement. |
| specs/business-rules/BR-063.md | BR-063 | Business rule: post-payment business side effects by invoice type; open when handling PAID invoice triggers. |
| specs/business-rules/BR-064.md | BR-064 | Business rule: incident report status lifecycle and edit permissions; open when updating field incident reports. |
| specs/business-rules/BR-065.md | BR-065 | Business rule: incident alert severity tiering and customer notification rules; open when dispatching incident alerts. |
| specs/business-rules/BR-066.md | BR-066 | Business rule: emergency RETURN routing workflow, hold directives, and activation; open when handling return-to-origin incidents. |
| specs/business-rules/BR-067.md | BR-067 | Business rule: on-site zero-cost incident self-resolution by field crew; open when allowing drivers or escorts to close minor incidents. |
| specs/business-rules/BR-073.md | BR-073 | Business rule: price list lifecycle and immutability once active; open when managing rate tables or generating invoices. |
| specs/business-rules/BR-074.md | BR-074 | Business rule: route plan legal feasibility submission gate before approval; open when submitting or checking route legality. |
| specs/business-rules/BR-075.md | BR-075 | Business rule: planned start date validation for transport plans; open when scheduling or updating transport plans. |
| specs/business-rules/BR-076.md | BR-076 | Business rule: mid-trip vehicle replacement and cost-approval vehicle lock; open when swapping vehicles during incidents. |
| specs/business-rules/BR-077.md | BR-077 | Business rule: UTC timestamp invoice due dates and chronological ordering; open when validating multi-stage invoice deadlines. |
| specs/business-rules/BR-078.md | BR-078 | Business rule: full cascade cancellation across transport, plans, and invoices; open when canceling an approved booking. |
| specs/business-rules/BR-079.md | BR-079 | Business rule: hierarchical RESTful compliance dossier resource architecture; open when designing Flow 2 dossier routes. |
| specs/business-rules/BR-080.md | BR-080 | Business rule: unified soft-delete policy across 11 catalog and config entities; open when deleting master records. |
| specs/business-rules/BR-081.md | BR-081 | Business rule: location coordinate verification and null-geofence handling; open when validating master locations or GPS arrivals. |
| specs/business-rules/BR-082.md | BR-082 | Business rule: mandatory live location sharing before first-leg pickup handover; open when starting leg-1 driver handovers. |
| specs/business-rules/BR-083.md | BR-083 | Business rule: email change verification via 6-digit OTP on profile update; open when updating user email addresses. |
| specs/business-rules/BR-BOOKING-02.md | BR-BOOKING-02 | Business rule: 1-to-9 horse limit per booking, vehicle capacity, and stallion separation; open when validating horse load. |
| specs/business-rules/incident_manual.md | MAN-01 | Incident manual: defines severity, categories, reporting, and escalation; open when handling field incidents. |
| specs/entities/ENT-Account.md | ENT-Account | Entity spec: Account login credentials, roles, and soft-delete fields; open when implementing auth or account persistence. |
| specs/entities/ENT-AccountNotification.md | ENT-AccountNotification | Entity spec: AccountNotification N-N delivery and read-state table; open when implementing per-user notification tracking. |
| specs/entities/ENT-AuditDossier.md | ENT-AuditDossier | Entity spec: AuditDossier append-only compliance dossier audit log; open when recording or querying compliance history. |
| specs/entities/ENT-AuthoritySubmission.md | ENT-AuthoritySubmission | Entity spec: AuthoritySubmission external dossier submission records; open when tracking submissions to authorities. |
| specs/entities/ENT-AuthoritySubmissionEvidenceFile.md | ENT-AuthoritySubmissionEvidenceFile | Entity spec: AuthoritySubmissionEvidenceFile authority response files; open when storing official review attachments. |
| specs/entities/ENT-Booking.md | ENT-Booking | Entity spec: Booking customer transport request table; open when implementing booking persistence or queries. |
| specs/entities/ENT-BookingHorse.md | ENT-BookingHorse | Entity spec: BookingHorse N-N join table linking horses to bookings; open when assigning horses to bookings. |
| specs/entities/ENT-BookingStatusHistory.md | ENT-BookingStatusHistory | Entity spec: BookingStatusHistory audit log of booking transitions; open when recording booking status changes. |
| specs/entities/ENT-CatalogAuditLog.md | ENT-CatalogAuditLog | Entity spec: CatalogAuditLog append-only log for catalog master changes; open when auditing requirement or template edits. |
| specs/entities/ENT-Claim.md | ENT-Claim | Entity spec: Claim customer handover dispute records; open when storing or querying handover claims. |
| specs/entities/ENT-ClaimResolution.md | ENT-ClaimResolution | Entity spec: ClaimResolution final settlement outcomes for claims; open when recording claim compensations. |
| specs/entities/ENT-ComplianceDocument.md | ENT-ComplianceDocument | Entity spec: ComplianceDocument logical document fulfilling a dossier requirement; open when managing uploaded legal files. |
| specs/entities/ENT-ComplianceDossier.md | ENT-ComplianceDossier | Entity spec: ComplianceDossier trip legal dossier managed by specialist; open when implementing Flow 2 dossier persistence. |
| specs/entities/ENT-ComplianceRequirement.md | ENT-ComplianceRequirement | Entity spec: ComplianceRequirement master catalog of legal document types; open when managing regulatory catalogs. |
| specs/entities/ENT-CostApprovalDecision.md | ENT-CostApprovalDecision | Entity spec: CostApprovalDecision manager approval records for emergency costs; open when recording cost decisions. |
| specs/entities/ENT-Customer.md | ENT-Customer | Entity spec: Customer business profile table; open when implementing customer registration or profile persistence. |
| specs/entities/ENT-CustomsClearanceProof.md | ENT-CustomsClearanceProof | Entity spec: CustomsClearanceProof border customs proof and review records; open when implementing Flow 2 customs tables. |
| specs/entities/ENT-DocumentAttachment.md | ENT-DocumentAttachment | Entity spec: DocumentAttachment physical files under a DocumentVersion; open when storing compliance file attachments. |
| specs/entities/ENT-DocumentRequest.md | ENT-DocumentRequest | Entity spec: DocumentRequest requests sent to customers for missing or revised files; open when implementing Flow 2 requests. |
| specs/entities/ENT-DocumentRequestComment.md | ENT-DocumentRequestComment | Entity spec: DocumentRequestComment discussion threads on document requests; open when implementing request comments. |
| specs/entities/ENT-DocumentReview.md | ENT-DocumentReview | Entity spec: DocumentReview specialist verification outcomes per DocumentVersion; open when recording document approvals. |
| specs/entities/ENT-DocumentVersion.md | ENT-DocumentVersion | Entity spec: DocumentVersion versioned snapshots of a ComplianceDocument; open when tracking document resubmissions. |
| specs/entities/ENT-DossierRequirement.md | ENT-DossierRequirement | Entity spec: DossierRequirement instantiated legal requirements within a dossier; open when managing trip dossier items. |
| specs/entities/ENT-DossierTemplate.md | ENT-DossierTemplate | Entity spec: DossierTemplate reusable legal dossier templates; open when implementing template administration. |
| specs/entities/ENT-DossierTemplateItem.md | ENT-DossierTemplateItem | Entity spec: DossierTemplateItem requirement entries inside a DossierTemplate; open when mapping template items. |
| specs/entities/ENT-EmergencyCostRequest.md | ENT-EmergencyCostRequest | Entity spec: EmergencyCostRequest incident-triggered extra cost requests; open when implementing Flow 3 cost approvals. |
| specs/entities/ENT-Employee.md | ENT-Employee | Entity spec: Employee staff profile and operational role table; open when implementing staff management or assignments. |
| specs/entities/ENT-EmployeeTransportPlan.md | ENT-EmployeeTransportPlan | Entity spec: EmployeeTransportPlan N-N crew assignment join table; open when assigning staff to transport plans. |
| specs/entities/ENT-FinancialReport.md | ENT-FinancialReport | Entity spec: FinancialReport aggregated transport revenue and cost summary; open when generating trip financial reports. |
| specs/entities/ENT-HandoverRecord.md | ENT-HandoverRecord | Entity spec: HandoverRecord multi-party leg handover records; open when implementing pickup, transfer, or delivery handovers. |
| specs/entities/ENT-Horse.md | ENT-Horse | Entity spec: Horse identity, passport, microchip, and profile table; open when implementing horse persistence. |
| specs/entities/ENT-HorseHealthIncidentDetail.md | ENT-HorseHealthIncidentDetail | Entity spec: HorseHealthIncidentDetail per-horse medical details on incidents; open when logging horse health incidents. |
| specs/entities/ENT-HorseHealthLog.md | ENT-HorseHealthLog | Entity spec: HorseHealthLog in-transit vital signs and checkup logs; open when recording horse health checks. |
| specs/entities/ENT-IncidentPhoto.md | ENT-IncidentPhoto | Entity spec: IncidentPhoto shared media table for incidents and emergency costs; open when storing incident photos. |
| specs/entities/ENT-IncidentReport.md | ENT-IncidentReport | Entity spec: IncidentReport vehicle and horse health incident records; open when implementing Flow 4 incident reporting. |
| specs/entities/ENT-Invoice.md | ENT-Invoice | Entity spec: Invoice booking billing header table; open when implementing quotation, deposit, or final invoices. |
| specs/entities/ENT-InvoiceItem.md | ENT-InvoiceItem | Entity spec: InvoiceItem itemized fee lines within an Invoice; open when calculating or persisting invoice line items. |
| specs/entities/ENT-InvoiceStatusHistory.md | ENT-InvoiceStatusHistory | Entity spec: InvoiceStatusHistory audit trail of invoice state transitions; open when logging billing status changes. |
| specs/entities/ENT-Location.md | ENT-Location | Entity spec: Location master map locations with coordinates and geofence; open when implementing location master data. |
| specs/entities/ENT-MissingDocumentReminder.md | ENT-MissingDocumentReminder | Entity spec: MissingDocumentReminder durable queue for missing-doc reminder emails; open when implementing reminder workers. |
| specs/entities/ENT-Notification.md | ENT-Notification | Entity spec: Notification transport-scoped business alert payloads; open when generating system notifications. |
| specs/entities/ENT-OutboxMessage.md | ENT-OutboxMessage | Entity spec: OutboxMessage transactional integration event outbox; open when publishing reliable async events or emails. |
| specs/entities/ENT-PriceList.md | ENT-PriceList | Entity spec: PriceList versioned tariff headers for invoice types; open when managing active pricing schedules. |
| specs/entities/ENT-PriceListItem.md | ENT-PriceListItem | Entity spec: PriceListItem unit rate entries inside a PriceList; open when generating invoice line items. |
| specs/entities/ENT-ProofAttachment.md | ENT-ProofAttachment | Entity spec: ProofAttachment physical files for quarantine or customs proofs; open when storing BCP or customs evidence. |
| specs/entities/ENT-QuarantineProof.md | ENT-QuarantineProof | Entity spec: QuarantineProof BCP quarantine inspection evidence and outcomes; open when implementing Flow 2 BCP tables. |
| specs/entities/ENT-Receipt.md | ENT-Receipt | Entity spec: Receipt payment confirmation records for an Invoice; open when recording SePay or manual payments. |
| specs/entities/ENT-RefreshToken.md | ENT-RefreshToken | Entity spec: RefreshToken session refresh token records per Account; open when implementing token issuance or revocation. |
| specs/entities/ENT-Route.md | ENT-Route | Entity spec: Route directed master route segments between locations; open when managing master route definitions. |
| specs/entities/ENT-RoutePlan.md | ENT-RoutePlan | Entity spec: RoutePlan primary or backup route plan versions; open when implementing Flow 3 route planning. |
| specs/entities/ENT-RoutePlanRoute.md | ENT-RoutePlanRoute | Entity spec: RoutePlanRoute ordered route legs, drivers, and escorts; open when scheduling legs in a route plan. |
| specs/entities/ENT-RoutePlanRouteVehicle.md | ENT-RoutePlanRouteVehicle | Entity spec: RoutePlanRouteVehicle N-N vehicle assignment per route leg; open when assigning vehicles to legs. |
| specs/entities/ENT-Transport.md | ENT-Transport | Entity spec: Transport physical trip record created from an approved booking; open when tracking trip execution. |
| specs/entities/ENT-TransportPlan.md | ENT-TransportPlan | Entity spec: TransportPlan versioned operational transport plan; open when planning or versioning trip operations. |
| specs/entities/ENT-TransportPlanProvider.md | ENT-TransportPlanProvider | Entity spec: TransportPlanProvider N-N outsourced provider assignments; open when linking providers to transport plans. |
| specs/entities/ENT-TransportProvider.md | ENT-TransportProvider | Entity spec: TransportProvider master external carrier directory; open when managing third-party providers. |
| specs/entities/ENT-Vehicle.md | ENT-Vehicle | Entity spec: Vehicle master specialized fleet across road, air, and sea; open when managing vehicles or assignments. |
| specs/entities/ENT-VehicleIncidentDetail.md | ENT-VehicleIncidentDetail | Entity spec: VehicleIncidentDetail vehicle-specific details on incident reports; open when logging road or mechanical incidents. |
| specs/entities/racehorse_transport_physical_erd_final_v10.dbml | - | Physical ERD: defines V10 database tables and relationships; open when implementing persistence or schema changes. |
| specs/use-cases/use-case-details/flow1/UC-01-register-customer-account.md | UC-01 | Use case: customer registration by email OTP or Google; open when implementing or testing sign-up. |
| specs/use-cases/use-case-details/flow1/UC-02-login-and-authorization.md | UC-02 | Use case: login and role authorization; open when implementing or testing access to the system. |
| specs/use-cases/use-case-details/flow1/UC-03-forgot-reset-password.md | UC-03 | Use case: password recovery by email OTP; open when implementing or testing reset flow. |
| specs/use-cases/use-case-details/flow1/UC-04-change-password.md | UC-04 | Use case: changing an authenticated user's password; open when implementing or testing account security settings. |
| specs/use-cases/use-case-details/flow1/UC-05-update-profile.md | UC-05 | Use case: viewing and editing personal profile details; open when implementing or testing profile updates. |
| specs/use-cases/use-case-details/flow1/UC-06-manage-user-accounts.md | UC-06 | Use case: manager administration of employee accounts; open when implementing or testing staff account management. |
| specs/use-cases/use-case-details/flow1/UC-07-logout.md | UC-07 | Use case: ending a user session; open when implementing or testing logout and token cleanup. |
| specs/use-cases/use-case-details/flow1/UC-08-create-transport-booking.md | UC-08 | Use case: creating a racehorse transport booking; open when implementing or testing booking creation. |
| specs/use-cases/use-case-details/flow1/UC-09-manage-owned-horses.md | UC-09 | Use case: maintaining a customer's horse records; open when implementing or testing owned-horse management. |
| specs/use-cases/use-case-details/flow1/UC-10-manage-booking-horses.md | UC-10 | Use case: assigning horses and special requirements to a booking; open when implementing or testing booking composition. |
| specs/use-cases/use-case-details/flow1/UC-11-update-transport-booking.md | UC-11 | Use case: editing transport booking details; open when implementing or testing booking updates. |
| specs/use-cases/use-case-details/flow1/UC-12-cancel-transport-booking.md | UC-12 | Use case: canceling a transport booking; open when implementing or testing cancellation. |
| specs/use-cases/use-case-details/flow1/UC-13-view-transport-bookings-list.md | UC-13 | Use case: listing and filtering transport bookings; open when implementing or testing booking search. |
| specs/use-cases/use-case-details/flow1/UC-14-view-transport-booking-details.md | UC-14 | Use case: viewing complete booking details; open when implementing or testing the booking detail view. |
| specs/use-cases/use-case-details/flow1/UC-15-approve-transport-booking.md | UC-15 | Use case: manager approval of a booking; open when implementing or testing booking approval. |
| specs/use-cases/use-case-details/flow1/UC-16-reject-transport-booking.md | UC-16 | Use case: manager rejection of a booking; open when implementing or testing rejection reasons and status. |
| specs/use-cases/use-case-details/flow1/UC-17-view-booking-status-history.md | UC-17 | Use case: viewing booking status changes; open when implementing or testing booking history. |
| specs/use-cases/use-case-details/flow1/UC-18-create-invoice.md | UC-18 | Use case: drafting invoices for transport charges; open when implementing or testing invoice creation. |
| specs/use-cases/use-case-details/flow1/UC-19-issue-invoice.md | UC-19 | Use case: issuing an invoice to a customer; open when implementing or testing invoice publication. |
| specs/use-cases/use-case-details/flow1/UC-20-view-invoice.md | UC-20 | Use case: viewing invoice lists and details; open when implementing or testing invoice retrieval. |
| specs/use-cases/use-case-details/flow1/UC-21-record-payment.md | UC-21 | Use case: making and recording payments; open when implementing or testing payment capture. |
| specs/use-cases/use-case-details/flow2/UC-22-manage-regulatory-catalog.md | UC-22 | Use case: maintaining the regulatory document catalog; open when implementing or testing requirement administration. |
| specs/use-cases/use-case-details/flow2/UC-23-manage-document-templates.md | UC-23 | Use case: maintaining dossier templates; open when implementing or testing template administration. |
| specs/use-cases/use-case-details/flow2/UC-24-apply-document-template-to-booking.md | UC-24 | Use case: creating a trip dossier from a template; open when implementing or testing dossier initialization. |
| specs/use-cases/use-case-details/flow2/UC-25-manage-route-legal-requirements.md | UC-25 | Use case: managing legal document requirements for a trip; open when implementing or testing dossier requirements. |
| specs/use-cases/use-case-details/flow2/UC-26-view-booking-legal-dossier.md | UC-26 | Use case: viewing a transport legal dossier; open when implementing or testing dossier status views. |
| specs/use-cases/use-case-details/flow2/UC-27-upload-legal-medical-documents.md | UC-27 | Use case: uploading legal and medical evidence; open when implementing or testing customer document submission. |
| specs/use-cases/use-case-details/flow2/UC-28-update-replace-uploaded-documents.md | UC-28 | Use case: editing or replacing submitted documents; open when implementing or testing document revisions. |
| specs/use-cases/use-case-details/flow2/UC-29-verify-approve-document.md | UC-29 | Use case: reviewing and approving submitted documents; open when implementing or testing document verification. |
| specs/use-cases/use-case-details/flow2/UC-30-request-document-revision.md | UC-30 | Use case: requesting correction of a rejected document; open when implementing or testing revision requests. |
| specs/use-cases/use-case-details/flow2/UC-31-request-missing-documents.md | UC-31 | Use case: reminding customers about missing documents; open when implementing or testing dossier follow-up. |
| specs/use-cases/use-case-details/flow2/UC-32-record-dossier-submission-to-authorities.md | UC-32 | Use case: recording dossier submission to authorities; open when implementing or testing external submission tracking. |
| specs/use-cases/use-case-details/flow2/UC-33-update-authority-review-result.md | UC-33 | Use case: recording an authority's review decision; open when implementing or testing official dossier outcomes. |
| specs/use-cases/use-case-details/flow2/UC-34-submit-bcp-quarantine-inspection-proof.md | UC-34 | Use case: submitting border quarantine proof from the field; open when implementing or testing BCP evidence upload. |
| specs/use-cases/use-case-details/flow2/UC-35-verify-record-quarantine-inspection-result.md | UC-35 | Use case: verifying and finalizing quarantine inspection results; open when implementing or testing BCP review. |
| specs/use-cases/use-case-details/flow2/UC-36-submit-customs-clearance-proof.md | UC-36 | Use case: submitting customs clearance proof from a crossing; open when implementing or testing customs evidence upload. |
| specs/use-cases/use-case-details/flow2/UC-37-verify-record-customs-clearance-result.md | UC-37 | Use case: verifying and finalizing customs clearance; open when implementing or testing customs review. |
| specs/use-cases/use-case-details/flow2/UC-38-track-dossier-completion-progress.md | UC-38 | Use case: monitoring completion across dossiers; open when implementing or testing the compliance dashboard. |
| specs/use-cases/use-case-details/flow2/UC-39-view-dossier-audit-history.md | UC-39 | Use case: viewing dossier audit events; open when implementing or testing compliance history. |
| specs/use-cases/use-case-details/flow2/UC-40-manage-price-list.md | UC-40 | Use case: managing transport price lists; open when implementing or testing rate configuration. |
| specs/use-cases/use-case-details/flow2/UC-41-manage-price-list-item.md | UC-41 | Use case: managing individual price list items; open when implementing or testing fee configuration. |
| specs/use-cases/use-case-details/flow3/UC-42-view-approved-transport-bookings.md | UC-42 | Use case: listing approved transport bookings; open when implementing or testing dispatch intake. |
| specs/use-cases/use-case-details/flow3/UC-43-create-route-plan.md | UC-43 | Use case: creating a transport route plan; open when implementing or testing route planning. |
| specs/use-cases/use-case-details/flow3/UC-44-create-overall-transport-plan.md | UC-44 | Use case: creating an overall transport plan; open when implementing or testing trip planning. |
| specs/use-cases/use-case-details/flow3/UC-45-edit-overall-transport-plan.md | UC-45 | Use case: editing an overall transport plan; open when implementing or testing plan updates. |
| specs/use-cases/use-case-details/flow3/UC-46-assign-personnel.md | UC-46 | Use case: assigning staff to a transport plan; open when implementing or testing crew scheduling. |
| specs/use-cases/use-case-details/flow3/UC-47-manage-contingency-route-plans.md | UC-47 | Use case: managing backup route plans; open when implementing or testing contingency routing. |
| specs/use-cases/use-case-details/flow3/UC-48-view-route-plan.md | UC-48 | Use case: viewing route plan details; open when implementing or testing route views. |
| specs/use-cases/use-case-details/flow3/UC-49-update-route-plan.md | UC-49 | Use case: modifying a route plan; open when implementing or testing route updates. |
| specs/use-cases/use-case-details/flow3/UC-50-cancel-draft-route-plan.md | UC-50 | Use case: canceling a draft route plan; open when implementing or testing draft cancellation. |
| specs/use-cases/use-case-details/flow3/UC-51-manage-transport-providers.md | UC-51 | Use case: managing external transport providers; open when implementing or testing provider administration. |
| specs/use-cases/use-case-details/flow3/UC-52-select-outsource-transport-services.md | UC-52 | Use case: selecting outsourced transport services; open when implementing or testing provider selection. |
| specs/use-cases/use-case-details/flow3/UC-53-view-specialized-vehicles.md | UC-53 | Use case: viewing specialized horse transport vehicles; open when implementing or testing fleet lists. |
| specs/use-cases/use-case-details/flow3/UC-54-add-specialized-vehicle.md | UC-54 | Use case: adding a specialized vehicle; open when implementing or testing fleet registration. |
| specs/use-cases/use-case-details/flow3/UC-55-update-vehicle-information.md | UC-55 | Use case: editing vehicle specifications; open when implementing or testing fleet data updates. |
| specs/use-cases/use-case-details/flow3/UC-56-update-vehicle-status.md | UC-56 | Use case: changing a vehicle's operating status; open when implementing or testing availability updates. |
| specs/use-cases/use-case-details/flow3/UC-57-approve-route-plan-before-departure.md | UC-57 | Deprecated use case: predeparture route approval; open when checking retired behavior or historical scope. |
| specs/use-cases/use-case-details/flow3/UC-58-approve-route-plan-change-during-transit.md | UC-58 | Use case: approving a route change during transit; open when implementing or testing emergency rerouting approval. |
| specs/use-cases/use-case-details/flow3/UC-59-manual-route-decision-incident.md | UC-59 | Use case: proposing an emergency route decision after an incident; open when implementing or testing rerouting proposals. |
| specs/use-cases/use-case-details/flow3/UC-60-submit-emergency-cost-request.md | UC-60 | Use case: submitting an emergency cost request; open when implementing or testing incident expense proposals. |
| specs/use-cases/use-case-details/flow3/UC-61-approve-emergency-cost.md | UC-61 | Use case: approving or rejecting emergency costs; open when implementing or testing expense decisions. |
| specs/use-cases/use-case-details/flow3/UC-62-change-vehicle-mid-trip.md | UC-62 | Use case: changing vehicles during an incident; open when implementing or testing mid-trip replacement. |
| specs/use-cases/use-case-details/flow4/UC-63-view-transport-progress.md | UC-63 | Use case: viewing journey progress; open when implementing or testing transport tracking views. |
| specs/use-cases/use-case-details/flow4/UC-64-record-horse-health-log.md | UC-64 | Use case: recording a horse health check; open when implementing or testing health logs. |
| specs/use-cases/use-case-details/flow4/UC-65-add-horse-condition-notes-and-photos.md | UC-65 | Use case: adding horse condition notes and photos; open when implementing or testing health evidence. |
| specs/use-cases/use-case-details/flow4/UC-66-track-realtime-location.md | UC-66 | Use case: tracking live transport location; open when implementing or testing real-time position updates. |
| specs/use-cases/use-case-details/flow4/UC-67-view-horse-health-status.md | UC-67 | Use case: viewing horse health status and history; open when implementing or testing health views. |
| specs/use-cases/use-case-details/flow4/UC-68-report-vehicle-traffic-incident.md | UC-68 | Use case: reporting vehicle or traffic incidents; open when implementing or testing road incident submission. |
| specs/use-cases/use-case-details/flow4/UC-69-report-horse-health-incident.md | UC-69 | Use case: reporting an emergency horse health incident; open when implementing or testing health incident submission. |
| specs/use-cases/use-case-details/flow4/UC-70-receive-emergency-alerts.md | UC-70 | Use case: receiving emergency alerts; open when implementing or testing incident notifications. |
| specs/use-cases/use-case-details/flow4/UC-71-record-emergency-cost-utilization.md | UC-71 | Use case: confirming emergency cost settlement and incident resolution; open when implementing or testing closure. |
| specs/use-cases/use-case-details/flow4/UC-72-process-final-handover-record.md | UC-72 | Use case: processing route-leg handover records; open when implementing or testing trip handover. |
