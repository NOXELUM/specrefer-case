# Hệ thống gửi Email của Pegaxus

> Viết theo code hiện tại của `pegaxus-be` (2026-10-19). Liên quan: `SIGNALR_NOTIFICATION.md` (notification realtime dùng chung outbox với email).

## Mục lục

1. Tổng quan
2. Cấu hình
3. Kiến trúc và luồng gửi
4. Outbox worker (độ tin cậy)
5. Luồng ngoại lệ: không đi qua outbox
6. Mẫu email (template) và liên kết
7. Danh sách email: ai nhận gì, khi nào
8. Quy tắc người nhận
9. Thêm email mới
10. Giới hạn, rủi ro, vận hành
11. FE cần biết gì

---

## 1. Tổng quan

- Nhà cung cấp: **Brevo** (API HTTP `POST /v3/smtp/email`), không dùng SMTP.
- Email là **bất đồng bộ**: nghiệp vụ chỉ ghi một dòng vào bảng `OutboxMessage` trong cùng transaction, một worker nền gửi sau khi commit.
- Chỉ có **một ngoại lệ** là nhắc thiếu tài liệu (mục 5.2): luồng này có hàng đợi và cơ chế thử lại riêng.
- Nội dung là HTML có thương hiệu Pegaxus, hỗ trợ light/dark mode và responsive đến 480 px. Mọi text do người dùng nhập đều được HTML-encode trong template.
- Email **không** thay thế notification trong app. Nhiều sự kiện gửi cả hai, nhưng độc lập nhau:

| | Notification (SignalR + inbox) | Email |
|---|---|---|
| Lưu trữ | `Notification` + `AccountNotification` | `OutboxMessage` (tạm, đến khi gửi xong) |
| Người nhận | Account | Địa chỉ email của Account |
| Cơ chế đẩy | Outbox → NotificationHub | Outbox → Brevo |
| Xem lại | Inbox trong app | Hộp thư của người dùng |

---

## 2. Cấu hình

| Khóa cấu hình | Biến môi trường | Ý nghĩa |
|---------------|----------------|---------|
| `Brevo:ApiUrl` | `Brevo__ApiUrl` | Mặc định `https://api.brevo.com/v3/smtp/email`. **Bắt buộc https** |
| `Brevo:ApiKey` | `Brevo__ApiKey` | API key của Brevo. Bí mật, không commit, không in ra log |
| `Brevo:SenderEmail` | `Brevo__SenderEmail` | Địa chỉ gửi. **Phải là sender hoặc domain đã xác thực trong Brevo** |
| `Brevo:SenderName` | `Brevo__SenderName` | Tên hiển thị, mặc định `Pegaxus`. Để trống thì bỏ qua tên |
| `Cors:FrontendUrl` | `Cors__FrontendUrl` | Origin của FE, dùng để biến đường dẫn tương đối trong nút bấm thành link tuyệt đối (mục 6.2) |

Lưu ý:

- Thiếu `ApiKey`, `SenderEmail` hoặc `ApiUrl` không phải https thì `SendMail` ném `InvalidOperationException`. Message không chứa key. Hệ quả: email nằm lại hàng đợi và được thử lại (mục 4).
- `Cors:FrontendUrl` mặc định `http://localhost:5173` trong `appsettings.json` và `docker-compose.yml`. **Môi trường deploy phải đặt giá trị https thật**, nếu không nút bấm trong email bị bỏ.
- `appsettings.json` còn section `MailOptions` (cấu hình SMTP Gmail) nhưng **không có code nào đọc nó**. Đây là cấu hình cũ còn sót, không ảnh hưởng. Nên xóa riêng một lần dọn cấu hình (đặc biệt là trường mật khẩu).

---

## 3. Kiến trúc và luồng gửi

### 3.1 Các thành phần

