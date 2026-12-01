# Flow 5 — Tóm tắt Use case (UC-55 → UC-61-b) kèm API tương ứng

> Tóm tắt từ 8 file `UC-55…UC-61-b` cùng thư mục. Mỗi UC có một bảng **API** để đối chiếu với `api-contract/flow5.md` (mã `IN*`, `RT*`, `CO*`; mục "Flow 3 / Flow 8" là API của flow khác mà Flow 5 gọi tới).
> Chỗ nào contract **khác UC** thì ghi ở dòng "Lệch UC" kèm mã điểm mở `O-F5-xx` (xem bảng "Điểm còn mở" trong `flow5.md`).
> Viết tắt vai trò: **DRV** Driver · **ESC** Escort · **RC** Fleet & Route Coordinator · **LM** Logistics Manager · **TS** Transport Specialist · **CUS** Customer.

## 0. Bức tranh chung

Flow 5 xử lý **sự cố xảy ra khi chuyến đang chạy** (`Transport = IN_TRANSIT`): báo sự cố → cảnh báo cho quản lý → (nếu cần) đổi lộ trình → xin duyệt chi phí khẩn cấp → đóng sự cố → chuyển số liệu sang Flow 6.

```text
DRV/ESC báo sự cố (UC-55, UC-56)
   ↓ tạo IncidentReport (INC-YYYYMMDD-XXXX, REPORTED) + Notification
LM/RC nhận cảnh báo realtime (UC-57) → "Xử Lý Ngay" → trang chi tiết sự cố
   ↓
Cần đổi lộ trình? (UC-58)
   RC đề xuất BACKUP → LM duyệt          |  BACKUP cũng hỏng → LM chọn: Chờ (Hold & Wait) hoặc Quay đầu (RETURN)
   ↓
Phát sinh chi phí: DRV/ESC/RC đề xuất (UC-59) → LM duyệt/từ chối (UC-61-a) → RC đổi xe nếu cần (UC-61-b)   (một sự cố có thể có nhiều đề xuất)
   ↓
Đóng sự cố (UC-60) khi không còn đề xuất PENDING → RESOLVED
   (sự cố chưa ai tiếp nhận và chưa có chi phí: DRV/ESC tự đóng được, IN11)
   ↓
Flow 6: FinancialReport.total_emergency_cost = Σ approved_amount; hóa đơn phụ thu SUPPLEMENTARY
```

**Thực thể chính (DB v9):** `IncidentReport` (+ `VehicleIncidentDetail`, `HorseHealthIncidentDetail`), `EmergencyCostRequest`, `CostApprovalDecision` (1-1 với request), `Notification` + `AccountNotification`, `RoutePlan` / `RoutePlanRoute` (`superseded_at`), `ComplianceDossier` loại `MAIN` / `EXTRA`.

**Trạng thái sự cố:** `REPORTED` → (`PENDING`) → `RESOLVED` hoặc `CANCELLED`. **Mức độ (`severity`) chỉ tăng, không giảm** (IN12): sự cố đã xử lý xong vẫn giữ mức đã ghi để Flow 6 thống kê rủi ro. **Trạng thái chi phí:** `PENDING` → `APPROVED` / `REJECTED` / `CANCELLED`.

**Quy ước tiền:** VND, số nguyên, > 0 (BR-058). Mọi khoản chi do **LM duyệt** (`approved_amount` là con số tài chính duy nhất, không có "số thực chi").

**Bảng tổng hợp UC → API**

| UC | Tên | Ai làm | API chính |
| -- | --- | ------ | --------- |
| UC-55 | Báo sự cố xe / giao thông | DRV, ESC | IN1, IN4, IN3, IN6, IN12 |
| UC-56 | Báo sự cố sức khỏe ngựa | ESC, DRV | IN2, IN3, IN5, IN6 |
| UC-57 | Nhận cảnh báo khẩn cấp | LM, RC (TS xem) | Flow 8 (thông báo) + IN7, IN8 |
| UC-58 | Đổi lộ trình khẩn cấp | RC đề xuất, LM duyệt | RT1, RT2, RT3, IN8 + Flow 3 EC1–EC4, RP1, RP7 |
| UC-59 | Đề xuất chi phí khẩn cấp | DRV, ESC, RC | CO1, CO4, CO2, CO3 |
| UC-60 | Đóng sự cố, quyết toán | LM (DRV/ESC tự đóng khi không có chi phí) | IN9, IN10, IN8, IN11 |
| UC-61-a | Duyệt / từ chối chi phí | LM | CO2, CO3, CO5 |
| UC-61-b | Đổi xe giữa chặng khi sự cố | RC | RP8 (Flow 3) |

---

## Việc phải đổi ở Flow 3 và Flow 4 (chốt 20/10)

Chi tiết request, response, file BE và việc FE nằm ở đầu `api-contract/flow5.md`. FE của hai việc này giao cho **Dương**.

