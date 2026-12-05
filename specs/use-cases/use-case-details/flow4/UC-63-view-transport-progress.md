---
id: UC-63
links:
  depends_on:
    - ref: API-F4-XEM-TIEN-DO-HANH-TRINH
      why: "API OT1–OT4: danh sách chuyến và các tab"
    - ref: BR-045
      why: "Mốc thời gian thực tế và geofence"
    - ref: BR-046
      why: "Trạng thái chặng và GPS tạm thời"
    - ref: BR-033
      why: "Giới hạn giờ lái hiển thị trên tiến độ"
    - ref: BR-035
      why: "Nhật ký hành trình gắn thời gian"
    - ref: BR-004
      why: "Giao diện web đáp ứng"
  related:
    - ref: UC-66
      why: "Tab 4 hiển thị vị trí thời gian thực"
    - ref: UC-67
      why: "Tab 3 hiển thị sức khỏe ngựa"
    - ref: UC-72
      why: "Tạo biên bản bàn giao từ màn tiến độ"
---
# UC-63: Xem tiến độ hành trình (View Transport Journey Progress)

## Metadata

- **Story**: 
  - Là **Fleet & Route Coordinator**, **Logistics Manager**, hoặc **Transport Specialist** (Back Office), tôi muốn xem tiến độ tổng thể của chuyến vận chuyển trên giao diện Desktop với đầy đủ 4 tab (Tổng quan, Track đường đi, Track sức khỏe, và Real-time GPS Map) để giám sát hành trình, kịp thời phát hiện sự cố và điều phối xe.
  - Là **Driver** (`DRIVER`) hoặc **Escort**, tôi muốn xem nhanh tiến độ hành trình trên giao diện di động (Mobile-first, tối ưu 3 tab không bản đồ nặng) bằng nút "Xem chặng" từ màn hình chính để nắm rõ chặng hiện tại, người phối hợp và tình hình chuyến đi.
  - Là **Customer**, tôi muốn theo dõi tiến độ chuyến đi của ngựa đua qua Web Portal để an tâm về lộ trình và thời gian dự kiến đến nơi.
- **Context**: UC-63 là trung tâm hiển thị tiến độ thời gian thực của Flow 4 (Cập nhật Trạng thái & Nhật ký Hành trình).
  - Tích hợp dữ liệu từ: Kế hoạch lộ trình (`RoutePlan`, `RoutePlanRoute`), Tọa độ định vị GPS di động gửi định kỳ 15s (UC-66), Biên bản bàn giao (`HandoverRecord` - UC-72), Nhật ký sức khỏe do Escort cập nhật (UC-64, UC-67), và các sự cố phát sinh (Flow 4).
  - **Quy tắc Nghiệp vụ Theo dõi Tiến độ (BR-045 & BR-046):**
    - **Thời gian thực tế:** `actual_start_at` được ghi nhận theo thời điểm hoàn thành Biên bản bàn giao trước đó; `actual_end_at` được ghi nhận tự động theo định vị GPS đến đích (với phương án dự phòng `fallback` theo Biên bản bàn giao cuối cùng theo BR-045).
    - **Xác định tiến độ chặng:** Chặng đang chạy chính là **Active `RoutePlanRoute`**. Tiến độ các chặng (Chặng đang chạy - Active `RoutePlanRoute`, chặng sắp tới, và chặng đã qua) **không phải là các giá trị status riêng trong CSDL hay bảng nhật ký rời**, mà được hệ thống tự động theo dõi động theo thời gian thực dựa trên luồng tọa độ GPS và các mốc `HandoverRecord`.
    - **Không lưu log chặng bằng table:** Hệ thống không dùng bảng log chặng (`LegStatusHistory`), trạng thái hiện hành được quản lý trực tiếp trong trường `status` của bản ghi `RoutePlanRoute`.
  - **Màn hình View Ongoing Transport**:
    - **Tab 1 - Overview (Tổng quan)**: Tên chặng hiện tại, trạng thái chặng, trạng thái tổng thể đàn ngựa, trạng thái bộ hồ sơ pháp lý, thời gian xuất phát thực tế/dự kiến, 2 nhân sự phụ trách hiện tại (Driver & Escort) hoặc đơn vị vận chuyển đối tác (`TransportProvider`), danh mục sự cố đang phát sinh (ngựa bệnh, lở đường, hư xe) hiển thị cảnh báo nổi bật.
    - **Tab 2 - Track đường đi (Route Leg Tracking)**: Biểu diễn toàn bộ các chặng dưới dạng danh sách/bảng. Chặng hiện tại được đánh dấu màu xanh dương nổi bật, chặng sắp tới màu vàng, các chặng đã hoàn thành màu xám. 
    - **Tab 3 - Track sức khỏe (Horse Health Tracking)**: Tích hợp Accordion từng con ngựa với màu sắc tiêu đề thay đổi theo trạng thái sức khỏe (UC-67).
    - **Tab 4 - Real-time GPS Track**: Bản đồ số theo dõi trực tiếp vị trí xe chở ngựa (chỉ hiển thị trên giao diện Desktop cho Back Office và Customer; ẩn trên Mobile của Driver/Escort để tối ưu băng thông và an toàn lái xe).
