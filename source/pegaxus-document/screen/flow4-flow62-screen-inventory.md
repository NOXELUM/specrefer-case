# Flow 4+62 — Danh sách Màn hình: Cập nhật Hành trình & Bàn giao Chặng

> **Nguồn:** UC-49, UC-51, UC-52, UC-53, UC-54, UC-62

---

## 1. Ongoing Transport List (Danh sách Chuyến đang vận chuyển)

> *Màn hình danh sách trên Desktop dành cho Back Office — điểm vào chính để giám sát tất cả chuyến đang chạy.*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`: Xem toàn bộ chuyến trong hệ thống.
- `FLEET_ROUTE_COORDINATOR`: Xem toàn bộ chuyến.
- `TRANSPORT_SPECIALIST`: Xem toàn bộ chuyến.

**Data cần có**
| Trường | Mô tả |
|---|---|
| `transport_code` | Mã chuyến vận chuyển |
| `booking_code` | Mã booking liên kết |
| `customer_name` | Tên khách hàng |
| `current_segment` | Tên chặng hiện tại (`RoutePlanRoute`: điểm đi → điểm đến) |
| `transport_status` | Trạng thái chuyến (`READY`, `IN_TRANSIT`, `COMPLETED`) |
| `active_incident_count` | Số sự cố đang xử lý (`status = REPORTED` hoặc `PENDING`) |
| `horse_count` | Tổng số ngựa trong chuyến |
| `departure_at` | Thời điểm xuất phát thực tế / dự kiến |

**Bộ lọc / Tìm kiếm**
- **Tìm kiếm tổng hợp (`search`)**: Theo `transport_code`, `booking_code`, hoặc `customer_name`
- **Lọc theo trạng thái (`status`)**: `READY`, `IN_TRANSIT`, `COMPLETED`
- **Lọc theo có sự cố đang active**: Checkbox "Có sự cố"
- **Sắp xếp (`sortBy`)**: Theo `departure_at` (mặc định tăng dần)
- **Phân trang chuẩn**: `pageIndex`, `pageSize` (mặc định 20), `totalItems`, `totalPages`

**Các nút bấm / Action**
- **[Xem tiến độ]** — Nhấn vào một dòng → mở màn hình **View Ongoing Transport** (UC-49)
- **Bộ lọc & Ô tìm kiếm (Filter & Search Bar)**

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Nhấn mục **"Ongoing Transports"** trên **Sidebar** (Back Office)

---

## 2. View Ongoing Transport — Tab 1: Overview (Tổng quan Chuyến đang vận chuyển)

> *Màn hình trung tâm của Flow 4. Desktop hiển thị 4 Tab; Mobile (Driver/Escort) hiển thị 3 Tab (ẩn Tab 4 GPS Map).*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`: Desktop, 4 Tab.
- `DRIVER`, `ESCORT`: Mobile-first, 3 Tab (Tab 1, 2, 3); chỉ thấy chuyến được phân công.
- `CUSTOMER`: Desktop / Mobile Web, 4 Tab; chỉ thấy chuyến thuộc Booking của mình. Không hiển thị khối active incidents trên màn theo dõi; chỉ nhận thông báo đã làm sạch khi sự cố từ `HIGH` trở lên và bấm vào xem chi tiết sự cố chỉ đọc (Flow 5 IN8).