| Mã | Ở đâu | Đổi gì |
| -- | ----- | ------ |
| **D6** | Flow 3 EC2 `REJECT` của RETURN | RoutePlan RETURN `DRAFT → REJECTED_BY_MANAGER` (trước là `CANCELLED`); thêm thông báo `URGENT` cho **Driver + Escort** của chặng hiện tại, nội dung nhúng nguyên `note` của LM; vẫn báo RC. BE phải loại cả `REJECTED_BY_MANAGER` ở mọi chỗ đang loại RoutePlan bằng `!= CANCELLED` (8 file, đặc biệt `Plans.cs:42` để RC gửi lại được RETURN). FE: nút LM đổi nhãn thành **[Không Duyệt RETURN & Chỉ Đạo Chờ Đợi]**, thêm nhãn trạng thái `REJECTED_BY_MANAGER` |
| **C9** | Flow 4 GP2, OT2, thông báo HO5 | GP2 chỉ nhận vị trí của **Driver đang phụ trách chặng `IN_TRANSIT`**; điểm của Driver khác trả `200` với `accepted = false`. Driver 1 không cần tắt vị trí. OT2 thêm `currentSegment.isMine`. Thông báo bàn giao nhắc Driver 2 bật vị trí. FE: Driver 2 bị khóa mọi chức năng (chỉ xem thông báo) tới khi bật vị trí; chạm vào chuyến thì hiện popup chặn |

---

## UC-55 — Báo cáo sự cố phương tiện và giao thông

**Mục đích:** tài xế báo ngay hỏng xe, tai nạn, nổ lốp, ùn tắc… kèm ảnh và vị trí để trung tâm kịp cứu hộ / đổi lộ trình.

**Điều kiện:** Driver đã đăng nhập (web mobile); `Transport = IN_TRANSIT`, tài xế đang phụ trách chặng hiện tại; xe `IN_USE`.

**Luồng chính**
1. Chọn loại **Phương tiện / Giao thông** (từ nút "Báo cáo sự cố" hoặc màn chi tiết chặng).
2. Form: chuyến, xe, chặng **tự điền (chỉ đọc)**; GPS tự lấy và gợi ý `Location` gần nhất. Tài xế nhập:
   - `incident_type`: `BREAKDOWN`, `ACCIDENT`, `TIRE_DAMAGE`, `ENGINE_FAILURE`, `TEMPERATURE_CONTROL_FAILURE` (cực kỳ nguy cấp), `EQUIPMENT_FAILURE`, `OTHER`.
   - `severity`: `LOW` · `MEDIUM` (chậm < 1h) · `HIGH` (dừng chờ cứu hộ) · `CRITICAL` (nguy cơ cho ngựa, xe bất động).
   - `vehicle_operable` (xe còn chạy chậm được không), `repair_required`, `towing_required`, `replacement_vehicle_required`.
   - `title`, `description` (≥ 10 ký tự), `immediate_action`, `estimated_repair_cost` (nếu biết), `emergency_settlement_required` (cần giải ngân ngay), ảnh hiện trường (nhiều ảnh, BR-049).
3. Gửi → hệ thống kiểm tra rồi lưu **trong một transaction**: sinh `INC-YYYYMMDD-XXXX`, tạo `IncidentReport` (`category = VEHICLE`, `status = REPORTED`) + `VehicleIncidentDetail`; nếu xe **không chạy được và cần xe thay** → `Vehicle.status = OUT_OF_SERVICE`.
4. Tạo `Notification` `INCIDENT` gửi **LM + RC**: `URGENT` nếu `HIGH`/`CRITICAL`, còn lại `HIGH`.
5. Tài xế thấy màn hướng dẫn an toàn: thông báo đã gửi, hotline quản lý, hướng dẫn thông gió cho ngựa.

**Rẽ nhánh**
- **ALT-01 (BOTH):** xe hỏng làm ngựa bị ảnh hưởng → chọn `category = BOTH`, mức mặc định `CRITICAL`, Escort bổ sung chi tiết ngựa (UC-56), chuông đỏ.
- **ALT-02:** sau khi gửi (còn `REPORTED`/`PENDING`) tài xế bổ sung ảnh biên lai, chi phí thực tế, ghi chú sửa chữa.
- **EXC-01 mất mạng:** lưu form + ảnh cục bộ (IndexedDB), báo cam kèm hotline, tự gửi khi có sóng.
- **EXC-02:** thiếu loại sự cố hoặc mô tả < 10 ký tự → viền đỏ, không gửi.

**Quyền:** UC ghi chỉ `DRIVER` và `RC` được tạo; **contract chốt `DRV` và `ESC` đều tạo được** (UC-55 thêm Escort, bỏ RC khỏi AC-003, O-F5-07); `RC`, `TS`, `CUS` bị `403` khi tạo.

**Mức độ và thông báo cho khách hàng (O-F5-29, O-F5-30, O-F5-31):** mức `LOW` / `MEDIUM` chỉ báo nội bộ; từ `HIGH` trở lên thì Customer nhận **mọi thông báo đã làm sạch** (tạo, **mỗi lần tăng mức kể cả HIGH lên CRITICAL**, đóng, hủy; không nêu loại sự cố, ngựa, xe, chi phí). LM **không mở lại** sự cố đã đóng; không có bảng lịch sử đổi mức. Vì vậy crew chỉ được **tăng** mức, không giảm. Danh mục "thế nào là HIGH / CRITICAL" do Khuyên soạn, chưa có.

