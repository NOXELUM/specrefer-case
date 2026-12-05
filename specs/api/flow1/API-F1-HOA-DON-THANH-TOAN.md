---
id: API-F1-HOA-DON-THANH-TOAN
links:
  required_by:
    - ref: UC-18
      why: "IV1/IV2/IV3 lập và sửa hóa đơn"
    - ref: UC-19
      why: "IV7 phát hành hóa đơn"
    - ref: UC-20
      why: "IV4/IV5/IV6 xem danh sách và chi tiết hóa đơn"
    - ref: UC-21
      why: "IV8/IV11/IV12 thanh toán và xử lý webhook"
  related:
    - ref: API-F2-PRICE-LIST
      why: "Hóa đơn dùng bảng giá đang hoạt động"
---
# API-F1-HOA-DON-THANH-TOAN: 6. Hóa đơn & Thanh toán (UC-18, UC-19, UC-20, UC-21)
Nguồn: archive/split-sources/api/flow1.md:1545-2320
Mã endpoint: IV1, IV2, IV3, IV4, IV5, IV6, IV7, IV8, IV11, IV12
## 6. Hóa đơn & Thanh toán (UC-18, UC-19, UC-20, UC-21)

> Bổ sung phạm vi Hóa đơn & Thanh toán gắn với Booking/TransportPlan (`UC-18`–`UC-21`). Chỉ `LOGISTICS_MANAGER` được lập, sửa, phát hành và ghi nhận thanh toán thủ công; `CUSTOMER` chỉ xem hóa đơn đã phát hành của Booking mình và thanh toán trực tuyến (`IV11`).

### 6.1. Thông báo hóa đơn (BE tự ghi, không có endpoint)

Dùng cùng cơ chế SignalR (`NotificationService.Queue` → `SaveChanges` cùng transaction → `FlushAsync` sau khi commit) và `OutboxMessage` (Email + Web Notification). Người nhận chính là `Customer` của Booking (`notification_type = PAYMENT`, `ReferenceType = Invoice`, `ReferenceId = invoiceId`).

