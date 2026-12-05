---
id: API-F3-LOCATION-ROUTE-MASTER-MAP
links:
  required_by:
    - ref: UC-43
      why: "Danh mục Location và Route khi dựng chặng"
---
# API-F3-LOCATION-ROUTE-MASTER-MAP: 4. Location & Route master, Map
Nguồn: archive/split-sources/api/flow3.md:431-662
Mã endpoint: LOC1, LOC2, LOC3, LOC4, LOC5, ROT1, ROT2, ROT3, ROT4, ROT5
## 4. Location & Route master, Map

Dữ liệu master dùng cho Route Builder (SCR-F3-008, UC-43 bước 3) và bản đồ lộ trình (SCR-F3-032). Thuộc **Flow 3**: RC (`FLEET_ROUTE_COORDINATOR`) tạo/sửa/xóa trực tiếp trên bản đồ (không có UC/screen riêng); RC, LM, TS đọc để lập/xem RoutePlan.

| #    | API                | Method & Endpoint                | Role       |
| ---- | ------------------ | -------------------------------- | ---------- |
| LOC1 | Danh sách Location | `GET /locations`                 | RC, LM, TS |
| LOC2 | Chi tiết Location  | `GET /locations/{locationId}`    | RC, LM, TS |
| LOC3 | Tạo Location       | `POST /locations`                | RC         |
| LOC4 | Sửa Location       | `PUT /locations/{locationId}`    | RC         |
| LOC5 | Xóa mềm Location   | `DELETE /locations/{locationId}` | RC         |
| ROT1 | Danh sách Route    | `GET /routes`                    | RC, LM, TS |
| ROT2 | Chi tiết Route     | `GET /routes/{routeId}`          | RC, LM, TS |
| ROT3 | Tạo Route          | `POST /routes`                   | RC         |
| ROT4 | Sửa Route          | `PUT /routes/{routeId}`          | RC         |
| ROT5 | Xóa mềm Route      | `DELETE /routes/{routeId}`       | RC         |

**Nguyên tắc:**

- Mỗi Route có đúng **1 điểm đầu** (`fromLocation`) và **1 điểm đến** (`toLocation`), không có điểm giữa. Trạm dừng/BCP là `Location` nối giữa hai chặng của RoutePlan (R8).
- BE **không lưu và không trả geometry**. BE chỉ trả tọa độ của hai điểm; FE tự gọi Geoapify để vẽ đường nối.
- `distanceKm` và `estimatedDurationMinutes` của Route do BE tính khi tạo/sửa (gọi Geoapify Routing, chỉ với `ROAD`; `SEA/AIR` lấy theo quy tắc BE). FE không gửi tọa độ, `distanceKm`, `estimatedDurationMinutes`.
- Chỉ `FLEET_ROUTE_COORDINATOR` được ghi (LOC3–LOC5, ROT3–ROT5). Không mở quyền ghi cho LM/TS.
- Danh sách rỗng trả `200` với `items: []`. API sửa gửi `lastUpdatedAt` (lệch → `409 LOCATION_MODIFIED` / `409 ROUTE_MODIFIED`).
- Khả năng tiếp cận (pan/zoom bằng bàn phím, ARIA, popup) do FE xử lý; FE tự dựng text summary từ Location/Route response và dùng `GET /locations`, `GET /routes` làm danh sách dự phòng. Không có endpoint `accessible-summary`.

**Lỗi dùng chung của mục này:**