**Data cần có — Tab 1 (Overview)**
| Trường | Mô tả |
|---|---|
| `current_segment_name` | Tên chặng hiện tại: điểm đi → điểm đến (`RoutePlanRoute`) |
| `route_plan_type` | Loại lộ trình: `PRIMARY`, `BACKUP`, `RETURN`. Khi LM kích hoạt RETURN, hiển thị badge RETURN. Khi LM không duyệt RETURN, hiển thị biểu ngữ cảnh báo **"TẠM DỪNG CHỜ CHỈ ĐẠO (HOLD & WAIT)"** kèm nguyên văn **NOTE do LM ghi** cho Driver & Escort. |
| `horse_health_summary` | Tóm tắt trạng thái đàn ngựa (vd: "5/5 Bình thường") |
| `departure_at` / `eta` | Thời gian xuất phát thực tế và thời gian đến nơi dự kiến |
| `driver_name` / `escort_name` | Nhân sự phụ trách chặng hiện tại (nếu nội bộ) |
| `driver_phone` / `escort_phone` | Số điện thoại liên hệ |
| `provider_name` | Tên đơn vị vận chuyển đối tác (nếu chặng thuê ngoài) |
| `flight_no` / `ferry_ref` | Số hiệu chuyến bay / phà (nếu có) |
| `active_incidents` | Danh sách sự cố đang xử lý: `incident_category`, tóm tắt, link chi tiết (Dành riêng cho Back Office và Driver/Escort; không hiển thị với Khách hàng, Khách hàng vào xem từ thông báo). |

**Các nút bấm / Action**
- **Tab 1 / Tab 2 / Tab 3 / Tab 4** — Chuyển đổi tab (Tab 4 ẩn trên Mobile)
- **[Xem chi tiết sự cố]** — Nhấn vào từng dòng sự cố → dẫn đến báo cáo sự cố (Flow 5)
- **[Create Handover Record]** — Hiển thị tại thẻ chặng tương ứng (chỉ `EMPLOYEE` thấy nút này) → mở màn hình **Handover Record Form** (UC-62)

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Ongoing Transports List** → nhấn vào một dòng
- Từ **Transport Details** hoặc **Transport Plan Details** → nhấn tab/nút **"Live Progress"**
- Từ **Booking Details** (Customer) → nhấn tab **"Tracking"**
- Driver/Escort (Mobile): Từ **Menu chính di động** → nhấn nút lớn **[Xem chặng]**

---

## 3. View Ongoing Transport — Tab 2: Track đường đi (Route Leg Tracking)

> *Hiển thị toàn bộ danh sách chặng (`RoutePlanRoute`) của lộ trình. Theo dõi động theo GPS & Handover (BR-046). Chặng hiện tại được highlight màu xanh dương.*

**Người được quyền truy cập**
- Toàn bộ vai trò đã truy cập được màn hình View Ongoing Transport (mục 2).

**Quy tắc Nghiệp vụ Theo dõi Chặng (Cập nhật chuẩn theo DB V9/V10 & BR-045, BR-046):**
- **Trạng thái chặng chuẩn hóa:** Toàn bộ trạng thái hiện hành của từng chặng được lưu và quản trị trực tiếp tại cột `status` của bản ghi `RoutePlanRoute` với 3 giá trị chuẩn: `PLANNED`, `IN_TRANSIT`, `COMPLETED`. Chặng đang chạy chính là chặng có `status = IN_TRANSIT`.
- **Không sử dụng bảng log lịch sử chặng (`LegStatusHistory`):** Để tối ưu hiệu năng và tránh rác CSDL, hệ thống không tạo bảng log trung gian; trạng thái và các mốc thời gian thực tế được cập nhật trực tiếp tại bản ghi `RoutePlanRoute`.
- **Thời gian thực tế:** `actual_departure_at` tính theo thời điểm hoàn thành Biên bản bàn giao xuất phát/chặng trước đó; `actual_arrival_at` tính theo GPS Geofence khi xe đến đích (fallback Biên bản bàn giao tương ứng theo BR-045).

**Data cần có — Tab 2 (Route Leg Tracking)**
| Trường | Mô tả |
|---|---|
| `sequence_no` | Số thứ tự chặng |
| `from_location` / `to_location` | Điểm đầu → điểm cuối chặng |
| `segment_status` | Trạng thái chặng lấy từ `RoutePlanRoute.status` (`PLANNED`, `IN_TRANSIT`, `COMPLETED`) |
| `driver_name` | Tài xế phụ trách chặng (hoặc tên Provider nếu chặng thuê ngoài) |
| `planned_departure_at` / `planned_arrival_at` | Thời gian dự kiến |
| `actual_departure_at` / `actual_arrival_at` | Thời gian thực tế |
| `notes` | Ghi chú chặng |

