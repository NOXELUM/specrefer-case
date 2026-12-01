# UC-59: Đề xuất chi phí phát sinh khẩn cấp (Submit Emergency Cost Request)

## Metadata

- **Story**: Là Tài xế (Vehicle Driver), Nhân viên đi kèm (Horse Escort), hoặc Điều phối viên (Fleet & Route Coordinator - RC), tôi muốn tạo đề xuất chi phí phát sinh khẩn cấp (cứu hộ kéo xe, sửa chữa phụ tùng, viện phí thú y tại chỗ, thuốc men cấp cứu, thuê chuồng khẩn cấp, hoặc phụ phí đổi tuyến) liên kết trực tiếp với sự cố đang diễn ra, để Quản lý Logistics (Logistics Manager - LM) kịp thời thẩm định và phê duyệt hạn mức chi trả nhằm xử lý ngay sự cố tại hiện trường hoặc triển khai phương án chuyển lộ trình.
- **Context**: UC-59 thuộc Flow 5 (Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp).
  - Bảng cơ sở dữ liệu DB v9: **`EmergencyCostRequest`**.
    - Mỗi đề xuất chi phí khẩn cấp bắt buộc phải liên kết với một sự cố đã được báo cáo (`incident_report_id`).
    - Khóa ngoại `EmergencyCostRequest.incident_report_id` có quan hệ **N - 1** với `IncidentReport`.
    - Mã định danh sinh tự động: `request_code` định dạng `ECR-YYYYMMDD-XXXX`.
  - **Quy tắc Nghiệp vụ: Một tai nạn/sự cố có thể phát sinh nhiều lần yêu cầu chi phí (Multiple Emergency Cost Requests per Incident)**:
    - **Lần 1 — Tại hiện trường do Tài xế / Escort đề xuất**:
      - Khi xe hoặc ngựa gặp sự cố, Tài xế hoặc Escort tạo báo cáo sự cố khẩn cấp (UC-55 / UC-56).
      - Ngay tại chỗ, nhân viên hiện trường tạo đề xuất chi phí khẩn cấp lần 1 cho các dịch vụ cứu hộ/y tế cấp bách tại chỗ: kéo cứu hộ xe (`TOWING`), sửa xe khẩn cấp (`VEHICLE_REPAIR`), bác sĩ thú y cấp cứu (`VETERINARY`), hoặc thuốc men (`MEDICATION`).
    - **Lần 2 — Tại trung tâm điều phối do Điều phối viên (RC) đề xuất**:
      - Khi tuyến chính không thể tiếp tục, RC đề xuất chuyển lộ trình khẩn cấp (UC-58).
      - Quá trình chuyển tuyến làm phát sinh thêm các chi phí mới $\rightarrow$ RC tạo tiếp đề xuất chi phí lần 2: phụ phí đổi tuyến/cầu phà cao tốc (`ROUTE_CHANGE`), điều động thuê xe chở ngựa chuyên dụng thay thế (`REPLACEMENT_VEHICLE`), hoặc thuê chuồng lưu trú khẩn cấp (`EMERGENCY_STABLE`).
    - **Thẩm quyền phê duyệt**: Cả 2 lần đề xuất chi phí trên đều do duy nhất **Quản lý Logistics (LM)** thẩm định và phê duyệt (UC-61) thông qua bảng `CostApprovalDecision`.
  - **Quy chuẩn tiền tệ & Số tiền theo DB v9 (BR-058)**:
    - Toàn bộ giao dịch và lưu trữ trên hệ thống sử dụng tiền tệ chuẩn `currency = 'VND'`.
    - Số tiền đề xuất `requested_amount` (`decimal(18,2)`) được nhập và xử lý theo quy chuẩn số nguyên VND (làm tròn số nguyên, phần thập phân `.00`).
  - **Tính nhất quán dữ liệu với Flow 6 (Single Source of Truth - SSOT)**:
    - Số tiền được LM phê duyệt (`approved_amount`) trong `EmergencyCostRequest` là con số tài chính chốt cuối cùng trên hệ thống:
      - Tự động cộng dồn vào trường `FinancialReport.total_emergency_cost` (UC-66).
      - Liên kết 1-1 với dòng hóa đơn `InvoiceItem.emergency_cost_request_id` (UC-67) khi cần xuất hóa đơn phụ thu (`SUPPLEMENTARY`) cho khách hàng nếu sự cố phát sinh do lỗi từ phía khách.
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

