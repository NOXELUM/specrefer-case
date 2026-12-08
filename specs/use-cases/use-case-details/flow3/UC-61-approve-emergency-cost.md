---
id: UC-61
links:
  depends_on:
    - ref: API-F3-CHUYEN-LO-TRINH-CHI-PHI-KHAN-CAP-KHI-CO-SU-CO
      why: "API CO5: duyệt hoặc từ chối chi phí"
    - ref: UC-60
      why: "Đề xuất chi phí là đầu vào phê duyệt"
    - ref: BR-058
      why: "Tiền tệ VND, không phần lẻ"
    - ref: BR-054
      why: "Loại hóa đơn khi khách chịu phụ thu"
    - ref: BR-076
      why: "Duyệt chi phí thay xe thì khóa xe hỏng"
  required_by:
    - ref: UC-62
      why: "Chi phí thay xe phải APPROVED trước khi đổi"
    - ref: UC-71
      why: "Số tiền được duyệt là chuẩn để đóng sự cố"
---
# UC-61: Phê duyệt chi phí phát sinh khẩn cấp (Approve or Reject Emergency Cost Request)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn thẩm định và ra quyết định phê duyệt (`APPROVED`) hoặc từ chối (`REJECTED`) các đề xuất chi phí phát sinh khẩn cấp (cứu hộ kéo xe, sửa chữa phụ tùng, viện phí thú y tại chỗ, thuốc men cấp cứu, thuê chuồng khẩn cấp, phụ phí đổi tuyến, hoặc thuê xe thay thế `REPLACEMENT_VEHICLE`) do Nhân viên hiện trường (Driver / Escort) hoặc Điều phối viên (RC) gửi lên, để kịp thời giải ngân xử lý sự cố bảo đảm an toàn cho ngựa, đồng thời xác lập con số chi phí được duyệt (`approved_amount`) làm căn cứ tài chính chuẩn duy nhất cho báo cáo tài chính và hóa đơn phụ thu; đặc biệt khi duyệt chi phí thay xe (`REPLACEMENT_VEHICLE`), hệ thống tự động khóa xe cũ sang `OUT_OF_SERVICE` và kích hoạt điều kiện để RC tiến hành đổi xe giữa chặng tại UC-62.
- **Context**: UC-61 thuộc Flow 3 (Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp), kết nối mật thiết với Flow 1 (Tài chính & Thanh toán) và chuẩn bị điều kiện đổi phương tiện cho UC-62.
  - **Thẩm quyền phê duyệt tập trung của Logistics Manager (LM)**:
    - Trong quy trình xử lý sự cố khẩn cấp, **LM là người duy nhất có thẩm quyền phê duyệt chi phí khẩn cấp**:
      1. Phê duyệt chuyển lộ trình khẩn cấp (UC-58 / UC-59): Phê duyệt kích hoạt tuyến `BACKUP` hoặc tuyến `RETURN`.
      2. Phê duyệt các đề xuất chi phí khẩn cấp (UC-61) thông qua bảng `CostApprovalDecision`.
    - **Xử lý các lần đề xuất chi phí trong cùng một sự cố**:
      - **Lần 1 (Tại hiện trường)**: Driver hoặc Escort đề xuất chi phí cấp bách tại chỗ (kéo xe `TOWING`, khám thú y `VETERINARY`, thuốc men `MEDICATION`, sửa xe `VEHICLE_REPAIR`, thuê xe thay thế `REPLACEMENT_VEHICLE`).
      - **Lần 2 (Tại trung tâm điều phối)**: RC đề xuất chi phí phát sinh khi chuyển lộ trình (phụ phí đổi đường `ROUTE_CHANGE`, thuê xe tải chở ngựa thay thế `REPLACEMENT_VEHICLE`, thuê chuồng lưu giữ `EMERGENCY_STABLE`).
      - LM xem xét và phê duyệt độc lập cho từng bản ghi `EmergencyCostRequest` phát sinh.
  - **Phân định rõ ràng giữa Phê duyệt Chi phí và Đổi phương tiện**:
    - LM duyệt chi phí thay xe tại UC-61. Việc duyệt số tiền này chính là sự chấp thuận về mặt quản lý và ngân sách của LM đối với phương án thuê xe thay thế.
    - Hệ thống **không tự động đổi xe** khi LM duyệt chi phí.
    - Việc duyệt chi phí `REPLACEMENT_VEHICLE` là **điều kiện tiên quyết bắt buộc** để Route Coordinator (RC) có quyền thực hiện đổi xe giữa chặng trên Route Plan `ACTIVE` tại **UC-62** (theo cơ chế kiểm soát của Backend: `422 REPLACEMENT_COST_NOT_APPROVED`). LM không phải duyệt lần thứ hai ở bước đổi xe.
  - **Quy tắc khóa xe an toàn (Vehicle Lock on Cost Approval)**:
    - Khi tài xế báo cáo sự cố xe (UC-68), xe **chưa** bị khóa lúc gửi báo cáo (kể cả khi `vehicle_operable = false` và `replacement_vehicle_required = true`) nhằm tránh làm tê liệt vận hành khi báo nhầm.
    - Xe chỉ chính thức chuyển sang trạng thái `Vehicle.status = OUT_OF_SERVICE` **ngay tại thời điểm LM phê duyệt chi phí `category = REPLACEMENT_VEHICLE`** trong UC-61, nếu sự cố phương tiện ghi nhận `vehicle_operable = false` và `replacement_vehicle_required = true`.
  - **Cấu trúc cơ sở dữ liệu DB v9 (Khớp nối 100% SSOT)**:
    - Bảng **`EmergencyCostRequest`**: Lưu trữ yêu cầu chi phí ban đầu (`requested_amount`, `category`, `justification`, `status = PENDING`).
    - Bảng **`CostApprovalDecision`**: Lưu quyết định phê duyệt độc lập của LM (quan hệ 1-1 với yêu cầu qua `emergency_cost_request_id [unique]`).
  - **Quyền hạn quyết định của Quản lý**:
    - **Phê duyệt toàn phần (`APPROVED`)**: Chấp thuận 100% số tiền đề xuất (`approved_amount = requested_amount`).
    - **Phê duyệt điều chỉnh giảm (`APPROVED`)**: Chấp thuận một phần hạn mức dựa trên định mức chi trả của công ty (`approved_amount < requested_amount`), kèm lý do điều chỉnh.
    - **Từ chối (`REJECTED`)**: Bác bỏ yêu cầu nếu khoản chi không hợp lý hoặc thuộc phạm vi bảo hiểm chi trả trực tiếp; bắt buộc nhập lý do từ chối (`decision_reason`).
  - **Quy chuẩn số tiền & Tiền tệ theo DB v9 (BR-058)**:
    - `currency`: Luôn là `'VND'`.
    - `approved_amount`: Kiểu dữ liệu `decimal(18,2)`, tính toán và lưu trữ theo số nguyên VND (không có phần lẻ hào/xu).
  - **Căn cứ tài chính duy nhất chuyển tiếp sang Flow 1**:
    - Con số `approved_amount` do LM phê duyệt là **con số tài chính chốt cuối cùng trên hệ thống phần mềm**:
      - Không có quy trình nhập số tiền thực chi `actual_spent_amount` trên CSDL; mọi chênh lệch hoặc hóa đơn tài chính giấy thực tế là thủ tục hành chính kế toán nội bộ offline giữa lái xe và phòng tài chính.
      - Liên kết với `InvoiceItem.emergency_cost_request_id` trong hóa đơn `FINAL` (UC-18) khi quyết toán chuyến.
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Người dùng đã đăng nhập với vai trò duy nhất là `LOGISTICS_MANAGER`. Các vai trò khác bị chặn quyền tuyệt đối.
2. Có yêu cầu chi phí khẩn cấp (`EmergencyCostRequest`) đang ở trạng thái `PENDING`.
3. Bản ghi sự cố (`IncidentReport`) liên kết đang ở trạng thái hoạt động (`REPORTED` hoặc `PENDING`).

