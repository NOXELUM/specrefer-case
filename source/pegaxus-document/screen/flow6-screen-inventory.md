# Flow 6 — Danh sách Màn hình: Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị

> **Nguồn:** UC-62, UC-63, UC-64, UC-65, UC-66, UC-67, UC-68, UC-69, UC-70, UC-71, UC-72, UC-73, UC-74, UC-75, UC-77  
> **Source of Truth:** `dbdiagram/racehorse_transport_physical_erd_final_v9.dbml` (DB v9)  
> *(Lưu ý: Màn hình Biên bản Bàn giao UC-62 đã được đặc tả chi tiết tại tài liệu `flow4-flow62-screen-inventory.md` mục 7–10).*

---

## 1. Invoice List (Danh sách Hóa đơn)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`: Xem toàn bộ hóa đơn trên hệ thống, kể cả trạng thái `DRAFT`.

**Data cần có**
| Trường | Mô tả |
|---|---|
| `invoice_code` | Mã hóa đơn (`INV-YYYYMMDD-XXXX`) |
| `booking_code` | Mã booking tương ứng |
| `customer_name` | Tên khách hàng nhận hóa đơn |
| `type` | Loại hóa đơn (`QUOTATION`, `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`, `CREDIT_NOTE`) |
| `total_amount` | Tổng tiền (Số nguyên VND, BR-VND / X15) |
| `status` | Trạng thái (`DRAFT`, `ISSUED`, `PAID`, `OVERDUE`, `CANCELLED`) |
| `due_date` | Hạn thanh toán / hạn hiệu lực báo giá |
| `issued_at` | Thời điểm phát hành |

**Bộ lọc / Tìm kiếm**
- **Tìm kiếm tổng hợp (`search`)**: Tìm kiếm theo mã hóa đơn (`invoice_code`), mã booking (`booking_code`), hoặc tên khách hàng (`customer_name`)
- **Lọc theo loại hóa đơn (`type`)**: `QUOTATION`, `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`, `CREDIT_NOTE`
- **Lọc theo trạng thái (`status`)**: `DRAFT`, `ISSUED`, `PAID`, `OVERDUE`, `CANCELLED`
- **Lọc theo Kế hoạch vận chuyển (`transport_plan_id`)**: Hỗ trợ lọc theo chuyến khi điều hướng từ Transport Plans
- **Lọc theo khoảng ngày phát hành**: Từ ngày (`issued_from`) đến ngày (`issued_to`)
- **Lọc theo khoảng hạn thanh toán**: Từ ngày (`due_from`) đến ngày (`due_to`)
- **Sắp xếp (`sortBy`)**: Theo ngày tạo (`created_at`), ngày phát hành (`issued_at`), hạn thanh toán (`due_date`), hoặc tổng tiền (`total_amount`). Mặc định `created_at` giảm dần
- **Phân trang chuẩn**: `pageIndex`, `pageSize` (mặc định 20), `totalItems`, `totalPages`

**Các nút bấm / Action**
- **[+ Create Invoice]** — *(Bãi bỏ nút tạo hóa đơn tự do từ thanh công cụ Invoice List)*: Hóa đơn được tạo theo đúng ngữ cảnh nghiệp vụ: Hóa đơn cọc tự sinh từ Booking (Flow 1); Hóa đơn quyết toán cuối cùng (`FINAL`) do LM tạo trực tiếp từ màn hình **Transport Plan Details** (POST `/transport-plans/{id}/invoices/final`) khi chuyến vận chuyển `COMPLETED`.
- **[Xem chi tiết]** — Nhấn vào một dòng để mở màn hình Invoice Detail
- **Bộ lọc & Ô tìm kiếm (Filter & Search Bar)** — Tìm kiếm đa năng và áp dụng các bộ lọc theo tiêu chí trên

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Nhấn mục **"Invoices"** trên **Sidebar** (chỉ Logistics Manager thấy)
- Từ cột **Actions** của **Transport Plans List** → chọn **"View Invoices"**
- Từ **Transport Plan Details** → chuyển sang tab **"Invoices"**

---

## 2. Invoice Detail (Chi tiết Hóa đơn)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`: Xem mọi hóa đơn, kể cả `DRAFT`.
- `CUSTOMER`: Chỉ xem hóa đơn thuộc Booking của chính mình; **không thấy** hóa đơn `DRAFT` và hóa đơn bị hủy từ trạng thái `DRAFT`.

**Data cần có**

*Thông tin chung:*
| Trường | Mô tả |
|---|---|
| `invoice_code` | Mã hóa đơn |
| `type` | Loại hóa đơn |
| `status` | Trạng thái hiện tại (badge màu sắc) |
| `currency` | Tiền tệ: Cố định `VND` (số nguyên, không phần thập phân) |
| `due_date` | Hạn thanh toán / hạn hiệu lực báo giá |
| `issued_at` | Thời điểm phát hành |
| `paid_at` | Thời điểm thanh toán (nếu có) |
| `billing_note` | Ghi chú thanh toán |

*Thông tin Khách hàng:*
- Tên, email, số điện thoại của Customer nhận hóa đơn

*Thông tin Booking & Liên kết Kế hoạch vận chuyển:*
- `booking_code`, ngày xuất phát (`requested_departure_date`)
- Tuyến đường: Địa chỉ đi (`origin_address`, `origin_country`) → Địa chỉ đến (`destination_address`, `destination_country`)
- Chuyến vận chuyển liên kết (`Transport`): `transport_code`, trạng thái `status`
- Kế hoạch vận chuyển liên kết (`TransportPlan`): `plan_code`, trạng thái `status` kèm **nút/link điều hướng trực tiếp sang màn hình Chi tiết Kế hoạch vận chuyển (Transport Plan Details)**

*Danh sách dòng chi phí (InvoiceItem):*
| Trường | Mô tả |
|---|---|
| `item_type` | Loại phí (`TRANSPORT_FEE`, `HORSE_SERVICE_FEE`, `HANDLING_FEE`, `COMPLIANCE_FEE`, `OTHER`...) |
| `description` | Mô tả dòng phí |
| `quantity` | Số lượng |
| `unit_price` | Đơn giá |
| `line_amount` | Thành tiền (có thể âm cho dòng khấu trừ cọc) |
| `note` | Ghi chú dòng phí |

