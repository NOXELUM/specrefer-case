---
id: UC-15
links:
  depends_on:
    - ref: BR-003
      why: "Quyền thao tác theo vai trò người dùng"
    - ref: BR-004
      why: "Giao diện hoạt động trên Web responsive"
    - ref: BR-005
      why: "Phạm vi EU/UK và giao diện tiếng Anh"
    - ref: BR-022
      why: "Điều kiện phê duyệt Booking"
    - ref: BR-025
      why: "Ghi lịch sử trạng thái Booking bất biến"
    - ref: BR-044
      why: "Transport và TransportPlan sau duyệt Booking"
    - ref: BR-BOOKING-02
      why: "Giới hạn một đến chín ngựa mỗi Booking"
    - ref: ENT-Booking
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: ENT-BookingStatusHistory
      why: "Lưu chuyển trạng thái yêu cầu vận chuyển"
    - ref: ENT-Transport
      why: "Trạng thái chuyến sau duyệt Booking"
    - ref: API-F1-YEU-CAU-VAN-CHUYEN
      why: "B9 phê duyệt Booking"
---
# UC-15: Phê duyệt yêu cầu vận chuyển (Approve Transport Booking)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Trần Anh Tuấn), tôi muốn kiểm tra tính khả thi và phê duyệt một yêu cầu vận chuyển ở trạng thái `PENDING` sang `APPROVED` để khởi tạo bản ghi Chuyến vận chuyển (`Transport` trạng thái `CREATED`), làm tiền đề cho tôi lập Kế hoạch tổng quát (`TransportPlan` - UC-44), lập Báo giá/Đặt cọc (Flow 1) và phân công TS/RC (UC-46) triển khai Flow 2 & Flow 3.
- **Context**: UC-15 thuộc Flow 1 (Quản lý Tài khoản và Yêu cầu Vận chuyển). Chỉ `LOGISTICS_MANAGER` mới có quyền phê duyệt yêu cầu (BR-003). Khi phê duyệt (`POST /api/v1/bookings/{bookingId}/approve` - không cần request body), hệ thống kiểm tra trạng thái phải là `PENDING` và số ngựa từ `1` đến `9` (`1 <= total_racehorses <= 9`), chuyển trạng thái Booking sang `APPROVED`, lưu `approved_at`, `assigned_employee_id = Manager ID`, ghi nhận 1 dòng lịch sử `APPROVE`, và **chỉ tự động tạo bản ghi `Transport` ở trạng thái `CREATED`** (`TR-YYYYMMDD-XXXX`, quan hệ 1-1 với Booking theo BR-044). `TransportPlan`, `ComplianceDossier` và `QUOTATION` **không** tự động sinh tại bước này: sau khi duyệt, LM chủ động tạo `TransportPlan` (`DRAFT`, UC-44) và tạo Báo giá/Hóa đơn cọc (UC-18); khi Khách hàng thanh toán cọc (`DEPOSIT PAID`), `TransportPlan` chuyển `APPROVED` mở quyền phân công Đợt 1 cho TS & RC (UC-46) bắt đầu Flow 2 & Flow 3.
- **Sprint**: 1
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập thành công với vai trò `LOGISTICS_MANAGER`.
- Yêu cầu vận chuyển tồn tại trên hệ thống và đang ở trạng thái "Chờ duyệt" (`PENDING`).
- Đơn hàng đã có đầy đủ thông tin điểm đi, điểm đến, ngày khởi hành và có từ **1 đến 9 con ngựa đua** trong danh sách (`1 <= total_racehorses <= 9`).

### Trigger

- Logistics Manager nhấp chọn nút "Approve Booking" trên màn hình Chi tiết yêu cầu (UC-14) hoặc Danh sách yêu cầu (UC-13).

## Flow

### Main Flow

1. Logistics Manager xem thông tin chi tiết của yêu cầu vận chuyển `REQ-YYYYMMDD-XXXX` ở trạng thái `PENDING`.
2. Manager kiểm tra các điều kiện vận tải (tuyến đường trong phạm vi 27 nước EU + UK `GB`, ngày khởi hành, số lượng ngựa `1–9`, các yêu cầu chăm sóc đặc biệt).
3. Manager nhấp chọn nút **"Approve Booking"**.
4. Hệ thống hiển thị hộp thoại xác nhận phê duyệt (`Approval Confirmation Modal`) bao gồm:
   - Mã yêu cầu (`REQ-YYYYMMDD-XXXX`) & Tên khách hàng
   - Tổng số lượng ngựa & Tuyến đường
   - Nút **"Confirm Approval"** và **"Cancel"** *(không cần nhập body/ghi chú phê duyệt theo contract B9)*.
5. Manager nhấn chọn **"Confirm Approval"** (`POST /api/v1/bookings/{bookingId}/approve`).
6. Hệ thống kiểm tra điều kiện phía server:
   - Vai trò người thao tác là `LOGISTICS_MANAGER` (người khác trả `403 FORBIDDEN`).
   - Booking tồn tại (`404 BOOKING_NOT_FOUND`).
   - Trạng thái đơn hàng tại thời điểm lưu vẫn là `PENDING` (`409 INVALID_BOOKING_STATUS`).
   - Đơn hàng chứa ít nhất 1 con ngựa (`total_racehorses >= 1`, tối đa 9; nếu bằng 0 trả `422 BOOKING_HAS_NO_HORSE`).
