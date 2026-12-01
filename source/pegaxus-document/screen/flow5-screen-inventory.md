# Flow 5 — Danh sách Màn hình: Quản lý Sự cố & Ứng phó Khẩn cấp

> **Nguồn:** UC-55, UC-56, UC-57, UC-58, UC-59, UC-60, UC-61-a, UC-61-b  
> **Source of Truth:** `dbdiagram/racehorse_transport_physical_erd_final_v10.dbml` (DB v10)

---

## 1. Incident Management Dashboard & List (Bàn điều khiển & Danh sách Sự cố)

> *Màn hình danh sách trung tâm trên Desktop dành cho Back Office để giám sát, tiếp nhận và điều phối mọi sự cố phát sinh trên đường.*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`: Xem toàn bộ sự cố, lọc, điều phối và ra quyết định phê duyệt.
- `FLEET_ROUTE_COORDINATOR`: Xem toàn bộ sự cố kỹ thuật/giao thông, đề xuất phương án chuyển lộ trình.
- `TRANSPORT_SPECIALIST`: Xem toàn bộ sự cố, theo dõi sự cố ảnh hưởng đến giấy phép và kích hoạt hồ sơ `EXTRA`.

**Data cần có**
| Trường | Mô tả |
|---|---|
| `incident_code` | Mã định danh sự cố (`INC-YYYYMMDD-XXXX`) |
| `transport_code` | Mã chuyến vận chuyển liên kết |
| `reported_by` | Tên nhân viên khai báo (Driver / Escort) kèm số điện thoại |
| `category` | Phân loại sự cố (`VEHICLE`, `HORSE_HEALTH`, `BOTH`, `ROUTE_CHANGE`) |
| `severity` | Mức độ nghiêm trọng badge màu (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) |
| `status` | Trạng thái xử lý (`REPORTED`, `PENDING`, `RESOLVED`, `CANCELLED`) |
| `occurred_at` | Mốc thời gian xảy ra sự cố |
| `location_name` | Địa điểm phát sinh (Địa chỉ, Tọa độ GPS, Thành phố, Quốc gia) |
| `cost_requests_count` | Số lượng yêu cầu chi phí khẩn cấp liên kết (`EmergencyCostRequest`) |
| `emergency_settlement_required` | Cờ cảnh báo cần quyết toán chi phí trước khi đóng sự cố (`boolean`) |

**Bộ lọc / Tìm kiếm**
- **Tìm kiếm tổng hợp (`search`)**: Theo `incident_code`, `transport_code`, tên nhân sự khai báo, hoặc địa điểm phát sinh.
- **Lọc theo phân loại (`category`)**: `VEHICLE`, `HORSE_HEALTH`, `BOTH`, `ROUTE_CHANGE`.
- **Lọc theo mức độ (`severity`)**: `LOW` (xanh), `MEDIUM` (vàng), `HIGH` (cam), `CRITICAL` (đỏ nhấp nháy).
- **Lọc theo trạng thái (`status`)**: `REPORTED`, `PENDING`, `RESOLVED`, `CANCELLED`.
- **Lọc theo cờ quyết toán**: "Cần quyết toán chi phí" (`emergency_settlement_required = true`).
- **Lọc theo khoảng thời gian**: Từ ngày (`occurred_from`) đến ngày (`occurred_to`).
- **Sắp xếp (`sortBy`)**: Mặc định ưu tiên `severity` (CRITICAL lên đầu), sau đó theo `occurred_at` giảm dần.
- **Phân trang chuẩn**: `pageIndex`, `pageSize` (mặc định 20), `totalItems`, `totalPages`.

**Các nút bấm / Action**
- **[Xem chi tiết]** — Nhấn vào một dòng để mở màn hình **Incident Detail** (mục 2).
- **[Điều phối lộ trình]** — Mở nhanh modal điều phối lộ trình khẩn cấp (mục 6) đối với sự cố đang `REPORTED`/`PENDING`.
- **[Duyệt chi phí]** — Điều hướng đến danh sách yêu cầu chi phí khẩn cấp chờ duyệt của sự cố.
- **Bộ lọc & Ô tìm kiếm (Filter & Search Bar)**.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Nhấn mục **"Incidents"** trên **Sidebar** (Back Office).
- Nhấn vào thông báo khẩn cấp từ **Emergency Alert Banner / Notification Drawer** (UC-57).
- Từ màn hình **View Ongoing Transport (Flow 4)** → Thẻ cảnh báo sự cố active trên chuyến.

---

## 2. Incident Detail (Chi tiết Sự cố)

> *Màn hình chi tiết toàn diện trên Desktop và Mobile Web, hiển thị diễn biến sự cố, tình trạng phương tiện/ngựa, lịch sử điều phối lộ trình và danh sách chi phí khẩn cấp.*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`: Desktop đầy đủ quyền quản lý và điều phối.
- `DRIVER`, `ESCORT`: Mobile Web, xem **mọi sự cố của chuyến mình được phân công vào** (kể cả sự cố do người khác báo), cập nhật tại chỗ, tự đánh dấu đã xử lý khi chưa có chi phí và tăng (không giảm) mức độ nghiêm trọng.
- `CUSTOMER`: xem **chi tiết, chỉ đọc** của sự cố `HIGH` / `CRITICAL` thuộc Booking của mình, vào từ thông báo (xem §5). **Ẩn:** khối chi phí khẩn cấp, mọi nút hành động, số điện thoại (vẫn hiện tên và vai trò người báo). Vẫn hiện trạng thái, lộ trình, chi tiết xe; ngựa chỉ hiện ngựa của Booking mình (IN8 bản Customer, O-F5-16).

**Data cần có**

