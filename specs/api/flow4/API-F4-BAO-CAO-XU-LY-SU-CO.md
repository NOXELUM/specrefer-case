---
id: API-F4-BAO-CAO-XU-LY-SU-CO
links:
  depends_on:
    - ref: BR-048
      why: "Hồ sơ pháp lý khi xử lý sự cố"
    - ref: BR-050
      why: "Kiểm tra ngưỡng sinh hiệu"
    - ref: BR-051
      why: "Phát cảnh báo khẩn cấp"
  required_by:
    - ref: UC-68
      why: "API IN1–IN12: báo cáo và xử lý sự cố"
    - ref: UC-69
      why: "API IN1–IN12: báo cáo và xử lý sự cố"
    - ref: UC-70
      why: "API tiếp nhận và xem sự cố, mục 9.2"
    - ref: UC-71
      why: "API IN9: đóng sự cố sau quyết toán"
---
# API-F4-BAO-CAO-XU-LY-SU-CO: 9. Báo cáo & xử lý sự cố (UC-68, UC-69, UC-70, UC-71)
Nguồn: archive/split-sources/api/flow4.md:1593-2656
Mã endpoint: IN1, IN2, IN3, IN4, IN5, IN6, IN12, IN7, IN8, IN9, IN10, IN11
## 9. Báo cáo & xử lý sự cố (UC-68, UC-69, UC-70, UC-71)

### 9.0. Enum, State machine, Quy tắc & Ma trận quyền sự cố

Mọi enum dùng **đúng giá trị DB V9** (đã đối chiếu `racehorse_transport_physical_erd_final_v9.dbml`).

| Enum (DB)                                       | Giá trị                                                                                                                     | Ghi chú                                                                                                                                       |
| ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `incident_category`                             | `VEHICLE, HORSE_HEALTH, BOTH, ROUTE_CHANGE`                                                                                 | IN1 ghi `VEHICLE`/`BOTH`; IN2 ghi `HORSE_HEALTH`. `ROUTE_CHANGE` **không** có API tạo trong Flow 4 (chỉ đọc nếu DB đã có)                     |
| `incident_severity`                             | `LOW, MEDIUM, HIGH, CRITICAL`                                                                                               | IN1, IN2, IN3: cả 4                                                                                                             |
| `incident_status`                               | `REPORTED, PENDING, RESOLVED, CANCELLED`                                                                                    | `REPORTED`, `PENDING` = đang xử lý. Flow 4 ghi `REPORTED` (IN1/IN2), `PENDING`, `RESOLVED` (IN9, IN11), `CANCELLED` (IN10) |
| `vehicle_incident_type`                         | `BREAKDOWN, ACCIDENT, TIRE_DAMAGE, ENGINE_FAILURE, TEMPERATURE_CONTROL_FAILURE, EQUIPMENT_FAILURE, OTHER`                   |                                                                                                                                               |
| `horse_incident_type`                           | `INJURY, DEHYDRATION, RESPIRATORY_ISSUE, FEVER, STRESS, COLIC, FATIGUE, OTHER`                                              |                                                                                                                                               |
| `emergency_cost_category`                       | `VETERINARY, MEDICATION, VEHICLE_REPAIR, TOWING, REPLACEMENT_VEHICLE, EMERGENCY_STABLE, ROUTE_CHANGE, ACCOMMODATION, OTHER` |                                                                                                                                               |
| `emergency_cost_status`                         | `PENDING, APPROVED, REJECTED, CANCELLED`                                                                                    |                                                                                                                                               |
| `approval_decision`                             | `APPROVED, REJECTED`                                                                                                        | Cột `CostApprovalDecision.decision`                                                                                                           |
| `vehicle_status`                                | `AVAILABLE, ASSIGNED, IN_USE, MAINTENANCE, INACTIVE, SUSPENDED, OUT_OF_SERVICE`                                             | CO5 ghi `OUT_OF_SERVICE` khi LM duyệt `REPLACEMENT_VEHICLE`                                                                                                                 |
| `horse_health_log_type` / `horse_health_status` | `INCIDENT_FOLLOWUP` / `AT_RISK`, `CRITICAL`                                                                                 | IN2/IN3 ghi `HorseHealthLog`                                                                                                        |
| `transport_status`                              | `CREATED, PLANNING, READY, IN_TRANSIT, COMPLETED, CANCELLED`                                                                | Flow 4 **đọc**: ghi sự cố/chi phí khi `IN_TRANSIT`; đóng sự cố khi `IN_TRANSIT` hoặc `COMPLETED`                                              |
| `route_type` / `route_plan_status`              | `PRIMARY, BACKUP, RETURN` / (xem Flow 3)                                                                                    | RT1 đọc; kích hoạt do Flow 3                                                                                                                  |
| `employee_role`                                 | (gồm) `LOGISTICS_MANAGER, FLEET_ROUTE_COORDINATOR, TRANSPORT_SPECIALIST, DRIVER, ESCORT`                                    |                                                                                                                                               |
| `notification_type`                             | (gồm) `INCIDENT, HORSE_HEALTH, EMERGENCY_COST, ROUTE`                                                                       |                                                                                                                                               |
| `notification_priority`                         | `LOW, NORMAL, HIGH, URGENT`                                                                                                 | Flow 4 dùng `NORMAL`, `HIGH`, `URGENT`                                                                                                        |

> **Không phải enum DB (khái niệm của API):** `availableActions` (R15); `hold.status` = `ACTIVE`, `EXPIRED`; `checks[].code` (RT1); `suggestedAction` (RT2) = `HOLD`, `RETURN`.

#### 9.0.2. State machine

```text
Sự cố (IncidentReport)
                    tự động               IN9 resolve
 IN1 / IN2 ──► REPORTED ─────────────────► PENDING ─────────────► RESOLVED   (bất biến)
                  │                           │
                  └───────────────────────────┴── IN9 cũng được gọi từ REPORTED
 IN11 self-resolve (DRV/ESC, chỉ từ REPORTED, chưa có chi phí): REPORTED ──► RESOLVED   (bất biến)
 IN12 raise-severity: không đổi status, đổi mức độ nghiêm trọng (nâng: LM, RC, DRV, ESC; hạ: chỉ LM)
 IN10 cancel (báo nhầm: LM khi REPORTED/PENDING; DRV/ESC khi REPORTED và chưa có chi phí): REPORTED / PENDING ──► CANCELLED (bất biến)

Yêu cầu chi phí (EmergencyCostRequest)
                 CO5 APPROVE ──► APPROVED   (có CostApprovalDecision, approved_amount > 0)
 CO1 ──► PENDING ─ CO5 REJECT ───► REJECTED   (có CostApprovalDecision, approved_amount = 0)
                 CO4 ───────────► CANCELLED  (người đề xuất, không có decision)
```

`RESOLVED`, `CANCELLED` (sự cố) và `APPROVED`, `REJECTED`, `CANCELLED` (yêu cầu chi phí) là trạng thái cuối. Một sự cố có **nhiều** yêu cầu chi phí (N-1); mỗi yêu cầu có **tối đa một** `CostApprovalDecision` (1-1, `emergency_cost_request_id` `unique`).

#### 9.0.3. Quy tắc