| API | Endpoint | Vai trò | Dùng cho |
| --- | -------- | ------- | -------- |
| **IN1** | `POST /api/v1/incidents/vehicle` | DRV, ESC | Bước 3: tạo sự cố xe (cả `BOTH`) |
| **IN4** | `PATCH /api/v1/incidents/{incidentReportId}/vehicle-detail` | LM, RC, người báo | ALT-02: bổ sung thông tin / ảnh |
| **IN3** | `POST /api/v1/incidents/{incidentReportId}/horse-details` | ESC | ALT-01: thêm chi tiết ngựa vào sự cố `BOTH` |
| **IN6** | `GET /api/v1/transports/{transportId}/emergency-contacts` | LM, RC, DRV, ESC | Bước 5: hotline |
| **IN12** | `POST /api/v1/incidents/{incidentReportId}/raise-severity` | LM, RC, DRV, ESC | **Không có trong UC**: tăng mức độ (không giảm), báo Customer mỗi lần lên `HIGH` hoặc `CRITICAL` |
| Flow 4 OT2/OT3 | — | — | Điền sẵn chuyến, xe, chặng |

**Lệch UC:** ai được báo (UC cho DRV + RC; **đã chốt DRV + ESC, RC không tạo**, cần sửa UC-55 AC-003 và RACI) → O-F5-07 · `location_id` bắt buộc nhưng form chỉ có GPS → O-F5-06 · ảnh: contract coi **không bắt buộc, ≤ 5**, DB V9 chưa lưu được ảnh → O-F5-19, B-F5-01 · ảnh gửi bằng presigned `publicId`, không còn multipart → O-F5-27 · gửi lại khi mất mạng không có khóa chống trùng → O-F5-11.

---

## UC-56 — Báo cáo sự cố sức khỏe ngựa khẩn cấp

**Mục đích:** Escort báo ngựa bị colic, chấn thương, sốt cao, mất nước… kèm sinh hiệu và ảnh để quản lý điều bác sĩ thú y hoặc đổi hướng vào bệnh viện thú y.

**Điều kiện:** Escort đã đăng nhập; `Transport = IN_TRANSIT`, Escort được phân công chặng đang chạy; ngựa thuộc `BookingHorse` của chuyến.

**Luồng chính**
1. Hệ thống hiện danh sách ngựa của chuyến kèm tình trạng sức khỏe gần nhất; Escort chọn ngựa gặp sự cố (nhận diện: tên, số vi chip, giống, số chuồng).
2. Form:
   - `incident_type`: `COLIC`, `INJURY`, `DEHYDRATION`, `RESPIRATORY_ISSUE`, `FEVER`, `STRESS`, `FATIGUE`, `OTHER`.
   - Sinh hiệu: thân nhiệt, nhịp tim, nhịp thở.
   - `condition_description`, `symptoms`, `severity` (`HIGH`/`CRITICAL`), `first_aid_provided`, `veterinarian_required`, `veterinarian_contacted_at` + `veterinarian_instruction` (nếu đã gọi thú y), `medication_given`, `horse_transportable` (đi tiếp được / không / cần theo dõi).
   - Ảnh vết thương, tình trạng ngựa.
3. Kiểm tra: cảnh báo nếu sinh hiệu ra ngoài ngưỡng bình thường (BR-050: nhiệt 37.5–38.5 °C, tim 28–44, thở 8–16); **chặn cứng** nếu ra ngoài giới hạn sinh lý (UC: 35–43 °C).
4. Lưu trong một transaction: `IncidentReport` (`category = HORSE_HEALTH`, `REPORTED`) + `HorseHealthIncidentDetail`; tiêu đề tự sinh `[SỰ CỐ Y TẾ] Ngựa … - …`.
5. Phát `Notification` **`URGENT`** (`HORSE_HEALTH`) tới **LM + RC** qua WebSocket/Push.
6. Escort thấy sổ tay sơ cứu theo loại bệnh và nút gọi bác sĩ thú y trưởng.

**Rẽ nhánh**
- **ALT-01:** nhiều ngựa trong một báo cáo → nhiều `HorseHealthIncidentDetail` cùng một `IncidentReport` (1-N).
- **ALT-02:** thú y địa phương khám xong → Escort ghi `outcome_note`, thuốc đã dùng, cập nhật `horse_transportable`; báo LM.
- **EXC-01:** nhập sinh hiệu vô lý (49 °C, 300 bpm) → chặn, nhắc kiểm tra lại nhiệt kế.
- **EXC-02:** mất sóng → lưu cục bộ, ưu tiên sơ cứu, gửi khi có sóng.

**Quy tắc quan trọng:** hồ sơ y tế **bất biến** (BR-051): không sửa / xóa chẩn đoán ban đầu, chỉ ghi bổ sung. Quyền: chỉ `ESC`; vai trò khác `403`.

| API | Endpoint | Vai trò | Dùng cho |
| --- | -------- | ------- | -------- |
| **IN2** | `POST /api/v1/incidents/horse-health` | ESC, DRV | Bước 4: tạo sự cố ngựa (một hoặc nhiều ngựa) |
| **IN3** | `POST /api/v1/incidents/{incidentReportId}/horse-details` | ESC | ALT-01: thêm ngựa vào sự cố đã có |
| **IN5** | `PATCH /api/v1/incidents/{incidentReportId}/horse-details/{horseHealthIncidentDetailId}` | LM, RC, người báo | ALT-02: cập nhật kết quả khám thú y |
| **IN6** | `GET /api/v1/transports/{transportId}/emergency-contacts` | LM, RC, DRV, ESC | Bước 6: hotline |
| Flow 4 HH1 | — | — | Danh sách ngựa của chuyến |

