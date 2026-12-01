# Kiểm tra "trong bán kính 500 m" (geofence)

> Giải thích cách BE so sánh vị trí xe với điểm đích, dùng ở GP2, HO5 và HO7 của Flow 4 (mục 1 đến 7), và liệt kê mọi chỗ khác trong hệ thống dùng GPS hoặc tọa độ (mục 8 đến 15).
> Đối chiếu với code `pegaxus-be`: mục 1 đến 7 ngày 20/10 (`Common/Geo.cs`, `LocationTrackingService/*`, `HandoverService/*`); mục 8 đến 15 ngày 27/10.

## 1. Ý tưởng

Tính **khoảng cách đường chim bay** giữa hai điểm GPS, rồi so với bán kính:

```
khoảng cách(vị trí xe, điểm đích) <= 500 m   →   trong bán kính
```

| Thành phần | Lấy từ đâu |
| ---------- | ---------- |
| Vị trí xe | `latitude`, `longitude` điện thoại Driver gửi lên (GP2, HO5, HO7) |
| Điểm đích | `latitude`, `longitude` của `Location` ở cuối chặng (hoặc điểm bàn giao), đọc từ DB |
| Bán kính | Cấu hình `Tracking:GeofenceRadiusMeters`, mặc định **500** |

Cấu hình phải là số hữu hạn và lớn hơn 0, sai thì BE không khởi động (`ValidateOnStart`).

## 2. Tính khoảng cách: công thức Haversine

Trái đất hình cầu nên không trừ thẳng hai tọa độ được: 1° vĩ độ luôn xấp xỉ 111 km, nhưng 1° kinh độ ngắn dần khi lên gần cực. Hàm `Geo.DistanceMeters` dùng công thức **Haversine**:

1. Đổi hiệu vĩ độ và hiệu kinh độ sang radian.
2. `a = sin²(Δvĩ độ / 2) + cos(vĩ độ 1) × cos(vĩ độ 2) × sin²(Δkinh độ / 2)`
3. `khoảng cách = 2 × 6.371.000 × asin(√a)`, với 6.371.000 m là bán kính Trái đất.

Kết quả là số mét theo đường cong mặt cầu. Ở cỡ vài trăm mét, sai số không đáng kể.

## 3. Ví dụ

Điểm đích ở vĩ độ 10, kinh độ 1. Ở vĩ độ này, 500 m tương đương khoảng 0,0046° kinh độ:

| Vị trí xe (vĩ độ, kinh độ) | Khoảng cách | Kết quả |
| -------------------------- | ----------- | ------- |
| 10, 1,002 | khoảng 220 m | Trong bán kính |
| 10, 1,05 | khoảng 5,5 km | Ngoài bán kính |

Tọa độ chỉ có tối đa **4 chữ số thập phân** (khoảng 11 m mỗi bước), nên kết quả sát ngưỡng 500 m có thể lệch cỡ chục mét.

## 4. Dùng ở đâu

| API | So với điểm nào | Khi ngoài bán kính |
| --- | --------------- | ------------------ |
| GP2 `POST /transports/{id}/locations` | `toLocation` của chặng đang đi (đã có `actual_departure_at`, chưa có `actual_arrival_at`) | Không xảy ra gì, `arrival = null` |
| HO5 `POST /handover-records/{id}/complete` | Điểm bàn giao của ranh giới (bảng dưới) | `422 NOT_IN_HANDOVER_RADIUS` |
| HO7 `POST /transports/{id}/segments/{id}/arrival` | `toLocation` của chặng vừa đi tới | `422 NOT_IN_ARRIVAL_RADIUS`, hoặc `409 ARRIVAL_LOCKED` nếu GPS đã ghi giờ đến |

Điểm bàn giao của HO5 theo loại biên bản:

| Loại | Điểm dùng để so |
| ---- | --------------- |
| `PICKUP` | `fromLocation` của chặng 1 |
| `TRANSFER`, `BORDER_HANDOVER` | `toLocation` của chặng `from` |
| `DELIVERY` | `toLocation` của chặng cuối |
| `OTHER` | Không kiểm |

### HO7: vì sao có hai mã lỗi khi ngoài bán kính

- Chặng **chưa có** `actual_arrival_at` (GPS chưa kịp ghi giờ đến): trả `422 NOT_IN_ARRIVAL_RADIUS`, Driver chưa tới nơi.
- Chặng **đã có** `actual_arrival_at` (GPS đã ghi lúc xe vào 500 m, giờ xe đã rời đi): trả `409 ARRIVAL_LOCKED`, giữ nguyên giờ GPS. Mục đích là Driver không thể quên rồi cập nhật muộn khi giờ đó không còn đúng.

