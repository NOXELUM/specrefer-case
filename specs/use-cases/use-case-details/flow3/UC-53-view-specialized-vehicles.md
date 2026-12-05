---
id: UC-53
links:
  depends_on:
    - ref: API-F3-VEHICLE
      why: "API VH1, VH2: danh sách và chi tiết xe"
    - ref: BR-003
      why: "Phân quyền theo vai trò cho thao tác"
    - ref: BR-BOOKING-02
      why: "Giới hạn sức chứa xe 2 đến 9 ngựa"
    - ref: BR-043
      why: "Công ty chỉ sở hữu xe đường bộ"
  related:
    - ref: UC-54
      why: "Thêm xe từ màn hình danh sách"
    - ref: UC-55
      why: "Sửa xe, cảnh báo hết hạn giấy tờ"
    - ref: UC-56
      why: "Đổi trạng thái xe từ danh sách"
---
# UC-53: Xem phương tiện chuyên dụng (View Specialized Vehicles)

## Metadata

- **Story**: Là Điều phối viên Đội xe & Lộ trình (Phạm Hoàng Nam), tôi muốn xem danh sách các xe tải chở ngựa chuyên dụng đường bộ (Horse Truck) thuộc sở hữu của công ty cùng đầy đủ thông tin sức chứa, biển số xe, giấy phép đăng kiểm, bảo hiểm, trang thiết bị kỹ thuật và trạng thái sẵn sàng để lựa chọn xe phù hợp cho các chặng vận chuyển nội bộ.
- **Context**: UC-53 thuộc Flow 3. Công ty chỉ sở hữu và trực tiếp vận hành đội xe tải chuyên dụng đường bộ (`transport_mode = ROAD`). Các phương tiện hàng không (`AIR`) và đường thủy (`SEA`) không thuộc sở hữu công ty và được thực hiện qua dịch vụ thuê ngoài (UC-52). Loại hình đường sắt (`RAIL`) không sử dụng. Coordinator truy cập UC-53 để tra cứu nguồn lực xe sẵn có trước khi gán xe vào chặng lộ trình.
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

### Trigger

- Coordinator chọn menu "Danh sách Phương tiện" (Specialized Vehicles) trên Dashboard.

## Flow

### Main Flow

1. Coordinator truy cập màn hình Danh sách Phương tiện Chuyên dụng.
2. Hệ thống gửi truy vấn danh mục master data `Vehicle` (chỉ lấy các bản ghi có `is_deleted = false` và `transport_mode = ROAD`).
3. Hệ thống hiển thị bảng danh sách các phương tiện đường bộ với đầy đủ thông tin chi tiết:
   - ID phương tiện (`vehicle_id`)
   - Mã phương tiện (`vehicle_code` - ví dụ: `VEH-ROAD-001`)
   - Tên phương tiện (`vehicle_name` - ví dụ: `Xe tải chở ngựa Pegaxus Truck 01`)
   - Phương thức vận chuyển (`transport_mode` - mặc định `ROAD` cho đội xe công ty)
   - Biển số xe (`license_plate` - ví dụ: `29C-88899`)
   - Loại phương tiện (`vehicle_type` - Xe tải chở ngựa Horse Truck)
   - Hãng sản xuất (`manufacturer` - Volvo, Scania, Böckmann) & Dòng xe (`model` - FH16, Actros 2545)
   - Sức chứa ngựa (`capacity_horses` - từ 2 đến 9 cá thể theo BR-BOOKING-02)
   - Trạng thái vận hành (`status` - `AVAILABLE`: Sẵn sàng, `ASSIGNED`: Đã phân công, `IN_USE`: Đang sử dụng, `MAINTENANCE`: Bảo trì, `INACTIVE`: Ngừng hoạt động/Tạm ngưng)
   - Thông tin Đăng kiểm: Số đăng kiểm (`registration_number`), Ngày hết hạn đăng kiểm (`registration_expiry_date`)
   - Thông tin Bảo hiểm: Số hợp đồng bảo hiểm (`insurance_number`), Ngày hết hạn bảo hiểm (`insurance_expiry_date`)
   - Trang thiết bị chuyên dụng (`special_equipment` - Điều hòa không khí cưỡng bức, Camera chuồng CCTV, Đệm lót cao su chống trượt, Vách ngăn đệm mút)