| HTTP | errorCode                    | Khi nào                                                         |
| ---- | ---------------------------- | --------------------------------------------------------------- |
| 400  | `INVALID_COORDINATES`        | Latitude/longitude không hợp lệ                                 |
| 404  | `LOCATION_NOT_FOUND`         | Không tìm thấy Location (hoặc đã xóa mềm)                       |
| 404  | `ROUTE_NOT_FOUND`            | Không tìm thấy Route                                            |
| 409  | `LOCATION_MODIFIED`          | Location đã bị sửa trước đó                                     |
| 409  | `ROUTE_MODIFIED`             | Route đã bị sửa trước đó                                        |
| 409  | `LOCATION_NAME_DUPLICATED`   | Location trùng theo rule BE                                     |
| 409  | `ROUTE_DUPLICATED`           | Route trùng `fromLocationId` + `toLocationId` + `transportMode` |
| 409  | `LOCATION_IN_USE`            | Location đang được Route sử dụng                                |
| 409  | `ROUTE_IN_USE`               | Route đang được RoutePlan sử dụng                               |
| 422  | `UNSUPPORTED_TRANSPORT_MODE` | Geoapify không hỗ trợ mode                                      |
| 422  | `ROUTING_FAILED`             | Không tính được distance/duration từ Geoapify                   |
| 429  | `MAP_PROVIDER_RATE_LIMITED`  | Geoapify rate limit                                             |
| 500  | `MAP_PROVIDER_ERROR`         | Geoapify/backend provider lỗi                                   |

### LOC1. Danh sách Location

`GET /api/v1/locations?pageIndex=1&pageSize=20&search=calais&country=FR&locationType=BORDER_GATE`

| Query                   | Type   | Bắt buộc | Mô tả                       |
| ----------------------- | ------ | -------- | --------------------------- |
| `search`                | string | No       | Theo `locationName`, `city` |
| `country`               | string | No       |                             |
| `locationType`          | string | No       | `location_type`             |
| `pageIndex`, `pageSize` | number | No       | Mặc định `1`, `20`          |