| API gây ra                                      | Người nhận | `Priority` | Title gợi ý        | `ActionUrl`                                                      | Nguồn                                                                          |
| ----------------------------------------------- | ---------- | ---------- | ------------------ | ---------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| API gây ra                                      | Người nhận | `Priority` | Title gợi ý        | `ActionUrl`                                                      | Nguồn                                                                          |
| ----------------------------------------------- | ---------- | ---------- | ------------------ | ---------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| IV7 phát hành `QUOTATION`                       | Customer   | `NORMAL`   | Quotation issued   | `/bookings/{bookingId}` (Booking Details của Customer, Flow 1) kèm `?invoiceId={invoiceId}` | UC-19 bước 6: "…Báo giá không yêu cầu thanh toán"                              |
| IV7 phát hành `DEPOSIT`/`FINAL`/`SUPPLEMENTARY` | Customer   | `HIGH`     | Invoice issued     | như trên                                                         | UC-19 bước 6: kèm `grandTotal`, `currency`, `dueDate`                          |
| IV7 phát hành `CREDIT_NOTE`                     | Customer   | `NORMAL`   | Credit note issued | như trên                                                         | UC-19 bước 6: số tiền ghi nhận chi trả/giảm trừ                                |
| IV8 ghi nhận thanh toán (LM)                    | Customer   | `NORMAL`   | Payment confirmed  | như trên                                                         | UC-21 ALT-01: kèm `receiptCode`, `amount`, `currency`                          |
| IV12 webhook thanh toán thành công              | Customer   | `NORMAL`   | Payment confirmed  | như trên                                                         | UC-21 bước 8: "Thanh toán trực tuyến cho hóa đơn … đã được xác nhận"           |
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
| R3  | **Điều kiện lập theo loại** (UC-18; các trạng thái UC ghi là của `Transport`, không phải `Booking`). Mọi loại: `Booking.status = APPROVED` (khi đó mới có `Transport`), nếu không `409 INVALID_BOOKING_STATUS`. Theo `Transport.status`, nếu không `409 INVALID_TRANSPORT_STATUS`: `QUOTATION` và `SUPPLEMENTARY` — `≠ CANCELLED`; `DEPOSIT` — `∈ {CREATED, PLANNING, READY}` (trước khi chạy); `FINAL` — `= COMPLETED` (và R4). |
| R4  | **Chống trùng (UC-18 EXC-04):** Booking đã có hóa đơn **cùng loại** ở `DRAFT`/`ISSUED`/`OVERDUE` → `409 INVOICE_ALREADY_EXISTS`. Riêng `FINAL`: đã có `FINAL` ở **bất kỳ** trạng thái ≠ `CANCELLED` (kể cả `PAID`) → `409 FINAL_INVOICE_ALREADY_EXISTS`; chỉ lập được `FINAL` mới khi mọi `FINAL` trước đã `CANCELLED`. `QUOTATION` đã `ISSUED` không được tạo trùng.                    |
| R5  | **Khấu trừ cọc (BR-003):** khi lập/sửa `FINAL`, BE tự thêm **một dòng cho mỗi `DEPOSIT` có `status = PAID`** của Booking: `itemType = OTHER`, `description = "Deposit deduction (INV-…)"`, `quantity = 1`, `price = −{totalAmount của DEPOSIT}` (số đã thanh toán, gồm thuế của chính `DEPOSIT`), `total = −{…}`, `note` giải thích tiền cọc không hoàn bằng tiền mặt. Client **không gửi, không sửa, không xóa** dòng này; BE bỏ qua dòng `isDepositDeduction` nếu FE lỡ gửi lại. Vì mỗi Booking chỉ có một `FINAL` chưa hủy (R4) nên một `DEPOSIT` không bị trừ hai lần. Dòng khấu trừ nằm trong tập dòng do server dựng của `FINAL` (R28). |
| R7  | **Báo giá (BR-005):** `QUOTATION` không yêu cầu thanh toán, không sinh biên nhận, không bị `OVERDUE`; `isPaymentRequired = false`; `dueDate` đóng vai trò "hạn hiệu lực báo giá".                                                                                                                                                                                                                                                                                            |
| R8  | **Dòng phí & tính tiền (server tính, không tin client; UC-18 AC-006):** mọi dòng LM nhập tay (chỉ `SUPPLEMENTARY` và `CREDIT_NOTE`; các loại còn lại do server dựng, R28) có `quantity` là số nguyên `≥ 1` và `price` là số nguyên VND `> 0`, nếu không `400 VALIDATION_ERROR`. `total = quantity × price`. `subtotal = Σ total` các dòng LM nhập (**không** gồm dòng khấu trừ cọc). `discount = 0`. `tax = subtotal × 20%` làm tròn half-up về số nguyên VND (ví dụ `2,5 → 3`); **riêng `CREDIT_NOTE` không tính thuế: `tax = 0`**. `depositDeduction = Σ` dòng khấu trừ (≤ 0). `grandTotal = subtotal + tax + depositDeduction` (lưu ở `Invoice.total_amount`). Nhờ vậy `FINAL` giảm đúng bằng tiền cọc đã trả (UC-18 AC-002). |
| R9  | **Khóa nội dung (UC-19 AC-004):** chỉ sửa được hóa đơn `DRAFT`; mọi trạng thái khác → `409 INVOICE_LOCKED` ở IV3. Phát hành đặt `status = ISSUED`, `issued_at = now()`, `employee_id = LM phát hành`.                                                                                                                                                                                                                                                                     |
| R10 | **Chỉ thanh toán toàn phần (BR-006):** `amount` bằng đúng `grandTotal`; khác → `422 PARTIAL_PAYMENT_NOT_SUPPORTED`. Mỗi hóa đơn tối đa **một** `Receipt` `CONFIRMED`; thanh toán xong chuyển thẳng `PAID`. Không dùng `PARTIALLY_PAID`.                                                                                                                                                                                                                                  |
| R12 | **`availableActions` theo người gọi:** *LM* — `EDIT`, `ISSUE` khi `DRAFT`; `RECORD_PAYMENT` khi `ISSUED`/`OVERDUE` và `type ≠ QUOTATION`; `CREATE_ANOTHER` luôn có. *Customer* — `PAY_NOW` khi `ISSUED`/`OVERDUE`, `type ∈ {DEPOSIT, FINAL, SUPPLEMENTARY}` và chưa có `Receipt` `CONFIRMED`; không thì `[]`.                                                                              |
| R13 | **Quá hạn:** job nền `InvoiceOverdueWorker` chạy **mỗi giờ** (và ngay khi ứng dụng khởi động); hóa đơn `ISSUED`, `type ≠ QUOTATION`, `dueDate` **trước thời điểm hiện tại** (so nghiêm ngặt: đúng thời điểm hạn vẫn còn đúng hạn) → `OVERDUE`, ghi `InvoiceStatusHistory` `MARK_OVERDUE`, `changed_by_account_id = null`, `previous_status = ISSUED`. Mỗi lượt tối đa 100 hóa đơn, chạy lại không làm gì thêm. Thông báo: Customer (web `HIGH` + email), mọi LM đang hoạt động (web `HIGH`); **riêng `CREDIT_NOTE`** là khoản công ty chi trả nên chỉ báo LM, không báo và không gửi email cho Customer. Hóa đơn `OVERDUE` vẫn thanh toán được; nếu Booking bị hủy theo UC-12 thì hệ thống chuyển sang `CANCELLED`. Không phải API. Chi tiết: `BACKGROUND_JOBS.md`. |
| R14 | **Atomic:** mỗi API ghi lưu `Invoice` + `InvoiceItem` + `Receipt` + `InvoiceStatusHistory` + `Notification`/`OutboxMessage` + hiệu ứng lên `TransportPlan` bằng **một** `SaveChanges`/transaction; lỗi thì rollback toàn bộ. `FlushAsync` đẩy SignalR chỉ chạy sau khi commit. `InvoiceStatusHistory` là append-only, không sửa/xóa.                                                                                                                         |
| R15 | **Hiệu ứng lên chuyến:** khi `DEPOSIT` chuyển `PAID` (IV8 hoặc IV12) → `TransportPlan` chưa hủy mới nhất của Booking `DRAFT`/`PENDING` → `APPROVED`, `approved_at = now()`, `approved_by_employee_id` = LM gọi (IV8) hoặc `null` (IV12, hệ thống tự duyệt). Chưa có plan thì bỏ qua, không lỗi.                                                                                                                   |
| R16 | **Dòng `EMERGENCY_COST`:** `FINAL` tự gồm **mỗi `EmergencyCostRequest` `APPROVED` của chuyến một dòng** (`itemType = EMERGENCY_COST`, `quantity = 1`, `price = approvedAmount`, `emergencyCostRequestId` = mã yêu cầu); còn yêu cầu chi phí `PENDING` thì chưa lập được `FINAL` (`422 PENDING_EMERGENCY_COSTS`). Mỗi yêu cầu chỉ nằm trong một hóa đơn `FINAL` chưa hủy; hủy `FINAL` nhả liên kết để lập lại được. Với `SUPPLEMENTARY` LM vẫn **nhập tay** dòng `EMERGENCY_COST` (`emergencyCostRequestId = null`). |
| R17 | **Thanh toán online (UC-21):** chỉ `DEPOSIT`/`FINAL`/`SUPPLEMENTARY` ở `ISSUED`/`OVERDUE`. IV11 tạo `Receipt` `PENDING`; **chỉ webhook hợp lệ (IV12) mới chuyển `Receipt` → `CONFIRMED` và hóa đơn → `PAID`**; redirect về FE không đủ để xác nhận. Webhook phải xác thực bằng header `X-Secret-Key` (SePay IPN, auth `SECRET_KEY`) và idempotent. Webhook báo thất bại/hết hạn → `Receipt` `FAILED`, hóa đơn giữ nguyên để trả lại.                                                                                     |
| R28 | **Công thức báo giá và dòng phí do server dựng:** `QUOTATION` (1–9 ngựa), `DEPOSIT`, `FINAL` **không nhận `items`** (gửi → `422 INVOICE_ITEMS_GENERATED`); server dựng dòng từ các dòng giá (`PriceListItem`) của **bảng giá đang active** trong DB (`PriceList`, quản lý qua UC-40, UC-41, xem `business/price-list.md`); bảng khởi tạo "Default price list" mang giá của `business/quotation.md`. **`QUOTATION`**: 9 dòng (với bảng mặc định) theo số ngựa `n` và số ngày vận chuyển `d`. `d` lấy từ `transitDays` client gửi (1–60); không có thì ngày đến − ngày đi + 1 của Booking (kẹp 1–60); không có nữa thì 2. Cước xe theo dòng xe S (1–3 ngựa), M (4–6), L (7–9) ×1; phụ phí khoang ×n; dinh dưỡng ×n×d; y tế ×n; dắt ngựa ×n; khử trùng xe ×1; hồ sơ ×1; khám BCP ×n; bảo hiểm ×n. `note` tự thêm câu cảnh báo "Additional costs may arise during the trip and will be added to the final invoice." **`DEPOSIT`**: **một dòng** `OTHER` "Deposit 40% of quotation INV-…" bằng 40% subtotal của `QUOTATION` đã phát hành (làm tròn số nguyên VND, tính trước thuế); thuế 20% cộng một lần ở hóa đơn cọc. (40% và 20% là `deposit_rate` và `tax_rate` của bảng giá active, mặc định 40 và 20.) **`FINAL`**: các dòng của `QUOTATION` đã phát hành, cộng dòng chi phí khẩn cấp đã duyệt (R16), cộng dòng khấu trừ cọc (R5). `DEPOSIT`/`FINAL` cần `QUOTATION` đã phát hành (`409 QUOTATION_REQUIRED`). **Số ngựa hợp lệ:** chỉ lập `QUOTATION` khi Booking `APPROVED` có 1–9 ngựa; ngoài khoảng này IV1/IV2/IV3 trả `422 HORSE_COUNT_UNSUPPORTED`, không có nhánh nhập tay. `transitDays` ngoài 1–60 → `400 VALIDATION_ERROR`. IV7 **tính lại** `DEPOSIT`/`FINAL` và so với bản nháp: khác → `409 INVOICE_SOURCE_CHANGED`. Bảng giá, công thức đầy đủ và ví dụ số: `business/price-list.md`, `business/quotation.md`, `Backend.Everything/clear-flow/COST_ESTIMATION_PROPOSAL.md`. |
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