## 5. Điều cần nhớ

- **BE không lưu tọa độ** Driver gửi ở HO5 và HO7. Chỉ dùng để tính khoảng cách rồi bỏ. GP2 chỉ giữ điểm mới nhất trong bộ nhớ để stream và trả snapshot, không ghi DB.
- Giờ ghi xuống luôn là **giờ server**, không phải giờ client gửi (ngoại lệ: GP2 ghi `recordedAt` của mẫu GPS làm giờ đến tạm ở ranh giới miễn biên bản).
- **Địa điểm luôn có tọa độ** (đã chốt): lúc tạo RoutePlan, mọi `Location` của chặng đều có `latitude`, `longitude`. Vì vậy GP2, HO5 và HO7 luôn so sánh được.
  - Code vẫn giữ hàng rào phụ cho dữ liệu cũ nếu lỡ thiếu: GP2 bỏ qua chặng đó, HO5 bỏ qua bước kiểm vị trí (`geofence = null`), HO7 coi là ngoài bán kính. Không phải luồng bình thường.
- FE tự tính khoảng cách (Haversine) từ `arrival.location` và `radiusMeters` để hiện đếm ngược; BE không dùng số đó để khóa, việc khóa luôn theo HO7.
- Toạ độ (0, 0) bị từ chối ở GP2; vĩ độ nằm trong −90…90, kinh độ trong −180…180, tối đa 4 chữ số thập phân.

## 6. Ai được tính vị trí khi bàn giao giữa hai Driver (đã chốt)

### Vấn đề

BE theo dõi **theo chuyến**, mỗi chuyến chỉ giữ **một điểm vị trí mới nhất** (trong bộ nhớ, điểm nào có `recordedAt` mới hơn thì thế chỗ). Nếu Driver 1 chưa tắt app khi Driver 2 đã bật, hai điện thoại cùng gửi 15 giây một lần và chấm xe trên bản đồ **nháy qua lại** giữa hai nơi, còn kiểm bán kính thì lấy vị trí của máy nào gửi sau cùng.

### Nguyên lý

> Mỗi lúc chỉ **một Driver** được tính vị trí: Driver của **chặng đang đi** (chặng có `actual_departure_at`, chưa có `actual_arrival_at`, luôn đúng một chặng khi chuyến `IN_TRANSIT`).

Việc "đổi lượt" không cần ai bấm gì thêm ở BE, vì nó đi theo giờ ký biên bản: ký xong thì chặng trước có `actual_arrival_at`, chặng sau có `actual_departure_at`, nên chặng sau thành chặng đang đi và Driver của nó thành người được tính.

### Cách hoạt động (`RecordAsync` trong `LocationTrackingService/Locations.cs`)

Mỗi lần GP2 nhận một mẫu GPS, trong cùng transaction:

1. Kiểm quyền như cũ: người gửi phải là Driver được gán vào chuyến, chuyến phải `IN_TRANSIT`, nếu không `403` hoặc `409`.
2. Tìm chặng đang đi.
3. So `driver_employee_id` của chặng đó với Driver đang gửi:
   - **Khớp:** xử lý bình thường (bỏ mẫu cũ hoặc trùng, lưu điểm mới nhất, phát `LocationUpdated`, kiểm bán kính).
   - **Không khớp:** trả `200 OK` với `arrival = null` rồi dừng. Mẫu **không được lưu, không được phát, không kiểm bán kính**.

Bước lọc nằm **trước** khi lưu và phát, nên mẫu bị bỏ không lọt ra đâu cả. Trả `200` thay vì lỗi để app của Driver không báo lỗi hay thử lại vô ích.

### Ví dụ: Driver A chạy chặng 1, Driver B chạy chặng 2, cả hai đều để app chạy

| Lúc | Chuyện xảy ra | Máy A | Máy B | Chấm xe trên map |
| --- | ------------- | ----- | ----- | ---------------- |
| 06:30 | A và Customer ký PICKUP, chặng 1 `IN_TRANSIT` | Nhận | Bỏ qua | Theo máy A |
| 12:00 | Xe tới điểm bàn giao, chưa ký | Nhận | Bỏ qua | Đứng ở điểm bàn giao |
| 12:10 | A và B ký TRANSFER, chặng 1 `COMPLETED`, chặng 2 `IN_TRANSIT` | Bỏ qua | Nhận | Theo máy B |
| 12:30 | Máy A bị bỏ lại ở điểm bàn giao vẫn gửi | Bỏ qua | Nhận | Di chuyển mượt theo máy B |

