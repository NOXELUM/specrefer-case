---
id: UC-67
links:
  depends_on:
    - ref: API-F4-XEM-SUC-KHOE-NGUA
      why: "API HH1–HH3: xem sức khỏe ngựa"
    - ref: UC-64
      why: "Dữ liệu hiển thị sinh từ nhật ký sức khỏe"
    - ref: BR-019
      why: "Đối chiếu mã Passport và Microchip"
    - ref: BR-034
      why: "Kiểm tra thú y tại trạm nghỉ 24h"
    - ref: BR-035
      why: "Nhật ký gắn thời gian và định vị"
  related:
    - ref: UC-63
      why: "Tab 3 hiển thị sức khỏe ngựa"
---
# UC-67: Xem trạng thái ngựa (View Horse Health Status & History)

## Metadata

- **Story**: 
  - Là **Fleet & Route Coordinator**, **Logistics Manager**, **Transport Specialist**, hoặc **Customer**, tôi muốn xem trạng thái sức khỏe của từng con ngựa trong chuyến vận chuyển trên màn hình theo dõi (Tab 3 - Track sức khỏe) với giao diện Accordion đổi màu theo mức độ rủi ro, và truy xuất chi tiết lịch sử kiểm tra sức khỏe từng lần của mỗi con ngựa, để đảm bảo ngựa được chăm sóc an toàn và phát hiện kịp thời các bất thường y tế.
  - Là **Horse Escort** hoặc **Driver** (`DRIVER`), tôi muốn xem nhanh trạng thái sức khỏe của đàn ngựa trên điện thoại di động (Mobile-first) qua Tab 3 khi bấm "Xem chặng" để nắm bắt lịch sử theo dõi và bàn giao ca chăm sóc giữa các chặng một cách liền mạch.
- **Context**: 
  - Ngựa đua trong quá trình vận chuyển xuyên quốc gia có nguy cơ cao gặp phải các biến chứng như sốt vận chuyển (*Shipping Fever*), đau bụng co thắt (*Colic*), kiệt sức hoặc mất nước.
  - UC-67 là giao diện theo dõi sức khỏe chuyên sâu của Flow 4, tích hợp vào **Tab 3: Track sức khỏe** của màn hình **View Ongoing Transport** (UC-63).
  - **Cơ chế Accordion Đổi Màu Sắc Thông Minh theo Trạng Thái Sức Khỏe (`horse_health_status`)**:
    - `NORMAL`: Tiêu đề Accordion màu **Xanh lá cây (Green)** — Thể hiện trạng thái ổn định, khỏe mạnh.
    - `OBSERVATION_REQUIRED`: Tiêu đề Accordion màu **Vàng hổ phách (Yellow/Amber)** — Cần chú ý theo dõi thêm (ăn ít, hơi bồn chồn).
    - `AT_RISK`: Tiêu đề Accordion màu **Cam (Orange)** — Có nguy cơ rủi ro y tế (sốt nhẹ, mất nước nhẹ).
    - `CRITICAL`: Tiêu đề Accordion màu **Đỏ cảnh báo (Red)** — Nguy cấp, cần can thiệp thú y hoặc dừng xe khẩn cấp.
  - **Khối Xem Nhanh (Quick View)** trong từng Accordion: Escort phụ trách hiện tại, trạng thái hiện tại, thời gian cập nhật gần nhất, người cập nhật gần nhất, tọa độ/địa điểm, ghi chú tóm tắt, và nút **[Xem lịch sử kiểm tra] (History List)**.
  - **Truy vết Lịch sử Kiểm tra (Health History List & Row Detail)**: Cho phép người dùng chuyển tab hoặc mở danh sách lịch sử kiểm tra; click vào từng dòng (row) để mở modal/drawer chi tiết đầy đủ về: Người ghi nhận, Loại kiểm tra (`horse_health_log_type`), Độ mất nước (`hydration_status`), Các chỉ số sinh hiệu (nhiệt độ, tim, thở), Ghi chú lâm sàng, và Hình ảnh chụp thực tế có gắn GPS tại thời điểm đó.