- Màu sắc: Chặng đã hoàn thành = xám nhạt; **chặng hiện tại = xanh dương nổi bật** + nhãn "Đang di chuyển"; chặng sắp tới = vàng.

**Các nút bấm / Action**
- **[Create Handover Record]** — Tại thẻ chặng tương ứng (chỉ `EMPLOYEE` thấy) → **Handover Record Form** (UC-62)

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Người dùng bấm chọn **Tab 2** từ màn hình **View Ongoing Transport**

---

## 4. [DEPRECATED] Không sử dụng bảng log lịch sử chặng (No Leg Status History Table)

> *Theo quy chuẩn BR-046: Không lưu bảng log chặng (`LegStatusHistory`), không dùng màn hình danh sách lịch sử chặng riêng. Trạng thái và mốc thời gian được lưu và cập nhật trực tiếp tại bản ghi `RoutePlanRoute`.*

---

## 5. View Ongoing Transport — Tab 3: Track sức khỏe (Horse Health Tracking)

> *Giao diện Accordion từng cá thể ngựa, tiêu đề đổi màu theo `horse_health_status`. Dùng chung cho Desktop và Mobile. UC-54.*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`, `ESCORT`, `DRIVER`: Xem đầy đủ bao gồm ghi chú nội bộ.
- `CUSTOMER`: Chỉ xem ngựa thuộc Booking của mình; không thấy ghi chú nội bộ bảo mật.

**Data cần có — Tab 3 (Accordion danh sách ngựa)**
| Trường | Mô tả |
|---|---|
| `horse_name` | Tên ngựa |
| `microchip_code` | Mã vi mạch |
| `passport_no` | Số hộ chiếu ngựa |
| `latest_health_status` | Trạng thái sức khỏe mới nhất (`NORMAL`, `OBSERVATION_REQUIRED`, `AT_RISK`, `CRITICAL`) |
| `latest_escort_name` | Escort phụ trách hiện tại |
| `latest_checked_at` | Thời gian kiểm tra gần nhất |
| `latest_location` | Tọa độ / địa điểm kiểm tra gần nhất |
| `latest_note` | Ghi chú tóm tắt gần nhất |

- Màu sắc Accordion: 🟢 `NORMAL` / 🟡 `OBSERVATION_REQUIRED` / 🟠 `AT_RISK` / 🔴 `CRITICAL`.

**Các nút bấm / Action**
- **[Xem lịch sử kiểm tra]** — Trong từng Accordion → mở **Horse Health History List** (mục 6)

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Người dùng bấm chọn **Tab 3** từ màn hình **View Ongoing Transport**

---

## 6. Horse Health History List & Detail (Lịch sử Kiểm tra Sức khỏe Ngựa)

> *Danh sách toàn bộ các lần kiểm tra sức khỏe của một cá thể ngựa trong chuyến. Click vào từng dòng xem chi tiết đầy đủ. UC-54.*

**Người được quyền truy cập**
- Toàn bộ vai trò đã truy cập được Tab 3 (mục 5).

**Data cần có**

*Danh sách dòng lịch sử:*
| Trường | Mô tả |
|---|---|
| `checked_at` | Mốc thời gian kiểm tra |
| `horse_health_log_type` | Loại kiểm tra (`PRE_TRIP_CHECK`, `ROUTINE_CHECK`, `BORDER_CHECK`, `REST_STOP_CHECK`, `INCIDENT_FOLLOWUP`, `POST_TRIP_CHECK`, `OTHER`) |
| `horse_health_status` | Trạng thái sức khỏe (`NORMAL`, `OBSERVATION_REQUIRED`, `AT_RISK`, `CRITICAL`) |
| `hydration_status` | Tình trạng mất nước (`NORMAL`, `MILD_DEHYDRATION`, `MODERATE_DEHYDRATION`, `SEVERE_DEHYDRATION`) |
| `checked_by` | Escort thực hiện kiểm tra |

*Bộ lọc trong History List:*
- Lọc theo `horse_health_log_type`
- Lọc theo `horse_health_status` (bất thường: `OBSERVATION_REQUIRED`, `AT_RISK`, `CRITICAL`)

*Chi tiết một lần kiểm tra (Row Detail — Modal/Drawer):*
| Trường | Mô tả |
|---|---|
| `horse_name`, `microchip_code` | Định danh ngựa |
| `horse_health_log_type` | Loại kiểm tra |
| `checked_at` | Thời điểm |
| `temperature_celsius` | Thân nhiệt (°C) |
| `heart_rate_bpm` | Nhịp tim (bpm) |
| `respiratory_rate_bpm` | Nhịp thở (bpm) |
| `hydration_status` | Tình trạng mất nước |
| `hydration_note` / `feeding_note` | Ghi chú nước uống / thức ăn |
| `behavior_note` | Ghi chú hành vi |
| `symptom_note` / `injury_note` | Triệu chứng / vết thương |
| `treatment_provided` / `medication_given` | Xử lý y tế tại chỗ |
| `veterinarian_required` | Có cần thú y can thiệp không |
| `gps_coordinates` | Vị trí GPS khi kiểm tra |
| `photo_urls` | Ảnh chụp hiện trường (hỗ trợ phóng to Lightbox) |

**Các nút bấm / Action**
- **[Quay lại]** — Đóng History List, quay lại Accordion Tab 3
- Row Detail là **read-only** — không có action chỉnh sửa

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Tab 3 (Track sức khỏe)** → mở Accordion một con ngựa → nhấn **[Xem lịch sử kiểm tra]**

---

## 7. View Ongoing Transport — Tab 4: Real-time GPS Track (Bản đồ GPS Thực tế)

> **Chỉ hiển thị trên Desktop. Tuyệt đối ẩn trên Mobile (Driver/Escort).** UC-53 & BR-046.
> - **Chu kỳ cập nhật:** 15s / lần từ trình duyệt của tài xế.
> - **Chính sách dữ liệu GPS:** Không lưu data GPS vào CSDL. FE gửi `latitude` và `longitude` để BE kích hoạt các thủ tục quan trọng (`trigger procedures`: geofencing, arrival/departure check, mốc actual_end_at).
> - **Khôi phục tín hiệu:** Mất tín hiệu thì khi có lại sẽ vẽ tiếp từ đoạn có tín hiệu (không nội suy giả lập).

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`: Desktop, xem đầy đủ kể cả ghi chú phân công nội bộ.
- `CUSTOMER`: Desktop / Mobile Web, xem vị trí và ETA; **ẩn** ghi chú phân công nội bộ.
- `DRIVER`, `ESCORT`: **Tab này bị ẩn hoàn toàn** trên Mobile — không tải thư viện bản đồ.

