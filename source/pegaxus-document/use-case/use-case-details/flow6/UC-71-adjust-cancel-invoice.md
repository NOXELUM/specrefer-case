# UC-71: Điều chỉnh / hủy hóa đơn (Adjust or Cancel Invoice)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn hủy hoặc điều chỉnh hóa đơn khi phát hiện sai lệch thông tin hoặc thay đổi thỏa thuận với Khách hàng, để bảo đảm tính chuẩn xác của chứng từ kế toán và minh bạch tài chính.
- **Context**: UC-71 thuộc Flow 6. Logistics Manager là người duy nhất có thẩm quyền hủy hoặc điều chỉnh hóa đơn:
  - **Quy tắc hủy theo trạng thái hóa đơn**:
    - Hệ thống cho phép hủy các hóa đơn ở trạng thái `DRAFT`, `ISSUED`, hoặc `OVERDUE` (miễn là chưa có thanh toán được xác nhận - chưa có `Receipt` CONFIRMED).
    - **Hóa đơn `OVERDUE` (đã issue, hết hạn thanh toán mà chưa thanh toán)**: Có thể được chuyển thành `PAID` (khi khách hàng hoàn tất thanh toán theo UC-70), hoặc có thể bị hủy (`CANCELLED`) bởi Logistics Manager.
    - **Hóa đơn đang là `DRAFT` mà bị hủy**: Customer hoàn toàn không thấy được hóa đơn đó (dù ở trạng thái draft hay sau khi hủy), vì đây là chứng từ nội bộ chưa từng được phát hành. Hệ thống không gửi thông báo hủy đến Customer.
    - Hóa đơn bị hủy từ `ISSUED` hoặc `OVERDUE`: Customer sẽ thấy hóa đơn với trạng thái `CANCELLED` trong danh sách hóa đơn của Booking và nhận thông báo hủy.
  - **Quy tắc hủy theo loại hóa đơn (`invoice_type`)**:
    - `QUOTATION`: Có thể hủy ở trạng thái `DRAFT` hoặc `ISSUED` khi hết hạn hiệu lực hoặc khách không đồng ý báo giá.
    - `DEPOSIT`: Chỉ có thể hủy khi chưa có thanh toán (chưa có `Receipt` CONFIRMED). Nếu đã `PAID`, không thể hủy trực tiếp vì tiền cọc đã được ghi nhận để cấn trừ vào hóa đơn `FINAL`.
    - `FINAL`: Chỉ có thể hủy khi chưa phát sinh thanh toán (`Receipt` CONFIRMED). **Đặc biệt: Nếu hóa đơn FINAL đã có hóa đơn bồi thường Claim (`CREDIT_NOTE`) phụ thuộc vào nó, hệ thống nghiêm cấm hủy hoặc đảo ngược trạng thái của FINAL**.
    - `SUPPLEMENTARY`, `CREDIT_NOTE`: Có thể hủy khi chưa có biên nhận xác nhận chi trả/thanh toán.
  - **Quy trình điều chỉnh**: Áp dụng quy tắc Hủy hóa đơn sai và Lập hóa đơn mới (Credit Note / Re-issue pattern) tại UC-67 để bảo đảm toàn vẹn chuỗi kiểm toán tài chính (Audit Trail).
  - **Đối tượng & Phân quyền**:
    - Người nhận thông báo hủy: Luôn là `Customer` (chỉ áp dụng đối với hóa đơn đã phát hành `ISSUED` hoặc `OVERDUE`).
    - Thẩm quyền: Duy nhất `LOGISTICS_MANAGER`. Các role khác (`TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`) hoàn toàn không được can thiệp.
    - Các hóa đơn chi nội bộ nằm ngoài phạm vi xử lý (Out of Scope).
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: HoangNT20
- **Assignee**:
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `LOGISTICS_MANAGER`.
- Hóa đơn đang ở trạng thái `DRAFT`, `ISSUED`, hoặc `OVERDUE` (chưa có biên nhận `Receipt` CONFIRMED).
- Hóa đơn không bị ràng buộc bởi các chứng từ phụ thuộc (ví dụ: hóa đơn FINAL không bị ràng buộc bởi hóa đơn Claim đang active).

### Trigger

- Manager nhấn "Hủy Hóa đơn" (Cancel Invoice) từ trang Chi tiết Hóa đơn.

## Flow

### Main Flow — Hủy hóa đơn

