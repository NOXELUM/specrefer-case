# UC-02: Đăng nhập và phân quyền (Login & Role-Based Authorization)

## Metadata

- **Story**: Là Khách (Guest) hoặc Người dùng đã đăng nhập (Logged-in User), tôi muốn đăng nhập vào ứng dụng Web responsive bằng Email/Password hoặc Google Account để hệ thống xác thực danh tính, cấp phiên làm việc và điều hướng trực tiếp đến giao diện chức năng phù hợp với vai trò của tôi.
- **Context**: UC-02 là cổng xác thực chính cho các tác nhân hệ thống trên nền tảng Responsive Web App. Khách (Guest) có thể chọn đăng nhập qua Google Account (`POST /api/v1/auth/oauth/google`) hoặc Email/Password (`POST /api/v1/auth/login`). Nhân sự nội bộ được Logistics Manager cấp tài khoản để đăng nhập bằng Email/Password. Sau khi xác thực thành công, hệ thống phân quyền tự động dựa trên vai trò của người dùng thành Logged-in User với các role tương ứng, đồng thời cấp `accessToken` (15 phút) và `refreshToken` (7 ngày). Hệ thống kiểm tra xác thực Email (`email_verified_at`), trạng thái tài khoản (`ACTIVE`), trạng thái làm việc của nhân sự (`Employee.is_active = true`), áp dụng thông báo lỗi bảo mật chung (`401 INVALID_CREDENTIALS`), tự động khóa tài khoản tạm thời khi nhập sai 5 lần liên tiếp trong 15 phút và hiển thị duy nhất ngôn ngữ Tiếng Anh.
- **Sprint**: 1
- **Priority**: Must
- **Status**: Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã có tài khoản tồn tại trên cơ sở dữ liệu ở trạng thái hoạt động.
- Người dùng truy cập trang Đăng nhập hệ thống trên trình duyệt Web của máy tính, điện thoại hoặc máy tính bảng.

### Trigger

- Người dùng nhập thông tin xác thực (Email, Mật khẩu) hoặc nhấp chọn "Continue with Google" trên màn hình Đăng nhập.

## Flow

### Main Flow

1. Người dùng truy cập màn hình Đăng nhập của ứng dụng Web responsive.
2. Với Khách hàng (Customer): Có thể nhấp chọn **"Continue with Google"** (`POST /api/v1/auth/oauth/google`, xử lý theo / ALT-01) hoặc nhập Email & Password. Với Nhân sự nội bộ (Employee): Nhập Email và Password được Logistics Manager cấp phát.
3. Người dùng nhập Email, Password và nhấn nút **"Sign In"**.
4. Hệ thống kiểm tra dữ liệu đầu vào phía client (Email không rỗng và đúng định dạng, Mật khẩu không rỗng).
5. Hệ thống gửi thông tin xác thực đăng nhập lên hệ thống (`POST /api/v1/auth/login`).
6. Hệ thống truy vấn cơ sở dữ liệu tìm kiếm tài khoản theo Email (`is_deleted = false`) và kiểm tra tính chính xác của mật khẩu.
7. Hệ thống kiểm tra điều kiện kích hoạt tài khoản:
   - Đối với tài khoản đăng ký Email/Mật khẩu: bắt buộc đã xác thực Email (`email_verified_at != null`, nếu chưa sẽ chặn với `403 ACCOUNT_NOT_VERIFIED`).
   - Trạng thái `Account.status` phải là `ACTIVE` (chặn `INACTIVE` với `403 ACCOUNT_INACTIVE`, `SUSPENDED` với `403 ACCOUNT_SUSPENDED`).
   - Nếu `accountType = EMPLOYEE`: kiểm tra `Employee.is_active == true` (nếu `false`, từ chối đăng nhập).
8. Hệ thống khởi tạo và cấp cặp JWT Token (`accessToken` hiệu lực 15 phút, `refreshToken` hiệu lực 7 ngày) kèm thông tin định danh (`accountId`, `accountType`, `role`, `customerId`/`employeeId`, `fullName`, `avatarUrl`).
9. Hệ thống cập nhật mốc thời gian đăng nhập gần nhất (`Account.last_login_at`) và lưu bản ghi `RefreshToken`.
10. Hệ thống lưu thông tin phiên làm việc an toàn trên trình duyệt người dùng.
11. Hệ thống giải mã `role` và tự động điều hướng người dùng đến giao diện trang chủ phù hợp với vai trò và thiết bị đang sử dụng:
    - **Customer** (`CUSTOMER` - David Michael) $\rightarrow$ Trang chủ Khách hàng (Quản lý yêu cầu & theo dõi hành trình)
    - **Logistics Manager** (`LOGISTICS_MANAGER` - Trần Anh Tuấn) $\rightarrow$ Trang quản lý Logistics (Bảng điều phối tổng thể, phê duyệt yêu cầu & quản lý nhân sự)
    - **Transport Specialist** (`TRANSPORT_SPECIALIST` - Lê Minh Hương) $\rightarrow$ Trang quản lý Thủ tục & Kiểm dịch (Quản lý hồ sơ pháp lý & kiểm dịch)
    - **Fleet & Route Coordinator** (`FLEET_ROUTE_COORDINATOR` - Phạm Hoàng Nam) $\rightarrow$ Trang điều phối Đội xe & Lộ trình (Lập lộ trình & điều phối phương tiện)
    - **Driver** (`DRIVER` - Nguyễn Văn Hùng) $\rightarrow$ Trang tác nghiệp Tài xế trên trình duyệt di động (Xem chặng hành trình [], bật chia sẻ GPS [], ký biên bản bàn giao [] và báo cáo sự cố [])
    - **Escort** (`ESCORT` - Đặng Thái Bình) $\rightarrow$ Trang nhật ký Nhân viên đi kèm trên trình duyệt di động (Xem chặng [], ghi nhật ký sức khỏe ngựa [], ký bàn giao [] và báo cáo sự cố y tế [])
