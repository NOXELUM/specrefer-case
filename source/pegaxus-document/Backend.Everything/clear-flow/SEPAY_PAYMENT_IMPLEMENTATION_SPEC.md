# SePay Payment Implementation Specification

## 1. Mục tiêu

Tài liệu này mô tả cách FE và BE triển khai thanh toán chuyển khoản qua SePay cho Pegaxus.

Phạm vi giai đoạn đầu:

- Thanh toán bằng chuyển khoản ngân hàng và VietQR.
- Invoice `DEPOSIT`, `FINAL` và `SUPPLEMENTARY`.
- Nhận kết quả thanh toán qua SePay Webhook.
- Hỗ trợ thanh toán một phần.
- Chống xử lý trùng webhook.
- Theo dõi khoản cọc đã trả để tính số tiền còn lại của `FINAL`.

Không nằm trong phạm vi giai đoạn đầu:

- Thanh toán thẻ.
- Thanh toán qua ví điện tử.
- Virtual Account riêng cho từng Booking.
- SePay eShop checkout.

## 2. Quyết định kiến trúc

```text
Customer FE
    │
    │ tạo PaymentIntent
    ▼
Pegaxus BE ───────► PaymentIntent + QR data
    │                       │
    │                       ▼
    │                  Customer quét QR
    │                       │
    │                 Chuyển khoản ngân hàng
    │                       │
    │               SePay nhận giao dịch
    │                       │
    │  POST webhook         │
    ◄───────────────────────┘
    │
    ▼
Xác thực giao dịch → Receipt → cập nhật Invoice
    │
    ▼
FE polling hoặc realtime nhận trạng thái mới
```

BE là nguồn sự thật duy nhất về trạng thái thanh toán. FE không được tự đánh dấu thanh toán thành công dựa trên việc người dùng đóng/mở QR, redirect hoặc timeout.

## 3. Thuật ngữ

| Thuật ngữ | Ý nghĩa |
|---|---|
| `Invoice` | Chứng từ cần thu tiền, thuộc một Booking |
| `PaymentIntent` | Một yêu cầu thanh toán cụ thể cho một Invoice |
| `PaymentCode` | Mã duy nhất dùng trong nội dung chuyển khoản |
| `Receipt` | Một giao dịch thanh toán đã nhận/đang xử lý |
| `SePay transaction` | Giao dịch do SePay gửi qua Webhook |
| `Deposit` | Khoản tiền đặt cọc trước chuyến |
| `Final` | Hóa đơn quyết toán cuối cùng |

## 4. Loại Invoice

```csharp
QUOTATION
DEPOSIT
FINAL
SUPPLEMENTARY
CREDIT_NOTE
```

Ý nghĩa:

- `QUOTATION`: báo giá, không tự tạo PaymentIntent bắt buộc.
- `DEPOSIT`: thu tiền đặt cọc.
- `FINAL`: quyết toán cuối.
- `SUPPLEMENTARY`: thu thêm chi phí phát sinh.
- `CREDIT_NOTE`: điều chỉnh giảm hoặc hoàn tiền.

`Invoice.Status` là vòng đời hóa đơn, không phải loại hóa đơn:

```text
DRAFT → ISSUED → PARTIALLY_PAID → PAID
                         └───────→ OVERDUE
```

## 5. Cấu hình SePay

### 5.1. Cấu hình đề xuất

```json
{
  "SePay": {
    "BaseUrl": "https://my.sepay.vn/api/v1",
    "ApiToken": "",
    "WebhookApiKey": "",
    "WebhookSecret": "",
    "WebhookAuthentication": "ApiKey",
    "BankAccountId": 0,
    "BankAccountNumber": "",
    "BankCode": "VCB",
    "AllowedAccountNumbers": [],
    "PaymentCodePrefix": "PGX",
    "WebhookUrl": "https://api.example.com/api/v1/payments/webhooks/sepay",
    "QrBaseUrl": "https://vietqr.app/img",
    "TimestampToleranceSeconds": 300
  }
}
```

### 5.2. Ý nghĩa cấu hình