| #   | Quy tắc                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| R1  | **Phân quyền (ma trận ở Mục 2.4).** Server luôn kiểm tra role và phạm vi, không chỉ ẩn nút ở FE. `LM` xem/ghi mọi sự cố. `RC`, `TS` xem mọi sự cố (Flow 4 R1: "LM, RC, TS xem mọi Transport"); `RC` chỉ **ghi** trên Transport mình được phân công Transport Plan. `DRV`, `ESC` chỉ Transport được phân công; ngoài ra xem được sự cố do chính mình báo. `CUS` chỉ gọi được **IN8** (ẩn chi phí / nút / SĐT) cho sự cố `HIGH` / `CRITICAL` của Booking mình; mọi API khác `403`. Người ngoài phạm vi: DRV/ESC `403`; sự cố ngoài phạm vi đọc: `404 INCIDENT_NOT_FOUND`.                                                                                                                                                                                                                                                                                                                                                                                                            |
| R2  | **Điều kiện Transport:** tạo sự cố (IN1, IN2) và yêu cầu chi phí (CO1) chỉ khi `Transport.status = IN_TRANSIT` (UC-68/69/60 Precondition), nếu không `409 INVALID_TRANSPORT_STATUS`. Bổ sung sự cố (IN3, IN4, IN5), quyết định chi phí (CO5), hủy yêu cầu (CO4), đóng sự cố (IN9) và hủy sự cố (IN10) **không** đòi `IN_TRANSIT` (vì có thể sau khi `COMPLETED`), chỉ đòi trạng thái sự cố/yêu cầu hợp lệ.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| R3  | **Trạng thái sự cố:** mọi API ghi trên sự cố `RESOLVED`/`CANCELLED` (trừ đọc) → `422 INVALID_INCIDENT_STATUS`. Tạo yêu cầu chi phí chỉ khi sự cố `REPORTED`/`PENDING` (UC-60 EXC-01).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| R4  | **Sự cố xe (IN1):** `vehicleId` phải là xe của **chặng hiện tại** (`IN_TRANSIT`: có `actual_departure_at`, chưa có `actual_arrival_at`; mục C8 ở đầu file) hoặc một chặng đã/đang gán cho Transport (`RoutePlanRouteVehicle`), nếu không `422 VEHICLE_NOT_IN_TRANSPORT`. **Sửa 27/10: IN1 không đổi `Vehicle.status`** (`effects.vehicleStatusChanged` luôn `false`, `vehicle.status` trong response giữ trạng thái hiện có, thường `IN_USE`). Xe chỉ sang `OUT_OF_SERVICE` ở CO5, khi LM `APPROVE` chi phí `REPLACEMENT_VEHICLE` của sự cố báo `vehicleOperable = false` **và** `replacementVehicleRequired = true` (cùng transaction, khóa dòng xe); từ chối, xe còn chạy được, hoặc chi phí loại khác thì xe giữ nguyên. Xe **không** tự trở lại `AVAILABLE` khi sự cố đóng; RC dùng API trạng thái xe của Flow 3 (VH, UC-56). `category = BOTH` → `severity` ép `CRITICAL` (E6). `incidentType = TEMPERATURE_CONTROL_FAILURE` luôn `URGENT` về thông báo. `description` ≥ 10 ký tự (UC-68 EXC-02).                                                                                                                                                                                                                                                                                                                       |
| R5  | **Sự cố ngựa (IN2, IN3):** mỗi `horses[].horseId` phải thuộc `BookingHorse` của Booking (`422 HORSE_NOT_IN_TRANSPORT`) và không trùng nhau trong cùng request. `conditionDescription` ≥ 10 ký tự. Ảnh **không bắt buộc**, ≤ 5. Sinh hiệu: chặn ngoài khoảng (`422 VITAL_SIGNS_OUT_OF_RANGE`); trong khoảng chặn nhưng ngoài ngưỡng bình thường BR-050 (thân nhiệt `37.5–38.5`, nhịp tim `28–44`, nhịp thở `8–16`) → vẫn lưu, trả `vitalWarnings[]`. `severity` nhận cả 4 mức. `isolationRequired` (screen §4) chưa có cột: . `horseTransportable` tri-state: `true`, `false`, `null` (cần theo dõi thêm). Mỗi detail tạo một `HorseHealthLog`. Thông báo sự cố ngựa luôn `URGENT` (BR-051, R7).                                                                                                                                                                                                                     |
| R6  | **Bất biến hồ sơ y tế (BR-051):** không có API xóa. IN5 không sửa sinh hiệu, `symptoms`, `conditionDescription`, `incidentType`, `firstAidProvided`, `veterinarianRequired`: gửi các field này → `422 IMMUTABLE_MEDICAL_RECORD`. `outcomeNote`, `medicationGiven`, `veterinarianInstruction` **chỉ nối thêm**. `veterinarianContactedAt` chỉ đặt được khi đang `null`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| R7  | **Mức ưu tiên thông báo:** IN1 → `URGENT` nếu `severity ∈ {HIGH, CRITICAL}` hoặc `incidentType = TEMPERATURE_CONTROL_FAILURE` hoặc `category = BOTH`, ngược lại `HIGH`; IN2/IN3 → `URGENT`; CO1 → `HIGH`; RT2 → `URGENT`. `URGENT` đồng thời ghi `OutboxMessage` email cho LM (UC-70 ALT-03). Người nhận nội bộ theo bảng Thông báo.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| R8  | **Atomic:** mỗi API ghi lưu `IncidentReport` + detail + `HorseHealthLog` + `Vehicle.status` + `EmergencyCostRequest`/`CostApprovalDecision` + `Notification`/`AccountNotification`/`OutboxMessage` bằng **một** `SaveChanges`/transaction; lỗi thì rollback toàn bộ. Tệp ảnh lưu trước, lỗi ghi DB thì xóa tệp mồ côi (như Flow 4 R14). `FlushAsync` đẩy SignalR chỉ chạy sau commit.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| R9  | **Vị trí sự cố:** `locationId` hoặc (`latitude` + `longitude`) bắt buộc một trong hai; thiếu cả hai → `400 VALIDATION_ERROR`. `locationId` không tồn tại/xóa mềm → `404 LOCATION_NOT_FOUND`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| R10 | **Yêu cầu chi phí (CO1):** người tạo `DRV`/`ESC` (được phân công) hoặc `RC` (được phân công). `requestedAmount` số nguyên VND `> 0`; `description`, `justification` ≥ 10 ký tự. Một sự cố nhiều yêu cầu (N-1) và **không** giới hạn số lần/loại (UC-60 ALT-01). Mọi yêu cầu vào `PENDING`, chờ LM.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| R11 | **Quyết định chi phí (CO5):** chỉ `LM`. `APPROVE`: `approvedAmount` số nguyên `> 0` và `≤ requestedAmount` (mặc định = `requestedAmount` nếu không gửi); nhỏ hơn thì bắt buộc `decisionReason` ≥ 10 ký tự (UC-61 ALT-02). `REJECT`: `decisionReason` ≥ 10 ký tự, `approvedAmount = 0`. Request đã `APPROVED`/`REJECTED`/`CANCELLED` hoặc đã có `CostApprovalDecision` → `409 EMERGENCY_COST_ALREADY_DECIDED` (kèm `decidedBy`, `decidedAt`). Sự cố đã `RESOLVED`/`CANCELLED` → `422 INVALID_INCIDENT_STATUS`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| R12 | **Hủy yêu cầu (CO4):** chỉ người đề xuất và chỉ khi `PENDING`; `cancellationReason` ≥ 10 ký tự. Khác `PENDING` → `409 INVALID_EMERGENCY_COST_STATUS`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| R13 | **Đóng sự cố (IN9):** chỉ `LM`; DRV / ESC tự xử lý xong dùng IN11 (R19). Sự cố `REPORTED`/`PENDING`. Còn ≥ 1 yêu cầu `PENDING` → `422 UNRESOLVED_EMERGENCY_COSTS` (kèm `value.pendingRequests[]`). `resolutionSummary` ≥ **20** ký tự; `emergencySettlementConfirmed` phải `true`. Transport `IN_TRANSIT` hoặc `COMPLETED`. Cùng transaction: `status = RESOLVED`, `emergency_settlement_required = false`, `resolution_summary`, `resolved_at = now()`. Sự cố không có yêu cầu chi phí vẫn đóng được (UC-71 ALT-01). |
| R14 | **Chuyển lộ trình khẩn cấp (UC-59):** **tuyệt đối không vẽ tuyến thủ công dọc đường**; mọi phương án là RoutePlan chuẩn hóa (`PRIMARY`/`BACKUP`/`RETURN`) của Flow 3. **Chỉ `LM` kích hoạt** (EC2/EC3); `RC`, `DRV` gọi kích hoạt → `403 FORBIDDEN` (UC-59 AC-003). Flow 4 không tạo, không kích hoạt RoutePlan; RT1 chỉ đọc, RT2 chỉ thông báo, RT3 chỉ ghi quyết định chờ. `RETURN`: hồ sơ `MAIN` không bao giờ về `DRAFT`, BE tạo `EXTRA` (BR-048, Flow 3 EC2).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| R15 | **`availableActions` (IN8) theo người gọi:** `ADD_HORSE_DETAIL` (IN3) — `ESC` được phân công, `category ∈ {HORSE_HEALTH, BOTH}`, sự cố hoạt động; `SUPPLEMENT_VEHICLE` (IN4) — `DRV`/`ESC` người báo, `RC`, `LM`, `category ∈ {VEHICLE, BOTH}`; `FOLLOW_UP_HORSE` (IN5) — `ESC` được phân công, `DRV` người báo, `RC`, `LM`, có horse detail; `REQUEST_COST` (CO1) — `DRV`/`ESC`/`RC` và `Transport = IN_TRANSIT`; `PROPOSE_REROUTE` (EC1) và `ESCALATE_REROUTE` (RT2) — `RC` và `Transport = IN_TRANSIT`; `HOLD_ROUTE` (RT3), `DECIDE_COST` (CO5, khi còn `PENDING`) — `LM`; `RESOLVE` (IN9) — `LM` và `canResolve`; `SELF_RESOLVE` (IN11) — `DRV`/`ESC` được phân công, sự cố `REPORTED`, không có chi phí `PENDING`/`APPROVED`, `Transport = IN_TRANSIT`; `RAISE_SEVERITY` (IN12) — `LM`, `RC`, `DRV`, `ESC` (được phân công), sự cố hoạt động, `severity` chưa là `CRITICAL`; `LOWER_SEVERITY` — chỉ `LM`, sự cố hoạt động, `severity` chưa là `LOW`; `CANCEL_INCIDENT` (IN10) — `LM`, sự cố hoạt động; **và** `DRV`/`ESC` được phân công khi sự cố còn `REPORTED` và không có chi phí `PENDING`/`APPROVED`. Khác thì không có phần tử đó. `CUS` không nhận `availableActions`. |
| R16 | **Tạm dừng chờ (RT3):** chỉ `LM`; `Transport = IN_TRANSIT`; sự cố hoạt động; `holdMinutes` ∈ [15, 240]. Đã có hold `ACTIVE` → `409 HOLD_ALREADY_ACTIVE`. Hold **không** đổi trạng thái Transport (DB không có trạng thái tạm dừng, như Flow 3 mục 12). Hold hết hạn là sự kiện thông báo, không tự đổi dữ liệu; LM/RC quyết định bước tiếp (BACKUP hoặc RETURN).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| R19 | **Crew tự xử lý xong.** (Đánh số tiếp R19 vì R18 là quy tắc nước của Flow 3.) Chỉ `DRV` / `ESC` được phân công Transport. Sự cố phải `REPORTED` (khác → `422 INVALID_INCIDENT_STATUS`, hướng dẫn nhờ LM đóng bằng IN9); không có yêu cầu chi phí nào `PENDING` hoặc `APPROVED` (→ `422 HAS_OPEN_EMERGENCY_COSTS`); `Transport` `IN_TRANSIT` (→ `409 INVALID_TRANSPORT_STATUS`); `resolutionSummary` ≥ 20 ký tự. Cùng transaction: `status = RESOLVED`, `resolved_at = now()`, `resolution_summary`, `emergency_settlement_required = false`, **`severity` giữ nguyên**. Không hoàn tác `Vehicle.status`, `HorseHealthLog`.                                                                                                                                                                                                                                                                                                                                                             |
| R20 | **Mức độ.** Thứ tự `LOW < MEDIUM < HIGH < CRITICAL`. LM, RC, Driver, Escort được gán **nâng**; chỉ **LM được hạ** (người khác hạ → `403 SEVERITY_LOWER_MANAGER_ONLY`); bằng → `422 SEVERITY_UNCHANGED`. Chỉ khi sự cố `REPORTED` / `PENDING` (R3). `category = BOTH` đã `CRITICAL`. `reason` ≥ 10 ký tự, nối vào `description` cùng người và giờ. Hạ mức chỉ báo trong app cho nhân sự nội bộ (không email, không báo Customer vì không có gì để thu hồi); nâng lên `HIGH`/`CRITICAL` báo như R21. IN9, IN10, IN11 không đổi `severity`.
| R21 | **Thông báo Customer theo mức độ.** Khi `severity` của sự cố, **tại thời điểm xảy ra sự kiện**, là `HIGH` hoặc `CRITICAL`, mỗi sự kiện sau ghi **một** thông báo cho Customer chủ Booking của Transport (`Type = INCIDENT`, không email): tạo sự cố (IN1, IN2; `Priority = HIGH`); mỗi lần IN12 nâng lên `HIGH` hoặc `CRITICAL`, **kể cả `HIGH` → `CRITICAL`** (`HIGH`); sự cố `RESOLVED` qua IN9, IN11 hoặc `CANCELLED` qua IN10 (`NORMAL`). `LOW` / `MEDIUM`: không ghi gì. Mức chỉ tăng (R20) nên đã từ `HIGH` thì nhận đến hết sự cố; **không cần kiểm "đã báo chưa"**. Nội dung không chứa loại sự cố, ngựa, xe, chi phí, nhân sự, vị trí; thông báo nội bộ khác (chi phí, lộ trình, hold, IN4, IN5) không gửi Customer. Customer chỉ đọc qua IN8 bản rút gọn.                                                                                                                                                                                                            |
| R17 | **Hủy sự cố:** `LM` (sự cố `REPORTED`/`PENDING`) **hoặc Driver/Escort được gán vào chuyến** (chỉ khi sự cố còn `REPORTED` và không có chi phí `PENDING`/`APPROVED`, nếu không `422 INVALID_INCIDENT_STATUS` hoặc `422 HAS_OPEN_EMERGENCY_COSTS`); `cancellationReason` ≥ 10 ký tự. LM: còn yêu cầu chi phí `APPROVED` → `422 HAS_APPROVED_EMERGENCY_COST`; các yêu cầu `PENDING` tự `CANCELLED`. Crew hủy thì báo LM, RC, TS trong app. Vì xe chỉ bị khóa khi LM duyệt chi phí `REPLACEMENT_VEHICLE`, một sự cố hủy được thì chưa từng khóa xe. Không hoàn tác `HorseHealthLog` đã ghi (bất biến, BR-051). Ghi `cancelled_at`, `cancellation_reason`; **không** đổi `emergency_settlement_required`.