*Khối 1: Thông tin chung sự cố (`IncidentReport`)*
| Trường | Mô tả |
|---|---|
| `incident_code` | Mã sự cố duy nhất |
| `transport_code` | Chuyến vận chuyển liên kết kèm liên kết mở chi tiết chuyến |
| `category` | `VEHICLE`, `HORSE_HEALTH`, `BOTH`, `ROUTE_CHANGE` |
| `severity` | Badge hiển thị mức độ nghiêm trọng |
| `status` | Badge trạng thái và dropdown cập nhật: `REPORTED`, `PENDING` (hiển thị UI: "Đang xử lý / In Progress"), `RESOLVED`, `CANCELLED` (cho phép cập nhật thay đổi status của report) |
| `title` | Tiêu đề sự cố ngắn gọn |
| `description` | Mô tả chi tiết hiện trường |
| `immediate_action` | Biện pháp sơ cứu / xử lý tức thời đã thực hiện tại chỗ |
| `occurred_at` / `reported_at` | Mốc thời gian phát sinh và thời gian gửi báo cáo |
| `location_info` | Tên địa điểm, địa chỉ, kinh độ/vĩ độ hiển thị trên mini-map |
| `resolution_summary` | Tóm tắt kết quả xử lý cuối cùng (nếu đã RESOLVED) |
| `resolved_at` | Thời điểm đóng sự cố |
| `employee_id` | Người báo cáo: tên và vai trò (số điện thoại chỉ hiện cho nhân viên nội bộ) |
| `emergency_settlement_required` | Cờ cần giải ngân khẩn cấp (`boolean`); tự về `false` khi LM đóng sự cố |
| `cancelled_at` / `cancellation_reason` | Thời điểm và lý do hủy (chỉ hiện khi `CANCELLED`) |
| `created_at` / `updated_at` | Thời điểm tạo bản ghi và lần sửa gần nhất (`updated_at` dùng làm `lastUpdatedAt` khi gọi API ghi) |

*Khối 2: Chi tiết phương tiện (`VehicleIncidentDetail` - hiển thị khi category = VEHICLE hoặc BOTH)*
| Trường | Mô tả |
|---|---|
| `vehicle_plate` / `model` | Biển số xe và dòng xe chở ngựa gặp sự cố |
| `incident_type` | Loại sự cố xe (`BREAKDOWN`, `ACCIDENT`, `TIRE_DAMAGE`, `ENGINE_FAILURE`, `TEMPERATURE_CONTROL_FAILURE`, `EQUIPMENT_FAILURE`, `OTHER`) |
| `vehicle_operable` | Xe còn khả năng tự di chuyển không (`boolean`) |
| `towing_required` | Có cần cứu hộ / xe kéo không (`boolean`) |
| `estimated_repair_hours` | Thời gian sửa chữa ước tính (giờ) (chưa có cột trong DB V9, B-F5-04) |
| `driver_safety_status` | Tình trạng an toàn sức khỏe tài xế (chưa có cột trong DB V9, B-F5-04) |
| `cargo_condition_note` | Ghi chú an toàn khoang chở ngựa (chưa có cột trong DB V9, B-F5-04) |
| `vehicle_condition` | Tình trạng xe hiện tại (mô tả khái quát) |
| `damage_description` | Mô tả hư hỏng cụ thể |
| `repair_required` | Có cần sửa chữa không (`boolean`) |
| `replacement_vehicle_required` | Có cần xe thay thế không (`boolean`) |
| `estimated_repair_cost` | Chi phí sửa chữa ước tính (VND) |
| `repair_note` | Ghi chú sửa chữa (nội dung được nối thêm theo thời gian) |

*Khối 3: Chi tiết sức khỏe ngựa (`HorseHealthIncidentDetail` - hiển thị khi category = HORSE_HEALTH hoặc BOTH)*
| Trường | Mô tả |
|---|---|
| `horse_name` / `microchip` | Tên cá thể ngựa và mã số vi mạch |
| `incident_type` | Loại sự cố ngựa (`INJURY`, `DEHYDRATION`, `RESPIRATORY_ISSUE`, `FEVER`, `STRESS`, `COLIC`, `FATIGUE`, `OTHER`) |
| `vitals` | Thân nhiệt `body_temperature_celsius` (°C), nhịp tim `heart_rate_bpm` (bpm), nhịp thở `respiratory_rate_bpm` (bpm) tại thời điểm phát sinh; **bất biến** |
| `veterinarian_required` | Yêu cầu bác sĩ thú y khẩn cấp (`boolean`) |
| `veterinarian_contacted_at` | Thời điểm đã liên hệ bác sĩ thú y (có giá trị = "đã liên hệ"; `null` = chưa) |
| `isolation_required` | Cần cách ly cá thể ngựa khỏi đàn không (`boolean`) (chưa có cột trong DB V9, B-F5-04) |
| `first_aid_provided` | Sơ cứu và can thiệp y tế đã thực hiện (screen cũ ghi `first_aid_administered`) |
| `condition_description` | Hiện trạng chung của ngựa (luôn có) |
| `symptoms` | Triệu chứng lâm sàng cụ thể (screen cũ ghi `symptom_description`) |
| `veterinarian_instruction` | Chỉ định của bác sĩ thú y (nối thêm theo thời gian) |
| `medication_given` | Thuốc đã tiêm hoặc cho uống (nối thêm) |
| `horse_transportable` | Ngựa có đi tiếp được không: Có / Không / Cần theo dõi thêm (`null`) |
| `outcome_note` | Kết quả chẩn đoán chính thức của thú y (nối thêm) |

*Khối 4: Danh sách yêu cầu chi phí khẩn cấp (`EmergencyCostRequest` & `CostApprovalDecision`)*
- Bảng hiển thị tất cả các lần đề xuất chi phí khẩn cấp của sự cố (quan hệ 1 Incident - N EmergencyCostRequest).
- Cột: `Mã đề xuất`, `Khoản mục` (`emergency_cost_category`), `Số tiền đề xuất` (`requested_amount`), `Trạng thái` (`PENDING`, `APPROVED`, `REJECTED`, `CANCELLED`), `Số tiền được duyệt` (`CostApprovalDecision.approved_amount`), `Giải trình` (`description`, `justification`), `Thời điểm đề xuất` (`requested_at`), `Người duyệt` / `Thời điểm duyệt` / `Lý do duyệt hoặc từ chối` (`CostApprovalDecision.employee_id`, `decided_at`, `decision_reason`), `Thời điểm` và `Lý do hủy` (`cancelled_at`, `cancellation_reason`) khi `CANCELLED`, `Lý do duyệt/từ chối`.

