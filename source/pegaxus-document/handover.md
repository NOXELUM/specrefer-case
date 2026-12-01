# Biên Bản Bàn Giao: Danh Sách & Quy Chuẩn Kiểm Thử (Validation Specifications) Toàn Diện

> **Mục đích:** Tài liệu này tổng hợp toàn bộ các trường dữ liệu (fields), quy tắc ràng buộc (validation rules), định dạng dữ liệu (formats), kiểm tra logic nghiệp vụ (business rules) và máy trạng thái (state machines) được rà soát chéo giữa **Cơ sở dữ liệu DB v9 (SSOT)**, **API Contracts (Flow 1 – Flow 6)**, **Quy tắc nghiệp vụ (BR-001 – BR-063)**, **Màn hình giao diện (Screen Inventories)** và **Mã nguồn thực tế Frontend (`F:\@FPT\SWP391\pegaxus-fe`)**.
>
> **Phạm vi tài liệu:** Bao gồm toàn bộ các phân hệ trọng yếu:
> 1. **Booking & Quản lý Thông tin Khách hàng / Ngựa đua (Racehorse Details)**
> 2. **Transport, Transport Plan & Transport Detail (Kế hoạch Vận chuyển Tổng thể)**
> 3. **Route Plan, Các loại Khoảng cách (Distances) & Thời gian Ước tính (Estimated Time)**
> 4. **Ongoing Transport, Giám sát Định vị Trực tiếp (Live GPS Tracking) & Bàn giao (Handover Records)**
> 5. **Quản lý Sự cố & Điều phối Khẩn cấp (Incident Detail & Emergency Route/Cost)**
> 6. **Hóa đơn & Thanh toán (Invoice, Receipts & SePay Gateway)**
> 7. **Báo cáo Tài chính & Phân tích Quản trị (Financial Report & Executive Analytics)**

---

## 1. Phân Hệ Booking & Quản Lý Ngựa Đua (Racehorse Validation)

### 1.1. Thông tin Đơn hàng (Booking Form & Payload)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `bookingId` / `booking_id` | UUID v4 | Hệ thống sinh | Định dạng UUID hợp chuẩn. Khóa chính bất biến. | `400 INVALID_ID` |
| `bookingCode` / `booking_code` | String (Varchar 50) | Hệ thống sinh | Định dạng `REQ-YYYYMMDD-XXXX` (4 số ngẫu nhiên 0000–9999). Tính duy nhất (Unique) toàn hệ thống (tối đa 20 lần retry sinh mã theo BR-016). | `500 CODE_GENERATION_FAILED` |
| `originAddress` | String (Varchar 500) | Có | Độ dài: $3 \le \text{length} \le 500$ ký tự (trimmed). Không được để trống. | `"Pick the pickup point on the map"` |
| `originCountry` | String (Varchar 100) | Có | Thuộc danh mục quốc gia EU/UK được hỗ trợ (`isBookingCountry`). Tối thiểu 2 ký tự. | `"Select a supported country in Europe or UK"` |
| `originLatitude` | Decimal(10,4) / Number | Có | Tọa độ điểm xuất phát: $-90.0000 \le \text{lat} \le 90.0000$. Bắt buộc đi cùng `originLongitude`. | `400 INVALID_COORDINATES` |
| `originLongitude` | Decimal(10,4) / Number | Có | Kinh độ điểm xuất phát: $-180.0000 \le \text{lng} \le 180.0000$. | `400 INVALID_COORDINATES` |
| `destinationAddress` | String (Varchar 500) | Có | Độ dài: $3 \le \text{length} \le 500$ ký tự (trimmed). Không được để trống. | `"Pick the destination point on the map"` |
| `destinationCountry` | String (Varchar 100) | Có | Thuộc danh mục quốc gia EU/UK (`isBookingCountry`). Tối thiểu 2 ký tự. | `"Select a supported country in Europe or UK"` |
| `destinationLatitude` | Decimal(10,4) / Number | Có | Tọa độ điểm đến: $-90.0000 \le \text{lat} \le 90.0000$. Bắt buộc đi cùng `destinationLongitude`. | `400 INVALID_COORDINATES` |
| `destinationLongitude` | Decimal(10,4) / Number | Có | Kinh độ điểm đến: $-180.0000 \le \text{lng} \le 180.0000$. | `400 INVALID_COORDINATES` |
| `requestedDepartureDate` | Date (`YYYY-MM-DD`) | Có | **Lead time chuẩn theo BR-017:**<br>• Vận chuyển Quốc nội (Domestic): Tối thiểu 3 tuần (21 ngày) tính từ hôm nay ($\text{departure} \ge \text{today} + 21\text{ days}$).<br>• Vận chuyển Quốc tế / Xuyên biên giới (Cross-Border): Tối thiểu 2 tháng (60 ngày) tính từ hôm nay ($\text{departure} \ge \text{today} + 60\text{ days}$) để làm xét nghiệm Coggins, xin sổ ATA Carnet, khai báo BCP.<br>*(Lưu ý: 60 ngày là mốc tối thiểu của quốc tế, không phải hạn chót tối đa).* | `"Departure date must be at least 21 days (domestic) or 60 days (international) from today"` |
| `requestedArrivalDate` | Date (`YYYY-MM-DD`) | Không | Nếu có nhập: Phải bằng hoặc sau ngày khởi hành ($\text{requestedArrivalDate} \ge \text{requestedDepartureDate}$). | `"Arrival date cannot be before departure"` |
| `specialRequirements` | Text / String | Không | Độ dài tối đa 1,000 ký tự (trimmed). | `400 MAX_LENGTH_EXCEEDED` |
| `customerNote` | Text / String | Không | Độ dài tối đa 1,000 ký tự (trimmed). | `400 MAX_LENGTH_EXCEEDED` |
| `lastUpdatedAt` | ISO 8601 Timestamp | Có (khi sửa) | Cơ chế Khóa lạc quan (Optimistic Locking). Khớp với `updated_at` hiện thời của bản ghi. | `409 CONFLICT / BOOKING_MODIFIED` |

### 1.2. Danh sách Ngựa gắn với Booking (`horses[]` & `BookingHorse`)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `horses` | Array | Có (tối thiểu 1) | Mảng chứa danh sách ngựa. Mỗi ngựa chỉ được chọn duy nhất 1 lần trong 1 đơn hàng (Unique Horse Validation). | `"A horse can only be selected once"` |
| `horseId` | UUID / Positive Int | Có | Định danh ngựa hợp lệ thuộc quyền sở hữu của Customer tạo đơn. | `404 HORSE_NOT_FOUND` / `403 FORBIDDEN` |
| `specialHandlingNotes` | Text / String | Không | Độ dài tối đa 500 ký tự (trimmed). | `400 MAX_LENGTH_EXCEEDED` |

### 1.3. Hồ sơ Lý lịch Chi tiết Ngựa đua (`Horse` Details)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `horseName` | String (Varchar 100) | Có | Không được để trống (trimmed $\ge 1$ ký tự). | `"Horse name is required"` |
| `sex` | Enum (`HorseSex`) | Có | Chỉ chấp nhận 1 trong 3 giá trị: `MALE`, `FEMALE`, `GELDING`. | `"Invalid horse sex"` |
| `breed` | String (Varchar 100) | Có | Thuộc danh mục giống ngựa được hỗ trợ (ví dụ: `Thoroughbred`, `Arabian`, `Warmblood`, `Andalusian`,...). | `"Breed is required"` |
| `dateOfBirth` | Date (`YYYY-MM-DD`) | Có | Định dạng ngày hợp lệ; Không được là ngày trong tương lai ($\text{dateOfBirth} \le \text{today}$). | `"Date of birth cannot be in the future"` |
| `color` | String (Varchar 50) | Có | Màu lông ngựa. Không được để trống. | `"Color is required"` |
| `countryOfOrigin` | String (Varchar 100) | Có | Quốc gia xuất xứ. Thuộc danh mục quốc gia hợp lệ. | `"Country of origin is required"` |
| `weightKg` | Decimal(5,1) / Number | Có | Cân nặng (kg). Giá trị số thực không âm: $100.0 \le \text{weight} \le 1200.0$ kg (ngưỡng sinh học loài ngựa). | `"Weight must be a valid positive number"` |
| `heightCm` | Decimal(5,1) / Number | Có | Chiều cao (cm). Giá trị số thực không âm: $80.0 \le \text{height} \le 230.0$ cm. | `"Height must be a valid positive number"` |
| `passportNumber` | String (Varchar 50) | Có | **Chuẩn Passport Quốc tế / FEI:** Đúng chính xác 15 ký tự chữ hoa hoặc số: `^[A-Z0-9]{15}$`. Duy nhất toàn hệ thống. | `"Passport number must be exactly 15 uppercase letters or numbers (A-Z, 0-9)"` |
| `microchipNumber` | String (Varchar 50) | Có | **Chuẩn Vi mạch ISO 11784/11785:** Đúng chính xác 15 chữ số: `^\d{15}$`. Duy nhất toàn hệ thống. | `"Microchip number must be exactly 15 digits"` |
| `identificationNotes` | Text | Không | Ghi chú dấu hiệu nhận dạng đặc biệt (vết bớt, xoáy lông). | Tối đa 1,000 ký tự. |