1. Người dùng đã đăng nhập với vai trò `DRIVER`, `ESCORT` (được phân công vào chuyến) hoặc `FLEET_ROUTE_COORDINATOR` (được phân công kế hoạch vận chuyển). `LOGISTICS_MANAGER` và `TRANSPORT_SPECIALIST` không tạo đề xuất.
2. Có bản ghi sự cố (`IncidentReport`) đang tồn tại trên chuyến vận chuyển ở trạng thái `REPORTED` hoặc `PENDING`.
3. Chuyến vận chuyển (`Transport`) đang trong quá trình thực hiện (`IN_TRANSIT`); nếu không hệ thống trả `409 INVALID_TRANSPORT_STATUS`.

### Trigger

Người dùng nhấn nút **"Đề Xuất Chi Phí Khẩn Cấp"** (Request Emergency Cost) từ màn hình Chi tiết Sự cố hoặc từ giao diện Xử lý Lộ trình Khẩn cấp.

---

## Flow

### Main Flow: Khởi tạo đề xuất chi phí khẩn cấp

1. Người dùng nhấn nút mở biểu mẫu **Đề xuất Chi phí Khẩn cấp**.
2. Hệ thống tải và hiển thị biểu mẫu đề xuất với các trường dữ liệu:
   - Thông tin sự cố liên kết: Mã sự cố (`incident_code`), Loại sự cố (`category`), Thời gian phát sinh (hệ thống tự động liên kết).
   - Danh mục chi phí khẩn cấp (`category` - theo `emergency_cost_category` DB v9):
     - `VETERINARY`: Chi phí khám, chẩn đoán, điều trị của Bác sĩ Thú y tại chỗ.
     - `MEDICATION`: Tiền thuốc cấp cứu, dịch truyền, băng gạc y tế cho ngựa.
     - `VEHICLE_REPAIR`: Chi phí sửa chữa xe, thay thế phụ tùng, vá thay lốp xe tải.
     - `TOWING`: Chi phí cứu hộ, xe cẩu, kéo xe tải chuyên dụng về gara.
     - `REPLACEMENT_VEHICLE`: Chi phí thuê xe tải chở ngựa chuyên dụng thay thế.
     - `EMERGENCY_STABLE`: Chi phí thuê chuồng lưu giữ ngựa khẩn cấp tại trạm trung chuyển hoặc trang trại địa phương.
     - `ROUTE_CHANGE`: Phí phát sinh do đổi đường (phí cầu đường bổ sung, đổi vé phà biển, phụ phí cao tốc).
     - `ACCOMMODATION`: Chi phí lưu trú qua đêm khẩn cấp cho tổ lái/escort do sự cố dừng xe bất khả kháng.
     - `OTHER`: Chi phí phát sinh khẩn cấp khác.
   - Số tiền đề xuất (`requested_amount`): Người dùng nhập số tiền (số nguyên VND, ví dụ: 25.000.000).
   - Đơn vị tiền tệ (`currency`): Mặc định là **`VND`** (read-only theo BR-058).
   - Mô tả chi tiết khoản chi (`description`): Ghi rõ đơn vị cung cấp dịch vụ, nội dung công việc (ví dụ: *Chi phí xe cẩu chuyên dụng kéo xe tải 5 tấn từ cao tốc A1 về gara sửa chữa gần nhất tại Lille*).
   - Căn cứ & Tính cấp bách (`justification`): Giải trình lý do bắt buộc phải chi trả ngay để cứu ngựa hoặc giải phóng phương tiện / triển khai lộ trình thay thế.
3. Người dùng kiểm tra thông tin và nhấn nút **"Gửi Đề Xuất Duyệt Khẩn"** (Submit Emergency Cost Request).
4. Hệ thống kiểm tra hợp lệ dữ liệu:
   - `requested_amount` phải là số nguyên dương lớn hơn 0.
   - `description` và `justification` có độ dài tối thiểu 10 ký tự.
   - `incident_report_id` phải tồn tại và hợp lệ trong CSDL.
   - Sự cố phải đang `REPORTED` hoặc `PENDING`.
   - Hình ảnh biên lai / báo giá (không bắt buộc): tối đa 5 ảnh JPG/PNG, mỗi ảnh ≤ 10 MB, tải lên bằng presigned URL trước khi gửi.
   - Cờ "cần hóa đơn VAT" (`invoice_required`, không bắt buộc, mặc định không).
