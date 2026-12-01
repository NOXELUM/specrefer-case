# UC-50: Cập nhật trạng thái chặng (Update Leg Status)

## Metadata

- **Story**: Là **Vehicle Driver** (Tài xế xe chuyên dụng chở ngựa), tôi muốn ghi nhận trạng thái của chặng vận chuyển hiện tại (Khởi hành, Đến trạm dừng nghỉ, Rời điểm dừng, Đã thông quan, hoặc Đã giao) kèm chụp ảnh thực tế và tự động gắn tọa độ GPS ngay trên điện thoại di động thông qua giao diện nút bấm to tối giản, để trung tâm điều hành và khách hàng nắm bắt tiến độ kịp thời.
- **Context**: 
  - UC-50 là nghiệp vụ cốt lõi cập nhật tiến độ vận hành tuyến đường của Flow 4.
  - **Màn hình chính của Tài xế (Driver Mobile Home Menu)**: Thiết kế **Mobile-first**, ưu tiên tính trực quan tối đa với các **nút bấm kích thước lớn (Big Touch Buttons)**, **tuyệt đối không dùng hiệu ứng hoạt họa (Animation) phức tạp** để đảm bảo tốc độ tải nhanh, tránh giật lag và dễ bấm kể cả khi đeo găng tay hoặc ở ngoài trời.
    - Nút 1: **[Ghi nhận trạng thái chặng]** (Mở form ghi nhận của UC-50).
    - Nút 2: **[Ghi nhận giấy tờ hải quan]** (Nộp nhanh bằng chứng thông quan/Sổ ATA Carnet - UC-29a).
    - Nút 3: **[Báo cáo sự cố khẩn cấp]** (Báo cáo sự cố xe hoặc ách tắc giao thông - UC-55).
    - Nút 4: **[Thông báo]** (Xem danh sách thông báo điều phối từ quản lý).
    - Nút 5: **[Xem chặng]** (Xem tiến độ hành trình và trạng thái các chặng - UC-49).
  - Thao tác cập nhật chặng thu nhận tọa độ GPS thực tế và lưu vào lịch sử cập nhật chặng (`LegStatusHistory`), đồng thời cập nhật trạng thái của bản ghi `RoutePlanRoute`   actual_departure_at (trước khi khởi hành) và actual_arrival_at (khi bàn giao)
- **Sprint**: 3
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: HoangNT20
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391 (Mobile Web Responsive)
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Tài xế đã đăng nhập hệ thống với vai trò `VEHICLE_DRIVER` trên thiết bị di động.
2. Tài xế đã được phân công phụ trách chặng vận chuyển hiện tại (`RoutePlanRoute.driver_employee_id = Current Driver ID`).
3. Chuyến vận chuyển (`Transport`) đang ở trạng thái `IN_TRANSIT` hoặc `READY`.
4. Thiết bị di động đã cấp quyền truy cập máy ảnh (Camera) và dịch vụ định vị (Location Services) cho trình duyệt web.

### Trigger

- Tài xế mở màn hình chính di động và chạm vào nút lớn: **[Ghi nhận trạng thái chặng]**.

---

## Flow

### Main Flow: Ghi nhận trạng thái chặng trên giao diện di động

```mermaid
sequenceDiagram
    autonumber
    actor Driver as Vehicle Driver (Mobile)
    participant UI as Màn hình Cập nhật Trạng thái Chặng
    participant Browser as Browser APIs (Camera, Geolocation)
    participant Server as Backend API Gateway
    participant DB as CSDL (RoutePlanRoute, LegStatusHistory)

    Driver->>UI: Bấm nút to [Ghi nhận trạng thái chặng]
    UI->>Server: GET /api/v1/transports/current-assigned-leg
    Server-->>UI: Thông tin chặng hiện tại (Leg ID, Tên chặng, Trạng thái trước đó)
    UI-->>Driver: Hiển thị form cập nhật chặng tối giản
    
    Driver->>UI: Chọn trạng thái mới (VD: "Đến trạm dừng nghỉ Lille")
    Driver->>UI: Nhấn [Chụp ảnh hiện trường]
    UI->>Browser: Yêu cầu mở Camera
    Browser-->>Driver: Mở camera chụp ảnh
    Driver->>Browser: Chụp ảnh đồng hồ công tơ mét / biển trạm dừng
    Browser-->>UI: Trả về tệp ảnh (Tự động nén <= 5MB)
    
    UI->>Browser: navigator.geolocation.getCurrentPosition()
    Browser-->>UI: Trả về { latitude, longitude, accuracy, timestamp }
    
    Driver->>UI: Nhập ghi chú ngắn (tùy chọn) và bấm [Xác nhận ghi nhận]
    UI->>Server: POST /api/v1/legs/{legId}/status-updates (Status, Location, Photo, Note)
    Server->>DB: Lưu bản ghi LegStatusHistory & Cập nhật RoutePlanRoute
    Server-->>UI: 201 Created (Cập nhật thành công)
    Server-)BackOffice: Bắn WebSocket Event "LEG_STATUS_UPDATED"
    UI-->>Driver: Hiển thị thông báo thành công và quay lại màn hình chính
```