> **Đặc biệt:** Hóa đơn `FINAL` hiển thị rõ dòng khấu trừ đặt cọc (số tiền âm).  
> Hóa đơn `QUOTATION` hiển thị cảnh báo: *"Hóa đơn báo giá tham khảo - Không yêu cầu thanh toán"*.

*Tổng hợp tài chính:*
| Trường | Mô tả |
|---|---|
| `subtotal` | Tổng các dòng phí |
| `tax_amount` | Tiền thuế (cố định 20%) |
| `discount_amount` | Luôn = 0 (không có khuyến mãi) |
| `total_amount` | Thực tế cần thanh toán |

*Lịch sử thanh toán & Biên nhận:*
- `receipt_code`, `amount`, `payment_method`, `paid_at`, `status` (nếu đã có thanh toán)

**Các nút bấm / Action**

> **Cơ chế hiển thị nút bấm linh hoạt qua `availableActions`:** Backend trả về danh sách hành động hợp lệ cho người dùng hiện tại qua mảng `availableActions: ["EDIT", "ISSUE", "RECORD_PAYMENT", "CANCEL", "CREATE_ANOTHER", "PAY_NOW"]`. Frontend chỉ cần render các nút bấm tương ứng theo mảng này, đảm bảo UI luôn chuẩn 100% theo State Machine của Backend.

| Nút | Key trong `availableActions` | Điều kiện hiển thị | Dẫn đến |
|---|---|---|---|
| **[Edit Invoice]** | `EDIT` | Hóa đơn đang `DRAFT` (chỉ LM) | Màn hình Create/Edit Invoice (UC-67 ALT-04) |
| **[Issue Invoice]** | `ISSUE` | Hóa đơn đang `DRAFT` (chỉ LM) | Hộp thoại xác nhận phát hành (UC-68) |
| **[Thanh toán ngay (Pay Now)]** | `PAY_NOW` | Hóa đơn `ISSUED` hoặc `OVERDUE`, không phải `QUOTATION` (chỉ Customer) | Chuyển hướng Cổng thanh toán trực tuyến (UC-70) |
| **[Record Payment]** | `RECORD_PAYMENT` | Hóa đơn `ISSUED` hoặc `OVERDUE`, không phải `QUOTATION` (chỉ LM) | Form ghi nhận thanh toán thủ công (UC-70) |
| **[Cancel Invoice]** | `CANCEL` | Hóa đơn `DRAFT`, `ISSUED`, hoặc `OVERDUE`, chưa có Receipt CONFIRMED (chỉ LM) | Hộp thoại nhập lý do hủy (UC-71) |
| **[Create another invoice for this transport]** | `CREATE_ANOTHER` | Mọi trạng thái hợp lệ (chỉ LM) | Màn hình Create Invoice (UC-67) |
| **[Xem Transport Plan]** | *(Link điều hướng)* | Có Kế hoạch vận chuyển liên kết | Màn hình Transport Plan Details |
| **Tab [Status History]** | *(Tab điều hướng)* | Luôn hiển thị (LM + Customer) | Màn hình Invoice Status History (UC-72) |

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Invoice List** → nhấn vào bất kỳ dòng hóa đơn nào
- Từ **Booking Details** (tab "Invoices") → nhấn vào hóa đơn *(chỉ Customer)*
- Từ **Transport Plans List** → cột Actions → **"View Invoices"** → chọn hóa đơn
- Từ **Transport Plan Details** → tab "Invoices" → chọn hóa đơn

---

## 3. Create / Edit Invoice (Lập / Chỉnh sửa Hóa đơn)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER` (độc quyền). Mọi role khác bị từ chối `403 FORBIDDEN`.

**Data cần có**

*Thông tin ngữ cảnh (tự động lấy từ Booking, read-only):*
- `booking_code`, thông tin Transport liên kết, tên Customer

*Trường cần nhập / chọn:*
| Trường | Bắt buộc | Mô tả |
|---|---|---|
| `type` | ✅ | Loại hóa đơn (`QUOTATION`, `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`, `CREDIT_NOTE`) |
| `currency` | ✅ | Tiền tệ: Cố định `VND` (số nguyên, bỏ trường currency trong request body theo X15) |
| `due_date` | ✅ | Hạn thanh toán / hạn hiệu lực báo giá |
| `billing_note` | ❌ | Ghi chú thanh toán |

*Danh sách dòng phí (InvoiceItem) — Manager nhập thủ công:*
| Trường | Bắt buộc | Mô tả |
|---|---|---|
| `item_type` | ✅ | Loại phí |
| `description` | ✅ | Mô tả |
| `quantity` | ✅ | Số lượng > 0 |
| `unit_price` | ✅ | Đơn giá > 0 |
| `note` | ❌ | Ghi chú |

> **Lưu ý:** Nếu loại hóa đơn là `FINAL` và Booking đã có `DEPOSIT` trạng thái `PAID`, hệ thống tự động thêm dòng khấu trừ cọc (read-only, không xóa được).

*Tổng tiền (tính tự động, read-only):*
- `subtotal`, `tax_amount` (20% cố định), `discount_amount` (= 0), `total_amount`

*Cơ chế Chống ghi đè (lastUpdatedAt / Optimistic Locking):*
- Khi Manager mở chỉnh sửa hóa đơn nháp, hệ thống lưu giữ mốc thời gian `lastUpdatedAt`. Khi bấm lưu, hệ thống gửi kèm mốc thời gian này; nếu hóa đơn vừa được chỉnh sửa bởi một phiên làm việc khác, server trả lỗi `409 INVOICE_MODIFIED` và UI hiển thị cảnh báo: *"Hóa đơn vừa được cập nhật bởi một phiên làm việc khác. Vui lòng tải lại trang."*

**Các nút bấm / Action**
- **[+ Thêm dòng phí]** — Thêm một InvoiceItem mới vào danh sách
- **[Xóa]** (từng dòng phí) — Xóa dòng phí (không xóa được dòng khấu trừ cọc tự động)
- **[Lưu Nháp]** *(Save Draft)* — Lưu hóa đơn với trạng thái `DRAFT` (kèm `lastUpdatedAt` khi sửa); sinh `invoice_code` nếu là tạo mới
- **[Hủy]** *(Cancel)* — Bỏ qua, quay lại màn hình trước

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Invoice Detail** (trạng thái DRAFT) → nhấn **[Edit Invoice]**
- Từ **Invoice Detail** → nhấn **[Create another invoice for this transport]**
- Từ **Transport Plan Details** → nhấn nút **[Tạo Hóa đơn Cuối]** (`POST /transport-plans/{id}/invoices/final`) khi chuyến hoàn tất (`COMPLETED`)