| Thành phần | Vị trí | Vai trò |
|-----------|--------|---------|
| `IMailService` / `Service` | `Pegaxus.Service/MailService` | Gọi Brevo gửi **một** email (`SendMail`) |
| `EmailBodies.*` | `MailService/EmailBodies*.cs` | Dựng HTML cho từng loại email, chia partial theo nhóm |
| `EmailLinks` | `MailService/EmailLinks.cs` | Đổi link tương đối thành tuyệt đối khi gửi |
| `MailRecipients` | `MailService/MailRecipients.cs` | Lọc người nhận hợp lệ và xếp email vào outbox |
| `OutboxQueue.AddEmail` | `OutboxService/OutboxMessageTypes.cs` | Thêm dòng `EMAIL` vào outbox |
| `TransactionalOutboxWorker` | `Pegaxus.API/Services` | Lấy outbox ra gửi qua `IMailService` |
| `MissingDocumentReminderWorker` | `Pegaxus.API/Services` | Luồng riêng cho nhắc thiếu tài liệu |

### 3.2 Luồng chuẩn (phần lớn email)

```text
Business service (trong transaction)
    ↓
MailRecipients.QueueAsync(...)          hoặc OutboxQueue.AddEmail(...)
    → thêm OutboxMessage EMAIL (PENDING), cùng transaction với dữ liệu nghiệp vụ
    ↓
SaveChanges + Commit                     (lỗi thì email cũng rollback, không có email "ma")
    ↓
TransactionalOutboxWorker                (quét mỗi 1 giây)
    ↓
IMailService.SendMail → Brevo
    ↓
OutboxMessage → PROCESSED   (hoặc FAILED / DEAD, xem mục 4)
```

Nghĩa là: dữ liệu đã commit thì email chắc chắn được xếp hàng, dữ liệu rollback thì không có email.

### 3.3 `MailRecipients.QueueAsync`

Dùng khi gửi cho nhiều người hoặc cần chia theo vai trò. Với mỗi `accountId` nó:

1. Bỏ trùng.
2. Chỉ giữ account **đang hoạt động**: chưa xóa, `Status = ACTIVE`. Nếu là nhân viên thì còn phải `IsActive` và chưa xóa.
3. Lấy tên (`FullName` của nhân viên hoặc customer, hoặc fallback là email) và vai trò (`null` nghĩa là customer).
4. Gọi hàm `build(recipient)` để dựng nội dung **riêng cho từng người** (tên, link theo vai trò). Hàm trả `null` thì bỏ người đó.
5. Thêm vào outbox.

Account bị khóa hoặc xóa sẽ không nhận email, kể cả khi service truyền id của họ vào.

### 3.4 Gửi qua Brevo (`SendMail`)

| Bước | Chi tiết |
|------|----------|
| Kiểm tra cấu hình | Thiếu hoặc sai thì ném lỗi, **không gọi Brevo** |
| Kiểm tra người nhận | Parse bằng `MailAddress`. Địa chỉ sai thì lỗi tại chỗ, không tốn lượt gọi API |
| Link | `EmailLinks.Resolve` xử lý nút bấm (mục 6.2) |
| Gọi API | Header `api-key`, body `{ sender, to, subject, htmlContent }`, mỗi lần **một** người nhận |
| Timeout | 15 giây. Hết hạn thì ném `TimeoutException` |
| Lỗi HTTP | Ném `HttpRequestException` kèm mã và tối đa 500 ký tự phản hồi của Brevo. API key không bao giờ xuất hiện trong message |

---

## 4. Outbox worker (độ tin cậy)

Bảng `OutboxMessage` được chia sẻ với notification realtime (`SIGNALR_ACCOUNT`). Email là loại `EMAIL`.

