# UC-67: Lập hóa đơn thanh toán (Create Invoice)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn lập các hóa đơn theo từng giai đoạn (đặt cọc, quyết toán cuối cùng, phụ thu cho các khoản phát sinh ngoài báo giá, hóa đơn ghi có/bồi thường khiếu nại) gửi đến Khách hàng, để quản lý chính xác các khoản thu chi, tự động cấn trừ đặt cọc và minh bạch nghĩa vụ tài chính với Khách hàng.
- **Context**: UC-67 thuộc Flow 6. Logistics Manager là người trực tiếp kê khai các khoản tiền và lập hóa đơn thủ công trong hệ thống cho các loại hóa đơn phát sinh nghiệp vụ. Hệ thống hỗ trợ 5 loại hóa đơn (`invoice_type`):
  - `QUOTATION` (Hóa đơn báo giá): Khi Booking đã được duyệt (`APPROVED`) và LM lập/lưu hóa đơn Báo giá (API IV2/IV3 cho booking 1–9 ngựa), hệ thống **tự động tính toán và điền sẵn các dòng phí (`InvoiceItem`)** dựa trên bảng giá `PriceList` và `PriceListItem` đang hoạt động (từ 10 ngựa LM nhập tay); **các dòng phí hệ thống dựng là cố định (read-only)**, không yêu cầu thanh toán. *(Việc duyệt Booking ở UC-13 chỉ tạo `Transport CREATED`, LM chủ động lập `QUOTATION` và `DEPOSIT` ở Flow 6 theo BR-044).*
  - `DEPOSIT` (Hóa đơn đặt cọc): Thu tiền cọc từ khách hàng trước khi thực hiện vận chuyển (thường là 40% giá trị hợp đồng từ báo giá định mức).
  - `FINAL` (Hóa đơn quyết toán cuối cùng): Quyết toán toàn bộ chi phí sau khi hoàn thành chuyến đi. **Mỗi Booking chỉ có duy nhất một hóa đơn FINAL có hiệu lực. Hệ thống tuyệt đối không chấp nhận tạo hóa đơn FINAL thứ hai cho cùng một booking, trừ khi hóa đơn FINAL trước đó đã bị hủy (`CANCELLED`)**. Nếu Booking đã có hóa đơn `DEPOSIT` đã thanh toán (`PAID`), hệ thống **tự động thêm một dòng chi phí (InvoiceItem) khấu trừ tiền đặt cọc** (tiền cọc không hoàn lại bằng tiền mặt mà trừ trực tiếp sang hóa đơn final).
  - `SUPPLEMENTARY` (Hóa đơn phụ thu): **Thu các khoản thu khác và chi phí bổ sung phát sinh ngoài báo giá định mức gốc** (ví dụ: phát sinh dịch vụ chăm sóc đặc biệt, lưu kho bãi/chuồng trạm nghỉ thêm ngày, chi phí thay đổi lộ trình theo yêu cầu khách hàng). Do báo giá gốc `QUOTATION` là cố định không edit, mọi khoản thu điều chỉnh hoặc thu thêm đều bắt buộc phải kê khai qua hóa đơn `SUPPLEMENTARY`.
  - `CREDIT_NOTE` (Hóa đơn ghi có / Chi ra / Bồi thường khiếu nại): Khoản chi trả/giảm trừ cho khách hàng (ví dụ: bồi thường khiếu nại Claim). **Nếu là hóa đơn Claim, hệ thống bắt buộc kiểm tra hóa đơn FINAL của Booking đó đã được đánh dấu là `PAID`**.
  - **Phương thức kê khai dòng phí**: Do tính năng tổng hợp thu chi thực tế của UC-66 (đề xuất tự động các dòng chi phí hóa đơn) **chưa được triển khai**, nên Logistics Manager sẽ **trực tiếp kê khai và nhập thủ công** các dòng chi phí thay vì sử dụng đề xuất tự động. Việc sử dụng đề xuất sẽ được áp dụng khi phát triển xong tính năng báo cáo thu chi của UC-66.
  - **Quy tắc Emergency Cost (Đã triển khai)**: Khi phát sinh chi phí khẩn cấp dọc đường được Logistics Manager phê duyệt tại UC-61-a (kéo xe, sửa chữa, thuê xe thay thế, viện phí thú y), hệ thống tự động tổng hợp vào chỉ số `TotalEmergencyCost` của chuyến đi (ghi nhận trong thực thể `FinancialReport`). Khoản chi phí này được Logistics Manager kê khai vào hóa đơn phụ thu `SUPPLEMENTARY` gửi Khách hàng (nếu thuộc trách nhiệm chi trả theo hợp đồng) hoặc quyết toán theo chính sách bảo hiểm.
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `LOGISTICS_MANAGER`. Các role khác (`TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`) hoàn toàn **không được phép can thiệp**.
- Booking hợp lệ và trạng thái phù hợp với từng loại hóa đơn mà Manager lập thủ công:
  - Hóa đơn `QUOTATION`: Được Logistics Manager khởi tạo khi Booking đang `APPROVED` (1–9 ngựa: server tự động dựng `InvoiceItem` từ `PriceList` đang hoạt động, khóa chỉnh sửa dòng; $\ge 10$ ngựa: LM nhập tay); **không tự động sinh trong UC-13**.
  - Với `DEPOSIT`: Booking đang `APPROVED` (thường được lập sau khi hệ thống đã sinh `QUOTATION`).
  - Với `FINAL`: Transport ở trạng thái `COMPLETED` (đã hoàn tất chuyến và bàn giao) và **chưa có bất kỳ hóa đơn `FINAL` nào khác ngoài những hóa đơn đã bị hủy (`CANCELLED`)**.
  - Với `CREDIT_NOTE` (cho trường hợp bồi thường Claim): Booking **bắt buộc đã có hóa đơn `FINAL` ở trạng thái `PAID`**.
  - Với `SUPPLEMENTARY`: Dùng để kê khai các khoản thu khác, phụ phí hoặc chi phí phát sinh ngoài Báo giá gốc; Booking đã phát hành hóa đơn hoặc đang trong quá trình thực hiện vận chuyển.