**Lệch UC:** UC bắt buộc ≥ 1 ảnh, screen và contract **không bắt buộc, ≤ 5** → O-F5-19 · mức nghiêm trọng: UC chỉ `HIGH`/`CRITICAL`, screen cho cả 4 mức → O-F5-18 · khoảng sinh hiệu chặn cứng (UC 35–43 °C so với Flow 4 30–43 °C) → O-F5-15 · "cập nhật sức khỏe ngựa sang CRITICAL" thực hiện bằng `HorseHealthLog` `INCIDENT_FOLLOWUP` vì DB không có trạng thái riêng → O-F5-08 · không có bảng audit cho bổ sung → O-F5-09 · `isolation_required` không có cột DB → O-F5-20.

---

## UC-57 — Tiếp nhận cảnh báo khẩn cấp

**Mục đích:** LM và RC nhận cảnh báo ngay khi có sự cố hoặc đề xuất chi phí, thấy được tóm tắt và bấm một nút để vào đúng màn xử lý.

**Điều kiện:** đăng nhập web desktop với vai trò `LM` hoặc `RC`; kết nối realtime (WebSocket / SSE) đang `CONNECTED`. **Trigger:** có `Notification` loại `INCIDENT`, `HORSE_HEALTH`, `EMERGENCY_COST` hoặc `ROUTE` với `priority` `HIGH`/`URGENT`.

**Luồng chính**
1. UC-55 / 56 / 59 tạo `Notification` + `AccountNotification` cho LM và RC phụ trách chuyến; server đẩy xuống trình duyệt.
2. Giao diện phản ứng theo mức ưu tiên:
   - **`URGENT`:** âm báo động lặp, **modal đỏ toàn màn hình**, tăng badge chuông; hiện mã sự cố, chuyến / xe / ngựa, tiêu đề + nội dung, `occurred_at`, vị trí + tọa độ.
   - **`HIGH`:** toast cam góc trên phải, 15 giây hoặc đến khi người dùng thao tác.
3. Bấm **"Xử Lý Ngay"** → `AccountNotification` thành `READ` (`read_at`), giảm badge, **điều hướng theo `action_url`** (chi tiết sự cố, màn đổi lộ trình UC-58, màn duyệt chi phí UC-61).

**Rẽ nhánh**
- **ALT-01 Trung tâm thông báo:** chuông → danh sách tab *Tất cả / Khẩn cấp / Sự cố / Tài chính*, `URGENT`/`HIGH` ghim đầu, lọc chưa đọc / đã đọc; bấm một mục = đánh dấu đã đọc + chuyển trang.
- **ALT-02:** "Đánh dấu tất cả đã đọc".
- **ALT-03:** mọi `URGENT` gửi thêm **email** cho LM (`[EMERGENCY ALERT - PEGAXUS] …`).
- **EXC-01 rớt WebSocket:** báo vàng, tự kết nối lại (2s, 4s, 8s…), đồng thời **polling 15 giây** đến khi nối lại.
- **EXC-02 trình duyệt chặn âm thanh:** banner nhắc bấm bật; viền đỏ nhấp nháy vẫn hoạt động.

**Quy tắc:** chỉ LM + RC + TS (RC, TS được phân công Transport Plan) nhận thông báo kỹ thuật nội bộ (sự cố, đổi lộ trình; chi phí vẫn chỉ LM và người đề xuất); `CUSTOMER` **chỉ** nhận thông báo đã làm sạch về sự cố từ `HIGH` trở lên, bấm vào xem được chi tiết, ẩn chi phí / nút hành động / SĐT (O-F5-30, O-F5-16, UC-57 AC-003 cần sửa); độ trễ ≤ 800 ms; không dùng SMS.

| API | Endpoint | Vai trò | Dùng cho |
| --- | -------- | ------- | -------- |
| **Flow 8** | `GET /notifications`, `PATCH …/read`, `read-all`, SignalR | LM, RC | Chuông, danh sách, đánh dấu đã đọc, đẩy realtime |
| **IN7** | `GET /api/v1/incidents` | LM, RC, TS, DRV, ESC | Danh sách sự cố (đích sau khi bấm thông báo) |
| **IN8** | `GET /api/v1/incidents/{incidentReportId}` | LM, RC, TS, DRV, ESC; **Customer: chỉ đọc, ẩn chi phí / nút hành động / SĐT** cho sự cố `HIGH` / `CRITICAL` của Booking mình | Chi tiết sự cố, đích của `action_url` |

**Lệch UC:** UC-57 **không có API riêng**, dùng Flow 8; `action_url` đổi sang route `/admin/incidents/{id}` · Customer nhận thông báo khi `HIGH` / `CRITICAL` và **bấm vào thì xem chi tiết (ẩn chi phí, nút hành động, SĐT)** (IN8 bản Customer; O-F5-16, O-F5-30) · cần thêm filter thông báo ở Flow 8 (F5-X6).

---

## UC-58 — Đề xuất chuyển lộ trình khẩn cấp

**Mục đích:** khi tuyến chính (`PRIMARY`) không đi tiếp được, RC đề xuất chuyển sang tuyến dự phòng (`BACKUP`) đã lập sẵn; nếu cả hai đều hỏng thì LM quyết định **chờ** hoặc **quay đầu (`RETURN`)**.

