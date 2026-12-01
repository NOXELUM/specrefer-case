# UC-74: Xem báo cáo tần suất sự cố & khiếu nại (View Incident Frequency & Claims Report)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn xem báo cáo thống kê chi tiết về tần suất phát sinh sự cố (sự cố hỏng xe, tai nạn, sức khỏe ngựa, thay đổi lộ trình), mức độ nghiêm trọng, tổng tổn thất chi phí đã duyệt và tỷ lệ chuyến vận chuyển phát sinh khiếu nại bồi thường từ khách hàng (% Claim Rate), để nhận diện các rủi ro vận hành tiềm ẩn, nâng cao chất lượng dịch vụ vận chuyển ngựa đua và chủ động giảm thiểu các rủi ro tranh chấp tài chính.
- **Context**: UC-74 thuộc Flow 6 (Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị), khai thác trực tiếp dữ liệu từ Flow 5 (Sự cố & Chi phí khẩn cấp) và Flow 6 (Khiếu nại Claim).
  - Hoạt động vận chuyển ngựa đua chịu tác động từ cả rủi ro kỹ thuật phương tiện lẫn rủi ro sức khỏe của động vật sống. Việc phân tích định lượng tần suất sự cố kết hợp tỷ lệ khiếu nại từ khách hàng giúp ban quản lý đánh giá toàn diện mức độ an toàn và chất lượng dịch vụ.
  - Cấu trúc cơ sở dữ liệu nguồn DB v9:
    - Bảng **`IncidentReport`**: Phân loại sự cố cốt lõi (`category`: `VEHICLE`, `HORSE_HEALTH`, `BOTH`, `ROUTE_CHANGE`), mức độ nghiêm trọng (`severity`: `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), và trạng thái xử lý (`status`).
    - Bảng **`VehicleIncidentDetail`**: Chi tiết hỏng hóc kỹ thuật xe (`incident_type`: `BREAKDOWN`, `ACCIDENT`, `TIRE_DAMAGE`, `ENGINE_FAILURE`, `TEMPERATURE_CONTROL_FAILURE`, `EQUIPMENT_FAILURE`), định danh xe hỏng (`vehicle_id`), nhu cầu cứu hộ kéo xe (`towing_required`), và xe thay thế (`replacement_vehicle_required`).
    - Bảng **`HorseHealthIncidentDetail`**: Chi tiết bệnh lý ngựa (`incident_type`: `COLIC`, `DEHYDRATION`, `INJURY`, `FEVER`, `STRESS`, `RESPIRATORY_ISSUE`, `FATIGUE`), cá thể ngựa (`horse_id`), và can thiệp bác sĩ thú y (`veterinarian_required`).
    - Bảng **`EmergencyCostRequest`**: Tổng hợp thiệt hại tài chính và chi phí khắc phục sự cố đã được phê duyệt (`approved_amount`).
    - Bảng **`Claim`**: Dữ liệu khiếu nại bồi thường từ khách hàng gắn liền với biên bản bàn giao (`HandoverRecord`) của chuyến vận chuyển (`status != CANCELLED`).
  - **Hai Nhóm Chỉ số Rủi ro & Chất lượng Cốt lõi**:
    1. **Tỷ lệ Chuyến phát sinh Sự cố (% Incident Rate)**:
       $$\text{Incident Rate (\%)} = \left(\frac{\text{Số chuyến có ít nhất 1 sự cố (IncidentReport)}}{\text{Tổng số chuyến vận chuyển đã thực hiện}}\right) \times 100\%$$
    2. **Tỷ lệ Chuyến có Khiếu nại (% Claim Rate)**:
       $$\text{Claim Rate (\%)} = \left(\frac{\text{Số chuyến có ít nhất 1 khiếu nại (Claim)}}{\text{Tổng số chuyến vận chuyển đã hoàn thành}}\right) \times 100\%$$
- **Sprint**: 5
- **Priority**: Should
- **Status**: Ready for Review
- **Creator**: HoangNT20
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Người dùng đã đăng nhập với vai trò duy nhất là `LOGISTICS_MANAGER`.
2. Hệ thống đã có các bản ghi sự cố (`IncidentReport`) hoặc bản ghi khiếu nại (`Claim`) trong cơ sở dữ liệu.

### Trigger

Logistics Manager mở mục **"Reports & Analytics"** trên Sidebar và chọn tab **"Incident & Claim Frequency"** (Báo cáo Tần suất Sự cố & Khiếu nại).

---

## Flow

### Main Flow: Xem và phân tích tần suất sự cố và khiếu nại

1. Logistics Manager mở màn hình **Báo cáo Tần suất Sự cố & Khiếu nại**.
2. Hệ thống hiển thị các công cụ lọc và khoảng thời gian:
   - Khoảng thời gian: Tháng này, Quý này, Năm nay, hoặc Tùy chọn ngày.
   - Phân loại sự cố (`category`): Tất cả, Phương tiện (`VEHICLE`), Sức khỏe ngựa (`HORSE_HEALTH`), Cả hai (`BOTH`), Thay đổi lộ trình (`ROUTE_CHANGE`).
   - Mức độ nghiêm trọng (`severity`): Tất cả, `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`.
   - Lọc theo Tuyến đường (`Route`) hoặc Phương tiện cụ thể (`Vehicle`).
3. Manager chọn các tiêu chí phân tích và nhấn **"Xem Báo Cáo"**.
4. Hệ thống tính toán và hiển thị các khối trực quan hóa dữ liệu chuyên sâu:
   - **Khối chỉ số tổng hợp (Key Metrics Cards)**:
     - Tổng số sự cố ghi nhận trong kỳ.
     - Tỷ lệ chuyến đi phát sinh sự cố (% Incident Rate).
     - **Tỷ lệ chuyến có khiếu nại (% Claim Rate)**: Hiển thị phần trăm chuyến phát sinh khiếu nại từ khách hàng kèm tổng số phiếu khiếu nại (`Claim`).
     - Số sự cố nguy cấp (`severity = CRITICAL` - cần can thiệp khẩn cấp).
     - Tổng chi phí khắc phục sự cố đã phê duyệt (tính bằng số nguyên VND từ `EmergencyCostRequest.approved_amount`).
   - **Biểu đồ phân bổ theo Nhóm sự cố (Donut Chart)**:
     - Tỷ lệ % giữa sự cố Phương tiện (`VEHICLE`) vs Sức khỏe ngựa (`HORSE_HEALTH`) vs Đổi lộ trình (`ROUTE_CHANGE`).
   - **Biểu đồ Chi tiết Hỏng hóc Kỹ thuật Phương tiện (Bar Chart)**:
     - Thống kê số vụ theo từng loại: Hỏng điều hòa khoang ngựa (`TEMPERATURE_CONTROL_FAILURE`), Nổ lốp (`TIRE_DAMAGE`), Chết máy (`ENGINE_FAILURE`), Hỏng bửng nâng (`EQUIPMENT_FAILURE`), Va chạm giao thông (`ACCIDENT`).
     - Tỷ lệ các sự cố đòi hỏi cứu hộ cẩu xe (`towing_required`) và đổi xe thay thế.
   - **Biểu đồ Chi tiết Y tế & Sức khỏe Ngựa (Bar Chart)**:
     - Thống kê các ca bệnh thường gặp: Đau bụng Colic (`COLIC`), Say nắng/mất nước (`DEHYDRATION`), Trầy xước/què chân (`INJURY`), Sốt cao (`FEVER`), Stress kích động (`STRESS`).
     - Số ca đòi hỏi Bác sĩ Thú y cấp cứu tại hiện trường (`veterinarian_required = true`).
   - **Biểu đồ Phân tích Khiếu nại Khách hàng theo Loại (Claim Breakdown Chart)**:
     - Phân bổ khiếu nại theo `claim_type`: Chấn thương ngựa (`HORSE_INJURY`), Sức khỏe ngựa suy giảm (`HORSE_HEALTH`), Hư hỏng/thất lạc đồ đạc (`DAMAGE`/`LOSS`), Trễ giờ (`DELAY`).
   - **Bảng Thống kê Phương tiện có Tần suất Hỏng hóc Cao (Vehicle Reliability Table)**:
     - Danh sách biển số xe, số lần hỏng trong năm, tổng chi phí sửa chữa để đề xuất đưa xe đi bảo dưỡng định kỳ hoặc thay thế.
5. Logistics Manager nhấp vào từng mục sự cố hoặc khiếu nại để mở xem chi tiết hồ sơ gốc tại Flow 5 (UC-55/UC-56) hoặc Flow 6 (UC-63/UC-64).
6. Manager nhấn **"Xuất Báo Cáo Phân Tích Rủi Ro"** định dạng Excel hoặc PDF.

---

### Alternative Flows

#### ALT-01: Phân tích tổn thất tài chính phát sinh theo từng loại sự cố
1. Tại màn hình báo cáo, Manager chuyển sang chế độ xem **"Phân tích Thiệt hại Chi phí"** (Financial Impact View).
2. Hệ thống tổng hợp các dòng tiền từ bảng `EmergencyCostRequest` có `status = APPROVED`:
   - Phân rã chi phí chi tiết theo danh mục: Tiền cẩu kéo xe, Tiền sửa xe, Tiền viện phí thú y, Tiền thuê chuồng khẩn cấp.
   - So sánh chi phí thực tế với ngân sách dự phòng rủi ro hàng quý của doanh nghiệp.

#### ALT-02: Lọc báo cáo theo cá thể ngựa đua có tiền sử nhạy cảm sức khỏe
1. Manager chọn lọc theo cá thể ngựa (`Horse`).
2. Hệ thống hiển thị lịch sử tất cả các sự cố y tế và khiếu nại liên quan đến cá thể ngựa này qua các chuyến vận chuyển trước đó.

---

### Exception Flows

#### EXC-01: Không có sự cố hoặc khiếu nại nào phát sinh trong kỳ báo cáo
1. Trong khoảng thời gian được chọn, không phát sinh bất kỳ sự cố hay khiếu nại nào.
2. Hệ thống hiển thị thông báo: *"Không có sự cố hoặc khiếu nại nào phát sinh trong khoảng thời gian này. Chỉ số an toàn vận hành đạt 100%."*

#### EXC-02: Phân quyền vai trò bị chặn
1. Người dùng mang vai trò `DRIVER`, `ESCORT` hoặc `CUSTOMER` cố tình truy cập vào URL báo cáo quản trị sự cố.
2. Hệ thống chặn lại và trả mã lỗi `403 FORBIDDEN`.

---

## Acceptance Criteria

### AC-001: Phân nhóm và tổng hợp chính xác theo danh mục sự cố DB v9
- **Given**: Trong quý ghi nhận 10 sự cố `VEHICLE`, 8 sự cố `HORSE_HEALTH`, 2 sự cố `BOTH`, và 5 sự cố `ROUTE_CHANGE`.
- **When**: Logistics Manager xem báo cáo theo danh mục.
- **Then**: Hệ thống phân loại đúng 100% các nhóm sự cố theo enum `incident_category` chuẩn của DB v9 và hiển thị chính xác trên biểu đồ phân bổ.

### AC-002: Tổng hợp đúng chi phí khẩn cấp đã duyệt từ EmergencyCostRequest
- **Given**: Sự cố INC-01 phát sinh chi phí cứu hộ 15.000.000 VND đã duyệt (`APPROVED`) và một yêu cầu 5.000.000 VND bị từ chối (`REJECTED`).
- **When**: Hệ thống tính tổng chi phí tổn thất của sự cố.
- **Then**: Hệ thống chỉ tính khoản 15.000.000 VND đã duyệt vào tổng chi phí, không cộng dồn các khoản bị từ chối.

### AC-003: Tính toán chính xác tỷ lệ chuyến có khiếu nại (% Claim Rate)
- **Given**: Trong tháng có 50 chuyến vận chuyển hoàn tất, trong đó có 4 chuyến phát sinh khiếu nại `Claim` từ khách hàng.
- **When**: Hệ thống tính toán chỉ số chất lượng dịch vụ.
- **Then**: Hệ thống hiển thị tỷ lệ chuyến có khiếu nại là `8.0%` (4 / 50 * 100%) và thống kê phân bổ theo loại khiếu nại.

---

## References

### Rules
- **BR-050, BR-051**: Quy định sinh hiệu và cảnh báo CRITICAL.
- **BR-058**: Quy định tính toán chi phí bằng số nguyên VND.

### Database Mapping
- `IncidentReport`: `incident_report_id`, `category` (`incident_category`), `severity` (`incident_severity`), `status`, `occurred_at`.
- `VehicleIncidentDetail`: `vehicle_incident_detail_id`, `vehicle_id`, `incident_type` (`vehicle_incident_type`), `vehicle_operable`, `towing_required`.
- `HorseHealthIncidentDetail`: `horse_health_incident_detail_id`, `horse_id`, `incident_type` (`horse_incident_type`), `veterinarian_required`.
- `EmergencyCostRequest`: `emergency_cost_request_id`, `category` (`emergency_cost_category`), `status = APPROVED`.
- `CostApprovalDecision`: `cost_approval_decision_id`, `emergency_cost_request_id`, `decision = APPROVED`, `approved_amount`.
- `Claim`: `claim_id`, `handover_record_id`, `claim_type` (`claim_type`), `status` (`status != CANCELLED`), `requested_compensation_amount`.

### Dependencies
- **Services**: Risk & BI Analytics Engine, Incident Management Service, Claim Service.
- **UC-55, UC-56**: Báo cáo sự cố xe và ngựa (nguồn sinh dữ liệu sự cố).
- **UC-61**: Phê duyệt chi phí khẩn cấp (nguồn số liệu chi phí).
- **UC-63**: Gửi khiếu nại từ khách hàng (nguồn dữ liệu khiếu nại).
