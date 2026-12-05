---
id: API-F4-XEM-TIEN-DO-HANH-TRINH
links:
  depends_on:
    - ref: BR-045
      why: "Mốc thời gian thực tế"
    - ref: BR-046
      why: "Trạng thái chặng"
    - ref: BR-048
      why: "Thông tin hồ sơ khi có RETURN"
  required_by:
    - ref: UC-63
      why: "API OT1–OT4: danh sách chuyến và các tab"
---
# API-F4-XEM-TIEN-DO-HANH-TRINH: 4. Xem tiến độ hành trình (UC-63)
Nguồn: archive/split-sources/api/flow4.md:504-813
Mã endpoint: OT1, OT2, OT3, OT4
## 4. Xem tiến độ hành trình (UC-63)

| #   | API                                        | Method & Endpoint                          | Role                         |
| --- | ------------------------------------------ | ------------------------------------------ | ---------------------------- |
| OT1 | Danh sách chuyến đang vận chuyển           | `GET /transports/ongoing`                  | LM, RC, TS                   |
| OT2 | Chuyến được phân công của tôi (Home mobile) | `GET /transports/assigned-to-me`           | DRV, ESC                     |
| OT3 | Tab 1: Tổng quan                           | `GET /transports/{transportId}/overview`   | LM, RC, TS, DRV, ESC, CUS    |
| OT4 | Tab 2: Các chặng + ranh giới bàn giao      | `GET /transports/{transportId}/segments`   | LM, RC, TS, DRV, ESC, CUS    |

Tab 3 là Mục 5 (HH1–HH3), Tab 4 là Mục 7 (GP1).

**Lấy `transportId` ở đâu:**

| Lối vào                                                           | Lấy `transportId` từ                                                                  |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Sidebar "Ongoing Transports" (LM, RC, TS)                         | OT1                                                                                   |
| Transport Plan Details, nút/tab "Live Progress" (LM, RC, TS)      | Flow 3 TP3 `transport.transportId`                                                    |
| Booking Details → "Tracking" (Customer)                           | Flow 1 B8 `transport.transportId` (có khi Booking `APPROVED`; xem R2 cho trạng thái)  |
| Menu chính di động (Driver, Escort)                               | OT2                                                                                   |

**Lỗi dùng chung (OT3, OT4, HH1–HH3, HO1, GP1):**

| HTTP | errorCode                  | Message                                                          |
| ---- | -------------------------- | ---------------------------------------------------------------- |
| 404  | `TRANSPORT_NOT_FOUND`      | Transport not found                                              |
| 409  | `INVALID_TRANSPORT_STATUS` | The transport has not started yet or has been cancelled (R2)     |
| 403  | `FORBIDDEN`                | You are not assigned to this transport                           |

### OT1. Danh sách chuyến đang vận chuyển

Screen §1. Chỉ Back Office. `status` mặc định `READY,IN_TRANSIT` (màn hình "đang vận chuyển"); `COMPLETED` chỉ hiện khi lọc.

`GET /api/v1/transports/ongoing`

| Query               | Type    | Bắt buộc | Mô tả                                                                                              |
| ------------------- | ------- | -------- | -------------------------------------------------------------------------------------------------- |
| `search`            | string  | No       | Khớp một phần, không phân biệt hoa thường: `transportCode`, `bookingCode`, `customerName`          |
| `status`            | string  | No       | CSV của `transport_status`, chỉ nhận `READY`, `IN_TRANSIT`, `COMPLETED`. Giá trị khác → `400`      |
| `hasActiveIncident` | boolean | No       | `true` = chỉ chuyến có `activeIncidentCount > 0`                                                   |
| `pageIndex`, `pageSize` | number | No    | Mặc định `0`, `20`                                                                                 |
| `sortBy`            | string  | No       | `departureAt:asc` (mặc định), `departureAt:desc`, `transportCode:asc`                              |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Ongoing transports retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "items": [
      {
        "transportId": "uuid",
        "transportCode": "TR-20261001-0005",
        "bookingId": "uuid",
        "bookingCode": "REQ-20261001-0005",
        "customerName": "Example Racing Club",
        "status": "IN_TRANSIT",
        "routeType": "PRIMARY",
        "currentSegment": {
          "routePlanRouteId": "uuid",
          "displayOrder": 2,
          "fromLocationName": "Lille Rest Stop",
          "toLocationName": "Calais BCP",
          "status": "IN_TRANSIT"
        },
        "horseCount": 4,
        "activeIncidentCount": 1,
        "departureAt": "2026-10-13T06:30:00Z"
      }
    ],
    "pageIndex": 0,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

