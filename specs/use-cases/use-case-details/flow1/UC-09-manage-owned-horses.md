---
id: UC-09
links:
  depends_on:
    - ref: BR-019
      why: "Passport và microchip của ngựa phải duy nhất"
    - ref: BR-080
      why: "Xóa mềm hồ sơ ngựa đã sử dụng"
    - ref: ENT-Horse
      why: "Định danh và quyền sở hữu ngựa"
    - ref: ENT-Booking
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: API-F1-NGUA-CUA-KHACH-HANG
      why: "H1 đến H5 quản lý hồ sơ ngựa"
---
# UC-09: Quản lý danh sách ngựa sở hữu (Manage Owned Racehorses)

## Metadata

- **Story**: Là Khách hàng (Chủ sở hữu hoặc đại diện CLB Đua ngựa), tôi muốn quản lý (thêm mới, xem, chỉnh sửa, xóa) danh sách các con ngựa đua thuộc sở hữu của mình để hệ thống lưu trữ hồ sơ và dễ dàng tái sử dụng khi tạo các yêu cầu vận chuyển.
- **Context**: UC-09 phục vụ việc số hóa hồ sơ chiến mã thuộc sở hữu của Khách hàng (`Horse.customer_id`). Mỗi con ngựa có thông tin chi tiết về đặc điểm sinh học, ảnh đại diện (tải qua Cloudinary luồng avatar), và định danh pháp lý. Các trường `PassportNumber` (15 ký tự) và `MicrochipNumber` (15 chữ số) là bắt buộc, duy nhất trên toàn hệ thống (chỉ xét các bản ghi chưa bị xóa mềm `is_deleted = false`) và là Read-only khi chỉnh sửa (BR-019). Để bảo vệ tính nhất quán với hồ sơ pháp lý và đơn vận chuyển đang xử lý, hệ thống **chặn cả thao tác chỉnh sửa lẫn xóa** nếu con ngựa đang thuộc một Booking ở trạng thái hoạt động (`PENDING` hoặc `APPROVED`).
- **Sprint**: 1
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Khách hàng đã đăng nhập thành công với vai trò `CUSTOMER`.

### Trigger

- Khách hàng nhấp vào menu "My Horses" (Danh sách Ngựa của tôi) trên ứng dụng Web.

## Flow

### Main Flow: Thêm mới hồ sơ Ngựa (Add New Horse)

1. Khách hàng truy cập trang "My Horses" (`GET /api/v1/horses`) và nhấp nút **"+ Add Horse"**.
2. Hệ thống hiển thị biểu mẫu nhập thông tin hồ sơ ngựa đua (`POST /api/v1/horses`):
   - **Thông tin bắt buộc**:
     - `horseName`: Tên ngựa (tối đa 150 ký tự)
     - `passportNumber`: Mã số Hộ chiếu ngựa (15 ký tự chuẩn BR-019, duy nhất trên toàn hệ thống với `is_deleted = false`)
     - `microchipNumber`: Mã số Microchip (15 chữ số chuẩn BR-019, duy nhất trên toàn hệ thống với `is_deleted = false`)
   - **Thông tin sinh học & hồ sơ tùy chọn**:
     - `sex`: Giới tính theo enum chuẩn `{ MALE, FEMALE, GELDING }`
     - `breed`: Giống ngựa (ví dụ: `Thoroughbred`)
     - `dateOfBirth`: Ngày sinh (`YYYY-MM-DD`)
     - `color`: Màu lông
     - `countryOfOrigin`: Quốc gia xuất xứ
     - `weightKg`: Cân nặng (kg, không âm)
     - `heightCm`: Chiều cao (cm, không âm)
     - `identificationNotes`: Đặc điểm nhận dạng
     - `avatar`: Ảnh đại diện ngựa (JPG/PNG $\le 10\text{MB}$, tải qua bước xin chữ ký `POST /api/v1/uploads/signature` rồi gửi `{ "publicId": "..." }`).
3. Khách hàng nhập đầy đủ các thông tin hợp lệ (tải ảnh đại diện nếu muốn) và nhấn **"Save"**.
4. Hệ thống kiểm tra dữ liệu đầu vào: `horseName`, `passportNumber`, `microchipNumber` bắt buộc và đúng định dạng BR-019; `passportNumber` & `microchipNumber` không trùng với bất kỳ ngựa chưa xóa mềm nào khác trên toàn hệ thống; `weightKg`/`heightCm` không âm.
5. Hệ thống lưu hồ sơ ngựa mới vào bảng `Horse` (gắn `customer_id = Current Customer ID`), sinh `horseId`, xác nhận `avatarUrl` (nếu có) và cập nhật `created_at`.
6. Hệ thống trả `201 Created` (`"Horse added successfully"`), quay về danh sách ngựa và hiển thị thông báo thành công.

### Alternative Flow

#### ALT-01: Xem chi tiết và Chỉnh sửa hồ sơ Ngựa (Edit Horse)

