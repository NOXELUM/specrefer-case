# UC-75: Xem báo cáo so sánh thời gian vận chuyển (View Transit Time & Delay Benchmark Report)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn xem báo cáo thống kê so sánh giữa thời gian vận chuyển thực tế và thời gian ước tính (tỷ lệ phần trăm thời gian thực tế so với ước tính) cùng trung bình số ngày đến muộn (có thể âm nếu đến sớm, dương nếu đến muộn) theo từng tuyến đường và cặp quốc gia, để đánh giá độ chính xác của kế hoạch lập lộ trình, tối ưu hóa thời gian cam kết (SLA) và phát hiện các tuyến đường thường xuyên bị chậm trễ.
- **Context**: UC-75 thuộc Flow 6 (Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị).
  - Vận chuyển ngựa đua đòi hỏi tính chính xác cao về thời gian đến đích. Thay vì bóc tách vi mô các thành phần phức tạp, báo cáo tập trung vào 2 chỉ số thực chiến cốt lõi nhất:
    1. **Tỷ lệ giữa số giờ thực tế với số giờ ước tính (Actual vs Estimated Duration Ratio)**:
       - Số giờ thực tế của chuyến: `actual_duration_hours = (Transport.actual_arrival_at - Transport.actual_departure_at)` (tính theo giờ).
       - Số giờ ước tính theo kế hoạch: `estimated_duration_hours = RoutePlan.estimated_duration_minutes / 60`.
       - Công thức tỷ lệ:
         $$\text{Tỷ lệ Thực tế / Ước tính (\%)} = \left(\frac{\text{Số giờ thực tế}}{\text{Số giờ ước tính}}\right) \times 100\%$$
         - Bằng $100\%$: Chạy đúng tiến độ dự toán ban đầu.
         - Lớn hơn $100\%$: Chạy chậm hơn kế hoạch (ví dụ: $125\%$ nghĩa là hành trình kéo dài thêm $25\%$ thời gian).
         - Nhỏ hơn $100\%$: Chạy nhanh hơn kế hoạch (ví dụ: $90\%$ nghĩa là đến đích sớm hơn $10\%$ thời gian).
    2. **Trung bình số ngày đến muộn (Average Delay Days - có thể âm)**:
       - Số ngày chênh lệch đến nơi của từng chuyến:
         $$\text{Số ngày đến muộn (chuyến } i) = \frac{\text{Transport.actual\_arrival\_at} - \text{TransportPlan.planned\_end\_at}}{24 \text{ giờ}}$$
         - Giá trị **dương ($> 0$)**: Đến muộn so với lịch hẹn (ví dụ: $+1.5$ ngày).
         - Giá trị **âm ($< 0$)**: Đến sớm hơn so với lịch hẹn (ví dụ: $-0.5$ ngày).
         - Bằng **$0$**: Đến đúng mốc thời gian cam kết.
       - Trung bình số ngày đến muộn của kỳ báo cáo hoặc theo từng tuyến đường:
         $$\text{Trung bình số ngày đến muộn} = \frac{\sum_{i=1}^{n} \text{Số ngày đến muộn}_i}{n}$$
  - Cấu trúc cơ sở dữ liệu nguồn DB v9:
    - Bảng **`Transport`**: Mốc thời gian thực tế `actual_departure_at` và `actual_arrival_at` (`status = COMPLETED`).
    - Bảng **`TransportPlan`**: Mốc thời gian dự kiến đến nơi `planned_end_at` (và `planned_start_at`).
    - Bảng **`RoutePlan`**: Thời gian ước tính hành trình `estimated_duration_minutes` và tổng cự ly `total_distance_km`.
    - Bảng **`Route`**: Định danh tuyến đường và khoảng cách.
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
2. Hệ thống đã có các chuyến vận chuyển hoàn tất (`Transport.status = COMPLETED`) với đầy đủ mốc thời gian `actual_departure_at` và `actual_arrival_at`.

### Trigger

Logistics Manager mở mục **"Reports & Analytics"** trên Sidebar và chọn tab **"Transit Time & Delays"** (Báo cáo Thời gian Vận chuyển & Độ trễ).

---

## Flow

### Main Flow: Xem và đối chiếu thời gian vận chuyển thực tế và độ trễ

1. Logistics Manager mở màn hình **Báo cáo So sánh Thời gian Vận chuyển**.
2. Hệ thống hiển thị các tiêu chí lọc:
   - Khoảng thời gian: Tháng này, Quý này, Năm nay, Tùy chọn ngày.
   - Tuyến đường / Cặp quốc gia (`Route` / Country Pair, ví dụ: Vương quốc Anh $\leftrightarrow$ Pháp, Pháp $\leftrightarrow$ Đức).
