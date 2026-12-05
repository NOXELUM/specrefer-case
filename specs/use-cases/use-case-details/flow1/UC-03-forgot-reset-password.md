---
id: UC-03
links:
  depends_on:
    - ref: BR-004
      why: "Giao diện hoạt động trên Web responsive"
    - ref: BR-005
      why: "Phạm vi EU/UK và giao diện tiếng Anh"
    - ref: BR-007
      why: "Thông báo lỗi xác thực không lộ thông tin"
    - ref: BR-009
      why: "Khôi phục mật khẩu bằng OTP Redis"
    - ref: BR-010
      why: "Thời gian chờ gửi lại OTP"
    - ref: BR-011
      why: "Chuẩn mật khẩu mới khi khôi phục"
    - ref: ENT-Account
      why: "Trạng thái, email và quyền tài khoản"
    - ref: ENT-RefreshToken
      why: "Lưu và thu hồi phiên đăng nhập"
    - ref: API-F1-TAI-KHOAN
      why: "A6/A7/A3 khôi phục mật khẩu qua OTP"
---
# UC-03: Quên / Khôi phục mật khẩu (Forgot / Reset Password)

## Metadata

- **Story**: Là Người dùng (Khách hàng hoặc Nhân viên chưa đăng nhập), khi bị quên mật khẩu, tôi muốn yêu cầu gửi mã OTP 6 chữ số khôi phục mật khẩu qua Email trên ứng dụng Web responsive để tự thiết lập mật khẩu mới và lấy lại quyền truy cập hệ thống.
- **Context**: UC-03 hỗ trợ Khách (Guest/Customer có mật khẩu) và Nhân sự nội bộ chưa đăng nhập khôi phục mật khẩu an toàn qua Email giao dịch bằng **mã OTP 6 chữ số lưu trong Redis** (hiệu lực **5 phút / 300 giây**, nhập sai tối đa **5 lần**, cooldown gửi lại **60 giây**) trên ứng dụng Web responsive (BR-004, BR-009, BR-010). Để ngăn chặn hành vi dò quét danh sách Email, hệ thống luôn trả phản hồi `200 OK` chung bất kể Email có tồn tại trong CSDL hay không (BR-007). Sau khi đặt lại mật khẩu thành công, toàn bộ các `RefreshToken` cũ bị thu hồi bắt buộc đăng nhập lại. Hệ thống không sử dụng SMS hay cuộc gọi thoại cho tính năng này.
- **Sprint**: 1
- **Priority**: Must
- **Status**: Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng truy cập màn hình Đăng nhập của ứng dụng Web responsive trên trình duyệt máy tính hoặc thiết bị di động (BR-004).
- Người dùng có địa chỉ Email đã từng đăng ký/cấp phát trên hệ thống.

### Trigger

- Người dùng nhấp vào liên kết "Forgot Password?" (Quên mật khẩu?) tại màn hình Đăng nhập của Web app.

## Flow

### Main Flow

1. Người dùng nhấp chọn liên kết **"Forgot Password?"**.
2. Hệ thống hiển thị giao diện Web **"Forgot Password"** gồm ô nhập Email và nút **"Send OTP"**.
3. Người dùng nhập Email tài khoản của mình và nhấn **"Send OTP"**.
4. Hệ thống kiểm tra định dạng Email phía client.
5. Hệ thống gửi yêu cầu khôi phục mật khẩu lên server (`POST /api/v1/auth/forgot-password`).
6. Hệ thống truy vấn cơ sở dữ liệu kiểm tra sự tồn tại của Email (`Account.is_deleted = false` và `status = ACTIVE`):
   - Nếu Email tồn tại và đủ điều kiện: Hệ thống sinh **mã OTP 6 chữ số** ngẫu nhiên, lưu vào **Redis** kèm thời hạn hiệu lực **5 phút (300 giây)** và giới hạn **tối đa 5 lần nhập sai** (cùng cooldown gửi lại 60 giây - BR-010), sau đó gửi Email chứa mã OTP tới người dùng (BR-009).
   - Nếu Email không tồn tại: Hệ thống bỏ qua bước gửi Email nhưng vẫn tiếp tục bước 7 (không tiết lộ sự tồn tại của tài khoản - BR-007).
7. Hệ thống trả về `200 OK` (*"If the email exists, an OTP has been sent"*) và mở giao diện nhập OTP & mật khẩu mới.
8. Người dùng kiểm tra hộp thư Email để lấy mã OTP 6 chữ số.
9. Trên màn hình **"Reset Password"**, người dùng nhập:
   - `otp` (Mã OTP 6 chữ số)
   - `newPassword` (Mật khẩu mới - tuân thủ chuẩn bảo mật BR-011)
   - `confirmPassword` (Xác nhận mật khẩu mới)
   và nhấn **"Reset Password"** (`POST /api/v1/auth/reset-password`).
10. Hệ thống xác thực mã OTP trong Redis (tồn tại, còn hạn 5 phút và chưa vượt quá 5 lần nhập sai - BR-009) và kiểm tra `newPassword == confirmPassword`, đạt tiêu chuẩn bảo mật.
11. Hệ thống cập nhật mật khẩu mới đã băm (`password_hash`) vào `Account`, xóa mã OTP khỏi Redis (chỉ dùng 1 lần), đồng thời **thu hồi toàn bộ các `RefreshToken` đang hoạt động** của tài khoản để buộc đăng nhập lại trên mọi thiết bị.
12. Hệ thống hiển thị thông báo *"Password reset successful. Please log in again"* và điều hướng người dùng quay lại màn hình Đăng nhập (UC-02).

### Alternative Flow

#### ALT-01: Yêu cầu gửi lại mã OTP khôi phục (Resend OTP)