**Data cần có**
| Trường | Mô tả |
|---|---|
| `planned_route_coordinates` | Tọa độ lộ trình quy hoạch (đường liền màu xanh dương) |
| `truck_marker` | Vị trí xe hiện tại theo luồng stream (15s/lần), hướng di chuyển (`heading_degrees`), tốc độ (`speed_kmh`) |
| `distance_remaining_km` | Khoảng cách còn lại đến điểm dừng và đến đích |
| `eta` | Thời gian dự kiến đến (ETA) |
| `gps_signal_status` | Trạng thái tín hiệu GPS: `LIVE` (xanh, <15s) / `DELAYED` (vàng, >30s) / `LOST` (xám) + thời điểm cập nhật |

**Các nút bấm / Action**
- **Phóng to / Thu nhỏ (Zoom in/out)** — Tương tác bản đồ số

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Người dùng bấm chọn **Tab 4** từ màn hình **View Ongoing Transport** trên **Desktop**
- Khách hàng mở tab **"Tracking"** từ **Booking Details** trên Desktop / Mobile Web

---

## 8. Escort Mobile Home Menu (Menu chính di động của Escort)

> *Mobile-first, 5 nút bấm to tối giản. Không dùng animation chuyển động. UC-51.*

**Người được quyền truy cập**
- `ESCORT`: Thiết bị di động, chỉ thấy chuyến được phân công.