3. Manager chọn phạm vi phân tích và nhấn **"Xem Báo Cáo"**.
4. Hệ thống tính toán và hiển thị giao diện báo cáo tinh gọn trực quan:
   - **Khối chỉ số tổng quan (KPI Overview Cards)**:
     - **Tỷ lệ Thời gian Thực tế / Ước tính trung bình (%)**: Ví dụ: `108.5%` (toàn hệ thống chạy chậm hơn kế hoạch trung bình 8.5%).
     - **Trung bình số ngày đến muộn**: Ví dụ: `+0.4 ngày` (hoặc `-0.2 ngày` nếu đội xe thường xuyên về sớm).
     - Tổng số giờ thực tế đã chạy vs Tổng số giờ dự kiến ban đầu.
     - Tuyến đường có độ chênh lệch thực tế/ước tính lớn nhất (tuyến rủi ro cao).
   - **Biểu đồ So sánh Thời gian Thực tế vs Ước tính theo Tuyến (Grouped Bar Chart)**:
     - Mỗi tuyến đường hiển thị 2 cột song song: Cột thời gian ước tính (màu xám) và Cột thời gian thực tế (màu xanh/đỏ tùy theo tỷ lệ $> 100\%$ hay $< 100\%$).
   - **Biểu đồ Phân bổ Độ trễ theo Ngày (Distribution Chart)**:
     - Phân bố các chuyến theo số ngày đến muộn: Đến sớm ($< 0$ ngày), Đúng hẹn ($0$ ngày), Trễ dưới 1 ngày ($0 - 1$ ngày), Trễ từ 1 đến 2 ngày, Trễ trên 2 ngày ($> 2$ ngày).
   - **Bảng Thống kê Chi tiết theo Tuyến đường (Route Benchmark Table)**:
     - Danh sách tuyến đường: Tên tuyến, Cặp quốc gia, Số chuyến đã chạy, Thời gian ước tính trung bình (giờ), Thời gian thực tế trung bình (giờ), **Tỷ lệ Thực tế/Ước tính (%)**, **Trung bình số ngày đến muộn (ngày)**.
5. Logistics Manager nhấp vào một tuyến đường cụ thể để xem danh sách chi tiết các chuyến đi thành phần.
6. Manager nhấn **"Xuất Báo Cáo Thời Gian"** định dạng Excel hoặc PDF.

---

### Alternative Flows

#### ALT-01: Lọc danh sách các chuyến đến muộn nghiêm trọng (Delay Outlier Analysis)
1. Tại bảng chi tiết, Manager bật bộ lọc **"Chuyến trễ trên 1 ngày"** (Số ngày đến muộn $> 1.0$).
2. Hệ thống lọc danh sách các chuyến có độ trễ lớn kèm đường dẫn liên kết sang màn hình Sự cố (UC-74) để tìm hiểu nguyên nhân (xe chết máy, kẹt bão, sự cố thủ tục kiểm dịch).

#### ALT-02: Lọc các chuyến đến sớm hơn dự kiến (Early Arrivals)
1. Manager bật bộ lọc **"Chuyến về sớm"** (Số ngày đến muộn $< 0$).
2. Hệ thống hiển thị các tuyến xe chạy vượt tiến độ, giúp Manager điều chỉnh giảm thời gian ước tính cam kết trong bảng giá dịch vụ để tăng tính cạnh tranh.

---

### Exception Flows

#### EXC-01: Không có chuyến đi hoàn thành trong kỳ lọc
1. Khoảng thời gian được chọn không có chuyến nào ở trạng thái `COMPLETED`.
2. Hệ thống hiển thị thông báo: *"Không có dữ liệu chuyến vận chuyển hoàn tất trong khoảng thời gian này."*

#### EXC-02: Phân quyền vai trò bị chặn
1. Người dùng có vai trò khác `LOGISTICS_MANAGER` cố tình truy cập vào URL báo cáo.
2. Hệ thống chặn lại và trả mã lỗi `403 FORBIDDEN`.

---

## Acceptance Criteria

### AC-001: Tính toán chính xác tỷ lệ giữa số giờ thực tế với số giờ ước tính
- **Given**: Tuyến đường London $\rightarrow$ Paris có 1 chuyến đi: thời gian ước tính là 20.0 giờ, thời gian thực tế ghi nhận từ `actual_departure_at` đến `actual_arrival_at` là 24.0 giờ.
- **When**: Hệ thống tính toán chỉ số so sánh thời gian.
- **Then**: Tỷ lệ thực tế/ước tính được tính chính xác là `120.0%` (24.0 / 20.0 * 100%).

### AC-002: Tính toán chính xác trung bình số ngày đến muộn (hỗ trợ giá trị âm)
- **Given**: Trong kỳ có 2 chuyến vận chuyển:
  - Chuyến 1: `actual_arrival_at` đến muộn hơn `planned_end_at` 24 giờ ($+1.0$ ngày).
  - Chuyến 2: `actual_arrival_at` đến sớm hơn `planned_end_at` 12 giờ ($-0.5$ ngày).
- **When**: Hệ thống tính toán trung bình số ngày đến muộn.
- **Then**:
  - Chuyến 1 ghi nhận $+1.0$ ngày, chuyến 2 ghi nhận $-0.5$ ngày.
  - Trung bình số ngày đến muộn hiển thị chính xác là `+0.25 ngày` ((1.0 + (-0.5)) / 2).

---

## References

### Rules
- **BR-045**: Mốc thời gian vận hành thực tế `actual_departure_at` và `actual_arrival_at`.

### Database Mapping
- `Transport`: `transport_id`, `actual_departure_at`, `actual_arrival_at`, `status = COMPLETED`.
- `TransportPlan`: `planned_start_at`, `planned_end_at`.
- `RoutePlan`: `estimated_duration_minutes`, `total_distance_km`.
- `Route`: `route_id`.

### Dependencies
- **Services**: BI & Analytics Engine, Transport Service.
- **UC-49, UC-53**: Dữ liệu tracking hành trình thực tế.
- **UC-62**: Dữ liệu hoàn tất biên bản bàn giao e-POD.
