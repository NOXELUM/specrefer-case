---
id: UC-70
links:
  depends_on:
    - ref: API-F4-BAO-CAO-XU-LY-SU-CO
      why: "API tiếp nhận và xem sự cố, mục 9.2"
    - ref: BR-051
      why: "Cảnh báo khẩn cấp tức thời"
    - ref: BR-065
      why: "Mức ưu tiên và thông báo cho khách hàng"
    - ref: BR-066
      why: "Chỉ đạo Hold & Wait và RETURN"
  related:
    - ref: UC-68
      why: "Báo cáo sự cố sinh cảnh báo khẩn cấp"
    - ref: UC-69
      why: "Sự cố ngựa sinh cảnh báo khẩn cấp"
---
# UC-70: Tiếp nhận cảnh báo khẩn cấp (Receive Emergency Alert Notifications)

## Metadata

- **Story**: 
  - Là Quản lý Điều hành Logistics (Logistics Manager - LM) hoặc Điều phối viên Đội xe & Lộ trình (Fleet & Route Coordinator - RC), tôi muốn tiếp nhận các thông báo cảnh báo khẩn cấp tức thời (sự cố xe hỏng, va chạm giao thông, ngựa nguy kịch, yêu cầu chi phí phát sinh khẩn cấp, yêu cầu chuyển lộ trình RETURN) trên bảng điều khiển trung tâm kèm chuông cảnh báo và biểu ngữ nổi bật, để ngay lập tức nắm bắt tình hình nguy cấp và điều hướng trực tiếp đến màn hình xử lý sự cố.
  - Là Tài xế (`Driver`) hoặc Nhân viên áp tải (Horse Escort), tôi muốn tiếp nhận kịp thời thông báo chỉ đạo khẩn cấp từ Quản lý Logistics (LM) khi phương án quay đầu RETURN không được duyệt kèm nguyên văn nội dung NOTE do LM ghi, để an tâm tạm dừng chờ đợi (Hold & Wait) và nghiêm túc làm theo hướng dẫn tại hiện trường cho đến khi có cập nhật mới.
