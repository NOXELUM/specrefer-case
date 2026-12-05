---
id: UC-20
links:
  depends_on:
    - ref: BR-053
      why: "Quyền quản lý hóa đơn và người nhận"
    - ref: BR-054
      why: "Loại hóa đơn và điều kiện tạo từng loại"
    - ref: BR-056
      why: "Khấu trừ cọc đã trả vào FINAL"
    - ref: BR-058
      why: "Tính tiền phía server và định dạng VND"
    - ref: BR-059
      why: "Chuyển trạng thái và khóa nội dung hóa đơn"
    - ref: ENT-Invoice
      why: "Loại, trạng thái và tổng tiền hóa đơn"
    - ref: ENT-InvoiceItem
      why: "Dòng phí và khoản khấu trừ hóa đơn"
    - ref: ENT-Receipt
      why: "Trạng thái và số tiền biên nhận"
    - ref: API-F1-HOA-DON-THANH-TOAN
      why: "IV4/IV5/IV6 xem danh sách và chi tiết hóa đơn"
---
# UC-20: Xem danh sách / chi tiết hóa đơn (View Invoice List and Detail)

## Metadata

- **Story**: Là Logistics Manager hoặc Customer, tôi muốn xem danh sách và chi tiết các hóa đơn với các loại tương ứng (báo giá, đặt cọc, quyết toán cuối cùng, phụ thu, hóa đơn ghi có/bồi thường), để theo dõi các khoản phí, tình trạng thanh toán, chi tiết khấu trừ đặt cọc và hạn thanh toán.
- **Context**: UC-20 thuộc Flow 1. Đây là chức năng tra cứu (read-only):
  - Hiển thị đầy đủ thông tin loại hóa đơn (`type`: `QUOTATION`, `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`, `CREDIT_NOTE`).
  - Hóa đơn `QUOTATION` hiển thị nhãn "Báo giá - Không yêu cầu thanh toán".
  - Hóa đơn `FINAL` hiển thị rõ ràng dòng cấn trừ đặt cọc (`InvoiceItem` loại `OTHER` - Deposit Deduction) nếu booking có tiền cọc trước đó.
  - Hóa đơn `CREDIT_NOTE` hiển thị rõ khoản chi trả hoặc ghi có cho Khách hàng.
  - **Phân quyền và điểm truy cập (Navigation & RBAC)**:
    - **Customer**: **Chỉ có duy nhất một đường truy cập là từ màn hình Chi tiết Booking (Booking Details)** của chính mình. Customer không có menu "Invoices" trên sidebar, không có quyền vào "Transport Plans", và không có bất kỳ lối truy cập nào khác. Customer chỉ thấy các hóa đơn đã từng phát hành (`ISSUED`, `PAID`, `OVERDUE`, hoặc `CANCELLED` nếu trước đó đã phát hành); **tuyệt đối không thấy hóa đơn ở trạng thái `DRAFT` và không thấy hóa đơn bị hủy khi đang ở trạng thái `DRAFT`**.
    - **Logistics Manager (LM)**: Có đầy đủ 3 đường truy cập (menu Invoices trên sidebar, cột Action trong danh sách Transport Plans, hoặc tab Invoices trong Transport Plan Details). LM xem được toàn bộ hóa đơn trên hệ thống kể cả trạng thái `DRAFT`.
    - **Các role nhân viên khác** (`TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`): Hoàn toàn không có quyền can thiệp hay xem hóa đơn (`403 FORBIDDEN`).
  - Các hóa đơn chi nội bộ (lương bổng, thanh toán garage, chi phí sự cố nội bộ) không xuất hiện trên hệ thống này (Out of Scope).
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `LOGISTICS_MANAGER` hoặc `CUSTOMER`.
- Nếu là `CUSTOMER`:
  - Chỉ xem được hóa đơn thuộc Booking do chính mình tạo.
  - Hóa đơn phải đã từng được phát hành (không được xem hóa đơn `DRAFT` và không được xem hóa đơn bị hủy từ trạng thái `DRAFT`).
  - **Chỉ truy cập thông qua màn hình Booking Details của mình**.