| Thuộc tính | Giá trị |
|-----------|---------|
| Chu kỳ quét | 1 giây, tối đa 20 message mỗi lượt |
| Vòng đời | `PENDING` → `PROCESSING` → `PROCESSED` |
| Lỗi | `FAILED` (sẽ thử lại), hết số lần thì `DEAD` |
| Số lần thử | Tối đa **8** |
| Backoff | `min(300, 2^attempt × 5)` giây, tức khoảng 10, 20, 40, 80, 160, 300, 300 giây |
| Message `PROCESSING` bị kẹt | Quá 10 phút thì được nhận lại |
| Nhiều instance API | Nhận message bằng cập nhật có điều kiện, hai worker không nhận trùng cùng một message |
| Thứ tự | Theo `created_at`, nhưng việc thử lại làm thứ tự gửi thực tế không đảm bảo |
| Lưu lỗi | `last_error` (tối đa 4000 ký tự), `attempts` |

Hệ quả cần biết:

- Email thường đến sau commit khoảng 1 đến vài giây.
- Brevo lỗi tạm thời (mạng, 5xx, quá tải) thì tự gửi lại, không mất email.
- Lỗi cố định (sai `SenderEmail` chưa xác thực, `ApiKey` sai, địa chỉ nhận sai) thì cả 8 lần đều thất bại, message thành `DEAD` và **không ai được báo**.
- Có thể **gửi trùng**: nếu Brevo đã nhận nhưng worker chưa kịp đánh dấu `PROCESSED`, lần sau gửi lại. Hệ thống không có khóa chống trùng với Brevo.

Truy vấn kiểm tra nhanh (PostgreSQL, tên cột snake_case):

```sql
-- Email đang kẹt hoặc hỏng
SELECT outbox_message_id, status, attempts, available_at, last_error, created_at
FROM "OutboxMessage"
WHERE message_type = 'EMAIL' AND status IN ('FAILED', 'DEAD')
ORDER BY created_at DESC;

-- Số lượng theo trạng thái
SELECT message_type, status, count(*) FROM "OutboxMessage" GROUP BY 1, 2;
```

---

## 5. Luồng ngoại lệ: không đi qua outbox

### 5.1 Môi trường không phải PostgreSQL (test)

`OutboxQueue.IsEnabled(db)` chỉ bật khi provider là quan hệ. Với InMemory (unit test), một số nơi gửi trực tiếp bằng `IMailService.SendMail`:

- OTP (`Auth/Otp.cs`)
- Booking duyệt/từ chối
- Document re-upload (có `WaitAsync` 2 giây)

Trên PostgreSQL thật thì luôn dùng outbox. Đây chỉ là nhánh để test chạy được.

### 5.2 Nhắc thiếu tài liệu (Missing document reminder)

Luồng riêng, **không dùng outbox**. Mỗi lời nhắc là một dòng `MissingDocumentReminder`, có trạng thái gửi mail riêng:

```text
Hai nguồn tạo lời nhắc
  (a) Thủ công: Specialist gọi API "request missing documents"
  (b) Tự động: MissingDocumentReminderWorker (chu kỳ 1 phút)

Mỗi lời nhắc lưu: LastAttemptAt, EmailAttempts, EmailSentAt, CancelledAt
        ↓
DeliverMissingReminderAsync
  - khoá dòng, kiểm tra lại điều kiện
  - gửi qua IMailService với giới hạn 2 giây
  - thành công: EmailSentAt = now
  - thất bại / quá 2 giây: giữ lại, thử lại sau ≥ 5 phút (không giới hạn số lần)
  - điều kiện không còn đúng: CancelledAt = now
```

Điều kiện nhắc tự động:

| Điều kiện | Giá trị |
|-----------|---------|
| Trạng thái hồ sơ | `IN_PREPARATION` |
| Booking | Chưa `CANCELLED` hoặc `REJECTED` |
| Còn yêu cầu thiếu | `PENDING` hoặc `REQUESTED` và chưa có file |
| Hạn khởi hành | Chưa qua. Nội địa trong 21 ngày, quốc tế trong 60 ngày |
| Tần suất | Tối đa **một** lời nhắc tự động mỗi hồ sơ mỗi ngày UTC. Không tạo mới khi còn lời nhắc chưa gửi xong |
| Quy mô | Tối đa 100 hồ sơ mỗi lượt |

