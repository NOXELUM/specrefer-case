# UC-77: Xem và xuất lịch sử lưu trữ vận chuyển (View and Export Transport Audit History)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn tra cứu, xem toàn bộ tiến trình lịch sử số hóa và xuất khẩu trọn gói hồ sơ lưu trữ vận chuyển (Transport Audit Package) của một hoặc nhiều chuyến vận chuyển ngựa đua (bao gồm mốc thời gian, nhân sự vận hành, phương tiện, tuyến đường, nhật ký y tế sinh hiệu ngựa, chứng từ kiểm dịch hải quan, biên bản bàn giao e-POD và lịch sử tài chính khiếu nại), để chứng minh tính minh bạch pháp lý, giải trình trách nhiệm bồi thường trước cơ quan bảo hiểm quốc tế, tòa án trọng tài thể thao và cơ quan kiểm dịch động vật khi có tranh chấp hoặc sự cố xảy ra đối với các con ngựa đua giá trị cao.
- **Context**: UC-77 thuộc Flow 6 (Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị).
  - Vận chuyển ngựa đua thi đấu xuyên quốc gia liên quan đến những tài sản sinh học có giá trị lên tới hàng triệu USD mỗi con. Bất kỳ sự cố nào xảy ra (ngựa chấn thương, sốc nhiệt tử vong, tranh chấp bảo hiểm, nghi vấn doping hoặc gian lận danh tính ngựa) đều đòi hỏi một bộ hồ sơ chứng cứ pháp lý toàn diện, bất biến và có khả năng truy vết tuyệt đối.
  - Cấu trúc cơ sở dữ liệu nguồn tích hợp toàn diện từ DB v9:
    - **Hồ sơ Đặt chỗ & Khách hàng**: Bảng `Booking`, `Customer`, `BookingHorse`, `BookingStatusHistory`.
    - **Hồ sơ Cá thể Ngựa đua**: Bảng `Horse` (mã số vi chíp `microchip_number`, số hộ chiếu `passport_number`, giống, màu lông, giới tính, chiều cao, cân nặng).
    - **Kế hoạch & Điều phối Vận tải**: Bảng `TransportPlan`, `RoutePlan`, `RoutePlanRoute`, `Vehicle`, `TransportProvider`, `EmployeeTransportPlan`.
    - **Hồ sơ Pháp lý & Kiểm dịch Thông quan**: Bảng `ComplianceDossier` (phân loại `MAIN` và `EXTRA` theo BR-048), `DossierRequirement`, `ComplianceDocument`, `DocumentVersion`, `DocumentAttachment`, `AuthoritySubmission`, `QuarantineProof` (kiểm dịch BCP), `CustomsClearanceProof` (thông quan hải quan), `AuditDossier` (nhật ký append-only ghi lại toàn bộ thao tác hồ sơ).
    - **Hành trình Thực tế & Nhật ký Y tế**: Bảng `HandoverRecord` (e-POD và chữ ký số xác thực hai bên tại tất cả các mốc đón, chuyển tiếp, qua biên giới và giao nhận), `HorseHealthLog` (chỉ số sinh hiệu đo thực tế, nhật ký sức khỏe kèm ảnh hiện trường theo BR-049/BR-050), và `IncidentReport` (sự cố nếu có từ Flow 5).
    - **Hồ sơ Tài chính & Giải quyết Khiếu nại**: Bảng `Invoice`, `InvoiceItem` (với snapshot đơn giá, thành tiền và tham chiếu dòng giá định mức gốc `price_list_item_id`), `Receipt`, `FinancialReport`, `Claim`, và `ClaimResolution`.
  - **Tính năng Xuất khẩu Trọn gói Hồ sơ Pháp lý (Transport Audit & Passport Package Export)**:
    - Cho phép xuất trọn bộ hồ sơ dưới dạng tệp nén **`ZIP`** hoặc tài liệu **`PDF Dossier`** hợp nhất có đóng dấu mộc điện tử và mã băm toàn vẹn (**SHA-256 Cryptographic Hash**) của hệ thống Pegaxus.
    - Tài liệu này được chuẩn hóa để phục vụ các bên thứ ba: Cơ quan Thú y Quốc tế (WOAH), Hiệp hội Đua ngựa Quốc tế (IFHA / Jockey Club), và các Công ty Bảo hiểm Ngựa đua Toàn cầu.
- **Sprint**: 5
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: HoangNT20
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Người dùng đã đăng nhập với vai trò duy nhất là `LOGISTICS_MANAGER`. Các vai trò khác bị từ chối truy cập toàn quyền vào kho lưu trữ kiểm toán.
2. Chuyến vận chuyển cần tra cứu đã hoàn thành (`Transport.status = COMPLETED`) hoặc đã có dữ liệu lưu trữ lịch sử trong hệ thống.

