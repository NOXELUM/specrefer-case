# Danh Mục Quy Tắc Nghiệp Vụ (Business Rules)
## Cross-Border Racehorse Transport System (swp391-cross-border-racehorse-transport-system)

---

## 🔐 1. Nhóm Quy Tắc Quản Lý Tài Khoản & Xác Thực (Account & Authentication)

### BR-001: Đăng ký & Đăng nhập Khách hàng (Google OAuth & Email/Password + OTP) & Định danh CUS-CODE
* **Mô tả:** Khách hàng (Customer) thực hiện đăng ký và đăng nhập hệ thống thông qua tài khoản Google (`Google OAuth 2.0`) hoặc biểu mẫu Email/Mật khẩu kèm xác thực OTP 6 số qua Email, hệ thống cấp mã định danh `CUS-XXXX-XXX`.
* **Chi tiết:** 
  * **Đăng ký/Đăng nhập qua Email & Mật khẩu (`UC-01` Main Flow, `UC-02`):** Khách hàng nhập họ tên, email, mật khẩu, SĐT, địa chỉ, quốc gia (`EU + GB`); hệ thống gửi mã **OTP 6 số** (lưu Redis TTL 5 phút, tối đa 5 lần thử, cooldown 60s) để xác thực `email_verified_at` trước khi kích hoạt quyền đăng nhập.
  * **Đăng ký/Đăng nhập nhanh qua Google OAuth 2.0 (`UC-01` ALT-01, `UC-02`):** Khách hàng chọn "Continue with Google" để ủy quyền đăng nhập; hệ thống trích xuất `Email`, `Full Name`, `Avatar` từ Google Profile (`email_verified_at` gán tự động).
  * **Bảo mật liên kết Google OAuth với tài khoản chưa xác thực (Account Takeover Guard):** Nếu Email từ Google khớp với một tài khoản Email/Mật khẩu **chưa xác thực** (`email_verified_at == null`), hệ thống bắt buộc ghi đè `password_hash` sang giá trị ngẫu nhiên an toàn, thu hồi toàn bộ `RefreshToken` cũ, lưu Google `subject` và đánh dấu `email_verified_at` trước khi cấp token.

### BR-002: Cấp phát Tài khoản Nhân sự Nội bộ & Mã Nhân viên EMP-CODE
* **Mô tả:** Nhân sự nội bộ không tự đăng ký tài khoản trên hệ thống, được Logistics Manager (`LOGISTICS_MANAGER`) cấp phát tài khoản (`UC-05-b`) kèm mã định danh nhân viên bất biến `EMP-XXXX-XXX`.
* **Chi tiết:** 
  * Các vai trò bao gồm `LOGISTICS_MANAGER`, `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT` bắt buộc phải được Quản lý Điều hành Logistics (`LOGISTICS_MANAGER`) cấp phát tài khoản trực tiếp trên bảng quản trị (không dùng chung vai trò khác; truy cập từ Employee khác bị trả `403 FORBIDDEN`).
  * **Quy chuẩn Mã Nhân viên (`EMP-CODE`):** Tất cả nhân sự nội bộ được cấp một mã nhân viên duy nhất theo định dạng `EMP-XXXX-XXX` (ví dụ: `EMP-2026-102`), không thể chỉnh sửa sau khi tạo.

### BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
* **Mô tả:** Mỗi người dùng sau khi đăng nhập được phân quyền truy cập chức năng chính xác theo vai trò (`Role`).
* **Chi tiết:** Hệ thống mã hóa thông tin vai trò trong JWT Access Token và điều hướng tự động đến workspace tương ứng của vai trò đó.

### BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
* **Mô tả:** Hệ thống vận hành duy nhất trên nền tảng Web đáp ứng (Responsive Web Application).
* **Chi tiết:** Hệ thống chạy trên trình duyệt web của các thiết bị (Desktop, Laptop, Tablet, Mobile). Không phát triển ứng dụng di động riêng (Native / Hybrid Mobile App).

### BR-005: Quy định Giới hạn Địa lý (27 Nước EU + UK) & Ngôn ngữ Hệ thống
* **Mô tả:** Hệ thống chỉ phục vụ các dịch vụ vận chuyển trong khu vực Liên minh Châu Âu & Vương quốc Anh (`27 EU + GB`) và hiển thị duy nhất ngôn ngữ Tiếng Anh.
* **Chi tiết:** 
  * Tất cả nhãn giao diện, thông báo phản hồi API và dữ liệu quốc gia hiển thị bằng Tiếng Anh (`English`).
  * Danh sách quốc gia được thống nhất theo chuẩn mã **ISO 3166-1 alpha-2**, bao gồm **27 quốc gia thành viên EU + Vương quốc Anh (`GB`)**: `AT, BE, BG, HR, CY, CZ, DK, EE, FI, FR, DE, GR, HU, IE, IT, LV, LT, LU, MT, NL, PL, PT, RO, SK, SI, ES, SE, GB`.

### BR-006: Quy định Khóa Tài khoản Tạm thời khi Đăng nhập Sai
* **Mô tả:** Hệ thống tự động khóa tài khoản tạm thời khi phát hiện hành vi nhập sai mật khẩu liên tiếp.
* **Chi tiết:** Nếu người dùng nhập sai mật khẩu quá 5 lần liên tiếp, hệ thống sẽ tạm thời khóa khả năng đăng nhập của tài khoản trong 15 phút để ngăn ngừa tấn công dò mật khẩu (Brute-force). Sau 15 phút, tài khoản sẽ tự động được mở khóa.

### BR-007: Quy định Thông báo Lỗi Bảo mật khi Đăng nhập Không Thành công
* **Mô tả:** Ẩn chi tiết nguyên nhân thất bại khi đăng nhập sai để bảo mật danh tính người dùng.
* **Chi tiết:** Khi đăng nhập không thành công do sai Email hoặc Mật khẩu, hệ thống chỉ hiển thị thông báo lỗi chung (`Invalid email or password. Please try again.`), không thông báo cụ thể Email hay Mật khẩu bị sai để tránh bị dò quét tài khoản.

### BR-008: Quy định Kiểm tra Trạng thái Tài khoản khi Đăng nhập
* **Mô tả:** Chỉ cho phép các tài khoản ở trạng thái hoạt động đăng nhập thành công.
* **Chi tiết:** Hệ thống từ chối cấp phiên làm việc cho các tài khoản chưa xác thực Email (`email_verified_at == null`), bị vô hiệu hóa (`INACTIVE`), bị xóa mềm (`SUSPENDED` / `is_deleted = true`) hoặc nhân viên có `Employee.is_active = false`.

### BR-009: Quy định Khôi phục Mật khẩu qua OTP 6 Số trên Redis
* **Mô tả:** Quy định an toàn cho tính năng quên và khôi phục mật khẩu (`UC-03`).
* **Chi tiết:** 
  * Khôi phục mật khẩu chỉ được thực hiện qua Email giao dịch bằng **mã OTP 6 chữ số lưu trong Redis** (không qua SMS/điện thoại).
  * Mã OTP có hiệu lực tối đa **5 phút (300 giây)**, chỉ dùng 1 lần, bị hủy ngay nếu nhập sai quá **5 lần**, và có cooldown gửi lại **60 giây** (BR-010).
  * Khi mật khẩu mới được cập nhật thành công, toàn bộ các `RefreshToken` hiện tại của tài khoản trên mọi thiết bị sẽ bị thu hồi tự động.

### BR-010: Quy định Giới hạn Tần suất Yêu cầu OTP (Rate Limiting)
* **Mô tả:** Giới hạn tần suất gửi yêu cầu OTP để chống spam.
* **Chi tiết:** Hệ thống yêu cầu thời gian chờ tối thiểu **60 giây** (`otp-cooldown`) giữa các lần nhấn gửi lại mã OTP (`EMAIL_VERIFICATION`, `EMAIL_CHANGE`, `PASSWORD_RESET`).

### BR-011: Quy định Tiêu chuẩn Mật khẩu & Xác thực Mật khẩu Hiện tại
* **Mô tả:** Ràng buộc an toàn khi người dùng chủ động thay đổi mật khẩu.
* **Chi tiết:** 
  * Bắt buộc người dùng nhập đúng Mật khẩu hiện tại trước khi thiết lập mật khẩu mới (nhập sai trả `400 CURRENT_PASSWORD_INCORRECT`, không trả `401`).
  * Mật khẩu mới phải đáp ứng tiêu chuẩn độ an toàn (tối thiểu 8 ký tự, có chữ hoa, chữ thường, chữ số, ký tự đặc biệt) và phải khác Mật khẩu hiện tại.

### BR-012: Quy định Bảo vệ Trường Định danh Hồ sơ (Read-only Profile Fields)
* **Mô tả:** Bảo vệ tính toàn vẹn của dữ liệu định danh hệ thống trong hồ sơ người dùng.
* **Chi tiết:** Vai trò (`Role`), loại tài khoản (`AccountType`), và mã nhân viên (`EmployeeCode`) trong hồ sơ cá nhân (`UC-05-a`) hiển thị ở chế độ chỉ đọc (`Read-only`), không cho phép người dùng tự thay đổi từ trang thông tin cá nhân. Riêng địa chỉ **Email** được phép cập nhật thông qua quy trình xác thực OTP 6 số tới Email mới (`BR-083`).

### BR-013: Quy định Định dạng & Dung lượng Ảnh đại diện (Avatar Image Policy)
* **Mô tả:** Ràng buộc tệp tin ảnh đại diện tải lên hệ thống.
* **Chi tiết:** Ảnh đại diện (`Avatar`) chỉ chấp nhận định dạng `.jpg`, `.jpeg`, hoặc `.png` với dung lượng tệp tối đa 10MB. Hệ thống kiểm tra cả đuôi tệp và định dạng MIME type phía server trước khi lưu trữ.

### BR-014: Quy định An toàn Đăng xuất & Thu hồi Phiên Làm việc (Session Invalidation & Client Wipe)
* **Mô tả:** Ràng buộc thu hồi và xóa thông tin phiên làm việc khi người dùng đăng xuất.
* **Chi tiết:** Khi đăng xuất, hệ thống bắt buộc phải thu hồi mã phiên làm việc phía Server và xóa toàn bộ thông tin phiên lưu trữ phía Client (Cookies / Storage). Trong trường hợp ngắt kết nối mạng (Offline Logout), phía Client vẫn phải chủ động xóa sạch mã phiên trên thiết bị để đảm bảo an toàn.

### BR-015: Quy định Chống Truy cập lại sau Đăng xuất (Prevent Back-Button Access)
* **Mô tả:** Vô hiệu hóa khả năng xem lại các trang nội bộ qua lịch sử trình duyệt sau khi đăng xuất.
* **Chi tiết:** Sau khi đăng xuất thành công, hệ thống vô hiệu hóa bộ nhớ đệm (`Cache-Control: no-store`) đối với các trang nội bộ. Nếu người dùng nhấn nút Back trên trình duyệt, hệ thống từ chối tải dữ liệu cũ và giữ người dùng ở lại trang Đăng nhập.

---


---

## 🚚 2. Nhóm Quy Tắc Quản Lý Yêu Cầu Vận Chuyển (Transport Request Management)

### BR-016: Quy định Mã Định danh, Sinh Mã Tự động & Chuẩn Hóa Trạng thái Booking (Booking, Transport Plan, Code Policy & Status Lifecycle)
* **Mô tả:** Quy định về quy chuẩn sinh mã Booking, Transport Plan, mã Khách hàng, mã Nhân viên, và danh mục 4 trạng thái chuẩn hóa của Booking theo chuẩn CSDL V9 (`booking_status`).
* **Chi tiết:** 
  * **Quy chuẩn mã Booking:** Sử dụng prefix `REQ-YYYYMMDD-XXXX` (Ví dụ: `REQ-20260925-4821`).
  * **Quy chuẩn mã Transport Plan:** Sử dụng prefix `TP-YYYYMMDD-XXXX` (Ví dụ: `TP-20260925-1042`).
  * **Quy chuẩn mã Khách hàng (CUS Code):** Thống nhất định dạng `CUS-XXXX-XXX` (Ví dụ: `CUS-2026-892`).
  * **Quy chuẩn mã Nhân viên (EMP Code):** Thống nhất định dạng `EMP-XXXX-XXX` (Ví dụ: `EMP-2026-102`).
  * **Thuật toán sinh mã ngẫu nhiên:** Hệ thống tự động sinh 4 chữ số ngẫu nhiên (`XXXX` từ 0000 đến 9999) bằng `RandomNumberGenerator` kết hợp kiểm tra tính duy nhất trong CSDL (Retry loop tối đa 20 lần trước khi báo lỗi).
  * **Tham chiếu Backend Implementation (`GenerateCodeAsync`):**
    ```csharp
    private static async Task<string> GenerateCodeAsync(string prefix, Func<string, Task<bool>> exists)
    {
        var date = DateTime.UtcNow.ToString("yyyyMMdd");
        for (var attempt = 0; attempt < 20; attempt++)
        {
            var code = $"{prefix}-{date}-{RandomNumberGenerator.GetInt32(10_000):D4}";
            if (!await exists(code)) return code;
        }
        throw new InvalidOperationException($"Unable to generate a unique {prefix} code");
    }
    ```
  * **Danh mục Trạng thái Booking Chuẩn hóa (DB V9 `booking_status`):**
    * Bảng `Booking` trong CSDL V9 chỉ chấp nhận duy nhất 4 giá trị trạng thái: `Enum booking_status { PENDING, APPROVED, REJECTED, CANCELLED }`.
    * **Không tồn tại trạng thái `DRAFT` trong CSDL:** Khi người dùng mở form tạo mới và đang nhập liệu, đây là trạng thái tạm thời trên giao diện Client (unsubmitted form state). Đơn hàng chỉ được ghi vào CSDL khi khách hàng nhấn Gửi yêu cầu ("Submit Booking"), lúc đó bản ghi `Booking` được tạo trực tiếp với `status = PENDING`.
    * **Không tồn tại trạng thái `COMPLETED` trên Booking:** Trạng thái hoàn tất chuyến đi được quản lý độc lập tại thực thể Chuyến vận chuyển (`Transport.status = COMPLETED`), trong khi `Booking.status` vẫn giữ nguyên là `APPROVED`.
  * **Chỉnh sửa khi Chờ duyệt (`PENDING`):** Khi đơn hàng đang ở trạng thái `PENDING`, khách hàng thực hiện chỉnh sửa thì đơn hàng **tiếp tục giữ nguyên trạng thái `PENDING`**, hệ thống cập nhật trực tiếp dữ liệu và mốc thời gian `updated_at` trong bảng `Booking` (không sinh bản ghi chuyển trạng thái trong `BookingStatusHistory` do không thay đổi status, tuân thủ DB V9 `booking_history_type`).

