# UC-66: Quản lý tổng hợp thu chi thực tế (Manage Transport Financial Summary and Cost Breakdown)

## Metadata

- **Story**: Là Hệ thống (System) và Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn hệ thống tự động tổng hợp toàn bộ các khoản thu chi thực tế của một chuyến vận chuyển (cước vận chuyển theo tuyến, phí dịch vụ chăm sóc đàn ngựa, lệ phí kiểm dịch/hồ sơ pháp lý, và chi phí phát sinh khẩn cấp đã được phê duyệt) vào bản báo cáo tài chính chuyến đi (FinancialReport) và đề xuất danh mục các dòng phí chuẩn xác, để Quản lý Logistics đối soát lợi nhuận, kiểm soát công nợ và tự động điền các dòng phí khi lập hóa đơn quyết toán cuối cùng (Final Invoice).
- **Context**: UC-66 thuộc Flow 6 (Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị).
  - Hoạt động vận chuyển ngựa đua quốc tế có cấu trúc chi phí phức tạp: gồm cước vận tải cố định, phí dịch vụ chăm sóc ngựa đua, lệ phí kiểm dịch biên giới BCP/hải quan, chi phí thuê ngoài đối tác vận tải (`TransportProvider`), và các chi phí phát sinh khẩn cấp dọc đường (`EmergencyCostRequest`).
  - Cấu trúc cơ sở dữ liệu DB v9: Bảng **`FinancialReport`**.
    - *Đặc tả DB v9*: `FinancialReport` là báo cáo tài chính tổng hợp theo một chuyến vận chuyển (`transport_id`), được hệ thống tự động sinh từ dữ liệu `Invoice`, `InvoiceItem`, `Receipt`, `EmergencyCostRequest` và chi phí liên quan; **không có trạng thái lưu nháp (`No draft status`)**.
    - Sinh mã định danh báo cáo tự động: `report_code` có định dạng chuẩn `FR-YYYYMMDD-XXXX`.
  - **Công thức Tính toán Tổng hợp Tài chính (BR-058 Server-side Calculation)**:
    - Đơn vị tiền tệ: Chuẩn hóa toàn hệ thống `currency = 'VND'`, toàn bộ các cột số tiền sử dụng kiểu `decimal(18,2)` và quy chuẩn số nguyên VND (không cents).
    - Tổng tiền đã lập hóa đơn (`total_invoiced_amount`): Tổng `total_amount` của tất cả hóa đơn không bị hủy (`status != CANCELLED`) thuộc chuyến.
    - Tổng tiền khách đã thanh toán (`total_paid_amount`): Tổng `amount` của tất cả biên nhận đã xác nhận (`Receipt.status = CONFIRMED`) thuộc chuyến.
    - Tổng chi phí khẩn cấp thực tế (`total_emergency_cost`): Tổng `approved_amount` của tất cả các yêu cầu chi phí khẩn cấp đã được phê duyệt (`EmergencyCostRequest.status = APPROVED` từ UC-61).
    - Dư nợ còn phải thu (`outstanding_amount`): `total_invoiced_amount - total_paid_amount`.
  - **Đề xuất Dòng phí Tự động cho Hóa đơn (Suggested Invoice Items Engine)**:
    - Báo cáo tài chính phân rã chi phí thành các danh mục dòng phí chuẩn hóa (`invoice_item_type`):
      - `TRANSPORT_FEE`: Cước vận tải chặng nội bộ hoặc cước đối tác vận chuyển bên ngoài (`TransportProvider`).
      - `HORSE_SERVICE_FEE`: Phí dịch vụ chăm sóc, thức ăn, rơm lót chuồng tính theo số lượng ngựa (`BookingHorse`) và số ngày vận chuyển.
      - `COMPLIANCE_FEE`: Lệ phí cấp phép kiểm dịch và thủ tục thông quan dựa theo bộ hồ sơ mẫu (`dossier_template_id`).
      - `EMERGENCY_COST`: Các khoản chi phí khẩn cấp phát sinh đã được duyệt do lỗi từ phía khách hàng (nếu có thỏa thuận phụ thu).
    - Dữ liệu dòng phí đề xuất này liên kết trực tiếp với **UC-67 (Lập hóa đơn)**, giúp Logistics Manager không phải nhập tay từng dòng phí mà chỉ cần chọn áp dụng đề xuất từ UC-66.
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: HoangNT20
- **Assignee**:
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Chuyến vận chuyển (`Transport`) đã hoàn thành (`status = COMPLETED`) hoặc đang ở giai đoạn hoàn tất các thủ tục bàn giao.
2. Dữ liệu các chặng vận chuyển, danh sách ngựa (`BookingHorse`), và các yêu cầu chi phí khẩn cấp (`EmergencyCostRequest`) đã được cập nhật chốt trên hệ thống.
3. Người dùng đăng nhập với vai trò `LOGISTICS_MANAGER` (hoặc Hệ thống chạy tự động).

