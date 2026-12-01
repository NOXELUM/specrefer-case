# FE fix: Transport Audit (UC-77 / AU2) shows empty data or 0

> Endpoint: `GET /api/v1/transports/{transportId}/audit?Blocks=...`
> Screen: `/admin/transport-archive/:transportId` (feature `src/features/transport-audit`)
> Date: 2026-11-09. Written by BE (Hank).

## 1. Symptom

- **Timeline** tab (called with no `Blocks`, so the response has every block): the whole page shows **"Unable to load audit dossier."**
- **Routing / Compliance / Finance** tabs: shown as empty.
- **Operations** tab: handovers show up, but **incidents are empty** and there are no audit dossier records.
- **Horses** tab: parsing fails. Any field that comes back `null` turns into `0`.
- The header shows origin and destination country **only on the Booking tab**.

## 2. Root cause: FE schema does not match the BE response (BE follows the contract)

The BE response follows `api-contract/flow6.md` (AU2) exactly. The zod schemas in `src/features/transport-audit/schemas.ts` (and `types.ts`) were written against a **different, made-up shape**, so:

- `.catch([])` on arrays **silently swaps any array that fails to parse for an empty array**.
- `const amount = z.number().catch(0)` turns `null` into **0**.
- `horses` comes back from BE as an **array**, but the schema expects an object `{ horses: [...] }`. That makes the **whole** response throw, which is why the timeline tab fails.
- Nested `z.object` drops unknown keys, so `auditDossiers` is lost.

I reproduced this by running a payload shaped exactly like the BE response through `auditResponseSchema`:

| Block | Result after FE parse |
|---|---|
| all blocks (timeline tab) | **THROW**: `horses: expected object, received array` |
| booking | OK |
| routing | `{ legs: [] }` |
| compliance | `{ dossiers: [] }` |
| operations | handovers OK, `incidents: []`, `auditDossiers` lost |
| finance | `{ invoices: [] }` (because `paidAt: null`), no report, no costs |

## 3. The real BE response shape (source: `Pegaxus.Service/AuditService/Response.cs`)

The JSON is camelCase and wrapped in `{ isSuccess, code, message, value }`. A block that was not requested, or that the role may not see, is **left out of the JSON** (it is not sent as `null`).

### 3.1 Top level

```ts
{
  viewMode: "FULL" | "CUSTOMER";
  generatedAt: string;
  transport: {
    transportId: string; transportCode: string; status: string;
    completedAt: string | null; actualDepartureAt: string | null; actualArrivalAt: string | null;
  };
  booking?: BookingBlock;
  horses?: HorseItem[];          // ⚠ ARRAY, not { horses: [...] }
  routing?: RoutingBlock;
  compliance?: ComplianceBlock;
  operations?: OperationsBlock;
  finance?: FinanceBlock;        // LM only; never sent to a Customer
  timeline: TimelineItem[];
}
```

⚠ **`originCountry` / `destinationCountry` are only inside `booking`**, not in `transport`.

### 3.2 booking (current FE schema is OK)

```ts
{
  bookingId; bookingCode; status;
  customer: { customerId; name };
  originCountry; destinationCountry;
  invoices: { invoiceId; invoiceNumber; type; status; totalAmount: number; currency }[];
  claims: { claimId; claimCode; status }[];
}
```

### 3.3 horses

```ts
HorseItem = {
  horseId: string;
  name: string;                       // FE currently uses horseName
  microchipNumber: string | null;     // FE currently requires a string, so it fails on null
  passportNumber: string | null;
  weightKg: number | null;
  heightCm: number | null;
  healthLogs: {
    healthLogId: string;              // FE: logId
    checkedAt: string;                // FE: recordedAt
    logType: string;
    healthStatus: string;             // FE: stressLevel (not in BE)
    temperatureCelsius: number | null;
    heartRateBpm: number | null;
    respiratoryRateBpm: number | null; // FE: respirationRate
    symptomNote: string | null;
    injuryNote: string | null;
    treatmentProvided: string | null;
    medicationGiven: string | null;
    veterinarianRequired: boolean;
    veterinarianNote: string | null;  // always null for a Customer
    generalNote: string | null;
    photoCount: number;
  }[];
}
```

