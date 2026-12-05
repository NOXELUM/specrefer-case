---
id: UC-64
links:
  depends_on:
    - ref: API-F4-GHI-NHAT-KY-SUC-KHOE-ANH
      why: "API HL1, HL2: ghi nhật ký sức khỏe"
    - ref: BR-019
      why: "Đối chiếu mã Passport và Microchip ngựa"
    - ref: BR-035
      why: "Chu kỳ cập nhật nhật ký sức khỏe"
  required_by:
    - ref: UC-65
      why: "Ảnh gắn vào bản ghi nhật ký sức khỏe"
    - ref: UC-67
      why: "Dữ liệu hiển thị sinh từ nhật ký sức khỏe"
---
# UC-64: Ghi nhật ký sức khỏe ngựa (Record Horse Health Log)

## Metadata

- **Story**: Là **Horse Escort** (Người hộ tống / Chăm sóc ngựa chuyên nghiệp), tôi muốn ghi nhận nhật ký kiểm tra sức khỏe của từng con ngựa (loại kiểm tra, tình trạng sức khỏe, mức độ mất nước, các chỉ số sinh hiệu thân nhiệt, nhịp tim, nhịp thở, và ghi chú ăn uống/hành vi) ngay trên điện thoại di động qua giao diện nút bấm to tối giản, để đảm bảo an toàn phúc lợi động vật và cung cấp dữ liệu y tế tức thời cho bác sĩ thú y và trung tâm điều hành.
- **Context**: 
  - UC-64 là nghiệp vụ theo dõi y tế trọng yếu xuyên suốt hành trình vận chuyển ngựa đua quốc tế theo tiêu chuẩn FEI (Fédération Equestre Internationale).
  - **Màn hình chính của Escort (Escort Mobile Home Menu)**: Thiết kế **Mobile-first**, tối ưu hoàn toàn cho thao tác nhanh bằng một tay tại chuồng xe hoặc bãi dừng nghỉ với **các nút bấm kích thước lớn (Big Touch Buttons)**, **không sử dụng animation chuyển động** gây mất thời gian hay giật lag:
    - Nút 1: **[Ghi nhận trạng thái ngựa]** (Mở form ghi nhật ký sức khỏe - UC-64).
    - Nút 2: **[Ghi nhận giấy tờ kiểm dịch]** (Nộp nhanh bằng chứng kiểm dịch BCP - UC-34).
    - Nút 3: **[Báo cáo sự cố khẩn cấp]** (Báo cáo sự cố sức khỏe ngựa khẩn cấp - UC-69).
    - Nút 4: **[Thông báo]** (Xem tin nhắn chỉ đạo từ Transport Specialist / Quản lý).
    - Nút 5: **[Xem chặng]** (Xem tiến độ và theo dõi trạng thái sức khỏe đàn ngựa - UC-63 / UC-67).
  - Dữ liệu nhật ký được lưu vào bảng `HorseHealthLog` với đầy đủ các Enums chuẩn hóa:
    - `horse_health_log_type`: `PRE_TRIP_CHECK`, `ROUTINE_CHECK`, `BORDER_CHECK`, `REST_STOP_CHECK`, `INCIDENT_FOLLOWUP`, `POST_TRIP_CHECK`, `OTHER`.
    - `horse_health_status`: `NORMAL`, `OBSERVATION_REQUIRED`, `AT_RISK`, `CRITICAL`.
    - `hydration_status`: `NORMAL`, `MILD_DEHYDRATION`, `MODERATE_DEHYDRATION`, `SEVERE_DEHYDRATION`.
  - Tích hợp chụp ảnh hiện trường (UC-65) và tự động cập nhật màu sắc cảnh báo trên thanh Accordion ở UC-67.
- **Sprint**: 3
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391 (Mobile Web Responsive)
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Người dùng đã đăng nhập hệ thống với vai trò `ESCORT` trên thiết bị di động.
2. Escort được phân công phụ trách chuyến vận chuyển (`Transport`) hiện tại (`EmployeeTransportPlan` hoặc `RoutePlanRoute.escort_employee_id`).
3. Chuyến vận chuyển đang ở trạng thái `IN_TRANSIT` hoặc `READY`.
4. Danh sách ngựa tham gia chuyến đi đã được chốt và liên kết với chuyến (`BookingHorse` / `Horse`).

### Trigger

- Escort mở ứng dụng trên điện thoại di động và chạm vào nút lớn: **[Ghi nhận trạng thái ngựa]**.

---

## Flow

### Main Flow: Ghi nhật ký kiểm tra sức khỏe ngựa định kỳ / 
    


