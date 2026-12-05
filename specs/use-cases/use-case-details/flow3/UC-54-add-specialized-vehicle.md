---
id: UC-54
links:
  depends_on:
    - ref: API-F3-VEHICLE
      why: "API VH3: thêm phương tiện"
    - ref: BR-003
      why: "Phân quyền theo vai trò cho thao tác"
    - ref: BR-BOOKING-02
      why: "Giới hạn sức chứa xe 2 đến 9 ngựa"
    - ref: BR-043
      why: "Chỉ thêm xe tải đường bộ"
  related:
    - ref: UC-53
      why: "Thêm xe từ màn hình danh sách"
---
# UC-54: Thêm phương tiện chuyên dụng (Add Specialized Vehicle)

## Metadata

- **Story**: Là Điều phối viên Đội xe & Lộ trình (Phạm Hoàng Nam), tôi muốn thêm một xe tải chở ngựa chuyên dụng đường bộ mới vào CSDL master `Vehicle` của công ty với đầy đủ các thông tin kỹ thuật, biển số xe, giấy đăng kiểm, bảo hiểm và trang thiết bị chuyên dụng để mở rộng nguồn lực đội xe và gán cho các chuyến vận chuyển sau này.
- **Context**: UC-54 thuộc Flow 3. Công ty chỉ trực tiếp sở hữu và bổ sung xe tải chuyên dụng đường bộ (`transport_mode = ROAD`). Không tạo phương tiện hàng không hoặc đường thủy nội bộ (thực hiện qua dịch vụ bên thứ 3). Màn hình thêm xe loại bỏ ô chọn phương thức vận chuyển và hệ thống tự động gán `transport_mode = ROAD`.
- **Sprint**: 3
- **Priority**: Should
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `FLEET_ROUTE_COORDINATOR` hoặc `LOGISTICS_MANAGER`.

### Trigger

- Coordinator nhấp chọn nút "Thêm Phương tiện Mới" (Add Vehicle) trên màn hình Danh sách Phương tiện (UC-53).

## Flow

### Main Flow

1. Coordinator nhấn chọn "Thêm Phương tiện Mới".
2. Hệ thống hiển thị biểu mẫu nhập thông tin phương tiện xe tải chở ngựa đường bộ:
   - Mã phương tiện (`vehicle_code` - Bắt buộc, Độc nhất, ví dụ: `VEH-ROAD-001`)
   - Tên phương tiện (`vehicle_name` - ví dụ: `Xe tải chở ngựa Pegaxus Truck 01`)
   - Biển số xe (`license_plate` - Bắt buộc, Độc nhất, ví dụ: `29C-88899`)
   - Loại phương tiện (`vehicle_type` - ví dụ: Xe tải chở ngựa Horse Truck 6 chuồng)
   - Hãng sản xuất (`manufacturer` - ví dụ: Volvo, Scania, Böckmann)
   - Dòng xe / Model (`model` - ví dụ: FH16 750, Actros 2545)
   - Sức chứa ngựa (`capacity_horses` - Bắt buộc, nhập số nguyên từ 2 đến 9 theo BR-BOOKING-02)
   - Số đăng kiểm (`registration_number`) & Ngày hết hạn đăng kiểm (`registration_expiry_date`)
   - Số hợp đồng bảo hiểm (`insurance_number`) & Ngày hết hạn bảo hiểm (`insurance_expiry_date`)
   - Trang thiết bị chuyên dụng (`special_equipment` - Mô tả hệ thống thông gió cưỡng bức, Camera CCTV chuồng, Đệm lót cao su chống trượt, Vách ngăn đệm mút)
   - Phương thức vận chuyển (`transport_mode`): Tự động hệ thống gán mặc định là `ROAD` (Đường bộ)
   - Trạng thái ban đầu (`status`): Tự động hệ thống gán mặc định là `AVAILABLE` (Sẵn sàng)
   - Cờ xóa mềm (`is_deleted`): Tự động gán `false`.
