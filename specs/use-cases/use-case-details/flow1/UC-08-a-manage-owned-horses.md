# UC-08-a: Quản lý danh sách ngựa sở hữu (Manage Owned Racehorses)

## Metadata

- **Story**: Là Khách hàng (Chủ sở hữu hoặc đại diện CLB Đua ngựa), tôi muốn quản lý (thêm mới, xem, chỉnh sửa, xóa) danh sách các con ngựa đua thuộc sở hữu của mình để hệ thống lưu trữ hồ sơ và dễ dàng tái sử dụng khi tạo các yêu cầu vận chuyển.
- **Context**: UC-08-a phục vụ việc số hóa hồ sơ chiến mã. Mỗi con ngựa có thông tin chi tiết về đặc điểm sinh học và định danh. Các trường thông tin định danh như Passport Number, Microchip Number được sử dụng làm căn cứ xác thực pháp lý và kiểm dịch (BR-019).
- **Sprint**: 1
- **Priority**: Must
- **Status**: Todo
- **Creator**: HoangNT20
- **Assignee**:
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Khách hàng đã đăng nhập thành công với vai trò `CUSTOMER`.

### Trigger

- Khách hàng nhấp vào menu "My Horses" (Danh sách Ngựa của tôi) trên ứng dụng Web.

## Flow

### Main Flow: Thêm mới hồ sơ Ngựa (Add New Horse)

1. Khách hàng truy cập trang "My Horses" và nhấp nút "+ Add Horse".
2. Hệ thống hiển thị biểu mẫu nhập thông tin hồ sơ ngựa đua bao gồm:
   - **Editable Fields (Bắt buộc & Tùy chọn)**:
     - Horse Name (Tên ngựa)
     - Sex (Giới tính, ví dụ: Gelding, Mare, Stallion)
     - Breed (Giống ngựa, ví dụ: Thoroughbred)
     - Date of Birth (Ngày sinh)
     - Color (Màu sắc)
     - Country of Origin (Quốc gia xuất xứ)
     - Weight (Cân nặng - kg)
     - Height (Chiều cao - cm)
     - Identification Notes (Ghi chú nhận dạng)
     - Passport Number (Mã số Hộ chiếu ngựa)
     - Microchip Number (Mã số Microchip)
3. Khách hàng nhập đầy đủ các thông tin hợp lệ và nhấn "Save".
4. Hệ thống kiểm tra dữ liệu đầu vào (tên ngựa không để trống, Passport Number và Microchip Number không trùng lặp với ngựa khác trong toàn hệ thống - BR-019).
5. Hệ thống lưu hồ sơ ngựa mới vào cơ sở dữ liệu, tự động sinh mã định danh nội bộ (`Horse ID`) và cập nhật thời gian tạo (`Created At`).
6. Hệ thống quay về trang danh sách ngựa và hiển thị thông báo "Horse profile created successfully."

### Alternative Flow

#### ALT-01: Xem và Chỉnh sửa hồ sơ Ngựa (Edit Horse)

1. Tại danh sách ngựa, khách hàng chọn một con ngựa và nhấn "Edit".
2. Hệ thống hiển thị biểu mẫu chi tiết. Dựa trên thiết kế UI, các trường thông tin định danh và hệ thống sẽ ở trạng thái **Read-only** (không thể sửa đổi):
   - Horse ID
   - Passport Number
   - Microchip Number
   - Created At
   - Updated At
   *(Các trường thông tin sinh học như Weight, Height, Color... có thể chỉnh sửa bình thường)*.
3. Khách hàng cập nhật thông tin cho phép và nhấn "Update".
4. Hệ thống xác thực, cập nhật thời gian `Updated At` và lưu vào DB. Thông báo "Horse profile updated successfully."

#### ALT-02: Xóa hồ sơ Ngựa (Delete Horse)

1. Tại danh sách ngựa, khách hàng nhấn "Delete" cạnh một con ngựa.
2. Hệ thống hiển thị hộp thoại xác nhận.
3. Khách hàng nhấn "Confirm".
4. Hệ thống kiểm tra: Nếu con ngựa này đang nằm trong một Yêu cầu vận chuyển (Booking) đang hoạt động, chặn việc xóa và báo lỗi. Nếu không, tiến hành xóa (hoặc soft-delete) và thông báo thành công.

### Exception Flow

#### EXC-01: Trùng lặp thông tin định danh (Passport/Microchip)

1. Tại bước 4 (Main Flow), nếu Passport Number hoặc Microchip Number đã tồn tại trên hệ thống.
2. Hệ thống báo lỗi ngay dưới trường dữ liệu: "Passport Number / Microchip Number already exists in the system."
3. Chặn hành động lưu và yêu cầu Khách hàng kiểm tra lại thông tin.

## Acceptance Criteria

### AC-001: Thêm mới ngựa thành công với đầy đủ thuộc tính

- **Given**: Khách hàng ở màn hình tạo mới ngựa.
- **When**: Nhập hợp lệ các trường (Horse Name, Sex, Breed, Date of Birth, Passport Number, Microchip Number...) và nhấn Save.
- **Then**: Hệ thống lưu thành công, tự động cấp Horse ID và hiển thị trong danh sách ngựa của khách hàng.

### AC-002: Giới hạn chỉnh sửa thông tin định danh

- **Given**: Khách hàng đang ở màn hình Edit của một con ngựa đã lưu.
- **When**: Cố gắng sửa các trường Horse ID, Passport Number, Microchip Number.
- **Then**: Hệ thống hiển thị các trường này ở dạng Read-only (grayed out) và không cho phép thay đổi.

## References

### TDDs
- TDD-003: Quản lý Hồ sơ Ngựa đua & Động vật (Animal Entity Management)

### Rules
- BR-019: Quy định Định danh & Thông tin Ngựa đua (Passport ID, Microchip Number)

## Non-Functional
- **Security**: Chỉ khách hàng sở hữu mới được xem và sửa thông tin ngựa của họ.