### Trigger

Logistics Manager nhấp vào thông báo cảnh báo khẩn cấp (UC-70) hoặc mở mục **"Emergency Cost Approvals"** từ menu Sidebar/Dashboard.

---

## Flow

### Main Flow: Thẩm định và phê duyệt yêu cầu chi phí khẩn cấp

1. Logistics Manager mở trang chi tiết yêu cầu duyệt chi phí khẩn cấp.
2. Hệ thống hiển thị toàn bộ hồ sơ sự cố và chi phí liên quan:
   - Thông tin yêu cầu: Mã yêu cầu (`request_code`), Người đề xuất (Driver / Escort / RC), Thời gian gửi (`requested_at`).
   - Danh mục chi phí (`category`): Cứu hộ kéo xe (`TOWING`), Sửa xe (`VEHICLE_REPAIR`), Viện phí thú y (`VETERINARY`), Mua thuốc (`MEDICATION`), Thuê chuồng (`EMERGENCY_STABLE`), Đổi lộ trình (`ROUTE_CHANGE`), Thuê xe thay thế (`REPLACEMENT_VEHICLE`)...
   - Số tiền đề xuất: `requested_amount` VND (hiển thị định dạng số nguyên có dấu phân cách hàng nghìn).
   - Nội dung giải trình & Tính cấp bách (`justification`).
   - Thông tin chuyến xe & Tiến độ: Vị trí hiện tại của xe, tình trạng sức khỏe đàn ngựa, phương án lộ trình đang áp dụng.