---

## 4. Issue Invoice — Confirm Dialog (Hộp thoại Xác nhận Phát hành)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER` (độc quyền).

**Data cần có**
- Nội dung xác nhận phù hợp với loại hóa đơn:
  - `QUOTATION`: *"Hóa đơn báo giá sẽ được gửi đến Khách hàng để tham khảo và không thể chỉnh sửa sau khi phát hành. Xác nhận?"*
  - `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`: *"Hóa đơn thu tiền sẽ được gửi đến Khách hàng kèm hạn thanh toán và không thể chỉnh sửa sau khi phát hành. Xác nhận?"*
  - `CREDIT_NOTE`: *"Hóa đơn sẽ được gửi đến Khách hàng và không thể chỉnh sửa sau khi phát hành. Xác nhận?"*
- `invoice_code`, `type`, `total_amount`, `due_date`, `customer_name`
- `lastUpdatedAt`: Mốc thời gian cập nhật để chống ghi đè khi phát hành (nếu trạng thái vừa đổi sẽ báo `409 INVOICE_MODIFIED`)

**Các nút bấm / Action**
- **[Xác nhận]** *(Confirm)* — Phát hành hóa đơn (gửi kèm `lastUpdatedAt`); chuyển trạng thái sang `ISSUED`, khóa InvoiceItem, gửi notification & email cho Customer
- **[Hủy]** *(Cancel)* — Đóng hộp thoại, quay lại Invoice Detail

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Invoice Detail** (hóa đơn trạng thái `DRAFT`) → nhấn **[Issue Invoice]**

---

## 5. Payment & Record Payment (Thanh toán & Ghi nhận Thanh toán)

**Người được quyền truy cập**
- `CUSTOMER`: Thanh toán trực tuyến 100% qua Cổng thanh toán (Payment Gateway).
- `LOGISTICS_MANAGER`: Ghi nhận thanh toán thủ công (tiền mặt / chuyển khoản đối soát ngoài) hoặc chi trả bồi thường `CREDIT_NOTE`.
- Các role khác: Bị từ chối `403 FORBIDDEN`.

### A. Luồng Thanh toán Trực tuyến (dành cho Customer qua Payment Gateway)
- **Data cần có**: `invoice_code`, `total_amount`, `currency`, thông tin cổng thanh toán.
- **Cơ chế xử lý**:
  1. Khi Customer nhấn **[Thanh toán ngay]**, hệ thống tạo bản ghi `Receipt` với `status = PENDING`.
  2. Hệ thống gọi API Cổng thanh toán, chuyển hướng Customer sang trang thanh toán bảo mật.
  3. Customer hoàn tất giao dịch quét QR / thẻ.
  4. Cổng thanh toán gửi **Webhook (IPN)** về Backend kèm mã giao dịch `transaction_reference` 
  5. Sau khi Webhook trả về thành công và hợp lệ, hệ thống tự động cập nhật:
     - `Receipt.status = CONFIRMED`, `confirmed_at = now()`.
     - `Invoice.status = PAID`, `paid_at = now()`.
     - Ghi nhận `InvoiceStatusHistory` với `type = RECORD_PAYMENT`.

### B. Luồng Ghi nhận Thủ công (dành cho Logistics Manager)
- **Data cần có (read-only)**: `invoice_code`, `type`, `total_amount`, `currency`, `customer_name`, `booking_code`.
- **Trường ghi nhận thanh toán**:

| Trường | Bắt buộc | Ghi chú |
|---|---|---|
| `amount` | ✅ | Tự động khóa = `total_amount` (thanh toán toàn phần 100%) |
| `currency` | ✅ | Read-only, theo hóa đơn |
| `payment_method` | ✅ | `CASH`, `BANK_TRANSFER`, `OTHER` |
| `paid_at` | ✅ | Thời điểm giao dịch (mặc định `now()`) |
| `note` | ❌ | Ghi chú đối soát |
- **Action**: **[Xác nhận Thanh toán]** → Tạo `Receipt` với `status = CONFIRMED`, chuyển `Invoice` sang `PAID`, gửi thông báo cho Customer.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Khách hàng bấm **[Thanh toán ngay]** từ Invoice Detail hoặc Booking Details
- Logistics Manager bấm **[Record Payment]** từ Invoice Detail
- Cổng thanh toán gửi sự kiện Webhook callback về hệ thống

---

## 6. Cancel Invoice — Confirm Dialog (Hộp thoại Xác nhận Hủy Hóa đơn)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER` (độc quyền).

**Data cần có**
- `invoice_code`, `type`, `status` (trạng thái hiện tại)
- Cảnh báo: Chỉ hóa đơn chưa có thanh toán (`Receipt` CONFIRMED) mới được phép hủy (422 INVOICE_HAS_PAYMENT)

*Trường cần nhập:*
| Trường | Bắt buộc | Ghi chú |
|---|---|---|
| `cancellation_reason` | ✅ | Lý do hủy, tối thiểu 10 ký tự |

**Các nút bấm / Action**
- **[Xác nhận Hủy]** — Chuyển hóa đơn sang `CANCELLED`, ghi `InvoiceStatusHistory` với `type = CANCEL`; nếu hóa đơn đã `ISSUED`/`OVERDUE` thì gửi thông báo hủy cho Customer
- **[Hủy]** *(Cancel)* — Đóng hộp thoại, quay lại Invoice Detail

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Invoice Detail** (hóa đơn `DRAFT`, `ISSUED`, hoặc `OVERDUE`, chưa có Receipt CONFIRMED) → nhấn **[Cancel Invoice]**

---

## 7. Invoice Status History (Lịch sử Trạng thái Hóa đơn)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`: Xem toàn bộ lịch sử mọi hóa đơn, kể cả mốc `DRAFT`.
- `CUSTOMER`: Chỉ xem lịch sử hóa đơn thuộc Booking của mình; **không thấy** mốc `DRAFT` nội bộ và bản CANCEL từ DRAFT

