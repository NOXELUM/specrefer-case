---
id: UC-04
links:
  depends_on:
    - ref: BR-004
      why: "Giao diện hoạt động trên Web responsive"
    - ref: BR-005
      why: "Phạm vi EU/UK và giao diện tiếng Anh"
    - ref: BR-011
      why: "Chuẩn mật khẩu và xác thực mật khẩu cũ"
    - ref: ENT-Account
      why: "Trạng thái, email và quyền tài khoản"
    - ref: API-F1-TAI-KHOAN
      why: "A11 đổi mật khẩu đã đăng nhập"
---
# UC-04: Thay đổi mật khẩu (Change Password)

## Metadata

- **Story**: Là Người dùng đã đăng nhập (Logged-in User), tôi muốn thay đổi mật khẩu cá nhân từ mục Cài đặt tài khoản trên ứng dụng Web responsive để tăng cường tính an toàn và bảo mật cho tài khoản của mình.
- **Context**: UC-04 cho phép Logged-in User chủ động cập nhật mật khẩu định kỳ hoặc khi nghi ngờ mật khẩu bị lộ trên giao diện Web responsive (BR-004). Hệ thống yêu cầu xác thực mật khẩu hiện tại trước khi áp dụng mật khẩu mới (BR-011). Tất cả các giao diện và thông báo phản hồi được hiển thị bằng Tiếng Anh (BR-005).
- **Sprint**: 1
- **Priority**: Should
- **Status**: Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập thành công và có phiên làm việc còn hiệu lực (`accessToken`).
- Tài khoản hiện đã có mật khẩu cục bộ (Khách hàng đăng ký bằng Email/Mật khẩu hoặc Nhân sự nội bộ do LM cấp phát). *(Trường hợp tài khoản chỉ đăng ký qua Google OAuth chưa thiết lập mật khẩu cục bộ sẽ sử dụng chức năng Quên/Đặt mật khẩu qua OTP ở UC-03).*
- Người dùng truy cập giao diện Web Cài đặt tài khoản (Account Settings) $\rightarrow$ Bảo mật (Security) $\rightarrow$ Thay đổi mật khẩu (Change Password).

### Trigger

- Người dùng điền đầy đủ các thông tin mật khẩu và nhấp chọn nút "Update Password".

## Flow

### Main Flow

1. Người dùng chuyển đến mục Account Settings $\rightarrow$ Security $\rightarrow$ Change Password trên ứng dụng Web responsive.
2. Hệ thống hiển thị biểu mẫu Đổi mật khẩu gồm 3 trường nhập liệu: Current Password (Mật khẩu hiện tại), New Password (Mật khẩu mới), Confirm New Password (Xác nhận mật khẩu mới).
3. Người dùng nhập Mật khẩu hiện tại, Mật khẩu mới và Nhập lại mật khẩu mới vào các trường tương ứng.
4. Người dùng nhấn nút "Update Password".
5. Hệ thống kiểm tra dữ liệu đầu vào phía client: các trường không được để rỗng, Mật khẩu mới và Mật khẩu xác nhận phải trùng khớp, Mật khẩu mới đạt tiêu chuẩn độ dài/ký tự (BR-011).
6. Hệ thống gửi yêu cầu đổi mật khẩu lên server (`PUT /api/v1/accounts/me/password`) kèm `accessToken` trong header `Authorization` (`currentPassword`, `newPassword`, `confirmPassword`).
7. Hệ thống xác thực danh tính người dùng, kiểm tra đối chiếu `currentPassword` với `password_hash` lưu trong CSDL (BR-011).
8. Hệ thống kiểm tra `newPassword == confirmPassword`, đạt chuẩn bảo mật và khác `currentPassword` (BR-011).
9. Hệ thống mã hóa `newPassword`, cập nhật `password_hash` và `updated_at` vào bảng `Account`.
10. Hệ thống trả về `200 OK` (`"Password changed successfully"`, `value: null`), đồng thời giữ nguyên phiên làm việc hiện tại (không trả `401` hay tự đăng xuất).
11. Hệ thống hiển thị thông báo thành công: `"Password changed successfully"` và xóa trắng dữ liệu trong biểu mẫu đổi mật khẩu.

### Alternative Flow

