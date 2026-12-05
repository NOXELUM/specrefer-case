---
id: UC-55
links:
  depends_on:
    - ref: API-F3-VEHICLE
      why: "API VH4: sửa thông tin phương tiện"
    - ref: BR-003
      why: "Phân quyền theo vai trò cho thao tác"
    - ref: BR-BOOKING-02
      why: "Giới hạn sức chứa xe 2 đến 9 ngựa"
  related:
    - ref: UC-53
      why: "Sửa xe, cảnh báo hết hạn giấy tờ"
---
# UC-55: Cập nhật thông tin phương tiện (Update Vehicle Information)

## Metadata

- **Story**: Là Điều phối viên Đội xe & Lộ trình (Phạm Hoàng Nam), tôi muốn cập nhật các thông tin kỹ thuật, sức chứa ngựa, hạn đăng kiểm, hạn bảo hiểm và trang thiết bị chuyên dụng của phương tiện để dữ liệu nguồn lực phương tiện trong hệ thống luôn chính xác với thực tế.
- **Context**: UC-55 thuộc Flow 3. Khi phương tiện được nâng cấp trang thiết bị chuyên dụng, thay đổi biển số/hãng xe, hoặc vừa hoàn thành gia hạn giấy đăng kiểm/hợp đồng bảo hiểm, Coordinator thực hiện cập nhật bản ghi `Vehicle` tương ứng trong CSDL.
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
- Phương tiện đã tồn tại trong CSDL `Vehicle` và có `is_deleted = false`.

### Trigger

- Coordinator nhấp chọn nút "Chỉnh sửa Thông tin" (Edit Vehicle) từ màn hình Chi tiết Phương tiện (UC-53).

## Flow

### Main Flow

1. Coordinator chọn phương tiện cần cập nhật thông tin trong danh sách (UC-53).
2. Coordinator nhấn "Chỉnh sửa Thông tin".
3. Hệ thống mở biểu mẫu chỉnh sửa hiển thị dữ liệu hiện tại của xe trong CSDL:
   - Các trường chỉ đọc (Read-only): `vehicle_id`, Mã phương tiện (`vehicle_code`), Phương thức vận chuyển (`transport_mode` = `ROAD`), Trạng thái (`status`).
   - Các trường cho phép chỉnh sửa:
     - Tên phương tiện (`vehicle_name`)
     - Biển số xe (`license_plate`)
     - Loại phương tiện (`vehicle_type`)
     - Hãng sản xuất (`manufacturer`) & Dòng xe / Model (`model`)
     - Sức chứa ngựa (`capacity_horses`: từ 2 đến 9 cá thể theo BR-BOOKING-02)
     - Số đăng kiểm (`registration_number`) & Ngày hết hạn đăng kiểm (`registration_expiry_date`)
     - Số hợp đồng bảo hiểm (`insurance_number`) & Ngày hết hạn bảo hiểm (`insurance_expiry_date`)
     - Trang thiết bị chuyên dụng (`special_equipment`)
4. Coordinator điều chỉnh các thông tin cần thay đổi.
5. Coordinator nhấn "Lưu Thay đổi".
6. Hệ thống thực hiện kiểm tra phía server:
   - Kiểm tra ràng buộc Unique với `license_plate` (nếu có thay đổi biển số xe).
   - Kiểm tra `capacity_horses` thuộc khoảng hợp lệ [2, 9].
   - Kiểm tra `registration_expiry_date` và `insurance_expiry_date` phải ở tương lai.
7. Hệ thống cập nhật bản ghi `Vehicle` trong CSDL, tự động lưu thời gian `updated_at`.
8. Hệ thống hiển thị thông báo: "Thông tin phương tiện [Mã/Biển số] đã được cập nhật thành công."

### Alternative Flow

#### ALT-01: Hủy bỏ chỉnh sửa

1. Tại bước 5, Coordinator nhấn "Hủy bỏ".
2. Hệ thống khôi phục dữ liệu ban đầu và đóng biểu mẫu chỉnh sửa.

### Exception Flow

#### EXC-01: Chỉnh sửa sức chứa vượt mức quy định (Vi phạm BR-BOOKING-02)

1. Coordinator chỉnh sửa `capacity_horses` thành 1 hoặc 10 ngựa.
2. Hệ thống từ chối lưu và báo lỗi: "Vehicle capacity must be between 2 and 9 racehorses (BR-BOOKING-02)."

#### EXC-02: Trùng biển số xe với phương tiện khác

1. Coordinator nhập `license_plate` đã được gán cho phương tiện khác trong CSDL.
2. Hệ thống báo lỗi: "License plate is already assigned to another vehicle."

#### EXC-03: Ngày hết hạn Đăng kiểm / Bảo hiểm không hợp lệ

1. Coordinator nhập ngày hết hạn nhỏ hơn ngày hiện tại.
2. Hệ thống báo lỗi: "Expiry date must be in the future."

## Acceptance Criteria

### AC-001: Gia hạn Đăng kiểm và Bảo hiểm phương tiện thành công

- **Given**: Xe `VEH-ROAD-001` vừa hoàn tất gia hạn đăng kiểm (`registration_expiry_date`) và gia hạn hợp đồng bảo hiểm (`insurance_expiry_date`) sang năm 2027.
- **When**: Coordinator nhập ngày gia hạn mới và nhấn "Lưu Thay đổi".
- **Then**: Hệ thống cập nhật CSDL thành công, ghi nhận `updated_at` và xóa các biểu tượng cảnh báo hết hạn trên giao diện UC-53.

### AC-002: Kiểm soát ràng buộc sức chứa từ 2 đến 9

- **Given**: Coordinator sửa `capacity_horses` thành 1 cá thể.
- **When**: Nhấn lưu.
- **Then**: Hệ thống chặn lưu và báo lỗi vi phạm quy định sức chứa tối thiểu 2 ngựa.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-BOOKING-02: Giới hạn sức chứa phương tiện (tối đa từ 2 đến 9 cá thể ngựa)
- BR-003: Phân quyền RBAC

### Dependencies

- Services: Vehicle Master Service

## Non-Functional

- Auditability: Hệ thống tự động cập nhật mốc thời gian `updated_at` để phục vụ truy vết.

## Out of Scope

- Thay đổi trạng thái vận hành thủ công (`status` - xử lý ở UC-56).