- **Sprint**: 3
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

1. Người dùng đã đăng nhập hệ thống với một trong các vai trò: `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`, `DRIVER`, `ESCORT`, hoặc `CUSTOMER`.
2. Chuyến vận chuyển (`Transport`) đang ở trạng thái `IN_TRANSIT` (hoặc `READY` / `COMPLETED` để tra cứu lịch sử).
3. Kế hoạch lộ trình (`RoutePlan`) đã được phê duyệt và kích hoạt (`ACTIVE`).
4. Nếu là `CUSTOMER`, chỉ xem được các chuyến thuộc `Booking` do chính mình sở hữu.
5. Nếu là `DRIVER` hoặc `ESCORT`, chỉ xem được chuyến đi mà mình được phân công phụ trách.

### Trigger

- **Đối với Driver / Escort (Mobile-first)**: Người dùng mở ứng dụng trên điện thoại di động, từ Menu chính với các nút to nhấn chọn nút **[Xem chặng]** (View Transport Progress).
- **Đối với Back Office (Desktop)**: 
  - Cách 1: Chọn menu **"Ongoing Transports"** trên Sidebar -> Bấm chọn một chuyến trong danh sách.
  - Cách 2: Từ màn hình **"Transport Details"** hoặc **"Transport Plan Details"** -> Bấm chọn tab/nút **"Live Progress"** (Tiến độ hành trình).
- **Đối với Customer (Desktop / Mobile Web)**: Truy cập từ màn hình **"Booking Details"** -> Bấm chọn tab **"Tracking"** (Theo dõi hành trình).

---

## Flow

### Main Flow: Xem tiến độ hành trình đang diễn ra (View Ongoing Transport)


1. Người dùng điều hướng vào màn hình **View Ongoing Transport** theo đúng phân quyền vai trò.
2. Hệ thống kiểm tra thiết bị và phân quyền:
   - Nếu là thiết bị di động (`DRIVER` hoặc `ESCORT`): Kích hoạt chế độ **Mobile-first** (giao diện tối giản, hiển thị 3 tab: Tab 1 Tổng quan, Tab 2 Track đường đi, Tab 3 Track sức khỏe; ẩn Tab 4 Bản đồ GPS).
   - Nếu là thiết bị máy tính (`Desktop` của Back Office hoặc Customer): Hiển thị đầy đủ **4 Tab** (Tab 1 Tổng quan, Tab 2 Track đường đi, Tab 3 Track sức khỏe, Tab 4 Real-time GPS Track).
