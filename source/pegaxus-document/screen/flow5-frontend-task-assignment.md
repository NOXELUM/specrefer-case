# Phân công nhiệm vụ Frontend — Flow 5 (Sự cố & Khẩn cấp)

> **Phạm vi:** chỉ việc **Frontend**. Việc Backend do nhóm BE tự chia, tài liệu này không giao.
> **Nguồn đối chiếu:** `api-contract/flow5.md` (20 API: IN1–IN12, RT1–RT3, CO1–CO5, quy tắc R1–R21, `availableActions`), `screen/flow5-screen-inventory.md` mục 1–9, UC-55 → UC-61, `business/Role_Permission_Matrix_And_RACI.md`.
> **Cách chia:** giống `flow3/4/6-frontend-task-assignment.md`: mỗi người **một feature** trong `src/features/`, mỗi feature có thư mục riêng, cùng với phần "ổ cắm" để ghép vào trang chi tiết sự cố.
> **Việc cũ của Flow 5 đã giao** (mục E của `api-contract/flow5.md`: sửa API Flow 3/4 cho Flow 5, kể cả **D6** và **C9** của Dương) **giữ nguyên**, tài liệu này chỉ thêm việc mới và cho biết nó cộng vào đâu.
> **Chưa có mã `SCR-F5-xxx` trong `flow5-screen-inventory.md`**: mã ở dưới do tài liệu này đặt, dùng để ghi lên board; inventory chưa cần sửa theo.

---

## ⚠️ Điểm cần biết trước khi code

| Mã  | Điều cần biết | FE xử lý |
| --- | ------------- | -------- |
| A-01 | **Ảnh chưa được BE lưu** (B-F5-01): IN1, IN2, IN3, IN4, CO1 nhận `photoFiles` (≤ 5 `{publicId}`, upload presigned trước) nhưng BE kiểm rồi bỏ, chưa có cột/bảng. | FE vẫn upload và gửi như contract. Khung hiển thị ảnh ở chi tiết làm sẵn nhưng nhận `[]` thì hiện "Chưa có ảnh". Không báo lỗi. |
| A-02 | **Sáu field của screen chưa có cột DB V9** (B-F5-04): `estimated_repair_hours`, `driver_safety_status`, `cargo_condition_note`, `isolation_required`, `invoice_required`, `receipt_photos`. | Dựng ô nhập nhưng **không gửi** cho tới khi contract thêm vào request; đánh dấu `TODO(B-F5-04)`. Khuyên giữ danh sách này trong `constants/incident.ts`. |
| A-03 | **UC-58 chỉ kích hoạt thật được khi Flow 3 sửa xong B1–B5** (kiểm tra xung đột lịch). BE `pegaxus-dev` chưa đổi từ 19/10. | Dương dựng đủ màn và gọi API; hiển thị `409 SCHEDULE_CONFLICT` BE trả, không tự xử. Dùng mock để demo. |
| A-04 | **O-F5-31 còn mở:** danh mục "thế nào là `HIGH` / `CRITICAL`" do Khuyên soạn. | Không chặn code. Khi có danh mục, Khuyên thêm văn bản gợi ý cạnh ô chọn `severity` ở form. |
| A-05 | **`availableActions` (R15) quyết định mọi nút.** FE không tự suy từ role/status. Customer **không** nhận `availableActions`. | Mọi nút hành động chỉ render khi tên có trong mảng IN8 trả về. |
| A-06 | **Nhiều người cùng sửa một sự cố:** mọi API ghi gửi `lastUpdatedAt`; BE trả `409 INCIDENT_MODIFIED` / `EMERGENCY_COST_MODIFIED`. | Hộp thoại "dữ liệu đã đổi, tải lại"; không tự ghi đè. |

---

## Quyết định chung cho cả ba người

| Chủ đề | Quy ước |
| ------ | ------- |
| Ai tạo sự cố | **DRIVER và ESCORT** được phân công (IN1, IN2). RC **không** tạo. LM, RC, TS chỉ xem/quản lý. |
| Ai thấy gì | LM xem/ghi tất cả. RC, TS xem tất cả; RC chỉ ghi trên chuyến được phân công. DRV/ESC chỉ chuyến được phân công. **Customer chỉ gọi IN8**, chỉ sự cố `HIGH`/`CRITICAL` của Booking mình, BE đã ẩn chi phí, SĐT, `availableActions`; FE **không tự ẩn thêm** và không gọi API khác cho Customer. |
| Đóng sự cố | **IN9 đóng** và **IN10 hủy**: chỉ LM. **IN11 tự xử lý xong**: DRV/ESC, nút tên `SELF_RESOLVE`. **IN12 tăng mức**: chỉ tăng, không có nút hạ. |
| Thông báo | LM, RC, TS được phân công nhận ở **mọi mức**; Customer chỉ từ `HIGH`. "Đã Nhận Chỉ Đạo" chỉ đánh dấu thông báo đã đọc, không có API riêng. |
| Gửi form | Tiền VND số nguyên; id là `string` (uuid); ảnh upload presigned bằng thành phần `file-uploader` dùng chung hiện có, gửi `photoFiles: [{publicId}]`. |
| Lỗi | Hiển thị theo `errorCode` + `message` + `errors[]` của contract; không đoán theo HTTP status. `422 UNRESOLVED_EMERGENCY_COSTS` kèm `value.pendingRequests[]` phải hiện danh sách. |
| Mobile / Desktop | `/crew/...` là mobile-first (DRV/ESC); `/admin/...` là desktop (LM/RC/TS); Customer dùng Responsive Web. |
| Mock | Mỗi người dựng bằng mock trước (Khuyên giao bộ mock ở Giai đoạn 1, mục 7); đổi sang API thật khi BE xong. |

### Ánh xạ tên trong UC / screen sang contract

| Trong UC / screen | Trong contract |
| ----------------- | -------------- |
| `estimated_amount` | `requestedAmount` |
| `symptom_description` (cũ) | `conditionDescription` (hiện trạng) + `symptoms` (triệu chứng) |
| `temperature_celsius` (cũ) | `body_temperature_celsius` → `bodyTemperatureCelsius` |
| `first_aid_administered` (cũ) | `firstAidProvided` |
| `veterinarian_contacted` (cũ) | `veterinarianContactedAt` |
| UC-60 "Ghi nhận sử dụng chi phí" | Xác nhận quyết toán và đóng sự cố (IN9); số tiền chốt = tổng `approvedAmount` |
| PRIMARY "SUPERSEDED" | Không có; tuyến cũ giữ `ACTIVE`, chặng chưa đi có `superseded_at` |
| LM từ chối RETURN | RoutePlan `REJECTED_BY_MANAGER` (D6), nút **[Không Duyệt RETURN & Chỉ Đạo Chờ Đợi]** |