- **Context**: UC-70 thuộc Flow 4 (Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp).
  - Vận chuyển ngựa đua đường dài xuyên biên giới đòi hỏi thời gian phản ứng khi xảy ra sự cố phải tính bằng phút. Mọi sự chậm trễ trong việc tiếp nhận thông tin sự cố hỏng điều hòa, ngựa đau bụng Colic hay tắc đường cửa khẩu đều có thể dẫn tới thiệt hại nghiêm trọng.
  - Trung tâm cảnh báo khẩn cấp hoạt động dựa trên hai thực thể cốt lõi trong DB v9: `Notification` và `AccountNotification`.
  - **Cơ chế truyền tải thời gian thực**: Sử dụng kết nối hai chiều thời gian thực (WebSocket / Server-Sent Events - SSE). Khi có sự cố mới từ UC-68, UC-69 (ở mọi mức độ) hoặc yêu cầu chi phí từ UC-60, hoặc chỉ đạo nghiệp vụ từ UC-59, hệ thống đẩy ngay thông báo xuống trình duyệt của người dùng liên quan mà không cần tải lại trang.
  - **Phân cấp ưu tiên cảnh báo theo mức độ nghiêm trọng**:
    - **Mọi mức độ, kể cả `LOW`**: đều có cảnh báo tới LM, RC, TS được phân công (quyết định 20/10). Chỉ Khách hàng bị giới hạn từ `HIGH` trở lên.
    - `priority = URGENT`: Khi sự cố ở mức `HIGH` hoặc `CRITICAL` (hỏng xe phải dừng chờ sửa chữa, ngựa nguy kịch, hỏng điều hòa thùng xe, va chạm xe nghiêm trọng), sự cố sức khỏe ngựa ở mọi mức, hoặc phân loại `BOTH`, yêu cầu thú y khẩn, hoặc đề xuất RETURN khẩn cấp từ RC. Hệ thống hiển thị Modal khẩn cấp màu đỏ chớp nháy kèm âm thanh cảnh báo (*Audible Emergency Alarm*).
    - `priority = HIGH`: Khi sự cố xe ở mức `LOW` hoặc `MEDIUM` (không thuộc nhóm `URGENT`; ví dụ tắc đường nhẹ), yêu cầu duyệt chi phí khẩn cấp (UC-60), đề xuất chuyển lộ trình BACKUP (UC-59), hoặc chỉ đạo Tạm Dừng Chờ Đợi (Hold & Wait) kèm NOTE của LM gửi cho Driver & Escort. Hiển thị Toast/Banner nổi bật màu cam góc trên màn hình trong 15 giây.
    - `priority = NORMAL`: Khi có cập nhật không khẩn (bổ sung thông tin, đóng sự cố), hoặc thông báo sự cố đã được tổ lái tự xử lý an toàn tại chỗ mà không phát sinh chi phí.
  - **Quy tắc bảo mật nội bộ — Loại trừ tuyệt đối Khách hàng (`CUSTOMER`)**:
    - Mọi thông báo về sự cố kỹ thuật, y tế và điều phối lộ trình khẩn cấp chỉ gửi đích danh tới các tài khoản điều hành nội bộ: `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, và các nhân viên tổ lái phụ trách (`DRIVER`, `ESCORT`).
    - **Tài khoản Khách hàng (`CUSTOMER`)** không nhận thông báo kỹ thuật nội bộ (chi phí, lộ trình, tạm dừng chờ, bổ sung thông tin). Riêng sự cố `HIGH` / `CRITICAL`, chủ Booking nhận **thông báo đã làm sạch** (tạo, tăng mức, đóng, hủy; không email, không nêu loại sự cố, ngựa, xe, chi phí, vị trí) theo IN8; **bấm vào thông báo thì xem được chi tiết sự cố** (chỉ đọc; ẩn chi phí, nút hành động, số điện thoại).
  - **Liên kết điều hướng hành động trực tiếp (`action_url`)**: Cảnh báo chứa đường dẫn trực tiếp giúp người quản lý nhấp chuột là chuyển ngay tới màn hình xử lý tương ứng (UC-59 điều chỉnh lộ trình, UC-61 phê duyệt chi phí).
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

1. Người dùng đã đăng nhập vào hệ thống Web App trên Desktop hoặc Mobile Web với vai trò `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, hoặc `ESCORT`.
2. Phiên làm việc (Session) đang hoạt động và kết nối WebSocket / SSE tới Notification Service đang ở trạng thái `CONNECTED`.
3. Có sự kiện khẩn cấp phát sinh: Sự cố (`IncidentReport`) ở mọi mức độ, yêu cầu chi phí (`EmergencyCostRequest`), đề xuất/chỉ đạo lộ trình khẩn cấp (`RoutePlan`), hoặc thông báo tổ lái đã tự xử lý sự cố tại chỗ.

### Trigger

Hệ thống phát sinh một bản ghi `Notification` mới với `notification_type` thuộc nhóm khẩn cấp (`INCIDENT`, `HORSE_HEALTH`, `EMERGENCY_COST`, `ROUTE`) và `priority` là `NORMAL`, `HIGH` hoặc `URGENT` (sự cố ở mọi mức độ, kể cả `LOW`, đều kích hoạt).

---

## Flow

### Main Flow: Tiếp nhận và xử lý cảnh báo khẩn cấp thời gian thực