1. Escort mở màn hình chính di động.
2. Escort chạm vào nút **[Ghi nhận trạng thái ngựa]**.
3. Hệ thống điều hướng vào màn hình ghi nhận nhật ký sức khỏe và hiển thị danh sách ngựa trong chuyến đi.
4. Escort chọn con ngựa cần kiểm tra (hoặc chọn con ngựa đầu tiên hiển thị sẵn).
5. Hệ thống hiển thị biểu mẫu ghi nhận sức khỏe với các nhóm trường chuẩn hóa:
   - **Loại kiểm tra (`horse_health_log_type`)** - Chọn 1 trong các tùy chọn:
     - `PRE_TRIP_CHECK`: Kiểm tra trước khi xuất phát.
     - `ROUTINE_CHECK`: Kiểm tra định kỳ dọc đường.
     - `BORDER_CHECK`: Kiểm tra tại cửa khẩu / trạm kiểm dịch biên giới BCP.
     - `REST_STOP_CHECK`: Kiểm tra tại trạm dừng nghỉ.
     - `INCIDENT_FOLLOWUP`: Theo dõi sau khi có sự cố sức khỏe.
     - `POST_TRIP_CHECK`: Kiểm tra sau khi kết thúc chuyến đi / trước bàn giao.
     - `OTHER`: Kiểm tra khác.
   - **Trạng thái sức khỏe chung (`horse_health_status`)** - Chọn nhanh qua thẻ màu sắc:
     - `NORMAL`: Bình thường / Khỏe mạnh (Thẻ xanh lá).
     - `OBSERVATION_REQUIRED`: Cần chú ý theo dõi thêm (Thẻ vàng hổ phách).
     - `AT_RISK`: Có dấu hiệu rủi ro / Bất thường (Thẻ cam).
     - `CRITICAL`: Nguy cấp / Cần can thiệp khẩn cấp (Thẻ đỏ).
   - **Trạng thái mất nước (`hydration_status`)**:
     - `NORMAL`: Bình thường.
     - `MILD_DEHYDRATION`: Mất nước nhẹ (da đàn hồi chậm $< 2$ giây).
     - `MODERATE_DEHYDRATION`: Mất nước vừa (da co lại 2 - 4 giây, niêm mạc khô).
     - `SEVERE_DEHYDRATION`: Mất nước nặng (da co lại $> 4$ giây, cần truyền dịch).
   - **Các chỉ số sinh hiệu (Vital Signs)**:
     - Thân nhiệt (`temperature_celsius`): Nhập số thập phân (chuẩn sinh lý bình thường: $37.5^\circ\text{C} - 38.5^\circ\text{C}$).
     - Nhịp tim (`heart_rate_bpm`): Nhập số nguyên (chuẩn bình thường: $28 - 44\text{ bpm}$).
     - Nhịp thở (`respiratory_rate_bpm`): Nhập số nguyên (chuẩn bình thường: $8 - 16\text{ bpm}$).
   - **Ghi chú chi tiết**:
     - Hành vi (`behavior_note`): Tỉnh táo, lờ đờ, bồn chồn, cào chuồng...
     - Ăn uống & Nước uống (`feeding_note`, `hydration_note`): Đã ăn hết cỏ, uống bao nhiêu lít nước.
     - Triệu chứng & Vết thương (`symptom_note`, `injury_note`): Vết trầy xước, chảy nước mũi, ho...
   - **Can thiệp Thú y (`veterinarian_required`)**:
     - Công tắc (Toggle Switch): Bật "Cần bác sĩ thú y can thiệp" nếu tình trạng xấu.
     - Ghi chú chỉ đạo thú y (`veterinarian_note`): Nhập hướng xử lý nếu có.
   - **Chụp ảnh thực tế (Ảnh minh chứng)**:
     - Chạm nút **[Chụp ảnh ngựa]** để chụp tình trạng thực tế của ngựa (kết nối UC-65).
6. Escort rà soát nhanh thông tin và chạm vào nút lớn **[Lưu nhật ký sức khỏe]**.
7. Hệ thống tự động lấy tọa độ GPS hiện tại từ thiết bị, nén ảnh ($\le 10\text{MB}$), đóng gói payload và gửi lên API:
   - Lưu bản ghi mới vào bảng `HorseHealthLog`.
   - Cập nhật trạng thái sức khỏe hiện tại của cá thể ngựa trong bộ nhớ đệm chuyến đi.
   - Nếu trạng thái là `CRITICAL` hoặc `veterinarian_required = true`, hệ thống tự động phát cảnh báo âm thanh và pop-up khẩn cấp về màn hình của Logistics Manager và Route Coordinator (liên kết Flow 4).
   - Cập nhật màu sắc tiêu đề Accordion của con ngựa này trong màn hình theo dõi (UC-67).
8. Màn hình di động hiển thị thông báo: *"Đã lưu nhật ký sức khỏe cho [Tên ngựa]!"* kèm tùy chọn:
   - [Kiểm tra tiếp ngựa khác trong chuyến]
   - [Quay lại màn hình chính]

---

### Alternative Flows

#### ALT-01: Ghi nhận nhanh hàng loạt khi toàn bộ đàn ngựa đều bình thường (Batch Normal Check)
1. Tại trạm dừng nghỉ thông thường, toàn bộ đàn ngựa (ví dụ: 4 con) đều khỏe mạnh và ổn định.
2. Escort chọn tính năng **"Đánh dấu tất cả bình thường" (Mark All Normal)**.
3. Hệ thống sao chép trạng thái `NORMAL`, `hydration_status = NORMAL` cho tất cả các con ngựa trong chuyến.
4. Escort chỉ cần chụp 1 ảnh toàn cảnh chuồng xe và xác nhận lưu đồng loạt để tiết kiệm thời gian.

