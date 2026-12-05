---
id: UC-68
links:
  depends_on:
  - ref: BR-064
    why: Vòng đời và quyền tự đóng sự cố xe
  - ref: BR-067
    why: Điều kiện tổ lái tự đóng sự cố xe
  - ref: API-F4-BAO-CAO-XU-LY-SU-CO
    why: IN11 xử lý quyền và điều kiện tự đóng
  - ref: BR-049
    why: Đính kèm nhiều ảnh hiện trường
  - ref: BR-051
    why: Phát cảnh báo khẩn cấp tức thời
  - ref: BR-065
    why: Phân cấp cảnh báo theo mức độ
  - ref: BR-076
    why: Xe chưa bị khóa khi báo, hủy báo nhầm
  - ref: BR-036
    why: Điều chỉnh lộ trình khi sự cố giao thông
  - ref: BR-043
    why: Đội xe nội bộ chỉ đường bộ
  related:
  - ref: UC-70
    why: Báo cáo sự cố sinh cảnh báo khẩn cấp
  - ref: UC-59
    why: Sự cố dẫn tới quyết định đổi lộ trình
  - ref: MAN-01
    why: Hướng dẫn phân loại mức độ sự cố
---
# UC-68: Báo cáo sự cố phương tiện và giao thông (Report Vehicle and Traffic Incident)

## Metadata