**Data cần có**

*Danh sách bản ghi lịch sử (timeline), mỗi mốc gồm:*
| Trường | Mô tả |
|---|---|
| `type` | Loại hành động: `CREATE`, `ISSUE`, `RECORD_PAYMENT`, `MARK_OVERDUE`, `CANCEL` |
| `previous_status` | Trạng thái trước (null nếu là mốc đầu tiên) |
| `new_status` | Trạng thái mới đạt được |
| `changed_by` | Tên Manager thực hiện hoặc `"System"` (đối với `MARK_OVERDUE` tự động) |
| `reason` | Lý do (bắt buộc hiển thị nếu `type = CANCEL`) |
| `changed_at` | Thời điểm thay đổi (ngày giờ chính xác) |

*Sắp xếp:* Theo `changed_at` tăng dần (thứ tự thời gian phát sinh)

**Các nút bấm / Action**
- Màn hình này là **read-only** — không có action chỉnh sửa
- **[Quay lại]** / đóng tab — Trở về màn hình Invoice Detail

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Invoice Detail** → nhấn tab **"Lịch sử trạng thái" (Status History)**

---

## 8. Booking Details — Tab "Invoices" (Hóa đơn trong Chi tiết Booking — dành cho Customer)

> *Đây là điểm truy cập DUY NHẤT của Customer vào danh sách hóa đơn. Customer không có menu "Invoices" trên Sidebar.*

**Người được quyền truy cập**
- `CUSTOMER`: Chỉ xem hóa đơn thuộc Booking của chính mình, trạng thái từ `ISSUED` trở lên (`ISSUED`, `PAID`, `OVERDUE`, `CANCELLED` nếu đã từng phát hành). **Tuyệt đối không thấy** hóa đơn `DRAFT` và hóa đơn bị hủy từ trạng thái `DRAFT`.

**Data cần có**
| Trường | Mô tả |
|---|---|
| `invoice_code` | Mã hóa đơn |
| `type` | Loại hóa đơn |
| `total_amount` | Tổng tiền (Số nguyên VND) |
| `status` | Trạng thái hóa đơn |
| `due_date` | Hạn thanh toán / hạn hiệu lực |
| `issued_at` | Thời điểm phát hành |

**Các nút bấm / Action**
- **[Xem chi tiết]** — Nhấn vào một hóa đơn để mở màn hình **Invoice Detail** (read-only view cho Customer)
- Không có nút tạo mới, chỉnh sửa hay hủy (Customer không có quyền thực hiện các thao tác này)

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **My Bookings** (danh sách đơn hàng của Customer) → chọn một Booking → mở **Booking Details** → nhấn tab **"Invoices"**

---

## 9. Submit Handover Claim Form (Gửi Khiếu nại khi nhận Bàn giao Ngựa)

> *Biểu mẫu dành riêng cho Khách hàng trên Customer Portal để mở phiếu khiếu nại bồi thường trong vòng 24 giờ kể từ thời điểm ký nhận e-POD bàn giao cuối cùng (UC-63, BR-037).*

**Người được quyền truy cập**
- `CUSTOMER` (chủ sở hữu Booking tương ứng).

**Điều kiện mở form**
- Chuyến vận chuyển đã hoàn tất (`Transport.status = COMPLETED`).
- Biên bản bàn giao cuối cùng (`HandoverRecord` loại `DELIVERY`) có `status = COMPLETED`.
- Thời gian hiện tại nằm trong thời hạn 24 giờ tính từ `HandoverRecord.completed_at`.

**Data cần có (read-only snapshot)**
| Trường | Mô tả |
|---|---|
| `handover_code` | Mã biên bản bàn giao cuối cùng liên kết |
| `transport_code` | Mã chuyến vận chuyển |
| `booking_code` | Mã đơn đặt |
| `completed_at` | Mốc thời gian ký nhận e-POD |
| `claim_deadline` | Hạn chót nộp khiếu nại (`completed_at + 24 hours`) kèm đồng hồ đếm ngược (Countdown Timer) |

**Trường cần nhập**
| Trường | Bắt buộc | Kiểu / Lựa chọn | Ghi chú |
|---|---|---|---|
| `claim_type` | ✅ | Dropdown | `HORSE_INJURY`, `HORSE_HEALTH`, `LOSS`, `DAMAGE`, `DELAY`, `DOCUMENT_ISSUE`, `SERVICE_ISSUE`, `OTHER` |
| `title` | ✅ | Text (tối đa 200 ký tự) | Tiêu đề tóm tắt khiếu nại |
| `description` | ✅ | Textarea | Mô tả chi tiết tổn hại, sai lệch so với thỏa thuận vận chuyển |
| `requested_compensation_amount` | ❌ | Number (VND) | Số tiền đề xuất bồi thường (số nguyên VND, có thể để trống nếu chờ thương lượng) |
| `currency` | ✅ | Read-only | Cố định `VND` theo chuẩn BR-058 |
| `customer_note` | ❌ | Textarea | Nguyện vọng, yêu cầu hỗ trợ hoặc thời hạn mong muốn phản hồi |
| `evidence_note` | ❌ | Textarea | Ghi chú tài liệu/chứng cứ đính kèm (hóa đơn thú y điều trị, biên bản hiện trường...) |

> *(Lưu ý DB v9 SSOT: CSDL không lưu trữ bảng file ảnh/chứng từ khiếu nại riêng; việc trao đổi, đối chiếu chứng từ thú y chi tiết và thương lượng diễn ra ngoài hệ thống theo DB v9 Note 20)*.

**Các nút bấm / Action**
- **[Gửi Khiếu Nại (Submit Claim)]** — Tạo bản ghi `Claim` (`claim_code = CLM-YYYYMMDD-XXXX`, `status = PENDING`, `submitted_at = now()`), gửi thông báo khẩn tới Logistics Manager.
- **[Hủy]** — Đóng form, quay lại màn hình Chi tiết Booking.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Booking Details** (của Customer) → Tab **"Handover & Claims"** → Nhấn nút **[Gửi Khiếu Nại Bồi Thường]** (nút chỉ hiển thị và active trong vòng 24 giờ sau khi ký e-POD).

---

## 10. Claim List & Claim Detail / Resolution Modal (Danh sách & Xử lý Khiếu nại)