1. Tài xế mở điện thoại, nhìn thấy menu chính gồm 5 nút bấm lớn.
2. Tài xế chạm vào nút **[Ghi nhận trạng thái chặng]**.
3. Hệ thống điều hướng vào màn hình ghi nhận trạng thái chặng, tự động tải dữ liệu chặng hiện tại:
   - Tên chặng đang phụ trách (ví dụ: *Chặng 1: Stable Chantilly $\rightarrow$ BCP Calais*).
   - Biển số xe được phân công (`license_plate`).
   - Trạng thái gần nhất của chặng (ví dụ: *Đã khởi hành lúc 08:30*).
4. Hệ thống hiển thị biểu mẫu ghi nhận tối giản:
   - **Lựa chọn Trạng thái Chặng mới**: Danh sách các nút chọn nhanh (Radio Chips to):
     - `DEPARTED` (Khởi hành từ điểm xuất phát)
     - `ARRIVED_REST_STOP` (Đến trạm dừng nghỉ giữa chặng)
     - `DEPARTED_REST_STOP` (Tiếp tục hành trình sau khi dừng nghỉ)
     - `ARRIVED_BORDER` (Đến cửa khẩu / Trạm kiểm dịch BCP)
     - `CUSTOMS_CLEARED` (Hoàn tất thủ tục hải quan / thông quan)
     - `ARRIVED_DESTINATION` / `DELIVERED` (Đến điểm giao hàng / Kết thúc chặng)
   - **Tọa độ vị trí hiện tại**: Tự động hiển thị kinh độ, vĩ độ và độ chính xác đo được từ GPS trình duyệt.
   - **Nút chụp hình bằng chứng**: Nút camera lớn **[Chụp ảnh hiện trường]**.
   - **Ô nhập ghi chú**: Ô văn bản ngắn (ví dụ: số km đã chạy, tình trạng thời tiết/đường xá).
5. Tài xế chọn trạng thái mới phù hợp với tình hình thực tế.
6. Tài xế chạm vào nút **[Chụp ảnh hiện trường]**:
   - Trình duyệt kích hoạt máy ảnh thiết bị.
   - Tài xế chụp ảnh công tơ mét xe, biển hiệu trạm dừng, hoặc khu vực cửa khẩu.
   - Ảnh chụp được hiển thị bản xem trước (thumbnail), cho phép chụp lại nếu mờ.
7. Tài xế nhập ghi chú nhanh (nếu có, không bắt buộc) và chạm vào nút lớn **[Xác nhận ghi nhận]**.
8. Hệ thống phía client tự động nén ảnh ($\le 5\text{MB}$), đóng gói dữ liệu gồm: `leg_id`, `new_status`, `latitude`, `longitude`, `captured_at`, `photo_file`, `note`.
9. Hệ thống gửi yêu cầu lên máy chủ:
   - Lưu bản ghi mới vào lịch sử cập nhật chặng (`LegStatusHistory`).
   - Cập nhật trường trạng thái và mốc thời gian thực tế (`actual_departure_at` hoặc `actual_arrival_at`) trong bảng `RoutePlanRoute`.
   - Nếu chặng đạt trạng thái kết thúc (`DELIVERED`), hệ thống mở điều kiện kích hoạt chặng tiếp theo hoặc quy trình bàn giao cuối (UC-62).
   - Phát sự kiện thời gian thực (WebSocket / SSE) tới màn hình giám sát của Back Office (Logistics Manager, Route Coordinator).
10. Màn hình di động hiển thị thông báo thành công: *"Đã ghi nhận trạng thái chặng thành công!"* và tự động điều hướng về Màn hình chính của Tài xế.

---

### Alternative Flows