### 6.5. Lập & sửa hóa đơn nháp (UC-18)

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
| 422  | `HORSE_COUNT_UNSUPPORTED`       | A quotation requires 1 to 9 horses in the approved booking                                             | IV1, IV2, IV3 (`QUOTATION` có số ngựa ngoài 1–9) |

`403 FORBIDDEN` message ở IV2: `Only Logistics Manager is authorized to create invoices.`

#### IV1. Kiểm tra điều kiện & xem trước dòng phí

UC-18 bước 3–4. FE gọi ngay khi LM chọn `type` trong form tạo, để (a) chặn sớm các lỗi R3/R4/R6, (b) lấy **dòng phí do server dựng** (R28) cho `QUOTATION`, `DEPOSIT`, `FINAL` và (c) biết có được sửa dòng hay không (`isLocked`). **Không ghi DB.** Với `SUPPLEMENTARY` và `CREDIT_NOTE`, `items` là `[]` vì LM tự nhập.

`GET /api/v1/bookings/{bookingId}/invoices/suggestion?type=DEPOSIT`

| Query         | Type    | Bắt buộc | Mô tả                                                                                 |
| ------------- | ------- | -------- | ------------------------------------------------------------------------------------- |
| `type`        | string  | Yes      | `invoice_type`                                                                        |
| `transitDays` | integer | No       | Chỉ có nghĩa với `QUOTATION`: số ngày vận chuyển 1–60 (R28). Ngoài khoảng → `400 VALIDATION_ERROR` |