**Quy tắc then chốt**
- **Không được tự vẽ tuyến tránh** giữa đường: chỉ dùng `RoutePlan` đã chuẩn hóa loại `PRIMARY` / `BACKUP` / `RETURN` (để giữ trạm nghỉ 24h chuẩn EU/UK, BCP kiểm dịch chỉ định, xe đạt chuẩn).
- Chỉ **LM** được phê duyệt kích hoạt (RC / DRV gọi → `403`).
- Chặng chưa đi của tuyến cũ được đánh dấu thay thế: `superseded_at = now()` (tuyến cũ **giữ `ACTIVE`**, DB V9 không có `SUPERSEDED`, O-F5-24); tuyến mới → `ACTIVE`.
- **RETURN:** **không** rollback hồ sơ pháp lý cũ về `DRAFT` (BR-048); tự tạo thêm bộ hồ sơ **`EXTRA`** cùng chuyến, TS nộp bổ sung kiểm dịch chiều về, thẩm định song song `MAIN + EXTRA`.

**Điều kiện:** `RC` (đề xuất) hoặc `LM` (duyệt) đăng nhập; chuyến `IN_TRANSIT`; đã có sự cố `REPORTED`/`IN_PROGRESS`; xe / ngựa không thể đi tiếp theo `PRIMARY`.

**Luồng chính (BACKUP)**
1. RC mở màn Xử lý lộ trình khẩn cấp: bản đồ với GPS xe, chặng đang chạy, các chặng còn lại, chi tiết sự cố.
2. RC chọn một `BACKUP` đã lập sẵn (UC-37) phù hợp vị trí hiện tại, xác định điểm rẽ nối.
3. Hệ thống kiểm tra tuân thủ: giờ lái liên tục tối đa 8h, nghỉ ≥ 45 phút (BR-033); tuyến > 24h phải có trạm nghỉ 24h có chuồng đệm rơm (BR-034).
4. RC nhập `reroute_reason`, ETA chênh lệch, chi phí phát sinh (đi kèm UC-59) và **trình LM**; thông báo `ROUTE` `URGENT` tới LM.
5. LM xem bản đồ so sánh `PRIMARY` cũ với `BACKUP` đề xuất, bấm **Phê duyệt**.
6. Một transaction: chặng chưa đi tuyến cũ gán `superseded_at` (tuyến cũ giữ `ACTIVE`), `RoutePlan` mới `ACTIVE`, chặng mới `PLANNED`; gửi lộ trình mới realtime cho DRV + ESC.

**Rẽ nhánh**
- **ALT-01 Chờ (Hold & Wait):** RC báo cả hai tuyến không khả thi → LM (thấy ngựa ổn, chờ dự kiến < 4h) chọn "Tạm dừng chờ": tài xế đưa xe vào bãi an toàn gần nhất, đặt đồng hồ chờ tối đa (ví dụ 3h), Escort đo sức khỏe ngựa mỗi 30 phút. Hết giờ: `BACKUP` thông → quay về bước 4; vẫn hỏng → ALT-02.
- **ALT-02 Quay đầu (RETURN):** ngựa suy kiệt hoặc hết giờ chờ → LM kích hoạt `RETURN` (`primary_route_plan_id` trỏ về tuyến chính); tuyến cũ `superseded`, giữ hồ sơ `MAIN`, tạo hồ sơ `EXTRA`, báo TS chuẩn bị kiểm dịch chiều về, gửi chỉ dẫn quay đầu cho tài xế.
- **ALT-03 LM trực ca đêm:** LM tự chọn `BACKUP` / `RETURN` và bấm "Phê duyệt & Kích hoạt ngay", bỏ qua bước chờ duyệt.
- **EXC-01:** xe chết máy hoàn toàn và không còn xe nội bộ trong bán kính 100 km → cảnh báo đỏ, RC điều xe thuê ngoài (`TransportProvider`, UC-42) hoặc đưa ngựa vào chuồng lưu giữ `EMERGENCY_STABLE`.
- **EXC-02:** RETURN phải qua lại biên giới → cảnh báo cần kiểm dịch tái nhập, hồ sơ `EXTRA` đã tự tạo, TS xác nhận trước khi xe tới cửa khẩu.

| API | Endpoint | Vai trò | Dùng cho |
| --- | -------- | ------- | -------- |
| **RT1** | `GET /api/v1/incidents/{incidentReportId}/reroute-context` | LM, RC | Bước 1–2: bản đồ, các tuyến `BACKUP` / `RETURN` khả dụng |
| **RT2** | `POST /api/v1/incidents/{incidentReportId}/reroute-escalation` | RC | ALT-01 bước 2–3: báo cả hai tuyến không khả thi, chuyển quyền cho LM |
| **RT3** | `POST /api/v1/incidents/{incidentReportId}/route-hold` | LM | ALT-01 bước 5: tạm dừng chờ (có `monitorIntervalMinutes`) |
| **IN8** | `GET /api/v1/incidents/{incidentReportId}` | LM, RC… | Chi tiết sự cố trong màn đổi lộ trình |
| Flow 3 **EC1** | `POST /api/v1/route-plans/{routePlanId}/change-request` | RC | Bước 4: trình LM duyệt `BACKUP` |
| Flow 3 **EC2** | `POST /api/v1/route-plans/{routePlanId}/change-decision` | LM | Bước 5–6: duyệt (kích hoạt thật, tạo `EXTRA` với RETURN). **Từ chối RETURN (kịch bản B):** `REJECTED_BY_MANAGER` + báo Driver, Escort kèm LM Note (D6) |
| Flow 3 **EC3, EC4, RP1, RP7, OS1** | — | — | Kích hoạt `RETURN` thật, tạo RoutePlan `RETURN`, phối hợp hồ sơ `EXTRA` |

