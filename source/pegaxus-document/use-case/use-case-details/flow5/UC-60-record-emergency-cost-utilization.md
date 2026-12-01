# UC-60: Xác nhận hoàn tất chi phí và đóng sự cố khẩn cấp (Confirm Emergency Cost Settlement & Incident Resolution)

## Metadata

- **Story**: Là Quản lý Logistics (Logistics Manager - LM), Điều phối viên (RC), hoặc Nhân viên hiện trường (Driver / Escort), tôi muốn xác nhận hoàn tất các khoản chi phí khẩn cấp đã được phê duyệt và ghi nhận báo cáo xử lý sự cố (`resolution_summary`), để cập nhật trạng thái sự cố sang đã giải quyết (`RESOLVED`) và đánh dấu hoàn tất quyết toán khẩn cấp (`emergency_settlement_required = false`), giúp chuẩn hóa dữ liệu chi phí đã duyệt sẵn sàng cho Báo cáo Tài chính (`FinancialReport`) và Hóa đơn Phụ thu (`InvoiceItem`) tại Flow 6. Đặc biệt, Driver và Escort có quyền tự đánh dấu đóng sự cố đã báo là đã giải quyết xong ngay tại hiện trường dù cấp trên chưa duyệt nếu có phương án xử lý tức thời mà không gây phát sinh thêm chi phí.
- **Context**: UC-60 thuộc Flow 5 (Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp), là bước đóng chu trình xử lý sự cố và chuyển giao dữ liệu tài chính sang Flow 6.
  - **Lưu ý Kiến trúc & Khớp nối CSDL DB v9 (Architecture & DB v9 Compliance SSOT)**:
    - Trong mô hình CSDL vật lý DB v9:
      - **Hoàn toàn KHÔNG có trường `actual_spent_amount` hay `actual_spend_amount`**.
      - **Hoàn toàn KHÔNG có bảng lưu chứng từ / tệp đính kèm hóa đơn chi phí khẩn cấp**. (Bảng `Receipt` chỉ dùng cho Khách hàng thanh toán tiền cước hóa đơn `Invoice`; bảng `ProofAttachment` chỉ gắn với `QuarantineProof` và `CustomsClearanceProof` tại cửa khẩu biên giới).
      - Enum `emergency_cost_status` chỉ bao gồm 4 giá trị: `PENDING`, `APPROVED`, `REJECTED`, `CANCELLED` (không có trạng thái `UTILIZED` hay `SPENT`).
    - **Căn cứ tài chính duy nhất (Single Source of Truth - SSOT)**:
      - Số tiền được Quản lý Logistics phê duyệt (`EmergencyCostRequest.approved_amount` qua `CostApprovalDecision` tại UC-61) là **con số chuẩn duy nhất** trên hệ thống phần mềm.
      - Hệ thống tự động tổng hợp trực tiếp con số `approved_amount` này vào trường `FinancialReport.total_emergency_cost` (UC-66) và ánh xạ 1-1 với `InvoiceItem.emergency_cost_request_id` (UC-67) khi lập hóa đơn phụ thu cho khách hàng.
    - **Quy trình Chứng từ thực tế**: Việc bàn giao hóa đơn tài chính đỏ hoặc biên lai giấy của gara/phòng khám thú y giữa Tài xế và Kế toán công ty là quy trình hành chính kế toán nội bộ offline. Phần mềm Pegaxus quản lý theo hạn mức và quyết định phê duyệt `approved_amount`.
  - **Cơ chế Đóng sự cố Linh hoạt (Flexible Incident Resolution)**:
    - **Trường hợp 1 — Có phát sinh chi phí khẩn cấp**: Bắt buộc mọi yêu cầu chi phí (`EmergencyCostRequest`) liên kết với sự cố đều phải được giải quyết xong (không còn ở trạng thái `PENDING`), trước khi LM/RC thực hiện đóng sự cố.
    - **Trường hợp 2 — Tự xử lý tức thời không phát sinh chi phí (Driver / Escort On-site Resolution)**: Khi tổ lái (Driver với xe / Escort với ngựa) có phương án can thiệp tức thời tại chỗ mà **không phát sinh chi phí** (`emergency_settlement_required = false`, không có đề xuất chi phí `PENDING`), Driver và Escort được quyền tự đánh dấu đóng sự cố (`status = RESOLVED`) ngay trên ứng dụng di động dù cấp trên chưa kịp duyệt, giúp giảm tải thủ tục hành chính cho ban quản lý.
  - **Mục tiêu Chuẩn hóa của UC-60 trên DB v9**:
    - Cập nhật bản ghi `IncidentReport`:
      - `emergency_settlement_required = false` (xác nhận không còn vướng mắc quyết toán chi phí khẩn cấp).
      - `status = incident_status.RESOLVED`.
      - `resolution_summary = [Báo cáo tóm tắt kết quả xử lý và chi phí giải ngân]`.
      - `resolved_at = now()`.
