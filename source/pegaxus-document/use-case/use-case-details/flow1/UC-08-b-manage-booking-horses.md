# UC-08-b: Quản lý ngựa tham gia và yêu cầu đặc biệt của chuyến vận chuyển (Manage Booking Racehorses & Special Requirements)

## Metadata

- **Story**: Là Khách hàng (Chủ sở hữu hoặc đại diện CLB Đua ngựa), tôi muốn chọn ngựa từ danh sách ngựa đã lưu của mình để thêm vào một chuyến vận chuyển và thiết lập các yêu cầu chăm sóc/vận tải đặc biệt cho từng cá thể hoặc toàn chuyến để đơn vị logistics chuẩn bị phù hợp.
- **Context**: UC-08-b thuộc quá trình xử lý yêu cầu vận chuyển (Booking). Thay vì phải nhập lại toàn bộ hồ sơ ngựa, khách hàng sẽ chọn trực tiếp các chiến mã từ kho dữ liệu cá nhân (từ UC-08-a). Sau đó, khách hàng thiết lập các yêu cầu đặc biệt (như chế độ ăn, nhiệt độ, cách ly) cho từng con ngựa trong khuôn khổ của chuyến đi này.
- **Sprint**: 1
- **Priority**: Must
- **Status**: Todo
- **Creator**: HoangNT20
- **Assignee**:
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Khách hàng đã đăng nhập thành công với vai trò `CUSTOMER`.
- Khách hàng đã tạo Yêu cầu vận chuyển đang ở trạng thái "Chờ duyệt" (`PENDING`).
- Khách hàng có sẵn ít nhất 1 hồ sơ ngựa trong danh sách ngựa sở hữu (My Horses).

### Trigger

- Khách hàng chọn một yêu cầu vận chuyển (Booking) ở trạng thái `PENDING` và nhấp nút "Manage Racehorses" hoặc "Add Racehorses to Booking".

## Flow

### Main Flow: Thêm ngựa vào chuyến vận chuyển và Yêu cầu đặc biệt

1. Khách hàng truy cập trang chi tiết/chỉnh sửa của yêu cầu vận chuyển `REQ-YYYYMMDD-XXXX`.
2. Hệ thống hiển thị danh sách ngựa đã được chọn cho chuyến vận chuyển này (nếu có) cùng tổng số lượng `total_racehorses`.
3. Khách hàng nhấp nút "Select Racehorses".
4. Hệ thống hiển thị popup/danh sách các con ngựa mà khách hàng đang sở hữu (lấy từ dữ liệu UC-08-a). Các con ngựa đã được chọn trước đó trong chuyến đi này sẽ được làm mờ (disabled) hoặc đánh dấu đã chọn.
5. Khách hàng tick chọn một hoặc nhiều con ngựa và nhấn "Add to Booking".
6. Hệ thống thêm các con ngựa vào danh sách của chuyến đi và cập nhật lại `total_racehorses`.
7. Đối với mỗi con ngựa vừa thêm, khách hàng có thể thiết lập **Yêu cầu đặc biệt cá thể (Special Requirements)** bằng cách nhấn vào biểu tượng Edit Requirement cạnh tên ngựa:
   - Special Diet (Chế độ ăn riêng)
   - Medication / Medical Notes (Thuốc men / Chú ý y tế)
   - Isolation Preference (Yêu cầu cách ly)
8. Khách hàng thiết lập **Yêu cầu đặc biệt cấp Chuyến vận chuyển (Trip-level Special Requirements)**:
   - Special Stall Type (Loại khoang/thùng xe chuyên dụng: padded, air-conditioned)
   - Dedicated Escort Required (Yêu cầu nhân viên Escort chăm sóc riêng: Có/Không)
   - Climate Control Preference (Yêu cầu duy trì dải nhiệt độ cabin)
9. Khách hàng nhấn "Save & Update Booking".
10. Hệ thống lưu toàn bộ danh sách ngựa tham gia và các yêu cầu đặc biệt vào CSDL, cập nhật đơn hàng và hiển thị thông báo "Booking racehorses and special requirements updated successfully."

### Alternative Flow

#### ALT-01: Gỡ ngựa khỏi chuyến vận chuyển

1. Tại bước 2 của Luồng chính, khách hàng nhấp biểu tượng "Remove" bên cạnh tên con ngựa trong danh sách của chuyến đi.
2. Hệ thống hiển thị hộp thoại xác nhận: "Are you sure you want to remove [Horse Name] from this booking?"
3. Khách hàng nhấn "Confirm".
4. Hệ thống gỡ con ngựa ra khỏi Yêu cầu vận chuyển (chỉ gỡ liên kết booking, không xóa hồ sơ ngựa) và cập nhật lại `total_racehorses = total_racehorses - 1`.

### Exception Flow

#### EXC-01: Thao tác khi Booking không còn ở trạng thái PENDING

1. Khách hàng cố gắng thêm/gỡ ngựa hoặc sửa yêu cầu đặc biệt khi Yêu cầu vận chuyển đã được Logistics Manager phê duyệt (`APPROVED`) hoặc từ chối (`REJECTED`).
2. Hệ thống vô hiệu hóa các nút chỉnh sửa/thêm/gỡ và hiển thị thông báo: "Cannot modify racehorse list for bookings that are already Approved or Rejected."

## Acceptance Criteria

### AC-001: Chọn ngựa từ danh sách sở hữu

- **Given**: Khách hàng đang chỉnh sửa Booking `REQ-0001` ở trạng thái `PENDING`. Khách hàng có 3 con ngựa trong danh sách sở hữu (A, B, C).
- **When**: Khách hàng nhấn "Select Racehorses" và chọn ngựa A, B.
- **Then**: Hệ thống thêm ngựa A, B vào Booking, tự cập nhật `total_racehorses = 2`.

### AC-002: Yêu cầu đặc biệt được ghi nhận chính xác

- **Given**: Khách hàng đã chọn ngựa A vào Booking.
- **When**: Khách hàng ghi chú Yêu cầu đặc biệt cá thể cho ngựa A là "Needs extra water" và yêu cầu toàn chuyến là "Dedicated Escort Required: Yes". Lưu Booking.
- **Then**: Hệ thống lưu trữ các ghi chú này liên kết trực tiếp với Booking `REQ-0001` và ngựa A trong phạm vi chuyến đi.

### AC-003: Chặn thao tác khi Booking đã xử lý

- **Given**: Booking `REQ-0001` ở trạng thái `APPROVED`.
- **When**: Khách hàng xem danh sách ngựa của Booking này.
- **Then**: Giao diện chỉ đọc (Read-only), không có nút Thêm/Gỡ ngựa hay thay đổi yêu cầu đặc biệt.

## References

### TDDs
- TDD-002: Quản lý Yêu cầu Vận chuyển & Quy trình Phê duyệt (Transport Booking Management Architecture)

### Rules
- BR-020: Quy định Chỉnh sửa Thông tin Đơn hàng & Danh sách Ngựa

## Non-Functional
- **Usability**: Khách hàng phải có trải nghiệm mượt mà khi chọn nhiều ngựa cùng lúc (Bulk select).