**Lệch UC (quan trọng):**
- **RETURN không kích hoạt ngay** như UC ALT-02 (**đã chốt O-F5-01**): giống Flow 3, chuỗi là RP1 (tạo `RETURN`) → EC2 (tạo hồ sơ `EXTRA`) → Customer nộp → `EXTRA` được duyệt → EC3 → EC4. Khác Flow 3 ở luồng sự cố: **LM tự làm cả chuỗi không cần RC** và xem sự cố từ xa bằng web.
- **LM từ chối RETURN (kịch bản B, chốt 20/10, theo Khuyên):** RoutePlan RETURN chuyển **`REJECTED_BY_MANAGER`** (không còn `CANCELLED` như Flow 3 cũ), `note` của LM (≥ 10 ký tự, ghi vào `route_note`) gửi thẳng **Driver + Escort** là chỉ đạo chờ (`URGENT`) và báo RC; nút "Đã Nhận Chỉ Đạo" chỉ đánh dấu thông báo đã đọc. **Flow 3 EC2 phải đổi** (mục D6 trong `flow5.md`). Khác RT3 ở chỗ không có đồng hồ chờ, không ghi `IncidentHold`.
- ALT-03: LM được tạo `RETURN` ở RP1 (Flow 3 chỉ cho RC) → **đã chốt O-F5-02**, mục D3 trong `flow5.md`.
- "Hold & Wait" **không thêm cột / bảng** (**đã chốt O-F5-03**): ghi bằng `Notification`, "chờ" chỉ là chỉ đạo, BE không tự đổi gì khi hết giờ, LM tự quyết bước tiếp.
- UC bước 4 chuyển RoutePlan sang `PENDING_MANAGER_APPROVAL`, nhưng Flow 3 EC1 không đổi trạng thái → O-F5-04 · `SUPERSEDED` không có trong enum DB V9 → O-F5-24 · sự cố ngay tại điểm bàn giao: chỉ crew chặng hiện tại nhận cảnh báo (đã chốt O-F5-25) · nhắc đo sức khỏe khi chờ → O-F5-17.

---

## UC-59 — Đề xuất chi phí phát sinh khẩn cấp

**Mục đích:** nhân viên hiện trường hoặc RC xin duyệt khoản chi khẩn cấp gắn với một sự cố (cứu hộ, sửa xe, thú y, thuốc, thuê chuồng, đổi tuyến…).

**Quy tắc then chốt:** mỗi đề xuất **bắt buộc gắn một sự cố** (`incident_report_id`), quan hệ **N-1**: một sự cố có thể có **nhiều đề xuất**. Thường lần 1 ở hiện trường (DRV/ESC: `TOWING`, `VEHICLE_REPAIR`, `VETERINARY`, `MEDICATION`), lần 2 ở trung tâm khi đổi tuyến (RC: `ROUTE_CHANGE`, `REPLACEMENT_VEHICLE`, `EMERGENCY_STABLE`). Mã `ECR-YYYYMMDD-XXXX`; mọi đề xuất do LM duyệt riêng.

**Điều kiện:** `DRV` / `ESC` / `RC` đăng nhập; có sự cố `REPORTED`/`PENDING` trên chuyến `IN_TRANSIT`.

**Luồng chính**
1. Từ màn Chi tiết sự cố hoặc màn Xử lý lộ trình, bấm **"Đề Xuất Chi Phí Khẩn Cấp"**.
2. Form: mã và loại sự cố (tự điền), **`category`** (`VETERINARY`, `MEDICATION`, `VEHICLE_REPAIR`, `TOWING`, `REPLACEMENT_VEHICLE`, `EMERGENCY_STABLE`, `ROUTE_CHANGE`, `ACCOMMODATION`, `OTHER`), `requested_amount` (VND nguyên), `currency = VND` (chỉ đọc), `description`, `justification`.
3. Kiểm tra: số tiền nguyên dương; `description` và `justification` ≥ 10 ký tự; sự cố tồn tại.
4. Lưu một transaction: tạo `EmergencyCostRequest` (`status = PENDING`, `requested_at`), `Notification` `EMERGENCY_COST` `HIGH` tới LM.
5. Hiện "Đề xuất ECR-… đã được gửi tới Quản lý Logistics".

**Rẽ nhánh**
- **ALT-01:** hai đề xuất độc lập cho cùng sự cố (ví dụ `TOWING` 15 triệu của tài xế, sau đó `REPLACEMENT_VEHICLE` 30 triệu của RC) → hệ thống chấp nhận, mã mới, LM duyệt từng cái.
- **ALT-02 Hủy:** người đề xuất hủy khi còn `PENDING` (tự khắc phục / bảo hiểm trả) với `cancellation_reason` → `CANCELLED`, báo LM.
- **EXC-01:** sự cố đã `CANCELLED`/`RESOLVED` → `422 INVALID_INCIDENT_STATUS`.
- **EXC-02:** số tiền âm / 0 / chữ → báo "phải là số nguyên dương VND".

**Quyền:** `DRV`, `ESC`, `RC`; `CUS`, `TS` bị `403`.