#### ALT-02: Ngựa có triệu chứng nguy cấp cần chuyển sang luồng Báo cáo sự cố khẩn cấp
1. Escort phát hiện ngựa bị đau bụng quằn quại (`COLIC`) hoặc chấn thương gãy chân.
2. Escort chọn `horse_health_status = CRITICAL`.
3. Hệ thống tự động hiển thị nút màu đỏ nổi bật: **[Chuyển sang Báo cáo Sự Cố Y Tế Khẩn Cấp (UC-69)]**.
4. Escort bấm nút để kích hoạt luồng báo cáo sự cố sức khỏe ngựa

---

### Exception Flows

#### EXC-01: Giá trị sinh hiệu ngoài ngưỡng hợp lý
1. Escort vô tình nhập thân nhiệt $45^\circ\text{C}$ hoặc nhịp tim $300\text{ bpm}$.
2. Hệ thống kiểm tra tính hợp lệ và hiển thị cảnh báo: *"Chỉ số sinh hiệu bất thường ngoài ngưỡng sinh học. Vui lòng kiểm tra lại số liệu đã nhập."*
3. Escort hiệu chỉnh lại thông số chính xác trước khi lưu.



---

## Acceptance Criteria

### AC-001: Màn hình chính di động của Escort chuẩn nút to không animation
- **Given**: Escort mở ứng dụng trên điện thoại di động.
- **When**: Màn hình Home hiển thị.
- **Then**: Giao diện hiển thị đúng 5 nút bấm lớn: [Ghi nhận trạng thái ngựa], [Ghi nhận giấy tờ kiểm dịch], [Báo cáo sự cố khẩn cấp], [Thông báo], [Xem chặng]; giao diện mượt mà không dùng hiệu ứng animation phức tạp.

### AC-002: Hỗ trợ đầy đủ các Enums chuẩn hóa
- **Given**: Escort mở biểu mẫu Ghi nhận sức khỏe ngựa.
- **When**: Lựa chọn các danh mục.
- **Then**: Hệ thống cung cấp đúng và đủ:
  - `horse_health_log_type`: PRE_TRIP_CHECK, ROUTINE_CHECK, BORDER_CHECK, REST_STOP_CHECK, INCIDENT_FOLLOWUP, POST_TRIP_CHECK, OTHER.
  - `horse_health_status`: NORMAL, OBSERVATION_REQUIRED, AT_RISK, CRITICAL.
  - `hydration_status`: NORMAL, MILD_DEHYDRATION, MODERATE_DEHYDRATION, SEVERE_DEHYDRATION.

### AC-003: Lưu trữ đầy đủ chỉ số sinh hiệu và liên kết tọa độ GPS
- **Given**: Escort nhập thân nhiệt 38.2°C, nhịp tim 38 bpm, nhịp thở 14 bpm.
- **When**: Nhấn [Lưu nhật ký sức khỏe].
- **Then**: Bản ghi `HorseHealthLog` được tạo trong CSDL lưu đầy đủ các trường sinh hiệu, tọa độ GPS tự động thu nhận, và cập nhật trạng thái mới nhất cho con ngựa trong vòng 2 giây.

### AC-004: Phát cảnh báo khẩn cấp khi phát hiện trạng thái CRITICAL
- **Given**: Escort chọn trạng thái sức khỏe là `CRITICAL` hoặc bật `veterinarian_required = true`.
- **When**: Escort lưu nhật ký.
- **Then**: Hệ thống ngay lập tức phát thông báo ưu tiên cao (`notification_priority = URGENT`) về màn hình quản lý của Logistics Manager để kích hoạt quy trình ứng phó khẩn cấp.

---

## References

### TDDs
- TDD-004: Kiến trúc Giám sát Hành trình & Nhật ký Vận chuyển Thực tế
- TDD-005: Ứng dụng di động tối ưu thao tác cho Driver & Escort

### Rules
- **BR-019**: Quy chuẩn định danh và đối chiếu mã Passport/Microchip ngựa.
- **BR-035**: Giám sát sức khỏe và cập nhật nhật ký định kỳ sau mỗi 4 - 6 giờ tại trạm dừng.

### Dependencies
- **UC-65**: Thêm ghi chú và hình ảnh tình trạng ngựa (thành phần ảnh đính kèm).
- **UC-67**: Xem trạng thái ngựa (hiển thị dữ liệu từ các bản ghi này).
- **UC-69**: Báo cáo sự cố sức khỏe ngựa khẩn cấp (kết nối khi phát hiện ca bệnh nặng).

---

## Non-Functional

- **Usability**: Các trường nhập số (nhiệt độ, nhịp tim) tự động mở bàn phím số (Numeric Keypad) trên điện thoại để Escort nhập liệu nhanh.
- **Data Integrity**: Các bản ghi y tế có tính bất biến (`Immutable`) phục vụ thẩm định pháp lý và phòng chống tranh chấp bảo hiểm.
- **Performance**: Thời gian lưu bản ghi y tế dưới 2 giây trên kết nối di động.
