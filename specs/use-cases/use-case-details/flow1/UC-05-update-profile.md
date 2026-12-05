---
id: UC-05
links:
  depends_on:
    - ref: BR-004
      why: "Giao diện hoạt động trên Web responsive"
    - ref: BR-005
      why: "Phạm vi EU/UK và giao diện tiếng Anh"
    - ref: BR-012
      why: "Trường định danh hồ sơ chỉ được đọc"
    - ref: BR-013
      why: "Định dạng và dung lượng ảnh đại diện"
    - ref: BR-083
      why: "Xác thực OTP khi thay đổi email hồ sơ"
    - ref: ENT-Account
      why: "Trạng thái, email và quyền tài khoản"
    - ref: ENT-Customer
      why: "Thông tin chủ tài khoản Customer"
    - ref: ENT-Employee
      why: "Vai trò và hồ sơ nhân viên"
    - ref: API-F1-TAI-KHOAN
      why: "A9/A10a/A10b cập nhật hồ sơ"
---
# UC-05: Cập nhật hồ sơ cá nhân (Update Profile)

## Metadata

- **Story**: Là Người dùng đã đăng nhập (Logged-in User), tôi muốn xem và chỉnh sửa thông tin hồ sơ cá nhân (`fullName`, `phone`, `address`, `country`, `email`, `avatar`, và đối với Khách hàng còn có `dateOfBirth`, `identityNumber`) trên ứng dụng Web responsive để hồ sơ trên hệ thống luôn chính xác và mới nhất.
- **Context**: UC-05 phục vụ Logged-in User (cả `CUSTOMER` và `EMPLOYEE`) quản lý thông tin cá nhân trên ứng dụng Web responsive (BR-004). Để bảo đảm an toàn dữ liệu và phân quyền, **Vai trò (`Role`)**, mã nhân viên (`employeeCode`), loại tài khoản (`accountType`) hiển thị ở dạng chỉ đọc (`Read-only` - BR-012). Tệp tin ảnh đại diện phải tuân thủ định dạng JPG/PNG và dung lượng tối đa 10MB (BR-013). Mọi giao diện hiển thị bằng Tiếng Anh và sử dụng mã quốc gia chuẩn ISO 3166-1 alpha-2 thuộc 27 nước EU + Vương quốc Anh `GB` (BR-005). Nếu người dùng tự sửa địa chỉ Email, hệ thống không ghi đè ngay mà lưu trạng thái chờ xác thực (`pendingEmail`), gửi mã OTP 6 số đến Email mới và chỉ áp dụng sau khi xác thực OTP thành công (BR-083).
- **Sprint**: 1
- **Priority**: Should
- **Status**: Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập thành công và có phiên làm việc còn hiệu lực.
- Người dùng chuyển tới trang "My Profile" từ menu cá nhân trên Web app.

### Trigger

- Người dùng thực hiện thay đổi thông tin biểu mẫu hoặc tải ảnh đại diện mới và nhấp chọn nút "Save Changes".

## Flow

### Main Flow

1. Người dùng nhấp vào biểu tượng Avatar trên thanh điều hướng (header bar) của Web app và chọn "My Profile".
2. Hệ thống gọi API lấy thông tin hồ sơ cá nhân (`GET /api/v1/accounts/me`).
3. Hệ thống truy vấn CSDL (gộp từ `Account` và `Customer` hoặc `Employee`), trả về thông tin hồ sơ hiện tại (bao gồm `pendingEmail` nếu đang chờ xác thực đổi email) và hiển thị lên biểu mẫu tương ứng với loại tài khoản:
   - **Trường dùng chung (Customer & Employee)**:
     - `avatarUrl` (Ảnh đại diện hiện tại - chỉnh sửa/xóa được)
     - `fullName` (Họ và tên - tối đa 150 ký tự - chỉnh sửa được)
     - `email` (Địa chỉ email - chỉnh sửa được thông qua xác thực OTP 6 số - BR-083)
     - `phone` (Số điện thoại liên hệ - tối đa 30 ký tự - chỉnh sửa được)
     - `address` (Địa chỉ - tối đa 500 ký tự - chỉnh sửa được)
     - `country` (Quốc gia, mã/tên chuẩn ISO 3166-1 alpha-2 - chỉnh sửa được)
     - `role`, `accountType`, `status` (Vai trò & trạng thái tài khoản - **Read-only** - BR-012)
   - **Chỉ hiển thị chỉnh sửa đối với Customer (`PATCH /api/v1/customers/me`)**:
     - `dateOfBirth` (Ngày sinh `YYYY-MM-DD`, không được là ngày tương lai)
     - `identityNumber` (Số giấy tờ định danh, tối đa 100 ký tự)
   - **Chỉ hiển thị Read-only đối với Employee (`PATCH /api/v1/employees/me`)**:
     - `employeeCode` (Mã nhân viên - **Read-only**) và thông tin công việc (`role`, `isActive` do LM quản lý tại UC-06). Nhân viên không tự sửa `dateOfBirth` và `identityNumber` ở màn này.