5. Hệ thống thực hiện ghi dữ liệu vào CSDL trong một Transaction nguyên tử:
   - Sinh mã yêu cầu chi phí tự động: `ECR-YYYYMMDD-XXXX` (sử dụng thuật toán sinh mã ngẫu nhiên bảo mật, retry 20 lần đảm bảo tính duy nhất).
   - Tạo bản ghi `EmergencyCostRequest`:
     - `request_code`: `ECR-YYYYMMDD-XXXX`
     - `incident_report_id`: ID sự cố liên kết
     - `category`: Danh mục chi phí đã chọn
     - `description`: Mô tả khoản chi
     - `requested_amount`: Số tiền đề xuất (VND)
     - `currency`: `'VND'`
     - `status`: `emergency_cost_status.PENDING`
     - `justification`: Nội dung giải trình
     - `requested_at`: `now()`
     - `created_at`, `updated_at`: `now()`
   - Nếu sự cố đang `REPORTED` thì tự chuyển sang `PENDING` (theo API contract Flow 5, O-F5-05).
   - Ghi nhận **người đề xuất** (nhân viên tạo yêu cầu) để xác định ai được hủy yêu cầu và ai nhận kết quả phê duyệt (cột lưu người đề xuất đang chờ DB owner, B-F5-03).
   - Tạo bản ghi `Notification` ưu tiên cao gửi tới `LOGISTICS_MANAGER`:
     - `notification_type`: `EMERGENCY_COST`
     - `priority`: `HIGH`
     - `title`: `[YÊU CẦU DUYỆT CHI PHÍ KHẨN] Mã: ECR-YYYYMMDD-XXXX`
     - `message`: `Đề xuất chi phí [category] số tiền [requested_amount] VND cho sự cố [incident_code]. Lý do: [justification]`
     - `reference_type`: `'EmergencyCostRequest'`, `reference_id`: `emergency_cost_request_id`
6. Hệ thống hiển thị thông báo thành công:
   - *"Đề xuất chi phí khẩn cấp ECR-YYYYMMDD-XXXX đã được gửi tới Quản lý Logistics. Vui lòng theo dõi trạng thái phê duyệt."*

---

### Alternative Flows

#### ALT-01: Một tai nạn phát sinh 2 lần đề xuất chi phí độc lập
1. **Lần 1**: Tài xế báo sự cố va chạm xe trên cao tốc và tạo ngay đề xuất chi phí cứu hộ xe cẩu (`category = TOWING`, số tiền 15.000.000 VND).
2. LM nhận thông báo và phê duyệt yêu cầu lần 1 của Tài xế qua UC-61.
3. **Lần 2**: Sau khi cẩu xe về trạm, RC phân tích thấy không thể tiếp tục tuyến chính nên đề xuất chuyển sang lộ trình dự phòng và thuê xe tải chuyên dụng khác (`category = REPLACEMENT_VEHICLE`, số tiền 30.000.000 VND).
4. RC tạo tiếp bản ghi `EmergencyCostRequest` thứ hai liên kết cùng `incident_report_id`.
5. Hệ thống chấp nhận bản ghi thứ hai (quan hệ N-1), sinh mã `request_code` mới và gửi thông báo khẩn tới LM để phê duyệt lần 2.

#### ALT-02: Người đề xuất hủy yêu cầu khi tìm được phương án khắc phục khác không tốn phí
1. Sau khi gửi đề xuất nhưng trước khi LM duyệt, tài xế tự khắc phục được lỗi xe hoặc đối tác bảo hiểm đồng ý thanh toán trực tiếp tại chỗ.
2. Người đề xuất mở yêu cầu chi phí (trạng thái `PENDING`) và chọn **"Hủy Đề Xuất"** (Cancel Request).
3. Người dùng nhập lý do hủy (`cancellation_reason`, tối thiểu 10 ký tự). Chỉ **người đề xuất** được hủy và chỉ khi yêu cầu còn `PENDING`; nếu không hệ thống trả `409 INVALID_EMERGENCY_COST_STATUS`.
4. Hệ thống chuyển trạng thái `EmergencyCostRequest.status = CANCELLED`, lưu `cancelled_at = now()`, đồng thời gửi thông báo cập nhật cho Quản lý Logistics.