### 1.4. Trạng thái & Vòng đời Booking (Booking Lifecycle & Actions)

- **Danh mục trạng thái chuẩn CSDL DB v9 (`booking_status`):** `PENDING`, `APPROVED`, `REJECTED`, `CANCELLED`.
  - *Không tồn tại trạng thái `DRAFT` trong CSDL*: Giao diện Form tạo mới khi chưa bấm gửi là trạng thái unsubmitted client state.
  - *Không tồn tại trạng thái `COMPLETED` trên Booking*: Chuyến đi hoàn thành được quản lý tại `Transport.status = COMPLETED`, `Booking.status` vẫn giữ nguyên là `APPROVED`.
- **Sửa đơn hàng khi chờ duyệt (`PENDING`):**
  - Customer chỉ được phép chỉnh sửa thông tin khi đơn ở trạng thái `PENDING`.
  - Khi lưu chỉnh sửa, đơn tiếp tục giữ nguyên `PENDING`, cập nhật `updated_at` (không tạo bản ghi đổi trạng thái trong `BookingStatusHistory`).
  - Gửi kèm `lastUpdatedAt` để ngăn ghi đè tương tranh.
- **Phê duyệt đơn hàng (`APPROVED`):**
  - Chỉ `LOGISTICS_MANAGER` có quyền phê duyệt.
  - Hệ thống tự động khởi tạo 1 bản ghi `Transport` ở trạng thái `CREATED` (1 Booking = 1 Transport).
- **Từ chối đơn hàng (`REJECTED`):**
  - Chỉ `LOGISTICS_MANAGER` có quyền từ chối.
  - Trường `rejectionReason` bắt buộc: $10 \le \text{length} \le 500$ ký tự.
- **Hủy đơn hàng (`CANCELLED`):**
  - Customer có thể hủy khi đơn ở trạng thái `PENDING`.
  - Trường `cancellationReason` bắt buộc: $10 \le \text{length} \le 500$ ký tự.
  - Lan truyền trạng thái hủy (BR-042): Nếu Booking chuyển sang `CANCELLED`, hệ thống tự động lan truyền hủy `Transport`, `TransportPlan` và các `RoutePlan` tương ứng.

---

## 2. Phân Hệ Transport & Transport Plan (Kế Hoạch Vận Chuyển Tổng Thể)

### 2.1. Thực thể Chuyến vận chuyển (`Transport`)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `transportId` / `transport_id` | UUID v4 | Hệ thống sinh | Khóa chính. Khởi tạo ngay khi Booking chuyển sang `APPROVED`. | `404 TRANSPORT_NOT_FOUND` |
| `transportCode` / `transport_code` | String (Varchar 50) | Hệ thống sinh | Định dạng `TR-YYYYMMDD-XXXX`. Duy nhất (Unique). | `500 GENERATE_CODE_FAILED` |
| `bookingId` | UUID v4 | Có | Khóa ngoại 1-1 với Booking (`unique`). | `409 BOOKING_ALREADY_HAS_TRANSPORT` |
| `status` | Enum (`transport_status`) | Có | `CREATED` $\rightarrow$ `READY` $\rightarrow$ `IN_TRANSIT` $\rightarrow$ `ON_HOLD` $\rightarrow$ `COMPLETED` / `CANCELLED`. | Máy trạng thái bất biến. |
| `actualDepartureAt` | Timestamp with tz | Không | Ghi nhận tự động tại thời điểm hoàn thành biên bản bàn giao đầu tiên (`PICKUP` HandoverRecord). | Không nhận giá trị từ Client. |
| `actualArrivalAt` | Timestamp with tz | Không | Ghi nhận tự động qua tín hiệu Geofence 500m (BR-045) hoặc hoàn thành biên bản bàn giao cuối (`DELIVERY`). | Không nhận giá trị từ Client. |
| `completedAt` | Timestamp with tz | Không | Mốc thời gian hoàn tất toàn bộ quy trình vận chuyển. | Ghi nhận cùng lúc với e-POD cuối cùng. |
| `cancelledAt` | Timestamp with tz | Không | Ghi nhận thời điểm hủy chuyến. | Đi kèm `cancellationReason`. |
| `cancellationReason` | Text | Không | Lý do hủy chuyến. Bắt buộc nhập nếu hủy thủ công: tối thiểu 10 ký tự. | `400 REASON_REQUIRED` |

### 2.2. Kế hoạch Vận chuyển Tổng thể (`TransportPlan`)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `transportPlanId` | UUID v4 | Hệ thống sinh | Khóa chính. Do `LOGISTICS_MANAGER` lập thủ công qua API TP1 (BR-044). | `404 TRANSPORT_PLAN_NOT_FOUND` |
| `planCode` / `plan_code` | String (Varchar 50) | Hệ thống sinh | Định dạng `TP-YYYYMMDD-XXXX`. Duy nhất. | `500 GENERATE_CODE_FAILED` |
| `status` | Enum (`transport_plan_status`) | Có | `DRAFT`, `APPROVED`, `CANCELLED`. *(Bãi bỏ hoàn toàn trạng thái `QUOTED_PENDING_DEPOSIT` theo BR-044).* | Chuyển `APPROVED` sau khi khách thanh toán cọc `DEPOSIT PAID`. |
| `plannedStartAt` | ISO 8601 Timestamp | Có | Thời gian xuất phát dự kiến: Phải là chuỗi ngày giờ hợp lệ, không nằm trong quá khứ so với thời điểm lập kế hoạch. Khớp với Lead time của Booking. | `"Enter a valid date and time"` |
| `plannedEndAt` | ISO 8601 Timestamp | Có | Thời gian kết thúc dự kiến: **Bắt buộc sau thời gian xuất phát** ($\text{plannedEndAt} > \text{plannedStartAt}$). | `"Planned end must be after planned start"` |
| `estimatedDistanceKm` | Decimal(10,2) / Number | Không | Khoảng cách dự toán toàn tuyến (km): $0 \le \text{distance} \le 99,999,999.99$ km. Số thực hữu hạn không âm. | `"Enter a distance between 0 and 99,999,999.99 km"` |
| `estimatedDurationMinutes`| Integer / Number | Không | Thời gian dự toán (phút): Số nguyên không âm, $0 \le \text{minutes} \le 2,147,483,647$. | `"Enter whole minutes between 0 and 2,147,483,647"` |
| `planningNote` | Text | Không | Ghi chú nghiệp vụ điều hành của Logistics Manager. | Tối đa 2,000 ký tự. |
| `updateReason` | Text | Có (khi sửa) | Lý do cập nhật kế hoạch. Bắt buộc khi chỉnh sửa sau khi đã phê duyệt. | `"Update reason is required"` |
| `lastUpdatedAt` | ISO 8601 Timestamp | Có (khi sửa) | Cơ chế Khóa lạc quan chống ghi đè (Optimistic Concurrency Control). | `409 CONFLICT` |

### 2.3. Quy tắc Phân công Nhân sự Hai Đợt (Two-Phase Personnel Assignment — BR-052)

1. **Đợt 1 (Ngay sau khi Booking APPROVED / TransportPlan tạo):**
   - Phân công `Transport Specialist` (TS): Phụ trách lập hồ sơ pháp lý, xin giấy kiểm dịch, thông báo cửa khẩu BCP.
   - Phân công `Fleet & Route Coordinator` (RC): Phụ trách khảo sát và thiết lập lộ trình các chặng (`RoutePlan`).
   - *Ràng buộc:* Không được phép phân công Tài xế (`DRIVER`) và Người áp tải (`ESCORT`) ở đợt này.
2. **Đợt 2 (Chỉ sau khi Tuyến đường đạt trạng thái `RoutePlan.status = CONFIRMED`):**
   - Chỉ được phân công `DRIVER` và `ESCORT` cho từng chặng cụ thể khi tuyến đường đã được TS thẩm định pháp lý thành công (`CONFIRMED`).
   - *Kiểm tra vai trò:*
     - Nhân sự gắn vào `driver_employee_id`: Bắt buộc có vai trò `DRIVER`. Phải có giấy phép lái xe chở động vật sống hợp lệ (`Type 2 Animal Transport Certificate`).
     - Nhân sự gắn vào `escort_employee_id`: Bắt buộc có vai trò `ESCORT`. Phải có chứng chỉ chuyên viên chăm sóc sức khỏe ngựa đua.
   - *Ràng buộc:* Chặn hoàn toàn thao tác gán Driver/Escort nếu RoutePlan chưa ở trạng thái `CONFIRMED`.