`currentSegment` là `null` nếu chưa có chặng (không xảy ra khi Transport `READY`). `routeType` là `route_type` của chặng hiện tại. Lỗi riêng: `400 VALIDATION_ERROR` khi `status` ngoài tập cho phép.

### OT2. Chuyến được phân công của tôi

Dùng cho Escort Mobile Home Menu (screen §8) và Driver Home: hiển thị tên chuyến, chặng hiện tại, nút **[Xem chặng]**. Không phân trang (một người ít khi có hơn 1–2 chuyến cùng lúc).

`GET /api/v1/transports/assigned-to-me?status=READY,IN_TRANSIT`

| Query    | Type   | Bắt buộc | Mô tả                                                           |
| -------- | ------ | -------- | --------------------------------------------------------------- |
| `status` | string | No       | CSV `READY`, `IN_TRANSIT`, `COMPLETED`. Mặc định `READY,IN_TRANSIT` |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Assigned transports retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "items": [
      {
        "transportId": "uuid",
        "transportCode": "TR-20261001-0005",
        "bookingCode": "REQ-20261001-0005",
        "status": "IN_TRANSIT",
        "myRole": "ESCORT",
        "currentSegment": {
          "routePlanRouteId": "uuid",
          "displayOrder": 2,
          "fromLocationName": "Lille Rest Stop",
          "toLocationName": "Calais BCP",
          "status": "IN_TRANSIT",
          "isMine": true
        },
        "horseCount": 4,
        "departureAt": "2026-10-13T06:30:00Z",
        "etaAt": "2026-10-14T16:00:00Z"
      }
    ]
  }
}
```

`myRole` ∈ `DRIVER`, `ESCORT` (role của người gọi). `currentSegment.isMine` (`boolean`) cho biết người gọi có phải là Driver hoặc Escort phụ trách chính chặng hiện tại hay không (giúp app Driver nhận biết khi nào cần bật chia sẻ vị trí). Danh sách rỗng trả `items: []`. Role khác gọi → `403 FORBIDDEN`.

### OT3. Tab 1: Tổng quan

Screen §2, UC-63 bước 3. Một lần gọi cho cả thẻ chặng hiện tại, tóm tắt sức khỏe, hồ sơ pháp lý và sự cố đang xử lý.

`GET /api/v1/transports/{transportId}/overview`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport overview retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "IN_TRANSIT",
      "actualDepartureAt": "2026-10-13T06:30:00Z",
      "actualArrivalAt": null,
      "completedAt": null
    },
    "booking": {
      "bookingId": "uuid",
      "bookingCode": "REQ-20261001-0005",
      "customerName": "Example Racing Club",
      "originAddress": "Haras de Chantilly, Chantilly",
      "originCountry": "France",
      "destinationAddress": "Newmarket Stables, Newmarket",
      "destinationCountry": "United Kingdom"
    },
    "routeType": "PRIMARY",
    "routePlan": { "routePlanId": "uuid", "routePlanCode": "RP-20261003-0001", "status": "ACTIVE" },
    "currentSegment": {
      "routePlanRouteId": "uuid",
      "routePlanId": "uuid",
      "routePlanCode": "RP-20261003-0001",
      "sequenceNo": 2,
      "displayOrder": 2,
      "routeType": "PRIMARY",
      "transportMode": "ROAD",
      "fromLocation": { "locationId": "uuid", "locationName": "Lille Rest Stop", "locationType": "REST_STOP", "city": "Lille", "country": "France", "latitude": 50.6292, "longitude": 3.0573 },
      "toLocation": { "locationId": "uuid", "locationName": "Calais BCP", "locationType": "BORDER_GATE", "city": "Calais", "country": "France", "latitude": 50.9513, "longitude": 1.8587 },
      "distanceKm": 110.5,
      "status": "IN_TRANSIT",
      "isCurrent": true,
      "plannedDepartureAt": "2026-10-14T05:00:00Z",
      "plannedArrivalAt": "2026-10-14T07:30:00Z",
      "actualDepartureAt": "2026-10-14T05:10:00Z",
      "actualArrivalAt": null,
      "driver": { "employeeId": "uuid", "employeeCode": "EMP-2026-081", "fullName": "Tran Van Nam", "role": "DRIVER", "phone": "<PHONE_6>" },
      "escort": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai", "role": "ESCORT", "phone": "<PHONE_7>" },
      "isOutsourced": false,
      "provider": null,
      "vehicles": [{ "vehicleId": "uuid", "vehicleCode": "VH-0003", "licensePlate": "AB-123-CD" }],
      "note": null,
      "updatedAt": "2026-10-14T05:10:00Z"
    },
    "totalSegments": 4,
    "completedSegments": 1,
    "departureAt": "2026-10-13T06:30:00Z",
    "etaAt": "2026-10-14T16:00:00Z",
    "horseCount": 5,
    "horseHealthSummary": { "total": 5, "normal": 4, "observationRequired": 1, "atRisk": 0, "critical": 0, "noData": 0 },
    "complianceDossiers": [{ "complianceDossierId": "uuid", "dossierCode": "CDOS-20261002-0001", "dossierType": null, "status": "APPROVED" }],
    "activeIncidents": [
      {
        "incidentReportId": "uuid",
        "incidentCode": "INC-20261014-0001",
        "category": "HORSE_HEALTH",
        "severity": "MEDIUM",
        "status": "REPORTED",
        "title": "Horse refuses to eat",
        "occurredAt": "2026-10-14T06:20:00Z",
        "description": "Pegasus Thunder has not eaten since the last stop."
      }
    ],
    "canViewGpsTab": true
  }
}
```