**Data cần có**
- Tên Escort đăng nhập, tên chuyến đang phụ trách, chặng hiện tại (`RoutePlanRoute`).

**Các nút bấm / Action**
- **[Ghi nhận trạng thái ngựa]** — Mở màn hình **Horse Health Log Form** (UC-51, mục 9)
- **[Ghi nhận giấy tờ kiểm dịch]** — Mở form nộp chứng từ kiểm dịch BCP (UC-28a)
- **[Báo cáo sự cố khẩn cấp]** — Mở form Báo cáo sự cố (UC-56)
- **[Thông báo]** — Xem tin nhắn chỉ đạo từ Transport Specialist / Quản lý
- **[Xem chặng]** — Mở màn hình **View Ongoing Transport** (UC-49) chế độ Mobile

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Escort mở ứng dụng trên điện thoại di động (màn hình mặc định sau đăng nhập với vai trò `ESCORT`)

---

### Driver nhận bàn giao: khóa tới khi bật vị trí (UC-53 ALT-03, UC-62)
- Khi Driver là người phụ trách chặng `IN_TRANSIT` mà chưa chia sẻ vị trí (kể cả Driver vừa nhận bàn giao): Menu chính di động **vô hiệu hóa mọi nút trừ [Thông báo]**.
- Khi Driver chạm vào chuyến (thẻ chuyến hoặc link từ thông báo "You can start your segment") hiện **popup chặn, không đóng được**: nút **[Bật chia sẻ vị trí]**. Chỉ mở khóa khi hệ thống đã nhận vị trí đầu tiên. Bị từ chối quyền thì cảnh báo đỏ và báo RC.
- Driver chặng trước **không cần tắt** chia sẻ vị trí: hệ thống bỏ qua vị trí của họ và ứng dụng tự dừng gửi.

## 9. Horse Health Log Form (Form Ghi nhận Nhật ký Sức khỏe Ngựa)

> *Mobile-first, tối ưu thao tác một tay. Nút bấm to. Không animation. UC-51.*

**Người được quyền truy cập**
- `ESCORT`: Thiết bị di động, phụ trách chuyến đang `IN_TRANSIT` hoặc `READY`.

**Data cần có**

*Danh sách ngựa (chọn ngựa cần ghi):*
- `horse_name`, `microchip_code`, `latest_health_status` (badge màu sắc)

*Biểu mẫu ghi nhận sức khỏe:*
| Trường | Bắt buộc | Mô tả |
|---|---|---|
| `horse_id` | ✅ | Con ngựa được kiểm tra (chọn từ danh sách) |
| `horse_health_log_type` | ✅ | Loại kiểm tra: `PRE_TRIP_CHECK`, `ROUTINE_CHECK`, `BORDER_CHECK`, `REST_STOP_CHECK`, `INCIDENT_FOLLOWUP`, `POST_TRIP_CHECK`, `OTHER` |
| `horse_health_status` | ✅ | Trạng thái tổng quát — chọn nhanh qua thẻ màu: `NORMAL`, `OBSERVATION_REQUIRED`, `AT_RISK`, `CRITICAL` |
| `hydration_status` | ✅ | Tình trạng mất nước: `NORMAL`, `MILD_DEHYDRATION`, `MODERATE_DEHYDRATION`, `SEVERE_DEHYDRATION` |
| `temperature_celsius` | ❌ | Thân nhiệt (Numeric keypad, °C) |
| `heart_rate_bpm` | ❌ | Nhịp tim (Numeric keypad, bpm) |
| `respiratory_rate_bpm` | ❌ | Nhịp thở (Numeric keypad, bpm) |
| `behavior_note` | ❌ | Ghi chú hành vi |
| `feeding_note` / `hydration_note` | ❌ | Ghi chú ăn / uống |
| `symptom_note` / `injury_note` | ❌ | Triệu chứng / vết thương |
| `veterinarian_required` | ❌ | Toggle: Cần bác sĩ thú y can thiệp |
| `veterinarian_note` | ❌ | Hướng xử lý thú y (nếu bật Toggle) |