12. Hệ thống hiển thị thông báo "Login successful. Welcome back!" và tải dữ liệu bảng điều khiển tương ứng.

### Alternative Flow

#### ALT-01: Đăng nhập tự động duy trì phiên làm việc (Session Restoration)

1. Người dùng mở lại ứng dụng Web khi `accessToken` ngắn hạn (15 phút) hết hạn nhưng `refreshToken` (7 ngày) vẫn còn hiệu lực.
2. Hệ thống tự động gửi yêu cầu gia hạn phiên làm việc lên hệ thống (`POST /api/v1/auth/refresh-token`).
3. Hệ thống xác nhận `refreshToken` hợp lệ và chưa bị thu hồi, cấp cặp token mới và duy trì đăng nhập mà không yêu cầu người dùng nhập lại mật khẩu.

### Exception Flow

#### EXC-01: Sai Email hoặc Mật khẩu

1. Tại bước 6 của Luồng chính, thông tin Email không tồn tại hoặc mật khẩu không khớp.
2. Hệ thống tăng số lần đăng nhập sai của tài khoản.
3. Hệ thống hiển thị cảnh báo lỗi bảo mật chung (`401 INVALID_CREDENTIALS`): "Invalid email or password. Please try again."
4. Người dùng có thể thử lại hoặc chọn "Forgot Password?".

#### EXC-02: Tài khoản chưa xác thực Email, bị khóa hoặc ngừng kích hoạt

1. Tại bước 7 của Luồng chính, tài khoản chưa xác thực Email (`ACCOUNT_NOT_VERIFIED`), bị vô hiệu hóa (`ACCOUNT_INACTIVE`), bị khóa vĩnh viễn (`ACCOUNT_SUSPENDED`), hoặc nhân viên có `Employee.is_active = false`.
2. Hệ thống từ chối cấp phiên làm việc (`403`) và hiển thị thông báo tương ứng (ví dụ: *"The account email has not been verified"*, *"Your account is inactive"*, *"Your account has been suspended"*).
3. Hệ thống chặn truy cập (nếu chưa verify email, hướng dẫn người dùng thực hiện xác thực OTP theo ALT-02).

#### EXC-03: Khóa tài khoản tạm thời do nhập sai quá số lần quy định

1. Số lần đăng nhập sai liên tiếp đạt 5 lần.
2. Hệ thống tạm thời khóa khả năng đăng nhập của tài khoản trong 15 phút.
3. Hệ thống hiển thị thông báo: "Account temporarily locked due to 5 consecutive failed login attempts. Please try again after 15 minutes or reset your password."

## Acceptance Criteria

#### AC-001: Đăng nhập thành công và điều hướng đúng vai trò trên Web app

- **Given**: Người dùng có tài khoản hợp lệ ở trạng thái `ACTIVE` (và `is_active = true`) với vai trò Tài xế (`DRIVER`).
- **When**: Người dùng truy cập ứng dụng Web responsive trên trình duyệt điện thoại, nhập đúng Email, Mật khẩu và nhấn "Sign In".
- **Then**: Hệ thống cấp phiên làm việc hợp lệ và điều hướng thành công đến Trang lịch trình Tài xế.

#### AC-002: Từ chối đăng nhập khi sai thông tin xác thực

- **Given**: Người dùng nhập Email đúng nhưng Mật khẩu sai.
- **When**: Người dùng nhấn "Sign In".
- **Then**: Hệ thống không cấp phiên làm việc, tăng biến đếm đăng nhập sai và hiển thị thông báo lỗi bảo mật chung "Invalid email or password.".

#### AC-003: Khóa tài khoản khi vượt quá 5 lần nhập sai

- **Given**: Tài khoản đã có 4 lần đăng nhập sai liên tiếp.
- **When**: Người dùng tiếp tục nhập sai mật khẩu lần thứ 5.
- **Then**: Hệ thống khóa tài khoản trong 15 phút và hiển thị thông báo khóa tài khoản tạm thời.

## Non-Functional

- Performance: Thời gian phản hồi xử lý đăng nhập và cấp phiên làm việc $\le 2$ giây.
- Security: Chống tấn công Brute-force bằng cơ chế Lockout (5 lần sai/15 phút lock - ); Bảo mật mã phiên làm việc; Mọi giao diện và thông báo bằng Tiếng Anh (`English` - ).
- Compatibility: Hệ thống chạy duy nhất trên nền tảng Web đáp ứng (Responsive Web App), hoạt động mượt mà trên trình duyệt máy tính và thiết bị di động.

## Out of Scope

- Phát triển ứng dụng di động riêng (Native/Hybrid Mobile App).
- Đăng nhập bằng SMS OTP / Mã cuộc gọi điện thoại.
- Xác thực sinh trắc học (Vân tay / FaceID).