3. Coordinator nhập đầy đủ các thông tin và nhấp chọn "Lưu Phương tiện".
4. Hệ thống thực hiện kiểm tra phía server:
   - Kiểm tra các trường bắt buộc Not Null (`vehicle_code`, `license_plate`, `capacity_horses`, `status`).
   - Kiểm tra không bị trùng lặp `vehicle_code` hoặc `license_plate` trong bảng `Vehicle`.
   - Kiểm tra giá trị sức chứa `capacity_horses` thuộc khoảng hợp lệ [2, 9].
   - Kiểm tra `registration_expiry_date` và `insurance_expiry_date` (nếu có) phải lớn hơn ngày hiện tại.
5. Hệ thống lưu bản ghi `Vehicle` mới vào CSDL với `transport_mode = ROAD` (tự động ghi nhận `created_at` và `updated_at`) và hiển thị thông báo: "Phương tiện [Mã/Biển số] đã được thêm mới thành công."
6. Phương tiện vừa tạo xuất hiện trong danh sách phương tiện (UC-53).

### Alternative Flow

#### ALT-01: Hủy bỏ thao tác thêm xe

1. Tại bước 3, Coordinator chọn "Hủy bỏ".
2. Hệ thống hủy dữ liệu đang nhập và quay lại màn hình danh sách phương tiện.

### Exception Flow

#### EXC-01: Mã phương tiện hoặc Biển số xe bị trùng lặp

1. Coordinator nhập `vehicle_code` hoặc `license_plate` đã tồn tại trong CSDL.
2. Hệ thống chặn lưu và thông báo lỗi: "Vehicle Code or License Plate already exists in the system."

#### EXC-02: Sức chứa xe không hợp lệ (Vi phạm BR-BOOKING-02)

1. Coordinator nhập `capacity_horses` nhỏ hơn 2 hoặc lớn hơn 9.
2. Hệ thống báo lỗi: "Vehicle capacity must be between 2 and 9 racehorses (BR-BOOKING-02)."

#### EXC-03: Ngày hết hạn đăng kiểm / bảo hiểm không hợp lệ

1. Coordinator nhập `registration_expiry_date` hoặc `insurance_expiry_date` nhỏ hơn ngày hiện tại.
2. Hệ thống báo lỗi: "Expiry date must be in the future."

## Acceptance Criteria

### AC-001: Thêm mới phương tiện hợp lệ thành công

- **Given**: Mã xe `VEH-ROAD-005`, Biển số `29C-99988`, loại `Horse Truck`, `transport_mode` = `ROAD`, `capacity_horses` = 6, đầy đủ số đăng kiểm & bảo hiểm hợp lệ.
- **When**: Coordinator nhấn "Lưu Phương tiện".
- **Then**: Hệ thống tạo thành công bản ghi `Vehicle` mới ở trạng thái `AVAILABLE` với `is_deleted = false`.

### AC-002: Kiểm soát các ràng buộc Unique và Validation

- **Given**: Coordinator nhập `capacity_horses` = 12 hoặc nhập `vehicle_code` trùng với xe đã tồn tại.
- **When**: Coordinator nhấn lưu.
- **Then**: Hệ thống từ chối lưu và hiển thị thông báo lỗi cụ thể cho từng trường vi phạm.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-BOOKING-02: Giới hạn sức chứa phương tiện (tối đa từ 2 đến 9 cá thể ngựa)
- BR-003: Phân quyền RBAC

### Dependencies

- Services: Vehicle Master Service

## Non-Functional

- Data Validation: Kiểm tra định dạng `vehicle_code` và `license_plate`.
- Security: Phân quyền chỉ `FLEET_ROUTE_COORDINATOR` hoặc `LOGISTICS_MANAGER` được thực hiện.

## Out of Scope

- Quản lý chi tiết giao dịch tài chính mua/thuê phương tiện.