---

## 3. Phân Hệ Route Plan, Các Loại Khoảng Cách (Distances) & Thời Gian (Estimated Time)

### 3.1. Kế hoạch Lộ trình (`RoutePlan`)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `routePlanId` | UUID v4 | Hệ thống sinh | Khóa chính. Gắn với 1 `transport_plan_id`. | `404 ROUTE_PLAN_NOT_FOUND` |
| `routePlanCode` | String (Varchar 50) | Hệ thống sinh | Định dạng `RP-YYYYMMDD-XXXX`. Duy nhất. | `500 GENERATE_CODE_FAILED` |
| `routeType` | Enum (`route_type`) | Có | `PRIMARY` (Tuyến chính), `BACKUP` (Tuyến dự phòng), `RETURN` (Tuyến quay đầu). | `400 INVALID_ROUTE_TYPE` |
| `status` | Enum (`route_plan_status`) | Có | `DRAFT`, `PENDING_LEGAL_REVIEW`, `CONFIRMED`, `ACTIVE`, `COMPLETED`, `CANCELLED`, `SUPERSEDED`. | Máy trạng thái bất biến. |
| `routeNote` | Text | Không (có ĐK) | • Đối với `PRIMARY`: Tùy chọn, tối đa 2,000 ký tự.<br>• Đối với `BACKUP` và `RETURN`: **Bắt buộc tối thiểu 10 ký tự** giải trình lý do dự phòng / quay đầu. | `"A route reason must be at least 10 characters"` |
| `action` | Enum | Có | Chỉ chấp nhận: `SAVE_DRAFT` hoặc `SUBMIT_FOR_LEGAL_REVIEW`.<br>• Tuyến `RETURN` chỉ được phép chọn `SAVE_DRAFT`. | `"A return route can only be saved as draft"` |
| `isFeasible` | Boolean | Có (khi TS duyệt) | Đánh giá tính khả thi pháp lý từ Chuyên viên TS. Nếu `isFeasible = false`, bắt buộc nhập `note` giải trình lý do chặn. | `"A note is required when the route is not feasible"` |

### 3.2. Chặng Lộ trình Chi tiết (`RoutePlanRoute` / Segment Input)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `sequenceNo` | Positive Integer | Có | Số thứ tự chặng: Bắt buộc tăng liên tục từ 1 ($1, 2, 3, \dots, n$). Không ngắt quãng, không trùng lặp. | `"Sequence must be continuous from 1"` |
| `routeId` vs `(fromLocationId, toLocationId, transportMode)` | UUID / Enum | Có | **Quy tắc bù trừ (Exclusive OR):** Phải chọn hoặc là `routeId` có sẵn trong danh mục, HOẶC nhập thủ công bộ 3 (`fromLocationId`, `toLocationId`, `transportMode`). Không được để trống cả hai hoặc nhập đồng thời cả hai. | `"Select a route or provide origin, destination and mode"` / `"Use either routeId or the route location/mode fields, not both"` |
| `transportMode` | Enum (`transport_mode`) | Có | `ROAD`, `SEA`, `AIR`.<br>• Đội xe nội bộ Pegaxus chỉ vận hành `ROAD` (Horse Truck chuyên dụng).<br>• Chặng `SEA` và `AIR` bắt buộc phải thuê ngoài đối tác (`isOutsourced = true`). | BR-043 |
| `plannedDepartureAt` | ISO 8601 Timestamp | Có | Thời gian xuất phát dự kiến của chặng. Khớp với chuỗi thời gian liên tục. | `"Must be a valid ISO date-time"` |
| `plannedArrivalAt` | ISO 8601 Timestamp | Có | Thời gian đến dự kiến của chặng: **Bắt buộc lớn hơn thời gian xuất phát chặng** ($\text{plannedArrivalAt} > \text{plannedDepartureAt}$). | `"Arrival must be after departure"` |
| `vehicleIds` | Array of UUID | Không | Danh sách xe nội bộ được gán. **Nếu chặng thuê ngoài (`outsourcing`), mảng xe phải rỗng.** | `"Outsourced segments cannot have vehicles"` |
| `outsourcing` | Object | Không | Gồm `transportProviderId` (bắt buộc nếu thuê ngoài) và `note` (tối đa 500 ký tự). | Hãng phà / máy bay chuyên dụng. |

### 3.3. Ràng Buộc Tính Liên Tục Của Tuyến Đường (Route Continuity Validation)

Mã nguồn `F:\@FPT\SWP391\pegaxus-fe\src\features\route-plan\route-continuity.ts` cài đặt chặt chẽ các ràng buộc topo hình học:
1. **Kiểm tra chặng đầu:** Điểm xuất phát của chặng số 1 (`segments[0].fromLocation`) bắt buộc phải trùng với điểm đi của TransportPlan (`originLocationId`). Lỗi nếu sai: `"The first segment must start at the Transport Plan origin."`
2. **Kiểm tra chặng cuối:** Điểm đến của chặng cuối cùng (`segments.at(-1).toLocation`) bắt buộc phải trùng với điểm đến của TransportPlan (`destinationLocationId`). Lỗi nếu sai: `"The last segment must end at the Transport Plan destination."`
3. **Kiểm tra tính nối tiếp giữa các chặng:** Điểm xuất phát của chặng thứ $i$ bắt buộc phải là điểm đến của chặng thứ $i-1$ ($\text{fromLocation}_{i} == \text{toLocation}_{i-1}$). Lỗi nếu đứt gãy: `"Segment {i+1} is disconnected from segment {i}."`
4. **Quy chuẩn tuyến dự phòng lai (Hybrid BACKUP Route — BR-016 & R16):**
   - Tuyến BACKUP phải có cùng điểm đầu và điểm cuối với tuyến PRIMARY. Không trùng trả lỗi: **`422 BACKUP_NOT_ANCHORED`** (*"The backup route must start and end at the same locations as the primary route"*).
   - Điểm bắt đầu rẽ nhánh (`branchLocation`) phải kết nối hợp lệ vào một chặng PRIMARY phía trước.
   - Điểm nhập làn trở lại phải kết nối hợp lệ vào chặng PRIMARY phía sau. Lỗi nếu ngõ cụt: `"Backup end creates a dead end and does not reconnect to the destination."`
   - Bãi bỏ hoàn toàn trường `replacesSequenceNo` cũ.
5. **Quy trình kích hoạt tuyến quay đầu (RETURN Route — BR-048 & R17):**
   - Tuyến quay đầu khởi phát từ vị trí sự cố hiện tại và kết thúc tại điểm xuất phát ban đầu.
   - Khi LM duyệt phương án RETURN, hệ thống tự động sinh bộ hồ sơ pháp lý bổ sung **`ComplianceDossier` loại `EXTRA`** ở trạng thái `DRAFT`. Hồ sơ `MAIN` giữ nguyên `APPROVED`.
   - Chặn kích hoạt RETURN (`EC3`) nếu bộ hồ sơ `EXTRA` chưa được duyệt hoàn tất: **`422 RETURN_DOSSIER_NOT_APPROVED`**.

### 3.4. Ràng Buộc Kiểm Thử Các Loại Khoảng Cách ("Các Distance")

