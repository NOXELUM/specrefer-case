---
id: UC-12
links:
  depends_on:
    - ref: BR-003
      why: "Quyền thao tác theo vai trò người dùng"
    - ref: BR-004
      why: "Giao diện hoạt động trên Web responsive"
    - ref: BR-005
      why: "Phạm vi EU/UK và giao diện tiếng Anh"
    - ref: BR-021
      why: "Điều kiện Customer được hủy Booking"
    - ref: BR-025
      why: "Ghi lịch sử trạng thái Booking bất biến"
    - ref: BR-078
      why: "Lan truyền hủy Booking sang thực thể liên quan"
    - ref: ENT-Booking
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: ENT-BookingStatusHistory
      why: "Lưu chuyển trạng thái yêu cầu vận chuyển"
    - ref: ENT-Transport
      why: "Trạng thái chuyến sau duyệt Booking"
    - ref: ENT-TransportPlan
      why: "Trạng thái kế hoạch khi hủy hoặc trả cọc"
    - ref: ENT-Invoice
      why: "Loại, trạng thái và tổng tiền hóa đơn"
    - ref: API-F1-YEU-CAU-VAN-CHUYEN
      why: "B6/B12 hủy Booking"
---
# UC-12: Hủy yêu cầu vận chuyển (Cancel Transport Booking)

## Metadata

- **Story**: 
  - Là Khách hàng (David Michael - Chủ sở hữu hoặc đại diện CLB Đua ngựa), tôi muốn chủ động hủy bỏ một yêu cầu vận chuyển khi đơn hàng chưa được xử lý (`PENDING`) và phải cung cấp lý do hủy để hệ thống lưu lịch sử và ngừng tiến trình xử lý đơn hàng.
  - Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn tiếp nhận yêu cầu đàm phán hủy chuyến từ khách hàng (qua hotline hỗ trợ CS) đối với đơn hàng đã duyệt (`APPROVED`) và thực hiện hủy chuyến đồng bộ theo thác (Cascade Cancellation) trước khi xe lăn bánh, giải phóng tài nguyên xe và đóng các thủ tục liên quan.
- **Context**: UC-12 thuộc Flow 1 (Quản lý Tài khoản và Yêu cầu Vận chuyển).
  - **Khách hàng hủy trực tiếp**: Chỉ áp dụng khi yêu cầu vận chuyển đang ở trạng thái "Chờ duyệt" (`PENDING`).
  - **Logistics Manager hủy theo đàm phán/hotline (B12 - Cascade Cancellation)**: Áp dụng khi yêu cầu vận chuyển đã ở trạng thái "Đã duyệt" (`APPROVED`) nhưng chuyến vận chuyển (`Transport`) **chưa khởi hành** (chưa ở trạng thái `IN_TRANSIT` hoặc `COMPLETED`). Khi LM thực hiện hủy (`PATCH /api/v1/bookings/{bookingId}/negotiated-status`), hệ thống tự động đóng toàn bộ theo thác (cascade) trong cùng 1 database transaction:
    - `Booking` chuyển `CANCELLED` (ghi `cancelled_at`, `cancellation_reason`).
    - `Transport` chuyển `CANCELLED`.
    - `ComplianceDossier` (`MAIN` và `EXTRA` nếu đã khởi tạo) chuyển `CLOSED` và khóa ghi vĩnh viễn qua cơ chế write guard (không xóa mềm `DossierRequirement`).
    - `DocumentRequest` đang `OPEN` chuyển `CANCELLED`.
    - `TransportPlan` chuyển `CANCELLED`.
    - `RoutePlan` chưa hoàn tất chuyển `CANCELLED` (ghi chú lý do vào `routeNote`).
    - Biên bản bàn giao `PLANNED` / `IN_PROGRESS` chuyển `CANCELLED`.
    - Hóa đơn `DRAFT` / `ISSUED` / `OVERDUE` chưa thanh toán chuyển `CANCELLED`.
    - Xe đang `ASSIGNED` được giải phóng về `AVAILABLE` (nếu không còn kế hoạch khác giữ xe).
    - **Quy tắc tài chính**: Tiền cọc/hóa đơn đã thanh toán (`PAID`, `PARTIALLY_PAID`) giữ nguyên, không hoàn lại. Nếu chuyến đã khởi hành, hệ thống từ chối hủy và yêu cầu xử lý bằng tuyến quay đầu `RETURN`.
- **Sprint**: 1
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập với vai trò hợp lệ: `CUSTOMER` (đối với đơn `PENDING`) hoặc `LOGISTICS_MANAGER` (đối với đơn `APPROVED`).
- Yêu cầu vận chuyển ở trạng thái `PENDING` (nếu Customer hủy) hoặc `APPROVED` (nếu LM hủy).
- Nếu LM hủy: Chuyến `Transport` tương ứng chưa ở trạng thái `IN_TRANSIT` hoặc `COMPLETED`.

### Trigger