---

## 1. Cách chia tổng thể

### 1.1. Ai làm feature nào

| Thành viên | Feature (thư mục) | Trọng tâm | API (20) | Ước lượng công sức |
| ---------- | ----------------- | --------- | -------- | ------------------ |
| **Khuyên** | `incident-report` | **Khai báo và bổ sung thông tin sự cố**; thành phần dùng chung của Flow 5 | IN1, IN2, IN3, IN4, IN5, IN6, IN12 (7) | ~7 |
| **Uyên** | `incident-management` | **Danh sách, chi tiết, cảnh báo, đóng/hủy sự cố**, góc nhìn Customer | IN7, IN8, IN9, IN10, IN11 (5) | ~7 |
| **Dương** | `incident-response` | **Phản ứng sự cố:** chuyển lộ trình khẩn cấp và chi phí khẩn cấp | RT1, RT2, RT3, CO1, CO2, CO3, CO4, CO5 (8) | ~7 (chưa tính D6, C9 đã giao) |

Công sức tính thô theo số màn, độ phức tạp form/logic (D6 và C9 là việc cũ của Dương, tính riêng). Dương nhận nhiều API nhất vì phần lớn là hộp thoại nhỏ; Uyên nhận khung trang chi tiết có nhiều biến thể.

### 1.2. Nguyên tắc "ít dùng phần của nhau"

1. **Mỗi người sở hữu trọn một nhóm API** và mọi màn gọi nhóm đó. Không ai gọi API của người khác.
2. **Trang chi tiết sự cố chỉ có một chủ (Uyên)**. Uyên viết khung (đầu trang, thông tin chung, dòng thời gian, đóng/hủy). Phần nghiệp vụ của người khác là **khối (section) tự đóng gói**, người đó viết, Uyên chỉ đặt vào đúng chỗ và truyền `incident` + `onChanged`. Uyên không sửa bên trong.
3. **Thành phần dùng chung (enum, kiểu, badge, hàm tạo đường dẫn) do một người sở hữu: Khuyên**, làm đầu tiên, đóng băng tên export. Hai người còn lại chỉ import.
4. **Không import trang, hook hay `services.ts` của feature khác.** Cần dữ liệu thì dùng props truyền xuống từ IN8 (đã có đủ sự cố, danh sách yêu cầu chi phí, `availableActions`).
5. Ai làm trang vào của Flow 4 thì làm luôn nút dẫn sang Flow 5 ở đó (mục 1.4).

### 1.3. Sơ đồ phụ thuộc

```text
                  Khuyên (shared incident enums/types/badges/route helpers + mock)   ← làm trước
                     │                     │                      │
                     ▼                     ▼                      ▼
        incident-report (Khuyên)  incident-management (Uyên)  incident-response (Dương)
        forms IN1/IN2             list IN7 / detail IN8        route RT1-3 / cost CO1-5
             │                          ▲   ▲                       │
             │  HorseDetailsSection     │   │   EmergencyCostSection│
             │  VehicleDetailSection    │   │   IncidentResponseActions
             └──────────────────────────┘   └───────────────────────┘
                (Uyên đặt các khối này vào IncidentDetailPage, không sửa bên trong)
```

Phụ thuộc thật chỉ có **hai loại**: (1) cả ba import `shared` của Khuyên; (2) Uyên đặt các khối của Khuyên và Dương vào trang chi tiết. Khuyên và Dương **không** phụ thuộc trực tiếp nhau.

### 1.4. Các lối vào Flow 5 nằm trên màn hình của flow khác

| Mã | Màn hình chủ | Flow | Chủ trang | Ai thêm nút | Thêm gì | Role |
| -- | ------------ | ---- | --------- | ----------- | ------- | ---- |
| E1 | Home `/crew` (`SCR-F4-008`) | 4 | Khuyên | **Khuyên** | Nút **[Báo cáo sự cố]** → mở lựa chọn Xe/Giao thông (IN1) hoặc Sức khỏe ngựa (IN2). Nút cũ "Sắp có" bỏ vô hiệu | DRV, ESC |
| E2 | Tab 3 Track sức khỏe (`horse-health`) | 4 | Khuyên | **Khuyên** | Nút **[Khai báo Sự cố]** hiện theo `effects.canReportIncident` (HL1), trỏ form IN1/IN2 | DRV, ESC |
| E3 | Tab 1 Tổng quan (`activeIncidents`, OT3) | 4 | Dương | **Dương** | Mỗi sự cố là link: LM/RC/TS → `/admin/incidents/{id}`, DRV/ESC → `/crew/incidents/{id}`. Customer: OT3 trả `[]` nên không có | LM, RC, TS, DRV, ESC |
| E4 | Thông báo (Flow 8) | 8 | Uyên đăng ký route | **Uyên** | Đăng ký đường dẫn cho thông báo sự cố và chi phí (mục 3) | tất cả |
| E5 | Gate vị trí Driver (C9) | 4 | Dương | **Dương** | Đã giao ở mục E của `flow5.md`, giữ nguyên | DRV |

Hằng số đường dẫn của E1–E3 lấy từ `shared/constants/incident.ts` của Khuyên; mỗi người **không** hardcode URL.

### 1.5. Bảng UC → người làm

| Trường hợp sử dụng | Người | Màn / thành phần chính |
| ------------------ | ----- | ---------------------- |
| UC-55 Báo cáo sự cố xe/giao thông | Khuyên | `SCR-F5-007`, `SCR-F5-009` |
| UC-56 Báo cáo sự cố sức khỏe ngựa | Khuyên | `SCR-F5-008`, `SCR-F5-009` |
| UC-57 Nhận cảnh báo khẩn cấp | Uyên | `SCR-F5-004` (Banner/Drawer), `SCR-F5-001`, `SCR-F5-002` |
| UC-58 Chuyển lộ trình thủ công | Dương | `SCR-F5-011` |
| UC-59 Đề xuất chi phí khẩn cấp | Dương | `SCR-F5-012`, `SCR-F5-014` |
| UC-60 Xác nhận quyết toán & đóng sự cố | Uyên | `SCR-F5-005` |
| UC-61 Duyệt chi phí khẩn cấp | Dương | `SCR-F5-013`, `SCR-F5-014` |