4. Coordinator có thể lọc và tìm kiếm danh sách theo:
   - Trạng thái vận hành (`status`)
   - Loại phương tiện (`vehicle_type`)
   - Sức chứa cá thể ngựa (`capacity_horses`)
   - Từ khóa tìm kiếm: Mã phương tiện (`vehicle_code`), Biển số xe (`license_plate`), Tên phương tiện (`vehicle_name`).
5. Coordinator nhấp chọn 1 phương tiện để xem chi tiết thông tin và lịch trình các chuyến đi đã phân công của xe đó.

### Alternative Flow

#### ALT-01: Lọc phương tiện khả dụng theo khoảng thời gian vận chuyển

1. Tại bước 4, Coordinator nhập khoảng ngày vận chuyển mong muốn (ví dụ: 15/10/2026 - 20/10/2026).
2. Hệ thống kiểm tra lịch trùng trong các chặng vận chuyển và hiển thị danh sách các xe đường bộ ở trạng thái `AVAILABLE` chưa bị phân công trong khoảng thời gian đó.

### Exception Flow

#### EXC-01: Cảnh báo phương tiện hết hạn Đăng kiểm hoặc Bảo hiểm

1. Hệ thống phát hiện phương tiện có `registration_expiry_date` hoặc `insurance_expiry_date` nhỏ hơn hoặc bằng ngày hiện tại (hoặc còn dưới 7 ngày).
2. Hệ thống hiển thị nhãn cảnh báo màu đỏ "Đăng kiểm hết hạn" (Registration Expired) hoặc "Bảo hiểm hết hạn" (Insurance Expired) trên danh sách và chi tiết phương tiện.

#### EXC-02: Không có phương tiện thỏa mãn bộ lọc

1. Coordinator chọn lọc xe ở trạng thái `AVAILABLE` nhưng tất cả đều đang ở trạng thái `IN_TRANSIT` hoặc `MAINTENANCE`.
2. Hệ thống hiển thị danh sách rỗng kèm thông báo: "No available vehicles matching the search criteria."

## Acceptance Criteria

### AC-001: Hiển thị đúng và đầy đủ cấu trúc dữ liệu phương tiện

- **Given**: CSDL có danh sách các bản ghi `Vehicle`.
- **When**: Coordinator mở màn hình UC-53.
- **Then**: Hệ thống hiển thị chính xác các trường `vehicle_code`, `vehicle_name`, `transport_mode`, `license_plate`, `vehicle_type`, `manufacturer`, `model`, `capacity_horses`, `status`, `registration_number`, `registration_expiry_date`, `insurance_number`, `insurance_expiry_date`, và `special_equipment`.

### AC-002: Kiểm tra cảnh báo hết hạn Đăng kiểm & Bảo hiểm

- **Given**: Phương tiện `VEH-ROAD-003` có `registration_expiry_date` hoặc `insurance_expiry_date` đã quá hạn.
- **When**: Coordinator xem danh sách hoặc chi tiết phương tiện `VEH-ROAD-003`.
- **Then**: Hệ thống hiển thị cảnh báo đỏ "Expired" và gợi ý Coordinator thực hiện cập nhật thông tin (UC-55) hoặc chuyển trạng thái sang `MAINTENANCE` / `SUSPENDED` (UC-56).

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-BOOKING-02: Giới hạn sức chứa phương tiện (mỗi xe tải chở tối đa 2 đến 9 cá thể ngựa)
- BR-003: Phân quyền RBAC

### Dependencies

- Services: Vehicle Master Service, Fleet Scheduling Service

## Non-Functional

- Performance: Tải danh sách phương tiện dưới 1.0 giây với phân trang.
- Usability: Trực quan hóa trạng thái `status` và các hạn đăng kiểm/bảo hiểm bằng nhãn màu sắc (Badge).

## Out of Scope

- Thao tác sửa thông tin phương tiện (xử lý ở UC-55) hoặc thêm phương tiện mới (xử lý ở UC-54).