- Booking chưa có hóa đơn cùng loại đang ở trạng thái `DRAFT`, `ISSUED`, hoặc `OVERDUE` chưa giải quyết (với `FINAL`, không cho phép tồn tại bất kỳ hóa đơn `FINAL` thứ hai nào dù ở trạng thái `PAID`, trừ khi hóa đơn `FINAL` trước đã bị hủy `CANCELLED`).

### Trigger

Manager thực hiện một trong các hành động sau để mở màn hình lập hoặc chỉnh sửa hóa đơn:
- **Lối vào 1 (Từ Invoices qua Sidebar)**: Manager vào mục "Invoices" từ sidebar, mở màn hình Chi tiết hóa đơn (Invoice Detail), sau đó chọn **"Edit"** (nếu hóa đơn là DRAFT) hoặc chọn **"Create another invoice for this transport"** (Tạo hóa đơn khác cho chuyến này).
- **Lối vào 2 (Từ danh sách Transport Plans qua Sidebar)**: Manager vào mục "Transport Plans" từ sidebar, tại cột thao tác (Actions) của một Transport Plan tương ứng, chọn action **"Create Invoice"** (Lập hóa đơn).
- **Lối vào 3 (Từ màn hình Transport Plan Details)**: Manager mở xem chi tiết một Transport Plan từ danh sách và nhấn nút **"Create Invoice"** (Lập hóa đơn) trên thanh công cụ của trang chi tiết.

## Flow

### Main Flow