1. Manager mở trang Chi tiết Hóa đơn ở trạng thái `DRAFT`, `ISSUED`, hoặc `OVERDUE`.
2. Manager nhấn nút "Hủy Hóa đơn" (Cancel Invoice).
3. Hệ thống kiểm tra các điều kiện tiên quyết:
   - Kiểm tra xem hóa đơn đã có `Receipt` ở trạng thái `CONFIRMED` hay chưa.
   - Nếu là hóa đơn `FINAL`: Kiểm tra xem đã có hóa đơn Claim (`CREDIT_NOTE`) nào được tạo dựa trên trạng thái `PAID` của hóa đơn này hay chưa.
4. Hệ thống hiển thị hộp thoại yêu cầu nhập lý do hủy:
   - Lý do hủy (`cancellation_reason`): Bắt buộc, tối thiểu 10 ký tự.
5. Manager điền lý do chi tiết và nhấn "Xác nhận Hủy".
6. Hệ thống thực hiện trong một giao dịch nguyên tử (Atomic Transaction):
   - Cập nhật `Invoice`: `status = CANCELLED`, ghi nhận `cancelled_at = now()`, `cancellation_reason = lý do nhập`.
   - Ghi `InvoiceStatusHistory` với `type = CANCEL`, `previous_status`, `new_status = CANCELLED`, `reason = cancellation_reason`, `changed_by_account_id = Manager.id`.
   - **Xử lý hiển thị và thông báo theo trạng thái trước khi hủy**:
     - **Nếu hủy từ `DRAFT`**: **Khách hàng (Customer) hoàn toàn không thấy được hóa đơn đó** dù nó ở trạng thái `DRAFT` hay `CANCELLED`. Không gửi thông báo tới Customer.
     - **Nếu hủy từ `ISSUED` hoặc `OVERDUE`**: Hệ thống tự động gửi thông báo đến Customer qua Web Notification và Email:
       - "Hóa đơn [invoice_code] ([type]) đã bị hủy với lý do: [cancellation_reason]. Vui lòng liên hệ bộ phận hỗ trợ nếu cần thêm thông tin."
       - Khách hàng sẽ nhìn thấy hóa đơn này ở trạng thái `CANCELLED` trong danh sách hóa đơn của Booking.
7. Hệ thống hiển thị nhãn `CANCELLED` màu đỏ trên giao diện chi tiết hóa đơn.

---

### Alternative Flows

#### ALT-01: Điều chỉnh hóa đơn (Hủy hóa đơn cũ và lập lại)
1. Manager phát hiện sai sót về số lượng, đơn giá hoặc thiếu dòng phí trên hóa đơn (`DRAFT`, `ISSUED` hoặc `OVERDUE`).
2. Manager thực hiện hủy hóa đơn bị sai theo Main Flow trên.
3. Sau khi hóa đơn cũ đã chuyển sang `CANCELLED`, Manager tiến hành tạo hóa đơn mới thay thế tại UC-67 (với số tiền chính xác do LM kê). **Đặc biệt đối với hóa đơn `FINAL`: Chỉ khi hóa đơn FINAL cũ đã chuyển sang trạng thái `CANCELLED`, hệ thống mới mở khóa cho phép lập hóa đơn FINAL mới thay thế cho cùng booking này**.
4. Manager phát hành hóa đơn mới cho Khách hàng tại UC-68.

---

### Exception Flows

#### EXC-01: Hóa đơn đã có thanh toán xác nhận
1. Manager cố hủy hóa đơn đang ở `ISSUED` nhưng đã có bản ghi `Receipt` ở trạng thái `CONFIRMED`.
2. Hệ thống chặn lại và báo lỗi: "Không thể hủy hóa đơn đã có khoản thanh toán được xác nhận. Vui lòng liên hệ kế toán để thực hiện quy trình hoàn tiền." (422 INVOICE_HAS_PAYMENT).

#### EXC-02: Lý do hủy không hợp lệ
1. Manager để trống lý do hủy hoặc nhập chuỗi ký tự ngắn hơn 10 ký tự.
2. Hệ thống hiển thị lỗi validation: "Lý do hủy bắt buộc phải có ít nhất 10 ký tự."

#### EXC-03: Vai trò không được phép cố hủy hóa đơn
1. Tài khoản với role khác `LOGISTICS_MANAGER` cố gọi API hủy hóa đơn.
2. Hệ thống trả về lỗi `403 FORBIDDEN`.

---