### BR-017: Quy định Thời gian Khởi hành Mong muốn Tối thiểu (Lead Time)
* **Mô tả:** Giới hạn thời gian đăng ký trước tối thiểu từ lúc khởi tạo yêu cầu đến thời điểm khởi hành dự kiến.
* **Chi tiết:** 
  * **Vận chuyển Quốc nội (Domestic Transport - cùng 1 quốc gia):** Khách hàng phải đăng ký trước tối thiểu **3 tuần (21 ngày)** so với thời gian khởi hành dự kiến.
  * **Vận chuyển Qua các nước khác / Quốc tế (International / Cross-Border Transport):** Khách hàng phải đăng ký trước tối thiểu **2 tháng (60 ngày)** so với thời gian khởi hành dự kiến.
  * Quy định này nhằm đảm bảo đội ngũ logistics có đủ thời gian chuẩn bị hồ sơ kiểm dịch động vật, xét nghiệm y tế, cấp sổ ATA Carnet, thông báo cửa khẩu BCP và sắp xếp phương tiện vận chuyển.

### BR-018: Quy định Địa điểm Khởi hành, Điểm đến & Tọa độ Bản đồ (Geoapify Map Coordinates)
* **Mô tả:** Ràng buộc địa lý và lưu trữ tọa độ kinh vĩ độ đối với tuyến đường vận chuyển.
* **Chi tiết:** 
  * Địa chỉ điểm đi (`Pickup Address`) và địa chỉ điểm đến (`Destination Address`) không được trùng lặp và bắt buộc phải nằm trong phạm vi địa lý khu vực Châu Âu (tuân thủ BR-005).
  * **Tọa độ địa lý chính xác (Geoapify Map Picker):** Khi khách hàng chọn hoặc tìm kiếm địa điểm trên bản đồ tích hợp Geoapify, hệ thống tự động trích xuất và lưu trữ 4 trường tọa độ:
    * `origin_latitude`, `origin_longitude` (`decimal(10,4)`): Tọa độ điểm đón ngựa.
    * `destination_latitude`, `destination_longitude` (`decimal(10,4)`): Tọa độ điểm giao ngựa.
  * Các tọa độ này được dùng làm cơ sở dữ liệu địa lý cho việc gợi ý lộ trình, trạm dừng và geofencing sau này.

### BR-019: Quy định Định danh & Cấu trúc Mã Passport & Microchip Ngựa đua
* **Mô tả:** Ràng buộc định dạng và cấu trúc dữ liệu cho Passport Number và Microchip Number của ngựa đua.
* **Chi tiết:** 
  * Mỗi con ngựa đua tham gia chuyến vận chuyển bắt buộc phải có thông tin Passport Number (`PassportNumber`) và Microchip Number (`MicrochipNumber`). Tên ngựa không bắt buộc duy nhất.
  * **Cấu trúc Mã Passport (Horse Passport Number - 15 ký tự):**
    * `3 digits`: Mã quốc gia dạng số theo chuẩn ISO 3166 (numeric ISO 3166 country code).
    * `3 alphanumeric characters`: Mã cơ sở dữ liệu / tổ chức cấp sổ (database / organization code).
    * `9 digits`: Mã định danh cá thể 9 chữ số (9-digit individual identification number).
    * *Ví dụ:* `826ABC123456789`.
  * **Cấu trúc Mã Microchip (Microchip Number - 15 chữ số):**
    * `3 digits`: Mã quốc gia 3 chữ số tương thích ISO 3166 (3-digit ISO-3166-compatible country code).
    * `12 digits`: Mã động vật cá thể 12 chữ số (12-digit numeric individual animal code).
    * *Ví dụ:* `826123456789012`.
  * **Ràng buộc duy nhất & Bất biến khi đang có Booking hoạt động:** `PassportNumber` và `MicrochipNumber` là bắt buộc khi tạo ngựa, phải duy nhất trên toàn hệ thống (chỉ xét các bản ghi chưa xóa mềm `is_deleted = false`) và trong cùng một yêu cầu vận chuyển; hai trường này là **Read-only** khi chỉnh sửa. Để bảo toàn tính nhất quán với hồ sơ đang thẩm định/pháp lý, hệ thống **chặn cả thao tác chỉnh sửa (`PUT`) lẫn xóa mềm (`DELETE`)** khi con ngựa đang thuộc bất kỳ `Booking` nào ở trạng thái `PENDING` hoặc `APPROVED` (`409 HORSE_IN_ACTIVE_BOOKING`).

### BR-020: Quy định Chỉnh sửa Yêu cầu Vận chuyển Chờ duyệt & Xử lý sau Phê duyệt
* **Mô tả:** Điều kiện và cơ chế xử lý khi khách hàng thực hiện chỉnh sửa đơn hàng ở trạng thái `PENDING` (bảo toàn `PENDING`, cập nhật trực tiếp DB kèm khóa lạc quan `lastUpdatedAt`), cảnh báo real-time cho LM, và quy tắc không hoàn nguyên sang `DRAFT` sau khi đơn đã duyệt.
* **Chi tiết:** 
  * **Chỉnh sửa khi Đơn đang Chờ duyệt (`PENDING`):**
    * Khách hàng được quyền chỉnh sửa thông tin đơn hàng (địa điểm, tọa độ bản đồ `decimal(10,4)`, ngày khởi hành/đến mong muốn `YYYY-MM-DD`, thêm/bớt ngựa tối đa 9 con, ghi chú đặc biệt) thông qua `PATCH /bookings/{bookingId}` và `POST/PATCH/DELETE /bookings/{bookingId}/horses`.
    * **Bảo toàn trạng thái `PENDING`:** Việc chỉnh sửa **giữ nguyên trạng thái `PENDING`** (tuyệt đối không tồn tại trạng thái `DRAFT` trên `Booking`). Đơn hàng vẫn hiển thị trên danh sách của Quản lý Logistics (`LOGISTICS_MANAGER`).
    * **Cập nhật Bảng Booking Trực tiếp (DB In-Place Update):** Hệ thống cập nhật trực tiếp dữ liệu mới vào bảng `Booking`, kiểm tra khóa lạc quan `lastUpdatedAt` (`409 BOOKING_MODIFIED` nếu đã bị thay đổi trước đó) và ghi nhận mốc `updated_at = UTC NOW`. Không ghi thêm bản ghi vào `BookingStatusHistory` do trạng thái không thay đổi (bảng `BookingStatusHistory` chỉ ghi nhận chuyển trạng thái qua `booking_history_type` gồm `{ SUBMIT, APPROVE, REJECT, CANCEL }`).
  * **Cảnh báo Real-time cho LM (`Booking updated by customer`):** 
    * Nếu Quản lý Logistics (`LM`) đang mở xem màn hình chi tiết của booking đó đúng vào thời điểm khách hàng lưu chỉnh sửa, hệ thống sẽ tự động hiển thị thông báo/toast cập nhật thời gian thực qua WebSocket/SSE: *"Booking updated by customer. Please review the updated details."*
    * Đảm bảo LM nắm bắt ngay các thông tin vừa thay đổi mà không cần tải lại trang.
  * **Xử lý sau khi Đơn hàng đã Phê duyệt (`APPROVED`):**
    * Khi đơn hàng đã chuyển sang trạng thái "Đã duyệt" (`APPROVED`), khách hàng **KHÔNG ĐƯỢC** tự ý chỉnh sửa hoặc hủy trực tiếp trên giao diện hệ thống, và hệ thống **không hỗ trợ thao tác mở khóa/hoàn nguyên Booking về `DRAFT`**.
    * Nếu có thay đổi bắt buộc trước khi xe khởi hành (`IN_TRANSIT`), khách hàng phải liên hệ bộ phận Chăm sóc khách hàng (CS) / Logistics Manager để xử lý hủy chuyến theo đàm phán (`UC-10 ALT-02`, `PATCH /bookings/{bookingId}/negotiated-status` với `status = CANCELLED`, áp dụng Cascade Cancellation BR-078), sau đó tạo yêu cầu đặt chuyến mới.

### BR-021: Quy định Hủy Yêu cầu Vận chuyển từ Khách hàng
* **Mô tả:** Ràng buộc khi khách hàng chủ động hủy yêu cầu vận chuyển.
* **Chi tiết:** 
  * Khách hàng chỉ được phép gửi yêu cầu hủy đối với các đơn hàng ở trạng thái `PENDING`.
  * Khi nhấn hủy trên giao diện, hệ thống mở hộp thoại yêu cầu khách hàng nhập lý do hủy (`cancellation_reason`) với độ dài tối thiểu 10 ký tự và xác nhận.
  * Sau khi xác nhận gửi hủy, đơn hàng chuyển thẳng từ `PENDING` sang trạng thái `CANCELLED` (trạng thái kết thúc luồng, không thể khôi phục), đồng thời hệ thống ghi nhận một bản ghi vào `BookingStatusHistory` với `type = CANCEL`, `previous_status = PENDING`, `new_status = CANCELLED`, lưu mốc thời gian `cancelled_at` và `cancellation_reason` vào bảng `Booking`.
  * Đối với đơn hàng đã được phê duyệt (`APPROVED`), khách hàng không được hủy trực tiếp mà phải liên hệ Chăm sóc khách hàng (CS) để thương lượng giải quyết (tuân thủ BR-020).

### BR-022: Quy định Phê duyệt Yêu cầu Vận chuyển
* **Mô tả:** Điều kiện và phân quyền phê duyệt đơn vận chuyển.
* **Chi tiết:** 
  * Chỉ người dùng có vai trò Quản lý Điều hành Logistics (`LOGISTICS_MANAGER`) mới có quyền phê duyệt đơn hàng.
  * Đơn hàng chỉ đủ điều kiện phê duyệt khi đang ở trạng thái `PENDING` và có từ **1 đến 9 con ngựa đua** trong danh sách (`1 <= total_racehorses <= 9`).
  * Khi phê duyệt thành công (`POST /bookings/{bookingId}/approve`), đơn hàng chuyển sang trạng thái `APPROVED` và hệ thống tự động tạo duy nhất thực thể `Transport` ở trạng thái `CREATED` (`TR-YYYYMMDD-XXXX`); sau đó LM lập `TransportPlan` (`UC-34`), khách hàng thanh toán cọc `DEPOSIT` (`PAID`) để mở phân công Đợt 1 cho Flow 2 & Flow 3 (tuân thủ BR-044 & BR-052).

### BR-023: Quy định Từ chối Yêu cầu Vận chuyển
* **Mô tả:** Điều kiện và thủ tục từ chối tiếp nhận đơn vận chuyển.
* **Chi tiết:** 
  * Chỉ Quản lý Điều hành Logistics (`LOGISTICS_MANAGER`) mới có quyền từ chối đơn hàng ở trạng thái `PENDING`.
  * Bắt buộc người phê duyệt phải nhập hoặc lựa chọn lý do từ chối (`Rejection Reason`) với độ dài tối thiểu 10 ký tự.
  * Đơn hàng bị từ chối chuyển sang trạng thái `REJECTED`, hệ thống tự động gửi thông báo kèm lý do cho Khách hàng.

### BR-024: Quy định Phân quyền Truy cập & Cách ly Dữ liệu Yêu cầu (Data Isolation)
* **Mô tả:** Đảm bảo an toàn và bảo mật dữ liệu đơn hàng giữa các khách hàng.
* **Chi tiết:** 
  * Khách hàng (`CUSTOMER`) chỉ có quyền truy xuất danh sách, chi tiết, lịch sử của các yêu cầu (`Booking`) và danh sách ngựa (`Horse`) do chính tài khoản đó sở hữu (`created_by = Current Customer ID` / `Horse.customer_id`). Hệ thống chặn mọi hành vi truy cập chéo dữ liệu giữa các khách hàng ở cả tầng Giao diện và API Backend, trả về **HTTP `404 Not Found` (`BOOKING_NOT_FOUND` / `HORSE_NOT_FOUND`)** để không làm lộ sự tồn tại của mã/ID thuộc khách hàng khác (`Flow 1 R14`).
  * Quản lý Điều hành Logistics (`LOGISTICS_MANAGER`) được xem và xử lý toàn bộ các yêu cầu vận chuyển trên hệ thống; `TRANSPORT_SPECIALIST` và `FLEET_ROUTE_COORDINATOR` xem các đơn `APPROVED` được phân công qua Flow 3 (`UC-32`).

### BR-025: Quy định Nhật ký Lịch sử Trạng thái & Tính Bất biến (Immutable BookingStatusHistory Policy)
* **Mô tả:** Quy định ghi vết và bảo toàn lịch sử chuyển trạng thái đơn hàng vào bảng `BookingStatusHistory` theo chuẩn DB V9.
* **Chi tiết:** 
  * Bảng `BookingStatusHistory` trong CSDL V9 chuyên trách ghi nhận các chuyển dịch trạng thái của đơn hàng (`previous_status` $\rightarrow$ `new_status`) với hành động nghiệp vụ chuẩn hóa `Enum booking_history_type { SUBMIT, APPROVE, REJECT, CANCEL }`.
  * Các chuyển dịch trạng thái hợp lệ trên hệ thống:
    * Khởi tạo đơn hàng: `previous_status = null` $\rightarrow$ `new_status = PENDING` (`type = SUBMIT`).
    * Phê duyệt đơn hàng: `previous_status = PENDING` $\rightarrow$ `new_status = APPROVED` (`type = APPROVE`).
    * Từ chối đơn hàng: `previous_status = PENDING` $\rightarrow$ `new_status = REJECTED` (`type = REJECT`).
    * Hủy đơn hàng: `previous_status = PENDING` (hoặc `APPROVED`) $\rightarrow$ `new_status = CANCELLED` (`type = CANCEL`).
  * Mỗi bản ghi lưu trữ: `booking_status_history_id`, `booking_id`, `type`, `previous_status`, `new_status`, `changed_by_account_id`, `reason` và `changed_at` (UTC).
  * Nhật ký lịch sử trạng thái có tính chất bất biến (`Immutable`), không một tài khoản hay giao diện nào có quyền chỉnh sửa hoặc xóa các bản ghi lịch sử này.

### BR-030: Yêu cầu tạo trước thời gian khởi hành tối thiểu (Lead Time Policy)
* **Mô tả:** Quy định cụ thể thời gian khởi tạo đơn vận chuyển tối thiểu trước khởi hành.
* **Chi tiết:**
  * **Vận chuyển Nội địa (Domestic Transport - cùng 1 quốc gia):** Đăng ký trước tối thiểu **3 tuần (21 ngày)** so với thời gian khởi hành mong muốn.
  * **Vận chuyển Quốc tế / Xuyên biên giới (Cross-Border Transport):** Đăng ký trước tối thiểu **2 tháng (60 ngày)** so với thời gian khởi hành mong muốn để thực hiện xét nghiệm y tế, cấp sổ ATA Carnet và nộp thông báo cửa khẩu BCP.

### BR-BOOKING-02: Giới hạn Số lượng Ngựa mỗi Booking & Sức chứa Phương tiện (Capacity Constraint)
* Mỗi yêu cầu vận chuyển (`Booking`) được phép đăng ký từ **1 đến 9 cá thể ngựa** (phê duyệt yêu cầu tối thiểu 1 ngựa, tối đa 9 ngựa để khớp với giới hạn sức chứa xe chuyên dụng cao nhất Tier L 7–9 ngựa; phân cấp báo giá Tier S: 1–3 ngựa, Tier M: 4–6 ngựa, Tier L: 7–9 ngựa). Một xe tải chuyên dụng (`Horse Truck`) có cấu hình sức chứa khai báo trong đội xe từ 2 đến 9 cá thể ngựa.
* Tuyệt đối không xếp chung ngựa đực giống (Stallions) cạnh ngựa cái (Mares) mà không có vách ngăn kiên cố cách ly tối thiểu 1 ô chuồng trống hoặc chuồng ngăn cách âm.