- Các role nhân viên khác bị chặn hoàn toàn.

### Trigger

Người dùng truy cập vào màn hình Hóa đơn theo đúng phân quyền:
- **Đối với Logistics Manager (3 cách truy cập)**:
  - **Cách 1 (Từ Invoices qua Sidebar)**: Manager chọn mục **"Invoices"** từ sidebar để vào danh sách toàn bộ hóa đơn, sau đó chọn một hóa đơn cụ thể để mở màn hình **Invoice Detail** (Chi tiết hóa đơn).
  - **Cách 2 (Từ danh sách Transport Plans qua Sidebar)**: Manager vào mục **"Transport Plans"** từ sidebar, tại cột thao tác (**Actions**) của một bản ghi Transport Plan tương ứng, chọn action xem hóa đơn (**"View Invoices"**) của chuyến này.
  - **Cách 3 (Từ màn hình Transport Plan Details)**: Manager vào chi tiết một kế hoạch vận chuyển (**Transport Plan Details**) từ Transport Plans, sau đó chọn tab/mục **"Invoices"** để xem danh sách các hóa đơn của chuyến này.
- **Đối với Customer (DUY NHẤT 1 cách truy cập)**:
  - Customer mở danh sách đơn hàng (My Bookings) -> Chọn một Booking để mở màn hình **Booking Details (Chi tiết Booking)** -> Chọn tab **"Invoices"** (Hóa đơn). Khách hàng **không còn bất kỳ đường truy cập nào khác** trong hệ thống.

## Flow

### Main Flow — Xem danh sách hóa đơn

1. **Điều hướng vào màn hình Hóa đơn theo vai trò**:
   - **Trường hợp 1: Người dùng là Logistics Manager**:
     - **Tùy chọn 1.1 (Sidebar Invoices)**: Manager nhấn chọn menu **"Invoices"** trên Sidebar. Hệ thống hiển thị danh sách tất cả hóa đơn trên toàn hệ thống (kể cả `DRAFT`).
     - **Tùy chọn 1.2 (Transport Plans Action)**: Manager vào menu **"Transport Plans"** trên Sidebar. Tại cột Thao tác (**Actions**) của một dòng Transport Plan, Manager nhấn chọn **"View Invoices"**. Hệ thống hiển thị danh sách các hóa đơn thuộc chuyến vận chuyển đó.
     - **Tùy chọn 1.3 (Transport Plan Details)**: Manager mở xem chi tiết một Transport Plan (**Transport Plan Details**), sau đó chuyển sang tab **"Invoices"** để xem danh sách các hóa đơn liên kết với chuyến này.
   - **Trường hợp 2: Người dùng là Customer**:
     - Customer vào danh sách đơn của mình (My Bookings) và bấm vào một Booking cụ thể để mở trang **Booking Details**.
     - Tại trang **Booking Details**, Customer nhấn chuyển sang tab **"Invoices"** (Hóa đơn).
     - *(Customer không có menu "Invoices" trên Sidebar và không có quyền truy cập màn hình Transport Plans)*.
2. Hệ thống áp dụng bộ lọc phân quyền RBAC:
   - Nếu là `LOGISTICS_MANAGER`: Trả về danh sách hóa đơn theo ngữ cảnh (toàn bộ hoặc theo chuyến đã chọn), bao gồm cả hóa đơn `DRAFT` và hóa đơn bị hủy từ `DRAFT`.
   - Nếu là `CUSTOMER`: Hệ thống chỉ truy vấn và trả về danh sách hóa đơn thuộc đúng Booking đang xem của Customer đó, với điều kiện loại trừ hóa đơn `DRAFT` và loại trừ hóa đơn bị hủy khi đang ở `DRAFT` (chỉ hiển thị `ISSUED`, `PAID`, `OVERDUE`, và `CANCELLED` nếu hóa đơn đó từng được phát hành).
   - Nếu là role khác: Trả lỗi `403 FORBIDDEN`.