| Chỉ số khoảng cách | Cơ sở tính toán | Đơn vị & Kiểu | Ràng buộc kiểm thử & Ngưỡng dung sai |
|---|---|:---:|---|
| **Khoảng cách chặng (`distanceKm`)** | Đoạn đường giữa `fromLocation` và `toLocation` theo bản đồ số Geoapify | km (Decimal 10,2) | $0.1 \le \text{distanceKm} \le 99,999.99$. Không chấp nhận khoảng cách âm hoặc bằng 0 đối với các chặng di chuyển thực tế. |
| **Tổng khoảng cách kế hoạch (`totalDistanceKm`)** | $\sum_{i=1}^n \text{distanceKm}_i$ của toàn bộ các chặng trên tuyến | km (Decimal 10,2) | Phải bằng tổng các khoảng cách thành phần. Lệch quá $\pm 1\%$ so với tổng chặng bị hệ thống cảnh báo đối soát. |
| **Khoảng cách còn lại đến điểm dừng tiếp theo (`nextStopKm`)** | Tính toán động bằng Geoapify từ tọa độ xe hiện tại đến trạm dừng tiếp theo | km (Number) | Được tính lại khi xe di chuyển tối thiểu 500m (`ESTIMATE_MIN_MOVE_METERS = 500`). |
| **Khoảng cách còn lại đến đích (`plannedRemainingDistanceKm` / `destinationKm`)** | Khoảng cách từ xe đến trạm tiếp theo + tổng khoảng cách các chặng còn lại | km (Number) | Giá trị không âm. Giảm dần theo tiến độ thực tế của chuyến đi. |
| **Bán kính Geofence đến đích tự động (BR-045)** | Bán kính hình cầu quanh tọa độ đích (`destinationLatitude`, `destinationLongitude`) | 500 mét | Xe nằm trong bán kính $\le 500\text{m}$ liên tục trong ít nhất 2 chu kỳ pings (30s) $\rightarrow$ Tự động kích hoạt sự kiện đến đích (`Auto-Arrival`). |
| **Khoảng cách lệch đường cho phép (BR-036)** | Khoảng cách đường vòng tài xế tự ý chọn khi gặp sự cố tạm thời | km | **$\le 50$ km:** Tài xế được chủ động đổi đường tránh tạm thời không cần báo trước.<br>**$> 50$ km:** Bắt buộc lập đề xuất đổi tuyến trình Logistics Manager phê duyệt. |

### 3.5. Ràng Buộc Kiểm Thử Thời Gian Ước Tính & Phúc Lợi Động Vật ("Estimated Time")

1. **Thuật toán Chuỗi thời gian Liên tục (`calculateRouteTimeline` trong FE):**
   $$\text{Departure}_i = \text{Arrival}_{i-1} + \text{DwellAfterMinutes}_{i-1}$$
   $$\text{Arrival}_i = \text{Departure}_i + \text{DurationMinutes}_i$$
   - `durationMinutes`: Mặc định 60 phút nếu Geoapify chưa trả về kết quả định tuyến.
   - `dwellAfterMinutes`: Thời gian lưu trạm/nghỉ ngơi, $\ge 0$ phút.
2. **Quy định Giới hạn Giờ lái xe & Nghỉ ngơi (BR-033):**
   - Thời gian xe chạy liên tục trên một chặng đường bộ: **Không được vượt quá 24 giờ** (theo BR-033 nới ngày 27/10/2026: ngựa đã đăng ký có giấy tờ, xe chất đầy đủ thiết bị, có quy trình cho ăn uống chuẩn thì được đi).
   - Sau mỗi chặng lái dài hơn **4.5 giờ** mà còn chặng kế tiếp: Bắt buộc bố trí trạm dừng nghỉ **tối thiểu 45 phút** để kiểm tra thông gió, cho ngựa uống nước và kiểm tra dây buộc an toàn (không hạ tải ngựa). Chặng cuối của chuyến không cần nghỉ sau nó.
3. **Quy định Giới hạn Tổng hành trình & Nghỉ ngơi Ngựa đua (BR-034):**
   - Nếu tổng hành trình vượt quá **24 giờ** (bao gồm thời gian đi phà và làm thủ tục BCP): Phương tiện bắt buộc phải dừng tại **Trạm Kiểm soát Thú y Phê duyệt (Approved Control Post)**.
   - Toàn bộ ngựa phải được hạ tải, đưa vào chuồng đệm rơm, cho ăn cỏ khô và nghỉ ngơi trọn vẹn **tối thiểu 24 giờ liên tục** trước khi được phép bốc lên xe tiếp tục chặng 2.
4. **Dung sai Thời gian trễ hành trình (BR-036 & UC-73):**
   - Chậm trễ $< 60$ phút: Coi như nằm trong dung sai cho phép, bảo đảm tỷ lệ đúng giờ (OTD).
   - Chậm trễ $> 60$ phút: Bị tính là chuyến trễ hạn (Delayed trip), kích hoạt cảnh báo trễ trên màn hình điều hành.

---

## 4. Phân Hệ Ongoing Transport & Giám Sát Định Vị Trực Tiếp (Live GPS Tracking)

### 4.1. Máy Trạng Thái Vận Hành Thực Tế

- **Trạng thái Chặng (`RoutePlanRoute.status` — BR-046):** `PLANNED` $\rightarrow$ `IN_TRANSIT` $\rightarrow$ `COMPLETED`.
  - **Quy tắc bất biến:** Tại một thời điểm, toàn bộ chuyến vận chuyển **chỉ có tối đa 1 chặng ở trạng thái `IN_TRANSIT`**.
  - Không lưu lịch sử trạng thái chặng vào bảng riêng (tối ưu hóa CSDL).
- **Trạng thái Chuyến vận chuyển (`Transport.status`):**
  - Chuyển `IN_TRANSIT`: Khi hoàn tất biên bản bàn giao xuất phát đầu tiên.
  - Chuyển `ON_HOLD`: Khi có sự cố nghiêm trọng hoặc tạm dừng theo chỉ đạo của LM.
  - Chuyển `COMPLETED`: Khi hoàn thành biên bản giao ngựa cuối cùng và xe vào vùng Geofence 500m.

### 4.2. Dữ Liệu Định Vị GPS Thời Gian Thực (GPS Telemetry Payload)

```typescript
// Gói tin định vị POST /api/v1/transports/{id}/tracking/location (mỗi 15 giây)
{
  latitude: number,         // -90 <= lat <= 90 (Bắt buộc)
  longitude: number,        // -180 <= lng <= 180 (Bắt buộc)
  headingDegrees?: number,  // 0 <= heading <= 360 (Góc hướng di chuyển)
  speedKmh?: number,        // >= 0 km/h (Tốc độ thực tế)
  accuracyMeters?: number,  // > 0 mét (Bán kính sai số định vị GPS)
  recordedAt: string,       // ISO 8601 Timestamp tại thời điểm thiết bị ghi nhận
  routePlanRouteId?: string // Chặng vận chuyển hiện tại
}
```

- **Quy định Bất biến CSDL (BR-046):** Tọa độ GPS **tuyệt đối không lưu vệt (breadcrumbs) vào CSDL quan hệ SQL/PostgreSQL**. Tọa độ chỉ lưu tạm thời trên RAM / Redis Cache để tính khoảng cách, phát hiện geofence 500m và truyền phát WebSocket/SignalR về trình duyệt.
- **Quy chuẩn Đánh giá Tín hiệu GPS (`gpsSignal` trong FE):**
  - $\text{Tuổi mẫu tin} \le 30\text{ giây}$: Tín hiệu **`LIVE`** (Xanh lá).
  - $30\text{ giây} < \text{Tuổi mẫu tin} \le 120\text{ giây}$: Tín hiệu **`DELAYED`** (Vàng cam).
  - $\text{Tuổi mẫu tin} > 120\text{ giây}$ (2 phút) hoặc không có mẫu: Tín hiệu **`LOST`** (Xám/Đỏ - "No signal").
  - Xử lý mất tín hiệu (`TRAIL_BREAK_MS = 120,000`): Hai mẫu tin cách nhau quá 2 phút sẽ **bị ngắt đường nối polyline trên bản đồ**, không nội suy giả lập đoạn mất sóng. Tối đa lưu 2,000 điểm vệt trên client (`TRAIL_MAX_POINTS = 2000`).