| API | Endpoint | Vai trò | Dùng cho |
| --- | -------- | ------- | -------- |
| **CO1** | `POST /api/v1/incidents/{incidentReportId}/emergency-cost-requests` | DRV, ESC, RC | Bước 4: tạo đề xuất |
| **CO4** | `POST /api/v1/emergency-cost-requests/{emergencyCostRequestId}/cancel` | người đề xuất (DRV, ESC, RC) | ALT-02: hủy khi `PENDING` |
| **CO2** | `GET /api/v1/emergency-cost-requests` | LM, RC, TS, DRV, ESC | Danh sách đề xuất (AC-002: thấy cả hai đề xuất của một sự cố) |
| **CO3** | `GET /api/v1/emergency-cost-requests/{emergencyCostRequestId}` | LM, RC, TS, DRV, ESC | Chi tiết một đề xuất |

**Lệch UC:** `currency` **không gửi** trong request (luôn VND) · `invoiceRequired` (cần hóa đơn VAT) từ screen chưa có cột DB → ghép vào cuối `description` → B-F5-04 · ảnh biên lai (presigned, chưa lưu được) → B-F5-01, O-F5-27 · ai được tạo (Escort có trong UC nhưng screen chỉ DRV + RC) → O-F5-23 · UC cũ có ý "dưới ngưỡng quỹ dự phòng thì không cần duyệt", UC mới bỏ: **mọi đề xuất đều qua LM** → O-F5-14 · người đề xuất không lưu trong DB → B-F5-03.

---

## UC-60 — Xác nhận hoàn tất chi phí và đóng sự cố

**Mục đích:** đóng chu trình sự cố: xác nhận mọi khoản chi đã có quyết định, ghi báo cáo xử lý, chuyển sự cố sang `RESOLVED` và bàn giao số liệu cho Flow 6.

**Lưu ý kiến trúc (DB v9):** **không có** `actual_spent_amount`, **không có** bảng lưu chứng từ chi phí khẩn cấp, enum `emergency_cost_status` chỉ có 4 giá trị (`PENDING`, `APPROVED`, `REJECTED`, `CANCELLED`). Chứng từ giấy / hóa đơn đỏ giữa tài xế và kế toán là quy trình offline. `approved_amount` là con số duy nhất, được cộng vào `FinancialReport.total_emergency_cost` (UC-66) và ánh xạ 1-1 với `InvoiceItem.emergency_cost_request_id` (UC-67).

**Điều kiện:** vai trò `LM` (đóng có chi phí, IN9) hoặc `DRV` / `ESC` (tự đóng, IN11, xem dưới); sự cố `REPORTED`/`PENDING`; **không còn đề xuất chi phí `PENDING`**.

**Luồng chính**
1. Mở chi tiết sự cố; hệ thống hiện bảng đối soát: thông tin sự cố, danh sách đề xuất (mã, loại, đề xuất, được duyệt, trạng thái) và **tổng `SUM(approved_amount)`**.
2. Người dùng nhập `resolution_summary` (kết quả xử lý, xác nhận khoản đã giải ngân; ≥ 10 ký tự theo UC).
3. Bấm **"Đóng Sự Cố & Hoàn Tất Quyết Toán"**.
4. Kiểm tra: không còn `PENDING`; `resolution_summary` không trống.
5. Một transaction: `IncidentReport.status = RESOLVED`, `emergency_settlement_required = false`, `resolution_summary`, `resolved_at`; tạo `Notification` `INCIDENT` `NORMAL` "Sự cố đã đóng" kèm tổng chi phí duyệt, gửi LM, RC, Driver.

**Rẽ nhánh**
- **ALT-01 Không có chi phí:** sự cố nhẹ (kẹt xe, ngựa say xe tự ổn) → chỉ cần `resolution_summary`, đóng ngay, không đối soát.
- **EXC-01:** còn đề xuất `PENDING` → `422 UNRESOLVED_EMERGENCY_COSTS`, báo mã đề xuất cần duyệt ở UC-61 trước.
- **EXC-02:** thiếu `resolution_summary` → chặn.

| API | Endpoint | Vai trò | Dùng cho |
| --- | -------- | ------- | -------- |
| **IN9** | `POST /api/v1/incidents/{incidentReportId}/resolve` | LM | Bước 3–5: đóng sự cố, quyết toán |
| **IN8** | `GET /api/v1/incidents/{incidentReportId}` | LM, RC… | Bước 1: bảng đối soát (đề xuất + tổng đã duyệt) |
| **IN10** | `POST /api/v1/incidents/{incidentReportId}/cancel` | LM | **Không có trong UC**, có trong screen: hủy sự cố báo nhầm |
| **IN11** | `POST /api/v1/incidents/{incidentReportId}/self-resolve` | DRV, ESC | **Không có trong UC** (O-F5-28): crew tự đánh dấu đã xử lý, **không qua LM**. Chỉ khi sự cố còn `REPORTED`, chưa có đề xuất chi phí nào `PENDING` / `APPROVED`, `Transport = IN_TRANSIT`, `resolutionSummary` ≥ 20 ký tự. Giữ nguyên `severity`; LM, RC được báo |

**Lệch UC:** UC cho `LM`, `DRV`, `RC` đóng sự cố; **contract: `LM` đóng sự cố có chi phí (IN9); `DRV` / `ESC` tự đóng khi chưa có chi phí (IN11); `RC` không đóng** → O-F5-10, O-F5-28 · `resolution_summary`: UC ≥ 10 ký tự, screen ≥ 20 và thêm ô xác nhận `emergency_settlement_confirmed` → O-F5-22 · **hủy sự cố báo nhầm (IN10)** là bổ sung theo screen, UC-55…61 không có → O-F5-21.

---