1. Sự kiện khẩn cấp xảy ra từ hiện trường (Tài xế gửi UC-68 hoặc Escort gửi UC-69 ở mọi mức độ, hoặc yêu cầu chi phí UC-60, hoặc đề xuất đổi tuyến UC-59).
2. Backend lưu bản ghi `Notification` và sinh các bản ghi liên kết `AccountNotification` cho tài khoản Quản lý (`LOGISTICS_MANAGER`) cùng Điều phối viên (`FLEET_ROUTE_COORDINATOR`) và Chuyên viên pháp lý (`TRANSPORT_SPECIALIST`) được phân công vào kế hoạch vận chuyển của chuyến đó (thông báo kỹ thuật nội bộ không sinh cho `CUSTOMER`; riêng sự cố `HIGH` / `CRITICAL` Customer nhận thông báo đã làm sạch, IN8).
3. Notification Engine đẩy gói tin cảnh báo qua kênh WebSocket thời gian thực tới trình duyệt người dùng.
4. Giao diện Web của LM / RC nhận tín hiệu và phản ứng theo mức độ ưu tiên:
   - **Đối với cảnh báo `priority = URGENT`**:
     - Phát âm thanh cảnh báo khẩn cấp lặp lại (chuông báo động ngắn).
     - Bật cửa sổ cảnh báo khẩn cấp toàn màn hình (Emergency Modal Dialog) viền đỏ nổi bật.
     - Tăng số đếm chưa đọc trên biểu tượng Chuông thông báo (Notification Badge).
     - Hiển thị đầy đủ thông tin tóm tắt:
       - Mã sự cố: `incident_code` (ví dụ: `INC-20261018-0042`).
       - Chuyến vận chuyển liên quan: `transport_id` / Biển số xe / Tên cá thể ngựa.
       - Tóm tắt sự cố: Nội dung `title` và `message`.
       - Thời điểm phát sinh: `occurred_at`.
       - Vị trí hiện tại: Địa điểm và tọa độ GPS của xe.
   - **Đối với cảnh báo `priority = HIGH`**:
     - Hiển thị thanh thông báo Toast màu cam ở góc trên bên phải màn hình trong 15 giây hoặc đến khi người dùng thao tác.
     - Tăng số đếm chưa đọc trên biểu tượng Chuông thông báo.
   - **Đối với cảnh báo `priority = NORMAL`**:
     - Hiển thị thông báo Toast xanh nhẹ trong 5 giây, tăng số đếm chưa đọc trên biểu tượng Chuông thông báo (không phát âm thanh cảnh báo).
5. Người quản lý nhấp vào nút **"Xử Lý Ngay"** (Take Action / View Details) trên thông báo hoặc cửa sổ cảnh báo.
6. Hệ thống thực hiện:
   - Cập nhật trạng thái thông báo của tài khoản: Chuyển `AccountNotification.status = READ`, ghi nhận `read_at = now()`.
   - Giảm số lượng thông báo khẩn cấp chưa đọc trên thanh tiêu đề.
   - Tự động điều hướng trình duyệt đến địa chỉ `action_url` được gắn kèm trong thông báo (ví dụ: màn hình chi tiết sự cố tại Flow 4, màn hình quyết định lộ trình khẩn cấp UC-59, hoặc màn hình duyệt chi phí UC-61).
7. Người quản lý tiếp nhận toàn diện hồ sơ sự cố và bắt đầu thực hiện các biện pháp ứng phó.

---

### Alternative Flows

#### ALT-01: Xem danh sách cảnh báo từ Trung tâm Thông báo (Notification Center)
1. Người quản lý nhấp vào biểu tượng **Chuông thông báo** trên thanh điều hướng đầu trang.
2. Hệ thống hiển thị danh sách các thông báo phân loại theo các tab: *Tất cả*, *Khẩn cấp (Emergency)*, *Sự cố*, *Tài chính*.
3. Các thông báo có `priority = URGENT` và `HIGH` được ghim lên đầu danh sách với nhãn màu sắc nổi bật.
4. Người dùng có thể lọc theo trạng thái: *Chưa đọc (Unread)*, *Đã đọc (Read)*.
5. Khi nhấp vào từng mục thông báo, hệ thống đánh dấu đã đọc và chuyển hướng đến trang xử lý nghiệp vụ.