4. Người dùng chỉnh sửa các trường thông tin cần cập nhật.
5. (Tùy chọn) Người dùng nhấp chọn nút "Change Avatar" và chọn file ảnh từ máy tính/thiết bị (`.jpg`, `.png`, tối đa 10MB - BR-013).
6. Hệ thống hiển thị xem trước (Image Preview) bức ảnh vừa chọn ngay trên màn hình Web.
7. Người dùng nhấn nút **"Save Changes"**.
8. Hệ thống kiểm tra dữ liệu đầu vào phía client (định dạng `email`, độ dài các trường, `dateOfBirth` không ở tương lai, file ảnh `.jpg`/`.png` dung lượng $\le 10\text{MB}$ - BR-013).
9. Hệ thống gửi yêu cầu cập nhật hồ sơ (`multipart/form-data`) theo đúng loại tài khoản:
   - `PATCH /api/v1/customers/me` đối với `CUSTOMER`
   - `PATCH /api/v1/employees/me` đối với `EMPLOYEE`
10. Hệ thống xử lý lưu thông tin:
    - Tải ảnh mới lên dịch vụ lưu trữ (Cloudinary) và cập nhật `Account.avatar_url` (nếu có ảnh mới).
    - Cập nhật các trường hồ sơ thông thường (`fullName`, `phone`, `address`, `country`, và `dateOfBirth`/`identityNumber` đối với Customer) cùng `updated_at` vào CSDL ngay lập tức.
    - **Nếu có gửi `email` mới khác email hiện tại**: Kiểm tra email mới không trùng với tài khoản khác (`409 EMAIL_ALREADY_EXISTS`); giữ nguyên `Account.email` cũ, lưu `pendingEmail` (vào bộ đệm/Redis), sinh mã **OTP 6 số** (hiệu lực 5 phút, tối đa 5 lần thử, cooldown 60s) gửi tới địa chỉ email mới (BR-083).
11. Hệ thống trả về thông tin hồ sơ đã cập nhật (kèm trường `pendingEmail`).
12. Hệ thống cập nhật Avatar/tên mới trên header bar và hiển thị thông báo *"Profile updated successfully."* Nếu có thay đổi Email (`pendingEmail != null`), giao diện hiển thị khung nhập OTP xác thực Email mới; người dùng nhập OTP 6 số (`POST /api/v1/auth/verify-email` với `purpose = EMAIL_CHANGE`), khi xác thực thành công `Account.email` mới chính thức được cập nhật vào CSDL và xóa `pendingEmail`.

### Alternative Flow

#### ALT-01: Xóa ảnh đại diện hiện tại (Remove Avatar)

1. Tại bước 5 của Luồng chính, người dùng nhấp chọn nút **"Remove Avatar"**.
2. Hệ thống đặt lại xem trước về ảnh mặc định của giao diện và đánh dấu cờ xóa ảnh đại diện (`removeAvatar = true` / xóa tham chiếu ảnh).
3. Người dùng nhấn **"Save Changes"**.
4. Hệ thống cập nhật `Account.avatar_url = null` trong cơ sở dữ liệu (hiển thị avatar mặc định trên giao diện) và hiển thị thông báo thành công.

### Exception Flow

#### EXC-01: File ảnh đại diện quá dung lượng hoặc sai định dạng

1. Tại bước 8 hoặc 10 của Luồng chính, file ảnh được chọn có dung lượng lớn hơn 10MB (ví dụ: 12MB) hoặc không phải định dạng JPG/PNG (ví dụ: `.gif`, `.pdf`, `.svg` - BR-013).
2. Hệ thống trả `400 INVALID_FILE` (*"The image must be a JPG or PNG file no larger than 10 MB"*) và hủy xem trước file ảnh lỗi.

#### EXC-02: Định dạng Số điện thoại / Ngày sinh không hợp lệ hoặc Email trùng lặp