### BR-031: Điều kiện chỉnh sửa/hủy yêu cầu bởi khách hàng
* **Chi tiết:**
  * Khi đơn hàng đang ở trạng thái `PENDING`, khách hàng thực hiện chỉnh sửa thông tin hoặc danh sách ngựa (tối đa 9 con) thì đơn hàng **vẫn giữ nguyên trạng thái `PENDING`**, hệ thống cập nhật dữ liệu và `updated_at` trực tiếp trong bảng `Booking` mà không thay đổi trạng thái (tuân thủ BR-016 & BR-020).
  * Khi đơn hàng ở trạng thái `PENDING`, nếu khách hàng bấm Hủy (`Cancel`), hệ thống yêu cầu nhập lý do hủy ($\ge 10$ ký tự) và chuyển thẳng sang trạng thái `CANCELLED` (tuân thủ BR-021).
  * Khi đơn hàng đã chuyển sang trạng thái `APPROVED`, khách hàng không thể tự sửa/hủy trực tiếp mà phải liên hệ bộ phận Chăm sóc khách hàng (CS) / Logistics Manager để xử lý hủy theo đàm phán sang `CANCELLED` (UC-10 ALT-02, BR-078) trước khi xe lăn bánh (`IN_TRANSIT`), không mở khóa về `DRAFT`.

### BR-038: Quy định Xử lý Xung đột Đồng thời & Giao dịch khi Gửi Yêu cầu (Multi-Device Concurrency & Transaction Control)
* **Mô tả:** Ràng buộc xử lý kỹ thuật khi 1 tài khoản truy cập từ nhiều thiết bị và gửi thao tác/yêu cầu cùng một thời điểm.
* **Chi tiết:** 
  * Trường hợp 1 tài khoản đăng nhập trên 2 hoặc nhiều thiết bị và cùng gửi request (Tạo mới, `Edit`, `Cancel`, hoặc Thêm/Bớt danh sách ngựa) đồng thời trên cùng một booking:
  * Hệ thống bắt buộc phải xử lý bằng **Giao dịch Cơ sở dữ liệu (Database Transaction)** kết hợp khóa dữ liệu (Concurrency Locking).
  * Áp dụng nguyên tắc **Ưu tiên Theo Thứ tự Đến trước (First-Come, First-Served - FCFS)**: Request nào đến server hệ thống trước sẽ được cấp quyền khởi tạo transaction và cập nhật dữ liệu thành công.
  * Request đến sau sẽ bị từ chối hoặc nhận phản hồi cảnh báo dữ liệu đã bị thay đổi (`Data modified by another request. Please refresh.`), đảm bảo tuyệt đối tính toàn vẹn dữ liệu và loại bỏ race condition.


---

## 📜 3. Nhóm Quy Tắc Quản Lý Hồ Sơ Pháp Lý & Kiểm Dịch (Compliance & Quarantine Management)

### BR-032: Xử lý giấy tờ pháp lý & Kiểm tra hiệu lực (R21)
* Chuyên viên pháp lý (`TRANSPORT_SPECIALIST`) chịu trách nhiệm thẩm định tính hợp lệ pháp lý, mộc dấu, chữ ký và nội dung của giấy tờ do Khách hàng tải lên (`DocumentReview`).
* **Kiểm soát ngày hết hạn (R21):** Khi Khách hàng tạo mới, thay thế hoặc sửa metadata chứng từ (và khi TS duyệt), hệ thống **chặn cứng (`hard-block`)** nếu `expiryDate` đã hết hạn, sớm hơn ngày khởi hành dự kiến hoặc không đáp ứng `DossierRequirement.validUntil`; đồng thời hệ thống tự động đánh dấu chứng từ quá hạn thành `EXPIRED` qua batch job hàng ngày.

### BR-039: Quy định Nộp Nhiều Tài Liệu / Ảnh Rời trong Một Phiên Bản DocumentVersion (Multi-File Attachment Policy per DocumentVersion)
* **Mô tả:** Quy định về việc đính kèm nhiều tệp tin hoặc ảnh chụp trang rời rạc trong cùng một lần khởi tạo phiên bản tệp tin (`DocumentVersion`).
* **Context (Bối cảnh Nghiệp vụ - UC-21):** 
  * Khi hệ thống yêu cầu nộp một `DossierRequirement` (DR) trong bộ hồ sơ pháp lý (`ComplianceDossier`), Khách hàng (`Customer`) thực hiện nộp loại giấy tờ tương ứng (`ComplianceDocument` - CDoc).
  * Thực tế, một chứng từ pháp lý hoặc hồ sơ y tế (như Hộ chiếu ngựa `Horse Passport`, Giấy chứng nhận sức khỏe / kiểm dịch `Health Certificate`, Kết quả xét nghiệm Coggins test) thường gồm nhiều trang hoặc nhiều bức ảnh chụp góc/mặt rời rạc (ví dụ: trang thông tin phả hệ, trang tiêm phòng, trang mã vi mạch microchip).
* **Chi tiết Quy tắc Nghiệp vụ:**
  * **1. Cho phép Đính kèm Nhiều Tệp/Ảnh Rời trong 1 Version:** Khách hàng được phép đính kèm một hoặc nhiều tệp tin / hình ảnh trang rời rạc (định dạng hợp lệ `.pdf`, `.jpg`, `.jpeg`, `.png`) trong cùng 1 lần nộp để khởi tạo nên **1 phiên bản bản ghi tệp tin** (`DocumentVersion` - e.g. `v1`, `v2`).
  * **2. Gom nhóm Quản lý Tập trung:** Tất cả các tệp/ảnh đính kèm trong lần nộp đó được hệ thống tự động liên kết và gom nhóm thành các tập tin thành phần (attachment pages / file parts) thuộc về **duy nhất 1 bản ghi `DocumentVersion`** ứng với số hiệu phiên bản đó.
  * **3. Ràng buộc Kỹ thuật & Dung lượng:** 
    * Định dạng tệp tin chấp nhận: `.pdf`, `.jpg`, `.jpeg`, `.png`.
    * Dung lượng tối đa áp dụng cho mỗi tệp tin đính kèm là **$\le 10\text{MB}$**.
    * Hệ thống bắt buộc kiểm tra MIME type phía server và quét an toàn virus trước khi lưu trữ tệp lên Cloud Storage.
  * **4. Quản lý Phiên bản khi Nộp lại / Thay thế (Version Replacement):**
    * Khi giấy tờ bị từ chối thẩm định (`DocumentReview` kết quả `REJECTED`) hoặc phát sinh yêu cầu chỉnh sửa/bổ sung (`DocumentRequest`), Khách hàng thực hiện nộp lại toàn bộ bộ tệp/ảnh mới.
    * Thao tác này sẽ khởi tạo một bản ghi phiên bản mới (`DocumentVersion` `v2`, `v3`...), giữ nguyên toàn bộ các tệp đính kèm và kết quả thẩm định của `DocumentVersion` cũ trong kho lịch sử audit bất biến (`Immutable Audit Trail`).
  * **5. Thẩm định Tập trung bởi Chuyên viên (Transport Specialist Review):**
    * Chuyên viên Pháp lý (`Transport Specialist` - TS) khi thực hiện `DocumentReview` sẽ duyệt qua toàn bộ các trang/ảnh thành phần của `DocumentVersion` đó trên trình xem tài liệu (Document Viewer) trước khi đưa ra kết quả Đạt (`APPROVED`) hoặc Từ chối (`REJECTED`) (tuân thủ BR-032).

### BR-040: Quy định Điều Kiện Tăng Số Hiệu Phiên Bản DocumentVersion (DocumentVersion Version Increment & Edit-in-Place Policy)
* **Mô tả:** Quy định điều kiện kích hoạt tăng số hiệu phiên bản (`DocumentVersion` v1 $\rightarrow$ v2 $\rightarrow$ v3...) và cơ chế cập nhật đè tại chỗ (Edit-in-place) khi Chuyên viên Pháp lý chưa thực hiện thẩm định.
* **Context (Bối cảnh Nghiệp vụ - UC-22):** 
  * Khi Khách hàng (`Customer`) tải lên giấy tờ (`ComplianceDocument`), hệ thống sinh ra bản ghi tệp tin `DocumentVersion` v1.
  * Trong thời gian chờ Chuyên viên Pháp lý (`Transport Specialist` - TS) duyệt, Khách hàng có thể chủ động chỉnh sửa thông tin, thay tệp scan rõ hơn hoặc bổ sung thêm trang/ảnh chụp rời.
* **Chi tiết Quy tắc Nghiệp vụ:**
  * **1. Điều kiện Tăng Số hiệu Phiên bản (Version Increment Condition):** 
    * Bản ghi `DocumentVersion` chỉ được tăng số hiệu phiên bản (từ `v1` lên `v2`, `v3`...) khi và chỉ khi phiên bản trước đó (`v1`) **đã được Chuyên viên Pháp lý thẩm định (`DocumentReview`)** và cho kết quả **Từ chối (`REJECTED`)** / có yêu cầu nộp lại (`DocumentRequest`), hoặc khi có yêu cầu bổ sung giấy tờ loại mới/tương đương sau quá trình duyệt.
  * **2. Chỉnh sửa khi Chưa Thẩm định (Edit-in-Place on Unreviewed Version):** 
    * Nếu Chuyên viên Pháp lý **chưa thực hiện thao tác thẩm định** trên `DocumentVersion` v1 (trạng thái `ComplianceDocument.status` vẫn là `PROVIDED` theo chuẩn DB V9), Khách hàng có thực hiện chỉnh sửa thông tin metadata, tải lại tệp tin mới hoặc đính kèm/thay thế ảnh nhiều lần thì hệ thống **vẫn giữ nguyên số hiệu phiên bản `v1`**.
    * Hệ thống tiến hành cập nhật đè dữ liệu tệp tin/metadata mới nhất vào chính bản ghi phiên bản `v1` hiện tại, **KHÔNG sinh ra phiên bản `v2`**.
  * **3. Đảm bảo Dữ liệu Mới nhất cho Chuyên viên:** 
    * Mọi thao tác cập nhật đè ở trạng thái chưa duyệt sẽ cập nhật mốc thời gian `updated_at`. Khi TS mở phiên `DocumentReview`, hệ thống hiển thị chính xác bản tệp và thông tin mới nhất do Khách hàng vừa chỉnh sửa.

### BR-048: Quy định Vòng Đời Bất biến ComplianceDossier & Cơ chế Tạo Dossier EXTRA khi Return (Return Compliance Lifecycle & Extra Dossier Policy)
* **Mô tả:** Quy định việc bất biến trạng thái của bộ hồ sơ pháp lý, không cho phép quay ngược lại `DRAFT`, việc `BACKUP` dùng chung hồ sơ `MAIN`, và quy chuẩn xử lý hồ sơ bổ sung `EXTRA` khi chuyến đi phát sinh sự cố quay đầu (`RETURN`).
* **Chi tiết:**
  * **Không quay ngược lại DRAFT:** Bản ghi `ComplianceDossier` tuyệt đối không được chuyển trạng thái ngược trở lại `DRAFT` trong bất kỳ tình huống nào, kể cả khi phát sinh sự cố cần quay đầu (`RETURN`).
  * **Lộ trình dự phòng (`BACKUP`) dùng chung hồ sơ `MAIN`:** Việc lập hoặc kích hoạt lộ trình dự phòng `BACKUP` dùng chung bộ hồ sơ `MAIN`, không sinh hồ sơ `EXTRA` và không làm thay đổi trạng thái `ComplianceDossier`.
  * **Khóa thao tác sửa đổi trên `MAIN` khi có Return:** Khi chuyến đi gặp sự cố cần quay đầu (`RETURN`), Chuyên viên Pháp lý (TS) không được can thiệp hay sửa đổi trực tiếp lên bộ hồ sơ `ComplianceDossier` chính (`MAIN`) đã được cấp phép.
  * **Cơ chế Phân loại `dossier_type` [MAIN, EXTRA] & Ràng buộc Composite Unique:**
    * Trong CSDL V9/V10, bảng `ComplianceDossier` có cột `dossier_type` nhận giá trị từ `Enum dossier_type { MAIN, EXTRA }` và ràng buộc duy nhất phức hợp `(transport_id, dossier_type) [unique]`.
    * Mỗi chuyến vận chuyển có tối đa **1 hồ sơ `MAIN`** (do TS khởi tạo qua `UC-18` / D2) và tối đa **1 hồ sơ `EXTRA`** (do hệ thống tự động khởi tạo ở trạng thái `DRAFT` khi LM phê duyệt đề xuất quay đầu `RETURN` ở `EC2`, kế thừa danh sách `DossierRequirement` của `MAIN` ở trạng thái `PENDING`).
    * Phía Frontend **không có trường nhập liệu** loại hồ sơ này; D2 chỉ tạo `MAIN`, còn `EXTRA` chỉ được sinh tự động bởi `EC2` khi duyệt `RETURN`.
    * Bộ hồ sơ `EXTRA` phải trải qua đầy đủ vòng đời kiểm duyệt thông thường (`DRAFT` $\rightarrow$ `IN_PREPARATION` qua `RP7` $\rightarrow$ `READY_FOR_SUBMISSION` $\rightarrow$ `SUBMITTED` / `PENDING` $\rightarrow$ `APPROVED`), và LM chỉ được kích hoạt chạy tuyến `RETURN` (`EC3`) sau khi `EXTRA` đã đạt `APPROVED`.
  * **Tổng hợp Hồ sơ Chuyến Return:** Khi xe thực hiện chặng quay đầu, chuyến đi hợp lệ chỉ khi có đồng thời cả 2 bộ hồ sơ: **`MAIN` (chứng minh nguồn gốc xuất phát) + `EXTRA` (phê duyệt cho hành trình quay về)** đều ở trạng thái `APPROVED`.

---

## 🗺️ 4. Nhóm Quy Tắc Lập Kế Hoạch Vận Chuyển & Lộ Trình (Transport & Route Planning)