### Trigger

Logistics Manager mở mục **"Transport Archive & Audit"** (Lưu trữ & Kiểm toán Vận chuyển) trên thanh điều hướng Sidebar hoặc từ trang Chi tiết Chuyến vận chuyển.

---

## Flow

### Main Flow: Tra cứu tiến trình lịch sử và xuất gói hồ sơ kiểm toán

1. Logistics Manager truy cập vào màn hình **Tra Cứu & Kiểm Toán Lịch Sử Vận Chuyển**.
2. Hệ thống hiển thị thanh công cụ tìm kiếm và lọc dữ liệu nâng cao:
   - Tìm kiếm theo: Mã số Vi chíp ngựa (`microchip_number`), Số hộ chiếu ngựa (`passport_number`), Tên ngựa đua (`horse_name`), Mã đơn đặt (`booking_code`), Mã chuyến (`transport_id`), hoặc Tên Khách hàng (`customer_name`).
   - Lọc theo: Tuyến đường vận chuyển (`Route`), Khoảng thời gian xuất phát/kết thúc, Trạng thái khiếu nại (Có/Không có Claim).
3. Manager nhập tiêu chí tìm kiếm (ví dụ: nhập mã vi chíp `985141001234567`) và nhấn **"Tìm Kiếm Hồ Sơ"**.
4. Hệ thống truy vấn CSDL và hiển thị bản ghi Chuyến vận chuyển tương ứng kèm thanh điều hướng dòng thời gian tổng thể (**Master Audit Timeline**):
   - **Mục 1 — Thông tin Đơn hàng & Pháp nhân (Booking & Customer Dossier)**:
     - Hợp đồng vận chuyển, thời điểm đặt chỗ, phê duyệt, thông tin chủ sở hữu / câu lạc bộ sở hữu ngựa.
     - Lịch sử thay đổi trạng thái đơn hàng từ `BookingStatusHistory`.
   - **Mục 2 — Hồ sơ Lý lịch Cá thể Ngựa (Horse Identity Dossier)**:
     - Mã vi chíp, số hộ chiếu FEI, giống ngựa, màu lông, giới tính, cân nặng và chiều cao cập nhật tại thời điểm vận chuyển.
   - **Mục 3 — Kế hoạch & Điều phối Lộ trình (Routing & Fleet Assignment)**:
     - Toàn bộ tuyến đường đã đi qua, các điểm dừng nghỉ, trạm kiểm dịch BCP.
     - Danh sách xe tải chuyên dụng (`Vehicle`) và các đối tác vận tải bên ngoài (`TransportProvider`).
     - Danh sách nhân sự nội bộ được phân công (`EmployeeTransportPlan`): Chuyên viên pháp lý, Điều phối viên, Tài xế trên từng chặng, và Escort chăm sóc.
   - **Mục 4 — Toàn bộ Bộ Hồ sơ Pháp lý & Chứng từ Biên giới (Compliance & Border Dossier)**:
     - Bộ hồ sơ pháp lý thực tế (`ComplianceDossier` loại `MAIN` và `EXTRA` nếu có quay đầu).
     - Danh mục giấy tờ đã nộp (`ComplianceDocument`, `DocumentVersion`, `DocumentAttachment`).
     - Kết quả thẩm định kiểm dịch tại trạm BCP (`QuarantineProof`) kèm biên lai và tên Bác sĩ Thú y chính thức (`official_veterinarian_name`).
     - Kết quả thông quan hải quan (`CustomsClearanceProof`) kèm mã MRN (`mrn_number`) và luồng hải quan (`customs_lane`).
     - Toàn bộ nhật ký kiểm toán hồ sơ bất biến từ `AuditDossier`.
   - **Mục 5 — Dòng Thời gian Vận hành & Nhật ký Y tế Sinh hiệu (Operational & Health Timeline)**:
     - Biên bản bàn giao xuất phát (`PICKUP`) kèm chữ ký điện tử hai bên và ảnh chụp thể trạng ngựa ban đầu.
     - Toàn bộ các mốc kiểm tra y tế định kỳ (`HorseHealthLog`): Thân nhiệt, nhịp tim, nhịp thở, mức độ mất nước và ảnh chụp cận cảnh tại từng trạm dừng.
     - Biên bản bàn giao chuyển tiếp giữa các chặng (`TRANSFER`, `BORDER_HANDOVER`, `CARRIER_HANDOVER`).
     - Toàn bộ sự cố phát sinh (`IncidentReport`, `VehicleIncidentDetail`, `HorseHealthIncidentDetail`) và biện pháp sơ cứu đã thực hiện nếu có.
     - Biên bản bàn giao giao hàng cuối cùng (`DELIVERY`) kèm chữ ký e-POD và ảnh chụp hiện trạng ngựa khi bàn giao.
   - **Mục 6 — Hồ sơ Tài chính & Khiếu nại (Financial & Claims Dossier)**:
     - Toàn bộ hóa đơn (Invoice) và dòng phí snapshot (InvoiceItem): Hóa đơn báo giá (QUOTATION do hệ thống sinh tự động từ bảng giá PriceList, hoàn toàn cố định không edit), hóa đơn đặt cọc (DEPOSIT), hóa đơn quyết toán (FINAL), các hóa đơn phụ thu (SUPPLEMENTARY cho mọi khoản thu khác ngoài báo giá), và hóa đơn ghi có (CREDIT_NOTE).
     - Toàn bộ biên nhận thanh toán (Receipt).
     - Báo cáo tài chính tổng hợp chuyến đi (`FinancialReport`).
     - Hồ sơ khiếu nại (`Claim`) và văn bản giải quyết bồi thường (`ClaimResolution`) nếu có phát sinh.