### Trigger

- **Trigger tự động (Hệ thống)**: Tự động chạy ngay khi chuyến vận chuyển chuyển sang trạng thái `COMPLETED` (sau UC-65).
- **Trigger thủ công (Logistics Manager)**: Manager mở tab **"Financial Summary"** trong màn hình Quản lý Chuyến vận chuyển hoặc nhấn nút **"Tổng Hợp Thu Chi"** (Generate Financial Report).

---

## Flow

### Main Flow: Hệ thống tự động tổng hợp thu chi và lập FinancialReport

1. Hệ thống tiếp nhận sự kiện kích hoạt tổng hợp tài chính của chuyến vận chuyển (`transport_id`).
2. Hệ thống thu thập và phân tích dữ liệu đa nguồn từ CSDL:
   - Dữ liệu Booking & Ngựa: Số lượng cá thể ngựa (`BookingHorse`), loại hình vận chuyển (nội địa / quốc tế).
   - Dữ liệu Lộ trình & Đối tác: Quãng đường di chuyển thực tế của các chặng `RoutePlanRoute`, chi phí dịch vụ thuê ngoài từ các đối tác `TransportProvider` (hãng hàng không, phà biển).
   - Dữ liệu Hồ sơ Pháp lý: Bộ hồ sơ mẫu đã áp dụng (`dossier_template_id`), các khoản phí nộp cơ quan chức năng từ `AuthoritySubmissionEvidenceFile`.
   - Dữ liệu Chi phí khẩn cấp: Truy vấn bảng `EmergencyCostRequest` lọc theo `status = APPROVED`, tính tổng số tiền `approved_amount`.
   - Dữ liệu Hóa đơn & Thanh toán hiện tại: Truy vấn các hóa đơn đã phát hành (`Invoice`) và các khoản thu thực tế từ `Receipt` đã `CONFIRMED`.
3. Hệ thống thực hiện tính toán các chỉ số tài chính theo công thức BR-058:
   - `total_invoiced_amount = SUM(Invoice.total_amount)` (với các hóa đơn khác `CANCELLED`).
   - `total_paid_amount = SUM(Receipt.amount)` (với biên nhận `CONFIRMED`).
   - `total_emergency_cost = SUM(EmergencyCostRequest.approved_amount)` (với yêu cầu `APPROVED`).
   - `outstanding_amount = total_invoiced_amount - total_paid_amount`.
4. Hệ thống kiểm tra bản ghi `FinancialReport`:
   - Nếu chưa tồn tại: Sinh mã báo cáo tự động `FR-YYYYMMDD-XXXX` và tạo mới bản ghi `FinancialReport`.
   - Nếu đã tồn tại: Cập nhật các chỉ số tài chính mới nhất và cập nhật `updated_at = now()`.