### BR-041: Quy định Trạng thái RoutePlan, ComplianceDossier & Phân công Đợt 2 (Driver & Escort)
* **Mô tả:** Quy chuẩn danh mục 5 trạng thái chuẩn hóa của `RoutePlan`, loại bỏ trạng thái rác và quy định điều kiện mở Phân công Nhân sự Đợt 2.
* **Chi tiết:**
  * **Danh mục 5 Trạng thái Chuẩn hóa của RoutePlan (`route_plan_status`):**
    * `DRAFT`: Lộ trình đang được Fleet & Route Coordinator (`RC`) thiết kế, tính toán các chặng, trạm dừng và phương tiện.
    * `CONFIRMED`: Lộ trình đã được Chuyên viên Pháp lý (`TS`) thẩm định tính khả thi pháp lý (RP7) và chấp thuận để tiến hành xin giấy tờ kiểm dịch và phân công nhân sự.
    * `ACTIVE`: Lộ trình chính thức bắt đầu vận hành thực tế khi phương tiện xuất phát chặng đầu tiên.
    * `COMPLETED`: Toàn bộ các chặng trên lộ trình đã hoàn thành và ngựa đã bàn giao thành công tại đích đến.
    * `CANCELLED`: Lộ trình bị hủy do Booking bị hủy hoặc sự cố bất khả kháng trước giờ khởi hành.
    * *(Ghi chú: Các giá trị `PENDING`, `REJECTED`, `IN_TRANSIT`, `ON_HOLD` còn sót lại trong schema CSDL là các trạng thái lỗi thời/unreachable, tuyệt đối không sử dụng trong logic nghiệp vụ).*
  * **Cơ chế Phê duyệt Lộ trình (TS Review RP7 / Dossier IN_PREPARATION):** 
    * Khi Chuyên viên Pháp lý (`Transport Specialist` - TS) thẩm định lộ trình khả thi về mặt giấy tờ pháp lý/cửa khẩu BCP (API RP7, với `MAIN` `ComplianceDossier` đang ở `DRAFT`), hệ thống tự động chuyển `ComplianceDossier` sang `IN_PREPARATION` (mở upload cho Customer) và cập nhật `RoutePlan.status` từ `DRAFT` sang `CONFIRMED`.
  * **Điều kiện Mở Phân công Đợt 2 (Driver & Escort) vs Khởi hành (`READY` / `PICKUP`):** Khi `RoutePlan` đạt trạng thái `CONFIRMED`, hệ thống chính thức mở quyền cho Logistics Manager thực hiện Phân công Nhân sự Đợt 2 (gán `Driver` và `Escort` cho các chặng vận chuyển nội bộ). Chặn tuyệt đối gán tài xế khi RoutePlan còn ở `DRAFT`. Tuy nhiên, chuyến vận chuyển (`Transport`) chỉ chuyển sang `READY` và được phép thực hiện bàn giao xuất phát (`PICKUP` - UC-62) khi đã gán đủ Đợt 2 **và hồ sơ chính `MAIN` `ComplianceDossier` đã đạt `APPROVED`**.

### BR-042: Quy định Quan hệ Thực thể giữa Booking, Transport, TransportPlan & RoutePlan (Entity Relationships & Cancellation Propagation)
* **Mô tả:** Đảm bảo quan hệ 1-1 giữa Booking và Transport, quan hệ 1-N giữa TransportPlan và RoutePlan, và cơ chế lan truyền trạng thái hủy theo chuẩn CSDL V9.
* **Chi tiết:**
  * `Transport` và `Booking` có quan hệ duy nhất 1-1 trên toàn bộ hệ thống (`Transport.booking_id [unique]`).
  * `TransportPlan` liên kết với `Transport` qua `transport_id` (`TransportPlan.transport_id`).
  * `TransportPlan` và `RoutePlan` có quan hệ **1-N**: Một `TransportPlan` quản lý một lộ trình chính (`type = PRIMARY`), các lộ trình dự phòng (`type = BACKUP`) và lộ trình quay đầu khẩn cấp (`type = RETURN` trỏ về `primary_route_plan_id`). CSDL V9 **không đặt ràng buộc unique trên `transport_plan_id`** của bảng `RoutePlan`, tính duy nhất của lộ trình active được kiểm soát qua business rule.
  * **Lan truyền trạng thái hủy (`Cancellation Propagation`):** Trạng thái `CANCELLED` ở `TransportPlan` và `RoutePlan` là trạng thái hậu quả trực tiếp xuất phát từ việc `Booking` bị hủy (`CANCELLED`). Khi `Booking` chuyển sang `CANCELLED`, hệ thống tự động lan truyền cập nhật `Transport.status = CANCELLED`, `TransportPlan.status = CANCELLED` và toàn bộ các `RoutePlan` tương ứng sang `CANCELLED`. Không tồn tại trường hợp `Booking` còn hoạt động mà `Transport` bị xóa khỏi hệ thống.

### BR-043: Quy định Đội xe Chuyên dụng Nội bộ (Internal Fleet Vehicle Ownership Policy)
* **Mô tả:** Giới hạn phạm vi loại hình phương tiện do công ty trực tiếp sở hữu và quản lý.
* **Chi tiết:**
  * Công ty chỉ trực tiếp sở hữu và quản lý danh mục xe tải chở ngựa chuyên dụng đường bộ (`transport_mode = ROAD`, loại `Horse Truck`).
  * Công ty KHÔNG sở hữu phương tiện đường hàng không (`AIR`) hoặc đường thủy (`SEA`). Tất cả các chặng hàng không/đường thủy nếu có trên lộ trình sẽ được thực hiện qua việc thuê ngoài dịch vụ bên thứ 3 (`TransportProvider`).
  * Phương thức vận chuyển đường sắt (`RAIL`) bị loại bỏ hoàn toàn khỏi Use Case và màn hình quản lý hệ thống.

### BR-044: Quy định Khởi tạo Transport, Lập Transport Plan & Tách biệt Hoàn toàn Nghiệp vụ Báo giá (Transport Creation, LM TransportPlan Creation & Quotation Decoupling)
* **Mô tả:** Quy định việc sinh Chuyến vận chuyển khi Booking được duyệt, LM lập Kế hoạch Vận chuyển Tổng quát (TP1), và tách biệt nghiệp vụ Báo giá ra khỏi máy trạng thái của Transport Plan.
* **Chi tiết:**
  * **Tạo Transport khi Booking APPROVED & LM lập TransportPlan (TP1):** Ngay khi `Booking` chuyển sang trạng thái `APPROVED`, hệ thống tự động khởi tạo bản ghi `Transport` ở trạng thái `CREATED`. `TransportPlan` **không tự động sinh ra**; Quản lý Điều hành Logistics (`LOGISTICS_MANAGER`) chủ động bấm Tạo Kế hoạch (`POST /bookings/{bookingId}/transport-plans`, API TP1) ở trạng thái `DRAFT` (kế thừa các thông tin điểm đi, điểm đến, thời gian dự kiến từ Booking, chọn `Location`). Sau khi Khách hàng thanh toán tiền cọc `DEPOSIT` (`DEPOSIT PAID` trong Flow 6), `TransportPlan.status` chuyển từ `DRAFT` sang `APPROVED` để mở quyền phân công nhân sự Đợt 1 (TS + RC) theo BR-052.
  * **Báo giá (Quotation) hoàn toàn độc lập, không thay đổi trạng thái của 4 thực thể:** Nghiệp vụ báo giá/xuất hóa đơn là tiện ích độc lập và **tuyệt đối không làm thay đổi trạng thái của bất kỳ thực thể nào trong 4 thực thể: `Booking`, `Transport`, `TransportPlan`, `RoutePlan`** (loại bỏ hoàn toàn trạng thái `QUOTED_PENDING_DEPOSIT` trên `TransportPlan`). Báo giá hoạt động như một nút tiện ích cho phép xuất hóa đơn / báo giá (`Export Invoice / Quotation`) cho khách hàng.


---

## ⏱️ 5. Nhóm Quy Tắc Vận Hành Chuyến Đi & Bàn Giao (Trip Operations, Tracking & Handover)

### BR-033: Giới hạn thời gian lái và nghỉ ngơi xe
* Thời gian xe chạy liên tục trên một chặng đường bộ không được vượt quá **24 giờ** (đã nới từ 8 giờ ngày 27/10/2026: ngựa đã đăng ký có giấy tờ, xe chất đầy đủ thiết bị, có quy trình cho ăn uống chuẩn thì được đi).
* Sau mỗi chặng lái dài hơn 4.5 giờ mà còn chặng kế tiếp, bắt buộc có mốc dừng nghỉ tối thiểu 45 phút tại trạm dừng để kiểm tra thông gió, cho ngựa uống nước và kiểm tra dây buộc an toàn (không hạ tải ngựa). Chặng cuối của chuyến không cần nghỉ sau nó.

### BR-034: Giới hạn tổng hành trình và nghỉ ngơi ngựa
* Nếu tổng hành trình vượt quá 24 giờ (tính cả thời gian phà biển và làm thủ tục BCP), phương tiện bắt buộc phải dừng tại Trạm Kiểm soát Thú y Phê duyệt (Approved Control Post).
* Toàn bộ ngựa phải được hạ tải, đưa vào chuồng đơn có đệm rơm, cho ăn cỏ khô và nghỉ ngơi trọn vẹn tối thiểu 24 giờ liên tục trước khi được phép bốc lên xe tiếp tục chặng 2.

### BR-035: Giám sát sức khỏe tài xế và ghi chép
* Tài xế / Người đi kèm bắt buộc đo thân nhiệt và cập nhật nhật ký sức khỏe trên ứng dụng di động:
  * Tối thiểu 1 lần sau mỗi 4 đến 6 giờ (tại các điểm dừng nghỉ).
  * Bắt buộc chụp ảnh hiện trường có gắn thẻ thời gian và tọa độ GPS (Geotagged Photo).

### BR-036: Điều chỉnh lộ trình và phê duyệt
* Tài xế được quyền chủ động chọn đường tránh tạm thời nếu quãng đường lệch dưới 50 km và thời gian trễ dưới 1 giờ.
* Mọi thay đổi lộ trình phát sinh thêm trạm dừng nghỉ 24h hoặc đổi cửa khẩu BCP (ví dụ từ Calais sang Dunkirk) bắt buộc phải được `Logistics Manager` phê duyệt trên hệ thống để điều chỉnh lại chứng từ kiểm dịch.

### BR-045: Quy định Ghi nhận Mốc Thời gian Vận hành Thực tế & Bán kính Geofence Đến đích (Actual Timestamps & 500m Geofence Auto-Arrival)
* **Mô tả:** Quy chuẩn việc ghi nhận thời gian bắt đầu thực tế (`actual_start_at`), thời gian kết thúc thực tế (`actual_end_at`) của chuyến vận chuyển và thuật toán nhận diện đến đích tự động qua geofence.
* **Chi tiết:**
  * **Thời gian bắt đầu thực tế (`actual_start_at`):** Được ghi nhận chính xác theo thời điểm hoàn thành Biên bản bàn giao xuất phát đầu tiên (`HandoverRecord` tại điểm đón ngựa).
  * **Tự động nhận diện Đến đích (500m Geofence Auto-Arrival):** Khi tọa độ GPS gửi về từ xe nằm trong bán kính **500 mét** so với tọa độ điểm đến (`destination_latitude`, `destination_longitude`) liên tiếp trong ít nhất 2 chu kỳ pings (30s), hệ thống tự động ghi nhận sự kiện đến đích (`Destination Arrival`), kích hoạt thông báo cho tài xế/người nhận chuẩn bị thủ tục bàn giao.
  * **Thời gian kết thúc thực tế (`actual_end_at`):** Được ghi nhận tự động theo tín hiệu định vị GPS khi phương tiện kích hoạt sự kiện đến đích. Trường hợp mất tín hiệu định vị hoặc không có GPS, hệ thống sử dụng phương án dự phòng (`fallback`) ghi nhận theo thời điểm hoàn thành Biên bản bàn giao cuối cùng (`FINAL` Handover Record).

### BR-046: Quy định Trạng thái Chặng theo RoutePlanRoute.status & Quản lý Luồng Tọa độ GPS Tạm thời (Route Leg Tracking & Ephemeral GPS Policy)
* **Mô tả:** Quy chuẩn trạng thái từng chặng theo trường `status` của `RoutePlanRoute`, chu kỳ gửi tọa độ GPS 15 giây và chính sách không lưu vết tọa độ vào CSDL quan hệ.
* **Chi tiết:**
  * **Theo dõi trạng thái chặng (`RoutePlanRoute.status`):**
    * Trạng thái của từng chặng vận chuyển được quản lý trực tiếp bằng trường `RoutePlanRoute.status` với danh mục chuẩn hóa `Enum route_segment_status`:
      * `PLANNED`: Chặng sắp tới trong hành trình, chưa bắt đầu di chuyển.
      * `IN_TRANSIT`: Chặng đang diễn ra (Active Route Leg). Tại một thời điểm, chuyến vận chuyển chỉ có tối đa 1 chặng ở trạng thái `IN_TRANSIT`.
      * `COMPLETED`: Chặng đã hoàn thành và đã hoàn tất biên bản bàn giao hoặc mốc chuyển tiếp tương ứng.
    * Hệ thống tuyệt đối **không lưu lịch sử trạng thái chặng vào bảng riêng** (`No Leg Status History table`), giảm tải tối đa cho CSDL.
  * **Chu kỳ cập nhật GPS định kỳ 15 giây (15s interval):** Thiết bị di động của tài xế gửi tọa độ định vị định kỳ **15 giây / lần** lên endpoint `POST /api/v1/transports/{id}/tracking/location`.
  * **Chính sách không lưu trữ dữ liệu GPS (No GPS Persistence in Relational DB):** 
    * Hệ thống không lưu vệt dữ liệu GPS (breadcrumbs/waypoints) vào CSDL quan hệ SQL/PostgreSQL. 
    * Tọa độ kinh độ (`longitude`) và vĩ độ (`latitude`) được lưu tạm thời trên bộ nhớ đệm (In-memory / Redis cache) để phục vụ tính toán khoảng cách, phát hiện geofencing 500m, cảnh báo độ trễ và truyền phát thời gian thực (real-time stream qua WebSocket / SSE) về màn hình của Manager và Customer.
  * **Xử lý mất tín hiệu GPS:** Khi phương tiện đi vào vùng mất sóng và sau đó có tín hiệu trở lại, bản đồ sẽ vẽ cung đường tiếp theo từ điểm bắt đầu có lại tín hiệu (không nội suy giả lập đoạn mất sóng).

### BR-047: Quy định Mở rộng Mô hình Bàn giao với Đối tác Vận chuyển (Carrier Handover Extensions & PROVIDER Party)
* **Mô tả:** Mở rộng các bên tham gia trong biên bản bàn giao (`HandoverRecord`) để hỗ trợ đơn vị vận chuyển bên ngoài (`TransportProvider`).
* **Chi tiết:**
  * Danh mục bên giao/nhận (`handover_party_type`) chuẩn hóa gồm 3 đối tượng: `Enum handover_party_type { CUSTOMER, EMPLOYEE, PROVIDER }`.
  * Trong bảng `HandoverRecord`, các khóa ngoại định danh đối tác vận chuyển bên ngoài bao gồm:
    * `from_transport_provider_id`: ID của đối tác vận chuyển bên ngoài thực hiện giao ngựa (khi `from_type = PROVIDER`).
    * `to_transport_provider_id`: ID của đối tác vận chuyển bên ngoài thực hiện nhận ngựa (khi `to_type = PROVIDER`).
  * **Kịch bản ứng dụng:**
    * Chặng đầu nhân viên nội bộ lái xe bàn giao ngựa tại cảng/sân bay cho đối tác vận chuyển hàng không/đường biển: `from_type = EMPLOYEE`, `from_employee_id = [EMP_ID]`; `to_type = PROVIDER`, `to_transport_provider_id = [PROVIDER_ID]`.
    * Chặng cuối đối tác vận chuyển giao trả ngựa trực tiếp cho khách hàng tại trường đua nước ngoài: `from_type = PROVIDER`, `from_transport_provider_id = [PROVIDER_ID]`; `to_type = CUSTOMER`, `to_customer_id = [CUS_ID]`.

### BR-037: Thời hạn khiếu nại bồi thường
* Khách hàng được quyền mở phiếu khiếu nại bồi thường chấn thương tối đa 24 giờ kể từ thời điểm ký e-POD.
* Sau 24 giờ, hệ thống tự động khóa tính năng khiếu nại vận chuyển.


---