| Key | Bắt buộc | Dùng cho |
|---|---:|---|
| `BaseUrl` | Không | Gọi SePay API từ BE |
| `ApiToken` | Nếu gọi SePay API | Lấy giao dịch, tài khoản, quản lý webhook |
| `WebhookApiKey` | Có | Xác thực request SePay gọi vào BE |
| `WebhookSecret` | Nếu dùng HMAC | Xác minh chữ ký HMAC |
| `WebhookAuthentication` | Có | Chọn `ApiKey` hoặc `Hmac` |
| `BankAccountId` | Khuyến nghị | Xác định tài khoản trong SePay |
| `BankAccountNumber` | Có | Hiển thị QR và kiểm tra webhook |
| `BankCode` | Có | Hiển thị QR, ví dụ `VCB` |
| `AllowedAccountNumbers` | Có | Whitelist tài khoản nhận tiền |
| `PaymentCodePrefix` | Có | Tiền tố mã thanh toán, ví dụ `PGX` |
| `WebhookUrl` | Có | URL cấu hình trên SePay |
| `QrBaseUrl` | Không | URL tạo ảnh QR |
| `TimestampToleranceSeconds` | Nếu dùng HMAC | Giới hạn thời gian request |

### 5.3. Bảo mật cấu hình

Không commit các giá trị thật vào source code hoặc `appsettings.json` trong production.

```env
SePay__ApiToken=
SePay__WebhookApiKey=
SePay__WebhookSecret=
SePay__BankAccountId=
SePay__BankAccountNumber=
SePay__BankCode=VCB
```

BE không trả `ApiToken`, `WebhookApiKey` hoặc `WebhookSecret` cho FE.

Giai đoạn đầu nên dùng `ApiKey` vì SePay gửi header webhook dạng:

```http
Authorization: Apikey YOUR_WEBHOOK_API_KEY
```

Chỉ dùng `WebhookSecret` và `TimestampToleranceSeconds` khi đã chọn HMAC và thống nhất chính xác format chữ ký với SePay.

## 6. Quy tắc PaymentCode

### 6.1. Format

```text
PGX + 8 ký tự chữ/số viết hoa
Ví dụ: PGX7K2M91Q
```

Regex:

```regex
^PGX[A-Z0-9]{8}$
```

Quy tắc:

- Không dấu.
- Không khoảng trắng.
- Không dùng UUID nguyên bản.
- Không chứa email, tên khách hàng hoặc dữ liệu cá nhân.
- Mỗi PaymentIntent có một PaymentCode duy nhất.
- Không tái sử dụng PaymentCode sau khi PaymentIntent hết hạn hoặc bị hủy.

### 6.2. Đối soát

```text
PaymentIntent.PaymentCode ↔ Webhook.code
```

Không được đối soát chỉ bằng số tiền, tên người chuyển hoặc nội dung mô tả tự do.

## 7. Database BE

### 7.1. Bảng PaymentIntent

Nên tạo bảng riêng thay vì nhét mã thanh toán vào `BillingNote` hoặc `Receipt`.

```text
PaymentIntent
----------------------------
PaymentIntentId              uuid PK
InvoiceId                    uuid FK NOT NULL
PaymentCode                  varchar(20) NOT NULL UNIQUE
CreationIdempotencyKey       varchar(100) NOT NULL
ExpectedAmount               decimal(18,2) NOT NULL
PaidAmount                   decimal(18,2) NOT NULL DEFAULT 0
Currency                     varchar(3) NOT NULL
Status                       payment_intent_status NOT NULL
BankAccountId                bigint NULL
BankAccountNumber            varchar(50) NOT NULL
BankCode                     varchar(20) NOT NULL
QrUrl                        text NULL
ExpiresAt                    timestamp NULL
CreatedAt                    timestamp NOT NULL
UpdatedAt                    timestamp NOT NULL
```

Enum:

```text
PENDING
PARTIALLY_PAID
PAID
EXPIRED
CANCELLED
```

Index/constraint:

```text
UNIQUE(payment_code)
UNIQUE(invoice_id, creation_idempotency_key)
INDEX(invoice_id)
INDEX(status)
INDEX(expires_at)
```

`QrUrl` có thể không lưu nếu BE luôn tạo lại được từ `BankAccountNumber`, `BankCode`, `ExpectedAmount` và `PaymentCode`.