`items` trả về: `QUOTATION` (1–9 ngựa) — 9 dòng của công thức; `DEPOSIT` — một dòng cọc 40%; `FINAL` — các dòng báo giá, dòng chi phí khẩn cấp đã duyệt (kèm `emergencyCostRequestId`) và mỗi `DEPOSIT` `PAID` một dòng khấu trừ (`isDepositDeduction = true`); `SUPPLEMENTARY`, `CREDIT_NOTE` — `[]`.

`isLocked = true` khi các dòng do server dựng (client không được gửi `items`); `false` khi LM nhập tay (`SUPPLEMENTARY`, `CREDIT_NOTE`). `pricing` là `null` với `SUPPLEMENTARY` và `CREDIT_NOTE`.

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

UC-18 bước 5–8, ALT-01 → ALT-03. Một transaction (R14): sinh `invoiceNumber`, **dựng dòng phí của `QUOTATION`/`DEPOSIT`/`FINAL` ở server (R28)** hoặc nhận dòng LM nhập (`SUPPLEMENTARY`, `CREDIT_NOTE`), tính tiền (R8), lưu `Invoice` (`status = DRAFT`, `employee_id` = LM gọi) + `InvoiceItem`, thêm dòng khấu trừ cọc nếu `FINAL` (R5), ghi `InvoiceStatusHistory` `CREATE` (`previous_status = null`, `new_status = DRAFT`).