1. **Điều hướng vào màn hình lập/quản lý hóa đơn**:
   Manager truy cập vào màn hình tạo/chỉnh sửa hóa đơn qua một trong các phương thức:
   - **Cách 1: Từ màn hình Hóa đơn (Invoices) trên Sidebar**:
     - 1.1. Manager nhấn chọn menu **"Invoices"** trên Sidebar để vào danh sách hóa đơn.
     - 1.2. Nhấn chọn vào một hóa đơn bất kỳ để mở màn hình **Invoice Detail** (Chi tiết hóa đơn).
     - 1.3. Tại màn hình Chi tiết hóa đơn:
       - Nếu hóa đơn đang ở trạng thái `DRAFT`: Manager có thể chọn **"Edit"** để tiếp tục chỉnh sửa hóa đơn hiện tại (chuyển sang ALT-04).
       - Hoặc Manager nhấn nút **"Create another invoice for this transport"** (Tạo hóa đơn khác cho chuyến này) để mở form tạo một hóa đơn mới cho cùng chuyến vận chuyển/booking này (ví dụ: tạo hóa đơn FINAL sau khi đã có DEPOSIT, hoặc tạo SUPPLEMENTARY / CREDIT_NOTE).
   - **Cách 2: Từ màn hình Kế hoạch vận chuyển (Transport Plans) trên Sidebar**:
     - 2.1. Manager nhấn chọn menu **"Transport Plans"** trên Sidebar để vào danh sách kế hoạch vận chuyển.
     - 2.2. Tại cột Thao tác (**Actions**) của một bản ghi Transport Plan tương ứng, Manager nhấn vào menu hành động và chọn **"Create Invoice"** (Lập hóa đơn).
     - 2.3. Hệ thống mở form lập hóa đơn mới, tự động liên kết với Booking và Chuyến vận chuyển (Transport) của Transport Plan đã chọn.
   - **Cách 3: Từ màn hình Chi tiết Kế hoạch vận chuyển (Transport Plan Details)**:
     - 3.1. Trên thanh công cụ/header của trang chi tiết, Manager nhấn nút **"Create Invoice"** (Lập hóa đơn cho chuyến này).
     - 3.2. Hệ thống mở form lập hóa đơn mới gắn liền với ngữ cảnh chuyến vận chuyển này.
2. Hệ thống hiển thị giao diện tạo hóa đơn với các trường thông tin:
   - Loại hóa đơn (`type`: `QUOTATION`, `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`, `CREDIT_NOTE`).
     *(Lưu ý: Với `QUOTATION` 1–9 ngựa, `DEPOSIT`, `FINAL`, server tự động dựng các dòng `InvoiceItem` theo công thức `PriceList`/cọc/phát sinh trong Flow 6 — không nhận chỉnh sửa thủ công dòng phí).*
   - Đơn vị tiền tệ (`currency`): Mặc định là **`VND`** (lưu vào trường `currency varchar(3) [not null]` của bảng `Invoice` theo chuẩn DB V9). Số tiền (`decimal(18,2)`) được tính toán và xử lý theo quy chuẩn số nguyên VND không có cents/phần thập phân theo BR-058.
   - Hạn thanh toán (`due_date`).
   - Ghi chú thanh toán (`billing_note`).
   - Đối tượng nhận: Khách hàng của Booking (`Customer` - cố định theo Booking, không thể thay đổi sang đối tượng khác).
3. Manager chọn loại hóa đơn (`type`). Hệ thống thực hiện kiểm tra nghiệp vụ tự động:
   - **Trường hợp chọn `CREDIT_NOTE` cho mục đích bồi thường Claim**: Hệ thống truy vấn kiểm tra hóa đơn `FINAL` của Booking. Nếu chưa có hóa đơn `FINAL` hoặc hóa đơn `FINAL` chưa có trạng thái `PAID`, hệ thống lập tức thông báo lỗi và không cho phép tạo (chuyển sang EXC-01).
   - **Trường hợp chọn `FINAL`**:
     - **Kiểm tra tính duy nhất của hóa đơn FINAL**: Hệ thống kiểm tra xem Booking đã có hóa đơn `FINAL` nào ở các trạng thái `DRAFT`, `ISSUED`, `OVERDUE`, hoặc `PAID` hay chưa. Nếu đã có bất kỳ hóa đơn `FINAL` nào chưa bị hủy, hệ thống **tuyệt đối từ chối tạo hóa đơn FINAL thứ hai** cho cùng booking và báo lỗi ngay (chuyển sang EXC-04). Chỉ cho phép tạo nếu chưa có hóa đơn FINAL nào, hoặc tất cả hóa đơn FINAL trước đó của booking đều đã ở trạng thái `CANCELLED`.
     - Tự động kiểm tra xem Booking có hóa đơn `DEPOSIT` với trạng thái `PAID` hay không để chuẩn bị cấn trừ.
   - **Trường hợp chọn `SUPPLEMENTARY`**: Dùng để lập hóa đơn thu các khoản phụ thu, chi phí bổ sung phát sinh ngoài báo giá định mức `QUOTATION` đã gửi khách hàng (xem ALT-01).