---

### Exception Flows

#### EXC-01: Sự cố liên kết đã bị hủy hoặc đã đóng
1. Người dùng cố tình tạo đề xuất chi phí cho một sự cố đã ở trạng thái `CANCELLED` hoặc `RESOLVED`.
2. Hệ thống chặn lại và thông báo: *"Không thể tạo yêu cầu chi phí cho sự cố đã kết thúc hoặc bị hủy."* (Mã lỗi `422 INVALID_INCIDENT_STATUS`).

#### EXC-02: Nhập số tiền chi phí không hợp lệ hoặc số âm
1. Người dùng nhập số tiền âm, bằng 0, hoặc có ký tự chữ.
2. Hệ thống báo lỗi: *"Số tiền đề xuất phải là số nguyên dương hợp lệ bằng đơn vị VND."*

---

## Acceptance Criteria

### AC-001: Khởi tạo đề xuất chi phí khẩn cấp thành công với mã định danh chuẩn
- **Given**: Sự cố hỏng xe `INC-20261018-0015` cần thuê xe cẩu kéo về gara với chi phí 18.000.000 VND.
- **When**: Tài xế nhập đề xuất với `category = TOWING`, `requested_amount = 18000000`, `currency = VND`, nhập đầy đủ lý do và gửi.
- **Then**:
  - Bản ghi `EmergencyCostRequest` được tạo với mã chuẩn `ECR-YYYYMMDD-XXXX`.
  - `status` ban đầu là `PENDING`.
  - Thông báo ưu tiên `HIGH` gửi ngay tới tài khoản của `LOGISTICS_MANAGER`.

### AC-002: Hỗ trợ tạo nhiều đề xuất chi phí cho cùng một sự cố (N - 1)
- **Given**: Sự cố `INC-20261018-0015` đã có 1 đề xuất `TOWING` của Tài xế đang được xử lý.
- **When**: Điều phối viên (RC) tạo tiếp 1 đề xuất `ROUTE_CHANGE` số tiền 5.000.000 VND trỏ cùng `incident_report_id`.
- **Then**:
  - Hệ thống lưu thành công bản ghi `EmergencyCostRequest` thứ hai với mã định danh riêng biệt.
  - Cả hai đề xuất cùng hiển thị trong danh sách chi phí của sự cố để LM thẩm định độc lập.

### AC-003: Phân quyền vai trò khởi tạo
- **Given**: Khách hàng (`CUSTOMER`) hoặc Chuyên viên thủ tục (`TRANSPORT_SPECIALIST`) cố gọi API tạo đề xuất chi phí khẩn cấp.
- **When**: Hệ thống kiểm tra phân quyền người dùng.
- **Then**: Trả về lỗi `403 FORBIDDEN`. Chỉ `DRIVER`, `ESCORT` (được phân công vào chuyến) và `FLEET_ROUTE_COORDINATOR` (được phân công kế hoạch vận chuyển) mới có quyền tạo đề xuất chi phí; `LOGISTICS_MANAGER` chỉ duyệt, `TRANSPORT_SPECIALIST` chỉ đọc.

---

## References

### Rules
- **BR-058**: Quy định tiền tệ VND và tính toán số nguyên.

### Database Mapping
- `EmergencyCostRequest`: `emergency_cost_request_id`, `incident_report_id`, `request_code`, `category` (`emergency_cost_category`), `description`, `requested_amount`, `approved_amount`, `currency = 'VND'`, `status` (`emergency_cost_status: PENDING, APPROVED, REJECTED, CANCELLED`), `justification`, `requested_at`.
- `CostApprovalDecision`: Tiếp nhận phê duyệt độc lập tại UC-61.
- `FinancialReport`: `financial_report_id`, `transport_id`, `total_emergency_cost` (tiếp nhận dữ liệu tổng hợp tại UC-66).
- `Notification`: `notification_type = EMERGENCY_COST`.

### Dependencies
- **Services**: Emergency Cost Service, Notification Engine.
- **UC-55, UC-56**: Cung cấp bản ghi sự cố khởi tạo.
- **UC-58**: Kích hoạt đề xuất chi phí phát sinh do đổi lộ trình.
- **UC-61**: Tiếp nhận phê duyệt chi phí từ Quản lý Logistics.
