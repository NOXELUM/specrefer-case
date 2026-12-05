---
id: UC-45
links:
  depends_on:
    - ref: API-F3-TRANSPORT-PLAN
      why: "API TP4: sửa Transport Plan"
    - ref: BR-003
      why: "Chỉ Manager được sửa Transport Plan"
    - ref: BR-025
      why: "Nhật ký lịch sử bất biến"
---
# UC-45: Chỉnh sửa kế hoạch tổng quát (Edit Overall Transport Plan)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Trần Anh Tuấn), tôi muốn chỉnh sửa thông tin Kế hoạch Vận chuyển Tổng quát (`TransportPlan`) khi chưa khởi hành.
- **Context**: UC-45 thuộc Flow 3. Khi `TransportPlan` đã được tạo nhưng chưa khởi hành, Logistics Manager có quyền cập nhật các thông số thời gian, ghi chú chỉ đạo hoặc khoảng cách ước tính. Kế hoạch chỉ lưu đúng các trường thuộc bảng `TransportPlan`. Mọi thay đổi đều được ghi lại lịch sử chỉnh sửa.
- **Sprint**: 3
- **Priority**: Should
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `LOGISTICS_MANAGER`.
- `TransportPlan` đã tồn tại trên hệ thống và chưa ở trạng thái hoàn thành (`COMPLETED`) hoặc bị hủy (`CANCELLED`).

### Trigger

- Manager nhấn nút "Chỉnh sửa Kế hoạch" (Edit Transport Plan) trên màn hình chi tiết Kế hoạch Vận chuyển.

## Flow

### Main Flow

1. Manager xem chi tiết `TransportPlan` (`TP-YYYYMMDD-XXXX`).
2. Manager nhấp chọn "Chỉnh sửa Kế hoạch" (hoặc chọn tab/nút chỉnh sửa tương ứng).
3. Hệ thống mở biểu mẫu chỉnh sửa chứa các thông tin hiện tại của `TransportPlan`.
4. Manager thực hiện thay đổi các thông tin cần thiết:
   - Cập nhật điểm đi (`origin_location_id`) và điểm đến (`destination_location_id`) chọn từ danh mục master `Location`.
   - Cập nhật thời gian khởi hành dự kiến (`planned_start_at`) / thời gian đến dự kiến (`planned_end_at`).
   - Cập nhật quãng đường (`estimated_distance_km`) và thời gian di chuyển (`estimated_duration_minutes`).
   - Cập nhật ghi chú chỉ đạo / lập kế hoạch (`planning_note`).
5. Manager nhấn "Xác nhận Cập nhật".
6. Hệ thống kiểm tra điều kiện phía server, cập nhật dữ liệu vào `TransportPlan` và lưu vết thời gian `updated_at`, người thực hiện `updated_by`.
7. Hệ thống tự động gửi thông báo cập nhật tới Khách hàng và các nhân sự liên quan (TS, Coordinator).

### Alternative Flow

#### ALT-01: Hủy các thao tác chỉnh sửa

1. Tại bước 5, Manager nhấn nút "Hủy bỏ" (Cancel Edit).
2. Hệ thống khôi phục nguyên trạng thông tin ban đầu của `TransportPlan` và không lưu bất kỳ thay đổi nào.

### Exception Flow

#### EXC-01: Chuyến đi đã khởi hành hoặc đã đóng

1. Manager cố gắng chỉnh sửa `TransportPlan` khi chuyến đi đã ở trạng thái `IN_TRANSIT` hoặc `COMPLETED`.
2. Hệ thống chặn thao tác và báo lỗi: "Cannot edit Transport Plan once the transport is in transit or completed."

## Acceptance Criteria

### AC-001: Chỉnh sửa Kế hoạch Tổng quát thành công

- **Given**: `TransportPlan` ở trạng thái chưa khởi hành.
- **When**: Manager thay đổi ngày dự kiến (`planned_start_at`, `planned_end_at`), cập nhật ghi chú và nhấn "Xác nhận Cập nhật".
- **Then**: Hệ thống cập nhật CSDL bảng `TransportPlan` thành công và ghi vết lịch sử chỉnh sửa.

### AC-002: Chặn chỉnh sửa khi chuyến đi đang diễn ra

- **Given**: Transport đang ở trạng thái `IN_TRANSIT`.
- **When**: Manager gọi API cập nhật `TransportPlan`.
- **Then**: Hệ thống trả về lỗi 400 Bad Request và không sửa dữ liệu.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-003: Phân quyền RBAC (Chỉ Manager có quyền sửa Transport Plan)
- BR-025: Nhật ký lịch sử bất biến

### Dependencies

- Services: Transport Plan Service, Notification Service

## Non-Functional

- Data Integrity: Lưu lại lịch sử phiên bản chỉnh sửa để dễ dàng truy vết (Audit Log).

## Out of Scope

- Thay đổi phân công nhân sự cụ thể (được xử lý riêng ở UC-46).