#### 9.0.4. Ma trận quyền

| API                              | LM          | RC                  | TS       | DRV                          | ESC                          | CUS                                                               |
| -------------------------------- | ----------- | ------------------- | -------- | ---------------------------- | ---------------------------- | ----------------------------------------------------------------- |
| IN1 Báo sự cố xe                 | —           | —                   | —        | ✅ (được phân công)          | ✅ (được phân công)          | —                                                                 |
| IN2 Báo sự cố y tế ngựa          | —           | —                   | —        | ✅ (được phân công)          | ✅ (được phân công)          | —                                                                 |
| IN3 Thêm chi tiết ngựa vào sự cố | —           | —                   | —        | —                            | ✅ (được phân công)          | —                                                                 |
| IN4 Bổ sung thông tin xe         | ✅          | ✅ (được phân công) | —        | ✅ (người báo)               | ✅ (người báo)               | —                                                                 |
| IN5 Cập nhật kết quả thú y       | ✅          | ✅ (được phân công) | —        | ✅ (người báo)               | ✅ (được phân công)          | —                                                                 |
| IN6 Số điện thoại khẩn cấp       | ✅          | ✅                  | —        | ✅ (được phân công)          | ✅ (được phân công)          | —                                                                 |
| IN7 Danh sách sự cố              | ✅          | ✅                  | ✅       | ✅ (của mình/được phân công) | ✅ (của mình/được phân công) | —                                                                 |
| IN8 Chi tiết sự cố               | ✅          | ✅                  | ✅       | ✅ (của mình/được phân công) | ✅ (của mình/được phân công) | ✅ (chủ Booking, chỉ `HIGH` / `CRITICAL`, ẩn chi phí / nút / SĐT) |
| IN9 Đóng sự cố                   | ✅          | —                   | —        | —                            | —                            | —                                                                 |
| IN10 Hủy sự cố                   | ✅          | —                   | —        | —                            | —                            | —                                                                 |
| IN11 Crew tự xử lý xong          | —           | —                   | —        | ✅ (được phân công)          | ✅ (được phân công)          | —                                                                 |
| IN12 Tăng mức độ nghiêm trọng    | ✅          | ✅ (được phân công) | —        | ✅ (được phân công)          | ✅ (được phân công)          | —                                                                 |

\* Tới khi xong, "của mình" = request của sự cố mà họ đã báo hoặc được phân công.

---


### 9.1. Báo cáo sự cố (UC-68, UC-69)

| #    | API                                   | Method & Endpoint                                                                 | Role                                           |
| ---- | ------------------------------------- | --------------------------------------------------------------------------------- | ---------------------------------------------- |
| IN1  | Báo cáo sự cố xe / giao thông         | `POST /incidents/vehicle`                                                         | DRV, ESC                                       |
| IN2  | Báo cáo sự cố sức khỏe ngựa khẩn cấp  | `POST /incidents/horse-health`                                                    | ESC, DRV                                       |
| IN3  | Thêm chi tiết ngựa vào sự cố đã có    | `POST /incidents/{incidentReportId}/horse-details`                                | ESC                                            |
| IN4  | Bổ sung thông tin / ảnh sự cố xe      | `PATCH /incidents/{incidentReportId}/vehicle-detail`                              | LM, RC, DRV / ESC (người báo)                  |
| IN5  | Cập nhật kết quả khám thú y           | `PATCH /incidents/{incidentReportId}/horse-details/{horseHealthIncidentDetailId}` | LM, RC, ESC (được phân công) / DRV (người báo) |
| IN6  | Số điện thoại khẩn cấp của chuyến     | `GET /transports/{transportId}/emergency-contacts`                                | LM, RC, DRV, ESC                               |
| IN12 | Đổi mức độ nghiêm trọng (nâng: LM, RC, DRV, ESC; hạ: chỉ LM) | `POST /incidents/{incidentReportId}/raise-severity`                               | LM, RC, DRV, ESC                               |

**Lỗi dùng chung (IN1–IN5):**

| HTTP | errorCode                    | Message                                                                                                                                     | Dùng ở        |
| ---- | ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------- |
| 404  | `TRANSPORT_NOT_FOUND`        | Transport not found                                                                                                                         | IN1, IN2      |
| 404  | `INCIDENT_NOT_FOUND`         | Incident not found                                                                                                                          | IN3–IN5       |
| 404  | `LOCATION_NOT_FOUND`         | Location not found                                                                                                                          | IN1, IN2      |
| 403  | `FORBIDDEN`                  | Only the assigned driver / escort can report incidents for this transport (IN4, IN5: the coordinator and logistics manager can also update) | IN1–IN5       |
| 409  | `INVALID_TRANSPORT_STATUS`   | Incidents can only be reported while the transport is IN_TRANSIT                                                                            | IN1, IN2      |
| 422  | `INVALID_INCIDENT_STATUS`    | The incident is already resolved or cancelled                                                                                               | IN3–IN5       |
| 422  | `INCIDENT_CATEGORY_MISMATCH` | This incident does not accept this kind of detail                                                                                           | IN3, IN4, IN5 |
| 409  | `INCIDENT_MODIFIED`          | The incident was just modified. Please reload the page                                                                                      | IN4, IN5      |
| 400  | `INVALID_IMAGE`              | Only JPG, JPEG, PNG images up to 10MB are accepted. Please try again.                                                                        | IN1–IN4       |

#### IN1. Báo cáo sự cố xe / giao thông

UC-68 Main Flow bước 2–7, ALT-01. FE đã có `transportId`, `currentSegment.vehicles` từ Flow 4 OT2/OT3 nên không gọi API riêng để điền sẵn (UC-68 bước 2: các trường chỉ đọc). Một transaction (R8): sinh `incidentCode`, tạo `IncidentReport` (`status = REPORTED`, `employee_id` = người gọi, `reported_at = now()`) + `VehicleIncidentDetail`, cập nhật `Vehicle.status` nếu R4, ghi `Notification` + email nếu `URGENT` (R7).

`POST /api/v1/incidents/vehicle` · `Content-Type: application/json`