3. Hệ thống hiển thị bảng danh sách hóa đơn với các cột thông tin:
   - `invoice_code`: Mã hóa đơn (INV-YYYYMMDD-XXXX).
   - `booking_code`: Mã booking tương ứng.
   - `customer_name`: Tên khách hàng (người nhận hóa đơn).
   - `type`: Loại hóa đơn (`QUOTATION`, `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`, `CREDIT_NOTE`).
   - `total_amount` & `currency`: Tổng tiền và loại tiền tệ.
   - `status`: Trạng thái (`DRAFT`, `ISSUED`, `PAID`, `OVERDUE`, `CANCELLED`).
   - `due_date`: Hạn thanh toán (hoặc hạn hiệu lực đối với QUOTATION).
   - `issued_at`: Thời điểm phát hành.
4. Người dùng có thể lọc và tìm kiếm danh sách (đối với giao diện của Manager):
   - `type`: Lọc theo loại hóa đơn (Báo giá, Đặt cọc, Quyết toán, Phụ thu, Ghi có).
   - `status`: Lọc theo trạng thái thanh toán.
   - Khoảng thời gian `due_date` hoặc `issued_at`.
   - Tìm kiếm theo `invoice_code` hoặc `booking_code`.
5. Người dùng xem danh sách với thông tin phân trang chuẩn: `items`, `pageIndex`, `pageSize`, `totalItems`, `totalPages`.

---

### Alternative Flow — Xem chi tiết hóa đơn

1. Người dùng nhấn vào một hóa đơn cụ thể từ danh sách.
2. Hệ thống kiểm tra quyền truy cập của người dùng đối với hóa đơn đó:
   - Customer chỉ được xem nếu hóa đơn thuộc Booking của mình và `status != 'DRAFT'`.
3. Hệ thống hiển thị chi tiết hóa đơn (**Invoice Detail**):
   - **Thông tin chung**: `invoice_code`, `type`, `status`, `currency`, `due_date`, `issued_at`, `paid_at`, `billing_note`.
   - **Thông tin Khách hàng**: Tên, email, số điện thoại của Customer nhận hóa đơn.
   - **Thông tin Booking**: `booking_code`, tuyến đường (origin -> destination), ngày xuất phát.
   - **Danh sách dòng chi phí (`InvoiceItem`)**:
     - Hiển thị từng dòng: `item_type`, `description`, `quantity`, `unit_price`, `line_amount`, `note`.
     - Với hóa đơn `FINAL`: Hiển thị rõ ràng dòng khấu trừ đặt cọc tự động (nếu có) với số tiền âm, thể hiện khoản cọc đã nộp trước đó được trừ trực tiếp vào số tiền quyết toán.
     - Với hóa đơn `QUOTATION`: Hiển thị cảnh báo trực quan: *"Hóa đơn báo giá tham khảo - Không yêu cầu thanh toán"*.
   - **Tổng hợp tài chính**: 
     - `subtotal`: Tổng số tiền của các dòng phí.
     - `tax_amount`: Tiền thuế tính theo thuế suất **cố định 20%** (`subtotal * 0.20`).
     - `discount_amount`: Bằng 0 do **hệ thống không có chương trình khuyến mãi / promotion**.
     - `total_amount`: Số tiền thực tế cần thanh toán sau thuế và trừ tiền đặt cọc (đối với hóa đơn FINAL).
   - **Lịch sử thanh toán & Biên nhận (`Receipt`)**: Nếu hóa đơn đã có thanh toán, hiển thị danh sách các biên nhận liên quan (`receipt_code`, `amount`, `payment_method`, `paid_at`, `status`).