1. Tại bước 9 của Luồng chính, nếu sau **60 giây** người dùng chưa nhận được Email hoặc OTP hết hạn, người dùng nhấn nút **"Resend OTP"** (`POST /api/v1/auth/resend-otp` với `purpose = PASSWORD_RESET`).
2. Hệ thống kiểm tra giới hạn cooldown 60 giây (Rate limit - BR-010), hủy mã OTP cũ trong Redis, tạo OTP 6 chữ số mới (TTL 5 phút, reset số lần thử) và gửi lại qua Email.
3. Người dùng tiếp tục từ bước 8 của Luồng chính.

### Exception Flow

#### EXC-01: Format Email không hợp lệ

1. Tại bước 4 của Luồng chính, Email nhập vào sai định dạng syntax.
2. Hệ thống hiển thị thông báo lỗi ngay dưới ô nhập: "Please enter a valid email address." và chặn gửi yêu cầu.

#### EXC-02: Mã OTP không hợp lệ, hết hạn hoặc nhập sai quá 5 lần

1. Tại bước 10 của Luồng chính:
   - OTP sai (dưới 5 lần): hệ thống trả `400 OTP_INVALID`, tăng biến đếm sai trong Redis.
   - Nhập sai quá **5 lần**: Redis lập tức hủy mã OTP hiện tại, hệ thống trả `429 OTP_TOO_MANY_ATTEMPTS` (*"Too many failed attempts. Please request a new OTP"*).
   - OTP quá 5 phút: hệ thống trả `400 OTP_EXPIRED` (*"The OTP has expired"*).
   - Bấm gửi lại trước 60 giây: hệ thống trả `429 OTP_RESEND_TOO_SOON`.
2. Người dùng yêu cầu gửi mã OTP mới (sau cooldown 60s) để thực hiện lại.

#### EXC-03: Mật khẩu mới không đạt chuẩn hoặc xác nhận không khớp

1. Tại bước 9 hoặc 10 của Luồng chính, mật khẩu mới không đáp ứng tiêu chuẩn an toàn hoặc `confirmPassword` không khớp (`400 PASSWORD_MISMATCH`).
2. Hệ thống hiển thị cảnh báo lỗi rõ ràng để người dùng nhập lại và nhấn **"Reset Password"**.

## Acceptance Criteria

#### AC-001: Khôi phục mật khẩu thành công qua OTP 6 chữ số trên Web app

- **Given**: Người dùng có tài khoản `ACTIVE` với email `<EMAIL_10>`.
- **When**: Người dùng yêu cầu quên mật khẩu, nhập đúng mã OTP 6 chữ số nhận trong Email (trong vòng 5 phút) cùng mật khẩu mới hợp lệ (BR-009).
- **Then**: Hệ thống lưu mật khẩu mới, xóa OTP khỏi Redis, thu hồi toàn bộ `RefreshToken` cũ và chuyển hướng về trang Login với thông báo thành công.

#### AC-002: Bảo mật thông tin Email khi nhập Email không tồn tại

- **Given**: Người dùng nhập email `<EMAIL_11>` không có trong cơ sở dữ liệu hệ thống.
- **When**: Người dùng nhấn **"Send OTP"**.
- **Then**: Hệ thống vẫn trả `200 OK` và hiển thị thông báo chung *"If the email exists, an OTP has been sent"*, không gửi Email và không tiết lộ sự không tồn tại của tài khoản (BR-007).

#### AC-003: Chặn sử dụng OTP hết hạn hoặc nhập sai quá 5 lần

- **Given**: Mã OTP 6 số được sinh lúc `09:00:00` (TTL 5 phút, hết hạn lúc `09:05:00`) hoặc đang còn hạn nhưng đã nhập sai 5 lần (BR-009).
- **When**: Người dùng gửi OTP lúc `09:05:01` hoặc nhập sai lần thứ 6.
- **Then**: Hệ thống từ chối đổi mật khẩu, trả `400 OTP_EXPIRED` hoặc `429 OTP_TOO_MANY_ATTEMPTS` (hủy mã OTP cũ trong Redis) và yêu cầu xin mã mới sau cooldown 60 giây.

## References

### TDDs

- TDD-001: Quản trị Tài khoản & Kiến trúc Xác thực Người dùng (User Management & Authentication Architecture)

### Rules

- BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (EU + UK `GB` & English Only)
- BR-007: Quy định Thông báo Lỗi Bảo mật khi Đăng nhập Không Thành công
- BR-009: Quy định Khôi phục Mật khẩu qua OTP 6 Số trên Redis
- BR-010: Quy định Giới hạn Tần suất Yêu cầu OTP (Rate Limiting 60s)
- BR-011: Quy định Tiêu chuẩn Mật khẩu

### Dependencies

- Dịch vụ bộ nhớ đệm Redis (lưu trữ OTP) & Dịch vụ gửi Email giao dịch

## Non-Functional

- Performance: Thời gian phản hồi gửi Email chứa OTP $\le 3$ giây kể từ khi nhấn yêu cầu.
- Security: Mã OTP 6 số lưu trên Redis với TTL tối đa 5 phút (300s), dùng 1 lần, hủy sau 5 lần sai (BR-009); thu hồi toàn bộ RefreshToken sau khi reset; giao diện và Email bằng Tiếng Anh (`English` - BR-005).
- Compatibility: Vận hành trên Responsive Web App (BR-004).

## Out of Scope

- Phát triển ứng dụng di động riêng (Native/Hybrid Mobile App) (BR-004).
- Gửi mã OTP khôi phục qua SMS hoặc cuộc gọi thoại.
- Khôi phục mật khẩu bằng câu hỏi bảo mật.
