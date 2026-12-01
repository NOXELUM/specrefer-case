# UC-65: Gửi thông báo hoàn tất tự động (Send Automated Completion Notifications)

## Metadata

- **Story**: Là Hệ thống (System), tôi muốn tự động gửi thông báo xác nhận hoàn tất hành trình vận chuyển ngựa đua an toàn kèm liên kết tải biên bản bàn giao điện tử e-POD qua Web Notification và Email tới Khách hàng và các bộ phận nội bộ liên quan (Quản lý Logistics, Điều phối viên đội xe, Chuyên viên pháp lý), ngay khi biên bản bàn giao cuối cùng được ký nhận thành công và chuyến vận chuyển chuyển sang trạng thái hoàn tất, để đảm bảo thông tin thông suốt, kích hoạt quy trình lập hóa đơn quyết toán cuối cùng, giải phóng phương tiện chuyên dụng và lưu trữ hồ sơ pháp lý.
- **Context**: UC-65 thuộc Flow 6 (Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị).
  - Hoàn tất một chuyến vận chuyển ngựa đua quốc tế là mốc nghiệp vụ mang tính bước ngoặt, kích hoạt đồng loạt nhiều quy trình hạ nguồn (Downstream Business Workflows).
  - **Điều kiện kích hoạt sự kiện hoàn tất**:
    - Biên bản bàn giao trả ngựa cuối cùng (`HandoverRecord` có `handover_type = DELIVERY`) chuyển trạng thái sang **`COMPLETED`** (đã có đầy đủ chữ ký số xác thực hai bên theo UC-62).
    - Chuyến vận chuyển (`Transport`) chuyển trạng thái sang **`COMPLETED`**, ghi nhận mốc thời gian kết thúc thực tế `actual_arrival_at` (theo tín hiệu Geofence 500m hoặc fallback qua e-POD cuối cùng theo BR-045).
    - Kế hoạch vận chuyển tổng thể (`TransportPlan`) chuyển trạng thái sang `COMPLETED`.
  - Cấu trúc cơ sở dữ liệu DB v9:
    - Bảng **`Notification`**: Bản ghi thông báo chung theo chuyến vận chuyển (`transport_id`).
    - Bảng **`AccountNotification`**: Danh sách người nhận đích danh với trạng thái chuyển phát (`recipient_status: PENDING -> DELIVERED -> READ`).
  - **Ma trận người nhận và hiệu ứng nghiệp vụ tự động**:
    - **1. Khách hàng (`Customer`)**: Nhận thư chúc mừng bàn giao an toàn, liên kết tải file biên bản bàn giao điện tử (e-POD) định dạng PDF có đóng dấu thời gian, và thông báo chuẩn bị tiếp nhận hóa đơn quyết toán `FINAL` (kết hợp lưu ý thời hạn khiếu nại 24h theo BR-037).
    - **2. Quản lý Logistics (`Logistics Manager`)**: Nhận cảnh báo chuyến đã hoàn tất để kích hoạt tổng hợp tài chính thực tế (UC-66) và lập hóa đơn quyết toán cuối cùng `FINAL` (UC-67 theo BR-054, BR-055).
    - **3. Điều phối viên Đội xe & Lộ trình (`Fleet & Route Coordinator`)**: Hệ thống tự động chuyển trạng thái của phương tiện chuyên dụng (`Vehicle.status`) từ **`IN_USE`** về **`AVAILABLE`** (Sẵn sàng) để tái phân công cho các chuyến vận chuyển tiếp theo.
    - **4. Chuyên viên Thủ tục & Kiểm dịch (`Transport Specialist`)**: Nhận thông báo để tiến hành đóng và lưu trữ bộ hồ sơ pháp lý chuyến đi (`ComplianceDossier.status = CLOSED`).
  - **Quy chuẩn phương thức truyền thông theo `overall.md`**: Hệ thống truyền tải qua 2 kênh duy nhất: **Web Notification thời gian thực** (WebSocket) và **Thư điện tử (Email)**. Hệ thống không sử dụng tin nhắn SMS hay cuộc gọi tự động.
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: HoangNT20
- **Assignee**:
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Chuyến vận chuyển (`Transport`) đang ở trạng thái `IN_TRANSIT`.
2. Biên bản bàn giao trả ngựa cuối cùng (`HandoverRecord` loại `DELIVERY`) được các bên ký nhận đầy đủ và chuyển trạng thái sang `COMPLETED`.
3. Mốc thời gian kết thúc thực tế `actual_arrival_at` đã được ghi nhận hợp lệ.

### Trigger