- `canViewGpsTab`: `true` cho `LM`, `RC`, `TS`, `CUS`; `false` cho `DRV`, `ESC` (UC-66 AC-002). FE dựa vào cờ này để dựng 3 hay 4 tab, không tự suy từ role.
- `currentSegment`: chặng thuê ngoài thì `driver`/`escort` là `null`, `provider` có giá trị (UC-63 ALT-03). `null` nếu chưa có chặng. Đây là **Active `RoutePlanRoute`** (BR-046).
- `routeType`, `routePlan`: của `currentSegment`.
- `complianceDossiers`: mảng hồ sơ pháp lý của Transport (BR-048), `MAIN` trước rồi `EXTRA` (kèm nhãn "Bổ sung (quay đầu)"); mỗi hồ sơ một dòng `dossierCode` + `status`. **⏳ B-07:** `dossierType` luôn `null` và mảng có tối đa 1 phần tử tới khi DB đổi. Mảng rỗng nếu chưa có hồ sơ.
- Khi `activeIncidents = []` FE hiển thị nhãn xanh "Hành trình an toàn, không có sự cố ghi nhận." (UC-63 bước 3).
- `CUS`: `driver.phone`, `escort.phone`, `vehicles`, `note` bị ẩn (`phone: null`, `vehicles: []`, `note: null`); `activeIncidents` luôn trả `[]` (Customer xem chi tiết sự cố từ thông báo khi được phép).
- `etaAt` là `planned_arrival_at` chặng cuối (kế hoạch). ETA theo vị trí xe thuộc Tab 4 và do FE tính. `transport.actualDepartureAt` = thời điểm hoàn tất biên bản `PICKUP` (BR-045); `actualArrivalAt` = giờ ký biên bản `DELIVERY` (M7; GPS không ghi giờ này).

### OT4. Tab 2: Các chặng + ranh giới bàn giao

Screen §3. Mọi chặng của lộ trình hiệu lực (R3), kèm các ranh giới để hiển thị nút **[Create Handover Record]** / **[Xem biên bản bàn giao]** (UC-72).

`GET /api/v1/transports/{transportId}/segments`