BE has no `breed`, `gender`, `yearOfBirth`, `declaredValue`, `locationName`, `isAbnormal` or `veterinarianName`. Drop them from the UI, or derive the alert from `healthStatus` / temperature.

### 3.4 routing

```ts
RoutingBlock = {
  primary: RoutePlanItem | null;
  alternatives: RoutePlanItem[];
}
RoutePlanItem = {
  routePlanId; routePlanCode; status;
  totalDistanceKm: number | null;
  estimatedDurationMinutes: number | null;   // FE: totalDurationHours (divide by 60)
  segments: SegmentItem[];                   // FE: legs
}
SegmentItem = {
  routePlanRouteId: string;      // FE: legId
  sequenceNo: number;            // FE: legOrder
  routeType: string;             // FE: legType (with an enum that does not match)
  status: string;
  from: string; to: string;      // FE: fromLocation / toLocation
  transportMode: string;
  executedBy: "INTERNAL" | "OUTSOURCED";   // FE: isOutsourced (boolean)
  providerName: string | null;             // FE: subcontractorName
  outsourcingCost: number | null;
  outsourcingCurrency: string | null;
  vehicleCode: string | null;
  licensePlate: string | null;             // FE: truckPlate
  driverName: string | null;
  escortName: string | null;
  plannedDepartureAt: string | null; plannedArrivalAt: string | null;
  actualDepartureAt: string | null;  actualArrivalAt: string | null;
  supersededAt: string | null;
}
```

For a Customer these are all `null`: provider, cost, vehicle, driver, escort, planned times and `supersededAt`.

### 3.5 compliance

```ts
ComplianceBlock = { dossiers: DossierItem[] }
DossierItem = {
  complianceDossierId: string;     // FE: dossierId
  dossierCode: string;
  dossierType: "MAIN" | "EXTRA";   // FE: type
  status: string;
  openedAt: string; approvedAt: string | null;
  requirements: {                  // FE: documents[] (flat); BE nests requirement -> document
    dossierRequirementId; requirementName; horseId: string | null; status; isMandatory: boolean;
    document: {
      complianceDocumentId; documentCode; documentName; status;
      documentNumber: string | null; issuingAuthority: string | null;
      issuedDate: string | null; expiryDate: string | null;   // "YYYY-MM-DD"
      versions: {
        documentVersionId; versionNo: number; fileName; uploadedAt;
        reviews: { result; reviewComment: string | null; reviewedAt }[] | null;  // null for a Customer
      }[];
    } | null;
  }[];
  quarantineProof: {               // inside each dossier; null for a Customer
    quarantineProofId; status; bcpName; inspectionAt; verifiedAt;
    officialVeterinarianName; conditions; verificationNote;
  } | null;
  customsClearanceProof: {         // FE: customsClearance at top level; BE puts it in each dossier
    customsClearanceProofId; status; customsPortName; mrnNumber: string | null;
    clearanceAt; verifiedAt; verificationNote;
  } | null;
}
```

BE has no top-level `veterinarianNotes`. The vet's notes live in `quarantineProof.conditions` / `verificationNote`.
BE has no `fileUrl`. To open a file, call the existing document download endpoint.

### 3.6 operations

```ts
OperationsBlock = {
  handovers: { handoverRecordId; handoverCode; handoverType; status; completedAt: string | null }[];
  incidents: {
    incidentReportId; incidentCode; category;
    severity: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
    status: "REPORTED" | "PENDING" | "RESOLVED" | "CANCELLED";   // FE enum is wrong: OPEN/INVESTIGATING/RESOLVED
    occurredAt: string;
    // NO summary / location / resolutionNotes: FE marks summary as required, so the whole list fails
  }[];
  auditDossiers: {                 // FE has no schema for this, so the key is dropped
    auditDossierId; actionType; targetEntity; summary: string | null;
    visibility: "PUBLIC" | "INTERNAL"; createdAt;
  }[];
}
```