7. Hệ thống cập nhật `Booking.status = APPROVED`.
8. Hệ thống lưu mốc `approved_at = UTC NOW`, gán `assigned_employee_id = Manager ID` và ghi 1 bản ghi `APPROVE` (`PENDING` $\rightarrow$ `APPROVED`) vào `BookingStatusHistory` (UC-17).
9. Hệ thống phát thông báo (Notification/Email) tới Khách hàng: *"Your transport booking REQ-YYYYMMDD-XXXX has been Approved."*
10. Hệ thống **tự động khởi tạo duy nhất thực thể Chuyến vận chuyển (`Transport`, trạng thái `CREATED`, mã `TR-YYYYMMDD-XXXX`)** gắn 1-1 với Booking và trả thông tin `transport` về trong response `200 OK` (BR-044). *(Bước tiếp theo sau UC-15: LM chủ động tạo `TransportPlan` ở UC-44 và lập Báo giá/Cọc ở UC-18; khi Khách hàng thanh toán cọc `DEPOSIT PAID` tại UC-21, `TransportPlan` chuyển `APPROVED` và LM phân công Đợt 1 TS + RC tại UC-46 để bắt đầu Flow 2 và Flow 3).*
11. Hệ thống đóng hộp thoại, cập nhật giao diện chi tiết đơn hàng sang trạng thái `APPROVED` với nhãn màu xanh lá và hiển thị mã chuyến `TR-YYYYMMDD-XXXX` kèm nút tạo `TransportPlan` (UC-44).

### Alternative Flow

#### ALT-01: Phê duyệt nhanh từ danh sách (Quick Approve)

1. Tại màn hình Danh sách yêu cầu (UC-13), Manager nhấp chọn biểu tượng "Approve" tại dòng tương ứng với đơn hàng `PENDING`.
2. Hệ thống hiển thị hộp thoại xác nhận phê duyệt nhanh.
3. Manager nhấn "Confirm Approval" và hệ thống thực hiện từ bước 6 đến bước 11 của Luồng chính.

### Exception Flow

#### EXC-01: Yêu cầu chưa có ngựa đua nào trong danh sách

1. Tại bước 6 của Luồng chính, hệ thống kiểm tra và phát hiện đơn hàng có `total_racehorses == 0`.
2. Hệ thống từ chối phê duyệt và hiển thị thông báo lỗi: "Cannot approve a transport booking with no racehorses listed. Please request customer to add racehorses first."
3. Trạng thái đơn hàng vẫn giữ nguyên `PENDING`.

#### EXC-02: Đơn hàng đã bị Khách hàng hủy trong lúc Manager đang xem

1. Manager mở hộp thoại phê duyệt khi đơn hàng ở trạng thái `PENDING`. Đồng thời, Khách hàng thực hiện hủy đơn hàng (`PENDING` $\rightarrow$ `CANCELLED`).
2. Manager nhấn "Confirm Approval".
3. Hệ thống kiểm tra phía server và phát hiện trạng thái đã chuyển thành `CANCELLED`.
4. Hệ thống chặn phê duyệt và hiển thị thông báo: "This booking has been Canceled by the customer and cannot be approved."

## Acceptance Criteria

### AC-001: Phê duyệt thành công yêu cầu vận chuyển hợp lệ

- **Given**: Logistics Manager Trần Anh Tuấn ở màn hình phê duyệt đơn hàng `REQ-20260915-0001` ở trạng thái `PENDING` có 2 con ngựa đua.
- **When**: Ông Tuấn nhấn "Confirm Approval".
- **Then**: Hệ thống trả `200 OK`, chuyển trạng thái đơn hàng thành `APPROVED`, lưu `approved_at` và `assigned_employee_id`, tự động tạo `Transport` (`TR-YYYYMMDD-XXXX`, `status = CREATED`) — **chưa** tự tạo `TransportPlan` — gửi thông báo cho khách hàng và hiển thị nhãn màu xanh `APPROVED`.

### AC-002: Chặn người dùng không có vai trò Logistics Manager phê duyệt

- **Given**: Khách hàng David Michael truy cập API phê duyệt đơn hàng.
- **When**: Khách hàng gửi yêu cầu POST Approve.
- **Then**: Hệ thống trả về lỗi 403 Forbidden và từ chối cập nhật trạng thái.

### AC-003: Chặn phê duyệt đơn hàng không có ngựa

- **Given**: Đơn hàng `REQ-20260915-0009` ở trạng thái `PENDING` nhưng chưa có con ngựa nào trong danh sách.
- **When**: Manager nhấn "Confirm Approval".
- **Then**: Hệ thống báo lỗi "Cannot approve a transport booking with no racehorses listed." và không đổi trạng thái.

## References

### TDDs

- TDD-002: Quản lý Yêu cầu Vận chuyển & Quy trình Phê duyệt (Transport Booking Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (EU + UK `GB` & English Only)
- BR-022: Quy định Phê duyệt Yêu cầu Vận chuyển
- BR-044: Quy định Khởi tạo `Transport (CREATED)` & LM chủ động lập `TransportPlan` (TP1)

### Dependencies

- Thực thể Chuyến vận chuyển (`Transport`)
- Dịch vụ Thông báo Hệ thống (Notification & Email Service)

## Non-Functional

- Security: Phân quyền RBAC nghiêm ngặt (chỉ `LOGISTICS_MANAGER` được gọi API phê duyệt).
- Compatibility: Tương thích mượt mà trên giao diện Web responsive.

## Out of Scope

- Phân công cụ thể tài xế, xe chở hoặc lịch trình chi tiết (do Coordinator và Manager thực hiện ở Flow 3).