4. Hệ thống tải và hiển thị danh sách dòng phí (`InvoiceItem`):
   - **Lưu ý về tính năng đề xuất dòng phí từ UC-66 & Chi phí khẩn cấp (Emergency Cost)**:
     - Do tính năng tổng hợp thu chi thực tế của UC-66 (tự động đề xuất các dòng chi phí như cước tuyến `TRANSPORT_FEE`, phí dịch vụ `HORSE_SERVICE_FEE`, hồ sơ `COMPLIANCE_FEE`...) **chưa được triển khai**, nên Logistics Manager sẽ **kê khai và nhập thủ công** các dòng chi phí thay vì sử dụng đề xuất tự động. Việc tự động điền các dòng phí theo đề xuất sẽ chính thức được áp dụng sau khi hệ thống hoàn thiện tính năng báo cáo thu chi của UC-66.
     - Tính năng chi phí phát sinh khẩn cấp (`EMERGENCY_COST`) cũng **chưa được triển khai**, do đó hóa đơn loại trừ chi phí này (mặc định chi phí này bằng 0, không tính vào hóa đơn).
   - **Tự động khấu trừ Deposit (khi type = FINAL)**: Nếu tìm thấy hóa đơn `DEPOSIT` đã `PAID` của cùng booking, hệ thống **tự động thêm một dòng `InvoiceItem` khấu trừ đặt cọc**:
     - `item_type`: `OTHER`
     - `description`: "Khấu trừ tiền đặt cọc đã thanh toán (Deposit Deduction - INV-YYYYMMDD-XXXX)"
     - `quantity`: 1
     - `unit_price`: -[Số tiền deposit đã thanh toán (số nguyên VND)]
     - `line_amount`: -[Số tiền deposit đã thanh toán (số nguyên VND)]
     - `note`: "Tự động khấu trừ theo cọc đã thanh toán; tiền cọc không hoàn lại bằng tiền mặt mà cấn trừ trực tiếp vào hóa đơn quyết toán."
5. Manager trực tiếp kê khai, nhập thủ công danh sách dòng phí:
   - **Thêm dòng phí mới**: nhập `item_type`, `description`, `quantity`, `unit_price` (số nguyên VND $> 0$), `horse_id` (nếu có).
   - **Sửa dòng phí hiện có**: chỉnh sửa `description`, `quantity`, `unit_price` (số nguyên VND), `note`.
   - **Xóa dòng phí**: xóa dòng phí không phù hợp (ngoại trừ dòng khấu trừ cọc tự động do hệ thống sinh).