### 1.6. Cây thư mục

```text
src/features/incident-report/          # Khuyên
  components/  hooks/  pages/  schemas.ts  services.ts  mock.ts  routes.tsx  index.ts
src/features/incident-management/      # Uyên
  components/  hooks/  pages/  schemas.ts  services.ts  mock.ts  routes.tsx  notification-routes.ts  index.ts
src/features/incident-response/        # Dương
  components/  hooks/  pages/  schemas.ts  services.ts  mock.ts  routes.tsx  notification-routes.ts  index.ts
src/shared/constants/incident.ts       # Khuyên
src/shared/types/incident.ts           # Khuyên
src/shared/components/incident/**      # Khuyên
```

Cấu trúc theo mẫu các feature hiện có (`horse-health`, `ongoing-transport`). Mỗi feature tự đăng ký route bằng **một dòng** vào `router.tsx` (ví dụ `...incidentReportRoutes`) và tiêu đề header vào `route-config.ts`, như Flow 4. Đăng ký thông báo thêm **một dòng** `import "@/features/<feature>/notification-routes"` vào `app/notification-routes.ts`.

---

## 2. Khuyên — Feature `incident-report` + thành phần dùng chung

### Phạm vi công việc

1. Hai form khai báo (xe/giao thông, sức khỏe ngựa) cho Driver, Escort trên điện thoại.
2. Các hộp thoại bổ sung thông tin sau khi đã có sự cố (thêm ngựa, bổ sung xe, kết quả thú y) và hộp thoại tăng mức độ.
3. Số điện thoại khẩn cấp của chuyến (hiện sau khi gửi, và khi mất sóng).
4. Hai nút vào ở Home `/crew` và Tab 3 (E1, E2).
5. **Thành phần dùng chung của Flow 5** (mục 2.1), làm trước nhất.

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 55: Báo cáo sự cố phương tiện và giao thông.
- Trường hợp sử dụng 56: Báo cáo sự cố sức khỏe ngựa khẩn cấp.

### Màn hình phụ trách

| Mã màn hình | Màn hình | Công việc chính |
| ----------- | -------- | --------------- |
| `SCR-F5-007` | Báo cáo sự cố xe/giao thông (screen §3), route `/crew/incidents/new/vehicle` | Chọn `vehicleId` (xe của chặng hiện tại), `incidentType`, `severity`, `description`, `vehicleOperable`, các field xe (`vehicle_condition`, `damage_description`, `repair_required`, `replacement_vehicle_required`, `estimated_repair_cost`, `repair_note`), `emergency_settlement_required`, `occurred_at`; vị trí tự lấy GPS (hoặc `locationId`); ≤ 5 ảnh; `category = BOTH` thì `severity` bị ép `CRITICAL` và nhắc phối hợp Escort (`effects.canAddHorseDetails`); sau gửi hiện hotline (IN6) và điều hướng tới chi tiết sự cố |
| `SCR-F5-008` | Báo cáo sự cố sức khỏe ngựa (screen §4), route `/crew/incidents/new/horse-health` | Chọn một hoặc nhiều ngựa của Booking (không trùng); `conditionDescription` ≥ 10 ký tự, `symptoms`, sinh hiệu (`bodyTemperatureCelsius`, `heartRateBpm`, `respiratoryRateBpm`), `firstAidProvided`, `veterinarianContactedAt`, `veterinarianInstruction`, `medicationGiven`, `horseTransportable`, ảnh; hiển thị `vitalWarnings[]` BE trả; hiển thị sổ tay sơ cứu tĩnh theo `effects.firstAidGuide`; `422 VITAL_SIGNS_OUT_OF_RANGE` chỉ rõ chỉ số lệch |
| `SCR-F5-009` | Hộp thoại bổ sung (khối trên chi tiết) | **IN3** thêm chi tiết ngựa (chỉ `ESCORT` được phân công); **IN4** bổ sung xe/ảnh (người báo, RC, LM); **IN5** cập nhật kết quả khám thú y (chỉ nối thêm `outcomeNote`, `medicationGiven`, `veterinarianInstruction`; `veterinarianContactedAt` chỉ đặt khi đang `null`); không gửi field bất biến (`422 IMMUTABLE_MEDICAL_RECORD`) |
| `SCR-F5-010` | Hộp thoại tăng mức độ (IN12) | Chỉ liệt kê mức **cao hơn** mức hiện tại; `reason` ≥ 10 ký tự; `422 SEVERITY_CANNOT_DECREASE`, `SEVERITY_UNCHANGED`; sau khi tăng lên `HIGH`/`CRITICAL` hiện "đã báo Customer" theo `effects.customerNotified` |

### Giao diện lập trình phụ trách

| Hành động | Phương thức và đường dẫn | Role |
| --------- | ------------------------ | ---- |
| IN1 Báo cáo sự cố xe/giao thông | `POST /api/v1/incidents/vehicle` | DRV, ESC |
| IN2 Báo cáo sự cố sức khỏe ngựa | `POST /api/v1/incidents/horse-health` | ESC, DRV |
| IN3 Thêm chi tiết ngựa | `POST /api/v1/incidents/{incidentReportId}/horse-details` | ESC |
| IN4 Bổ sung thông tin/ảnh xe | `PATCH /api/v1/incidents/{incidentReportId}/vehicle-detail` | LM, RC, DRV/ESC (người báo) |
| IN5 Cập nhật kết quả thú y | `PATCH /api/v1/incidents/{incidentReportId}/horse-details/{horseHealthIncidentDetailId}` | LM, RC, ESC, DRV (người báo) |
| IN6 Số điện thoại khẩn cấp | `GET /api/v1/transports/{transportId}/emergency-contacts` | LM, RC, DRV, ESC |
| IN12 Tăng mức độ | `POST /api/v1/incidents/{incidentReportId}/raise-severity` | LM, RC, DRV, ESC |

### File thuộc quyền sở hữu của Khuyên

