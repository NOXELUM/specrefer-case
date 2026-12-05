---
id: UC-66
links:
  depends_on:
    - ref: API-F4-THEO-DOI-VI-TRI-GPS
      why: "API GP1–GP3: bản đồ và gửi vị trí"
    - ref: BR-045
      why: "Geofence 500m tự ghi nhận đến đích"
    - ref: BR-046
      why: "Không lưu dữ liệu GPS, trạng thái chặng"
    - ref: BR-081
      why: "Địa điểm tọa độ null không tham gia geofence"
    - ref: BR-033
      why: "Giám sát giờ lái liên tục"
    - ref: BR-035
      why: "Nhật ký hành trình gắn tọa độ thời gian"
    - ref: BR-004
      why: "Web đáp ứng, không có app native"
  related:
    - ref: UC-48
      why: "Vị trí thời gian thực trên lộ trình"
    - ref: UC-63
      why: "Tab 4 hiển thị vị trí thời gian thực"
---
# UC-66: Theo dõi vị trí thực tế (Real-Time Location Tracking)

## Metadata

- **Story**: 
  - Là **Fleet & Route Coordinator**, **Logistics Manager**, hoặc **Customer**, tôi muốn xem vị trí thực tế của xe chở ngựa trên bản đồ số thời gian thực (Tab 4 - Real-time GPS Track) trên màn hình máy tính (Desktop), để nắm bắt chính xác xe đang ở đâu, tốc độ di chuyển và thời gian dự kiến đến điểm dừng/đích tiếp theo (ETA).
  - Là **Driver** (`DRIVER`), tôi muốn hệ thống tự động chia sẻ vị trí GPS an toàn từ trình duyệt web trên điện thoại di động khi đang chạy xe (không đòi hỏi lắp đặt cảm biến IoT phần cứng phức tạp) để trung tâm theo dõi mà không phải gọi điện hỏi đường liên tục.
- **Context**: 
  - Vận chuyển ngựa đua đòi hỏi kiểm soát chặt chẽ vị trí phương tiện để đảm bảo an toàn và tuân thủ các quy định về thời gian di chuyển/nghỉ ngơi (BR-033).
  - **Phương án Kỹ thuật Tối ưu Chi phí**: Hệ thống **không sử dụng thiết bị cảm biến phần cứng IoT rời** (nhằm giảm thiểu chi phí đầu tư và tương thích linh hoạt với nhiều xe/nhà xe khác nhau). Thay vào đó, hệ thống sử dụng cơ chế chia sẻ vị trí trực tiếp từ trình duyệt Web Responsive trên điện thoại của Tài xế (`HTML5 Geolocation API` - `navigator.geolocation.watchPosition`).
  - **Quy tắc Phân quyền Giao diện (Platform Display Rule)**:
    - **Tab 4: Real-time GPS Track (Bản đồ số thời gian thực)**: **CHỈ HIỂN THỊ TRÊN GIAO DIỆN DESKTOP** cho Back Office (`LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`) và `CUSTOMER` trên Web Portal.
    - **Giao diện di động của Driver và Escort**: **HOÀN TOÀN KHÔNG HIỂN THỊ TAB BẢN ĐỒ NÀY** 
  - Trên màn hình Desktop, bản đồ hiển thị trực quan: Vệt đường đi quy hoạch (`Planned Route`), Điểm đánh dấu xe chở ngựa (`Horse Truck Marker`) có hiệu ứng nhấp nháy, các segment đường đi đã xây dựng tứ trước.
- **Sprint**: 3
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391 (Mapbox / Leaflet Integration)
  - Backend: <MEMBER_2> (WebSocket Location Stream)
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Tài xế (`DRIVER`) đã đăng nhập ứng dụng trên điện thoại di động, đã cấp quyền "Luôn cho phép vị trí" cho trình duyệt web, và chuyến xe đang diễn ra (`Transport` có `status = IN_TRANSIT`).
2. Người theo dõi (`Back Office` hoặc `Customer`) đã đăng nhập hệ thống trên giao diện Desktop.
3. Kế hoạch lộ trình (`RoutePlan`) đã xác định tọa độ các trạm dừng và tuyến đường chuẩn.

