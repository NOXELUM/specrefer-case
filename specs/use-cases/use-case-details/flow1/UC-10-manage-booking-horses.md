---
id: UC-10
links:
  depends_on:
    - ref: BR-020
      why: "Chỉ sửa Booking và danh sách ngựa khi hợp lệ"
    - ref: BR-BOOKING-02
      why: "Giới hạn một đến chín ngựa mỗi Booking"
    - ref: ENT-Booking
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: ENT-BookingHorse
      why: "Liên kết ngựa với yêu cầu vận chuyển"
    - ref: ENT-Horse
      why: "Định danh và quyền sở hữu ngựa"
    - ref: API-F1-YEU-CAU-VAN-CHUYEN
      why: "B2/B3/B4 quản lý ngựa trong Booking"
---
# UC-10: Quản lý ngựa tham gia và yêu cầu đặc biệt của chuyến vận chuyển (Manage Booking Racehorses & Special Requirements)

## Metadata

- **Story**: Là Khách hàng (Chủ sở hữu hoặc đại diện CLB Đua ngựa), tôi muốn chọn ngựa từ danh sách ngựa đã lưu của mình để thêm vào một chuyến vận chuyển và thiết lập các yêu cầu chăm sóc/vận tải đặc biệt cho từng cá thể hoặc toàn chuyến để đơn vị logistics chuẩn bị phù hợp.
- **Context**: UC-10 thuộc quá trình xử lý yêu cầu vận chuyển (`Booking`). Thay vì nhập lại toàn bộ hồ sơ, khách hàng chọn trực tiếp các con ngựa từ kho cá nhân (`UC-09`) để gắn vào chuyến đi (**tối đa 9 con ngựa mỗi Booking**, không được trùng lặp cùng 1 con ngựa). Đối với từng con ngựa trong chuyến, khách hàng nhập ghi chú chăm sóc cá thể (`BookingHorse.special_handling_notes`); ở cấp toàn chuyến, khách hàng nhập yêu cầu đặc biệt chung (`Booking.special_requirements` — không tách trường `Dedicated Escort Required` vì Flow 3 luôn phân công cả Tài xế và Escort cho mọi chặng xe nội bộ). Toàn bộ chỉnh sửa ở trạng thái `PENDING` cập nhật trực tiếp bảng `Booking`/`BookingHorse`, bảo toàn trạng thái `PENDING` và **không** tạo bản ghi trong `BookingStatusHistory`.
- **Sprint**: 1
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Khách hàng đã đăng nhập thành công với vai trò `CUSTOMER`.
- Khách hàng đã tạo Yêu cầu vận chuyển đang ở trạng thái `PENDING`.
- Khách hàng có sẵn ít nhất 1 hồ sơ ngựa trong danh sách ngựa sở hữu (My Horses).

### Trigger

- Khách hàng chọn một yêu cầu vận chuyển (Booking) ở trạng thái `PENDING` và nhấp nút "Manage Racehorses" hoặc "Add Racehorses to Booking".

## Flow

### Main Flow: Thêm ngựa vào chuyến vận chuyển và Yêu cầu đặc biệt

1. Khách hàng truy cập trang chi tiết/chỉnh sửa của yêu cầu vận chuyển `REQ-YYYYMMDD-XXXX`.
2. Hệ thống hiển thị danh sách ngựa đã được chọn cho chuyến vận chuyển này (nếu có) cùng tổng số lượng `total_racehorses`.
3. Khách hàng nhấp nút "Select Racehorses".
4. Hệ thống hiển thị popup/danh sách các con ngựa mà khách hàng đang sở hữu (lấy từ dữ liệu UC-09). Các con ngựa đã được chọn trước đó trong chuyến đi này sẽ được làm mờ (disabled) hoặc đánh dấu đã chọn.
5. Khách hàng chọn một hoặc nhiều con ngựa (tổng `total_racehorses` sau khi thêm phải $\le 9$ con) và nhấn **"Add to Booking"** (`POST /api/v1/bookings/{bookingId}/horses` với `horseId`, `specialHandlingNotes`).
6. Hệ thống kiểm tra ngựa thuộc sở hữu khách hàng (`404 HORSE_NOT_FOUND`), chưa có trong Booking (`409 HORSE_ALREADY_IN_BOOKING`) và tổng số ngựa trong Booking $\le 9$, rồi thêm bản ghi `BookingHorse` và cập nhật lại `total_racehorses` (giữ nguyên `Booking.status = PENDING`, cập nhật `Booking.updated_at`).
7. Đối với từng con ngựa đã thêm, khách hàng có thể chỉnh sửa ghi chú chăm sóc riêng cá thể trong chuyến (`BookingHorse.special_handling_notes` - trường `text` tự do gồm chế độ ăn, thuốc men, lưu ý lên xe/cách ly...) qua `PATCH /api/v1/bookings/{bookingId}/horses/{horseId}`.
8. Ở cấp toàn chuyến đi, khách hàng có thể cập nhật **Yêu cầu đặc biệt chung của chuyến** (`Booking.special_requirements` - trường `text` tự do về loại khoang xe, điều hòa, bác sĩ thú y...) qua `PATCH /api/v1/bookings/{bookingId}` kèm `lastUpdatedAt`. *(Ghi chú: Hệ thống không dùng trường bật/tắt `Dedicated Escort Required` vì mọi chặng đường bộ nội bộ đều bắt buộc phân công cả Driver và Escort theo quy định Flow 3).*
9. Khách hàng nhấn lưu thay đổi.
10. Hệ thống lưu danh sách `BookingHorse`, `special_handling_notes`, `Booking.special_requirements`, cập nhật `Booking.updated_at` (không ghi thêm dòng `BookingStatusHistory` vì không đổi trạng thái - BR-020), và hiển thị thông báo thành công.

