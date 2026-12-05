---
id: API-F1-TAI-KHOAN
links:
  required_by:
    - ref: UC-01
      why: "A1/A1b/A2/A3 đăng ký và xác thực email"
    - ref: UC-02
      why: "A4/A5 đăng nhập và làm mới token"
    - ref: UC-03
      why: "A6/A7/A3 khôi phục mật khẩu qua OTP"
    - ref: UC-04
      why: "A11 đổi mật khẩu đã đăng nhập"
    - ref: UC-05
      why: "A9/A10a/A10b cập nhật hồ sơ"
    - ref: UC-06
      why: "A12 đến A16 quản lý tài khoản Employee"
    - ref: UC-07
      why: "A8 đăng xuất và thu hồi phiên"
---
# API-F1-TAI-KHOAN: 2. Tài khoản
Nguồn: archive/split-sources/api/flow1.md:107-798
Mã endpoint: A1, A1b, A2, A3, A4, A5, A6, A7, A8, A9, A10a, A10b, A11, A12, A13, A14, A15, A16
## 2. Tài khoản

| #    | API                                                                          | Method & Endpoint            | Auth |
| ---- | ---------------------------------------------------------------------------- | ---------------------------- | ---- |
| A1   | [Đăng ký (Email/Password)](#a1-đăng-ký)                                           | `POST /auth/register`        | —      |
| A1b  | [Đăng nhập / Đăng ký qua Google OAuth](#a1b-đăng-nhập--đăng-ký-qua-google-oauth) | `POST /auth/oauth/google`    | —      |
| A2   | [Xác thực email (đăng ký / đổi email)](#a2-xác-thực-email)                        | `POST /auth/verify-email`    | — / 🔒 |
| A3   | [Gửi lại OTP](#a3-gửi-lại-otp)                                               | `POST /auth/resend-otp`      | —    |
| A4   | [Đăng nhập](#a4-đăng-nhập)                                                   | `POST /auth/login`           | —    |
| A5   | [Làm mới token](#a5-làm-mới-token)                                           | `POST /auth/refresh-token`   | —    |
| A6   | [Quên mật khẩu – bước 1](#a6-quên-mật-khẩu--bước-1-gửi-otp)                  | `POST /auth/forgot-password` | —    |
| A7   | [Quên mật khẩu – bước 2](#a7-quên-mật-khẩu--bước-2-nhập-otp-và-mật-khẩu-mới) | `POST /auth/reset-password`  | —    |
| A8   | [Đăng xuất](#a8-đăng-xuất)                                                   | `POST /auth/logout`          | 🔒   |
| A9   | [Xem hồ sơ](#a9-xem-hồ-sơ)                                                   | `GET /accounts/me`           | 🔒   |
| A10a | [Cập nhật hồ sơ (Customer)](#a10a-cập-nhật-hồ-sơ-customer)                   | `PATCH /customers/me`        | 🔒   |
| A10b | [Cập nhật hồ sơ (Employee)](#a10b-cập-nhật-hồ-sơ-employee)                   | `PATCH /employees/me`        | 🔒   |
| A11  | [Thay đổi mật khẩu](#a11-thay-đổi-mật-khẩu-đã-đăng-nhập)                     | `PUT /accounts/me/password`  | 🔒   |

> **Phân biệt 2 luồng mật khẩu:**
>
> - **Quên mật khẩu (A6 → A7):** người dùng **chưa đăng nhập**, không nhớ mật khẩu cũ, nên xác minh bằng OTP gửi qua email.
> - **Thay đổi mật khẩu (A11):** người dùng **đã đăng nhập**, chỉ cần nhập mật khẩu cũ và mật khẩu mới.

**Quản lý tài khoản Employee (UC-06)** — chỉ LM dùng được, chỉ áp dụng cho tài khoản Employee. Customer tự đăng ký ([A1](#a1-đăng-ký)), không thuộc chức năng này. Phân quyền ở [R15](#1-quy-tắc-nghiệp-vụ).

| #   | API                                                                                            | Method & Endpoint                      | Auth | Role |
| --- | ---------------------------------------------------------------------------------------------- | -------------------------------------- | ---- | ---- |
| A12 | [Danh sách tài khoản Employee](#a12-danh-sách-tài-khoản-employee)                              | `GET /employees`                       | 🔒   | LM   |
| A13 | [Chi tiết tài khoản Employee](#a13-chi-tiết-tài-khoản-employee)                                | `GET /employees/{employeeId}`          | 🔒   | LM   |
| A14 | [Cấp tài khoản Employee](#a14-cấp-tài-khoản-employee)                                          | `POST /employees`                      | 🔒   | LM   |
| A15 | [Sửa thông tin làm việc của Employee](#a15-sửa-thông-tin-làm-việc-của-employee)                | `PATCH /employees/{employeeId}`        | 🔒   | LM   |
| A16 | [Đổi trạng thái / xóa mềm tài khoản Employee](#a16-đổi-trạng-thái--xóa-mềm-tài-khoản-employee) | `PATCH /employees/{employeeId}/status` | 🔒   | LM   |

### A1. Đăng ký

Customer tạo tài khoản. Hệ thống kiểm tra trùng email, tạo `Account` + `Customer` và gửi OTP xác thực vào email.

`POST /api/v1/auth/register`

| Field             | Type   | Bắt buộc | Mô tả                                           |
| ----------------- | ------ | -------- | ----------------------------------------------- |
| `fullName`        | string | Yes      | Họ tên, tối đa 150 ký tự                        |
| `email`           | string | Yes      | Không trùng với tài khoản khác                  |
| `password`        | string | Yes      | Tối thiểu 8 ký tự, có chữ hoa, chữ thường và số |
| `confirmPassword` | string | Yes      | Phải trùng `password`                           |
| `phone`           | string | No       | Số điện thoại liên hệ, tối đa 30 ký tự          |
| `address`         | string | No       | Địa chỉ tại EU / UK, tối đa 500 ký tự           |
| `country`         | string | No       | Mã quốc gia ISO 3166-1 alpha-2 (27 nước EU + `GB`) |

```json
{
  "fullName": "Nguyễn Minh Khang",
  "email": "<EMAIL_1>",
  "password": "<PASSWORD>",
  "confirmPassword": "<PASSWORD>"
}
```

**`201 Created`** — trả ID do server sinh ra, cùng `email` để FE hiện ở màn nhập OTP và dùng cho A2.

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Registration successful. Please check your email for the OTP",
  "value": {
    "accountId": 501,
    "customerId": 301
  }
}
```

| HTTP | errorCode              | Message                                  |
| ---- | ---------------------- | ---------------------------------------- |
| 400  | `PASSWORD_MISMATCH`    | The password confirmation does not match |
| 409  | `EMAIL_ALREADY_EXISTS` | The email address is already in use      |

### A1b. Đăng nhập / Đăng ký qua Google OAuth

Customer xác thực bằng Google OAuth 2.0 (`ID Token`). Nếu Email chưa tồn tại, hệ thống tạo mới `Account` (`CUSTOMER`, `ACTIVE`, `email_verified_at = UTC NOW`, `customerCode = CUS-XXXX-XXX`) + `Customer`.

> **Bảo vệ chống chiếm đoạt tài khoản chưa xác thực:** Nếu Email từ Google trùng với một tài khoản Email/Mật khẩu hiện có nhưng `email_verified_at == null`, BE bắt buộc ghi đè `password_hash` thành chuỗi ngẫu nhiên an toàn, thu hồi mọi `RefreshToken` cũ, lưu Google `subject` và đánh dấu `email_verified_at = UTC NOW` trước khi cấp token.

`POST /api/v1/auth/oauth/google`

```json
{ "idToken": "<GOOGLE_ID_TOKEN>" }
```

**`200 OK`** — cấu trúc `value` giống [A4](#a4-đăng-nhập). Trả `401 INVALID_GOOGLE_TOKEN`, `403 ACCOUNT_SUSPENDED` hoặc `403 ACCOUNT_INACTIVE` nếu tài khoản bị khóa.

### A2. Xác thực email

Người dùng nhập OTP 6 số nhận trong email để kích hoạt tài khoản mới (`purpose = EMAIL_VERIFICATION`, mặc định) hoặc xác nhận đổi email hồ sơ (`purpose = EMAIL_CHANGE` từ A10a/A10b).

`POST /api/v1/auth/verify-email`

| Field     | Type   | Bắt buộc | Mô tả                                                             |
| --------- | ------ | -------- | ----------------------------------------------------------------- |
| `email`   | string | Yes      | Email đã đăng ký (hoặc `pendingEmail` khi `purpose = EMAIL_CHANGE`) |
| `otp`     | string | Yes      | 6 chữ số                                                          |
| `purpose` | string | No       | `EMAIL_VERIFICATION` (mặc định) hoặc `EMAIL_CHANGE`               |

```json
{ "email": "<EMAIL_1>", "otp": "482913" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Email verified successfully",
  "value": null
}
```

| HTTP | errorCode               | Message                                            |
| ---- | ----------------------- | -------------------------------------------------- |
| 400  | `OTP_INVALID`           | The OTP is invalid                                 |
| 400  | `OTP_EXPIRED`           | The OTP has expired                                |
| 429  | `OTP_TOO_MANY_ATTEMPTS` | Too many failed attempts. Please request a new OTP |
| 404  | `ACCOUNT_NOT_FOUND`     | Account not found                                  |

### A3. Gửi lại OTP

Dùng cho cả xác thực email và quên mật khẩu.

`POST /api/v1/auth/resend-otp`

| Field     | Type   | Bắt buộc | Mô tả                                      |
| --------- | ------ | -------- | ------------------------------------------ |
| `email`   | string | Yes      | Email nhận OTP                             |
| `purpose` | string | Yes      | `EMAIL_VERIFICATION`, `EMAIL_CHANGE` hoặc `PASSWORD_RESET` |

```json
{ "email": "<EMAIL_1>", "purpose": "EMAIL_VERIFICATION" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "The OTP has been resent",
  "value": { "expiresAt": "2026-09-17T08:40:00Z" }
}
```

| HTTP | errorCode             | Message                                              |
| ---- | --------------------- | ---------------------------------------------------- |
| 429  | `OTP_RESEND_TOO_SOON` | Please wait 60 seconds before requesting another OTP |

### A4. Đăng nhập

Trả về token và thông tin phân quyền. FE dựa vào `role` để điều hướng giao diện. Hệ thống cập nhật `Account.last_login_at`.

`POST /api/v1/auth/login`

| Field      | Type   | Bắt buộc | Mô tả    |
| ---------- | ------ | -------- | -------- |
| `email`    | string | Yes      | Email    |
| `password` | string | Yes      | Mật khẩu |

```json
{ "email": "<EMAIL_1>", "password": "<PASSWORD>" }
```

**`200 OK`**

| Field                                 | Type           | Mô tả                                           |
| ------------------------------------- | -------------- | ----------------------------------------------- |
| `accessToken`                         | string         | Token gửi kèm header `Authorization`            |
| `refreshToken`                        | string         | Dùng để lấy token mới ở [A5](#a5-làm-mới-token) |
| `expiresIn`                           | number         | Thời hạn `accessToken` (giây)                   |
| `user.accountId`                      | number         | ID tài khoản                                    |
| `user.accountType`                    | string         | `CUSTOMER` hoặc `EMPLOYEE`                      |
| `user.role`                           | string         | `Role` — căn cứ phân quyền giao diện            |
| `user.customerId` / `user.employeeId` | number \| null | ID hồ sơ tương ứng, cái còn lại là `null`       |
| `user.fullName`                       | string         | Họ tên                                          |
| `user.avatarUrl`                      | string \| null | Ảnh đại diện                                    |

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Login successful",
  "value": {
    "accessToken": "<TOKEN>",
    "refreshToken": "<TOKEN>",
    "expiresIn": 900,
    "user": {
      "accountId": 501,
      "accountType": "CUSTOMER",
      "role": "CUSTOMER",
      "customerId": 301,
      "employeeId": null,
      "fullName": "Nguyễn Minh Khang",
      "avatarUrl": null
    }
  }
}
```

| HTTP | errorCode              | Message                                 |
| ---- | ---------------------- | --------------------------------------- |
| 401  | `INVALID_CREDENTIALS`  | The email or password is incorrect      |
| 403  | `ACCOUNT_NOT_VERIFIED` | The account email has not been verified |
| 403  | `ACCOUNT_SUSPENDED`    | The account is suspended                |
| 403  | `ACCOUNT_INACTIVE`     | The account is inactive                 |
| 429  | `ACCOUNT_LOCKED`       | Account temporarily locked for 15 minutes due to 5 consecutive failed login attempts |

### A5. Làm mới token

Đổi `refreshToken` lấy cặp token mới khi `accessToken` hết hạn.

`POST /api/v1/auth/refresh-token`

```json
{ "refreshToken": "<TOKEN>" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Token refreshed successfully",
  "value": {
    "accessToken": "<TOKEN>",
    "refreshToken": "<TOKEN>",
    "expiresIn": 900
  }
}
```

| HTTP | errorCode               | Message                                      |
| ---- | ----------------------- | -------------------------------------------- |
| 401  | `REFRESH_TOKEN_INVALID` | The session has expired. Please log in again |

> **FE:** khi một API 🔒 trả `401`, gọi A5 một lần rồi gửi lại request. Nếu A5 cũng lỗi thì xóa token và chuyển về màn hình Đăng nhập.

### A6. Quên mật khẩu – bước 1: gửi OTP

Dùng khi người dùng **chưa đăng nhập** và quên mật khẩu (bấm "Quên mật khẩu?" ở màn Đăng nhập). Hệ thống gửi **OTP 6 số vào email**, OTP **không** nằm trong response. Luôn trả `200` kể cả khi email không tồn tại, để người ngoài không dò được email nào đã đăng ký.

`POST /api/v1/auth/forgot-password`

```json
{ "email": "<EMAIL_1>" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "If the email exists, an OTP has been sent",
  "value": null
}
```

### A7. Quên mật khẩu – bước 2: nhập OTP và mật khẩu mới

Người dùng mở email, lấy OTP nhận được ở A6, rồi nhập OTP cùng mật khẩu mới. Không cần mật khẩu cũ vì người dùng đã quên. Thành công thì mọi `refreshToken` cũ bị vô hiệu.

**Luồng:** A6 (nhập email) → hệ thống gửi OTP vào email → người dùng nhập OTP + mật khẩu mới → A7.

`POST /api/v1/auth/reset-password`

| Field             | Type   | Bắt buộc | Mô tả                                                                    |
| ----------------- | ------ | -------- | ------------------------------------------------------------------------ |
| `email`           | string | Yes      | Email tài khoản                                                          |
| `otp`             | string | Yes      | OTP 6 số người dùng nhận trong **email** (do A6 gửi) và tự nhập vào form |
| `newPassword`     | string | Yes      | Cùng quy tắc với A1                                                      |
| `confirmPassword` | string | Yes      | Phải trùng `newPassword`                                                 |

```json
{
  "email": "<EMAIL_1>",
  "otp": "730251",
  "newPassword": "<PASSWORD>",
  "confirmPassword": "<PASSWORD>"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Password reset successful. Please log in again",
  "value": null
}
```

| HTTP | errorCode               | Message                                            |
| ---- | ----------------------- | -------------------------------------------------- |
| 400  | `OTP_INVALID`           | The OTP is invalid                                 |
| 400  | `OTP_EXPIRED`           | The OTP has expired                                |
| 429  | `OTP_TOO_MANY_ATTEMPTS` | Too many failed attempts. Please request a new OTP |
| 400  | `PASSWORD_MISMATCH`     | The password confirmation does not match           |

### A8. Đăng xuất

🔒 Vô hiệu `refreshToken` của phiên hiện tại. FE xóa token và chuyển về màn hình Đăng nhập.

`POST /api/v1/auth/logout`

```json
{ "refreshToken": "<TOKEN>" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Logout successful",
  "value": null
}
```

### A9. Xem hồ sơ

🔒 Lấy hồ sơ của người đang đăng nhập. Dữ liệu gộp từ `Account` và `Customer` hoặc `Employee`.

`GET /api/v1/accounts/me`

**`200 OK`**

| Field                                         | Type           | Nguồn                        | Mô tả                                                          |
| --------------------------------------------- | -------------- | ---------------------------- | -------------------------------------------------------------- |
| `accountId`, `email`, `accountType`, `status` | —              | `Account`                    | Thông tin tài khoản                                            |
| `role`                                        | string         | `Employee.role` / `CUSTOMER` | Vai trò                                                        |
| `fullName`, `phone`                           | string \| null | `Customer` / `Employee`      | Thông tin cá nhân                                              |
| `country`                                     | string \| null | `Customer` / `Employee`      | Đất nước                                                       |
| `address`                                     | string \| null | `Customer` / `Employee`      | Địa chỉ                                                        |
| `avatarUrl`                                   | string \| null | `Account`                    | Ảnh đại diện                                                   |
| `customer`                                    | object \| null | `Customer`                   | Chỉ với Customer: `customerId`, `dateOfBirth`                  |
| `employee`                                    | object \| null | `Employee`                   | Chỉ với nhân viên: `employeeId`, `employeeCode`, `dateOfBirth` |
| `updatedAt`                                   | string         |                              | Lần cập nhật gần nhất                                          |

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Profile retrieved successfully",
  "value": {
    "accountId": 501,
    "email": "<EMAIL_1>",
    "accountType": "CUSTOMER",
    "status": "ACTIVE",
    "role": "CUSTOMER",
    "fullName": "Nguyễn Minh Khang",
    "phone": "<PHONE_1>",
    "address": "12 Nguyễn Huệ, Quận 1, TP.HCM",
    "country": "FR",
    "avatarUrl": "https://cdn.example.com/avatars/501.jpg",
    "customer": {
      "customerId": 301,
      "dateOfBirth": "1990-05-12"
    },
    "employee": null,
    "updatedAt": "2026-09-17T10:05:12Z"
  }
}
```

### A10a. Cập nhật hồ sơ (Customer)

🔒 **Chỉ Customer** (`accountType = CUSTOMER`). Sửa ảnh đại diện, họ tên, địa chỉ, quốc gia, email, số điện thoại, ngày sinh, số giấy tờ định danh. Chỉ gửi field cần đổi. `updated_at` được cập nhật mỗi lần sửa. Tài khoản Employee gọi API này bị `403 FORBIDDEN`.

`PATCH /api/v1/customers/me` · `Content-Type: multipart/form-data`

| Field            | Type          | Bắt buộc | Mô tả                                                                |
| ---------------- | ------------- | -------- | -------------------------------------------------------------------- |
| `fullName`       | string        | No       | Tối đa 150 ký tự                                                     |
| `phone`          | string        | No       | Tối đa 30 ký tự                                                      |
| `address`        | string        | No       | Tối đa 500 ký tự                                                     |
| `country`        | string        | No       | Tối đa 100 ký tự                                                     |
| `dateOfBirth`    | string (date) | No       | `YYYY-MM-DD`, không được là ngày tương lai                           |
| `identityNumber` | string        | No       | Số giấy tờ định danh, tối đa 100 ký tự                               |
| `email`          | string        | No       | Email mới, không trùng tài khoản khác. **Xem BR đổi email bên dưới** |
| `avatar`         | file          | No       | JPG/PNG, tối đa 10 MB                                                 |

> **BR — Đổi email (áp dụng cho A10a và A10b, BR-083):** gửi `email` mới **không** đổi ngay `Account.email`. Hệ thống kiểm tra trùng email, giữ `Account.email` hiện tại, lưu `pendingEmail` vào Redis (`email-change-pending:{accountId}`, đồng bộ trả `pendingEmail` trong A9/A10a/A10b), và gửi OTP 6 số (`purpose = EMAIL_CHANGE`, TTL 5 phút, tối đa 5 lần thử sai, cooldown 60s) tới email mới. Người dùng gọi `POST /api/v1/auth/verify-email` (`{ email: pendingEmail, otp, purpose: "EMAIL_CHANGE" }`) để áp dụng `Account.email` mới và xóa `pendingEmail`. Các field khác trong cùng request A10a/A10b vẫn được lưu bình thường. Gửi email trùng email hiện tại thì bỏ qua.

**`200 OK`** — `value` có cấu trúc giống [A9](#a9-xem-hồ-sơ), thêm `pendingEmail` (string \| null): email mới đang chờ xác thực, `null` nếu không có.

| HTTP | errorCode              | Message                                                 |
| ---- | ---------------------- | ------------------------------------------------------- |
| 400  | `INVALID_FILE`         | The image must be a JPG or PNG file no larger than 10 MB |
| 409  | `EMAIL_ALREADY_EXISTS` | The email address is already in use                     |

### A10b. Cập nhật hồ sơ (Employee)

🔒 **Chỉ Employee** (`accountType = EMPLOYEE`, mọi `employee_role`). Sửa ảnh đại diện, họ tên, địa chỉ, quốc gia, email, số điện thoại. **Không** được sửa ngày sinh và số giấy tờ định danh. Chỉ gửi field cần đổi. `updated_at` được cập nhật mỗi lần sửa. Tài khoản Customer gọi API này bị `403 FORBIDDEN`.

`PATCH /api/v1/employees/me` · `Content-Type: multipart/form-data`

| Field      | Type   | Bắt buộc | Mô tả                                                                                                   |
| ---------- | ------ | -------- | ------------------------------------------------------------------------------------------------------- |
| `fullName` | string | No       | Tối đa 150 ký tự                                                                                        |
| `phone`    | string | No       | Tối đa 30 ký tự                                                                                         |
| `address`  | string | No       | Tối đa 500 ký tự                                                                                        |
| `country`  | string | No       | Tối đa 100 ký tự                                                                                        |
| `email`    | string | No       | Email mới, không trùng tài khoản khác. Quy tắc như [BR đổi email ở A10a](#a10a-cập-nhật-hồ-sơ-customer) |
| `avatar`   | file   | No       | JPG/PNG, tối đa 10 MB                                                                                    |

**`200 OK`** — `value` có cấu trúc giống [A9](#a9-xem-hồ-sơ), thêm `pendingEmail` như A10a.

| HTTP | errorCode              | Message                                                 |
| ---- | ---------------------- | ------------------------------------------------------- |
| 400  | `INVALID_FILE`         | The image must be a JPG or PNG file no larger than 10 MB |
| 409  | `EMAIL_ALREADY_EXISTS` | The email address is already in use                     |

### A11. Thay đổi mật khẩu (đã đăng nhập)

🔒 Dùng khi người dùng **đã đăng nhập** và muốn đổi mật khẩu. Chỉ cần mật khẩu cũ và mật khẩu mới, không dùng OTP.

`PUT /api/v1/accounts/me/password`

```json
{
  "currentPassword": "<PASSWORD>",
  "newPassword": "<PASSWORD>",
  "confirmPassword": "<PASSWORD>"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Password changed successfully",
  "value": null
}
```

| HTTP | errorCode                    | Message                                  |
| ---- | ---------------------------- | ---------------------------------------- |
| 400  | `CURRENT_PASSWORD_INCORRECT` | The current password is incorrect        |
| 400  | `PASSWORD_MISMATCH`          | The password confirmation does not match |

> Sai mật khẩu hiện tại trả `400` chứ không phải `401`, để FE không hiểu nhầm là hết phiên đăng nhập.

### A12. Danh sách tài khoản Employee

🔒 **Chỉ LM.** Dùng cho trang Quản lý tài khoản nhân viên. Chỉ trả tài khoản Employee (mọi `employee_role`, kể cả LM), không có Customer. Trả cả tài khoản `ACTIVE` và `INACTIVE` để LM có thể kích hoạt lại tài khoản đang bị vô hiệu hóa. Không trả tài khoản `SUSPENDED` hoặc đã xóa mềm (`Account.is_deleted = true` / `Employee.is_deleted = true`).

`employeeCode` là field chỉ đọc: A12 cho phép tìm kiếm, sắp xếp và hiển thị theo mã, nhưng không có thao tác sửa mã.

`GET /api/v1/employees?pageIndex=1&pageSize=10&role=DRIVER&accountStatus=ACTIVE&isActive=true&search=Nam&sortBy=createdAt:desc`

| Query           | Type   | Bắt buộc | Mô tả                                                                      |
| --------------- | ------ | -------- | -------------------------------------------------------------------------- |
| `pageIndex`     | number | No       | Mặc định `1`                                                               |
| `pageSize`      | number | No       | Mặc định `10`                                                              |
| `search`        | string | No       | Tìm theo họ tên, email, số điện thoại, mã nhân viên                        |
| `role`          | string | No       | Lọc theo `employee_role`                                                   |
| `accountStatus` | string | No       | Lọc theo `ACTIVE` hoặc `INACTIVE`; không nhận `SUSPENDED`                  |
| `isActive`      | boolean | No       | Lọc trực tiếp theo `Employee.is_active`                                    |
| `sortBy`        | array  | No       | `createdAt`, `fullName` hoặc `employeeCode`. Mặc định `["createdAt:desc"]` |

**`200 OK`** — chỉ các field đủ dựng bảng danh sách. Xem đầy đủ thì gọi [A13](#a13-chi-tiết-tài-khoản-employee).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Employee accounts retrieved successfully",
  "value": {
    "items": [
      {
        "employeeId": 12,
        "accountId": 502,
        "employeeCode": "EMP-2026-102",
        "fullName": "Trần Văn Nam",
        "email": "<EMAIL_2>",
        "phone": "<PHONE_2>",
        "role": "DRIVER",
        "accountStatus": "ACTIVE",
        "isActive": true,
        "createdAt": "2026-09-17T08:00:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 10,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

| HTTP | errorCode                | Message                       |
| ---- | ------------------------ | ----------------------------- |
| 400  | `INVALID_SORT_PARAMETER` | The sort parameter is invalid |

### A13. Chi tiết tài khoản Employee

🔒 **Chỉ LM.** Lấy dữ liệu đổ vào form "Edit". `employeeCode` được trả về để hiển thị nhưng phải ở trạng thái chỉ đọc. Chỉ tìm Employee chưa bị xóa mềm; Employee `SUSPENDED` trả `404`. Hồ sơ của chính mình thì dùng [A9](#a9-xem-hồ-sơ).

`GET /api/v1/employees/{employeeId}`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Employee account retrieved successfully",
  "value": {
    "employeeId": 12,
    "accountId": 502,
    "employeeCode": "EMP-2026-102",
    "role": "DRIVER",
    "isActive": true,
    "accountStatus": "ACTIVE",
    "email": "<EMAIL_2>",
    "fullName": "Trần Văn Nam",
    "phone": "<PHONE_2>",
    "dateOfBirth": null,
    "avatarUrl": null,
    "lastLoginAt": null,
    "createdAt": "2026-09-17T08:00:00Z",
    "updatedAt": "2026-09-17T08:00:00Z"
  }
}
```

| HTTP | errorCode            | Message            |
| ---- | -------------------- | ------------------ |
| 404  | `EMPLOYEE_NOT_FOUND` | Employee not found |

### A14. Cấp tài khoản Employee

🔒 **Chỉ LM.** LM nhập thông tin nhân viên (đã thu thập ngoài hệ thống) để cấp tài khoản, rồi cấp email và mật khẩu mặc định cho nhân viên đăng nhập (R3a). Hệ thống tạo 1 `Account` + 1 `Employee`, đồng thời tự sinh `employeeCode` duy nhất. Không gửi OTP xác thực email.

`POST /api/v1/employees`

| Field      | Type   | Bắt buộc | Mô tả                                                                                                                 |
| ---------- | ------ | -------- | --------------------------------------------------------------------------------------------------------------------- |
| `role`     | string | Yes      | Một trong `employee_role`: `LOGISTICS_MANAGER`, `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT` |
| `email`    | string | Yes      | Email đăng nhập, không trùng tài khoản khác. Chỉ nhập, không cần xác thực                                             |
| `phone`    | string | Yes      | Tối đa 30 ký tự                                                                                                       |
| `fullName` | string | Yes      | Họ tên, tối đa 150 ký tự                                                                                              |

Các giá trị sau **do server đặt**, client không gửi:

| Trường                    | Cách xác định                                                                     |
| ------------------------- | --------------------------------------------------------------------------------- |
| `employeeCode`            | BE tự sinh trong transaction cấp tài khoản; DB bảo đảm unique; không thể thay đổi |
| `accountType`             | `EMPLOYEE`                                                                        |
| `accountStatus` (Account) | `ACTIVE`                                                                          |
| `isActive`                | `true`                                                                            |
| Mật khẩu                  | `123@Abc.` (không trả về trong response, không ghi log)                           |

```json
{
  "role": "DRIVER",
  "email": "<EMAIL_2>",
  "phone": "<PHONE_2>",
  "fullName": "Trần Văn Nam"
}
```

**`201 Created`** — trả ID và các giá trị mặc định do server sinh ra.

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Employee account created successfully",
  "value": {
    "accountId": 502,
    "employeeId": 12,
    "employeeCode": "EMP-2026-102",
    "accountType": "EMPLOYEE",
    "accountStatus": "ACTIVE",
    "isActive": true,
    "createdAt": "2026-09-17T08:00:00Z"
  }
}
```

| HTTP | errorCode              | Message                             |
| ---- | ---------------------- | ----------------------------------- |
| 409  | `EMAIL_ALREADY_EXISTS` | The email address is already in use |

### A15. Sửa thông tin làm việc của Employee

🔒 **Chỉ LM.** Sửa vai trò và trạng thái làm việc của Employee chưa bị xóa mềm; Employee `SUSPENDED` trả `404`. Chỉ gửi field cần đổi. `employeeCode` không thuộc request vì được sinh một lần khi cấp tài khoản và không thể sửa. Họ tên, số điện thoại, email... do nhân viên tự sửa ở [A10b](#a10b-cập-nhật-hồ-sơ-employee). Trạng thái tài khoản đổi ở [A16](#a16-đổi-trạng-thái--xóa-mềm-tài-khoản-employee).

`PATCH /api/v1/employees/{employeeId}`

> `PATCH /employees/me` (A10b) và `PATCH /employees/{employeeId}` cùng tiền tố. BE khai báo route `me` trước để không bị hiểu là `employeeId`.

| Field           | Type   | Bắt buộc | Mô tả                                                                                                               |
| --------------- | ------ | -------- | ------------------------------------------------------------------------------------------------------------------- |
| `role`          | string | No       | Một trong `employee_role` *(nếu đổi `role` hoặc đặt `isActive = false`, cần kiểm tra/cảnh báo nếu nhân sự đang được phân công chuyến chưa hoàn thành ở Flow 3)* |
| `isActive`      | boolean | No       | Cập nhật trực tiếp `Employee.is_active`; `false` áp dụng R4, R16 |

```json
{ "role": "TRANSPORT_SPECIALIST", "isActive": false }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Employment information updated successfully",
  "value": { "updatedAt": "2026-09-18T09:30:00Z" }
}
```

| HTTP | errorCode            | Message            |
| ---- | -------------------- | ------------------ |
| 404  | `EMPLOYEE_NOT_FOUND` | Employee not found |

### A16. Đổi trạng thái / xóa mềm tài khoản Employee

🔒 **Chỉ LM.** Đổi trạng thái tài khoản Employee chưa bị xóa mềm. FE hiện hộp thoại xác nhận trước khi gọi.

- `ACTIVE → INACTIVE`: vô hiệu hóa tạm thời; tài khoản vẫn xuất hiện trong A12 và có thể kích hoạt lại (kiểm tra/cảnh báo nếu nhân sự đang được gán trên chuyến chưa hoàn thành ở Flow 3).
- `INACTIVE → ACTIVE`: kích hoạt lại tài khoản.
- `ACTIVE` / `INACTIVE → SUSPENDED`: xóa mềm vĩnh viễn trong phạm vi nghiệp vụ; kiểm tra/cảnh báo nếu nhân sự đang phụ trách chuyến chưa hoàn thành ở Flow 3; BE đồng thời đặt `Account.is_deleted = true` và `Employee.is_deleted = true`, ghi thông tin xóa, thu hồi token và loại tài khoản khỏi A12.
- Employee đã `SUSPENDED` không còn được tìm thấy bởi A12–A16 và không thể chuyển lại `ACTIVE` hoặc `INACTIVE`.
- Gửi lại đúng `ACTIVE` hoặc `INACTIVE` hiện tại thì trả `200`, không thay đổi dữ liệu.

`PATCH /api/v1/employees/{employeeId}/status`

| Field    | Type   | Bắt buộc | Mô tả                                                                                                                                                                 |
| -------- | ------ | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `status` | string | Yes      | `ACTIVE`, `INACTIVE` hoặc `SUSPENDED`. **Disable** gửi `INACTIVE`, **Active** gửi `ACTIVE`, **Delete** gửi `SUSPENDED` và kích hoạt luồng xóa mềm không thể khôi phục |

```json
{ "status": "INACTIVE" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Account status updated successfully",
  "value": {
    "status": "INACTIVE",
    "isDeleted": false,
    "updatedAt": "2026-09-18T09:40:00Z"
  }
}
```

Khi xóa mềm:

```json
{ "status": "SUSPENDED" }
```

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Employee account deleted successfully",
  "value": {
    "status": "SUSPENDED",
    "isDeleted": true,
    "deletedAt": "2026-09-18T09:45:00Z"
  }
}
```

| HTTP | errorCode            | Message            |
| ---- | -------------------- | ------------------ |
| 404  | `EMPLOYEE_NOT_FOUND` | Employee not found |

> **Kiểm tra trạng thái trên mỗi request:** access token không lưu trong DB (R2), vì vậy middleware phải kiểm tra lại `Account.status`, `Account.is_deleted`, `Employee.is_active` và `Employee.is_deleted` ở mỗi request để `INACTIVE`, `SUSPENDED` hoặc nghỉ làm có hiệu lực ngay.

---