> *Màn hình tiếp nhận, đối soát và giải quyết khiếu nại của khách hàng dành cho Logistics Manager (UC-64).*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`: Xem toàn bộ khiếu nại, thương lượng và ban hành quyết định giải quyết (`ClaimResolution`).
- `CUSTOMER`: Chỉ xem danh sách và tiến độ xử lý khiếu nại của chính mình trên Customer Portal.

### A. Claim List (Danh sách Khiếu nại)

**Data cần có**
| Trường | Mô tả |
|---|---|
| `claim_code` | Mã định danh khiếu nại (`CLM-YYYYMMDD-XXXX`) |
| `booking_code` | Mã đơn đặt liên kết |
| `customer_name` | Tên khách hàng nộp khiếu nại |
| `claim_type` | Loại khiếu nại (`HORSE_INJURY`, `HORSE_HEALTH`, `LOSS`, `DAMAGE`, `DELAY`, `DOCUMENT_ISSUE`, `SERVICE_ISSUE`, `OTHER`) |
| `status` | Trạng thái (`PENDING`, `APPROVED`, `REJECTED`, `RESOLVED`, `CANCELLED`) |
| `requested_compensation_amount` | Số tiền khách hàng yêu cầu bồi thường (VND) |
| `approved_compensation_amount` | Số tiền bồi thường chính thức được duyệt (từ `ClaimResolution`) |
| `submitted_at` | Mốc thời gian gửi khiếu nại |

**Bộ lọc / Tìm kiếm**
- **Tìm kiếm tổng hợp**: Theo `claim_code`, `booking_code`, hoặc `customer_name`.
- **Lọc theo loại (`claim_type`)**: Các giá trị trong enum `claim_type`.
- **Lọc theo trạng thái (`status`)**: `PENDING`, `APPROVED`, `REJECTED`, `RESOLVED`, `CANCELLED`.
- **Lọc theo khoảng ngày nộp**: Từ ngày (`submitted_from`) đến ngày (`submitted_to`).
- **Phân trang chuẩn**: `pageIndex`, `pageSize` (mặc định 20), `totalItems`, `totalPages`.

**Các nút bấm / Action**
- **[Xem chi tiết & Xử lý]** — Nhấn vào dòng để mở modal/drawer xử lý khiếu nại.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Nhấn mục **"Claims"** trên **Sidebar** (Logistics Manager).
- Nhấn vào thông báo có khiếu nại mới từ Web Notification / Email.

---

### B. Claim Detail & Resolution Modal (Chi tiết & Giải quyết Khiếu nại)

**Data cần có (read-only)**
- Toàn bộ thông tin khiếu nại: `claim_code`, `customer_name`, `title`, `description`, `customer_note`, `evidence_note`, `requested_compensation_amount`.
- Dữ liệu đối soát liên kết:
  - Biên bản bàn giao `HandoverRecord`: Ghi chú hiện trạng ngựa (`horse_condition_note`), ghi chú sai lệch (`discrepancy_note`), chữ ký e-POD.
  - Tình trạng hóa đơn quyết toán (`Invoice` loại `FINAL`): Mã hóa đơn, trạng thái (`status`), tổng tiền, ngày thanh toán (`paid_at`).
  - Cảnh báo điều kiện tiên quyết: Nếu hóa đơn `FINAL` chưa ở trạng thái `PAID`, hiển thị nhãn cảnh báo: *"Hóa đơn FINAL chưa thanh toán (PAID). Chưa đủ điều kiện ban hành bồi thường qua hóa đơn ghi có CREDIT_NOTE (BR-057)."*

**Trường cần nhập khi ban hành giải quyết (`ClaimResolution`)**
| Trường | Bắt buộc | Kiểu / Lựa chọn | Ghi chú |
|---|---|---|---|
| `resolution_type` | ✅ | Dropdown | `COMPENSATION`, `PARTIAL_COMPENSATION`, `REFUND`, `SERVICE_RECOVERY`, `NO_COMPENSATION`, `OTHER` |
| `approved_compensation_amount` | ✅ (nếu bồi thường) | Number (VND) | Số tiền bồi thường chính thức sau đàm phán ngoài hệ thống |
| `resolution_summary` | ✅ | Textarea | Tóm tắt thỏa thuận thống nhất giữa hai bên (bắt buộc) |
| `corrective_action` | ❌ | Textarea | Hành động khắc phục / cải tiến dịch vụ |
| `internal_note` | ❌ | Textarea | Ghi chú nội bộ dành riêng cho LM |


**Các nút bấm / Action**
- **[Giải Quyết (Resolve Claim)]** — Tạo bản ghi `ClaimResolution` 1-1 với `Claim`, cập nhật `Claim.status = RESOLVED`, `resolved_at = now()`.
- **[Lập Hóa Đơn Bồi Thường (Tạo Credit Note)]** — Điều hướng sang UC-67 với form tạo `Invoice` loại `CREDIT_NOTE` (chỉ active khi `resolution_type` là `COMPENSATION`/`PARTIAL_COMPENSATION` VÀ hóa đơn `FINAL` của Booking đã `PAID` theo BR-057).
- **[Từ Chối Khiếu Nại (Reject)]** — Cập nhật `Claim.status = REJECTED`, yêu cầu nhập lý do từ chối.
- **[Hủy Khiếu Nại (Cancel)]** — Cập nhật `Claim.status = CANCELLED`, lưu `cancellation_reason` (khi khách hàng rút đơn).
-
---

## 11. Automated Completion Notification View (Thông báo Hoàn tất Chuyến & Giải phóng Xe)

> *Thành phần thông báo sự kiện mốc hoàn thành chuyến đi kích hoạt tự động sau khi ký e-POD giao ngựa thành công (UC-65).*

**Người được quyền truy cập**
- Hệ thống tự động đẩy qua WebSocket và Email tới: `CUSTOMER`, `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`.

**Nội dung hiển thị theo vai trò**
1. **Dành cho Khách hàng (`Customer`)**:
   - Web Notification Card & Email chúc mừng: "Chuyến vận chuyển [Mã chuyến] đã hoàn tất an toàn! Toàn bộ ngựa đua đã được bàn giao."
   - Nút hành động: **[Tải Biên Bản e-POD]**, **[Xem Chi Tiết Đơn Hàng]**.
   - Hướng dẫn quyền mở khiếu nại trong vòng 24 giờ nếu có tổn hại phát sinh (BR-037).
2. **Dành cho Quản lý Logistics (`Logistics Manager`)**:
   - Cảnh báo: "Chuyến [Mã chuyến] đã kết thúc. Vui lòng rà soát Báo cáo thu chi thực tế (UC-66) và tiến hành lập Hóa đơn quyết toán FINAL (UC-67)."
   - Nút hành động nhanh: **[Mở Báo Cáo Thu Chi]**, **[Lập Hóa Đơn Final]**.
3. **Dành cho Điều phối viên Đội xe (`Fleet Coordinator`)**:
   - Thông báo giải phóng phương tiện: Xe chuyên dụng [Biển số xe] đã tự động chuyển trạng thái `Vehicle.status = AVAILABLE` (hoặc `MAINTENANCE` nếu có lịch bảo trì).
4. **Dành cho Chuyên viên Thủ tục (`Transport Specialist`)**:
   - Nhắc nhở rà soát và đóng bộ hồ sơ pháp lý chuyến đi (`ComplianceDossier.status = CLOSED`).

---

## 12. Transport Financial Summary & Cost Breakdown (Báo cáo Thu chi Thực tế Chuyến đi)

> *Màn hình quản lý tổng hợp thu chi thực tế của chuyến vận chuyển, đóng vai trò là động cơ tính toán và đề xuất danh mục dòng phí cho hóa đơn quyết toán FINAL (UC-66, BR-058).*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER` (độc quyền xem và thao tác).