6. Manager nhập `due_date` và `billing_note` (nếu có), sau đó nhấn "Lưu Nháp" (Save Draft).
7. Hệ thống thực hiện trong một giao dịch nguyên tử (Atomic Transaction):
   - Sinh mã hóa đơn duy nhất: `INV-YYYYMMDD-XXXX`.
   - Tính toán lại server-side theo chuẩn số nguyên VND (BR-058):
     - `subtotal`: Tổng tiền các dòng phí hợp lệ do Manager nhập thủ công (số nguyên VND).
     - *(Lưu ý DB v9 SSOT: Bảng Invoice không có cột emergency_cost. Nếu có chi phí khẩn cấp được duyệt cần thu khách hàng, khoản đó được biểu diễn dưới dạng dòng InvoiceItem với item_type = EMERGENCY_COST và liên kết 1-1 qua emergency_cost_request_id)*.
     - `tax_amount`: Tiền thuế được **ghi nhận cố định với thuế suất 20% và làm tròn đến hàng đơn vị**: `tax_amount = (long) Math.Round(subtotal * 0.20m, MidpointRounding.AwayFromZero)`.
     - `discount_amount`: Luôn luôn bằng 0 do **hệ thống không có chương trình khuyến mãi / promotion**.
     - `total_amount`: `subtotal + tax_amount` (tự động cấn trừ dòng deposit nếu có đối với hóa đơn FINAL).
   - Lưu bản ghi `Invoice` với:
     - `booking_id`: ID của booking hiện tại.
     - `employee_id`: ID của Manager đang thao tác.
     - `type`: Loại hóa đơn đã chọn.
     - `status`: `DRAFT`.
     - `currency`: `'VND'` (theo chuẩn DB V9).
     - `subtotal`, `tax_amount`, `discount_amount`, `total_amount` (`decimal(18,2)` làm tròn số nguyên).
     - `due_date`, `billing_note`.
   - Lưu danh sách `InvoiceItem`.
   - Ghi `InvoiceStatusHistory` với `type = CREATE`, `previous_status = null`, `new_status = DRAFT`, `changed_by_account_id = Manager.id`.
8. Hệ thống hiển thị hóa đơn nháp với nhãn trạng thái `DRAFT`, loại hóa đơn tương ứng, tổng tiền và mã hóa đơn.

---

### Alternative Flows

#### ALT-01: Lập hóa đơn Phụ thu (SUPPLEMENTARY) cho các khoản thu khác phát sinh ngoài Báo giá
1. Do báo giá `QUOTATION` gốc được hệ thống tự động sinh và **hoàn toàn cố định không cho phép chỉnh sửa**, khi có bất kỳ khoản phí phát sinh nào ngoài phạm vi định mức ban đầu (ví dụ: phát sinh dịch vụ chăm sóc thú y đặc biệt, lưu chuồng thêm ngày, thay đổi địa điểm giao ngựa...), Manager chọn loại hóa đơn là `SUPPLEMENTARY`.
2. Manager nhập các dòng phí cần thu thêm (`item_type`, `description`, `quantity`, `unit_price`).
3. Manager nhập hạn thanh toán `due_date` và lưu nháp. Hóa đơn `SUPPLEMENTARY` sẵn sàng để phát hành và thu tiền từ Khách hàng độc lập với báo giá gốc.

#### ALT-02: Lập hóa đơn Đặt cọc (DEPOSIT)
1. Manager chọn loại hóa đơn là `DEPOSIT` khi Booking ở giai đoạn `APPROVED` hoặc `PLANNING`.
2. Manager kê khai số tiền cọc (mặc định là 40% giá trị hợp đồng từ báo giá định mức `QUOTATION` đã sinh) với `item_type = OTHER`, mô tả "Tiền đặt cọc vận chuyển".
3. Manager lưu nháp. Hóa đơn `DEPOSIT` sẵn sàng để phát hành và thu tiền trước chuyến đi.

#### ALT-03: Sửa hóa đơn đang ở trạng thái DRAFT
1. Manager mở lại một hóa đơn thủ công (`DEPOSIT`, `FINAL`, `SUPPLEMENTARY`, `CREDIT_NOTE`) đang ở trạng thái `DRAFT`.
   *(Lưu ý: Hóa đơn `QUOTATION` do hệ thống sinh là cố định/read-only, tuyệt đối không thể chỉnh sửa dù ở bất kỳ trạng thái nào).*
2. Manager điều chỉnh dòng phí, hạn thanh toán hoặc ghi chú.
3. Manager nhấn "Lưu Nháp".
4. Hệ thống cập nhật `Invoice` và các `InvoiceItem`, tính lại tổng tiền server-side, cập nhật `updated_at`.

---

### Exception Flows

#### EXC-01: Lập hóa đơn Claim khi hóa đơn FINAL chưa PAID
1. Manager cố gắng tạo hóa đơn bồi thường/khiếu nại (`CREDIT_NOTE` cho Claim) cho Booking khi:
   - Booking chưa từng có hóa đơn `FINAL`; HOẶC
   - Hóa đơn `FINAL` của Booking chưa đạt trạng thái `PAID` (ví dụ vẫn đang `DRAFT`, `ISSUED`, hoặc `OVERDUE`).