#### ALT-02: Đánh dấu tất cả thông báo là đã đọc
1. Tại Notification Center, người dùng nhấn nút **"Đánh dấu tất cả đã đọc"** (Mark all as read).
2. Hệ thống cập nhật hàng loạt các bản ghi `AccountNotification` của tài khoản sang `status = READ` và làm mới số đếm trên giao diện về 0.

#### ALT-03: Nhận thông báo qua Email song song
1. Đối với tất cả cảnh báo có `priority = URGENT`, hệ thống đồng thời kích hoạt gửi một Email cảnh báo khẩn cấp tới địa chỉ Email của `Logistics Manager`.
2. Tiêu đề Email định dạng chuẩn: `[EMERGENCY ALERT - PEGAXUS] [Loại sự cố] - Chuyến [Mã chuyến]`. Nội dung Email chứa bản tóm tắt sự cố và nút bấm liên kết trực tiếp vào hệ thống.

#### ALT-04: Driver và Escort nhận thông báo chỉ đạo Tạm Dừng Chờ Đợi (Hold & Wait) kèm LM Note khi LM không duyệt RETURN
1. Khi Điều phối viên (RC) gửi yêu cầu kích hoạt RETURN nhưng Logistics Manager (LM) đánh giá chưa cần quay đầu và từ chối đề xuất (`RoutePlan.status = REJECTED_BY_MANAGER`), LM bắt buộc nhập hướng dẫn chỉ đạo cụ thể vào trường **`RoutePlan.route_note`** (hiển thị trên giao diện là `LM Note / decision_note`).
2. Hệ thống phát sinh `Notification` loại `ROUTE` với `priority = URGENT` gửi tức thời qua kênh WebSocket/Push Notification tới tài khoản di động của **Driver** và **Escort** phụ trách chuyến xe:
   - Tiêu đề: `[CHỈ ĐẠO CẤP TRÊN] Tạm dừng chờ đợi và thực hiện theo hướng dẫn`
   - Nội dung: Hiển thị nguyên văn **NOTE do LM ghi** (trích xuất từ `RoutePlan.route_note`), chỉ đạo tổ lái tạm thời dừng xe an toàn tại trạm nghỉ, duy trì thông gió/cho ngựa uống nước và chờ hướng dẫn tiếp theo cho đến khi có cập nhật mới.
3. Ứng dụng di động của Driver và Escort phát âm báo, hiển thị banner cảnh báo nổi bật màu cam ở đầu màn hình (tại Tab 1 - UC-63).
4. Tổ lái bấm nút **"Đã Nhận Chỉ Đạo"** (Acknowledge) để xác nhận đã nắm rõ chỉ dẫn của LM; thao tác này chỉ đánh dấu thông báo đã đọc (không có API hay cột riêng, LM không thấy được). Biểu ngữ Hold & Wait cùng nội dung NOTE được ghim cố định trên giao diện của tổ lái cho đến khi có cập nhật mới. RC cũng nhận thông báo và có thể gửi lại đề xuất RETURN mới (RoutePlan RETURN bị từ chối ở trạng thái cuối, không sửa lại được).

#### ALT-05: LM và RC nhận thông báo khi tổ lái tự giải quyết sự cố tại hiện trường không phát sinh chi phí
1. Khi Driver (UC-68) hoặc Escort (UC-69) tự khắc phục an toàn sự cố tại chỗ mà không làm phát sinh thêm chi phí (`emergency_settlement_required = false`), tổ lái nhấn nút **"Đã Tự Xử Lý Xong"**.
2. Hệ thống tạo bản ghi `Notification` loại `INCIDENT` với `priority = NORMAL`:
   - Tiêu đề: `[CẬP NHẬT SỰ CỐ] Sự cố [incident_code] đã được tổ lái tự xử lý tại chỗ`
   - Nội dung: `Sự cố [incident_code] trên chuyến [transport_code] đã được tổ lái tự xử lý an toàn tại chỗ mà không phát sinh thêm chi phí. Trạng thái sự cố đã chuyển sang RESOLVED.`
