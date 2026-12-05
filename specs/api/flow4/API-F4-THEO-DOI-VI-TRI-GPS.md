---
id: API-F4-THEO-DOI-VI-TRI-GPS
links:
  depends_on:
    - ref: BR-045
      why: "Geofence tự ghi nhận đến đích"
    - ref: BR-046
      why: "Không lưu dữ liệu GPS"
  required_by:
    - ref: UC-66
      why: "API GP1–GP3: bản đồ và gửi vị trí"
---
# API-F4-THEO-DOI-VI-TRI-GPS: 7. Theo dõi vị trí GPS (UC-66)
Nguồn: archive/split-sources/api/flow4.md:1123-1240
Mã endpoint: GP1, GP2, GP3
## 7. Theo dõi vị trí GPS (UC-66)

> **Không bị chặn bởi DB.** Theo BR-046, Driver gửi tọa độ mỗi **15 giây** và hệ thống **không lưu GPS vào CSDL**. BE nhận `latitude`/`longitude` ở GP2 để chạy các thủ tục nghiệp vụ (geofence bán kính 500 m, ghi `actual_arrival_at`), giữ **điểm mới nhất trong bộ nhớ** và **phát lại cho người đang xem qua WebSocket** (Mục 7.3). Vì vậy **không có `breadcrumb` trong API**: FE tự vẽ vệt từ các điểm nhận được từ lúc mở Tab 4 (Mục 7.4).

| #   | API                                       | Method & Endpoint                                            | Role                      | Trạng thái           |
| --- | ----------------------------------------- | ------------------------------------------------------------ | ------------------------- | -------------------- |
| GP1 | Tab 4: dữ liệu bản đồ (snapshot)          | `GET /transports/{transportId}/tracking` | LM, RC, TS, CUS, DRV/ESC được gán | ✅                   |
| GP2 | Driver gửi vị trí (15 giây/lần)           | `POST /transports/{transportId}/locations`                   | DRV                       | ✅                   |
| GP3 | Driver từ chối quyền vị trí               | `POST /transports/{transportId}/locations/permission-denied` | DRV                       | ✅                   |
| —   | Luồng vị trí realtime (WebSocket)         | Theo chuyến, Mục 7.3                                         | LM, RC, TS, CUS (của mình), DRV/ESC được gán | ✅                   |

Quy tắc: không dùng cảm biến IoT; vị trí do trình duyệt Driver gửi qua `navigator.geolocation.watchPosition` (UC-66 AC-001); Tab 4 **chỉ Desktop** (R16). `DRV`/`ESC` **được gán vào chuyến** (có chặng nội bộ của chuyến đó) được gọi GP1 và nối luồng WebSocket; `DRV`/`ESC` không được gán vẫn nhận `403 FORBIDDEN`.

### GP1. Tab 4: dữ liệu bản đồ (snapshot)

Screen §7. FE gọi **một lần** khi mở Tab 4 (và mỗi lần nối lại WebSocket) để có lộ trình quy hoạch, điểm xe gần nhất và điểm dừng kế tiếp; sau đó nhận điểm mới qua WebSocket, không poll.

`GET /api/v1/transports/{transportId}/tracking`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport tracking retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "transportId": "uuid",
    "transportStatus": "IN_TRANSIT",
    "plannedRoute": {
      "segments": [
        {
          "routePlanRouteId": "uuid-seg-1",
          "displayOrder": 1,
          "status": "COMPLETED",
          "transportMode": "ROAD",
          "fromLocation": { "locationId": "uuid", "locationName": "Haras de Chantilly", "locationType": "STABLE", "city": "Chantilly", "country": "France", "latitude": 49.1942, "longitude": 2.4631 },
          "toLocation": { "locationId": "uuid", "locationName": "Lille Rest Stop", "locationType": "REST_STOP", "city": "Lille", "country": "France", "latitude": 50.6292, "longitude": 3.0573 }
        }
      ]
    },
    "nextStop": { "locationId": "uuid", "locationName": "Calais BCP", "locationType": "BORDER_GATE", "city": "Calais", "country": "France", "latitude": 50.9513, "longitude": 1.8587 },
    "etaAt": "2026-10-14T16:00:00Z",
    "plannedRemainingDistanceKm": 262.4,
    "truck": { "latitude": 50.7011, "longitude": 2.9124, "headingDegrees": 312, "speedKmh": 78.5, "accuracyMeters": 12, "recordedAt": "2026-10-14T07:59:50Z", "routePlanRouteId": "uuid-seg-2" }
  }
}
```

| Field                        | Mô tả                                                                                                                                                                  |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plannedRoute.segments`      | Chặng hiệu lực theo `displayOrder`, kèm `LocationBrief` có tọa độ. FE tự vẽ đường bằng Geoapify (như Flow 3), đường liền màu xanh dương                                 |
| `nextStop`, `etaAt`          | `toLocation` của chặng hiện tại; `etaAt` là giờ dự kiến đến đích (kế hoạch, không phải ETA theo vị trí xe)                                                    |
| `plannedRemainingDistanceKm` | Tổng `distance_km` của các chặng chưa `COMPLETED` (**theo kế hoạch**, không phải khoảng cách còn lại thực tế)                                                           |
| `truck`                      | Điểm GP2 gần nhất giữ trong bộ nhớ BE, **chỉ là cặp `latitude`/`longitude`** (không gán `Location` gần nhất); `null` nếu chưa nhận điểm nào hoặc BE vừa khởi động lại |