### 7.2. Mở rộng Receipt

Các field hiện có như `InvoiceId`, `Amount`, `Status`, `TransactionReference` vẫn được giữ lại.

Nên bổ sung:

```text
Receipt
----------------------------
Provider                     varchar(30) NULL
ProviderTransactionId        varchar(100) NULL
ProviderReferenceCode        varchar(150) NULL
PaymentCode                  varchar(20) NULL
Gateway                      varchar(100) NULL
AccountNumber                varchar(100) NULL
TransferType                 varchar(20) NULL
TransferAmount               decimal(18,2) NULL
TransactionAt                timestamp NULL
RawPayload                   jsonb NULL
```

Constraint quan trọng:

```text
UNIQUE(provider, provider_transaction_id)
INDEX(payment_code)
INDEX(provider_reference_code)
```

`provider_transaction_id` phải lưu SePay `webhook.id`. Đây là khóa chính để chống xử lý webhook trùng.

### 7.3. Liên kết Deposit và Final

Các Invoice cùng Booking được liên kết bằng `Invoice.BookingId`.

```text
Booking
├── QUOTATION
├── DEPOSIT
└── FINAL
```

Tiền cọc đã trả:

```text
depositPaidAmount =
  SUM(Receipt.Amount)
  WHERE Invoice.BookingId = bookingId
    AND Invoice.Type = DEPOSIT
    AND Receipt.Status = CONFIRMED
```

Tiền còn phải trả:

```text
amountDue = finalTotalAmount - depositPaidAmount
```

Không tính khoản đã trả bằng các Receipt có trạng thái `PENDING`, `FAILED` hoặc `REFUNDED`.

### 7.4. Idempotency bắt buộc

Idempotency phải được dùng ở hai nơi khác nhau:

```text
FE retry tạo PaymentIntent
    → Idempotency-Key của API

SePay retry cùng webhook
    → provider + provider_transaction_id
```

Không dùng `PaymentCode` làm khóa idempotency cho Receipt. Một PaymentCode có thể xuất hiện trong hai giao dịch ngân hàng thật nếu khách chuyển khoản hai lần.

#### API idempotency

Request tạo PaymentIntent bắt buộc có:

```http
Idempotency-Key: 8f6d8e2a-7b4a-4cf8-9b31-2f2a58e9a001
```

Quy tắc:

- FE sinh một key mới cho một thao tác tạo PaymentIntent.
- Khi retry cùng thao tác, FE giữ nguyên key.
- Khi tạo thao tác mới, FE phải sinh key mới.
- BE lưu key cùng Invoice và PaymentIntent.
- Cùng `InvoiceId` và cùng `Idempotency-Key` phải trả lại PaymentIntent cũ.
- Cùng key nhưng request body khác phải trả lỗi `IDEMPOTENCY_KEY_REUSED`.
- Không dùng một key chung cho nhiều Invoice.

Có thể dùng `CreationIdempotencyKey` trực tiếp trên PaymentIntent hoặc tạo bảng riêng:

```text
IdempotencyRequest
----------------------------
IdempotencyRequestId         uuid PK
Scope                        varchar(100) NOT NULL
IdempotencyKey               varchar(100) NOT NULL
RequestHash                  varchar(128) NOT NULL
ResponseStatusCode           integer NOT NULL
ResponseBody                 jsonb NOT NULL
ResourceId                   uuid NULL
CreatedAt                    timestamp NOT NULL
ExpiresAt                    timestamp NULL
```

Constraint:

```text
UNIQUE(scope, idempotency_key)
```

`scope` nên bao gồm account/customer và action, ví dụ:

```text
customer:{accountId}:create-payment-intent
```

BE phải tạo PaymentIntent và lưu idempotency record trong cùng database transaction.

#### Webhook idempotency

Mở rộng Receipt bằng:

```text
Provider                     varchar(30) NOT NULL
ProviderTransactionId        varchar(100) NOT NULL
```

Constraint bắt buộc:

```text
UNIQUE(provider, provider_transaction_id)
```

Trong đó `provider_transaction_id` là `webhook.id` của SePay.

Hai request sau đây phải được xử lý khác nhau:

```text
Webhook A: id = 1001, code = PGX7K2M91Q
Webhook B: id = 1001, code = PGX7K2M91Q
```

Đây là một giao dịch bị gửi lại. BE không tạo Receipt mới và vẫn trả thành công.

```text
Webhook A: id = 1001, code = PGX7K2M91Q
Webhook B: id = 1002, code = PGX7K2M91Q
```

Đây là hai giao dịch ngân hàng thật. BE phải lưu cả hai; giao dịch thứ hai chỉ được áp dụng phần tiền còn thiếu, phần dư chuyển sang `EXCESS_PAYMENT` hoặc `NEEDS_REVIEW`.

## 7.5. Atomic webhook transaction

Webhook phải được xử lý trong một transaction database:

```text
BEGIN
  kiểm tra provider_transaction_id
  nếu đã tồn tại:
      COMMIT và trả success

  tạo Receipt
  cập nhật PaymentIntent.PaidAmount
  cập nhật PaymentIntent.Status
  cập nhật Invoice.Status
COMMIT
```

Nếu lỗi trước `COMMIT`, không được trả thành công để SePay retry.

Nếu lỗi sau `COMMIT` nhưng trước khi response về, SePay có thể retry; unique constraint phải bảo đảm retry không tạo dữ liệu trùng.

## 8. API contract cho FE

### 8.1. Tạo PaymentIntent

```http
POST /api/v1/invoices/{invoiceId}/payment-intents
Authorization: Bearer {pegaxus_access_token}
Idempotency-Key: 8f6d8e2a-7b4a-4cf8-9b31-2f2a58e9a001
Content-Type: application/json
```

Request:

```json
{
  "amount": 30000000,
  "currency": "VND"
}
```

Quy tắc BE:

- Invoice phải thuộc customer hiện tại hoặc user có quyền tài chính.
- Invoice phải có type `DEPOSIT`, `FINAL` hoặc `SUPPLEMENTARY`.
- Invoice phải ở trạng thái được phép thanh toán.
- `amount` không vượt quá số tiền còn phải trả.
- Không tạo PaymentIntent mới nếu đã có một PaymentIntent `PENDING` còn hiệu lực cho cùng Invoice, trừ khi client yêu cầu regenerate.
- Với cùng `Idempotency-Key` và cùng request body, trả lại response PaymentIntent đã tạo trước đó.
- Với cùng `Idempotency-Key` nhưng request body khác, trả `409 IDEMPOTENCY_KEY_REUSED`.
- Nếu request trước đang xử lý, khóa transaction hoặc trả `409 IDEMPOTENCY_REQUEST_IN_PROGRESS`.

Response `201`:

```json
{
  "success": true,
  "data": {
    "paymentIntentId": "00000000-0000-0000-0000-000000000000",
    "invoiceId": "00000000-0000-0000-0000-000000000000",
    "invoiceType": "DEPOSIT",
    "paymentCode": "PGX7K2M91Q",
    "expectedAmount": 30000000,
    "paidAmount": 0,
    "amountDue": 30000000,
    "currency": "VND",
    "status": "PENDING",
    "bankAccount": "0071000899999",
    "bankCode": "VCB",
    "accountHolderName": "PEGAXUS COMPANY",
    "description": "PGX7K2M91Q",
    "qrUrl": "https://vietqr.app/img?...",
    "expiresAt": "2026-10-20T12:00:00Z"
  },
  "message": "Payment intent created"
}
```

### 8.2. Xem PaymentIntent

```http
GET /api/v1/payment-intents/{paymentIntentId}
Authorization: Bearer {pegaxus_access_token}
```

Response cần có:

```json
{
  "paymentIntentId": "...",
  "invoiceId": "...",
  "paymentCode": "PGX7K2M91Q",
  "expectedAmount": 30000000,
  "paidAmount": 30000000,
  "amountDue": 0,
  "status": "PAID",
  "qrUrl": "https://vietqr.app/img?...",
  "lastUpdatedAt": "2026-10-11T14:20:40Z"
}
```

### 8.3. Public payment page

Nếu cho phép khách thanh toán không cần login, dùng token public ngẫu nhiên riêng:

```http
GET /api/v1/public/payment-intents/{publicToken}
```