1. Tại danh sách ngựa, khách hàng chọn một con ngựa và nhấn **"Edit"** (`GET /api/v1/horses/{horseId}`). *(Lưu ý: `LOGISTICS_MANAGER` cũng được quyền gọi API xem chi tiết `GET /api/v1/horses/{horseId}` để đối chiếu khi duyệt đơn).*
2. **Kiểm tra trạng thái Booking đang hoạt động**: Nếu con ngựa đang thuộc ít nhất 1 `Booking` có trạng thái `PENDING` hoặc `APPROVED`, hệ thống **chặn toàn bộ thao tác chỉnh sửa** (`409 HORSE_IN_ACTIVE_BOOKING` / `HORSE_IN_APPROVED_BOOKING`) và hiển thị ở chế độ chỉ đọc (Read-only).
3. Nếu ngựa không thuộc Booking `PENDING`/`APPROVED`, biểu mẫu cho phép cập nhật thông tin sinh học và ảnh đại diện (`PUT /api/v1/horses/{horseId}`), trong khi các trường định danh & hệ thống sau luôn là **Read-only**:
   - `horseId`
   - `passportNumber`
   - `microchipNumber`
   - `createdAt`, `updatedAt`
4. Khách hàng cập nhật thông tin hợp lệ (hoặc tải ảnh đại diện mới) và nhấn **"Update"**.
5. Hệ thống xác thực lại quyền sở hữu, ràng buộc Booking đang hoạt động và lưu thay đổi vào DB (`updated_at = UTC NOW`). Thông báo *"Horse information updated successfully"*.

#### ALT-02: Xóa mềm hồ sơ Ngựa (Delete Horse)

1. Tại danh sách ngựa, khách hàng nhấn **"Delete"** cạnh một con ngựa.
2. Hệ thống hiển thị hộp thoại xác nhận.
3. Khách hàng nhấn **"Confirm"** (`DELETE /api/v1/horses/{horseId}`).
4. Hệ thống kiểm tra: Nếu con ngựa đang thuộc bất kỳ `Booking` nào ở trạng thái **`PENDING` hoặc `APPROVED`**, hệ thống **chặn xóa** và trả `409` (`HORSE_IN_ACTIVE_BOOKING` / `HORSE_IN_APPROVED_BOOKING`).
5. Nếu ngựa không thuộc booking `PENDING`/`APPROVED`, hệ thống thực hiện xóa mềm (`is_deleted = true`, `deleted_at`, `deleted_by_account_id` theo BR-080). Giá trị `passportNumber`/`microchipNumber` của bản ghi đã xóa mềm không còn chặn tạo mới hồ sơ ngựa khác.

### Exception Flow

#### EXC-01: Trùng lặp thông tin định danh (`DUPLICATE_PASSPORT` / `DUPLICATE_MICROCHIP`)

1. Tại bước 4 (Main Flow), nếu `passportNumber` hoặc `microchipNumber` trùng với một con ngựa chưa xóa mềm trên hệ thống.
2. Hệ thống trả lỗi `409 DUPLICATE_PASSPORT` hoặc `409 DUPLICATE_MICROCHIP` và chặn lưu.

#### EXC-02: Ngựa đang nằm trong Booking hoạt động (`PENDING` hoặc `APPROVED`) hoặc truy cập ngựa người khác

1. Khách hàng cố gắng sửa (`PUT`) hoặc xóa (`DELETE`) con ngựa đang thuộc một Booking ở trạng thái `PENDING` hoặc `APPROVED`.
2. Hệ thống chặn thao tác và trả lỗi `409`.
3. Nếu khách hàng cố gắng xem/sửa/xóa ngựa không thuộc quyền sở hữu của mình (`Horse.customer_id != Current Customer ID`), hệ thống trả `404 HORSE_NOT_FOUND`.

## Acceptance Criteria

### AC-001: Thêm mới ngựa thành công với đầy đủ thuộc tính bắt buộc & enum chuẩn

- **Given**: Khách hàng ở màn hình tạo mới ngựa.
- **When**: Nhập hợp lệ `horseName`, `passportNumber` (15 ký tự), `microchipNumber` (15 chữ số), `sex` (`MALE`/`FEMALE`/`GELDING`), `breed`, `dateOfBirth` và nhấn **"Save"**.
- **Then**: Hệ thống trả `201 Created`, tự động cấp `horseId` và hiển thị con ngựa (kèm `avatarUrl` nếu có) trong danh sách sở hữu.

### AC-002: Giới hạn chỉnh sửa thông tin định danh và chặn sửa/xóa khi ngựa nằm trong Booking `PENDING` hoặc `APPROVED`

- **Given**: Khách hàng mở màn hình Edit của một con ngựa.
- **When**: (a) Ngựa chưa tham gia Booking `PENDING`/`APPROVED` và khách hàng kiểm tra trường `horseId`, `passportNumber`, `microchipNumber`; hoặc (b) Ngựa đang nằm trong Booking `PENDING` hoặc `APPROVED` và khách hàng gửi `PUT` hoặc `DELETE`.
- **Then**: Ở (a), `horseId`, `passportNumber`, `microchipNumber` luôn Read-only. Ở (b), hệ thống chặn cả sửa lẫn xóa với mã lỗi `409`.

## References

### TDDs
- TDD-003: Quản lý Hồ sơ Ngựa đua & Động vật (Animal Entity Management)

### Rules
- BR-019: Quy định Định danh & Thông tin Ngựa đua (Passport ID, Microchip Number)

## Non-Functional
- **Security**: Chỉ khách hàng sở hữu mới được xem và sửa thông tin ngựa của họ.
