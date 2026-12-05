---
id: UC-21
links:
  depends_on:
    - ref: BR-044
      why: "Cọc đã trả tác động kế hoạch vận chuyển"
    - ref: BR-052
      why: "Cọc đã trả mở phân công nhân sự đợt một"
    - ref: BR-053
      why: "Quyền quản lý hóa đơn và người nhận"
    - ref: BR-054
      why: "Loại hóa đơn và điều kiện tạo từng loại"
    - ref: BR-058
      why: "Tính tiền phía server và định dạng VND"
    - ref: BR-059
      why: "Chuyển trạng thái và khóa nội dung hóa đơn"
    - ref: BR-061
      why: "Chỉ nhận thanh toán toàn phần"
    - ref: BR-062
      why: "Xác nhận SePay webhook và chống xử lý trùng"
    - ref: BR-063
      why: "Hiệu ứng nghiệp vụ khi hóa đơn đã trả"
    - ref: ENT-Invoice
      why: "Loại, trạng thái và tổng tiền hóa đơn"
    - ref: ENT-InvoiceStatusHistory
      why: "Lưu chuyển trạng thái hóa đơn"
    - ref: ENT-Receipt
      why: "Trạng thái và số tiền biên nhận"
    - ref: ENT-TransportPlan
      why: "Trạng thái kế hoạch khi hủy hoặc trả cọc"
    - ref: API-F1-HOA-DON-THANH-TOAN
      why: "IV8/IV11/IV12 thanh toán và xử lý webhook"
    - ref: UC-19
      why: "Chỉ thanh toán hóa đơn đã phát hành"
---
# UC-21: Thanh toán và Ghi nhận thanh toán (Payment and Record Payment)

## Metadata

- **Story**: 
  - Là Khách hàng (Customer), tôi muốn thanh toán trực tuyến các hóa đơn (đặt cọc, quyết toán, phụ thu) qua Cổng thanh toán trực tuyến (Payment Gateway), để hoàn tất nghĩa vụ thanh toán nhanh chóng, an toàn và tự động nhận biên nhận.
  - Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn theo dõi thanh toán tự động hoặc ghi nhận thanh toán thủ công, để chuyển trạng thái hóa đơn sang "Đã thanh toán" (PAID), sinh biên nhận và ghi nhận khoản cọc cho hóa đơn quyết toán.
- **Context**: UC-21 thuộc Flow 1. Hệ thống hỗ trợ 2 hình thức thanh toán & ghi nhận:
  - **Hình thức 1 — Thanh toán trực tuyến qua Cổng thanh toán (Payment Gateway)**: Customer thực hiện thanh toán online 100% giá trị hóa đơn. Hệ thống khởi tạo biên nhận ở trạng thái `PENDING`. Khi Cổng thanh toán xử lý thành công và gửi **Webhook** về hệ thống, hệ thống tự động xác thực và cập nhật biên nhận sang **`CONFIRMED`**, đồng thời chuyển trạng thái hóa đơn sang **`PAID`**.
  - **Hình thức 2 — Ghi nhận thanh toán thủ công (Manual Record by Logistics Manager)**: Dành cho các giao dịch tiền mặt, chuyển khoản trực tiếp đối soát ngoài cổng thanh toán, hoặc công ty chi tiền bồi thường cho hóa đơn ghi có (`CREDIT_NOTE`). Logistics Manager kiểm tra chứng từ và trực tiếp ghi nhận thành công (`CONFIRMED`).
  - **Quy tắc thanh toán toàn phần (Full Payment Only)**: Hệ thống **chỉ cho phép thanh toán toàn phần** đủ 100% giá trị hóa đơn (`amount == total_amount`). Trạng thái thanh toán một phần (`PARTIALLY_PAID`) đã bị loại bỏ hoàn toàn khỏi hệ thống, không cho phép chia nhỏ lần thanh toán trên một hóa đơn.
  - **Phân loại xử lý theo loại hóa đơn (`invoice_type`)**:
    - `QUOTATION`: **Không cho phép thanh toán**. Nếu cố tình thanh toán, hệ thống sẽ chặn vì báo giá không yêu cầu thanh toán.
    - `DEPOSIT`: Thu tiền cọc từ Khách hàng. Khi thanh toán đủ (`PAID`), khoản cọc này sẽ được lưu giữ để tự động cấn trừ vào hóa đơn `FINAL` sau này. Tiền cọc tuyệt đối không trả lại bằng tiền mặt.
    - `FINAL`: Thanh toán quyết toán cuối cùng; trạng thái `PAID` xác nhận đã hoàn tất nghĩa vụ thanh toán.
    - `SUPPLEMENTARY`: Thanh toán đủ cho các khoản phụ thu phát sinh.
    - `CREDIT_NOTE`: Ghi nhận việc chi trả đủ tiền bồi thường/giảm trừ cho Khách hàng (xác nhận hoàn tiền hoặc bù trừ).
  - **Đối tượng & Phân quyền**:
    - Người nhận biên nhận (`Receipt`): Luôn là `Customer`.
    - Người thực hiện thanh toán trực tuyến: `CUSTOMER` (chủ sở hữu Booking).
    - Thẩm quyền ghi nhận thủ công: Chỉ duy nhất `LOGISTICS_MANAGER`. Các role khác (`TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`) hoàn toàn không được can thiệp.
    - Các hoạt động tài chính nội bộ (trả lương nhân viên, thanh toán nhà cung cấp bên ngoài) nằm ngoài phạm vi xử lý (Out of Scope).
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò:
  - `CUSTOMER`: Là chủ sở hữu Booking của hóa đơn cần thanh toán.
  - `LOGISTICS_MANAGER`: Có quyền ghi nhận thanh toán thủ công cho mọi hóa đơn trên hệ thống.