`publicToken` không được là `InvoiceId`, `PaymentIntentId` hoặc `PaymentCode` nguyên bản.

Public response chỉ chứa thông tin cần hiển thị:

```json
{
  "paymentIntentId": "...",
  "bookingCode": "BK-000123",
  "invoiceType": "DEPOSIT",
  "amount": 30000000,
  "currency": "VND",
  "paymentCode": "PGX7K2M91Q",
  "bankAccount": "0071000899999",
  "bankCode": "VCB",
  "accountHolderName": "PEGAXUS COMPANY",
  "qrUrl": "https://vietqr.app/img?...",
  "status": "PENDING",
  "expiresAt": "2026-10-20T12:00:00Z"
}
```

Không trả thông tin địa chỉ, số điện thoại, email hoặc dữ liệu nội bộ không cần thiết.

### 8.4. Xem trạng thái thanh toán

Có thể dùng cùng endpoint detail hoặc tách endpoint:

```http
GET /api/v1/public/payment-intents/{publicToken}/status
```

Response:

```json
{
  "status": "PARTIALLY_PAID",
  "expectedAmount": 30000000,
  "paidAmount": 10000000,
  "amountDue": 20000000,
  "updatedAt": "2026-10-11T14:20:40Z"
}
```

### 8.5. SePay webhook

```http
POST /api/v1/payments/webhooks/sepay
Authorization: Apikey {sepay_webhook_api_key}
Content-Type: application/json
```

Request model:

```json
{
  "id": 92704,
  "gateway": "Vietcombank",
  "transactionDate": "2026-10-11 14:20:33",
  "accountNumber": "0071000899999",
  "subAccount": "",
  "code": "PGX7K2M91Q",
  "content": "PGX7K2M91Q thanh toan",
  "transferType": "in",
  "description": "PGX7K2M91Q thanh toan",
  "transferAmount": 30000000,
  "accumulated": 105000000,
  "referenceCode": "FT24012345678"
}
```

Response thành công:

```http
HTTP/1.1 200 OK
Content-Type: application/json
```

```json
{
  "success": true
}
```

## 9. BE webhook processing

### 9.1. Thứ tự xử lý

1. Đọc raw request nếu cần xác minh HMAC.
2. Xác thực API Key hoặc HMAC.
3. Deserialize payload.
4. Kiểm tra `id` đã tồn tại chưa.
5. Kiểm tra `transferType == "in"`.
6. Kiểm tra `accountNumber` thuộc `AllowedAccountNumbers`.
7. Kiểm tra `code` không rỗng.
8. Tìm PaymentIntent theo `PaymentCode`.
9. Kiểm tra PaymentIntent chưa hết hạn hoặc bị hủy.
10. Kiểm tra số tiền giao dịch.
11. Tạo Receipt trong transaction.
12. Cập nhật `PaidAmount` của PaymentIntent.
13. Cập nhật trạng thái PaymentIntent.
14. Cập nhật trạng thái Invoice.
15. Commit transaction.
16. Trả `{ "success": true }`.

### 9.2. Xử lý webhook trùng

SePay có thể gửi lại cùng một giao dịch do retry hoặc gửi lại thủ công. Nếu `provider_transaction_id` đã tồn tại:

- Không tạo Receipt mới.
- Không cộng lại `PaidAmount`.
- Vẫn trả HTTP `200` và `{ "success": true }`.

### 9.3. Xử lý số tiền

```text
amountDue = ExpectedAmount - PaidAmount
```

| Tình huống | Xử lý |
|---|---|
| `transferAmount == amountDue` | Đánh dấu `PAID` |
| `transferAmount < amountDue` | Tạo Receipt, `PARTIALLY_PAID` |
| `transferAmount > amountDue` | Tạo bản ghi cần review, không tự động hoàn phần dư |
| PaymentIntent đã `PAID` | Không cộng tiền lần nữa |
| PaymentIntent hết hạn | Lưu giao dịch để review thủ công |
| Không tìm thấy `code` | Trả lỗi hoặc lưu unmatched transaction tùy cấu hình |

Không nên trả HTTP 4xx cho giao dịch hợp lệ nhưng chưa match được nếu muốn giữ log để đối soát. Có thể lưu vào bảng `UnmatchedPaymentTransaction`.