#### ALT-01: Cập nhật chặng khi thiết bị tạm thời mất sóng GPS
1. Trình duyệt không lấy được tọa độ GPS chính xác (do xe đang ở trong hầm hoặc khu vực che khuất sóng).
2. Hệ thống thông báo nhẹ: *"Không bắt được GPS chính xác. Đang sử dụng vị trí mạng hoặc mốc trạm dừng kế tiếp."*
3. Hệ thống cho phép tài xế tiếp tục gửi ghi nhận kèm ghi chú vị trí bằng chữ mà không chặn quy trình.

---

### Exception Flows

#### EXC-01: Tải tệp ảnh chụp thất bại hoặc mất mạng
1. Tài xế nhấn xác nhận nhưng thiết bị mất kết nối Internet di động.
2. Hệ thống lưu bản ghi vào hàng đợi ngoại tuyến cục bộ (`IndexedDB / LocalStorage`).
3. Màn hình hiển thị thông báo: *"Mất kết nối mạng. Bản ghi đã được lưu tạm trên máy và sẽ tự động gửi khi có sóng di động."*
4. Khi thiết bị có mạng trở lại, hệ thống chạy background worker tự động đẩy dữ liệu lên máy chủ.

#### EXC-02: Tài xế không thuộc danh sách phân công của chặng
1. Tài xế đăng nhập tài khoản khác không được phân công cho chuyến xe này.
2. Hệ thống từ chối cho phép ghi nhận và hiển thị cảnh báo: *"Bạn không được phân công phụ trách chặng vận chuyển này."*

---

## Acceptance Criteria

### AC-001: Màn hình chính di động của Tài xế chuẩn nút to và không animation
- **Given**: Tài xế mở ứng dụng trên điện thoại di động.
- **When**: Màn hình Home hiển thị.
- **Then**: Giao diện hiển thị đúng 5 nút bấm lớn trực quan: [Ghi nhận trạng thái chặng], [Ghi nhận giấy tờ hải quan], [Báo cáo sự cố khẩn cấp], [Thông báo], [Xem chặng]; không có hiệu ứng chuyển động animation phức tạp gây chậm máy.

### AC-002: Tự động bắt tọa độ GPS khi ghi nhận trạng thái
- **Given**: Tài xế mở form Ghi nhận trạng thái chặng.
- **When**: Form được hiển thị.
- **Then**: Hệ thống tự động kích hoạt `HTML5 Geolocation API` để lấy tọa độ vĩ độ và kinh độ hiện tại với độ trễ dưới 2 giây.

### AC-003: Chụp ảnh hiện trường và nén ảnh tự động
- **Given**: Tài xế bấm nút [Chụp ảnh hiện trường].
- **When**: Tài xế chụp ảnh từ camera điện thoại.
- **Then**: Ứng dụng hiển thị ảnh xem trước ngay lập tức và tự động nén kích thước tệp ảnh xuống dưới 5MB trước khi tải lên máy chủ.

### AC-004: Ghi nhận lịch sử và đồng bộ dữ liệu thời gian thực
- **Given**: Tài xế gửi thông tin trạng thái chặng thành công.
- **When**: Yêu cầu được lưu vào CSDL.
- **Then**: Bản ghi mới xuất hiện trong `LegStatusHistory`, cập nhật trạng thái `RoutePlanRoute`, và gửi thông báo cập nhật về màn hình View Ongoing Transport (UC-49) trong vòng 2 giây.

---

## References

### TDDs
- TDD-004: Kiến trúc Giám sát Hành trình & Nhật ký Vận chuyển Thực tế
- TDD-005: Ứng dụng di động tối ưu thao tác cho Driver & Escort

### Rules
- **BR-004**: Quy định Web đáp ứng (Responsive Web App).
- **BR-033**: Quy định mốc dừng nghỉ sau mỗi 4 - 4.5 giờ lái xe.
- **BR-035**: Ghi chép nhật ký hành trình kèm ảnh chụp hiện trường có gắn thẻ thời gian và định vị GPS.

### Dependencies
- **UC-49**: Xem tiến độ hành trình (hiển thị dữ liệu do UC-50 tạo ra).
- **UC-29a**: Nộp nhanh bằng chứng thông quan hải quan (nút trên menu Driver).
- **UC-55**: Báo cáo sự cố phương tiện/giao thông (nút trên menu Driver).

---

## Non-Functional

- **Usability**: Nút bấm kích thước tối thiểu $60 \times 60\text{px}$ để bấm chính xác bằng một tay hoặc khi đi găng tay bảo hộ.
- **Performance**: Thao tác ghi nhận hoàn tất trong vòng dưới 20 giây từ lúc mở màn hình đến khi gửi thành công.
- **Offline Support**: Hỗ trợ lưu trữ cục bộ tạm thời khi mất sóng viễn thông biên giới.