- Hóa đơn đang ở trạng thái `ISSUED` hoặc `OVERDUE` (không áp dụng cho hóa đơn đã `PAID`, `DRAFT` hay `CANCELLED`).
- Loại hóa đơn **không phải là `QUOTATION`** (hóa đơn báo giá không yêu cầu thanh toán).

### Trigger

- **Trigger 1 (Customer thanh toán trực tuyến)**: Customer mở trang Chi tiết Hóa đơn từ Booking Details và quét mã VietQR SePay hoặc nhấn nút **"Thanh toán ngay"** (Pay Now).
- **Trigger 2 (Hệ thống nhận SePay IPN Webhook)**: Cổng thanh toán SePay gửi HTTP POST về endpoint `POST /api/v1/payments/sepay-webhook` sau khi tài khoản ngân hàng nhận được tiền chuyển khoản.
- **Trigger 3 (Logistics Manager ghi nhận thủ công)**: Manager mở trang Chi tiết Hóa đơn và nhấn nút **"Ghi nhận Thanh toán"** (Record Payment).

## Flow

### Main Flow — Thanh toán trực tuyến qua SePay và Xác nhận tự động qua Webhook

1. **Khởi tạo thanh toán trực tuyến / Quét mã VietQR**:
   - Customer mở trang Chi tiết Hóa đơn (loại `DEPOSIT`, `FINAL`, hoặc `SUPPLEMENTARY`) đang ở trạng thái `ISSUED` hoặc `OVERDUE`.
   - Hệ thống hiển thị mã VietQR động tích hợp SePay với nội dung chuyển khoản được cấu hình chuẩn (`INV-YYYYMMDD-XXXX` hoặc mã thanh toán định danh) và số tiền chính xác (số nguyên VND theo BR-058).
   - Customer thực hiện chuyển khoản ngân hàng qua ứng dụng Mobile Banking bằng cách quét mã QR hoặc chuyển khoản đúng nội dung.
2. Hệ thống tạo bản ghi `Receipt` ban đầu trong trạng thái chờ xử lý:
   - `receipt_code`: Sinh tự động `RCP-YYYYMMDD-XXXX`.
   - `invoice_id`: ID hóa đơn tương ứng.
   - `amount`: Đúng bằng `total_amount` (số nguyên VND, thanh toán toàn phần 100% theo BR-061).
   - `payment_method`: `BANK_TRANSFER`.
   - `status`: **`PENDING`** (chờ xác nhận từ SePay webhook).
   - `created_at`: `now()`.