- **Sprint**: 4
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

1. Người dùng đã đăng nhập với vai trò `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, hoặc `ESCORT`.
2. Chuyến vận chuyển (`Transport`) đang `IN_TRANSIT`; riêng `LOGISTICS_MANAGER` còn đóng được sau khi chuyến `COMPLETED` (quyết toán chi phí).
3. Bản ghi sự cố (`IncidentReport`) đang ở trạng thái `REPORTED` hoặc `PENDING`.
4. Mọi yêu cầu chi phí khẩn cấp (`EmergencyCostRequest`) liên kết với sự cố này đều đã có quyết định cuối cùng (`status` là `APPROVED`, `REJECTED`, hoặc `CANCELLED` — không còn bản ghi nào `PENDING`). Nếu là sự cố không phát sinh chi phí (`emergency_settlement_required = false`), điều kiện này tự động thỏa mãn.

### Trigger

Người dùng nhấn nút **"Xác Nhận Hoàn Tất Sự Cố"** (Resolve Incident & Settle Costs) hoặc **"Đã Tự Xử Lý Xong"** từ màn hình Chi tiết Sự cố.

---

## Flow

### Main Flow: Xác nhận quyết toán chi phí và đóng sự cố

1. Người dùng mở màn hình chi tiết sự cố cần đóng.
2. Hệ thống tải và hiển thị bảng tổng hợp đối soát:
   - Thông tin sự cố: Mã sự cố (`incident_code`), Danh mục (`category`), Mức độ nghiêm trọng (`severity`), Thời điểm xảy ra (`occurred_at`).
   - Danh sách các yêu cầu chi phí khẩn cấp (`EmergencyCostRequest`) liên kết:
     - Mã yêu cầu (`request_code`), Danh mục (`category`), Số tiền đề xuất (`requested_amount` VND), Số tiền được duyệt (`approved_amount` VND), Trạng thái (`APPROVED` / `REJECTED` / `CANCELLED`).
   - Tổng chi phí khẩn cấp được duyệt của sự cố: `SUM(approved_amount)` VND.
3. Người dùng nhập nội dung tổng kết phương án xử lý sự cố (`resolution_summary`):
   - Tóm tắt kết quả can thiệp hiện trường: Xe đã được kéo về gara ủy quyền sửa chữa / Ngựa đã được bác sĩ thú y hạ sốt ổn định.
   - Xác nhận khoản tiền đã giải ngân theo hạn mức `approved_amount`.
4. Người dùng nhấn nút **"Đóng Sự Cố & Hoàn Tất Quyết Toán"** (Confirm Settlement & Close Incident).
5. Hệ thống thực hiện kiểm tra nghiệp vụ:
   - Kiểm tra toàn bộ `EmergencyCostRequest` thuộc `incident_report_id`: Không có bản ghi nào còn ở trạng thái `PENDING` (nếu còn thì báo lỗi EXC-01).
   - Nội dung `resolution_summary` không được để trống (tối thiểu 20 ký tự).
6. Hệ thống thực hiện cập nhật CSDL trong một Transaction nguyên tử:
   - Cập nhật bản ghi `IncidentReport`:
     - `status = incident_status.RESOLVED`
     - `emergency_settlement_required = false`
     - `resolution_summary = [Nội dung tóm tắt]`
     - `resolved_at = now()`
     - `updated_at = now()`
   - Tạo bản ghi `Notification` gửi tới các bên liên quan (LM, RC, Driver, Escort):
     - `notification_type`: `INCIDENT`
     - `priority`: `NORMAL`
     - `title`: `[SỰ CỐ ĐÃ ĐÓNG] Mã sự cố: [incident_code]`
     - `message`: `Sự cố [incident_code] đã được giải quyết hoàn tất. Tổng chi phí khẩn cấp đã duyệt: [SUM(approved_amount)] VND.`
7. Hệ thống hiển thị thông báo thành công:
   - *"Sự cố [incident_code] đã được đóng thành công. Dữ liệu chi phí đã duyệt đã được chuyển giao sẵn sàng cho Báo cáo Tài chính Flow 6."*

---

### Alternative Flows

#### ALT-01: Driver hoặc Escort tự đóng sự cố khi có phương án xử lý tức thời không phát sinh chi phí
1. Sự cố xe (hỏng nhẹ, nổ lốp đã tự thay sơ cua, đường thông xe trở lại) hoặc sự cố ngựa (stress nhẹ, mệt mỏi đã được bù nước điện giải) được tổ lái khắc phục an toàn tại chỗ mà **không phát sinh chi phí** (`emergency_settlement_required = false`, không tạo `EmergencyCostRequest`).
2. Mặc dù cấp trên (`Logistics Manager` / `Coordinator`) chưa kịp phê duyệt hay ra chỉ thị, Tài xế hoặc Escort mở màn hình sự cố trên thiết bị di động và nhấn nút **"Đã Tự Xử Lý Xong"** (Mark as Resolved).
3. Người dùng nhập tóm tắt phương án xử lý tức thời vào ô `resolution_summary` (ví dụ: *Đã tự thay lốp dự phòng xong, áp suất lốp an toàn, xe tiếp tục lăn bánh* hoặc *Đã cho ngựa uống nước điện giải, hạ nhiệt về 38.2°C, ngựa ổn định*).
4. Hệ thống kiểm tra xác nhận không có yêu cầu chi phí nào đang ở trạng thái `PENDING`.
5. Hệ thống cập nhật:
   - `IncidentReport.status = incident_status.RESOLVED`
   - `IncidentReport.emergency_settlement_required = false`
   - `IncidentReport.resolved_at = now()`
   - Cập nhật trạng thái xe `Vehicle.status = IN_USE` hoặc sức khỏe ngựa về `STABLE`.
   - Sinh thông báo cập nhật (`priority = NORMAL`) gửi tới `Logistics Manager` và `Fleet & Route Coordinator` báo tin sự cố đã được tổ lái tự xử lý an toàn tại chỗ.

---

### Exception Flows

#### EXC-01: Còn yêu cầu chi phí đang ở trạng thái PENDING
1. Tại Bước 5, hệ thống phát hiện có ít nhất 1 bản ghi `EmergencyCostRequest` vẫn đang ở trạng thái `PENDING` (chưa được LM phê duyệt hoặc từ chối).
2. Hệ thống chặn thao tác đóng sự cố và thông báo lỗi:
   - *"Không thể đóng sự cố khi vẫn còn yêu cầu chi phí [request_code] chưa được phê duyệt. Vui lòng hoàn tất phê duyệt tại UC-61 trước khi đóng sự cố."* (Mã lỗi `422 UNRESOLVED_EMERGENCY_COSTS`).

#### EXC-02: Người dùng để trống báo cáo tổng kết
1. Người dùng nhấn nút đóng sự cố nhưng không nhập `resolution_summary`.
2. Hệ thống yêu cầu: *"Bắt buộc nhập tóm tắt phương án xử lý sự cố (tối thiểu 20 ký tự) để lưu vết hệ thống."*

---

## Acceptance Criteria

### AC-001: Đóng sự cố và hoàn tất quyết toán chi phí thành công
- **Given**: Sự cố `INC-20261018-0012` có 2 đề xuất chi phí `ECR-001` (duyệt 15.000.000 VND) và `ECR-002` (bị từ chối `REJECTED`).
- **When**: Quản lý nhập `resolution_summary` và nhấn Đóng sự cố.
- **Then**:
  - `IncidentReport.status` chuyển sang `RESOLVED`.
  - `IncidentReport.emergency_settlement_required` chuyển sang `false`.
  - `IncidentReport.resolved_at` được ghi nhận `now()`.
  - Toàn bộ các bên nhận thông báo cập nhật.

### AC-002: Chặn đóng sự cố khi còn đề xuất chi phí chưa phê duyệt
- **Given**: Sự cố có đề xuất `ECR-003` đang ở trạng thái `PENDING`.
- **When**: Người dùng cố tình nhấn Đóng sự cố.
- **Then**: Hệ thống từ chối với mã lỗi `422 UNRESOLVED_EMERGENCY_COSTS` và hiển thị cảnh báo chi tiết.

### AC-003: Driver hoặc Escort tự đánh dấu đóng sự cố khi xử lý tức thời không phát sinh chi phí
- **Given**: Sự cố xe nổ lốp do Driver báo cáo với `status = REPORTED`, không có đề xuất chi phí phát sinh. Cấp trên chưa duyệt.
- **When**: Driver tự thay lốp dự phòng thành công, bấm "Đã Tự Xử Lý Xong" và nhập tóm tắt cách xử lý.
- **Then**:
  - `IncidentReport.status` chuyển sang `RESOLVED`, `resolved_at = now()`.
  - Hệ thống gửi thông báo `NORMAL` cập nhật cho LM và RC, không yêu cầu cấp trên phải thao tác duyệt đóng sự cố.

### AC-004: Phân quyền vai trò đóng sự cố
- **Given**: Khách hàng (`CUSTOMER`), Chuyên viên pháp lý (`TRANSPORT_SPECIALIST`) hoặc Điều phối viên (`FLEET_ROUTE_COORDINATOR`) cố tình gọi API đóng sự cố (đóng có chi phí: chỉ `LOGISTICS_MANAGER`; tự xử lý: chỉ `DRIVER` / `ESCORT`).
- **When**: Hệ thống kiểm tra quyền người dùng.
- **Then**: Trả về lỗi `403 FORBIDDEN`.

---

## References

### Rules
- **BR-058**: Quy định tiền tệ VND và tính toán số nguyên.

### Database Mapping
- `IncidentReport`: `incident_report_id`, `incident_code`, `status` (`incident_status: REPORTED, PENDING, RESOLVED, CANCELLED`), `emergency_settlement_required` (boolean), `resolution_summary`, `resolved_at`, `updated_at`.
- `EmergencyCostRequest`: `emergency_cost_request_id`, `incident_report_id`, `request_code`, `status` (`emergency_cost_status: APPROVED, REJECTED, CANCELLED`), `approved_amount`.
- `FinancialReport`: Tiếp nhận `SUM(approved_amount)` vào trường `total_emergency_cost` (UC-66).
- `Notification`: `notification_type = INCIDENT`.

### Dependencies
- **Services**: Incident Service, Emergency Cost Service, Notification Engine.
- **UC-55, UC-56**: Sự cố ban đầu.
- **UC-59, UC-61**: Tạo và phê duyệt chi phí khẩn cấp liên kết.
- **UC-66**: Sử dụng dữ liệu chi phí đã duyệt để tổng hợp báo cáo tài chính.
