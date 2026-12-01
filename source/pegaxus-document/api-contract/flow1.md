# API Contract — Flow 1: Tài khoản & Yêu cầu vận chuyển

> **Căn cứ:** Use case Flow 1 + Physical ERD Consolidated Final V5 (bảng `Account`, `Customer`, `Employee`, `Horse`, `Booking`, `BookingHorse`, `BookingStatusHistory`, `Transport`)
>
> **Cập nhật 16/10/2026:** B1, B5 và object `Booking` thêm 4 field toạ độ điểm đi/đến (Customer chọn trên bản đồ Geoapify); xem `api-contract/flow4.md` mục X14. DB V9 thêm 4 cột tương ứng ở `Booking`. B9 không đổi.

## Mục lục

- [0. Quy ước chung](#0-quy-ước-chung)
- [1. Quy tắc nghiệp vụ](#1-quy-tắc-nghiệp-vụ)
- [2. Tài khoản](#2-tài-khoản)
- [3. Ngựa của khách hàng](#3-ngựa-của-khách-hàng)
- [4. Yêu cầu vận chuyển (Booking)](#4-yêu-cầu-vận-chuyển-booking)
- [5. Lưu OTP bằng Redis](#5-lưu-otp-bằng-redis)

---

## 0. Quy ước chung

- **Base URL:** `/api/v1`
- **ID:** UUID
- **Thời điểm (timestamp):** ISO 8601, UTC. Ví dụ: `2026-09-17T08:00:00Z`
- **Ngày (date):** `YYYY-MM-DD`. Ví dụ: `2026-10-20`
- **Tên field:** camelCase, bám theo tên cột ERD (`booking_code` → `bookingCode`)

| Header          | Bắt buộc      | Mô tả                                                        |
| --------------- | ------------- | ------------------------------------------------------------ |
| `Authorization` | Với API có 🔒 | `Bearer <accessToken>`                                       |
| `Content-Type`  | Yes (có body) | `application/json`. Riêng upload file: `multipart/form-data` |

**Response thành công** (format của dự án):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Result message",
  "value": {}
}
```

**Response lỗi:**

```json
{
  "isSuccess": false,
  "code": 400,
  "errorCode": "VALIDATION_ERROR",
  "message": "The input data is invalid",
  "errors": [{ "field": "email", "message": "The email format is invalid" }],
  "value": null
}
```

> `errors` chỉ có khi lỗi validate, để FE hiện lỗi dưới từng ô nhập. Các lỗi khác trả `errors: null`.

**Lỗi chung** (áp dụng cho mọi API, không lặp lại ở từng API):

| HTTP | errorCode          | Message                                           |
| ---- | ------------------ | ------------------------------------------------- |
| 400  | `VALIDATION_ERROR` | The input data is invalid                         |
| 401  | `UNAUTHORIZED`     | The session is invalid or has expired             |
| 403  | `FORBIDDEN`        | You do not have permission to perform this action |
| 500  | `SYSTEM_ERROR`     | A system error occurred. Please try again later   |

**Nội dung `value` của các API ghi (POST / PUT / PATCH / DELETE)**

| Loại field                              | Có trả về | Ví dụ                                                                                         |
| --------------------------------------- | --------- | --------------------------------------------------------------------------------------------- |
| Do server sinh ra, client không tự biết | Có        | `accountId`, `bookingId`, `bookingCode`, `horseId`, `transportCode`, `avatarUrl`, `updatedAt` |

**Phân trang** (giống API `GET /products` cũ): query `pageIndex`, `pageSize`, `sortBy` (dạng `["createdAt:desc"]`). Response gồm `items`, `pageIndex`, `pageSize`, `totalItems`, `totalPages`.

**Enums** (theo ERD)

| Enum            | Giá trị                                                                                                                                                          |
| --------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `AccountType`   | `CUSTOMER`, `EMPLOYEE`                                                                                                                                           |
| `AccountStatus` | `ACTIVE` (được đăng nhập), `INACTIVE` (vô hiệu hóa tạm thời, có thể kích hoạt lại), `SUSPENDED` (đã xóa mềm, không thể kích hoạt lại)                            |
| `Role`          | `CUSTOMER` (khi `accountType = CUSTOMER`), hoặc `employee_role`: `LOGISTICS_MANAGER`, `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`      |
| `BookingStatus` | `PENDING` (Chờ duyệt), `APPROVED` (Đã duyệt), `REJECTED` (Từ chối), `CANCELLED` (Đã hủy)                                                                         |
| `HorseSex`      | `MALE`, `FEMALE`, `GELDING` (ngựa thiến)                                                                                                                         |

---

## 1. Quy tắc nghiệp vụ

| #   | Quy tắc                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| R1  | Xác thực email và khôi phục mật khẩu bằng **OTP 6 số**, lưu trong **Redis** (xem [mục 5](#5-lưu-otp-bằng-redis)). Hiệu lực 5 phút, gửi lại cách nhau tối thiểu 60 giây, nhập sai quá 5 lần thì mã bị hủy                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| R2  | `accessToken` hết hạn sau **15 phút**, `refreshToken` sau **7 ngày**. Mỗi lần làm mới, hệ thống trả cặp token mới và vô hiệu `refreshToken` cũ. Refresh token lưu ở bảng `RefreshToken`; access token không lưu                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| R3  | Đăng ký tạo 1 `Account` (`CUSTOMER`) + 1 `Customer`. Chưa xác thực email thì không đăng nhập được. Nhân sự nội bộ không tự đăng ký, xem R3a                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| R3a | Tài khoản Employee **do LM cấp** ([A14](#a14-cấp-tài-khoản-employee)). Khi tạo `Account` + `Employee`, BE tự sinh `employeeCode` duy nhất; mã này là định danh bất biến, không nhận từ client và không được sửa sau khi cấp. Giá trị mặc định: `account_type = EMPLOYEE`, `status = ACTIVE`, `Employee.is_active = true`, mật khẩu `123@Abc.` (cấu hình phía BE, lưu dạng hash). Email do LM nhập, **không cần xác thực OTP**: BE gán `email_verified_at` = thời điểm tạo để tài khoản đăng nhập được (A4 chặn tài khoản chưa xác thực)                                                                                                                                                                |
| R4  | Chỉ cho Employee đăng nhập khi `Account.status = ACTIVE`, `Account.is_deleted = false`, `Employee.is_active = true` và `Employee.is_deleted = false`. `Account.status = INACTIVE` là khóa tạm thời và có thể chuyển lại `ACTIVE`; `SUSPENDED` luôn đi cùng xóa mềm và không thể khôi phục qua API quản lý tài khoản                                                                                                                                                                                                                                                                                                                                                                                    |
| R5  | **Ngựa thuộc về khách hàng** (`Horse.customer_id`): khách tạo ngựa một lần, dùng lại cho nhiều yêu cầu. `microchipNumber` và `passportNumber` không được trùng trong toàn hệ thống                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| R6  | Mỗi yêu cầu có **không giới hạn** số ngựa, nhưng một con ngựa chỉ xuất hiện 1 lần trong 1 yêu cầu. Chỉ được chọn ngựa của chính mình                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| R7  | Điểm đi và điểm đến **không bắt buộc** khác quốc gia                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| R8  | `requestedDepartureDate` phải cách ngày hiện tại (UTC) tối thiểu **3 tuần (21 ngày)** với tuyến nội địa (cùng nước, hiện chỉ Vương quốc Anh) và tối thiểu **2 tháng** với tuyến quốc tế (hai nước khác nhau). **Không có ngày tối đa.** BE kiểm cả khi tạo và khi sửa (theo tuyến sau khi sửa). `requestedArrivalDate` (nếu có) không được trước ngày khởi hành |
| R9  | Chỉ Customer tạo yêu cầu mới được sửa yêu cầu và danh sách ngựa trong yêu cầu, và chỉ khi yêu cầu đang `PENDING`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| R10 | **Hủy bởi Customer:** chỉ trước khi chuyển sang `IN_TRANSIT`, bắt buộc lý do. **Duyệt / Từ chối:** chỉ LM, chỉ khi `PENDING`; từ chối bắt buộc lý do; phải có ít nhất 1 ngựa mới được duyệt. LM xử lý được lưu vào `Booking.assigned_employee_id`. **Hủy Booking đã duyệt bởi LM (B12):** qua `PATCH /bookings/{bookingId}/negotiated-status` (`status = CANCELLED`), chỉ khi `Transport` chưa `IN_TRANSIT` hoặc `COMPLETED`. Khi hủy, hệ thống tự động đóng toàn bộ theo cascade trong cùng một transaction: Transport/TransportPlan/RoutePlan (`CANCELLED`), Dossier MAIN/EXTRA (`CLOSED`), DocumentRequest OPEN (`CANCELLED`), Handover PLANNED/IN_PROGRESS (`CANCELLED`), Hóa đơn chưa trả (`CANCELLED`), xe gán về `AVAILABLE`. Tiền đã trả không hoàn. |
| R11 | Không tạo bảng `AuditLog` dùng chung. `BookingStatusHistory` là audit trail nghiệp vụ của Booking: mọi thao tác tạo, sửa nội dung hoặc đổi trạng thái Booking phải ghi một bản ghi lịch sử trong cùng transaction với thay đổi Booking. Bản ghi lưu `booking_id`, `previous_status`, `new_status`, `reason`, `changed_by_account_id` và `changed_at`. Khi tạo: `previous_status = null`, `new_status = PENDING`; khi sửa nội dung: `previous_status = new_status = PENDING`, `reason` mô tả thay đổi; khi duyệt, từ chối hoặc hủy: lưu trạng thái trước/sau và lý do nếu có. API chỉ trả đúng hai trạng thái DB, không sinh enum `action`. |
| R12 | Khi yêu cầu được duyệt, hệ thống **tự tạo 1 `Transport`** (trạng thái `CREATED`) gắn với yêu cầu đó (quan hệ 1-1) để chuyển sang Flow 2                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| R13 | Khi yêu cầu được duyệt hoặc bị từ chối, hệ thống **gửi email** thông báo cho khách hàng                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| R14 | Customer chỉ xem được yêu cầu và ngựa của mình. Truy cập dữ liệu của người khác trả `404`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| R15 | **Quản lý tài khoản Employee (UC-05-b) chỉ dành cho LM:** chỉ LM dùng được A12–A16, và chỉ trên tài khoản Employee. Employee (mọi `employee_role` khác) gọi các API này bị `403`; hồ sơ của mình dùng A9 / A10b. Không có API nào cho LM hoặc Employee xem, tạo, sửa Customer, vì Customer tự đăng ký (A1). Phải kiểm tra phía server, không chỉ ẩn nút trên FE (chống IDOR)                                                                                                                                                                                                                                                                                                                           |
| R16 | Khi `Account.status` chuyển sang `INACTIVE` / `SUSPENDED` ([A16](#a16-đổi-trạng-thái--xóa-mềm-tài-khoản-employee)) hoặc `Employee.is_active` chuyển sang `false` ([A15](#a15-sửa-thông-tin-làm-việc-của-employee)), hệ thống thu hồi mọi `RefreshToken` còn hiệu lực của tài khoản đó (đặt `revoked_at`). Với `SUSPENDED`, trong cùng transaction BE đặt `Account.is_deleted = true`, `Employee.is_deleted = true`, ghi `deleted_at`, `deleted_by_account_id`; tài khoản biến mất khỏi danh sách và không được chuyển lại `ACTIVE` / `INACTIVE`                                                                                                                                                        |

## 2. Tài khoản

| #    | API                                                                          | Method & Endpoint            | Auth |
| ---- | ---------------------------------------------------------------------------- | ---------------------------- | ---- |
| A1   | [Đăng ký](#a1-đăng-ký)                                                       | `POST /auth/register`        | —    |
| A2   | [Xác thực email](#a2-xác-thực-email)                                         | `POST /auth/verify-email`    | —    |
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

**Quản lý tài khoản Employee (UC-05-b)** — chỉ LM dùng được, chỉ áp dụng cho tài khoản Employee. Customer tự đăng ký ([A1](#a1-đăng-ký)), không thuộc chức năng này. Phân quyền ở [R15](#1-quy-tắc-nghiệp-vụ).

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

```json
{
  "fullName": "Nguyễn Minh Khang",
  "email": "khang@saigonracing.vn",
  "password": "Racing2026",
  "confirmPassword": "Racing2026"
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

### A2. Xác thực email

Người dùng nhập OTP nhận trong email để kích hoạt tài khoản. Thành công thì FE chuyển về màn hình Đăng nhập.

`POST /api/v1/auth/verify-email`

| Field   | Type   | Bắt buộc | Mô tả            |
| ------- | ------ | -------- | ---------------- |
| `email` | string | Yes      | Email đã đăng ký |
| `otp`   | string | Yes      | 6 chữ số         |

```json
{ "email": "khang@saigonracing.vn", "otp": "482913" }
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
| `purpose` | string | Yes      | `EMAIL_VERIFICATION` hoặc `PASSWORD_RESET` |

```json
{ "email": "khang@saigonracing.vn", "purpose": "EMAIL_VERIFICATION" }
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
{ "email": "khang@saigonracing.vn", "password": "Racing2026" }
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
    "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refreshToken": "rt_9f8e7d6c5b4a39281706f5e4d3c2b1a0",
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

### A5. Làm mới token

Đổi `refreshToken` lấy cặp token mới khi `accessToken` hết hạn.

`POST /api/v1/auth/refresh-token`

```json
{ "refreshToken": "rt_9f8e7d6c5b4a39281706f5e4d3c2b1a0" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Token refreshed successfully",
  "value": {
    "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refreshToken": "rt_0a1b2c3d4e5f60718293a4b5c6d7e8f9",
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
{ "email": "khang@saigonracing.vn" }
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
  "email": "khang@saigonracing.vn",
  "otp": "730251",
  "newPassword": "NewPass2026",
  "confirmPassword": "NewPass2026"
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
{ "refreshToken": "rt_0a1b2c3d4e5f60718293a4b5c6d7e8f9" }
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
    "email": "khang@saigonracing.vn",
    "accountType": "CUSTOMER",
    "status": "ACTIVE",
    "role": "CUSTOMER",
    "fullName": "Nguyễn Minh Khang",
    "phone": "0901234567",
    "address": "12 Nguyễn Huệ, Quận 1, TP.HCM",
    "country": "Vietnam",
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

> **BR — Đổi email (áp dụng cho A10a và A10b):** gửi `email` mới **không** đổi ngay `Account.email`. Hệ thống gửi OTP 6 số tới email mới; chỉ sau khi người dùng xác thực OTP thì email mới mới được áp dụng và hiển thị. Trước đó `value.email` vẫn là email hiện tại (đã verified), `value.pendingEmail` là email đang chờ xác thực; các field khác trong cùng request vẫn được lưu bình thường. Gửi email trùng email hiện tại thì bỏ qua.
>
> ⏳ **Chờ chốt:** contract chưa có API nhập OTP cho email mới (đề xuất tái dùng A2/A3 với `purpose = EMAIL_CHANGE`) và chưa có chỗ lưu email chờ xác thực (Redis hay cột riêng). Nếu FE cần hiện trạng thái "chờ xác thực" sau khi tải lại trang thì A9 cũng phải trả `pendingEmail`.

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
  "currentPassword": "Racing2026",
  "newPassword": "NewPass2026",
  "confirmPassword": "NewPass2026"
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
        "email": "nam.tran@pegaxus.com",
        "phone": "0912345678",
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
    "email": "nam.tran@pegaxus.com",
    "fullName": "Trần Văn Nam",
    "phone": "0912345678",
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
  "email": "nam.tran@pegaxus.com",
  "phone": "0912345678",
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
| `role`          | string | No       | Một trong `employee_role`                                                                                           |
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

- `ACTIVE → INACTIVE`: vô hiệu hóa tạm thời; tài khoản vẫn xuất hiện trong A12 và có thể kích hoạt lại.
- `INACTIVE → ACTIVE`: kích hoạt lại tài khoản.
- `ACTIVE` / `INACTIVE → SUSPENDED`: xóa mềm vĩnh viễn trong phạm vi nghiệp vụ; BE đồng thời đặt `Account.is_deleted = true` và `Employee.is_deleted = true`, ghi thông tin xóa, thu hồi token và loại tài khoản khỏi A12.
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

## 3. Ngựa của khách hàng

Danh sách ngựa riêng của từng Customer (bảng `Horse`). Khi tạo yêu cầu vận chuyển, khách chọn ngựa từ danh sách này.

| #   | API                                          | Method & Endpoint       | Role         |
| --- | -------------------------------------------- | ----------------------- | ------------ |
| H1  | [Danh sách ngựa](#h1-danh-sách-ngựa)         | `GET /horses`           | Customer     |
| H2  | [Thêm ngựa](#h2-thêm-ngựa)                   | `POST /horses`          | Customer     |
| H3  | [Sửa thông tin ngựa](#h3-sửa-thông-tin-ngựa) | `PUT /horses/{horseId}` | Customer     |
| H4  | [Chi tiết ngựa](#h4-chi-tiết-ngựa)           | `GET /horses/{horseId}` | Customer, LM |

**Object `Horse`**

| Field                     | Type          | Bắt buộc (khi gửi) | Mô tả                                                    |
| ------------------------- | ------------- | ------------------ | -------------------------------------------------------- |
| `horseId`                 | number        | —                  | Chỉ có trong response                                    |
| `horseName`               | string        | Yes                | Tên ngựa, tối đa 150 ký tự                               |
| `sex`                     | string        | No                 | `HorseSex`                                               |
| `breed`                   | string        | No                 | Giống ngựa                                               |
| `dateOfBirth`             | string (date) | No                 | Ngày sinh                                                |
| `color`                   | string        | No                 | Màu lông                                                 |
| `countryOfOrigin`         | string        | No                 | Nước xuất xứ                                             |
| `passportNumber`          | string        | No                 | Số hộ chiếu ngựa, không trùng toàn hệ thống              |
| `microchipNumber`         | string        | No                 | Mã chip định danh cấy dưới da, không trùng toàn hệ thống |
| `identificationNotes`     | string        | No                 | Đặc điểm nhận dạng                                       |
| `avatar`                  | object        | No                 | Chỉ gửi khi thêm/sửa: `{ "publicId": "avatars/..." }` của ảnh vừa upload (xem mục Avatar ngựa) |
| `avatarUrl`               | string        | —                  | Chỉ có trong response: URL ảnh đại diện, `null` nếu chưa có |
| `createdAt` / `updatedAt` | string        | —                  | Chỉ có trong response                                    |

### H1. Danh sách ngựa

🔒 Lấy các con ngựa của Customer đang đăng nhập, dùng cho màn quản lý ngựa và ô chọn ngựa khi tạo yêu cầu.

`GET /api/v1/horses?pageIndex=1&pageSize=20&search=Golden`

| Query                    | Type   | Bắt buộc | Mô tả                                        |
| ------------------------ | ------ | -------- | -------------------------------------------- |
| `pageIndex` / `pageSize` | number | No       | Mặc định `1` / `10`                          |
| `search`                 | string | No       | Tìm theo tên ngựa, mã microchip, số hộ chiếu |

**`200 OK`** — chỉ các field đủ để dựng bảng danh sách và ô chọn ngựa. Xem đầy đủ thì gọi [H4](#h4-chi-tiết-ngựa).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horses retrieved successfully",
  "value": {
    "items": [
      {
        "horseId": 71,
        "horseName": "Golden Thunder",
        "sex": "MALE",
        "breed": "Thoroughbred",
        "microchipNumber": "985112003456781",
        "avatarUrl": "https://res.cloudinary.com/.../image/upload/v1/avatars/.../golden.png"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### H2. Thêm ngựa

`POST /api/v1/horses`

```json
{
  "horseName": "Silver Arrow",
  "sex": "FEMALE",
  "breed": "Thoroughbred",
  "dateOfBirth": "2022-10-02",
  "color": "Grey",
  "countryOfOrigin": "Australia",
  "weightKg": 520.5,
  "heightCm": 165.2,
  "passportNumber": "AUS-TB-2022-0001",
  "microchipNumber": "985112003456782",
  "identificationNotes": "White mark on forehead",
  "avatar": { "publicId": "avatars/9b2e4a10-6c3d-4e8f-a1b2-7d9c0e5f3a21/5f1d8c2a7b3e4c9d8a6b1e2f3c4d5a6b" }
}
```

**`201 Created`** — trả `horseId` để FE chèn ngựa mới vào ô chọn hoặc gọi tiếp [B2](#b2-thêm-ngựa-vào-yêu-cầu).

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Horse added successfully",
  "value": { "horseId": 72, "horseName": "Silver Arrow" }
}
```

| HTTP | errorCode             | Message                                  |
| ---- | --------------------- | ---------------------------------------- |
| 409  | `DUPLICATE_MICROCHIP` | The microchip number already exists      |
| 409  | `DUPLICATE_PASSPORT`  | The horse passport number already exists |

Số microchip và số hộ chiếu chỉ so trùng với ngựa **chưa xóa**. Ngựa đã xóa mềm không còn chặn việc thêm lại cùng số (tạo ngựa mới, bản cũ giữ làm lịch sử); áp dụng cho cả thêm và sửa ngựa.

#### Avatar ngựa (ảnh đại diện)

Ảnh ngựa dùng đúng luồng upload avatar của tài khoản, không có API upload riêng:

1. `POST /api/v1/uploads/signature` với `{ "entity": "avatar", "contentType": "image/png", "sizeBytes": 123456 }`. Chỉ nhận JPG/PNG, tối đa 10 MB. Response trả `publicId` (dạng `avatars/{accountId}/...`) và tham số ký.
2. FE upload thẳng ảnh lên Cloudinary bằng tham số đó.
3. Gửi `avatar: { "publicId": "..." }` trong H2 (thêm) hoặc H3 (sửa). BE xác nhận ảnh với Cloudinary rồi lưu URL công khai vào `avatarUrl`.

- Không gửi `avatar` ở H3: giữ nguyên ảnh hiện tại. Gửi `avatar` mới: thay ảnh. Hiện chưa có thao tác xóa ảnh.
- `avatarUrl` có trong H1 (danh sách) và H4 (chi tiết). Ngựa chưa có ảnh trả `null`.
- `publicId` phải thuộc tài khoản đang đăng nhập (`avatars/{accountId}/...`), nếu không `400 INVALID_PUBLIC_ID`.

| HTTP | errorCode | Khi nào |
| ---- | --------- | ------- |
| 400 | `INVALID_PUBLIC_ID` | `publicId` không thuộc tài khoản này |
| 400 | `INVALID_FILE_TYPE` | Không phải JPG/PNG |
| 400 | `INVALID_FILE` | Nội dung ảnh không khớp thông tin Cloudinary đã xác nhận |
| 404 | `UPLOAD_NOT_FOUND` | Ảnh chưa được upload lên Cloudinary |
| 413 | `FILE_TOO_LARGE` | Ảnh quá 10 MB |

### H3. Sửa thông tin ngựa

Request dùng cùng cấu trúc H2 và cập nhật toàn bộ field

- Có giá trị thì cập nhật.
- Gửi null thì xóa giá trị nullable.
  Bổ sung validation:
  - weightKg không âm.
  - heightCm không âm.
  - Giới hạn độ dài cho color, identificationNotes.

`PUT /api/v1/horses/{horseId}`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse information updated successfully",
  "value": null
}
```

| HTTP | errorCode                   | Message                                                        |
| ---- | --------------------------- | -------------------------------------------------------------- |
| 404  | `HORSE_NOT_FOUND`           | Horse not found                                                |
| 409  | `HORSE_IN_APPROVED_BOOKING` | The horse belongs to an approved booking and cannot be updated |

Cùng các lỗi của H2.

> Chặn sửa khi ngựa đã nằm trong yêu cầu `APPROVED` (quy tắc R15): hồ sơ đã được duyệt dựa trên thông tin cũ, sửa sau sẽ làm giấy tờ và dữ liệu không khớp.

### H4. Chi tiết ngựa

🔒 Xem đầy đủ thông tin một con ngựa. Dùng cho màn chi tiết, form sửa ngựa và popup sửa ngựa trong yêu cầu. **Customer** chỉ xem được ngựa của mình, **LM** xem được mọi con ngựa để đối chiếu khi duyệt.

`GET /api/v1/horses/{horseId}`

**`200 OK`** — `value` là object `Horse` đầy đủ.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse information retrieved successfully",
  "value": {
    "horseId": 71,
    "horseName": "Golden Thunder",
    "sex": "MALE",
    "breed": "Thoroughbred",
    "weightKg": 520.5,
    "heightCm": 165.2,
    "dateOfBirth": "2021-09-14",
    "color": "Bay",
    "countryOfOrigin": "Australia",
    "passportNumber": "AUS-TB-2021-0457",
    "microchipNumber": "985112003456781",
    "identificationNotes": "Đốm trắng trên trán",
    "avatarUrl": "https://res.cloudinary.com/.../image/upload/v1/avatars/.../golden.png",
    "createdAt": "2026-09-10T02:00:00Z",
    "updatedAt": "2026-09-10T02:00:00Z"
  }
}
```

| HTTP | errorCode         | Message         |
| ---- | ----------------- | --------------- |
| 404  | `HORSE_NOT_FOUND` | Horse not found |

---

## 4. Yêu cầu vận chuyển (Booking)

| #   | API                                                    | Method & Endpoint                               | Role         |
| --- | ------------------------------------------------------ | ----------------------------------------------- | ------------ |
| B1  | [Tạo yêu cầu](#b1-tạo-yêu-cầu)                         | `POST /bookings`                                | Customer     |
| B2  | [Thêm ngựa vào yêu cầu](#b2-thêm-ngựa-vào-yêu-cầu)     | `POST /bookings/{bookingId}/horses`             | Customer     |
| B3  | [Sửa ghi chú ngựa](#b3-sửa-ghi-chú-ngựa-trong-yêu-cầu) | `PATCH /bookings/{bookingId}/horses/{horseId}`  | Customer     |
| B4  | [Gỡ ngựa khỏi yêu cầu](#b4-gỡ-ngựa-khỏi-yêu-cầu)       | `DELETE /bookings/{bookingId}/horses/{horseId}` | Customer     |
| B5  | [Cập nhật yêu cầu](#b5-cập-nhật-yêu-cầu)               | `PATCH /bookings/{bookingId}`                   | Customer     |
| B6  | [Hủy yêu cầu](#b6-hủy-yêu-cầu)                         | `POST /bookings/{bookingId}/cancel`             | Customer     |
| B7  | [Danh sách](#b7-danh-sách-yêu-cầu)                     | `GET /bookings`                                 | Customer, LM |
| B8  | [Chi tiết](#b8-chi-tiết-yêu-cầu)                       | `GET /bookings/{bookingId}`                     | Customer, LM |
| B9  | [Phê duyệt](#b9-phê-duyệt)                             | `POST /bookings/{bookingId}/approve`            | LM           |
| B10 | [Từ chối](#b10-từ-chối)                                | `POST /bookings/{bookingId}/reject`             | LM           |
| B11 | [Lịch sử](#b11-lịch-sử-yêu-cầu)                        | `GET /bookings/{bookingId}/histories`           | Customer, LM |

> Tất cả đều 🔒. **LM** = Logistics Manager.

**Lỗi dùng chung cho module này:**

| HTTP | errorCode                     | Message                                                                     | Dùng ở           |
| ---- | ----------------------------- | --------------------------------------------------------------------------- | ---------------- |
| 400  | `DEPARTURE_DATE_OUT_OF_RANGE` | A domestic booking needs a departure date at least 3 weeks from today / An international booking needs a departure date at least 2 months from today | B1, B5           |
| 400  | `ARRIVAL_DATE_INVALID`        | The arrival date cannot be earlier than the departure date                  | B1, B5           |
| 404  | `BOOKING_NOT_FOUND`           | Booking not found                                                           | B2 → B11         |
| 404  | `HORSE_NOT_FOUND`             | Horse not found                                                             | B1, B2           |
| 409  | `INVALID_BOOKING_STATUS`      | This action cannot be performed while the booking is in {statusName} status | B2 → B6, B9, B10 |

### 4.0. Object `Booking`

Trả về ở B1, B5, B8.

| Field                                       | Type                  | Mô tả                                                                                                                   |
| ------------------------------------------- | --------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `bookingId`                                 | number                | ID yêu cầu                                                                                                              |
| `bookingCode`                               | string                | Mã yêu cầu, hệ thống tự sinh (ví dụ `BK-20260917-0001`)                                                                 |
| `status` / `statusName`                     | string                | `BookingStatus` và tên hiển thị                                                                                         |
| `customer`                                  | object                | `customerId`, `fullName`, `phone`                                                                                       |
| `originAddress` / `originCountry`           | string                | Điểm đi                                                                                                                 |
| `originLatitude` / `originLongitude`        | number \| null        | Toạ độ điểm đi Customer chọn trên bản đồ; `null` với yêu cầu tạo trước khi có tính năng này                         |
| `destinationAddress` / `destinationCountry` | string                | Điểm đến                                                                                                                |
| `destinationLatitude` / `destinationLongitude` | number \| null    | Toạ độ điểm đến; `null` với yêu cầu cũ                                                                                  |
| `requestedDepartureDate`                    | string (date)         | Ngày mong muốn khởi hành                                                                                                |
| `requestedArrivalDate`                      | string (date) \| null | Ngày mong muốn đến nơi                                                                                                  |
| `totalHorses`                               | number                | Tổng số ngựa, hệ thống tự đếm                                                                                           |
| `horses`                                    | array                 | Ngựa trong yêu cầu: `horseId`, `horseName`, `sex`, `breed`, `microchipNumber`, `passportNumber`, `specialHandlingNotes` |
| `specialRequirements`                       | string \| null        | Yêu cầu đặc biệt cho cả chuyến (xe chuyên dụng, người đi kèm…)                                                          |
| `customerNote`                              | string \| null        | Ghi chú của khách                                                                                                       |
| `assignedEmployee`                          | object \| null        | LM đã duyệt / từ chối: `employeeId`, `fullName`                                                                         |
| `submittedAt`                               | string                | Thời điểm gửi yêu cầu (= lúc tạo)                                                                                       |
| `approvedAt` / `rejectedAt` / `cancelledAt` | string \| null        | Thời điểm duyệt / từ chối / hủy                                                                                         |
| `rejectionReason` / `cancellationReason`    | string \| null        | Lý do từ chối / hủy                                                                                                     |
| `transport`                                 | object \| null        | Chuyến vận chuyển tạo ra khi duyệt: `transportId`, `transportCode`, `status`                                            |
| `createdAt` / `updatedAt`                   | string                | Thời điểm tạo / sửa gần nhất. `updatedAt` dùng ở B5 để chống ghi đè                                                     |

```json
{
  "bookingId": 1024,
  "bookingCode": "BK-20260917-0001",
  "status": "PENDING",
  "statusName": "Chờ duyệt",
  "customer": {
    "customerId": 301,
    "fullName": "Nguyễn Minh Khang",
    "email": "abc@gmail.com",
    "phone": "0901234567"
  },
  "originAddress": "Flemington Racecourse, 448 Epsom Rd, Melbourne",
  "originCountry": "Australia",
  "originLatitude": -37.7886,
  "originLongitude": 144.9111,
  "destinationAddress": "Sha Tin Racecourse, Tai Po Road, Sha Tin",
  "destinationCountry": "Hong Kong",
  "destinationLatitude": 22.4008,
  "destinationLongitude": 114.2032,
  "requestedDepartureDate": "2026-10-20",
  "requestedArrivalDate": "2026-10-22",
  "totalHorses": 1,
  "horses": [
    {
      "horseId": 71,
      "horseName": "Golden Thunder",
      "sex": "MALE",
      "breed": "Thoroughbred",
      "microchipNumber": "985112003456781",
      "passportNumber": "AUS-TB-2021-0457",
      "specialHandlingNotes": "Chỉ ăn cỏ khô, không ngũ cốc"
    }
  ],
  "specialRequirements": "Xe có điều hòa, khoang đơn; cần bác sĩ thú y đi kèm",
  "customerNote": null,
  "assignedEmployee": null,
  "submittedAt": "2026-09-17T02:15:30Z",
  "approvedAt": null,
  "rejectedAt": null,
  "cancelledAt": null,
  "rejectionReason": null,
  "cancellationReason": null,
  "transport": null,
  "createdAt": "2026-09-17T02:15:30Z",
  "updatedAt": "2026-09-17T02:15:30Z"
}
```

### B1. Tạo yêu cầu

Customer tạo yêu cầu mới, chọn ngựa từ danh sách của mình (H1). Yêu cầu mới có trạng thái `PENDING`, hệ thống ghi lịch sử `CREATED`.

`POST /api/v1/bookings`

| Field                    | Type          | Bắt buộc | Mô tả                                                                                        |
| ------------------------ | ------------- | -------- | -------------------------------------------------------------------------------------------- |
| `originAddress`          | string        | Yes      | Địa chỉ điểm đi                                                                              |
| `originCountry`          | string        | Yes      | Quốc gia điểm đi                                                                             |
| `destinationAddress`     | string        | Yes      | Địa chỉ điểm đến                                                                             |
| `destinationCountry`     | string        | Yes      | Quốc gia điểm đến                                                                            |
| `originLatitude`         | number        | Yes      | −90 … 90. Điểm đi Customer chọn trên bản đồ (`decimal(10,4)`)                                |
| `originLongitude`        | number        | Yes      | −180 … 180                                                                                   |
| `destinationLatitude`    | number        | Yes      | −90 … 90. Điểm đến                                                                           |
| `destinationLongitude`   | number        | Yes      | −180 … 180                                                                                   |
| `requestedDepartureDate` | string (date) | Yes      | Theo quy tắc R8                                                                              |
| `requestedArrivalDate`   | string (date) | No       | Không trước ngày khởi hành                                                                   |
| `horses`                 | array         | No       | `[{ horseId, specialHandlingNotes }]`. `horseId` phải là ngựa của chính khách, không lặp lại |
| `specialRequirements`    | string        | No       | Yêu cầu đặc biệt cho cả chuyến                                                               |
| `customerNote`           | string        | No       | Ghi chú                                                                                      |

```json
{
  "originAddress": "Flemington Racecourse, 448 Epsom Rd, Melbourne",
  "originCountry": "Australia",
  "originLatitude": -37.7886,
  "originLongitude": 144.9111,
  "destinationAddress": "Sha Tin Racecourse, Tai Po Road, Sha Tin",
  "destinationCountry": "Hong Kong",
  "destinationLatitude": 22.4008,
  "destinationLongitude": 114.2032,
  "requestedDepartureDate": "2026-10-20",
  "requestedArrivalDate": "2026-10-22",
  "horses": [
    { "horseId": 71, "specialHandlingNotes": "Chỉ ăn cỏ khô, không ngũ cốc" }
  ],
  "specialRequirements": "Xe có điều hòa, khoang đơn; cần bác sĩ thú y đi kèm"
}
```

**`201 Created`** — chỉ trả ID và mã yêu cầu. FE chuyển sang màn chi tiết rồi gọi [B8](#b8-chi-tiết-yêu-cầu).

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Booking created successfully",
  "value": { "bookingId": 1024, "bookingCode": "BK-20260917-0001" }
}
```

| HTTP | errorCode                    | Message                                       |
| ---- | ---------------------------- | --------------------------------------------- |
| 400  | `DUPLICATE_HORSE_IN_BOOKING` | A horse can only be selected once per booking |
| 400  | `INVALID_COORDINATES`        | Latitude/longitude is invalid                 |

Thiếu một trong 4 field toạ độ → `400 VALIDATION_ERROR`. Cùng các lỗi `DEPARTURE_DATE_OUT_OF_RANGE`, `ARRIVAL_DATE_INVALID`, `HORSE_NOT_FOUND`.

### B2. Thêm ngựa vào yêu cầu

Thêm 1 con ngựa (của khách) vào yêu cầu. Hệ thống tính lại `totalHorses` và ghi lịch sử `UPDATED`.

`POST /api/v1/bookings/{bookingId}/horses`

| Field                  | Type   | Bắt buộc | Mô tả                                              |
| ---------------------- | ------ | -------- | -------------------------------------------------- |
| `horseId`              | number | Yes      | Ngựa lấy từ H1                                     |
| `specialHandlingNotes` | string | No       | Lưu ý chăm sóc riêng cho con ngựa này trong chuyến |

```json
{
  "horseId": 72,
  "specialHandlingNotes": "Hay căng thẳng khi lên xe, cần người dắt quen"
}
```

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Horse added to the booking successfully",
  "value": null
}
```

| HTTP | errorCode                  | Message                             |
| ---- | -------------------------- | ----------------------------------- |
| 409  | `HORSE_ALREADY_IN_BOOKING` | The horse is already in the booking |

Cùng các lỗi `BOOKING_NOT_FOUND`, `HORSE_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B3. Sửa ghi chú ngựa trong yêu cầu

Sửa lưu ý chăm sóc của 1 con ngựa **trong yêu cầu này**. Thông tin gốc của ngựa (tên, giống…) sửa ở H3. Ghi lịch sử `UPDATED`.

`PATCH /api/v1/bookings/{bookingId}/horses/{horseId}`

```json
{ "specialHandlingNotes": "Cần băng chân khi di chuyển" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse notes updated successfully",
  "value": null
}
```

| HTTP | errorCode              | Message                         |
| ---- | ---------------------- | ------------------------------- |
| 404  | `HORSE_NOT_IN_BOOKING` | The horse is not in the booking |

Cùng các lỗi `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B4. Gỡ ngựa khỏi yêu cầu

Gỡ ngựa khỏi yêu cầu (xóa dòng `BookingHorse`). Ngựa **vẫn còn** trong danh sách ngựa của khách. Ghi lịch sử `UPDATED`.

`DELETE /api/v1/bookings/{bookingId}/horses/{horseId}`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse removed from the booking successfully",
  "value": null
}
```

Lỗi riêng: giống B3.

### B5. Cập nhật yêu cầu

Sửa thông tin chung của yêu cầu, chỉ gửi field cần đổi. Hệ thống cập nhật `updatedAt` và ghi lịch sử `UPDATED`.

`PATCH /api/v1/bookings/{bookingId}`

| Field                                       | Type          | Bắt buộc | Mô tả                                                                                                   |
| ------------------------------------------- | ------------- | -------- | ------------------------------------------------------------------------------------------------------- |
| `lastUpdatedAt`                             | string        | Yes      | Giá trị `updatedAt` FE đang giữ. Nếu dữ liệu đã bị thay đổi sau thời điểm này thì từ chối, tránh ghi đè |
| `originAddress` / `originCountry`           | string        | No       | Điểm đi                                                                                                 |
| `destinationAddress` / `destinationCountry` | string        | No       | Điểm đến                                                                                                |
| `originLatitude` / `originLongitude`        | number        | No       | Phải gửi **cùng nhau**; chỉ gửi một → `400 VALIDATION_ERROR`. Khi Customer chọn lại điểm trên bản đồ, gửi đủ địa chỉ, nước và toạ độ của điểm đó |
| `destinationLatitude` / `destinationLongitude` | number     | No       | Như trên                                                                                                |
| `requestedDepartureDate`                    | string (date) | No       | Theo quy tắc R8                                                                                         |
| `requestedArrivalDate`                      | string (date) | No       | Không trước ngày khởi hành                                                                              |
| `specialRequirements`                       | string        | No       | Yêu cầu đặc biệt cho cả chuyến                                                                          |
| `customerNote`                              | string        | No       | Ghi chú                                                                                                 |

```json
{
  "lastUpdatedAt": "2026-09-17T02:15:30Z",
  "requestedDepartureDate": "2026-10-25",
  "requestedArrivalDate": "2026-10-27"
}
```

**`200 OK`** — trả `updatedAt` mới để FE dùng cho lần sửa kế tiếp.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Booking updated successfully",
  "value": { "updatedAt": "2026-09-17T04:10:00Z" }
}
```

| HTTP | errorCode          | Message                                               |
| ---- | ------------------ | ----------------------------------------------------- |
| 409  | `BOOKING_MODIFIED` | The booking was just modified. Please reload the page |
| 400  | `INVALID_COORDINATES` | Latitude/longitude is invalid                      |

Cùng các lỗi `DEPARTURE_DATE_OUT_OF_RANGE`, `ARRIVAL_DATE_INVALID`, `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B6. Hủy yêu cầu

Customer hủy yêu cầu đang `PENDING`. Hệ thống lưu `cancelled_at`, `cancellation_reason` và ghi lịch sử `CANCELLED`.

`POST /api/v1/bookings/{bookingId}/cancel`

```json
{ "reason": "Giải đua bị hoãn, không cần vận chuyển nữa" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Booking cancelled successfully",
  "value": null
}
```

| HTTP | errorCode         | Message                 |
| ---- | ----------------- | ----------------------- |
| 400  | `REASON_REQUIRED` | Please provide a reason |

Cùng các lỗi `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B7. Danh sách yêu cầu

Customer chỉ thấy yêu cầu của mình, LM thấy toàn bộ.

`GET /api/v1/bookings?pageIndex=1&pageSize=10&status=PENDING&search=BK-2026&sortBy=requestedDepartureDate:asc`

| Query       | Type   | Bắt buộc | Mô tả                                                                    |
| ----------- | ------ | -------- | ------------------------------------------------------------------------ |
| `pageIndex` | number | No       | Mặc định `1`                                                             |
| `pageSize`  | number | No       | Mặc định `10`                                                            |
| `search`    | string | No       | Tìm theo mã yêu cầu. LM tìm thêm theo tên khách hàng                     |
| `status`    | string | No       | Lọc theo `BookingStatus`                                                 |
| `sortBy`    | array  | No       | `createdAt` hoặc `requestedDepartureDate`. Mặc định `["createdAt:desc"]` |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Bookings retrieved successfully",
  "value": {
    "items": [
      {
        "bookingId": 1024,
        "bookingCode": "BK-20260917-0001",
        "status": "PENDING",
        "statusName": "Chờ duyệt",
        "customerName": "Nguyễn Minh Khang",
        "originCountry": "Australia",
        "destinationCountry": "Hong Kong",
        "requestedDepartureDate": "2026-10-20",
        "totalHorses": 2,
        "createdAt": "2026-09-17T02:15:30Z"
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

### B8. Chi tiết yêu cầu

`GET /api/v1/bookings/{bookingId}`

**`200 OK`** — `value` là [`Booking`](#40-object-booking) đầy đủ.

Lỗi riêng: `BOOKING_NOT_FOUND`.

### B9. Phê duyệt

LM duyệt yêu cầu. Hệ thống:

1. Chuyển trạng thái sang `APPROVED`, lưu `assigned_employee_id` = LM và `approved_at`.
2. Tạo `Transport` mới (trạng thái `CREATED`) gắn với yêu cầu (R12).
3. Ghi lịch sử `APPROVED` và gửi email báo khách.

Không cần body.

`POST /api/v1/bookings/{bookingId}/approve`

**`200 OK`** — `transport` là dữ liệu server vừa tạo, LM cần thấy mã chuyến.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Booking approved successfully",
  "value": {
    "status": "APPROVED",
    "transport": {
      "transportId": 88,
      "transportCode": "TP-20260917-0001",
      "status": "CREATED"
    }
  }
}
```

| HTTP | errorCode              | Message                                         |
| ---- | ---------------------- | ----------------------------------------------- |
| 422  | `BOOKING_HAS_NO_HORSE` | A booking without any horses cannot be approved |

Cùng các lỗi `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B10. Từ chối

LM từ chối yêu cầu đang `PENDING` (kể cả khi thấy yêu cầu không thể thực hiện), bắt buộc có lý do. Hệ thống lưu `assigned_employee_id`, `rejected_at`, `rejection_reason`, ghi lịch sử `REJECTED` và gửi email báo khách.

`POST /api/v1/bookings/{bookingId}/reject`

```json
{ "reason": "Không có chuyến bay chở ngựa phù hợp trong thời gian yêu cầu" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Booking rejected successfully",
  "value": null
}
```

| HTTP | errorCode         | Message                 |
| ---- | ----------------- | ----------------------- |
| 400  | `REASON_REQUIRED` | Please provide a reason |

Cùng các lỗi `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B11. Lịch sử yêu cầu

Toàn bộ lịch sử của yêu cầu từ bảng `BookingStatusHistory`, sắp xếp từ cũ đến mới.

Luồng ghi nhận:

1. BE xác thực quyền thao tác và trạng thái hiện tại của Booking.
2. BE cập nhật Booking (hoặc dữ liệu liên quan như `BookingHorse`) và tạo một dòng `BookingStatusHistory` trong **cùng database transaction**.
3. `changed_by_account_id` lấy từ access token; `changed_at` do server tạo; `previous_status` và `new_status` phản ánh trạng thái trước/sau thao tác; `reason` lưu lý do hoặc mô tả nội dung đã sửa.
4. Nếu cập nhật Booking hoặc ghi lịch sử thất bại, transaction rollback toàn bộ để không có thay đổi thiếu audit trail.
5. B11 đọc các dòng lịch sử theo `changed_at` tăng dần và trả về người thao tác, thời điểm, trạng thái trước/sau và lý do.

`GET /api/v1/bookings/{bookingId}/histories`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Booking history retrieved successfully",
  "value": [
    {
      "historyId": 5001,
      "previousStatus": null,
      "newStatus": "PENDING",
      "reason": null,
      "changedBy": {
        "accountId": 501,
        "fullName": "Nguyễn Minh Khang",
        "role": "CUSTOMER"
      },
      "changedAt": "2026-09-17T02:15:30Z"
    },
    {
      "historyId": 5002,
      "previousStatus": "PENDING",
      "newStatus": "PENDING",
      "reason": "Added horse Silver Arrow",
      "changedBy": {
        "accountId": 501,
        "fullName": "Nguyễn Minh Khang",
        "role": "CUSTOMER"
      },
      "changedAt": "2026-09-17T03:00:00Z"
    },
    {
      "historyId": 5003,
      "previousStatus": "PENDING",
      "newStatus": "APPROVED",
      "reason": null,
      "changedBy": {
        "accountId": 402,
        "fullName": "Lê Hoàng Phúc",
        "role": "LOGISTICS_MANAGER"
      },
      "changedAt": "2026-09-17T07:00:00Z"
    }
  ]
}
```

Lỗi riêng: `BOOKING_NOT_FOUND`.

---

## 5. Lưu OTP bằng Redis

| Key                              | Value                                  | TTL      | Dùng ở                                            |
| -------------------------------- | -------------------------------------- | -------- | ------------------------------------------------- |
| `otp:{purpose}:{email}`          | `{ "codeHash": "...", "attempts": 0 }` | 300 giây | A1, A3, A6 ghi; A2, A7 đọc                        |
| `otp-cooldown:{purpose}:{email}` | `1`                                    | 60 giây  | A3, A6: còn key này thì trả `OTP_RESEND_TOO_SOON` |

`{purpose}` là `EMAIL_VERIFICATION` hoặc `PASSWORD_RESET`.

**Gửi OTP (A1, A3, A6):**

1. Sinh 6 chữ số ngẫu nhiên.
2. Ghi đè key `otp:...` (mã cũ, nếu có, mất hiệu lực) và tạo key `otp-cooldown:...`.
3. Gửi mã qua email.

**Kiểm tra OTP (A2, A7):**

1. Không tìm thấy key → `OTP_EXPIRED`. Redis tự xóa key khi hết TTL.
2. So `codeHash` với mã người dùng nhập:
   - **Sai:** tăng `attempts`. Đủ 5 lần thì xóa key và trả `OTP_TOO_MANY_ATTEMPTS`; chưa đủ thì trả `OTP_INVALID`.
   - **Đúng:** xóa key (mỗi mã chỉ dùng 1 lần), rồi xử lý tiếp:
     - A2: gán `email_verified_at`.
     - A7: đổi mật khẩu và thu hồi mọi refresh token.

> Chỉ lưu **bản băm** của mã (ví dụ SHA-256), không lưu mã gốc.
