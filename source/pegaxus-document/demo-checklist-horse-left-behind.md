# Demo checklist: a horse left behind mid-trip

> Date: 2026-11-10. Owner: Hank.
> Flow: one horse cannot continue → the LM leaves it at a stop → the other horses travel on → the customer books the return trip → the TS waives the dossier → the RC reuses the route → the audit shows everything.

## 0. Before the demo (do it the day before)

- [ ] BE is deployed to Render dev and the migration `AddHorseDetachmentAndReturnBooking` has run. The app runs `MigrateAsync` at startup; check the log or the `BookingHorse.detached_at` column.
- [ ] FE is deployed with the same build.
- [ ] Test data: a booking with **at least 2 horses** (the last horse cannot be left behind), a transport in **`IN_TRANSIT`** with **at least 2 legs**, and a driver and an escort assigned to the leg in transit.
- [ ] The original transport has an **APPROVED MAIN dossier**. This is needed for the audit line and for the TS step.
- [ ] Prepare 5 browser windows or profiles, one per account: **LM, Escort, Driver, Customer, TS/RC**.
- [ ] Note the transport code, the name of the horse that will stay behind (call it **Horse A**), and the end stop of the leg in transit.

## 1. Report the sick horse (Escort)

- [ ] Escort: `/crew/transports/{id}/health` → report a **HORSE_HEALTH** incident for Horse A, severity **HIGH**. Optionally set "Transportable = No".
- [ ] Check: LM, TS and RC receive the incident notification. The customer receives "Transport … requires attention" because the severity is HIGH.

## 2. Leave the horse behind (LM)

- [ ] LM: open the incident (`/admin/incidents/{id}`). In the **Horse health incident details** panel, Horse A has the **"Leave horse behind"** button.
- [ ] Click it. The dialog shows the stops: the start and the end of the leg in transit. **The end stop is selected by default.** Enter a note, for example "Vet clinic X, contact Y".
- [ ] Confirm. A toast appears, and Horse A's card shows the badge **"Left behind at … · time"**. "Transportable" becomes **No**.
- [ ] Check notifications:
  - [ ] Driver and Escort: URGENT, "Horse A leaves the transport … continues with N horse(s)".
  - [ ] Customer: "Horse A could not continue the journey", with a link to create the return booking.
- [ ] (Optional, to show the safeguards) Try to leave behind the last remaining horse: it is refused with "The last horse cannot be left behind…".

## 3. The other horses travel on (Escort)

- [ ] Escort: the health log page lists **only the horses still travelling**; the count also drops by one.
- [ ] The Health tab still lists Horse A, with the badge **"Left behind"**.
- [ ] (If there is time) Complete the delivery handover and open the EPOD: it lists **only the horses delivered**.

## 4. The customer books the return trip

- [ ] Customer: open the notification → the page `/bookings/return?...`.
- [ ] The page is pre-filled: **From** = the stop where the horse stays, **To** = the starting point of the original booking, **Horse** = Horse A.
- [ ] Choose a **departure date of today or tomorrow**. The 3-week or 2-month lead time does not apply to a return booking. → **Create return booking**.
- [ ] The booking detail opens with the banner **"Return trip of Horse A left behind at … by transport TR-…"**.
- [ ] (To show the safeguard) Open the link again: the page says "A return booking already exists for this horse".

## 5. The LM approves; the TS waives the dossier

- [ ] LM approves the return booking with the usual flow. The transport plan and the dossier are created with the usual flow.
- [ ] TS opens the dossier of the return booking. It shows the banner **"Return trip of Horse A from transport TR-…"** with a link to the original dossier.
- [ ] Click **"Waive all (return trip)"** → confirm → completion reaches **100%**. Each requirement is WAIVED with a reason that names the original transport and dossier.
- [ ] Click the link to the original dossier to show that the papers being reused are there.

## 6. The RC reuses the route

- [ ] RC opens the page to create the primary route plan for the return booking's transport plan.
- [ ] The banner says "Return booking…", and the legs are **already filled in, reversed**, from the stop where the horse stays back to the start.
- [ ] Change the times or the vehicle, then save as usual. "Start from a blank route" switches to an empty plan.

## 7. Costs (explain only, nothing to click)

- [ ] Veterinary costs at the time of the incident go through an **EmergencyCostRequest** on the original incident and are billed on the FINAL invoice of the original booking.
- [ ] Care costs paid when our crew picks the horse up are added by the LM as a **SUPPLEMENTARY invoice** on the return booking, with a line of type `EMERGENCY_COST`.
- [ ] Rule: while the horse waits, the veterinary facility's own staff look after it. Our staff do not stay with it.

## 8. Audit

- [ ] LM: `Transport archive` → the original transport → Timeline tab: the line **"Horse A left in care at … (incident INC-…)"** is there.
- [ ] Horses tab: Horse A has the badge **"Left behind"**.
- [ ] Switch between tabs: the header always shows origin → destination.

## Quick troubleshooting during the demo

| Symptom | Likely cause |
|---|---|
| No "Leave horse behind" button | The account is not an LM; the incident is not HORSE_HEALTH/BOTH or is already closed; the transport is not `IN_TRANSIT` |
| The dialog shows "No stop is available" | No leg is in transit or completed (the leg has no `actualDepartureAt`) |
| 409 `INCIDENT_MODIFIED` | Someone changed the incident in the meantime: reload the page |
| The return booking page reports `DETACHED_HORSE_NOT_FOUND` | The customer account does not own the booking, or the horse was not left behind |
| The TS does not see the "Waive all" button | The dossier is locked (submitted), or every requirement is already SATISFIED/WAIVED |
| The RC does not see the pre-filled legs | The booking is not a return booking, or the horse was left at the very first stop (no leg to reverse) |

## Known limits (say this if someone asks)

- No re-pricing of the original trip; a horse that is left behind cannot rejoin the trip.
- The link to create the return booking works when it is opened from the notification list. The realtime pop-up does not carry the link.