**Các nút bấm / Action**
- **[Chụp ảnh ngựa]** (Nút Camera lớn) — Mở màn hình **Photo Capture & Condition Note** (UC-52, mục 10)
- **[Đánh dấu tất cả bình thường]** *(Mark All Normal)* — Batch check nếu toàn đàn khỏe (ALT-01 UC-51)
- **[Chuyển sang Báo cáo Sự Cố Y Tế Khẩn Cấp]** — Chỉ hiện khi `horse_health_status = CRITICAL` → UC-56
- **[Lưu nhật ký sức khỏe]** (Nút to, nổi bật) — Lưu bản ghi, tự động lấy GPS, đồng bộ API
- **[Kiểm tra tiếp ngựa khác]** / **[Quay lại màn hình chính]** — Sau khi lưu thành công

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Escort Mobile Home Menu** → nhấn nút **[Ghi nhận trạng thái ngựa]**

---

## 10. Photo Capture & Condition Note (Chụp ảnh & Ghi chú Tình trạng Ngựa)

> *Sub-screen tích hợp với Horse Health Log Form. Mobile-first. UC-52.*

**Người được quyền truy cập**
- `ESCORT`: Thiết bị di động, đang trong luồng ghi nhật ký sức khỏe (UC-51) hoặc bổ sung ảnh vào bản ghi đã lưu.

**Data cần có**
- `horse_name`, `microchip_code` (ngữ cảnh con ngựa đang ghi)
- Thumbnail xem trước ảnh đã chụp (tối đa 5 ảnh mỗi lần kiểm tra)
- `latitude`, `longitude`, `captured_at` (Geotag tự động từ trình duyệt)

**Các nút bấm / Action**
- **[Chụp ảnh mới]** — Mở Camera trực tiếp
- **[Chọn từ thư viện]** — Chọn ảnh đã có trong máy
- **[Xóa / Chụp lại]** — Xóa ảnh preview nếu bị rung mờ
- Ô nhập **Mô tả chi tiết tình trạng** — Ghi chú mô tả ảnh (vd: vết xước, vị trí)
- **[Thêm ảnh tiếp]** — Thêm ảnh thứ 2, 3... (tối đa 5 ảnh)
- **[Lưu ảnh & Ghi chú]** — Upload ảnh lên cloud, gắn `photo_url` vào `HorseHealthLog`
- **[Bổ sung ảnh / Ghi chú hiện trường]** — Thêm ảnh vào bản ghi đã lưu trước đó (UC-52 ALT-01)

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Horse Health Log Form** → nhấn **[Chụp ảnh ngựa]**
- Từ **Horse Health History List** → chọn một bản ghi đã lưu → nhấn **[Bổ sung ảnh / Ghi chú hiện trường]**

---

## 11. Handover Record List (Danh sách Biên bản Bàn giao Chặng)