- Khách hàng nhấp chọn nút "Cancel Booking" trên giao diện Danh sách yêu cầu hoặc Chi tiết yêu cầu.

## Flow

### Main Flow

1. Khách hàng truy cập trang Chi tiết hoặc Danh sách yêu cầu vận chuyển.
2. Khách hàng nhấp chọn nút "Cancel Booking" tại yêu cầu đang ở trạng thái `PENDING`.
3. Hệ thống hiển thị hộp thoại xác nhận hủy yêu cầu (Cancel Booking Confirmation Modal) bao gồm:
   - Thông tin tóm tắt mã yêu cầu (`REQ-YYYYMMDD-XXXX`)
   - Ô nhập lý do hủy: Cancellation Reason (Trường bắt buộc - textarea)
   - Nút "Confirm Cancel" và nút "Keep Booking"
4. Khách hàng nhập chi tiết lý do hủy (ví dụ: "Event postponed by race organizer").
5. Khách hàng nhấp nút "Confirm Cancel".
6. Hệ thống kiểm tra dữ liệu:
   - Ô lý do hủy không được để trống (tối thiểu 10 ký tự).
   - Kiểm tra trạng thái yêu cầu phía server vẫn ở trạng thái `PENDING`.
7. Hệ thống cập nhật trạng thái yêu cầu sang `CANCELLED` (Đã hủy).
8. Hệ thống lưu lý do hủy, mốc thời gian hủy (`cancelled_at`) và định danh người thực hiện (`cancelled_by = Customer ID`) vào cơ sở dữ liệu và nhật ký lịch sử trạng thái (UC-17).
9. Hệ thống gửi thông báo xác nhận hủy thành công cho khách hàng: "Transport booking REQ-YYYYMMDD-XXXX has been canceled."
10. Hệ thống cập nhật giao diện, chuyển nút thao tác về chế độ xem và đánh nhãn trạng thái màu đỏ `CANCELLED`.

### Alternative Flow

#### ALT-01: Khách hàng đổi ý không hủy

1. Tại bước 4 của Luồng chính, khách hàng nhấp chọn nút "Keep Booking" hoặc đóng hộp thoại xác nhận.
2. Hệ thống đóng hộp thoại, giữ nguyên trạng thái `PENDING` của yêu cầu và không lưu bất kỳ thay đổi nào.

#### ALT-02: Logistics Manager hủy Booking đã duyệt theo đàm phán / hotline (B12 - Cascade Cancellation)

1. Khách hàng liên hệ hotline CS yêu cầu hủy chuyến đã được duyệt do lịch đua bị hoãn bất khả kháng.
2. Logistics Manager truy cập trang Chi tiết Booking đã `APPROVED`.
3. LM chọn nút **"Hủy Đơn Đã Duyệt (Đàm phán)"** (Negotiated Cancellation).
4. Hệ thống hiển thị hộp thoại xác nhận hủy đàm phán:
   - Thông tin mã Booking, chuyến Transport liên kết, trạng thái hiện tại (`APPROVED`).
   - Cảnh báo cascade: *"Hành động này sẽ tự động hủy toàn bộ Kế hoạch vận chuyển, Kế hoạch lộ trình, Đóng hồ sơ pháp lý, Hủy các hóa đơn chưa trả và giải phóng phương tiện về trạng thái Sẵn sàng. Tiền đã thanh toán sẽ không được hoàn lại."*
   - Ô nhập bắt buộc: Lý do hủy đàm phán (Cancellation Reason, tối thiểu 10 ký tự, tối đa 2000 ký tự).
5. LM nhập lý do hủy và nhấn nút **"Xác Nhận Hủy Chuyến"**.
6. Hệ thống thực hiện kiểm tra:
   - Quyền hạn người gọi là `LOGISTICS_MANAGER`.
   - Chuyến `Transport` chưa khởi hành (không ở trạng thái `IN_TRANSIT` hoặc `COMPLETED`).
7. Hệ thống thực hiện Cascade Cancellation trong 1 transaction duy nhất (`PATCH /api/v1/bookings/{bookingId}/negotiated-status` với `{ "status": "CANCELLED", "reason": "..." }`):
   - `Booking` và `Transport` $\rightarrow$ `CANCELLED`.
   - `ComplianceDossier` (nếu đã khởi tạo) $\rightarrow$ `CLOSED` (khóa ghi vĩnh viễn, không xóa mềm `DossierRequirement`), `DocumentRequest` đang `OPEN` $\rightarrow$ `CANCELLED`.
   - `TransportPlan` và `RoutePlan` chưa hoàn thành $\rightarrow$ `CANCELLED`.
   - Các biên bản bàn giao `PLANNED` / `IN_PROGRESS` $\rightarrow$ `CANCELLED`.
   - Hóa đơn `DRAFT` / `ISSUED` / `OVERDUE` chưa thanh toán $\rightarrow$ `CANCELLED`.
   - Phương tiện đang `ASSIGNED` $\rightarrow$ `AVAILABLE` (nếu không còn kế hoạch khác giữ xe).