Không có `breadcrumb`, `gpsSignal`, `distanceRemainingKm` (xem 7.4). `CUS`: GP1 không trả `note` nội bộ nên không cần ẩn thêm. Lỗi riêng: lỗi Mục 4.

### GP2. Driver gửi vị trí

UC-66 Main Flow bước 1. Gọi **mỗi 15 giây** khi chia sẻ vị trí đang bật (BR-046). **Không có gửi bù khi mất mạng**: điểm lỡ bị bỏ, khi có mạng lại FE gửi điểm hiện tại (UC-66 ALT-01: vẽ tiếp từ điểm có tín hiệu, không nội suy). BE **không lưu** điểm; tác dụng gồm: (1) phát tới người xem qua WebSocket, (2) giữ điểm mới nhất trong bộ nhớ, (3) chạy geofence bán kính 500 m, BE tự tính và tự điền, có thể ghi `RoutePlanRoute.actual_arrival_at` / `Transport.actual_arrival_at` (BR-045).

`POST /api/v1/transports/{transportId}/locations`

| Field              | Type   | Bắt buộc | Mô tả                                                          |
| ------------------ | ------ | -------- | -------------------------------------------------------------- |
| `latitude`         | number | Yes      | −90…90 (WGS84)                                                 |
| `longitude`        | number | Yes      | −180…180                                                       |
| `recordedAt`       | string | Yes      | Thời điểm đo trên thiết bị; không ở tương lai quá 5 phút       |
| `speedKmh`         | number | No       | ≥ 0                                                            |
| `headingDegrees`   | number | No       | 0–359                                                          |
| `accuracyMeters`   | number | No       | ≥ 0                                                            |
| `routePlanRouteId` | uuid   | No       | Mặc định chặng hiện tại của Transport                          |

**`200 OK` (chấp nhận điểm):** `{ "isSuccess": true, "code": 200, "message": "Location accepted", "value": { "serverTime": "2026-10-14T08:00:15Z", "arrival": null, "accepted": true } }`. Khi xe đang trong bán kính điểm cuối của chặng đang đi thì `arrival` có giá trị: ranh giới **miễn biên bản** → chỉ ở lần gọi làm xe **vừa vào** bán kính và BE tự ghi `actual_arrival_at` (M3a); ranh giới **cần biên bản** → BE không ghi, `arrivalAt = null` và `arrival` trả ở mọi lần gọi trong bán kính (FE chỉ mở popup một lần cho mỗi `fromRoutePlanRouteId`, M3b). Ví dụ (miễn biên bản): `"arrival": { "boundaryNo": 3, "fromRoutePlanRouteId": "uuid-seg-2", "toRoutePlanRouteId": "uuid-seg-3", "arrivalAt": "2026-10-14T15:40:05Z", "handoverRequired": false, "location": { "locationName": "Lille Rest Stop", "latitude": 50.6292, "longitude": 3.0573 }, "radiusMeters": 500, "existingHandover": null }` (`toRoutePlanRouteId = null` ở chặng cuối). `location` (điểm cuối chặng) và `radiusMeters` để FE tự tính khoảng cách xe tới điểm cuối chặng, dùng cho thông báo đếm ngược (M4); BE không dùng để khóa, việc khóa vẫn theo HO7. `existingHandover` (`{ handoverRecordId, status }` hoặc `null`) cho popup chọn nút đúng: chưa có → tạo (HO3), `PLANNED` → bắt đầu (HO4), `IN_PROGRESS` → mở biên bản.