4. **Các thao tác nghiệp vụ khả dụng từ màn hình Chi tiết Hóa đơn** (áp dụng cho Logistics Manager):
   - **Chỉnh sửa hóa đơn ("Edit Invoice")**: Nếu hóa đơn đang ở trạng thái `DRAFT`, Manager có thể nhấn "Edit" để cập nhật các dòng phí, hạn thanh toán và ghi chú (chuyển sang UC-18 ALT-04).
   - **Tạo hóa đơn khác cho chuyến này ("Create another invoice for this transport")**: Manager nhấn nút này để mở form lập thêm một hóa đơn khác cho cùng Booking / Chuyến vận chuyển hiện tại (chuyển sang UC-18, ví dụ: tạo tiếp hóa đơn FINAL sau khi đã có DEPOSIT, hoặc lập hóa đơn SUPPLEMENTARY, CREDIT_NOTE).
   - **Phát hành hóa đơn ("Issue Invoice")**: Nếu hóa đơn đang ở `DRAFT` (chuyển sang UC-19).
   - **Ghi nhận thanh toán ("Record Payment")**: Nếu hóa đơn đang ở `ISSUED` hoặc `OVERDUE` và khác QUOTATION (chuyển sang UC-21).

---

### Exception Flows

#### EXC-01: Customer cố tình truy cập hóa đơn của người khác hoặc hóa đơn không tồn tại
1. Customer cố tình nhập URL trực tiếp để truy cập hóa đơn thuộc Booking của khách hàng khác, hoặc hóa đơn không tồn tại.
2. Hệ thống trả về mã lỗi `404 INVOICE_NOT_FOUND`.

#### EXC-02: Customer cố xem hóa đơn ở trạng thái DRAFT
1. Customer cố truy cập ID của một hóa đơn đang ở trạng thái `DRAFT` (chưa được Manager phát hành).
2. Hệ thống chặn và trả về lỗi `403 FORBIDDEN`: "Customer cannot view draft invoices."

#### EXC-03: Customer cố truy cập trang quản lý hóa đơn tổng hoặc kế hoạch vận chuyển
1. Customer cố tình truy cập các đường dẫn URL nội bộ như `/invoices` (danh sách hóa đơn tổng) hoặc `/transport-plans`.
2. Hệ thống lập tức từ chối quyền và chuyển hướng về trang cá nhân kèm mã lỗi `403 FORBIDDEN`.

#### EXC-04: Vai trò nhân viên khác cố truy cập
1. Tài xế, hộ tống, điều phối xe hoặc chuyên viên hồ sơ cố truy cập danh sách/chi tiết hóa đơn.
2. Hệ thống chặn và trả về lỗi `403 FORBIDDEN`.

---

## Acceptance Criteria

### AC-001: Customer chỉ xem hóa đơn từ Booking Details và không thấy DRAFT
- **Given**: Customer A đăng nhập vào hệ thống.
- **When**: Customer mở trang Chi tiết Booking của mình và chuyển sang tab "Invoices".
- **Then**: Customer chỉ thấy các hóa đơn thuộc Booking đó có trạng thái từ `ISSUED` trở lên. Customer không thấy menu "Invoices" trên Sidebar và không có đường truy cập nào khác.

### AC-002: Customer bị chặn khi cố truy cập ngoài Booking Details
- **Given**: Customer A đăng nhập.
- **When**: Customer cố truy cập đường dẫn URL `/invoices` hoặc URL của hóa đơn khác.
- **Then**: Hệ thống chặn và trả lỗi `403 FORBIDDEN` hoặc `404 INVOICE_NOT_FOUND`.

### AC-003: Logistics Manager có đủ 3 lối vào xem hóa đơn
- **Given**: Logistics Manager đăng nhập.
- **When**: Manager truy cập qua menu Sidebar Invoices, Action trong Transport Plans, hoặc tab Invoices trong Transport Plan Details.
- **Then**: Hệ thống mở đúng danh sách hóa đơn theo ngữ cảnh tương ứng và cho phép xem toàn bộ hóa đơn kể cả `DRAFT`.

