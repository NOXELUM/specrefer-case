# Đăng nhập Google: luồng hoạt động, lỗi đã gặp và cách xử lý

> **Cập nhật:** 17/10/2026. Ghi lại luồng đăng nhập Google của Pegaxus (FE `pegaxus-fe`, BE `pegaxus-be`), hai lỗi đã gặp khi triển khai trên Render, các nghi vấn đã đúng và chưa đúng, và cách sửa.
>
> **Kết quả:** sau khi sửa hai lỗi bên dưới, đăng nhập Google đã chạy được trên `pegaxus-be-dev` (Hank xác nhận ngày 17/10).

## Mục lục

1. [Luồng hoàn chỉnh](#1-luồng-hoàn-chỉnh)
2. [Cấu hình nằm ở đâu](#2-cấu-hình-nằm-ở-đâu)
3. [Lỗi đã gặp và cách sửa](#3-lỗi-đã-gặp-và-cách-sửa)
4. [Các nghi vấn và kết luận](#4-các-nghi-vấn-và-kết-luận)
5. [Thay đổi trong code](#5-thay-đổi-trong-code)
6. [Chẩn đoán nhanh theo triệu chứng](#6-chẩn-đoán-nhanh-theo-triệu-chứng)
7. [Quy tắc và lưu ý](#7-quy-tắc-và-lưu-ý)

---

## 1. Luồng hoàn chỉnh

```mermaid
sequenceDiagram
    autonumber
    actor U as Người dùng
    participant FE as FE (Vercel)
    participant BE as BE (Render, sau proxy HTTPS)
    participant G as Google
    participant R as Redis
    participant DB as PostgreSQL

    U->>FE: Bấm "Continue with Google"
    FE->>BE: Chuyển trình duyệt tới GET /api/v1/auth/google/login
    BE->>BE: Kiểm tra Google:ClientId/ClientSecret
    BE->>BE: Mã hóa "state" bằng Data Protection (khóa lưu ở /app/.keys)
    BE->>BE: Ghép redirect_uri = <https>://<host BE>/api/v1/auth/google/callback
    BE-->>U: 302 sang Google (kèm state, redirect_uri, cookie correlation)
    U->>G: Chọn tài khoản Google, đồng ý
    G-->>U: 302 về redirect_uri (kèm code và state)
    U->>BE: GET /api/v1/auth/google/callback
    BE->>BE: Kiểm tra state và cookie correlation
    BE->>G: Đổi code lấy thông tin tài khoản (email, tên, ảnh)
    BE-->>U: Đặt cookie tạm GoogleExternal, 302 sang /api/v1/auth/google/complete
    U->>BE: GET /api/v1/auth/google/complete
    BE->>DB: Tìm tài khoản theo email, tạo khách mới nếu chưa có, lưu refresh token
    BE->>R: Lưu mã dùng một lần "gl_..." (hết hạn sau 1 phút)
    BE-->>U: 302 về <Cors__FrontendUrl>/auth/google/callback?code=gl_...
    U->>FE: Trang GoogleCallbackPage
    FE->>BE: POST /api/v1/auth/google/exchange { code }
    BE->>R: Đọc và xóa mã
    BE-->>FE: accessToken, refreshToken, user
    FE-->>U: Vào ứng dụng
```

**Điểm quan trọng**
- Token **không** đi qua URL. URL chỉ mang mã dùng một lần `gl_...` (sống 1 phút, đọc xong xóa luôn). FE đổi mã lấy token bằng một lệnh POST riêng.
- Bước 4–5: "state" là một mẩu dữ liệu BE gửi kèm sang Google để nhận ra đúng phiên khi Google gọi về, và chống giả mạo. Nó cần được mã hóa, nên BE dùng bộ khóa của Data Protection (xem [mục 3, lỗi 1](#lỗi-1-500-system_error-tại-apiv1authgooglelogin)).
- Bước 6: `redirect_uri` do BE tự ghép từ giao thức, host và đường dẫn callback của request đang xử lý. Phải trùng **từng ký tự** với một URI đã đăng ký trong Google Cloud (xem [lỗi 2](#lỗi-2-400-redirect_uri_mismatch-từ-google)).
- Khi có lỗi ở bước callback hoặc complete, BE chuyển về FE với `?error=<mã lỗi>`. FE (`GoogleCallbackPage`) hiện thông báo cho `GOOGLE_AUTHENTICATION_FAILED`, `GOOGLE_ACCOUNT_INVALID`, `UNAUTHORIZED`. Các mã khác hiện câu chung "Google sign-in failed".

### Quy tắc nghiệp vụ ở bước `complete`
- Tìm tài khoản theo email (không phân biệt hoa thường).
- **Chưa có tài khoản:** tạo tài khoản **khách hàng** mới, mật khẩu ngẫu nhiên, email coi như đã xác thực, mã khách `CUS-YYYYMMDD-XXXX`.
- **Đã có tài khoản khách hàng:** cho đăng nhập nếu đang `ACTIVE`; `SUSPENDED` hoặc không hoạt động thì từ chối.
- **Email thuộc tài khoản nhân viên** (kể cả 5 tài khoản nhân viên trong seed): **từ chối** (`403`, "This email is linked to an unavailable account"). Đăng nhập Google chỉ dành cho khách hàng.

## 2. Cấu hình nằm ở đâu

| Nơi | Mục | Giá trị / yêu cầu |
| --- | --- | --- |
| **Render** (BE) | `Google__ClientId`, `Google__ClientSecret` | Lấy từ Google Cloud (OAuth client loại Web). Thiếu một trong hai thì BE trả `503 GOOGLE_NOT_CONFIGURED` và không đăng ký scheme Google. |
| Render (BE) | `Cors__FrontendUrl` | Gốc của FE, HTTPS, không có đường dẫn, ví dụ `https://pegaxus-fe.vercel.app`. BE chuyển về `<giá trị>/auth/google/callback`. Không đặt thì mặc định `http://localhost:5173`. |
| Render (BE) | `ConnectionStrings__Redis` | Redis để lưu mã đăng nhập `gl_...` (1 phút). |
| **Google Cloud** → OAuth client | Authorized JavaScript origins | Origin của FE (localhost và các domain Vercel). |
| Google Cloud → OAuth client | Authorized redirect URIs | **Mỗi BE một dòng, đúng HTTPS**: `https://pegaxus-be.onrender.com/api/v1/auth/google/callback` và `https://pegaxus-be-dev.onrender.com/api/v1/auth/google/callback` (cộng các dòng localhost khi chạy local). |
| Google Cloud → Audience | Trạng thái | Nếu ở chế độ Testing thì chỉ "test users" đăng nhập được. |
| **FE** | `VITE_API_URL` | Địa chỉ BE (có `/api/v1`). FE đọc `${VITE_API_URL}auth/google/login`. Phải trỏ đúng BE đang có cấu hình Google. |

Google Cloud cần **5 phút đến vài giờ** để áp dụng thay đổi.

## 3. Lỗi đã gặp và cách sửa

### Lỗi 1: `500 SYSTEM_ERROR` tại `/api/v1/auth/google/login`

- **Triệu chứng:** bấm đăng nhập Google, trình duyệt hiện ngay JSON `{"isSuccess":false,"code":500,"errorCode":"SYSTEM_ERROR",...}` ở địa chỉ `pegaxus-be-dev.onrender.com/api/v1/auth/google/login`, chưa tới Google.
- **Nguyên nhân (suy ra từ code và kiểm trên image nền, chưa xem được log lỗi thật):**
  - `Program.cs` lưu khóa Data Protection vào `<thư mục app>/.keys`, trong container là `/app/.keys`.
  - `Dockerfile` copy file vào `/app` bằng quyền root rồi chạy app bằng `USER $APP_UID` (người dùng thường). Người dùng này **không tạo được thư mục mới** trong `/app` (đã thử trên image `aspnet:8.0-alpine`: `mkdir /app/other` báo `Permission denied`).
  - Bước tạo "state" cần ghi khóa, nên lỗi, và bộ xử lý lỗi chung trả `500`.
- **Cách sửa:** trong `Dockerfile`, trước dòng `USER`, tạo sẵn thư mục và giao quyền sở hữu:
  ```dockerfile
  RUN mkdir -p /app/.keys && chown $APP_UID /app/.keys
  ```
- **Xác nhận:** sau khi deploy bản mới, lỗi 500 biến mất.

### Lỗi 2: `400 redirect_uri_mismatch` từ Google

- **Triệu chứng:** Google hiện trang "Đã chặn quyền truy cập: Yêu cầu của ứng dụng này không hợp lệ", "Lỗi 400: redirect_uri_mismatch".
- **Nguyên nhân (suy ra từ code, không đọc chi tiết `redirect_uri` trong trang lỗi của Google):**
  - Render nhận HTTPS từ trình duyệt rồi chuyển vào container bằng HTTP. BE chỉ thấy HTTP nên ghép `redirect_uri` thành `http://pegaxus-be-dev.onrender.com/...`.
  - Google Cloud chỉ đăng ký `https://...`, nên `http://...` bị từ chối.
  - Render gửi giao thức thật qua header `X-Forwarded-Proto`, nhưng BE chưa được bật để đọc header này.
- **Cách sửa:** thêm `AddProxyForwardedHeaders()` (tin `X-Forwarded-Proto` và `X-Forwarded-For`) và `app.UseForwardedHeaders()` ở đầu chuỗi middleware.
- **Xác nhận:** sau khi deploy bản mới, đăng nhập Google hoàn tất.
- **Cách khác không cần code:** đặt biến `ASPNETCORE_FORWARDEDHEADERS_ENABLED=true` trên Render. Code đã tự xử lý nên không cần biến này.

## 4. Các nghi vấn và kết luận

| # | Nghi vấn | Kết luận |
| --- | --- | --- |
| 1 | BE không ghi được thư mục khóa Data Protection trong container | **Đúng.** Là nguyên nhân của lỗi 500 (xác nhận gián tiếp: hết lỗi sau khi sửa `Dockerfile`). |
| 2 | Redirect URI bị gửi dạng `http://` do BE không đọc header của proxy | **Đúng.** Là nguyên nhân của `redirect_uri_mismatch` (xác nhận gián tiếp: đăng nhập chạy sau khi sửa). |
| 3 | Thay đổi gần đây của mình (đọc form theo culture invariant, mã nghiệp vụ, email) làm hỏng luồng Google | **Sai.** Luồng Google đi qua middleware OAuth và cookie, không đi qua phần model binding đã sửa. |
| 4 | Redis không kết nối được | **Loại trừ.** Bước `complete` và `exchange` đều dùng Redis, đăng nhập thành công nghĩa là Redis hoạt động. |
| 5 | `Cors__FrontendUrl` sai | **Loại trừ.** BE chuyển về đúng FE sau khi đăng nhập xong. |
| 6 | Chế độ Testing của OAuth consent screen chặn người dùng | **Loại trừ** cho lần này (đã qua bước Google). Vẫn là một nguyên nhân khả dĩ nếu có tài khoản khác bị chặn. |
| 7 | Gmail đang dùng đã thuộc tài khoản **nhân viên**, nên bị `403 FORBIDDEN` | **Đúng về hành vi**, nhưng không phải nguyên nhân hai lỗi trên. Gmail của 5 nhân viên trong seed (`diechahien@`, `huyvog6226@`, `hoanguyen91011@`, `duongngo2209@`, `quocbao.nguyen16102006@`) không đăng nhập Google được. |
| 8 | FE gọi nhầm BE (không phải BE có cấu hình Google) | **Loại trừ** cho lần này. Cần nhớ khi đổi môi trường. |

## 5. Thay đổi trong code

- `Dockerfile`: tạo `/app/.keys` và giao quyền cho `$APP_UID` trước khi chuyển sang người dùng thường.
- `Pegaxus.API/Extensions/ServiceCollectionExtensions.cs`: thêm `AddProxyForwardedHeaders()` (`X-Forwarded-For` và `X-Forwarded-Proto`, bỏ danh sách proxy được tin vì Render là đường vào duy nhất).
- `Pegaxus.API/Program.cs`: gọi `AddProxyForwardedHeaders()` và `app.UseForwardedHeaders()` ngay trước Swagger và các middleware khác.
- `Pegaxus.Service.Test/Common/ForwardedHeadersTests.cs`: 2 test (có `X-Forwarded-Proto: https` thì BE thấy `https`; không có thì giữ `http`).

## 6. Chẩn đoán nhanh theo triệu chứng

| Triệu chứng | Nguyên nhân thường gặp | Cách kiểm |
| --- | --- | --- |
| JSON `500 SYSTEM_ERROR` ngay tại `/auth/google/login` | BE không ghi được khóa Data Protection (`/app/.keys`), hoặc scheme Google chưa đăng ký | Log Render: tìm `Unhandled exception for GET /api/v1/auth/google/login` (BE ghi stack trace) |
| JSON `503 GOOGLE_NOT_CONFIGURED` | Thiếu `Google__ClientId` hoặc `Google__ClientSecret` | Biến môi trường trên Render |
| Trang Google "Lỗi 400: `redirect_uri_mismatch`" | `redirect_uri` BE gửi không trùng URI đã đăng ký (thường là `http` so với `https`, hoặc thiếu host của môi trường đó) | Bấm "thông tin chi tiết về lỗi" trên trang lỗi để xem `redirect_uri`; so với danh sách trong Google Cloud |
| Trang Google "Access blocked" | OAuth consent screen ở chế độ Testing, tài khoản chưa là test user | Google Cloud → Audience |
| Về FE kèm `?error=GOOGLE_AUTHENTICATION_FAILED` | Lỗi từ Google hoặc state/cookie không hợp lệ (cookie bị chặn, deploy giữa chừng) | Log Render: `Google OAuth failed ... Error=...` |
| Về FE kèm `?error=FORBIDDEN` | Gmail thuộc tài khoản nhân viên, hoặc tài khoản khách bị khóa | Thử bằng Gmail khác. FE chưa có thông báo riêng cho mã này nên hiện câu chung. |
| Về FE rồi báo mã không hợp lệ (`GOOGLE_LOGIN_CODE_INVALID`) | Mã `gl_...` hết hạn (quá 1 phút) hoặc Redis lỗi | Log Render, kiểm `ConnectionStrings__Redis` |
| Đăng nhập xong nhưng vào FE bị 401/CORS | `Cors__FrontendUrl` sai (có đường dẫn, sai domain, hoặc `http`) | Giá trị biến trên Render so với địa chỉ thật của FE |

## 7. Quy tắc và lưu ý

- **Khóa Data Protection mất khi deploy.** Đĩa của Render là tạm, mỗi lần deploy khóa mới được tạo lại. Hệ quả chỉ là các phiên Google đang dở lúc đó bị hỏng, không ảnh hưởng đăng nhập bằng email. Muốn giữ khóa giữa các lần deploy cần lưu khóa ở nơi bền (ví dụ DB hoặc ổ đĩa gắn ngoài), việc này chưa làm.
- **`UseForwardedHeaders` tin mọi proxy.** Chấp nhận được vì Render là đường vào duy nhất. Nếu BE từng được mở trực tiếp ra Internet không qua proxy thì cần giới hạn lại danh sách proxy.
- **Hai môi trường BE (`pegaxus-be`, `pegaxus-be-dev`):** cả hai cần đủ bản code mới và đủ biến Google. Google Cloud đã có redirect URI của cả hai.
- **Thay đổi trong Google Cloud:** cần 5 phút đến vài giờ để có hiệu lực.
- **Đề xuất cho FE (chưa làm):** thêm thông báo riêng cho `FORBIDDEN` trong `GoogleCallbackPage` (ví dụ "Email này thuộc tài khoản nhân viên, không đăng nhập bằng Google được"), để người dùng không gặp câu chung.