### Trên FE

- **Đường đi (routePlan)** do FE vẽ bằng bản đồ bên thứ ba từ danh sách chặng và địa điểm BE trả (GP1), không phụ thuộc GPS Driver nên không bị ảnh hưởng.
- **Chấm xe** lấy từ điểm mới nhất của chuyến, qua snapshot GP1 và SignalR `LocationUpdated`. Nhờ bước lọc ở BE, FE không cần làm thêm gì để tránh nháy.
- FE nên nhắc Driver kế tiếp **bấm Start chia sẻ vị trí ngay khi biên bản hoàn tất**, vì BE chỉ lọc được mẫu gửi lên, không bật app thay Driver.

### Trường hợp biên

| Trường hợp | Kết quả |
| ---------- | ------- |
| Từ lúc xe tới điểm bàn giao tới lúc ký xong | Chặng cũ vẫn `IN_TRANSIT`, nên vẫn tính vị trí của Driver cũ. Hợp lý vì ngựa vẫn thuộc Driver cũ |
| Chặng đang đi là chặng thuê ngoài (không có Driver nội bộ) | Không máy nào được tính vị trí trong lúc xe đó chạy |
| Driver chưa được gán vào chuyến | Vẫn `403 FORBIDDEN` như cũ, không đổi |
| Driver kế tiếp quên bấm Start sau khi ký | Không có vị trí nào được gửi, bản đồ giữ điểm cuối cùng của Driver cũ |
| Mẫu bị bỏ có nằm trong 500 m điểm cuối chặng | Không kích hoạt gì (không ghi giờ, không trả `arrival`) |

## 7. Code liên quan

| Việc | File |
| ---- | ---- |
| Công thức Haversine | `Pegaxus.Service/Common/Geo.cs` |
| Cấu hình bán kính | `LocationTrackingService/TrackingState.cs` (`TrackingOptions`), đăng ký ở `ServiceCollectionExtensions.cs` |
| GP2 lọc Driver, geofence và `arrival` | `LocationTrackingService/Locations.cs` |
| HO7 | `LocationTrackingService/Arrival.cs` |
| HO5 kiểm bán kính, `geofence` trong response | `HandoverService/Completion.cs`, `Mapping.cs` (`GeofenceAsync`) |
| GP1 snapshot, GP3 từ chối quyền vị trí, trạng thái trong bộ nhớ | `LocationTrackingService/Service.cs`, `PermissionDenied.cs`, `TrackingState.cs` |
| Controller GP1, GP2, GP3, HO7 | `Pegaxus.API/Controllers/TransportLocationsController.cs` |
| SignalR | `Pegaxus.API/Hubs/TransportTrackingHub.cs`, `SignalRLocationTrackingService.cs` |
| Kiểm tra tọa độ, hạn mức mẫu GPS | `Common/Coordinates.cs` (`IsValid`), `Common/Limits.cs`, `LocationTrackingService/Validator/*` |
| Tìm Location gần | `LocationService/Service.cs` |
| Gắn tọa độ booking vào Location | `TransportPlanService/Plans.cs` (`ResolveLocationAsync`), `BookingService/Lifecycle.cs` (`ValidateCoordinates`) |
| Gắn tọa độ sự cố vào Location | `IncidentService/Locations.cs`, `Reporting.cs` (`ResolveLocationAsync`) |
| Tính quãng đường và thời gian tuyến | `RouteService/Service.cs` (`CalculateMetricsAsync`) |

## 8. Toàn cảnh GPS trong hệ thống (27/10)

Mục 1 đến 7 chỉ nói về geofence. Bảng dưới liệt kê **mọi** tính năng dùng GPS hoặc tọa độ trong BE.

| Tính năng | API | Ai dùng | Có lưu tọa độ vào DB không |
| --------- | --- | ------- | -------------------------- |
| GP1 xem vị trí xe | `GET /transports/{id}/tracking` | LM, RC, TS, khách của booking, DRV/ESC được gán vào chuyến | Không (điểm xe lấy từ bộ nhớ, tuyến lấy từ DB) |
| Luồng vị trí thời gian thực | SignalR `/hubs/transport-tracking` | Cùng nhóm với GP1 | Không |
| GP2 gửi vị trí | `POST /transports/{id}/locations` | DRV của chặng đang đi | Không. Chỉ ghi giờ đến và giờ đi của chặng ở ranh giới không cần biên bản |
| GP3 từ chối quyền vị trí | `POST /transports/{id}/locations/permission-denied` | DRV được gán | Không (ghi `Notification`) |
| HO5, HO7 | Xem mục 4 | DRV | Không |
| Tìm Location gần | `GET /locations?latitude=&longitude=` | Theo quyền của API Location | Không |
| Tọa độ điểm đi và đến của booking | Tạo và sửa booking | Customer | Có, cột `origin_*`, `destination_*` |
| Tọa độ sự cố | Báo sự cố ngựa và xe | Driver, Escort | Có, nhưng lưu thành một dòng `Location` (mục 12) |
| Tính quãng đường tuyến | Tạo và sửa Route | RC | Không dùng tọa độ của người dùng, chỉ tọa độ hai `Location` của tuyến |