```text
src/features/incident-report/**
src/shared/constants/incident.ts
src/shared/types/incident.ts
src/shared/components/incident/**
```

Khuyên xuất công khai cho Uyên đặt vào `IncidentDetailPage`:

```text
src/features/incident-report/components/VehicleDetailSection.tsx      # props: incident, audience, onChanged  (kèm nút IN4 theo SUPPLEMENT_VEHICLE)
src/features/incident-report/components/HorseDetailsSection.tsx       # props: incident, audience, onChanged  (kèm IN3 ADD_HORSE_DETAIL, IN5 FOLLOW_UP_HORSE)
src/features/incident-report/components/RaiseSeverityButton.tsx       # props: incident, onChanged            (RAISE_SEVERITY, IN12)
```

Khuyên cũng sở hữu hai điểm vào E1, E2 (Home `/crew`, Tab 3), được sửa các file tương ứng của `horse-health` và Home, chỉ thêm nút.

### 2.1. Hằng, kiểu dữ liệu và component dùng chung

> **Lý do:** cả ba người cùng dùng nhãn mức độ/trạng thái, badge, kiểu `Incident`, hàm tạo đường dẫn. Khuyên làm một lần ở Giai đoạn 1, hai người kia import.

| Export | Việc làm |
| ------ | -------- |
| `INCIDENT_CATEGORY`, `INCIDENT_SEVERITY`, `INCIDENT_STATUS`, `VEHICLE_INCIDENT_TYPE`, `HORSE_INCIDENT_TYPE` | Enum **đúng giá trị DB V9** + nhãn tiếng Việt/Anh; không thêm giá trị |
| `EMERGENCY_COST_CATEGORY`, `EMERGENCY_COST_STATUS`, `APPROVAL_DECISION` | `VETERINARY, MEDICATION, VEHICLE_REPAIR, TOWING, REPLACEMENT_VEHICLE, EMERGENCY_STABLE, ROUTE_CHANGE, ACCOMMODATION, OTHER`; `PENDING, APPROVED, REJECTED, CANCELLED` |
| `INCIDENT_ACTION` | Các khóa `availableActions`: `ADD_HORSE_DETAIL`, `SUPPLEMENT_VEHICLE`, `FOLLOW_UP_HORSE`, `REQUEST_COST`, `PROPOSE_REROUTE`, `ESCALATE_REROUTE`, `HOLD_ROUTE`, `DECIDE_COST`, `RESOLVE`, `SELF_RESOLVE`, `RAISE_SEVERITY`, `CANCEL_INCIDENT` |
| `incidentPaths` | Hàm tạo đường dẫn: `detail(role|audience, id)`, `reroute(id)`, `emergencyCost(id)`, `newVehicle()`, `newHorseHealth()`, `customerDetail(bookingId, transportId, id)` |
| `<IncidentSeverityBadge>`, `<IncidentStatusBadge>`, `<IncidentCategoryBadge>`, `<CostStatusBadge>` | Badge; `CRITICAL` viền đỏ, `HIGH` cam (khớp screen §5) |
| `<VndText amount />` | Định dạng VND số nguyên |
| `<IncidentPhotoGrid photos />` | Lưới ảnh; `[]` thì "Chưa có ảnh" (A-01) |
| Kiểu `IncidentSummary`, `IncidentDetail`, `EmergencyCostRequest`, `AvailableAction[]` | Khớp contract (id `string`, tiền `number`, `lastUpdatedAt`) |
| Bộ mock `incidentMocks` | IN7 danh sách; IN8 cho từng loại: xe, ngựa, `BOTH`, bản **Customer**, sự cố có chi phí `PENDING`, sự cố `RESOLVED` |

**Điều kiện hoàn thành của 2.1:** một nơi duy nhất định nghĩa enum/nhãn/màu; Uyên và Dương không tự viết lại; tên export đóng băng khi hai người kia bắt đầu dùng (cuối Giai đoạn 1).

### Điều kiện hoàn thành (SCR-F5-007 → 010)

- Có trạng thái đang tải, lỗi, thành công; form chặn trước khi gửi nhưng vẫn hiển thị lỗi BE.
- Form chỉ hiện cho DRV/ESC được phân công khi chuyến `IN_TRANSIT`; lỗi `409 INVALID_TRANSPORT_STATUS` hiển thị rõ. `vehicleId` chỉ chọn xe của chặng hiện tại (`422 VEHICLE_NOT_IN_TRANSPORT`).
- `locationId` hoặc (`latitude` + `longitude`) phải có một; GPS bị từ chối quyền thì cho chọn địa điểm; thiếu cả hai BE trả `400`.
- Ảnh ≤ 5, không bắt buộc, upload presigned (A-01).
- Mất sóng: hotline (IN6) đã cache hiện cho Driver/Escort; form không bị mất dữ liệu khi gửi lỗi mạng.
- Sáu field A-02 có ô nhập nhưng không gửi.
- Dialog IN3/IN4/IN5/IN12 chỉ hiện khi tên có trong `availableActions`; gửi `lastUpdatedAt`.
- Hoàn thành thì điều hướng tới `incidentPaths.detail(...)` (trang của Uyên).

---

## 3. Uyên — Feature `incident-management`

### Phạm vi công việc

1. Danh sách và bộ lọc sự cố cho Back Office (Desktop).
2. **Khung trang chi tiết sự cố** dùng chung cho LM, RC, TS, DRV, ESC, và biến thể **Customer** chỉ đọc.
3. Banner cảnh báo thời gian thực và ngăn kéo thông báo.
4. Hộp thoại **đóng sự cố** (LM), **tự xử lý xong** (DRV/ESC), **hủy sự cố** (LM).
5. Đăng ký đường dẫn cho thông báo sự cố (E4).

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 57: Nhận cảnh báo khẩn cấp.
- Trường hợp sử dụng 60: Xác nhận quyết toán và đóng sự cố.

### Màn hình phụ trách

