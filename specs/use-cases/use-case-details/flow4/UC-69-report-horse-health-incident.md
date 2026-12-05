---
id: UC-69
links:
  depends_on:
  - ref: BR-064
    why: Vòng đời và quyền tự đóng sự cố ngựa
  - ref: BR-067
    why: Điều kiện tổ lái tự đóng sự cố ngựa
  - ref: API-F4-BAO-CAO-XU-LY-SU-CO
    why: IN11 xử lý quyền và điều kiện tự đóng
  - ref: BR-049
    why: Nhiều ảnh thể trạng và sự cố ngựa
  - ref: BR-050
    why: Ngưỡng sinh hiệu hợp lệ
  - ref: BR-051
    why: Cảnh báo khi CRITICAL, hồ sơ y tế bất biến
  - ref: BR-065
    why: Phân cấp cảnh báo theo mức độ
  related:
  - ref: UC-70
    why: Sự cố ngựa sinh cảnh báo khẩn cấp
  - ref: MAN-01
    why: Hướng dẫn phân loại mức độ sự cố
---
# UC-69: Báo cáo sự cố sức khỏe ngựa khẩn cấp (Report Horse Health Emergency Incident)

## Metadata

- **Story**: Là Nhân viên chăm sóc đi kèm ngựa (Horse Escort) hoặc Tài xế (`Driver`) được phân công vào chuyến, tôi muốn báo cáo sự cố sức khỏe đột ngột hoặc tình trạng nguy cấp của cá thể ngựa đua (chấn thương, sốt cao, mất nước nặng, hội chứng đau bụng ngựa/Colic, suy hô hấp, hoảng loạn dữ dội) kèm chỉ số sinh hiệu, hình ảnh cận cảnh và hướng dẫn sơ cứu từ bác sĩ thú y từ xa, để Quản lý Logistics và Điều phối viên kích hoạt phương án cấp cứu, điều động bác sĩ thú y gần nhất hoặc chuyển hướng xe vào bệnh viện thú y kịp thời nhằm cứu chữa và bảo vệ tính mạng ngựa đua.
- **Context**: UC-69 thuộc Flow 4 (Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp).
  - Ngựa đua chuyên nghiệp là tài sản sinh học có giá trị đặc biệt lớn (hàng triệu USD mỗi cá thể) và rất nhạy cảm với stress vận chuyển đường dài. Hội chứng đau bụng (*Colic*) hoặc sốc nhiệt (*Heat stroke*) có thể gây tử vong trong vòng vài giờ nếu không can thiệp kịp thời.
  - Sự cố sức khỏe ngựa được ghi nhận trong bảng `IncidentReport` (phân loại `category = HORSE_HEALTH` hoặc `BOTH`) và bản ghi chi tiết tại `HorseHealthIncidentDetail`.
  - **Quy chuẩn ngưỡng sinh hiệu hợp lệ (BR-050)**:
    - Thân nhiệt (`body_temperature_celsius`): 37.5°C – 38.5°C (bình thường). Cảnh báo nếu sốt cao (> 39.0°C) hoặc hạ thân nhiệt (< 36.5°C).
    - Nhịp tim (`heart_rate_bpm`): 28 – 44 bpm (bình thường). Cảnh báo khi > 60 bpm.
    - Nhịp thở (`respiratory_rate_bpm`): 8 – 16 bpm (bình thường). Cảnh báo khi thở dốc > 30 bpm.
  - **Tính chất Bất biến của hồ sơ y tế & Cơ chế cập nhật trạng thái (BR-051)**:
    - Các chỉ số sinh hiệu gốc ban đầu (`body_temperature_celsius`, `heart_rate_bpm`, `respiratory_rate_bpm`) và chẩn đoán tại thời điểm ghi nhận sự cố có tính chất bất biến (`Immutable Audit Trail`), tuyệt đối không được xóa hay sửa đè để làm căn cứ pháp lý và thẩm định bảo hiểm quốc tế.
    - **Tuy nhiên, hệ thống cho phép cập nhật thay đổi trạng thái xử lý sự cố (`IncidentReport.status`)** theo vòng đời (DB v9: `REPORTED` $\rightarrow$ `PENDING` $\rightarrow$ `RESOLVED` / `CANCELLED`; UI hiển thị: "Đang xử lý / In Progress") và bổ sung diễn biến điều trị (`outcome_note`, `medication_given`, `horse_transportable`).
  - **Quy tắc phân cấp thông báo cảnh báo (BR-051, UC-70)**:
    - **Mọi mức độ** (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`): hệ thống đều gửi cảnh báo tới `Logistics Manager`, và `Fleet & Route Coordinator`, `Transport Specialist` được phân công (quyết định 20/10, theo API contract Flow 4). Mức `LOW` không còn là "lưu âm thầm".
    - Riêng **Khách hàng** chỉ nhận thông báo khi sự cố từ `HIGH` trở lên (xem dòng bên dưới).
    - **Khách hàng (`CUSTOMER`)** không nhận thông báo kỹ thuật nội bộ; riêng sự cố có `severity` từ `HIGH` trở lên (`HIGH`, `CRITICAL`) thì chủ Booking của Transport nhận **thông báo đã làm sạch** và bấm vào xem được **chi tiết sự cố** (IN8 bản Customer: ẩn chi phí, nút hành động, số điện thoại) (khi tạo, mỗi lần tăng mức kể cả `HIGH` lên `CRITICAL`, khi đóng hoặc hủy; `type = INCIDENT`, không email, không nêu loại sự cố, ngựa, xe, chi phí, vị trí) theo IN8 và R21 của API contract Flow 4.
  - **Tổ lái tự đóng sự cố tức thời**: Driver hoặc Escort được phân công có quyền tự đánh dấu sự cố là đã xử lý xong (`status = RESOLVED`) dù cấp trên chưa kịp phê duyệt nếu có phương án can thiệp sơ cứu tức thời tại chỗ mà không làm phát sinh thêm bất kỳ chi phí nào (ví dụ: chườm mát hạ sốt, bù điện giải, ngựa ổn định trở lại).
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Nhân viên đi kèm (`Escort`) hoặc Tài xế (`Driver`) được phân công vào chuyến vận chuyển đã đăng nhập vào hệ thống trên thiết bị di động. Điều phối viên (`FLEET_ROUTE_COORDINATOR`) không tạo báo cáo (chỉ xem và bổ sung kết quả thú y).
2. Chuyến vận chuyển (`Transport`) đang ở trạng thái `IN_TRANSIT` và Escort được phân công nhiệm vụ chăm sóc ngựa trên chặng đang chạy (`RoutePlanRoute`).
3. Cá thể ngựa đua (`Horse`) thuộc danh sách ngựa tham gia chuyến đi (`BookingHorse`).

### Trigger

Escort nhấn nút khẩn cấp **"Báo cáo Sự cố Sức khỏe Ngựa"** (Report Horse Emergency) từ màn hình kiểm tra sức khỏe ngựa hoặc thanh điều hướng tác vụ khẩn cấp.

---

## Flow

### Main Flow: Báo cáo sự cố y tế ngựa đua khẩn cấp

1. Hệ thống hiển thị danh sách các cá thể ngựa trên chuyến vận chuyển kèm trạng thái sức khỏe gần nhất.
2. Escort chọn cá thể ngựa đua đang gặp sự cố (`horse_id`).
3. Hệ thống mở biểu mẫu báo cáo sự cố sức khỏe ngựa khẩn cấp:
   - Thông tin nhận diện ngựa: Tên ngựa, Mã số vi chíp (`microchip_number`), Giống, Số chuồng trên xe (hệ thống tự động hiển thị).
   - Loại sự cố sức khỏe ngựa (`incident_type` - theo `horse_incident_type` DB v9):
     - `COLIC`: Đau bụng ngựa (triệu chứng cào chuồng, nhìn bụng, vã mồ hôi, nằm lăn lộn - cực kỳ nguy kịch).
     - `INJURY`: Chấn thương rách da, gãy xương, kẹp chân, va đập chảy máu.
     - `DEHYDRATION`: Mất nước nặng, véo da lâu đàn hồi, niêm mạc khô tái.
     - `RESPIRATORY_ISSUE`: Khó thở, thở khò khè, chảy dịch mũi mủ.
     - `FEVER`: Sốt cao, run rẩy, lừ đừ.
     - `STRESS`: Hoảng loạn, đá chuồng, kích động dữ dội.
     - `FATIGUE`: Kiệt sức, hạ thân nhiệt, không đứng vững.
     - `OTHER`: Vấn đề sức khỏe bất thường khác.
   - Các chỉ số sinh hiệu đo được tại hiện trường:
     - Thân nhiệt (`body_temperature_celsius`): Nhập số thập phân (ví dụ: 39.8°C).
     - Nhịp tim (`heart_rate_bpm`): Nhập nhịp/phút (ví dụ: 68 bpm).
     - Nhịp thở (`respiratory_rate_bpm`): Nhập nhịp/phút (ví dụ: 32 bpm).
   - Mô tả hiện trạng & triệu chứng (`condition_description`, `symptoms`): Ghi chép chi tiết hành vi và biểu hiện của ngựa.
   - Mức độ nghiêm trọng (`severity`): `LOW` (mệt nhẹ, stress nhẹ), `MEDIUM` (sốt nhẹ, bỏ ăn chốc lát), `HIGH` (chấn thương, sốt cao > 39°C), hoặc `CRITICAL` (Colic, sốc nhiệt, nguy kịch).
   - Các biện pháp sơ cấp cứu ban đầu đã thực hiện (`first_aid_provided`): Chườm mát, cho uống điện giải, băng bó cầm máu, cố định chân...
   - Yêu cầu can thiệp của bác sĩ thú y (`veterinarian_required`): Đánh dấu `true`/`false`.
   - Hướng dẫn từ xa của bác sĩ thú y nếu đã liên hệ qua điện thoại (`veterinarian_contacted_at`, `veterinarian_instruction`).
   - Thuốc cấp cứu đã tiêm/cho uống nếu có (`medication_given`).
   - Đánh giá khả năng tiếp tục hành trình của ngựa (`horse_transportable`): Có thể đi tiếp (`true`), không thể đi tiếp bắt buộc dừng khẩn cấp (`false`), hoặc cần theo dõi thêm (`null`).
   - Chụp và tải nhiều ảnh thực tế hiện trường vết thương/tình trạng ngựa (Multi-photo URLs theo BR-049).
4. Escort kiểm tra lại các thông số và nhấn **"Gửi Báo Cáo Y Tế Khẩn Cấp"** (Submit Horse Health Emergency).
5. Hệ thống kiểm tra hợp lệ dữ liệu:
   - Cảnh báo nếu các chỉ số sinh hiệu vượt ngưỡng sinh học hợp lý theo BR-050.
   - Bắt buộc phải có mô tả triệu chứng; hình ảnh hiện trường không bắt buộc (tối đa 5 ảnh, tải lên bằng presigned URL).
6. Hệ thống thực hiện lưu trữ trong một giao dịch cơ sở dữ liệu nguyên tử:
   - Sinh mã định danh sự cố: `INC-YYYYMMDD-XXXX`.
   - Tạo bản ghi `IncidentReport`:
     - `incident_code`: `INC-YYYYMMDD-XXXX`
     - `transport_id`: ID chuyến vận chuyển
     - `employee_id`: ID của Escort
     - `location_id`: Vị trí hiện tại của xe
     - `category`: `incident_category.HORSE_HEALTH`
     - `severity`: Theo mức độ Escort khai báo
     - `status`: `incident_status.REPORTED`
     - `title`: `[SỰ CỐ Y TẾ] Ngựa [Tên ngựa] - Triệu chứng [Tên loại sự cố]`
     - `description`: Diễn giải triệu chứng
     - `immediate_action`: Biện pháp sơ cứu đã thực hiện
     - `occurred_at`: Thời điểm phát hiện
     - `reported_at`: `now()`
   - Tạo bản ghi `HorseHealthIncidentDetail`:
     - `incident_report_id`: ID bản ghi sự cố vừa tạo
     - `horse_id`: ID cá thể ngựa
     - `incident_type`: Loại sự cố y tế
     - `body_temperature_celsius`, `heart_rate_bpm`, `respiratory_rate_bpm`
     - `condition_description`, `symptoms`, `first_aid_provided`
     - `veterinarian_required`, `veterinarian_contacted_at`, `veterinarian_instruction`, `medication_given`
     - `horse_transportable`
   - Cập nhật trạng thái sức khỏe của cá thể ngựa trong chuyến sang `CRITICAL` hoặc `AT_RISK` trên bảng điều khiển giám sát (nếu mức độ từ MEDIUM trở lên).
   - **Cơ chế phát thông báo cảnh báo (Notification Logic)**:
     - **Mọi mức `severity`** (kể cả `LOW`, `MEDIUM`) đều tạo cảnh báo nội bộ:
     - Tạo bản ghi `Notification` gửi tới `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR` và `TRANSPORT_SPECIALIST` được phân công qua WebSocket/Push Notification (thông báo kỹ thuật nội bộ không gửi tới `CUSTOMER`; sự cố `HIGH` / `CRITICAL` báo Customer một thông báo đã làm sạch, IN8):
       - `notification_type`: `HORSE_HEALTH` hoặc `INCIDENT`
       - `priority`: `URGENT` ở mọi mức `severity` (sự cố sức khỏe ngựa luôn khẩn cấp, theo API contract Flow 4)
       - `title`: `[CẢNH BÁO NGUY CẤP NGỰA ĐUA] Mã: INC-YYYYMMDD-XXXX - Ngựa: [Tên ngựa]`
       - `message`: "Ngựa [Tên ngựa] tại chặng [Chặng] có dấu hiệu [Sự cố], thân nhiệt [XX]°C, nhịp tim [XX] bpm. Yêu cầu hỗ trợ khẩn cấp!"
7. Màn hình điện thoại của Escort hiển thị thông báo đã gửi thành công và kích hoạt bộ công cụ hỗ trợ sơ cứu:
   - Hiển thị sổ tay hướng dẫn sơ cứu nhanh cho loại bệnh tương ứng (ví dụ: cách giữ ngựa không lăn lộn khi bị Colic, cách hạ nhiệt khi say nắng).
   - Nút gọi khẩn cấp tới Bác sĩ Thú y trưởng trực tổng đài nội bộ.

---

### Alternative Flows

#### ALT-01: Báo cáo sự cố cho nhiều con ngựa trong cùng chuyến đi
1. Trong trường hợp dịch bệnh lây lan hoặc thùng xe quá nóng làm nhiều con ngựa cùng sốt hoặc mất nước.
2. Escort chọn thêm các con ngựa khác (`horse_id`) gặp sự cố vào cùng một báo cáo.
3. Hệ thống tạo nhiều bản ghi `HorseHealthIncidentDetail` cùng liên kết tới một `IncidentReport` gốc (hỗ trợ quan hệ 1-N trong DB v9).

#### ALT-02: Escort cập nhật bổ sung sau khi bác sĩ thú y địa phương tới khám trực tiếp
1. Bác sĩ thú y lưu động hoặc phòng khám thú y địa phương tiếp cận hiện trường và khám trực tiếp cho ngựa.
2. Escort mở lại báo cáo sự cố y tế và ghi nhận kết quả chẩn đoán chính thức vào `outcome_note`, thuốc đã tiêm (`medication_given`) và cập nhật `horse_transportable` (cho phép đi tiếp hay cần nhập viện lưu chuồng).
3. Hệ thống ghi nhận cập nhật và gửi thông báo cập nhật tình hình tới Quản lý Logistics.

#### ALT-03: Driver hoặc Escort tự đóng sự cố đã xử lý tức thời không phát sinh chi phí
1. Sau khi sự cố được báo cáo, Driver hoặc Escort được phân công thực hiện các biện pháp sơ cứu tại chỗ thành công (ví dụ: cho ngựa uống điện giải, chườm lạnh hạ nhiệt độ về mức an toàn 38.2°C, xoa bóp trấn an ngựa hết hoảng loạn) mà **không phát sinh chi phí** (`emergency_settlement_required = false`, không thuê thú y ngoài).
2. Dù cấp trên (`Logistics Manager` / `Coordinator`) chưa kịp phê duyệt hay chỉ thị, Driver hoặc Escort mở chi tiết sự cố trên thiết bị di động và nhấn nút **"Đã Tự Xử Lý Xong"** (Mark as Resolved).
3. Hệ thống hiển thị biểu mẫu xác nhận:
   - Người tự đóng nhập tóm tắt phương án sơ cứu đã hoàn tất (ít nhất 20 ký tự) (`immediate_action` / `resolution_summary`, ví dụ: *Đã chườm mát và cho ngựa uống 15 lít nước điện giải, thân nhiệt hạ về 38.2°C, nhịp tim ổn định 38 bpm, ngựa đã bình tĩnh và ăn cỏ trở lại*).
   - Xác nhận sự cố còn `REPORTED`, chuyến `IN_TRANSIT`, `emergency_settlement_required = false` và không có yêu cầu chi phí `PENDING` hoặc `APPROVED`.
4. Hệ thống thực hiện:
   - `IncidentReport.status = incident_status.RESOLVED`
   - `IncidentReport.resolved_at = now()`
   - Không tự động hoàn tác `HorseHealthLog`; sức khỏe ngựa được cập nhật qua quy trình theo dõi riêng.
   - Sinh thông báo cập nhật (`priority = NORMAL`) gửi tới `Logistics Manager` và `Fleet & Route Coordinator` báo tin: *Sự cố y tế của ngựa [Tên ngựa] đã được Driver/Escort xử lý an toàn tại chỗ mà không phát sinh chi phí.*

#### ALT-04: Cập nhật thay đổi trạng thái (status) của sự cố y tế
1. Trong quá trình điều trị, hệ thống và người có quyền cập nhật trạng thái sự cố (`status`) theo quy tắc sau:
   - Chuyển `REPORTED` $\rightarrow$ `PENDING` (UI hiển thị: "Đang xử lý / In Progress"): Hệ thống tự chuyển khi có hành động xử lý đầu tiên, không có nút chuyển thủ công (IN4).
   - Chuyển `REPORTED` / `PENDING` $\rightarrow$ `RESOLVED`: LM đóng theo UC-71; Driver/Escort tự đóng ở ALT-03 chỉ khi còn `REPORTED` và đủ điều kiện BR-067.
   - Chuyển `REPORTED` $\rightarrow$ `CANCELLED`: `LOGISTICS_MANAGER` có thể hủy khi sự cố ở trạng thái `REPORTED` hoặc `PENDING`. Escort hoặc Tài xế có quyền tự hủy báo cáo của mình khi sự cố đang ở trạng thái `REPORTED` và chưa có yêu cầu chi phí nào liên kết (bắt buộc nhập lý do hủy).
2. Hệ thống lưu vết cập nhật trạng thái và thời điểm `updated_at`.

---



#### ALT-05: Điều chỉnh mức độ nghiêm trọng của sự cố y tế
1. Khi tình hình sức khỏe ngựa có diễn biến mới, hệ thống cho phép điều chỉnh mức độ nghiêm trọng (`severity`):
   - **Nâng mức độ**: LM, RC, hoặc Escort/Driver được nâng lên mức cao hơn (`LOW` < `MEDIUM` < `HIGH` < `CRITICAL`) kèm lý do giải trình.
   - **Hạ mức độ**: Chỉ riêng `LOGISTICS_MANAGER` có quyền hạ mức độ nghiêm trọng sau khi có tham vấn kết luận chuyên môn của bác sĩ thú y.
2. Hệ thống lưu vết người thay đổi, cập nhật `severity` và gửi thông báo theo phân cấp.

### Exception Flows

#### EXC-01: Chỉ số sinh hiệu nhập vào ngoài phạm vi sinh học có thể xảy ra
1. Escort sơ ý nhập thân nhiệt 49.0°C hoặc nhịp tim 300 bpm.
2. Hệ thống phát hiện giá trị bất thường vượt ngoài giới hạn sinh lý tối đa của loài ngựa.
3. Hệ thống chặn lại và hiển thị thông báo: *"Chỉ số thân nhiệt vượt quá giới hạn sinh lý của ngựa đua (35°C - 43°C). Vui lòng kiểm tra lại nhiệt kế và nhập chính xác."*

#### EXC-02: Báo cáo sự cố khi mất sóng viễn thông
1. Xe đang chạy qua khu vực vùng núi hoặc đường hầm xuyên biên giới không có sóng 4G.
2. Ứng dụng Web Responsive lưu toàn bộ dữ liệu sự cố và hình ảnh vào bộ nhớ đệm cục bộ của trình duyệt.
3. Hệ thống hiển thị hướng dẫn: *"Dữ liệu đã được lưu cục bộ trên máy. Bạn hãy ưu tiên sơ cứu cho ngựa theo hướng dẫn bên dưới. Hệ thống sẽ phát cảnh báo ngay khi xe có sóng."*

---

## Acceptance Criteria

### AC-001: Khởi tạo báo cáo sự cố sức khỏe ngựa khẩn cấp thành công và phân cấp thông báo
- **Given**: Escort đang chăm sóc ngựa trên chuyến xe `IN_TRANSIT` phát hiện ngựa "Pegasus King" bị Colic đau bụng cào chuồng, thân nhiệt 39.5°C, nhịp tim 70 bpm.
- **When**: Escort tạo báo cáo với `incident_type = COLIC`, `severity = CRITICAL`, `veterinarian_required = true`, đính kèm ảnh và gửi.
- **Then**:
  - Bản ghi `IncidentReport` được tạo với `category = HORSE_HEALTH`, `status = REPORTED`.
  - Bản ghi `HorseHealthIncidentDetail` lưu đầy đủ các chỉ số sinh hiệu và thông tin sơ cứu.
  - Thông báo ưu tiên `URGENT` kích hoạt trên màn hình của Quản lý Logistics và Điều phối viên.
  - Tài khoản `CUSTOMER` chỉ nhận thông báo đã làm sạch khi `severity` là `HIGH` hoặc `CRITICAL`, bấm vào xem được chi tiết (ẩn chi phí, nút hành động, số điện thoại).

### AC-002: Sự cố mức độ LOW vẫn báo cho LM, RC, TS được phân công
- **Given**: Ngựa có dấu hiệu hơi mệt nhẹ sau chặng đường dài với `severity = LOW`.
- **When**: Escort gửi báo cáo sự cố.
- **Then**:
  - Bản ghi `IncidentReport` được lưu với `severity = LOW`, `status = REPORTED`.
  - Hệ thống vẫn tạo `Notification` (`priority = URGENT`) gửi tới `LOGISTICS_MANAGER`, và `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST` được phân công; `CUSTOMER` không nhận vì chưa tới mức `HIGH`.

### AC-003: Đảm bảo tính bất biến của dữ liệu chẩn đoán ban đầu và cho phép cập nhật trạng thái (status)
- **Given**: Báo cáo sự cố y tế đã được gửi thành công lên hệ thống.
- **When**:
  - Người dùng cố tình sửa đè chỉ số thân nhiệt/nhịp tim gốc ban đầu $\rightarrow$ Hệ thống từ chối sửa đổi dữ liệu gốc.
  - Người dùng bổ sung diễn biến (`outcome_note`, `medication_given`) $\rightarrow$ Hệ thống lưu vết đầy đủ; hành động xử lý đầu tiên tự chuyển sự cố từ `REPORTED` sang `PENDING`. LM đóng sự cố qua UC-71, hoặc Driver/Escort tự đóng khi đủ điều kiện BR-067.

### AC-004: Driver hoặc Escort tự đóng sự cố ngựa (RESOLVED) khi sơ cứu tức thời không phát sinh chi phí
- **Given**: Sự cố ngựa say nắng nhẹ còn `REPORTED`, chuyến `IN_TRANSIT`, `emergency_settlement_required = false` và không có yêu cầu chi phí `PENDING`/`APPROVED`. Cấp trên chưa kịp duyệt.
- **When**: Driver hoặc Escort được phân công sơ cứu ngựa và nhấn "Đã Tự Xử Lý Xong" với tóm tắt ít nhất 20 ký tự.
- **Then**:
  - `IncidentReport.status` chuyển sang `RESOLVED`, lưu `resolved_at = now()`.
  - `HorseHealthLog` không tự động thay đổi khi đóng sự cố.
  - Hệ thống gửi thông báo cập nhật `NORMAL` cho LM và RC, không cần cấp trên thao tác phê duyệt đóng sự cố.

### AC-005: Xác thực phân quyền Escort / Driver
- **Given**: Người dùng không phải `ESCORT` hoặc `DRIVER` được phân công vào chuyến (ví dụ: `CUSTOMER`, `FLEET_ROUTE_COORDINATOR`).
- **When**: Gửi yêu cầu tới endpoint báo cáo sự cố y tế ngựa.
- **Then**: Hệ thống trả về lỗi `403 FORBIDDEN`.

---

## References

### TDDs
- TDD-005: Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp (Emergency Protocols)

### Rules
- **BR-049**: Quy định lưu trữ nhiều ảnh thể trạng và sự cố ngựa (Multi-Photo URLs).
- **BR-050**: Quy định ngưỡng sinh hiệu hợp lệ ngựa đua (Thân nhiệt, nhịp tim, nhịp thở).
- **BR-051**: Quy định phát cảnh báo khẩn cấp khi ngựa ở trạng thái CRITICAL và tính bất biến của hồ sơ y tế.

### Database Mapping
- `IncidentReport`: `incident_report_id`, `incident_code`, `transport_id`, `employee_id`, `location_id`, `category = HORSE_HEALTH`, `severity`, `status`, `title`, `description`, `immediate_action`, `occurred_at`, `reported_at`.
- `HorseHealthIncidentDetail`: `horse_health_incident_detail_id`, `incident_report_id`, `horse_id`, `incident_type`, `condition_description`, `symptoms`, `body_temperature_celsius`, `heart_rate_bpm`, `respiratory_rate_bpm`, `first_aid_provided`, `veterinarian_required`, `veterinarian_contacted_at`, `veterinarian_instruction`, `medication_given`, `horse_transportable`, `outcome_note`.
- `Notification`: `notification_type = HORSE_HEALTH`, `priority = URGENT`.
- `AccountNotification`: `account_id`, `notification_id`.

### Dependencies
- **Services**: Horse Incident Service, Horse Health Monitoring Service, Notification Engine, Cloud Media Storage.
- **UC-64**: Ghi nhật ký sức khỏe ngựa định kỳ (liên kết dữ liệu).
- **UC-67**: Xem trạng thái sức khỏe ngựa (hiển thị trạng thái báo động đỏ).
- **UC-70**: Nhận thông báo cảnh báo khẩn cấp (kết nối trực tiếp).
- **UC-59**: Quyết định lộ trình khẩn cấp khi ngựa không thể di chuyển tiếp.

---

## Non-Functional
- **Urgency**: Cảnh báo URGENT phải hiển thị trên giao diện của Quản lý Logistics trong vòng dưới 1 giây qua WebSocket.
- **Security & Immutability**: Hồ sơ y tế ngựa không được phép ghi đè hay xóa bỏ, phục vụ thẩm định bảo hiểm tranh chấp.
- **Usability**: Giao diện nút bấm to, thân thiện trên màn hình cảm ứng di động trong điều kiện xe đang di chuyển hoặc thiếu sáng.

---

## Out of Scope
- Kết nối cảm biến sinh học tự động gắn trên da ngựa (hệ thống không dùng IoT theo `overall.md`).
- Bác sĩ thú y ngoài truy cập hệ thống (Escort trực tiếp ghi lại chỉ định từ xa).