2. Hệ thống chặn thao tác và trả về thông báo lỗi:
   - Mã lỗi: `422 UNPAID_FINAL_INVOICE`.
   - Thông báo: "Không thể lập hóa đơn khiếu nại/bồi thường (Claim). Hóa đơn quyết toán cuối cùng (FINAL) của booking phải được thanh toán hoàn tất (PAID) trước."

#### EXC-02: Tài khoản không có thẩm quyền cố gắng thao tác
1. Người dùng với vai trò khác Manager (`TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`, `CUSTOMER`) cố gắng gọi API tạo hóa đơn.
2. Hệ thống chặn quyền và trả về mã lỗi `403 FORBIDDEN`: "Only Logistics Manager is authorized to create invoices."

#### EXC-03: Dòng phí không hợp lệ
1. Manager nhập dòng phí có `quantity <= 0` hoặc `unit_price <= 0` (ngoại trừ dòng cấn trừ đặt cọc tự động do hệ thống sinh).
2. Hệ thống báo lỗi validation: "Số lượng và đơn giá phải lớn hơn 0." và ngăn chặn việc lưu.

#### EXC-04: Đã tồn tại hóa đơn cùng loại hoặc cố tình tạo hóa đơn FINAL thứ hai
1. Manager thao tác tạo hóa đơn khi:
   - Cố tạo hóa đơn `DEPOSIT` khi booking đã có một hóa đơn `DEPOSIT` đang ở trạng thái `DRAFT`, `ISSUED`, hoặc `OVERDUE`; HOẶC
   - Cố tạo hóa đơn `FINAL` thứ hai cho cùng một booking khi booking **đã có một hóa đơn `FINAL` ở bất kỳ trạng thái nào khác `CANCELLED`** (kể cả khi hóa đơn FINAL trước đó đang ở `DRAFT`, `ISSUED`, `OVERDUE` hoặc đã thanh toán `PAID`).
2. Hệ thống chặn thao tác và trả về mã lỗi:
   - Với `FINAL`: Mã lỗi `409 FINAL_INVOICE_ALREADY_EXISTS` — "Booking này đã có hóa đơn quyết toán cuối cùng (FINAL). Hệ thống không chấp nhận tạo hóa đơn FINAL thứ hai cho cùng một booking, trừ khi hóa đơn FINAL trước đó đã bị hủy."
   - Với các loại khác: Mã lỗi `409 INVOICE_ALREADY_EXISTS` — "Hóa đơn cùng loại đang tồn tại và chưa hoàn tất. Vui lòng chỉnh sửa hoặc hủy hóa đơn hiện có."

---

## Acceptance Criteria

### AC-001: Lưu hóa đơn nháp thành công theo đúng loại
- **Given**: Manager chọn Booking hợp lệ và nhập các dòng phí với loại hóa đơn `DEPOSIT` hoặc `QUOTATION`.
- **When**: Nhấn "Lưu Nháp".
- **Then**: Hệ thống sinh `invoice_code` duy nhất, lưu `Invoice` với `type` tương ứng, `status = DRAFT`, các `InvoiceItem` được lưu đầy đủ, và ghi `InvoiceStatusHistory` với `type = CREATE`.

### AC-002: Tự động khấu trừ Deposit vào hóa đơn FINAL
- **Given**: Booking đã có một hóa đơn `DEPOSIT` với `status = PAID` (số tiền 30,000,000 [currency]).
- **When**: Manager lập hóa đơn `FINAL` cho Booking này.
- **Then**: Hệ thống tự động thêm 1 dòng `InvoiceItem` loại `OTHER` với mô tả khấu trừ đặt cọc, `line_amount = -30,000,000 [currency]`. Tổng tiền `total_amount` của hóa đơn `FINAL` tự động giảm đi đúng 30,000,000 [currency]. Tiền đặt cọc không được chi trả lại bằng tiền mặt cho khách hàng.