| Mã màn hình | Màn hình | Công việc chính |
| ----------- | -------- | --------------- |
| `SCR-F5-001` | Danh sách sự cố (screen §1), route `/admin/incidents` | Bảng `incidentCode`, `transportCode`, người báo, `category`, `severity`, `status`, `occurredAt`, địa điểm, số yêu cầu chi phí, cờ `emergencySettlementRequired`; lọc `status` (đa chọn, mặc định tất cả), `category`, `severity`, `transportId`, `hasPendingCost`, `emergencySettlementRequired`, `occurredFrom/To`; tìm `search`; sắp xếp mặc định `severity:desc,occurredAt:desc`; phân trang. Mặc định tab "Đang xử lý" = `REPORTED,PENDING`. Chỉ LM, RC, TS vào được |
| `SCR-F5-002` | Chi tiết sự cố (screen §2), route `/admin/incidents/:incidentReportId` và `/crew/incidents/:incidentReportId` | **Khung trang:** đầu trang (mã, badge, trạng thái, người báo + SĐT), thông tin chung, vị trí, mô tả, dòng thời gian, ảnh, nút theo `availableActions`; **đặt các khối của Khuyên và Dương vào** (mục dưới). Layout desktop cho `/admin`, mobile cho `/crew`. DRV/ESC thấy sự cố do mình báo/được phân công |
| `SCR-F5-003` | Chi tiết sự cố, góc nhìn Customer (screen §2), route `/bookings/:bookingId/transports/:transportId/incidents/:incidentReportId` | Chỉ đọc: loại/mức/trạng thái/mô tả đã làm sạch, **không** chi phí, không nút, không SĐT, không `availableActions`; chỉ ngựa của Booking mình. `404` cho sự cố `LOW`/`MEDIUM` hoặc không phải chủ → trang "không tìm thấy". Chỉ vào từ thông báo, **không có link ở danh sách** |
| `SCR-F5-004` | Banner cảnh báo & Ngăn kéo thông báo (screen §5) | Banner trên đầu trang cho `HIGH` (cam) và `CRITICAL` (viền đỏ nhấp nháy, chuông, có nút **[Tắt Chuông]**); nội dung mã sự cố, mã chuyến, loại, mức, người báo + SĐT, tọa độ; nút **[Mở Sự Cố]**, **[Điều Phối Tuyến]** (chỉ RC/LM, dẫn `incidentPaths.reroute`); Driver/Escort nhận chỉ đạo chờ (URGENT) kèm ghi chú LM và nút **[Đã Nhận Chỉ Đạo]** chỉ đánh dấu đã đọc. Customer không thấy banner này |
| `SCR-F5-005` | Đóng sự cố / Xác nhận quyết toán (screen §9) | **IN9 (LM):** tóm tắt chi phí (tổng `approvedAmount`), cảnh báo nếu còn yêu cầu `PENDING`, `resolutionSummary` ≥ 20 ký tự, tick xác nhận quyết toán (`emergencySettlementConfirmed = true`). **IN11 (DRV/ESC):** `resolutionSummary` ≥ 20 ký tự, không có bước quyết toán. Hiển thị `422 UNRESOLVED_EMERGENCY_COSTS` kèm danh sách `pendingRequests[]`, `422 HAS_OPEN_EMERGENCY_COSTS` |
| `SCR-F5-006` | Hủy sự cố báo nhầm | **IN10 (LM):** `cancellationReason` ≥ 10 ký tự; cảnh báo yêu cầu `PENDING` sẽ tự hủy; `422 HAS_APPROVED_EMERGENCY_COST` hướng dẫn dùng đóng sự cố |

### Cách ghép các khối vào `IncidentDetailPage`

| Vị trí trên trang | Thành phần | Chủ | Hiện khi |
| ----------------- | ---------- | --- | -------- |
| Khối thông tin xe | `VehicleDetailSection` | Khuyên | `category ∈ {VEHICLE, BOTH}` |
| Khối ngựa | `HorseDetailsSection` | Khuyên | `category ∈ {HORSE_HEALTH, BOTH}` |
| Nút tăng mức | `RaiseSeverityButton` | Khuyên | `RAISE_SEVERITY` |
| Khối chi phí khẩn cấp | `EmergencyCostSection` | Dương | Bản nội bộ (không có ở bản Customer) |
| Nút phản ứng | `IncidentResponseActions` | Dương | `REQUEST_COST`, `PROPOSE_REROUTE`, `ESCALATE_REROUTE`, `HOLD_ROUTE` |
| Nút đóng / tự xử lý / hủy | `ResolveIncidentDialog`, `CancelIncidentDialog` | Uyên | `RESOLVE`, `SELF_RESOLVE`, `CANCEL_INCIDENT` |

Bản Customer (`SCR-F5-003`) là một trang riêng của Uyên, **không** đặt khối của Khuyên/Dương (hai khối đó chỉ dùng cho nội bộ), chỉ dùng badge dùng chung.

### Giao diện lập trình phụ trách

| Hành động | Phương thức và đường dẫn | Role |
| --------- | ------------------------ | ---- |
| IN7 Danh sách sự cố | `GET /api/v1/incidents` | LM, RC, TS, DRV, ESC |
| IN8 Chi tiết sự cố | `GET /api/v1/incidents/{incidentReportId}` | LM, RC, TS, DRV, ESC, CUS (HIGH/CRITICAL, Booking mình) |
| IN9 Đóng sự cố | `POST /api/v1/incidents/{incidentReportId}/resolve` | LM |
| IN10 Hủy sự cố | `POST /api/v1/incidents/{incidentReportId}/cancel` | LM |
| IN11 Tự xử lý xong | `POST /api/v1/incidents/{incidentReportId}/self-resolve` | DRV, ESC |

### File thuộc quyền sở hữu của Uyên

```text
src/features/incident-management/**
```

Uyên **xuất công khai**:

```text
src/features/incident-management/pages/IncidentDetailPage.tsx    # khung; Khuyên và Dương không sửa
```

Khuyên và Dương gửi cho Uyên: tên khối, props, role được thấy. Uyên đặt vào, không sửa bên trong.

### Đăng ký thông báo (E4)

`features/incident-management/notification-routes.ts` đăng ký bằng `registerNotificationRoute`:

- `referenceType = "IncidentReport"` → theo role: LM/RC/TS → `/admin/incidents/{id}`; DRV/ESC → `/crew/incidents/{id}`; Customer → cần `bookingId` + `transportId` (push realtime không có), nên Customer dùng `actionUrl` BE gửi, thiếu thì mở hộp thư thông báo.
- Thông báo có `actionUrl` luôn được ưu tiên (cơ chế sẵn có). Dương đăng ký riêng cho `EmergencyCostRequest` và `IncidentHold` (mục 4).