8. Hệ thống gửi thông báo/email mức `HIGH` cho Khách hàng và Transport Specialist; gửi thông báo ứng dụng cho RC, Tài xế, Hộ tống được phân công.
9. Giao diện cập nhật nhãn `CANCELLED` trên toàn bộ các màn hình liên quan.

### Exception Flow

#### EXC-01: Để trống hoặc nhập quá ngắn lý do hủy

1. Tại bước 5 của Luồng chính, khách hàng để trống ô Cancellation Reason hoặc nhập ít hơn 10 ký tự.
2. Hệ thống hiển thị cảnh báo ngay dưới ô nhập: "Please provide a detailed reason for cancellation (minimum 10 characters)."
3. Hộp thoại xác nhận vẫn mở và nút "Confirm Cancel" bị vô hiệu hóa cho đến khi nhập đủ độ dài quy định.

#### EXC-02: Yêu cầu đã được phê duyệt trong lúc khách hàng đang mở hộp thoại hủy

1. Khách hàng mở hộp thoại hủy khi đơn hàng ở trạng thái `PENDING`. Đồng thời, Logistics Manager thực hiện phê duyệt đơn hàng trên hệ thống sang `APPROVED`.
2. Khách hàng nhấn "Confirm Cancel".
3. Hệ thống kiểm tra phía server và phát hiện trạng thái đã chuyển thành `APPROVED`.
4. Hệ thống từ chối thao tác hủy và hiển thị thông báo lỗi: "This booking has already been Approved by Logistics Manager. Direct cancellation is no longer permitted. Please contact support."

## Acceptance Criteria

### AC-001: Hủy yêu cầu thành công với lý do hợp lệ

- **Given**: Khách hàng đang ở hộp thoại hủy cho yêu cầu `REQ-20260915-0003` ở trạng thái `PENDING`.
- **When**: Khách hàng nhập lý do "Race event in Berlin canceled due to bad weather" (trên 10 ký tự) và nhấn "Confirm Cancel".
- **Then**: Hệ thống chuyển trạng thái yêu cầu thành `CANCELLED`, lưu mốc thời gian và lý do hủy, hiển thị thông báo "Transport booking has been canceled."

### AC-002: Chặn hủy khi không nhập lý do

- **Given**: Khách hàng mở hộp thoại hủy yêu cầu.
- **When**: Khách hàng để trống ô Cancellation Reason và nhấn "Confirm Cancel".
- **Then**: Hệ thống báo lỗi "Please provide a detailed reason for cancellation (minimum 10 characters)" và không chuyển trạng thái đơn hàng.

### AC-003: Chặn hủy đơn hàng đã duyệt

- **Given**: Đơn hàng `REQ-20260915-0003` đã chuyển sang trạng thái `APPROVED`.
- **When**: Khách hàng gửi lệnh hủy đơn.
- **Then**: Hệ thống từ chối hủy và báo lỗi "This booking has already been Approved by Logistics Manager. Direct cancellation is no longer permitted."

## References

### TDDs

- TDD-002: Quản lý Yêu cầu Vận chuyển & Quy trình Phê duyệt (Transport Booking Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (EU + UK `GB` & English Only)
- BR-021: Quy định Hủy Yêu cầu Vận chuyển từ Khách hàng
- BR-025: Quy định Nhật ký Lịch sử Trạng thái (BookingStatusHistory)
- BR-078: Quy định Lan Truyền Hủy Toàn Diện Khi Booking Bị Hủy (Cascade Cancellation Propagation Policy)

### Dependencies

- Hệ thống Lịch sử Trạng thái Yêu cầu (Booking Status Log Entity)
- Tài liệu đặc tả Cascade Cancellation (`BOOKING_CANCELLATION_CASCADE.md`)

## Non-Functional

- Security: Đảm bảo khách hàng chỉ hủy được yêu cầu do chính mình sở hữu (truy cập đơn của người khác trả `404 BOOKING_NOT_FOUND`); chỉ `LOGISTICS_MANAGER` được thực hiện hủy đàm phán đơn `APPROVED`. Không cho phép khôi phục yêu cầu đã hủy (`CANCELLED` là trạng thái kết thúc luồng).
- Compatibility: Hoạt động mượt mà trên ứng dụng Web responsive.

## Out of Scope

- Hủy các chuyến xe đang di chuyển trên đường (`IN_TRANSIT`) — bắt buộc phải sử dụng quy trình Lộ trình Quay đầu khẩn cấp (`RETURN`) tại UC-58/UC-59.
- Hoàn tiền dịch vụ (quy định không hoàn tiền đặt cọc và các hóa đơn đã thanh toán `PAID`/`PARTIALLY_PAID` khi hủy theo BR-078 & `BOOKING_CANCELLATION_CASCADE.md`).