3. **Mặc định mở Tab 1: Overview (Tổng quan)**:
   - **Tên chặng hiện tại**: Điểm xuất phát chặng $\rightarrow$ Điểm đến chặng (ví dụ: *Chặng 2: Trạm dừng Lille $\rightarrow$ Cửa khẩu BCP Calais*).
   - **Loại Routeplan hiện tại**: `PRIMARY`, `BACKUP`, `RETURN`
     - Khi lộ trình `RETURN` được kích hoạt (LM duyệt đề xuất từ RC hoặc LM tự kích hoạt khi phát hiện sự cố): Badge hiển thị màu đỏ/tím `RETURN`, danh sách chặng tự động chuyển sang lộ trình quay về điểm xuất phát ban đầu, các chặng cũ chưa đi được đánh dấu `SUPERSEDED`.
     - Khi Manager từ chối phương án RETURN và chỉ đạo tạm chờ (`Hold & Wait`): Tab 1 của Driver & Escort hiển thị biểu ngữ cảnh báo màu cam nổi bật: **"TẠM DỪNG CHỜ CHỈ ĐẠO (HOLD & WAIT)"** đi kèm nguyên văn **NOTE chỉ đạo do LM ghi**, yêu cầu tổ lái đợi tại trạm dừng an toàn và nghiêm túc làm theo ghi chú này cho đến khi có cập nhật mới.
   - **Trạng thái ngựa hiện tại**: Tóm tắt tổng thể (ví dụ: *5/5 Ngựa bình thường* hoặc *4/5 Ngựa bình thường, 1 Cần theo dõi*).
   - **Thời gian**: Thời gian xuất phát và đến nơi dự kiến (ETA).
   - **Nhân sự phụ trách hiện tại / Provider**:
     - Nếu chặng nội bộ: Hiển thị tên và số điện thoại của **Driver** và **Escort**.
     - Nếu chặng thuê ngoài: Hiển thị tên đơn vị vận chuyển (`TransportProvider`, ví dụ: *EuroTunnel Le Shuttle / Air France Cargo*).
   - **Danh mục vấn đề / Sự cố phát sinh (Active Incidents)**:
     - **Dành riêng cho Back Office & Field Staff (`LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`, `DRIVER`, `ESCORT`)**:
       - Nếu có sự cố đang xử lý (`status = REPORTED` hoặc `PENDING` - hiển thị UI: Đang xử lý / In Progress), hệ thống hiển thị khối cảnh báo màu đỏ/cam nổi bật với các phân loại (`incident_category`): Ngựa bệnh (`HORSE_HEALTH`), Lở đường/kẹt xe/thay đổi tuyến (`ROUTE_CHANGE`), Hư xe/tai nạn (`VEHICLE`), hoặc cả hai (`BOTH`). Nhấn vào dòng sự cố để mở chi tiết báo cáo tại Flow 4.
       - Nếu không có sự cố: Khối hiển thị nhãn xanh: *"Hành trình an toàn, không có sự cố ghi nhận."*
     - **Quy tắc bảo mật đối với Khách hàng (`CUSTOMER`)**:
       - Khối Active Incidents nội bộ này **không hiển thị** cho Khách hàng. Khách hàng chỉ nhận thông báo đã làm sạch khi sự cố từ `HIGH` trở lên và **bấm vào thông báo để xem chi tiết sự cố** (chỉ đọc, ẩn chi phí, nút hành động, số điện thoại; Flow 4 IN8). Khách hàng chỉ nhìn thấy trạng thái hành trình công khai được làm sạch (ví dụ: *"Đang di chuyển"* hoặc *"Đang tạm dừng tại trạm dừng nghỉ theo quy chuẩn"*), đảm bảo tính an tâm cho khách hàng.
4. **Người dùng chuyển sang Tab 2: Track đường đi (Route Leg Tracking)**:
   - Hệ thống hiển thị danh sách tất cả các chặng trong lộ trình
     - Chặng đã hoàn thành: Đánh dấu màu xám nhạt.
     - **Chặng hiện tại**: Đánh dấu viền và tiêu đề **màu xanh dương nổi bật** (Blue accent), có nhãn "Đang di chuyển"
     - Chặng sắp tới: Biểu tượng chờ, màu vàng


---

### Alternative Flows

#### ALT-01: Chuyển sang Tab 3 - Track sức khỏe (Horse Health Tracking)
1. Người dùng bấm chọn **Tab 3: Track sức khỏe**.
2. Hệ thống chuyển sang màn hình Accordion danh sách cá thể ngựa với tiêu đề đổi màu sắc theo trạng thái sức khỏe (Chi tiết xử lý tại **UC-67**).

#### ALT-02: Chuyển sang Tab 4 - Real-time GPS Track (Chỉ Desktop)
1. Người dùng Back Office hoặc Customer trên Desktop bấm chọn **Tab 4: Real-time GPS Track**.
2. Hệ thống tải bản đồ số thời gian thực hiển thị vị trí xe chở ngựa, lộ trình đã đi và điểm dừng tiếp theo (Chi tiết xử lý tại **UC-66**).

#### ALT-03: Chuyến vận chuyển sử dụng đơn vị thuê ngoài (Outsourced Leg)
1. Tại chặng do đối tác vận chuyển (`TransportProvider` đường hàng không/phà biển), chặng không có Driver/Escort nội bộ.
2. Tab 1 và Tab 2 tự động hiển thị tên Provider, số hiệu chuyến (Flight No / Ferry Booking Reference) và trạng thái tiếp nhận từ nhà vận chuyển.

---

### Exception Flows

#### EXC-01: Mất kết nối mạng khi tải tiến độ hành trình
1. Thiết bị di động của Driver/Escort đi vào khu vực mất sóng di động hoặc chập chờn.
2. Hệ thống hiển thị dữ liệu lưu trong bộ nhớ đệm cục bộ (Cache) kèm thanh cảnh báo màu vàng: *"Đang hiển thị dữ liệu đã lưu lúc [HH:mm]. Đang tự động kết nối lại khi có mạng..."*
3. Khi có mạng trở lại, hệ thống tự động đồng bộ và làm mới dữ liệu.

#### EXC-02: Không tìm thấy chuyến vận chuyển hoặc không có quyền truy cập
1. Người dùng cố tình truy cập ID chuyến vận chuyển không thuộc quyền quản lý của mình.
2. Hệ thống từ chối truy cập và trả về thông báo lỗi: `403 FORBIDDEN` hoặc `404 TRANSPORT_NOT_FOUND`.