### 4.3. Biên Bản Bàn Giao Thực Địa (`HandoverRecord` & e-POD)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `handoverCode` | String (Varchar 50) | Hệ thống sinh | Định dạng `HOR-YYYYMMDD-XXXX`. Khóa duy nhất. | `500 GENERATE_CODE_FAILED` |
| `handoverType` | Enum (`handover_type`) | Có | `PICKUP`, `TRANSFER`, `BORDER_HANDOVER`, `CARRIER_HANDOVER`, `DELIVERY`. | Phù hợp vị trí chặng ranh giới. |
| `status` | Enum (`handover_status`) | Có | `PLANNED` $\rightarrow$ `IN_PROGRESS` $\rightarrow$ `COMPLETED` / `CANCELLED`. | Chuyển `COMPLETED` khi có đủ 2 chữ ký. |
| `from_type` / `to_type` | Enum (`handover_party_type`) | Có | `CUSTOMER`, `EMPLOYEE`, `PROVIDER`. Mỗi bên phải có đúng 1 ID tương ứng (`from_customer_id`, `from_employee_id`, hoặc `from_transport_provider_id`). | BR-047 |
| `horseConditionNote` | Text | Có | Ghi chú tình trạng thể trạng ngựa lúc giao nhận: $1 \le \text{length} \le 2,000$ ký tự (trimmed). | `"Horse condition is required"` |
| `documentHandoverNote` | Text | Có | Ghi chú kiểm tra giấy tờ pháp lý/hộ chiếu/giấy kiểm dịch đi kèm: $1 \le \text{length} \le 2,000$ ký tự. | `"Compliance document notes is required"` |
| `equipmentHandoverNote` | Text | Có | Ghi chú bàn giao trang thiết bị (dây cương, yên ngựa, thảm bảo hộ): $1 \le \text{length} \le 2,000$ ký tự. | `"Equipment notes is required"` |
| `discrepancyNote` | Text | Không | Ghi chú các điểm bất thường hoặc sai lệch hiện trường: Tối đa 2,000 ký tự. | Dùng làm bằng chứng khiếu nại. |
| `senderSignatureUrl` | String (Varchar 500) | Có | Chữ ký điện tử người giao (e-POD Signature URL / Base64). Bắt buộc để hoàn tất. | Chặn lưu nếu thiếu chữ ký. |
| `receiverSignatureUrl` | String (Varchar 500) | Có | Chữ ký điện tử người nhận (e-POD Signature URL / Base64). Bắt buộc để hoàn tất. | Chặn lưu nếu thiếu chữ ký. |
| `claimWindowEndsAt` | Timestamp with tz | Hệ thống sinh | **Thời hạn khiếu nại bồi thường 24 giờ (BR-037):** Hệ thống tự động thiết lập $= \text{completedAt} + 24\text{ hours}$ ngay khi biên bản bàn giao cuối (`DELIVERY`) đạt `COMPLETED`. | Quá 24h hệ thống khóa nút khiếu nại. |

---

## 5. Phân Hệ Quản Lý Sự Cố & Chi Phí Khẩn Cấp (Incident Details & Emergency Change)

### 5.1. Báo Cáo Khai Báo Sự Cố (`IncidentReport`)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `incidentCode` | String (Varchar 50) | Hệ thống sinh | Định dạng `INC-YYYYMMDD-XXXX`. Duy nhất. | `500 GENERATE_CODE_FAILED` |
| `category` | Enum (`incident_category`) | Có | `VEHICLE` (Xe), `HORSE_HEALTH` (Sức khỏe ngựa), `BOTH` (Cả hai), `ROUTE_CHANGE` (Đổi tuyến). | Xác định các form chi tiết liên kết. |
| `severity` | Enum (`incident_severity`) | Có | `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`.<br>• Mức `CRITICAL` lập tức kích hoạt thông báo đỏ toàn hệ thống và còi hú Back Office (BR-051). | Bắt buộc có badge màu cảnh báo. |
| `status` | Enum (`incident_status`) | Có | `REPORTED` $\rightarrow$ `PENDING` $\rightarrow$ `RESOLVED` / `CANCELLED`. | Chặn `RESOLVED` nếu chưa thanh quyết toán chi phí khẩn cấp. |
| `title` | String (Varchar 200) | Có | Tiêu đề tóm tắt sự cố: $3 \le \text{length} \le 200$ ký tự. | `"Title is required"` |
| `description` | Text | Có | Mô tả diễn biến hiện trường: Tối thiểu 10 ký tự. | `"Description is required"` |
| `occurredAt` | ISO 8601 Timestamp | Có | Thời điểm xảy ra sự cố: Không được lớn hơn thời điểm hiện tại ($\text{occurredAt} \le \text{now()}$). | `"Occurred time cannot be in the future"` |
| `emergencySettlementRequired` | Boolean | Có | Cờ cảnh báo: Tự động bật `true` khi có ít nhất 1 `EmergencyCostRequest`. Chỉ cho phép đóng sự cố khi cờ này được xử lý về `false`. | BR-060 |

### 5.2. Ràng Buộc Kiểm Thử Chỉ Số Sinh Hiệu Ngựa Đua (Horse Vital Signs — BR-050)

Khi chuyên viên áp tải (`ESCORT`) nhập nhật ký y tế tại hiện trường hoặc báo cáo sự cố sức khỏe ngựa:
- **Thân nhiệt (`temperature_celsius`):** 
  - Ngưỡng bình thường: **$37.5^\circ\text{C} - 38.5^\circ\text{C}$**.
  - Cảnh báo sinh học: Nếu $< 36.5^\circ\text{C}$ hoặc $> 39.5^\circ\text{C}$, hệ thống hiển thị cảnh báo đỏ và tự động gợi ý bật mức `severity = CRITICAL`.
- **Nhịp tim (`heart_rate_bpm`):**
  - Ngưỡng bình thường: **$28 - 44$ nhịp/phút (bpm)**.
  - Vượt quá $60\text{ bpm}$: Dấu hiệu đau đớn dữ dội hoặc sốc nhiệt, yêu cầu kiểm tra khẩn cấp.
- **Nhịp thở (`respiratory_rate_bpm`):**
  - Ngưỡng bình thường: **$8 - 16$ nhịp/phút (bpm)**.
  - Vượt quá $30\text{ bpm}$: Dấu hiệu suy hô hấp hoặc kiệt sức.
- **Yêu cầu Bác sĩ Thú y (`veterinarian_required = true`):** Lập tức phát thông báo mức độ khẩn cấp cao nhất đến Logistics Manager để kết nối phòng khám thú y gần nhất trên tuyến.
- **Tính bất biến:** Bản ghi nhật ký y tế `HorseHealthLog` có tính chất **bất biến (Immutable)** để phục vụ hồ sơ lưu trữ kiểm toán pháp lý và tranh chấp bảo hiểm (BR-051).

### 5.3. Yêu Cầu Chi Phí Khẩn Cấp (`EmergencyCostRequest`) & Phê Duyệt (`CostApprovalDecision`)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `category` | Enum (`emergency_cost_category`) | Có | `VETERINARY`, `MEDICATION`, `VEHICLE_REPAIR`, `TOWING`, `REPLACEMENT_VEHICLE`, `EMERGENCY_STABLE`, `ROUTE_CHANGE`, `ACCOMMODATION`, `OTHER`. | Bắt buộc đúng danh mục. |
| `estimatedAmount` | Decimal(18,2) / Integer | Có | Số tiền dự toán: **Số nguyên VND $> 0$** (tuân thủ BR-058 / X15). Không chấp nhận số âm hoặc số lẻ thập phân. | `"Estimated amount must be a whole positive VND amount"` |
| `currency` | String (Varchar 3) | Có | Cố định duy nhất: **`VND`**. Bỏ trường currency trong request body (BE tự mặc định). | X15 |
| `invoiceRequired` | Boolean | Có | Đánh dấu có cần lấy hóa đơn đỏ VAT không (mặc định: `true`). | Phục vụ quyết toán thuế. |
| `approvedAmount` | Decimal(18,2) / Integer | Có (khi duyệt) | Số tiền chính thức được duyệt chi: Phải là số nguyên VND, $0 \le \text{approvedAmount} \le \text{estimatedAmount}$. | `"Approved amount cannot exceed estimated amount"` |
| `decision` | Enum | Có (khi duyệt) | `APPROVED` hoặc `REJECTED`. Bắt buộc nhập lý do duyệt/từ chối tối thiểu 10 ký tự. | `"Decision reason is required"` |

---

## 6. Phân Hệ Hóa Đơn, Thanh Toán & Cổng Thanh Toán SePay (Invoice & Payment)

### 6.1. Quy Chuẩn Tiền Tệ & Định Dạng Tiền (Currency & Monetary Standards — BR-058 & X15)

1. **Đơn vị tiền tệ duy nhất:** Hệ thống cố định duy nhất một loại tiền tệ là Việt Nam Đồng (**`VND`**).
   - Tuyệt đối loại bỏ tiền tệ `EUR`, `USD` và mã lỗi `CURRENCY_MISMATCH`.
   - Request Body từ Client: **Không gửi trường `currency`** (Backend tự động gán `VND`).
   - Response Payload từ Server: Luôn trả về `currency: "VND"`.
2. **Quy chuẩn Số nguyên (Integer Rule):** Do tiền VND không có đơn vị tiền tệ phụ (không có hào/xu/cents), toàn bộ các trường số tiền trên giao diện và tính toán nghiệp vụ đều là **số nguyên không phần thập phân** (`Number.isSafeInteger(amount)`).
   - Trong CSDL DB v9, các cột tiền sử dụng kiểu `decimal(18,2)` nhưng luôn lưu phần thập phân là `.00`.
   - Cổng thanh toán **SePay** chỉ tiếp nhận số tiền nguyên VND; nếu hóa đơn có số lẻ sẽ bị cổng thanh toán từ chối ngay lập tức với lỗi `UNSUPPORTED_PAYMENT_AMOUNT`.

### 6.2. Thuế Suất VAT & Công Thức Tính Hóa Đơn

