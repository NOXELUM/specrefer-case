---
id: UC-56
links:
  depends_on:
    - ref: API-F3-VEHICLE
      why: "API VH5: đổi trạng thái thủ công"
    - ref: BR-003
      why: "Phân quyền theo vai trò cho thao tác"
    - ref: BR-076
      why: "Xe chỉ OUT_OF_SERVICE khi duyệt chi phí thay xe"
  related:
    - ref: UC-53
      why: "Đổi trạng thái xe từ danh sách"
---
# UC-56: Cập nhật trạng thái phương tiện (Update Vehicle Status)

## Metadata

- **Story**: Là Điều phối viên Đội xe & Lộ trình (Phạm Hoàng Nam), tôi muốn thay đổi thủ công trạng thái vận hành của phương tiện giữa các trạng thái Sẵn sàng (`AVAILABLE`), Bảo trì (`MAINTENANCE`), và Ngừng hoạt động (`INACTIVE`) để quản lý nguồn lực xe chính xác trong bảng `Vehicle` và ngăn việc gán xe đang sửa chữa vào lộ trình.
- **Context**: UC-56 thuộc Flow 3. Trường `status` (Enum `vehicle_status` trong DB V8/V9) gồm đủ **7 trạng thái chuẩn hóa**:
  1. **Trạng thái Thao tác Thủ công (Manual Statuses)**: `AVAILABLE` (Sẵn sàng phục vụ), `MAINTENANCE` (Đang bảo trì/sửa chữa định kỳ), `INACTIVE` (Tạm ngưng phục vụ do hết hạn giấy tờ / Thanh lý).
  2. **Trạng thái Quản lý Tự động bởi Hệ thống (System-managed Statuses)**:
     - `ASSIGNED`: Xe đã được gán vào kế hoạch lộ trình đã xác nhận (`CONFIRMED`).
     - `IN_USE`: Xe đang thực hiện hành trình vận chuyển trên đường (`Transport.status = IN_TRANSIT`).
     - `SUSPENDED`: Xe bị tạm đình chỉ hoạt động / tạm giữ hành chính.
     - `OUT_OF_SERVICE`: Xe bị hư hỏng nghiêm trọng không thể vận hành; **trạng thái này do hệ thống tự động gán** khi Logistics Manager phê duyệt yêu cầu chi phí thay xe khẩn cấp (`category = REPLACEMENT_VEHICLE` trong Flow 4 CO5).
  - Điều phối viên chỉ được phép đổi thủ công giữa 3 trạng thái: `AVAILABLE`, `MAINTENANCE`, `INACTIVE`. Nếu cố tình gửi các trạng thái hệ thống tự quản (`ASSIGNED`, `IN_USE`, `SUSPENDED`, `OUT_OF_SERVICE`), hệ thống sẽ từ chối với lỗi `400 VALIDATION_ERROR`.
- **Sprint**: 3
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `FLEET_ROUTE_COORDINATOR` hoặc `LOGISTICS_MANAGER`.
- Phương tiện tồn tại trong CSDL `Vehicle` (`is_deleted = false`) và hiện không ở trạng thái tự động `IN_USE` hay `ASSIGNED`.

### Trigger

- Coordinator chọn "Cập nhật Trạng thái" (Change Vehicle Status) từ màn hình Danh sách hoặc Chi tiết phương tiện (UC-53).

## Flow

### Main Flow

1. Coordinator truy cập màn hình Danh sách Phương tiện (UC-53).
2. Coordinator chọn phương tiện cần cập nhật trạng thái (ví dụ: Phương tiện `VEH-ROAD-002` vừa hoàn thành bảo dưỡng hệ thống điều hòa).
3. Coordinator chọn nút "Cập nhật Trạng thái".
4. Hệ thống mở danh sách các trạng thái thủ công hợp lệ:
   - `AVAILABLE` (Sẵn sàng đưa vào phân công chuyến đi)
   - `MAINTENANCE` (Đưa vào bảo trì/sửa chữa định kỳ)
   - `INACTIVE` (Tạm ngưng phục vụ do hết hạn đăng kiểm / Ngừng phục vụ hoàn toàn)
5. Coordinator chọn trạng thái mới và nhập ghi chú / lý do thay đổi trạng thái (ví dụ: "Hoàn tất bảo dưỡng hệ thống điều hòa và kiểm tra camera chuồng, xe đủ điều kiện vận hành").
6. Coordinator nhấn "Xác nhận Trạng thái".
7. Hệ thống kiểm tra điều kiện (xe không ở trạng thái `IN_USE` hoặc `ASSIGNED`), cập nhật trường `status` và thời gian `updated_at` của phương tiện trong CSDL `Vehicle`, đồng thời lưu nhật ký thay đổi trạng thái (Audit Log).
8. Hệ thống hiển thị thông báo thành công và cập nhật nhãn màu sắc trạng thái phương tiện trên giao diện.

### Alternative Flow

#### ALT-01: Chuyển xe sang trạng thái MAINTENANCE hoặc INACTIVE khi hết hạn Đăng kiểm / Bảo hiểm

1. Tại bước 4, khi phát hiện `registration_expiry_date` hoặc `insurance_expiry_date` đã hết hạn, Coordinator chọn chuyển trạng thái từ `AVAILABLE` sang `INACTIVE` hoặc `MAINTENANCE`.
2. Hệ thống lưu trạng thái mới và tự động ẩn phương tiện này khỏi danh sách phương tiện khả dụng khi phân công (UC-46).

### Exception Flow

#### EXC-01: Cố gắng đổi trạng thái khi phương tiện đang di chuyển trên đường (IN_USE)

1. Coordinator mở phương tiện đang ở trạng thái `IN_USE` và chọn đổi thủ công sang `AVAILABLE`.
2. Hệ thống chặn thao tác và báo lỗi: "Vehicle is currently IN_USE on an active trip. Status is managed automatically by the trip execution system."

## Acceptance Criteria

### AC-001: Đổi trạng thái thủ công thành công

- **Given**: Xe `VEH-ROAD-005` đang ở trạng thái `MAINTENANCE`.
- **When**: Coordinator chọn chuyển thành `AVAILABLE`, nhập lý do và nhấn xác nhận.
- **Then**: Hệ thống cập nhật trường `status` = `AVAILABLE` trong CSDL `Vehicle`, lưu `updated_at` và cho phép xe xuất hiện trong danh sách sẵn sàng gán chuyến.

### AC-002: Chặn đổi thủ công đối với các trạng thái tự động hệ thống

- **Given**: Phương tiện đang thực hiện chuyến đi ở trạng thái `IN_TRANSIT`.
- **When**: Coordinator cố gắng sửa trạng thái thủ công.
- **Then**: Hệ thống từ chối cập nhật và trả về lỗi vi phạm quy trình vận hành.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- Quy tắc Nghiệp vụ UC-56: Các trạng thái `ASSIGNED` và `IN_TRANSIT` do hệ thống tự động cập nhật theo tiến trình chuyến đi, không thao tác thủ công tại UC-56.
- BR-003: Phân quyền RBAC

### Dependencies

- Services: Vehicle Master Service, Trip Status Sync Service

## Non-Functional

- Integrity: Bảo đảm tính toàn vẹn trạng thái xe, ngăn chặn xung đột phân công xe đang di chuyển trên đường.

## Out of Scope

- Tự động theo dõi số km bảo dưỡng định kỳ (hệ thống thực hiện cập nhật trạng thái theo xác nhận của Coordinator).