5. Hệ thống xây dựng bảng Phân rã Dòng phí Đề xuất (Suggested Cost Breakdown Table):
   - Dòng 1: Cước vận chuyển đường bộ theo lộ trình (`item_type = TRANSPORT_FEE`).
   - Dòng 2: Chi phí vận chuyển thuê ngoài (nếu có chặng qua phà/máy bay, `item_type = TRANSPORT_FEE`).
   - Dòng 3: Phí chăm sóc & dịch vụ thú y tiêu chuẩn đàn ngựa (`item_type = HORSE_SERVICE_FEE`).
   - Dòng 4: Lệ phí kiểm dịch biên giới và thủ tục hải quan (`item_type = COMPLIANCE_FEE`).
   - Dòng 5: Chi phí khẩn cấp phát sinh (nếu có, `item_type = EMERGENCY_COST`).
6. Logistics Manager mở xem báo cáo tài chính trên Web App Desktop:
   - Hiển thị bảng tóm tắt 4 ô chỉ số lớn: *Tổng tiền đã lập hóa đơn*, *Tổng tiền đã thu*, *Tổng chi phí khẩn cấp*, *Dư nợ còn lại*.
   - Hiển thị bảng chi tiết các khoản thu chi thực tế so với dự toán ban đầu.
   - Hiển thị nút thao tác: **"Sử dụng đề xuất để Lập Hóa đơn Final"** (chuyển sang UC-67).
7. Logistics Manager kiểm tra và lưu ghi chú đánh giá tài chính (`summary_note`).

---

### Alternative Flows

#### ALT-01: Chuyển dữ liệu đề xuất sang form Lập Hóa đơn FINAL (Tích hợp trực tiếp với UC-67)
1. Tại màn hình Báo cáo tài chính, Logistics Manager nhấn nút **"Lập Hóa Đơn Final từ Đề Xuất"**.
2. Hệ thống chuyển hướng Manager sang form tạo hóa đơn của UC-67 với:
   - `type`: Tự động chọn `FINAL`.
   - Booking và Customer: Được liên kết sẵn.
   - Các dòng chi tiết (`InvoiceItem`): Được tự động điền sẵn từ bảng phân rã chi phí đề xuất của UC-66.
   - Tự động cấn trừ tiền cọc: Tự động trừ khoản `DEPOSIT` đã thanh toán theo BR-056.
3. Manager chỉ cần kiểm tra lại và nhấn phát hành hóa đơn mà không cần nhập tay từng dòng phí.

#### ALT-02: Tái tổng hợp dữ liệu khi có phát sinh chi phí hoặc thanh toán mới
1. Sau khi sinh báo cáo lần đầu, khách hàng thanh toán thêm một biên nhận mới hoặc kế toán phê duyệt bổ sung một hóa đơn sửa chữa xe.
2. Manager nhấn nút **"Cập Nhật Dữ Liệu Thu Chi"** (Refresh Financial Summary).
3. Hệ thống quét lại toàn bộ dữ liệu CSDL và cập nhật ngay lập tức các trường số tiền trong `FinancialReport`.

---

### Exception Flows

#### EXC-01: Chuyến vận chuyển chưa kết thúc
1. Manager cố tình bấm tạo báo cáo tài chính cho chuyến xe đang ở trạng thái `PLANNING` hoặc chưa có dữ liệu vận hành.
2. Hệ thống cảnh báo: *"Chuyến vận chuyển chưa hoàn tất vận hành. Các chi phí phát sinh có thể chưa đầy đủ. Bạn có muốn xem số liệu tạm tính không?"*

#### EXC-02: Sai lệch số liệu giữa hóa đơn và biên lai thanh toán
1. Hệ thống phát hiện tổng tiền ghi nhận trên `Receipt` không khớp với trạng thái hóa đơn.
2. Hệ thống đánh dấu cờ cảnh báo đối soát (Reconciliation Flag) màu vàng và hiển thị danh sách giao dịch cần kiểm tra lại để Manager rà soát trước khi xuất báo cáo.