### Điều kiện hoàn thành

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công ở mọi màn hình; danh sách rỗng `items: []` hiển thị empty state.
- Nút hành động chỉ theo `availableActions` (A-05); Customer không bao giờ có nút và không gọi IN7.
- IN8 bản Customer: không render chi phí/SĐT dù có dữ liệu; `404` → trang không tìm thấy (không lộ "có sự cố nhưng không được xem").
- Đóng sự cố: sau thành công hiển thị `RESOLVED`, mọi nút ghi biến mất (R3).
- `lastUpdatedAt` gửi ở IN9, IN10, IN11; `409 INCIDENT_MODIFIED` có hộp thoại tải lại.
- Banner không chồng nhau; tắt chuông không làm mất thông báo; Driver/Escort chạm thông báo chỉ đạo mở đúng sự cố.
- Mobile `/crew/incidents/:id` dùng được một tay (nút to, không bảng ngang).

---

## 4. Dương — Feature `incident-response` + việc cũ D6, C9

### Phạm vi công việc

1. **Chuyển lộ trình khẩn cấp** (UC-58): màn xử lý lộ trình, RC đề xuất, báo "cả PRIMARY và BACKUP đều không khả thi", LM duyệt/quyết định tạm dừng chờ/quay đầu.
2. **Chi phí khẩn cấp** (UC-59, UC-61): đề xuất, danh sách trên chi tiết, hủy, duyệt/từ chối.
3. Điểm vào E3 (liên kết sự cố ở Tab Tổng quan của Flow 4).
4. **Việc cũ đã giao:** D6 (EC2 từ chối RETURN) và C9 (khóa Driver tới khi bật vị trí), xem mục E của `api-contract/flow5.md`, phần Dương. Hai việc này **nằm ngoài** feature mới nhưng cùng người làm.

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 58: Chuyển lộ trình thủ công khi có sự cố.
- Trường hợp sử dụng 59: Đề xuất chi phí khẩn cấp.
- Trường hợp sử dụng 61: Duyệt chi phí khẩn cấp.

### Màn hình phụ trách

| Mã màn hình | Màn hình | Công việc chính |
| ----------- | -------- | --------------- |
| `SCR-F5-011` | Xử lý lộ trình khẩn cấp (screen §6), route `/admin/incidents/:incidentReportId/reroute` | Gọi **RT1** một lần lấy sự cố, chặng hiện tại, chặng còn lại, các phương án BACKUP và kết quả kiểm (`checks[]`: giờ lái BR-033, trạm nghỉ 24h BR-034), `hold`, `availableActions`. **Bước A (RC):** chọn BACKUP, trình LM (EC1 của Flow 3); nếu không khả thi thì **RT2** báo PRIMARY + BACKUP đều không khả thi (`reason` ≥ 10, `suggestedAction` HOLD/RETURN). **Bước B (LM):** duyệt BACKUP (EC2); **RT3** tạm dừng chờ (`holdMinutes` 15–240, `reason` ≥ 10, `monitorIntervalMinutes`, `safeStopLocationId`); tạo RETURN (RP1) rồi duyệt/kích hoạt (EC2, EC3); **không có công cụ vẽ tuyến thủ công**. Từ chối RETURN dùng nhãn D6. Hiển thị `409 HOLD_ALREADY_ACTIVE`, `409 TRANSPORT_NOT_IN_TRANSIT`, `409 SCHEDULE_CONFLICT` (A-03) |
| `SCR-F5-012` | Đề xuất chi phí khẩn cấp (screen §7) — hộp thoại/sheet | `category`, `requestedAmount` (VND nguyên > 0), `description` ≥ 10, `justification` ≥ 10, ảnh chứng từ ≤ 5 (A-01); DRV/ESC/RC được phân công; sự cố phải `REPORTED`/`PENDING` và chuyến `IN_TRANSIT`; một sự cố nhiều yêu cầu. `invoice_required` theo A-02 |
| `SCR-F5-013` | Duyệt chi phí khẩn cấp (screen §8), route `/admin/emergency-costs/:emergencyCostRequestId` + hộp thoại | Chỉ LM; xem `requestCode`, `incidentCode`, loại, người đề xuất, `requestedAt`, giải trình, ảnh; **Duyệt** (`approvedAmount` mặc định = `requestedAmount`, nhỏ hơn thì `decisionReason` ≥ 10) hoặc **Từ chối** (`decisionReason` ≥ 10, `approvedAmount = 0`); `409 EMERGENCY_COST_ALREADY_DECIDED` kèm người/giờ đã quyết |
| `SCR-F5-014` | Khối chi phí khẩn cấp trên chi tiết sự cố (`EmergencyCostSection`) | Bảng yêu cầu của sự cố với `CostStatusBadge`, tổng đã duyệt; mỗi dòng mở chi tiết (**CO3**); nút **Hủy** (CO4) cho người đề xuất khi `PENDING` (`cancellationReason` ≥ 10; `409 INVALID_EMERGENCY_COST_STATUS`); nút **Duyệt** (`DECIDE_COST`) cho LM; nút **[Đề xuất chi phí]** (`REQUEST_COST`). Danh sách toàn hệ thống (**CO2**) dùng cho bộ đếm "chờ duyệt" của LM |

### Giao diện lập trình phụ trách

| Hành động | Phương thức và đường dẫn | Role |
| --------- | ------------------------ | ---- |
| RT1 Ngữ cảnh chuyển lộ trình | `GET /api/v1/incidents/{incidentReportId}/reroute-context` | LM, RC |
| RT2 RC báo PRIMARY + BACKUP không khả thi | `POST /api/v1/incidents/{incidentReportId}/reroute-escalation` | RC |
| RT3 LM tạm dừng chờ | `POST /api/v1/incidents/{incidentReportId}/route-hold` | LM |
| CO1 Đề xuất chi phí | `POST /api/v1/incidents/{incidentReportId}/emergency-cost-requests` | DRV, ESC, RC |
| CO2 Danh sách yêu cầu chi phí | `GET /api/v1/emergency-cost-requests` | LM, RC, TS, DRV, ESC |
| CO3 Chi tiết yêu cầu chi phí | `GET /api/v1/emergency-cost-requests/{emergencyCostRequestId}` | LM, RC, TS, DRV, ESC |
| CO4 Hủy đề xuất | `POST /api/v1/emergency-cost-requests/{emergencyCostRequestId}/cancel` | DRV, ESC, RC (người đề xuất) |
| CO5 Duyệt / từ chối | `POST /api/v1/emergency-cost-requests/{emergencyCostRequestId}/decision` | LM |

