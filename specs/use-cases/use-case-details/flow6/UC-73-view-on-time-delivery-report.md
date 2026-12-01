# UC-73: Xem báo cáo tỷ lệ đúng giờ (View On-Time Delivery Report)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn xem báo cáo thống kê tỷ lệ hoàn thành chuyến vận chuyển đúng giờ (On-Time Delivery Rate - OTD), phân tích mức độ trễ hạn theo tuyến đường, theo tài xế và theo đối tác vận chuyển bên ngoài, kèm theo nguyên nhân trễ hạn (tắc biên, kiểm dịch, sự cố thời tiết), để đánh giá chất lượng dịch vụ vận tải ngựa đua cao cấp, tối ưu hóa kế hoạch vận hành và nâng cao mức độ hài lòng của khách hàng.
- **Context**: UC-73 thuộc Flow 6 (Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị).
  - Đối với các chủ ngựa và câu lạc bộ đua ngựa, thời gian đến nơi chính xác là yếu tố sống còn vì liên quan trực tiếp đến lịch thi đấu, kiểm tra doping và thời gian phục hồi thể lực của ngựa trước giải đua.
  - Dữ liệu nguồn từ CSDL DB v9:
    - Bảng **`Transport`**: Thời gian đến nơi thực tế `actual_arrival_at` (được hệ thống tự động ghi nhận theo thuật toán nhận diện Geofence 500m tại điểm đích hoặc fallback qua thời điểm ký e-POD cuối cùng theo BR-045; xuất phát là `actual_departure_at`).
    - Bảng **`TransportPlan`** và **`RoutePlanRoute`**: Thời gian dự kiến khởi hành (`planned_start_at` / `planned_departure_at`) và thời gian dự kiến đến nơi (`planned_end_at` / `planned_arrival_at`).
    - Bảng **`RoutePlanRoute`**: Thời gian thực tế của từng chặng di chuyển (`actual_arrival_at`, `actual_departure_at`).
    - Bảng **`IncidentReport`**: Các sự cố phát sinh gây chậm trễ.
  - **Tiêu chuẩn Đánh giá Đúng giờ (OTD Criteria theo BR-036 & BR-045)**:
    - **Đúng giờ (On-Time)**: Chuyến đi có thời gian đến nơi thực tế không vượt quá thời gian dự kiến ban đầu, hoặc thời gian trễ dưới 60 phút (`actual_arrival_at <= planned_end_at + 60 minutes` - mức dung sai cho phép do điều kiện giao thông đường bộ theo BR-036).
    - **Trễ hạn nhẹ (Minor Delay)**: Thời gian trễ từ 1 giờ đến dưới 3 giờ.
    - **Trễ hạn nghiêm trọng (Major Delay)**: Thời gian trễ từ 3 giờ trở lên (nguy cơ cao phát sinh khiếu nại bồi thường từ khách hàng).
  - **Chỉ số Hiệu suất Cốt lõi (KPI)**:
    $$\text{OTD Rate (\%)} = \left(\frac{\text{Tổng số chuyến hoàn thành đúng giờ}}{\text{Tổng số chuyến vận chuyển đã hoàn thành}}\right) \times 100\%$$
- **Sprint**: 5
- **Priority**: Should
- **Status**: Ready for Review
- **Creator**: HoangNT20
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Người dùng đã đăng nhập với vai trò `LOGISTICS_MANAGER`.
2. Hệ thống đã có dữ liệu của các chuyến vận chuyển ở trạng thái `COMPLETED`.

### Trigger

Logistics Manager truy cập vào mục **"Reports & Analytics"** trên thanh điều hướng Sidebar và chọn tab **"On-Time Delivery (OTD)"**.

---

## Flow

### Main Flow: Xem và phân tích báo cáo tỷ lệ đúng giờ

1. Logistics Manager truy cập vào màn hình **Báo cáo Tỷ lệ Đúng giờ (OTD Report)**.
2. Hệ thống hiển thị bộ lọc dữ liệu đa chiều:
   - Khoảng thời gian: Tuần này, Tháng này, Quý này, Năm nay, hoặc Tùy chọn khoảng ngày.
   - Tuyến đường / Cặp quốc gia vận chuyển (`Route` / Country Pair, ví dụ: UK $\rightarrow$ France, France $\rightarrow$ Belgium).
   - Đối tác vận chuyển bên ngoài (`TransportProvider`, ví dụ: hãng phà Eurotunnel, hãng bay Air France Cargo).
   - Đội xe chuyên dụng nội bộ hoặc theo từng Tài xế (`Vehicle Driver`).