**Data cần có (`FinancialReport`)**

*Thông tin định danh:*
- `report_code`: Mã báo cáo tự sinh (`FR-YYYYMMDD-XXXX`)
- `transport_code`: Mã chuyến vận chuyển liên kết
- `currency`: Cố định `VND`

*4 Ô Chỉ số Tài chính Lớn (KPI Summary Cards):*
| Chỉ số | Trường DB | Công thức / Ý nghĩa |
|---|---|---|
| **Tổng tiền đã lập hóa đơn** | `total_invoiced_amount` | Tổng `total_amount` các hóa đơn `status != CANCELLED` |
| **Tổng tiền đã thu thực tế** | `total_paid_amount` | Tổng `amount` các biên nhận `Receipt.status = CONFIRMED` |
| **Tổng chi phí phát sinh khẩn cấp** | `total_emergency_cost` | Tổng `approved_amount` từ các `CostApprovalDecision` |
| **Dư nợ còn phải thu** | `outstanding_amount` | `total_invoiced_amount - total_paid_amount` |

*Bảng Phân rã Dòng phí Đề xuất cho Hóa đơn FINAL (Suggested Invoice Items Table):*
| Dòng phí đề xuất | Loại phí (`item_type`) | Căn cứ tính toán |
|---|---|---|
| Cước vận chuyển đường bộ theo tuyến | `TRANSPORT_FEE` | Theo cự ly các chặng `RoutePlanRoute` nội bộ |
| Cước thuê ngoài đối tác vận tải | `TRANSPORT_FEE` | Theo chi phí phà biển / đường bay từ `TransportProvider` |
| Phí dịch vụ chăm sóc đàn ngựa | `HORSE_SERVICE_FEE` | Số lượng ngựa `BookingHorse` $	imes$ Số ngày vận chuyển |
| Lệ phí kiểm dịch biên giới & hải quan | `COMPLIANCE_FEE` | Lệ phí nộp cơ quan chức năng theo `dossier_template_id` |
| Phụ thu chi phí khẩn cấp phát sinh | `EMERGENCY_COST` | Các khoản chi khẩn cấp đã duyệt được thỏa thuận tính cho khách |

*Ghi chú đánh giá tài chính:*
- `summary_note`: Ghi chú tổng kết của Logistics Manager về hiệu quả tài chính của chuyến.

**Các nút bấm / Action**
- **[Sử Dụng Đề Xuất Để Lập Hóa Đơn Final]** (Nút chính nổi bật) — Chuyển thẳng sang form tạo hóa đơn của UC-67 với toàn bộ dòng phí đề xuất được điền tự động và tự động trừ tiền cọc đã `PAID` (BR-056).
- **[Cập Nhật Dữ Liệu Thu Chi (Refresh Summary)]** — Quét lại CSDL và cập nhật các trường số tiền trong `FinancialReport`.
- **[Lưu Ghi Chú Đánh Giá]** — Lưu nội dung trường `summary_note`.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ màn hình **Transport Plan Details** hoặc **Transport Details** → Chọn tab **"Financial Summary"** (Thu Chi).
- Nhấn vào thông báo hoàn tất chuyến từ UC-65.

---

## 13. On-Time Delivery Report (Báo cáo Tỷ lệ Đúng giờ — OTD)