---

## Acceptance Criteria

### AC-001: Phân tách giao diện Desktop (4 Tab) và Mobile-first (3 Tab)
- **Given**: Người dùng đăng nhập hệ thống.
- **When**:
  - Nếu là Back Office (`LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`) hoặc `CUSTOMER` trên máy tính: Màn hình hiển thị đầy đủ 4 tab: Tab 1 Tổng quan, Tab 2 Track đường đi, Tab 3 Track sức khỏe, Tab 4 Real-time GPS Track.
  - Nếu là `DRIVER` hoặc `ESCORT` trên thiết bị di động: Màn hình hiển thị tối ưu 3 tab (Tab 1, Tab 2, Tab 3); tuyệt đối không tải Tab 4 Real-time GPS Map để tiết kiệm dữ liệu di động và an toàn.
- **Then**: Giao diện đáp ứng chính xác theo thiết bị và vai trò người dùng.

### AC-002: Hiển thị đầy đủ thông tin Tab 1 - Overview & Bảo mật Thông tin Sự cố
- **Given**: Chuyến vận chuyển đang di chuyển ở chặng 2 và có sự cố kỹ thuật/sức khỏe đang diễn ra.
- **When**: Người dùng mở Tab 1 (Overview).
- **Then**:
  - Đối với Back Office và Driver/Escort: Hệ thống hiển thị chính xác tên chặng, trạng thái đàn ngựa, nhân sự phụ trách, và khối cảnh báo Active Incidents với đầy đủ chi tiết phân loại và mức độ nghiêm trọng.
  - Đối với Driver/Escort khi bị LM từ chối RETURN: Tab 1 hiển thị banner cảnh báo **Hold & Wait** kèm nguyên văn chỉ đạo trong **LM Note**.
  - Đối với Khách hàng (`CUSTOMER`): Khối cảnh báo sự cố nội bộ không hiển thị trên màn theo dõi; chỉ hiển thị tiến độ hành trình và ETA chung. Nếu sự cố từ `HIGH` trở lên, Khách hàng nhận thông báo và xem chi tiết từ thông báo đó.

### AC-003: Accordion chặng hiện tại có màu xanh nổi bật và cập nhật theo thời gian thực
- **Given**: Người dùng mở Tab 2 (Track đường đi).
- **When**: Xem danh sách các chặng vận chuyển.
- **Then**: Chặng đang chạy (`Active Leg`) có viền/tiêu đề màu xanh dương nổi bật; trạng thái chặng (`RoutePlanRoute.status`) hiển thị chuẩn xác theo tiến độ di chuyển và các mốc bàn giao thực tế, bao gồm thông tin Driver phụ trách, thời gian dự kiến và thực tế.

### AC-004: Xác định tiến độ chặng động qua GPS và Handover
- **Given**: Chuyến xe đang di chuyển trên đường.
- **When**: Tọa độ GPS được cập nhật định kỳ mỗi 15s hoặc mốc HandoverRecord hoàn thành.
- **Then**: Hệ thống tự động nhận diện chặng đang chạy, chặng sắp tới và chặng đã qua mà không cần truy vấn bảng lịch sử log chặng riêng, đảm bảo hiển thị đúng trạng thái thời gian thực.

---

## References

### TDDs
- TDD-004: Kiến trúc Giám sát Hành trình & Nhật ký Vận chuyển Thực tế
- TDD-005: Ứng dụng di động tối ưu thao tác cho Driver & Escort

### Rules
- **BR-004**: Quy định nền tảng Web đáp ứng (Responsive Web App).
- **BR-033**: Giới hạn thời gian lái xe tối đa 24 giờ và dừng nghỉ 45 phút sau mỗi 4.5 giờ.
- **BR-035**: Giám sát nhật ký hành trình và cập nhật tọa độ có gắn thẻ thời gian.

### Dependencies
- **UC-64 & UC-67**: Ghi và xem nhật ký sức khỏe ngựa (nguồn dữ liệu cho Tab 3).
- **UC-66**: Theo dõi vị trí thực tế (nguồn dữ liệu cho Tab 4).

---

## Non-Functional

- **Usability**: Giao diện di động hiển thị thông tin dạng thẻ to, cỡ chữ tối thiểu 16px, độ tương phản cao, dễ đọc dưới ánh sáng mặt trời ngoài trời.
- **Performance**: Thời gian tải dữ liệu các tab dưới 1 giây qua kết nối mạng di động 4G.
- **Resilience**: Tự động lưu cache trạng thái gần nhất để phòng trường hợp ngắt kết nối mạng tại các cung đường đèo núi hoặc vùng biên giới.