3. **Xử lý SePay IPN Webhook (`POST /api/v1/payments/sepay-webhook`)**:
   - Khi tiền vào tài khoản ngân hàng của công ty, SePay gửi bản tin HTTP POST tới Backend kèm tiêu đề `Authorization: Apikey <SEPAY_API_KEY>`.
   - Hệ thống xác thực API Key; nếu không khớp, trả về ngay `401 UNAUTHORIZED`.
   - Hệ thống phân tích nội dung giao dịch (`transactionContent` / `content`) để trích xuất mã hóa đơn (`invoice_code`) hoặc mã thanh toán.
   - **Kiểm tra số tiền và tính toàn vẹn:**
     - Số tiền thực chuyển (`transferAmount`) phải khớp đúng 100% với `total_amount` của hóa đơn (số nguyên VND).
     - Kiểm tra Idempotency thông qua `sepay_transaction_id` để ngăn chặn xử lý trùng lặp. Nếu webhook gửi lại cho giao dịch đã xử lý, hệ thống trả về ngay `200 OK`.
4. Hệ thống thực hiện cập nhật trong một giao dịch nguyên tử (Atomic Transaction):
   - Cập nhật bản ghi `Receipt`:
     - Chuyển `status = CONFIRMED`.
     - Ghi nhận `confirmed_at = now()`.
     - Lưu `transaction_reference` (Mã giao dịch ngân hàng / SePay Transaction ID).
     - Cập nhật `paid_at = now()`.
   - Cập nhật trạng thái `Invoice`:
     - Chuyển `Invoice.status = PAID`, ghi nhận `paid_at = now()`.
   - Ghi bản ghi `InvoiceStatusHistory`:
     - `type = RECORD_PAYMENT`, `previous_status`, `new_status = PAID`, `changed_by_account_id = null` (xác nhận tự động qua SePay Webhook).
   - **Kích hoạt hiệu ứng nghiệp vụ dựa theo loại hóa đơn**:
     - **Nếu là hóa đơn `FINAL` đạt `PAID`**: Ghi nhận đã hoàn tất thanh toán quyết toán của Booking.
     - **Nếu là hóa đơn `DEPOSIT` đạt `PAID`**: Ghi nhận khoản cọc sẵn sàng để tự động khấu trừ vào hóa đơn `FINAL` khi hoàn tất chuyến, đồng thời chuyển trạng thái `TransportPlan.status` từ `DRAFT` sang `APPROVED` để mở quyền phân công Đợt 1 (BR-044, BR-052).
   - Gửi thông báo tự động (Web Notification & Email) cho Customer:
     - "Thanh toán trực tuyến cho hóa đơn [invoice_code] đã được xác nhận thành công qua SePay. Mã biên nhận: [receipt_code]. Số tiền: [amount] VND. Trạng thái hóa đơn: PAID."
5. Giao diện Customer tự động làm mới thời gian thực (qua WebSocket/Polling) hiển thị nhãn trạng thái `PAID` và thông tin Biên nhận đã xác nhận.

---

### Alternative Flows

#### ALT-01: Logistics Manager ghi nhận thanh toán thủ công (Manual Payment)
1. Áp dụng cho các trường hợp khách hàng chuyển khoản trực tiếp vào tài khoản công ty (không qua cổng thanh toán), trả tiền mặt, hoặc giao dịch đối soát ngoài.
2. Manager mở trang Chi tiết Hóa đơn ở trạng thái `ISSUED` hoặc `OVERDUE` và nhấn nút "Ghi nhận Thanh toán" (Record Payment).
3. Hệ thống hiển thị biểu mẫu ghi nhận:
   - `amount`: Tự động khóa bằng đúng `total_amount` (chỉ chấp nhận 100%).
   - `currency`: Theo hóa đơn (read-only).
   - `payment_method`: Manager chọn `CASH`, `BANK_TRANSFER`, hoặc `OTHER`.
   - `transaction_reference`: Nhập mã giao dịch ngân hàng / chứng từ đối chiếu.
   - `paid_at`: Mặc định `now()`, cho phép điều chỉnh theo chứng từ thực tế.
   - `note`: Ghi chú đối soát.
4. Manager nhấn "Xác nhận Thanh toán".
5. Hệ thống thực hiện cập nhật nguyên tử:
   - Tạo `Receipt` với `status = CONFIRMED`, `confirmed_at = now()`.
   - Chuyển `Invoice.status = PAID`.
   - Ghi `InvoiceStatusHistory` với `type = RECORD_PAYMENT`, `changed_by_account_id = Manager.id`.
   - Ghi nhận khoản cọc để cấn trừ khi lập hóa đơn `FINAL` (nếu DEPOSIT).
   - Gửi biên nhận xác nhận cho Customer.