Cột tọa độ của `Location` và `Booking` đều là `numeric(10,4)`.

## 9. GP1 snapshot và SignalR

**GP1** trả: tuyến hiệu lực (danh sách chặng kèm trạng thái), `nextStop` (điểm cuối chặng đang đi), `etaAt`, `plannedRemainingDistanceKm` và `truck` (điểm xe mới nhất, `null` nếu chưa có mẫu nào).

- Người xem: LM, RC, TS, khách sở hữu booking của transport đó, hoặc DRV/ESC được gán vào chuyến (từ 30/10; điều kiện gán giống module Handover: có chặng nội bộ của chuyến, route plan `CONFIRMED`/`ACTIVE`/`COMPLETED`, chặng không bị thay thế khi chưa chạy). Khách khác nhận `404 TRANSPORT_NOT_FOUND`, DRV/ESC không được gán và vai trò khác nhận `403 FORBIDDEN`.
- Transport phải ở `READY`, `IN_TRANSIT` hoặc `COMPLETED` và có route plan `CONFIRMED`, `ACTIVE` hoặc `COMPLETED`, nếu không `409 INVALID_TRANSPORT_STATUS`.
- **`etaAt` là giờ đến dự kiến** (`plannedArrivalAt` của chặng cuối), **không tính lại theo vị trí xe**. `plannedRemainingDistanceKm` là tổng `distanceKm` của các chặng chưa có giờ đến.

**SignalR** (`/hubs/transport-tracking`):

1. Kết nối rồi gọi `JoinTransport(transportId)`. BE kiểm quyền như GP1, đưa kết nối vào group riêng của từng tài khoản (`transport:{id}:account:{accountId}`).
2. Sau khi vào (và sau mỗi lần nối lại) gọi GP1 để lấy trạng thái hiện tại.
3. Nghe sự kiện `LocationUpdated` cho các mẫu sau đó. `LeaveTransport` để rời.
4. Mẫu hợp lệ được gửi tới LM, RC, TS đang hoạt động, khách của booking và DRV/ESC đang hoạt động được gán vào chuyến. Nếu gửi thất bại, BE chỉ ghi log, mẫu vẫn được giữ và GP1 vẫn trả được.

## 10. GP3: Driver từ chối quyền vị trí

Điều kiện như GP2: Driver được gán vào transport và transport phải `IN_TRANSIT`. BE gửi một `Notification` loại `TRANSPORT`, ưu tiên `HIGH`, "Driver GPS sharing is disabled", tới **RC được phân công** cho transport.

- Cùng một Driver trên cùng một transport trong **10 phút** chỉ báo một lần, lần gọi dày hơn trả `notified = false`.
- Không có RC nào để báo cũng trả `notified = false`.
- Mốc 10 phút nằm trong bộ nhớ (mục 11).

## 11. Trạng thái trong bộ nhớ và giới hạn

- `TrackingState` là singleton trong một tiến trình API. Điểm xe mới nhất và mốc thông báo GP3 **mất khi khởi động lại** và **không chia sẻ giữa nhiều instance**. Mã nguồn ghi rõ đây là `shortcut`: muốn chạy nhiều instance phải chuyển sang trạng thái dùng chung và SignalR backplane.
- **Không có lịch sử hành trình.** Không có bảng nào lưu chuỗi tọa độ.
- Mỗi transport có một khóa tuần tự, nên hai mẫu của cùng một transport không xử lý song song.

Kiểm mẫu GPS của GP2 (`LocationRequestValidator`, `Limits`):

| Trường | Quy tắc |
| ------ | ------- |
| `latitude`, `longitude` | Bắt buộc, trong −90…90 và −180…180, tối đa 4 chữ số thập phân, không đồng thời bằng 0 |
| `recordedAt` | Bắt buộc, không quá giờ server cộng 5 phút. Mẫu có `recordedAt` cũ hơn hoặc bằng mẫu đang giữ bị bỏ qua (vẫn `200`) |
| `speedKmh` | 0 đến 1000 |
| `headingDegrees` | 0 đến 359,9 |
| `accuracyMeters` | 0 đến 10000 |
| `routePlanRouteId` | Nếu gửi, phải thuộc tuyến hiệu lực của transport |