> *Tab "Handover Records" trong Transport Plan Details / Transport Details. UC-62.*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`: Xem và tạo biên bản bàn giao cho bất kỳ chuyến nào.
- `TRANSPORT_SPECIALIST`: Xem.
- `DRIVER`, `ESCORT`: Xem mốc bàn giao của chuyến được phân công (từ Tab 2 UC-49).

**Data cần có**
| Trường | Mô tả |
|---|---|
| `handover_code` | Mã biên bản (`HO-YYYYMMDD-XXXX`) |
| `sequence_no` | Số thứ tự mốc bàn giao |
| `handover_type` | Loại bàn giao (`PICKUP`, `TRANSFER`, `BORDER_HANDOVER`, `CARRIER_HANDOVER`, `DELIVERY`, `OTHER`) |
| `from_party_name` | Bên giao (tên Customer hoặc tên Employee) |
| `to_party_name` | Bên nhận |
| `location_name` | Địa điểm bàn giao |
| `status` | Trạng thái (`PLANNED`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED`) |
| `planned_handover_at` | Thời điểm bàn giao dự kiến |
| `actual_handover_at` | Thời điểm bàn giao thực tế (nếu đã hoàn tất) |

**Bộ lọc / Tìm kiếm**
- Lọc theo `handover_type`
- Lọc theo `status`

**Các nút bấm / Action**
- **[+ Create Handover Record]** — Chỉ `EMPLOYEE` (LM, Coordinator, Driver, Escort) → mở **Handover Record Form** (mục 12)
- **[Xem chi tiết]** — Nhấn vào một dòng → mở **Handover Record Detail** (mục 13)

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Transport Plan Details** hoặc **Transport Details** → nhấn tab **"Handover Records"**
- Từ **Tab 2 (Track đường đi)** → thẻ chặng → nhấn **[Create Handover Record]** / **[Xem biên bản bàn giao]**

---

## 12. Handover Record Form (Form Tạo / Xử lý Biên bản Bàn giao Chặng)

> *Màn hình chính của UC-62. Mobile-first cho Driver/Escort tại hiện trường; Desktop cho LM/Coordinator.*

**Người được quyền truy cập**
- `DRIVER`, `ESCORT` (Mobile): Người chủ động mở phải là `EMPLOYEE` — có thể là bên giao hoặc bên nhận.
- `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR` (Desktop): Tạo và xử lý từ giao diện quản lý.
- `CUSTOMER`: **Không có** nút và không được quyền tạo — chỉ phối hợp đối soát và ký chữ ký.

**Data cần có**

*Thông tin khởi tạo (phần lớn tự động lấy từ hệ thống):*
| Trường | Bắt buộc | Mô tả |
|---|---|---|
| `handover_code` | ✅ (tự sinh) | Mã biên bản duy nhất `HO-YYYYMMDD-XXXX` (BR-016) |
| `sequence_no` | ✅ (tự sinh) | Thứ tự mốc bàn giao trong chuyến |
| `handover_type` | ✅ | Loại bàn giao: `PICKUP`, `TRANSFER`, `BORDER_HANDOVER`, `CARRIER_HANDOVER`, `DELIVERY`, `OTHER` |
| `from_route_plan_route_id` | ✅* | Chặng vừa kết thúc (`null` nếu là `PICKUP`) |
| `to_route_plan_route_id` | ✅* | Chặng tiếp theo (`null` nếu là `DELIVERY`) |
| `location_name`, `address`, `country` | ✅ | Địa điểm bàn giao |
| `planned_handover_at` | ✅ | Thời điểm bàn giao dự kiến |

*Thông tin các bên tham gia (tự động điền, cho phép chỉnh sửa snapshot — hỗ trợ PROVIDER theo BR-047):*
| Trường | Mô tả |
|---|---|
| `from_type` | `CUSTOMER`, `EMPLOYEE`, hoặc `PROVIDER` |
| `from_party_name` / `from_contact_name` / `from_contact_phone` | Snapshot thông tin bên giao |
| `to_type` | `CUSTOMER`, `EMPLOYEE`, hoặc `PROVIDER` |
| `to_party_name` / `to_contact_name` / `to_contact_phone` | Snapshot thông tin bên nhận |