| Field                                                            | Type     | Bắt buộc      | Mô tả                                                                                                                            |
| ---------------------------------------------------------------- | -------- | ------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| `transportId`                                                    | uuid     | Yes           | Phải `IN_TRANSIT` (R2)                                                                                                           |
| `category`                                                       | string   | No            | `VEHICLE` (mặc định) hoặc `BOTH` (xe ảnh hưởng tới ngựa, ALT-01); giá trị khác → `400`                                           |
| `vehicleId`                                                      | uuid     | Yes           | R4                                                                                                                               |
| `incidentType`                                                   | string   | Yes           | `vehicle_incident_type`                                                                                                          |
| `severity`                                                       | string   | Yes           | `incident_severity`; `BOTH` bị ép `CRITICAL` (E6). **`HIGH` / `CRITICAL` báo cả Customer** (R21): chọn theo danh mục của |
| `vehicleOperable`                                                | boolean  | Yes           | `true` = xe còn tự chạy chậm được                                                                                                |
| `repairRequired`, `towingRequired`, `replacementVehicleRequired` | boolean  | No            | Mặc định `false`                                                                                                                 |
| `title`                                                          | string   | Yes           | ≤ 200 ký tự                                                                                                                      |
| `description`                                                    | string   | Yes           | ≥ 10 ký tự sau trim                                                                                                              |
| `immediateAction`                                                | string   | No            | Biện pháp an toàn đã làm                                                                                                         |
| `vehicleCondition`, `damageDescription`                          | string   | No            | ≤ 2000 ký tự                                                                                                                     |
| `estimatedRepairCost`                                            | integer  | No            | VND `≥ 0`                                                                                                                        |
| `estimatedRepairHours`                                           | number   | No            | Screen §3 (decimal 4,1), `0–999.9`. ⏳ ghép vào `repairNote`                                                            |
| `driverSafetyStatus`                                             | string   | No            | Screen §3, ≤ 500 ký tự: tình trạng sức khỏe lái xe và phụ xe. ⏳ ghép vào `vehicleCondition`                            |
| `cargoConditionNote`                                             | string   | No            | Screen §3, ≤ 500 ký tự: an toàn khoang chở ngựa. ⏳ ghép vào `vehicleCondition`                                         |
| `emergencySettlementRequired`                                    | boolean  | No            | Mặc định `false` (cần giải ngân ngay)                                                                                            |
| `occurredAt`                                                     | string   | No            | Mặc định `now()`; không ở tương lai quá 5 phút; FE gửi thời điểm bấm gửi lần đầu để chống trùng                        |
| `locationId`                                                     | uuid     | Một trong hai | R9                                                                                                                               |
| `latitude`, `longitude`                                          | number   | Một trong hai | WGS84, 4 chữ số thập phân; . Screen §3 `location_snapshot` = GPS tự lấy                                                   |
| `locationDescription`                                            | string   | No            | ≤ 500 ký tự, cột mốc đường bộ / vị trí dừng xe (vào `address` nếu BE phải tạo `Location`)                                        |
| `country`                                                        | string   | No            | Chỉ dùng khi BE phải tạo `Location`                                                                                    |
| `photoFiles`                                                     | object[] | No            | Ảnh hiện trường: mảng `{ "publicId": "…" }` (upload presigned trước), **≤ 5 ảnh**. ⏳ chưa lưu                 |

Ví dụ:

```json
{
  "transportId": "uuid",
  "category": "VEHICLE",
  "vehicleId": "uuid",
  "incidentType": "ENGINE_FAILURE",
  "severity": "HIGH",
  "vehicleOperable": false,
  "repairRequired": true,
  "towingRequired": true,
  "replacementVehicleRequired": true,
  "title": "Engine failure on motorway A1",
  "description": "Engine overheated and stopped completely. Truck is on the hard shoulder, horses are calm.",
  "immediateAction": "Hazard lights on, warning triangle placed, rear ventilation opened manually.",
  "estimatedRepairCost": 15000000,
  "estimatedRepairHours": 6.5,
  "driverSafetyStatus": "Driver and co-driver are fine, no injuries.",
  "cargoConditionNote": "Horses are calm, ventilation opened, temperature stable.",
  "emergencySettlementRequired": true,
  "occurredAt": "2026-10-18T06:40:00Z",
  "latitude": 50.6292,
  "longitude": 3.0573,
  "locationDescription": "A1 motorway, km 214, near Lille"
}
```

**`201 Created`** — `value` là [`Incident`](#32-incident-chi-tiết--in8-trả-về-của-in1-in2-in3-in4-in5-in9) cộng `effects` và `safety`:

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Vehicle incident INC-20261018-0042 reported successfully",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "IN_TRANSIT",
      "bookingCode": "REQ-20261001-0005"
    },
    "category": "VEHICLE",
    "severity": "HIGH",
    "status": "REPORTED",
    "title": "Engine failure on motorway A1",
    "occurredAt": "2026-10-18T06:40:00Z",
    "reportedAt": "2026-10-18T06:42:10Z",
    "location": {
      "locationId": "uuid",
      "locationName": "Lille Rest Stop",
      "locationType": "REST_STOP",
      "city": "Lille",
      "country": "FR",
      "latitude": 50.6292,
      "longitude": 3.0573
    },
    "reportedBy": {
      "employeeId": "uuid",
      "employeeCode": "EMP-2026-081",
      "fullName": "Tran Van Nam",
      "role": "DRIVER",
      "phone": "<PHONE_6>"
    },
    "vehicleDetail": {
      "vehicleIncidentDetailId": "uuid",
      "vehicle": {
        "vehicleId": "uuid",
        "vehicleCode": "VH-0003",
        "licensePlate": "AB-123-CD",
        "vehicleName": "Horse truck 5T",
        "status": "IN_USE"
      },
      "incidentType": "ENGINE_FAILURE",
      "vehicleCondition": "An toàn tài xế/phụ xe: Driver and co-driver are fine, no injuries.\nKhoang chở ngựa: Horses are calm, ventilation opened, temperature stable.",
      "vehicleOperable": false,
      "repairRequired": true,
      "towingRequired": true,
      "replacementVehicleRequired": true,
      "estimatedRepairCost": 15000000,
      "estimatedRepairHours": null,
      "driverSafetyStatus": null,
      "cargoConditionNote": null,
      "repairNote": "Ước tính sửa chữa: 6.5 giờ",
      "updatedAt": "2026-10-18T06:42:10Z"
    },
    "horseDetails": [],
    "photos": [],
    "photoCount": 0,
    "costRequests": [],
    "costSummary": {
      "requestedTotal": 0,
      "approvedTotal": 0,
      "pendingCount": 0,
      "currency": "VND"
    },
    "emergencySettlementRequired": true,
    "updatedAt": "2026-10-18T06:42:10Z",
    "effects": {
      "vehicleStatusChanged": false,
      "notifiedPriority": "URGENT",
      "emailQueued": true,
      "canAddHorseDetails": false
    },
    "safety": {
      "message": "Báo cáo sự cố đã được gửi khẩn cấp về Trung tâm Điều hành. Quản lý Logistics và Điều phối viên đang xử lý.",
      "emergencyContacts": [
        {
          "employeeId": "uuid",
          "fullName": "Pham Quang Minh",
          "role": "LOGISTICS_MANAGER",
          "phone": "<PHONE_9>"
        }
      ]
    }
  }
}
```

- `effects.canAddHorseDetails = true` khi `category = BOTH`: FE nhắc Driver phối hợp Escort; Escort nhận thông báo và mở IN3 (UC-68 ALT-01).
- `safety` luôn có (UC-68 bước 7); `emergencyContacts` giống IN6.
- Gửi lại cùng sự cố trả `200 OK` với bản cũ, `effects` đều `false`.

Lỗi riêng: `422 VEHICLE_NOT_IN_TRANSPORT` ("The vehicle is not assigned to this transport").

#### IN2. Báo cáo sự cố sức khỏe ngựa khẩn cấp

UC-69 Main Flow bước 3–7, ALT-01. Một request tạo **một** `IncidentReport` (`category = HORSE_HEALTH`) và **một `HorseHealthIncidentDetail` cho mỗi ngựa** trong `horses[]` (quan hệ 1-N, ALT-01), cộng một `HorseHealthLog` mỗi ngựa. Danh sách ngựa của chuyến lấy từ Flow 4 HH1.

`POST /api/v1/incidents/horse-health` · `Content-Type: application/json`

| Field                                                                       | Type     | Bắt buộc | Mô tả                                                                                                                                  |
| --------------------------------------------------------------------------- | -------- | -------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `transportId`                                                               | uuid     | Yes      | Phải `IN_TRANSIT`                                                                                                                      |
| `severity`                                                                  | string   | Yes      | `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`. FE gợi ý `CRITICAL` khi sốt cao hoặc Colic cấp (screen §4)                          |
| `title`                                                                     | string   | No       | ≤ 200 ký tự. Screen §4 coi là bắt buộc nên FE luôn gửi. Bỏ trống thì BE sinh `[SỰ CỐ Y TẾ] Ngựa {tên} - {incidentType}` (UC-69 bước 6) |
| `immediateAction`                                                           | string   | No       | Bỏ trống thì lấy `firstAidProvided` của ngựa đầu tiên                                                                                  |
| `emergencySettlementRequired`                                               | boolean  | No       | Mặc định `false`                                                                                                                       |
| `occurredAt`                                                                | string   | No       | Như IN1                                                                                                                      |
| `locationId` / `latitude` + `longitude` / `locationDescription` / `country` |          |          | Như IN1                                                                                                                  |
| `horses[i].horseId`                                                         | uuid     | Yes      | `i` = 0…n−1, tối thiểu 1 phần tử                                                                                                       |
| `horses[i].incidentType`                                                    | string   | Yes      | `horse_incident_type`                                                                                                                  |
| `horses[i].conditionDescription`                                            | string   | Yes      | ≥ 10 ký tự sau trim (hiện trạng, triệu chứng)                                                                                          |
| `horses[i].symptoms`                                                        | string   | No       | ≤ 2000 ký tự                                                                                                                           |
| `horses[i].bodyTemperatureCelsius`                                          | number   | No       | 1 chữ số thập phân, `35.0–43.0`                                                                                              |
| `horses[i].heartRateBpm`, `horses[i].respiratoryRateBpm`                    | integer  | No       | `10–200`, `2–100`                                                                                                                      |
| `horses[i].firstAidProvided`                                                | string   | No       | ≤ 2000 ký tự                                                                                                                           |
| `horses[i].veterinarianRequired`                                            | boolean  | No       | Mặc định `false` (screen §4 coi là bắt buộc nên FE luôn gửi)                                                                           |
| `horses[i].isolationRequired`                                               | boolean  | No       | Screen §4: cần cách ly sang khoang riêng. Mặc định `false`. ⏳ ghép vào cuối `conditionDescription`                           |
| `horses[i].veterinarianContactedAt`, `horses[i].veterinarianInstruction`    | string   | No       | Chỉ khi đã gọi thú y từ xa                                                                                                             |
| `horses[i].medicationGiven`                                                 | string   | No       |                                                                                                                                        |
| `horses[i].horseTransportable`                                              | boolean  | No       | Bỏ trống = `null` (cần theo dõi thêm)                                                                                                  |
| `photoFiles`                                                                | object[] | No       | Ảnh vết thương / biểu hiện bất thường: mảng `{ "publicId": "…" }`, **≤ 5 ảnh**, không bắt buộc. ⏳ chưa lưu          |

```json
{
  "transportId": "uuid",
  "severity": "CRITICAL",
  "immediateAction": "Walked the horse, cold water on the legs, electrolytes given.",
  "emergencySettlementRequired": true,
  "occurredAt": "2026-10-18T07:05:00Z",
  "latitude": 50.9513,
  "longitude": 1.8587,
  "locationDescription": "Calais BCP waiting area",
  "horses": [
    {
      "horseId": "uuid",
      "incidentType": "COLIC",
      "conditionDescription": "Pawing the floor, looking at the belly, sweating, tries to lie down.",
      "symptoms": "Sweating, rolling, no gut sounds on the left side.",
      "bodyTemperatureCelsius": 39.8,
      "heartRateBpm": 68,
      "respiratoryRateBpm": 32,
      "firstAidProvided": "Walked the horse, no feed, cold compress.",
      "veterinarianRequired": true,
      "isolationRequired": true,
      "veterinarianContactedAt": "2026-10-18T07:10:00Z",
      "veterinarianInstruction": "Keep walking, do not allow to roll, monitor heart rate every 10 minutes.",
      "horseTransportable": false
    }
  ]
}
```

**`201 Created`** — `value` là `Incident` (mục 3.2) cộng `effects` và `safety`:

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Horse health incident INC-20261018-0043 reported successfully",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0043",
    "category": "HORSE_HEALTH",
    "severity": "CRITICAL",
    "status": "REPORTED",
    "title": "[SỰ CỐ Y TẾ] Ngựa Pegasus King - COLIC",
    "horseDetails": [
      {
        "horseHealthIncidentDetailId": "uuid",
        "horse": {
          "horseId": "uuid",
          "horseName": "Pegasus King",
          "microchipNumber": "826123456789012",
          "breed": "Thoroughbred",
          "stallNo": "2"
        },
        "incidentType": "COLIC",
        "conditionDescription": "Pawing the floor, looking at the belly, sweating, tries to lie down.\nCần cách ly: Có",
        "bodyTemperatureCelsius": 39.8,
        "heartRateBpm": 68,
        "respiratoryRateBpm": 32,
        "veterinarianRequired": true,
        "isolationRequired": null,
        "veterinarianContactedAt": "2026-10-18T07:10:00Z",
        "horseTransportable": false,
        "vitalWarnings": [
          "BODY_TEMPERATURE_OUTSIDE_NORMAL",
          "HEART_RATE_OUTSIDE_NORMAL",
          "RESPIRATORY_RATE_OUTSIDE_NORMAL"
        ],
        "updatedAt": "2026-10-18T07:12:00Z"
      }
    ],
    "photos": [],
    "photoCount": 0,
    "costRequests": [],
    "…": "các field còn lại như Incident (mục 3.2)",
    "effects": {
      "healthLogsCreated": 1,
      "notifiedPriority": "URGENT",
      "emailQueued": true,
      "firstAidGuide": ["COLIC"]
    },
    "safety": {
      "message": "Báo cáo y tế khẩn cấp đã được gửi. Hãy ưu tiên sơ cứu theo hướng dẫn bên dưới.",
      "emergencyContacts": [
        {
          "employeeId": "uuid",
          "fullName": "Pham Quang Minh",
          "role": "LOGISTICS_MANAGER",
          "phone": "<PHONE_9>"
        }
      ]
    }
  }
}
```

