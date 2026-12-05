---
id: UC-17
links:
  depends_on:
    - ref: BR-003
      why: "Quyền thao tác theo vai trò người dùng"
    - ref: BR-004
      why: "Giao diện hoạt động trên Web responsive"
    - ref: BR-005
      why: "Phạm vi EU/UK và giao diện tiếng Anh"
    - ref: BR-024
      why: "Cách ly dữ liệu Booking theo Customer"
    - ref: BR-025
      why: "Ghi lịch sử trạng thái Booking bất biến"
    - ref: ENT-Booking
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: ENT-BookingStatusHistory
      why: "Lưu chuyển trạng thái yêu cầu vận chuyển"
    - ref: API-F1-YEU-CAU-VAN-CHUYEN
      why: "B11 xem lịch sử Booking"
---
# UC-17: Xem lịch sử thay đổi trạng thái (View Booking Status Change History)

## Metadata

- **Story**: Là Khách hàng (David Michael) hoặc Quản lý Điều hành Logistics (Trần Anh Tuấn), tôi muốn xem danh sách lịch sử tất cả các mốc thay đổi trạng thái của một yêu cầu vận chuyển để theo dõi diễn biến xử lý đơn hàng và đảm bảo tính minh bạch, khả năng truy vết dữ liệu.
- **Context**: UC-17 thuộc Flow 1 (Quản lý Tài khoản và Yêu cầu Vận chuyển). Mọi thao tác làm chuyển dịch trạng thái của một yêu cầu vận chuyển (chỉ các sự kiện đổi trạng thái: `SUBMIT` `null` $\rightarrow$ `PENDING`, `APPROVE` `PENDING` $\rightarrow$ `APPROVED`, `REJECT` `PENDING` $\rightarrow$ `REJECTED`, `CANCEL` `PENDING`/`APPROVED` $\rightarrow$ `CANCELLED`) đều được ghi nhận thành một bản ghi nhật ký bất biến trong `BookingStatusHistory`. Nhật ký lưu: `previousStatus`, `newStatus`, `changedAt` (UTC), `changedBy` (`accountId`, `fullName`, `role`), `reason`. Khách hàng (`CUSTOMER`) chỉ xem được lịch sử đơn của chính mình (truy cập đơn của người khác trả `404 BOOKING_NOT_FOUND` theo BR-024); Logistics Manager (`LOGISTICS_MANAGER`) xem được toàn bộ (`GET /api/v1/bookings/{bookingId}/histories`). Hệ thống vận hành trên Web responsive (BR-004) bằng Tiếng Anh (BR-005).
- **Sprint**: 1
- **Priority**: Should
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập thành công với vai trò `CUSTOMER` hoặc `LOGISTICS_MANAGER`.
- Yêu cầu vận chuyển tồn tại trên hệ thống và người dùng có quyền truy cập xem thông tin đơn hàng đó.

### Trigger

- Người dùng nhấp chọn nút hoặc tab "View Status History" hoặc "Audit Trail" trên giao diện Chi tiết yêu cầu vận chuyển (UC-14).

## Flow

### Main Flow

1. Người dùng đang ở màn hình Chi tiết yêu cầu vận chuyển `REQ-YYYYMMDD-XXXX` (UC-14).
2. Người dùng nhấp chọn nút "View Status History" hoặc chọn tab "Status History".
3. Hệ thống kiểm tra quyền truy cập lịch sử của người dùng phía server (RBAC - BR-003):
   - Khách hàng: Chỉ truy xuất lịch sử đơn hàng do chính mình tạo.
   - Logistics Manager: Được phép truy xuất lịch sử mọi đơn hàng.
4. Hệ thống truy vấn CSDL bảng Lịch sử trạng thái đơn hàng (`BookingStatusHistory`) tương ứng với mã yêu cầu.
5. Hệ thống truy vấn API `GET /api/v1/bookings/{bookingId}/histories` (sắp xếp theo thứ tự thời gian từ cũ đến mới `changed_at ASC`) và hiển thị giao diện Dòng thời gian tiến trình (`Status Timeline UI`):
   - **Loại sự kiện & Chuyển trạng thái (DB V10 `booking_history_type` & `booking_status`)**:
     - Mốc khởi tạo đơn (`SUBMIT`): `null` $\rightarrow$ `PENDING`.
     - Mốc phê duyệt (`APPROVE`): `PENDING` $\rightarrow$ `APPROVED`.
     - Mốc từ chối (`REJECT`): `PENDING` $\rightarrow$ `REJECTED` kèm lý do.
     - Mốc hủy đơn (`CANCEL`): `PENDING` (hoặc `APPROVED` bởi LM ở UC-12 ALT-02) $\rightarrow$ `CANCELLED` kèm lý do.
     *(Lưu ý chuẩn DB V10: `booking_history_type` chỉ gồm 4 giá trị `{ SUBMIT, APPROVE, REJECT, CANCEL }`; `booking_status` gồm 4 giá trị `{ PENDING, APPROVED, REJECTED, CANCELLED }`, tuyệt đối không có `DRAFT` hay bản ghi `PENDING -> PENDING`. Thao tác chỉnh sửa nội dung khi đang `PENDING` chỉ cập nhật trực tiếp `Booking.updated_at`; trạng thái hoàn tất chuyến đi nằm ở `Transport.status = COMPLETED`).*
   - **Changed By**: Người thao tác (`changed_by_account_id` liên kết họ tên & `role`).
   - **Timestamp**: Mốc ngày giờ UTC (`changed_at`, ISO 8601).
   - **Reason**: Lý do đi kèm (`BookingStatusHistory.reason`) khi từ chối hoặc hủy đơn hàng (`null` khi khởi tạo hoặc duyệt).