Lời nhắc bị hủy (`CancelledAt`) khi hồ sơ không còn `IN_PREPARATION`, booking bị hủy, đã qua ngày khởi hành, không còn tài liệu thiếu, hoặc người nhận bị khóa/xóa.

Response của API nhắc thủ công có `emailSent` và `deliveryWarning`:

- `emailSent = false` kèm `deliveryWarning` thì email chưa được xác nhận gửi trong 2 giây, hệ thống sẽ tự thử lại.
- Thông báo trong app **luôn** đã lưu, dù email chưa gửi.

### 5.3 `emailSent` trong các API khác

Với **từ chối tài liệu** (tạo yêu cầu nộp lại), BE xếp email vào outbox rồi trả `emailSent = true`. Trên PostgreSQL, giá trị này nghĩa là **đã xếp hàng**, không phải đã đến hộp thư.

---

## 6. Mẫu email (template) và liên kết

### 6.1 Cấu trúc template

Template nằm ở `Pegaxus.Service/MailService/EmailBodies*.cs`, một file partial cho mỗi nhóm:

| File | Nhóm |
|------|------|
| `EmailBodies.cs` | Layout chung, các khối dựng sẵn, hàm định dạng |
| `.Account` | OTP xác thực / đặt lại mật khẩu, chào nhân viên mới |
| `.Booking` | Booking duyệt, từ chối, cần duyệt, đổi/hủy |
| `.Compliance` | Hồ sơ: nộp lại tài liệu, nhắc thiếu, cập nhật hồ sơ, cơ quan chức năng, hải quan/kiểm dịch |
| `.TransportPlan` | Gán, đổi nhân sự, cập nhật transport plan |
| `.Route` | Phân công, thẩm định pháp lý, đổi tuyến |
| `.Invoice` | Hóa đơn, hủy, thanh toán, đối soát |
| `.Transport` | Hoàn tất vận chuyển và một số mẫu mốc vận chuyển |
| `.Handover`, `.Fleet` | Handover, thay đổi xe/nhà cung cấp |

Quy tắc chung:

- Mọi chuỗi từ người dùng truyền vào template đều được `Encode`. **Service truyền text thuần**, không tự dựng HTML.
- Dùng khối dựng sẵn (`Title`, `Greeting`, `Paragraph`, `Row`, `Pill`, `Button`, `Notice`) để giữ giao diện thống nhất.
- Ngày giờ hiển thị kèm nhãn `UTC` (`dd/MM/yyyy HH:mm UTC`) để người nhận ở múi giờ khác không hiểu nhầm. Tiền VND không có số lẻ, các loại tiền khác có 2 số lẻ.
- Email chỉ có **tiếng Anh**.
- Email chào nhân viên mới **không bao giờ chứa mật khẩu**.

### 6.2 Nút bấm và link

Template chỉ truyền **đường dẫn tương đối** của FE (ví dụ `/bookings/{id}`, dựng bằng `NotificationLinks`). Khi gửi, `EmailLinks.Resolve` xử lý:

