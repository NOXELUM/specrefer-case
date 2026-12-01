# Phân chia task Backend .NET — Flow 4

## 1. Mục tiêu

Chia việc cho Huy và Bảo để hoàn thành BE Flow 4: theo dõi hành trình, nhật ký sức khỏe ngựa, vị trí GPS và biên bản bàn giao chặng (UC-49, UC-51, UC-52, UC-53, UC-54, UC-62). UC-50 đã `NOT_USE` nên không có API; file `NOT_USE_UC-50-update-leg-status.md` chỉ để tham chiếu.

Nguồn chuẩn:

- `api-contract/flow4.md` (2284 dòng; mọi số mục, mã `X*`, `B-*`, `O-F4-*`, `R*`, `E*` trong file này trích từ đây)
- `use-case/use-case-details/flow4/UC-49, UC-51, UC-52, UC-53, UC-54` và `use-case/use-case-details/flow6/UC-62-process-final-handover-record.md`
- `dbdiagram/racehorse_transport_physical_erd_final_v8.dbml` (nguồn chuẩn enum; V9 xem HUY-01)
- `business/business-rules.md` (BR-044 … BR-049), `business/Role_Permission_Matrix_And_RACI.md`
- `screen/flow4-flow62-screen-inventory.md`, `screen/flow4-frontend-task-assignment.md` (route FE, `ActionUrl`)
- `CODING_CONVENTIONS.md` của `pegaxus-be`

## 2. Luồng nghiệp vụ tổng thể

```text
Flow 3: RoutePlan PRIMARY CONFIRMED, Driver + Escort đã gán → Transport READY
  ↓
[ESC] PRE_TRIP_CHECK từng ngựa                                   HL1 / HL2
  ↓
Biên bản PICKUP (Customer → Driver, ký e-POD)                    HO3 → HO5
  → Transport IN_TRANSIT, RoutePlan ACTIVE, TransportPlan IN_PROGRESS, xe IN_USE
  ↓
Trên đường: [ESC] kiểm tra định kỳ (HL1/HL2) · [DRV] gửi GPS 15 giây/lần (GP2)
            [LM/RC/TS/CUS] xem Tab 1–4 (OT3, OT4, HH1–HH3, GP1 + WebSocket)
  ↓
Cuối mỗi chặng nội bộ: Biên bản TRANSFER (Driver ↔ Driver)       HO3 → HO5
  ↓
Chặng cuối: POST_TRIP_CHECK → Biên bản DELIVERY                  HO3 → HO5
  → Transport COMPLETED, RoutePlan COMPLETED, mở hóa đơn FINAL, mở khiếu nại 24 giờ
```

Flow 4 **không có** endpoint đổi trạng thái chặng, **không có** bảng GPS (GPS chỉ realtime, giữ điểm mới nhất trong bộ nhớ), **không thêm bảng mới** cho route-change. `actual_departure_at` do HO5 ghi; `actual_arrival_at` ưu tiên GPS ghi (geofence 500 m), HO5 chỉ là fallback (O-F4-01, O-F4-21).

## 3. Nguyên tắc chung cho cả hai bạn

- Theo `CODING_CONVENTIONS.md`: mỗi module một `Service` dạng partial class, không repository, không MediatR, lỗi nghiệp vụ ném domain exception có `errorCode` ổn định, thao tác tranh chấp dùng serializable transaction + khóa dòng, helper dùng chung đặt ở `Pegaxus.Service/Common`.
- Base URL `/api/v1`, camelCase, `uuid`, ISO 8601 UTC, envelope `{ isSuccess, code, message, value }`; lỗi có `errorCode` và `errors` nằm **ngoài** `value`. Danh sách rỗng trả `200` với `items: []`.
- **Enum dùng đúng giá trị DB V8**, không tự thêm. Mọi chỗ DB chưa có đánh dấu ⏳ trong contract: BE bỏ qua field ở request và trả `null`/`[]`, hoặc trả lỗi đã định sẵn (ví dụ `422 HANDOVER_TYPE_NOT_SUPPORTED`), tới khi migration V9 xong.
- Mọi API đọc theo `transportId` trả thêm `serverTime`. Mọi API ghi atomic: dữ liệu + hiệu ứng + `Notification`/`OutboxMessage` trong **một** `SaveChanges`; `FlushAsync` đẩy SignalR sau commit (R13). Không gọi `IHubContext` trực tiếp trong service nghiệp vụ, không `Clients.All`.
- API đổi trạng thái biên bản (HO5, HO6) nhận `lastUpdatedAt`, lệch → `409 HANDOVER_MODIFIED`.
- Server luôn kiểm role và phạm vi (R1, ma trận 2.4 của contract), không chỉ ẩn nút ở FE. Customer truy cập Transport người khác → `404 TRANSPORT_NOT_FOUND`; Driver/Escort không được phân công → `403 FORBIDDEN` (O-F4-05).
- Mỗi task có unit test (xUnit, InMemory) và integration test cho đường ghi quan trọng (PostgreSQL opt-in như các test hiện có). Commit theo conventional commits. Không in nội dung `.env`.

## 4. Phân chia trách nhiệm

| Người | Phần chính | Phạm vi contract `flow4.md` |
|---|---|---|
| **Huy** | Nền móng dữ liệu và **sửa API của flow cũ** do đổi business rule | Phần mở đầu: API flow cũ phải sửa (X2–X15), enum lệch DB V8, việc DB V9, điểm còn mở, field BE tính, thông báo BE tự ghi |
| **Bảo** | **API mới của Flow 4** (18 endpoint + 1 luồng WebSocket) | Mục 0–9: quy ước chung, tài liệu cần cập nhật, quy tắc & state machine, object dùng chung, UC-49, UC-54, UC-51/52, UC-53, UC-62, mapping |
| **Cùng review** | DB V9, helper dùng chung, authorization, transaction, notification, test tích hợp end-to-end | Toàn bộ Flow 4 |

Phân chia này khớp hai ảnh phân công: Huy giữ phần "BE đọc trước" (thay đổi ngoài Flow 4 và hạ tầng), Bảo giữ các API nằm trong Flow 4.