`POST /api/v1/bookings/{bookingId}/invoices`

| Field                    | Type           | Bắt buộc   | Mô tả                                                                                                              |
| ------------------------ | -------------- | ---------- | ------------------------------------------------------------------------------------------------------------------ |
| `type`                   | string         | Yes        | `invoice_type`                                                                                                     |
| `dueDate`                | string (ISO 8601) | Yes     | Ngày giờ, nên có `Z` hoặc offset; không được ở quá khứ (R29)                                                       |
| `note`                   | string         | No         | `billing_note`. Không bắt buộc; `QUOTATION` được server thêm ghi chú cảnh báo                                                 |
| `transitDays`            | integer        | No         | Chỉ với `QUOTATION`: số ngày vận chuyển 1–60 (R28)                                                                 |
| `payment`                | object         | No         | ⏳ **P-01, P-02 — DB chưa thêm enum/field mới nên chưa xài được.** BE bỏ qua field này. Dạng định sẵn: `{ method, qrCodeUrl }` |
| `items`                  | array          | Chỉ `SUPPLEMENTARY`, `CREDIT_NOTE` (được rỗng) | **Không gửi** với `QUOTATION` 1–9 ngựa, `DEPOSIT`, `FINAL` (`422 INVOICE_ITEMS_GENERATED`). Rỗng thì vẫn lưu nháp được, nhưng IV7 sẽ từ chối. **Không** gửi dòng khấu trừ cọc |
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

UC-18 ALT-04. Chỉ khi `status = DRAFT` (R9). `type` **không đổi** được (gửi giá trị khác `400 VALIDATION_ERROR`). Với `SUPPLEMENTARY`, `CREDIT_NOTE`, `items` là **thay thế toàn bộ**: dòng có `invoiceItemId` = giữ và cập nhật, dòng không có = thêm mới, dòng cũ vắng mặt = xóa. Với `QUOTATION`, `DEPOSIT`, `FINAL`, **không gửi `items`** (`422 INVOICE_ITEMS_GENERATED`): BE **dựng lại** toàn bộ dòng theo báo giá, chi phí khẩn cấp đã duyệt và các `DEPOSIT` `PAID` tại thời điểm này (R28, R16, R5), nên bản nháp luôn phản ánh dữ liệu mới nhất; `transitDays` đổi được số ngày của `QUOTATION`. BE tính lại tiền (R8). Không ghi `InvoiceStatusHistory`; chỉ đổi `updated_at`.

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

### 6.6. Xem hóa đơn (UC-20)

| #   | API                             | Method & Endpoint                          | Role                                                          |
| --- | ------------------------------- | ------------------------------------------ | ------------------------------------------------------------- |
| IV4 | Danh sách hóa đơn toàn hệ thống | `GET /invoices`                            | LM                                                            |
| IV5 | Danh sách hóa đơn của Booking   | `GET /bookings/{bookingId}/invoices`       | LM (mọi Booking), CUS (Booking của mình)                      |
| IV6 | Chi tiết hóa đơn                | `GET /invoices/{invoiceId}`                | LM (mọi hóa đơn), CUS (hóa đơn đã phát hành của Booking mình) |

**Mapping lối vào UC-20:**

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
| 404  | `INVOICE_NOT_FOUND` | Invoice not found                   | IV6    | Không tồn tại, hoặc Customer gọi hóa đơn của Booking không thuộc mình (UC-20 EXC-01)          |
| 403  | `FORBIDDEN`         | Customer cannot view draft invoices | IV6    | Customer gọi hóa đơn của **chính mình** nhưng chưa từng phát hành (UC-20 EXC-02)              |
| 403  | `FORBIDDEN`         | Customer cannot access the invoice list | IV4 | Customer gọi `GET /invoices` (UC-20 EXC-03)                                                  |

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