Công tắc test: `Tracking:EnforceHandoverRadius=false` cho phép ký biên bản (HO5) ở bất cứ đâu. Mặc định `true`, **không tắt ở môi trường thật**.

## 12. Tọa độ của Location, booking và sự cố

**Location.** Tạo và sửa `Location` bắt buộc có tọa độ hợp lệ, sai thì `400 INVALID_COORDINATES`.

**Tìm Location gần** (`GET /locations?latitude=&longitude=`): trả các Location trong **500 m**, gần nhất trước, không tạo mới, không khớp thì danh sách rỗng. Bán kính này **cố định 500**, không đọc cấu hình `Tracking:GeofenceRadiusMeters`. Tọa độ truyền vào được phép có hơn 4 chữ số thập phân.

**Booking.** Khi tạo booking, điểm đi và điểm đến bắt buộc có cặp vĩ độ, kinh độ; gửi lệch cặp hoặc sai thì `400` và `INVALID_COORDINATES`. Khi lập TransportPlan, BE gắn mỗi điểm vào `Location`:

1. Tìm `Location` còn hoạt động trong **100 m**, lấy cái gần nhất.
2. Không có thì tạo `Location` mới loại `OTHER` từ địa chỉ và tọa độ của booking.

**Sự cố** (báo sự cố ngựa và xe): gửi `locationId` hoặc cặp vĩ độ, kinh độ.

1. Có `locationId` thì dùng, không thấy thì `404 LOCATION_NOT_FOUND`.
2. Chỉ có tọa độ thì tìm `Location` trong **100 m** (lọc sơ bộ theo vĩ độ ±0,001°), lấy cái gần nhất.
3. Không có thì tạo `Location` loại `OTHER` tên "Incident location {vĩ độ}, {kinh độ}", quốc gia lấy từ request hoặc "Unknown".

## 13. Tính quãng đường và thời gian tuyến

`RouteService.CalculateMetricsAsync` cần cả hai `Location` có tọa độ, thiếu thì `400 INVALID_COORDINATES`.

| Loại | Cách tính |
| ---- | --------- |
| AIR | Khoảng cách Haversine, chia cho 800 km/h |
| SEA | Khoảng cách Haversine, chia cho 35 km/h |
| ROAD | Gọi dịch vụ định tuyến **Geoapify** (cấu hình `Geoapify:ApiKey`) |

Lỗi ROAD: thiếu khóa API hoặc dịch vụ lỗi thì `422 MAP_PROVIDER_ERROR`, vượt hạn mức thì `429 MAP_PROVIDER_RATE_LIMITED`, không tìm được đường thì `422 ROUTING_FAILED`.

## 14. Những gì BE chưa có

| Chưa có | Hệ quả |
| ------- | ------ |
| Lịch sử hành trình | Không vẽ lại được đường xe đã đi, không tính được quãng đường thực tế |
| ETA tính lại theo vị trí thật | `etaAt` luôn là giờ dự kiến, không đổi khi xe chậm hoặc nhanh |
| Cảnh báo lệch tuyến hoặc quá tốc độ | Không có. `DEVIATION_OVER_50KM` trong đổi tuyến chỉ so quãng đường kế hoạch, không dùng GPS |
| Geofence lúc xuất phát | Giờ đi của chặng đến từ biên bản bàn giao hoặc từ giờ đến của chặng trước, không từ việc xe rời một vùng |
| Trạng thái GPS dùng chung giữa nhiều instance | Xem mục 11 |

## 15. Điều nên cân nhắc về sau

Ba điều tôi thấy khi rà code, **chưa làm gì**:

1. **Hai hàm Haversine** cùng tồn tại: `Geo.DistanceMeters` (dùng cho geofence, tìm Location gần, tuyến AIR/SEA) và `Coordinates.DistanceMeters` (dùng cho gắn tọa độ booking và sự cố). Kết quả như nhau, nên gộp thành một để sửa một chỗ.
2. **Sự cố tạo thêm `Location` loại `OTHER`** mỗi khi tọa độ không trùng Location nào trong 100 m. Danh sách Location có thể phình dần nếu màn hình quản lý không lọc loại này.
3. **Khóa Geoapify nằm trong `appsettings.json`** của repo. Repo đang private nên chấp nhận được, nhưng nếu repo mở rộng quyền thì nên chuyển sang biến môi trường hoặc kho bí mật.