### AC-004: Hiển thị dòng khấu trừ đặt cọc trên hóa đơn FINAL
- **Given**: Hóa đơn `FINAL` của một Booking đã thanh toán cọc trước đó.
- **When**: Người dùng (Manager hoặc Customer của booking) mở xem chi tiết hóa đơn.
- **Then**: Bảng dòng phí hiển thị rõ dòng khấu trừ đặt cọc với số tiền âm, và tổng tiền `total_amount` thể hiện số tiền còn lại sau khi trừ cọc.

### AC-005: Chặn các role nội bộ khác
- **Given**: Người dùng đăng nhập với role `DRIVER`, `ESCORT`, `FLEET_ROUTE_COORDINATOR`, hoặc `TRANSPORT_SPECIALIST`.
- **When**: Cố gắng truy cập màn hình hoặc API xem hóa đơn.
- **Then**: Hệ thống trả về lỗi `403 FORBIDDEN`.

### AC-006: Hiển thị đúng thuế suất 20% và không có chương trình khuyến mãi
- **Given**: Người dùng mở màn hình Chi tiết Hóa đơn.
- **When**: Xem phần tổng hợp tài chính.
- **Then**: Hệ thống hiển thị rõ ràng `tax_amount` tương ứng mức thuế suất cố định 20% và hiển thị tổng tiền thanh toán `total_amount = subtotal + tax_amount` chính xác theo tiền tệ VND số nguyên (không áp dụng chiết khấu, `discount_amount = 0`).

### AC-007: Khách hàng không thấy hóa đơn DRAFT và hóa đơn hủy từ DRAFT
- **Given**: Booking có hóa đơn đang ở trạng thái `DRAFT` hoặc hóa đơn bị hủy từ trạng thái `DRAFT`.
- **When**: Customer mở tab "Invoices" trong màn hình Booking Details của mình.
- **Then**: Danh sách hóa đơn của Customer hoàn toàn không hiển thị các hóa đơn này. Customer chỉ thấy các hóa đơn đã từng được phát hành (`ISSUED`, `PAID`, `OVERDUE`, hoặc `CANCELLED` nếu bị hủy sau khi đã phát hành).

---

## References

### TDDs
- TDD-006: Kiến trúc Bàn giao, Tài chính & Báo cáo Quản trị

### Rules
- **BR-001 (RBAC & Entry Points)**: 
  - Khách hàng (`CUSTOMER`) **chỉ có duy nhất một điểm truy cập** là từ màn hình Chi tiết Booking (`Booking Details`) của chính mình. Customer không có menu Invoices trên sidebar và không xem được hóa đơn DRAFT.
  - Logistics Manager (`LOGISTICS_MANAGER`) có quyền truy cập qua cả 3 điểm: Sidebar Invoices, Transport Plans Actions, và Transport Plan Details.
  - Các role khác không có quyền xem hóa đơn.
- **BR-002 (Recipient)**: Người nhận hóa đơn luôn là `Customer`.
- **BR-003 (Deposit Deduction Display)**: Thể hiện minh bạch dòng cấn trừ tiền cọc vào hóa đơn final.
- **BR-004 (Tax & Promotion Rule)**: Thuế suất cố định là **20%** (`tax_rate = 20%`). Hệ thống không áp dụng chương trình khuyến mãi / giảm giá (`discount_amount = 0`).
- **BR-005 (Cancelled Draft Invisibility Rule)**: Hóa đơn đang ở trạng thái `DRAFT` mà bị hủy thì Khách hàng hoàn toàn không nhìn thấy trên hệ thống.
- Danh sách rỗng trả về mã `200 OK` với `items: []`.

### Dependencies
- **Services**: Invoice Service
- **UC-18**: Lập hóa đơn thanh toán
- **UC-21**: Ghi nhận thanh toán

---

## Non-Functional
- **Performance**: Danh sách hóa đơn phản hồi trong `<= 800ms` với dữ liệu lên tới 10,000 bản ghi.
- **Pagination**: Mặc định `pageSize = 20`.

---

## Out of Scope
- Xuất hóa đơn ra định dạng PDF chính thức.
- Xem sổ cái chi tiêu nội bộ công ty.