### Trigger

- **Phía Driver**: Driver nhấn nút **[Chia sẻ vị trí]** trên giao diện di động khi bắt đầu chuyến xe. Driver của chặng vừa nhận bàn giao cũng phải bật, xem ALT-03.
- **Phía Back Office / Customer**: Người dùng chọn **Tab 4: Real-time GPS Track** trên màn hình **View Ongoing Transport** (UC-63) trên máy tính.

---

## Flow

### Main Flow: Theo dõi vị trí xe thời gian thực trên bản đồ số Desktop

1. **Phía Tài xế (Nguồn phát tọa độ ngầm)**:
   - Khi tài xế nhấn nút **[Chia sẻ vị trí]** trên giao diện điện thoại di động, trình duyệt kích hoạt hàm `navigator.geolocation.watchPosition` chạy ngầm.
   - **Chu kỳ gửi tọa độ:** Định kỳ **15 giây / lần** (15s interval), Frontend gửi bản tin định vị lên endpoint `POST /api/v1/transports/{id}/tracking/location` gồm: `latitude`, `longitude`, `transport_id`, `route_plan_route_id`.
   - **Kích hoạt thủ tục quan trọng phía Backend (500m Geofence Auto-Arrival, BR-045):**
     - Backend tiếp nhận `latitude` và `longitude` thời gian thực và lưu đệm trên In-memory / Redis cache.
     - **Tự động nhận diện Đến đích / Hoàn tất chặng (500m Geofence):** Khi tọa độ GPS gửi về nằm trong bán kính **500 mét** so với điểm đến của chặng hoặc điểm đến cuối cùng của chuyến đi liên tiếp trong 2 chu kỳ pings ($\ge 30$s), Backend tự động ghi nhận sự kiện đến đích (`Destination Arrival`), kích hoạt chuyển trạng thái chặng (`RoutePlanRoute.status = COMPLETED`), sẵn sàng mở biên bản bàn giao và ghi nhận `actual_end_at` (BR-045).
   - **Chính sách Không lưu dữ liệu GPS (BR-046):** Hệ thống **tuyệt đối không lưu các data GPS** (không lưu bảng breadcrumbs hay log tọa độ thô vào CSDL quan hệ); dữ liệu tọa độ chỉ được truyền phát (stream) thời gian thực qua WebSocket/SSE hoặc Redis pub/sub.
   - Nếu tài xế tắt màn hình hoặc chuyển tab, ứng dụng sử dụng cơ chế Web Worker / Service Worker để duy trì việc truyền tọa độ.
2. **Phía Người theo dõi (Back Office & Customer trên Desktop)**:
   - Người dùng mở màn hình **View Ongoing Transport** (UC-63) trên máy tính.
   - Người dùng bấm chọn **Tab 4: Real-time GPS Track**.
3. Hệ thống tải thành phần Bản đồ số tương tác (Interactive Map):
   - **Vẽ lộ trình chuẩn (Planned Route)**: Hiển thị đường kẻ liền màu xanh dương nối từ điểm khởi hành qua các trạm dừng đến điểm đích.
   - **Đánh dấu vị trí hiện tại của xe (Truck Marker)**: 
     - Biểu tượng xe tải chuyên dụng có mũi tên xoay theo hướng di chuyển (`heading`).
     - Hiệu ứng sóng nhấp nháy (Pulsing Radar Wave) màu xanh lá cây thể hiện tín hiệu GPS đang trực tiếp (`Live Signal`).
   - **Vệt đường di chuyển**: Hiển thị vị trí trực tiếp theo luồng stream tọa độ.