**Các nút bấm / Action**
- **[Đã Xử Lý Xong (Tại Chỗ - Không Chi Phí)]** — Dành cho `DRIVER` hoặc `ESCORT`: Cho phép nhân viên hiện trường đánh dấu sự cố là `RESOLVED` dù cấp trên chưa duyệt nếu họ có phương án xử lý tức thời không gây phát sinh thêm chi phí (`emergency_settlement_required = false`, không có yêu cầu chi phí chờ duyệt).
- **[Đã Xử Lý Xong]** (`DRIVER` / `ESCORT`) chỉ hiện khi sự cố còn `REPORTED`, chưa có yêu cầu chi phí `PENDING` / `APPROVED` và chuyến `IN_TRANSIT`; bắt buộc nhập tóm tắt xử lý tối thiểu 20 ký tự. `RESOLVED` giữ nguyên `severity` và không mở lại.
- **[Tăng Mức Độ]** (`LM`, `RC`, `DRIVER`, `ESCORT`): chọn mức cao hơn mức hiện tại và nhập lý do (tối thiểu 10 ký tự). Chỉ tăng, không giảm (API IN12). Khi lên `HIGH` / `CRITICAL`, Customer nhận thông báo đã làm sạch.
- **[Bổ Sung Thông Tin]** (IN4) và **[Cập Nhật Kết Quả Khám Thú Y]** (IN5): nhập thêm `vehicle_condition`, `damage_description`, `repair_note`, hoặc `outcome_note`, `medication_given`, `veterinarian_instruction`, `veterinarian_contacted_at`, `horse_transportable`. Chỉ nối thêm, không sửa đè; người được phép xem `availableActions` của IN8.
- **[Cập nhật Trạng thái Sự cố]** — Cho phép cập nhật status giữa `REPORTED` $\rightarrow$ `PENDING` (UI hiển thị: "Đang xử lý / In Progress") $\rightarrow$ `RESOLVED` / `CANCELLED`.
- **[Tạo yêu cầu chi phí khẩn cấp]** — Mở form UC-59 để nộp chi phí phát sinh (Driver / RC).
- **[Xét duyệt chi phí]** — Nhấn vào dòng chi phí `PENDING` để LM mở modal phê duyệt UC-61-a.
- **[Đổi xe giữa chặng]** — Nút mở hộp thoại đổi phương tiện giữa chuyến (UC-61-b / Task D-04) dành cho RC khi chi phí `REPLACEMENT_VEHICLE` đã được duyệt.
- **[Điều phối lộ trình]** — Mở modal UC-58 để RC đề xuất lộ trình BACKUP/RETURN hoặc LM duyệt/tự kích hoạt.
- **[Xác nhận quyết toán & Đóng sự cố]** — LM nhấn để mở modal đóng sự cố UC-60 khi mọi việc đã xử lý xong.
- **[Hủy sự cố]** — LM hủy bản ghi báo cáo sai/nhầm kèm nhập `cancellation_reason` (chuyển sang `CANCELLED`).

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Incident Management Dashboard** → Nhấn vào một dòng sự cố.
- Nhấn vào thông báo khẩn cấp (Push Alert / Toast).
- Từ màn hình **View Ongoing Transport (Flow 4)** → Tab sự cố.

---

## 3. Report Vehicle / Traffic Incident Form (Khai báo Sự cố Phương tiện & Giao thông)

> *Giao diện Mobile-first tối ưu thao tác nhanh cho Driver tại hiện trường khi xe gặp sự cố hỏng hóc, tai nạn hoặc kẹt đường nghiêm trọng (UC-55).*

**Người được quyền truy cập**
- `DRIVER` (hoặc `ESCORT` đi cùng xe).

**Data cần nhập**

| Trường | Bắt buộc | Kiểu / Lựa chọn | Ghi chú |
|---|---|---|---|
| `transport_id` | ✅ | Read-only | Tự động điền theo chuyến tài xế đang chạy |
| `severity` | ✅ | Single Choice | `LOW`, `MEDIUM`, `HIGH`, `CRITICAL` (màu sắc cảnh báo trực quan) |
| `incident_type` | ✅ | Dropdown | `BREAKDOWN`, `ACCIDENT`, `TIRE_DAMAGE`, `ENGINE_FAILURE`, `TEMPERATURE_CONTROL_FAILURE`, `EQUIPMENT_FAILURE`, `OTHER` |
| `title` | ✅ | Text (tối đa 200 ký tự) | Tiêu đề tóm tắt ngắn gọn |
| `description` | ✅ | Textarea | Mô tả chi tiết hiện trường sự cố |
| `vehicle_operable` | ✅ | Toggle Switch | Xe còn di chuyển an toàn được không? (Mặc định: Có) |
| `towing_required` | ✅ | Toggle Switch | Cần gọi xe kéo / cứu hộ không? |
| `estimated_repair_hours`| ❌ | Number (decimal 4,1) | Dự kiến số giờ sửa chữa tại chỗ nếu biết (chưa có cột trong DB V9, B-F5-04) |
| `driver_safety_status` | ❌ | Text | Tình trạng sức khỏe của lái xe và phụ xe (chưa có cột trong DB V9, B-F5-04) |
| `immediate_action` | ❌ | Textarea | Thao tác đã xử lý ngay (bật đèn khẩn cấp, đặt tam giác cảnh báo...) |
| `vehicle_condition` | ❌ | Textarea | Tình trạng xe hiện tại (mô tả khái quát) |
| `damage_description` | ❌ | Textarea | Mô tả hư hỏng cụ thể |
| `repair_required` | ❌ | Toggle Switch | Xe cần sửa chữa không? (Mặc định: Không) |
| `replacement_vehicle_required` | ❌ | Toggle Switch | Cần xe thay thế không? (Mặc định: Không) |
| `estimated_repair_cost` | ❌ | Number (VND) | Chi phí sửa chữa ước tính (số nguyên) |
| `repair_note` | ❌ | Textarea | Ghi chú sửa chữa |
| `emergency_settlement_required` | ❌ | Toggle Switch | Cần giải ngân khẩn cấp ngay không? (Mặc định: Không) |
| `occurred_at` | ❌ | Datetime | Thời điểm xảy ra sự cố (mặc định = lúc bấm gửi) |
| `location_snapshot` | ✅ | Auto GPS | Hệ thống tự động lấy tọa độ GPS hiện tại (`latitude`, `longitude`) kèm cho phép nhập mô tả cột mốc đường bộ |
| `photo_attachments` | ❌ | File Upload (Camera) | Chụp ảnh hiện trường xe hỏng / va quẹt (tối đa 5 ảnh, nén tự động) |