1. Tại bước 8 hoặc 10 của Luồng chính:
   - Số điện thoại vượt quá 30 ký tự / sai định dạng, hoặc `dateOfBirth` là ngày tương lai, hoặc sai định dạng Email: hệ thống báo lỗi validation.
   - Nếu `email` mới đã được tài khoản khác sử dụng: hệ thống trả `409 EMAIL_ALREADY_EXISTS` (*"The email address is already in use"*).
2. Người dùng chỉnh sửa lại dữ liệu hợp lệ và nhấn **"Save Changes"**.

#### EXC-03: Gọi sai API phân tách Customer / Employee

1. Người dùng cố tình gọi nhầm endpoint không đúng `accountType` (ví dụ Employee gọi `/customers/me` hoặc ngược lại).
2. Hệ thống chặn quyền và trả về `403 FORBIDDEN`.

## Acceptance Criteria

#### AC-001: Cập nhật hồ sơ và ảnh đại diện thành công trên Web app

- **Given**: Người dùng đã đăng nhập (`CUSTOMER` hoặc `EMPLOYEE`), thay đổi số điện thoại hợp lệ và chọn file ảnh `.jpg` dung lượng 2MB (BR-013).
- **When**: Người dùng nhấn **"Save Changes"**.
- **Then**: Hệ thống tải ảnh mới lên Cloudinary, lưu thông tin mới vào CSDL, cập nhật Avatar trên header bar và hiển thị thông báo *"Profile updated successfully."*

#### AC-002: Chặn tải lên file ảnh sai quy định (> 10MB hoặc sai định dạng)

- **Given**: Người dùng chọn file ảnh có dung lượng **12MB** (vượt quá giới hạn 10MB) hoặc file `.gif` (BR-013).
- **When**: Người dùng chọn file / lưu thay đổi.
- **Then**: Hệ thống từ chối nhận file (`400 INVALID_FILE`), hiển thị lỗi *"The image must be a JPG or PNG file no larger than 10 MB"* và không cho phép lưu.

#### AC-003: Đảm bảo trường Vai trò (Role) và Mã nhân viên là Read-only

- **Given**: Người dùng ở giao diện "My Profile".
- **When**: Kiểm tra trường `Role` (và `employeeCode` đối với Employee) (BR-012).
- **Then**: Các trường này hiển thị ở trạng thái vô hiệu hóa (`disabled` / `read-only`), không cho phép chỉnh sửa trực tiếp từ Profile.

#### AC-004: Xác thực OTP 6 số khi thay đổi Email

- **Given**: Người dùng ở giao diện "My Profile" và nhập địa chỉ Email mới chưa từng được sử dụng.
- **When**: Nhấn **"Save Changes"** và xác thực đúng OTP 6 số gửi về Email mới.
- **Then**: Ở lần Save đầu tiên, các thông tin khác được lưu nhưng `Account.email` vẫn giữ email cũ và trả về `pendingEmail`; ngay sau khi nhập đúng OTP 6 số từ hộp thư mới, hệ thống cập nhật chính thức `Account.email` thành email mới và xóa `pendingEmail` (BR-083).

## References

### TDDs

- TDD-001: Quản trị Tài khoản & Kiến trúc Xác thực Người dùng (User Management & Authentication Architecture)

### Rules

- BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (EU + UK `GB` & English Only)
- BR-012: Quy định Bảo vệ Trường Định danh Hồ sơ (Read-only `Role` / `employeeCode`)
- BR-013: Quy định Định dạng & Dung lượng Ảnh đại diện (Avatar Image Policy: JPG/PNG $\le 10\text{MB}$)
- BR-083: Quy định Xác thực Email qua OTP khi Thay đổi Hồ sơ (Email Verification on Update)

### Dependencies

- Dịch vụ lưu trữ tệp tin (File Storage Service)

## Non-Functional

- Performance: Thời gian xử lý cập nhật hồ sơ và lưu trữ tệp tin $\le 2$ giây.
- Security: Kiểm tra định dạng và tính hợp lệ của tệp tin phía server (BR-013); Mọi giao diện và thông báo bằng Tiếng Anh (`English` - BR-005).
- Compatibility: Vận hành trên Responsive Web App (BR-004).

## Out of Scope

- Phát triển ứng dụng di động riêng (Native/Hybrid Mobile App) (BR-004).
- Thay đổi vai trò (Role) người dùng (chỉ do Admin/Logistics Manager cấp phát).