### 6.7. Phát hành hóa đơn (UC-19)

| #   | API                | Method & Endpoint                      | Role |
| --- | ------------------ | -------------------------------------- | ---- |
| IV7 | Phát hành hóa đơn  | `POST /invoices/{invoiceId}/issue`     | LM   |

**Lỗi riêng:**

| HTTP | errorCode                    | Message                                                                                         | Khi nào                                                                                           |
| ---- | ---------------------------- | ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| 404  | `INVOICE_NOT_FOUND`          | Invoice not found                                                                               |                                                                                                   |
| 409  | `INVALID_INVOICE_STATUS`     | Invoice must be in DRAFT status to be issued                                                    | Không phải `DRAFT` (UC-19 EXC-01)                                                                 |
| 409  | `INVOICE_MODIFIED`           | The invoice was just modified. Please reload the page                                           | `lastUpdatedAt` lệch                                                                              |
| 409  | `DEPOSIT_DEDUCTION_CHANGED`  | The paid deposits changed after this draft was saved. Please open the draft and save it again   | `FINAL` nháp: tập `DEPOSIT` `PAID` khác với các dòng khấu trừ đang có                             |
| 409  | `INVOICE_SOURCE_CHANGED`     | The quotation or emergency costs changed after this draft was saved. Please open the draft and save it again | `DEPOSIT`/`FINAL` nháp: tổng dòng tính lại khác với bản nháp (báo giá hoặc chi phí khẩn cấp đổi sau khi lưu) |
| 422  | `EMPTY_INVOICE_ITEMS`        | The invoice must have at least one fee line before it can be issued                             | Không còn dòng phí nào ngoài dòng khấu trừ cọc (UC-19 EXC-02)                                     |
| 422  | `INVOICE_TOTAL_NOT_POSITIVE` | Invoice total must be greater than 0                                                            | `grandTotal ≤ 0` (ví dụ tiền cọc lớn hơn tổng phí sau thuế)                                       |

#### IV7. Phát hành hóa đơn

UC-19. Một transaction (R14): `status = ISSUED`, `issued_at = now()`, `employee_id` = LM gọi; khóa nội dung (R9); ghi `InvoiceStatusHistory` `ISSUE` (`DRAFT → ISSUED`); `Queue` thông báo + `OutboxMessage` email cho Customer. Phát hành **không** đổi `TransportPlan` (R15). Với `QUOTATION`, **không** đặt lịch quá hạn (UC-19 ALT-01). Với `DEPOSIT` và `FINAL`, BE **tính lại** dòng phí từ báo giá và chi phí khẩn cấp hiện tại rồi so với bản nháp (R28); lệch → `409 INVOICE_SOURCE_CHANGED`. Hóa đơn phát hành xong có hạn `dueDate` (R29); quá hạn thì job R13 chuyển `OVERDUE`.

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

### 6.8. Thanh toán & ghi nhận thanh toán (UC-21)

UC-21 có hai hình thức:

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
| 409  | `INVALID_INVOICE_STATUS`         | Cannot pay an invoice in status {status}                                                   | IV8, IV11  | `DRAFT`, `PAID`, `CANCELLED` (UC-21 EXC-02)                                      |
| 422  | `UNPAYABLE_INVOICE_TYPE`         | This invoice type cannot be paid                                                           | IV8, IV11  | `QUOTATION` (UC-21 EXC-01), và `CREDIT_NOTE` ở IV11 (khoản chi ra, không online). Kiểm **trước** `INVALID_INVOICE_STATUS` |
| 422  | `PARTIAL_PAYMENT_NOT_SUPPORTED`  | Only full payment of the invoice total is accepted                                         | IV8        | `amount ≠ grandTotal` (UC-21 EXC-03)                                             |
| 409  | `PAYMENT_IN_PROGRESS`            | A payment for this invoice is being processed                                              | IV9        | Đã chốt, (ghi ở Mục 8)                                                    |
| 502  | `PAYMENT_GATEWAY_ERROR`          | Payment gateway is unavailable. Please try again later                                    | IV11       | Gọi cổng thất bại; không tạo `Receipt`                                           |