#### ALT-03: Webhook trả về thanh toán thất bại hoặc quá hạn
1. Khách hàng hủy giao dịch tại Cổng thanh toán hoặc hết hạn phiên thanh toán.
2. Cổng thanh toán gửi Webhook báo giao dịch thất bại (`FAILED` / `EXPIRED`).
3. Hệ thống cập nhật bản ghi `Receipt` sang trạng thái `FAILED`. Hóa đơn vẫn giữ nguyên trạng thái `ISSUED` hoặc `OVERDUE` để khách hàng có thể thanh toán lại.

---

### Exception Flows

#### EXC-01: Ghi nhận thanh toán cho hóa đơn QUOTATION
1. Người dùng cố gắng thanh toán hoặc ghi nhận thanh toán cho hóa đơn có `type = QUOTATION`.
2. Hệ thống chặn lại và trả lỗi `422 UNPAYABLE_INVOICE_TYPE`: "Hóa đơn báo giá (QUOTATION) không yêu cầu thanh toán và không thể thanh toán."

#### EXC-02: Hóa đơn ở trạng thái không hợp lệ
1. Cố thanh toán cho hóa đơn đang ở trạng thái `DRAFT`, `PAID` (đã thanh toán rồi), hoặc `CANCELLED`.
2. Hệ thống báo lỗi: "Không thể thanh toán cho hóa đơn ở trạng thái [status]." (409 INVALID_INVOICE_STATUS).

#### EXC-03: Cố tình thanh toán không đủ số tiền (Partial Payment)
1. Trường hợp người dùng can thiệp gọi API với `amount != total_amount`.
2. Hệ thống từ chối giao dịch và trả về lỗi `422 PARTIAL_PAYMENT_NOT_SUPPORTED`: "Hệ thống chỉ chấp nhận thanh toán toàn phần đủ 100% giá trị hóa đơn."

#### EXC-04: Vai trò không có thẩm quyền cố ghi nhận thủ công
1. Role khác ngoài `LOGISTICS_MANAGER` cố gọi API ghi nhận thanh toán thủ công.
2. Hệ thống chặn quyền và trả lỗi `403 FORBIDDEN`.

#### EXC-05: Webhook giả mạo hoặc sai chữ ký số (Invalid Webhook Signature)
1. Hệ thống nhận request Webhook từ nguồn lạ hoặc chữ ký không khớp bí mật kết nối (Webhook Secret).
2. Hệ thống từ chối cập nhật dữ liệu, log cảnh báo bảo mật và trả về mã phản hồi `400 BAD_REQUEST / INVALID_SIGNATURE`.

---

## Acceptance Criteria

### AC-001: Thanh toán trực tuyến qua Cổng thanh toán thành công sau khi Webhook trả về CONFIRMED
- **Given**: Hóa đơn `FINAL` hoặc `DEPOSIT` đang ở trạng thái `ISSUED` hoặc `OVERDUE`.
- **When**: Customer tiến hành thanh toán qua Cổng thanh toán và Cổng thanh toán gửi Webhook xác nhận thành công về hệ thống.
- **Then**: 
  - Bản ghi `Receipt` chuyển từ `PENDING` sang `CONFIRMED`, lưu `confirmed_at = now()` và `transaction_reference`.
  - Hóa đơn `Invoice` chuyển trạng thái sang `PAID`, lưu `paid_at = now()`.
  - Bản ghi `InvoiceStatusHistory` được ghi nhận với `type = RECORD_PAYMENT`.
  - Customer nhận thông báo xác nhận thanh toán thành công kèm mã biên nhận.

### AC-002: Đảm bảo tính Idempotency khi xử lý Webhook
- **Given**: Cổng thanh toán gửi trùng lặp Webhook nhiều lần cho cùng một giao dịch đã được xác nhận `CONFIRMED`.
- **When**: Hệ thống tiếp nhận Webhook thứ hai trở đi.
- **Then**: Hệ thống nhận diện giao dịch đã `CONFIRMED`, trả mã `200 OK` cho Gateway mà không thực hiện duplicate bản ghi hay đổi trạng thái lặp lại.

### AC-003: Chặn ghi nhận thanh toán cho hóa đơn QUOTATION
- **Given**: Hóa đơn có `type = QUOTATION` đang ở trạng thái `ISSUED`.
- **When**: Người dùng nhấn hoặc gửi yêu cầu thanh toán / ghi nhận thanh toán.
- **Then**: Hệ thống từ chối với lỗi `422 UNPAYABLE_INVOICE_TYPE`, không khởi tạo thanh toán hay Receipt.