3. Manager chọn phạm vi thời gian (mặc định: Tháng hiện tại) và nhấn **"Áp Dụng Bộ Lọc"**.
4. Hệ thống thực hiện truy vấn tổng hợp và hiển thị các khối trực quan hóa dữ liệu:
   - **Khối chỉ số tổng quan (KPI Summary Cards)**:
     - Tỷ lệ đúng giờ tổng thể (% OTD) kèm chỉ báo tăng/giảm so với kỳ trước (màu xanh nếu $\ge 90\%$, màu đỏ nếu $< 85\%$).
     - Tổng số chuyến đã hoàn tất trong kỳ.
     - Số chuyến đúng giờ / Số chuyến trễ hạn.
     - Thời gian trễ trung bình trên mỗi chuyến trễ (tính bằng phút hoặc giờ).
   - **Biểu đồ xu hướng OTD theo thời gian (Line Chart)**: Đường biểu diễn tỷ lệ đúng giờ qua các tuần/tháng, so sánh với đường mục tiêu cam kết chất lượng dịch vụ (SLA Target: 92%).
   - **Biểu đồ phân bố mức độ trễ (Pie / Donut Chart)**: Tỷ lệ chuyến Đúng giờ (On-time), Trễ nhẹ (1-3h), Trễ nghiêm trọng (> 3h).
   - **Biểu đồ phân tích nguyên nhân chậm trễ (Bar Chart)**:
     - Tắc nghẽn kiểm dịch tại trạm BCP / Hải quan cửa khẩu.
     - Sự cố kỹ thuật phương tiện / Hỏng xe (từ `IncidentReport`).
     - Điều kiện thời tiết bất lợi / Tắc đường cao tốc.
     - Ngựa gặp sự cố sức khỏe cần dừng cấp cứu.
     - Khách hàng bàn giao ngựa muộn tại điểm xuất phát.
   - **Bảng dữ liệu chi tiết chuyến đi (Detailed Transport Table)**: Danh sách từng chuyến vận chuyển kèm mã chuyến, tên khách hàng, tuyến đường, thời gian dự kiến (ETA), thời gian thực tế (ATA), chênh lệch thời gian (+/- phút) và nguyên nhân ghi nhận.
5. Logistics Manager xem xét chi tiết, nhấp vào chuyến bị trễ để chuyển nhanh đến màn hình Nhật ký hành trình (UC-49) hoặc Sự cố (UC-55).
6. Manager nhấn nút **"Xuất Báo Cáo"** (Export Report) định dạng Excel hoặc PDF để phục vụ cuộc họp giao ban ban giám đốc.

---

### Alternative Flows

#### ALT-01: Lọc báo cáo chuyên sâu theo từng Đối tác vận chuyển (Provider OTD Benchmarking)
1. Tại Bước 2, Manager lọc theo danh mục đối tác vận tải bên ngoài (`TransportProvider`).
2. Hệ thống hiển thị bảng xếp hạng độ tin cậy của các hãng bay / hãng phà thuê ngoài: Tỷ lệ chuyến đi đúng giờ của từng nhà cung cấp.
3. Manager sử dụng số liệu này làm căn cứ tái ký hợp đồng dịch vụ hoặc đàm phán giảm giá cước SLA.

#### ALT-02: Phân tích OTD theo cửa khẩu biên giới (BCP Bottleneck Analysis)
1. Manager chọn xem theo các trạm kiểm dịch cửa khẩu (`Location` loại `BORDER_GATE`, ví dụ: Calais BCP, Dunkirk BCP).
2. Hệ thống hiển thị biểu đồ thời gian làm thủ tục kiểm dịch trung bình và xác định khung giờ trong tuần thường xuyên bị ùn tắc để điều phối viên tránh lên lịch qua trạm vào các khung giờ đó.

---

### Exception Flows