- `effects.firstAidGuide`: danh sách `incidentType` để FE hiển thị sổ tay sơ cứu tương ứng (nội dung tĩnh ở FE, UC-69 bước 7).
- `vitalWarnings` chỉ cảnh báo, không chặn (R5). Giá trị ngoài khoảng chặn → `422 VITAL_SIGNS_OUT_OF_RANGE` ("Body temperature is outside the biological range of a racehorse (35°C - 43°C). Please check the thermometer and enter the value again.", UC-69 EXC-01).
- Gửi lại cùng sự cố trả `200 OK` với bản cũ.

Lỗi riêng: `422 HORSE_NOT_IN_TRANSPORT`, `422 VITAL_SIGNS_OUT_OF_RANGE`, `400 TOO_MANY_IMAGES` ("At most 5 photos are accepted").

#### IN3. Thêm chi tiết ngựa vào sự cố đã có

UC-68 ALT-01 bước 3 (Driver báo `BOTH`, Escort bổ sung) và UC-69 ALT-01 (thêm ngựa vào cùng báo cáo). Điều kiện: sự cố `REPORTED`/`PENDING`, `category ∈ {HORSE_HEALTH, BOTH}` (không thì `422 INCIDENT_CATEGORY_MISMATCH`). Escort được phân công vào Transport của sự cố (không cần là người báo). Driver không dùng IN3 (Driver báo sự cố ngựa bằng IN2 của chính mình). Mỗi ngựa chỉ có **một** detail trên một sự cố (ngựa đã có → `409 HORSE_DETAIL_ALREADY_EXISTS`, dùng IN5 để cập nhật).

`POST /api/v1/incidents/{incidentReportId}/horse-details` · `Content-Type: application/json`

Field: `horses[]` và `photoFiles` **giống IN2** (không có `transportId`, `severity`, `location*`). Ảnh không bắt buộc, ≤ 5. `lastUpdatedAt` không cần (chỉ thêm mới).

Cùng transaction: tạo các `HorseHealthIncidentDetail` + `HorseHealthLog`; nếu `IncidentReport.severity` thấp hơn `horses`, **không** hạ/nâng `severity`; ghi `Notification` `HORSE_HEALTH` `URGENT` cho LM, RC (R7).

**`201 Created`** — `value` là `Incident` (mục 3.2) cộng `effects { healthLogsCreated, notifiedPriority, emailQueued }`.

Lỗi riêng: `409 HORSE_DETAIL_ALREADY_EXISTS` (`value.horseId`), `422 HORSE_NOT_IN_TRANSPORT`, `422 VITAL_SIGNS_OUT_OF_RANGE`, `400 TOO_MANY_IMAGES`.

#### IN4. Bổ sung thông tin / ảnh sự cố xe

UC-68 ALT-02. Thợ sửa/xe cứu hộ tới hiện trường: Driver bổ sung biên lai, chi phí thực tế, ghi chú sửa chữa. `VehicleIncidentDetail` **không bất biến** (chỉ hồ sơ y tế bất biến, BR-051), nhưng mọi lần sửa đều đẩy `updatedAt` và thông báo `NORMAL` cho LM, RC.

`PATCH /api/v1/incidents/{incidentReportId}/vehicle-detail` · `Content-Type: application/json`

| Field                                                                               | Type            | Bắt buộc | Mô tả                                                                           |
| ----------------------------------------------------------------------------------- | --------------- | -------- | ------------------------------------------------------------------------------- |
| `lastUpdatedAt`                                                                     | string          | Yes      | `updatedAt` của sự cố                                                           |
| `repairNote`                                                                        | string          | No       | ≤ 2000 ký tự                                                                    |
| `estimatedRepairCost`                                                               | integer         | No       | VND `≥ 0` (cập nhật chi phí)                                                    |
| `vehicleOperable`, `repairRequired`, `towingRequired`, `replacementVehicleRequired` | boolean         | No       |                                                                                 |
| `vehicleCondition`, `damageDescription`                                             | string          | No       | ≤ 2000 ký tự                                                                    |
| `estimatedRepairHours`, `driverSafetyStatus`, `cargoConditionNote`                  | number / string | No       | Như IN1 |
| `photoFiles`                                                                        | object[]        | No       | Ảnh bổ sung: mảng `{ "publicId": "…" }`, ≤ 5. ⏳ |

Gửi body rỗng (không có field nào ngoài `lastUpdatedAt` và `photoFiles`) → `400 VALIDATION_ERROR`. Đổi `vehicleOperable`/`replacementVehicleRequired` ở IN4 **không** đổi `Vehicle.status`: xe chỉ bị khóa ở CO5 khi LM duyệt chi phí `REPLACEMENT_VEHICLE`, và xe đã `OUT_OF_SERVICE` không tự trở lại.

**`200 OK`** — `value` là `Incident` (mục 3.2).

Lỗi riêng: `422 INCIDENT_CATEGORY_MISMATCH` (sự cố không có `VehicleIncidentDetail`), `409 INCIDENT_MODIFIED`.

#### IN5. Cập nhật kết quả khám thú y

UC-69 ALT-02. Bác sĩ thú y địa phương tới khám, Escort ghi chẩn đoán chính thức. **Chỉ nối thêm**.

`PATCH /api/v1/incidents/{incidentReportId}/horse-details/{horseHealthIncidentDetailId}` · `Content-Type: application/json`

| Field                     | Type            | Bắt buộc | Mô tả                                                                                                               |
| ------------------------- | --------------- | -------- | ------------------------------------------------------------------------------------------------------------------- |
| `lastUpdatedAt`           | string          | Yes      | `updatedAt` của sự cố                                                                                               |
| `outcomeNote`             | string          | No       | Kết quả chẩn đoán chính thức; nối thêm                                                                              |
| `medicationGiven`         | string          | No       | Thuốc đã tiêm/cho uống; nối thêm                                                                                    |
| `veterinarianInstruction` | string          | No       | Chỉ định bổ sung của thú y; nối thêm                                                                                |
| `veterinarianContactedAt` | string          | No       | Chỉ đặt được khi đang `null`                                                                                        |
| `horseTransportable`      | boolean \| null | No       | Được ghi đè (đây là trạng thái, không phải chẩn đoán): `true` đi tiếp, `false` dừng/nhập viện, `null` theo dõi thêm |