Sự kiện hoàn tất biên bản bàn giao cuối cùng (`HandoverCompletedEvent`) được phát ra từ hệ thống (sau bước hoàn thành của UC-62).

---

## Flow

### Main Flow: Hệ thống tự động phát thông báo hoàn tất chuyến đi

1. Sự kiện hoàn tất bàn giao cuối cùng được kích hoạt trên hệ thống Backend.
2. Hệ thống kiểm tra điều kiện toàn vẹn của chuyến vận chuyển:
   - Toàn bộ ngựa trong danh sách `BookingHorse` đã được bàn giao đầy đủ.
   - Không còn chặng nào đang ở trạng thái `IN_TRANSIT`.
3. Hệ thống thực hiện cập nhật trạng thái các thực thể trong Database Transaction:
   - Cập nhật `Transport.status = transport_status.COMPLETED`.
   - Cập nhật `TransportPlan.status = transport_plan_status.COMPLETED`.
   - Tự động giải phóng xe chuyên dụng: Tìm các bản ghi `RoutePlanRouteVehicle` của chuyến và cập nhật `Vehicle.status = vehicle_status.AVAILABLE` (nếu không có lịch bảo trì hoặc hỏng hóc).
4. Hệ thống khởi tạo bản ghi `Notification` cốt lõi:
   - Sinh mã `notification_id` (UUID).
   - `transport_id`: ID của chuyến vận chuyển vừa hoàn tất.
   - `notification_type`: `notification_type.TRANSPORT`.
   - `priority`: `notification_priority.NORMAL`.
   - `title`: `Chuyến vận chuyển [Mã chuyến] đã hoàn tất an toàn!`
   - `message`: `Toàn bộ [Số lượng] cá thể ngựa đua đã được bàn giao an toàn tại điểm đích. Biên bản e-POD đã sẵn sàng để tra cứu.`
   - `reference_type`: `'Transport'`, `reference_id`: `transport_id`.
   - `action_url`: `/transports/{transportId}/summary`.
   - `created_at`: `now()`.
5. Hệ thống xác định danh sách tài khoản thụ hưởng và tạo các bản ghi `AccountNotification`:
   - Gán cho `Customer` (chủ sở hữu Booking).
   - Gán cho `Logistics Manager` phụ trách.
   - Gán cho `Fleet & Route Coordinator` phụ trách lộ trình.
   - Gán cho `Transport Specialist` phụ trách hồ sơ.
   - Mặc định khởi tạo `status = recipient_status.DELIVERED`.
6. Hệ thống thực hiện truyền tải đa kênh:
   - **Kênh Web Notification thời gian thực**: Phát gói tin WebSocket tới tất cả các phiên làm việc đang online của những tài khoản trên.
   - **Kênh Thư điện tử (Email Service)**:
     - Gửi Email chúc mừng và bàn giao tới địa chỉ Email của `Customer`, đính kèm liên kết tải chứng từ điện tử e-POD có chữ ký số xác thực.
     - Gửi Email nội bộ tới `Logistics Manager` nhắc nhở lập hóa đơn quyết toán `FINAL`.
7. Hệ thống ghi nhận nhật ký hoàn tất quy trình thông báo tự động.

---

### Alternative Flows

#### ALT-01: Chuyến vận chuyển có phát sinh ghi nhận tổn thất tại mốc bàn giao
1. Tại mốc bàn giao cuối cùng, biên bản bàn giao có ghi chú vết trầy xước nhẹ của ngựa hoặc thiết bị hư hại.
2. Hệ thống:
   - Trong Email và thông báo gửi cho Customer: Bổ sung nhắc nhở hướng dẫn quyền mở phiếu khiếu nại bồi thường (UC-63) trong vòng 24 giờ theo quy định BR-037.
   - Trong thông báo gửi cho Logistics Manager: Đánh dấu cờ cảnh báo *"Biên bản bàn giao có ghi chú hiện trường, lưu ý rà soát trước khi lập hóa đơn quyết toán FINAL."*

#### ALT-02: Phương tiện chuyên dụng cần đưa vào bảo dưỡng sau chuyến đi
1. Trước đó phương tiện có ghi nhận sự cố hỏng lốp hoặc đến hạn bảo dưỡng định kỳ trên hệ thống.
2. Tại Bước 3, hệ thống kiểm tra lịch bảo trì: Thay vì chuyển `Vehicle.status` sang `AVAILABLE`, hệ thống tự động chuyển sang `vehicle_status.MAINTENANCE` và gửi thông báo nhắc lịch bảo dưỡng cho Điều phối viên đội xe.

---