3. Logistics Manager thẩm định tính hợp lý và cấp bách của khoản chi.
4. Logistics Manager chọn hành động **"Phê Duyệt"** (Approve):
   - Mặc định hệ thống điền số tiền duyệt bằng số tiền đề xuất (`approved_amount = requested_amount`).
   - Manager có thể điều chỉnh số tiền duyệt nếu có thỏa thuận hạn mức thấp hơn với bên cứu hộ hoặc định mức công ty.
   - Nhập ghi chú/chỉ đạo nghiệp vụ (`decision_reason`, ví dụ: *Chấp thuận chi trả dịch vụ cẩu xe cứu hộ về gara ủy quyền của hãng tại Lille. Yêu cầu lấy hóa đơn tài chính đầy đủ.*).
5. Manager nhấn nút **"Xác Nhận Phê Duyệt"** (Confirm Approval).
6. Hệ thống thực hiện cập nhật CSDL trong một Transaction nguyên tử:
   - Tạo bản ghi `CostApprovalDecision`:
     - `cost_approval_decision_id`: UUID mới
     - `emergency_cost_request_id`: ID của yêu cầu chi phí
     - `employee_id`: ID tài khoản của Logistics Manager
     - `decision`: `approval_decision.APPROVED`
     - `approved_amount`: Số tiền được phê duyệt (số nguyên VND)
     - `decision_reason`: Ghi chú phê duyệt
     - `decided_at`: `now()`
     - `created_at`: `now()`
   - Cập nhật bản ghi `EmergencyCostRequest`:
     - `status`: `emergency_cost_status.APPROVED`
     - `approved_amount`: Số tiền được duyệt
     - `updated_at`: `now()`
   - **Tự động khóa xe hư hỏng khi duyệt chi phí thay xe (`REPLACEMENT_VEHICLE`)**:
     - Nếu chi phí được duyệt có `category = REPLACEMENT_VEHICLE` và sự cố phương tiện liên kết ghi nhận `vehicle_operable = false` cùng `replacement_vehicle_required = true`:
     - Hệ thống tự động cập nhật trạng thái của phương tiện bị hư hỏng: `Vehicle.status = OUT_OF_SERVICE`.
     - Hệ thống kích hoạt trạng thái sẵn sàng đổi xe cho sự cố và gửi thông báo khẩn cấp tới `Fleet & Route Coordinator` để tiến hành đổi xe thay thế trên Route Plan (kích hoạt luồng thực thi tại **UC-62**).
   - Tạo bản ghi `Notification` gửi tới người đề xuất (Tài xế / RC):
     - `notification_type`: `EMERGENCY_COST`
     - `priority`: `HIGH`
     - `title`: `[CHI PHÍ ĐÃ ĐƯỢC DUYỆT] Mã ECR: [request_code]`
     - `message`: `Quản lý Logistics đã duyệt khoản chi [approved_amount] VND cho yêu cầu [request_code]. Bạn có thể tiến hành thanh toán.`
     - `reference_type`: `'EmergencyCostRequest'`, `reference_id`: `emergency_cost_request_id`
