---
id: UC-19
links:
  required_by:
    - ref: UC-21
      why: "Chỉ thanh toán hóa đơn đã phát hành"
  depends_on:
    - ref: BR-053
      why: "Quyền quản lý hóa đơn và người nhận"
    - ref: BR-054
      why: "Loại hóa đơn và điều kiện tạo từng loại"
    - ref: BR-059
      why: "Chuyển trạng thái và khóa nội dung hóa đơn"
    - ref: BR-077
      why: "Hạn thanh toán UTC và thứ tự các đợt"
    - ref: ENT-Invoice
      why: "Loại, trạng thái và tổng tiền hóa đơn"
    - ref: ENT-InvoiceItem
      why: "Dòng phí và khoản khấu trừ hóa đơn"
    - ref: ENT-InvoiceStatusHistory
      why: "Lưu chuyển trạng thái hóa đơn"
    - ref: ENT-Notification
      why: "Thông báo hóa đơn tới Customer"
    - ref: API-F1-HOA-DON-THANH-TOAN
      why: "IV7 phát hành hóa đơn"
    - ref: UC-18
      why: "Hóa đơn DRAFT được lập trước khi phát hành"
---
# UC-19: Phát hành hóa đơn cho khách hàng (Issue Invoice)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn phát hành hóa đơn đã lập đến Khách hàng, để thông báo chính thức số tiền thu vào (đặt cọc, quyết toán, phụ thu), số tiền chi ra/bồi thường (hóa đơn ghi có) hoặc gửi bản báo giá không cần thanh toán cho Khách hàng.
- **Context**: UC-19 thuộc Flow 1. Sau khi hóa đơn được lập ở trạng thái `DRAFT` (UC-18), Manager xem lại lần cuối và quyết định phát hành. Khi phát hành:
  - Người nhận duy nhất là `Customer` liên kết với Booking.
  - Các role khác (`TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`) hoàn toàn không được can thiệp vào quá trình này.
  - Hóa đơn chuyển sang trạng thái `ISSUED` và nội dung dòng phí bị khóa bất biến (không chỉnh sửa được).
  - Tùy theo loại hóa đơn (`type`), thông báo gửi tới Customer có nội dung và nghĩa vụ khác nhau:
    - `QUOTATION`: Báo giá chào dịch vụ, **không yêu cầu thanh toán**, không áp dụng tự động quá hạn (`OVERDUE`).
    - `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`: Hóa đơn thu vào, thông báo số tiền cần thanh toán và hạn thanh toán (`due_date`).
    - `CREDIT_NOTE`: Hóa đơn ghi có để điều chỉnh khoản phải thu của Khách hàng.
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

  - **Quy chuẩn Hạn thanh toán (DueDate Timestamp UTC & Thứ tự Thời hạn - R29/R30 / BR-077)**:
    - Hạn thanh toán `due_date` được chuẩn hóa thành kiểu `timestamp with time zone` (chuỗi ISO 8601 UTC, ví dụ `2026-11-19T17:00:00Z`).
    - Đối với các hóa đơn theo đợt của cùng một Booking, thời hạn thanh toán của hóa đơn đợt sau (`FINAL`, `SUPPLEMENTARY`) tuyệt đối **không được sớm hơn** thời hạn thanh toán của hóa đơn đợt trước (`DEPOSIT`). Nếu vi phạm, hệ thống từ chối phát hành với lỗi `400 BadRequest` (`VALIDATION_ERROR` trên trường `dueDate`).
    - Hóa đơn không thể phát hành nếu chuyến vận chuyển hoặc Booking đã bị hủy.

### Preconditions

- Người dùng đăng nhập với vai trò `LOGISTICS_MANAGER`. Các role khác không có quyền can thiệp.
- Hóa đơn đang ở trạng thái `DRAFT` và thuộc Booking của Khách hàng tương ứng.

### Trigger

- Manager nhấn "Phát hành Hóa đơn" (Issue Invoice) từ trang Chi tiết Hóa đơn.

## Flow

### Main Flow

1. Manager mở trang Chi tiết Hóa đơn ở trạng thái `DRAFT`.
2. Manager kiểm tra toàn bộ thông tin:
   - Loại hóa đơn (`type`: `QUOTATION`, `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`, `CREDIT_NOTE`).
   - Danh sách dòng phí (`InvoiceItem`), kiểm tra dòng tự động khấu trừ đặt cọc nếu là hóa đơn `FINAL`.
   - Tổng tiền (`total_amount`), tiền tệ (`currency`), hạn thanh toán (`due_date`), ghi chú (`billing_note`).
   - Thông tin Khách hàng nhận hóa đơn (`Customer`).
3. Manager nhấn "Phát hành Hóa đơn" (Issue Invoice).
4. Hệ thống hiển thị hộp thoại xác nhận phù hợp với loại hóa đơn:
   - Đối với `QUOTATION`: "Hóa đơn báo giá sẽ được gửi đến Khách hàng để tham khảo và không thể chỉnh sửa sau khi phát hành. Xác nhận?"
   - Đối với `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`: "Hóa đơn thu tiền sẽ được gửi đến Khách hàng kèm hạn thanh toán và không thể chỉnh sửa sau khi phát hành. Xác nhận?"
   - Đối với `CREDIT_NOTE`: "Hóa đơn sẽ được gửi đến Khách hàng và không thể chỉnh sửa sau khi phát hành. Xác nhận?"