- **Sprint**: 3
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391 (Responsive UI)
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Người dùng đã đăng nhập hệ thống với một trong các vai trò hợp lệ: `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`, `ESCORT`, `DRIVER`, hoặc `CUSTOMER`.
2. Chuyến vận chuyển (`Transport`) đang ở trạng thái `IN_TRANSIT` hoặc COMPLETED hoặc READY
3. Chuyến vận chuyển có ít nhất một con ngựa đua tham gia.
4. Nếu là `CUSTOMER`, chỉ được xem thông tin ngựa thuộc Booking của chính mình.

### Trigger

- Người dùng truy cập màn hình **View Ongoing Transport** (UC-63) và bấm chọn **Tab 3: Track sức khỏe** (trên máy tính hoặc trên điện thoại di động).

---

## Flow

### Main Flow: Xem trạng thái sức khỏe đàn ngựa qua Accordion và truy xuất lịch sử

1. Người dùng đang ở màn hình **View Ongoing Transport** (UC-63) và bấm chọn **Tab 3: Track sức khỏe**.
2. Hệ thống tải danh sách các cá thể ngựa trong chuyến vận chuyển và hiển thị dưới dạng **Accordion**:
   - Mỗi thanh Accordion đại diện cho một con ngựa với thông tin tóm tắt trên thanh tiêu đề:
     - Tên ngựa (ví dụ: *Pegasus Thunder*)
     - Mã ngựa / Mã vi mạch (ví dụ: *Microchip: #826123456789012*)
     - Số hộ chiếu (*Passport: 826GB123456789*)
     - Huy hiệu trạng thái sức khỏe hiện tại
   - **Màu sắc tiêu đề thanh Accordion tự động đổi màu theo trạng thái sức khỏe mới nhất (`horse_health_status`)**:
     - 🟢 **Xanh lá (Green)**: Trạng thái `NORMAL` (Khỏe mạnh, sinh hiệu bình thường).
     - 🟡 **Vàng hổ phách (Yellow/Amber)**: Trạng thái `OBSERVATION_REQUIRED` (Cần theo dõi thêm).
     - 🟠 **Cam (Orange)**: Trạng thái `AT_RISK` (Có dấu hiệu rủi ro, cần chú ý chăm sóc).
     - 🔴 **Đỏ (Red)**: Trạng thái `CRITICAL` (Nguy cấp, cần hỗ trợ y tế khẩn cấp).
3. Người dùng chạm/nhấn mở Accordion của một con ngựa:
   - Hệ thống hiển thị khối **Xem nhanh (Quick View)** với các trường thông tin:
     - **Người phụ trách hiện tại**: Họ tên và mã của Horse Escort đang phụ trách chăm sóc.
     - **Trạng thái sức khỏe hiện tại**: Huy hiệu trạng thái kèm nhãn văn bản rõ ràng.
     - **Thời gian cập nhật gần nhất**: Giờ, phút, ngày ghi nhận mốc mới nhất.
     - **Người cập nhật gần nhất**: Tên người đã thực hiện lượt kiểm tra đó.
     - **Tọa độ & Địa điểm kiểm tra**: Tọa độ GPS và tên trạm dừng/cửa khẩu nơi vừa kiểm tra.
     - **Ghi chú tóm tắt mới nhất**: Tóm tắt tình trạng ăn uống, biểu hiện hành vi gần nhất.
     - **Nút hành động**: Nút bấm nổi bật **[Xem lịch sử kiểm tra] (History List)**.
4. Người dùng bấm vào nút **[Xem lịch sử kiểm tra]**:
   - Hệ thống chuyển đổi giao diện sang page xem **History List** 
   - Danh sách hiển thị theo trình tự thời gian đảo ngược (bản ghi mới nhất ở trên cùng).
   - Mỗi dòng (Row) trong History List hiển thị thông tin tóm lược:
     - Mốc thời gian kiểm tra (`checked_at`)
     - Loại kiểm tra (`horse_health_log_type`: e.g. *REST_STOP_CHECK*, *BORDER_CHECK*, *ROUTINE_CHECK*)
     - Trạng thái sức khỏe (`horse_health_status`: NORMAL, AT_RISK...)
     - Tình trạng mất nước (`hydration_status`: NORMAL, MILD_DEHYDRATION...)
     - Người kiểm tra (Escort)
5. **Người dùng click vào từng dòng (Row) trong History List**:
   - Hệ thống mở màn hình / Modal chi tiết đầy đủ của lần kiểm tra đó (**Detailed Health Log View**):
     - **Thông tin định danh**: Tên ngựa, số microchip, người thực hiện kiểm tra.
     - **Loại kiểm tra & Thời điểm**: Loại check và mốc giờ chính xác.
     - **Bộ chỉ số sinh hiệu (Vital Signs)**:
       - Thân nhiệt: Giá trị đo được (ví dụ: *38.2°C* - Bình thường).
       - Nhịp tim: Giá trị đo được (ví dụ: *36 bpm* - Bình thường).
       - Nhịp thở: Giá trị đo được (ví dụ: *14 bpm* - Bình thường).
     - **Tình trạng nước & Dinh dưỡng**: Mức độ mất nước (`hydration_status`), ghi chú lượng nước đã uống (`hydration_note`), thức ăn đã dùng (`feeding_note`).
     - **Ghi chú lâm sàng & Hành vi**: Biểu hiện hành vi (`behavior_note`), triệu chứng quan sát được (`symptom_note`), vết thương hoặc xây xát (`injury_note`).
     - **Xử lý y tế tại chỗ**: Biện pháp sơ cứu/điều trị đã áp dụng (`treatment_provided`), thuốc đã cấp (`medication_given`), có yêu cầu bác sĩ thú y không (`veterinarian_required`).
     - **Tọa độ địa lý**: Vị trí GPS lúc kiểm tra và mô tả trạm dừng.
     - **Hình ảnh chụp thực tế tại thời điểm đó**:
       - Hiển thị các bức ảnh chụp hiện trường do Escort đã nạp tại UC-65.
       - Cho phép người dùng click vào ảnh để phóng to toàn màn hình (Full-screen Lightbox) xem chi tiết từng góc cạnh, niêm mạc hoặc vết trầy xước.
6. Người dùng đóng modal để quay lại danh sách History List hoặc quay lại Accordion đàn ngựa.

---

### Alternative Flows

#### ALT-01: Bộ lọc và tìm kiếm lịch sử kiểm tra sức khỏe
1. Tại màn hình History List của một con ngựa, người dùng có thể lọc các lần kiểm tra theo:
   - Loại kiểm tra (`horse_health_log_type`: chỉ xem kiểm tra tại cửa khẩu BCP hoặc trạm dừng nghỉ).
   - Trạng thái sức khỏe (chỉ xem các lần ghi nhận có bất thường `OBSERVATION_REQUIRED`, `AT_RISK`, `CRITICAL`).
2. Hệ thống lọc danh sách row tức thời.

#### ALT-02: Xem trạng thái sức khỏe từ màn hình của Khách hàng (Customer Web Portal)
1. Khách hàng mở Tab 3 Track sức khỏe trên Booking Details của mình.
2. Khách hàng xem được các thông số sinh hiệu, trạng thái và ảnh chụp ngựa của chính mình.
3. Khách hàng không xem được các ghi chú nội bộ bảo mật của điều hành.

---

### Exception Flows

#### EXC-01: Ngựa chưa có bất kỳ bản ghi kiểm tra nào (Mới khởi tạo chuyến)
1. Chuyến xe vừa bắt đầu, Escort chưa thực hiện đợt kiểm tra đầu tiên (`PRE_TRIP_CHECK`).
2. Accordion của con ngựa hiển thị màu xám trung tính kèm thông báo: *"Chưa có dữ liệu kiểm tra. Đang chờ ghi nhận mốc xuất phát."*
3. Nút [Xem lịch sử] bị làm mờ (disabled) hoặc mở ra danh sách trống có thông điệp hướng dẫn.

---

## Acceptance Criteria

### AC-001: Accordion đổi màu tiêu đề theo đúng trạng thái sức khỏe
- **Given**: Chuyến xe có 3 con ngựa: Ngựa A trạng thái `NORMAL`, Ngựa B trạng thái `AT_RISK`, Ngựa C trạng thái `CRITICAL`.
- **When**: Người dùng mở Tab 3 (Track sức khỏe).
- **Then**: Tiêu đề Accordion của Ngựa A có màu xanh lá cây; Ngựa B có màu cam; Ngựa C có màu đỏ nổi bật.

### AC-002: Khối Quick View trong Accordion hiển thị đầy đủ thông tin
- **Given**: Người dùng mở Accordion của một con ngựa.
- **When**: Nội dung mở rộng hiển thị.
- **Then**: Hiển thị chính xác tên Escort phụ trách, trạng thái hiện tại, thời gian cập nhật gần nhất, người cập nhật gần nhất, tọa độ/địa điểm, ghi chú sinh hiệu gần nhất và nút [Xem lịch sử kiểm tra].

### AC-003: Danh sách History List hiển thị đầy đủ các lần kiểm tra
- **Given**: Con ngựa đã trải qua 4 đợt kiểm tra sức khỏe dọc đường.
- **When**: Người dùng bấm nút [Xem lịch sử kiểm tra].
- **Then**: Hệ thống hiển thị 4 dòng lịch sử sắp xếp từ mới nhất đến cũ nhất, với mốc giờ, loại kiểm tra, trạng thái sức khỏe, độ mất nước và người thực hiện.

### AC-004: Click vào từng row xem chi tiết đầy đủ sinh hiệu và ảnh thực tế
- **Given**: Người dùng click vào một row bất kỳ trong History List.
- **When**: Modal/Drawer chi tiết mở ra.
- **Then**: Hiển thị đầy đủ thân nhiệt, nhịp tim, nhịp thở, độ mất nước, ghi chú hành vi/ăn uống, thuốc đã cho, tọa độ GPS và ảnh chụp thực tế có khả năng phóng to xem rõ nét.

---

## References

### TDDs
- TDD-004: Kiến trúc Giám sát Hành trình & Nhật ký Vận chuyển Thực tế
- TDD-005: Ứng dụng di động tối ưu thao tác cho Driver & Escort

### Rules
- **BR-019**: Quy chuẩn mã Passport và Microchip đối chiếu cá thể ngựa.
- **BR-034**: Quy định kiểm tra thú y tại trạm dừng nghỉ 24h và cửa khẩu BCP.
- **BR-035**: Cập nhật nhật ký sức khỏe định kỳ có gắn thẻ thời gian và định vị GPS.

### Dependencies
- **UC-63**: Xem tiến độ hành trình (màn hình cha tích hợp Tab 3).
- **UC-64**: Ghi nhật ký sức khỏe ngựa (nguồn sinh ra các bản ghi này).
- **UC-65**: Thêm ghi chú và hình ảnh tình trạng ngựa (cung cấp ảnh hiển thị trong row detail).

---

## Non-Functional

- **Accessibility**: Màu sắc của các thẻ trạng thái (Xanh, Vàng, Cam, Đỏ) đi kèm với biểu tượng hình học (Icon) và nhãn chữ rõ ràng để người khiếm thị màu (Colorblind) vẫn nhận biết chính xác mức độ cảnh báo.
- **Performance**: Danh sách Accordion và History List tải dưới 800ms trên cả máy tính và điện thoại di động.
- **Mobile Usability**: Thao tác mở Accordion và bấm xem row được tối ưu hóa cho cảm ứng chạm (Touch-friendly), vùng bấm tối thiểu $48 \times 48\text{px}$.