7. Giao diện làm mới hiển thị nhãn trạng thái `APPROVED` kèm thông tin người duyệt và thời điểm phê duyệt.

---

### Alternative Flows

#### ALT-01: Logistics Manager từ chối yêu cầu chi phí (Reject Request)
1. Manager nhận thấy khoản chi không hợp lý (ví dụ: gara báo giá quá cao so với thực tế, hoặc phương tiện đã có bảo hiểm bảo lãnh chi trả toàn bộ).
2. Manager chọn hành động **"Từ Chối"** (Reject).
3. Hệ thống bắt buộc Manager nhập lý do từ chối cụ thể vào ô `decision_reason` (tối thiểu 10 ký tự, ví dụ: *Xe đã được công ty bảo hiểm Allianz cử đội cứu hộ miễn phí tiếp cận hiện trường trong 30 phút nữa. Không duyệt thuê bên ngoài.*).
4. Manager nhấn **"Xác Nhận Từ Chối"**.
5. Hệ thống:
   - Tạo bản ghi `CostApprovalDecision` với `decision = approval_decision.REJECTED`, `approved_amount = 0`.
   - Cập nhật `EmergencyCostRequest.status = emergency_cost_status.REJECTED`.
   - Gửi `Notification` báo từ chối kèm lý do cho người đề xuất để chuyển hướng xử lý.

#### ALT-02: Duyệt điều chỉnh một phần số tiền đề xuất (Partial Amount Approval)
1. Tài xế đề xuất 30.000.000 VND cho việc thuê xe thay thế.
2. Manager kiểm tra định mức hợp đồng khung của công ty với đối tác và chỉ duyệt tối đa 22.000.000 VND.
3. Manager chỉnh sửa ô `approved_amount` thành 22.000.000 VND và ghi rõ lý do điều chỉnh định mức vào `decision_reason`.
4. Hệ thống ghi nhận quyết định với số tiền điều chỉnh và thông báo cho người đề xuất mức ngân sách tối đa được duyệt.

---

### Exception Flows

#### EXC-01: Thao tác phê duyệt trên yêu cầu đã được xử lý trước đó (Double Approval Conflict)
1. Yêu cầu chi phí đã được xử lý (đã `APPROVED`, `REJECTED`, hoặc `CANCELLED`) bởi phiên làm việc khác.
2. Manager nhấn xác nhận duyệt.
3. Hệ thống kiểm tra thấy `EmergencyCostRequest.status != PENDING` hoặc đã tồn tại bản ghi trong `CostApprovalDecision`.
4. Hệ thống chặn lại và thông báo: *"Yêu cầu chi phí này đã được xử lý trước đó bởi [Tên người xử lý] vào lúc [Thời gian]. Vui lòng tải lại trang."* (Mã lỗi `409 EMERGENCY_COST_ALREADY_DECIDED`).

#### EXC-02: Vai trò không có thẩm quyền cố tình gọi API phê duyệt
1. Người dùng có vai trò khác `LOGISTICS_MANAGER` (ví dụ: Coordinator, Specialist, Driver) cố tình gửi request tới endpoint duyệt chi phí.
2. Hệ thống kiểm tra RBAC và từ chối ngay lập tức với mã lỗi `403 FORBIDDEN`.

#### EXC-03: Nhập số tiền duyệt vượt quá số tiền đề xuất hoặc số âm
1. Manager nhập số tiền duyệt lớn hơn số tiền đề xuất ban đầu hoặc nhập số âm.
2. Hệ thống báo lỗi: *"Số tiền duyệt không được vượt quá số tiền đề xuất và phải lớn hơn 0."*

---

## Acceptance Criteria