> *Màn hình báo cáo phân tích hiệu suất giao ngựa đúng hẹn và phân tích nguyên nhân chậm trễ trên Desktop (UC-73).*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`.

**Bộ lọc dữ liệu**
- **Khoảng thời gian**: Tuần này, Tháng này, Quý này, Năm nay, Tùy chọn khoảng ngày.
- **Tuyến đường / Cặp quốc gia**: Lọc theo `Route` hoặc Quốc gia đi → Quốc gia đến.
- **Đối tác vận chuyển bên ngoài (`TransportProvider`)**: Hãng bay, hãng phà thuê ngoài.
- **Tài xế phụ trách**: Lọc theo tài xế nội bộ (`driver_employee_id`).

**Data cần có & Trực quan hóa**
1. **Khối Chỉ số Tổng quan (KPI Cards)**:
   - *Tỷ lệ đúng giờ tổng thể (% OTD)*: `(Số chuyến đúng giờ / Tổng số chuyến hoàn thành) * 100%` (màu xanh nếu $\ge 90\%$, màu đỏ nếu $< 85\%$).
   - *Tổng số chuyến hoàn thành trong kỳ*.
   - *Số chuyến đúng giờ* (đến trước hoặc trễ dưới 60 phút dung sai theo BR-036).
   - *Số chuyến trễ hạn* (trễ trên 60 phút).
   - *Thời gian trễ trung bình trên mỗi chuyến trễ* (phút hoặc giờ).
2. **Biểu đồ Đường (Trend Line Chart)**: Biểu diễn xu hướng OTD theo tuần/tháng, so sánh với mốc cam kết chất lượng dịch vụ (SLA: 92%).
3. **Biểu đồ Tròn (Donut Chart)**: Phân bố mức độ trễ: Đúng giờ ($\le 60$p), Trễ nhẹ (1–3h), Trễ nghiêm trọng ($> 3$h).
4. **Biểu đồ Cột (Bar Chart)**: Nguyên nhân chậm trễ hàng đầu:
   - Tắc nghẽn kiểm dịch BCP / Hải quan.
   - Hỏng hóc phương tiện giao thông (từ `IncidentReport`).
   - Thời tiết xấu / Tắc đường cao tốc.
   - Sự cố y tế ngựa cần sơ cấp cứu.
5. **Bảng Dữ liệu Chi tiết Chuyến đi (Detailed Table)**:
   - `transport_code`, `customer_name`, Tuyến đường, Thời gian dự kiến (`TransportPlan.planned_end_at`), Thời gian thực tế (`Transport.actual_arrival_at`), Chênh lệch (+/- phút), Trạng thái OTD badge.

**Các nút bấm / Action**
- **[Xuất Báo Cáo (Export)]** — Xuất file định dạng Excel (`.xlsx`) hoặc tài liệu báo cáo PDF.
- **[Xem chi tiết chuyến]** — Nhấp vào dòng để mở màn hình giám sát hành trình (UC-49).

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Sidebar** → Mục **"Reports & Analytics"** → Tab **"On-Time Delivery (OTD)"**.

---

## 14. Incident Frequency & Claim Rate Report (Báo cáo Tần suất Sự cố & Tỷ lệ Khiếu nại)

> *Màn hình báo cáo phân tích quản trị rủi ro an toàn vận chuyển, thống kê sự cố xe, sự cố sức khỏe ngựa và tỷ lệ phát sinh khiếu nại bồi thường (UC-74).*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`.

**Bộ lọc dữ liệu**
- **Khoảng thời gian**: Tháng này, Quý này, Năm nay, Tùy chọn ngày.
- **Tuyến đường vận chuyển**: Lọc theo tuyến đường cụ thể.
- **Phân loại sự cố (`category`)**: `VEHICLE`, `HORSE_HEALTH`, `BOTH`, `ROUTE_CHANGE`.

**Data cần có & Trực quan hóa**
1. **Khối Chỉ số Cốt lõi (KPI Cards)**:
   - *Tổng số sự cố phát sinh*: Tổng số vụ việc ghi nhận.
   - *Tỷ lệ chuyến có sự cố (%)*: `(Số chuyến có sự cố / Tổng số chuyến hoàn thành) * 100%`.
   - *Tỷ lệ chuyến có khiếu nại (% Claim Rate)*: `(Số chuyến có Claim / Tổng số chuyến hoàn thành) * 100%`.
   - *Tổng chi phí khẩn cấp đã phê duyệt*: `SUM(CostApprovalDecision.approved_amount)` (VND).
2. **Biểu đồ Phân bổ Loại Sự cố (Incident Category Breakdown)**:
   - Sự cố phương tiện: Hỏng máy, thủng lốp, hỏng điều hòa nhiệt độ, tai nạn va quẹt.
   - Sự cố sức khỏe ngựa: Đau bụng Colic, mất nước, chấn thương, sốt cao, căng thẳng quá mức.
3. **Biểu đồ Phân bổ Loại Khiếu nại (Claim Type Breakdown)**: Tỷ lệ khiếu nại theo chấn thương, trễ giờ, mất mát trang thiết bị, giấy tờ kiểm dịch.
4. **Bảng Chi tiết Sự cố trong Kỳ**:
   - `incident_code`, `transport_code`, Ngày xảy ra (`occurred_at`), Địa điểm, Phân loại, Mức độ (`severity`), Trạng thái (`status`), Chi phí khẩn cấp đã duyệt, Khiếu nại liên quan (`claim_code` nếu có).

**Các nút bấm / Action**
- **[Xuất Báo Cáo Rủi Ro]** — Xuất file Excel / PDF phục vụ báo cáo an toàn và đàm phán hợp đồng bảo hiểm.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Sidebar** → Mục **"Reports & Analytics"** → Tab **"Incident & Claim Frequency"**.

---

## 15. Transit Time & Delay Benchmark Report (Báo cáo So sánh Thời gian Vận chuyển & Độ trễ)

> *Màn hình báo cáo thống kê so sánh thời gian di chuyển thực tế so với kế hoạch ban đầu, tập trung vào 2 chỉ số thực chiến cốt lõi (UC-75).*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`.

**Bộ lọc dữ liệu**
- **Khoảng thời gian**: Tháng này, Quý này, Năm nay, Tùy chọn ngày.
- **Tuyến đường / Cặp quốc gia**: Lọc theo tuyến (`Route`) hoặc Cặp quốc gia vận chuyển (UK $\leftrightarrow$ France, France $\leftrightarrow$ Germany...).

**Data cần có & 2 Chỉ số Cốt lõi**
1. **Chỉ số 1: Tỷ lệ giữa thời gian thực tế so với thời gian ước tính (Actual vs Estimated Duration Ratio %)**:
   - Số giờ thực tế: `(Transport.actual_arrival_at - Transport.actual_departure_at)` tính theo giờ.
   - Số giờ ước tính: `RoutePlan.estimated_duration_minutes / 60`.
   - Công thức: `(Số giờ thực tế / Số giờ ước tính) * 100%`.
   - Diễn giải trực quan: $\le 100\%$ (màu xanh: nhanh hơn hoặc đúng tiến độ dự toán), $> 100\%$ (màu cam/đỏ: hành trình bị kéo dài quá kế hoạch).
2. **Chỉ số 2: Trung bình số ngày đến muộn (Average Delay Days — hỗ trợ giá trị âm/dương)**:
   - Số ngày chênh lệch từng chuyến: `(Transport.actual_arrival_at - TransportPlan.planned_end_at) / 24 giờ`.
   - Giá trị **dương ($> 0$)**: Đến muộn hơn thỏa thuận (ví dụ: $+1.2$ ngày).
   - Giá trị **âm ($< 0$)**: Đến sớm hơn thỏa thuận (ví dụ: $-0.5$ ngày).
   - Giá trị **$0$**: Đến chính xác giờ cam kết.
   - Thước đo trung bình toàn kỳ: `SUM(Số ngày đến muộn) / n`.
3. **Bảng Đối chiếu Thời gian theo Cặp Tuyến đường (Route Benchmark Table)**:
   - Cột: `Tuyến đường / Cặp quốc gia`, `Số chuyến thực hiện`, `Cự ly trung bình (km)`, `Thời gian ước tính (giờ)`, `Thời gian thực tế trung bình (giờ)`, `Tỷ lệ Thực tế/Ước tính (%)`, `Trung bình số ngày đến muộn (ngày)`.

**Các nút bấm / Action**
- **[Xuất Báo Cáo Đối Soát Tuyến]** — Xuất file Excel / PDF phục vụ tối ưu hóa lịch trình và điều chỉnh cam kết thời gian ETA với khách hàng.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Sidebar** → Mục **"Reports & Analytics"** → Tab **"Transit Time & Delays"**.

---

## 16. Transport Audit History & Archival Package Export (Tra cứu & Xuất Lịch sử Lưu trữ Kiểm toán)

> *Màn hình tra cứu toàn diện tiến trình lịch sử số hóa và xuất khẩu trọn gói hồ sơ lưu trữ vận chuyển có xác thực điện tử SHA-256 phục vụ bảo hiểm, hải quan và giải trình pháp lý quốc tế (UC-77).*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER` (độc quyền truy cập toàn quyền).
- `CUSTOMER`: Chỉ xem lịch sử tóm tắt thu gọn của chuyến xe thuộc Booking của mình (ẩn toàn bộ chi phí nội bộ và ghi chú bí mật kinh doanh).