4. **Hiển thị Bảng điều khiển thông số nổi (Floating HUD Card)** ở góc bản đồ:
   - **Khoảng cách còn lại (Distance Remaining)**: Số km còn lại đến điểm dừng tiếp theo (ví dụ: *45.2 km*) và đến đích cuối cùng.
   - **Thời gian dự kiến đến (Estimated Time of Arrival - ETA)**: Giờ/phút dự kiến (tính toán tự động dựa trên vận tốc thực tế và dữ liệu giao thông).
   - **Trạng thái tín hiệu GPS**: 
     - Xanh lá (`LIVE`): *Tín hiệu trực tiếp (Cập nhật < 15 giây trước)*.
     - Vàng (`DELAYED`): *Đang cập nhật (Trễ 15 – 30 giây)*.
     - Xám / Đỏ (`LOST`): *Mất tín hiệu (Trễ > 30 giây)*.
5. Người dùng có thể tương tác với bản đồ: Phóng to/thu nhỏ (Zoom in/out).

---

### Alternative Flows

#### ALT-01: Chuyến xe đi qua khu vực mất sóng di động hoặc hầm đường bộ
1. Xe di chuyển vào đường hầm Eurotunnel hoặc khu vực rừng núi không có mạng 4G/GPS.
2. Trên màn hình Desktop của Back Office:
   - Biểu tượng xe giữ nguyên ở vị trí ghi nhận cuối cùng trước khi mất tín hiệu.
   - Thẻ thông số chuyển sang trạng thái cảnh báo màu vàng: *"Tín hiệu gián đoạn lúc [HH:mm]. Đang chờ xe ra khỏi vùng khuất sóng..."*
3. Khi xe ra khỏi hầm và có tín hiệu định vị trở lại:
   - **Vẽ từ đoạn có tín hiệu (BR-046):** Bản đồ **tiếp tục vẽ cung đường từ đúng điểm bắt đầu nhận lại tín hiệu**, tuyệt đối không tự ý nội suy hay vẽ giả lập đường nối thẳng qua đoạn mất tín hiệu. Biểu tượng xe được cập nhật ngay lập tức tại tọa độ mới.

#### ALT-02: Khách hàng xem vị trí chuyến xe trên Web Portal
1. Khách hàng (`CUSTOMER`) mở màn hình xem chi tiết đơn hàng của mình trên máy tính và bấm chọn tab **"Tracking"**.
2. Bản đồ hiển thị vị trí xe và thời gian dự kiến đến, nhưng ẩn các thông tin nội bộ (như ghi chú phân công nội bộ của điều phối viên).

---

#### ALT-03: Bàn giao giữa hai Driver (chuyển chặng)
1. Hệ thống chỉ nhận vị trí của **Driver đang phụ trách chặng `IN_TRANSIT`**. Trước khi ký biên bản bàn giao, đó vẫn là Driver chặng trước, nên geofence và popup điểm cuối chặng chạy theo điện thoại của họ.
2. Ngay khi biên bản bàn giao được ký (UC-72), chặng tiếp theo thành `IN_TRANSIT` và Driver chặng tiếp theo (Driver 2) trở thành người được nhận. Vị trí từ điện thoại Driver chặng trước (Driver 1) bị bỏ qua (không lưu, không phát, không chạy geofence), nên Driver 1 **không cần tắt** chia sẻ vị trí; ứng dụng của Driver 1 tự dừng khi nhận phản hồi "bỏ qua".
3. Driver 2 nhận thông báo "You can start your segment" kèm nhắc bật vị trí. Cho tới khi Driver 2 bật chia sẻ vị trí, ứng dụng vô hiệu hóa mọi chức năng trừ xem Thông báo; khi Driver 2 chạm vào chuyến thì hiện popup chặn yêu cầu bật chia sẻ vị trí, chỉ mở khóa khi hệ thống đã nhận được vị trí đầu tiên của Driver 2.
4. Nếu Driver 2 chưa bật, Tab 4 của Back Office giữ xe ở điểm cuối của Driver 1 và chuyển sang `LOST` theo thời gian.

### Exception Flows