### AC-003: Chặn lập hóa đơn Claim khi FINAL chưa PAID
- **Given**: Booking có yêu cầu bồi thường khiếu nại (Claim), nhưng hóa đơn `FINAL` của Booking đang ở trạng thái `ISSUED` (chưa thanh toán).
- **When**: Manager cố gắng tạo hóa đơn `CREDIT_NOTE` / hóa đơn bồi thường Claim cho Booking này.
- **Then**: Hệ thống từ chối lưu, trả lỗi `422 UNPAID_FINAL_INVOICE` và yêu cầu hóa đơn `FINAL` phải ở trạng thái `PAID` trước.

### AC-004: Hóa đơn QUOTATION (1–9 ngựa) dựng dòng phí tự động, cố định không cho phép chỉnh sửa
- **Given**: Booking đã được phê duyệt (`APPROVED`) tại UC-13 với `1–9` ngựa.
- **When**: Logistics Manager khởi tạo hóa đơn `QUOTATION` ở Flow 6 theo bảng giá `PriceList` đang hoạt động (`IV2`).
- **Then**: Hóa đơn mang tính chất báo giá định mức, server tự dựng các `InvoiceItem` snapshot cố định, không yêu cầu thanh toán bắt buộc, không bị tự động đánh dấu quá hạn (`OVERDUE`), và **hệ thống không cho phép chỉnh sửa thủ công các dòng phí đã dựng** (`422 INVOICE_ITEMS_GENERATED`). Mọi khoản thu phát sinh khác phải được lập qua hóa đơn `SUPPLEMENTARY`.

### AC-005: Phân quyền độc quyền cho Logistics Manager
- **Given**: Người dùng đăng nhập với role `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER` hoặc `ESCORT`.
- **When**: Cố gắng truy cập form hoặc gọi API tạo hóa đơn.
- **Then**: Hệ thống trả về `403 FORBIDDEN`. Không ai ngoài Logistics Manager được can thiệp vào quá trình này.

### AC-006: Tính toán độc lập và an toàn tại Server với thuế 20% cố định, không có khuyến mãi
- **Given**: Manager nhập danh sách dòng phí kèm dòng khấu trừ đặt cọc (nếu có).
- **When**: Gửi yêu cầu lưu nháp.
- **Then**: Server tính toán độc lập theo đúng schema `Invoice` DB v9:
  - `tax_amount` được tính cố định theo thuế suất 20% (`subtotal * 0.20`).
  - `discount_amount = 0` (hệ thống không có chương trình khuyến mãi/promotion).
  - `total_amount = subtotal + tax_amount` (đã cấn trừ đặt cọc nếu có).
  - Không tin tưởng bất kỳ số liệu tính toán nào từ phía client.

### AC-007: Chặn tạo hóa đơn FINAL thứ hai cho cùng booking trừ khi FINAL trước đã bị hủy
- **Given**: Booking đã có một hóa đơn `FINAL` ở trạng thái bất kỳ khác `CANCELLED` (`DRAFT`, `ISSUED`, `OVERDUE`, hoặc `PAID`).
- **When**: Manager cố gắng lập thêm một hóa đơn `FINAL` thứ hai cho cùng Booking này.
- **Then**: Hệ thống từ chối lưu và trả mã lỗi `409 FINAL_INVOICE_ALREADY_EXISTS`. Chỉ khi hóa đơn `FINAL` trước đó đã được hủy (`status = CANCELLED`), Manager mới được phép tạo hóa đơn `FINAL` mới thay thế.

---

## References

### TDDs
- TDD-006: Kiến trúc Bàn giao, Tài chính & Báo cáo Quản trị