Phải có ít nhất một field ngoài `lastUpdatedAt`. Mỗi lần nối: `\n[2026-10-18T09:30:00Z · Le Thi Mai] {nội dung}`. Gửi bất kỳ field bất biến nào (`bodyTemperatureCelsius`, `heartRateBpm`, `respiratoryRateBpm`, `symptoms`, `conditionDescription`, `incidentType`, `firstAidProvided`, `veterinarianRequired`) → `422 IMMUTABLE_MEDICAL_RECORD` ("The original medical record cannot be changed. Only follow-up information can be added").

```json
{
  "lastUpdatedAt": "2026-10-18T07:12:00Z",
  "outcomeNote": "Local vet diagnosed spasmodic colic, treated with analgesics, improving.",
  "medicationGiven": "Flunixin 500 mg IV at 09:20.",
  "horseTransportable": false
}
```

**`200 OK`** — `value` là `Incident` (mục 3.2).

Lỗi riêng: `404 HORSE_DETAIL_NOT_FOUND`, `422 IMMUTABLE_MEDICAL_RECORD`, `409 INCIDENT_MODIFIED`.

#### IN6. Số điện thoại khẩn cấp của chuyến

UC-68 bước 7, UC-68 EXC-01, UC-69 EXC-02: số hotline hiện cho Driver/Escort sau khi gửi hoặc khi mất sóng. FE gọi và **cache** khi vào màn Báo cáo sự cố. Chỉ nhân viên nội bộ, không trả cho Customer.

`GET /api/v1/transports/{transportId}/emergency-contacts`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Emergency contacts retrieved successfully",
  "value": {
    "serverTime": "2026-10-18T06:30:00Z",
    "transportId": "uuid",
    "contacts": [
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-001",
        "fullName": "Pham Quang Minh",
        "role": "LOGISTICS_MANAGER",
        "phone": "<PHONE_9>"
      },
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-030",
        "fullName": "Nguyen Thi Lan",
        "role": "FLEET_ROUTE_COORDINATOR",
        "phone": "<PHONE_10>"
      },
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-081",
        "fullName": "Tran Van Nam",
        "role": "DRIVER",
        "phone": "<PHONE_6>"
      },
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-090",
        "fullName": "Le Thi Mai",
        "role": "ESCORT",
        "phone": "<PHONE_7>"
      }
    ]
  }
}
```

`contacts`: mọi LM `is_active`; RC được phân công Transport Plan; Driver, Escort của chặng hiện tại. `phone` nullable. Không phải trạng thái `IN_TRANSIT` vẫn gọi được (Transport `READY`/`IN_TRANSIT`/`COMPLETED`), nếu không `409 INVALID_TRANSPORT_STATUS`.

#### IN12. Tăng mức độ nghiêm trọng

R20. Crew (hoặc RC, LM) thấy tình hình xấu hơn thì nâng mức. **Từ 27/10 chỉ LM được hạ mức** (cùng endpoint, gửi mức thấp hơn); crew và RC hạ thì `403 SEVERITY_LOWER_MANAGER_ONLY`. Chi tiết, response khi hạ và thông báo: `incident-severity-cancel-vehicle-lock.md`.

`POST /api/v1/incidents/{incidentReportId}/raise-severity` · `Content-Type: application/json` · Role: `LM`, `RC` (được phân công), `DRV`, `ESC` (được phân công)

| Field           | Type   | Bắt buộc | Mô tả                                                                |
| --------------- | ------ | -------- | -------------------------------------------------------------------- |
| `lastUpdatedAt` | string | Yes      | `updatedAt` của sự cố                                                |
| `severity`      | string | Yes      | Mức mới: cao hơn mức hiện tại là nâng; **thấp hơn là hạ, chỉ LM** (xem R20) |
| `reason`        | string | Yes      | ≥ 10 ký tự sau trim, ≤ 2000. Nối vào `description` cùng người và giờ |

```json
{
  "lastUpdatedAt": "2026-10-18T06:42:10Z",
  "severity": "HIGH",
  "reason": "Engine fire started, the driver cannot move the truck and the horses are still inside."
}
```

**`200 OK`** — `value` là `Incident` (mục 3.2) với `severity` mới, `updatedAt` mới, cộng `effects`:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident INC-20261018-0042 severity raised from MEDIUM to HIGH",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "severity": "HIGH",
    "status": "REPORTED",
    "updatedAt": "2026-10-18T06:50:00Z",
    "effects": {
      "customerNotified": true,
      "notifiedPriority": "URGENT",
      "emailQueued": true
    },
    "…": "các field còn lại như Incident (mục 3.2)"
  }
}
```

`effects.customerNotified` = `true` khi mức **mới** là `HIGH` hoặc `CRITICAL` (R21), kể cả `HIGH` → `CRITICAL`. Thông báo: LM, RC (mục Thông báo). Không đổi `status`.

Lỗi riêng:

| HTTP | errorCode                  | Message                                                   |
| ---- | -------------------------- | --------------------------------------------------------- |
| 403  | `FORBIDDEN`                | Sai role, hoặc DRV / ESC / RC không được phân công        |
| 404  | `INCIDENT_NOT_FOUND`       | Incident not found                                        |
| 403  | `SEVERITY_LOWER_MANAGER_ONLY` | Only the logistics manager can lower the severity         |
| 422  | `SEVERITY_UNCHANGED`       | The incident already has this severity                    |
| 422  | `INVALID_INCIDENT_STATUS`  | Only a reported or pending incident can be updated        |
| 409  | `INCIDENT_MODIFIED`        | The incident was just modified. Please reload the page    |
| 400  | `VALIDATION_ERROR`         | `severity` sai giá trị; `reason` trống hoặc dưới 10 ký tự |

**FE:** nút đổi mức độ hiện khi `availableActions` có `RAISE_SEVERITY` hoặc `LOWER_SEVERITY`. Người chỉ có `RAISE_SEVERITY` thấy dropdown các mức **cao hơn** hiện tại; LM (có `LOWER_SEVERITY`) thấy mọi mức khác mức hiện tại. Nếu vẫn gửi mức thấp hơn mà không phải LM thì bắt `403 SEVERITY_LOWER_MANAGER_ONLY`. Hiện gợi ý theo danh mục của và cảnh báo: "Mức HIGH / CRITICAL sẽ báo cho khách hàng và quản lý".

---

### 9.2. Xem và tiếp nhận sự cố (UC-70)

UC-70 là **nhận cảnh báo thời gian thực** của LM/RC/TS. Phần thông báo (danh sách, đếm chưa đọc, `AcknowledgeDelivered`, đánh dấu đã đọc, "Mark all as read", SignalR, Fallback Polling) **thuộc Flow 8**, xem mục D5. Flow 4 cung cấp:

- Dữ liệu `Notification` do các API ghi tự sinh (bảng Thông báo ở đầu file), `ActionUrl` mở đúng màn.
- Hai API đọc dưới đây: **IN7** (bảng điều hành sự cố, tab "Sự cố" của Notification Center, danh sách của Driver/Escort) và **IN8** (đích của `ActionUrl`, nguồn dữ liệu cho Emergency Modal).

**Phía FE (không phải API):** Emergency Modal toàn màn hình + âm thanh lặp lại khi `priority = URGENT` (autoplay bị chặn → hiện banner yêu cầu bật âm thanh, UC-70 EXC-02); Toast cam 15 giây khi `HIGH`; khi bấm **[Xử Lý Ngay]** FE gọi `PATCH /notifications/{id}/read` (Flow 8) rồi điều hướng tới `ActionUrl`, sau đó IN8 để lấy `incidentCode`, biển số, tên ngựa, `occurredAt`, vị trí cho Modal. Mất WebSocket → FE tự kết nối lại (2s, 4s, 8s…) và polling `unread-count` mỗi 15 giây.

| #   | API             | Method & Endpoint                   | Role                 |
| --- | --------------- | ----------------------------------- | -------------------- |
| IN7 | Danh sách sự cố | `GET /incidents`                    | LM, RC, TS, DRV, ESC |
| IN8 | Chi tiết sự cố  | `GET /incidents/{incidentReportId}` | LM, RC, TS, DRV, ESC |

#### IN7. Danh sách sự cố

Screen §1 (Incident Management Dashboard & List).

`GET /api/v1/incidents`

| Query                             | Type    | Bắt buộc | Mô tả                                                                                                                                    |
| --------------------------------- | ------- | -------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `status`                          | string  | No       | `incident_status`, nhiều giá trị cách nhau dấu phẩy. Mặc định tất cả; `REPORTED,PENDING` = đang xử lý                                    |
| `category`                        | string  | No       | `incident_category`                                                                                                                      |
| `severity`                        | string  | No       | `incident_severity`                                                                                                                      |
| `transportId`                     | uuid    | No       |                                                                                                                                          |
| `hasPendingCost`                  | boolean | No       | `true` = còn ≥ 1 yêu cầu chi phí `PENDING`                                                                                               |
| `emergencySettlementRequired`     | boolean | No       | Screen §1 "Cần quyết toán chi phí"                                                                                                       |
| `occurredFrom`, `occurredTo`      | string  | No       | Ngày `YYYY-MM-DD`, lọc theo `occurredAt` (screen §1 `occurred_from`, `occurred_to`)                                                      |
| `search`                          | string  | No       | Khớp `incidentCode`, `title`, `transportCode`, tên người báo, tên địa điểm, biển số (cùng tên query với Flow 3: `search`)                |
| `pageIndex`, `pageSize`, `sortBy` |         | No       | Mặc định `sortBy = severity:desc,occurredAt:desc` (CRITICAL trước, rồi mới nhất). Hỗ trợ `occurredAt`, `severity`, `status`, `updatedAt` |