- **Thuế suất cố định:** $20\%$ (`taxRatePercent = 20`).
- **Công thức làm tròn thuế:** Số tiền thuế được làm tròn số nguyên gần nhất (Away From Zero):
  $$\text{taxAmount} = \text{Math.round}(\text{subtotal} \times 0.20)$$
- **Chiết khấu khuyến mãi:** Không áp dụng chính sách giảm giá ($\text{discountAmount} = 0$).
- **Chi phí khẩn cấp:** Chưa kích hoạt tính năng tự động cộng vào hóa đơn thường ($\text{emergencyCost} = 0$).
- **Công thức tổng tiền thanh toán:**
  $$\text{grandTotal} = \text{subtotal} + \text{taxAmount} - \text{discountAmount} + \text{depositDeduction}$$
  *(Trong đó `depositDeduction` mang giá trị âm đối với hóa đơn FINAL có cấn trừ tiền cọc).*

### 6.3. Chi Tiết Thực Thể Hóa Đơn (`Invoice`)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `invoiceId` | UUID v4 | Hệ thống sinh | Khóa chính. | `404 INVOICE_NOT_FOUND` |
| `invoiceCode` / `invoiceNumber` | String (Varchar 50) | Hệ thống sinh | Định dạng `INV-YYYYMMDD-XXXX`. Khóa duy nhất. | `500 GENERATE_CODE_FAILED` |
| `type` | Enum (`invoice_type`) | Có | `QUOTATION`, `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`, `CREDIT_NOTE`. | Tuân thủ BR-054. |
| `status` | Enum (`invoice_status`) | Có | `DRAFT` $\rightarrow$ `ISSUED` $\rightarrow$ `PAID` / `OVERDUE` / `CANCELLED`. | Máy trạng thái bất biến. |
| `dueDate` | Date (`YYYY-MM-DD`) | Có | Hạn thanh toán: **Không được nhỏ hơn ngày hôm nay** ($\text{dueDate} \ge \text{today}$). | `"Due date cannot be before today"` |
| `billingNote` / `note` | Text | Không | Ghi chú điều khoản thanh toán. Tối đa 2,000 ký tự. | Tùy chọn. |
| `lastUpdatedAt` | ISO 8601 Timestamp | Có (khi sửa/phát hành) | Chống ghi đè tương tranh (Optimistic Locking). Báo lỗi nếu bản ghi vừa bị sửa đổi ở phiên khác. | `409 INVOICE_MODIFIED` |
| `cancellationReason` | Text | Có (khi hủy) | Lý do hủy hóa đơn: **Bắt buộc tối thiểu 10 ký tự**. | `"Cancellation reason must be at least 10 characters"` |

### 6.4. Dòng Chi Phí Hóa Đơn (`InvoiceItem`)

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử (Validation Rules & Constraints) | Mã lỗi / Ghi chú |
|---|---|:---:|---|---|
| `itemType` | Enum (`invoice_item_type`) | Có | `TRANSPORT_FEE`, `REST_STOP_FEE`, `STABLE_FEE`, `CARE_SERVICE_FEE`, `DOCUMENTATION_FEE`, `VETERINARY_FEE`, `DISINFECTION_FEE`, `PERMIT_FEE`, `OUTSOURCED_SERVICE`, `EXTRA_SERVICE_FEE`, `EQUIPMENT_FEE`, `OTHER`. | Đúng danh mục biểu phí. |
| `description` | String (Varchar 500) | Có | Mô tả khoản thu: $1 \le \text{length} \le 500$ ký tự (trimmed). Không được để trống. | `"Description is required"` / `"At most 500 characters"` |
| `quantity` | Integer / String | Có | Số lượng: Phải là số nguyên dương $> 0$ và $\le 5,000$. Thuộc phạm vi số nguyên an toàn (`Number.isSafeInteger`). | `"Enter a whole number"` / `"Quantity must be at most 5,000"` |
| `unitPrice` / `price` | Integer / String | Có | Đơn giá: **Số nguyên dương VND $> 0$** (không phần thập phân). Thuộc phạm vi an toàn (`Number.isSafeInteger`). | `"Enter a whole amount in VND (no decimals)"` |
| `lineAmount` / `total` | Integer / Number | Hệ thống tính | Thành tiền: $\text{quantity} \times \text{unitPrice}$. Đối với dòng cấn trừ tiền cọc tự động, mang giá trị âm. | Tính toán phía server (BR-058). |
| `horseId` | UUID / String | Không | Định danh cá thể ngựa nếu chi phí áp dụng riêng cho từng con; để trống nếu áp dụng cho cả chuyến. | Khóa ngoại tới `Horse`. |
| `isDepositDeduction` | Boolean | Hệ thống sinh | `true` đối với dòng cấn trừ tiền cọc tự động sinh ra trên hóa đơn `FINAL`. Không cho phép client chỉnh sửa hay xóa dòng này. | BR-056 |

### 6.5. Ràng Buộc Theo Từng Loại Hóa Đơn (BR-054 $\rightarrow$ BR-057)

- **Hóa đơn `QUOTATION` (Báo giá):** 
  - Chỉ mang tính tham khảo, không phát sinh nghĩa vụ thanh toán pháp lý.
  - Tuyệt đối không chuyển sang trạng thái `OVERDUE`. Cấm thanh toán (`422 UNPAYABLE_INVOICE_TYPE`).
- **Hóa đơn `DEPOSIT` (Đặt cọc):**
  - Phát sinh khi Booking được duyệt để đảm bảo cam kết giữ xe và làm thủ tục pháp lý.
  - Khi đã chuyển trạng thái `PAID`, **tuyệt đối không thể hủy trực tiếp** (`DEPOSIT PAID` được bảo lưu để tự động khấu trừ vào hóa đơn `FINAL`).
- **Hóa đơn `FINAL` (Quyết toán cuối cùng):**
  - **Quy tắc Duy nhất (BR-055):** Mỗi Transport chỉ có tối đa 1 hóa đơn `FINAL` ở trạng thái Active (`DRAFT`, `ISSUED`, `PAID`, `OVERDUE`).
  - **Tự động Khấu trừ Đặt cọc (BR-056):** Nếu Booking đã có hóa đơn `DEPOSIT` ở trạng thái `PAID`, hệ thống tự động chèn thêm một dòng `InvoiceItem` mang số tiền âm đúng bằng số tiền cọc đã thu (`isDepositDeduction = true`).
  - **Ràng buộc với Khiếu nại (BR-059):** Không thể hủy hóa đơn `FINAL` nếu đang có hóa đơn bồi thường `CREDIT_NOTE` liên kết (`422 DEPENDENT_CLAIM_EXISTS`).
- **Hóa đơn `CREDIT_NOTE` (Ghi có / Bồi thường khiếu nại):**
  - **Điều kiện tiên quyết bắt buộc (BR-057):** Chỉ được phép tạo hóa đơn `CREDIT_NOTE` khi hóa đơn `FINAL` của Booking đó đã ở trạng thái **`PAID`**. Nếu chưa có FINAL hoặc FINAL chưa thanh toán, hệ thống chặn tạo và trả lỗi **`422 UNPAID_FINAL_INVOICE`**.

### 6.6. Quy Chuẩn Thanh Toán & Cổng SePay (BR-061 & BR-062)

1. **Chính sách Thanh toán Toàn phần (Full Payment Only — BR-061):**
   - Hệ thống **chỉ chấp nhận thanh toán 100% giá trị hóa đơn** trong một lần giao dịch.
   - Loại bỏ hoàn toàn trạng thái thanh toán một phần (`PARTIALLY_PAID`).
   - Nếu client gửi số tiền thanh toán không khớp chính xác với `grandTotal` của hóa đơn ($\text{amount} \neq \text{grandTotal}$), giao dịch bị từ chối với lỗi **`422 PARTIAL_PAYMENT_NOT_SUPPORTED`**.
2. **Phương thức Thanh toán:** `CASH` (Tiền mặt), `BANK_TRANSFER` (Chuyển khoản thủ công), `SEPAY` (Cổng thanh toán tự động quét QR), `OTHER`.
3. **Ghi nhận Thanh toán Thủ công (Record Payment — Dành cho LM):**
   - `amount`: Tự động khóa bằng đúng `grandTotal`.
   - `paidAt`: Không được là thời gian trong tương lai ($\text{paidAt} \le \text{now()}$). Lỗi: `"Paid time cannot be in the future."`
   - `transactionReference`: Mã tham chiếu giao dịch ngân hàng, tối đa 150 ký tự.