**Quy tắc Thông báo & Cập nhật Trạng thái (Notification & Status Rules)**
- **Phân cấp Thông báo theo Severity**:
  - **Mọi mức** (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`): phát thông báo tức thời tới `LOGISTICS_MANAGER`; `FLEET_ROUTE_COORDINATOR` và `TRANSPORT_SPECIALIST` được phân công.
  - Ưu tiên `URGENT` nếu `HIGH` / `CRITICAL`, lỗi nhiệt độ khoang ngựa hoặc `BOTH`; còn lại `HIGH`.
  - **Khách hàng (`CUSTOMER`)**: không nhận thông báo kỹ thuật nội bộ; riêng sự cố `HIGH` / `CRITICAL` nhận thông báo đã làm sạch (O-F5-30).
- **Cho phép cập nhật Trạng thái**: Hỗ trợ chuyển đổi trạng thái (`status`) giữa `REPORTED` $\rightarrow$ `PENDING` (UI hiển thị: "Đang xử lý / In Progress") $\rightarrow$ `RESOLVED` / `CANCELLED`.
- **Xử lý tại chỗ không chi phí**: Tài xế có quyền đánh dấu `RESOLVED` trực tiếp nếu đã tự khắc phục an toàn không phát sinh chi phí.

**Các nút bấm / Action**
- **[Gửi Báo Cáo Khẩn Cấp]** (Nút đỏ lớn, nổi bật) — Hệ thống gửi dữ liệu tạo bản ghi `IncidentReport` (`status = REPORTED`) và `VehicleIncidentDetail`. Kích hoạt thông báo theo quy tắc severity ở trên.
- **[Đã Xử Lý Xong (Không Phát Sinh Chi Phí)]** — Đánh dấu `RESOLVED` ngay tại chỗ nếu xe đã tự khắc phục được an toàn.
- **[Hủy]** — Đóng form, quay lại màn hình hành trình di chuyển.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ thanh công cụ dưới đáy (Bottom Navigation) của ứng dụng Mobile Driver: Nhấn nút nổi khẩn cấp **[Báo Cáo Sự Cố Xe]**.
- Từ màn hình **Ongoing Transport (Mobile Web)** → Nhấn icon cảnh báo nguy hiểm.

---

## 4. Report Horse Health Incident Form (Khai báo Sự cố Sức khỏe Ngựa)

> *Giao diện Mobile-first cho Horse Escort hoặc Driver tại hiện trường khi cá thể ngựa có biểu hiện bệnh lý, chấn thương, sốc nhiệt, đau bụng (Colic) hoặc kiệt sức (UC-56).*

**Người được quyền truy cập**
- `ESCORT` (ưu tiên chuyên môn y tế ngựa đua), `DRIVER`.

**Data cần nhập**

| Trường | Bắt buộc | Kiểu / Lựa chọn | Ghi chú |
|---|---|---|---|
| `horse_id` | ✅ | Dropdown danh sách ngựa | Chọn cá thể ngựa trong danh sách `BookingHorse` của chuyến |
| `severity` | ✅ | Single Choice | `LOW`, `MEDIUM`, `HIGH`, `CRITICAL` (tự động bật CRITICAL nếu sốt cao hoặc đau bụng Colic cấp) |
| `incident_type` | ✅ | Dropdown | `INJURY`, `DEHYDRATION`, `RESPIRATORY_ISSUE`, `FEVER`, `STRESS`, `COLIC`, `FATIGUE`, `OTHER` |
| `title` | ✅ | Text | Ví dụ: "Ngựa Pegasus biểu hiện đau bụng Colic dữ dội" |
| `condition_description` | ✅ | Textarea | Hiện trạng chung của ngựa, tối thiểu 10 ký tự (screen cũ ghi `symptom_description`) |
| `symptoms` | ❌ | Textarea | Triệu chứng lâm sàng cụ thể |
| `body_temperature_celsius` | ❌ | Number (decimal 4,1) | Thân nhiệt đo thực tế (°C), 35.0–43.0 (screen cũ ghi `temperature_celsius`) |
| `heart_rate_bpm` | ❌ | Integer | Nhịp tim (bpm) |
| `respiratory_rate_bpm`| ❌ | Integer | Nhịp thở (bpm) |
| `veterinarian_required`| ✅ | Toggle Switch | Cần mời Bác sĩ Thú y khẩn cấp không? |
| `isolation_required` | ✅ | Toggle Switch | Cần cách ly ngựa sang khoang riêng không? (chưa có cột trong DB V9, B-F5-04) |
| `first_aid_provided` | ❌ | Textarea | Thuốc giảm đau / hạ sốt / bù điện giải đã tiêm hoặc cho uống (screen cũ ghi `first_aid_administered`) |
| `veterinarian_contacted_at` | ❌ | Checkbox | Đã gọi bác sĩ thú y từ xa chưa (tích = lấy giờ hiện tại) |
| `veterinarian_instruction` | ❌ | Textarea | Chỉ định của thú y qua điện thoại (nếu có) |
| `medication_given` | ❌ | Textarea | Thuốc đã tiêm hoặc cho uống |
| `horse_transportable` | ❌ | Radio | Ngựa còn đi tiếp được không: Có / Không / Cần theo dõi thêm (để trống) |
| `emergency_settlement_required` | ❌ | Toggle Switch | Cần giải ngân khẩn cấp ngay không? (Mặc định: Không) |
| `occurred_at` | ❌ | Datetime | Thời điểm xảy ra (mặc định = lúc bấm gửi) |
| `photo_attachments` | ❌ | File Upload (Camera) | Chụp vết thương hoặc biểu hiện bất thường của ngựa |

**Quy tắc Thông báo & Cập nhật Trạng thái (Notification & Status Rules)**
- **Phân cấp Thông báo theo Severity**:
  - **Mọi mức** (`LOW` đến `CRITICAL`): phát thông báo tức thời tới `LOGISTICS_MANAGER`; `FLEET_ROUTE_COORDINATOR` và `TRANSPORT_SPECIALIST` được phân công.
  - Sự cố sức khỏe ngựa luôn ưu tiên `URGENT`.
  - **Khách hàng (`CUSTOMER`)**: không nhận thông báo kỹ thuật nội bộ; riêng sự cố `HIGH` / `CRITICAL` nhận thông báo đã làm sạch (O-F5-30).
- **Cho phép cập nhật Trạng thái**: Cho phép thay đổi trạng thái (`status`) giữa `REPORTED` $\rightarrow$ `PENDING` (UI hiển thị: "Đang xử lý / In Progress") $\rightarrow$ `RESOLVED` / `CANCELLED`, trong khi các chỉ số sinh hiệu đo ban đầu được lưu vết bất biến.
- **Xử lý tại chỗ không chi phí**: Escort có quyền đánh dấu `RESOLVED` trực tiếp nếu ngựa đã ổn định lại sau khi sơ cứu tức thời mà không phát sinh thêm chi phí y tế ngoài.

**Các nút bấm / Action**
- **[Phát Cảnh Báo Sức Khỏe Ngựa]** — Gửi dữ liệu nguyên tử tạo `IncidentReport` (`category = HORSE_HEALTH`), `HorseHealthIncidentDetail`, tự động cập nhật bản ghi `HorseHealthLog` (`health_status = AT_RISK` hoặc `CRITICAL`) và phát cảnh báo tới Back Office theo quy tắc severity.
- **[Đã Xử Lý Xong (Không Phát Sinh Chi Phí)]** — Escort bấm đánh dấu `RESOLVED` ngay khi ngựa ổn định tại chỗ.
- **[Hủy]** — Đóng form, quay lại màn hình theo dõi sức khỏe ngựa.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ tab **"Track sức khỏe"** trong màn hình Mobile Web của Escort: Nhấn nút **[Khai báo Sự cố Y tế]**.

---

## 5. Emergency Alert Banner & Notification Drawer (Cảnh báo Khẩn cấp Thời gian thực)

> *Thành phần thông báo thời gian thực toàn hệ thống (Global Banner & Floating Drawer) kích hoạt ngay khi có sự cố phát sinh qua WebSocket/SignalR (UC-57).*

**Người được quyền truy cập**
- Chỉ các vai trò vận hành nội bộ: `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`, `DRIVER`, `ESCORT`.
- **Khách hàng (`CUSTOMER`)**: không có quyền xem sự cố và không nhận thông báo nội bộ (chi phí, lộ trình, tạm dừng chờ). Riêng sự cố `HIGH` / `CRITICAL`: nhận **thông báo đã làm sạch** khi tạo, mỗi lần tăng mức, khi đóng hoặc hủy (không nêu loại sự cố, ngựa, xe, chi phí, vị trí); bấm vào mở **chi tiết sự cố** (chỉ đọc, ẩn chi phí / nút hành động / SĐT, §2) của Customer; không vào màn quản trị.

**Quy chuẩn Phân cấp Cảnh báo theo Mức độ Nghiêm trọng (Severity Hierarchy)**
- `LOW`: gửi thông báo ưu tiên **`HIGH`** tới LM, RC, TS được phân công (không còn "chỉ ghi nhận"); Customer không nhận.
- `MEDIUM`: giống `LOW` (ưu tiên **`HIGH`**); Customer không nhận. Từ `HIGH` trở lên: `URGENT`, và Customer nhận thông báo đã làm sạch.
- `HIGH`: Gửi thông báo mức **`HIGH`**, hiển thị Banner màu cam kèm biểu tượng cảnh báo.
- `CRITICAL`: Gửi thông báo khẩn cấp mức **`URGENT`**, hiển thị Banner viền đỏ nhấp nháy trên đầu trang kèm chuông âm thanh cảnh báo tới Quản lý và Điều phối viên.

**Nội dung & Hành động Nhanh trên Banner (Dành cho Back Office & Field Staff)**
- Hiển thị: Mã sự cố, Mã chuyến, Loại sự cố (`category`), Mức độ (`severity`), Nhân sự khai báo kèm số điện thoại, Tọa độ GPS hiện tại.
- Nút hành động nhanh: **[Mở Sự Cố]** (mở Incident Detail), **[Điều Phối Tuyến]**, **[Tắt Chuông]**.
- **Chỉ đạo Tạm Chờ (`Hold & Wait`)**: Nếu LM từ chối RETURN, Driver & Escort nhận thông báo nổi bật yêu cầu dừng xe, chờ và làm theo **NOTE do LM ghi**.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Sự kiện thời gian thực Backend gửi qua kênh WebSocket (gói tin `IncidentReportedEvent`).

---

## 6. Emergency Route Decision Modal (Điều phối Lộ trình Khẩn cấp: Đề xuất & Phê duyệt)

> *Modal điều phối chuyển lộ trình khi tuyến đường chính (`PRIMARY`) bị chặn, tắc nghẽn hoặc xe hỏng cần đổi tuyến/trạm dừng (UC-58).*

**Người được quyền truy cập**
- **Đề xuất phương án**: `FLEET_ROUTE_COORDINATOR` (RC).
- **Phê duyệt phương án**: `LOGISTICS_MANAGER` (LM).

**Data cần có**
- Thông tin sự cố hiện tại: Mã sự cố, vị trí hiện tại của xe, trạng thái chặng đang di chuyển (`RoutePlanRoute`).
- Trạng thái kế hoạch tuyến đường:
  - Lộ trình hiện tại (`RoutePlan` loại `PRIMARY`).
  - Lộ trình dự phòng đã lập sẵn (`RoutePlan` loại `BACKUP`).
  - Trường hợp cả PRIMARY và BACKUP đều không khả thi: Phương án Chờ (`Hold & Wait`) hoặc Quay đầu (`RETURN`).

**Quy trình 2 bước trên giao diện:**

### Bước A: Fleet & Route Coordinator (RC) Đề xuất Lộ trình (hoặc LM Tự Kích Hoạt)
- **Tình huống kích hoạt Lộ trình Dự phòng (`BACKUP`)**:
  - RC đề xuất chuyển sang tuyến BACKUP đã được phê duyệt từ trước.
- **Tình huống đề xuất Quay đầu (`RETURN`)**:
  - Nếu Driver báo cho RC sự cố, RC nhận định rằng sự cố này đáng lo ngại và tuyến BACKUP không thể xử lý được, cần chuyển sang phương án quay đầu (`RETURN`).
  - RC nhập đánh giá rủi ro và gửi yêu cầu kích hoạt `RETURN` lên Logistics Manager (LM).
- **Thẩm quyền Tự kích hoạt RETURN của LM (Direct LM Return)**:
  - Nếu RC không gửi yêu cầu RETURN, nhưng tự bản thân LM nhận thấy nên RETURN (khi nhận được thông báo sự cố khẩn cấp), LM có toàn quyền **chủ động tự kích hoạt RETURN ngay lập tức** trên giao diện này mà không cần chờ RC gửi đề xuất.

### Bước B: Logistics Manager (LM) Phê duyệt & Quyết định Đề xuất RETURN
- **Trường hợp 1: LM Phê duyệt RETURN [Kích Hoạt Lộ Trình Quay Đầu (RETURN)]**:
  - LM chấp thuận đề xuất. Tuyến đường quay đầu được kích hoạt, các chặng chính chưa đi được gán `superseded_at = now()` (tuyến cũ giữ `ACTIVE`, DB V9 không có `SUPERSEDED`).
  - Hệ thống tự động kích hoạt tạo bộ hồ sơ pháp lý bổ sung loại **`ComplianceDossier.dossier_type = EXTRA`** theo đúng quy định BR-048 (giữ nguyên hồ sơ MAIN) để phục vụ kiểm dịch/hải quan chiều quay về.
  - Thông báo lộ trình quay về được gửi tức thì đến Driver và Escort.
- **Trường hợp 2: LM Không duyệt RETURN [Chỉ đạo Tạm Chờ - Hold & Wait]**:
  - LM từ chối yêu cầu RETURN và bắt buộc nhập hướng dẫn chỉ đạo cụ thể vào trường **`LM Note`** (ví dụ: *"Tạm dừng tại trạm nghỉ gần nhất, kiểm tra lại bánh xe, đợi đội kỹ thuật địa phương đến sau 30 phút, tuyệt đối không tự ý quay đầu"*).
  - Hệ thống gửi thông báo khẩn cấp tới Driver và Escort: **Yêu cầu dừng xe, chờ đợi và nghiêm túc làm theo NOTE do LM ghi** cho đến khi có cập nhật mới.
  - `RoutePlan` RETURN chuyển `REJECTED_BY_MANAGER`, `LM Note` lưu vào `route_note` (API EC2 `note`, tối thiểu 10 ký tự). Nút của LM ở trường hợp này là **[Không Duyệt RETURN & Chỉ Đạo Chờ Đợi]**. RC có thể tạo RETURN mới sau đó.
  - Màn của Driver / Escort hiện nội dung `LM Note` và nút **[Đã Nhận Chỉ Đạo]** (chỉ đánh dấu thông báo đã đọc, không có API riêng). Chi tiết: API contract Flow 5 mục D6.

**Các nút bấm / Action**
- **[Xác nhận Phê duyệt]** — Thực thi giao dịch cập nhật trạng thái `RoutePlan` trong CSDL DB v9.
- **[Từ chối / Yêu cầu Lập phương án khác]** — Gửi trả đề xuất cho RC kèm yêu cầu chỉnh sửa.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ màn hình **Incident Detail** → Nhấn nút **[Điều Phối Tuyến Khẩn Cấp]**.
- Từ thông báo sự cố cần đổi lộ trình (`category = ROUTE_CHANGE` hoặc `BOTH`).

---

## 7. Submit Emergency Cost Request Form (Đề xuất Chi phí Khẩn cấp)

> *Biểu mẫu gửi yêu cầu phê duyệt chi phí phát sinh đột xuất ngoài hiện trường hoặc khi chuyển lộ trình (UC-59). Hỗ trợ nộp nhiều lần yêu cầu chi phí cho cùng 1 sự cố.*

**Người được quyền truy cập**
- `DRIVER`: Nộp yêu cầu chi phí tại hiện trường (cứu hộ cẩu xe, vá lốp, mua thuốc thú y, thuê chuồng khẩn cấp dọc đường).
- `ESCORT`: Nộp yêu cầu chi phí khẩn cấp cho sự cố của chuyến mình (mua thuốc thú y, thuê chuồng khẩn cấp).
- `FLEET_ROUTE_COORDINATOR`: Nộp yêu cầu chi phí phát sinh khi đổi phương tiện hoặc đổi tuyến đường thuê ngoài.

**Data cần nhập**

| Trường | Bắt buộc | Kiểu / Lựa chọn | Ghi chú |
|---|---|---|---|
| `incident_report_id` | ✅ | Read-only | Gắn liền với sự cố đang xử lý |
| `category` | ✅ | Dropdown | `VETERINARY`, `MEDICATION`, `VEHICLE_REPAIR`, `TOWING`, `REPLACEMENT_VEHICLE`, `EMERGENCY_STABLE`, `ROUTE_CHANGE`, `ACCOMMODATION`, `OTHER` |
| `requested_amount` | ✅ | Number (VND) | Số tiền đề xuất khẩn cấp (số nguyên VND theo BR-058) |
| `currency` | ✅ | Read-only | Mặc định `VND` |
| `invoice_required` | ✅ | Checkbox | Có cần lấy hóa đơn đỏ VAT không? (Mặc định: Có) (chưa có cột trong DB V9, B-F5-04) |
| `description` | ✅ | Textarea | Nội dung khoản chi và thông tin đơn vị cung cấp (cứu hộ / nhà xe / thú y), tối thiểu 10 ký tự |
| `justification` | ✅ | Textarea | Lý do bắt buộc phải chi ngay, tối thiểu 10 ký tự |
| `receipt_photos` | ❌ | File Upload | Ảnh chụp giấy báo giá / hóa đơn tạm tính nếu đã có tại chỗ (tối đa 5 ảnh; BE kiểm nhưng chưa lưu, B-F5-01) |

**Các nút bấm / Action**
- **[Gửi Yêu Cầu Duyệt Chi Phí]** — Tạo bản ghi `EmergencyCostRequest` (`status = PENDING`), đánh dấu `IncidentReport.emergency_settlement_required = true`, gửi thông báo khẩn tới Logistics Manager.
- **[Hủy]** — Đóng form, quay lại Incident Detail.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ tab "Chi phí khẩn cấp" trong **Incident Detail** → Nhấn **[+ Thêm Yêu Cầu Chi Phí]**.

---

## 8. Approve Emergency Cost Modal (Xét duyệt Chi phí Khẩn cấp - UC-61-a)

> *Modal phê duyệt tài chính khẩn cấp dành riêng cho Logistics Manager (UC-61-a).*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER` (độc quyền).

**Data cần có (read-only)**
- `request_code`, `incident_code`, `category` chi phí, tên người đề xuất, thời điểm nộp (`requested_at`).
- Số tiền đề xuất: `requested_amount` (VND).
- Giải trình (`description`, `justification`) và ảnh chứng từ đính kèm (nếu có).

**Data cần nhập khi xét duyệt**
| Trường | Bắt buộc | Ghi chú |
|---|---|---|
| `decision` | ✅ | `APPROVED` hoặc `REJECTED` |
| `approved_amount` | ✅ (khi duyệt) | Số tiền chính thức được duyệt chi (có thể bằng hoặc nhỏ hơn `requested_amount`) |
| `decision_reason` | ✅ | Lý do phê duyệt hoặc lý do từ chối (bắt buộc nhập) |

**Các nút bấm / Action**
- **[Chấp Thuận Phê Duyệt]** — Tạo bản ghi `CostApprovalDecision` (`decision = APPROVED`), cập nhật `EmergencyCostRequest.status = APPROVED`, ghi nhận `approved_amount`.
- **[Từ Chối Yêu Cầu]** — Tạo bản ghi `CostApprovalDecision` (`decision = REJECTED`), cập nhật `EmergencyCostRequest.status = REJECTED`, gửi thông báo giải thích cho người đề xuất.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ danh sách yêu cầu chi phí chờ duyệt trong **Incident Detail** → Nhấn **[Xét duyệt]**.

---

## 9. Confirm Cost Settlement & Resolve Incident Modal (Xác nhận Quyết toán & Đóng Sự cố)

> *Modal đóng sự cố chính thức sau khi hiện trường đã an toàn và các khoản chi phí khẩn cấp đã được kiểm soát (UC-60).*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER` (độc quyền).

**Data cần có**
- Tóm tắt diễn biến sự cố: Loại sự cố, thời gian phát sinh, tổng số yêu cầu chi phí khẩn cấp đã được duyệt.
- Tổng số tiền chi phí khẩn cấp đã được duyệt (`SUM(CostApprovalDecision.approved_amount)`).
- Kiểm tra tính toàn vẹn: Không còn yêu cầu chi phí nào đang ở trạng thái `PENDING`.

**Data cần nhập**
| Trường | Bắt buộc | Ghi chú |
|---|---|---|
| `resolution_summary` | ✅ | Tóm tắt toàn bộ quá trình xử lý, hiện trạng phương tiện và đàn ngựa sau khi khắc phục (tối thiểu 20 ký tự) |
| `emergency_settlement_confirmed` | ✅ | Checkbox: "Xác nhận toàn bộ chi phí khẩn cấp đã được kiểm soát và đồng ý đóng sự cố" |

**Các nút bấm / Action**
- **[Xác Nhận Đóng Sự Cố (RESOLVED)]** (Dành cho Logistics Manager): Cập nhật nguyên tử:
  - `IncidentReport.status = incident_status.RESOLVED`
  - `IncidentReport.emergency_settlement_required = false`
  - `IncidentReport.resolved_at = now()`
  - `IncidentReport.resolution_summary = resolution_summary`
  - Chuyển trạng thái chuyến vận chuyển về bình thường và thông báo cho các bên liên quan.
- **[Tự Đóng Sự Cố Tại Chỗ (RESOLVED)]** (Dành cho Driver / Escort): Cho phép tổ lái hiện trường đánh dấu sự cố là đã xử lý xong (`status = RESOLVED`) dù cấp trên chưa duyệt nếu họ có phương án xử lý tức thời an toàn không gây phát sinh thêm bất kỳ chi phí nào (`emergency_settlement_required = false`).
- **[Đóng]** — Hủy thao tác, quay lại Incident Detail.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ màn hình **Incident Detail** (sự cố đang `REPORTED` hoặc `PENDING`) → Nhấn **[Xác nhận Quyết toán & Đóng sự cố]**.


---

## 10. Mid-trip Route Plan Change Vehicles Dialog (Hộp thoại Đổi Phương Tiện Lộ Trình Giữa Chuyến)

> *Hộp thoại dành riêng cho Điều phối viên Đội xe & Lộ trình (Fleet & Route Coordinator - RC) để thực hiện đổi phương tiện thay thế cho chặng đang chạy và các chặng tiếp theo khi xe gặp sự cố hư hỏng dọc đường (UC-61-b, Task K-03, API RP8).*

**Người được quyền truy cập**
- `FLEET_ROUTE_COORDINATOR` (thực hiện đổi phương tiện).
- `LOGISTICS_MANAGER` (giám sát tiến độ giải quyết).

**Điều kiện mở hộp thoại**
- Chuyến vận chuyển (`Transport`) đang ở trạng thái di chuyển trên đường (`IN_TRANSIT`).
- Kế hoạch lộ trình (`RoutePlan`) đang ở trạng thái `ACTIVE`.
- Sự cố phương tiện (`IncidentReport`) đang ở trạng thái `REPORTED` hoặc `PENDING`.
- **Ràng buộc tiên quyết bắt buộc (Strict BE Order)**: Sự cố xe đã có ít nhất một yêu cầu chi phí loại `REPLACEMENT_VEHICLE` ở trạng thái đã phê duyệt (`APPROVED`) bởi Logistics Manager từ UC-61-a (nếu chưa duyệt $\rightarrow$ chặn thao tác và hiển thị lỗi `422 REPLACEMENT_COST_NOT_APPROVED`).

**Data hiển thị trên Dialog (Read-only Snapshot)**
| Trường | Mô tả |
|---|---|
| `incident_code` | Mã định danh sự cố xe liên kết (`INC-YYYYMMDD-XXXX`) |
| `damaged_vehicle` | Biển số và loại xe gặp sự cố cần thay thế (từ `VehicleIncidentDetail`) |
| `cost_approval_status` | Trạng thái duyệt chi phí thuê xe thay thế: Badge xanh `APPROVED` |
| `route_plan_code` | Mã kế hoạch lộ trình đang `ACTIVE` |
| `lastUpdatedAt` | Mốc thời gian cập nhật gần nhất của Route Plan (dùng cho Khóa lạc quan - Optimistic Locking) |

**Danh sách Chặng cho phép lựa chọn đổi xe (Selectable Segments)**
- Hiển thị danh sách các chặng hợp lệ theo `routePlanRouteId`:
  - Chặng đang chạy (đã có `actual_departure_at`, chưa có `actual_arrival_at`).
  - Các chặng chưa khởi hành thuộc Route Plan `ACTIVE` (hoặc Route Plan BACKUP / RETURN đang `CONFIRMED` chưa kích hoạt).
- **Chặn không cho chọn**:
  - Chặng đã hoàn thành (`actual_arrival_at` không rỗng) $\rightarrow$ Badge "Đã hoàn tất", disable checkbox.
  - Chặng đã bị thay thế (`supersededAt` không rỗng).
  - Chặng thuê ngoài đối tác (`isOutsourced = true`) $\rightarrow$ Badge "Thuê ngoài".

**Thao tác chọn xe thay thế**
- Dropdown bộ chọn phương tiện (`Vehicle Select`): Gọi API `GET /api/v1/vehicles?transportPlanId={id}&availableFrom={date}&availableTo={date}`.
- Chỉ hiển thị xe chuyên dụng hợp lệ: Đang ở trạng thái `AVAILABLE` hoặc xe đang đi cùng đoàn trong cùng chuyến.
- **Quy tắc Tự động thay thế liên đới (Auto-Replacement)**: Hệ thống hiển thị thông báo nhắc: *"Hệ thống sẽ tự động gán xe thay thế này cho toàn bộ các chặng tương lai của cùng kế hoạch vận chuyển đang dùng xe hỏng (kể cả plan BACKUP/RETURN chưa kích hoạt)."*

**Các nút bấm / Action**
- **[Xác Nhận Đổi Phương Tiện]** — Gửi request `PATCH /api/v1/route-plans/{id}/vehicles` (API RP8 giữa chuyến):
  - Gửi kèm `incidentReportId`, danh sách `replacements: [{ routePlanRouteId, vehicleId }]` và `lastUpdatedAt`.
  - Nếu thành công (`200 OK`): Hiển thị Toast thông báo thành công: *"Đổi phương tiện lộ trình thành công. Xe mới [Biển số] đã được gán vào hành trình."*
  - Hệ thống tự động chuyển trạng thái: Xe hỏng $\rightarrow$ `MAINTENANCE` (hoặc giữ `OUT_OF_SERVICE`); Xe mới $\rightarrow$ `IN_USE` (nếu gán chặng đang chạy) hoặc `ASSIGNED` (nếu gán chặng kế tiếp).
  - Bắn thông báo Realtime mức ưu tiên **`URGENT`** tới Driver, Escort và Logistics Manager.
  - Làm mới dữ liệu màn hình Route Plan và View Ongoing Transport (UC-49).
- **[Hủy bỏ]** — Đóng hộp thoại, giữ nguyên hiện trạng.

**Xử lý Lỗi / Validation Messages**
- `422 REPLACEMENT_COST_NOT_APPROVED`: *"Chi phí thuê xe thay thế chưa được Quản lý Logistics phê duyệt tại UC-61-a."*
- `422 VEHICLE_UNAVAILABLE`: *"Phương tiện được chọn hiện không khả dụng hoặc đang thực hiện chuyến khác."*
- `409 ROUTE_PLAN_MODIFIED`: *"Kế hoạch lộ trình vừa được cập nhật bởi một phiên làm việc khác. Đang tải lại dữ liệu..."*
- `422 AMBIGUOUS_REPLACEMENT`: *"Phát hiện xung đột thay xe: Cùng một xe được thay bằng nhiều xe khác nhau. Vui lòng chỉ định rõ xe cho từng chặng còn lại."*

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ màn hình **Incident Detail** (UC-58) $\rightarrow$ Nhấn nút **[Đổi xe]** (Task D-04) khi chi phí `REPLACEMENT_VEHICLE` đã `APPROVED`.
- Từ màn hình **Route Plan Details (`ACTIVE`)** $\rightarrow$ Nhấn nút **[Đổi xe giữa chuyến]** trên thanh tác vụ.