Phạm vi theo role (R1): `LM`, `RC`, `TS` thấy mọi sự cố; `DRV`, `ESC` chỉ sự cố do **mình báo** hoặc thuộc Transport mình được phân công; `CUS` → `403` (Customer không gọi IN7).

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incidents retrieved successfully",
  "value": {
    "serverTime": "2026-10-18T07:20:00Z",
    "counts": { "reported": 1, "pending": 2, "resolved": 14, "urgentOpen": 2 },
    "items": [
      {
        "incidentReportId": "uuid",
        "incidentCode": "INC-20261018-0043",
        "transport": {
          "transportId": "uuid",
          "transportCode": "TR-20261001-0005",
          "status": "IN_TRANSIT",
          "bookingCode": "REQ-20261001-0005"
        },
        "category": "HORSE_HEALTH",
        "severity": "CRITICAL",
        "status": "REPORTED",
        "title": "[SỰ CỐ Y TẾ] Ngựa Pegasus King - COLIC",
        "occurredAt": "2026-10-18T07:05:00Z",
        "reportedAt": "2026-10-18T07:12:00Z",
        "location": {
          "locationId": "uuid",
          "locationName": "Calais BCP",
          "locationType": "BORDER_GATE",
          "city": "Calais",
          "country": "FR",
          "latitude": 50.9513,
          "longitude": 1.8587
        },
        "reportedBy": {
          "employeeId": "uuid",
          "employeeCode": "EMP-2026-090",
          "fullName": "Le Thi Mai",
          "role": "ESCORT"
        },
        "vehicle": null,
        "horses": [{ "horseId": "uuid", "horseName": "Pegasus King" }],
        "emergencySettlementRequired": true,
        "costRequestCount": 1,
        "pendingCostCount": 1,
        "approvedTotal": 0,
        "updatedAt": "2026-10-18T07:12:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

`counts` tính trên toàn bộ phạm vi người gọi thấy (không phụ thuộc `pageIndex`/`status`): `urgentOpen` = số sự cố `REPORTED`/`PENDING` có `severity ∈ {HIGH, CRITICAL}`.

#### IN8. Chi tiết sự cố

Đích của `ActionUrl` `/admin/incidents/{id}` và `/crew/incidents/{id}`; cũng là màn hình hồ sơ để UC-59/60/71/61 làm việc.

`GET /api/v1/incidents/{incidentReportId}`

**`200 OK`** — `value` là [`Incident`](#32-incident-chi-tiết--in8-trả-về-của-in1-in2-in3-in4-in5-in9):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident retrieved successfully",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "IN_TRANSIT",
      "bookingCode": "REQ-20261001-0005"
    },
    "category": "VEHICLE",
    "severity": "HIGH",
    "status": "PENDING",
    "title": "Engine failure on motorway A1",
    "description": "Engine overheated and stopped completely.",
    "immediateAction": "Hazard lights on, warning triangle placed.",
    "occurredAt": "2026-10-18T06:40:00Z",
    "reportedAt": "2026-10-18T06:42:10Z",
    "resolvedAt": null,
    "resolutionSummary": null,
    "location": {
      "locationId": "uuid",
      "locationName": "Lille Rest Stop",
      "locationType": "REST_STOP",
      "city": "Lille",
      "country": "FR",
      "latitude": 50.6292,
      "longitude": 3.0573
    },
    "reportedBy": {
      "employeeId": "uuid",
      "employeeCode": "EMP-2026-081",
      "fullName": "Tran Van Nam",
      "role": "DRIVER",
      "phone": "<PHONE_6>"
    },
    "vehicleDetail": {
      "vehicleIncidentDetailId": "uuid",
      "vehicle": {
        "vehicleId": "uuid",
        "vehicleCode": "VH-0003",
        "licensePlate": "AB-123-CD",
        "vehicleName": "Horse truck 5T",
        "status": "IN_USE"
      },
      "incidentType": "ENGINE_FAILURE",
      "vehicleOperable": false,
      "repairRequired": true,
      "towingRequired": true,
      "replacementVehicleRequired": true,
      "estimatedRepairCost": 15000000,
      "estimatedRepairHours": null,
      "driverSafetyStatus": null,
      "cargoConditionNote": null,
      "repairNote": null,
      "updatedAt": "2026-10-18T06:42:10Z"
    },
    "horseDetails": [],
    "photos": [],
    "photoCount": 0,
    "emergencySettlementRequired": true,
    "costRequests": [
      {
        "emergencyCostRequestId": "uuid",
        "requestCode": "ECR-20261018-0007",
        "category": "TOWING",
        "requestedAmount": 15000000,
        "approvedAmount": 15000000,
        "currency": "VND",
        "status": "APPROVED",
        "requestedAt": "2026-10-18T06:50:00Z",
        "requestedBy": null,
        "decision": {
          "decision": "APPROVED",
          "approvedAmount": 15000000,
          "decisionReason": "Approved the tow to the authorised garage.",
          "decidedBy": {
            "employeeId": "uuid",
            "fullName": "Pham Quang Minh",
            "role": "LOGISTICS_MANAGER"
          },
          "decidedAt": "2026-10-18T07:00:00Z"
        }
      }
    ],
    "costSummary": {
      "requestedTotal": 15000000,
      "approvedTotal": 15000000,
      "pendingCount": 0,
      "currency": "VND"
    },
    "routeChanges": [
      {
        "routePlanId": "uuid",
        "routePlanCode": "RP-20261003-0002",
        "routeType": "BACKUP",
        "status": "ACTIVE",
        "updatedAt": "2026-10-18T07:10:00Z"
      }
    ],
    "hold": null,
    "canResolve": true,
    "availableActions": [
      "SUPPLEMENT_VEHICLE",
      "REQUEST_COST",
      "PROPOSE_REROUTE",
      "ESCALATE_REROUTE",
      "HOLD_ROUTE",
      "RESOLVE"
    ],
    "serverTime": "2026-10-18T07:20:00Z",
    "createdAt": "2026-10-18T06:42:10Z",
    "updatedAt": "2026-10-18T07:00:00Z"
  }
}
```

- `availableActions` là danh sách tên khái niệm (R15); FE dựng nút theo cờ này, không tự suy từ role.
- Nếu `status` đang `REPORTED` thì giá trị giữ nguyên; IN8 **không** đổi trạng thái.
- `DRV`/`ESC` không thuộc Transport và không phải người báo → `404 INCIDENT_NOT_FOUND`.

**Customer:** `CUS` gọi IN8 **cho sự cố `HIGH` / `CRITICAL` của Transport thuộc Booking của mình** → `200`, **chỉ đọc**. Sự cố `LOW` / `MEDIUM`, hoặc Transport không thuộc Booking của mình → `404 INCIDENT_NOT_FOUND` (không lộ sự tồn tại). IN8 **không** đổi gì khi Customer gọi.

**Bản Customer = cùng `Incident` như trên, nhưng BE bỏ các phần sau** (dựng DTO riêng, không trả rồi để FE ẩn):

- **Chi phí:** `costRequests`, `costSummary`, `emergencySettlementRequired`.
- **Nút hành động:** `canResolve`, `availableActions`.
- **Số điện thoại:** mọi trường `phone` (`reportedBy.phone` và bất kỳ SĐT nào trong `vehicleDetail`, `hold`). Lý do: tránh Customer gọi thẳng Driver / Escort. `reportedBy` chỉ còn **danh tính**: `fullName`, `role`.
- **`horseDetails[]`:** chỉ ngựa thuộc Booking của Customer.

Customer **vẫn thấy**: `status`, `severity`, `category`, `title`, `description`, thời điểm, `location`, `reportedBy` (tên, vai trò), `vehicleDetail`, `routeChanges`, `hold`, `photos`, `resolutionSummary` / `resolvedAt`, `cancellationReason` / `cancelledAt` (nếu có).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident retrieved successfully",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "category": "VEHICLE",
    "severity": "HIGH",
    "status": "PENDING",
    "title": "Engine failure on motorway A1",
    "description": "Engine overheated and stopped completely.",
    "occurredAt": "2026-10-18T06:40:00Z",
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "IN_TRANSIT",
      "bookingCode": "REQ-20261001-0005"
    },
    "location": {
      "locationName": "Lille Rest Stop",
      "city": "Lille",
      "country": "FR",
      "latitude": 50.6292,
      "longitude": 3.0573
    },
    "reportedBy": { "fullName": "Tran Van Nam", "role": "DRIVER" },
    "vehicleDetail": {
      "vehicle": {
        "licensePlate": "AB-123-CD",
        "vehicleName": "Horse truck 5T"
      },
      "incidentType": "ENGINE_FAILURE"
    },
    "horseDetails": [],
    "routeChanges": [
      {
        "routePlanCode": "RP-20261003-0002",
        "routeType": "BACKUP",
        "status": "ACTIVE"
      }
    ],
    "hold": null,
    "serverTime": "2026-10-18T07:20:00Z",
    "updatedAt": "2026-10-18T07:00:00Z"
  }
}
```

FE Customer: mở từ `action_url` của thông báo (`/bookings/{bookingId}/transports/{transportId}/incidents/{incidentReportId}`); **không có nút hành động**; Customer chỉ vào được từ thông báo (Flow 4 OT3 vẫn trả `activeIncidents = []`).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident retrieved successfully",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "IN_TRANSIT",
      "bookingCode": "REQ-20261001-0005"
    },
    "category": "VEHICLE",
    "status": "PENDING",
    "title": "Kiểm tra kỹ thuật an toàn",
    "occurredAt": "2026-10-18T06:40:00Z",
    "resolvedAt": null,
    "area": { "city": "Lille", "country": "FR" },
    "publicMessage": "Chuyến vận chuyển TR-20261001-0005 đang tạm dừng tại Lille để thực hiện kiểm tra kỹ thuật an toàn định kỳ. Lộ trình dự kiến đang được cập nhật.",
    "serverTime": "2026-10-18T07:20:00Z"
  }
}
```

---

### 9.3. Đóng / hủy sự cố (IN9–IN11)

| #    | API                               | Method & Endpoint                                 | Role     |
| ---- | --------------------------------- | ------------------------------------------------- | -------- |
| IN9  | Xác nhận quyết toán và đóng sự cố | `POST /incidents/{incidentReportId}/resolve`      | LM       |
| IN10 | Hủy sự cố báo nhầm                | `POST /incidents/{incidentReportId}/cancel`       | LM; DRV, ESC được gán (khi còn REPORTED, chưa có chi phí) |
| IN11 | Crew tự xử lý xong (không qua LM) | `POST /incidents/{incidentReportId}/self-resolve` | DRV, ESC |

#### IN9. Đóng sự cố

UC-71 Main Flow bước 2–7, ALT-01; screen §9. FE hiển thị bảng đối soát từ IN8 (`costRequests[]`, `costSummary`), người dùng nhập `resolutionSummary`, tick xác nhận quyết toán, bấm **[Đóng Sự Cố & Hoàn Tất Quyết Toán]**. Quy tắc R13.

`POST /api/v1/incidents/{incidentReportId}/resolve` · `Content-Type: application/json`

| Field                          | Type    | Bắt buộc | Mô tả                                                                                                     |
| ------------------------------ | ------- | -------- | --------------------------------------------------------------------------------------------------------- |
| `lastUpdatedAt`                | string  | Yes      | `updatedAt` của sự cố                                                                                     |
| `resolutionSummary`            | string  | Yes      | **≥ 20** ký tự sau trim: kết quả can thiệp, khoản đã giải ngân theo `approvedAmount` |
| `emergencySettlementConfirmed` | boolean | Yes      | Phải `true`: LM xác nhận số tiền chốt cho Flow 1 là Σ `approved_amount`                                   |

```json
{
  "lastUpdatedAt": "2026-10-18T07:00:00Z",
  "emergencySettlementConfirmed": true,
  "resolutionSummary": "Truck towed to the authorised garage in Lille, horses moved to a replacement truck. Towing cost 15,000,000 VND approved and paid."
}
```

**`200 OK`** — `value` là `Incident` (mục 3.2) với `status = RESOLVED`, `resolvedAt`, `emergencySettlementRequired = false`, `canResolve = false`, `availableActions = []`:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident INC-20261018-0042 resolved. Approved emergency costs are ready for the financial report.",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "status": "RESOLVED",
    "emergencySettlementRequired": false,
    "resolutionSummary": "Truck towed to the authorised garage in Lille, horses moved to a replacement truck. Towing cost 15,000,000 VND approved and paid.",
    "resolvedAt": "2026-10-18T09:15:00Z",
    "costSummary": {
      "requestedTotal": 45000000,
      "approvedTotal": 37000000,
      "pendingCount": 0,
      "currency": "VND"
    },
    "canResolve": false,
    "availableActions": [],
    "updatedAt": "2026-10-18T09:15:00Z",
    "…": "các field còn lại như Incident (mục 3.2)"
  }
}
```