*Nội dung kiểm đếm và ghi nhận (nhập tay tại hiện trường):*
| Trường | Bắt buộc | Mô tả |
|---|---|---|
| `horse_condition_note` | ✅ | Ghi chú tình trạng thực tế của ngựa |
| `document_handover_note` | ✅ | Danh mục chứng từ giấy tờ bàn giao |
| `equipment_handover_note` | ✅ | Danh mục trang thiết bị bàn giao |
| `discrepancy_note` | ❌ | Ghi nhận sai lệch / bất thường (nếu có; để trống nếu không có) |

*Chữ ký điện tử (e-POD — Bắt buộc cả hai bên):*
| Trường | Bắt buộc | Mô tả |
|---|---|---|
| `sender_signature_url` | ✅ | Chữ ký bên giao (Signature Canvas cảm ứng, tối thiểu 300×150px) |
| `receiver_signature_url` | ✅ | Chữ ký bên nhận (Signature Canvas cảm ứng) |

**Các nút bấm / Action**
- **[Xóa chữ ký để ký lại]** — Reset vùng chữ ký nếu ký chưa chuẩn
- **[Hoàn tất bàn giao]** *(Complete Handover)* — Lưu toàn bộ; chuyển trạng thái → `COMPLETED`; kích hoạt hiệu ứng nghiệp vụ theo `handover_type`
- **[Hủy mốc bàn giao]** *(Cancel Handover)* — Chỉ LM / Coordinator; yêu cầu nhập `cancellation_reason` ≥ 10 ký tự → chuyển `CANCELLED`

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Tab 2 (Track đường đi)** (UC-49) → thẻ chặng tương ứng → nhấn **[Create Handover Record]**
- Từ **Handover Record List** → nhấn **[+ Create Handover Record]**
- Từ **Handover Record List** → nhấn vào bản ghi có `status = PLANNED` để bắt đầu xử lý

---

## 13. Handover Record Detail (Chi tiết Biên bản Bàn giao Chặng)

> *Xem lại biên bản bàn giao đã hoàn tất hoặc đang xử lý. Read-only sau khi `COMPLETED` (bất biến theo BR-025). UC-62.*

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST`: Xem toàn bộ.
- `DRIVER`, `ESCORT`: Xem biên bản của chuyến được phân công.
- `CUSTOMER`: Chỉ xem biên bản `PICKUP` và `DELIVERY` của Booking mình; **không thấy** biên bản nội bộ (`TRANSFER`, `BORDER_HANDOVER`, `CARRIER_HANDOVER`).

**Data cần có**

*Thông tin chung:*
| Trường | Mô tả |
|---|---|
| `handover_code` | Mã biên bản |
| `handover_type` | Loại bàn giao |
| `status` | Trạng thái (badge màu sắc) |
| `sequence_no` | Số thứ tự mốc |
| `location_name`, `address`, `country` | Địa điểm bàn giao |
| `planned_handover_at` / `actual_handover_at` | Thời điểm dự kiến và thực tế |
| `completed_at` | Thời điểm hoàn tất |

*Thông tin các bên:*
- `from_type`, `from_party_name`, `from_contact_name`, `from_contact_phone`
- `to_type`, `to_party_name`, `to_contact_name`, `to_contact_phone`
- Chặng liên quan: `from_route_plan_route_id`, `to_route_plan_route_id`

*Nội dung kiểm đếm:*
- `horse_condition_note`, `document_handover_note`, `equipment_handover_note`, `discrepancy_note`

*Chữ ký e-POD:*
- Ảnh chữ ký bên giao (`sender_signature_url`) và bên nhận (`receiver_signature_url`)

*Nếu `CANCELLED`:*
- `cancelled_at`, `cancellation_reason`

**Các nút bấm / Action**
- Màn hình là **read-only** sau khi `COMPLETED` (bản ghi bất biến theo BR-025)
- **[Quay lại]** — Trở về **Handover Record List**

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Từ **Handover Record List** → nhấn vào một dòng bất kỳ
- Từ **Handover Record Form** → sau khi hoàn tất bàn giao → hệ thống tự điều hướng về chi tiết