UC-58 còn gọi API Flow 3 (EC1, EC2, EC3, RP1, RP7, EC4, OS1) và Flow 4 (GP1, OT4): **dùng lại hộp thoại/`services` đã có hoặc đang sửa của chính Dương**, không viết lại.

### File thuộc quyền sở hữu của Dương

```text
src/features/incident-response/**
```

Dương xuất công khai cho Uyên đặt vào `IncidentDetailPage`:

```text
src/features/incident-response/components/EmergencyCostSection.tsx      # props: incident, audience, onChanged
src/features/incident-response/components/IncidentResponseActions.tsx   # props: incident, onChanged  (REQUEST_COST, PROPOSE_REROUTE, ESCALATE_REROUTE, HOLD_ROUTE → mở SCR-F5-012 / điều hướng SCR-F5-011)
```

Dương cũng sở hữu điểm vào E3 (liên kết sự cố trong Tab Tổng quan của `ongoing-transport`) và đăng ký thông báo `EmergencyCostRequest` (→ `/admin/emergency-costs/{id}` cho LM; người đề xuất → chi tiết sự cố) và `IncidentHold` (→ chi tiết sự cố) trong `features/incident-response/notification-routes.ts`.

### Việc cũ giữ nguyên trong tổng khối lượng

| Việc | Ở đâu | Ghi chú cho Flow 5 mới |
| ---- | ----- | ---------------------- |
| D6 | Flow 3 EC2 (nút LM + nhãn trạng thái) | Hộp thoại từ chối RETURN trong `SCR-F5-011` dùng đúng nhãn và trạng thái `REJECTED_BY_MANAGER` |
| C9 | Flow 4 `location-sharing` (`useLocationGate()`), OT2 `currentSegment.isMine`, GP2 `accepted` | Độc lập với màn Flow 5, không cần phối hợp |
| EC2, EC3, OT3, OT4, GP2, HO7 | Mục E | Làm trước; `SCR-F5-011` tái dùng kết quả |

### Điều kiện hoàn thành

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công ở mọi màn hình.
- `SCR-F5-011`: chỉ LM và RC được phân công vào; mọi nút theo `availableActions` của RT1 (`REQUEST_BACKUP`, `APPROVE_BACKUP`, `ESCALATE_REROUTE`, `HOLD_ROUTE`, `CREATE_RETURN`, `ACTIVATE_RETURN`); RC gọi kích hoạt không có nút (BE `403`); đồng hồ chờ hiển thị `holdMinutes` còn lại và trạng thái `ACTIVE`/`EXPIRED`; **không** có chức năng vẽ/nhập tuyến tự do.
- `SCR-F5-012`: `requestedAmount` nguyên > 0, hai ô văn bản ≥ 10 ký tự; sau gửi sự cố `REPORTED → PENDING`, yêu cầu `PENDING` hiển thị ngay trong `EmergencyCostSection`.
- `SCR-F5-013`: người đã duyệt/từ chối thì mở lại thấy kết quả chỉ đọc; không hiển thị cho role khác LM.
- `EmergencyCostSection` không render ở bản Customer.
- Gửi `lastUpdatedAt`; `409 EMERGENCY_COST_MODIFIED` có hộp thoại tải lại.

---

## 5. Quy tắc tránh xung đột khi gộp mã

| File hoặc khu vực | Người sở hữu duy nhất | Quy tắc |
| ----------------- | --------------------- | ------- |
| `src/features/incident-report/**` | Khuyên | Hai người còn lại không sửa |
| `src/features/incident-management/**` | Uyên | Hai người còn lại không sửa |
| `src/features/incident-response/**` | Dương | Hai người còn lại không sửa |
| `src/shared/{constants,types}/incident.ts`, `src/shared/components/incident/**` | Khuyên | Chỉ Khuyên sửa; ai cần thêm gì gửi yêu cầu cho Khuyên |
| `IncidentDetailPage.tsx` | Uyên | Khuyên, Dương chỉ xuất khối công khai |
| `VehicleDetailSection`, `HorseDetailsSection`, `RaiseSeverityButton` | Khuyên | Uyên chỉ sử dụng |
| `EmergencyCostSection`, `IncidentResponseActions` | Dương | Uyên chỉ sử dụng |
| Home `/crew` (`SCR-F4-008`), Tab 3 Track sức khỏe | Khuyên | Chỉ thêm nút E1, E2 |
| Tab 1 Tổng quan (`ongoing-transport`) | Dương | Chỉ thêm liên kết E3 |
| `src/app/router.tsx`, `route-config.ts` | Mỗi người thêm phần của feature mình | Một dòng route + tiêu đề header; ai merge sau giữ cả các dòng của mọi người |
| `src/app/notification-routes.ts` | Mỗi người thêm một dòng import | Như trên |

### Quy tắc import giữa các feature

- Ba feature **chỉ** được import từ `shared/` (của Khuyên và các thành phần chung có sẵn). Không import `pages`, `hooks`, `services.ts` của feature khác.
- Hai ngoại lệ có chủ đích: `incident-management` import **ba khối của Khuyên** và **hai khối của Dương** (mục 3).
- Không tạo `types.ts`/`services.ts` chung toàn Flow 5; kiểu dùng chung nằm ở `shared/types/incident.ts`.
- Mọi lời gọi máy chủ đi qua `services.ts` của feature; mỗi endpoint chỉ **owner** gọi (bảng API ở từng mục).
- Nhánh và PR theo `RULESET.md` (tiền tố `feat/`).

---

## 6. Thành phần dùng chung hiện có

| Thành phần | Cách xử lý |
| ---------- | ---------- |
| Upload ảnh presigned | Dùng `shared/components/file-uploader` hiện có |
| Hộp thoại xác nhận, thông báo lỗi/thành công | Dùng lại `shared/components/ui`/`common` và hệ thống toast hiện có |
| Thông báo thời gian thực | Dùng `shared/realtime` (SignalR) và registry `registerNotificationRoute`; không tạo kênh riêng |
| Bản đồ | Dùng `shared/components/map` nếu cần hiển thị vị trí sự cố/chặng |