## 10. FE implementation

### 10.1. Màn hình Invoice

FE hiển thị nút `Thanh toán` khi:

- Invoice type là `DEPOSIT`, `FINAL` hoặc `SUPPLEMENTARY`.
- Status là `ISSUED`, `PARTIALLY_PAID` hoặc trạng thái backend cho phép.
- `amountDue > 0`.

Không hiển thị nút thanh toán cho `QUOTATION`, `PAID` hoặc `CANCELLED`.

### 10.2. Payment modal/page

Hiển thị:

- Tên loại chứng từ.
- Mã Booking.
- Số tiền cần trả.
- Tên ngân hàng.
- Số tài khoản.
- Tên chủ tài khoản.
- Nội dung chuyển khoản.
- QR.
- Countdown đến `expiresAt`.
- Trạng thái hiện tại.

Cho phép copy số tài khoản, số tiền và nội dung chuyển khoản.

Không cho FE tự sửa `amount`, `bankAccount` hoặc `description` sau khi BE tạo PaymentIntent.

### 10.3. Polling

Trong khi PaymentIntent ở `PENDING` hoặc `PARTIALLY_PAID`:

- Gọi status mỗi 3–5 giây.
- Dừng polling khi `PAID`, `EXPIRED` hoặc `CANCELLED`.
- Khi tab bị ẩn, tăng khoảng thời gian polling hoặc dừng tạm thời.
- Khi quay lại tab, gọi status ngay một lần.

Có thể dùng SignalR sau này, nhưng polling là đủ cho phiên bản đầu.

### 10.4. UX trạng thái

| Status | UI |
|---|---|
| `PENDING` | Hiển thị QR và “Đang chờ thanh toán” |
| `PARTIALLY_PAID` | Hiển thị đã nhận một phần và số tiền còn lại |
| `PAID` | Hiển thị thành công, khóa QR |
| `EXPIRED` | Hiển thị hết hạn, cho phép tạo PaymentIntent mới |
| `CANCELLED` | Hiển thị đã hủy, không cho thanh toán |
| `FAILED` | Hiển thị lỗi và cho phép thử lại nếu backend cho phép |

FE không hiển thị “thanh toán thành công” chỉ vì người dùng bấm “Tôi đã chuyển khoản”. Nút này chỉ có thể gọi lại API status.

## 11. Final invoice calculation

Ví dụ:

```text
Tổng dịch vụ:              100,000,000
Đã trả Deposit:              30,000,000
Còn phải trả Final:           70,000,000
```

Response cho màn hình Final:

```json
{
  "totalAmount": 100000000,
  "depositPaidAmount": 30000000,
  "finalInvoiceAmount": 100000000,
  "amountDue": 70000000
}
```

BE phải tính lại các giá trị này từ database trong cùng transaction khi tạo PaymentIntent. FE chỉ hiển thị kết quả.

## 12. Error codes

```text
PAYMENT_INTENT_NOT_FOUND
PAYMENT_INTENT_EXPIRED
PAYMENT_INTENT_CANCELLED
INVOICE_NOT_PAYABLE
PAYMENT_AMOUNT_INVALID
PAYMENT_CODE_INVALID
IDEMPOTENCY_KEY_REUSED
IDEMPOTENCY_REQUEST_IN_PROGRESS
SEPAY_UNAUTHORIZED
SEPAY_ACCOUNT_NOT_ALLOWED
SEPAY_TRANSACTION_DUPLICATE
SEPAY_TRANSACTION_UNMATCHED
SEPAY_TRANSACTION_AMOUNT_INVALID
PAYMENT_ALREADY_PAID
```

Webhook không trả dữ liệu nội bộ hoặc stack trace cho SePay.

## 13. Logging và monitoring

Nên log:

- `provider_transaction_id`.
- `reference_code`.
- `payment_code`.
- `payment_intent_id`.
- `invoice_id`.
- `transfer_amount`.
- Kết quả match.
- Lý do từ chối hoặc unmatched.

Không log API Token, Webhook API Key hoặc Webhook Secret.

Metric nên có số webhook nhận được, số webhook duplicate, số webhook unmatched, số PaymentIntent `PAID` và số giao dịch cần review.