Lỗi riêng:

| HTTP | errorCode                    | Message                                                                                                                                                                                                                                                   |
| ---- | ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 422  | `UNRESOLVED_EMERGENCY_COSTS` | Cannot close the incident while emergency cost request {requestCode} has not been approved or rejected. Please finish the approval first (UC-71 EXC-01). `value.pendingRequests[]` = `{ emergencyCostRequestId, requestCode, category, requestedAmount }` |
| 422  | `INVALID_INCIDENT_STATUS`    | The incident is already resolved or cancelled                                                                                                                                                                                                             |
| 409  | `INVALID_TRANSPORT_STATUS`   | The transport must be IN_TRANSIT or COMPLETED to close an incident                                                                                                                                                                                        |
| 409  | `INCIDENT_MODIFIED`          | The incident was just modified. Please reload the page                                                                                                                                                                                                    |
| 400  | `VALIDATION_ERROR`           | `resolutionSummary` trống hoặc dưới 20 ký tự ("The incident resolution summary is required (at least 20 characters)") |
| 403  | `FORBIDDEN`                  | Only the logistics manager can close this incident                                                                                                                                                                                   |
| 400  | `SETTLEMENT_NOT_CONFIRMED`   | `emergencySettlementConfirmed` phải `true` (screen §9: checkbox xác nhận quyết toán)                                                                                                                                                                      |

#### IN10. Hủy sự cố báo nhầm

Screen §2 (nút Hủy sự cố, `incident_status = CANCELLED`). DB đã có `cancelled_at`, `cancellation_reason`, nên không cần đổi schema. Quy tắc R17.

`POST /api/v1/incidents/{incidentReportId}/cancel` · `Content-Type: application/json` · Role: `LM`; **từ 27/10 cả `DRV`, `ESC` được gán vào chuyến** (khi sự cố còn `REPORTED` và chưa có chi phí `PENDING`/`APPROVED`, xem R17 và `incident-severity-cancel-vehicle-lock.md`)

| Field                | Type   | Bắt buộc | Mô tả                 |
| -------------------- | ------ | -------- | --------------------- |
| `lastUpdatedAt`      | string | Yes      | `updatedAt` của sự cố |
| `cancellationReason` | string | Yes      | ≥ 10 ký tự sau trim   |

```json
{
  "lastUpdatedAt": "2026-10-18T06:42:10Z",
  "cancellationReason": "Driver reported by mistake, the truck only stopped for a routine check."
}
```

**`200 OK`** — `value` là `Incident` (mục 3.2) với `status = CANCELLED`, `cancelledAt`, `cancellationReason`, `canResolve = false`, `availableActions = []`; các yêu cầu chi phí `PENDING` trong `costRequests[]` đã `CANCELLED`:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident INC-20261018-0042 cancelled",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "status": "CANCELLED",
    "cancelledAt": "2026-10-18T06:55:00Z",
    "cancellationReason": "Driver reported by mistake, the truck only stopped for a routine check.",
    "canResolve": false,
    "availableActions": [],
    "updatedAt": "2026-10-18T06:55:00Z",
    "…": "các field còn lại như Incident (mục 3.2)"
  }
}
```

Thông báo: `Notification` `NORMAL` cho người báo, RC được phân công, TS. Customer nhận thêm một thông báo chung chung nếu sự cố đang ở `HIGH` / `CRITICAL`.

Lỗi riêng:

| HTTP | errorCode                     | Message                                                                                                                                                        |
| ---- | ----------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 403  | `FORBIDDEN`                   | RC, hoặc DRV / ESC không được gán vào chuyến                                                                                                                   |
| 404  | `INCIDENT_NOT_FOUND`          | Incident not found                                                                                                                                             |
| 422  | `INVALID_INCIDENT_STATUS`     | Only a reported or pending incident can be cancelled                                                                                                           |
| 422  | `HAS_APPROVED_EMERGENCY_COST` | An approved emergency cost already exists. Close the incident instead (`value.approvedRequests[]` = `{ emergencyCostRequestId, requestCode, approvedAmount }`) |
| 422  | `HAS_OPEN_EMERGENCY_COSTS`    | Chỉ khi DRV / ESC hủy: sự cố có chi phí `PENDING` hoặc `APPROVED`, LM phải hủy hoặc đóng (`value.requests[]` = `{ emergencyCostRequestId, requestCode, status }`) |
| 409  | `INCIDENT_MODIFIED`           | The incident was just modified. Please reload the page                                                                                                         |
| 400  | `VALIDATION_ERROR`            | `cancellationReason` trống hoặc dưới 10 ký tự                                                                                                                  |

#### IN11. Crew tự đánh dấu sự cố đã xử lý

R19. Driver / Escort tự có biện pháp xử lý (ví dụ thay lốp xong, xe chạy lại bình thường) thì đóng luôn sự cố mà **không chờ LM**. Sự cố vẫn lưu `severity` ban đầu để Flow 1 thống kê. Có chi phí khẩn cấp thì **không** dùng API này, LM đóng bằng IN9.

`POST /api/v1/incidents/{incidentReportId}/self-resolve` · `Content-Type: application/json` · Role: `DRV`, `ESC` (được phân công Transport)

| Field               | Type   | Bắt buộc | Mô tả                                                |
| ------------------- | ------ | -------- | ---------------------------------------------------- |
| `lastUpdatedAt`     | string | Yes      | `updatedAt` của sự cố                                |
| `resolutionSummary` | string | Yes      | **≥ 20** ký tự sau trim: biện pháp đã làm và kết quả |

```json
{
  "lastUpdatedAt": "2026-10-18T06:42:10Z",
  "resolutionSummary": "Changed the flat tyre with the spare wheel, checked the horses, the truck runs normally again."
}
```

**`200 OK`** — `value` là `Incident` (mục 3.2) với `status = RESOLVED`, `resolvedAt`, `emergencySettlementRequired = false`, `severity` **giữ nguyên**, `canResolve = false`, `availableActions = []`. Thông báo: LM, RC (mục Thông báo).

Lỗi riêng:

| HTTP | errorCode                  | Message                                                                                                                                                                         |
| ---- | -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 403  | `FORBIDDEN`                | Chỉ Driver / Escort được phân công mới tự xử lý xong sự cố                                                                                                                      |
| 404  | `INCIDENT_NOT_FOUND`       | Incident not found                                                                                                                                                              |
| 422  | `INVALID_INCIDENT_STATUS`  | Sự cố đã được tiếp nhận hoặc đã đóng. Nhờ quản lý logistics đóng sự cố (IN9)                                                                                                    |
| 422  | `HAS_OPEN_EMERGENCY_COSTS` | Incident has an emergency cost request that is pending or approved. The logistics manager must close it. `value.requests[]` = `{ emergencyCostRequestId, requestCode, status }` |
| 409  | `INVALID_TRANSPORT_STATUS` | The transport must be IN_TRANSIT                                                                                                                                                |
| 409  | `INCIDENT_MODIFIED`        | The incident was just modified. Please reload the page                                                                                                                          |
| 400  | `VALIDATION_ERROR`         | `resolutionSummary` trống hoặc dưới 20 ký tự                                                                                                                                    |

**FE:** nút [Đã xử lý xong] chỉ hiện khi `availableActions` có `SELF_RESOLVE`; xác nhận trước khi gửi vì `RESOLVED` không mở lại được.

---

---