## 🐴 6. Nhóm Quy Tắc Giám sát Hành trình & Sức khỏe Ngựa (Journey Monitoring & Horse Health)

### BR-049: Quy định Hỗ trợ Nhiều Ảnh Tình trạng Ngựa (Multi-Photo URLs Policy)
* **Mô tả:** Cho phép lưu trữ và liên kết danh sách nhiều ảnh chụp cho các ghi nhận thể trạng và sự cố ngựa.
* **Chi tiết:** Hệ thống hỗ trợ danh sách nhiều đường dẫn hình ảnh (Multi-photo URLs) cho các bản ghi nhật ký kiểm tra sức khỏe ngựa (`HorseHealthLog`) và chi tiết sự cố sức khỏe ngựa (`HorseHealthIncidentDetail`), cho phép tải lên nhiều góc chụp (toàn thân, cận cảnh vết thương, mắt, móng) thay vì giới hạn duy nhất 1 ảnh.

### BR-050: Quy định Ngưỡng Sinh hiệu Hợp lệ Ngựa đua (Horse Vital Signs Threshold)
* **Mô tả:** Ràng buộc phạm vi giá trị đầu vào hợp lệ cho các chỉ số sinh hiệu ngựa đua khi ghi nhật ký sức khỏe.
* **Chi tiết:**
  * **Thân nhiệt (`temperature_celsius`):** Ngưỡng sinh lý bình thường 37.5°C – 38.5°C. Hệ thống hiển thị cảnh báo nếu giá trị ngoài ngưỡng sinh học hợp lý, nhưng không tự động chặn lưu.
  * **Nhịp tim (`heart_rate_bpm`):** Ngưỡng bình thường 28 – 44 bpm.
  * **Nhịp thở (`respiratory_rate_bpm`):** Ngưỡng bình thường 8 – 16 bpm.
  * Khi Escort nhập giá trị ngoài ngưỡng sinh lý, hệ thống hiển thị cảnh báo và yêu cầu kiểm tra lại trước khi lưu.

### BR-051: Quy định Phát Cảnh báo Khẩn cấp khi Ngựa ở Trạng thái CRITICAL (Critical Horse Alert Policy)
* **Mô tả:** Quy định kích hoạt thông báo ưu tiên cao khi ghi nhận trạng thái sức khỏe ngựa nguy cấp.
* **Chi tiết:**
  * Khi Escort lưu bản ghi `HorseHealthLog` với `horse_health_status = CRITICAL` hoặc `veterinarian_required = true`, hệ thống ngay lập tức phát thông báo ưu tiên cao (`notification_priority = URGENT`) về màn hình quản lý của `LOGISTICS_MANAGER` và `FLEET_ROUTE_COORDINATOR`.
  * Thông báo khẩn cấp kích hoạt quy trình ứng phó khẩn cấp (liên kết Flow 5 – chưa triển khai).
  * Bản ghi y tế ngựa có tính chất **Bất biến (`Immutable`)** phục vụ thẩm định pháp lý và phòng chống tranh chấp bảo hiểm.

### BR-052: Quy định Phân công Nhân sự Hai Đợt (Two-Phase Personnel Assignment Policy)
* **Mô tả:** Quy định chuẩn hóa quy trình phân công nhân sự theo 2 giai đoạn bắt buộc.
* **Chi tiết:**
  * **Đợt 1 (Sau khi `TransportPlan` đạt `APPROVED` / `DEPOSIT PAID`):** Sau khi Booking được duyệt (`APPROVED`), LM tạo `TransportPlan` (`DRAFT` ở UC-34) và Khách hàng hoàn tất thanh toán hóa đơn cọc `DEPOSIT` (`PAID` ở Flow 6 — BR-044), `TransportPlan` chuyển sang `APPROVED` cho phép LM phân công `Transport Specialist` (TS) và `Fleet & Route Coordinator` (RC) lập hồ sơ pháp lý và xây dựng lộ trình.
  * **Đợt 2 (Sau RoutePlan CONFIRMED):** Chỉ sau khi `RoutePlan` đạt trạng thái `CONFIRMED` (TS xác nhận khả thi pháp lý), Manager mới được phép phân công `Driver` (`DRIVER`) và `Escort` (`ESCORT`) cho từng chặng vận chuyển nội bộ (việc chuyển `Transport = READY` và khởi hành `PICKUP` vẫn đòi hỏi `MAIN` `ComplianceDossier = APPROVED`).
  * **Ràng buộc phân công Đợt 2:** Hệ thống chặn gán Driver/Escort khi `RoutePlan` chưa ở trạng thái `CONFIRMED`.
  * **Kiểm tra xung đột lịch làm việc:** Hệ thống tự động kiểm tra tài xế không bị trùng lịch chuyến khác trong cùng khoảng thời gian.
  * **Quy tắc thuê ngoài bên thứ 3:** Đối với chặng sử dụng `TransportProvider` bên ngoài, cặp `driver_id` + `escort_id` được thay thế bằng `provider_id`. Hệ thống không quản lý chi tiết tài xế bên thứ 3.

---


---

## 💰 7. Nhóm Quy Tắc Hóa đơn & Thanh toán (Invoice & Payment)

> Các BR trong nhóm này áp dụng cho Flow 6 (Bàn giao – Tài chính – Báo cáo).
> Người duy nhất có quyền lập, phát hành, chỉnh sửa và hủy hóa đơn là LOGISTICS_MANAGER.
> Các role TRANSPORT_SPECIALIST, FLEET_ROUTE_COORDINATOR, DRIVER, ESCORT hoàn toàn không được can thiệp vào quy trình hóa đơn.

### BR-053: Phân quyền Độc quyền Logistics Manager trong Quản lý Hóa đơn (Invoice RBAC)
* **Mô tả:** Chỉ duy nhất `LOGISTICS_MANAGER` có quyền lập, chỉnh sửa, phát hành và hủy hóa đơn.
* **Chi tiết:**
  * Mọi tài khoản không mang vai trò `LOGISTICS_MANAGER` bị chặn tuyệt đối khi cố gọi API tạo/sửa/hủy hóa đơn (trả về `403 FORBIDDEN`).
  * Người nhận hóa đơn duy nhất là `Customer` liên kết với Booking – không gửi đến đối tác bên ngoài hay nhân viên nội bộ.
  * **Customer** chỉ có duy nhất một đường truy cập hóa đơn: từ màn hình **Booking Details** của chính mình. Customer không có menu "Invoices" trên sidebar.
  * Customer **tuyệt đối không thấy hóa đơn ở trạng thái `DRAFT`** và không thấy hóa đơn bị hủy khi đang ở trạng thái `DRAFT`.

### BR-054: Danh mục Loại Hóa đơn & Điều kiện Sử dụng (Invoice Type Catalog)
* **Mô tả:** Quy chuẩn 5 loại hóa đơn hợp lệ trong hệ thống và điều kiện áp dụng từng loại.
* **Chi tiết:**

  | Loại (`invoice_type`) | Mô tả | Điều kiện tạo |
  |---|---|---|
  | `QUOTATION` | Báo giá ước tính, không yêu cầu thanh toán | Booking đang `PENDING` |
  | `DEPOSIT` | Hóa đơn đặt cọc (thường 30–50% giá trị hợp đồng) | Booking đang `APPROVED` |
  | `FINAL` | Quyết toán cuối cùng sau hoàn tất chuyến | Transport ở `COMPLETED`, chưa có FINAL chưa bị hủy |
  | `SUPPLEMENTARY` | Phụ thu chi phí phát sinh sau quyết toán | Booking đã phát hành hóa đơn hoặc đang thực hiện |
  | `CREDIT_NOTE` | Hóa đơn ghi có / bồi thường khiếu nại | Hóa đơn `FINAL` của Booking đã `PAID` |

### BR-055: Quy định Hóa đơn FINAL Duy nhất (Single Active FINAL Invoice Rule)
* **Mô tả:** Mỗi Booking chỉ có tối đa một hóa đơn `FINAL` có hiệu lực tại một thời điểm.
* **Chi tiết:**
  * Hệ thống **tuyệt đối từ chối tạo hóa đơn `FINAL` thứ hai** cho cùng một booking khi đã tồn tại hóa đơn `FINAL` ở bất kỳ trạng thái nào khác `CANCELLED` (`DRAFT`, `ISSUED`, `OVERDUE`, `PAID`).
  * Chỉ khi hóa đơn `FINAL` trước đó đã bị hủy (`status = CANCELLED`), Manager mới được phép tạo hóa đơn `FINAL` mới thay thế.
  * Lỗi khi vi phạm: `409 FINAL_INVOICE_ALREADY_EXISTS`.

### BR-056: Quy định Khấu trừ Đặt cọc Tự động vào Hóa đơn FINAL (Deposit Auto-Deduction Rule)
* **Mô tả:** Tiền đặt cọc không hoàn lại bằng tiền mặt mà tự động cấn trừ sang hóa đơn quyết toán `FINAL` của cùng booking.
* **Chi tiết:**
  * Khi Manager lập hóa đơn `FINAL` cho Booking đã có hóa đơn `DEPOSIT` ở trạng thái `PAID`, hệ thống **tự động thêm một dòng `InvoiceItem`** khấu trừ đặt cọc với `unit_price = -[Số tiền deposit đã thanh toán]`.
  * Tiền cọc **tuyệt đối không hoàn lại bằng tiền mặt**; chỉ được cấn trừ vào hóa đơn quyết toán.

### BR-057: Quy định Điều kiện Tiên quyết cho Hóa đơn Bồi thường Claim (Claim Invoice Prerequisite)
* **Mô tả:** Hóa đơn bồi thường/khiếu nại (`CREDIT_NOTE`) chỉ được tạo khi hóa đơn `FINAL` của booking đó đã được thanh toán.
* **Chi tiết:**
  * Nếu Booking chưa có hóa đơn `FINAL` hoặc hóa đơn `FINAL` chưa đạt trạng thái `PAID`, hệ thống chặn tạo `CREDIT_NOTE` và trả lỗi `422 UNPAID_FINAL_INVOICE`.

### BR-058: Quy định Tiền tệ VND, Kiểu CSDL V9 & Tính toán Hóa đơn Phía Server (VND Currency & Server-side Invoice Calculation)
* **Mô tả:** Toàn bộ phép tính hóa đơn phải thực hiện phía server, lưu trữ trường tiền tệ `currency` chuẩn DB V9, quy chuẩn hiển thị số nguyên VND, không tin tưởng số liệu từ client.
* **Chi tiết:**
  * **Đơn vị tiền tệ chuẩn hóa (VND Currency in DB V9):**
    * Bảng `Invoice`, `Receipt`, `FinancialReport`, và `Claim` trong CSDL V9 đều có trường `currency varchar(3) [not null]`. Toàn bộ giao dịch và thanh toán trên hệ thống lưu trữ và trả về `currency = 'VND'`.
    * Trong CSDL V9, các cột số tiền (`subtotal`, `tax_amount`, `discount_amount`, `total_amount`, `unit_price`, `line_amount`, `amount`) sử dụng kiểu dữ liệu `decimal(18,2)`.
    * **Quy chuẩn Nghiệp vụ Số nguyên VND (Integer Formatting):** Do đơn vị tiền tệ VND không có đơn vị tiền tệ phụ (không có cents/hào/xu), các phép tính server-side và giao diện hiển thị đều quy chuẩn về số nguyên VND (làm tròn số nguyên, phần thập phân luôn là `.00`).
  * **Thuế suất cố định & Quy tắc làm tròn (Fixed 20% VAT & Rounding):** 
    * Thuế suất VAT cố định: `tax_rate = 20%`.
    * Số tiền thuế được làm tròn đến hàng đơn vị nguyên gần nhất: `tax_amount = (long) Math.Round(subtotal * 0.20m, MidpointRounding.AwayFromZero)`.
  * **Không có khuyến mãi / chiết khấu:** `discount_amount` luôn luôn bằng `0`.
  * **Chi phí khẩn cấp (Emergency Cost):** Tính năng chưa kích hoạt, `emergency_cost = 0`.
  * **Công thức tổng tiền:** `total_amount = subtotal + tax_amount` (đối với hóa đơn `FINAL`, hệ thống tự động trừ thêm dòng cấn trừ đặt cọc `DEPOSIT` nếu có).
  * Dòng phí do Manager nhập thủ công phải có `quantity > 0` và `unit_price > 0` (ngoại trừ dòng cấn trừ đặt cọc tự động do hệ thống sinh).

### BR-059: Quy định Trạng thái & Vòng đời Hóa đơn (Invoice Lifecycle & Status Policy)
* **Mô tả:** Quy chuẩn danh mục trạng thái và các quy tắc chuyển trạng thái hóa đơn.
* **Chi tiết:**
  * **Danh mục trạng thái:** `DRAFT` -> `ISSUED` -> `PAID` / `OVERDUE` / `CANCELLED`.
  * **Khóa nội dung sau khi phát hành:** Sau khi hóa đơn chuyển sang `ISSUED`, nội dung `Invoice` và `InvoiceItem` là **bất biến** – không ai được thêm/sửa/xóa dòng phí (lỗi `409 INVOICE_LOCKED`).
  * **Hóa đơn `QUOTATION`:** Không phát sinh nghĩa vụ thanh toán; không bị tự động đánh dấu quá hạn (`OVERDUE`).
  * **Hóa đơn `OVERDUE`:** Hóa đơn đã `ISSUED` quá hạn thanh toán mà chưa thanh toán. Có thể chuyển sang `PAID` hoặc `CANCELLED`.
  * **Hóa đơn `DRAFT` bị hủy:** Customer **hoàn toàn không thấy** hóa đơn đó và không nhận thông báo hủy.
  * **Hóa đơn FINAL bị ràng buộc bởi Claim:** Không thể hủy hóa đơn `FINAL` khi đã có hóa đơn Claim (`CREDIT_NOTE`) liên kết đang active (lỗi `422 DEPENDENT_CLAIM_EXISTS`).
  * Mọi hành động thay đổi trạng thái hóa đơn đều được ghi vào `InvoiceStatusHistory` (Immutable Audit Trail).

### BR-060: Quy định Hủy Hóa đơn (Invoice Cancellation Policy)
* **Mô tả:** Điều kiện và quy tắc hủy hóa đơn.
* **Chi tiết:**
  * Chỉ được hủy hóa đơn ở trạng thái `DRAFT`, `ISSUED`, hoặc `OVERDUE` – với điều kiện **chưa có `Receipt` ở trạng thái `CONFIRMED`**.
  * Không thể hủy hóa đơn đã có `Receipt CONFIRMED` (lỗi `422 INVOICE_HAS_PAYMENT`).
  * **Lý do hủy bắt buộc** (`cancellation_reason`) với độ dài tối thiểu 10 ký tự.
  * Hóa đơn `DEPOSIT` đã `PAID` không thể hủy trực tiếp – tiền cọc đã được ghi nhận để cấn trừ vào hóa đơn `FINAL`.

