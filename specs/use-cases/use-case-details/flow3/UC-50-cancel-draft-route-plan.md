---
id: UC-50
links:
  depends_on:
    - ref: API-F3-ROUTE-PLAN
      why: "API RP5: hủy Route Plan"
    - ref: BR-025
      why: "Nhật ký lịch sử bất biến"
---
# UC-50: Hủy lộ trình đang soạn thảo (Cancel Draft Route Plan)

## Metadata

- **Story**: Là Điều phối viên Lộ trình (Phạm Hoàng Nam), tôi muốn hủy một bản kế hoạch lộ trình đang ở trạng thái soạn thảo (`DRAFT`) khi phát hiện lộ trình được tạo nhầm hoặc không còn sử dụng, để làm sạch dữ liệu mà không làm ảnh hưởng đến yêu cầu vận chuyển gốc của khách hàng.
- **Context**: UC-50 thuộc Flow 3. Tính năng này áp dụng riêng cho các bản ghi `RoutePlan` chưa được xác nhận chính thức (đang ở trạng thái `DRAFT`). Thao tác hủy bản thảo lộ trình chỉ hủy bản ghi lộ trình tạm thời, **tuyệt đối không hủy Yêu cầu vận chuyển (`Booking`) hay Kế hoạch tổng quát (`TransportPlan`)**.
- **Sprint**: 3
- **Priority**: Low
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `FLEET_ROUTE_COORDINATOR`.
- `RoutePlan` đang ở trạng thái `DRAFT`.

### Trigger

- Coordinator nhấn nút "Hủy Bản thảo Lộ trình" (Cancel Draft Route Plan) trên trang chỉnh sửa lộ trình.

## Flow

### Main Flow

1. Coordinator xem `RoutePlan` đang ở trạng thái `DRAFT`.
2. Coordinator chọn nút "Hủy Bản thảo Lộ trình".
3. Hệ thống hiển thị hộp thoại xác nhận hủy kèm ô nhập Lý do hủy.
4. Coordinator nhập lý do hủy (ví dụ: "Tạo trùng bản ghi", "Thay đổi hoàn toàn phương án vận tải") và nhấn "Xác nhận Hủy".
5. Hệ thống cập nhật trạng thái `RoutePlan` sang `CANCELLED`.
6. Hệ thống lưu vết mốc thời gian và người hủy trong bản ghi lịch sử audit.
7. Hệ thống ghi nhận `TransportPlan` chưa có lộ trình hợp lệ để cho phép Coordinator khởi tạo bản lộ trình mới (UC-43).

### Alternative Flow

#### ALT-01: Thao tác nhầm và hủy lệnh hủy

1. Tại bước 4, Coordinator chọn "Quay lại / Cancel".
2. Hệ thống đóng hộp thoại xác nhận, giữ nguyên bản thảo `RoutePlan` ở trạng thái `DRAFT`.

### Exception Flow

#### EXC-01: Cố gắng hủy Lộ trình đã được Phê duyệt

1. Coordinator cố gắng hủy một `RoutePlan` đã ở trạng thái `CONFIRMED` hoặc `ACTIVE`.
2. Hệ thống chặn thao tác và thông báo: "Cannot cancel a Confirmed or Active Route Plan. Please contact Logistics Manager if a route change is required."

## Acceptance Criteria

### AC-001: Hủy bản thảo Lộ trình thành công

- **Given**: `RoutePlan` ở trạng thái `DRAFT`.
- **When**: Coordinator nhập lý do hủy và nhấn xác nhận.
- **Then**: `RoutePlan` chuyển sang `CANCELLED`, Booking giữ nguyên trạng thái `APPROVED` và cho phép tạo mới lộ trình khác.

### AC-002: Bảo toàn Booking gốc

- **Given**: Kế hoạch vận chuyển `TransportPlan` đang có bản thảo lộ trình bị hủy.
- **When**: Thực hiện UC-50.
- **Then**: `TransportPlan` và `Booking` gốc tuyệt đối không bị chuyển sang `CANCELLED`.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-025: Nhật ký lịch sử bất biến
- Quy tắc Nghiệp vụ: Hủy lộ trình không đồng nghĩa với hủy Transport Plan hay Booking.

### Dependencies

- Services: Route Service, Audit Log Service

## Non-Functional

- Data Integrity: Bản ghi bị hủy vẫn lưu trữ trong DB dưới dạng Soft Delete (`is_deleted = true` / `status = CANCELLED`).

## Out of Scope

- Hủy Yêu cầu vận chuyển của khách hàng (thuộc UC-12 trong Flow 1).