## Acceptance Criteria

### AC-001: Hủy hóa đơn DRAFT / ISSUED / OVERDUE chưa thanh toán thành công
- **Given**: Hóa đơn ở trạng thái `DRAFT`, `ISSUED`, hoặc `OVERDUE`, chưa có `Receipt` CONFIRMED.
- **When**: Manager nhập lý do hủy hợp lệ (>= 10 ký tự) và xác nhận.
- **Then**: Hóa đơn chuyển sang `CANCELLED`, lưu `cancellation_reason`, ghi `InvoiceStatusHistory` với type `CANCEL`. Nếu hóa đơn trước đó là `ISSUED` hoặc `OVERDUE`, hệ thống gửi thông báo hủy cho Customer.

### AC-002: Chặn hủy khi đã phát sinh thanh toán
- **Given**: Hóa đơn đã có ít nhất một `Receipt` ở trạng thái `CONFIRMED`.
- **When**: Manager cố gắng hủy hóa đơn.
- **Then**: Hệ thống từ chối với lỗi `422 INVOICE_HAS_PAYMENT`. Trạng thái hóa đơn không thay đổi.

### AC-003: Phân quyền duy nhất cho Logistics Manager
- **Given**: Bất kỳ người dùng nào không mang vai trò `LOGISTICS_MANAGER`.
- **When**: Cố gọi API hủy hóa đơn.
- **Then**: Hệ thống trả về lỗi `403 FORBIDDEN`.

### AC-004: Hóa đơn DRAFT bị hủy ẩn hoàn toàn với Customer
- **Given**: Hóa đơn đang ở trạng thái `DRAFT` bị Manager hủy.
- **When**: Customer truy cập danh sách hóa đơn từ màn hình Chi tiết Booking (Booking Details).
- **Then**: Customer hoàn toàn không nhìn thấy hóa đơn này (kể cả ở trạng thái `DRAFT` hay `CANCELLED`), và không nhận bất kỳ thông báo nào.

### AC-005: Hóa đơn OVERDUE có thể chuyển sang PAID hoặc bị hủy
- **Given**: Hóa đơn đang ở trạng thái `OVERDUE` (đã quá hạn thanh toán).
- **When**: Khách hàng thanh toán hoặc Manager quyết định hủy bỏ hóa đơn.
- **Then**: 
  - Nếu Manager ghi nhận thanh toán đủ (theo UC-70), hóa đơn chuyển sang trạng thái `PAID`.
  - Nếu Manager tiến hành hủy hóa đơn (theo UC-71), hóa đơn chuyển sang trạng thái `CANCELLED` và Customer nhận được thông báo hủy.

---

## References

### TDDs
- TDD-006: Kiến trúc Bàn giao, Tài chính & Báo cáo Quản trị

### Rules
- **BR-001 (RBAC)**: Chỉ duy nhất `LOGISTICS_MANAGER` có quyền hủy hóa đơn.
- **BR-002 (Recipient)**: Người nhận thông báo hủy là `Customer` (chỉ áp dụng khi hóa đơn đã từng được phát hành).
- **BR-005 (Cancelled Draft Visibility Rule)**: Hóa đơn đang là `DRAFT` mà bị hủy thì Customer hoàn toàn không thấy được hóa đơn đó trên hệ thống.
- **BR-006 (Overdue Invoice Lifecycle)**: Hóa đơn `OVERDUE` (đã issue, hết hạn thanh toán mà chưa thanh toán) chỉ có thể chuyển thành `PAID` (khi hoàn tất thanh toán) hoặc có thể bị hủy (`CANCELLED`).
- Lý do hủy bắt buộc có độ dài tối thiểu 10 ký tự.

### Dependencies
- **Services**: Invoice Service, Notification Engine
- **UC-67**: Lập hóa đơn (để tạo hóa đơn mới thay thế sau khi hủy)
- **UC-72**: Xem lịch sử trạng thái hóa đơn (truy vết việc hủy)

---

## Non-Functional
- **Data Integrity**: Giao dịch hủy hóa đơn + ghi nhận lịch sử trạng thái là nguyên tử.
- **Auditability**: Lưu đầy đủ thông tin thời gian, lý do hủy và định danh Manager thực hiện.

---

## Out of Scope
- Hoàn trả tiền mặt trực tiếp cho các hóa đơn đã thanh toán.
- Quản lý các chứng từ chi tiêu nội bộ doanh nghiệp.