### Exception Flows

#### EXC-01: Lỗi dịch vụ gửi Email bên thứ ba (SMTP / Cloud Mail Failure)
1. Dịch vụ gửi thư điện tử bị gián đoạn kết nối hoặc hết hạn mức gửi.
2. Hệ thống ghi nhận nhật ký lỗi gửi thư cho tác vụ nền, không làm gián đoạn Transaction cập nhật trạng thái chuyến đi.
3. Bản ghi `AccountNotification` trên Web vẫn được tạo và gửi thành công qua WebSocket.
4. Hệ thống đưa email bị lỗi vào hàng đợi gửi lại tự động (Retry Queue) với tối đa 3 lần thử lại.

---

## Acceptance Criteria

### AC-001: Tự động phát thông báo khi biên bản bàn giao cuối cùng COMPLETED
- **Given**: Chuyến vận chuyển đang chạy, tài xế và khách hàng vừa hoàn tất ký biên bản bàn giao cuối cùng.
- **When**: Biên bản bàn giao chuyển sang `COMPLETED` và `Transport.status` chuyển sang `COMPLETED`.
- **Then**:
  - Bản ghi `Notification` và các bản ghi `AccountNotification` được tạo tự động cho Khách hàng, Logistics Manager, Điều phối viên và Chuyên viên pháp lý.
  - Khách hàng nhận được Email xác nhận hoàn tất kèm đường dẫn tải e-POD.

### AC-002: Tự động giải phóng phương tiện chuyên dụng sang AVAILABLE (BR-043, BR-046)
- **Given**: Xe tải chở ngựa `Horse Truck` đang có trạng thái `IN_USE` trên chặng cuối.
- **When**: Hệ thống kích hoạt quy trình hoàn tất tự động.
- **Then**: Trạng thái của xe được tự động cập nhật về `Vehicle.status = AVAILABLE`, sẵn sàng cho đợt điều phối mới.

### AC-003: Không sử dụng các kênh viễn thông ngoài phạm vi (SMS / Push App)
- **Given**: Hệ thống xử lý danh sách kênh gửi thông báo.
- **When**: Thực hiện gửi thông báo hoàn tất.
- **Then**: Hệ thống chỉ gửi qua Web Notification và Email, không gửi tin nhắn SMS viễn thông (tuân thủ tài liệu đặc tả `overall.md`).

---

## References

### TDDs
- TDD-006: Kiến trúc Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị (Automation Event Engine)

### Rules
- **BR-037**: Quy định về mốc thời gian e-POD và thời hạn khiếu nại 24h.
- **BR-043**: Quy định đội xe chuyên dụng nội bộ (Horse Truck).
- **BR-045**: Mốc thời gian kết thúc thực tế `actual_arrival_at`.
- **BR-054, BR-055**: Kích hoạt điều kiện lập hóa đơn quyết toán FINAL duy nhất.

### Database Mapping
- `Transport`: `transport_id`, `status = COMPLETED`, `actual_arrival_at`.
- `TransportPlan`: `transport_plan_id`, `status = COMPLETED`.
- `Vehicle`: `vehicle_id`, `status` (`AVAILABLE / MAINTENANCE`).
- `HandoverRecord`: `handover_record_id`, `status = COMPLETED`, `handover_type = DELIVERY`.
- `Notification`: `notification_id`, `transport_id`, `notification_type = TRANSPORT`, `priority = NORMAL`.
- `AccountNotification`: `account_id`, `notification_id`, `status`.

### Dependencies
- **Services**: Event Dispatcher, Handover Service, Vehicle Management Service, Notification Engine, Email Service.
- **UC-62**: Xử lý biên bản bàn giao chặng hành trình (nguồn kích hoạt sự kiện).
- **UC-66**: Quản lý tổng hợp thu chi thực tế (hạ nguồn tiếp nhận).
- **UC-67**: Lập hóa đơn (Logistics Manager tiến hành lập hóa đơn FINAL).

---

## Non-Functional
- **Eventual Consistency**: Toàn bộ quá trình đổi trạng thái, sinh thông báo và đẩy WebSocket phải hoàn thành trong vòng dưới 2 giây sau khi ký e-POD.
- **Reliability**: Đảm bảo cơ chế At-least-once Delivery cho tác vụ gửi Email thông báo.

---

## Out of Scope
- Tự động xuất hóa đơn VAT điện tử kết nối với Tổng cục Thuế (hệ thống chỉ quản lý hóa đơn thương mại nội bộ).
- Gửi tin nhắn SMS viễn thông hay thông báo qua ứng dụng di động riêng.