5. Logistics Manager xem xét toàn bộ dòng thời gian, nhấp vào từng mục để phóng to ảnh chụp hiện trường hoặc tải file chứng từ gốc.
6. Manager nhấn nút **"Xuất Gói Hồ Sơ Kiểm Toán"** (Export Transport Audit Package).
7. Hệ thống mở cửa sổ tùy chọn xuất dữ liệu:
   - Chọn định dạng: **Tệp nén ZIP đầy đủ (Full Evidence ZIP Archive)** hoặc **Báo cáo Hợp nhất PDF (Consolidated Audit PDF Dossier)**.
   - Tùy chọn đóng dấu xác thực: Đóng dấu mộc điện tử số hóa của Pegaxus và tạo mã băm SHA-256 bảo đảm tính toàn vẹn của hồ sơ.
8. Manager nhấn **"Xác Nhận Xuất Hồ Sơ"**.
9. Hệ thống tổng hợp, tạo gói dữ liệu và tự động tải tệp tin về máy tính của Manager.

---

### Alternative Flows

#### ALT-01: Xuất hồ sơ phục vụ thẩm định bồi thường bảo hiểm quốc tế (Insurance Claim Package)
1. Khi có tranh chấp bồi thường ngựa bị chấn thương, công ty bảo hiểm yêu cầu bằng chứng chứng minh ngựa đã được chăm sóc đúng quy chuẩn suốt hành trình.
2. Manager chọn chế độ xuất **"Insurance Specific Audit Package"**.
3. Hệ thống tự động lọc và gom nhóm: Biên bản đón (chứng minh tình trạng lúc nhận), Toàn bộ nhật ký sinh hiệu ngựa theo giờ (chứng minh Escort đo nhiệt độ/nhịp tim đúng định kỳ BR-035), Báo cáo sự cố tức thời và Đơn thuốc/chỉ định của Bác sĩ Thú y.
4. Gói hồ sơ được định dạng chuẩn theo mẫu thẩm định bồi thường của các hãng bảo hiểm Equine quốc tế.

#### ALT-02: Khách hàng xem lịch sử vận chuyển thu gọn trên Customer Portal
1. Khách hàng (`Customer`) đăng nhập vào cổng thông tin của mình và vào mục "Lịch sử Đơn hàng".
2. Khách hàng có thể xem lịch sử hành trình thu gọn và tải về bản chứng nhận hoàn thành chuyến đi (Transport Completion Certificate) và file e-POD (các ghi chú nội bộ, chi phí nội bộ và nhật ký `internal_note` được ẩn hoàn toàn để bảo vệ bí mật kinh doanh).

---

### Exception Flows

#### EXC-01: Không tìm thấy hồ sơ theo mã vi chíp hoặc mã số tìm kiếm
1. Manager nhập sai mã vi chíp hoặc mã chuyến không tồn tại trong hệ thống.
2. Hệ thống hiển thị thông báo: *"Không tìm thấy hồ sơ vận chuyển nào khớp với thông tin tra cứu. Vui lòng kiểm tra lại 15 chữ số vi chíp hoặc mã đơn đặt."*

#### EXC-02: Dung lượng gói hồ sơ tải về quá lớn (> 500MB)
1. Chuyến vận chuyển đường dài có hàng trăm ảnh chụp hiện trường độ phân giải cao và video kiểm dịch.
2. Hệ thống hiển thị thông báo: *"Gói hồ sơ có dung lượng lớn (650 MB). Hệ thống đang tạo gói nền. Đường dẫn tải trực tiếp sẽ được gửi vào Email của bạn trong vòng 3 phút."*
3. Tác vụ nền (Background Worker) đóng gói file ZIP, tải lên lưu trữ đám mây và gửi email có link tải bảo mật (Presigned URL có hạn 24 giờ) cho Manager.