**Thanh công cụ Tìm kiếm Nâng cao**
- Ô tìm kiếm đa năng: Nhập mã số vi chíp ngựa 15 chữ số (`microchip_number`), số hộ chiếu ngựa (`passport_number`), tên ngựa đua (`horse_name`), mã đơn đặt (`booking_code`), hoặc mã chuyến (`transport_code`).

**Giao diện Dòng thời gian Kiểm toán Tổng thể (Master Audit Timeline — 6 Khối Thông Tin)**
- **Khối 1 — Hồ sơ Đơn hàng & Khách hàng**: Hợp đồng dịch vụ, thông tin chủ ngựa, lịch sử đổi trạng thái đơn từ `BookingStatusHistory`.
- **Khối 2 — Hồ sơ Lý lịch Cá thể Ngựa**: Mã vi mạch, số hộ chiếu FEI, giống ngựa, màu lông, giới tính, chiều cao, cân nặng thời điểm vận chuyển (`Horse`).
- **Khối 3 — Kế hoạch & Điều phối Vận tải**: Lộ trình các chặng `RoutePlanRoute`, xe chuyên dụng `Vehicle`, đối tác thuê ngoài `TransportProvider`, danh sách nhân sự phân công `EmployeeTransportPlan`.
- **Khối 4 — Bộ Hồ sơ Pháp lý & Chứng từ Biên giới**:
  - Hồ sơ pháp lý `ComplianceDossier` (gồm cả bộ `MAIN` và bộ `EXTRA` nếu có lộ trình quay đầu RETURN).
  - Toàn bộ giấy phép, kết quả kiểm dịch BCP (`QuarantineProof`) kèm tên Bác sĩ Thú y chính thức, kết quả thông quan hải quan (`CustomsClearanceProof`) kèm mã MRN và luồng hải quan.
  - Nhật ký kiểm toán hồ sơ bất biến từ `AuditDossier`.
- **Khối 5 — Dòng Thời gian Vận hành & Nhật ký Y tế Sinh hiệu**:
  - Biên bản bàn giao xuất phát `PICKUP`, các biên bản trung gian `TRANSFER`, `BORDER_HANDOVER`, `CARRIER_HANDOVER` và bàn giao đích đến `DELIVERY` kèm chữ ký e-POD hai bên.
  - Toàn bộ nhật ký đo sinh hiệu định kỳ `HorseHealthLog` (nhiệt độ, nhịp tim, nhịp thở, độ mất nước) và ảnh hiện trường.
  - Báo cáo sự cố phát sinh `IncidentReport` (nếu có).
- **Khối 6 — Hồ sơ Tài chính & Khiếu nại**:
  - Hóa đơn `Invoice`, biên nhận thanh toán `Receipt`.
  - Báo cáo tài chính tổng hợp chuyến đi `FinancialReport`.
  - Hồ sơ khiếu nại `Claim` và kết quả giải quyết `ClaimResolution` (nếu có).

**Modal Tùy chọn Xuất Gói Kiểm toán (Export Package Modal)**
- **Chọn định dạng đóng gói**:
  - *Tùy chọn 1*: **Tệp nén ZIP trọn bộ (Full Evidence ZIP Archive)** — Chứa toàn bộ file PDF biên bản e-POD, ảnh chụp hiện trường gốc, file chứng từ kiểm dịch và tệp dữ liệu JSON.
  - *Tùy chọn 2*: **Báo cáo Hợp nhất PDF (Consolidated Audit PDF Dossier)** — Một tệp tài liệu PDF duy nhất được kết xuất theo thứ tự dòng thời gian chuẩn quốc tế.
- **Xác thực toàn vẹn dữ liệu**:
  - Tự động đóng dấu mộc điện tử số hóa Pegaxus.
  - Tạo và đính kèm chuỗi mã băm bảo mật **SHA-256 Cryptographic Hash** bảo đảm hồ sơ không bị can thiệp hay chỉnh sửa sau khi xuất.

**Các nút bấm / Action**
- **[Xuất Gói Hồ Sơ Kiểm Toán]** — Tạo và tải tệp ZIP / PDF về máy tính. (Nếu dung lượng lớn $> 500$MB, hệ thống chuyển sang tác vụ nền và gửi link tải bảo mật qua Email trong vòng 3 phút).
- **[Xuất Hồ sơ Thẩm định Bảo hiểm (Insurance Package)]** — Chế độ gom nhóm chuyên biệt phục vụ bồi thường bảo hiểm equine quốc tế.

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Sidebar** → Mục **"Transport Archive & Audit"** (Lưu trữ & Kiểm toán).
- Từ màn hình **Transport Details** → Nhấn nút **[Kiểm Toán & Xuất Hồ Sơ]**.