**`200 OK` (bỏ qua điểm — không phải Driver của chặng hiện tại):**
Nếu người gọi là Driver được phân công vào Transport nhưng **không phải** `driverEmployeeId` của `currentSegment` (ví dụ Driver chặng 1 chưa tắt GPS sau khi ký `TRANSFER`, hoặc `currentSegment` là chặng thuê ngoài), BE trả `200 OK`: `{ "isSuccess": true, "code": 200, "message": "Location ignored", "value": { "serverTime": "2026-10-14T15:40:30Z", "arrival": null, "accepted": false, "reason": "NOT_CURRENT_SEGMENT_DRIVER" } }`. Khi `accepted = false`, BE **không** lưu điểm vào bộ nhớ `truck`, **không** phát WebSocket, **không** chạy geofence/`arrival` và **không** ghi giờ.

Điều kiện: Transport `IN_TRANSIT` (`409 INVALID_TRANSPORT_STATUS` nếu chưa/đã hết chuyến); người gọi là Driver được phân công (`403 FORBIDDEN`); `latitude`/`longitude` ngoài khoảng → `400 VALIDATION_ERROR`.

**Geofence (M3, M8):** khi điểm gửi lên nằm trong 500 m quanh `toLocation` của chặng đã đi (`actual_departure_at` có giá trị) và chặng đó **chưa có** `actual_arrival_at`: **chỉ khi ranh giới sau chặng miễn biên bản** (`handoverRequired = false`) BE ghi `actual_arrival_at = recordedAt` (không ghi đè giờ đã có) và ghi luôn `actual_departure_at` chặng kế bằng cùng giá trị, để chặng đó bắt đầu chạy geofence. Giờ này chỉ là **tạm**: Driver có thể ghi đè bằng [HO7](#ho7-driver-xác-nhận-đã-đến-điểm-cuối-chặng-miễn-biên-bản). Ranh giới **cần biên bản** (`handoverRequired = true`, gồm chặng cuối): **BE không ghi gì**, giờ chỉ do giờ ký biên bản (HO5, M6) quyết định. FE mở popup **một** lựa chọn khi `arrival != null`: `handoverRequired = false` → **Cập nhật giờ đến** (HO7); `handoverRequired = true` → **Tạo biên bản** (HO3). Không hiện cả hai.

### GP3. Driver từ chối quyền vị trí

UC-66 EXC-01. BE ghi `Notification` cho RC (bảng Thông báo), không lưu bảng nào; mỗi (Transport, Driver) chỉ gửi một lần trong 10 phút.

`POST /api/v1/transports/{transportId}/locations/permission-denied` — không có body. **`200 OK`** — `{ notified: true }`.

### 7.3. Luồng vị trí realtime (WebSocket)

Mỗi điểm GP2 hợp lệ được BE phát tới những người đang xem chuyến (LM, RC, TS và CUS của Booking) qua SignalR group theo `transportId`; payload:

```json
{
  "transportId": "uuid",
  "routePlanRouteId": "uuid-seg-2",
  "latitude": 50.7011,
  "longitude": 2.9124,
  "headingDegrees": 312,
  "speedKmh": 78.5,
  "accuracyMeters": 12,
  "recordedAt": "2026-10-14T07:59:50Z"
}
```

Customer chỉ nhận chuyến của mình; DRV/ESC không nối được. Payload không có ghi chú nội bộ.

### 7.4. Quy ước phía FE (không phải API)

- **Tín hiệu GPS:** FE tính từ `recordedAt` của điểm mới nhất và giờ hiện tại: `LIVE` (< 15 giây, xanh), `DELAYED` (15–30 giây, vàng), `LOST` (> 30 giây hoặc chưa có điểm nào, xám). Chưa có điểm nào: `LOST` + "Chưa có tín hiệu". Đây là giá trị hiển thị, không phải enum API/DB.
- **Vệt đường (nét đứt xanh nhạt):** FE nối các điểm nhận được từ lúc mở Tab 4; **không lưu, không có API lịch sử** (BR-046). Khi mất tín hiệu rồi có lại, bắt đầu nét mới từ điểm đầu tiên nhận lại, không nối thẳng qua đoạn mất sóng (UC-66 ALT-01).
- **Khoảng cách còn lại và ETA (HUD):** FE tính từ vị trí xe hiện tại tới `nextStop` và đích bằng Geoapify routing; BE chỉ trả `etaAt` kế hoạch.
- **Customer (ALT-02):** cùng dữ liệu, không có ghi chú nội bộ.

---

