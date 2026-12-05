---
id: UC-01
links:
  depends_on:
    - ref: BR-001
      why: "Đăng ký, đăng nhập Customer và xác thực OTP"
    - ref: BR-004
      why: "Giao diện hoạt động trên Web responsive"
    - ref: BR-005
      why: "Phạm vi EU/UK và giao diện tiếng Anh"
    - ref: BR-010
      why: "Thời gian chờ gửi lại OTP"
    - ref: BR-011
      why: "Chuẩn mật khẩu khi Customer đăng ký"
    - ref: BR-016
      why: "Sinh mã Customer CUS-XXXX-XXX"
    - ref: ENT-Account
      why: "Trạng thái, email và quyền tài khoản"
    - ref: ENT-Customer
      why: "Thông tin chủ tài khoản Customer"
    - ref: ENT-RefreshToken
      why: "Thu hồi token khi liên kết Google chưa xác thực"
    - ref: API-F1-TAI-KHOAN
      why: "A1/A1b/A2/A3 đăng ký và xác thực email"
---
# UC-01: Đăng ký tài khoản khách hàng (Customer Registration)

## Metadata

- **Story**: Là Khách (Guest), tôi muốn đăng ký tài khoản trực tuyến qua Email/Mật khẩu (xác thực OTP 6 số) hoặc qua Tài khoản Google (Google OAuth 2.0) trên ứng dụng Web responsive để có thể truy cập hệ thống và khởi tạo các yêu cầu vận chuyển ngựa đua trong khu vực Châu Âu & Vương quốc Anh.
- **Context**: UC-01 phục vụ Khách hàng (Guest $\rightarrow$ Customer) đăng ký tài khoản trên nền tảng Responsive Web App (BR-004) trong phạm vi 27 quốc gia EU + Vương quốc Anh (`GB`, mã ISO 3166-1 alpha-2) và giao diện Tiếng Anh (BR-005). Hệ thống hỗ trợ hai hình thức đăng ký (BR-001): (1) Email/Mật khẩu kèm xác thực OTP 6 số lưu trong Redis (hiệu lực 5 phút, tối đa 5 lần nhập sai, gửi lại tối thiểu sau 60 giây), và (2) Đăng nhập/đăng ký nhanh qua Google OAuth 2.0. Khi tạo mới, hệ thống khởi tạo 1 `Account` (`account_type = CUSTOMER`) và 1 `Customer` kèm mã định danh `CUS-XXXX-XXX` (BR-016). Nhân sự nội bộ không tự đăng ký mà do Logistics Manager cấp phát (BR-002, UC-06).
- **Sprint**: 1
- **Priority**: Must
- **Status**: Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Khách hàng truy cập cổng thông tin hệ thống trên ứng dụng Web đáp ứng (Responsive Web App) thông qua trình duyệt web trên máy tính, điện thoại hoặc máy tính bảng (BR-004).
- Khách hàng chưa đăng nhập và sở hữu địa chỉ Email hợp lệ hoặc Tài khoản Google (`@gmail.com` / Google Workspace) đang hoạt động.

### Trigger

- Khách hàng chọn **"Sign Up"** (điền biểu mẫu đăng ký bằng Email/Mật khẩu) hoặc nhấp chọn **"Continue with Google" / "Sign Up with Google"** trên màn hình đăng ký/đăng nhập của Web app.

## Flow

### Main Flow: Đăng ký qua Email & Mật khẩu kèm xác thực OTP (Email/Password + Redis OTP)

1. Khách hàng truy cập màn hình Đăng ký (`Sign Up`) của ứng dụng Web responsive.
2. Khách hàng nhập đầy đủ thông tin bắt buộc (`POST /api/v1/auth/register`):
   - `fullName` (Họ và tên, tối đa 150 ký tự)
   - `email` (Địa chỉ email đăng nhập, duy nhất trong toàn hệ thống)
   - `password` và `confirmPassword` (Mật khẩu tối thiểu 8 ký tự, gồm chữ hoa, chữ thường, số và ký tự đặc biệt - BR-011)
   - `phone` (Số điện thoại liên hệ, tối đa 30 ký tự - tùy chọn khi đăng ký nhanh, bổ sung được ở UC-05)
   - `address` (Địa chỉ, tối đa 500 ký tự - tùy chọn khi đăng ký nhanh)
   - `country` (Quốc gia thuộc 27 nước EU hoặc Vương quốc Anh `GB` theo chuẩn ISO 3166-1 alpha-2 - BR-005 - tùy chọn khi đăng ký nhanh)