**Ranh giới cần thống nhất** (vì hai phần chồng lên nhau, đây là đề xuất của file này, sửa nếu hai bạn muốn khác):

| Chủ đề | Huy làm | Bảo dùng |
|---|---|---|
| "Field BE tính" (lộ trình hiệu lực, `segment.status`, `currentSegment`, `handoverBoundaries`…) | Viết **helper dùng chung** trong `Pegaxus.Service/Common` (HUY-02) | Gọi helper trong OT1–OT4, GP1, HO3, HO5; không tự tính lại |
| "Thông báo BE tự ghi" (bảng 10 dòng) | Viết **builder/template thông báo** Flow 4: người nhận, `Type`, `Priority`, `ActionUrl`, `ReferenceType` (HUY-02) | Gọi builder trong HL1/HL2, HO3, HO5, HO6, GP3 và `Queue` trong transaction |
| Phân quyền theo role, kiểm "được phân công" (O-F4-05), ẩn field nội bộ cho Customer (O-F4-04), R1, R2 | Không làm (ngoài phạm vi của Huy) | Bảo làm ở BAO-01 và áp dụng ở mọi API |
| Cột DB V9 (B-03, B-06, B-07…) | Migration + DBML + data dictionary (HUY-01) | Đọc cột thật khi migration vào; trước đó dùng cách tạm trong contract |

## 5. Task của Huy — nền móng và sửa flow cũ

### HUY-01 — Migration DB V9

- **Contract:** bảng "Việc DB phải làm (V9, đã chốt)"; mục Enum lệch DB V8.
- **Mục đích:** Đưa các cột/enum còn ⏳ vào DB để Bảo bật các field `null` tạm thời.
- **Công việc:**
  - **B-03:** thêm `PROVIDER` vào `handover_party_type`; cột `from/to_transport_provider_id` ở `HandoverRecord` (DB owner chốt tên cột); nới ghi chú #12 thành XOR 3 nhánh (customer / employee / provider).
  - **B-06:** cột `status` ở `RoutePlanRoute` với đúng `PLANNED`, `IN_TRANSIT`, `COMPLETED`; backfill từ `actual_departure_at`/`actual_arrival_at`.
  - **B-07:** `ComplianceDossier.dossier_type` (`MAIN`, `EXTRA`), bỏ `unique(transport_id)` thay bằng unique `(transport_id, dossier_type)`; backfill `MAIN`.
  - **B-08:** `TransportPlan.origin_location_id`, `destination_location_id` (FK `Location`, nullable).
  - **B-09:** `Booking.origin_latitude/longitude`, `destination_latitude/longitude` (`decimal(10,4)`, nullable, team chốt 16/10).
  - **#13:** nới ghi chú `from/to_route_plan_route_id` cùng `RoutePlan` cho chỗ nối ở điểm rẽ BACKUP.
  - **B-04 (ảnh nhiều URL) và B-05 (tọa độ GPS khi ghi sức khỏe):** **chưa chốt**, chỉ làm sau khi team quyết định (xem HUY-07). Không tự thêm.
  - Cập nhật DBML + data dictionary (cả hai bản như lần `DropRouteChangeRequest`), test migration apply/rollback.
- **Hoàn thành khi:** migration chạy được trên PostgreSQL sạch và trên DB đã có dữ liệu V8; test migration pass; báo Bảo từng block xong để bỏ ⏳.
- **Trạng thái (16/10):** B-03, B-06, B-07, B-09 xong trong migration `20261016090000_AddFlow4Schema` (B-08 đã có từ `20261015090000_AddTransportPlanLocations`); DBML `…_v9.dbml` và data dictionary đã cập nhật. `Transport.ComplianceDossier` đã đổi thành `ComplianceDossiers` + `MainDossier` (chỉ lấy `MAIN`, hành vi cũ giữ nguyên). B-04, B-05 chưa làm. Từ nay HO5 và GP2 phải ghi `RoutePlanRoute.status` cùng với `actual_*` (xem BAO-05, BAO-07).

### HUY-02 — Helper dùng chung cho Flow 4

- **Contract:** "Field BE tính khi trả response"; "Thông báo mà BE tự ghi"; O-F4-03, O-F4-04, O-F4-05.
- **Mục đích:** Một nơi tính duy nhất các giá trị dẫn xuất để OT/GP/HO không lệch nhau.
- **Công việc:**
  - **Lộ trình hiệu lực** (`effectiveSegments`, `displayOrder`): chặng PRIMARY không `superseded_at` hoặc đã đi; có BACKUP `ACTIVE` thì chặng đã đi của primary + chặng BACKUP từ `branchSequenceNo`; RETURN `ACTIVE` thì chặng đã đi + toàn bộ RETURN; BACKUP/RETURN chưa `ACTIVE` không tính.
  - `segment.status` (đọc cột B-06; tạm suy từ `actual_*` khi chưa có cột), `currentSegment`/`isCurrent`, `routeType`, `isOutsourced`/`provider`, `departureAt`, `etaAt`, `horseCount`, `horseHealthSummary`, `activeIncidents` (`REPORTED`, `PENDING`), `complianceDossiers` (MAIN trước EXTRA).
  - `handoverBoundaries` (n chặng → n + 1 ranh giới) và `canCreate`; `availableActions` của biên bản.
  - **Builder thông báo Flow 4**: 10 dòng trong bảng "Thông báo mà BE tự ghi" (`HORSE_HEALTH`/`URGENT`, `HANDOVER`, `TRANSPORT`, `ROUTE`…), `transport_id` luôn có, `ActionUrl` đúng route FE.
  - Unit test từng công thức, đặc biệt các tổ hợp primary + BACKUP/RETURN đã đi một phần.