## UC-61-a — Phê duyệt chi phí phát sinh khẩn cấp

**Mục đích:** LM thẩm định từng đề xuất chi phí, duyệt (toàn phần hoặc một phần) hoặc từ chối, để giải ngân xử lý sự cố; số tiền duyệt là căn cứ tài chính chuyển sang Flow 6.

**Quy tắc then chốt:** chỉ **LM** được duyệt (khác `403`). Quyết định lưu ở `CostApprovalDecision`, **1-1 với đề xuất** (`emergency_cost_request_id` unique, không thể có hai quyết định). Mỗi đề xuất của cùng sự cố duyệt **độc lập**.

**Điều kiện:** LM đăng nhập; có đề xuất `PENDING`; sự cố liên kết còn hoạt động. **Trigger:** LM bấm thông báo (UC-57) hoặc vào mục "Emergency Cost Approvals".

**Luồng chính (duyệt)**
1. Mở chi tiết đề xuất: mã, người đề xuất, thời gian, loại chi phí, `requested_amount` (có dấu phân cách hàng nghìn), `justification`, vị trí xe, tình trạng ngựa, phương án lộ trình đang áp dụng.
2. Chọn **Phê Duyệt**: số tiền duyệt mặc định bằng số đề xuất, LM có thể **giảm**; nhập `decision_reason` (ví dụ yêu cầu lấy hóa đơn đầy đủ).
3. Bấm **Xác Nhận Phê Duyệt**. Một transaction: tạo `CostApprovalDecision` (`APPROVED`, `approved_amount`, `decided_at`), đề xuất → `APPROVED` + `approved_amount`, gửi `Notification` `EMERGENCY_COST` `HIGH` "Chi phí đã được duyệt" cho người đề xuất.
4. Màn hình làm mới nhãn `APPROVED`, người duyệt, thời điểm.

**Rẽ nhánh**
- **ALT-01 Từ chối:** bắt buộc `decision_reason` ≥ 10 ký tự; `CostApprovalDecision` `REJECTED`, `approved_amount = 0`, đề xuất → `REJECTED`, báo người đề xuất kèm lý do.
- **ALT-02 Duyệt một phần:** ví dụ đề xuất 30 triệu, duyệt tối đa 22 triệu theo định mức hợp đồng, ghi lý do điều chỉnh.
- **EXC-01 Đã có người xử lý:** đề xuất không còn `PENDING` → `409 CONFLICT` "đã được xử lý bởi … lúc …, vui lòng tải lại".
- **EXC-02:** vai trò khác LM → `403`.
- **EXC-03:** số duyệt > số đề xuất hoặc ≤ 0 → báo lỗi.

| API | Endpoint | Vai trò | Dùng cho |
| --- | -------- | ------- | -------- |
| **CO5** | `POST /api/v1/emergency-cost-requests/{emergencyCostRequestId}/decision` | LM | Bước 3, ALT-01, ALT-02: `APPROVE` / `REJECT` (+ `approvedAmount`, `decisionReason`) |
| **CO2** | `GET /api/v1/emergency-cost-requests` | LM… | Mục "Emergency Cost Approvals": danh sách chờ duyệt |
| **CO3** | `GET /api/v1/emergency-cost-requests/{emergencyCostRequestId}` | LM… | Bước 1: trang chi tiết đề xuất |

**Lệch UC:** `approved_amount` khi `REJECTED` (UC chỉ nói decision = 0) → cả hai bằng 0, O-F5-12 · hóa đơn phụ thu `SUPPLEMENTARY` "nếu lỗi từ phía khách" nhưng DB không có cờ lỗi khách → O-F5-13.

---

## Bảng đối chiếu nhanh: API → UC

| API | UC | Vai trò gọi |
| --- | -- | ----------- |
| IN1 | UC-55 | DRV, ESC |
| IN2 | UC-56 | ESC, DRV |
| IN3 | UC-55 ALT-01, UC-56 ALT-01 | ESC |
| IN4 | UC-55 ALT-02 | LM, RC, người báo |
| IN5 | UC-56 ALT-02 | LM, RC, người báo |
| IN6 | UC-55, UC-56 (hotline) | LM, RC, DRV, ESC |
| IN7, IN8 | UC-57 (đích của thông báo), UC-58, UC-60 | LM, RC, TS, DRV, ESC (Customer: IN8 ẩn chi phí / nút / SĐT, cho `HIGH` / `CRITICAL`) |
| RT1, RT2, RT3 | UC-58 | RT1 LM/RC · RT2 RC · RT3 LM |
| CO1, CO4 | UC-59 | DRV, ESC, RC |
| CO2, CO3 | UC-59, UC-61-a | LM, RC, TS, DRV, ESC |
| CO5 | UC-61-a | LM |
| RP8 (Flow 3) | UC-61-b, UC-39 | RC |
| IN9 | UC-60 | LM |
| IN10 | (screen, không có UC) | LM |
| IN11 | UC-60 (đường crew tự đóng, O-F5-28) | DRV, ESC |
| IN12 | UC-55, UC-56 (tăng mức, O-F5-29) | LM, RC, DRV, ESC |

Tổng **20 endpoint** của Flow 5. Chi tiết request / response / lỗi từng API xem `api-contract/flow5.md` (mục 4 → 8), điểm còn mở xem bảng `O-F5-01…32` (đã chốt tất cả trừ O-F5-31, danh mục HIGH / CRITICAL do Khuyên soạn, không chặn code).