### AC-004: Manager ghi nhận thanh toán thủ công toàn phần thành công
- **Given**: Hóa đơn có `total_amount = 50,000,000 [currency]` đang ở trạng thái `ISSUED` hoặc `OVERDUE`.
- **When**: Manager xác nhận thanh toán đủ toàn phần 50,000,000 [currency] bằng tiền mặt hoặc chuyển khoản ngoài.
- **Then**: `Receipt` được tạo trực tiếp với mã `RCP-YYYYMMDD-XXXX`, `status = CONFIRMED`, hóa đơn chuyển thành `PAID`, ghi nhận `paid_at`, gửi biên nhận cho Customer.

### AC-005: Không hỗ trợ thanh toán một phần
- **Given**: Hóa đơn có `total_amount = 50,000,000 [currency]`.
- **When**: Người dùng cố tình gửi yêu cầu thanh toán với số tiền nhỏ hơn hoặc khác 50,000,000 [currency].
- **Then**: Hệ thống từ chối xử lý với mã lỗi `422 PARTIAL_PAYMENT_NOT_SUPPORTED`. Không tồn tại trạng thái `PARTIALLY_PAID` trong hệ thống.

### AC-007: Ghi nhận thanh toán hóa đơn DEPOSIT thành công bảo lưu để cấn trừ
- **Given**: Hóa đơn `DEPOSIT` có `total_amount = 20,000,000 [currency]`.
- **When**: Thanh toán được xác nhận `CONFIRMED` và hóa đơn chuyển sang `PAID`.
- **Then**: Số tiền cọc được lưu giữ để tự động cấn trừ khi lập hóa đơn `FINAL`.

---

## References

### TDDs
- TDD-006: Kiến trúc Bàn giao, Tài chính & Báo cáo Quản trị

### Rules
- **BR-001 (RBAC)**: Customer có quyền thanh toán trực tuyến hóa đơn của chính mình; Logistics Manager có quyền ghi nhận thanh toán thủ công.
- **BR-002 (Recipient)**: Biên nhận thanh toán (`Receipt`) gửi đích danh tới `Customer`.
- **BR-003 (Deposit Flow)**: Thanh toán cọc `DEPOSIT` được bảo lưu để khấu trừ tự động vào `FINAL`.
- **BR-005 (Quotation Rule)**: Không áp dụng thanh toán cho `QUOTATION`.
- **BR-006 (Full Payment Only)**: Hệ thống chỉ hỗ trợ thanh toán toàn phần 100% giá trị hóa đơn; không hỗ trợ thanh toán một phần (`PARTIALLY_PAID` đã bị loại bỏ).
- **BR-007 (Receipt Confirmation via Webhook)**: Khi thanh toán qua cổng trực tuyến, bản ghi `Receipt` khởi tạo ở trạng thái `PENDING`; chỉ khi Webhook từ Cổng thanh toán trả về kết quả thành công và hợp lệ, `Receipt` mới chuyển sang `CONFIRMED` và hóa đơn chuyển sang `PAID`.
- Định dạng mã biên nhận: `RCP-YYYYMMDD-XXXX`, unique, retry tối đa 20 lần.

### Dependencies
- **Services**: Invoice Service, Receipt Service, Payment Gateway Integration Service, Notification Engine
- **UC-19**: Phát hành hóa đơn (tiền điều kiện)
- **UC-18**: Lập hóa đơn và cấn trừ khoản cọc đã thanh toán.

---

## Non-Functional
- **Data Integrity**: Cập nhật `Receipt` sang `CONFIRMED` + chuyển trạng thái `Invoice` sang `PAID` + ghi `InvoiceStatusHistory` phải thực hiện trong một Transaction nguyên tử.
- **Idempotency**: Webhook endpoint phải có cơ chế xử lý idempotent dựa trên mã giao dịch hoặc `receipt_code` để tránh ghi nhận trùng lặp.
- **Security**: Webhook bắt buộc kiểm tra chữ ký số (HMAC signature verification).
- **Audit**: Lưu đầy đủ thông tin thời gian, mã giao dịch tham chiếu từ cổng thanh toán.

---

## Out of Scope
- Tích hợp các ví điện tử cá nhân nhỏ lẻ không có chuẩn Webhook IPN.
- Chi trả tài chính nội bộ (lương, vận hành xe, công tác phí).