- **Phụ thuộc:** HUY-01 (B-06, B-07) cho đường chính; có nhánh tạm khi chưa có cột.
- **Hoàn thành khi:** có bộ test bảng-dữ-liệu cho lộ trình hiệu lực; Bảo gọi được helper mà không đọc lại công thức.
- **Trạng thái (16/10):** xong, trong `Pegaxus.Service/Common`: `TransportItinerary` (lộ trình hiệu lực, `segment.status` suy từ `actual_*`, `currentSegment`, `departureAt`/`etaAt`, `handoverBoundaries`, `canCreate`), `HandoverRules` (`MayCreate`, `availableActions`), `TransportSummaries` (`LatestPerHorse`, `Summarize`, `Active` incident); `NotificationService/TransportNotifications` (health alert, handover scheduled/completed/cancelled, GPS disabled; trả `NotificationCreateRequest`, Bảo gọi `Queue`, đã đăng ký DI scoped). Không làm: phân quyền, kiểm "được phân công" và ẩn field cho Customer (thuộc BAO-01), email `DELIVERY` (chưa có template). O-F4-33 chốt theo đề xuất: không kiểm vị trí xe.

### HUY-03 — Flow 1 và Flow 3: Booking toạ độ, TransportPlan theo Location

- **API:** Flow 1 **B1** `POST /bookings`, **B5** `PATCH /bookings/{bookingId}`, **B8** và mọi chỗ trả `Booking` (X14); Flow 3 **TP1**, **TP3**, **TP4**, **AB2** (X2–X5).
- **Công việc:**
  - X14: thêm 4 field toạ độ (cặp lat/lng phải gửi cùng nhau, `400 INVALID_COORDINATES`), trả trong object `Booking`.
  - X2: TP1 nhận `originLocationId`/`destinationLocationId` (tuỳ chọn); để trống thì khớp theo toạ độ Booking, `404 LOCATION_NOT_FOUND`.
  - O-F4-34 (đề xuất): `Location` gần nhất trong **100 m**, không có thì BE tự tạo `Location` loại `OTHER`; Booking cũ không có toạ độ thì để trống.
  - X3, X5: TP3 và AB2 trả `originLocation`/`destinationLocation` và `complianceDossiers[]` (mảng, thay object đơn). X4: TP4 thêm hai field.
  - Khi B-08/B-09 chưa có: bỏ qua field, trả `null` (theo cột "BE làm tạm").
- **Phụ thuộc:** HUY-01 (B-07, B-08, B-09); O-F4-34 cần chốt.
- **Hoàn thành khi:** test tạo/sửa Booking có và không có toạ độ, TP1 khớp/tạo mới `Location`, TP3/AB2 trả mảng hồ sơ; FE cũ chỉ vỡ ở chỗ contract đã ghi "Có".
- **Trạng thái (16/10):** xong. B1 bắt buộc đủ 4 toạ độ (FE cũ sẽ bị `400` cho tới khi FE làm map), B5 gửi theo cặp, `INVALID_COORDINATES` kiểm trong service. Toạ độ trả ở B8, AB2 và `booking` của TP3/TP4. TP1 tự khớp `Location` trong 100 m (không có thì tạo `Location` `OTHER`), TP1/TP3/TP4 trả `originLocation`/`destinationLocation` (giữ cả `originLocationId`/`destinationLocationId`), TP3/TP4 thêm `complianceDossiers[]` và `routePlans[]`, AB2 đổi `complianceDossier` thành `complianceDossiers[]`; AB1 giữ nguyên. Loại RoutePlan ở TP3/AB2 suy từ các chặng (có chặng BACKUP là BACKUP). O-F4-34 đã chốt (16/10), contract đã cập nhật.

### HUY-04 — Flow 3: RoutePlan (RP1, RP4, RP7), BACKUP hỗn hợp

- **API:** RP1 `POST /transport-plans/{id}/route-plans`, RP4 sửa RoutePlan, RP7 `POST /route-plans/{id}/legal-review`; R11, R16 (X6, X7, X13).
- **Công việc:**
  - X13: `segments[].routeType` từng chặng; BACKUP đầy đủ cùng điểm đầu/cuối primary (`422 BACKUP_NOT_ANCHORED`), chặng `PRIMARY` trong BACKUP phải trùng primary (`422 BACKUP_SEGMENT_MISMATCH`); RoutePlan trả `branchSequenceNo`, `branchLocation`; bỏ `replacesSequenceNo`; R5–R8 tính trên chính BACKUP; bỏ kiểm trùng lịch với primary cùng plan.
  - X6: tạo BACKUP không đụng `ComplianceDossier`; bỏ `409 DOSSIER_LOCKED`.
  - X7: RP7 của PRIMARY xác nhận luôn mọi BACKUP `DRAFT` cùng `TransportPlan` trong cùng transaction (O-F4-31); `RETURN` đưa `EXTRA` `DRAFT → IN_PREPARATION`, mở upload cho Customer, trả `complianceDossier` và `customerUploadEnabled = true`.
  - Giữ nguyên rule của Flow 3 còn lại (phase 2, `SCHEDULE_CONFLICT` giữa các plan khác nhau, v.v.).
