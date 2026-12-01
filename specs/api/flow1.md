# API Contract — Flow 1: Tài khoản & Yêu cầu vận chuyển

> **Căn cứ:** Use case Flow 1 + Physical ERD Consolidated Final V5 (bảng `Account`, `Customer`, `Employee`, `Horse`, `Booking`, `BookingHorse`, `BookingStatusHistory`, `Transport`)

## Mục lục

- [0. Quy ước chung](#0-quy-ước-chung)
- [1. Quy tắc nghiệp vụ](#1-quy-tắc-nghiệp-vụ)
- [2. Tài khoản](#2-tài-khoản)
- [3. Ngựa của khách hàng](#3-ngựa-của-khách-hàng)
- [4. Yêu cầu vận chuyển (Booking)](#4-yêu-cầu-vận-chuyển-booking)
- [5. Lưu OTP bằng Redis](#5-lưu-otp-bằng-redis)
- [6. Hóa đơn & Thanh toán (UC-67 → UC-70)](#6-hóa-đơn--thanh-toán-uc-67-uc-68-uc-69-uc-70)

---

## 0. Quy ước chung

- **Base URL:** `/api/v1`
- **ID:** UUID
- **Thời điểm (timestamp):** ISO 8601, mọi response luôn trả **UTC có hậu tố `Z`** (ví dụ `2026-09-17T08:00:00Z`). Request chấp nhận `Z` hoặc offset rõ ràng (ví dụ `+07:00`) và quy đổi về UTC; chuỗi thiếu múi giờ bị từ chối (`400 VALIDATION_ERROR`). Mọi kiểm tra "hôm nay" ở BE so theo ngày UTC.
- **Ngày (date):** `YYYY-MM-DD`, chỉ ngày (không gắn múi giờ). Ví dụ: `2026-10-20`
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
| R1  | Xác thực email (`EMAIL_VERIFICATION`), xác thực đổi email hồ sơ (`EMAIL_CHANGE`) và khôi phục mật khẩu (`PASSWORD_RESET`) bằng **OTP 6 số**, lưu trong **Redis** (xem [mục 5](#5-lưu-otp-bằng-redis)). Hiệu lực 5 phút (300 giây), gửi lại cách nhau tối thiểu 60 giây, nhập sai quá 5 lần thì mã bị hủy |
| R2  | `accessToken` hết hạn sau **15 phút**, `refreshToken` sau **7 ngày**. Mỗi lần làm mới, hệ thống trả cặp token mới và vô hiệu `refreshToken` cũ. Refresh token lưu ở bảng `RefreshToken`; access token không lưu |
| R3  | Đăng ký tạo 1 `Account` (`CUSTOMER`) + 1 `Customer` kèm `customerCode` (`CUS-XXXX-XXX`). Khách hàng đăng ký qua Email/Mật khẩu ([A1](#a1-đăng-ký), chưa xác thực email thì không đăng nhập được) hoặc Google OAuth 2.0 ([A1b](#a1b-đăng-nhập--đăng-ký-qua-google-oauth)). Nhân sự nội bộ không tự đăng ký, xem R3a |
| R3a | Tài khoản Employee **do LM cấp** ([A14](#a14-cấp-tài-khoản-employee)). Khi tạo `Account` + `Employee`, BE tự sinh `employeeCode` duy nhất (`EMP-XXXX-XXX`); mã này là định danh bất biến, không nhận từ client và không được sửa sau khi cấp. Giá trị mặc định: `account_type = EMPLOYEE`, `status = ACTIVE`, `Employee.is_active = true`, mật khẩu mặc định cấu hình phía BE, lưu dạng hash. Email do LM nhập, **không cần xác thực OTP**: BE gán `email_verified_at` = thời điểm tạo để tài khoản đăng nhập được (A4 chặn tài khoản chưa xác thực) |
| R4  | Chỉ cho Employee đăng nhập khi `Account.status = ACTIVE`, `Account.is_deleted = false`, `Employee.is_active = true` và `Employee.is_deleted = false`. `Account.status = INACTIVE` là khóa tạm thời và có thể chuyển lại `ACTIVE`; `SUSPENDED` luôn đi cùng xóa mềm và không thể khôi phục qua API quản lý tài khoản |
| R5  | **Ngựa thuộc về khách hàng** (`Horse.customer_id`): khách tạo ngựa một lần, dùng lại cho nhiều yêu cầu. `microchipNumber` (15 chữ số) và `passportNumber` (15 ký tự) là bắt buộc (BR-019), không được trùng trong các bản ghi chưa xóa mềm (`is_deleted = false`) và **chỉ đọc (read-only)** khi chỉnh sửa. Chặn cả **sửa (`PUT`) lẫn xóa (`DELETE`)** khi ngựa đang thuộc Booking ở trạng thái `PENDING` hoặc `APPROVED` |
| R6  | Mỗi yêu cầu có từ **1 đến 9 con ngựa** (tối đa **9 ngựa** mỗi Booking, khớp giới hạn sức chứa xe chuyên dụng Tier L), mỗi con ngựa chỉ xuất hiện 1 lần trong 1 yêu cầu. Chỉ được chọn ngựa của chính mình |
| R7  | Điểm đi và điểm đến **không bắt buộc** khác quốc gia, nhưng bắt buộc nằm trong phạm vi **27 quốc gia EU + Vương quốc Anh (`GB`)** sử dụng mã **ISO 3166-1 alpha-2** (BR-005). Tọa độ lưu `decimal(10,4)` |
| R8  | `requestedDepartureDate` (`date` `YYYY-MM-DD`) phải cách ngày hiện tại (UTC) tối thiểu **3 tuần (21 ngày)** với tuyến nội địa (cùng 1 nước thuộc 27 nước EU + `GB`) và tối thiểu **2 tháng (60 ngày)** với tuyến quốc tế (hai nước EU/UK khác nhau). **Không có ngày tối đa.** BE kiểm cả khi tạo và khi sửa (theo tuyến sau khi sửa). `requestedArrivalDate` (nếu có) không được trước ngày khởi hành |
| R9  | Chỉ Customer tạo yêu cầu mới được sửa yêu cầu và danh sách ngựa trong yêu cầu, và chỉ khi yêu cầu đang `PENDING` |
| R10 | **Hủy bởi Customer:** chỉ khi Booking đang **`PENDING`**, bắt buộc lý do (tối thiểu 10 ký tự). **Duyệt / Từ chối:** chỉ LM, chỉ khi `PENDING`; từ chối bắt buộc lý do (tối thiểu 10 ký tự); phải có **1–9 ngựa** mới được duyệt. LM xử lý được lưu vào `Booking.assigned_employee_id`. **Hủy Booking đã duyệt bởi LM (B12):** qua `PATCH /bookings/{bookingId}/negotiated-status` (`status = CANCELLED`, lý do tối thiểu 10 ký tự), chỉ khi `Transport` chưa `IN_TRANSIT` hoặc `COMPLETED`. Khi hủy, hệ thống tự động đóng toàn bộ theo cascade trong cùng một transaction: Transport/TransportPlan/RoutePlan (`CANCELLED`), Dossier MAIN/EXTRA (`CLOSED`), DocumentRequest OPEN (`CANCELLED`), Handover PLANNED/IN_PROGRESS (`CANCELLED`), Hóa đơn chưa trả (`CANCELLED`), xe gán về `AVAILABLE`. Tiền đã trả không hoàn. |
| R11 | Không tạo bảng `AuditLog` dùng chung. `BookingStatusHistory` chỉ ghi nhận các sự kiện **chuyển trạng thái** của Booking theo DB `booking_history_type` (`SUBMIT`, `APPROVE`, `REJECT`, `CANCEL`): khi tạo (`SUBMIT`: `previous_status = null`, `new_status = PENDING`), duyệt (`APPROVE`: `PENDING → APPROVED`), từ chối (`REJECT`: `PENDING → REJECTED`), hủy (`CANCEL`: `PENDING/APPROVED → CANCELLED`). Thao tác chỉnh sửa nội dung/danh sách ngựa khi đang `PENDING` (B2–B5) cập nhật trực tiếp `Booking.updated_at` và **không** tạo bản ghi `PENDING → PENDING` trong `BookingStatusHistory`. Không có trạng thái `DRAFT` trên Booking. |
| R12 | Khi yêu cầu được duyệt, hệ thống **tự tạo duy nhất 1 `Transport`** (trạng thái `CREATED`, mã `TR-YYYYMMDD-XXXX`) gắn với yêu cầu đó (quan hệ 1-1). `TransportPlan` và `QUOTATION` do LM chủ động tạo ở Flow 3 (UC-34) và Flow 1 (UC-67) theo BR-044 |
| R13 | Khi yêu cầu được duyệt hoặc bị từ chối, hệ thống **gửi email** thông báo cho khách hàng                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| R14 | Customer chỉ xem được yêu cầu và ngựa của mình. Truy cập dữ liệu của người khác trả `404`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| R15 | **Quản lý tài khoản Employee (UC-05-b) chỉ dành cho LM:** chỉ LM dùng được A12–A16, và chỉ trên tài khoản Employee. Employee (mọi `employee_role` khác) gọi các API này bị `403`; hồ sơ của mình dùng A9 / A10b. Không có API nào cho LM hoặc Employee xem, tạo, sửa Customer, vì Customer tự đăng ký (A1). Phải kiểm tra phía server, không chỉ ẩn nút trên FE (chống IDOR)                                                                                                                                                                                                                                                                                                                           |
| R16 | Khi `Account.status` chuyển sang `INACTIVE` / `SUSPENDED` ([A16](#a16-đổi-trạng-thái--xóa-mềm-tài-khoản-employee)) hoặc `Employee.is_active` chuyển sang `false` ([A15](#a15-sửa-thông-tin-làm-việc-của-employee)), hệ thống thu hồi mọi `RefreshToken` còn hiệu lực của tài khoản đó (đặt `revoked_at`). Với `SUSPENDED`, trong cùng transaction BE đặt `Account.is_deleted = true`, `Employee.is_deleted = true`, ghi `deleted_at`, `deleted_by_account_id`; tài khoản biến mất khỏi danh sách và không được chuyển lại `ACTIVE` / `INACTIVE`                                                                                                                                                        |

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

## 3. Ngựa của khách hàng

Danh sách ngựa riêng của từng Customer (bảng `Horse`). Khi tạo yêu cầu vận chuyển, khách chọn ngựa từ danh sách này.

| #   | API                                          | Method & Endpoint       | Role         |
| --- | -------------------------------------------- | ----------------------- | ------------ |
| H1  | [Danh sách ngựa](#h1-danh-sách-ngựa)         | `GET /horses`           | Customer     |
| H2  | [Thêm ngựa](#h2-thêm-ngựa)                   | `POST /horses`          | Customer     |
| H3  | [Sửa thông tin ngựa](#h3-sửa-thông-tin-ngựa) | `PUT /horses/{horseId}`    | Customer     |
| H4  | [Chi tiết ngựa](#h4-chi-tiết-ngựa)           | `GET /horses/{horseId}`    | Customer, LM |
| H5  | [Xóa mềm ngựa](#h5-xóa-mềm-ngựa)             | `DELETE /horses/{horseId}` | Customer     |

**Object `Horse`**

| Field                     | Type          | Bắt buộc (khi gửi) | Mô tả                                                    |
| ------------------------- | ------------- | ------------------ | -------------------------------------------------------- |
| `horseId`                 | number        | —                  | Chỉ có trong response                                    |
| `horseName`               | string        | Yes                | Tên ngựa, tối đa 150 ký tự                               |
| `sex`                     | string        | No                 | `HorseSex` (`MALE`, `FEMALE`, `GELDING`)                 |
| `breed`                   | string        | No                 | Giống ngựa                                               |
| `dateOfBirth`             | string (date) | No                 | Ngày sinh (`YYYY-MM-DD`)                                 |
| `color`                   | string        | No                 | Màu lông                                                 |
| `countryOfOrigin`         | string        | No                 | Nước xuất xứ                                             |
| `passportNumber`          | string        | Yes (khi tạo)      | Số hộ chiếu ngựa (15 ký tự chuẩn BR-019), không trùng toàn hệ thống (`is_deleted = false`), Read-only khi sửa |
| `microchipNumber`         | string        | Yes (khi tạo)      | Mã chip định danh cấy dưới da (15 chữ số chuẩn BR-019), không trùng toàn hệ thống (`is_deleted = false`), Read-only khi sửa |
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
  "countryOfOrigin": "FR",
  "weightKg": 520.5,
  "heightCm": 165.2,
  "passportNumber": "250TB2022000001",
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

| HTTP | errorCode                 | Message                                                                            |
| ---- | ------------------------- | ---------------------------------------------------------------------------------- |
| 404  | `HORSE_NOT_FOUND`         | Horse not found                                                                    |
| 409  | `HORSE_IN_ACTIVE_BOOKING` | The horse belongs to an active booking (PENDING or APPROVED) and cannot be updated |

Cùng các lỗi của H2 (`passportNumber` và `microchipNumber` là Read-only không được sửa).

> Chặn sửa khi ngựa đã nằm trong yêu cầu đang hoạt động (`PENDING` hoặc `APPROVED` — quy tắc R5): bảo vệ hồ sơ thẩm định và chứng từ pháp lý không bị sai lệch với dữ liệu gốc của ngựa.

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
    "countryOfOrigin": "GB",
    "passportNumber": "826ABC123456789",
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

### H5. Xóa mềm ngựa

🔒 Customer xóa mềm con ngựa thuộc quyền sở hữu của mình (`Horse.is_deleted = true`, BR-080). Bị chặn nếu con ngựa đang thuộc bất kỳ Booking nào ở trạng thái `PENDING` hoặc `APPROVED` (R5). Sau khi xóa mềm, `passportNumber` và `microchipNumber` không còn chặn tạo hồ sơ ngựa mới.

`DELETE /api/v1/horses/{horseId}`

**`200 OK`** — `{ "isSuccess": true, "code": 200, "message": "Horse deleted successfully", "value": null }`

| HTTP | errorCode                 | Message                                                                            |
| ---- | ------------------------- | ---------------------------------------------------------------------------------- |
| 404  | `HORSE_NOT_FOUND`         | Horse not found                                                                    |
| 409  | `HORSE_IN_ACTIVE_BOOKING` | The horse belongs to an active booking (PENDING or APPROVED) and cannot be deleted |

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
| B12 | [Hủy đàm phán sau duyệt](#b12-hủy-đàm-phán-sau-duyệt)  | `PATCH /bookings/{bookingId}/negotiated-status` | LM           |

> Tất cả đều 🔒. **LM** = Logistics Manager.

**Lỗi dùng chung cho module này:**

| HTTP | errorCode                     | Message                                                                     | Dùng ở           |
| ---- | ----------------------------- | --------------------------------------------------------------------------- | ---------------- |
| 400  | `DEPARTURE_DATE_OUT_OF_RANGE` | A domestic booking needs a departure date at least 3 weeks from today / An international booking needs a departure date at least 2 months from today | B1, B5           |
| 400  | `ARRIVAL_DATE_INVALID`        | The arrival date cannot be earlier than the departure date                  | B1, B5           |
| 404  | `BOOKING_NOT_FOUND`           | Booking not found                                                           | B2 → B12         |
| 404  | `HORSE_NOT_FOUND`             | Horse not found                                                             | B1, B2           |
| 409  | `INVALID_BOOKING_STATUS`      | This action cannot be performed while the booking is in {statusName} status | B2 → B6, B9, B10 |

### 4.0. Object `Booking`

Trả về ở B1, B5, B8.

| Field                                       | Type                  | Mô tả                                                                                                                   |
| ------------------------------------------- | --------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `bookingId`                                 | number                | ID yêu cầu                                                                                                              |
| `bookingCode`                               | string                | Mã yêu cầu, hệ thống tự sinh (ví dụ `REQ-20260917-0001`)                                                                |
| `status` / `statusName`                     | string                | `BookingStatus` và tên hiển thị Tiếng Anh (`Pending`, `Approved`, `Rejected`, `Cancelled`)                              |
| `customer`                                  | object                | `customerId`, `fullName`, `phone`                                                                                       |
| `originAddress` / `originCountry`           | string                | Điểm đi và mã quốc gia ISO 3166-1 alpha-2 (27 nước EU + `GB`)                                                           |
| `originLatitude` / `originLongitude`        | number \| null        | Toạ độ điểm đi Customer chọn trên bản đồ (`decimal(10,4)`)                                                              |
| `destinationAddress` / `destinationCountry` | string                | Điểm đến và mã quốc gia ISO 3166-1 alpha-2 (27 nước EU + `GB`)                                                          |
| `destinationLatitude` / `destinationLongitude` | number \| null    | Toạ độ điểm đến (`decimal(10,4)`)                                                                                       |
| `requestedDepartureDate`                    | string (date)         | Ngày mong muốn khởi hành (`YYYY-MM-DD`)                                                                                 |
| `requestedArrivalDate`                      | string (date) \| null | Ngày mong muốn đến nơi (`YYYY-MM-DD`)                                                                                   |
| `totalHorses`                               | number                | Tổng số ngựa (`1–9`), hệ thống tự đếm                                                                                   |
| `horses`                                    | array                 | Ngựa trong yêu cầu: `horseId`, `horseName`, `sex`, `breed`, `dateOfBirth`, `weightKg`, `heightCm`, `microchipNumber`, `passportNumber`, `specialHandlingNotes` |
| `specialRequirements`                       | string \| null        | Yêu cầu đặc biệt cho cả chuyến (xe chuyên dụng, khoang đơn…)                                                            |
| `customerNote`                              | string \| null        | Ghi chú của khách                                                                                                       |
| `assignedEmployee`                          | object \| null        | LM đã duyệt / từ chối: `employeeId`, `fullName`                                                                         |
| `submittedAt`                               | string                | Thời điểm gửi yêu cầu (= lúc tạo)                                                                                       |
| `approvedAt` / `rejectedAt` / `cancelledAt` | string \| null        | Thời điểm duyệt / từ chối / hủy                                                                                         |
| `rejectionReason` / `cancellationReason`    | string \| null        | Lý do từ chối / hủy                                                                                                     |
| `transport`                                 | object \| null        | Chuyến vận chuyển tạo ra khi duyệt (`TR-YYYYMMDD-XXXX`): `transportId`, `transportCode`, `status`                       |
| `createdAt` / `updatedAt`                   | string                | Thời điểm tạo / sửa gần nhất. `updatedAt` dùng ở B5 để chống ghi đè                                                     |

```json
{
  "bookingId": 1024,
  "bookingCode": "REQ-20260917-0001",
  "status": "PENDING",
  "statusName": "Pending",
  "customer": {
    "customerId": 301,
    "fullName": "David Michael",
    "email": "<EMAIL_3>",
    "phone": "<PHONE_1>"
  },
  "originAddress": "Paris Stables, 14 Avenue Foch, Paris",
  "originCountry": "FR",
  "originLatitude": 48.8566,
  "originLongitude": 2.3522,
  "destinationAddress": "Aachen Equestrian Center, Albert-Servais-Allee 50",
  "destinationCountry": "DE",
  "destinationLatitude": 50.7753,
  "destinationLongitude": 6.0839,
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
      "passportNumber": "826ABC123456789",
      "specialHandlingNotes": "Hay only, no grain"
    }
  ],
  "specialRequirements": "Air-conditioned single stall with temperature stability",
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

Customer tạo yêu cầu mới, chọn ngựa từ danh sách của mình (H1, tối đa **9 ngựa** mỗi yêu cầu). Yêu cầu mới có trạng thái `PENDING`, hệ thống ghi lịch sử `SUBMIT` (`previous_status = null → new_status = PENDING`).

`POST /api/v1/bookings`

| Field                    | Type          | Bắt buộc | Mô tả                                                                                        |
| ------------------------ | ------------- | -------- | -------------------------------------------------------------------------------------------- |
| `originAddress`          | string        | Yes      | Địa chỉ điểm đi                                                                              |
| `originCountry`          | string        | Yes      | Mã quốc gia điểm đi ISO 3166-1 alpha-2 (27 nước EU + `GB`)                                   |
| `destinationAddress`     | string        | Yes      | Địa chỉ điểm đến                                                                             |
| `destinationCountry`     | string        | Yes      | Mã quốc gia điểm đến ISO 3166-1 alpha-2 (27 nước EU + `GB`)                                  |
| `originLatitude`         | number        | Yes      | −90 … 90. Điểm đi Customer chọn trên bản đồ (`decimal(10,4)`)                                |
| `originLongitude`        | number        | Yes      | −180 … 180 (`decimal(10,4)`)                                                                 |
| `destinationLatitude`    | number        | Yes      | −90 … 90. Điểm đến (`decimal(10,4)`)                                                         |
| `destinationLongitude`   | number        | Yes      | −180 … 180 (`decimal(10,4)`)                                                                 |
| `requestedDepartureDate` | string (date) | Yes      | Ngày khởi hành `YYYY-MM-DD` theo quy tắc R8                                                  |
| `requestedArrivalDate`   | string (date) | No       | Ngày đến `YYYY-MM-DD`, không trước ngày khởi hành                                            |
| `horses`                 | array         | No       | `[{ horseId, specialHandlingNotes }]`. `horseId` phải là ngựa của chính khách, không lặp lại, tối đa **9 con** |
| `specialRequirements`    | string        | No       | Yêu cầu đặc biệt cho cả chuyến                                                               |
| `customerNote`           | string        | No       | Ghi chú                                                                                      |

```json
{
  "originAddress": "Paris Stables, 14 Avenue Foch, Paris",
  "originCountry": "FR",
  "originLatitude": 48.8566,
  "originLongitude": 2.3522,
  "destinationAddress": "Aachen Equestrian Center, Albert-Servais-Allee 50",
  "destinationCountry": "DE",
  "destinationLatitude": 50.7753,
  "destinationLongitude": 6.0839,
  "requestedDepartureDate": "2026-10-20",
  "requestedArrivalDate": "2026-10-22",
  "horses": [
    { "horseId": 71, "specialHandlingNotes": "Hay only, no grain" }
  ],
  "specialRequirements": "Air-conditioned single stall with temperature stability"
}
```

**`201 Created`** — chỉ trả ID và mã yêu cầu. FE chuyển sang màn chi tiết rồi gọi [B8](#b8-chi-tiết-yêu-cầu).

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Booking created successfully",
  "value": { "bookingId": 1024, "bookingCode": "REQ-20260917-0001" }
}
```

| HTTP | errorCode                    | Message                                       |
| ---- | ---------------------------- | --------------------------------------------- |
| 400  | `DUPLICATE_HORSE_IN_BOOKING` | A horse can only be selected once per booking |
| 400  | `HORSE_LIMIT_EXCEEDED`       | A booking cannot exceed 9 horses              |
| 400  | `INVALID_COORDINATES`        | Latitude/longitude is invalid                 |

Thiếu một trong 4 field toạ độ → `400 VALIDATION_ERROR`. Cùng các lỗi `DEPARTURE_DATE_OUT_OF_RANGE`, `ARRIVAL_DATE_INVALID`, `HORSE_NOT_FOUND`.

### B2. Thêm ngựa vào yêu cầu

Thêm 1 con ngựa (của khách) vào yêu cầu đang `PENDING` (tổng số ngựa sau khi thêm $\le 9$ con). Hệ thống tính lại `totalHorses`, cập nhật `Booking.updated_at` và giữ nguyên trạng thái `PENDING` (không ghi dòng lịch sử mới).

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
| 400  | `HORSE_LIMIT_EXCEEDED`     | A booking cannot exceed 9 horses    |
| 409  | `HORSE_ALREADY_IN_BOOKING` | The horse is already in the booking |

Cùng các lỗi `BOOKING_NOT_FOUND`, `HORSE_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B3. Sửa ghi chú ngựa trong yêu cầu

Sửa lưu ý chăm sóc của 1 con ngựa **trong yêu cầu này**. Thông tin gốc của ngựa sửa ở H3. Cập nhật `Booking.updated_at`, không ghi dòng lịch sử chuyển trạng thái.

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

Gỡ ngựa khỏi yêu cầu (xóa dòng `BookingHorse`), cập nhật `Booking.updated_at` (không ghi dòng lịch sử mới). Ngựa **vẫn còn** trong danh sách ngựa của khách.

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

Sửa thông tin chung của yêu cầu đang `PENDING`, chỉ gửi field cần đổi. Hệ thống kiểm tra khóa đồng thời `lastUpdatedAt`, cập nhật `updatedAt` và giữ nguyên trạng thái `PENDING` (không ghi bản ghi vào `BookingStatusHistory` - R11).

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

Customer hủy yêu cầu đang `PENDING` (lý do bắt buộc tối thiểu 10 ký tự). Hệ thống lưu `cancelled_at`, `cancellation_reason` và ghi lịch sử `CANCEL` (`PENDING → CANCELLED`).

`POST /api/v1/bookings/{bookingId}/cancel`

```json
{ "reason": "Event postponed by race organizer, transport no longer needed" }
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

| HTTP | errorCode         | Message                                        |
| ---- | ----------------- | ---------------------------------------------- |
| 400  | `REASON_REQUIRED` | Please provide a reason (minimum 10 characters) |

Cùng các lỗi `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B7. Danh sách yêu cầu

Customer chỉ thấy yêu cầu của mình, LM thấy toàn bộ.

`GET /api/v1/bookings?pageIndex=1&pageSize=10&status=PENDING&search=REQ-2026&sortBy=requestedDepartureDate:asc`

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
        "bookingCode": "REQ-20260917-0001",
        "status": "PENDING",
        "statusName": "Pending",
        "customerName": "David Michael",
        "originCountry": "FR",
        "destinationCountry": "DE",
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
      "transportCode": "TR-20260917-0001",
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

LM từ chối yêu cầu đang `PENDING` (kể cả khi thấy yêu cầu không thể thực hiện), bắt buộc có lý do tối thiểu 10 ký tự. Hệ thống lưu `assigned_employee_id`, `rejected_at`, `rejection_reason`, ghi lịch sử `REJECT` (`PENDING → REJECTED`) và gửi email báo khách.

`POST /api/v1/bookings/{bookingId}/reject`

```json
{ "reason": "No specialized vehicle available for the requested departure window" }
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

| HTTP | errorCode         | Message                                        |
| ---- | ----------------- | ---------------------------------------------- |
| 400  | `REASON_REQUIRED` | Please provide a reason (minimum 10 characters) |

Cùng các lỗi `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B11. Lịch sử yêu cầu

Toàn bộ lịch sử **chuyển trạng thái** của yêu cầu từ bảng `BookingStatusHistory` (`booking_history_type` `{ SUBMIT, APPROVE, REJECT, CANCEL }`), sắp xếp từ cũ đến mới (`changed_at ASC`). *(Các thao tác cập nhật nội dung/ngựa khi `PENDING` không tạo dòng lịch sử mới theo R11).*

Luồng ghi nhận:

1. BE xác thực quyền thao tác và trạng thái hiện tại của Booking.
2. Khi Booking chuyển trạng thái (Tạo `SUBMIT`, Duyệt `APPROVE`, Từ chối `REJECT`, Hủy `CANCEL`), BE cập nhật Booking và tạo một dòng `BookingStatusHistory` trong **cùng database transaction**.
3. `changed_by_account_id` lấy từ access token; `changed_at` do server tạo; `previous_status` và `new_status` phản ánh trạng thái trước/sau thao tác; `reason` lưu lý do từ chối hoặc hủy (`null` khi tạo/duyệt).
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
        "fullName": "David Michael",
        "role": "CUSTOMER"
      },
      "changedAt": "2026-09-17T02:15:30Z"
    },
    {
      "historyId": 5002,
      "previousStatus": "PENDING",
      "newStatus": "APPROVED",
      "reason": null,
      "changedBy": {
        "accountId": 402,
        "fullName": "Trần Anh Tuấn",
        "role": "LOGISTICS_MANAGER"
      },
      "changedAt": "2026-09-17T07:00:00Z"
    }
  ]
}
```

Lỗi riêng: `BOOKING_NOT_FOUND`.

### B12. Hủy đàm phán sau duyệt

🔒 **Chỉ LM.** Thực hiện Cascade Cancellation cho Booking đang `APPROVED` khi khách hàng yêu cầu hủy qua hotline trước lúc xe khởi hành (`Transport` chưa `IN_TRANSIT` hoặc `COMPLETED`). Chi tiết chuỗi hủy xem `business-rules/BOOKING_CANCELLATION_CASCADE.md` và `BR-078`.

`PATCH /api/v1/bookings/{bookingId}/negotiated-status`

```json
{
  "status": "CANCELLED",
  "reason": "Customer requested cancellation via hotline before departure"
}
```

**`200 OK`** — trả `bookingId`, `status = CANCELLED`, `complianceDossierId` (`null` nếu đơn bị hủy trước khi TS khởi tạo `ComplianceDossier` ở UC-18), `dossierStatus` (`"CLOSED"` hoặc `null`), `reason` và ghi lịch sử `CANCEL` (`APPROVED → CANCELLED`). Trả `409 TRANSPORT_ALREADY_DEPARTED` nếu chuyến đã `IN_TRANSIT` hoặc `COMPLETED` (hướng dẫn dùng tuyến `RETURN`).

---

## 5. Lưu OTP bằng Redis

| Key                              | Value                                  | TTL      | Dùng ở                                            |
| -------------------------------- | -------------------------------------- | -------- | ------------------------------------------------- |
| `otp:{purpose}:{email}`          | `{ "codeHash": "...", "attempts": 0 }` | 300 giây | A1, A3, A6, A10a/A10b ghi; A2, A7 đọc             |
| `otp-cooldown:{purpose}:{email}` | `1`                                    | 60 giây  | A3, A6, A10a/A10b: còn key này thì trả `OTP_RESEND_TOO_SOON` |

`{purpose}` là `EMAIL_VERIFICATION`, `EMAIL_CHANGE` hoặc `PASSWORD_RESET`.

**Gửi OTP (A1, A3, A6, A10a/A10b):**

1. Sinh 6 chữ số ngẫu nhiên.
2. Ghi đè key `otp:...` (mã cũ, nếu có, mất hiệu lực) và tạo key `otp-cooldown:...`.
3. Gửi mã qua email.

**Kiểm tra OTP (A2, A7):**

1. Không tìm thấy key → `OTP_EXPIRED`. Redis tự xóa key khi hết TTL.
2. So `codeHash` với mã người dùng nhập:
   - **Sai:** tăng `attempts`. Đủ 5 lần thì xóa key và trả `OTP_TOO_MANY_ATTEMPTS`; chưa đủ thì trả `OTP_INVALID`.
   - **Đúng:** xóa key (mỗi mã chỉ dùng 1 lần), rồi xử lý tiếp:
     - A2 (`EMAIL_VERIFICATION`): gán `email_verified_at`.
     - A2 (`EMAIL_CHANGE`): cập nhật `Account.email` bằng `pendingEmail` và xóa key `email-change-pending:{accountId}`.
     - A7 (`PASSWORD_RESET`): đổi mật khẩu và thu hồi mọi refresh token.

> Chỉ lưu **bản băm** của mã (ví dụ SHA-256), không lưu mã gốc.
---

## 6. Hóa đơn & Thanh toán (UC-67, UC-68, UC-69, UC-70)

> Bổ sung phạm vi Hóa đơn & Thanh toán gắn với Booking/TransportPlan (`UC-67`–`UC-70`). Chỉ `LOGISTICS_MANAGER` được lập, sửa, phát hành và ghi nhận thanh toán thủ công; `CUSTOMER` chỉ xem hóa đơn đã phát hành của Booking mình và thanh toán trực tuyến (`IV11`).

### 6.1. Thông báo hóa đơn (BE tự ghi, không có endpoint)

Dùng cùng cơ chế SignalR (`NotificationService.Queue` → `SaveChanges` cùng transaction → `FlushAsync` sau khi commit) và `OutboxMessage` (Email + Web Notification). Người nhận chính là `Customer` của Booking (`notification_type = PAYMENT`, `ReferenceType = Invoice`, `ReferenceId = invoiceId`).

| API gây ra                                      | Người nhận | `Priority` | Title gợi ý        | `ActionUrl`                                                      | Nguồn                                                                          |
| ----------------------------------------------- | ---------- | ---------- | ------------------ | ---------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| API gây ra                                      | Người nhận | `Priority` | Title gợi ý        | `ActionUrl`                                                      | Nguồn                                                                          |
| ----------------------------------------------- | ---------- | ---------- | ------------------ | ---------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| IV7 phát hành `QUOTATION`                       | Customer   | `NORMAL`   | Quotation issued   | `/bookings/{bookingId}` (Booking Details của Customer, Flow 1) kèm `?invoiceId={invoiceId}` | UC-68 bước 6: "…Báo giá không yêu cầu thanh toán"                              |
| IV7 phát hành `DEPOSIT`/`FINAL`/`SUPPLEMENTARY` | Customer   | `HIGH`     | Invoice issued     | như trên                                                         | UC-68 bước 6: kèm `grandTotal`, `currency`, `dueDate`                          |
| IV7 phát hành `CREDIT_NOTE`                     | Customer   | `NORMAL`   | Credit note issued | như trên                                                         | UC-68 bước 6: số tiền ghi nhận chi trả/giảm trừ                                |
| IV8 ghi nhận thanh toán (LM)                    | Customer   | `NORMAL`   | Payment confirmed  | như trên                                                         | UC-70 ALT-01: kèm `receiptCode`, `amount`, `currency`                          |
| IV12 webhook thanh toán thành công              | Customer   | `NORMAL`   | Payment confirmed  | như trên                                                         | UC-70 bước 8: "Thanh toán trực tuyến cho hóa đơn … đã được xác nhận"           |
| Job `MARK_OVERDUE`                              | Customer (trừ `CREDIT_NOTE`) | `HIGH` + Email (`OutboxMessage`) | Invoice overdue    | như trên                                                         | R13. Ngoài UC . `CREDIT_NOTE` là khoản chi trả cho khách nên **không** báo và không gửi email cho Customer |
| Job `MARK_OVERDUE`                              | LM (mọi LM `is_active`) | `HIGH`     | Invoice overdue    | `/admin/invoices/{invoiceId}`               | R13. Ngoài UC. Gồm cả hóa đơn `CREDIT_NOTE` quá hạn                                                      |

### 6.2. Enum & State machine hóa đơn

| Enum (DB)                | Giá trị                                                                                 | Ghi chú                                                                                        |
| ------------------------ | --------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Enum (DB)                | Giá trị                                                                                 | Ghi chú                                                                                        |
| ------------------------ | --------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `invoice_type`           | `QUOTATION, DEPOSIT, FINAL, SUPPLEMENTARY, CREDIT_NOTE`                                 | Không đổi sau khi tạo                                                                          |
| `invoice_status`         | `DRAFT, ISSUED, PAID, OVERDUE, CANCELLED`                                               | Không có `PARTIALLY_PAID` (R10)                                                                |
| `invoice_item_type`      | `TRANSPORT_FEE, HORSE_SERVICE_FEE, HANDLING_FEE, COMPLIANCE_FEE, EMERGENCY_COST, OTHER` |                                                                                                |
| `invoice_history_type`   | `CREATE, ISSUE, RECORD_PAYMENT, MARK_OVERDUE, CANCEL`                                   | Sửa nháp (IV3) **không** ghi lịch sử                                                           |
| `payment_method`         | `CASH, BANK_TRANSFER, OTHER`                                                            | **Chỉ** dùng cho `Receipt.paymentMethod` (IV8, IV11, IV12)                                     |
| `receipt_status`         | `PENDING, CONFIRMED, FAILED, REFUNDED`                                                  | Flow 1 tạo `PENDING` (IV11), `CONFIRMED` (IV8, IV12), `FAILED` (IV12). Không dùng `REFUNDED`   |
| `booking_status`         | `PENDING, APPROVED, REJECTED, CANCELLED`                                                | Flow 1 chỉ dùng `APPROVED` (duyệt xong mới có `Transport`)                                     |
| `transport_status`       | `CREATED, PLANNING, READY, IN_TRANSIT, COMPLETED, CANCELLED`                            | `CREATED/PLANNING/READY` (DEPOSIT), `COMPLETED` (FINAL), `≠ CANCELLED` (QUOTATION, SUPPLEMENTARY) |
| `transport_plan_status`  | `DRAFT, PENDING, APPROVED, IN_PROGRESS, COMPLETED, CANCELLED`                           | Flow 1 chỉ ghi `APPROVED` (R15)                                                                |
| `notification_type`      | (gồm) `PAYMENT`, `HANDOVER`, `TRANSPORT`, `SYSTEM`                                                                         | Hóa đơn luôn `PAYMENT`; hiệu ứng hoàn tất chuyến `HANDOVER`/`TRANSPORT`                                                                          |
| `notification_priority`  | `LOW, NORMAL, HIGH, URGENT`                                                             | Flow 1 dùng `NORMAL`, `HIGH`                                                                   |
| `employee_role`          | (gồm) `LOGISTICS_MANAGER`                                                               | Dùng cho `changedBy.role`                                                                      |
| **`payment.method` của hóa đơn** | ⏳ **chưa có trong DB** (mẫu team: `CASH \| BANKING`)                           | **DB chưa thêm enum mới nên chưa xài được** (P-01). Không thay bằng `payment_method` ở trên    |

```text
                 IV7 issue               IV8 (LM) / IV12 webhook (Customer qua IV11)
   (IV2) DRAFT ───────────► ISSUED ───────────────────────────────────────► PAID
            │ ▲               │                                                ▲
            │ └ IV3 edit      │ job mỗi giờ: dueDate < now                     │ cùng IV8 / IV12
            │   (giữ DRAFT)   ▼ (type ≠ QUOTATION)                             │
            │               OVERDUE ───────────────────────────────────────────┘
```

- `DRAFT`: sửa/xóa dòng phí tự do (IV3). `ISSUED`, `OVERDUE`, `PAID`: nội dung bất biến (R9).
- `QUOTATION`: sau `ISSUED` đứng yên; không bị job đánh `OVERDUE`, không nhận thanh toán.
- `PAID` là trạng thái thanh toán cuối. `OVERDUE` chỉ đi tiếp sang `PAID`.

### 6.3. Quy tắc nghiệp vụ hóa đơn

| #   | Quy tắc                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| R1  | **Phân quyền:** chỉ `LOGISTICS_MANAGER` tạo, sửa, phát hành, ghi nhận thanh toán thủ công và xem **mọi** hóa đơn (kể cả `DRAFT`). `CUSTOMER` **xem** hóa đơn của Booking mình (IV5, IV6) và **thanh toán online** (IV11); chỉ **đã từng phát hành** (`issued_at IS NOT NULL`), không thấy `DRAFT` và `DRAFT` bị hủy; chỉ qua Booking Details; `GET /invoices` (IV4) trả `403`. Role nhân viên khác `403` ở mọi API hóa đơn (IV1–IV8, IV11–IV12). Server luôn kiểm tra role, không chỉ ẩn nút ở FE. |
| R2  | **Người nhận:** luôn là `Customer` của Booking, lấy từ `Booking.customer_id`; request **không** có field người nhận.                                                                                                                                                                                                                                                                                                                                                       |
| R3  | **Điều kiện lập theo loại** (UC-67; các trạng thái UC ghi là của `Transport`, không phải `Booking`). Mọi loại: `Booking.status = APPROVED` (khi đó mới có `Transport`), nếu không `409 INVALID_BOOKING_STATUS`. Theo `Transport.status`, nếu không `409 INVALID_TRANSPORT_STATUS`: `QUOTATION` và `SUPPLEMENTARY` — `≠ CANCELLED`; `DEPOSIT` — `∈ {CREATED, PLANNING, READY}` (trước khi chạy); `FINAL` — `= COMPLETED` (và R4). |
| R4  | **Chống trùng (UC-67 EXC-04):** Booking đã có hóa đơn **cùng loại** ở `DRAFT`/`ISSUED`/`OVERDUE` → `409 INVOICE_ALREADY_EXISTS`. Riêng `FINAL`: đã có `FINAL` ở **bất kỳ** trạng thái ≠ `CANCELLED` (kể cả `PAID`) → `409 FINAL_INVOICE_ALREADY_EXISTS`; chỉ lập được `FINAL` mới khi mọi `FINAL` trước đã `CANCELLED`. `QUOTATION` đã `ISSUED` không được tạo trùng.                    |
| R5  | **Khấu trừ cọc (BR-003):** khi lập/sửa `FINAL`, BE tự thêm **một dòng cho mỗi `DEPOSIT` có `status = PAID`** của Booking: `itemType = OTHER`, `description = "Deposit deduction (INV-…)"`, `quantity = 1`, `price = −{totalAmount của DEPOSIT}` (số đã thanh toán, gồm thuế của chính `DEPOSIT`), `total = −{…}`, `note` giải thích tiền cọc không hoàn bằng tiền mặt. Client **không gửi, không sửa, không xóa** dòng này; BE bỏ qua dòng `isDepositDeduction` nếu FE lỡ gửi lại. Vì mỗi Booking chỉ có một `FINAL` chưa hủy (R4) nên một `DEPOSIT` không bị trừ hai lần. Dòng khấu trừ nằm trong tập dòng do server dựng của `FINAL` (R28). |
| R7  | **Báo giá (BR-005):** `QUOTATION` không yêu cầu thanh toán, không sinh biên nhận, không bị `OVERDUE`; `isPaymentRequired = false`; `dueDate` đóng vai trò "hạn hiệu lực báo giá".                                                                                                                                                                                                                                                                                            |
| R8  | **Dòng phí & tính tiền (server tính, không tin client; UC-67 AC-006):** mọi dòng LM nhập tay (chỉ `SUPPLEMENTARY` và `QUOTATION` từ 10 ngựa; các loại còn lại do server dựng, R28) có `quantity` là số nguyên `≥ 1` và `price` là số nguyên VND `> 0`, nếu không `400 VALIDATION_ERROR`. `total = quantity × price`. `subtotal = Σ total` các dòng LM nhập (**không** gồm dòng khấu trừ cọc). `discount = 0`. `tax = subtotal × 20%` làm tròn half-up về số nguyên VND (ví dụ `2,5 → 3`); **riêng `CREDIT_NOTE` không tính thuế: `tax = 0`**. `depositDeduction = Σ` dòng khấu trừ (≤ 0). `grandTotal = subtotal + tax + depositDeduction` (lưu ở `Invoice.total_amount`). Nhờ vậy `FINAL` giảm đúng bằng tiền cọc đã trả (UC-67 AC-002). |
| R9  | **Khóa nội dung (UC-68 AC-004):** chỉ sửa được hóa đơn `DRAFT`; mọi trạng thái khác → `409 INVOICE_LOCKED` ở IV3. Phát hành đặt `status = ISSUED`, `issued_at = now()`, `employee_id = LM phát hành`.                                                                                                                                                                                                                                                                     |
| R10 | **Chỉ thanh toán toàn phần (BR-006):** `amount` bằng đúng `grandTotal`; khác → `422 PARTIAL_PAYMENT_NOT_SUPPORTED`. Mỗi hóa đơn tối đa **một** `Receipt` `CONFIRMED`; thanh toán xong chuyển thẳng `PAID`. Không dùng `PARTIALLY_PAID`.                                                                                                                                                                                                                                  |
| R12 | **`availableActions` theo người gọi:** *LM* — `EDIT`, `ISSUE` khi `DRAFT`; `RECORD_PAYMENT` khi `ISSUED`/`OVERDUE` và `type ≠ QUOTATION`; `CREATE_ANOTHER` luôn có. *Customer* — `PAY_NOW` khi `ISSUED`/`OVERDUE`, `type ∈ {DEPOSIT, FINAL, SUPPLEMENTARY}` và chưa có `Receipt` `CONFIRMED`; không thì `[]`.                                                                              |
| R13 | **Quá hạn:** job nền `InvoiceOverdueWorker` chạy **mỗi giờ** (và ngay khi ứng dụng khởi động); hóa đơn `ISSUED`, `type ≠ QUOTATION`, `dueDate` **trước thời điểm hiện tại** (so nghiêm ngặt: đúng thời điểm hạn vẫn còn đúng hạn) → `OVERDUE`, ghi `InvoiceStatusHistory` `MARK_OVERDUE`, `changed_by_account_id = null`, `previous_status = ISSUED`. Mỗi lượt tối đa 100 hóa đơn, chạy lại không làm gì thêm. Thông báo: Customer (web `HIGH` + email), mọi LM đang hoạt động (web `HIGH`); **riêng `CREDIT_NOTE`** là khoản công ty chi trả nên chỉ báo LM, không báo và không gửi email cho Customer. Hóa đơn `OVERDUE` vẫn thanh toán được; nếu Booking bị hủy theo UC-10 thì hệ thống chuyển sang `CANCELLED`. Không phải API. Chi tiết: `BACKGROUND_JOBS.md`. |
| R14 | **Atomic:** mỗi API ghi lưu `Invoice` + `InvoiceItem` + `Receipt` + `InvoiceStatusHistory` + `Notification`/`OutboxMessage` + hiệu ứng lên `TransportPlan` bằng **một** `SaveChanges`/transaction; lỗi thì rollback toàn bộ. `FlushAsync` đẩy SignalR chỉ chạy sau khi commit. `InvoiceStatusHistory` là append-only, không sửa/xóa.                                                                                                                         |
| R15 | **Hiệu ứng lên chuyến:** khi `DEPOSIT` chuyển `PAID` (IV8 hoặc IV12) → `TransportPlan` chưa hủy mới nhất của Booking `DRAFT`/`PENDING` → `APPROVED`, `approved_at = now()`, `approved_by_employee_id` = LM gọi (IV8) hoặc `null` (IV12, hệ thống tự duyệt). Chưa có plan thì bỏ qua, không lỗi.                                                                                                                   |
| R16 | **Dòng `EMERGENCY_COST`:** `FINAL` tự gồm **mỗi `EmergencyCostRequest` `APPROVED` của chuyến một dòng** (`itemType = EMERGENCY_COST`, `quantity = 1`, `price = approvedAmount`, `emergencyCostRequestId` = mã yêu cầu); còn yêu cầu chi phí `PENDING` thì chưa lập được `FINAL` (`422 PENDING_EMERGENCY_COSTS`). Mỗi yêu cầu chỉ nằm trong một hóa đơn `FINAL` chưa hủy; hủy `FINAL` nhả liên kết để lập lại được. Với `SUPPLEMENTARY` LM vẫn **nhập tay** dòng `EMERGENCY_COST` (`emergencyCostRequestId = null`). |
| R17 | **Thanh toán online (UC-70):** chỉ `DEPOSIT`/`FINAL`/`SUPPLEMENTARY` ở `ISSUED`/`OVERDUE`. IV11 tạo `Receipt` `PENDING`; **chỉ webhook hợp lệ (IV12) mới chuyển `Receipt` → `CONFIRMED` và hóa đơn → `PAID`**; redirect về FE không đủ để xác nhận. Webhook phải xác thực bằng header `X-Secret-Key` (SePay IPN, auth `SECRET_KEY`) và idempotent. Webhook báo thất bại/hết hạn → `Receipt` `FAILED`, hóa đơn giữ nguyên để trả lại.                                                                                     |
| R28 | **Công thức báo giá và dòng phí do server dựng:** `QUOTATION` (1–9 ngựa), `DEPOSIT`, `FINAL` **không nhận `items`** (gửi → `422 INVOICE_ITEMS_GENERATED`); server dựng dòng từ các dòng giá (`PriceListItem`) của **bảng giá đang active** trong DB (`PriceList`, quản lý qua UC-78, UC-79, xem `business/price-list.md`); bảng khởi tạo "Default price list" mang giá của `business/quotation.md`. **`QUOTATION`**: 9 dòng (với bảng mặc định) theo số ngựa `n` và số ngày vận chuyển `d`. `d` lấy từ `transitDays` client gửi (1–60); không có thì ngày đến − ngày đi + 1 của Booking (kẹp 1–60); không có nữa thì 2. Cước xe theo dòng xe S (1–3 ngựa), M (4–6), L (7–9) ×1; phụ phí khoang ×n; dinh dưỡng ×n×d; y tế ×n; dắt ngựa ×n; khử trùng xe ×1; hồ sơ ×1; khám BCP ×n; bảo hiểm ×n. `note` tự thêm câu cảnh báo "Additional costs may arise during the trip and will be added to the final invoice." **`DEPOSIT`**: **một dòng** `OTHER` "Deposit 40% of quotation INV-…" bằng 40% subtotal của `QUOTATION` đã phát hành (làm tròn số nguyên VND, tính trước thuế); thuế 20% cộng một lần ở hóa đơn cọc. (40% và 20% là `deposit_rate` và `tax_rate` của bảng giá active, mặc định 40 và 20.) **`FINAL`**: các dòng của `QUOTATION` đã phát hành, cộng dòng chi phí khẩn cấp đã duyệt (R16), cộng dòng khấu trừ cọc (R5). `DEPOSIT`/`FINAL` cần `QUOTATION` đã phát hành (`409 QUOTATION_REQUIRED`). **Từ 10 ngựa** công thức không phủ: IV1 trả `items = []` và `isLocked = false`; `QUOTATION` do LM nhập tay và **bắt buộc có `note`**; gửi `QUOTATION` không kèm `items` → `422 HORSE_COUNT_UNSUPPORTED`. `transitDays` ngoài 1–60 → `400 VALIDATION_ERROR`. IV7 **tính lại** `DEPOSIT`/`FINAL` và so với bản nháp: khác → `409 INVOICE_SOURCE_CHANGED`. Bảng giá, công thức đầy đủ và ví dụ số: `business/price-list.md`, `business/quotation.md`, `Backend.Everything/clear-flow/COST_ESTIMATION_PROPOSAL.md`. |
| R29 | **Hạn thanh toán `dueDate`:** ngày giờ ISO 8601; request nhận `Z` hoặc offset (ví dụ `2026-11-15T17:00:00+07:00`), BE lưu và trả lại theo UTC. **Luôn gửi kèm múi giờ**: chuỗi chỉ có ngày (`2026-11-15`) hoặc không có offset được BE hiểu theo múi giờ của máy chủ nên không nên dùng. Phải `≥ thời điểm hiện tại` và `≤ hiện tại + 10 năm`, nếu không `400 VALIDATION_ERROR` (`dueDate`, "Due date must not be in the past."). Dữ liệu cũ (chỉ có ngày) đã được chuyển thành 23:59:59 UTC của ngày đó. `dueFrom`/`dueTo` của IV4 vẫn là ngày (khoảng ngày UTC). |
| R30 | **Thứ tự hạn thanh toán giữa các hóa đơn của một booking:** `dueDate` phải **sau** hạn của hóa đơn đứng trước, so theo ngày UTC và nghiêm ngặt, chỉ tính hóa đơn chưa `CANCELLED` và đã có `dueDate`: `DEPOSIT` sau `QUOTATION`; `FINAL` sau `DEPOSIT` (không có `DEPOSIT` thì sau `QUOTATION`); `SUPPLEMENTARY` sau hạn lớn nhất của `QUOTATION` và `DEPOSIT`; `CREDIT_NOTE` sau `FINAL`. Trong chuỗi `QUOTATION` < `DEPOSIT` < `FINAL` còn kiểm chiều ngược lại: hạn của hóa đơn đứng trước phải **trước** hạn của hóa đơn đứng sau. Vi phạm thì `400 VALIDATION_ERROR` (`dueDate`, ví dụ "Due date must be after the DEPOSIT invoice due date (INV-…, 2026-11-15)." hoặc "Due date must be before …"). Áp dụng cho IV2 (tạo) và IV3 (sửa). |

---

### 6.4. Object dùng chung (`Invoice`, `InvoiceItem`, `Receipt`, `InvoiceListItem`)

#### 6.4.1. `Invoice` (chi tiết — IV2, IV3, IV6)

Cấu trúc dưới đây bám **mẫu hóa đơn chuẩn** (các field `invoiceNumber`, `invoiceDate`, `dueDate`, `note`, `payment`, `customer`, `items`, `summary`, `contactPerson`), thêm các field kỹ thuật cần cho FE (`invoiceId`, `type`, `status`, …). Cột "Mô tả" tham chiếu [bảng field BE tính](#field-be-tính-khi-trả-response-không-lưu-db--be-đọc-trước).

| Field                    | Type                     | Mô tả                                                                                                                                    |
| ------------------------ | ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `invoiceId`              | uuid                     |                                                                                                                                          |
| `invoiceNumber`          | string                   | `INV-YYYYMMDD-XXXX`                                                                                                                      |
| `type`                   | string                   | `invoice_type`                                                                                                                           |
| `status`                 | string                   | `invoice_status`                                                                                                                         |
| `isPaymentRequired`      | boolean                  | `false` với `QUOTATION`; FE hiện nhãn "Báo giá - Không yêu cầu thanh toán"                                                               |
| `invoiceDate`            | string (date)            | Ngày phát hành, hoặc ngày tạo nếu còn `DRAFT`                                                                                            |
| `dueDate`                | string (ISO 8601, UTC)   | Hạn thanh toán, gồm ngày và giờ (ví dụ `2026-11-15T10:30:00Z`), R29; với `QUOTATION` là hạn hiệu lực báo giá |
| `currency`               | string                   | Luôn `VND`                                                                                                                               |
| `note`                   | string \| null           | `billing_note`                                                                                                                           |
| `payment`                | object \| null           | ⏳ **P-01, P-02 — DB chưa thêm enum/field mới nên chưa xài được.** Dạng định sẵn: `{ method, qrCodeUrl }` (mẫu `method`: `CASH \| BANKING`). Hiện luôn trả `null` |
| `customer`               | object                   | `{ customerId, customerCode, name, phone, address, email }`; `phone`, `address` nullable                                                 |
| `items`                  | array                    | [`InvoiceItem`](#32-invoiceitem), thứ tự theo `createdAt` tăng dần                                                                       |
| `summary`                | object                   | `{ subtotal, discount, tax, taxRatePercent, depositDeduction, grandTotal }` — `discount` luôn `0`, `taxRatePercent` là `20` (riêng `CREDIT_NOTE` là `0`), R8        |
| `contactPerson`          | object                   | `{ name, email, phone }`; `phone` nullable                                                                                               |
| `issuedAt`, `paidAt`     | string \| null           | Timestamp                                                                                                                                |
| `cancelledAt`, `cancellationReason` | string \| null |                                                                                                                                          |
| `booking`                | object                   | `{ bookingId, bookingCode, status, originAddress, originCountry, destinationAddress, destinationCountry, requestedDepartureDate }`       |
| `transport`              | object \| null           | `{ transportId, transportCode, status }`                                              |
| `transportPlan`          | object \| null           | `{ transportPlanId, planCode, status }`                                                                                                  |
| `receipts`               | array                    | [`Receipt`](#33-receipt); rỗng nếu chưa có giao dịch                                                                                     |
| `availableActions`       | string[]                 | R12                                                                                                                                      |
| `createdAt`, `updatedAt` | string                   | `updatedAt` dùng cho `lastUpdatedAt`                                                                                                     |

#### 6.4.2. `InvoiceItem`

| Field                      | Type           | Mô tả                                                                                                          |
| -------------------------- | -------------- | -------------------------------------------------------------------------------------------------------------- |
| `invoiceItemId`            | uuid \| null   | `null` trong response IV1 (chưa lưu)                                                                           |
| `itemType`                 | string         | `invoice_item_type`                                                                                            |
| `description`              | string         | ≤ 500 ký tự                                                                                                    |
| `itemDate`                 | string \| null | ⏳ **P-03 — DB chưa thêm field nên chưa xài được.** Dạng định sẵn `YYYY-MM-DD`; hiện luôn `null`               |
| `quantity`                 | integer        | Số nguyên `≥ 1`                                                                                                |
| `price`                    | integer        | Đơn giá VND `> 0`. Âm **chỉ** với dòng khấu trừ cọc                                                            |
| `total`                    | integer        | `quantity × price`; âm với dòng khấu trừ cọc                                                                   |
| `horse`                    | object \| null | `{ horseId, horseName }`; `null` = dòng chung cả chuyến                                                        |
| `emergencyCostRequestId`   | uuid \| null   | Có giá trị ở dòng `EMERGENCY_COST` của `FINAL` (mã yêu cầu chi phí đã duyệt, R16); các dòng khác `null`          |
| `isDepositDeduction`       | boolean        | R5. FE hiển thị read-only, không cho sửa/xóa                                                                   |
| `note`                     | string \| null |                                                                                                                |

#### 6.4.3. `Receipt`

| Field                                       | Type           | Mô tả                                                                                               |
| ------------------------------------------- | -------------- | --------------------------------------------------------------------------------------------------- |
| `receiptId`, `receiptCode`                  |                | `RCP-YYYYMMDD-XXXX`                                                                                 |
| `amount`, `currency`                        | number, string | `amount = invoice.grandTotal`                                                                       |
| `paymentMethod`                             | string         | `payment_method` của DB: `CASH`, `BANK_TRANSFER`, `OTHER`                                           |
| `status`                                    | string         | `receipt_status`: `PENDING`, `CONFIRMED`, `FAILED` (Flow 1 không dùng `REFUNDED`)                   |
| `transactionReference`                      | string \| null | Mã giao dịch ngân hàng / chứng từ / mã giao dịch của cổng, ≤ 150 ký tự                              |
| `paidAt`, `confirmedAt`                     | string \| null | Timestamp; `null` khi `PENDING`/`FAILED`                                                            |
| `note`                                      | string \| null |                                                                                                     |
| `recordedBy`                                | object \| null | `{ accountId, fullName }` của LM ghi nhận; `null` nếu `Receipt` tạo qua cổng thanh toán             |

#### 6.4.4. `InvoiceListItem` (IV4, IV5)

`invoiceId`, `invoiceNumber`, `type`, `status`, `bookingId`, `bookingCode`, `transportPlanId` (nullable), `customerName`, `totalAmount`, `currency`, `dueDate`, `issuedAt` (nullable), `paidAt` (nullable), `createdAt`, `updatedAt`.


### 6.5. Lập & sửa hóa đơn nháp (UC-67)

| #   | API                                       | Method & Endpoint                                              | Role |
| --- | ----------------------------------------- | -------------------------------------------------------------- | ---- |
| IV1 | Kiểm tra điều kiện & xem trước dòng phí   | `GET /bookings/{bookingId}/invoices/suggestion?type=`          | LM   |
| IV2 | Tạo hóa đơn nháp                          | `POST /bookings/{bookingId}/invoices`                          | LM   |
| IV3 | Sửa hóa đơn nháp                          | `PUT /invoices/{invoiceId}`                                    | LM   |

**Lấy `bookingId` ở đâu:**

| Lối vào                                                    | Lấy `bookingId` từ                                                                                                  |
| ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Transport Plans (Actions, Plan Details)                    | Flow 3 TP2/TP3                                                                                                      |
| Invoice Detail → "Create another invoice for this transport" | `booking.bookingId` của IV6                                                                                       |

**Lỗi dùng chung (IV1, IV2, IV3):**

| HTTP | errorCode                       | Message                                                                                                          | Dùng ở      |
| ---- | ------------------------------- | ---------------------------------------------------------------------------------------------------------------- | ----------- |
| 404  | `BOOKING_NOT_FOUND`             | Booking not found                                                                                                | IV1, IV2    |
| 404  | `INVOICE_NOT_FOUND`             | Invoice not found                                                                                                | IV3         |
| 409  | `INVALID_BOOKING_STATUS`        | Booking must be APPROVED                                                                  | IV1, IV2    |
| 409  | `INVALID_TRANSPORT_STATUS`      | Transport status does not allow this invoice type                                                                | IV1, IV2    |
| 409  | `INVOICE_ALREADY_EXISTS`        | An unresolved invoice of the same type already exists. Please edit the existing invoice.                          | IV1, IV2    |
| 409  | `FINAL_INVOICE_ALREADY_EXISTS`  | This booking already has a FINAL invoice. A second FINAL invoice is only allowed after the previous one is cancelled. | IV1, IV2 |
| 409  | `INVOICE_LOCKED`                | Only DRAFT invoices can be edited                                                                                | IV3         |
| 409  | `INVOICE_MODIFIED`              | The invoice was just modified. Please reload the page                                                            | IV3         |
| 409  | `QUOTATION_REQUIRED`            | An issued quotation is required before creating this invoice                                                     | IV1, IV2, IV3 (`DEPOSIT`, `FINAL`) |
| 422  | `INVOICE_ITEMS_GENERATED`       | Fee lines for this invoice type are generated by the system and cannot be edited                                 | IV2, IV3 (`QUOTATION` 1–9 ngựa, `DEPOSIT`, `FINAL`) |
| 422  | `PENDING_EMERGENCY_COSTS`       | Emergency cost requests are still pending. Approve or reject them before creating the final invoice              | IV1, IV2, IV3 (`FINAL`) |
| 422  | `HORSE_COUNT_UNSUPPORTED`       | The formula covers 1 to 9 horses. Enter the quotation lines manually                                             | IV2, IV3 (`QUOTATION` từ 10 ngựa, thiếu `items`) |

`403 FORBIDDEN` message ở IV2: `Only Logistics Manager is authorized to create invoices.`

#### IV1. Kiểm tra điều kiện & xem trước dòng phí

UC-67 bước 3–4. FE gọi ngay khi LM chọn `type` trong form tạo, để (a) chặn sớm các lỗi R3/R4/R6, (b) lấy **dòng phí do server dựng** (R28) cho `QUOTATION`, `DEPOSIT`, `FINAL` và (c) biết có được sửa dòng hay không (`isLocked`). **Không ghi DB.** Với `SUPPLEMENTARY` và `CREDIT_NOTE`, `items` là `[]` vì LM tự nhập.

`GET /api/v1/bookings/{bookingId}/invoices/suggestion?type=DEPOSIT`

| Query         | Type    | Bắt buộc | Mô tả                                                                                 |
| ------------- | ------- | -------- | ------------------------------------------------------------------------------------- |
| `type`        | string  | Yes      | `invoice_type`                                                                        |
| `transitDays` | integer | No       | Chỉ có nghĩa với `QUOTATION`: số ngày vận chuyển 1–60 (R28). Ngoài khoảng → `400 VALIDATION_ERROR` |

`items` trả về: `QUOTATION` (1–9 ngựa) — 9 dòng của công thức; `DEPOSIT` — một dòng cọc 40%; `FINAL` — các dòng báo giá, dòng chi phí khẩn cấp đã duyệt (kèm `emergencyCostRequestId`) và mỗi `DEPOSIT` `PAID` một dòng khấu trừ (`isDepositDeduction = true`); `QUOTATION` từ 10 ngựa, `SUPPLEMENTARY`, `CREDIT_NOTE` — `[]`.

`isLocked = true` khi các dòng do server dựng (client không được gửi `items`); `false` khi LM nhập tay (`QUOTATION` từ 10 ngựa, `SUPPLEMENTARY`, `CREDIT_NOTE`). `pricing` là `null` với `SUPPLEMENTARY` và `CREDIT_NOTE`.

**`200 OK`** (ví dụ `DEPOSIT` của booking 4 ngựa, báo giá có subtotal 4.880)

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Invoice precheck retrieved successfully",
  "value": {
    "bookingId": "uuid",
    "bookingCode": "REQ-20261001-0005",
    "bookingStatus": "APPROVED",
    "transportId": "uuid",
    "transportStatus": "READY",
    "type": "DEPOSIT",
    "currency": "VND",
    "isPaymentRequired": true,
    "items": [
      {
        "invoiceItemId": null,
        "itemType": "OTHER",
        "description": "Deposit 40% of quotation INV-20261002-0003",
        "itemDate": null,
        "quantity": 1,
        "price": 1952,
        "total": 1952,
        "horse": null,
        "emergencyCostRequestId": null,
        "isDepositDeduction": false,
        "note": null
      }
    ],
    "pricing": {
      "version": "QUOTATION_V1",
      "horseCount": 4,
      "transitDays": null,
      "vehicleTier": null,
      "depositRatePercent": 40,
      "taxRatePercent": 20
    },
    "isLocked": true
  }
}
```

`pricing.transitDays` và `pricing.vehicleTier` (`S`, `M`, `L`) chỉ có giá trị với `QUOTATION` 1–9 ngựa, ngoài ra `null`. `currency`: luôn `VND`. Lỗi riêng: các lỗi ở bảng dùng chung (đặc biệt `409 QUOTATION_REQUIRED` khi `type = DEPOSIT`/`FINAL` chưa có báo giá đã phát hành, `422 PENDING_EMERGENCY_COSTS` khi `type = FINAL`, `409 FINAL_INVOICE_ALREADY_EXISTS` khi `type = FINAL`).

#### IV2. Tạo hóa đơn nháp

UC-67 bước 5–8, ALT-01 → ALT-03. Một transaction (R14): sinh `invoiceNumber`, **dựng dòng phí của `QUOTATION`/`DEPOSIT`/`FINAL` ở server (R28)** hoặc nhận dòng LM nhập (`SUPPLEMENTARY`, `CREDIT_NOTE`, `QUOTATION` từ 10 ngựa), tính tiền (R8), lưu `Invoice` (`status = DRAFT`, `employee_id` = LM gọi) + `InvoiceItem`, thêm dòng khấu trừ cọc nếu `FINAL` (R5), ghi `InvoiceStatusHistory` `CREATE` (`previous_status = null`, `new_status = DRAFT`).

`POST /api/v1/bookings/{bookingId}/invoices`

| Field                    | Type           | Bắt buộc   | Mô tả                                                                                                              |
| ------------------------ | -------------- | ---------- | ------------------------------------------------------------------------------------------------------------------ |
| `type`                   | string         | Yes        | `invoice_type`                                                                                                     |
| `dueDate`                | string (ISO 8601) | Yes     | Ngày giờ, nên có `Z` hoặc offset; không được ở quá khứ (R29)                                                       |
| `note`                   | string         | No         | `billing_note`. **Bắt buộc** với `QUOTATION` từ 10 ngựa (nhập tay)                                                 |
| `transitDays`            | integer        | No         | Chỉ với `QUOTATION`: số ngày vận chuyển 1–60 (R28)                                                                 |
| `payment`                | object         | No         | ⏳ **P-01, P-02 — DB chưa thêm enum/field mới nên chưa xài được.** BE bỏ qua field này. Dạng định sẵn: `{ method, qrCodeUrl }` |
| `items`                  | array          | Chỉ `SUPPLEMENTARY`, `CREDIT_NOTE`, `QUOTATION` từ 10 ngựa (được rỗng) | **Không gửi** với `QUOTATION` 1–9 ngựa, `DEPOSIT`, `FINAL` (`422 INVOICE_ITEMS_GENERATED`). Rỗng thì vẫn lưu nháp được, nhưng IV7 sẽ từ chối. **Không** gửi dòng khấu trừ cọc |
| `items[].itemType`       | string         | Yes        | `invoice_item_type`                                                                                                |
| `items[].description`    | string         | Yes        | ≤ 500 ký tự                                                                                                        |
| `items[].itemDate`       | string (date)  | No         | ⏳ **P-03 — chưa xài được.** BE bỏ qua                                                                              |
| `items[].quantity`       | integer        | Yes        | Số nguyên `≥ 1`                                                                                                    |
| `items[].price`          | integer        | Yes        | Số nguyên VND `> 0`                                                                                                |
| `items[].horseId`        | uuid           | No         | Phải là ngựa thuộc Booking                                                                                         |
| `items[].note`           | string         | No         |                                                                                                                    |

Không có `discountAmount`, `taxRatePercent`, `emergencyCostRequestId`: không giảm giá, thuế cố định 20% (riêng `CREDIT_NOTE` 0%, R8); `emergencyCostRequestId` do server gắn ở dòng chi phí khẩn cấp của `FINAL` (R16).

Ví dụ `SUPPLEMENTARY` (loại LM nhập dòng):

```json
{
  "type": "SUPPLEMENTARY",
  "dueDate": "2026-11-19T17:00:00Z",
  "note": "Supplementary charges for REQ-20261001-0005",
  "items": [
    {
      "itemType": "EMERGENCY_COST",
      "description": "Emergency cost: tyre replacement",
      "quantity": 1,
      "price": 3500000,
      "horseId": null,
      "note": null
    },
    {
      "itemType": "OTHER",
      "description": "Extra night of stabling",
      "quantity": 2,
      "price": 1000000,
      "horseId": null,
      "note": null
    }
  ]
}
```

Ví dụ `DEPOSIT`, `QUOTATION` (1–9 ngựa) hoặc `FINAL` chỉ gồm `type`, `dueDate`, `note` (và `transitDays` cho `QUOTATION`), **không có `items`**:

```json
{ "type": "DEPOSIT", "dueDate": "2026-11-15T17:00:00Z", "note": "Deposit for REQ-20261001-0005" }
```

**`201 Created`** — `value` là object [`Invoice`](#31-invoice-chi-tiết--iv2-iv3-iv6) đầy đủ (ví dụ cho `SUPPLEMENTARY` ở trên; `DEPOSIT`/`QUOTATION`/`FINAL` có cùng cấu trúc, `items` do server dựng và `FINAL` có thêm dòng khấu trừ cọc):

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Invoice created successfully",
  "value": {
    "invoiceId": "uuid",
    "invoiceNumber": "INV-20261112-0001",
    "type": "SUPPLEMENTARY",
    "status": "DRAFT",
    "isPaymentRequired": true,
    "invoiceDate": "2026-11-12",
    "dueDate": "2026-11-19T17:00:00Z",
    "currency": "VND",
    "note": "Supplementary charges for REQ-20261001-0005",
    "payment": null,
    "customer": {
      "customerId": "uuid",
      "customerCode": "CUS-0001",
      "name": "Example Racing Club",
      "phone": "<PHONE_11>",
      "address": "12 Rue des Courses, Chantilly, France",
      "email": "<EMAIL_7>"
    },
    "items": [
      {
        "invoiceItemId": "uuid",
        "itemType": "EMERGENCY_COST",
        "description": "Emergency cost: tyre replacement",
        "itemDate": null,
        "quantity": 1,
        "price": 3500000,
        "total": 3500000,
        "horse": null,
        "emergencyCostRequestId": null,
        "isDepositDeduction": false,
        "note": null
      },
      {
        "invoiceItemId": "uuid",
        "itemType": "OTHER",
        "description": "Extra night of stabling",
        "itemDate": null,
        "quantity": 2,
        "price": 1000000,
        "total": 2000000,
        "horse": null,
        "emergencyCostRequestId": null,
        "isDepositDeduction": false,
        "note": null
      }
    ],
    "summary": {
      "subtotal": 5500000,
      "discount": 0,
      "tax": 1100000,
      "taxRatePercent": 20,
      "depositDeduction": 0,
      "grandTotal": 6600000
    },
    "contactPerson": {
      "name": "Le Hoang Phuc",
      "email": "<EMAIL_8>",
      "phone": "<PHONE_12>"
    },
    "issuedAt": null,
    "paidAt": null,
    "cancelledAt": null,
    "cancellationReason": null,
    "booking": {
      "bookingId": "uuid",
      "bookingCode": "REQ-20261001-0005",
      "status": "APPROVED",
      "originAddress": "Haras de Chantilly, Paris",
      "originCountry": "France",
      "destinationAddress": "Newmarket Stables, London",
      "destinationCountry": "United Kingdom",
      "requestedDepartureDate": "2026-10-27"
    },
    "transport": { "transportId": "uuid", "transportCode": "TR-20261001-0005", "status": "COMPLETED" },
    "transportPlan": { "transportPlanId": "uuid", "planCode": "TP-20261001-0001", "status": "APPROVED" },
    "receipts": [],
    "availableActions": ["EDIT", "ISSUE", "CANCEL", "CREATE_ANOTHER"],
    "createdAt": "2026-11-12T08:00:00Z",
    "updatedAt": "2026-11-12T08:00:00Z"
  }
}
```

> **Kiểm (R8):** `subtotal = 3.500.000 + 2 × 1.000.000 = 5.500.000`; `tax = 20% × 5.500.000 = 1.100.000`; `grandTotal = 6.600.000`. Ví dụ ở các API sau rút gọn các field không đổi. Số liệu `DEPOSIT`/`FINAL` tính theo công thức báo giá nằm ở `COST_ESTIMATION_PROPOSAL.md`.
>
> `payment` và `itemDate` trong ví dụ là `null` vì ⏳ P-01 → P-03 chưa xài được; khi BE cập nhật DB, `payment` có dạng `{ "method": "<enum mới>", "qrCodeUrl": "/images/qr.png" }` và `itemDate` là `YYYY-MM-DD`.

Lỗi riêng thêm (ngoài bảng dùng chung): `400 VALIDATION_ERROR` — `items[i].quantity`/`items[i].price` ≤ 0 ("Quantity and unit price must be greater than 0"), `quantity` không phải số nguyên ("Quantity must be a whole number"), `price` có phần thập phân ("Amount must be a whole number of VND"), `items[i].horseId` không thuộc Booking, `dueDate` ở quá khứ ("Due date must not be in the past.") hoặc quá 10 năm, `transitDays` ngoài 1–60, `QUOTATION` nhập tay thiếu `note`.

#### IV3. Sửa hóa đơn nháp

UC-67 ALT-04. Chỉ khi `status = DRAFT` (R9). `type` **không đổi** được (gửi giá trị khác `400 VALIDATION_ERROR`). Với `SUPPLEMENTARY`, `CREDIT_NOTE`, `QUOTATION` từ 10 ngựa, `items` là **thay thế toàn bộ**: dòng có `invoiceItemId` = giữ và cập nhật, dòng không có = thêm mới, dòng cũ vắng mặt = xóa. Với `QUOTATION` (1–9 ngựa), `DEPOSIT`, `FINAL`, **không gửi `items`** (`422 INVOICE_ITEMS_GENERATED`): BE **dựng lại** toàn bộ dòng theo báo giá, chi phí khẩn cấp đã duyệt và các `DEPOSIT` `PAID` tại thời điểm này (R28, R16, R5), nên bản nháp luôn phản ánh dữ liệu mới nhất; `transitDays` đổi được số ngày của `QUOTATION`. BE tính lại tiền (R8). Không ghi `InvoiceStatusHistory`; chỉ đổi `updated_at`.

`PUT /api/v1/invoices/{invoiceId}`

Body giống IV2, bỏ `type`, thêm:

| Field                   | Type   | Bắt buộc | Mô tả                                   |
| ----------------------- | ------ | -------- | --------------------------------------- |
| `lastUpdatedAt`         | string | Yes      | Chống ghi đè                            |
| `items[].invoiceItemId` | uuid   | No       | Có = dòng đã lưu; vắng = dòng mới (chỉ với loại nhập tay) |

Ví dụ sửa `SUPPLEMENTARY` (gia hạn):

```json
{
  "lastUpdatedAt": "2026-11-12T08:00:00Z",
  "dueDate": "2026-11-26T17:00:00Z",
  "note": "Supplementary charges for REQ-20261001-0005 (extended due date)",
  "items": [
    {
      "invoiceItemId": "uuid",
      "itemType": "EMERGENCY_COST",
      "description": "Emergency cost: tyre replacement",
      "quantity": 1,
      "price": 3500000,
      "horseId": null,
      "note": null
    }
  ]
}
```

Ví dụ sửa `FINAL` (BE dựng lại dòng): `{ "lastUpdatedAt": "2026-11-12T08:00:00Z", "dueDate": "2026-11-26T17:00:00Z", "note": "..." }`.

**`200 OK`** — trả `Invoice` đầy đủ (cùng cấu trúc IV2), `updatedAt` mới.

---

### 6.6. Xem hóa đơn (UC-69)

| #   | API                             | Method & Endpoint                          | Role                                                          |
| --- | ------------------------------- | ------------------------------------------ | ------------------------------------------------------------- |
| IV4 | Danh sách hóa đơn toàn hệ thống | `GET /invoices`                            | LM                                                            |
| IV5 | Danh sách hóa đơn của Booking   | `GET /bookings/{bookingId}/invoices`       | LM (mọi Booking), CUS (Booking của mình)                      |
| IV6 | Chi tiết hóa đơn                | `GET /invoices/{invoiceId}`                | LM (mọi hóa đơn), CUS (hóa đơn đã phát hành của Booking mình) |

**Mapping lối vào UC-69:**

| Lối vào                                                          | Role    | API                                                                          |
| ---------------------------------------------------------------- | ------- | ---------------------------------------------------------------------------- |
| Sidebar "Invoices"                                               | LM      | IV4                                                                          |
| Transport Plans → Actions "View Invoices"                        | LM      | IV4 với `transportPlanId`, hoặc IV5 với `bookingId` của plan                 |
| Transport Plan Details → tab "Invoices"                          | LM      | IV5                                                                          |
| My Bookings → Booking Details → tab "Invoices" (**duy nhất**)    | CUS     | IV5                                                                          |
| Mở một hóa đơn từ danh sách                                      | LM, CUS | IV6                                                                          |

**Lỗi riêng:**

| HTTP | errorCode           | Message                             | Dùng ở | Khi nào                                                                                       |
| ---- | ------------------- | ----------------------------------- | ------ | --------------------------------------------------------------------------------------------- |
| 404  | `BOOKING_NOT_FOUND` | Booking not found                   | IV5    | Không tồn tại, hoặc Customer gọi Booking không thuộc mình                                     |
| 404  | `INVOICE_NOT_FOUND` | Invoice not found                   | IV6    | Không tồn tại, hoặc Customer gọi hóa đơn của Booking không thuộc mình (UC-69 EXC-01)          |
| 403  | `FORBIDDEN`         | Customer cannot view draft invoices | IV6    | Customer gọi hóa đơn của **chính mình** nhưng chưa từng phát hành (UC-69 EXC-02)              |
| 403  | `FORBIDDEN`         | Customer cannot access the invoice list | IV4 | Customer gọi `GET /invoices` (UC-69 EXC-03)                                                  |

#### IV4. Danh sách hóa đơn toàn hệ thống

`GET /api/v1/invoices?pageIndex=1&pageSize=20&type=FINAL&status=ISSUED&search=INV-2026&sortBy=createdAt:desc`

| Query                     | Type          | Bắt buộc | Mô tả                                                                          |
| ------------------------- | ------------- | -------- | ------------------------------------------------------------------------------ |
| `type`                    | string        | No       | `invoice_type`                                                                 |
| `status`                  | string        | No       | `invoice_status`                                                               |
| `bookingId`               | uuid          | No       | Lọc theo Booking                                                               |
| `transportPlanId`         | uuid          | No       | Lọc theo chuyến (lối vào từ Transport Plans)                                   |
| `issuedFrom` / `issuedTo` | string (date) | No       | Khoảng `issued_at`                                                             |
| `dueFrom` / `dueTo`       | string (date) | No       | Khoảng ngày UTC của `dueDate`; `dueTo` gồm hết ngày cuối (R29)                 |
| `search`                  | string        | No       | `invoiceNumber`, `bookingCode`, `customerName`                                 |
| `sortBy`                  | string        | No       | `createdAt`, `issuedAt`, `dueDate`, `totalAmount`. Mặc định `createdAt:desc`   |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Invoices retrieved successfully",
  "value": {
    "items": [
      {
        "invoiceId": "uuid",
        "invoiceNumber": "INV-20261105-0001",
        "type": "FINAL",
        "status": "ISSUED",
        "bookingId": "uuid",
        "bookingCode": "REQ-20261001-0005",
        "transportPlanId": "uuid",
        "customerName": "Example Racing Club",
        "totalAmount": 151800000,
        "currency": "VND",
        "dueDate": "2026-11-15T10:30:00Z",
        "issuedAt": "2026-11-05T09:00:00Z",
        "paidAt": null,
        "createdAt": "2026-11-05T08:00:00Z",
        "updatedAt": "2026-11-05T09:00:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

#### IV5. Danh sách hóa đơn của Booking

`GET /api/v1/bookings/{bookingId}/invoices?pageIndex=1&pageSize=20&type=&status=&sortBy=createdAt:desc`

Query như IV4 nhưng chỉ `type`, `status`, `sortBy`, phân trang. **Customer:** BE tự thêm điều kiện `issued_at IS NOT NULL` (R1) — thấy `ISSUED`, `PAID`, `OVERDUE` và `CANCELLED` (chỉ khi đã từng phát hành); không bao giờ thấy `DRAFT` hay `DRAFT` bị hủy.

**`200 OK`** — cùng cấu trúc IV4 (`items` là [`InvoiceListItem`](#34-invoicelistitem-iv4-iv5)).

#### IV6. Chi tiết hóa đơn

`GET /api/v1/invoices/{invoiceId}`

**`200 OK`** — `value` là object [`Invoice`](#31-invoice-chi-tiết--iv2-iv3-iv6) đầy đủ (ví dụ ở IV2). Khác biệt theo role:

- **Customer:** `availableActions` theo R12 (`["PAY_NOW"]` hoặc `[]`); `receipts` hiển thị đầy đủ; các dòng khấu trừ cọc và `summary` hiển thị như LM.
- **LM:** `availableActions` theo R12.
- Hóa đơn `FINAL` đã `PAID` qua IV8: `receipts` có một phần tử, `paidAt` có giá trị:

```json
{
  "receipts": [
    {
      "receiptId": "uuid",
      "receiptCode": "RCP-20261110-0001",
      "amount": 151800000,
      "currency": "VND",
      "paymentMethod": "BANK_TRANSFER",
      "status": "CONFIRMED",
      "transactionReference": "FT26314123456",
      "paidAt": "2026-11-10T03:20:00Z",
      "confirmedAt": "2026-11-10T04:00:00Z",
      "note": "Matched with bank statement 10/11",
      "recordedBy": { "accountId": "uuid", "fullName": "Le Hoang Phuc" }
    }
  ]
}
```

---

### 6.7. Phát hành hóa đơn (UC-68)

| #   | API                | Method & Endpoint                      | Role |
| --- | ------------------ | -------------------------------------- | ---- |
| IV7 | Phát hành hóa đơn  | `POST /invoices/{invoiceId}/issue`     | LM   |

**Lỗi riêng:**

| HTTP | errorCode                    | Message                                                                                         | Khi nào                                                                                           |
| ---- | ---------------------------- | ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| 404  | `INVOICE_NOT_FOUND`          | Invoice not found                                                                               |                                                                                                   |
| 409  | `INVALID_INVOICE_STATUS`     | Invoice must be in DRAFT status to be issued                                                    | Không phải `DRAFT` (UC-68 EXC-01)                                                                 |
| 409  | `INVOICE_MODIFIED`           | The invoice was just modified. Please reload the page                                           | `lastUpdatedAt` lệch                                                                              |
| 409  | `DEPOSIT_DEDUCTION_CHANGED`  | The paid deposits changed after this draft was saved. Please open the draft and save it again   | `FINAL` nháp: tập `DEPOSIT` `PAID` khác với các dòng khấu trừ đang có                             |
| 409  | `INVOICE_SOURCE_CHANGED`     | The quotation or emergency costs changed after this draft was saved. Please open the draft and save it again | `DEPOSIT`/`FINAL` nháp: tổng dòng tính lại khác với bản nháp (báo giá hoặc chi phí khẩn cấp đổi sau khi lưu) |
| 422  | `EMPTY_INVOICE_ITEMS`        | The invoice must have at least one fee line before it can be issued                             | Không còn dòng phí nào ngoài dòng khấu trừ cọc (UC-68 EXC-02)                                     |
| 422  | `INVOICE_TOTAL_NOT_POSITIVE` | Invoice total must be greater than 0                                                            | `grandTotal ≤ 0` (ví dụ tiền cọc lớn hơn tổng phí sau thuế)                                       |

#### IV7. Phát hành hóa đơn

UC-68. Một transaction (R14): `status = ISSUED`, `issued_at = now()`, `employee_id` = LM gọi; khóa nội dung (R9); ghi `InvoiceStatusHistory` `ISSUE` (`DRAFT → ISSUED`); `Queue` thông báo + `OutboxMessage` email cho Customer. Phát hành **không** đổi `TransportPlan` (R15). Với `QUOTATION`, **không** đặt lịch quá hạn (UC-68 ALT-01). Với `DEPOSIT` và `FINAL`, BE **tính lại** dòng phí từ báo giá và chi phí khẩn cấp hiện tại rồi so với bản nháp (R28); lệch → `409 INVOICE_SOURCE_CHANGED`. Hóa đơn phát hành xong có hạn `dueDate` (R29); quá hạn thì job R13 chuyển `OVERDUE`.

`POST /api/v1/invoices/{invoiceId}/issue`

```json
{ "lastUpdatedAt": "2026-11-05T08:00:00Z" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Invoice issued successfully",
  "value": {
    "invoiceId": "uuid",
    "invoiceNumber": "INV-20261105-0001",
    "type": "FINAL",
    "status": "ISSUED",
    "invoiceDate": "2026-11-05",
    "issuedAt": "2026-11-05T09:00:00Z",
    "grandTotal": 151800000,
    "currency": "VND",
    "dueDate": "2026-11-15T10:30:00Z",
    "availableActions": ["RECORD_PAYMENT", "CANCEL", "CREATE_ANOTHER"],
    "updatedAt": "2026-11-05T09:00:00Z"
  }
}
```

---

### 6.8. Thanh toán & ghi nhận thanh toán (UC-70)

UC-70 có hai hình thức:

| Hình thức                                  | Ai                  | API  | `Receipt`                                                         |
| ------------------------------------------ | ------------------- | ---- | ----------------------------------------------------------------- |
| Thanh toán online qua cổng (chuyển khoản/QR) | Customer           | IV11 (khởi tạo) → IV12 (webhook xác nhận) | `PENDING` → `CONFIRMED` hoặc `FAILED`            |
| Ghi nhận thủ công (tiền mặt, chuyển khoản đối soát ngoài, chi trả `CREDIT_NOTE`) | LM | IV8 | tạo thẳng `CONFIRMED`                                             |

| #    | API                                | Method & Endpoint                            | Role                       |
| ---- | ---------------------------------- | -------------------------------------------- | -------------------------- |
| IV8  | Ghi nhận thanh toán thủ công       | `POST /invoices/{invoiceId}/receipts`        | LM                         |
| IV11 | Thanh toán ngay (khởi tạo online)  | `POST /invoices/{invoiceId}/online-payments` | CUS (chủ Booking)          |
| IV12 | Webhook cổng thanh toán            | `POST /payments/webhook`                     | Cổng thanh toán (công khai) |

**Lỗi riêng (IV8, IV11):**

| HTTP | errorCode                        | Message                                                                                    | Dùng ở     | Khi nào                                                                          |
| ---- | -------------------------------- | ------------------------------------------------------------------------------------------ | ---------- | -------------------------------------------------------------------------------- |
| 404  | `INVOICE_NOT_FOUND`              | Invoice not found                                                                          | IV8, IV11  | Không tồn tại, hoặc Customer gọi hóa đơn không thuộc mình / chưa phát hành       |
| 409  | `INVALID_INVOICE_STATUS`         | Cannot pay an invoice in status {status}                                                   | IV8, IV11  | `DRAFT`, `PAID`, `CANCELLED` (UC-70 EXC-02)                                      |
| 422  | `UNPAYABLE_INVOICE_TYPE`         | This invoice type cannot be paid                                                           | IV8, IV11  | `QUOTATION` (UC-70 EXC-01), và `CREDIT_NOTE` ở IV11 (khoản chi ra, không online). Kiểm **trước** `INVALID_INVOICE_STATUS` |
| 422  | `PARTIAL_PAYMENT_NOT_SUPPORTED`  | Only full payment of the invoice total is accepted                                         | IV8        | `amount ≠ grandTotal` (UC-70 EXC-03)                                             |
| 409  | `PAYMENT_IN_PROGRESS`            | A payment for this invoice is being processed                                              | IV9        | Đã chốt, (ghi ở Mục 8)                                                    |
| 502  | `PAYMENT_GATEWAY_ERROR`          | Payment gateway is unavailable. Please try again later                                    | IV11       | Gọi cổng thất bại; không tạo `Receipt`                                           |

#### IV8. Ghi nhận thanh toán thủ công

UC-70 ALT-01. FE khóa `amount` = `grandTotal` (VND); server **vẫn kiểm lại** (R10). Một transaction (R14):

1. Tạo `Receipt` `CONFIRMED`: `receiptCode` sinh tự động, `amount = grandTotal`, `confirmed_at = now()`. Các `Receipt` `PENDING` của hóa đơn (nếu có) **giữ nguyên**, không chuyển `FAILED`; webhook của chúng tới sau thì chỉ ghi log vì hóa đơn đã `PAID` (IV12).
2. `Invoice.status = PAID`, `paid_at = now()`.
3. Ghi `InvoiceStatusHistory` `RECORD_PAYMENT` (`previous_status` → `PAID`, `changed_by_account_id` = LM gọi).
4. Hiệu ứng (R15): `DEPOSIT` → `TransportPlan` `→ APPROVED` (`approved_by_employee_id` = LM gọi); `FINAL` → mở cổng lập `CREDIT_NOTE` (R6).
5. `Queue` thông báo + `OutboxMessage` email cho Customer.

Với `CREDIT_NOTE` (UC-70 mô tả công ty chi trả bồi thường), `paymentMethod` thường là `BANK_TRANSFER` và `transactionReference` là mã ủy nhiệm chi; `Receipt` thể hiện khoản chi ra cho Customer.

`POST /api/v1/invoices/{invoiceId}/receipts`

| Field                  | Type   | Bắt buộc | Mô tả                                                                                  |
| ---------------------- | ------ | -------- | -------------------------------------------------------------------------------------- |
| `amount`               | integer | Yes     | Số nguyên VND, phải bằng `grandTotal`                                                  |
| `paymentMethod`        | string | Yes      | `payment_method` của DB: `CASH`, `BANK_TRANSFER`, `OTHER`                              |
| `transactionReference` | string | No       | ≤ 150 ký tự; khuyến nghị với `BANK_TRANSFER`                                           |
| `paidAt`               | string | No       | Thời điểm giao dịch thực tế; mặc định `now()`; không ở tương lai                       |
| `note`                 | string | No       | Ghi chú đối soát                                                                       |

```json
{
  "amount": 151800000,
  "paymentMethod": "BANK_TRANSFER",
  "transactionReference": "FT26314123456",
  "paidAt": "2026-11-10T03:20:00Z",
  "note": "Matched with bank statement 10/11"
}
```

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Payment recorded successfully",
  "value": {
    "receipt": {
      "receiptId": "uuid",
      "receiptCode": "RCP-20261110-0001",
      "amount": 151800000,
      "currency": "VND",
      "paymentMethod": "BANK_TRANSFER",
      "status": "CONFIRMED",
      "transactionReference": "FT26314123456",
      "paidAt": "2026-11-10T03:20:00Z",
      "confirmedAt": "2026-11-10T04:00:00Z",
      "note": "Matched with bank statement 10/11",
      "recordedBy": { "accountId": "uuid", "fullName": "Le Hoang Phuc" }
    },
    "invoice": {
      "invoiceId": "uuid",
      "invoiceNumber": "INV-20261105-0001",
      "type": "FINAL",
      "status": "PAID",
      "paidAt": "2026-11-10T04:00:00Z",
      "availableActions": ["CREATE_ANOTHER"],
      "updatedAt": "2026-11-10T04:00:00Z"
    },
    "effects": {
      "transportPlanStatus": null,
      "creditNoteUnlocked": true
    }
  }
}
```

`effects.transportPlanStatus = "APPROVED"` khi `type = DEPOSIT` và Booking có `TransportPlan` (R15); `effects.creditNoteUnlocked = true` khi `type = FINAL`; ngược lại `null`/`false`.

#### IV11. Thanh toán ngay (khởi tạo thanh toán online)

UC-70 Main Flow bước 1–5. Customer nhấn **[Thanh toán ngay]**. Một transaction (R14), sau đó gọi cổng:

1. Kiểm hóa đơn: thuộc Booking của Customer, đã phát hành, `status ∈ {ISSUED, OVERDUE}`, `type ∈ {DEPOSIT, FINAL, SUPPLEMENTARY}`, chưa có `Receipt` `CONFIRMED`.
2. Tạo `Receipt` `PENDING`: `receiptCode` sinh tự động, `amount = grandTotal`, `currency` của hóa đơn, `paymentMethod = BANK_TRANSFER` (chuyển khoản/QR ngân hàng; phương thức khác của cổng thì `OTHER`), `transactionReference = null`. **Nếu hóa đơn đã có `Receipt` `PENDING`** thì bỏ bước tạo này: dùng lại `Receipt` đó, không tạo `Receipt` mới và **không** chuyển `PENDING` cũ sang `FAILED`. Chỉ dùng lại `Receipt` có `amount` và `currency` khớp `grandTotal` và tiền tệ hiện tại của hóa đơn; không khớp thì tạo `Receipt` mới. Có nhiều `PENDING` thì dùng cái mới nhất.
3. Gọi cổng thanh toán để tạo phiên giao dịch (dùng `receiptCode` làm mã đơn), nhận `paymentUrl`.
4. Trả `paymentUrl` để FE chuyển hướng Customer sang trang thanh toán của cổng. Gọi cổng lỗi → rollback, `502 PAYMENT_GATEWAY_ERROR`.

Không có `InvoiceStatusHistory`, không đổi `Invoice` ở bước này.

`POST /api/v1/invoices/{invoiceId}/online-payments`

Không có body.

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Online payment initiated successfully",
  "value": {
    "receipt": {
      "receiptId": "uuid",
      "receiptCode": "RCP-20261110-0002",
      "amount": 151800000,
      "currency": "VND",
      "paymentMethod": "BANK_TRANSFER",
      "status": "PENDING",
      "transactionReference": null,
      "paidAt": null,
      "confirmedAt": null,
      "note": null,
      "recordedBy": null
    },
    "paymentUrl": "https://gateway.example/pay/RCP-20261110-0002"
  }
}
```

`paymentUrl`: URL do cổng trả về, **không lưu DB**; định dạng và việc cổng có trả thêm mã QR do SePay quyết định (P-04). Sau khi thanh toán xong cổng chuyển Customer về trang Chi tiết Hóa đơn; FE gọi IV6 để xem trạng thái. `PAID` chỉ có sau khi webhook IV12 tới (R17), nên FE có thể thấy `PENDING` trong thời gian ngắn và cần tải lại. Bấm **[Thanh toán ngay]** lần nữa khi hóa đơn đã có `Receipt` `PENDING`: không tạo `Receipt` mới, trả `200 OK` cùng cấu trúc với `Receipt` `PENDING` cũ và `paymentUrl` lấy lại từ cổng theo cùng `receiptCode`.

#### IV12. Webhook cổng thanh toán

UC-70 Main Flow bước 7–8, ALT-03, EXC-05. **Endpoint công khai: không có `Authorization: Bearer`**; xác thực bằng header `X-Secret-Key` khớp secret cấu hình ở SePay (R17). Đây là ngoại lệ duy nhất của Flow 1 so với quy ước 🔒.

`POST /api/v1/payments/webhook`

Header `X-Secret-Key` và body do SePay quy định (IPN; P-04). Chỉ nhận giao dịch `VND`: số tiền hoặc tiền tệ lệch `Receipt`/hóa đơn → `422 AMOUNT_MISMATCH`. Dữ liệu tối thiểu BE cần lấy từ payload: mã đơn (= `receiptCode`), mã giao dịch của cổng (→ `Receipt.transaction_reference`), số tiền, kết quả (thành công / thất bại / hết hạn).

**Xử lý** (idempotent theo `receiptCode`/mã giao dịch):

| Tình huống                                                        | Hành vi                                                                                                                                                                                                                          | Trả cổng                          |
| ----------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------- |
| `X-Secret-Key` sai/thiếu                                          | Không đổi dữ liệu, log cảnh báo bảo mật                                                                                                                                                                                         | `400 INVALID_SIGNATURE`           |
| Không tìm thấy `Receipt` theo mã đơn                              | Không đổi dữ liệu (đề xuất, P-04)                                                                                                                                                                                            | `404 RECEIPT_NOT_FOUND`           |
| Thành công, số tiền khớp `Receipt.amount`, `Receipt` `PENDING`    | Một transaction (R14): `Receipt` → `CONFIRMED`, `confirmed_at = now()`, `paid_at = now()`, lưu `transaction_reference`; `Invoice` → `PAID`, `paid_at = now()`; ghi `InvoiceStatusHistory` `RECORD_PAYMENT` với `changed_by_account_id = null`; hiệu ứng R15 (`DEPOSIT` → plan `APPROVED`, `approved_by_employee_id = null`); `Queue` thông báo + `OutboxMessage` email cho Customer | `200`                             |
| Thành công nhưng `Receipt` đã `CONFIRMED` (cổng gửi trùng)        | Không làm gì (UC-70 AC-002)                                                                                                                                                                                                      | `200`                             |
| Thất bại / hết hạn (UC-70 ALT-03)                                 | `Receipt` → `FAILED`; `Invoice` giữ nguyên `ISSUED`/`OVERDUE` để Customer trả lại                                                                                                                                                | `200`                             |
| Số tiền lệch `Receipt.amount`                                     | Không xác nhận, log (đề xuất, P-04)                                                                                                                                                                                          | `422 AMOUNT_MISMATCH`             |
| Hóa đơn đã `PAID`/`CANCELLED` khi webhook thành công tới          | Không đổi hóa đơn, log để kế toán xử lý                                                                                                                                                                               | `200`                             |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Webhook processed successfully",
  "value": null
}
```

---