3. Khách hàng nhấn nút **"Create Account"**.
4. Hệ thống kiểm tra dữ liệu đầu vào (định dạng email, độ mạnh mật khẩu, khớp `confirmPassword`, quốc gia hợp lệ).
5. Hệ thống kiểm tra Email chưa tồn tại trong CSDL (`Account`), khởi tạo giao dịch nguyên tử:
   - Mã hóa mật khẩu (`password_hash`), tạo bản ghi `Account` với `account_type = CUSTOMER`, `status = ACTIVE`, `email_verified_at = null`.
   - Sinh mã khách hàng duy nhất `customer_code` định dạng `CUS-XXXX-XXX` (BR-016) và tạo bản ghi `Customer`.
   - Sinh mã **OTP 6 chữ số** ngẫu nhiên, lưu vào **Redis** với TTL **5 phút (300 giây)**, bộ đếm nhập sai tối đa **5 lần**, và cooldown gửi lại **60 giây**; gửi Email chứa mã OTP tới khách hàng.
6. Hệ thống chuyển sang màn hình nhập mã OTP xác thực Email (`Verify Email`).
7. Khách hàng kiểm tra hộp thư, nhập mã OTP 6 chữ số và nhấn **"Verify Email"** (`POST /api/v1/auth/verify-email`).
8. Hệ thống đối chiếu mã OTP trong Redis:
   - Nếu hợp lệ: đánh dấu `email_verified_at = UTC NOW` trên `Account`, xóa khóa OTP khỏi Redis, hiển thị thông báo *"Email verified successfully"* và điều hướng về màn hình Đăng nhập (UC-02).

### Alternative Flow

#### ALT-01: Đăng ký / Đăng nhập nhanh qua Google OAuth 2.0

1. Tại màn hình Đăng ký / Đăng nhập, khách hàng nhấp chọn nút **"Continue with Google"** (hoặc **Google One-Tap**).
2. Hệ thống chuyển hướng trình duyệt sang cửa sổ xác thực ủy quyền của Google (Google OAuth 2.0).
3. Khách hàng chọn tài khoản Google và đồng ý chia sẻ thông tin hồ sơ cơ bản (`Email`, `Full Name`, `Avatar`).
4. Google trả về `ID Token` hợp lệ cho hệ thống (`POST /api/v1/auth/oauth/google`).
5. Hệ thống xác thực `ID Token` (RS256/JWKS), truy vấn CSDL theo `Email`:
   - **Nếu Email chưa tồn tại trong CSDL**: Hệ thống tạo `Account` (`account_type = CUSTOMER`, `status = ACTIVE`, `email_verified_at = UTC NOW`, lưu định danh Google `subject`) và khởi tạo `Customer` với `customer_code = CUS-XXXX-XXX`, lấy `fullName`, `avatarUrl` từ Google.
   - **Nếu Email đã tồn tại ở trạng thái đã xác thực (`email_verified_at != null`) và `status = ACTIVE`**: Liên kết (nếu chưa gắn Google `subject`) và cho phép đăng nhập thẳng.
   - **Bảo mật liên kết tài khoản chưa xác thực (Account Takeover Guard)**: Nếu Email đã tồn tại dưới dạng đăng ký Email/Mật khẩu **nhưng chưa xác thực OTP** (`email_verified_at == null`), khi đăng nhập bằng Google OAuth thành công, hệ thống **bắt buộc ghi đè `password_hash` bằng giá trị ngẫu nhiên an toàn (vô hiệu hóa mật khẩu cũ do kẻ xấu có thể đã đặt trước)**, thu hồi toàn bộ `RefreshToken` cũ, đánh dấu `email_verified_at = UTC NOW` và gắn kết tài khoản với Google `subject` hợp lệ.
6. Hệ thống cấp cặp JWT Session Token (`accessToken` 15 phút, `refreshToken` 7 ngày) và điều hướng vào Trang chủ Khách hàng (`Customer Dashboard`).

#### ALT-02: Gửi lại mã OTP xác thực Email (Resend OTP)

1. Tại bước 7 của Luồng chính, nếu khách hàng chưa nhận được OTP hoặc OTP đã hết hạn, sau tối thiểu **60 giây** khách hàng nhấn **"Resend OTP"** (`POST /api/v1/auth/resend-otp` với `purpose = EMAIL_VERIFICATION`).
2. Hệ thống kiểm tra cooldown 60 giây trong Redis, hủy mã OTP cũ, sinh mã OTP 6 chữ số mới (TTL 5 phút, reset bộ đếm nhập sai) và gửi lại qua Email.

### Exception Flow

#### EXC-01: Email đã được đăng ký hoặc mật khẩu không hợp lệ

1. Tại bước 4 hoặc 5 của Luồng chính, Email đã tồn tại trong CSDL hoặc mật khẩu không khớp/không đạt chuẩn bảo mật.
2. Hệ thống từ chối đăng ký và trả lỗi tương ứng (`409 EMAIL_ALREADY_EXISTS` hoặc `400 VALIDATION_ERROR`).

#### EXC-02: Mã OTP sai, hết hạn hoặc vượt quá 5 lần thử / gửi lại quá sớm

1. Tại bước 8 của Luồng chính (hoặc ALT-02):
   - Nhập sai OTP (< 5 lần): trả `400 OTP_INVALID`, tăng biến đếm lỗi trong Redis.
   - Nhập sai quá **5 lần**: Redis hủy bỏ ngay mã OTP hiện tại, trả `429 OTP_TOO_MANY_ATTEMPTS` (*"Too many failed attempts. Please request a new OTP"*).
   - OTP hết hạn sau 5 phút: trả `400 OTP_EXPIRED`.
   - Gửi lại OTP trước 60 giây: trả `429 OTP_RESEND_TOO_SOON`.