- **Phụ thuộc:** HUY-01 (B-07, #13); HUY-02 dùng chung công thức điểm rẽ.
- **Hoàn thành khi:** test BACKUP hỗn hợp (tạo, sửa, confirm cùng PRIMARY), RETURN + EXTRA, rollback cùng transaction.
- **Trạng thái (16/10):** xong. RP1/RP4 nhận `segments[].routeType` (bỏ trống thì giữ loại chặng cũ cùng `sequenceNo`, rồi mới theo loại plan); loại RoutePlan suy từ các chặng; trả `branchSequenceNo`/`branchLocation`, bỏ `replacesSequenceNo`. Kiểm BACKUP: `BACKUP_NOT_ANCHORED`, `BACKUP_SEGMENT_MISMATCH`, `IDENTICAL_CONTINGENCY_ROUTE`. Tạo BACKUP không đụng hồ sơ, bỏ `DOSSIER_LOCKED`. Kiểm trùng xe giữa PRIMARY và BACKUP cùng TransportPlan được bỏ qua (RP1, RP4, PS3/PS4); RETURN giữ nguyên. RP7 theo X7: PRIMARY xác nhận luôn BACKUP `DRAFT` (`confirmedBackupRoutePlanIds`), BACKUP trực tiếp không cần hồ sơ, RETURN đưa `EXTRA` sang `IN_PREPARATION` và báo Customer upload. `Segment.status` đổi sang `PLANNED/IN_TRANSIT/COMPLETED`. Chi tiết RoutePlan của PRIMARY `ACTIVE` dùng `TransportItinerary.Effective`. RP4 sửa RETURN và RP5 hủy RETURN dựa trên `EXTRA`.

### HUY-05 — Flow 3 EC1–EC3 và Flow 2 D1/D2/D7/K1: hồ sơ `EXTRA`

- **API:** Flow 3 EC1/EC2/EC3 (X8, X9, X13b); Flow 2 **D1** `GET /bookings/{bookingId}/compliance-dossier`, **D2** `POST /transports/{transportId}/compliance-dossier`, **D7**, **K1** và mọi response trả CDos (X10–X12).
- **Công việc:**
  - EC2 `RETURN` + `APPROVE`: tạo `ComplianceDossier` loại `EXTRA` ở `DRAFT`, chỉ sao chép `DossierRequirement` của `MAIN` (không sao chép tài liệu, trạng thái `PENDING`), thay cho việc đưa `MAIN` về `DRAFT`. Chưa có B-07 thì trả `422 EXTRA_DOSSIER_NOT_SUPPORTED`.
  - EC2 `BACKUP` + `APPROVE`: gán `superseded_at` cho chặng primary **chưa đi**; không kiểm vị trí xe (O-F4-33).
  - EC3: chặn `422 RETURN_DOSSIER_NOT_APPROVED` tới khi `EXTRA` `APPROVED` (O-F4-30).
  - D1 trả `items[]` (MAIN trước EXTRA); D2 chỉ tạo `MAIN`, response thêm `dossierType`, làm rõ `409 DOSSIER_ALREADY_EXISTS`; D7/K1 thêm `dossierType` và khóa/quyền theo loại; TS không thao tác trên `MAIN` khi có Return, Customer nộp giấy tờ cho `EXTRA`.
  - `ComplianceDossier` không bao giờ quay về `DRAFT` (BR-048).
- **Phụ thuộc:** HUY-01 (B-07), HUY-04.
- **Hoàn thành khi:** vòng đời `EXTRA` đủ (`DRAFT → … → APPROVED`) có test; EC3 bị chặn khi `EXTRA` chưa duyệt; D1 trả mảng.
- **Trạng thái (16/10):** **xong.** Flow 3 (làm cùng HUY-04 để test không đỏ): EC1/EC2 theo BACKUP hỗn hợp (so sánh BR-036 trên đoạn thay thế, supersede chặng primary chưa đi, trả `branchSequenceNo`/`branchLocation`), EC2 RETURN + APPROVE tạo `EXTRA` ở `DRAFT` (kế thừa yêu cầu chưa xóa của `MAIN`, `EXTRA_DOSSIER_ALREADY_EXISTS`, thông báo TS/RC), EC3 chặn `RETURN_DOSSIER_NOT_APPROVED`, lộ trình hiệu lực dùng `TransportItinerary.Effective`. Flow 2 (Hank chọn cách B cho D1): D1 vẫn trả tổng quan hồ sơ `MAIN` (sửa lỗi `SingleOrDefault` khi có `EXTRA`), thêm `dossierType` và `complianceDossiers[]` (tóm tắt các hồ sơ của chuyến, `MAIN` trước); D7 thêm `dossierType` (cùng `complianceDossiers[]`); K1 mỗi hồ sơ một dòng, thêm `dossierCode` và `dossierType`; D2 trả `dossierType = MAIN`, `DOSSIER_ALREADY_EXISTS` chỉ khi đã có `MAIN`. Quy tắc mới: Customer không thấy hồ sơ `DRAFT` ở D1/D7 (`404 DOSSIER_NOT_FOUND`; TS/LM thấy đủ). Upload vào hồ sơ `DRAFT` vốn đã bị khóa ghi sẵn có (`409`) nên không thêm code. Các API ghi theo `dossierId` giữ nguyên; TS không ghi được `MAIN` vì khóa theo trạng thái `APPROVED` có sẵn.

### HUY-06 — Flow 6 và EC1: chỉ VND, số nguyên (SePay)

- **API:** Flow 6 **IV1–IV12**, Flow 3 **EC1** (X15).
- **Công việc:** bỏ `currency` khỏi request IV2, IV3, IV8, EC1; chỉ `VND`, số nguyên; bỏ `CURRENCY_MISMATCH`; `tax = round(subtotal × 20%)` half-up về VND nguyên; `quantity` số nguyên `≥ 1`; xử lý dữ liệu hóa đơn/biên nhận `EUR` đã có trước khi bật SePay (chuyển hoặc xóa, hỏi trước khi xóa).
- **Ghi chú:** liên quan trực tiếp các phát hiện L3 (hóa đơn VND có số lẻ) và H9 (PAY_NOW cho hóa đơn không phải VND/có số lẻ) trong `business/E2E_TestResults.md`; làm tròn xong thì xử lý luôn hai mục này.
- **Hoàn thành khi:** mọi API tiền chỉ nhận số nguyên, test làm tròn thuế, test hóa đơn cũ.
- **Trạng thái (16/10):** xong. Request IV2/IV3/IV8 và EC1 bỏ `currency` (client gửi vẫn bị bỏ qua, BE luôn ghi `VND`). Số tiền gửi lên phải là số nguyên VND: `price ≥ 1`, `quantity` nguyên `≥ 1`, `amount` biên nhận nguyên, `estimatedExtraCost` nguyên `≥ 0`; có phần thập phân (kể cả `1000.0`) thì `400 VALIDATION_ERROR` với message `Amount must be a whole number of VND`. Tính tiền: `total = quantity × price`, `tax = round(subtotal × 20%)` half-up về VND nguyên. Response trả tiền dạng số nguyên (`long`, `quantity` là `int`); nếu một số tiền lưu trong DB còn phần thập phân thì API **không cắt ngầm** mà trả `422 AMOUNT_NOT_WHOLE_VND`. Bỏ `CURRENCY_MISMATCH` ở IV1, IV2, IV3, IV8; IV1 `currency` luôn `VND`. Thông báo hiển thị `… VND` (có dấu phân cách hàng nghìn). IV11/IV12 giữ nguyên (SePay đã chỉ nhận VND nguyên, webhook so số tiền chính xác). **Không có migration dữ liệu**: dữ liệu sandbox `EUR`/số lẻ sẽ xóa tay. Kiểm trước khi deploy bằng truy vấn:

```sql
SELECT 'Invoice' AS "table", invoice_code AS ref, currency, total_amount FROM "Invoice"
 WHERE currency <> 'VND' OR total_amount <> trunc(total_amount) OR subtotal <> trunc(subtotal) OR tax_amount <> trunc(tax_amount)
UNION ALL
SELECT 'InvoiceItem', i.invoice_code, NULL, x.line_amount FROM "InvoiceItem" x JOIN "Invoice" i USING (invoice_id)
 WHERE x.quantity <> trunc(x.quantity) OR x.unit_price <> trunc(x.unit_price) OR x.line_amount <> trunc(x.line_amount)
UNION ALL
SELECT 'Receipt', receipt_code, currency, amount FROM "Receipt" WHERE currency <> 'VND' OR amount <> trunc(amount);
```

### HUY-07 — Điểm còn mở, đối chiếu enum, sửa chữ tài liệu

- **Contract:** "Điểm còn mở cần team chốt", "Enum lệch DB V8", "Chỉ sửa chữ trong tài liệu (không đổi API)".
- **Công việc:**
  - Đưa **O-F4-33** (xe đã qua điểm rẽ khi chuyển BACKUP) và **O-F4-34** (khớp `Location` theo toạ độ) ra họp để chốt trước khi viết HUY-03/HUY-05; ghi quyết định vào cột "Quyết định".
  - Đưa **B-04** (có giữ geotag/`captured_at`/mô tả từng ảnh không) và **B-05** (giữ hay bỏ GPS khi ghi sức khỏe) ra họp; kết quả quyết định có làm HUY-01 hay không.
  - Các lệch enum cần sửa ở UC/screen/DB: E1 (`VEHICLE_DRIVER` → `DRIVER`), E2 (trạng thái chặng), E5 (`PROVIDER`), E7 (comment `IncidentReport.category`), E10 (`actual_start_at` → `actual_departure_at`). Phần chữ của UC/screen thuộc Bảo (BAO-08); Huy chỉ sửa DBML và Flow 1/2/3/6 contract.
  - Sửa chữ các contract Flow 1, 2, 3, 6 theo mục "Chỉ sửa chữ" (không đổi API).
- **Hoàn thành khi:** cột "Quyết định" của O-F4-33/34 có ✅ hoặc ✏️; B-04/B-05 có kết luận; các contract flow cũ khớp mục X.
- **Trạng thái (16/10):** xong phần của Huy. O-F4-33/34 đã ✅ (chốt 16/10, theo đề xuất). Contract `flow1.md` (toạ độ ở object `Booking`, B1, B5, `INVALID_COORDINATES`), `flow2.md` (D1/D2/D7/K1: `dossierType`, `complianceDossiers[]`, bỏ "unique 1-1"), `flow3.md` (BACKUP hỗn hợp, RETURN/EXTRA, EC1–EC3, RP1/RP7) và `flow6.md` (chỉ VND số nguyên, bỏ `currency` ở request, bỏ `CURRENCY_MISMATCH`, SePay) đã khớp mục X. DBML v9: sửa comment `IncidentReport.category` (E7, đủ 4 giá trị). **Còn lại, không thuộc Huy:** B-04 (nhiều URL ảnh) và B-05 (GPS khi ghi sức khỏe) vẫn chờ team chốt, chưa làm; chữ trong UC/screen (E1, E2, E5, E10) thuộc Bảo (BAO-08).

## 6. Task của Bảo — API Flow 4

> Tạo các module `Service` partial theo convention, gợi ý tên: `TransportTrackingService` (OT, GP1), `HorseHealthService` (HH, HL), `LocationTrackingService` (GP2, GP3 + hub), `HandoverService` (HO). Tái dùng `NotificationService`, `OutboxService`, `CloudinaryService`/`UploadService`, `LocationService`, helper của HUY-02.

### BAO-01 — Nền móng module Flow 4 (Mục 0, 2, 3)

- **Contract:** Mục 0 Quy ước chung, Mục 2 (enum 2.1, state machine 2.2, quy tắc R1–R16, ma trận quyền 2.4), Mục 3 (3.1–3.10 object dùng chung).
- **Công việc:**
  - DTO/response cho `CrewMember`, `LocationBrief`, `ProviderBrief`, `TrackingSegment`, `HandoverBoundary`, `ActiveIncident`, `HealthLogSummary`, `HealthLog`, `HandoverRecord`, `HandoverRecordListItem`.
  - Policy theo ma trận quyền; lỗi chung `VALIDATION_ERROR`, `FORBIDDEN`, `TRANSPORT_NOT_FOUND`, `INVALID_TRANSPORT_STATUS` (R2: chỉ `READY`, `IN_TRANSIT`, `COMPLETED`).
  - Kiểm "được phân công" của Driver/Escort (O-F4-05): `driver_employee_id` hoặc `escort_employee_id` của ít nhất một chặng chưa bị `superseded_at` mà chưa đi, thuộc RoutePlan `CONFIRMED`/`ACTIVE`/`COMPLETED`. Ẩn field nội bộ cho Customer (O-F4-04): `veterinarianNote`, `phone` Driver/Escort, `note` và `vehicles` của chặng, `description` sự cố, biên bản ngoài `PICKUP`/`DELIVERY`.
  - Upload `multipart/form-data` dùng chung (R14, O-F4-11): ảnh JPG/JPEG/PNG ≤ 5 MB, chữ ký PNG ≤ 200 KB, `400 INVALID_IMAGE`; xóa tệp mồ côi khi ghi DB lỗi; **lỗi Cloudinary phải ra lỗi có mã, không 500** (xem L15).
  - Phân trang/sort như Flow 3 (`pageIndex`, `pageSize` mặc định 20, `sortBy` dạng `departureAt:asc`); `serverTime`.
- **Hoàn thành khi:** DTO khớp contract từng field; test policy cho cả 6 role.

### BAO-02 — Xem tiến độ hành trình (UC-49)

- **API:** OT1 `GET /transports/ongoing` (LM, RC, TS) · OT2 `GET /transports/assigned-to-me?status=READY,IN_TRANSIT` (DRV, ESC) · OT3 `GET /transports/{transportId}/overview` · OT4 `GET /transports/{transportId}/segments`.
- **Công việc:**
  - OT1: filter/sort/pagination, `horseHealthSummary`, `activeIncidentCount`. LM/RC/TS thấy **mọi** Transport (khác Flow 3 R1).
  - OT2: chỉ chuyến được phân công (O-F4-05).
  - OT3 (Tab 1): tổng quan, `currentSegment`, `routeType`, `complianceDossiers[]` (MAIN trước EXTRA), `activeIncidents` (liên kết chi tiết vô hiệu tới khi Flow 5 có route), `etaAt`; bản Customer ẩn field nội bộ.
  - OT4 (Tab 2): chặng hiệu lực + `handoverBoundaries` (`PICKUP`, `TRANSFER`, `DELIVERY`), `existingHandover`, `canCreate`.
  - Chỉ hiển thị `provider` và trạng thái chặng suy ra cho chặng thuê ngoài, **không** có "trạng thái tiếp nhận" (O-F4-15).
- **Phụ thuộc:** BAO-01, HUY-02 (lộ trình hiệu lực), HUY-01 (B-06, B-07) để bỏ giá trị tạm.
- **Hoàn thành khi:** UC-49 AC-001…AC-004, ALT-01…03, EXC-01/02 pass; Customer chỉ thấy chuyến của mình (404 chuyến người khác); test chuyến có BACKUP đã `ACTIVE`.

### BAO-03 — Xem sức khỏe ngựa (UC-54)

- **API:** HH1 `GET /transports/{transportId}/horse-health` · HH2 `GET /transports/{transportId}/horses/{horseId}/health-logs` · HH3 `GET /horse-health-logs/{horseHealthLogId}`.
- **Công việc:** HH1 accordion mỗi ngựa với `latestLog`, `latestHealthStatus`, `latestNote` (`general_note`, rỗng thì `behavior_note`); HH2 lịch sử có phân trang; HH3 chi tiết (`checkedBy`, `treatmentProvided`, `medicationGiven`, `photos[]` tối đa 1 phần tử tới B-04, `gpsCoordinates` = `null` tới B-05). Customer ẩn `veterinarianNote`.
- **Phụ thuộc:** BAO-01, HUY-02.
- **Hoàn thành khi:** UC-54 AC-001…AC-004, ALT-01/02, EXC-01 pass.

### BAO-04 — Ghi nhật ký sức khỏe và ảnh (UC-51, UC-52)

- **API:** HL1 `POST /transports/{transportId}/horse-health-logs` · HL2 `POST …/horse-health-logs/mark-all-normal` · HL3 ⏳ `POST …/{horseHealthLogId}/photos` (chưa làm, chờ B-04).
- **Công việc:**
  - Chỉ ESC được phân công; Transport `READY`/`IN_TRANSIT`; `horseId` thuộc `BookingHorse` (`422 HORSE_NOT_IN_TRANSPORT`).
  - Bắt buộc `logType`, `healthStatus`, `hydrationStatus`; `veterinarianNote` chỉ khi `veterinarianRequired = true`; sinh hiệu ngoài khoảng → `422 VITAL_SIGNS_OUT_OF_RANGE` (nhiệt độ 30–43 °C, nhịp tim 10–200, nhịp thở 2–100); `checkedAt` không tương lai quá 5 phút.
  - Bất biến: không API sửa/xóa (O-F4-12). Chống trùng khi gửi lại: cùng (`transportId`, `horseId`, `employeeId`, `logType`, `checkedAt`) → trả bản ghi cũ `200` (O-F4-07). `treatmentProvided`, `medicationGiven` tuỳ chọn (O-F4-19).
  - R5: `CRITICAL` hoặc `veterinarianRequired` → `Notification` `URGENT` cho mọi LM `is_active` và RC được phân công trong cùng transaction; HL2 chỉ một thông báo cho cả loạt. Response `effects.canReportIncident = true` khi `CRITICAL` (không tự tạo `IncidentReport`).
  - HL2: một ảnh toàn cảnh dùng chung `photo_url` cho mọi bản ghi tạo ra (O-F4-14).
  - Field ⏳: B-04 → tối đa 1 ảnh; B-05 → bỏ qua `latitude`/`longitude`.
- **Phụ thuộc:** BAO-01, HUY-02 (builder thông báo).
- **Hoàn thành khi:** UC-51 AC-001…AC-004, ALT-01, UC-52 AC-001…AC-003, EXC-01 pass; rollback khi lưu ảnh lỗi; test gửi lại không tạo trùng.

### BAO-05 — Theo dõi vị trí GPS (UC-53)

- **API:** GP1 `GET /transports/{transportId}/tracking` (LM, RC, TS, CUS) · GP2 `POST …/locations` (DRV) · GP3 `POST …/locations/permission-denied` (DRV) · luồng WebSocket theo chuyến (Mục 7.3).
- **Công việc:**
  - GP2: **không lưu DB**; Transport `IN_TRANSIT`; giữ điểm mới nhất trong bộ nhớ (singleton, thread-safe); phát tới người xem; geofence bán kính **500 m** (cấu hình, không hard-code) tới `toLocation` của chặng hiệu lực: ghi `actual_arrival_at` chặng nếu còn `null` (đồng thời `RoutePlanRoute.status = COMPLETED`), chặng cuối thêm `Transport.actual_arrival_at`; **không** ghi `actual_departure_at` (chỉ HO5).
  - GP1: `truck` = điểm GP2 mới nhất (`null` nếu chưa có hoặc BE vừa restart), `plannedRoute` từ `Location`, `nextStop`, `etaAt` kế hoạch; DRV/ESC → `403`.
  - GP3: tạo `Notification` cho RC, mỗi (Transport, Driver) một lần trong 10 phút.
  - Kênh realtime: dùng SignalR sẵn có, thêm hub/group theo `transportId` (hiện BE có `NotificationHub` và `ComplianceDossierHub`); chỉ LM/RC/TS và Customer sở hữu Booking được nối, DRV/ESC → `403`; payload theo 7.3, không chứa ghi chú nội bộ. **Tên hub/event do Bảo chốt khi code**, báo lại FE.
  - Khoảng cách còn lại, ETA theo xe, tín hiệu `LIVE/DELAYED/LOST` do **FE** tính, BE không làm.
- **Phụ thuộc:** BAO-01, HUY-02.
- **Hoàn thành khi:** UC-53 AC-001…AC-004, ALT-01/02, EXC-01 pass; test geofence (vào/ra bán kính, chặng giữa và chặng cuối, không ghi đè khi đã có giá trị); test quyền nối hub.

### BAO-06 — Biên bản bàn giao: xem, bắt đầu, hủy (UC-62)

- **API:** HO1 `GET /transports/{transportId}/handover-records` · HO2 `GET /handover-records/{handoverRecordId}` · HO4 `POST …/start` · HO6 `POST …/cancel`.
- **Công việc:**
  - HO1/HO2: Customer chỉ thấy `PICKUP`/`DELIVERY` của Booking mình (loại khác trả `404 HANDOVER_RECORD_NOT_FOUND`), ẩn field nội bộ; `availableActions` theo helper.
  - HO4: `PLANNED → IN_PROGRESS`. HO6: chỉ LM/RC, `cancellationReason` ≥ 10 ký tự, biên bản `PLANNED`/`IN_PROGRESS`, `lastUpdatedAt` → `409 HANDOVER_MODIFIED`; `COMPLETED`/`CANCELLED` bất biến → `409 INVALID_HANDOVER_STATUS`; thông báo HO6.
- **Phụ thuộc:** BAO-01, HUY-02.
- **Hoàn thành khi:** state machine 2.2 có test từng chuyển; UC-62 ALT-03 pass.

### BAO-07 — Biên bản bàn giao: tạo và hoàn tất (HO3, HO5)

- **API:** HO3 `POST /transports/{transportId}/handover-records` · HO5 `POST /handover-records/{handoverRecordId}/complete` (`multipart/form-data`).
- **Công việc:**
  - HO3: người tạo hợp lệ (LM, RC, hoặc Driver/Escort được phân công chặng `from`/`to`); cặp chặng theo ranh giới (`422 INVALID_SEGMENT_PAIR`); chống trùng (`409 HANDOVER_ALREADY_EXISTS` + `value.handoverRecordId`); bên giao/nhận **do BE suy ra** (R8), chỉ `OTHER` client gửi; `sequenceNo = max + 1` kể cả bản đã hủy, retry khi trùng; `handoverCode = HO-YYYYMMDD-XXXX`; `startNow` = true thì `IN_PROGRESS`, false thì `PLANNED` và thông báo cho bên giao/nhận; `TRANSFER` ở ranh giới có chặng thuê ngoài → `422 OUTSOURCED_SEGMENT`; loại cần `PROVIDER` khi chưa có B-03 → `422 HANDOVER_TYPE_NOT_SUPPORTED`; `BORDER_HANDOVER` xử lý như `TRANSFER` (Driver ↔ Driver).
  - HO5: bắt buộc `horseConditionNote`, `documentHandoverNote`, `equipmentHandoverNote`, hai ảnh chữ ký (`400 SIGNATURE_REQUIRED`); `discrepancyNote` tuỳ chọn; `lastUpdatedAt`.
  - **Hiệu ứng Mục 8.5 trong một transaction:** `PICKUP` → `Transport READY → IN_TRANSIT` + `actual_departure_at`, chặng 1 `actual_departure_at` và `status = IN_TRANSIT`, RoutePlan chính `CONFIRMED → ACTIVE`, `TransportPlan APPROVED → IN_PROGRESS`, xe `ASSIGNED → IN_USE`; `TRANSFER`/`BORDER_HANDOVER` → chặng `from.actual_arrival_at` nếu còn `null` (kèm `status = COMPLETED`), chặng `to.actual_departure_at` (kèm `status = IN_TRANSIT`); `DELIVERY` → `Transport COMPLETED`, `completed_at`, RoutePlan `ACTIVE → COMPLETED`, `TransportPlan IN_PROGRESS → COMPLETED`, xe `IN_USE → AVAILABLE` nếu hết chặng chưa xong, mọi `actual_arrival_at` chỉ khi còn `null`. Bước không áp dụng được thì bỏ qua, không lỗi.
  - Thông báo HO5 (Customer, LM/RC, Driver/Escort chặng `to`) và `OutboxMessage` email cho Customer khi `DELIVERY`.
  - Không chặn tạo biên bản vì thiếu `actual_arrival_at` ở chặng trước (O-F4-01).
- **Phụ thuộc:** BAO-06, BAO-01, HUY-02, HUY-01 (B-03 cho `CARRIER_HANDOVER`).
- **Hoàn thành khi:** UC-62 AC-001…AC-006, ALT-01/02, EXC-01/02 pass; test rollback khi một bước hiệu ứng lỗi; test đồng thời hai request cùng cặp chặng; test full `PICKUP → TRANSFER → DELIVERY` trên dữ liệu thật.

### BAO-08 — Đồng bộ tài liệu và mapping (Mục 1, 9)

- **Công việc:** sửa UC/screen theo bảng "Tài liệu khác cần cập nhật": `VEHICLE_DRIVER` → `DRIVER` (UC-49 ba chỗ, UC-53, UC-54, screen §2, 3, 5, 7, 8, 12); UC-49/UC-53 bỏ phụ thuộc UC-50; UC-51 bước 7 và Preconditions; UC-52 NFR; UC-62 (bước 9, ALT-02, Precondition 1 và 3, chuyển file vào `flow4/`); screen §4 `[DEPRECATED]`, §11, §12. Đối chiếu bảng Mapping UC → API với code đã làm.
- **Hoàn thành khi:** không còn chỗ UC/screen mâu thuẫn contract trong danh sách Mục 1.

## 7. Handoff giữa Huy và Bảo

| Mốc | Huy bàn giao | Bảo thực hiện tiếp |
|---|---|---|
| H1 | Migration V9 (B-03, B-06, B-07, B-08, B-09, #13) áp được | Bỏ giá trị tạm; bật `CARRIER_HANDOVER`, `segment.status` đọc cột, `dossierType` |
| H2 | Helper dùng chung (lộ trình hiệu lực, boundary, phân công, builder thông báo, redact) | OT1–OT4, HH1–HH3, GP1, HO1–HO6 gọi helper |
| H3 | RP1/RP4/RP7 BACKUP hỗn hợp + EC2 gán `superseded_at` | OT4, HO3, HO5 đọc đúng lộ trình khi có BACKUP `ACTIVE` |
| H4 | Booking toạ độ + TransportPlan theo `Location` | GP1 `plannedRoute` và geofence dùng `Location` của chặng |
| H5 | Quyết định B-04, B-05 | Bảo mở HL3 / thêm GPS vào HL1, HH* hoặc bỏ hẳn |

Bảo **không phải chờ** Huy để bắt đầu: BAO-01, HL1/HL2, GP2/GP3 + hub, HO1/HO2/HO4/HO6 làm trước bằng cách tạm trong contract; những API phụ thuộc lộ trình hiệu lực (OT, GP1, HO3, HO5) làm sau khi HUY-02 có bản đầu.

Mỗi handoff có integration test chạy qua API thật, không chỉ mock service nội bộ.

## 8. Shared task và Definition of Done

- Cùng review migration V9 (ảnh hưởng cả hai) trước khi merge; DB owner chốt tên cột B-03.
- Một đường dữ liệu thống nhất cho `actual_departure_at`/`actual_arrival_at`: chỉ HO5 và geofence GP2 được ghi, không có endpoint thứ ba.
- Mỗi API: đúng role, đúng trạng thái, đúng mã lỗi trong contract; transaction atomic; notification queue trong transaction, flush sau commit, không gửi trùng.
- Unit test business rule; integration test transaction/concurrency; contract test response/error; `dotnet build` và `dotnet test` xanh, kiểm tra Swagger.
- Test thủ công/E2E full flow trên dữ liệu seed tách biệt, không dùng `.env` thật.

## 9. Trình tự thực hiện và nghiệm thu

1. Cùng chốt: B-04, B-05, O-F4-33, O-F4-34; tên cột B-03; tên hub/event realtime.
2. Huy: HUY-01 (migration) và HUY-02 (helper). Bảo song song: BAO-01, rồi BAO-04, BAO-05 phần GP2/GP3, BAO-06 phần HO1/HO2/HO4/HO6.
3. Huy: HUY-03 → HUY-04 → HUY-05 → HUY-06 (flow cũ). Bảo: BAO-02, BAO-03 khi HUY-02 có bản đầu.
4. Bảo: BAO-05 (GP1 + geofence), BAO-07 (HO3, HO5) sau khi lộ trình hiệu lực ổn định.
5. Bảo: BAO-08 (đồng bộ tài liệu).
6. Cùng chạy full flow:

   `Transport READY → HL1/HL2 (PRE_TRIP) → HO3/HO5 PICKUP → GP2 + OT3/OT4/HH1 → HL1 (ROUTINE) → HO3/HO5 TRANSFER → HL1 (POST_TRIP) → HO3/HO5 DELIVERY`

   kèm hai nhánh: chuyển sang BACKUP giữa chuyến (EC1/EC2 → OT4 hiển thị đúng chặng) và RETURN có hồ sơ `EXTRA`.

Nghiệm thu đạt khi 18 endpoint + luồng WebSocket đúng contract, mọi API flow cũ ở mục X đã sửa, không còn field ⏳ nào mà DB đã có cột, và full flow chạy end-to-end không lỗi.

## 10. Bảng tổng hợp UC → task

| UC | Task | Người |
|---|---|---|
| UC-49 | BAO-02 (+ BAO-03, BAO-05, BAO-06 cho các tab) | Bảo |
| UC-51, UC-52 | BAO-04 | Bảo |
| UC-53 | BAO-05 | Bảo |
| UC-54 | BAO-03 | Bảo |
| UC-62 | BAO-06, BAO-07 | Bảo |
| UC-50 | Không có API (`NOT_USE`) | — |
| Flow 1 B1/B5/B8 | HUY-03 | Huy |
| Flow 2 D1/D2/D7/K1 | HUY-05 | Huy |
| Flow 3 TP1/TP3/TP4/AB2 | HUY-03 | Huy |
| Flow 3 RP1/RP4/RP7 | HUY-04 | Huy |
| Flow 3 EC1/EC2/EC3 | HUY-05 (EC1 tiền: HUY-06) | Huy |
| Flow 6 IV1–IV12 | HUY-06 | Huy |
| DB V9, thông báo, field BE tính | HUY-01, HUY-02 | Huy |

## 11. Issue và branch đề xuất

Gom theo aggregate, không tách mỗi endpoint một issue.

**Huy**

| Issue | Task | Branch |
|---|---|---|
| [BE] - DB V9 migration | HUY-01 | `feature/flow4-db-v9` |
| [BE] - Flow 4 shared helpers | HUY-02 | `feature/flow4-shared-helpers` |
| [BE] - Booking coordinates & TransportPlan Location | HUY-03 | `feature/booking-coordinates-plan-location` |
| [BE] - Hybrid BACKUP route plan | HUY-04 | `feature/hybrid-backup-route-plan` |
| [BE] - EXTRA compliance dossier & return | HUY-05 | `feature/extra-dossier-return` |
| [BE] - VND integer money | HUY-06 | `feature/vnd-integer-money` |

**Bảo**

| Issue | Task | Branch |
|---|---|---|
| [BE] - Transport progress (Tab 1–2) | BAO-01, BAO-02 | `feature/transport-progress` |
| [BE] - Horse health view & log | BAO-03, BAO-04 | `feature/horse-health` |
| [BE] - GPS tracking & realtime | BAO-05 | `feature/gps-tracking` |
| [BE] - Handover records | BAO-06, BAO-07 | `feature/handover-records` |
| [DOC] - Flow 4 docs sync | BAO-08 | `docs/flow4-sync` |