3. Notification Engine đẩy thông báo tức thời tới màn hình của `Logistics Manager` và `Fleet & Route Coordinator`, tự động cập nhật thẻ sự cố trên Dashboard mà không cần LM phải thao tác phê duyệt đóng sự cố thủ công.

---

### Exception Flows

#### EXC-01: Mất kết nối WebSocket thời gian thực (Connection Dropped)
1. Kết nối WebSocket giữa trình duyệt và server bị gián đoạn do sự cố mạng nội bộ hoặc tải trang.
2. Trình duyệt hiển thị biểu tượng cảnh báo kết nối vàng ở góc dưới: *"Mất kết nối thời gian thực. Đang tự động kết nối lại..."*
3. Hệ thống kích hoạt cơ chế tự động kết nối lại định kỳ (Exponential Backoff: 2s, 4s, 8s...).
4. Đồng thời, hệ thống tự động kích hoạt cơ chế Fallback Polling (gọi API kiểm tra thông báo mới định kỳ mỗi 15 giây/lần) cho đến khi WebSocket kết nối trở lại bình thường.

#### EXC-02: Trình duyệt chặn quyền phát âm thanh tự động (Autoplay Policy Blocked)
1. Trình duyệt web của người dùng chặn phát âm thanh tự động khi chưa có tương tác nhấp chuột từ người dùng.
2. Hệ thống hiển thị biểu ngữ nhắc nhở trên giao diện: *"Vui lòng nhấp vào đây để bật âm thanh cảnh báo khẩn cấp cho phiên làm việc."*
3. Cảnh báo hình ảnh (viền đỏ nhấp nháy toàn màn hình) vẫn hoạt động bình thường để đảm bảo người dùng không bỏ sót cảnh báo.

---

## Acceptance Criteria

### AC-001: Nhận thông báo khẩn cấp tức thời qua WebSocket khi có sự cố URGENT
- **Given**: Logistics Manager đang mở màn hình Web Dashboard trên máy tính.
- **When**: Escort gửi báo cáo sự cố ngựa nguy kịch (UC-69) với `severity = CRITICAL`.
- **Then**:
  - Trình duyệt hiển thị cửa sổ Modal cảnh báo khẩn cấp màu đỏ trong vòng dưới 1 giây.
  - Âm thanh cảnh báo khẩn cấp được kích hoạt.
  - Bản ghi `AccountNotification` được tạo với trạng thái ban đầu là `PENDING`.

### AC-002: Điều hướng chính xác qua Action URL khi nhấp vào cảnh báo
- **Given**: Cửa sổ cảnh báo khẩn cấp về sự cố xe đang hiển thị trên màn hình của Điều phối viên.
- **When**: Điều phối viên nhấn nút "Xử Lý Ngay".
- **Then**:
  - Bản ghi `AccountNotification.status` chuyển sang `READ`, lưu `read_at = now()`.
  - Hệ thống điều hướng ngay tới trang chi tiết sự cố theo đúng `action_url`.

### AC-003: Phân loại đúng đối tượng nhận thông báo theo vai trò và giới hạn thông báo của Khách hàng (CUSTOMER)
- **Given**: Sự cố vận hành xe phát sinh trên một chuyến vận chuyển với mức độ nghiêm trọng bất kỳ (`LOW` đến `CRITICAL`).
- **When**: Hệ thống phát thông báo cảnh báo.
- **Then**:
  - Thông báo cảnh báo nội bộ chỉ gửi đích danh tới tài khoản của `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST` được phân công (và tổ lái liên quan).
  - Tài khoản `CUSTOMER` không nhận thông báo kỹ thuật nội bộ; chỉ nhận thông báo đã làm sạch khi sự cố từ `HIGH` trở lên và bấm vào xem được chi tiết, ẩn chi phí / nút hành động / SĐT (IN8, IN8).