#### EXC-03: Khách hàng hủy hoặc lỗi xác thực Google OAuth

1. Tại bước 3 hoặc 4 của ALT-01, khách hàng nhấn "Cancel" (`access_denied`) hoặc `ID Token` của Google không hợp lệ/gián đoạn.
2. Hệ thống giữ nguyên ở trang Đăng ký / Đăng nhập và hiển thị thông báo: *"Google authentication was canceled. Please try again."* hoặc *"Unable to authenticate with Google at this time. Please try again later."*

#### EXC-04: Tài khoản khớp với Email đang bị khóa (`SUSPENDED` / `INACTIVE`)

1. Tại ALT-01, địa chỉ Email Google trùng khớp với một tài khoản có `status = SUSPENDED` hoặc `INACTIVE`.
2. Hệ thống từ chối cấp JWT Token (`403 ACCOUNT_SUSPENDED` / `ACCOUNT_INACTIVE`) và hiển thị thông báo tương ứng.

## Acceptance Criteria

#### AC-001: Đăng ký và xác thực thành công qua Email/Mật khẩu + OTP 6 số

- **Given**: Khách hàng chưa có tài khoản nhập đầy đủ thông tin hợp lệ trên form Sign Up (quốc gia thuộc EU hoặc `GB`).
- **When**: Nhấn "Create Account", nhận mã OTP 6 số qua Email và nhập đúng mã trong vòng 5 phút.
- **Then**: Hệ thống tạo `Account` (`CUSTOMER`, `ACTIVE`, `email_verified_at` được ghi nhận) và `Customer` (`CUS-XXXX-XXX`), xóa OTP khỏi Redis và chuyển về màn hình Đăng nhập.

#### AC-002: Đăng ký và đăng nhập thành công qua Google OAuth 2.0 (kèm bảo vệ chống chiếm đoạt tài khoản chưa xác thực)

- **Given**: Khách hàng chọn "Continue with Google" trên Web app.
- **When**: Hoàn tất ủy quyền với Google OAuth 2.0.
- **Then**: Nếu là email mới, hệ thống tự động tạo tài khoản `CUSTOMER` (`ACTIVE`, `CUS-XXXX-XXX`, `email_verified_at != null`) và cấp JWT Token. Nếu trùng với tài khoản Email/Mật khẩu chưa verify trước đó, hệ thống reset mật khẩu cũ sang hash ngẫu nhiên và thu hồi mọi token cũ trước khi cho đăng nhập.

#### AC-003: Chặn OTP sai quá 5 lần hoặc hết hạn 5 phút

- **Given**: Khách hàng nhận OTP xác thực Email có hiệu lực 5 phút.
- **When**: Nhập sai liên tiếp quá 5 lần hoặc nhập sau khi hết hạn 5 phút.
- **Then**: Hệ thống trả `429 OTP_TOO_MANY_ATTEMPTS` (hủy mã OTP trong Redis) hoặc `400 OTP_EXPIRED` và yêu cầu gửi lại mã mới (tôn trọng cooldown 60 giây).

## References

### TDDs

- TDD-001: Quản trị Tài khoản & Kiến trúc Xác thực Người dùng (User Management & Authentication Architecture)

### Rules

- BR-001: Đăng ký & Đăng nhập Khách hàng qua Google Account & Email/Mật khẩu
- BR-002: Cấp phát Tài khoản Nhân sự Nội bộ (EMP-CODE)
- BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (EU + UK `GB` & English Only)
- BR-011: Quy định Tiêu chuẩn Mật khẩu
- BR-016: Quy định Mã Định danh (CUS-XXXX-XXX)

### Dependencies

- Dịch vụ xác thực Google Identity Services (Google OAuth 2.0 API)
- Dịch vụ bộ nhớ đệm Redis (lưu trữ OTP 6 số) & Dịch vụ gửi Email giao dịch

## Non-Functional

- Performance: Thời gian phản hồi đăng ký/xác thực Google và khởi tạo phiên $\le 2$ giây.
- Security: Mật khẩu băm an toàn; OTP 6 số lưu Redis TTL 5 phút, tối đa 5 lần thử, cooldown 60s; xác thực Google `ID Token` bằng RS256/JWKS; ngôn ngữ giao diện Tiếng Anh (`English`).
- Compatibility: Responsive Web App trên trình duyệt máy tính, máy tính bảng và điện thoại di động.

## Out of Scope

- Phát triển ứng dụng di động độc lập (Native/Hybrid Mobile App - BR-004).
- Tự đăng ký cho nhân sự nội bộ (do Logistics Manager cấp phát tại UC-06 - BR-002).
- Xác thực đăng ký bằng OTP SMS hoặc cuộc gọi điện thoại.
