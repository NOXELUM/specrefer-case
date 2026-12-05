---
id: UC-44
links:
  depends_on:
    - ref: API-F3-TRANSPORT-PLAN
      why: "API TP1: tạo Transport Plan"
    - ref: BR-016
      why: "Sinh mã plan_code TP"
    - ref: BR-075
      why: "Ràng buộc thời gian khởi hành dự kiến"
    - ref: BR-044
      why: "LM lập TransportPlan sau khi booking được duyệt"
  required_by:
    - ref: UC-46
      why: "TransportPlan APPROVED là điều kiện phân công đợt 1"
---
# UC-44: Tạo kế hoạch tổng quát (Create Overall Transport Plan)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Trần Anh Tuấn), tôi muốn tạo Kế hoạch Vận chuyển Tổng quát (`TransportPlan`) cho Booking đã được phê duyệt (`APPROVED`), thiết lập các mốc thời gian, địa điểm (`Location`) và thông số cơ bản cho chuyến đi.
- **Context**: UC-44 thuộc Flow 3. Ngay sau khi Booking chuyển sang trạng thái `APPROVED`, hệ thống sinh ra bản ghi Chuyến vận chuyển (`Transport`, status `CREATED`). Logistics Manager chủ động tạo `TransportPlan` tương ứng qua API TP1 (`POST /bookings/{bookingId}/transport-plans`) ở trạng thái `DRAFT`. Nghiệp vụ Báo giá (`Quotation`) được tách biệt hoàn toàn và không làm thay đổi trạng thái của `TransportPlan`. Sau khi Khách hàng thanh toán tiền cọc (`DEPOSIT PAID` trong Flow 1), `TransportPlan.status` chuyển từ `DRAFT` sang `APPROVED` (R15 Flow 1), mở quyền phân công nhân sự Đợt 1 (TS + RC) cho Manager.
- **Sprint**: 3
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

  - **Ràng buộc Thời gian Khởi hành Dự kiến (Planned Start Date Validation - BR-075)**:
    - `plannedStartAt` tuyệt đối không được ở thời điểm quá khứ. Vi phạm hệ thống từ chối với mã lỗi `400 BadRequest` (`PLANNED_START_IN_PAST`).
    - `plannedStartAt` phải đảm bảo thời gian xử lý thủ tục tối thiểu (Lead Time) theo cấu hình cặp quốc gia vận chuyển. Vi phạm trả về `400 BadRequest` (`PLANNED_START_TOO_EARLY`).

### Preconditions

- Người dùng đã đăng nhập với vai trò `LOGISTICS_MANAGER`.
- Yêu cầu vận chuyển (`Booking`) đang ở trạng thái `APPROVED`.
- Booking chưa có `TransportPlan` nào chưa bị hủy (hoặc đang tạo plan lần đầu).

### Trigger

- Logistics Manager nhấn nút **[Tạo Transport Plan]** (`Create Transport Plan`) từ màn hình Chi tiết Booking đã duyệt (`SCR-F3-005` / `AB2`).

## Flow

### Main Flow

1. Logistics Manager mở màn hình Chi tiết Booking đã phê duyệt (`status = APPROVED`).
2. Manager nhấn nút **[Tạo Transport Plan]**.
3. Hệ thống hiển thị biểu mẫu tạo `TransportPlan` với các thông tin kế thừa từ Booking:
   - Thông tin Booking: mã `REQ-…`, tên khách hàng, số lượng ngựa, ngày khởi hành/đến mong muốn.
   - Điểm đi (`originLocationId`) và điểm đến (`destinationLocationId`): BE tự động khớp `Location` theo tọa độ Geoapify của Booking (hoặc để trống nếu chưa khớp để Manager chọn).
   - `planned_start_at`, `planned_end_at` kế thừa từ ngày mong muốn của Booking.
4. Logistics Manager nhập/chỉnh sửa:
   - Điểm đi, điểm đến (chọn từ danh mục `Location` nếu cần thay đổi).
   - Thời gian dự kiến khởi hành và hoàn thành.
   - Quãng đường ước tính (`estimated_distance_km`), thời gian ước tính (`estimated_duration_minutes`).
   - Ghi chú kế hoạch (`planning_note`).
5. Manager nhấn **[Lưu Kế hoạch]** (gọi API TP1).
6. Hệ thống thực hiện:
   - Tạo bản ghi `TransportPlan` ở trạng thái mặc định `DRAFT`.
   - Sinh mã `plan_code` duy nhất theo BR-016: `TP-YYYYMMDD-XXXX`.
   - Chuyển `Transport.status` từ `CREATED` sang `PLANNING`.
7. Hệ thống chuyển hướng Manager sang trang Chi tiết Transport Plan (`SCR-F3-005`), hiển thị thông tin kế hoạch vừa lập.
8. Sau khi hóa đơn đặt cọc (`DEPOSIT`) được thanh toán (`PAID`), hệ thống cập nhật `TransportPlan.status` từ `DRAFT` sang `APPROVED`, kích hoạt điều kiện mở phân công Đợt 1 (UC-46).

### Alternative Flow

(Không có)

### Exception Flow

#### EXC-01: Trùng lặp Kế hoạch Tổng quát

1. Hệ thống phát hiện đã tồn tại `TransportPlan` cho Booking này.
2. Hệ thống trả lỗi `409 TRANSPORT_PLAN_ALREADY_EXISTS` và điều hướng mở bản ghi `TransportPlan` hiện có.

## Acceptance Criteria

### AC-001: Tạo Kế hoạch Tổng quát thành công

- **Given**: Booking `REQ-20261001-1002` ở trạng thái `APPROVED`, đã sinh `Transport`.
- **When**: Manager nhập đủ thông tin thời gian, quãng đường, thời gian ước tính, chọn Location và nhấn Lưu kế hoạch.
- **Then**: Hệ thống lưu thành công vào bảng `TransportPlan` với `status = DRAFT` và sinh mã `plan_code` duy nhất dạng `TP-YYYYMMDD-XXXX`.


## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-016: Quy chuẩn sinh mã Transport Plan (`TP-YYYYMMDD-XXXX`)

### Dependencies

- Services: Booking Service, Employee Service

## Non-Functional

- Security: Chỉ `LOGISTICS_MANAGER` mới có quyền tạo Transport Plan.
- Data Integrity: Mã `TP-YYYYMMDD-XXXX` sinh duy nhất.