### AC-004: Sự cố mức độ LOW vẫn báo cho LM, RC, TS được phân công
- **Given**: Tài xế hoặc Escort gửi báo cáo sự cố với mức độ `severity = LOW`.
- **When**: Báo cáo được gửi thành công.
- **Then**: Hệ thống vẫn sinh `Notification` gửi tới LM, RC và TS được phân công; Customer không nhận vì chưa tới mức `HIGH`.

### AC-005: Driver và Escort nhận thông báo Hold & Wait kèm LM Note khi LM không duyệt RETURN
- **Given**: Điều phối viên gửi đề xuất kích hoạt tuyến RETURN cho chuyến xe.
- **When**: Logistics Manager không duyệt RETURN (`RoutePlan.status = REJECTED_BY_MANAGER`), nhập văn bản chỉ đạo chi tiết vào `RoutePlan.route_note` (UI: LM Note / decision_note).
- **Then**:
  - Hệ thống gửi thông báo ưu tiên `URGENT` tức thời tới ứng dụng di động của Driver và Escort phụ trách chuyến xe.
  - Thông báo hiển thị nguyên văn nội dung NOTE do LM ghi, yêu cầu tổ lái tạm dừng chờ đợi và tuân thủ chỉ dẫn cho đến khi có cập nhật mới.

### AC-006: LM và RC nhận thông báo khi tổ lái tự giải quyết sự cố tại hiện trường
- **Given**: Sự cố đã được báo cáo với `emergency_settlement_required = false`.
- **When**: Driver hoặc Escort tự xử lý an toàn tại chỗ và bấm "Đã Tự Xử Lý Xong".
- **Then**:
  - Hệ thống sinh thông báo mức `NORMAL` gửi tới `LOGISTICS_MANAGER` và `FLEET_ROUTE_COORDINATOR` thông báo sự cố đã chuyển sang `RESOLVED`.
  - Không phát âm thanh báo động khẩn cấp, cập nhật trạng thái sự cố trên Dashboard điều hành.

---

## References

### TDDs
- TDD-005: Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp (Notification Subsystem)

### Rules
- **BR-051**: Quy định phát cảnh báo khẩn cấp tức thời cho ban quản lý khi ngựa hoặc phương tiện gặp sự cố nghiêm trọng.
- Quy chuẩn phương thức thông báo: Chỉ sử dụng Web Notification thời gian thực và Email (loại trừ hoàn toàn tin nhắn SMS theo `overall.md`).

### Database Mapping
- `Notification`: `notification_id`, `transport_id`, `notification_type`, `priority`, `title`, `message`, `reference_type`, `reference_id`, `action_url`, `created_at`, `expires_at`.
- `AccountNotification`: `account_id`, `notification_id`, `status` (`recipient_status.PENDING / DELIVERED / READ / FAILED`), `read_at`, `created_at`.

### Dependencies
- **Services**: Notification Engine, WebSocket Gateway, Email Notification Service, Incident Service.
- **UC-68, UC-69, UC-60**: Các nguồn sinh sự kiện cảnh báo khẩn cấp.
- **UC-59, UC-61**: Các màn hình đích tiếp nhận xử lý từ thông báo.

---

## Non-Functional
- **Latency**: Độ trễ phát thông báo từ server tới trình duyệt qua WebSocket không vượt quá 800ms.
- **Reliability**: Nếu WebSocket ngắt kết nối, cơ chế Fallback Polling phải đảm bảo nhận được thông báo trong vòng tối đa 15 giây.
- **Browser Compatibility**: Hoạt động đồng bộ trên các trình duyệt hiện đại (Chrome, Edge, Firefox, Safari).

---

## Out of Scope
- Gửi tin nhắn SMS hoặc gọi điện thoại tự động qua mạng viễn thông bên ngoài (Out of scope theo `overall.md`).
- Tích hợp thông báo qua ứng dụng di động Native (chỉ hỗ trợ Web App Responsive).