---

## Acceptance Criteria

### AC-001: Tự động khởi tạo FinancialReport khi chuyến vận chuyển COMPLETED
- **Given**: Chuyến vận chuyển chuyển trạng thái sang `COMPLETED` sau khi giao ngựa an toàn.
- **When**: Hệ thống kích hoạt quy trình UC-66.
- **Then**:
  - Bản ghi `FinancialReport` được tạo tự động với mã chuẩn `FR-YYYYMMDD-XXXX`.
  - Các trường `total_invoiced_amount`, `total_paid_amount`, `total_emergency_cost`, `outstanding_amount` được tính toán chính xác theo đơn vị VND.

### AC-002: Báo cáo tài chính không có trạng thái nháp (DB v9 SSOT)
- **Given**: Cấu trúc bảng `FinancialReport` trong CSDL DB v9.
- **When**: Kiểm tra schema và API của `FinancialReport`.
- **Then**: Thực thể không chứa trường trạng thái `status` hay cờ lưu nháp `draft`, dữ liệu luôn là bản ghi tổng hợp cập nhật trực tiếp theo thời gian thực.

### AC-003: Cung cấp danh mục dòng phí đề xuất cho UC-67 (Lập hóa đơn)
- **Given**: Báo cáo tài chính đã tổng hợp cước vận chuyển 45.000.000 VND, phí chăm sóc ngựa 10.000.000 VND và lệ phí kiểm dịch 5.000.000 VND.
- **When**: Logistics Manager nhấn "Lập Hóa Đơn Final từ Đề Xuất".
- **Then**: Màn hình UC-67 tự động nạp đủ 3 dòng phí tương ứng vào danh sách `InvoiceItem` với đúng `item_type`, số lượng và đơn giá.

---

## References

### TDDs
- TDD-006: Kiến trúc Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị

### Rules
- **BR-054, BR-055**: Điều kiện hóa đơn FINAL duy nhất.
- **BR-056**: Khấu trừ đặt cọc tự động vào hóa đơn FINAL.
- **BR-058**: Quy định tiền tệ VND, CSDL V9 và tính toán số nguyên phía server.

### Database Mapping
- `FinancialReport`: `financial_report_id`, `report_code`, `transport_id`, `dossier_template_id`, `currency = 'VND'`, `total_invoiced_amount`, `total_paid_amount`, `total_emergency_cost`, `outstanding_amount`, `summary_note`, `generated_at`, `created_at`, `updated_at`.
- `Invoice`: `invoice_id`, `subtotal`, `tax_amount`, `total_amount`, `status`.
- `InvoiceItem`: `invoice_item_id`, `item_type`, `line_amount`.
- `Receipt`: `receipt_id`, `amount`, `status = CONFIRMED`.
- `EmergencyCostRequest`: `emergency_cost_request_id`, `approved_amount`, `status = APPROVED`.

### Dependencies
- **Services**: Financial Reporting Engine, Invoice Calculation Service, Transport Service.
- **UC-65**: Gửi thông báo hoàn tất tự động (nguồn kích hoạt tự động).
- **UC-67**: Lập hóa đơn thanh toán (tiếp nhận các dòng phí đề xuất).
- **UC-70**: Ghi nhận thanh toán (nguồn cập nhật số tiền đã thu).

---

## Non-Functional
- **Calculation Precision**: Tính toán chính xác 100% không phát sinh sai số làm tròn số nguyên VND.
- **Data Consistency**: Các phép tổng hợp tài chính được thực hiện bằng câu lệnh truy vấn tối ưu (Aggregated SQL Query) để tránh nghẽn CSDL.

---

## Out of Scope
- Tích hợp đồng bộ với phần mềm kế toán độc lập bên ngoài như SAP hoặc MISA (hệ thống phục vụ quản lý nội bộ hệ thống Pegaxus).