### Alternative Flow

#### ALT-01: Gỡ ngựa khỏi chuyến vận chuyển

1. Tại bước 2 của Luồng chính, khách hàng nhấp biểu tượng **"Remove"** bên cạnh tên con ngựa trong danh sách của chuyến đi.
2. Hệ thống hiển thị hộp thoại xác nhận: *"Are you sure you want to remove [Horse Name] from this booking?"*
3. Khách hàng nhấn **"Confirm"** (`DELETE /api/v1/bookings/{bookingId}/horses/{horseId}`).
4. Hệ thống xóa dòng `BookingHorse` (chỉ gỡ liên kết khỏi booking, giữ nguyên hồ sơ ngựa ở UC-09), cập nhật `total_racehorses = total_racehorses - 1` và `Booking.updated_at` (không sinh bản ghi `BookingStatusHistory`).

### Exception Flow

#### EXC-01: Thao tác khi Booking không còn ở trạng thái `PENDING`

1. Khách hàng cố gắng thêm/gỡ ngựa hoặc sửa ghi chú khi Yêu cầu vận chuyển không còn ở trạng thái `PENDING` (`APPROVED`, `REJECTED`, `CANCELLED`).
2. Hệ thống vô hiệu hóa các nút chỉnh sửa và API trả `409 INVALID_BOOKING_STATUS` (*"This action cannot be performed while the booking is in {statusName} status"*).

#### EXC-02: Chọn trùng ngựa hoặc vượt quá giới hạn 9 con ngựa mỗi Booking

1. Khách hàng chọn một con ngựa đã nằm trong Booking (`409 HORSE_ALREADY_IN_BOOKING`) hoặc cố gắng thêm con ngựa thứ 10 vào cùng 1 Booking (vượt giới hạn sức chứa 1–9 ngựa).
2. Hệ thống từ chối thêm ngựa và hiển thị thông báo lỗi tương ứng.

## Acceptance Criteria

### AC-001: Chọn ngựa từ danh sách sở hữu (tối đa 9 ngựa)

- **Given**: Khách hàng đang chỉnh sửa Booking `REQ-0001` ở trạng thái `PENDING`. Khách hàng có 3 con ngựa trong danh sách sở hữu (A, B, C).
- **When**: Khách hàng nhấn "Select Racehorses" và chọn ngựa A, B.
- **Then**: Hệ thống thêm ngựa A, B vào Booking (`BookingHorse`), tự cập nhật `total_racehorses = 2`, giữ nguyên trạng thái `PENDING` và không thêm dòng `BookingStatusHistory`.

### AC-002: Ghi chú cá thể (`special_handling_notes`) và yêu cầu toàn chuyến (`special_requirements`) được lưu chính xác

- **Given**: Khách hàng đã chọn ngựa A vào Booking `REQ-0001`.
- **When**: Khách hàng nhập `specialHandlingNotes` cho ngựa A là `"Needs extra water during transport"` và nhập `specialRequirements` toàn chuyến là `"Air-conditioned padded stall with temperature stability"`. Lưu Booking.
- **Then**: Hệ thống lưu trữ `BookingHorse.special_handling_notes` cho ngựa A và `Booking.special_requirements` cho Booking `REQ-0001`.

### AC-003: Chặn thao tác khi Booking đã xử lý (`APPROVED` / `REJECTED` / `CANCELLED`)

- **Given**: Booking `REQ-0001` ở trạng thái `APPROVED`.
- **When**: Khách hàng xem danh sách ngựa hoặc gọi API thêm/sửa/gỡ ngựa của Booking này.
- **Then**: Giao diện chỉ đọc (Read-only) và API trả `409 INVALID_BOOKING_STATUS`.

## References

### TDDs
- TDD-002: Quản lý Yêu cầu Vận chuyển & Quy trình Phê duyệt (Transport Booking Management Architecture)

### Rules
- BR-020: Quy định Chỉnh sửa Thông tin Đơn hàng & Danh sách Ngựa

## Non-Functional
- **Usability**: Khách hàng phải có trải nghiệm mượt mà khi chọn nhiều ngựa cùng lúc (Bulk select).