| Trường hợp | Kết quả |
|-----------|---------|
| `Cors:FrontendUrl` hợp lệ (https, hoặc http với loopback, không chứa user-info) | Gắn origin vào đường dẫn, nút bấm hoạt động |
| `Cors:FrontendUrl` thiếu hoặc không hợp lệ | **Bỏ cả nút bấm**, không để link chết |
| URL tuyệt đối https đã có sẵn | Giữ nguyên |
| Đường dẫn bắt đầu `//` hoặc chứa `\` | Không render nút (chống open redirect) |

Link trong email theo **vai trò người nhận**, cùng bảng với `actionUrl` của notification. Customer về trang của customer, manager/specialist/coordinator về trang `/admin/...`. Vai trò không có trang tương ứng (ví dụ Driver với route plan) thì email không có nút.

---

## 7. Danh sách email: ai nhận gì, khi nào

Tất cả đi qua outbox (mục 3.2) trừ khi ghi chú khác. Cột "Kèm notification" cho biết sự kiện đó có thêm thông báo trong app hay không.

### 7.1 Tài khoản

| Email | Khi nào | Người nhận | Ghi chú |
|-------|---------|-----------|---------|
| `Verify your Pegaxus account` | Đăng ký, gửi lại mã xác thực | Người đăng ký | OTP 6 chữ số |
| `Reset your Pegaxus password` | Quên mật khẩu | Chủ tài khoản | OTP 6 chữ số |
| `Welcome to Pegaxus — {mã nhân viên}` | Manager tạo nhân viên | Nhân viên mới | Kèm link đăng nhập, không có mật khẩu |

OTP: 6 chữ số, hiệu lực **5 phút**, lưu dạng băm trong cache. Gửi lại phải chờ **60 giây** (`OTP_RESEND_TOO_SOON`, HTTP 429). Nếu bước xếp email lỗi thì OTP và thời gian chờ bị xóa để người dùng thử lại ngay.

### 7.2 Booking

| Email | Khi nào | Người nhận | Kèm notification |
|-------|---------|-----------|------------------|
| `New booking to review — {mã}` / `Booking cancelled — {mã}` | Customer gửi hoặc hủy booking | Mọi Logistics Manager, và nhân viên thuộc transport plan của booking | Có |
| `Booking approved — {mã}` | Manager duyệt | Customer | Có |
| `Booking rejected — {mã}` | Manager từ chối | Customer | Có |
| `Booking cancelled / returned to draft — {mã}` | Booking đã duyệt bị hủy hoặc trả về draft | Specialist của booking và Customer | Có |

### 7.3 Hồ sơ tuân thủ (compliance dossier)

| Email | Khi nào | Người nhận |
|-------|---------|-----------|
| Hồ sơ mở, yêu cầu tài liệu thêm/sửa/miễn/xóa | Specialist thay đổi yêu cầu | Customer |
| `Document approved` | Tài liệu được duyệt | Chủ tài liệu |
| Bình luận mới trên yêu cầu tài liệu | Có bình luận | Bên còn lại |
| `Document re-upload required — {mã yêu cầu}` | Specialist từ chối tài liệu | Customer |
| `Missing documents reminder — {mã hồ sơ}` | Nhắc thiếu tài liệu (mục 5.2) | Customer |
| Nộp cho cơ quan chức năng: submitted / approved / rejected | Cập nhật kết quả | Customer; khi rejected thì thêm người liên quan |
| Hải quan / kiểm dịch: submitted, held, verified, rejected | Bằng chứng được nộp hoặc kết quả | Held: Specialist và Coordinator. Rejected: thêm Customer |

### 7.4 Kế hoạch vận chuyển và tuyến

| Email | Khi nào | Người nhận |
|-------|---------|-----------|
| Transport plan: assigned | Gán Specialist và Coordinator | Hai nhân viên được gán |
| Transport plan: personnel changed | Đổi nhân sự | Nhân viên mới |
| Transport plan: updated | Cập nhật plan | Customer |
| Route plan: legal review requested | Gửi hoặc sửa để thẩm định pháp lý | Specialist của plan |
| Route plan: return needs approval | Route plan RETURN cần duyệt | Mọi Logistics Manager |
| Route plan: kết quả thẩm định, route đã xác nhận | Có kết quả | Nhân sự liên quan và Customer |
| Route: backup / return activated, driver chuyển tuyến | Đổi tuyến | Customer và crew liên quan (crew không có nút bấm vì chưa có trang) |
| `Route assignment` | Gán hoặc thay Driver/Escort cho segment | Nhân sự được gán, kèm lịch các segment |

### 7.5 Vận chuyển, hóa đơn, thanh toán, danh mục

| Email | Khi nào | Người nhận |
|-------|---------|-----------|
| `Transport completed — {mã}` | Handover DELIVERY hoàn tất | Customer |
| Hóa đơn: issued, quotation, credit note | Phát hành | Customer |
| `Invoice cancelled` | Hủy hóa đơn | Customer |
| `Payment confirmed` | Thanh toán thành công | Customer |
| Payment reconciliation | Thanh toán SePay cần đối soát thủ công | Mọi Logistics Manager (URGENT) |
| `Transport provider status changed — {mã}` | Provider đổi sang trạng thái khác ACTIVE | Manager và Coordinator (trừ người thực hiện) |
| `Vehicle status changed — {mã}` | Xe chuyển sang MAINTENANCE, INACTIVE, SUSPENDED hoặc OUT_OF_SERVICE | Manager và Coordinator |

### 7.6 Template có sẵn nhưng **chưa được gửi**

Các hàm sau có trong `EmailBodies` (và có test) nhưng không có service production nào gọi:

- `StaffActionBody`
- `InvoiceOverdueBody` (không có tác vụ nhắc hóa đơn quá hạn)
- `TransportMilestoneBody`
- `HorseHealthAlertBody` (cảnh báo sức khỏe ngựa hiện chỉ có notification, không có email)
- `HandoverBody` (lên lịch hoặc hủy handover hiện chỉ có notification, không có email)

Muốn gửi các email này cần thêm lời gọi trong service tương ứng (mục 9).

---

## 8. Quy tắc người nhận

- Chỉ gửi cho account **đang hoạt động**. Account bị xóa, khóa hoặc nhân viên ngừng hoạt động bị `MailRecipients` loại.
- Mỗi người nhận **một email riêng** (không CC, không gửi nhóm) để có tên, link theo vai trò.
- Customer luôn nhận link về trang customer. Nhân viên nhận link theo vai trò. Vai trò không có trang thì không có nút.
- Khi người thực hiện hành động cũng nằm trong danh sách người nhận, một số luồng loại họ ra (đổi trạng thái provider, thẩm định route). Không phải luồng nào cũng làm vậy.
- Email gửi thẳng bằng `OutboxQueue.AddEmail` (OTP, nhân viên mới, hóa đơn, thanh toán, phân công) dùng địa chỉ đã lấy từ account tại thời điểm đó, không lọc lại trạng thái.

---

## 9. Thêm email mới

1. **Thêm template** trong `EmailBodies.<Nhóm>.cs`, dùng các khối dựng sẵn hoặc `Notice(...)`. Truyền text thuần, template tự `Encode`. Đặt tiêu đề và mô tả ngắn. Không dựng HTML trong service.
2. **Thêm test** trong `Pegaxus.Service.Test/Mail/EmailBodiesTests.cs` trước khi dùng.
3. **Gọi từ service, trong cùng transaction** với thay đổi dữ liệu:
   - Nhiều người nhận hoặc theo vai trò: `MailRecipients.QueueAsync(db, accountIds, now, recipient => MailRecipients.Mail(recipient, subject, body))`. Hàm `build` nhận tên và vai trò để chọn link.
   - Một người đã biết email: `OutboxQueue.AddEmail(db, new MailContent { To, Subject, Body }, now)`.
4. **Link**: truyền `NotificationLinks.<Đối tượng>(vaiTro, id)`. Kết quả `null` thì template tự bỏ nút.
5. **Không gửi mail trong transaction** và không gọi `IMailService.SendMail` trực tiếp từ business service. Để outbox lo.
6. `SaveChangesAsync` rồi `CommitAsync`. Không cần thêm bước flush nào (worker tự lấy).
7. Nếu sự kiện cần người dùng thấy trong app, `Queue` notification riêng. Email không tự tạo notification.

Quy tắc đã ghi trong `CODING_CONVENTIONS.md`: email body luôn lấy từ `EmailBodies*`, mỗi nhóm một partial, và template mới phải có test trước khi dùng.

---

## 10. Giới hạn, rủi ro, vận hành

| Vấn đề | Chi tiết | Gợi ý |
|--------|----------|-------|
| `DEAD` không có cảnh báo | Message hỏng sau 8 lần nằm im trong bảng | Theo dõi bằng truy vấn ở mục 4, hoặc thêm cảnh báo |
| Có thể gửi trùng | Không có khóa chống trùng với Brevo | Chấp nhận (at-least-once). Nội dung email không nên là thao tác không idempotent |
| OTP và outbox | Xếp email thành công nhưng gửi thật sự thất bại sau đó thì API vẫn trả "đã gửi mã" | Người dùng phải chờ 60 giây rồi gửi lại. Có thể thêm theo dõi |
| `emailSent: true` | Trên PostgreSQL chỉ nghĩa là đã xếp hàng | FE không nên hiển thị "đã gửi thành công đến hộp thư" |
| Nhắc thiếu tài liệu thử lại vô hạn | Không có trần số lần, chỉ chờ ≥ 5 phút | Bị hủy tự động khi điều kiện không còn đúng |
| Sender chưa xác thực | `Brevo:SenderEmail` phải được Brevo xác thực, nếu không mọi email `DEAD` | Kiểm tra sau khi đổi môi trường |
| `Cors:FrontendUrl` sai | Email vẫn gửi nhưng không có nút | Đặt đúng origin https ở môi trường deploy |
| Email chỉ có tiếng Anh | Không có đa ngôn ngữ | Nếu cần, thêm tham số ngôn ngữ vào template |
| Một người nhận mỗi lần gọi | Gửi hàng loạt tạo nhiều request đến Brevo | Chấp nhận với quy mô hiện tại. Cần tính giới hạn tốc độ của Brevo nếu tăng nhiều |
| Mật khẩu mặc định của nhân viên mới | Mọi nhân viên mới được tạo với cùng một mật khẩu mặc định viết cứng trong code, email chào không nhắc đến mật khẩu nên nhân viên không biết cách đăng nhập lần đầu, và ai biết mật khẩu mặc định đều có thể đăng nhập vào tài khoản chưa đổi mật khẩu | Đề xuất: đặt mật khẩu ngẫu nhiên và gửi link đặt mật khẩu một lần qua email, hoặc bắt buộc đổi mật khẩu ở lần đăng nhập đầu. Cần Hank quyết định trước khi sửa |
| Hạn mức Brevo | Chưa có xử lý riêng khi hết hạn mức (HTTP 4xx/429) | Message thất bại và thử lại theo backoff |

Bí mật:

- Không in hay ghi `Brevo__ApiKey` vào log, tài liệu, commit. Code đã đảm bảo key không có trong message lỗi.
- Quy tắc của dự án: không đọc hay in file `.env`.

---

## 11. FE cần biết gì

- FE **không** gọi API gửi email. Email do BE tự gửi khi nghiệp vụ xảy ra.
- Các API có `emailSent` / `deliveryWarning` (nhắc thiếu tài liệu, từ chối tài liệu):
  - `emailSent = true` nghĩa là email đã được xếp hàng hoặc gửi, không bảo đảm đã đến hộp thư.
  - `deliveryWarning` có giá trị thì FE nên hiển thị nguyên văn cho người dùng. Thông báo trong app vẫn đã lưu.
- Quên mật khẩu và đăng ký: sau khi gọi API, FE hiển thị ô nhập OTP và đếm ngược 60 giây trước khi cho gửi lại. Mã sai trả `OTP_INVALID`, gửi lại quá sớm trả `OTP_RESEND_TOO_SOON` (429).
- Link trong email dùng cùng đường dẫn với `actionUrl` của notification. Khi thêm hoặc đổi route FE, cần cập nhật `NotificationLinks` ở BE để email và notification không dẫn đến trang không tồn tại.
- Email không chứa mật khẩu. Nhân viên mới nhận email chào kèm link `/login`, nhưng tài khoản được tạo với **một mật khẩu mặc định cố định trong code** (`Employee/Service.cs`). Xem mục 10.
