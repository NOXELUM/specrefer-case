# Spec Index
<!-- specrefer-index v1 | indexed_commit: 4348ffcbb39a79108d4aa12cd92df93fce98d8bb | files: 86 -->

| Path | IDs | Role |
|---|---|---|
| 00-overview/entities.md | OV-03 | Entity overview: identifies domain and supporting tables; open when locating the main data concepts. |
| 00-overview/memo.md | OV-04 | Cross-flow memo: records shared constraints and operational notes; open when a workflow spans multiple flows. |
| 00-overview/overall.md | OV-01 | System overview: defines actors, business workflows, and scope; open when orienting a feature or requirement. |
| 00-overview/personas.md | OV-02 | Persona report: describes user groups and responsibilities; open when designing role-specific behavior. |
| api/flow1.md | A1-IV12 (45) | API contract: account, horse, booking, invoice, and payment endpoints; open when implementing Flow 1 requests or responses. |
| api/flow2.md | C1-K2 (41) | API contract: legal dossier, document review, quarantine, and customs endpoints; open when implementing Flow 2 requests or responses. |
| api/flow3.md | LOC1-CO5 (54) | API contract: route planning, vehicles, providers, and emergency costs; open when implementing Flow 3 requests or responses. |
| api/flow4.md | OT1-IN12 (33) | API contract: journey tracking, horse health, incidents, and handover; open when implementing Flow 4 requests or responses. |
| business-rules/business-rules.md | BR-001-BR-083 (72) | Business rule catalog: defines numbered policies across system workflows; open when enforcing domain constraints. |
| business-rules/incident_manual.md | MAN-01 | Incident manual: defines severity, categories, reporting, and escalation; open when handling field incidents. |
| entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md | - | Data dictionary: defines database tables, fields, types, and business meanings; open when interpreting the V10 data model. |
| entities/racehorse_transport_physical_erd_final_v10.dbml | - | Physical ERD: defines V10 database tables and relationships; open when implementing persistence or schema changes. |
| use-cases/use-case-details/flow1/UC-01-register-customer-account.md | UC-01 | Use case: customer registration by email OTP or Google; open when implementing or testing sign-up. |
| use-cases/use-case-details/flow1/UC-02-login-and-authorization.md | UC-02 | Use case: login and role authorization; open when implementing or testing access to the system. |
| use-cases/use-case-details/flow1/UC-03-forgot-reset-password.md | UC-03 | Use case: password recovery by email OTP; open when implementing or testing reset flow. |
| use-cases/use-case-details/flow1/UC-04-change-password.md | UC-04 | Use case: changing an authenticated user's password; open when implementing or testing account security settings. |
| use-cases/use-case-details/flow1/UC-05-update-profile.md | UC-05 | Use case: viewing and editing personal profile details; open when implementing or testing profile updates. |
| use-cases/use-case-details/flow1/UC-06-manage-user-accounts.md | UC-06 | Use case: manager administration of employee accounts; open when implementing or testing staff account management. |
| use-cases/use-case-details/flow1/UC-07-logout.md | UC-07 | Use case: ending a user session; open when implementing or testing logout and token cleanup. |
| use-cases/use-case-details/flow1/UC-08-create-transport-booking.md | UC-08 | Use case: creating a racehorse transport booking; open when implementing or testing booking creation. |
| use-cases/use-case-details/flow1/UC-09-manage-owned-horses.md | UC-09 | Use case: maintaining a customer's horse records; open when implementing or testing owned-horse management. |
| use-cases/use-case-details/flow1/UC-10-manage-booking-horses.md | UC-10 | Use case: assigning horses and special requirements to a booking; open when implementing or testing booking composition. |
| use-cases/use-case-details/flow1/UC-11-update-transport-booking.md | UC-11 | Use case: editing transport booking details; open when implementing or testing booking updates. |
| use-cases/use-case-details/flow1/UC-12-cancel-transport-booking.md | UC-12 | Use case: canceling a transport booking; open when implementing or testing cancellation. |
| use-cases/use-case-details/flow1/UC-13-view-transport-bookings-list.md | UC-13 | Use case: listing and filtering transport bookings; open when implementing or testing booking search. |
| use-cases/use-case-details/flow1/UC-14-view-transport-booking-details.md | UC-14 | Use case: viewing complete booking details; open when implementing or testing the booking detail view. |
| use-cases/use-case-details/flow1/UC-15-approve-transport-booking.md | UC-15 | Use case: manager approval of a booking; open when implementing or testing booking approval. |
| use-cases/use-case-details/flow1/UC-16-reject-transport-booking.md | UC-16 | Use case: manager rejection of a booking; open when implementing or testing rejection reasons and status. |
| use-cases/use-case-details/flow1/UC-17-view-booking-status-history.md | UC-17 | Use case: viewing booking status changes; open when implementing or testing booking history. |
| use-cases/use-case-details/flow1/UC-18-create-invoice.md | UC-18 | Use case: drafting invoices for transport charges; open when implementing or testing invoice creation. |
| use-cases/use-case-details/flow1/UC-19-issue-invoice.md | UC-19 | Use case: issuing an invoice to a customer; open when implementing or testing invoice publication. |
| use-cases/use-case-details/flow1/UC-20-view-invoice.md | UC-20 | Use case: viewing invoice lists and details; open when implementing or testing invoice retrieval. |
| use-cases/use-case-details/flow1/UC-21-record-payment.md | UC-21 | Use case: making and recording payments; open when implementing or testing payment capture. |
| use-cases/use-case-details/flow2/UC-22-manage-regulatory-catalog.md | UC-22 | Use case: maintaining the regulatory document catalog; open when implementing or testing requirement administration. |
| use-cases/use-case-details/flow2/UC-23-manage-document-templates.md | UC-23 | Use case: maintaining dossier templates; open when implementing or testing template administration. |
| use-cases/use-case-details/flow2/UC-24-apply-document-template-to-booking.md | UC-24 | Use case: creating a trip dossier from a template; open when implementing or testing dossier initialization. |
| use-cases/use-case-details/flow2/UC-25-manage-route-legal-requirements.md | UC-25 | Use case: managing legal document requirements for a trip; open when implementing or testing dossier requirements. |
| use-cases/use-case-details/flow2/UC-26-view-booking-legal-dossier.md | UC-26 | Use case: viewing a transport legal dossier; open when implementing or testing dossier status views. |
| use-cases/use-case-details/flow2/UC-27-upload-legal-medical-documents.md | UC-27 | Use case: uploading legal and medical evidence; open when implementing or testing customer document submission. |
| use-cases/use-case-details/flow2/UC-28-update-replace-uploaded-documents.md | UC-28 | Use case: editing or replacing submitted documents; open when implementing or testing document revisions. |
| use-cases/use-case-details/flow2/UC-29-verify-approve-document.md | UC-29 | Use case: reviewing and approving submitted documents; open when implementing or testing document verification. |
| use-cases/use-case-details/flow2/UC-30-request-document-revision.md | UC-30 | Use case: requesting correction of a rejected document; open when implementing or testing revision requests. |
| use-cases/use-case-details/flow2/UC-31-request-missing-documents.md | UC-31 | Use case: reminding customers about missing documents; open when implementing or testing dossier follow-up. |
| use-cases/use-case-details/flow2/UC-32-record-dossier-submission-to-authorities.md | UC-32 | Use case: recording dossier submission to authorities; open when implementing or testing external submission tracking. |
| use-cases/use-case-details/flow2/UC-33-update-authority-review-result.md | UC-33 | Use case: recording an authority's review decision; open when implementing or testing official dossier outcomes. |
| use-cases/use-case-details/flow2/UC-34-submit-bcp-quarantine-inspection-proof.md | UC-34 | Use case: submitting border quarantine proof from the field; open when implementing or testing BCP evidence upload. |
| use-cases/use-case-details/flow2/UC-35-verify-record-quarantine-inspection-result.md | UC-35 | Use case: verifying and finalizing quarantine inspection results; open when implementing or testing BCP review. |
| use-cases/use-case-details/flow2/UC-36-submit-customs-clearance-proof.md | UC-36 | Use case: submitting customs clearance proof from a crossing; open when implementing or testing customs evidence upload. |
| use-cases/use-case-details/flow2/UC-37-verify-record-customs-clearance-result.md | UC-37 | Use case: verifying and finalizing customs clearance; open when implementing or testing customs review. |
| use-cases/use-case-details/flow2/UC-38-track-dossier-completion-progress.md | UC-38 | Use case: monitoring completion across dossiers; open when implementing or testing the compliance dashboard. |
| use-cases/use-case-details/flow2/UC-39-view-dossier-audit-history.md | UC-39 | Use case: viewing dossier audit events; open when implementing or testing compliance history. |
| use-cases/use-case-details/flow2/UC-40-manage-price-list.md | UC-40 | Use case: managing transport price lists; open when implementing or testing rate configuration. |
| use-cases/use-case-details/flow2/UC-41-manage-price-list-item.md | UC-41 | Use case: managing individual price list items; open when implementing or testing fee configuration. |
| use-cases/use-case-details/flow3/UC-42-view-approved-transport-bookings.md | UC-42 | Use case: listing approved transport bookings; open when implementing or testing dispatch intake. |
| use-cases/use-case-details/flow3/UC-43-create-route-plan.md | UC-43 | Use case: creating a transport route plan; open when implementing or testing route planning. |
| use-cases/use-case-details/flow3/UC-44-create-overall-transport-plan.md | UC-44 | Use case: creating an overall transport plan; open when implementing or testing trip planning. |
| use-cases/use-case-details/flow3/UC-45-edit-overall-transport-plan.md | UC-45 | Use case: editing an overall transport plan; open when implementing or testing plan updates. |
| use-cases/use-case-details/flow3/UC-46-assign-personnel.md | UC-46 | Use case: assigning staff to a transport plan; open when implementing or testing crew scheduling. |
| use-cases/use-case-details/flow3/UC-47-manage-contingency-route-plans.md | UC-47 | Use case: managing backup route plans; open when implementing or testing contingency routing. |
| use-cases/use-case-details/flow3/UC-48-view-route-plan.md | UC-48 | Use case: viewing route plan details; open when implementing or testing route views. |
| use-cases/use-case-details/flow3/UC-49-update-route-plan.md | UC-49 | Use case: modifying a route plan; open when implementing or testing route updates. |
| use-cases/use-case-details/flow3/UC-50-cancel-draft-route-plan.md | UC-50 | Use case: canceling a draft route plan; open when implementing or testing draft cancellation. |
| use-cases/use-case-details/flow3/UC-51-manage-transport-providers.md | UC-51 | Use case: managing external transport providers; open when implementing or testing provider administration. |
| use-cases/use-case-details/flow3/UC-52-select-outsource-transport-services.md | UC-52 | Use case: selecting outsourced transport services; open when implementing or testing provider selection. |
| use-cases/use-case-details/flow3/UC-53-view-specialized-vehicles.md | UC-53 | Use case: viewing specialized horse transport vehicles; open when implementing or testing fleet lists. |
| use-cases/use-case-details/flow3/UC-54-add-specialized-vehicle.md | UC-54 | Use case: adding a specialized vehicle; open when implementing or testing fleet registration. |
| use-cases/use-case-details/flow3/UC-55-update-vehicle-information.md | UC-55 | Use case: editing vehicle specifications; open when implementing or testing fleet data updates. |
| use-cases/use-case-details/flow3/UC-56-update-vehicle-status.md | UC-56 | Use case: changing a vehicle's operating status; open when implementing or testing availability updates. |
| use-cases/use-case-details/flow3/UC-57-approve-route-plan-before-departure.md | UC-57 | Deprecated use case: predeparture route approval; open when checking retired behavior or historical scope. |
| use-cases/use-case-details/flow3/UC-58-approve-route-plan-change-during-transit.md | UC-58 | Use case: approving a route change during transit; open when implementing or testing emergency rerouting approval. |
| use-cases/use-case-details/flow3/UC-59-manual-route-decision-incident.md | UC-59 | Use case: proposing an emergency route decision after an incident; open when implementing or testing rerouting proposals. |
| use-cases/use-case-details/flow3/UC-60-submit-emergency-cost-request.md | UC-60 | Use case: submitting an emergency cost request; open when implementing or testing incident expense proposals. |
| use-cases/use-case-details/flow3/UC-61-approve-emergency-cost.md | UC-61 | Use case: approving or rejecting emergency costs; open when implementing or testing expense decisions. |
| use-cases/use-case-details/flow3/UC-62-change-vehicle-mid-trip.md | UC-62 | Use case: changing vehicles during an incident; open when implementing or testing mid-trip replacement. |
| use-cases/use-case-details/flow4/UC-63-view-transport-progress.md | UC-63 | Use case: viewing journey progress; open when implementing or testing transport tracking views. |
| use-cases/use-case-details/flow4/UC-64-record-horse-health-log.md | UC-64 | Use case: recording a horse health check; open when implementing or testing health logs. |
| use-cases/use-case-details/flow4/UC-65-add-horse-condition-notes-and-photos.md | UC-65 | Use case: adding horse condition notes and photos; open when implementing or testing health evidence. |
| use-cases/use-case-details/flow4/UC-66-track-realtime-location.md | UC-66 | Use case: tracking live transport location; open when implementing or testing real-time position updates. |
| use-cases/use-case-details/flow4/UC-67-view-horse-health-status.md | UC-67 | Use case: viewing horse health status and history; open when implementing or testing health views. |
| use-cases/use-case-details/flow4/UC-68-report-vehicle-traffic-incident.md | UC-68 | Use case: reporting vehicle or traffic incidents; open when implementing or testing road incident submission. |
| use-cases/use-case-details/flow4/UC-69-report-horse-health-incident.md | UC-69 | Use case: reporting an emergency horse health incident; open when implementing or testing health incident submission. |
| use-cases/use-case-details/flow4/UC-70-receive-emergency-alerts.md | UC-70 | Use case: receiving emergency alerts; open when implementing or testing incident notifications. |
| use-cases/use-case-details/flow4/UC-71-record-emergency-cost-utilization.md | UC-71 | Use case: confirming emergency cost settlement and incident resolution; open when implementing or testing closure. |
| use-cases/use-case-details/flow4/UC-72-process-final-handover-record.md | UC-72 | Use case: processing route-leg handover records; open when implementing or testing trip handover. |
| use-cases/usecase-catalog-english.md | - | English use-case catalog: lists actors and use cases by flow; open when locating a scenario by English name. |
| use-cases/usecase-catalog.md | - | Vietnamese use-case catalog: lists actors and use cases by flow; open when locating a scenario by Vietnamese name. |