- **Story**: Là Tài xế điều khiển phương tiện chuyên dụng (`Driver`) hoặc Nhân viên đi kèm (Horse Escort) được phân công vào chuyến, tôi muốn báo cáo sự cố liên quan đến xe hoặc tình trạng giao thông bất khả kháng (hỏng xe, tai nạn, nổ lốp, hỏng động cơ, hỏng hệ thống thông gió/nhiệt độ khoang ngựa, kẹt xe kéo dài) trực tiếp trên giao diện Web Responsive di động kèm hình ảnh và định vị hiện trường, để trung tâm điều hành và Quản lý Logistics kịp thời nắm bắt, kích hoạt phương án cứu hộ, điều chỉnh lộ trình hoặc điều phối xe thay thế nhằm đảm bảo an toàn tối đa cho đàn ngựa.
- **Context**: UC-68 thuộc Flow 4 (Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp).
  - Vận chuyển ngựa đua giá trị cao yêu cầu phương tiện chuyên dụng (`Vehicle` - loại `Horse Truck`) phải luôn đảm bảo tiêu chuẩn nhiệt độ, thông gió và độ êm ái.
  - **Quy tắc hình ảnh hiện trường (BR-049)**: Hỗ trợ đính kèm danh sách nhiều đường dẫn ảnh chụp hiện trường (Multi-photo URLs: ảnh tổng thể xe, cận cảnh bộ phận hư hỏng, tình trạng giao thông).
  - **Quy tắc phân cấp thông báo cảnh báo (BR-051, UC-70)**:
    - **Mọi mức độ** (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`): hệ thống đều gửi cảnh báo tới `Logistics Manager`, và `Fleet & Route Coordinator`, `Transport Specialist` được phân công vào kế hoạch vận chuyển của chuyến (quyết định 20/10, theo API contract Flow 4). Mức `LOW` không còn là "lưu âm thầm".
    - Riêng **Khách hàng** chỉ nhận thông báo khi sự cố từ `HIGH` trở lên (xem dòng bên dưới).
    - **Khách hàng (`CUSTOMER`)** không nhận thông báo kỹ thuật nội bộ; riêng sự cố có `severity` từ `HIGH` trở lên (`HIGH`, `CRITICAL`) thì chủ Booking của Transport nhận **thông báo đã làm sạch** và bấm vào xem được **chi tiết sự cố** (IN8 bản Customer: ẩn chi phí, nút hành động, số điện thoại) (khi tạo, mỗi lần tăng mức kể cả `HIGH` lên `CRITICAL`, khi đóng hoặc hủy; `type = INCIDENT`, không email, không nêu loại sự cố, ngựa, xe, chi phí, vị trí) theo IN8 và R21 của API contract Flow 4.
  - **Cho phép cập nhật trạng thái sự cố (`status`)**: Báo cáo sự cố không cố định chỉ đọc mà cho phép cập nhật chuyển đổi trạng thái (DB v9: `REPORTED` $\rightarrow$ `PENDING` $\rightarrow$ `RESOLVED` / `CANCELLED`; UI hiển thị: "Đang xử lý / In Progress") theo tiến trình xử lý thực tế.
  - **Tổ lái tự đóng sự cố tức thời**: Driver hoặc Escort được phân công có quyền tự đánh dấu sự cố đã báo là đã giải quyết xong (`status = RESOLVED`) dù cấp trên chưa kịp phê duyệt nếu có phương án xử lý tức thời tại chỗ mà không làm phát sinh thêm bất kỳ chi phí nào (`emergency_settlement_required = false`, không có yêu cầu chi phí chờ duyệt).
  - **Định vị sự cố**: Ghi nhận tọa độ GPS thời gian thực từ thiết bị di động của tài xế và liên kết với địa điểm gần nhất (`Location`).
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

  - **Quy tắc Khóa Xe theo Phê Duyệt Chi Phí (Cost-Approval Vehicle Lock - BR-076)**:
    - Khi tài xế báo cáo sự cố xe hỏng, xe **chưa bị khóa ngay lập tức** sang trạng thái `OUT_OF_SERVICE` để tránh gián đoạn oan uổng nếu là báo nhầm.
    - Xe chỉ chính thức chuyển trạng thái `OUT_OF_SERVICE` khi và chỉ khi Logistics Manager (LM) phê duyệt yêu cầu chi phí thuê xe thay thế tại UC-61 (`CO5`).
  - **Cơ chế Hủy Sự Cố Báo Nhầm (Mistake Cancellation - IN10)**:
    - Nếu tài xế, giám mã hoặc LM phát hiện báo nhầm sự cố, nhân sự có quyền hủy báo cáo sự cố qua endpoint `POST /api/v1/incidents/{incidentId}/cancel` kèm lý do tối thiểu 10 ký tự. Hệ thống chuyển sự cố sang `CANCELLED` và khôi phục trạng thái bình thường nếu chi phí chưa được phê duyệt.
  - **Phân quyền Hạ Mức Độ Nghiêm Trọng**:
    - Chỉ có duy nhất Logistics Manager (`LOGISTICS_MANAGER`) mới có quyền hạ mức độ nghiêm trọng của sự cố (`CRITICAL -> HIGH -> MEDIUM -> LOW`). Tài xế, Giám mã và Điều phối viên chỉ có quyền nâng mức khi tình hình xấu đi.

### Preconditions

1. Tài xế (`DRIVER`) hoặc Nhân viên đi kèm (`ESCORT`) được phân công vào chuyến vận chuyển đã đăng nhập vào hệ thống trên giao diện Web Responsive của thiết bị di động. Điều phối viên (`FLEET_ROUTE_COORDINATOR`) không tạo báo cáo sự cố (chỉ xem và bổ sung).
2. Chuyến vận chuyển (`Transport`) đang ở trạng thái `IN_TRANSIT` và tài xế đang trực tiếp phụ trách chặng hiện tại (`RoutePlanRoute.status = IN_TRANSIT`).
3. Phương tiện chuyên dụng (`Vehicle`) được phân công đang ở trạng thái vận hành (`vehicle_status = IN_USE`).

### Trigger

Tài xế nhấn nút khẩn cấp **"Báo cáo Sự cố"** (Report Incident) trên thanh công cụ điều hướng hoặc từ màn hình chi tiết chặng di chuyển (View Ongoing Transport / Mobile Dashboard).

---

## Flow

### Main Flow: Báo cáo sự cố phương tiện kỹ thuật / giao thông

1. Tài xế chọn phân loại sự cố là **Phương tiện / Giao thông** (Vehicle / Traffic Incident).
2. Hệ thống hiển thị biểu mẫu báo cáo sự cố phương tiện với các trường thông tin:
   - Thông tin chuyến và xe: Mã chuyến đi (`Transport`), Biển số xe (`Vehicle`), Chặng hiện tại (`RoutePlanRoute`) được hệ thống tự động điền (read-only).
   - Tọa độ hiện tại: Hệ thống tự động thu nhận GPS từ trình duyệt di động và đề xuất vị trí (`Location`) gần nhất.
   - Loại sự cố phương tiện (`incident_type`): Tài xế chọn từ danh mục chuẩn hóa:
     - `BREAKDOWN`: Hỏng hóc chung giữa đường.
     - `ACCIDENT`: Va chạm, tai nạn giao thông.
     - `TIRE_DAMAGE`: Nổ lốp, thủng lốp.
     - `ENGINE_FAILURE`: Chết máy, hỏng động cơ, sôi két nước.
     - `TEMPERATURE_CONTROL_FAILURE`: Hỏng điều hòa / hệ thống thông gió khoang ngựa (Cực kỳ nguy cấp).
     - `EQUIPMENT_FAILURE`: Hỏng bửng nâng, camera khoang ngựa, chốt chuồng.
     - `OTHER`: Sự cố kỹ thuật khác hoặc ùn tắc giao thông nghiêm trọng.
   - Mức độ nghiêm trọng (`severity`): `LOW` (nhẹ, tự khắc phục được), `MEDIUM` (chậm tiến độ dưới 1 giờ), `HIGH` (dừng xe chờ cứu hộ/sửa chữa), `CRITICAL` (nguy cơ ảnh hưởng trực tiếp tới đàn ngựa, xe bất động hoàn toàn).
   - Khả năng vận hành của xe (`vehicle_operable`): `true` (xe vẫn tự di chuyển chậm được) hoặc `false` (xe chết máy hoàn toàn).
   - Yêu cầu hỗ trợ cứu hộ:
     - Cần sửa chữa tại chỗ (`repair_required`): `true`/`false`.
     - Cần cứu hộ kéo xe (`towing_required`): `true`/`false`.
     - Cần điều động xe chuyên dụng thay thế (`replacement_vehicle_required`): `true`/`false`.
   - Tiêu đề sự cố (`title`): Tóm tắt ngắn gọn sự cố.
   - Mô tả chi tiết (`description`): Chi tiết tình trạng hư hỏng, hiện trạng giao thông, vị trí dừng xe.
   - Hành động xử lý ngay (`immediate_action`): Các biện pháp an toàn đã thực hiện (bật đèn khẩn cấp, đặt tam giác phản quang, hạ cửa thông gió thủ công...).
   - Dự toán chi phí sửa chữa khẩn cấp nếu biết sơ bộ (`estimated_repair_cost`).
   - Yêu cầu chi phí khẩn cấp (`emergency_settlement_required`): Đánh dấu nếu cần giải ngân tiền mặt ngay.
   - Đính kèm hình ảnh hiện trường (không bắt buộc, tối đa 5 ảnh, tải lên bằng presigned URL - Multi-photo URLs theo BR-049).
3. Tài xế chụp ảnh hiện trường thực tế từ camera điện thoại, hệ thống tải ảnh lên lưu trữ đám mây và nhận về các URL ảnh.
4. Tài xế nhấn **"Gửi Báo Cáo Khẩn Cấp"** (Submit Emergency Report).
5. Hệ thống thực hiện kiểm tra tính hợp lệ của dữ liệu đầu vào.
6. Hệ thống thực hiện lưu trữ trong một giao dịch nguyên tử (Atomic Database Transaction):
   - Sinh mã định danh sự cố tự động: `INC-YYYYMMDD-XXXX` (đảm bảo tính duy nhất).
   - Tạo bản ghi `IncidentReport`:
     - `incident_code`: `INC-YYYYMMDD-XXXX`
     - `transport_id`: ID chuyến vận chuyển
     - `employee_id`: ID của Driver
     - `location_id`: ID Location tương ứng
     - `category`: `incident_category.VEHICLE` (hoặc `BOTH` nếu ảnh hưởng ngựa)
     - `severity`: Theo mức độ tài xế chọn
     - `status`: `incident_status.REPORTED`
     - `title`, `description`, `immediate_action`, `emergency_settlement_required`
     - `occurred_at`: Thời điểm sự cố xảy ra
     - `reported_at`: `now()`
     - `created_at`, `updated_at`: `now()`
   - Tạo bản ghi `VehicleIncidentDetail`:
     - `incident_report_id`: ID bản ghi vừa tạo
     - `vehicle_id`: ID xe của chặng
     - `incident_type`: Loại sự cố phương tiện
     - `vehicle_operable`, `repair_required`, `towing_required`, `replacement_vehicle_required`
     - `estimated_repair_cost`, `damage_description`
   - **Quy tắc khóa xe an toàn**: Khi báo cáo sự cố, xe **chưa** bị khóa lúc gửi báo cáo (kể cả khi `vehicle_operable = false` và `replacement_vehicle_required = true`) để tránh làm tê liệt vận hành khi báo nhầm. Xe chỉ chính thức chuyển sang `Vehicle.status = OUT_OF_SERVICE` khi Logistics Manager phê duyệt chi phí thay xe (`REPLACEMENT_VEHICLE`) ở UC-61.
   - **Cơ chế phát thông báo (Notification Logic)**:
     - **Mọi mức `severity`** (kể cả `LOW`, `MEDIUM`) đều tạo cảnh báo nội bộ:
     - Tạo bản ghi `Notification` gửi đích danh tới `Logistics Manager`, `Fleet & Route Coordinator` và `Transport Specialist` được phân công vào kế hoạch vận chuyển qua `AccountNotification` (thông báo kỹ thuật nội bộ không gửi tới `CUSTOMER`):
       - `notification_type`: `INCIDENT`
       - `priority`: `URGENT` nếu `severity` là `HIGH` hoặc `CRITICAL`, hoặc `incident_type = TEMPERATURE_CONTROL_FAILURE`, hoặc `category = BOTH`; các trường hợp còn lại `HIGH`
       - `title`: `[CẢNH BÁO SỰ CỐ XE] Mã: INC-YYYYMMDD-XXXX - Xe [Biển số]`
       - `message`: Trích xuất mô tả sự cố và vị trí dừng xe.
       - `reference_type`: `'IncidentReport'`, `reference_id`: `incident_report_id`
       - `action_url`: `/transports/{transportId}/incidents/{incidentReportId}`
     - **Khách hàng**: nếu `severity` là `HIGH` hoặc `CRITICAL` (kể cả `category = BOTH` vì hệ thống ép `CRITICAL`), tạo thêm một `Notification` đã làm sạch cho chủ Booking của Transport (`notification_type = INCIDENT`, `priority = HIGH`, không email, không nêu loại sự cố, xe, ngựa, chi phí, vị trí). `LOW` / `MEDIUM`: không báo Customer.
7. Hệ thống thông báo gửi thành công và hiển thị màn hình hướng dẫn an toàn cho tài xế:
   - "Báo cáo sự cố đã được gửi khẩn cấp về Trung tâm Điều hành. Quản lý Logistics và Điều phối viên đang xử lý."
   - Hotline liên lạc khẩn cấp của Quản lý trực tiếp.
   - Hướng dẫn bảo đảm thông gió và an toàn cho ngựa trong thời gian chờ cứu hộ.

---

### Alternative Flows

#### ALT-01: Sự cố xe ảnh hưởng trực tiếp đến sức khỏe đàn ngựa (Phân loại BOTH)
1. Tại Bước 2, tài xế nhận thấy xe bị hỏng điều hòa nhiệt độ hoặc va chạm giao thông làm ngựa bị chấn động/hoảng loạn.
2. Tài xế chọn phân loại sự cố là **Cả hai (`incident_category.BOTH`)**.
3. Hệ thống mở thêm phần khai báo sơ bộ về sức khỏe đàn ngựa và thông báo tài xế phối hợp với Escort để tạo thêm chi tiết sự cố sức khỏe ngựa (`HorseHealthIncidentDetail` theo UC-69).
4. Hệ thống đặt mức độ ưu tiên mặc định là `CRITICAL` và kích hoạt chuông cảnh báo đỏ trên hệ thống trung tâm.

#### ALT-02: Tài xế cập nhật thêm hình ảnh hoặc diễn biến sau khi báo cáo ban đầu đã gửi
1. Sau khi gửi báo cáo ban đầu, thợ sửa xe hoặc xe cứu hộ tới hiện trường.
2. Tài xế mở lại báo cáo sự cố (trạng thái đang là `REPORTED` hoặc `PENDING`) và chọn **"Bổ sung thông tin / Hình ảnh"**.
3. Tài xế tải thêm ảnh biên lai sửa xe, cập nhật chi phí thực tế hoặc ghi chú sửa chữa (`repair_note`).
4. Hệ thống lưu bổ sung thông tin và cập nhật `updated_at`.

#### ALT-03: Driver hoặc Escort tự đóng sự cố đã xử lý tức thời không phát sinh chi phí
1. Sau khi sự cố được báo cáo, Driver hoặc Escort được phân công tìm ra phương án xử lý tức thời tại chỗ mà **không phát sinh chi phí** (ví dụ: tự thay lốp sơ cua thành công, khởi động lại hệ thống làm mát chạy bình thường, hoặc đoạn đường tắc nghẽn đã giải tỏa thông xe).
2. Mặc dù cấp trên (`Logistics Manager` / `Coordinator`) chưa kịp phê duyệt hay ra chỉ thị, Driver hoặc Escort mở chi tiết sự cố trên thiết bị di động và nhấn nút **"Đã Tự Xử Lý Xong"** (Mark as Resolved).
3. Hệ thống hiển thị biểu mẫu xác nhận:
   - Người tự đóng nhập tóm tắt phương án đã xử lý (`immediate_action` / `resolution_summary`, tối thiểu 20 ký tự, ví dụ: *Đã tự thay lốp dự phòng xong lúc 14:20, kiểm tra áp suất lốp an toàn, xe tiếp tục lăn bánh bình thường*).
   - Hệ thống xác nhận sự cố còn `REPORTED`, chuyến `IN_TRANSIT`, `emergency_settlement_required = false` và không có yêu cầu chi phí `PENDING` hoặc `APPROVED`.
4. Hệ thống thực hiện cập nhật:
   - `IncidentReport.status = incident_status.RESOLVED`
   - `IncidentReport.resolved_at = now()`
   - Không tự động hoàn tác `Vehicle.status`; trạng thái xe được xử lý theo quy trình phương tiện.
   - Sinh thông báo cập nhật (`priority = NORMAL`) gửi tới `Logistics Manager` và `Fleet & Route Coordinator` báo tin: *Sự cố [incident_code] đã được Driver/Escort tự xử lý an toàn tại chỗ mà không phát sinh chi phí.*

#### ALT-04: Cập nhật thay đổi trạng thái (status) của báo cáo sự cố
1. Trạng thái sự cố (`status`) thay đổi theo các quy tắc sau (Điều phối viên và tổ lái không đổi trạng thái thủ công, trừ tự đóng ở ALT-03):
   - Chuyển `REPORTED` $\rightarrow$ `PENDING` (UI hiển thị: "Đang xử lý / In Progress"): **Hệ thống tự chuyển** khi có hành động xử lý đầu tiên (ví dụ: đề xuất đổi lộ trình, đề xuất chi phí); không có nút chuyển thủ công (IN4).
   - Chuyển `REPORTED` / `PENDING` $\rightarrow$ `RESOLVED`: do `LOGISTICS_MANAGER` đóng sự cố sau khi các yêu cầu chi phí đã có quyết định (UC-71), hoặc do Driver/Escort tự đóng ở ALT-03 khi sự cố còn `REPORTED`.
   - Chuyển `REPORTED` / `PENDING` $\rightarrow$ `CANCELLED`: `LOGISTICS_MANAGER` có quyền hủy khi sự cố ở trạng thái `REPORTED` hoặc `PENDING`. Ngoài ra, Tài xế hoặc Hộ tống được phân công có quyền **tự hủy sự cố của chính mình** nếu sự cố đang ở trạng thái `REPORTED` và chưa phát sinh bất kỳ yêu cầu chi phí nào. Bắt buộc nhập lý do hủy (tối thiểu 10 ký tự). Sự cố đã `RESOLVED` / `CANCELLED` không mở lại.
2. Hệ thống ghi nhận lịch sử thay đổi trạng thái và mốc thời gian cập nhật `updated_at`.

#### ALT-05: Điều chỉnh mức độ nghiêm trọng của sự cố (Nâng và Hạ mức độ)
1. Sau khi báo cáo, các tác nhân có thể điều chỉnh mức độ nghiêm trọng (`severity`) theo thẩm quyền phân cấp:
   - **Nâng mức độ nghiêm trọng (Raise Severity)**: `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, hoặc Tài xế/Escort được phân công nhận thấy tình hình xấu đi (ví dụ từ `MEDIUM` lên `HIGH` hoặc `CRITICAL`). Người dùng chọn mức mới cao hơn mức hiện tại và nhập lý do (tối thiểu 10 ký tự).
   - **Hạ mức độ nghiêm trọng (Lower Severity)**: **Chỉ duy nhất `LOGISTICS_MANAGER`** có quyền hạ mức độ nghiêm trọng (ví dụ từ `CRITICAL` xuống `MEDIUM` khi thợ máy xác định lỗi nhẹ, hoặc khi nguy hiểm đã qua). Thao tác hạ mức độ bắt buộc nhập lý do giải trình.
2. Hệ thống cập nhật `severity`, ghi nhận nhật ký ai đã thay đổi và lý do vào trường `effects` / audit log. Nếu mức độ sau điều chỉnh đạt `HIGH` hoặc `CRITICAL`, hệ thống gửi thông báo đã làm sạch cho Khách hàng; nếu hạ xuống dưới `HIGH`, không phát thông báo thêm cho khách hàng.

---

### Exception Flows

#### EXC-01: Mất kết nối Internet khi đang ở khu vực sóng yếu
1. Tài xế nhấn gửi báo cáo sự cố nhưng thiết bị mất kết nối 4G/5G.
2. Ứng dụng Web Responsive lưu trữ toàn bộ dữ liệu form và hình ảnh vào bộ nhớ tạm cục bộ (`IndexedDB / LocalStorage`).
3. Hệ thống hiển thị thông báo nổi bật màu cam:
   - *"Không có kết nối mạng. Dữ liệu sự cố đã được lưu an toàn trên máy. Hệ thống sẽ tự động gửi ngay khi có sóng trở lại."*
   - Cung cấp số điện thoại đường dây nóng của Logistics Manager để tài xế gọi điện thoại trực tiếp khẩn cấp.
4. Ngay khi thiết bị có lại kết nối Internet, hệ thống nền tự động gửi dữ liệu lên server và thông báo xác nhận cho tài xế.

#### EXC-02: Thiếu thông tin bắt buộc hoặc mô tả quá ngắn
1. Tài xế không chọn loại sự cố hoặc nhập mô tả dưới 10 ký tự.
2. Hệ thống làm nổi bật các trường dữ liệu vi phạm với viền đỏ và thông báo: *"Vui lòng chọn loại sự cố và mô tả chi tiết tình trạng để điều phối viên có phương án xử lý chính xác."*

---

## Acceptance Criteria

### AC-001: Tạo báo cáo sự cố phương tiện kỹ thuật thành công và phân cấp thông báo theo mức độ nghiêm trọng
- **Given**: Tài xế đang phụ trách chuyến xe chở ngựa `IN_TRANSIT` gặp sự cố nổ lốp và hỏng động cơ không thể tiếp tục chạy.
- **When**: Tài xế điền biểu mẫu với `incident_type = ENGINE_FAILURE`, `severity = CRITICAL`, `vehicle_operable = false`, `towing_required = true`, đính kèm ảnh chụp hiện trường và nhấn gửi.
- **Then**:
  - Bản ghi `IncidentReport` được tạo với mã chuẩn `INC-YYYYMMDD-XXXX`, `category = VEHICLE`, `status = REPORTED`.
  - Bản ghi `VehicleIncidentDetail` được liên kết chính xác với `vehicle_id` của xe đang vận hành.
  - Thông báo ưu tiên `URGENT` được tạo và gửi tức thời tới tài khoản của `LOGISTICS_MANAGER` và `FLEET_ROUTE_COORDINATOR`.
  - Tài khoản `CUSTOMER` (chủ Booking) nhận một thông báo đã làm sạch vì `severity` là `CRITICAL`, bấm vào xem được chi tiết (ẩn chi phí, nút hành động, số điện thoại).

### AC-002: Sự cố mức độ LOW vẫn báo cho LM, RC, TS được phân công
- **Given**: Xe bị xước nhẹ gương hoặc chậm 10 phút do dừng đổ xăng với `severity = LOW`.
- **When**: Tài xế gửi báo cáo sự cố.
- **Then**:
  - Bản ghi `IncidentReport` được lưu vào CSDL với `severity = LOW`, `status = REPORTED`.
  - Hệ thống vẫn tạo `Notification` (`priority = HIGH`) gửi tới `LOGISTICS_MANAGER`, và `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST` được phân công; `CUSTOMER` không nhận vì chưa tới mức `HIGH`.

### AC-003: Hỗ trợ đính kèm nhiều hình ảnh hiện trường (Multi-photo URLs theo BR-049)
- **Given**: Tài xế chụp 4 ảnh hiện trường (ảnh va chạm đầu xe, ảnh thùng xe, ảnh lốp xe, ảnh tổng thể đường đi).
- **When**: Tài xế tải lên cả 4 ảnh và gửi báo cáo.
- **Then**: Hệ thống lưu trữ thành công danh sách URL của cả 4 ảnh trong chi tiết sự cố, không giới hạn duy nhất 1 ảnh.

### AC-004: Driver hoặc Escort tự đóng sự cố xe (RESOLVED) khi xử lý tức thời không phát sinh chi phí
- **Given**: Sự cố hỏng lốp xe còn `REPORTED`, chuyến `IN_TRANSIT`, `emergency_settlement_required = false` và không có yêu cầu chi phí `PENDING`/`APPROVED`. Cấp trên chưa kịp duyệt.
- **When**: Driver hoặc Escort được phân công khắc phục sự cố và nhấn "Đã Tự Xử Lý Xong" với tóm tắt ít nhất 20 ký tự.
- **Then**:
  - `IncidentReport.status` chuyển sang `RESOLVED`, lưu `resolved_at = now()`.
  - `Vehicle.status` không tự động thay đổi khi đóng sự cố.
  - Hệ thống gửi thông báo cập nhật mức `NORMAL` cho LM và RC, không yêu cầu cấp trên phải thực hiện thêm thao tác phê duyệt đóng sự cố.

### AC-005: Cho phép cập nhật chuyển trạng thái của báo cáo sự cố
- **Given**: Báo cáo sự cố đang ở trạng thái `REPORTED`.
- **When**: Người có thẩm quyền (LM, RC, hoặc Driver) cập nhật trạng thái sang `PENDING` (UI hiển thị: Đang xử lý / In Progress) hoặc `CANCELLED`.
- **Then**: Hệ thống lưu trạng thái mới hợp lệ và cập nhật `updated_at`.

### AC-006: Phân quyền vai trò nghiêm ngặt
- **Given**: Người dùng đăng nhập với vai trò `CUSTOMER`, `TRANSPORT_SPECIALIST` hoặc `FLEET_ROUTE_COORDINATOR`.
- **When**: Cố tình truy cập endpoint tạo sự cố phương tiện `POST /api/v1/incidents/vehicle`.
- **Then**: Hệ thống từ chối với mã lỗi `403 FORBIDDEN`. Chỉ `DRIVER` và `ESCORT` được phân công vào chuyến mới có quyền khởi tạo báo cáo (cả sự cố xe lẫn sự cố ngựa); `FLEET_ROUTE_COORDINATOR` không được tạo.

---

## References

### TDDs
- TDD-005: Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp (Flow 4 Architecture)

### Rules
- **BR-036**: Điều chỉnh lộ trình và phê duyệt khi gặp sự cố giao thông.
- **BR-043**: Quy định đội xe chuyên dụng nội bộ (Horse Truck đường bộ).
- **BR-049**: Quy định hỗ trợ nhiều ảnh tình trạng xe và ngựa (Multi-Photo URLs Policy).
- **BR-051**: Quy định phát cảnh báo khẩn cấp tức thời cho quản lý và điều phối viên.
- Định dạng mã sự cố: `INC-YYYYMMDD-XXXX`, unique, retry 20 lần qua `RandomNumberGenerator`.

### Database Mapping
- `IncidentReport`: `incident_report_id`, `incident_code`, `transport_id`, `employee_id`, `location_id`, `category`, `severity`, `status`, `title`, `description`, `occurred_at`, `reported_at`, `immediate_action`, `emergency_settlement_required`.
- `VehicleIncidentDetail`: `vehicle_incident_detail_id`, `incident_report_id`, `vehicle_id`, `incident_type`, `vehicle_condition`, `damage_description`, `vehicle_operable`, `repair_required`, `towing_required`, `replacement_vehicle_required`, `estimated_repair_cost`, `repair_note`.
- `Notification`: `notification_id`, `transport_id`, `notification_type`, `priority`, `title`, `message`, `reference_type`, `reference_id`, `action_url`.
- `AccountNotification`: `account_id`, `notification_id`, `status`.

### Dependencies
- **Services**: Incident Management Service, Vehicle Service, Geolocation Service, Notification Engine, Cloud Storage Service.
- **UC-63**: Xem tiến độ hành trình (hiển thị banner sự cố đỏ khi có sự cố).
- **UC-70**: Nhận thông báo cảnh báo khẩn cấp (kết nối trực tiếp).
- **UC-59**: Quyết định lộ trình khẩn cấp khi xe gặp sự cố.

---

## Non-Functional
- **Performance**: Thời gian lưu bản ghi sự cố và gửi thông báo khẩn cấp không vượt quá 1.5 giây.
- **Offline Resilience**: Hỗ trợ lưu trữ offline trên di động khi xe đi vào vùng núi hoặc hầm mất sóng mạng.
- **Data Integrity**: Giao dịch lưu `IncidentReport` và `VehicleIncidentDetail` phải đảm bảo tính nguyên tử (Atomic).

---

## Out of Scope
- Tự động gọi điện thoại cứu hộ bên ngoài qua tổng đài viễn thông.
- Kết nối cảm biến IoT OBD-II trực tiếp từ động cơ xe (hệ thống không tích hợp IoT theo `overall.md`).