6. Người dùng xem chi tiết từng mốc lịch sử và có thể nhấp chọn "Close" để quay về màn hình Chi tiết yêu cầu.

### Alternative Flow

#### ALT-01: Hiển thị trong Hộp thoại Modal (Modal View)

1. Tại bước 2 của Luồng chính, người dùng nhấn "View Status History".
2. Hệ thống hiển thị một hộp thoại Modal đè lên trang chi tiết, liệt kê danh sách các mốc sự kiện lịch sử.
3. Người dùng xem xong nhấp nút "X" hoặc "Close" để đóng modal.

### Exception Flow

#### EXC-01: Chưa có bản ghi lịch sử chuyển trạng thái

1. Yêu cầu mới được khởi tạo và chưa trải qua bước chuyển đổi trạng thái nào khác ngoài trạng thái ban đầu.
2. Hệ thống hiển thị dòng thời gian chỉ chứa 1 mốc duy nhất là mốc khởi tạo đơn hàng (`Created as PENDING`).

#### EXC-02: Truy cập trái phép lịch sử của yêu cầu thuộc người dùng khác

1. Khách hàng cố gắng truy vấn `GET /api/v1/bookings/{bookingId}/histories` của một yêu cầu không thuộc sở hữu của mình.
2. Hệ thống kiểm tra quyền sở hữu phía server, từ chối truy xuất và trả về lỗi HTTP **`404 NOT_FOUND`** (`BOOKING_NOT_FOUND` — *"Booking not found"*) theo quy định cách ly dữ liệu BR-024.

## Acceptance Criteria

### AC-001: Hiển thị đầy đủ dòng thời gian thay đổi trạng thái đơn hàng

- **Given**: Đơn hàng `REQ-20260915-0001` đã trải qua các bước: Khởi tạo bởi Customer $\rightarrow$ Phê duyệt bởi Manager.
- **When**: Người dùng nhấp nút "View Status History".
- **Then**: Hệ thống hiển thị chính xác 2 mốc thời gian: (1) Created as PENDING by David Michael (Customer) lúc 10:00, (2) Approved by Trần Anh Tuấn (Logistics Manager) lúc 10:30 với nhãn trạng thái và thời gian chuẩn xác.

### AC-002: Minh bạch lý do hủy hoặc từ chối đơn hàng trong nhật ký

- **Given**: Đơn hàng `REQ-20260915-0004` bị từ chối bởi Manager với lý do "Route out of coverage area".
- **When**: Khách hàng mở xem Status History.
- **Then**: Mốc chuyển trạng thái `PENDING` $\rightarrow$ `REJECTED` hiển thị rõ ràng nội dung lý do "Route out of coverage area" và thời điểm từ chối.

### AC-003: Nhật ký ở chế độ chỉ đọc, không thể chỉnh sửa hoặc xóa (Immutable Audit Trail)

- **Given**: Người dùng ở giao diện Status History.
- **When**: Kiểm tra các tính năng trên màn hình.
- **Then**: Mọi dữ liệu lịch sử hiển thị ở dạng chỉ đọc (Read-only), không có bất kỳ nút hay tính năng nào cho phép chỉnh sửa hoặc xóa bản ghi lịch sử.

## References

### TDDs

- TDD-002: Quản lý Yêu cầu Vận chuyển & Quy trình Phê duyệt (Transport Booking Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (EU + UK `GB` & English Only)
- BR-024: Quy định Cách ly Dữ liệu Khách hàng (`404 BOOKING_NOT_FOUND`)
- BR-025: Quy định Nhật ký Lịch sử Trạng thái & Tính Bất biến (`BookingStatusHistory`)

### Dependencies

- Entity Lịch sử Trạng thái Đơn hàng (`BookingStatusHistory` theo chuẩn DB V9)

## Non-Functional

- Security: Bản ghi lịch sử là bất biến (Immutable), không cho phép thao tác UPDATE/DELETE từ giao diện hoặc API thường.
- Compatibility: Hiển thị giao diện Timeline đẹp mắt và co giãn mượt mà trên ứng dụng Web responsive.

## Out of Scope

- Chỉnh sửa hoặc xóa các mốc bản ghi lịch sử đã ghi nhận trong quá khứ.