4. **Xác thực Webhook Tự động qua Cổng SePay IPN (BR-062):**
   - Endpoint tiếp nhận: `POST /api/v1/payments/sepay-webhook`.
   - Xác thực bảo mật: Tiêu đề HTTP `Authorization: Apikey <SEPAY_API_KEY>`. Thiếu hoặc sai API Key trả lỗi ngay lập tức `401 UNAUTHORIZED`.
   - Khớp nội dung chuyển khoản: Hệ thống phân tích chuỗi nội dung chuyển khoản (`transactionContent`) để tìm mã đơn hàng / mã hóa đơn / mã thanh toán.
   - Kiểm tra trùng lặp (Idempotency): Lưu mã giao dịch SePay (`sepay_transaction_id`). Nếu webhook gửi trùng mã giao dịch đã xử lý thành công, trả về ngay `200 OK` mà không tạo thêm bản ghi `Receipt`.
   - Cập nhật nguyên tử (Atomic Transaction): Trong cùng một Database Transaction, cập nhật `Receipt.status = CONFIRMED`, `Invoice.status = PAID`, và kích hoạt các hiệu ứng nghiệp vụ sau thanh toán theo BR-063.

---

## 7. Phân Hệ Báo Cáo Tài Chính & Phân Tích Quản Trị (Financial Report & Executive Analytics)

### 7.1. Thực thể Báo Cáo Tài Chính Chuyến Đi (`FinancialReport` — DB v9 SSOT)

Bảng `FinancialReport` trong CSDL DB v9 đóng vai trò là động cơ tổng hợp toàn bộ các dữ liệu tài chính thực tế của một chuyến vận chuyển (`Transport`), tự động đối soát và đề xuất danh mục các dòng phí cho hóa đơn quyết toán cuối cùng (`FINAL`):

| Tên trường (Field) | Kiểu dữ liệu | Bắt buộc | Ràng buộc kiểm thử & Công thức tính toán | Ghi chú nghiệp vụ |
|---|---|:---:|---|---|
| `financialReportId` | UUID v4 | Hệ thống sinh | Khóa chính. Quan hệ 1-1 với `Transport`. | `404 REPORT_NOT_FOUND` |
| `reportCode` | String (Varchar 50) | Hệ thống sinh | Định dạng `FR-YYYYMMDD-XXXX`. Khóa duy nhất. | `500 GENERATE_CODE_FAILED` |
| `transportId` | UUID v4 | Có | Khóa ngoại liên kết chuyến vận chuyển. | Mỗi chuyến có 1 báo cáo tài chính. |
| `dossierTemplateId` | UUID v4 | Không | Mẫu hồ sơ pháp lý dùng để xác định các khoản lệ phí kiểm dịch BCP. | Khóa ngoại tới `DossierTemplate`. |
| `currency` | String (Varchar 3) | Có | Cố định duy nhất: **`VND`** (BR-058). | Số nguyên không phần thập phân. |
| `totalInvoicedAmount` | Decimal(18,2) / Integer | Có | **Tổng tiền đã lập hóa đơn:** Tổng `total_amount` của tất cả các hóa đơn thuộc chuyến có trạng thái $\text{status} \neq \text{CANCELLED}$. | Mặc định: 0 VND. |
| `totalPaidAmount` | Decimal(18,2) / Integer | Có | **Tổng tiền thực tế đã thu:** Tổng `amount` của tất cả các biên nhận `Receipt` có trạng thái `CONFIRMED`. | Mặc định: 0 VND. |
| `totalEmergencyCost` | Decimal(18,2) / Integer | Có | **Tổng chi phí khẩn cấp phát sinh:** Tổng `approved_amount` của toàn bộ các quyết định duyệt chi `CostApprovalDecision`. | Mặc định: 0 VND. |
| `outstandingAmount` | Decimal(18,2) / Integer | Có | **Dư nợ còn phải thu:** Công thức bất biến:<br>$$\text{outstandingAmount} = \text{totalInvoicedAmount} - \text{totalPaidAmount}$$ | Phải khớp chính xác với hiệu số hai cột trên. |
| `summaryNote` | Text | Không | Đánh giá tổng kết của Logistics Manager về hiệu quả kinh doanh của chuyến. | Tối đa 2,000 ký tự. |
| `generatedAt` | Timestamp with tz | Có | Mốc thời gian hệ thống quét dữ liệu và kết xuất báo cáo tài chính. | Không nhận từ client. |

### 7.2. Logic Đề Xuất Dòng Phí Tự Động Cho Hóa Đơn FINAL (Suggested Invoice Items)

Từ bảng `FinancialReport`, hệ thống tự động bóc tách và phân rã các dòng phí thực tế để điền sẵn vào Form tạo hóa đơn `FINAL` của Logistics Manager (UC-66 & UC-67):
1. **Cước vận chuyển đường bộ (`TRANSPORT_FEE`):** Căn cứ theo cự ly thực tế các chặng nội bộ trong `RoutePlanRoute` ($\sum \text{distanceKm} \times \text{Đơn giá quy định công ty}$).
2. **Cước đối tác vận tải thuê ngoài (`TRANSPORT_FEE`):** Chi phí phà biển / đường bay thực tế thanh toán cho `TransportProvider`.
3. **Phí dịch vụ chăm sóc ngựa (`CARE_SERVICE_FEE` / `HORSE_SERVICE_FEE`):** Số lượng cá thể ngựa trong `BookingHorse` $\times$ Số ngày vận chuyển thực tế $\times$ Đơn giá chăm sóc hàng ngày.
4. **Lệ phí kiểm dịch & thông quan (`COMPLIANCE_FEE`):** Các khoản lệ phí nộp cơ quan chức năng BCP/Customs theo bộ mẫu `dossier_template_id`.
5. **Chi phí khẩn cấp đã duyệt (`EMERGENCY_COST`):** Các khoản chi khẩn cấp đã được duyệt chi hợp lệ có thỏa thuận tính cho khách hàng.
6. **Dòng khấu trừ đặt cọc tự động (`DEPOSIT DEDUCTION`):** Tự động cấn trừ số tiền cọc đã `PAID` (số âm).

### 7.3. Ràng Buộc Kiểm Thử Các Báo Cáo Phân Tích Hiệu Suất Quản Trị (Analytics Reports)

1. **Báo cáo Tỷ lệ Giao hàng Đúng giờ (On-Time Delivery - OTD Report — UC-73):**
   - **Mục tiêu cam kết chất lượng (SLA):** Đạt tối thiểu **$92\%$**.
   - **Định nghĩa Đúng giờ:** Chuyến có thời gian đến thực tế trễ không quá 60 phút so với kế hoạch ban đầu:
     $$\text{Chuyến đúng giờ} \iff (\text{Transport.actual_arrival_at} - \text{TransportPlan.planned_end_at}) \le 60\text{ phút}$$
   - **Công thức OTD:**
     $$\text{OTD Rate (\%)} = \left(\frac{\text{Số chuyến đúng giờ}}{\text{Tổng số chuyến hoàn thành}}\right) \times 100\%$$
   - Ngưỡng hiển thị màu: $\ge 90\%$ (Xanh lá), $85\% - 89\%$ (Vàng), $< 85\%$ (Đỏ cảnh báo).
2. **Báo cáo So sánh Thời gian Vận chuyển & Độ trễ Tuyến (Transit Time & Delays — UC-75):**
   - **Chỉ số 1 — Tỷ lệ giữa thời gian thực tế so với thời gian ước tính (Ratio %):**
     $$\text{Duration Ratio (\%)} = \left(\frac{\text{Transport.actual_arrival_at} - \text{Transport.actual_departure_at}}{\text{RoutePlan.estimated_duration_minutes} / 60}\right) \times 100\%$$
     - $\le 100\%$: Vận hành đúng hoặc nhanh hơn tiến độ dự toán.
     - $> 100\%$: Tuyến bị kéo dài so với kế hoạch (ùn tắc đường, thủ tục kéo dài).
   - **Chỉ số 2 — Số ngày đến muộn trung bình (Average Delay Days):**
     $$\text{Delay Days} = \frac{\text{Transport.actual_arrival_at} - \text{TransportPlan.planned_end_at}}{24\text{ giờ}}$$
     - Giá trị dương ($> 0$): Đến trễ (ví dụ: $+1.2$ ngày).
     - Giá trị âm ($< 0$): Đến sớm hơn cam kết (ví dụ: $-0.5$ ngày).
3. **Báo cáo Tần suất Sự cố & Tỷ lệ Khiếu nại (Incident & Claim Frequency — UC-74):**
   - **Tỷ lệ chuyến có sự cố:** $(\text{Số chuyến có IncidentReport} / \text{Tổng số chuyến}) \times 100\%$.
   - **Tỷ lệ chuyến phát sinh khiếu nại (Claim Rate):** $(\text{Số chuyến có Claim} / \text{Tổng số chuyến}) \times 100\%$.
   - **Tổng thiệt hại khẩn cấp:** $\sum \text{CostApprovalDecision.approved_amount}$ (VND).