#### EXC-01: Tài xế từ chối cấp quyền truy cập vị trí trên trình duyệt
1. Tài xế nhấn "Chặn" (Block) khi trình duyệt yêu cầu quyền truy cập vị trí.
2. Ứng dụng di động của tài xế hiển thị cảnh báo đỏ toàn màn hình: *"Ứng dụng bắt buộc quyền truy cập vị trí GPS để thực hiện nhiệm vụ vận chuyển. Vui lòng vào Cài đặt trình duyệt để Cho phép vị trí."*
3. Hệ thống gửi thông báo cảnh báo tức thời cho Fleet & Route Coordinator: *"Tài xế [Tên] chưa bật chia sẻ định vị GPS trên chuyến [Mã chuyến]."*
4. Driver chặng nhận bàn giao vẫn bị khóa (chỉ xem được Thông báo) cho tới khi cấp quyền và bật chia sẻ vị trí.

---

## Acceptance Criteria

### AC-001: Không dùng cảm biến phần cứng IoT rời
- **Given**: Chuyến vận chuyển khởi hành.
- **When**: Hệ thống tiến hành thu thập tọa độ.
- **Then**: Toàn bộ dữ liệu vị trí GPS được thu nhận thông qua trình duyệt Web Responsive của Tài xế (`HTML5 Geolocation API`), không yêu cầu bất kỳ thiết bị IoT gắn thêm trên xe.

### AC-002: Chỉ hiển thị Tab 4 GPS Track trên giao diện Desktop
- **Given**: Người dùng truy cập màn hình View Ongoing Transport.
- **When**: 
  - Nếu là Desktop (`LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `CUSTOMER`): Tab 4 (Real-time GPS Track) hiển thị đầy đủ và tương tác mượt mà.
  - Nếu là Mobile (`DRIVER`, `ESCORT`): Tab 4 hoàn toàn bị ẩn, không tải thư viện bản đồ để tiết kiệm tài nguyên.
- **Then**: Đảm bảo an toàn tập trung cho tổ xe và tối ưu trải nghiệm người dùng theo thiết bị.

### AC-003: Hiển thị mượt mà vị trí xe, lộ trình và thẻ thông số ETA
- **Given**: Xe đang chạy trên đường cao tốc A1.
- **When**: Người điều phối mở Tab 4 trên Desktop.
- **Then**: Bản đồ hiển thị biểu tượng xe tải chở ngựa có hướng di chuyển chính xác, đường kẻ lộ trình quy hoạch, cập nhật theo chu kỳ dưới 30 giây.

### AC-004: Tự động tiếp tục hiển thị vị trí khi có sóng mạng trở lại (BR-046)
- **Given**: Xe bị mất sóng trong 10 phút.
- **When**: Có kết nối mạng trở lại.
- **Then**: Bản đồ tiếp tục hiển thị vị trí trực tiếp từ tọa độ mới nhất nhận được, tuyệt đối không tự ý nội suy giả lập đường nối thẳng qua đoạn mất tín hiệu.

### AC-005: Sau bàn giao chỉ nhận vị trí của Driver chặng hiện tại
- **Given**: Biên bản bàn giao giữa Driver 1 và Driver 2 vừa được ký, điện thoại Driver 1 vẫn đang gửi vị trí.
- **When**: Hệ thống nhận vị trí từ cả hai điện thoại.
- **Then**: Chỉ vị trí của Driver 2 được dùng để hiển thị và chạy geofence; vị trí của Driver 1 bị bỏ qua, bản đồ không nhảy giữa hai máy.

---

## References

### TDDs
- TDD-004: Kiến trúc Giám sát Hành trình & Nhật ký Vận chuyển Thực tế
- TDD-005: Ứng dụng di động tối ưu thao tác cho Driver & Escort

### Rules
- **BR-004**: Quy định Web Responsive không phát triển Native App.
- **BR-033**: Giám sát giới hạn thời gian chạy xe liên tục tối đa 24 giờ và trạm dừng nghỉ 45 phút.
- **BR-035**: Theo dõi nhật ký hành trình gắn tọa độ thời gian thực.

### Dependencies
- **UC-63**: Xem tiến độ hành trình (màn hình chứa Tab 4).

---

## Non-Functional