### Rules
- **BR-001 (RBAC)**: Chỉ duy nhất `LOGISTICS_MANAGER` có quyền lập, chỉnh sửa và quản lý hóa đơn. Các vai trò khác không được can thiệp.
- **BR-002 (Recipient)**: Người nhận hóa đơn duy nhất là `Customer`.
- **BR-003 (Deposit Deduction Rule)**: Tiền đặt cọc (`DEPOSIT`) không hoàn lại bằng tiền mặt mà tự động cấn trừ sang hóa đơn quyết toán (`FINAL`) của cùng booking.
- **BR-004 (Claim Prerequisite Rule)**: Mọi hóa đơn bồi thường/khiếu nại (Claim / Credit Note) bắt buộc phải kiểm tra hóa đơn `FINAL` của booking đó đã chuyển sang `PAID`.
- **BR-005 (Quotation Rule)**: Hóa đơn báo giá (`QUOTATION`) được sinh hoàn toàn tự động từ bảng giá định mức (`PriceList`), mang tính chất tham khảo, hoàn toàn cố định (**không cho phép chỉnh sửa - read-only**), không yêu cầu thanh toán và không phát sinh biên nhận.
- **BR-009 (Supplementary for Additional Costs)**: Báo giá gốc không được chỉnh sửa. Mọi khoản thu khác, phụ phí hoặc chi phí phát sinh ngoài báo giá định mức (dịch vụ chăm sóc đặc biệt, lưu chuồng phát sinh, đổi lộ trình) đều bắt buộc phải được lập qua hóa đơn phụ thu (`SUPPLEMENTARY`).
- **BR-006 (Tax & Promotion Rule)**: 
  - Thuế suất được ghi nhận cố định là **20%** (`tax_rate = 20%`, lấy từ cấu hình `PriceList`).
  - Hệ thống **không có chương trình khuyến mãi hay giảm giá** (no promotion/discount), `discount_amount` luôn luôn bằng 0.
- **BR-007 (Single Active FINAL Invoice Rule)**: 
  - Mỗi Booking chỉ có tối đa một hóa đơn `FINAL` có hiệu lực.
  - Hệ thống **không chấp nhận tạo hóa đơn `FINAL` thứ hai cho cùng một booking, trừ khi hóa đơn `FINAL` trước đó đã bị hủy (`CANCELLED`)**.
- **BR-008 (Emergency Cost Rule)**:
  - Tính năng chi phí phát sinh khẩn cấp (`EMERGENCY_COST`) chưa được triển khai.
  - Hóa đơn loại trừ chi phí này và khoản chi phí khẩn cấp mặc định bằng 0 (`EMERGENCY_COST = 0`).
- Mã hóa đơn sinh tự động: `INV-YYYYMMDD-XXXX`, unique, retry tối đa 20 lần.

### Dependencies
- **Services**: Invoice Service, Finance Service, Notification Engine, Quotation Engine (Backend background service)
- **UC-78**: Quản lý bảng giá định mức `PriceList` (cung cấp `tax_rate`, `deposit_rate` đang hoạt động)
- **UC-79**: Quản lý dòng giá định mức `PriceListItem` (cung cấp các dòng giá gốc cho engine sinh `QUOTATION`)
- **UC-66**: Quản lý tổng hợp thu chi thực tế (tính năng đề xuất dòng phí tự động chưa được triển khai; LM kê khai và nhập thủ công, sẽ áp dụng đề xuất khi hoàn tất tính năng báo cáo thu chi của UC-66)
- **UC-68**: Phát hành hóa đơn cho khách hàng (bước tiếp theo)

---

## Non-Functional
- **Data Integrity**: Giao dịch tạo `Invoice` + `InvoiceItem` + `InvoiceStatusHistory` phải là nguyên tử (Atomic Transaction).
- **Performance**: Sinh mã hóa đơn, kiểm tra điều kiện deposit/claim và tính toán tổng tiền hoàn thành trong `<= 500ms`.

---

## Out of Scope
- **Các hoạt động tài chính nội bộ**: Trả lương nhân viên, thanh toán nhà cung cấp/đối tác bên ngoài, thanh toán garage sửa xe, viện thú y khi xử lý sự cố nội bộ — hoàn toàn nằm ngoài phạm vi xử lý của hệ thống.
- Chi phí phát sinh khẩn cấp (`EMERGENCY_COST`) do tính năng này chưa được triển khai.
- Gửi hóa đơn cho Customer (thuộc UC-68).
- Ghi nhận thanh toán và sinh biên nhận (thuộc UC-70).