- N/A (Quy trình thực hiện trực tiếp).

### Exception Flow

#### EXC-01: Mật khẩu hiện tại nhập không chính xác

1. Tại bước 7 của Luồng chính, `currentPassword` người dùng nhập không khớp với `password_hash` trong CSDL (BR-011).
2. Hệ thống trả về lỗi HTTP **`400 BAD_REQUEST`** (`CURRENT_PASSWORD_INCORRECT` — *"The current password is incorrect"*) — **không trả `401`** để giao diện không hiểu nhầm là hết phiên đăng nhập.
3. Hệ thống không cập nhật CSDL và giữ nguyên thông tin để người dùng nhập lại `currentPassword`.

#### EXC-02: Mật khẩu mới không đạt độ an toàn hoặc trùng với mật khẩu hiện tại

1. Tại bước 5 hoặc 8 của Luồng chính, Mật khẩu mới không đáp ứng chính sách an toàn (dưới 8 ký tự, thiếu chữ hoa/chữ số/ký tự đặc biệt) hoặc giống hệt Mật khẩu hiện tại (BR-011).
2. Hệ thống hiển thị lỗi: "New password must be at least 8 characters long, contain uppercase, lowercase, numbers, special characters, and be different from your current password."
3. Người dùng chỉnh sửa lại Mật khẩu mới hợp lệ và nhấn "Update Password".

#### EXC-03: Mật khẩu mới và Mật khẩu xác nhận không trùng khớp

1. Tại bước 5 của Luồng chính, ô New Password và Confirm New Password có giá trị khác nhau.
2. Hệ thống hiển thị lỗi dưới ô Confirm New Password: "Passwords do not match." và chặn gửi yêu cầu lên server.

## Acceptance Criteria

#### AC-001: Thay đổi mật khẩu thành công trên Web app

- **Given**: Người dùng đã đăng nhập trên ứng dụng Web responsive, nhập đúng Mật khẩu hiện tại và Mật khẩu mới hợp lệ khác mật khẩu cũ (BR-011).
- **When**: Người dùng nhấn "Update Password".
- **Then**: Hệ thống cập nhật thành công mật khẩu mới vào cơ sở dữ liệu và hiển thị thông báo "Password updated successfully."

#### AC-002: Chặn đổi mật khẩu khi sai Mật khẩu hiện tại

- **Given**: Người dùng nhập sai Mật khẩu hiện tại nhưng Mật khẩu mới hợp lệ.
- **When**: Người dùng nhấn "Update Password".
- **Then**: Hệ thống từ chối cập nhật cơ sở dữ liệu với mã lỗi `400 CURRENT_PASSWORD_INCORRECT` (*"The current password is incorrect"* — không trả `401`) (BR-011).

#### AC-003: Chặn đổi mật khẩu khi Mật khẩu mới giống Mật khẩu cũ

- **Given**: Người dùng nhập đúng Mật khẩu hiện tại nhưng ô Mật khẩu mới nhập giống hệt Mật khẩu hiện tại.
- **When**: Người dùng nhấn "Update Password".
- **Then**: Hệ thống từ chối cập nhật và hiển thị thông báo yêu cầu Mật khẩu mới phải khác Mật khẩu hiện tại (BR-011).

## References

### TDDs

- TDD-001: Quản trị Tài khoản & Kiến trúc Xác thực Người dùng (User Management & Authentication Architecture)

### Rules

- BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (European Scope & English Only)
- BR-011: Quy định Tiêu chuẩn Mật khẩu & Xác thực Mật khẩu Hiện tại

### Dependencies

- Dịch vụ xác thực phiên làm việc

## Non-Functional

- Performance: Thời gian phản hồi xử lý đổi mật khẩu $\le 1.5$ giây.
- Security: Bảo mật mật khẩu lưu trữ theo chuẩn an toàn; Mọi giao diện và thông báo bằng Tiếng Anh (`English` - BR-005).
- Compatibility: Vận hành trên nền tảng Web đáp ứng (Responsive Web App - BR-004).

## Out of Scope

- Phát triển ứng dụng di động riêng (Native/Hybrid Mobile App) (BR-004).
- Thay đổi mật khẩu cho tài khoản người dùng khác (chức năng Quản trị viên).