---

## Acceptance Criteria

### AC-001: Tra cứu chính xác và truy xuất đầy đủ toàn bộ thực thể theo DB v9
- **Given**: Chuyến vận chuyển đã hoàn tất với mã vi chíp ngựa `985141009999999`.
- **When**: Logistics Manager tra cứu theo mã vi chíp này.
- **Then**: Hệ thống truy xuất chính xác và hiển thị toàn bộ 6 khối dữ liệu: Đơn hàng, Cá thể ngựa, Lộ trình & Phương tiện, Hồ sơ pháp lý (MAIN + EXTRA nếu có), Biên bản e-POD & Nhật ký y tế sinh hiệu, và Hồ sơ tài chính.

### AC-002: Đảm bảo tính bất biến và toàn vẹn của gói hồ sơ kiểm toán (SHA-256)
- **Given**: Logistics Manager thực hiện xuất gói hồ sơ kiểm toán PDF/ZIP.
- **When**: Hệ thống tạo gói hồ sơ xuất khẩu.
- **Then**: Hệ thống tự động đính kèm tệp chứng thực chứa mã băm SHA-256 của toàn bộ dữ liệu, chứng minh các biên bản bàn giao, nhật ký y tế và giấy tờ kiểm dịch không bị chỉnh sửa sau khi chuyến đi kết thúc.

### AC-003: Phân quyền truy cập bảo mật thông tin nội bộ
- **Given**: Khách hàng (`CUSTOMER`) truy cập xem lịch sử chuyến đi của mình.
- **When**: Hệ thống trả về dữ liệu.
- **Then**: Hệ thống ẩn hoàn toàn các thông tin nội bộ: Ghi chú nội bộ (`internal_note`), Nhật ký kiểm toán hồ sơ nội bộ (`AuditDossier` có `visibility = INTERNAL`), và các báo cáo tài chính nội bộ.

---

## References

### TDDs
- TDD-006: Kiến trúc Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị (Master Audit & Archival Subsystem)

### Rules
- **BR-035**: Giám sát sức khỏe tài xế và ghi chép nhật ký y tế ngựa.
- **BR-045**: Mốc thời gian vận hành thực tế `actual_departure_at` và `actual_arrival_at`.
- **BR-048**: Tổng hợp đồng thời cả hai bộ hồ sơ MAIN và EXTRA khi có lộ trình RETURN.
- **BR-049, BR-050, BR-051**: Quy chuẩn nhật ký sức khỏe, sinh hiệu và tính bất biến của hồ sơ y tế ngựa đua.

### Database Mapping
- `Transport`: Toàn bộ các trường định danh, thời gian thực tế, trạng thái.
- `Horse`: `microchip_number`, `passport_number`, `breed`, `color`, `current_weight`, `current_height`, `sex`.
- `ComplianceDossier`: `compliance_dossier_id`, `dossier_type` (`MAIN / EXTRA`), `status`.
- `AuditDossier`: `audit_dossier_id`, `action_type`, `target_entity`, `summary`, `visibility`.
- `QuarantineProof`, `CustomsClearanceProof`: Toàn bộ dữ liệu kiểm dịch BCP và hải quan.
- `HandoverRecord`: Toàn bộ dữ liệu biên bản e-POD các chặng.
- `HorseHealthLog`: Toàn bộ dữ liệu sinh hiệu và nhật ký kiểm tra sức khỏe.
- `FinancialReport`, `Claim`, `ClaimResolution`: Toàn bộ dữ liệu tài chính và khiếu nại.

### Dependencies
- **Services**: Master Audit Service, PDF Generation Engine, Archival Compression Service, Cloud Storage.
- **Tất cả các Use Cases từ UC-01 đến UC-75**: Nguồn dữ liệu kiểm toán hợp nhất toàn hệ thống.

---

## Non-Functional
- **Audit Immutability**: Bản ghi kiểm toán và hồ sơ lưu trữ có tính chất bất biến (WORM - Write Once, Read Many), tuân thủ tiêu chuẩn lưu trữ chứng cứ pháp lý quốc tế.
- **Export Reliability**: Cơ chế tạo gói file ZIP nền xử lý mượt mà ngay cả với các gói hồ sơ dung lượng lên tới 1GB.

---

## Out of Scope
- Tích hợp công nghệ chuỗi khối công khai (Public Blockchain). Tính toàn vẹn được bảo đảm qua hệ thống mã băm SHA-256 và chữ ký điện tử nội bộ của Pegaxus.