### AC-001: Phê duyệt chi phí khẩn cấp thành công và ghi nhận CostApprovalDecision
- **Given**: Yêu cầu chi phí `ECR-20261018-0020` với `requested_amount = 15.000.000 VND` đang `PENDING`.
- **When**: Logistics Manager nhấn phê duyệt với `approved_amount = 15.000.000 VND` kèm ghi chú chỉ đạo.
- **Then**:
  - Bản ghi `CostApprovalDecision` được tạo với `decision = APPROVED`.
  - `EmergencyCostRequest.status` chuyển sang `APPROVED`, `approved_amount` lưu `15.000.000`.
  - Thông báo được gửi tức thời đến thiết bị của người đề xuất.

### AC-002: Từ chối yêu cầu bắt buộc nhập lý do chi tiết
- **Given**: Yêu cầu chi phí đang ở trạng thái `PENDING`.
- **When**: Manager chọn Từ chối nhưng để trống ô lý do từ chối.
- **Then**: Hệ thống chặn lại và yêu cầu nhập lý do từ chối tối thiểu 10 ký tự.

### AC-003: Phê duyệt chi phí REPLACEMENT_VEHICLE tự động khóa xe hỏng sang OUT_OF_SERVICE
- **Given**: Tài xế báo cáo sự cố xe hỏng không thể chạy (`vehicle_operable = false`, `replacement_vehicle_required = true`) và gửi đề xuất chi phí thuê xe thay thế `REPLACEMENT_VEHICLE`.
- **When**: Quản lý Logistics phê duyệt chi phí `REPLACEMENT_VEHICLE`.
- **Then**:
  - Hệ thống lưu quyết định phê duyệt `APPROVED`.
  - Tự động cập nhật phương tiện gặp sự cố sang trạng thái `Vehicle.status = OUT_OF_SERVICE`.
  - Phát thông báo cho Route Coordinator và kích hoạt điều kiện để RC tiến hành đổi xe giữa chặng tại **UC-62**.

### AC-004: Tính duy nhất 1-1 của quyết định phê duyệt (DB v9 SSOT)
- **Given**: Bản ghi `EmergencyCostRequest` đã có một quyết định trong `CostApprovalDecision`.
- **When**: Cố tình tạo thêm bản ghi quyết định thứ hai cho cùng một yêu cầu chi phí.
- **Then**: Ràng buộc duy nhất `emergency_cost_request_id [unique]` trong DB v9 kích hoạt từ chối thao tác, ngăn chặn hoàn toàn việc duplicate quyết định.

---

## References

### Rules
- **BR-054, BR-058**: Quy định tiền tệ VND, không cents, và quy tắc lập hóa đơn phụ thu SUPPLEMENTARY.
- Phân quyền độc quyền của Logistics Manager trong các quyết định chi phí vận hành.

### Database Mapping
- `CostApprovalDecision`: `cost_approval_decision_id`, `emergency_cost_request_id` (unique), `employee_id`, `decision` (`approval_decision.APPROVED / REJECTED`), `approved_amount`, `decision_reason`, `decided_at`, `created_at`.
- `EmergencyCostRequest`: `emergency_cost_request_id`, `status` (`emergency_cost_status: PENDING, APPROVED, REJECTED, CANCELLED`), `approved_amount`, `updated_at`.
- `Vehicle`: `vehicle_id`, `status = OUT_OF_SERVICE` (tự động khi duyệt `REPLACEMENT_VEHICLE`).
- Hóa đơn `FINAL` tại UC-18 có thể gồm các khoản `EmergencyCostRequest.status = APPROVED` do Khách hàng chịu theo hợp đồng.
- `Notification`: `notification_type = EMERGENCY_COST`, `priority = HIGH`.

### Dependencies
- **Services**: Cost Approval Service, Emergency Cost Service, Notification Engine.
- **UC-68**: Tiếp nhận báo cáo sự cố phương tiện ban đầu (xe chưa bị khóa).
- **UC-60**: Tiếp nhận đề xuất chi phí phát sinh khẩn cấp (Lần 1 từ Driver hoặc Lần 2 từ RC).
- **UC-62**: Chuyển giao tiếp theo để Route Coordinator thực hiện Đổi xe giữa chặng sau khi chi phí được duyệt.
- **UC-71**: Xác nhận hoàn tất chi phí và đóng sự cố khẩn cấp.
- **UC-18**: Lập hóa đơn (xem xét phụ thu SUPPLEMENTARY nếu khách hàng chịu trách nhiệm).
