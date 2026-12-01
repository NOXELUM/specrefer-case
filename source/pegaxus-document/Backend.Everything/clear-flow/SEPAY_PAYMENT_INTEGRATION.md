# SePay Payment Integration

## 1. Mục tiêu

Pegaxus dùng SePay để nhận thanh toán chuyển khoản cho các loại chứng từ:

- `DEPOSIT`: hóa đơn đặt cọc.
- `FINAL`: hóa đơn quyết toán cuối.
- `SUPPLEMENTARY`: hóa đơn phát sinh thêm.

`QUOTATION` chỉ là báo giá, không tạo yêu cầu thanh toán bắt buộc.

Luồng tổng quát:

```text
Invoice DEPOSIT/FINAL
        ↓
PaymentIntent
        ↓
QR hoặc payment page
        ↓
SePay webhook
        ↓
Receipt
        ↓
Cập nhật trạng thái Invoice
```

## 2. Setup trên SePay

### 2.1. Tài khoản ngân hàng

Cần liên kết tài khoản nhận tiền với SePay và lưu các thông tin:

```text
bank_account_id
account_number
account_holder_name
bank_code       // VCB, ICB...
bank_bin        // 970436...
```

`bank_account_id` là ID tài khoản trên SePay. `account_number` là số tài khoản nhận tiền.

Có thể dùng tài khoản ngân hàng chính cho toàn bộ giao dịch hoặc Virtual Account riêng cho từng đơn. Giai đoạn đầu nên dùng một tài khoản chính và mã thanh toán riêng cho từng PaymentIntent.

Tài liệu: <https://docs.sepay.vn/oauth2/api-tai-khoan-ngan-hang.html>

### 2.2. API Token

API Token dùng ở backend để:

- Lấy thông tin tài khoản ngân hàng.
- Lấy lịch sử giao dịch để đối soát.
- Quản lý webhook bằng API.

Không trả token cho frontend.

```env
SEPAY_API_TOKEN=
SEPAY_BANK_ACCOUNT_ID=
```

Tài liệu: <https://docs.sepay.vn/tao-api-token.html>

### 2.3. Mã thanh toán

Nên cấu hình tiền tố trên SePay:

```text
Prefix: PGX
Suffix: 8 ký tự chữ/số
Ví dụ: PGX7K2M91Q
```

Mã thanh toán phải được lưu trong database và liên kết với PaymentIntent. SePay có thể nhận diện mã này và gửi lại trong field `code` của webhook.

Tài liệu: <https://docs.sepay.vn/cau-hinh-chung.html>

## 3. Tạo QR

QR chuyển khoản có thể tạo bằng URL VietQR, không nhất thiết phải gọi API SePay:

```text
https://vietqr.app/img?acc=0071000899999&bank=VCB&amount=30000000&des=PGX7K2M91Q&template=compact&showinfo=true
```

Response đề xuất cho frontend:

```json
{
  "bankAccount": "0071000899999",
  "bankCode": "VCB",
  "amount": 30000000,
  "description": "PGX7K2M91Q",
  "qrUrl": "https://vietqr.app/img?...",
  "expiresAt": "2026-10-20T12:00:00Z"
}
```

| Field | Ý nghĩa |
|---|---|
| `bankAccount` | Số tài khoản nhận tiền hoặc số VA |
| `bankCode` | Mã ngân hàng như `VCB`, `ICB` hoặc BIN |
| `amount` | Số tiền cần thanh toán |
| `description` | Mã đối soát, ví dụ `PGX7K2M91Q` |
| `qrUrl` | URL ảnh QR trả cho frontend |

Nội dung chuyển khoản nên dùng chữ và số không dấu, không chứa thông tin nhạy cảm.

Tài liệu: <https://docs.sepay.vn/tao-qr-code-vietqr-dong.html>

## 4. Payment link

QR URL không phải payment page. Pegaxus nên tạo payment page riêng:

```text
GET /api/v1/payment-intents/{paymentIntentId}
```

Frontend có thể mở:

```text
https://app.pegaxus.com/pay/{publicToken}
```

Payment page hiển thị:

- Booking và Invoice.
- Số tiền cần thanh toán.
- Tên ngân hàng và số tài khoản.
- Nội dung chuyển khoản.
- QR Code.
- Trạng thái thanh toán.

API Token và logic xác thực giao dịch chỉ được xử lý ở backend.

## 5. Cấu hình webhook

Nên cấu hình webhook:

```text
Event: In_only
URL: https://api.pegaxus.com/api/v1/payments/webhooks/sepay
Authentication: API Key hoặc HMAC-SHA256
Content-Type: JSON
Verify payment: bật
Skip if no code: bật
```

Webhook URL phải public bằng HTTPS.

SePay hỗ trợ API Key, HMAC-SHA256, OAuth 2.0 hoặc không xác thực. Production nên dùng API Key hoặc HMAC-SHA256.

Tài liệu: <https://docs.sepay.vn/tich-hop-webhooks.html>

## 6. Payload webhook

Ví dụ payload:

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

Backend phải kiểm tra:

1. Header xác thực đúng.
2. `transferType == "in"`.
3. `accountNumber` đúng tài khoản nhận tiền.
4. `code` khớp PaymentIntent.
5. `transferAmount > 0`.
6. Giao dịch chưa từng xử lý.
7. Số tiền không vượt quá số tiền còn phải thu.
8. `id` hoặc `referenceCode` chưa tồn tại.

Webhook thành công phải trả:

```json
{
  "success": true
}
```

với HTTP `200` hoặc `201`, và xử lý trong 30 giây. Nếu không, SePay có thể retry webhook.

## 7. Mã dùng để đối soát

Đối chiếu chính bằng:

```text
PaymentIntent.PaymentCode ↔ Webhook.code
```

Nên lưu thêm:

```text
SePayTransactionId = webhook.id
ReferenceCode      = webhook.referenceCode
```

Không nên chỉ đối chiếu bằng số tiền hoặc nội dung mô tả.

Ví dụ giao dịch hợp lệ:

```text
PaymentCode:  PGX7K2M91Q
Webhook.code: PGX7K2M91Q
Amount:       30,000,000
TransferType: in
```

Sau khi xác thực thành công, backend tạo `Receipt` với trạng thái `CONFIRMED`.

## 8. Database đề xuất

### 8.1. PaymentIntent

Nên có bảng `PaymentIntent` để quản lý yêu cầu thanh toán:

```text
payment_intent_id
invoice_id
payment_code
expected_amount
paid_amount
currency
bank_account_id
bank_account
bank_code
qr_url
status
expires_at
created_at
updated_at
```

Trạng thái đề xuất:

```text
PENDING
PARTIALLY_PAID
PAID
EXPIRED
CANCELLED
```

### 8.2. Receipt

`Receipt` nên lưu thêm dữ liệu đối soát:

```text
provider
provider_transaction_id
reference_code
payment_code
gateway
account_number
transfer_type
transfer_amount
transaction_at
raw_payload
```

`provider_transaction_id` phải unique để chống xử lý trùng khi SePay gửi lại webhook.

## 9. Flow Deposit và Final

Ví dụ Booking có tổng giá trị `100,000,000 VND`.

### 9.1. Deposit

```text
Invoice.Type = DEPOSIT
Amount = 30,000,000
PaymentCode = PGXDEP123456
```

Khi nhận đủ tiền:

```text
Receipt.status = CONFIRMED
Deposit Invoice.status = PAID
```

### 9.2. Final

```text
Tổng giá trị dịch vụ: 100,000,000
Đã thanh toán tiền cọc: 30,000,000
Còn phải thanh toán: 70,000,000
```

Response nên thể hiện:

```json
{
  "totalAmount": 100000000,
  "depositPaidAmount": 30000000,
  "amountDue": 70000000
}
```

Không tính tiền còn lại từ frontend. Backend phải tính bằng tổng các `Receipt.CONFIRMED` của các Invoice `DEPOSIT` cùng `booking_id`.

## 10. Environment variables

```env
SEPAY_API_TOKEN=
SEPAY_BANK_ACCOUNT_ID=
SEPAY_BANK_ACCOUNT=
SEPAY_BANK_CODE=
SEPAY_WEBHOOK_URL=https://api.pegaxus.com/api/v1/payments/webhooks/sepay
SEPAY_WEBHOOK_API_KEY=
SEPAY_QR_BASE_URL=https://vietqr.app/img
SEPAY_PAYMENT_CODE_PREFIX=PGX
```

## 11. Phạm vi triển khai giai đoạn đầu

```text
Tài khoản ngân hàng chính
+ PaymentCode riêng cho từng PaymentIntent
+ QR VietQR
+ Payment page riêng của Pegaxus
+ Webhook API Key hoặc HMAC-SHA256
+ Receipt chống trùng giao dịch
```

Chưa cần tích hợp SePay eShop hoặc Virtual Account theo từng Booking ở giai đoạn đầu.