#### IV8. Ghi nhận thanh toán thủ công

UC-21 ALT-01. FE khóa `amount` = `grandTotal` (VND); server **vẫn kiểm lại** (R10). Một transaction (R14):

1. Tạo `Receipt` `CONFIRMED`: `receiptCode` sinh tự động, `amount = grandTotal`, `confirmed_at = now()`. Các `Receipt` `PENDING` của hóa đơn (nếu có) **giữ nguyên**, không chuyển `FAILED`; webhook của chúng tới sau thì chỉ ghi log vì hóa đơn đã `PAID` (IV12).
2. `Invoice.status = PAID`, `paid_at = now()`.
3. Ghi `InvoiceStatusHistory` `RECORD_PAYMENT` (`previous_status` → `PAID`, `changed_by_account_id` = LM gọi).
4. Hiệu ứng (R15): `DEPOSIT` → `TransportPlan` `→ APPROVED` (`approved_by_employee_id` = LM gọi); `FINAL` → mở cổng lập `CREDIT_NOTE` (R6).
5. `Queue` thông báo + `OutboxMessage` email cho Customer.

Với `CREDIT_NOTE` (UC-21 mô tả công ty chi trả bồi thường), `paymentMethod` thường là `BANK_TRANSFER` và `transactionReference` là mã ủy nhiệm chi; `Receipt` thể hiện khoản chi ra cho Customer.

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

UC-21 Main Flow bước 1–5. Customer nhấn **[Thanh toán ngay]**. Một transaction (R14), sau đó gọi cổng:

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

UC-21 Main Flow bước 7–8, ALT-03, EXC-05. **Endpoint công khai: không có `Authorization: Bearer`**; xác thực bằng header `X-Secret-Key` khớp secret cấu hình ở SePay (R17). Đây là ngoại lệ duy nhất của Flow 1 so với quy ước 🔒.

`POST /api/v1/payments/webhook`

Header `X-Secret-Key` và body do SePay quy định (IPN; P-04). Chỉ nhận giao dịch `VND`: số tiền hoặc tiền tệ lệch `Receipt`/hóa đơn → `422 AMOUNT_MISMATCH`. Dữ liệu tối thiểu BE cần lấy từ payload: mã đơn (= `receiptCode`), mã giao dịch của cổng (→ `Receipt.transaction_reference`), số tiền, kết quả (thành công / thất bại / hết hạn).

**Xử lý** (idempotent theo `receiptCode`/mã giao dịch):

| Tình huống                                                        | Hành vi                                                                                                                                                                                                                          | Trả cổng                          |
| ----------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------- |
| `X-Secret-Key` sai/thiếu                                          | Không đổi dữ liệu, log cảnh báo bảo mật                                                                                                                                                                                         | `400 INVALID_SIGNATURE`           |
| Không tìm thấy `Receipt` theo mã đơn                              | Không đổi dữ liệu (đề xuất, P-04)                                                                                                                                                                                            | `404 RECEIPT_NOT_FOUND`           |
| Thành công, số tiền khớp `Receipt.amount`, `Receipt` `PENDING`    | Một transaction (R14): `Receipt` → `CONFIRMED`, `confirmed_at = now()`, `paid_at = now()`, lưu `transaction_reference`; `Invoice` → `PAID`, `paid_at = now()`; ghi `InvoiceStatusHistory` `RECORD_PAYMENT` với `changed_by_account_id = null`; hiệu ứng R15 (`DEPOSIT` → plan `APPROVED`, `approved_by_employee_id = null`); `Queue` thông báo + `OutboxMessage` email cho Customer | `200`                             |
| Thành công nhưng `Receipt` đã `CONFIRMED` (cổng gửi trùng)        | Không làm gì (UC-21 AC-002)                                                                                                                                                                                                      | `200`                             |
| Thất bại / hết hạn (UC-21 ALT-03)                                 | `Receipt` → `FAILED`; `Invoice` giữ nguyên `ISSUED`/`OVERDUE` để Customer trả lại                                                                                                                                                | `200`                             |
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