**`200 OK`** — chỉ trả `is_deleted = false`.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Locations retrieved successfully",
  "value": {
    "items": [
      {
        "locationId": "uuid",
        "locationName": "Calais BCP",
        "locationType": "BORDER_GATE",
        "address": "Calais",
        "city": "Calais",
        "stateProvince": "Hauts-de-France",
        "country": "FR",
        "latitude": 50.9513,
        "longitude": 1.8587,
        "locationNote": "Main border control point",
        "updatedAt": "2026-10-08T09:00:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### LOC2. Chi tiết Location

`GET /api/v1/locations/{locationId}` — `value` cùng cấu trúc một phần tử `items` của LOC1.

### LOC3. Tạo Location

`POST /api/v1/locations` — role `FLEET_ROUTE_COORDINATOR`.

```json
{
  "locationName": "Calais BCP",
  "locationType": "BORDER_GATE",
  "address": "Calais",
  "city": "Calais",
  "stateProvince": "Hauts-de-France",
  "country": "FR",
  "latitude": 50.9513,
  "longitude": 1.8587,
  "locationNote": "Main border control point"
}
```

**`201 Created`** — `value` cùng cấu trúc LOC2.

Validation: `locationName` bắt buộc (≤ 200); `country` bắt buộc; `latitude` bắt buộc (-90…90); `longitude` bắt buộc (-180…180); `locationType` nếu có thuộc `CITY, BORDER_GATE, AIRPORT, SEAPORT, STABLE, REST_STOP, OTHER`; trùng theo rule BE → `409 LOCATION_NAME_DUPLICATED`.

### LOC4. Sửa Location

`PUT /api/v1/locations/{locationId}` — role `FLEET_ROUTE_COORDINATOR`. Body như LOC3 kèm `lastUpdatedAt` (bắt buộc).

**`200 OK`** — `value`: `{ "locationId": "uuid", "updatedAt": "2026-10-08T10:00:00Z" }`.

### LOC5. Xóa mềm Location

`DELETE /api/v1/locations/{locationId}` — role `FLEET_ROUTE_COORDINATOR`. Location đang được Route sử dụng → `409 LOCATION_IN_USE`.

**`200 OK`** — `value`: `{ "locationId": "uuid", "deletedAt": "2026-10-08T10:00:00Z" }`.

### ROT1. Danh sách Route

`GET /api/v1/routes?fromLocationId={uuid}&toLocationId={uuid}&transportMode=ROAD&pageIndex=1&pageSize=20&search=Paris`

| Query                            | Type   | Bắt buộc | Mô tả                    |
| -------------------------------- | ------ | -------- | ------------------------ |
| `fromLocationId`, `toLocationId` | uuid   | No       |                          |
| `transportMode`                  | string | No       | `ROAD`, `SEA`, `AIR`     |
| `search`                         | string | No       | `routeCode`, `routeName` |
| `pageIndex`, `pageSize`          | number | No       | Mặc định `1`, `20`       |

**`200 OK`** — chỉ trả `is_deleted = false`.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Routes retrieved successfully",
  "value": {
    "items": [
      {
        "routeId": "uuid",
        "routeCode": "RT-PAR-CAL-ROAD",
        "routeName": "Paris - Calais",
        "transportMode": "ROAD",
        "fromLocation": {
          "locationId": "uuid",
          "locationName": "Paris Stable",
          "locationType": "STABLE",
          "city": "Paris",
          "country": "FR",
          "latitude": 48.8566,
          "longitude": 2.3522
        },
        "toLocation": {
          "locationId": "uuid",
          "locationName": "Calais BCP",
          "locationType": "BORDER_GATE",
          "city": "Calais",
          "country": "FR",
          "latitude": 50.9513,
          "longitude": 1.8587
        },
        "distanceKm": 290.5,
        "estimatedDurationMinutes": 225,
        "routeNote": "Primary road route",
        "updatedAt": "2026-10-08T09:00:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### ROT2. Chi tiết Route

`GET /api/v1/routes/{routeId}` — `value` cùng cấu trúc một phần tử `items` của ROT1.

### ROT3. Tạo Route

`POST /api/v1/routes` — role `FLEET_ROUTE_COORDINATOR`.

```json
{
  "fromLocationId": "uuid",
  "toLocationId": "uuid",
  "routeName": "Paris - Calais",
  "transportMode": "ROAD",
  "routeNote": "Primary road route"
}
```

BE xử lý: (1) kiểm tra trùng `fromLocationId + toLocationId + transportMode` → `409 ROUTE_DUPLICATED`; (2) lấy hai Location trong DB (không tồn tại/đã xóa mềm → `404 LOCATION_NOT_FOUND`) và lấy tọa độ từ DB, không nhận tọa độ từ FE; (3) gọi Geoapify Routing (chỉ `ROAD`) để lấy `distanceKm`, `estimatedDurationMinutes`; (4) lưu Route, không lưu geometry.

Validation: `fromLocationId`, `toLocationId` bắt buộc và khác nhau; `transportMode` bắt buộc (`ROAD`, `SEA`, `AIR`).

**`201 Created`** — `value` cùng cấu trúc ROT2.

### ROT4. Sửa Route

`PUT /api/v1/routes/{routeId}` — role `FLEET_ROUTE_COORDINATOR`.

```json
{
  "lastUpdatedAt": "2026-10-08T09:00:00Z",
  "fromLocationId": "uuid",
  "toLocationId": "uuid",
  "routeName": "Lyon - Calais Main Route",
  "transportMode": "ROAD",
  "routeNote": "Updated note"
}
```

`fromLocationId`, `toLocationId`, `routeName`, `transportMode`, `routeNote` đều optional (chỉ cập nhật field có trong request); nếu gửi location, BE lấy lại tọa độ và tính lại `distanceKm`, `estimatedDurationMinutes`; hai ID phải khác nhau.

**`200 OK`** — `value`: `{ "routeId": "uuid", "updatedAt": "2026-10-08T10:00:00Z" }`.

### ROT5. Xóa mềm Route

`DELETE /api/v1/routes/{routeId}` — role `FLEET_ROUTE_COORDINATOR`. Route đang được RoutePlan sử dụng → `409 ROUTE_IN_USE`.

**`200 OK`** — `value`: `{ "routeId": "uuid", "deletedAt": "2026-10-08T10:00:00Z" }`.

---

