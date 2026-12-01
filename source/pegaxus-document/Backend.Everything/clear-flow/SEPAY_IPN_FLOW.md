# SePay IPN ↔ Pegaxus: luồng thanh toán chuyển khoản

> **Cập nhật:** 16/10/2026. Mô tả đúng code BE hiện tại (`pegaxus-be`, nhánh `fix/167-change-flow-system`) và FE hiện tại (`pegaxus-fe`).
>
> **Phạm vi:** thanh toán online hóa đơn `DEPOSIT`, `FINAL`, `SUPPLEMENTARY` bằng chuyển khoản qua **SePay Payment Gateway**. Đây là API **IV11** (khởi tạo) và **IV12** (nhận IPN) trong `api-contract/flow6.md`.
>
> **Không nằm trong tài liệu này:** ghi nhận thanh toán thủ công của Logistics Manager (IV8). Hai tài liệu `SEPAY_PAYMENT_INTEGRATION.md` và `SEPAY_PAYMENT_IMPLEMENTATION_SPEC.md` mô tả một thiết kế khác (webhook giao dịch ngân hàng + `PaymentIntent`) **chưa được triển khai**. Xem [mục 9](#9-phân-biệt-ipn-và-webhook-giao-dịch-ngân-hàng).

## Mục lục

1. [IPN là gì](#1-ipn-là-gì)
2. [Các bên tham gia](#2-các-bên-tham-gia)
3. [Kỹ thuật được dùng](#3-kỹ-thuật-được-dùng)
4. [Luồng tổng thể](#4-luồng-tổng-thể)
5. [Bước 1: khởi tạo thanh toán (IV11)](#5-bước-1-khởi-tạo-thanh-toán-iv11)
6. [Bước 2: khách thanh toán trên SePay](#6-bước-2-khách-thanh-toán-trên-sepay)
7. [Bước 3: SePay gọi IPN, BE xử lý (IV12)](#7-bước-3-sepay-gọi-ipn-be-xử-lý-iv12)
8. [Trạng thái dữ liệu](#8-trạng-thái-dữ-liệu)
9. [Phân biệt IPN và webhook giao dịch ngân hàng](#9-phân-biệt-ipn-và-webhook-giao-dịch-ngân-hàng)
10. [Cấu hình](#10-cấu-hình)
11. [Chẩn đoán sự cố](#11-chẩn-đoán-sự-cố)
12. [Ví dụ thực tế (16/10/2026)](#12-ví-dụ-thực-tế-16102026)
13. [Ghi chú và giới hạn hiện tại](#13-ghi-chú-và-giới-hạn-hiện-tại)

---

## 1. IPN là gì

**IPN** (Instant Payment Notification) là cơ chế **máy chủ SePay gọi thẳng vào máy chủ Pegaxus** ngay khi khách hoàn tất thanh toán. Cách gọi là một HTTP `POST` kèm JSON mô tả đơn hàng và giao dịch. Cách mô tả của chính SePay trong trang cấu hình: *"IPN là cơ chế thông báo tức thì từ hệ thống thanh toán đến website của bạn khi khách hoàn tất giao dịch thanh toán."*

Điểm quan trọng nhất cần nhớ:

- **IPN là nguồn sự thật duy nhất để xác nhận đã nhận tiền.** Trình duyệt của khách bị chuyển về trang hóa đơn sau khi thanh toán, nhưng việc "quay về" đó **không** đổi trạng thái hóa đơn. Chỉ IPN hợp lệ mới đổi hóa đơn sang `PAID`.
- Lý do: trình duyệt do khách điều khiển (có thể đóng tab, sửa URL, giả mạo). IPN là cuộc gọi giữa hai máy chủ, được xác thực bằng khóa bí mật chỉ SePay và Pegaxus biết.
- IPN là **callback** (SePay chủ động gọi), không phải Pegaxus đi hỏi SePay. BE hiện **không** polling hay gọi API SePay để kiểm tra trạng thái.
- Trong code, endpoint nhận IPN vẫn có tên "webhook" (`POST /api/v1/payments/webhook`, `HandleWebhookAsync`, `WebhookRequest`, `SePayWebhookOptions`). Đây chỉ là tên đặt trong code; hành vi hoàn toàn là IPN.

## 2. Các bên tham gia

| Bên | Vai trò |
| --- | --- |
| **Customer (trình duyệt)** | Bấm "Pay now" trên FE, chuyển sang trang SePay, quét QR hoặc chuyển khoản bằng app ngân hàng. |
| **FE Pegaxus** (`pegaxus-fe`) | Gọi IV11, nhận `paymentUrl` và `checkoutFields`, tự tạo và gửi form `POST` sang SePay. Sau khi thanh toán, hiển thị trang chi tiết hóa đơn. |
| **BE Pegaxus** (`pegaxus-be`) | Tạo biên nhận `PENDING`, ký form checkout, nhận IPN, xác thực, đổi `Receipt`/`Invoice`, gửi thông báo và email. |
| **SePay Payment Gateway** | Hiển thị trang thanh toán (QR/chuyển khoản), phát hiện tiền về, gọi IPN. Có hai môi trường: sandbox và production. |
| **Ngân hàng** | Nhận tiền vào tài khoản của merchant đã liên kết với SePay. |
| **PostgreSQL** | Lưu `Invoice`, `Receipt`, `InvoiceStatusHistory`, `Notification`, `OutboxMessage`. |

## 3. Kỹ thuật được dùng

| Kỹ thuật | Dùng ở đâu | Mục đích |
| --- | --- | --- |
| **Form `POST` từ trình duyệt kèm chữ ký** | IV11 → FE → SePay | SePay yêu cầu khởi tạo checkout bằng form `POST` đã ký. Một `GET` redirect đơn thuần không bắt đầu được checkout. |
| **HMAC-SHA256 + Base64** | `PaymentGatewayService` | Ký các field của form bằng `SecretKey` của merchant để SePay biết form do Pegaxus tạo, không bị sửa số tiền hay mã đơn. |
| **Shared secret trong header `X-Secret-Key`** | `PaymentService` (IPN) | Xác thực cuộc gọi IPN (SePay cấu hình Auth Type = *Secret Key*). So sánh bằng `CryptographicOperations.FixedTimeEquals` trên hash SHA-256 của hai chuỗi để tránh tấn công timing. |
| **Mã biên nhận làm khóa đối soát** | `Receipt.receipt_code` ↔ `order_invoice_number` | Mỗi lần bấm "Pay now" sinh một biên nhận mã `RCP-YYYYMMDD-XXXX`. SePay gửi lại đúng mã này trong IPN. |
| **Transaction mức Serializable + khóa dòng** | IV11 và IV12 | Hai IPN trùng, hoặc IPN chạy cùng lúc với hủy hóa đơn / ghi nhận thủ công, không làm hỏng dữ liệu. |
| **Idempotency theo trạng thái biên nhận + mã giao dịch** | IV12 | SePay có thể gửi lại cùng một IPN; lần sau BE nhận biết đã xử lý và không làm gì thêm. |
| **Đối soát số tiền và tiền tệ** | IV12 | Chỉ xác nhận khi số tiền khớp `Receipt`, hóa đơn, và tiền tệ là `VND`. |
| **Transactional Outbox** | Email | Email được ghi vào `OutboxMessage` trong cùng transaction với việc đổi trạng thái; worker nền gửi sau. |
| **Queue thông báo, flush sau commit** | In-app + SignalR | Thông báo ghi cùng transaction; chỉ đẩy realtime sau khi commit thành công. |

## 4. Luồng tổng thể

```mermaid
sequenceDiagram
    autonumber
    actor C as Customer
    participant FE as FE Pegaxus
    participant BE as BE Pegaxus
    participant DB as PostgreSQL
    participant SP as SePay Gateway
    participant BK as Ngân hàng

    C->>FE: Bấm "Pay now"
    FE->>BE: POST /invoices/{id}/online-payments (IV11)
    BE->>DB: Tạo Receipt PENDING (RCP-...), các PENDING cũ → FAILED
    BE->>BE: Ký form (HMAC-SHA256)
    BE-->>FE: 201 { receipt, paymentUrl, checkoutFields }
    FE->>SP: Form POST (browser) tới paymentUrl
    SP-->>C: Trang thanh toán (QR / số tài khoản)
    C->>BK: Chuyển khoản
    BK-->>SP: Tiền về tài khoản merchant
    SP->>BE: POST /payments/webhook (IPN, header X-Secret-Key)
    BE->>DB: Kiểm tra, Receipt → CONFIRMED, Invoice → PAID, thông báo, email
    BE-->>SP: 200 OK
    SP-->>C: Chuyển về success_url (trang chi tiết hóa đơn)
    C->>FE: Mở trang hóa đơn
    FE->>BE: GET hóa đơn (IV6)
    BE-->>FE: status = PAID
```

Lưu ý thứ tự ở các bước 10–13: việc **chuyển trình duyệt về trang hóa đơn** và việc **SePay gọi IPN** là hai việc độc lập, có thể xảy ra theo thứ tự nào cũng được. Trong ví dụ thật ở [mục 12](#12-ví-dụ-thực-tế-16102026), IPN tới BE khoảng 3 giây sau khi tiền về.

## 5. Bước 1: khởi tạo thanh toán (IV11)

`POST /api/v1/invoices/{invoiceId}/online-payments` (chỉ `CUSTOMER`, hóa đơn thuộc booking của chính khách).

**Điều kiện** (trong một transaction Serializable, khóa dòng hóa đơn):

| Điều kiện | Lỗi nếu vi phạm |
| --- | --- |
| Hóa đơn thuộc khách và đã từng phát hành | `404 INVOICE_NOT_FOUND` |
| Loại là `DEPOSIT`, `FINAL` hoặc `SUPPLEMENTARY` | `422 UNPAYABLE_INVOICE_TYPE` |
| Trạng thái `ISSUED` hoặc `OVERDUE` | `409 INVALID_INVOICE_STATUS` |
| Chưa có biên nhận `CONFIRMED` | `409 INVALID_INVOICE_STATUS` |
| Tổng tiền > 0 | `422 INVOICE_TOTAL_NOT_POSITIVE` |
| Tiền tệ `VND`, số nguyên dương | `422 UNSUPPORTED_PAYMENT_CURRENCY` / `UNSUPPORTED_PAYMENT_AMOUNT` |
| SePay đã cấu hình | `503 PAYMENT_GATEWAY_NOT_CONFIGURED` |
| Tạo checkout lỗi | `502 PAYMENT_GATEWAY_ERROR` (rollback, không giữ biên nhận mới) |

**Xử lý:**

1. Các biên nhận `PENDING` cũ của hóa đơn chuyển `FAILED` (khách bấm "Pay now" lại thì phiên cũ bị thay).
2. Tạo `Receipt` mới: `status = PENDING`, `payment_method = BANK_TRANSFER`, `amount = Invoice.total_amount`, `receipt_code = RCP-YYYYMMDD-XXXX`.
3. Dựng form checkout và ký (xem bên dưới).
4. Commit rồi trả về cho FE.

**Các field của form** (thứ tự này được giữ nguyên khi ký và khi FE submit):

| Field | Giá trị |
| --- | --- |
| `merchant` | `SePayOptions:MerchantId` |
| `operation` | `PURCHASE` |
| `payment_method` | `BANK_TRANSFER` |
| `order_invoice_number` | mã biên nhận `RCP-...` |
| `order_amount` | số tiền, số nguyên (ví dụ `12000`) |
| `currency` | `VND` |
| `order_description` | `Invoice payment RCP-...` |
| `success_url`, `error_url`, `cancel_url` | cùng một URL: trang chi tiết hóa đơn của khách (lấy từ `InvoiceDetailsUrlTemplate`, thay `{bookingId}` và `{invoiceId}`) |
| `signature` | Base64(HMAC-SHA256(`SecretKey`, `"k1=v1,k2=v2,..."` của các field phía trên theo đúng thứ tự)) |

**Response `201`** gồm `receipt`, `paymentUrl` (SePay checkout: sandbox `https://pay-sandbox.sepay.vn/v1/checkout/init`, production `https://pay.sepay.vn/v1/checkout/init`) và `checkoutFields`. `paymentUrl` **không lưu vào DB**.

**Phía FE** (`PayNowButton.tsx`, `utils.ts → submitCheckoutForm`): tạo một `<form method="POST" action={paymentUrl}>` ẩn, thêm từng field dưới dạng `<input type="hidden">` theo đúng thứ tự BE trả, rồi `submit()`. Trình duyệt rời FE sang trang SePay.

## 6. Bước 2: khách thanh toán trên SePay

SePay hiển thị trang thanh toán (QR / số tài khoản nhận tiền / nội dung chuyển khoản). Khách chuyển khoản bằng app ngân hàng.

**Nội dung chuyển khoản do SePay quyết định**, không phải mã `RCP-...`. Ví dụ biên lai thực tế: `CUSTOMER PAY19616AD1E9CA92CAA ...`, trong đó `PAY19616AD1E9CA92CAA` là mã đơn của SePay (`order.order_id` trong IPN). Mã `RCP-...` đi riêng trong `order.order_invoice_number`. Vì vậy **không dùng nội dung chuyển khoản để đối soát** ở Pegaxus.

## 7. Bước 3: SePay gọi IPN, BE xử lý (IV12)

`POST /api/v1/payments/webhook`. Endpoint công khai: **không có `Authorization: Bearer`**, xác thực bằng header `X-Secret-Key`.

### 7.1 Request SePay gửi

```json
{
  "timestamp": 1792141803,
  "notification_type": "ORDER_PAID",
  "order": {
    "id": "<uuid của SePay>",
    "order_id": "PAY19616AD1E9CA92CAA",
    "order_status": "CAPTURED",
    "order_currency": "VND",
    "order_amount": "12000.00",
    "order_invoice_number": "RCP-20261016-5062",
    "order_description": "Invoice payment RCP-20261016-5062"
  },
  "transaction": {
    "transaction_id": "<mã giao dịch của SePay>",
    "transaction_type": "PAYMENT",
    "transaction_status": "APPROVED",
    "payment_method": "BANK_TRANSFER",
    "transaction_amount": "12000.00",
    "transaction_currency": "VND"
  }
}
```

(`transaction` ở trên là mô tả theo các field BE đọc; ảnh log thực tế chỉ chụp phần `order`. BE bỏ qua các field khác như `custom_data`, `user_agent`, `ip_address`.)

BE hỗ trợ hai loại thông báo: **`ORDER_PAID`** và **`TRANSACTION_VOID`**. SePay không có IPN riêng cho thất bại hay hết hạn, nên BE không dùng các trạng thái đó.

### 7.2 Thứ tự BE xử lý

| # | Kiểm tra / hành động | Kết quả trả SePay |
| --- | --- | --- |
| 1 | Chưa cấu hình `SePayWebhookOptions:SecretKey` | `503 PAYMENT_GATEWAY_UNAVAILABLE` |
| 2 | Header `X-Secret-Key` thiếu, lặp, hoặc sai | `400 INVALID_SIGNATURE` (không đổi dữ liệu, log cảnh báo) |
| 3 | Payload sai định dạng (thiếu field, `notification_type` lạ, `ORDER_PAID` mà `order_status ≠ CAPTURED` hoặc `transaction_status ≠ APPROVED`, tiền ≤ 0…) | `400 VALIDATION_ERROR` |
| 4 | Không tìm thấy `Receipt` theo `order_invoice_number` | `404 RECEIPT_NOT_FOUND` |
| 5 | Mở transaction Serializable, **khóa dòng hóa đơn**, nạp lại `Receipt` và `Invoice` | — |
| 6 | Biên nhận đã `REFUNDED` | Log để kế toán, `200` |
| 7 | Biên nhận đã `CONFIRMED`: cùng `transaction_id` và không phải void → **bỏ qua** (SePay gửi lại) | `200` |
| 7b | Đã `CONFIRMED` nhưng là `TRANSACTION_VOID` hoặc `transaction_id` khác → cảnh báo cho Logistics Manager đối soát tay (thông báo + email), không đổi hóa đơn | `200` |
| 8 | `TRANSACTION_VOID` trên biên nhận `PENDING` → `FAILED`, lưu `transaction_id` | `200` |
| 9 | Số tiền hoặc tiền tệ lệch (`order`, `transaction`, `Receipt`, `Invoice`, hoặc không phải `VND`) | `422 AMOUNT_MISMATCH` |
| 10 | Biên nhận `FAILED` mà đúng `transaction_id` đã bị void trước đó → không tin lần "paid" sau | `200`, log |
| 11 | Hóa đơn đã `PAID`/`CANCELLED`, hoặc đã có biên nhận `CONFIRMED` khác → tiền đã về nhưng hóa đơn không nhận được: cảnh báo đối soát tay | `200` |
| 12 | Loại hóa đơn không thanh toán online / trạng thái hóa đơn không hợp lệ / `transaction_id` đã ghi cho biên nhận khác | `422 UNPAYABLE_INVOICE_TYPE` / `409 INVALID_INVOICE_STATUS` / `409 TRANSACTION_ALREADY_PROCESSED` |
| 13 | **Thành công**, xem 7.3 | `200` |

### 7.3 Khi thành công (cùng một transaction)

1. `Receipt`: `status = CONFIRMED`, `transaction_reference = transaction_id`, `payment_method = BANK_TRANSFER`, `paid_at = confirmed_at = now`.
2. `Invoice`: `status = PAID`, `paid_at = now`.
3. `InvoiceStatusHistory` loại `RECORD_PAYMENT`, `changed_by_account_id = null` (hệ thống ghi, không phải một nhân viên).
4. Nếu là `DEPOSIT`: `TransportPlan` mới nhất chưa hủy ở trạng thái `DRAFT`/`PENDING` → `APPROVED` (`approved_by_employee_id = null`). Chưa có plan thì bỏ qua.
5. Ghi `Notification` "Payment confirmed" cho Customer (link tới hóa đơn dưới booking) và `OutboxMessage` email xác nhận.
   - Ghi thêm `Notification` "Payment received" **chỉ trong ứng dụng** (không email) cho **Logistics Manager được gán booking** (`Booking.AssignedEmployeeId`, tức LM đã duyệt booking). Hóa đơn cọc (kéo theo tự duyệt kế hoạch) có ưu tiên `HIGH` và ghi rõ kế hoạch đã được duyệt tự động; hóa đơn khác ưu tiên `NORMAL`. LM khác không nhận. LM được gán không còn hoạt động thì không báo cho ai. IPN gửi lặp (đã `CONFIRMED`) không tạo thêm thông báo.
6. `SaveChanges` → `Commit` → đẩy thông báo realtime (SignalR) sau commit.

### 7.4 Phản hồi và gửi lại

BE trả HTTP `200` kèm envelope chuẩn của API (`isSuccess: true`, `code: 200`, ...). Lỗi trả mã `4xx/5xx` kèm `errorCode`. SePay ghi lại HTTP status trong **Nhật ký IPN** của merchant. SePay có thể gửi lại khi không nhận được phản hồi thành công; vì BE idempotent (bước 7), việc nhận trùng không gây hại.

## 8. Trạng thái dữ liệu

```mermaid
stateDiagram-v2
    [*] --> PENDING: IV11 tạo biên nhận
    PENDING --> CONFIRMED: IPN ORDER_PAID hợp lệ
    PENDING --> FAILED: IV11 lần sau thay phiên cũ / IPN TRANSACTION_VOID
    FAILED --> CONFIRMED: IPN ORDER_PAID tới cho phiên cũ (tiền đã về)
    CONFIRMED --> [*]
```

- `FAILED` có thể xảy ra khi khách bấm "Pay now" lần hai (phiên cũ bị thay). Nếu khách thực ra vẫn trả bằng phiên cũ và IPN của phiên đó tới sau, BE vẫn xác nhận nó (tiền đã về thì hóa đơn phải phản ánh). Lệch hơn (đã có biên nhận khác `CONFIRMED`) thì chuyển sang đối soát tay.
- Hóa đơn: `ISSUED`/`OVERDUE` → `PAID` (một chiều). `REFUNDED` có trong enum DB nhưng Flow 6 không dùng.
- Một hóa đơn chỉ có tối đa **một** biên nhận `CONFIRMED`.

## 9. Phân biệt IPN và webhook giao dịch ngân hàng

SePay có **hai sản phẩm** thông báo, dễ nhầm:

| | **Payment Gateway IPN** (Pegaxus đang dùng) | **Webhooks giao dịch ngân hàng** (Pegaxus **không** dùng) |
| --- | --- | --- |
| Nơi cấu hình trên SePay | Cổng thanh toán → mục **IPN** | Menu **Webhooks** |
| Khi nào gửi | Đơn hàng của cổng thanh toán được `CAPTURED` | Có giao dịch tiền vào/ra trên tài khoản ngân hàng |
| Xác thực | `Secret Key` → header `X-Secret-Key` | Thường HMAC: `X-SePay-Signature: sha256=...`, `X-SePay-Timestamp` |
| Payload | `notification_type`, `order`, `transaction` | Dạng giao dịch ngân hàng (`transferType`, `transferAmount`, `referenceCode`...) |
| Khóa đối soát | `order.order_invoice_number` = mã `RCP-...` | Mã thanh toán trong nội dung chuyển khoản |
| BE Pegaxus | **Có xử lý** tại `POST /api/v1/payments/webhook` | **Không có endpoint xử lý** |

Nếu cấu hình cả hai cùng trỏ vào `/payments/webhook`, webhook ngân hàng sẽ bị BE từ chối với `400 INVALID_SIGNATURE` (thiếu `X-Secret-Key`) và liên tục báo lỗi trên SePay, dù IPN vẫn thành công. Đây là sự cố đã xảy ra ngày 16/10/2026 (xem mục 12). Cách xử lý: **tắt hoặc xóa webhook ngân hàng** nếu không cần.

## 10. Cấu hình

Các biến môi trường (đặt trên nơi chạy BE, ví dụ Render; mẫu nằm ở `.env.example` và `docker-compose.yml` của BE). **Không ghi giá trị thật vào tài liệu hay commit.**

| Biến | Ý nghĩa |
| --- | --- |
| `SePayOptions__MerchantId` | Mã merchant (cổng thanh toán). |
| `SePayOptions__SecretKey` | Khóa dùng để **ký form checkout** (HMAC-SHA256). |
| `SePayOptions__Environment` | `sandbox` hoặc `production` (chữ thường; giá trị khác BE báo lỗi). |
| `SePayOptions__InvoiceDetailsUrlTemplate` | URL FE khách quay về sau thanh toán. Phải có `{invoiceId}`, có thể có `{bookingId}`, phải là HTTPS (HTTP chỉ cho phép ở sandbox với địa chỉ loopback). Ví dụ dạng: `https://<fe-host>/bookings/{bookingId}/invoices/{invoiceId}`. |
| `SePayWebhookOptions__SecretKey` | Khóa **xác thực IPN** (`X-Secret-Key`). Phải **giống hệt** Secret Key khai báo ở trang IPN trên SePay. |

Trên SePay (mục cổng thanh toán → **IPN**):

- **IPN URL:** `https://<host-be>/api/v1/payments/webhook`.
- **Auth Type:** *Secret Key* (nhập đúng `SePayWebhookOptions__SecretKey`).
- **Content Type:** `application/json`.
- **Trạng thái:** bật *Kích hoạt IPN*.
- **Test Mode:** tắt khi chạy thật.

Hai Secret Key (`SePayOptions__SecretKey` để ký checkout, `SePayWebhookOptions__SecretKey` để xác thực IPN) là **hai khóa khác nhau về mục đích**, dù giá trị có thể trùng nhau tùy cách Hank đặt ở SePay.

**Mỗi merchant SePay chỉ có một IPN URL.** Vì vậy chỉ một môi trường BE (ví dụ `pegaxus-be` hay `pegaxus-be-dev`) nhận được IPN cho các thanh toán thật. FE, DB và IPN phải cùng trỏ một môi trường, nếu không IPN sẽ không tìm thấy biên nhận và trả `404 RECEIPT_NOT_FOUND`.

## 11. Chẩn đoán sự cố

| Dấu hiệu | Nguyên nhân thường gặp | Cách kiểm |
| --- | --- | --- |
| Khách đã chuyển tiền nhưng hóa đơn vẫn `ISSUED` | IPN chưa tới BE hoặc bị từ chối | SePay → cổng thanh toán → **Nhật ký IPN**: xem HTTP status và `order_invoice_number`. |
| IPN `400 INVALID_SIGNATURE` | `X-Secret-Key` ở SePay khác `SePayWebhookOptions__SecretKey` của BE, hoặc Auth Type không phải Secret Key | So khớp hai giá trị; hoặc request tới từ một webhook khác (mục 9). |
| IPN `404 RECEIPT_NOT_FOUND` | IPN trỏ môi trường BE khác với môi trường đã tạo biên nhận | So host trong IPN URL với `VITE_API_URL` của FE. |
| IPN `422 AMOUNT_MISMATCH` | Số tiền hoặc tiền tệ lệch; hóa đơn bị sửa số tiền sau khi tạo biên nhận | So `order_amount` với `Receipt.amount` và `Invoice.total_amount`. |
| IPN `503 PAYMENT_GATEWAY_UNAVAILABLE` | Chưa đặt `SePayWebhookOptions__SecretKey` | Kiểm biến môi trường. |
| IV11 trả `503 PAYMENT_GATEWAY_NOT_CONFIGURED` | Thiếu `MerchantId`/`SecretKey` | Kiểm `SePayOptions__*`. |
| IV11 trả `502 PAYMENT_GATEWAY_ERROR` | `Environment`, `InvoiceDetailsUrlTemplate` sai hoặc lỗi tạo form | Xem log BE (cảnh báo "Payment gateway failed for receipt ..."). |
| Webhook (menu Webhooks) báo lỗi nhưng hóa đơn đã `PAID` | Webhook ngân hàng trỏ nhầm vào endpoint IPN | Mục 9: tắt webhook đó. |
| Có thông báo "Payment needs reconciliation" cho Logistics Manager | Tiền về nhưng hóa đơn không nhận được (đã `PAID`/hủy, trùng giao dịch, hoặc SePay void sau khi đã xác nhận) | Đối chiếu sao kê ngân hàng, hoàn tiền hoặc đối soát thủ công. |

## 12. Ví dụ thực tế (16/10/2026)

Giờ theo UTC+7 (giờ hiển thị trên SePay và app ngân hàng).

| Giờ | Sự kiện |
| --- | --- |
| 16:10:02 | Khách chuyển 12,000 VND (mã giao dịch ngân hàng `FT26289948300629`, nội dung `CUSTOMER PAY19616AD1E9CA92CAA ...`). |
| 16:10:05 | **SePay gọi IPN** `ORDER_PAID`, `order_invoice_number = RCP-20261016-5062`, `order_amount = 12000.00`, `VND`. BE trả **HTTP 200**, kết nối "Thành công" (Nhật ký IPN #148208). Hóa đơn → `PAID`. |
| 16:10:33 | Webhook giao dịch ngân hàng `#58473` (cùng giao dịch #90452592) gọi cùng URL, BE trả `400 INVALID_SIGNATURE`. |
| 16:11:33 | SePay tự gửi lại webhook `#58473`, vẫn `400`. |

Kết luận: luồng thanh toán chính (IPN) hoạt động đúng. Lỗi 400 chỉ đến từ webhook ngân hàng cấu hình thừa (mục 9).

## 13. Ghi chú và giới hạn hiện tại

- **Chỉ VND, số nguyên.** Tiền tệ khác hoặc số lẻ bị từ chối ở cả IV11 và IV12.
- **Chỉ thanh toán toàn phần.** Không có thanh toán từng phần; một hóa đơn một biên nhận `CONFIRMED`.
- **`CREDIT_NOTE` và `QUOTATION` không thanh toán online** (khoản chi ra cho khách, hoặc báo giá).
- **FE không thấy polling** ở feature hóa đơn (đã tìm trong `src/features/invoice`). Sau khi quay về từ SePay, trang hóa đơn đọc trạng thái hiện tại; nếu IPN tới trễ hơn lúc trang tải xong, cần tải lại trang để thấy `PAID`.
- **Phụ thuộc môi trường:** Render gói miễn phí có thể "ngủ", làm IPN đầu tiên chậm. Cân nhắc khi test thanh toán thật.
- **Đổi tên cho đúng nghĩa (tùy chọn):** `webhook` → `IPN` trong tên class, method, doc. Giữ nguyên route `/payments/webhook` vì đã khai báo ở SePay.
- **Liên quan:** `api-contract/flow6.md` (IV11, IV12, quy tắc R14, R15, R17).