### BR-061: Quy định Thanh toán Toàn phần (Full Payment Only Policy)
* **Mô tả:** Hệ thống chỉ chấp nhận thanh toán toàn phần 100% giá trị hóa đơn; không hỗ trợ thanh toán một phần.
* **Chi tiết:**
  * Trạng thái `PARTIALLY_PAID` đã bị loại bỏ hoàn toàn khỏi hệ thống.
  * Khi người dùng cố tình gửi `amount != total_amount`, hệ thống từ chối và trả lỗi `422 PARTIAL_PAYMENT_NOT_SUPPORTED`.
  * Hóa đơn `QUOTATION` không cho phép thanh toán; nếu cố tình, hệ thống trả lỗi `422 UNPAYABLE_INVOICE_TYPE`.

### BR-062: Quy định Xác nhận Thanh toán Tự động qua SePay IPN Webhook (Payment Confirmation via SePay IPN)
* **Mô tả:** Cơ chế tự động ghi nhận thanh toán và gạch nợ hóa đơn thông qua SePay Instant Payment Notification (IPN) Webhook.
* **Chi tiết:**
  * **Kênh thanh toán trực tuyến:** Hệ thống tích hợp SePay để tự động nhận diện giao dịch chuyển khoản ngân hàng qua mã QR (VietQR / Napas247).
  * **Webhook Endpoint & Xác thực (`POST /api/v1/payments/sepay-webhook`):**
    * SePay gửi bản tin HTTP POST khi tài khoản ngân hàng nhận được tiền.
    * Hệ thống xác thực danh tính webhook thông qua tiêu đề `Authorization: Apikey <SEPAY_API_KEY>`. Bản tin không có API Key hợp lệ bị từ chối ngay lập tức (`401 UNAUTHORIZED`).
  * **Nhận diện Nội dung Thanh toán (Content Matching):**
    * Hệ thống phân tích nội dung chuyển khoản (`transactionContent` / `content`) từ SePay để tìm kiếm mã định danh thanh toán (`booking_code`, `invoice_code`, hoặc `payment_code`).
    * Số tiền giao dịch (`transferAmount`) phải khớp đúng 100% với `total_amount` của hóa đơn tương ứng (tuân thủ BR-061).
  * **Giao dịch Kép & Xử lý Tương tranh (Idempotency Control):**
    * Sử dụng mã giao dịch SePay (`sepay_transaction_id` / `id`) để đảm bảo tính duy nhất (Idempotent). Nếu webhook gửi lại cho một giao dịch đã xử lý, hệ thống trả về ngay `200 OK` mà không tạo thêm bản ghi `Receipt`.
    * Hệ thống cập nhật bản ghi `Receipt` sang trạng thái `CONFIRMED` và chuyển `Invoice.status` sang `PAID` trong cùng một Database Transaction.

### BR-063: Quy định Hiệu ứng Nghiệp vụ Sau Thanh toán theo Loại Hóa đơn (Post-Payment Business Effects)
* **Mô tả:** Khi hóa đơn chuyển sang trạng thái `PAID`, hệ thống kích hoạt các hiệu ứng nghiệp vụ tương ứng theo loại hóa đơn.
* **Chi tiết:**

  | Loại hóa đơn | Hiệu ứng nghiệp vụ sau PAID |
  |---|---|
  | `DEPOSIT` | Khoản cọc được bảo lưu để tự động cấn trừ vào hóa đơn `FINAL` khi hoàn tất chuyến |
  | `FINAL` | Mở khóa điều kiện tiên quyết cho phép lập hóa đơn Claim (`CREDIT_NOTE`) nếu booking có phát sinh khiếu nại |
  | `CREDIT_NOTE` | Xác nhận hoàn tiền/bù trừ đã chi trả cho Customer |
  | `QUOTATION` | Không có hiệu ứng thanh toán (không cho phép thanh toán) |

---

## 🚨 8. Nhóm Quy Tắc Xử Lý Sự Cố, Điều Chỉnh Lộ Trình Khẩn Cấp & Thông Báo (Incident, Emergency Route & Alerts)

> Các BR trong nhóm này áp dụng cho Flow 5 (Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp) và liên kết chặt chẽ với Flow 3, Flow 4.

### BR-064: Quy định Vòng Đời Trạng Thái Báo Cáo Sự Cố & Cập Nhật Trạng Thái (Incident Report Status Lifecycle & Edit Policy)
* **Mô tả:** Cho phép cập nhật chuyển đổi trạng thái (`status`) của báo cáo sự cố phương tiện/giao thông và báo cáo sự cố sức khỏe ngựa theo tiến trình xử lý thực tế tại hiện trường.
* **Chi tiết:**
  * **Vòng đời trạng thái sự cố (`incident_status` theo DB v9):** `REPORTED` $\rightarrow$ `PENDING` $\rightarrow$ `RESOLVED` / `CANCELLED`.
    * **Khớp nối DB v9:** CSDL vật lý không có giá trị `IN_PROGRESS` mà dùng `PENDING` làm trạng thái hợp nhất cho tiến trình chờ/đang xử lý (`PENDING is the unified waiting/processing status where applicable`).
    * **Hiển thị giao diện (FE/UI):** Giá trị `PENDING` được hiển thị trực quan cho người dùng là "Đang xử lý" (In Progress).
  * **Ai đổi trạng thái (theo API contract Flow 5):** `REPORTED` $\rightarrow$ `PENDING` do **hệ thống tự chuyển** khi có hành động xử lý đầu tiên (không có nút thủ công). `RESOLVED` do **LM đóng** (sự cố có hoặc không có chi phí) hoặc do **Driver / Escort tự xử lý xong** khi chưa có chi phí (BR-067). `CANCELLED` chỉ **LM** hủy (bắt buộc nhập lý do). RC không đổi trạng thái. Sự cố đã `RESOLVED` / `CANCELLED` **không mở lại**; không có bảng lịch sử đổi trạng thái hay mức độ riêng. Mức độ nghiêm trọng (`severity`) chỉ được **tăng, không giảm**, bởi LM, RC, Driver, Escort được phân công; lý do được nối vào mô tả.
  * **Sự cố sức khỏe ngựa:** cho phép bổ sung ghi chú diễn biến điều trị (`outcome_note`, `medication_given`, `horse_transportable`). Các chỉ số sinh hiệu gốc ban đầu (`body_temperature_celsius`, `heart_rate_bpm`, `respiratory_rate_bpm`) và chẩn đoán ban đầu có tính chất **Bất biến (`Immutable`)** để phục vụ kiểm toán và bảo hiểm.