5. Manager nhấn "Xác nhận" (Confirm).
6. Hệ thống thực hiện trong một giao dịch nguyên tử (Atomic Transaction):
   - Cập nhật `Invoice`: `status = ISSUED`, ghi nhận `issued_at = now()`, `employee_id = Manager hiện tại`.
   - Khóa nội dung hóa đơn (ngăn chặn mọi hành động thêm/sửa/xóa `InvoiceItem`).
   - Ghi `InvoiceStatusHistory` với `type = ISSUE`, `previous_status = DRAFT`, `new_status = ISSUED`, `changed_by_account_id = Manager.id`.
   - Gửi thông báo đến Customer qua Web Notification và Email:
     - **Nếu là `QUOTATION`**: "Báo giá [invoice_code] cho chuyến vận chuyển [booking_code] đã được phát hành. Tổng dự toán: [total_amount] [currency]. Quý khách vui lòng kiểm tra chi tiết (Báo giá không yêu cầu thanh toán)."
     - **Nếu là `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`**: "Hóa đơn [invoice_code] ([type]) đã được phát hành. Tổng tiền cần thanh toán: [total_amount] [currency]. Hạn thanh toán: [due_date]."
     - **Nếu là `CREDIT_NOTE`**: "Hóa đơn ghi có/bồi thường [invoice_code] đã được phát hành. Số tiền ghi nhận chi trả/giảm trừ cho quý khách: [total_amount] [currency]."
7. Hệ thống hiển thị nhãn `ISSUED` trên giao diện chi tiết hóa đơn.

---

### Alternative Flows

#### ALT-01: Phát hành hóa đơn Báo giá (QUOTATION) không đặt lịch quá hạn
1. Manager phát hành hóa đơn loại `QUOTATION`.
2. Hệ thống cập nhật trạng thái `ISSUED` nhưng **không kích hoạt job tự động quét quá hạn (Overdue Scheduler)** đối với hóa đơn này.

---

### Exception Flows

#### EXC-01: Hóa đơn không ở trạng thái DRAFT
1. Manager cố phát hành hóa đơn đã ở trạng thái khác (`ISSUED`, `PAID`, `CANCELLED`).
2. Hệ thống báo lỗi: "Hóa đơn phải ở trạng thái DRAFT mới có thể phát hành." (409 INVALID_INVOICE_STATUS).

#### EXC-02: Hóa đơn không có dòng phí nào
1. Manager cố phát hành hóa đơn có danh sách `InvoiceItem` rỗng.
2. Hệ thống chặn: "Hóa đơn phải có ít nhất một dòng phí trước khi phát hành." (422 EMPTY_INVOICE_ITEMS).

#### EXC-03: Tài khoản không có quyền cố phát hành
1. Role khác ngoài `LOGISTICS_MANAGER` cố gọi API phát hành hóa đơn.
2. Hệ thống trả lỗi `403 FORBIDDEN`.

---

## Acceptance Criteria

### AC-001: Phát hành hóa đơn thu vào thành công
- **Given**: Hóa đơn loại `FINAL` hoặc `DEPOSIT` đang ở `DRAFT` với đầy đủ dòng phí.
- **When**: Manager xác nhận phát hành.
- **Then**: Hóa đơn chuyển sang `ISSUED`, ghi nhận `issued_at`, khóa `InvoiceItem`, ghi `InvoiceStatusHistory` với type `ISSUE`, gửi thông báo kèm `total_amount` và `due_date` cho Customer.

### AC-002: Phát hành hóa đơn QUOTATION không đòi tiền
- **Given**: Hóa đơn loại `QUOTATION` đang ở `DRAFT`.
- **When**: Manager phát hành hóa đơn.
- **Then**: Hóa đơn chuyển sang `ISSUED`, Customer nhận thông báo báo giá kèm ghi chú rõ ràng "Không yêu cầu thanh toán", hệ thống không tạo lịch quét hạn thanh toán phạt quá hạn.

### AC-003: Người nhận duy nhất là Customer
- **Given**: Hóa đơn thuộc Booking của Customer A.
- **When**: Hóa đơn được phát hành.
- **Then**: Chỉ tài khoản Customer A nhận được Web Notification và Email. Không gửi đến đối tác bên ngoài hay tài xế/hộ tống.

### AC-004: Khóa nội dung bất biến sau khi phát hành
- **Given**: Hóa đơn đã ở trạng thái `ISSUED`.
- **When**: Bất kỳ người dùng nào cố chỉnh sửa dòng phí hoặc tổng tiền.
- **Then**: Hệ thống từ chối với lỗi `409 INVOICE_LOCKED`.

---

## References

### TDDs
- TDD-006: Kiến trúc Bàn giao, Tài chính & Báo cáo Quản trị

### Rules
- **BR-001 (RBAC)**: Chỉ duy nhất `LOGISTICS_MANAGER` có quyền phát hành hóa đơn.
- **BR-002 (Recipient)**: Người nhận duy nhất là `Customer`.
- **BR-005 (Quotation Rule)**: Hóa đơn `QUOTATION` sau khi phát hành không phát sinh nghĩa vụ thanh toán hay quá hạn.
- Sau khi `ISSUED`, nội dung `Invoice` và `InvoiceItem` là bất biến.

### Dependencies
- **Services**: Invoice Service, Notification Engine, Email Service
- **UC-18**: Lập hóa đơn thanh toán (tiền điều kiện)
- **UC-21**: Ghi nhận thanh toán (bước tiếp theo cho các hóa đơn yêu cầu thanh toán)

---

## Non-Functional
- **Data Integrity**: Giao dịch cập nhật `Invoice` + `InvoiceStatusHistory` + tạo thông báo OutboxMessage là nguyên tử.
- **Notification**: Thông báo gửi qua hệ thống Outbox, đảm bảo at-least-once delivery đến Customer.

---

## Out of Scope
- Các hóa đơn chi nội bộ hoặc thanh toán chi phí bên ngoài.
- Tích hợp cổng thanh toán trực tuyến tự động.
- Ghi nhận thanh toán (thuộc UC-21).