### 3.7 finance (LM only)

```ts
FinanceBlock = {
  invoices: {
    invoiceId; invoiceNumber; type; status; totalAmount: number; currency;
    issuedAt: string | null; dueDate: string | null; paidAt: string | null;  // ⚠ null; FE uses .optional(), which rejects null
    receipts: { receiptId; receiptCode; status; paymentMethod; amount: number; paidAt: string | null; confirmedAt: string | null }[];
  }[];
  financialReport: {               // FE: summary { baseFareAmount, ferryChunnelFee, ... }, which BE does not have
    reportCode; totalInvoicedAmount; totalPaidAmount; totalEmergencyCost; outstandingAmount;
    summaryNote: string | null; generatedAt;
  } | null;                        // null if the report has not been generated yet
  emergencyCosts: {                // FE: emergencyExpenses
    requestCode; incidentCode: string | null; category; approvedAmount: number;
  }[];
}
```

### 3.8 timeline (the current normalization is OK)

```ts
{ at: string; source: "TRANSPORT" | "HANDOVER" | "INCIDENT" | "AUDIT"; title: string; refId: string | null; visibility: "PUBLIC" | "INTERNAL" }
```

## 4. What FE needs to change

1. **`schemas.ts` + `types.ts`**: rewrite every block to match section 3.
   - `horses: z.array(horseItemSchema).optional()`
   - Every date/time field that can be null: `.nullish()`
   - Use `z.string()` for status/type enums that come from BE (incident status, routeType, …). Do not use a strict `z.enum`, or a new BE value will empty the whole list.
2. **Remove `amount = z.number().catch(0)`** and use `z.number().nullish()`. The UI shows **"—"** when the value is null.
   ⚠ This matters most for horse vitals: today "not measured" and "0 °C / 0 bpm" look the same.
3. **Do not use `.catch([])` on whole arrays**. At the very least, log the zod error (`console.warn`) so a contract mismatch shows up instead of quietly giving an empty screen.
4. **Block components**: update the field names in
   `AuditHorsesBlock`, `AuditRoutingBlock` (render `primary` + `alternatives`), `AuditComplianceBlock` (requirement → document → versions; proofs per dossier), `AuditOperationsBlock` (add an Audit records table; for the incident title, look it up in the timeline by `refId`), `AuditFinanceBlock` (`financialReport`, `emergencyCosts`, receipts).
5. **`AuditOverviewHeader`**: origin/destination come from `audit.booking`. Because each tab calls with `Blocks=<tab>`, **always include `booking`** in the request (for example `Blocks=routing,booking`). Otherwise the header is empty on every tab except Booking.

## 5. Acceptance checklist

- [ ] Timeline tab of a COMPLETED transport no longer shows "Unable to load audit dossier".
- [ ] Horses tab: lists the horses and their health logs; a missing vital shows "—", not 0.
- [ ] Routing tab: shows the primary plan and its legs, plus alternatives if any; distance and duration are correct.
- [ ] Compliance tab: shows MAIN/EXTRA dossiers, requirements, document versions and quarantine/customs proofs.
- [ ] Operations tab: incidents in every status (REPORTED/PENDING/RESOLVED/CANCELLED) and audit dossier records both appear.
- [ ] Finance tab: unpaid invoices (`paidAt = null`) still appear; financial report and emergency costs appear.
- [ ] Logging in as a Customer: no Finance tab; fields hidden by BE (null) show "—" and do not crash.
- [ ] Header shows origin → destination on every tab.

Questions about the contract: contact BE (Hank). Reference: `api-contract/flow6.md` (AU2) and `pegaxus-be/Pegaxus.Service/AuditService/Response.cs`.