### BR-065: Quy định Phân Cấp Cảnh Báo Khẩn Cấp theo Mức Độ Nghiêm Trọng & Thông Báo Cho Khách Hàng (Incident Alert Severity Tiering & Customer Notification Policy)
* **Mô tả:** Phân cấp cơ chế phát thông báo cảnh báo thời gian thực dựa trên mức độ nghiêm trọng (`severity`) của sự cố và bảo mật nội bộ đối với khách hàng.
* **Chi tiết:**
  * **Mọi mức độ (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`):** hệ thống đều sinh bản ghi `Notification` gửi đích danh tới `LOGISTICS_MANAGER`; `FLEET_ROUTE_COORDINATOR` và `TRANSPORT_SPECIALIST` được phân công vào kế hoạch vận chuyển của chuyến (quyết định 20/10). Mức `LOW` không còn là "lưu âm thầm".
  * **Mức ưu tiên:**
    * `URGENT` (Modal cảnh báo đỏ chớp nháy kèm âm thanh): sự cố `HIGH` / `CRITICAL`, lỗi hệ thống nhiệt độ khoang ngựa, phân loại `BOTH`; sự cố sức khỏe ngựa luôn `URGENT`.
    * `HIGH` (Toast/Banner màu cam): các trường hợp sự cố xe còn lại (`LOW`, `MEDIUM`).
  * **Thông báo cho Khách hàng (theo API contract Flow 5, O-F5-30, O-F5-16):**
    * Khách hàng (chủ Booking của chuyến) **chỉ nhận thông báo khi sự cố từ `HIGH` trở lên** (`HIGH`, `CRITICAL`): khi sự cố được tạo, mỗi lần tăng mức (kể cả `HIGH` lên `CRITICAL`), khi sự cố được đóng hoặc hủy. `LOW` / `MEDIUM`: không báo. Thông báo đã làm sạch (không nêu loại sự cố, ngựa, xe, chi phí, vị trí), không gửi email. Thông báo kỹ thuật nội bộ (chi phí, lộ trình, tạm dừng chờ, bổ sung thông tin) **không** gửi Khách hàng.
    * Bấm vào thông báo, Khách hàng **xem được chi tiết sự cố** ở chế độ chỉ đọc, **ẩn** chi phí khẩn cấp, các nút hành động và số điện thoại (vẫn thấy tên người báo). Khối Active Incidents trên màn theo dõi chuyến vẫn ẩn với Khách hàng; Khách hàng chỉ vào xem từ thông báo.

### BR-066: Quy định Xử Lý Lộ Trình Quay Đầu Khẩn Cấp (RETURN Routing Workflow, Hold & Wait Directive & Direct LM Return Activation)
* **Mô tả:** Quy chuẩn quy trình xử lý chuyển sang lộ trình quay đầu (`RETURN`) khi xảy ra sự cố nghiêm trọng, cơ chế chỉ đạo tạm chờ (`Hold & Wait`) kèm ghi chú của LM và thẩm quyền tự kích hoạt RETURN trực tiếp của LM.
* **Chi tiết:**
  * **1. Đề xuất RETURN từ Điều phối viên (RC):**
    * Khi Tài xế (Driver) báo cáo sự cố (UC-55 / UC-56), RC phân tích hiện trường và nhận định sự cố này đáng lo ngại, lộ trình dự phòng `BACKUP` không thể xử lý được, RC gửi yêu cầu kích hoạt `RETURN` lên Quản lý Logistics (LM). Kế hoạch lộ trình RETURN được chuyển sang `RoutePlan.status = PENDING_MANAGER_APPROVAL`.
  * **2. Quyết định của Logistics Manager (LM):**
    * **Nếu LM Phê duyệt (`APPROVED`):** Tuyến `RETURN` được kích hoạt ngay (`RoutePlan.status = ACTIVE`). Toàn bộ chặng chưa đi của tuyến cũ được đánh dấu `RoutePlanRoute.superseded_at = now()` (chấm dứt hiệu lực theo chuẩn DB v9 mà không cần sửa đổi enum `route_segment_status`), và lộ trình cũ chuyển `RoutePlan.status = CANCELLED`. Bộ hồ sơ `ComplianceDossier (MAIN)` được giữ nguyên, hệ thống tự động khởi tạo hồ sơ bổ sung loại `EXTRA` theo BR-048 (`dossier_type = 'EXTRA'`). Thông báo lộ trình quay đầu được gửi tới Driver và Escort.
    * **Nếu LM Không Phê duyệt (`REJECTED_BY_MANAGER` / Chỉ đạo Chờ):** Kế hoạch RETURN được cập nhật `RoutePlan.status = REJECTED_BY_MANAGER`. LM bắt buộc nhập văn bản chỉ đạo chi tiết vào trường ghi chú `RoutePlan.route_note` (hiển thị trên UI là `LM Note / decision_note`). Hệ thống tự động gửi thông báo trực tiếp tới Driver và Escort (nhúng nội dung `route_note` vào `Notification.message`): **Yêu cầu tạm dừng chờ đợi (Hold & Wait) và nghiêm túc làm theo hướng dẫn trong NOTE do LM ghi cho đến khi có cập nhật mới**.
  * **3. Thẩm quyền Tự kích hoạt RETURN trực tiếp của LM (Direct LM Return Activation):**
    * Nếu RC không gửi yêu cầu muốn return mà tự bản thân LM nhận thấy nên return (khi tiếp nhận thông báo sự cố qua UC-57), LM có toàn quyền **chủ động tự kích hoạt RETURN ngay lập tức** mà không cần đợi RC gửi đề xuất trước (`RoutePlan.status = ACTIVE`, sinh `ComplianceDossier (EXTRA)`, đánh dấu `RoutePlanRoute.superseded_at = now()`).

### BR-067: Quy định Quyền Tự Đánh Dấu Đã Xử Lý Sự Cố Tức Thời Tại Hiện Trường của Tổ Lái (On-site Zero-Cost Incident Self-Resolution Policy)
* **Mô tả:** Cho phép nhân viên hiện trường (Driver và Escort) tự đánh dấu sự cố là đã xử lý xong khi có giải pháp can thiệp tức thời không phát sinh chi phí.
* **Chi tiết:**
  * Khi sự cố xe (Driver) hoặc sự cố ngựa (Escort) có phương án xử lý tức thời tại chỗ mà **không làm phát sinh thêm bất kỳ chi phí nào** (`emergency_settlement_required = false`, không có `EmergencyCostRequest` đang ở trạng thái `PENDING`), Driver và Escort được phân công vào chuyến có quyền tự đánh dấu sự cố là đã xử lý xong (`status = RESOLVED`) ngay trên ứng dụng di động dù cấp trên chưa kịp phê duyệt. Điều kiện: sự cố còn `REPORTED`, chưa có yêu cầu chi phí `PENDING` / `APPROVED`, chuyến đang `IN_TRANSIT`, tóm tắt xử lý tối thiểu 20 ký tự. Mức độ nghiêm trọng giữ nguyên và sự cố không được mở lại.
  * Thao tác này ghi nhận `resolved_at = now()`, cập nhật phương tiện trở lại `IN_USE` hoặc ngựa về `STABLE`, và tự động gửi thông báo cập nhật (mức `NORMAL`) tới LM và RC để ghi nhận sự cố đã được tổ lái tự giải quyết an toàn tại chỗ.

---

## 🤖 9. Nhóm Quy Tắc Trợ Lý AI & Tích Hợp Gemini (AI Assistant & Gemini Integration Rules)

> Các BR trong nhóm này áp dụng cho Flow 7 (Trợ lý AI & Gợi ý Giáo án - Gemini Assistant) và liên kết với các luồng nghiệp vụ tương ứng (Lớp học, Lịch, Điểm danh, Giỏ hàng, Hỗ trợ).

### BR-068: Quy định Ranh giới Bảo mật, Phân quyền RBAC & Thực thi Tool phía Server (AI Tool Execution & Server-side Security Boundary)
* **Mô tả:** Đảm bảo toàn bộ quyền truy cập dữ liệu và thực thi công cụ (tools) được kiểm soát nghiêm ngặt ở phía Backend theo định danh người dùng đã xác thực, tuyệt đối không cấp quyền trực tiếp cho mô hình AI.
* **Chi tiết:**
  * **Ranh giới giao tiếp:** Gemini chỉ giao tiếp với Backend thông qua Gemini API bằng `GEMINI_API_KEY`. Gemini tuyệt đối không có thông tin kết nối CSDL (PostgreSQL / Prisma) và không được phép gọi trực tiếp các API nội bộ.
  * **Kiểm soát danh tính phiên đăng nhập:** Danh tính người dùng (`accountId`) và vai trò (`role`) bắt buộc phải được trích xuất từ Access Token trong Cookie của phiên đăng nhập đã xác thực. Tuyệt đối không chấp nhận vai trò hoặc `accountId` do người dùng truyền trong nội dung chat hoặc do AI tự suy diễn từ function arguments (ngăn chặn tấn công Leo thang đặc quyền - Privilege Escalation và Prompt Injection).
  * **Phân quyền Tool theo Vai trò (RBAC):** Backend chỉ cung cấp danh sách mô tả công cụ (`functionDeclarations`) phù hợp với vai trò của người dùng:
    * `MEMBER`: Chỉ được cấp tool tra cứu lịch cá nhân, thông tin lớp đã đăng ký, tình trạng sân, ví, gói thành viên, tiến độ tập luyện của chính mình và chuẩn bị thẻ thêm vào giỏ hàng.
    * `COACH`: Chỉ được cấp tool tra cứu lớp và học viên thuộc lớp do chính mình phụ trách, lịch dạy, điểm danh lớp học, và gọi gợi ý giáo án.
    * `RECEPTIONIST`: Chỉ được cấp tool tra cứu thông tin hỗ trợ vận hành tại quầy, lịch chung, kiểm tra thông tin hội viên cơ bản và công việc còn thiếu.
  * **Thực thi an toàn (Server-side Execution):** Backend tìm kiếm tool theo tên, kiểm tra schema tham số bằng Zod trước khi chạy. Mọi truy vấn CSDL được thực thi trong hàm `run` với `ToolContext` chứa `accountId` và `role` từ phiên đăng nhập. Dữ liệu trả về cho AI (`functionResponse`) được thu gọn và lọc bỏ các trường nhạy cảm không cần thiết.

### BR-069: Quy định Chuẩn bị Thẻ Hành động & Không Tự động Ghi Dữ liệu (Action Card Confirmation & Zero Direct Mutation)
* **Mô tả:** Trợ lý AI chỉ đóng vai trò tư vấn, tra cứu và chuẩn bị hành động; tuyệt đối không tự động thực hiện các thao tác làm thay đổi dữ liệu (Mutations) hoặc phát sinh giao dịch tài chính.
* **Chi tiết:**
  * **Nguyên tắc Zero Direct Mutation:** AI không được cấp bất kỳ quyền hoặc tool nào để tự động đặt sân, mua hàng, nạp tiền, thanh toán, hủy lớp, gửi yêu cầu hỗ trợ, điểm danh hay lưu giáo án vào CSDL.
  * **Cơ chế Action Card:** Với các yêu cầu dẫn đến thay đổi dữ liệu hoặc mua dịch vụ (ví dụ: đăng ký gói tập, mua thêm buổi, điểm danh, tạo ticket hỗ trợ), hệ thống chỉ chuẩn bị thẻ hành động (`AssistantAction` / Action Card) đính kèm trong câu trả lời (tối đa 3 thẻ hành động cho mỗi lượt phản hồi).
  * **Xác thực lại trong luồng nghiệp vụ chính:** Khi người dùng bấm nút xác nhận trên Action Card tại giao diện người dùng, Frontend sẽ gọi trực tiếp các API nghiệp vụ chính thống hiện có (chẳng hạn API giỏ hàng, API điểm danh). Mọi quy tắc kiểm tra giá tiền, tính khả dụng của slot, quyền hạn và quy trình thanh toán vẫn bắt buộc phải được kiểm tra lại đầy đủ trên luồng chính.

### BR-070: Quy định Hạn mức Câu hỏi & Quản lý Quota AI (AI Question Quota & Rate Limiting Policy)
* **Mô tả:** Kiểm soát chi phí vận hành API và tài nguyên hệ thống thông qua chính sách giới hạn số lượt hỏi AI theo tháng cho từng nhóm người dùng.
* **Chi tiết:**
  * **Hạn mức Hội viên (Member Quota):**
    * Hội viên không có gói thành viên hoạt động: Áp dụng hạn mức mặc định 10 câu hỏi miễn phí mỗi tháng (`10 queries/month`).
    * Hội viên có gói thành viên đang hoạt động: Áp dụng hạn mức câu hỏi theo quy định cụ thể của gói thành viên trong kỳ hiệu lực hiện tại.
    * Hệ thống hiển thị minh bạch cho hội viên trên giao diện: số lượt câu hỏi đã dùng, tổng hạn mức trong tháng và ngày reset hạn mức (đầu tháng tiếp theo).
  * **Chặn request sớm (Early Rejection):** Khi hội viên đã dùng hết hạn mức trong tháng, Backend từ chối tiếp nhận câu hỏi ngay lập tức với thông báo quá hạn mức và gợi ý nâng cấp gói thành viên; không gửi request tới Gemini API.
  * **Hoàn lượt hỏi khi lỗi hệ thống (Quota Refund Policy):** Trong trường hợp Gemini API, kết nối mạng hoặc tool gặp sự cố kỹ thuật dẫn đến không thể trả về câu trả lời hoàn chỉnh, hệ thống tự động hoàn lại lượt hỏi (refund quota) cho hội viên nếu câu hỏi chưa được trả lời.
  * **Nhân sự nội bộ:** Nhân viên nội bộ (`COACH`, `RECEPTIONIST`) sử dụng trợ lý cho mục đích nghiệp vụ chuyên môn không bị áp hạn mức câu hỏi theo tháng, nhưng vẫn chịu sự điều tiết của cơ chế giới hạn tần suất gửi yêu cầu (Rate Limiting qua Redis).

### BR-071: Quy định Giới hạn Kỹ thuật Hội thoại & Vòng lặp Tool Call (Chat Constraints & Tool Calling Limits)
* **Mô tả:** Giới hạn kích thước dữ liệu đầu vào, đầu ra và số vòng lặp gọi tool nhằm đảm bảo hiệu năng phản hồi, ngăn chặn vòng lặp vô hạn và tối ưu chi phí token.
* **Chi tiết:**
  * **Giới hạn tin nhắn đầu vào:** Mỗi tin nhắn của người dùng tối đa 1.000 ký tự. Ngữ cảnh lịch sử gửi kèm tối đa 20 tin nhắn gần nhất và chỉ chấp nhận 2 vai trò `user` và `model`.
  * **Giới hạn vòng lặp Tool Call:** Backend giới hạn tối đa 5 vòng lặp gọi tool (`functionCall` loop) cho mỗi một câu hỏi từ người dùng. Nếu sau 5 vòng mà mô hình vẫn tiếp tục yêu cầu gọi tool, hệ thống ngắt chu kỳ và yêu cầu mô hình tổng hợp câu trả lời dựa trên các dữ liệu đã thu thập được.
  * **Chuẩn hóa phản hồi:** Câu trả lời của trợ lý phải ngắn gọn, hoàn toàn bằng tiếng Việt, chỉ dựa trên kết quả thực tế trả về từ các tool (`functionResponse`). Không được tự suy đoán, bịa đặt (hallucination) dữ liệu nghiệp vụ không có trong kết quả trả về. Nếu thiếu dữ liệu để tư vấn, AI phải nêu rõ hoặc hỏi thêm thông tin từ người dùng (tuân thủ ALT-01, ALT-03).
  * **Giới hạn số Action Card:** Mỗi câu trả lời tối đa kèm theo 3 thẻ hành động (`max 3 actions`).

### BR-072: Quy định Bảo vệ Dữ liệu Cá nhân & Gợi ý Bản nháp Giáo án Huấn luyện (AI Training Plan Suggestion & PII Protection Policy)
* **Mô tả:** Đảm bảo quyền riêng tư đối với dữ liệu cá nhân của học viên và thiết lập quy trình kiểm soát của con người (Human-in-the-loop) đối với giáo án do AI gợi ý.
* **Chi tiết:**
  * **Điều kiện tiên quyết:** Chỉ Huấn luyện viên (`COACH`) đang trực tiếp phụ trách lớp học ở trạng thái hoạt động mới có quyền yêu cầu AI gợi ý giáo án cho cả lớp hoặc cho một học viên cụ thể thuộc lớp đó.
  * **Bảo vệ Thông tin Định danh Cá nhân (PII Protection):**
    * Khi tạo prompt gửi cho Gemini, Backend tuyệt đối **không gửi tên, số điện thoại, email hoặc địa chỉ cá nhân** của học viên.
    * Chỉ gửi các dữ liệu đào tạo thuần túy: môn thể thao, số buổi của khóa học, tiến độ hiện tại, mục tiêu rèn luyện, ghi chú tình trạng thể lực/sức khỏe, tỷ lệ điểm danh, kết quả và đánh giá chuyên môn.
    * **Chống Prompt Injection:** Toàn bộ nội dung dữ liệu do học viên nhập phải được bọc trong thẻ định danh an toàn `<du_lieu_hoc_vien>` và loại bỏ toàn bộ các ký tự góc nhọn `<` và `>` trước khi ghép vào prompt.
  * **Cấu trúc JSON Schema nghiêm ngặt:** Yêu cầu Gemini trả về định dạng JSON schema bắt buộc gồm 2 trường:
    * `goals`: Mục tiêu rèn luyện (chuỗi văn bản, tối đa 1.000 ký tự).
    * `content`: Nội dung giáo án chi tiết (chuỗi văn bản, tối đa 5.000 ký tự).
    * Backend kiểm tra tính hợp lệ của JSON bằng Zod schema; nếu sai cấu trúc hoặc vượt quá độ dài, bản nháp bị từ chối an toàn.
  * **Cơ chế Human-in-the-loop (HLV toàn quyền duyệt & lưu):** Bản nháp giáo án chỉ được điền vào form soạn thảo nháp trên giao diện để HLV chủ động rà soát, điều chỉnh bài tập phù hợp với thể trạng học viên và tự bấm Lưu. Hệ thống tuyệt đối không tự động lưu bản nháp giáo án vào CSDL.
  * **Miễn trừ Trách nhiệm Y tế:** AI không đưa ra chẩn đoán hoặc phác đồ điều trị y tế; khi học viên có ghi chú sức khỏe, AI chỉ được nhắc điều chỉnh bài tập an toàn và khuyến nghị tham vấn ý kiến chuyên gia y tế/bác sĩ.

---


## 🔄 10. Nhóm Quy Tắc Bổ Sung Từ Mã Nguồn Thực Tế (System Evolution & Implementation-Led Rules)

### BR-073: Quy định Bảng Giá Định Mức & Tính Bất Biến Khi Kích Hoạt (PriceList Lifecycle & Active Lock Policy)
* **Nguồn trích xuất từ Code:** `Pegaxus.Service.PriceListService.PriceLists`, `Pegaxus.API.Controllers.PriceListsController`, Entity `PriceList`, `PriceListItem`.
* **Mô tả:** Hệ thống quản lý giá cước và chi phí dịch vụ thông qua cơ chế Bảng giá định mức (`PriceList`).
* **Chi tiết nghiệp vụ:**
  * **Duy nhất một Bảng giá Hoạt động (Single Active PriceList):** Tại một thời điểm, toàn hệ thống chỉ tồn tại duy nhất 1 bản ghi `PriceList` ở trạng thái `is_active = true`. Khi một bảng giá mới được kích hoạt qua endpoint `POST /api/v1/price-lists/{id}/activate`, hệ thống tự động hủy kích hoạt (`is_active = false`) bảng giá đang hoạt động trước đó.
  * **Khóa Bất biến Bảng giá Đang Hoạt động (Active Immutability):** Bảng giá đang ở trạng thái `is_active = true` bị khóa toàn diện. Mọi thao tác cập nhật thông tin chung, thêm dòng, sửa dòng hoặc xóa dòng chi phí đều bị từ chối với mã lỗi `409 Conflict` (`PRICE_LIST_LOCKED` - *"An active price list cannot be modified"*). Để thay đổi giá cước, người dùng bắt buộc phải dùng tính năng nhân bản (`POST /api/v1/price-lists/{id}/clone`), chỉnh sửa trên bản nháp mới rồi kích hoạt.
  * **Ràng buộc Đơn giá Không Âm:** Mọi dòng chi phí `PriceListItem` bắt buộc phải có `unit_price >= 0` (lỗi `400 PRICE_ITEM_NEGATIVE_PRICE`).
  * **Snapshot Giá & Thuế Suất vào Hóa đơn:** Khi sinh hóa đơn Báo giá (`QUOTATION`), hệ thống trích xuất snapshot các dòng giá từ `PriceList` đang active tại thời điểm đó, lưu tỷ lệ thuế VAT vào `Invoice.tax_rate` và tham chiếu mã dòng giá gốc qua `InvoiceItem.price_list_item_id`.

### BR-074: Quy định Cổng Nộp Hồ Sơ Duyệt Pháp Lý & Lỗi Chưa Nộp (RoutePlan Legal Feasibility Submission Gate)
* **Nguồn trích xuất từ Code:** `Pegaxus.Service.RoutePlanService.LegalReview`, Migration `20261104071145_AddRoutePlanSubmittedForReviewAt`.
* **Mô tả:** Thiết lập chốt chặn quy trình duyệt tính khả thi pháp lý của Kế hoạch Lộ trình (`RoutePlan`).
* **Chi tiết nghiệp vụ:**
  * **Điều kiện Cổng Nộp Duyệt (Submission Gate):** Transport Specialist (TS) chỉ được phép thực hiện đánh giá tính khả thi pháp lý (`ReviewLegalAsync`) đối với các RoutePlan loại `PRIMARY` hoặc `BACKUP` khi và chỉ khi lộ trình đó đã được Điều phối viên (RC) chính thức bấm nộp duyệt (trường `submitted_for_review_at` khác `NULL`).
  * **Chặn lỗi 409 ROUTE_PLAN_NOT_SUBMITTED:** Nếu TS cố tình duyệt hoặc giao diện gửi request khi `submitted_for_review_at IS NULL`, Backend trả về lỗi `409 Conflict` với thông điệp: *"The route plan has not been submitted for legal review"*, mã lỗi `ROUTE_PLAN_NOT_SUBMITTED`.
  * **Ngoại lệ Kế hoạch Quay đầu (RETURN Plan):** RoutePlan loại `RETURN` phát sinh từ sự cố được Logistics Manager trực tiếp kích hoạt nên không yêu cầu bước submit này (`routeType != RouteType.RETURN`).
  * **Bắt buộc Ghi chú khi Từ chối:** Nếu TS kết luận lộ trình không khả thi (`isFeasible = false`), trường `note` bắt buộc phải có nội dung giải trình; nếu để trống Backend trả về `400 BadRequest`.
  * **Thông báo Realtime khi Hủy:** Khi một RoutePlan bị hủy (`POST /route-plans/{id}/cancel`), hệ thống phát sự kiện realtime `RoutePlanCancelled` qua SignalR hub `/hubs/notifications` tới toàn bộ TS được phân công trên chuyến để tự động làm mới giao diện.

### BR-075: Quy định Ràng Buộc Thời Gian Khởi Hành Kế Hoạch Vận Chuyển (TransportPlan Planned Start Date Validation)
* **Nguồn trích xuất từ Code:** `Pegaxus.Service.TransportPlanService.Plans`, `Pegaxus.API.Controllers.TransportPlanController`.
* **Mô tả:** Kiểm soát tính hợp lý về mặt thời gian khi thiết lập kế hoạch vận chuyển.
* **Chi tiết nghiệp vụ:**
  * **Chặn Ngày Quá Khứ:** Thời điểm khởi hành dự kiến (`plannedStartAt`) của TransportPlan tuyệt đối không được nhỏ hơn thời điểm hiện tại của hệ thống. Vi phạm trả về `400 BadRequest` (`PLANNED_START_IN_PAST` - *"plannedStartAt cannot be in the past"*).
  * **Chặn Khởi Hành Quá Sớm (Lead Time Enforcement):** Thời điểm khởi hành dự kiến không được sớm hơn hạn mức tối thiểu cần thiết để làm thủ tục hải quan và kiểm dịch động vật sống theo cấu hình quốc gia. Vi phạm trả về `400 BadRequest` (`PLANNED_START_TOO_EARLY`).

### BR-076: Quy định Đổi Xe Giữa Chuyến & Khóa Xe Theo Phê Duyệt Chi Phí (Mid-Trip Vehicle Replacement & Cost-Approval Vehicle Lock)
* **Nguồn trích xuất từ Code:** `Pegaxus.Service.IncidentService.CostCommands`, `Pegaxus.Service.RoutePlanService.Vehicles`, `api-contract/route-plan-change-vehicles.md`.
* **Mô tả:** Quy trình thay thế phương tiện khi phát sinh sự cố hỏng hóc dọc đường và điều kiện ràng buộc khóa phương tiện.
* **Chi tiết nghiệp vụ:**
  * **Đổi xe Giữa chuyến qua PATCH:** Điều phối viên thực hiện đổi xe qua endpoint `PATCH /api/v1/route-plans/{routePlanId}/vehicles` với token kiểm soát đồng thời `lastUpdatedAt`. Nếu dữ liệu đã bị thay đổi bởi người khác, trả về `409 Conflict` (`ROUTE_PLAN_MODIFIED`).
  * **Cơ chế Khóa Xe Phụ thuộc Phê duyệt Chi phí:** Khi tài xế báo cáo sự cố xe hỏng, xe **chưa bị khóa ngay lập tức** nhằm tránh gián đoạn oan do báo nhầm. Phương tiện chỉ chính thức chuyển trạng thái `VehicleStatus.OUT_OF_SERVICE` tại thời điểm Logistics Manager (LM) phê duyệt chi phí thuê xe cứu hộ / thay thế (`CO5` Approve Emergency Cost).
  * **Hủy Sự cố Báo nhầm (Mistake Cancellation):** Nếu tài xế hoặc tổ lái báo nhầm sự cố, nhân sự có quyền thực hiện hủy báo cáo sự cố (`POST /api/v1/incidents/{id}/cancel`). Nếu chi phí chưa duyệt, xe sẽ không bị khóa và trạng thái chuyến trở lại bình thường.

### BR-077: Quy định Hạn Thanh Toán Hóa Đơn Chuẩn Timestamp UTC & Thứ Tự Thời Gian (Invoice DueDate Timestamp & Chronological Order Policy)
* **Nguồn trích xuất từ Code:** `Pegaxus.Service.InvoiceService`, Migration `20261023161518_ConvertInvoiceDueDateToTimestamp`.
* **Mô tả:** Chuẩn hóa quản lý hạn thanh toán của các đợt hóa đơn trong luồng thanh toán nhiều giai đoạn.
* **Chi tiết nghiệp vụ:**
  * **Lưu trữ Timestamp UTC with Time Zone:** Trường `due_date` trong bảng `Invoice` được chuẩn hóa thành kiểu `timestamp with time zone` (thay vì kiểu date thuần túy), ghi nhận chính xác đến giờ phút quốc tế UTC.
  * **Quy tắc Thứ tự Thời hạn Tuyệt đối (Chronological Order):** Đối với một chuyến vận chuyển có nhiều đợt hóa đơn (Deposit -> Final -> Supplementary), thời hạn thanh toán của hóa đơn đợt sau tuyệt đối không được sớm hơn thời hạn thanh toán của hóa đơn đợt trước. Vi phạm trả về lỗi `400 BadRequest` (`VALIDATION_ERROR` trên trường `dueDate`).
  * **Khóa Hóa đơn khi Chuyến bị Hủy:** Khi một chuyến vận chuyển bị hủy, toàn bộ hóa đơn chưa phát sinh chứng từ thanh toán hợp lệ (`CONFIRMED`/`PENDING`) đều bị khóa và chuyển trạng thái `CANCELLED` bất biến.

### BR-078: Quy định Lan Truyền Hủy Toàn Diện Khi Booking Bị Hủy (Booking Cancellation Cascade Propagation Policy)
* **Nguồn trích xuất từ Code:** `Pegaxus.Service.BookingService.Cancellation`.
* **Mô tả:** Khi một yêu cầu đặt chỗ (Booking) bị hủy bởi Khách hàng hoặc Logistics Manager, hệ thống thực thi chuỗi hủy liên hoàn (Cascade Cancellation) trên toàn bộ các thực thể con liên kết.
* **Chi tiết chuỗi hủy liên hoàn:**
  * **Transport & TransportPlan:** Chuyển sang trạng thái `CANCELLED`.
  * **RoutePlan:** Mọi lộ trình thuộc chuyến (bao gồm Primary, Backup, Return) chưa hoàn thành đều chuyển sang `RoutePlanStatus.CANCELLED`.
  * **ComplianceDossier:** Bộ hồ sơ tuân thủ chuyển sang `ComplianceDossierStatus.CLOSED`. Toàn bộ các yêu cầu bổ sung giấy tờ đang mở (`DocumentRequest` ở trạng thái `OPEN`) đều chuyển sang `CANCELLED` kèm lý do.
  * **HandoverRecord:** Mọi biên bản bàn giao chặng ở trạng thái `PLANNED` hoặc `IN_PROGRESS` đều lập tức chuyển sang `CANCELLED`.
  * **Invoices:** Toàn bộ hóa đơn chưa thanh toán (`DRAFT`, `ISSUED`, `OVERDUE`) chưa có chứng từ hợp lệ đều chuyển sang `CANCELLED` và ghi nhận lịch sử vào `InvoiceStatusHistory`.
  * **Giải phóng Phương tiện (Vehicle Release):** Mọi xe chuyên dụng đang ở trạng thái `VehicleStatus.ASSIGNED` thuộc chuyến này được giải phóng ngay lập tức về trạng thái `VehicleStatus.AVAILABLE` (trừ khi xe đó đồng thời đang bị giữ bởi một chuyến vận chuyển khác còn hiệu lực).
  * **Thông báo Khẩn cấp cho Tổ lái:** Hệ thống tự động gửi thông báo ưu tiên cao (`NotificationPriority.HIGH`) tới toàn bộ nhân sự được phân công trên chuyến (Điều phối viên, Lái xe, Giám mã).

### BR-079: Quy định Kiến Trúc Lồng Phân Cấp Hồ Sơ Tuân Thủ (Hierarchical Compliance Dossier Architecture)
* **Nguồn trích xuất từ Code:** `Pegaxus.API.Controllers.ComplianceDossiersController.*.cs`, `Pegaxus.Service.ComplianceDossierService`.
* **Mô tả:** Chuẩn hóa quản lý hồ sơ pháp lý theo mô hình hướng tài nguyên phân cấp RESTful.
* **Chi tiết nghiệp vụ:**
  * **Định tuyến Phân cấp Theo Bộ Hồ Sơ:** Mọi tài liệu và yêu cầu pháp lý đều được định danh và thao tác thông qua bộ hồ sơ của chuyến: `/api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/...`. Loại bỏ hoàn toàn các endpoint thao tác phẳng độc lập `/compliance-documents/*`.
  * **Phiên bản & Sửa metadata tại chỗ (Edit-in-Place):** Khi tài liệu chưa được TS duyệt, người nộp có thể sửa metadata tại chỗ (`PATCH .../document/metadata`). Khi nộp lại tài liệu bị từ chối, bắt buộc phải tạo phiên bản mới (`POST .../document/versions`).
  * **Cơ chế Nhắc nhở Thiếu Giấy tờ (Missing Document Reminders):** TS có quyền kích hoạt gửi email và thông báo nhắc nhở khách hàng bổ sung các giấy tờ còn thiếu (`POST /api/v1/compliance-dossiers/{dossierId}/missing-document-reminders`) có ghi nhận lịch sử vào bảng `MissingDocumentReminder`.
  * **Xem trước Tài liệu Bảo mật (Presigned Link):** Tệp tài liệu lưu trữ trên Cloud Storage không public URL trực tiếp; hệ thống cấp URL xem trước có chữ ký tạm thời (`GET .../versions/{versionId}/preview`) có thời hạn hiệu lực giới hạn.

### BR-080: Quy định Xóa Mềm Thống Nhất Trên 11 Thực Thể Danh Mục & Cấu Hình (System-wide Soft Delete Policy)
* **Nguồn trích xuất từ Code:** `Pegaxus.Repository.Entities.*`, `Pegaxus.Repository.Extensions`.
* **Mô tả:** Ngăn ngừa mất mát dữ liệu và bảo đảm tính toàn vẹn quan hệ lịch sử thông qua cơ chế xóa logic (Soft Delete).
* **Chi tiết nghiệp vụ:**
  * **Phạm vi áp dụng:** Đúng 11 thực thể cấu hình và danh mục: `Account`, `Customer`, `Employee`, `Horse`, `Location`, `Route`, `Vehicle`, `TransportProvider`, `ComplianceRequirement`, `DossierTemplate`, `DossierRequirement` (cho requirement tùy chọn).
  * **Bộ ba trường kiểm soát:** Bắt buộc có 3 trường: `is_deleted` (boolean, default false), `deleted_at` (timestamp with time zone, nullable), `deleted_by_account_id` (uuid, nullable).
  * **Truy vấn Mặc định:** Toàn bộ các truy vấn LINQ/EF Core mặc định tự động lọc bỏ các bản ghi đã bị xóa mềm (`where !x.IsDeleted`), trừ các truy vấn phục vụ kiểm toán lịch sử (`IncludeDeleted`).

---


### BR-081: Quy định Kiểm chứng Tọa độ Danh mục Địa điểm & Geofence Null (Location Verification & Null Geofence Policy)
* **Nguồn trích xuất từ Code & Kiểm toán Seed:** `Pegaxus.API/Data/locations-camelcase.json`, `location-verification-2026-11-02.md`, `Pegaxus.Service.LocationService`.
* **Mô tả:** Đảm bảo độ chính xác của dữ liệu địa lý trong danh mục địa điểm và quản lý rủi ro nhận diện tự động qua Geofence.
* **Chi tiết nghiệp vụ:**
  * **Xử lý Tọa độ Chưa Xác Minh (Null Coordinates):** Trong số 300 địa điểm danh mục, các cơ sở chưa được kiểm chứng tọa độ thực địa chính xác (35 cặp tọa độ) được thiết lập giá trị `latitude = null`, `longitude = null`.
  * **Hành vi Hệ thống đối với Tọa độ Null:** Các địa điểm có tọa độ `null` vẫn hỗ trợ tìm kiếm và chọn theo tên cơ sở trong form lộ trình, nhưng **tuyệt đối không tham gia vào tính năng tìm kiếm cơ sở lân cận (radius check)** và **vô hiệu hóa cơ chế tự động ghi nhận đến đích bằng bán kính Geofence 500m**. Tại các điểm này, việc ghi nhận đến điểm bắt buộc phải do tài xế/giám mã thao tác thủ công.
  * **Độ chính xác Số thập phân:** Tọa độ địa lý khi có giá trị phải lưu trữ kiểu số thực với độ chính xác 4 chữ số thập phân (**`decimal(10,4)`**) theo chuẩn Physical ERD V10 và BR-018.

### BR-082: Quy định Điều kiện Tiên quyết Bật Vị trí khi Nhận Bàn giao Chặng Đầu (Driver First Leg Pickup Location Sharing Prerequisite)
* **Nguồn trích xuất từ Code & Biên bản Handover:** `HandoverRecordsController.cs`, `handover.md`, `flow5-be-viec-can-sua-flow3-flow4.md`, `UC-53 ALT-03`, `UC-62`.
* **Mô tả:** Ràng buộc an ninh bắt buộc tài xế phải kích hoạt chia sẻ vị trí thực tế trước khi nhận bàn giao ngựa và phương tiện tại điểm xuất phát.
* **Chi tiết nghiệp vụ:**
  * **Khóa Biên bản PICKUP khi Thiếu Vị trí:** Tại chặng đầu tiên (`PICKUP`), nút bấm tạo hoặc ký biên bản bàn giao của tài xế trên giao diện di động bị khóa cho đến khi thiết bị di động của tài xế cấp quyền và kích hoạt thành công dịch vụ chia sẻ vị trí GPS (`location-sharing`).
  * **Kiểm tra Phương tiện Đang Bận (`VEHICLE_STILL_ON_ANOTHER_TRIP`):** Hệ thống kiểm tra phương tiện được phân công. Nếu xe đó vẫn đang nằm trong một biên bản bàn giao chưa hoàn tất hoặc một chuyến vận chuyển khác chưa đóng, hệ thống chặn tạo biên bản PICKUP với mã lỗi `409 Conflict` (`VEHICLE_STILL_ON_ANOTHER_TRIP`). Điều phối viên (RC) bắt buộc phải giải phóng xe hoặc thực hiện đổi xe qua `PATCH /vehicles` trước khi tài xế có thể tiếp tục.

### BR-083: Quy định Xác thực Email qua OTP 6 Số khi Cập nhật Hồ sơ (Email Verification on Profile Update)
* **Mô tả:** Cho phép người dùng (`CUSTOMER` hoặc `EMPLOYEE`) tự thay đổi địa chỉ Email trong trang hồ sơ cá nhân (`UC-05-a`) nhưng bắt buộc xác thực sở hữu Email mới trước khi áp dụng chính thức.
* **Chi tiết nghiệp vụ:**
  * Khi gửi `email` mới khác email hiện tại qua `PATCH /api/v1/customers/me` hoặc `PATCH /api/v1/employees/me`, hệ thống kiểm tra tính duy nhất của email (`409 EMAIL_ALREADY_EXISTS`), giữ nguyên `Account.email` cũ và lưu email mới vào trạng thái chờ (`pendingEmail` trong Redis), đồng thời lưu các trường hồ sơ khác bình thường.
  * Hệ thống gửi mã **OTP 6 số** (`purpose = EMAIL_CHANGE`, lưu Redis TTL 5 phút, tối đa 5 lần thử sai, cooldown gửi lại 60 giây) tới địa chỉ email mới.
  * Chỉ sau khi người dùng xác thực OTP thành công (`POST /api/v1/auth/verify-email` với `purpose = EMAIL_CHANGE`), hệ thống mới ghi đè `Account.email` bằng email mới và xóa `pendingEmail`.

---

## 📌 Phụ lục: Bảng Mã Định danh Toàn hệ thống

| Loại mã | Định dạng | Ví dụ |
|---|---|---|
| Booking Code | `REQ-YYYYMMDD-XXXX` | `REQ-20260925-4821` |
| Transport Code | `TR-YYYYMMDD-XXXX` | `TR-20260925-0001` |
| Transport Plan Code | `TP-YYYYMMDD-XXXX` | `TP-20260925-1042` |
| Customer Code | `CUS-XXXX-XXX` | `CUS-2026-892` |
| Employee Code | `EMP-XXXX-XXX` | `EMP-2026-102` |
| Handover Code | `HO-YYYYMMDD-XXXX` | `HO-20261013-0042` |
| Invoice Code | `INV-YYYYMMDD-XXXX` | `INV-20261013-0012` |
| Receipt Code | `RCP-YYYYMMDD-XXXX` | `RCP-20261013-0005` |

> Tất cả mã định danh đều được sinh tự động bằng `RandomNumberGenerator`, retry tối đa 20 lần, đảm bảo tính duy nhất trong CSDL trước khi lưu.