## 14. Security checklist

- [ ] Webhook dùng HTTPS.
- [ ] Xác thực API Key hoặc HMAC.
- [ ] Không tin dữ liệu thanh toán từ FE.
- [ ] Whitelist `AllowedAccountNumbers`.
- [ ] Chỉ nhận `transferType = in`.
- [ ] Unique `provider_transaction_id`.
- [ ] PaymentCode ngẫu nhiên, không chứa PII.
- [ ] PaymentIntent có thời hạn.
- [ ] API Token chỉ nằm ở BE.
- [ ] Không trả secret trong API response.
- [ ] Transaction xử lý webhook là atomic.
- [ ] Có log unmatched transaction.
- [ ] Có cơ chế review giao dịch dư tiền.

## 15. Test cases bắt buộc

### Backend

- Tạo PaymentIntent cho `DEPOSIT` thành công.
- Không tạo PaymentIntent cho `QUOTATION`.
- Không tạo PaymentIntent vượt `amountDue`.
- Webhook API Key đúng được chấp nhận.
- Webhook API Key sai bị từ chối.
- Tài khoản ngoài whitelist bị từ chối.
- `transferType = out` không được ghi nhận là thanh toán.
- Webhook đúng tạo một Receipt `CONFIRMED`.
- Gửi cùng webhook hai lần với cùng `id` chỉ tạo một Receipt.
- Hai webhook khác `id` nhưng cùng PaymentCode tạo hai bản ghi và không cộng dư vào Invoice.
- Retry tạo PaymentIntent với cùng `Idempotency-Key` trả cùng PaymentIntent cũ.
- Dùng cùng `Idempotency-Key` cho body khác trả `409 IDEMPOTENCY_KEY_REUSED`.
- Hai request tạo PaymentIntent đồng thời không tạo hai PaymentIntent cho cùng key.
- Thanh toán một phần chuyển PaymentIntent sang `PARTIALLY_PAID`.
- Thanh toán đủ chuyển PaymentIntent sang `PAID`.
- Final trừ đúng tổng Deposit đã `CONFIRMED`.
- Giao dịch không có PaymentCode được đưa vào unmatched/review.
- Giao dịch dư tiền không tự động đánh dấu hoàn tất sai.

### Frontend

- Hiển thị đúng QR và thông tin chuyển khoản.
- Copy đúng account number, amount, description.
- Polling dừng khi đã `PAID`.
- Hiển thị đúng `PARTIALLY_PAID`.
- PaymentIntent hết hạn hiển thị nút tạo lại.
- Không hiển thị secret hoặc API Token.
- Refresh trang vẫn lấy đúng trạng thái từ BE.
- Không đánh dấu thành công khi chỉ bấm “Tôi đã chuyển khoản”.

## 16. Acceptance criteria

Tính năng được xem là hoàn thành khi:

1. Customer tạo được PaymentIntent cho Deposit hoặc Final.
2. FE hiển thị QR đúng số tiền và PaymentCode.
3. Customer chuyển khoản thành công.
4. SePay gọi webhook đến BE.
5. BE xác thực được nguồn gọi và tài khoản nhận tiền.
6. BE tạo đúng một Receipt cho giao dịch.
7. PaymentIntent và Invoice được cập nhật đúng trạng thái.
8. FE nhận được trạng thái `PAID` hoặc `PARTIALLY_PAID`.
9. Webhook gửi lại không tạo giao dịch trùng.
10. Final tính đúng số tiền sau khi trừ Deposit đã thanh toán.

## 17. Tài liệu SePay tham khảo

- [Tích hợp Webhook](https://docs.sepay.vn/tich-hop-webhooks.html)
- [Lập trình Webhook](https://docs.sepay.vn/lap-trinh-webhooks.html)
- [Tạo QR Code VietQR](https://docs.sepay.vn/tao-qr-code-vietqr-dong.html)
- [API tài khoản ngân hàng](https://docs.sepay.vn/oauth2/api-tai-khoan-ngan-hang.html)
- [Cấu hình mã thanh toán](https://docs.sepay.vn/cau-hinh-chung.html)
- [Tạo API Token](https://docs.sepay.vn/tao-api-token.html)