**`200 OK`** — `segments[]` là [`TrackingSegment`](#34-trackingsegment-một-chặng-hiệu-lực), `handoverBoundaries[]` là [`HandoverBoundary`](#35-handoverboundary):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport segments retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "transportId": "uuid",
    "transportStatus": "IN_TRANSIT",
    "segments": [
      {
        "routePlanRouteId": "uuid-seg-1",
        "displayOrder": 1,
        "routeType": "PRIMARY",
        "status": "COMPLETED",
        "isCurrent": false,
        "actualDepartureAt": "2026-10-13T06:30:00Z",
        "actualArrivalAt": "2026-10-14T05:10:00Z",
        "note": null,
        "updatedAt": "2026-10-14T05:10:00Z",
        "…": "các field còn lại như TrackingSegment (mục 3.4)"
      },
      {
        "routePlanRouteId": "uuid-seg-2",
        "displayOrder": 2,
        "routeType": "PRIMARY",
        "status": "IN_TRANSIT",
        "isCurrent": true,
        "actualDepartureAt": "2026-10-14T05:10:00Z",
        "actualArrivalAt": null,
        "…": "…"
      },
      {
        "routePlanRouteId": "uuid-seg-3",
        "displayOrder": 3,
        "routeType": "PRIMARY",
        "status": "PLANNED",
        "isCurrent": false,
        "actualDepartureAt": null,
        "actualArrivalAt": null,
        "isOutsourced": true,
        "provider": { "transportProviderId": "uuid", "providerName": "EuroTunnel Le Shuttle", "serviceType": "SHUTTLE", "providerReference": "ET-884211" },
        "driver": null,
        "escort": null,
        "…": "…"
      }
    ],
    "handoverBoundaries": [
      {
        "boundaryNo": 1,
        "fromRoutePlanRouteId": null,
        "toRoutePlanRouteId": "uuid-seg-1",
        "location": { "locationName": "Haras de Chantilly", "address": "Chantilly", "country": "France" },
        "allowedHandoverTypes": ["PICKUP"],
        "existingHandover": { "handoverRecordId": "uuid", "handoverCode": "HO-20261013-0001", "handoverType": "PICKUP", "status": "COMPLETED" },
        "handoverRequired": true,
        "arrivalAt": null,
        "createModes": [],
        "canCreate": false
      },
      {
        "boundaryNo": 2,
        "fromRoutePlanRouteId": "uuid-seg-1",
        "toRoutePlanRouteId": "uuid-seg-2",
        "location": { "locationName": "Lille Rest Stop", "address": "Lille", "country": "France" },
        "allowedHandoverTypes": ["TRANSFER", "BORDER_HANDOVER"],
        "existingHandover": { "handoverRecordId": "uuid", "handoverCode": "HO-20261014-0002", "handoverType": "TRANSFER", "status": "COMPLETED" },
        "handoverRequired": true,
        "arrivalAt": "2026-10-14T05:10:00Z",
        "createModes": [],
        "canCreate": false
      }
    ]
  }
}
```

- Trạng thái chặng (`status`) là `PLANNED`, `IN_TRANSIT`, `COMPLETED` (⏳ B-06: DB chưa có cột, BE tạm suy). Màu: `COMPLETED` xám nhạt, `IN_TRANSIT` (`isCurrent`) xanh dương + nhãn "Đang di chuyển", `PLANNED` vàng. Chặng đang chạy chính là chặng `isCurrent` (Active `RoutePlanRoute`, BR-046).
- `actualDepartureAt`, `actualArrivalAt`, `updatedAt` do HO5 (mốc chính thức, ghi đè), HO7 và geofence GPS (tạm, chỉ ranh giới miễn biên bản) ghi (M1–M9). Ví dụ trên: chặng 1 kết thúc đúng lúc chặng 2 bắt đầu (`05:10`) vì cùng bằng giờ ký `TRANSFER`.
- **Ranh giới miễn biên bản** (`handoverRequired = false`, hai chặng cùng Driver): `allowedHandoverTypes = []`, `canCreate = false`, `existingHandover = null`. Driver cập nhật giờ đến bằng [HO7](#ho7-driver-xác-nhận-đã-đến-điểm-cuối-chặng-miễn-biên-bản) từ popup (không có nút ở Tab 2). **Không có** lịch sử cập nhật chặng và không có `lastUpdatedBy`, `gpsCoordinates` (BR-046).
- Chặng thuê ngoài (`isOutsourced = true`): hiển thị `provider` (tên hãng, `providerReference` là số chuyến bay/mã đặt phà). Ranh giới sang/từ chặng đó chỉ tạo được biên bản `CARRIER_HANDOVER` khi B-03 xong (hiện `allowedHandoverTypes = []`, `canCreate = false`).
- Mảng `segments` rỗng → `200` với `segments: []`, `handoverBoundaries: []`.

---