Nếu cần đổi thành phần dùng chung của repo, cả nhóm chọn một người sửa.

---

## 7. Thứ tự triển khai

### Giai đoạn 1 — Thống nhất điểm nối

1. **Khuyên** làm `shared/constants/incident.ts`, `shared/types/incident.ts`, badge, `incidentPaths`, bộ `incidentMocks`; đóng băng tên export, báo cho Uyên và Dương.
2. Chốt đường dẫn (bảng 7.1).
3. Uyên tạo khung `IncidentDetailPage` có các ổ trống; Khuyên và Dương tạo trước tệp xuất rỗng của khối mình (`VehicleDetailSection`, `HorseDetailsSection`, `RaiseSeverityButton`, `EmergencyCostSection`, `IncidentResponseActions`).
4. Cả nhóm xem lại mục "Điểm cần biết trước khi code" (A-01 → A-06).

#### 7.1. Đường dẫn trang

| Trang | Đường dẫn | Role | Feature |
| ----- | --------- | ---- | ------- |
| Danh sách sự cố | `/admin/incidents` | LM, RC, TS | `incident-management` |
| Chi tiết (Back Office) | `/admin/incidents/:incidentReportId` | LM, RC, TS | `incident-management` |
| Chi tiết (Crew) | `/crew/incidents/:incidentReportId` | DRV, ESC | `incident-management` |
| Chi tiết (Customer) | `/bookings/:bookingId/transports/:transportId/incidents/:incidentReportId` | CUS | `incident-management` |
| Báo cáo sự cố xe | `/crew/incidents/new/vehicle` | DRV, ESC | `incident-report` |
| Báo cáo sự cố ngựa | `/crew/incidents/new/horse-health` | DRV, ESC | `incident-report` |
| Xử lý lộ trình khẩn cấp | `/admin/incidents/:incidentReportId/reroute` | LM, RC | `incident-response` |
| Duyệt chi phí khẩn cấp | `/admin/emergency-costs/:emergencyCostRequestId` | LM | `incident-response` |

Các đường dẫn này khớp `ActionUrl` mà contract đề xuất cho thông báo (mục Thông báo của `flow5.md`). Sidebar: một mục **Incidents** → `/admin/incidents` cho LM, RC, TS do Uyên thêm vào `AdminSidebar.tsx` (một dòng).

### Giai đoạn 2 — Phát triển song song

- Khuyên: form IN1/IN2, hộp thoại IN3/IN4/IN5/IN12, hotline IN6, nút E1, E2.
- Uyên: danh sách IN7, khung chi tiết IN8, bản Customer, Banner/Drawer, IN9/IN10/IN11.
- Dương: RT1–RT3 và màn `SCR-F5-011`, CO1–CO5, `EmergencyCostSection`, E3, rồi D6/C9 (nếu chưa xong).
- Mỗi người dựng bằng mock, không chờ nhau.

### Giai đoạn 3 — Tích hợp

1. Uyên đặt các khối của Khuyên và Dương vào `IncidentDetailPage`.
2. Kiểm tra luồng Driver: Home `/crew` → báo cáo sự cố xe → hotline → chi tiết → bổ sung (IN4) → đề xuất chi phí (CO1).
3. Kiểm tra luồng Escort: Tab 3 → báo cáo sự cố ngựa → bổ sung kết quả thú y (IN5) → tự xử lý xong (IN11).
4. Kiểm tra luồng LM: Banner → chi tiết → duyệt chi phí (CO5) → đóng sự cố (IN9); luồng chuyển lộ trình: RC đề xuất → LM duyệt → (nếu RETURN) kích hoạt.
5. Kiểm tra Customer: nhận thông báo `HIGH`/`CRITICAL` → mở bản chỉ đọc; `LOW`/`MEDIUM` không thấy; mở sự cố của người khác `404`.
6. Kiểm tra phân quyền: RC không thấy nút tạo sự cố; TS chỉ đọc; Driver ngoài chuyến bị `403`.
7. Kiểm tra thông báo mở đúng trang theo role.

---

## 8. Thẻ kỹ thuật bổ sung nên có trên board

| Thẻ kỹ thuật | Owner | Lý do không gắn riêng vào một UC |
| ------------ | ----- | -------------------------------- |
| Shared enums, kiểu, badge, `incidentPaths`, mock Flow 5 | **Khuyên** | Dùng cho UC-55 → UC-61 |
| Khung `IncidentDetailPage` và các ổ ghép khối | **Uyên** | Điểm tích hợp giữa UC-55, 57, 58, 59, 60, 61 |
| Đăng ký route thông báo sự cố/chi phí | **Uyên** (sự cố), **Dương** (chi phí, hold) | Chạm Flow 8 |
| Nút E1, E2 trên Home `/crew` và Tab 3 | **Khuyên** | Giao giữa Flow 4 và Flow 5 |
| Liên kết E3 trong Tab Tổng quan | **Dương** | Giao giữa Flow 4 và Flow 5 |
| Mục Sidebar "Incidents" | **Uyên** | Dùng chung cho LM, RC, TS |
| Cập nhật `flow5-screen-inventory.md` thêm mã `SCR-F5-xxx` | Cả nhóm chọn một người | Inventory chưa có mã màn hình |
| D6, C9 (việc cũ) | **Dương** | Đã giao ở mục E của `flow5.md` |

---

## 9. Điểm còn mở

| ID | Nội dung | FE xử lý tạm |
| -- | -------- | ------------ |
| O-F5-31 | Danh mục "thế nào là `HIGH`/`CRITICAL`" (Khuyên soạn) | Không chặn; thêm gợi ý ở form khi có |
| B-F5-01 | BE chưa lưu ảnh | Xem A-01 |
| B-F5-03 | Nhóm được hủy yêu cầu chi phí (DRV/ESC/RC cùng Transport) | FE theo `availableActions`/cờ BE trả; thiếu thì hiển thị lỗi BE |
| B-F5-04 | Sáu field screen chưa có cột | Xem A-02 |
| B1–B5 (Flow 3) | Xung đột lịch khi kích hoạt BACKUP/RETURN | Xem A-03 |

Tất cả trang gọi máy chủ qua `services.ts` của feature. Enum và DTO dùng đúng tên trong `api-contract/flow5.md`.