4. **Kiểm toán & Đóng gói Hồ sơ Xuất khẩu (Transport Audit History Package — UC-77):**
   - **Thời hạn khiếu nại:** Khách hàng chỉ được phép nộp `Claim` trong vòng **24 giờ** kể từ khi ký nhận e-POD bàn giao cuối cùng (BR-037). Quá thời hạn này, hệ thống tự động khóa form khiếu nại (`422 CLAIM_WINDOW_EXPIRED`).
   - **Toàn vẹn Dữ liệu (Cryptographic Integrity):** Mọi gói hồ sơ kiểm toán xuất khẩu (ZIP / PDF) đều phải được sinh chuỗi mã băm mật mã học **SHA-256** đính kèm, bảo đảm tính bất biến, không thể can thiệp hay làm giả phục vụ cơ quan Hải quan quốc tế và Giám định Bảo hiểm.

---

## 8. Ma Trận Mã Lỗi & Validation Failure Responses

| Mã lỗi HTTP & Code | Phân hệ liên quan | Nguyên nhân vi phạm validation | Hành vi phản hồi của hệ thống |
|---|---|---|---|
| `400 INVALID_COORDINATES` | Flow 1 / Booking | Vĩ độ ngoài $[-90, 90]$ hoặc kinh độ ngoài $[-180, 180]$; hoặc chỉ gửi 1 trong 2 tọa độ của cặp. | Trả lỗi chi tiết từng trường tọa độ vi phạm. |
| `400 INVALID_DATE_RANGE` | Flow 1 / Flow 3 | Ngày xuất phát không thỏa mãn lead time ($21$ ngày đến $2$ tháng) hoặc ngày đến trước ngày đi. | Hiển thị thông báo hướng dẫn chọn lại ngày trên lịch. |
| `400 INVALID_PASSPORT_FORMAT` | Flow 1 / Horse | Số hộ chiếu không đúng 15 ký tự chữ hoa/số (`^[A-Z0-9]{15}$`). | Chặn submit form đăng ký ngựa. |
| `400 INVALID_MICROCHIP_FORMAT` | Flow 1 / Horse | Số vi mạch không đúng 15 chữ số (`^\d{15}$`). | Chặn submit form đăng ký ngựa. |
| `409 BOOKING_MODIFIED` | Flow 1 / Booking | Timestamp `lastUpdatedAt` không khớp với CSDL (bị sửa bởi phiên khác). | Hiển thị modal thông báo dữ liệu đã thay đổi và yêu cầu tải lại. |
| `422 BACKUP_NOT_ANCHORED` | Flow 3 / RoutePlan | Lộ trình BACKUP không neo cùng điểm đầu/cuối với tuyến PRIMARY hoặc bị đứt gãy. | Chặn lưu tuyến, yêu cầu điều chỉnh lại điểm rẽ nhánh. |
| `422 RETURN_DOSSIER_NOT_APPROVED` | Flow 3 / Emergency | Kích hoạt lộ trình quay đầu RETURN khi bộ hồ sơ `EXTRA` chưa đạt `APPROVED`. | Chặn kích hoạt, yêu cầu TS và Hải quan phê duyệt hồ sơ EXTRA trước. |
| `422 DISCONNECTED_SEGMENTS` | Flow 3 / RoutePlan | Điểm đến chặng $i$ không trùng với điểm đi chặng $i+1$. | Báo đỏ chặng bị đứt gãy trên bản đồ. |
| `409 INVOICE_LOCKED` | Flow 6 / Invoice | Cố tình sửa đổi hoặc xóa dòng phí của hóa đơn đã ở trạng thái `ISSUED` hoặc `PAID`. | Từ chối thao tác, thông báo nội dung hóa đơn đã phát hành là bất biến. |
| `409 INVOICE_MODIFIED` | Flow 6 / Invoice | Phiên làm việc khác vừa cập nhật hóa đơn trong lúc đang mở form sửa. | Trả lỗi khóa lạc quan kèm yêu cầu reload trang. |
| `422 INVOICE_HAS_PAYMENT` | Flow 6 / Invoice | Cố gắng hủy hóa đơn đã có biên nhận thanh toán (`Receipt` CONFIRMED). | Chặn hủy hóa đơn, hướng dẫn liên hệ kế toán để thực hiện hoàn tiền. |
| `422 DEPENDENT_CLAIM_EXISTS` | Flow 6 / Invoice | Cố gắng hủy hóa đơn `FINAL` khi đã có hóa đơn bồi thường `CREDIT_NOTE` liên kết. | Chặn hủy hóa đơn. |
| `422 UNPAID_FINAL_INVOICE` | Flow 6 / Invoice | Cố tình lập hóa đơn bồi thường `CREDIT_NOTE` khi hóa đơn `FINAL` chưa `PAID` (BR-057). | Chặn tạo hóa đơn, hiển thị nhãn cảnh báo điều kiện tiên quyết. |
| `422 PARTIAL_PAYMENT_NOT_SUPPORTED` | Flow 6 / Payment | Số tiền thanh toán gửi lên khác với tổng tiền của hóa đơn ($\text{amount} \neq \text{grandTotal}$). | Từ chối giao dịch, chỉ chấp nhận thanh toán đủ 100%. |
| `422 UNPAYABLE_INVOICE_TYPE` | Flow 6 / Payment | Cố gắng gửi lệnh thanh toán cho hóa đơn báo giá `QUOTATION`. | Chặn thanh toán, báo giá không phải hóa đơn thu tiền. |
| `422 UNSUPPORTED_PAYMENT_AMOUNT` | Flow 6 / Payment | Số tiền thanh toán có phần thập phân lẻ (SePay chỉ nhận số nguyên VND). | Yêu cầu điều chỉnh lại hóa đơn về số nguyên VND chuẩn. |
| `422 CLAIM_WINDOW_EXPIRED` | Flow 6 / Claims | Khách hàng nộp khiếu nại sau quá 24 giờ kể từ mốc ký nhận e-POD bàn giao cuối cùng. | Khóa form khiếu nại, từ chối tiếp nhận khiếu nại quá hạn. |

---

## 9. Khuyến Nghị Kiểm Thử Tự Động (Automated Testing Checklist Cho Đội Ngũ QA/QC)

1. **Unit Test Frontend Zod Schemas:**
   - [ ] Kiểm thử `bookingFormSchema`: Thử nghiệm các giá trị biên của `requestedDepartureDate` ($20$ ngày, $21$ ngày, $60$ ngày, $61$ ngày).
   - [ ] Kiểm thử `routeSegmentSchema`: Đảm bảo kiểm tra chéo loại trừ lẫn nhau giữa `routeId` và cụm vị trí thủ công.
   - [ ] Kiểm thử `invoiceItemFormSchema`: Kiểm tra nhập số lượng âm, số lượng $> 5000$, đơn giá có chứa dấu chấm thập phân.
2. **Integration Test Topo Bản Đồ & Khoảng Cách:**
   - [ ] Kiểm thử `validateRoutePlanRoute`: Đưa vào mảng chặng có tọa độ bị ngắt quãng để xác nhận hiển thị đúng lỗi đứt gãy.
   - [ ] Kiểm thử `buildEffectiveBackupRoute`: Đưa vào tuyến BACKUP không nối về đích để xác minh bẫy lỗi ngõ cụt (`dead end`).
   - [ ] Kiểm thử `gpsSignal`: Giả lập các mốc thời gian nhận gói tin ($10$s, $45$s, $130$s) để kiểm tra đổi màu tín hiệu Live/Delayed/Lost.
3. **E2E Test Máy Trạng Thái Tài Chính:**
   - [ ] Khởi tạo Booking $\rightarrow$ Duyệt $\rightarrow$ Lập Kế hoạch $\rightarrow$ Tạo hóa đơn Cọc `DEPOSIT` $\rightarrow$ Thanh toán qua SePay Webhook $\rightarrow$ Kiểm tra cấn trừ tự động trên hóa đơn `FINAL`.
   - [ ] Thử nghiệm tạo `CREDIT_NOTE` khi hóa đơn `FINAL` đang `ISSUED` để đảm bảo hệ thống chặn thành công với mã `422 UNPAID_FINAL_INVOICE`.
   - [ ] Thử nghiệm hủy hóa đơn đã có `Receipt` xác nhận để đảm bảo chặn thành công với mã `422 INVOICE_HAS_PAYMENT`.

---
*Biên bản bàn giao và đặc tả kiểm thử được cập nhật và chuẩn hóa vào ngày 19/10/2026.*