#### EXC-01: Không có dữ liệu trong khoảng thời gian được chọn
1. Manager chọn khoảng thời gian chưa phát sinh chuyến vận chuyển nào hoàn thành.
2. Hệ thống hiển thị thông báo thân thiện: *"Không có dữ liệu chuyến vận chuyển hoàn tất trong khoảng thời gian này. Vui lòng mở rộng phạm vi ngày lọc."*

#### EXC-02: Dữ liệu thời gian kết thúc thực tế bị thiếu tín hiệu GPS
1. Chuyến vận chuyển bị mất tín hiệu định vị GPS khi về đích.
2. Hệ thống tự động áp dụng phương án dự phòng (`fallback`) lấy mốc thời gian hoàn tất ký biên bản bàn giao cuối cùng (`HandoverRecord.completed_at` theo BR-045) làm `actual_arrival_at` để tính toán OTD mà không để trống dữ liệu.

---

## Acceptance Criteria

### AC-001: Tính toán chính xác tỷ lệ On-Time Delivery theo tiêu chuẩn dung sai 60 phút (BR-036)
- **Given**: Trong tháng có 100 chuyến vận chuyển hoàn tất; trong đó 85 chuyến đến trước hoặc đúng giờ, 5 chuyến đến trễ 45 phút, 10 chuyến đến trễ trên 2 giờ.
- **When**: Hệ thống tính toán chỉ số OTD.
- **Then**: 5 chuyến trễ 45 phút được tính là đúng giờ (nằm trong dung sai 60 phút theo BR-036). Tỷ lệ OTD đạt chính xác 90% (90/100 chuyến).

### AC-002: Lấy mốc thời gian actual_arrival_at chuẩn xác theo BR-045
- **Given**: Chuyến vận chuyển kích hoạt sự kiện Geofence 500m đến đích lúc 15:30 và hoàn tất ký e-POD lúc 16:00.
- **When**: Hệ thống đối chiếu thời gian đến thực tế để tính OTD.
- **Then**: Hệ thống sử dụng mốc 15:30 (tín hiệu GPS Geofence) làm căn cứ tính OTD, không bị sai lệch bởi thời gian trao đổi ký tá biên bản.

### AC-003: Phân quyền truy cập báo cáo quản trị
- **Given**: Khách hàng (`CUSTOMER`) hoặc Nhân viên đi kèm (`ESCORT`) cố truy cập đường dẫn báo cáo OTD.
- **When**: Hệ thống kiểm tra quyền.
- **Then**: Hệ thống từ chối truy cập và trả lỗi `403 FORBIDDEN`. Báo cáo OTD chỉ dành riêng cho `LOGISTICS_MANAGER`.

---

## References

### TDDs
- TDD-006: Kiến trúc Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị (BI Analytics Subsystem)

### Rules
- **BR-036**: Dung sai điều chỉnh thời gian và lộ trình dưới 60 phút.
- **BR-045**: Quy định mốc thời gian vận hành thực tế và thuật toán Geofence 500m.

### Database Mapping
- `Transport`: `transport_id`, `actual_departure_at`, `actual_arrival_at`, `status = COMPLETED`.
- `TransportPlan`: `planned_start_at`, `planned_end_at`.
- `RoutePlanRoute`: `actual_departure_at`, `actual_arrival_at`, `route_id`, `driver_employee_id`.
- `IncidentReport`: `incident_report_id`, `category`, `occurred_at`.
- `HandoverRecord`: `completed_at` (dùng làm fallback cho actual_arrival_at).

### Dependencies
- **Services**: BI & Analytics Engine, Transport Service, GPS Tracking Service.
- **UC-49**: Xem tiến độ hành trình (nguồn tracking).
- **UC-62**: Xử lý biên bản bàn giao (nguồn chốt hoàn tất).

---

## Non-Functional
- **Dashboard Performance**: Thời gian kết xuất biểu đồ và số liệu tổng hợp trong phạm vi 1 năm không quá 2 giây.
- **Exporting**: Hỗ trợ xuất file Excel định dạng chuẩn `.xlsx` và báo cáo PDF trình bày chuyên nghiệp.

---

## Out of Scope
- Dự báo thời gian trễ bằng học máy / Trí tuệ nhân tạo (AI Predictive Analytics nằm ngoài phạm vi theo `overall.md`).
