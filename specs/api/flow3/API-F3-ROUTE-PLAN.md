---
id: API-F3-ROUTE-PLAN
links:
  required_by:
    - ref: UC-43
      why: "API RP1: tạo Route Plan"
    - ref: UC-47
      why: "API RP1: tạo lộ trình BACKUP"
    - ref: UC-48
      why: "API RP2, RP3: danh sách và chi tiết Route Plan"
    - ref: UC-49
      why: "API RP4, RP8: sửa lộ trình, đổi xe"
    - ref: UC-50
      why: "API RP5: hủy Route Plan"
    - ref: UC-58
      why: "API RP8: đổi xe giữa chuyến"
    - ref: UC-62
      why: "API RP8: đổi xe giữa chặng"
---
# API-F3-ROUTE-PLAN: 9. Route Plan (UC-43, UC-47 → UC-50)
Nguồn: archive/split-sources/api/flow3.md:1651-2314
Mã endpoint: RP1, RP2, RP3, RP4, RP5, RP6, RP8
## 9. Route Plan (UC-43, UC-47 → UC-50)

| #   | API                               | Method & Endpoint                                     | Role                              |
| --- | --------------------------------- | ----------------------------------------------------- | --------------------------------- |
| RP1 | Tạo Route Plan (chính / dự phòng / quay về) | `POST /transport-plans/{transportPlanId}/route-plans` | RC (PRIMARY, BACKUP, RETURN); LM (BACKUP, RETURN) |
| RP2 | Danh sách Route Plan của plan     | `GET /transport-plans/{transportPlanId}/route-plans`  | RC, LM, TS                        |
| RP3 | Chi tiết Route Plan               | `GET /route-plans/{routePlanId}`                      | RC, LM, TS                        |
| RP4 | Sửa Route Plan                    | `PUT /route-plans/{routePlanId}`                      | RC (PRIMARY, BACKUP, RETURN); LM (BACKUP, RETURN) |
| RP5 | Hủy Route Plan                    | `POST /route-plans/{routePlanId}/cancel`              | RC; LM (BACKUP)                   |
| RP6 | Xuất PDF                          | `GET /route-plans/{routePlanId}/export`               | RC, LM                            |

> RP7 (TS xác nhận pháp lý) ở [Mục 10](#10-xác-nhận-pháp-lý-của-ts-uc-43-uc-49). Không còn bước Manager duyệt riêng.

**Lỗi dùng chung:**

| HTTP | errorCode                                                      | Message                                                                                                                                       | Dùng ở    |
| ---- | -------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| 404  | `TRANSPORT_PLAN_NOT_FOUND`                                     | Transport Plan not found                                                                                                                      | RP1, RP2  |
| 404  | `ROUTE_PLAN_NOT_FOUND`                                         | Route Plan not found                                                                                                                          | RP3 → RP6 |
| 404  | `ROUTE_NOT_FOUND` / `LOCATION_NOT_FOUND` / `VEHICLE_NOT_FOUND` | Route / Location / Vehicle not found                                                                                                          | RP1, RP4  |
| 409  | `PRIMARY_ROUTE_PLAN_EXISTS`                                    | A primary route plan already exists for this transport plan                                                                                   | RP1       |
| 409  | `PRIMARY_ROUTE_PLAN_REQUIRED`                                  | A backup route plan requires an existing primary route plan                                                                                   | RP1       |
| 409  | `DOSSIER_NOT_APPROVED`                                         | A return route plan requires an approved compliance dossier (Transport is in transit)                                                         | RP1, EC2  |
| 409  | `RETURN_ROUTE_PLAN_EXISTS`                                     | A return route plan already exists for this transport plan                                                                                    | RP1       |
| 409  | `TRANSPORT_NOT_IN_TRANSIT`                                     | A return route plan can only be created while the transport is in transit                                                                     | RP1, EC1–EC3 |
| 409  | `IDENTICAL_CONTINGENCY_ROUTE`                                  | Contingency route cannot be identical to the primary route. Please select alternative waypoints or border checkpoints.                        | RP1, RP4  |
| 422  | `BACKUP_NOT_ANCHORED`                                          | The backup route must start and end at the same locations as the primary route                                                                | RP1, RP4  |
| 422  | `BACKUP_SEGMENT_MISMATCH`                                      | A primary segment in the backup route must match a segment of the primary route                                                               | RP1, RP4  |
| 409  | `INVALID_ROUTE_PLAN_STATUS`                                    | This action cannot be performed while the route plan is in {status} status                                                                    | RP4, RP5  |
| 409  | `RETURN_NOT_APPROVED`                                          | A return route plan cannot be submitted for legal review before the Logistics Manager approves it (EC2)                                       | RP4       |
| 409  | `RETURN_ALREADY_APPROVED`                                      | An approved return route plan cannot be cancelled                                                                                             | RP5       |
| 409  | `ROUTE_LOCKED`                                                 | Transport is currently in transit. Please use Emergency Route Change (UC-58) for in-transit modifications.                                    | RP4       |
| 409  | `ROUTE_PLAN_MODIFIED`                                          | The route plan was just modified. Please reload the page                                                                                      | RP4, RP5  |
| 409  | `VEHICLE_SCHEDULE_CONFLICT`                                    | A selected vehicle is already assigned to another Transport during this time slot                                                                                  | RP1, RP4  |
| 422  | `DEPOSIT_REQUIRED`                                             | The deposit must be paid before a route plan can be created                                                                                   | RP1       |
| 422  | `SEGMENT_NOT_CONTINUOUS`                                       | Segments must be continuous: each segment must start where the previous one ends                                                              | RP1, RP4  |
| 422  | `SEGMENT_REQUIRES_OUTSOURCING`                                 | Sea and air segments must be outsourced to a transport provider                                                                               | RP1, RP4  |
| 422  | `VEHICLE_UNAVAILABLE`                                          | The vehicle is not available (status / expired registration or insurance)                                                                     | RP1, RP4  |
| 422  | `VEHICLE_CAPACITY_EXCEEDED`                                    | Total vehicle capacity is lower than the number of horses in the booking                                                                      | RP1, RP4  |
| 422  | `OUTSOURCED_SEGMENT`                                           | An outsourced segment cannot have vehicles, driver or escort                                                                                  | RP1, RP4  |
| 422  | `PROVIDER_MODE_MISMATCH`                                       | The provider does not support the transport mode of this segment                                                                              | RP1, RP4  |

### 9.1. Cấu trúc `segments[]` khi tạo/sửa

| Field                             | Type   | Bắt buộc     | Mô tả                                                                                             |
| --------------------------------- | ------ | ------------ | ------------------------------------------------------------------------------------------------- |
| `sequenceNo`                      | number | Yes          | Liền từ 1                                                                                         |
| `routeType`                       | string | No           | `PRIMARY` \| `BACKUP` (RoutePlan `RETURN`: luôn `RETURN`). Bỏ trống: RP1 lấy theo `routeType` của request, RP4 giữ loại của chặng cùng `sequenceNo` |
| `routeId`                         | uuid   | Có điều kiện | Route master có sẵn. **Hoặc** dùng 3 field dưới (R13)                                             |
| `fromLocationId` / `toLocationId` | uuid   | Có điều kiện | Khi không gửi `routeId`                                                                           |
| `transportMode`                   | string | Có điều kiện | Khi không gửi `routeId`                                                                           |
| `plannedDepartureAt`              | string | Yes          |                                                                                                   |
| `plannedArrivalAt`                | string | Yes          | Sau `plannedDepartureAt`                                                                          |
| `vehicleIds`                      | uuid[] | No           | Chỉ chặng nội bộ; ≥ 1 khi `SUBMIT_FOR_LEGAL_REVIEW`                                               |
| `outsourcing`                     | object | No           | Chặng thuê ngoài: `{ transportProviderId, note }` (UC-43 bước 4). Có field này ⇒ chặng thuê ngoài |
| `note`                            | string | No           | Ví dụ "BCP Calais"                                                                                |

> Trạm dừng nghỉ/BCP **không** là mảng riêng: chúng là `Location` nối giữa 2 chặng liên tiếp, thời gian dừng = khoảng cách giữa `plannedArrivalAt` chặng trước và `plannedDepartureAt` chặng sau.

### RP1. Tạo Route Plan (chính / dự phòng)

UC-43 (PRIMARY), UC-47 (BACKUP) và UC-58 (RETURN, R17). `route_type` đặt theo từng chặng (`segments[].routeType`); bỏ trống thì lấy `routeType` của request (R11). `routeType` = `PRIMARY` thì mọi chặng phải `PRIMARY`; `BACKUP` thì phải có ít nhất một chặng `BACKUP` (các chặng còn lại `PRIMARY` hoặc `BACKUP`); `RETURN` thì mọi chặng `RETURN`; vi phạm → `400 VALIDATION_ERROR`.

`POST /api/v1/transport-plans/{transportPlanId}/route-plans`

Điều kiện: Booking `APPROVED`; `TransportPlan.status = APPROVED` (R3). BACKUP yêu cầu đã có PRIMARY chưa hủy và là lộ trình **đầy đủ** cùng điểm đầu/cuối với primary (R16). **Tạo BACKUP không đụng `ComplianceDossier`** (không còn `DOSSIER_LOCKED`); BACKUP được xác nhận cùng PRIMARY ở RP7 (mục 2.2). **RETURN** (R17): RC hoặc LM đều được tạo khi `Transport.status = IN_TRANSIT`, đã có PRIMARY, CDos `APPROVED`, chưa có RETURN ở trạng thái khác `CANCELLED`/`REJECTED_BY_MANAGER`; **không** đổi CDos và không thông báo TS; khi RC tạo thì thông báo LM (`URGENT`); `action = SUBMIT_FOR_LEGAL_REVIEW` với RETURN → `400 VALIDATION_ERROR`.

| Field              | Type   | Bắt buộc               | Mô tả                                                                                                           |
| ------------------ | ------ | ---------------------- | --------------------------------------------------------------------------------------------------------------- |
| `routeType`        | string | Yes                    | `PRIMARY` \| `BACKUP` \| `RETURN`                                                                              |
| `segments`         | array  | Yes                    | ≥ 1 chặng, [9.1](#91-cấu-trúc-segments-khi-tạosửa)                                                              |
| `routeNote`        | string | Khi `BACKUP`, `RETURN` | Ghi chú; với BACKUP là lý do lập dự phòng, với RETURN là lý do quay đầu khẩn cấp (≥ 10 ký tự)                    |
| `incidentReportId` | uuid   | No (chỉ `RETURN`)      | Sự cố gắn với yêu cầu RETURN. Có thì BE kiểm cùng Transport và còn `REPORTED`/`PENDING` (`422 INVALID_INCIDENT_STATUS`), rồi chuyển `REPORTED → PENDING` |
| `action`           | string | Yes                    | `SAVE_DRAFT` (→ `DRAFT`, không báo TS) \| `SUBMIT_FOR_LEGAL_REVIEW` (vẫn `DRAFT`, notify TS). RETURN chỉ dùng `SAVE_DRAFT` |

```json
{
  "routeType": "PRIMARY",
  "segments": [
    {
      "sequenceNo": 1,
      "routeId": "uuid",
      "plannedDepartureAt": "2026-10-27T06:00:00Z",
      "plannedArrivalAt": "2026-10-27T08:00:00Z",
      "vehicleIds": ["uuid"],
      "note": "Stable to CDG cargo"
    },
    {
      "sequenceNo": 2,
      "fromLocationId": "uuid",
      "toLocationId": "uuid",
      "transportMode": "AIR",
      "plannedDepartureAt": "2026-10-27T14:00:00Z",
      "plannedArrivalAt": "2026-10-27T15:30:00Z",
      "outsourcing": {
        "transportProviderId": "uuid",
        "note": "Lufthansa Cargo"
      },
      "note": "Air leg CDG-LHR"
    },
    {
      "sequenceNo": 3,
      "routeId": "uuid",
      "plannedDepartureAt": "2026-10-27T17:00:00Z",
      "plannedArrivalAt": "2026-10-27T19:30:00Z",
      "vehicleIds": ["uuid"],
      "note": "LHR to Newmarket Stables"
    }
  ],
  "routeNote": "Direct air route",
  "action": "SUBMIT_FOR_LEGAL_REVIEW"
}
```

**`201 Created`** — `value` là object [`RoutePlan`](#36-routeplan) đầy đủ:

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Route plan created successfully",
  "value": {
    "routePlanId": "uuid",
    "routePlanCode": "RP-20261001-0001",
    "transportPlanId": "uuid",
    "bookingId": "uuid",
    "bookingCode": "REQ-20261001-0005",
    "routeType": "PRIMARY",
    "status": "DRAFT",
    "isCrossBorder": true,
    "totalDistanceKm": 612.4,
    "estimatedDurationMinutes": 750,
    "plannedDepartureAt": "2026-10-27T06:00:00Z",
    "plannedArrivalAt": "2026-10-27T19:30:00Z",
    "segments": [
      {
        "routePlanRouteId": "uuid",
        "sequenceNo": 1,
        "routeType": "PRIMARY",
        "route": {
          "routeId": "uuid",
          "routeCode": "RT-STB-CDG-ROAD",
          "routeName": "Paris Stable - CDG Cargo",
          "transportMode": "ROAD",
          "distanceKm": 48.2,
          "estimatedDurationMinutes": 110
        },
        "fromLocation": {
          "locationId": "uuid",
          "locationName": "Paris Stable",
          "locationType": "STABLE",
          "city": "Paris",
          "country": "FR"
        },
        "toLocation": {
          "locationId": "uuid",
          "locationName": "Paris CDG Airport",
          "locationType": "AIRPORT",
          "city": "Paris",
          "country": "FR"
        },
        "plannedDepartureAt": "2026-10-27T06:00:00Z",
        "plannedArrivalAt": "2026-10-27T08:00:00Z",
        "actualDepartureAt": null,
        "actualArrivalAt": null,
        "status": "PENDING",
        "dwellAfterMinutes": 360,
        "isOutsourced": false,
        "vehicles": [
          {
            "vehicleId": "uuid",
            "vehicleCode": "VEH-ROAD-005",
            "vehicleName": "Horse Truck 05",
            "licensePlate": "29C-99988",
            "transportMode": "ROAD",
            "capacityHorses": 6
          }
        ],
        "outsourcing": null,
        "driver": null,
        "escort": null,
        "note": "Stable to CDG cargo"
      },
      {
        "routePlanRouteId": "uuid",
        "sequenceNo": 2,
        "routeType": "PRIMARY",
        "route": {
          "routeId": "uuid",
          "routeCode": "RT-CDG-LHR-AIR",
          "routeName": "CDG - LHR",
          "transportMode": "AIR",
          "distanceKm": 350.0,
          "estimatedDurationMinutes": 90
        },
        "fromLocation": {
          "locationId": "uuid",
          "locationName": "Paris CDG Airport",
          "locationType": "AIRPORT",
          "city": "Paris",
          "country": "FR"
        },
        "toLocation": {
          "locationId": "uuid",
          "locationName": "London Heathrow",
          "locationType": "AIRPORT",
          "city": "London",
          "country": "GB"
        },
        "plannedDepartureAt": "2026-10-27T14:00:00Z",
        "plannedArrivalAt": "2026-10-27T15:30:00Z",
        "actualDepartureAt": null,
        "actualArrivalAt": null,
        "status": "PENDING",
        "dwellAfterMinutes": 90,
        "isOutsourced": true,
        "vehicles": [],
        "outsourcing": {
          "provider": {
            "transportProviderId": "uuid",
            "providerCode": "PRV-LUFTHANSA-01",
            "providerName": "Lufthansa Cargo",
            "status": "ACTIVE",
            "supportedModes": ["AIR"]
          }
        },
        "driver": null,
        "escort": null,
        "note": "Air leg CDG-LHR"
      },
      {
        "routePlanRouteId": "uuid",
        "sequenceNo": 3,
        "routeType": "PRIMARY",
        "route": {
          "routeId": "uuid",
          "routeCode": "RT-LHR-NMK-ROAD",
          "routeName": "LHR - Newmarket",
          "transportMode": "ROAD",
          "distanceKm": 214.2,
          "estimatedDurationMinutes": 150
        },
        "fromLocation": {
          "locationId": "uuid",
          "locationName": "London Heathrow",
          "locationType": "AIRPORT",
          "city": "London",
          "country": "GB"
        },
        "toLocation": {
          "locationId": "uuid",
          "locationName": "Newmarket Stables",
          "locationType": "STABLE",
          "city": "Newmarket",
          "country": "GB"
        },
        "plannedDepartureAt": "2026-10-27T17:00:00Z",
        "plannedArrivalAt": "2026-10-27T19:30:00Z",
        "actualDepartureAt": null,
        "actualArrivalAt": null,
        "status": "PENDING",
        "dwellAfterMinutes": null,
        "isOutsourced": false,
        "vehicles": [
          {
            "vehicleId": "uuid",
            "vehicleCode": "VEH-ROAD-006",
            "vehicleName": "Horse Truck 06",
            "licensePlate": "GB-HT-0006",
            "transportMode": "ROAD",
            "capacityHorses": 6
          }
        ],
        "outsourcing": null,
        "driver": null,
        "escort": null,
        "note": "LHR to Newmarket Stables"
      }
    ],
    "isPersonnelComplete": false,
    "legalReview": null,
    "branchSequenceNo": null,
    "branchLocation": null,
    "routeNote": "Direct air route",
    "createdAt": "2026-10-08T08:00:00Z",
    "updatedAt": "2026-10-08T08:00:00Z"
  }
}
```

**Backup (UC-47).** Ví dụ request thay toàn tuyến (qua Dunkirk):

```json
{
  "routeType": "BACKUP",
  "segments": [
    {
      "sequenceNo": 1,
      "routeId": "uuid",
      "plannedDepartureAt": "2026-10-27T06:00:00Z",
      "plannedArrivalAt": "2026-10-27T11:00:00Z",
      "vehicleIds": ["uuid"],
      "note": "BCP Dunkirk"
    },
    {
      "sequenceNo": 2,
      "fromLocationId": "uuid",
      "toLocationId": "uuid",
      "transportMode": "SEA",
      "plannedDepartureAt": "2026-10-27T12:00:00Z",
      "plannedArrivalAt": "2026-10-27T18:00:00Z",
      "outsourcing": {
        "transportProviderId": "uuid",
        "note": "Dunkirk to UK"
      }
    }
  ],
  "routeNote": "Backup in case Heathrow cargo apron is congested (via Dunkirk)",
  "action": "SAVE_DRAFT"
}
```

Response `201` cùng cấu trúc, `routeType: "BACKUP"`, `status: "DRAFT"`, `branchSequenceNo` và `branchLocation` (điểm rẽ). Với BACKUP hỗn hợp, `segments[]` gồm các chặng `PRIMARY` giữ nguyên từ lộ trình chính và các chặng `BACKUP` ở đoạn thay thế. Khi `SUBMIT_FOR_LEGAL_REVIEW` hệ thống notify TS (UC-47 bước 7, AC-002).

**Return (UC-58 EXC-01, R17).** Cùng cấu trúc request với `"routeType": "RETURN"` và `"action": "SAVE_DRAFT"`; `routeNote` là lý do (có thể gửi thêm `incidentReportId`). Response `201` cùng cấu trúc, `routeType: "RETURN"`, `status: "DRAFT"`. Đây chính là yêu cầu gửi LM; LM duyệt ở [EC2](#12-thay-đổi-lộ-trình-khẩn-cấp-uc-58).

### RP2. Danh sách Route Plan của Transport Plan

UC-48 (chuyển tab tuyến chính / dự phòng), UC-47 (danh sách dự phòng, SCR-F3-013).

`GET /api/v1/transport-plans/{transportPlanId}/route-plans?routeType=BACKUP&includeCancelled=false`

| Query              | Type    | Bắt buộc | Mô tả                                                                                        |
| ------------------ | ------- | -------- | -------------------------------------------------------------------------------------------- |
| `routeType`        | string  | No       | `PRIMARY` \| `BACKUP` \| `RETURN` (suy ra từ `route_type` các chặng, R11); bỏ trống = tất cả |
| `status`           | string  | No       | `RoutePlanStatus`                                                                            |
| `includeCancelled` | boolean | No       | Mặc định `false` (ẩn cả `CANCELLED` và `REJECTED_BY_MANAGER`; `true` để hiện lại)          |

**`200 OK`** — không phân trang (một plan chỉ có vài phương án).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Route plans retrieved successfully",
  "value": {
    "items": [
      {
        "routePlanId": "uuid",
        "routePlanCode": "RP-20261001-0001",
        "routeType": "PRIMARY",
        "status": "DRAFT",
        "totalDistanceKm": 612.4,
        "estimatedDurationMinutes": 750,
        "segmentCount": 3,
        "isPersonnelComplete": false,
        "branchSequenceNo": null,
        "branchLocation": null,
        "routeNote": "Direct air route",
        "updatedAt": "2026-10-08T08:00:00Z"
      },
      {
        "routePlanId": "uuid",
        "routePlanCode": "RP-20261001-0002",
        "routeType": "BACKUP",
        "status": "DRAFT",
        "totalDistanceKm": 340.0,
        "estimatedDurationMinutes": 720,
        "segmentCount": 2,
        "isPersonnelComplete": false,
        "branchSequenceNo": 2,
        "branchLocation": { "locationId": "uuid", "locationName": "Dunkirk Port", "locationType": "SEAPORT", "city": "Dunkirk", "country": "FR", "latitude": 51.0343, "longitude": 2.3768 },
        "routeNote": "Backup via Dunkirk",
        "updatedAt": "2026-10-08T09:00:00Z"
      }
    ]
  }
}
```

Chưa có route nào → `200`, `items: []` (FE hiển thị "This booking does not have a Route Plan created yet. Please create a Route Plan first.", UC-48 EXC-01).

### RP3. Chi tiết Route Plan

UC-48. Dữ liệu cho bản đồ + timeline (SCR-F3-009, SCR-F3-032).

`GET /api/v1/route-plans/{routePlanId}`

**`200 OK`** — `value` là object [`RoutePlan`](#36-routeplan) đầy đủ như response `201` của RP1, bổ sung `legalReview` khi TS đã xác nhận:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Route plan retrieved successfully",
  "value": {
    "routePlanId": "uuid",
    "routePlanCode": "RP-20261001-0001",
    "transportPlanId": "uuid",
    "bookingId": "uuid",
    "bookingCode": "REQ-20261001-0005",
    "routeType": "PRIMARY",
    "status": "CONFIRMED",
    "isCrossBorder": true,
    "totalDistanceKm": 612.4,
    "estimatedDurationMinutes": 750,
    "plannedDepartureAt": "2026-10-27T06:00:00Z",
    "plannedArrivalAt": "2026-10-27T19:30:00Z",
    "segments": ["…cùng cấu trúc Segment như RP1…"],
    "isPersonnelComplete": false,
    "legalReviewRequested": false,
    "legalReviewRequestedAt": null,
    "submittedForReviewAt": null,
    "legalReview": {
      "isFeasible": true,
      "note": "All required permits are obtainable",
      "blockedSegments": [],
      "reviewedBy": {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-021",
        "fullName": "Nguyen Van A",
        "role": "TRANSPORT_SPECIALIST"
      },
      "reviewedAt": "2026-10-09T08:00:00Z"
    },
    "branchSequenceNo": null,
    "branchLocation": null,
    "routeNote": "Direct air route",
    "createdAt": "2026-10-08T08:00:00Z",
    "updatedAt": "2026-10-09T10:00:00Z"
  }
}
```

> `"…cùng cấu trúc Segment như RP1…"` chỉ là chú thích rút gọn trong tài liệu; response thật trả mảng `Segment` đầy đủ.

### RP4. Sửa Route Plan

UC-49 (PRIMARY), UC-47 (BACKUP) và RETURN (sau khi LM duyệt ở EC2). Ghi đè toàn bộ `segments` (thêm/sửa/xóa chặng). Chỉ khi `status = DRAFT` (kể cả sau khi TS báo không khả thi). `CONFIRMED` trở đi → `409 ROUTE_LOCKED` (đổi lộ trình khi đang chạy dùng UC-58). Chặng cũ bị xóa trong lần sửa được ghi audit (AC-002 UC-43). RoutePlan `RETURN` chỉ gửi thẩm định (`SUBMIT_FOR_LEGAL_REVIEW`) được sau khi LM duyệt ở EC2 (đã có hồ sơ `EXTRA` ở `DRAFT`); trước đó → `409 RETURN_NOT_APPROVED`. `segments[].routeType` như RP1 (bỏ trống thì giữ loại hiện có của chặng cùng `sequenceNo`).

`PUT /api/v1/route-plans/{routePlanId}`

| Field           | Type   | Bắt buộc | Mô tả                                                                                    |
| --------------- | ------ | -------- | ---------------------------------------------------------------------------------------- |
| `lastUpdatedAt` | string | Yes      | Optimistic locking (UC-49 Non-Functional)                                                |
| `updateReason`  | string | Yes      | Lý do cập nhật lộ trình (UC-49 bước 4); đưa vào thông báo cho TS, không có cột lưu riêng |
| `segments`      | array  | Yes      | Toàn bộ chặng mới, [9.1](#91-cấu-trúc-segments-khi-tạosửa)                               |
| `routeNote`     | string | No       |                                                                                          |
| `action`        | string | Yes      | `SAVE_DRAFT` \| `SUBMIT_FOR_LEGAL_REVIEW` ("Lưu & Gửi Thẩm định Pháp lý")                |

```json
{
  "lastUpdatedAt": "2026-10-08T08:00:00Z",
  "updateReason": "TS reported the original BCP cannot be permitted",
  "segments": [
    {
      "sequenceNo": 1,
      "routeId": "uuid",
      "plannedDepartureAt": "2026-10-27T06:00:00Z",
      "plannedArrivalAt": "2026-10-27T11:00:00Z",
      "vehicleIds": ["uuid"],
      "note": "BCP Dunkirk"
    },
    {
      "sequenceNo": 2,
      "fromLocationId": "uuid",
      "toLocationId": "uuid",
      "transportMode": "SEA",
      "plannedDepartureAt": "2026-10-27T12:00:00Z",
      "plannedArrivalAt": "2026-10-27T18:00:00Z",
      "outsourcing": {
        "transportProviderId": "uuid"
      }
    }
  ],
  "routeNote": "Re-routed via Dunkirk",
  "action": "SUBMIT_FOR_LEGAL_REVIEW"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Route plan updated successfully",
  "value": {
    "routePlanId": "uuid",
    "status": "DRAFT",
    "totalDistanceKm": 340.0,
    "estimatedDurationMinutes": 720,
    "segmentCount": 2,
    "isPersonnelComplete": false,
    "updatedAt": "2026-10-08T12:00:00Z"
  }
}
```

> Response thu gọn để FE cập nhật nhanh; cần dữ liệu đầy đủ thì gọi lại RP3. Khi `SUBMIT_FOR_LEGAL_REVIEW` hệ thống notify TS (UC-49 bước 6).

### RP5. Hủy Route Plan

UC-50 (PRIMARY, RC) và UC-47 (BACKUP, soft-cancel). Chỉ khi `DRAFT`; RoutePlan `RETURN` đã được LM duyệt ở EC2 (CDos đã mở lại) không hủy được → `409 RETURN_ALREADY_APPROVED`; `CONFIRMED` trở đi → `409 INVALID_ROUTE_PLAN_STATUS` (message "Cannot cancel a Confirmed Route Plan. Please contact Logistics Manager if a route change is required."). Giải phóng xe đã giữ chỗ. Không đổi trạng thái Booking hay TransportPlan.

`POST /api/v1/route-plans/{routePlanId}/cancel`

```json
{ "lastUpdatedAt": "2026-10-08T08:00:00Z", "reason": "Created by mistake" }
```

`reason` bắt buộc; ghi vào `RoutePlan.route_note` (DB V7 không có cột lý do hủy riêng).

Sau khi commit thành công, BE gửi thông báo web (`ROUTE`, `HIGH`, link vào RoutePlan đã hủy) cho các TS đang được gán vào TransportPlan, kèm sự kiện SignalR `RoutePlanCancelled` bên dưới. Hủy thất bại thì không gửi gì. Không gửi cho Customer. Áp dụng cho mọi loại RoutePlan bị hủy.

**Sự kiện SignalR `RoutePlanCancelled`** (hub `/hubs/notifications`, cùng kết nối với `ReceiveNotification`; chỉ gửi tới các TS được gán; lỗi gửi chỉ ghi log, không làm hỏng việc hủy đã commit):

```json
{
  "routePlanId": "uuid",
  "transportPlanId": "uuid",
  "routeType": "BACKUP",
  "cancelledAt": "2026-10-08T12:30:00Z"
}
```

`routePlanId` dùng để tải lại chi tiết RoutePlan; `transportPlanId` dùng để tải lại danh sách PRIMARY/BACKUP/RETURN.

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Route plan cancelled successfully",
  "value": {
    "routePlanId": "uuid",
    "status": "CANCELLED",
    "cancelledAt": "2026-10-08T12:30:00Z",
    "bookingStatus": "APPROVED"
  }
}
```

### RP6. Xuất PDF

UC-48 ALT-01 (SCR-F3-033).

`GET /api/v1/route-plans/{routePlanId}/export?format=pdf`

| Query    | Type   | Bắt buộc | Mô tả                     |
| -------- | ------ | -------- | ------------------------- |
| `format` | string | No       | Hiện chỉ `pdf` (mặc định) |

**`200 OK`** — **không** dùng envelope JSON:

```http
Content-Type: application/pdf
Content-Disposition: attachment; filename="RP-20261001-0001.pdf"
```

Lỗi (`404 ROUTE_PLAN_NOT_FOUND`, `400 VALIDATION_ERROR` khi `format` khác `pdf`) vẫn trả JSON theo envelope lỗi.

---


### RP8. Đổi xe của Route Plan (Change Vehicles)

🔒 **Chỉ Route Coordinator (RC).** Dùng để đổi xe cho một hoặc nhiều chặng của Route Plan. Hỗ trợ hai chế độ (BE tự phân biệt theo trạng thái của Route Plan):

1. **Trước khi khởi hành (`PRIMARY` + `CONFIRMED`):** Chặng chọn bằng `sequenceNo`. **Không gửi `incidentReportId`** (gửi → `400 VALIDATION_ERROR`). Dùng khi xe cũ bị trễ từ chuyến khác (`422 VEHICLE_STILL_ON_ANOTHER_TRIP` ở `PICKUP`) cần đổi sang xe khả dụng trước khi xe xuất bến.
2. **Giữa chuyến (`ACTIVE` + Transport `IN_TRANSIT`):** Chặng chọn bằng `routePlanRouteId` (dùng `sequenceNo` → `400`). **Bắt buộc gửi `incidentReportId`** của sự cố xe đã có chi phí `REPLACEMENT_VEHICLE` ở trạng thái `APPROVED` (chưa duyệt → `422 REPLACEMENT_COST_NOT_APPROVED`).

**Quy tắc tự đổi theo (Auto-replacement):**
BE luôn tự động thay xe cũ bằng xe mới ở **mọi chặng chưa đến** của cùng kế hoạch vận chuyển còn giữ xe đó (kể cả BACKUP, RETURN `CONFIRMED`), trừ chặng đã liệt kê trong `segments`. Một chặng không hợp lệ thì toàn bộ request bị từ chối (rollback). Nếu một xe bị thay bằng nhiều xe khác nhau mà còn chặng chưa liệt kê → `422 AMBIGUOUS_REPLACEMENT`.

`PATCH /api/v1/route-plans/{routePlanId}/vehicles`

**Request - Trước khi khởi hành:**
```json
{
  "lastUpdatedAt": "2026-10-27T09:30:00Z",
  "reason": "Xe X chưa về từ chuyến trước, đổi sang xe Y",
  "segments": [
    { "sequenceNo": 2, "vehicleIds": ["3f1c0d52-8a41-4c7e-9b1a-2d6e5f7a8b90"] }
  ]
}
```

**Request - Giữa chuyến:**
```json
{
  "lastUpdatedAt": "2026-10-27T09:30:00Z",
  "reason": "Xe chết máy tại km 120, đổi xe thay thế đã duyệt chi phí",
  "incidentReportId": "c7d1e5a2-3b4f-4a60-9e8d-1f2a3b4c5d6e",
  "segments": [
    {
      "routePlanRouteId": "5a6b7c8d-9e0f-4a1b-8c2d-3e4f5a6b7c8d",
      "vehicleIds": ["3f1c0d52-8a41-4c7e-9b1a-2d6e5f7a8b90"]
    }
  ]
}
```

| Field | Type | Bắt buộc | Mô tả |
| --- | --- | --- | --- |
| `lastUpdatedAt` | datetime (ISO 8601) | Yes | `updatedAt` của Route Plan lúc tải, chống ghi đè |
| `reason` | string | Yes | Lý do đổi xe; ghi vào audit trail và thông báo |
| `incidentReportId` | uuid | Có điều kiện | **Bắt buộc khi Route Plan `ACTIVE`**; không được gửi khi `CONFIRMED` |
| `segments` | array | Yes (≥ 1) | Mỗi chặng xuất hiện đúng 1 lần |
| `segments[].sequenceNo` | int | Một trong hai | Số thứ tự chặng trong Route Plan URL. **Chỉ dùng khi `CONFIRMED`** |
| `segments[].routePlanRouteId` | uuid | Một trong hai | UUID chặng. Dùng được cả hai chế độ; có thể thuộc plan khác cùng transport |
| `segments[].vehicleIds` | uuid[] | Yes (≥ 1) | **Thay toàn bộ** danh sách xe của chặng đó |

**`200 OK`**
```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Route plan vehicles updated successfully",
  "value": {
    "routePlanId": "uuid",
    "status": "CONFIRMED",
    "releasedVehicleIds": ["vehicle-old-uuid"],
    "maintenanceVehicleIds": [],
    "appliedSegmentIds": ["seg-backup-uuid"],
    "updatedAt": "2026-10-27T09:35:00Z"
  }
}
```

| HTTP | errorCode | Khi nào |
| --- | --- | --- |
| 400 | `VALIDATION_ERROR` | `reason` rỗng; `sequenceNo` gửi khi `ACTIVE`; `incidentReportId` gửi khi `CONFIRMED` |
| 403 | `FORBIDDEN` | Không phải Route Coordinator |
| 404 | `ROUTE_PLAN_NOT_FOUND` | Route Plan không tồn tại |
| 404 | `INCIDENT_NOT_FOUND` | `incidentReportId` không tồn tại |
| 404 | `VEHICLE_NOT_FOUND` | Xe mới không tồn tại |
| 409 | `ROUTE_PLAN_MODIFIED` | Route Plan đã bị thay đổi trước đó (chống ghi đè) |
| 409 | `INVALID_ROUTE_PLAN_STATUS` | Route Plan không ở `CONFIRMED` hoặc `ACTIVE` |
| 409 | `INVALID_ROUTE_PLAN_TYPE` | Khi `CONFIRMED`: không phải `PRIMARY` |
| 409 | `INVALID_INCIDENT_STATUS` | Sự cố không ở `REPORTED` hoặc `PENDING` |
| 409 | `SEGMENT_TIMES_MISSING` | Chặng thiếu giờ khởi hành hoặc đến dự kiến |
| 409 | `VEHICLE_SCHEDULE_CONFLICT` | Xe mới bị trùng lịch với chuyến khác |
| 422 | `INCIDENT_REQUIRED` | Giữa chuyến thiếu `incidentReportId` |
| 422 | `VEHICLE_NOT_IN_INCIDENT` | Xe bị thay không thuộc sự cố đã báo |
| 422 | `REPLACEMENT_COST_NOT_APPROVED` | Chi phí `REPLACEMENT_VEHICLE` chưa được LM `APPROVED` |
| 422 | `TRANSPORT_NOT_IN_TRANSIT` | Chuyến chưa khởi hành mà gọi chế độ giữa chuyến |
| 422 | `SEGMENT_ALREADY_COMPLETED` | Chặng đã đến nơi (`ActualArrivalAt`) không được đổi xe |
| 422 | `SEGMENT_NOT_IN_ITINERARY` | Chặng đã bị thay thế hoặc trước điểm rẽ của BACKUP |
| 422 | `OUTSOURCED_SEGMENT` | Chặng thuê ngoài không đổi xe nội bộ |
| 422 | `AMBIGUOUS_REPLACEMENT` | Cùng một xe được thay bằng các xe khác nhau ở nhiều chặng mà còn chặng tự đổi chưa liệt kê |
| 422 | `VEHICLE_UNAVAILABLE` | Xe mới đang bận ở chuyến khác hoặc đang nằm trong sự cố `REPORTED`/`PENDING` có `vehicleOperable = false` |
| 422 | `SEGMENT_REQUIRES_OUTSOURCING` | Chặng `SEA`/`AIR` không nhận xe nội bộ, phải thuê ngoài |
| 422 | `VEHICLE_CAPACITY_EXCEEDED` | Sức chứa của xe không đủ số ngựa |
| 422 | `VEHICLE_DOCUMENT_EXPIRED` | Đăng kiểm hoặc bảo hiểm xe đã hết hạn |

**Hành vi cập nhật trạng thái xe, audit & thông báo (RP8):**
- **Xe mới:** `AVAILABLE → ASSIGNED`; nếu gán vào chặng đang chạy (`IN_TRANSIT`) thì lên `IN_USE` (`ASSIGNED` cũng lên `IN_USE`).
- **Xe cũ bị gỡ** (khi không còn chặng chưa đến thuộc Route Plan `CONFIRMED`/`ACTIVE` nào giữ nó): `ASSIGNED → AVAILABLE` (`releasedVehicleIds`); giữa chuyến `IN_USE → MAINTENANCE` (`maintenanceVehicleIds`) nếu `VehicleIncidentDetail` có `repairRequired`, `towingRequired` hoặc `vehicleOperable = false`, ngược lại về `AVAILABLE`.
- **Audit & Thông báo:** ghi `CatalogAuditLog` (`ROUTE_PLAN_VEHICLES_CHANGED`: `beforeData.segments`, `afterData` kèm `incidentReportId` và danh sách `segments`) và gửi thông báo `ROUTE` ("Route plan vehicles changed", xem bảng Thông báo đầu file). Gặp lỗi `422 VEHICLE_STILL_ON_ANOTHER_TRIP` khi hoàn tất biên bản `PICKUP` thì RC dùng API này để đổi xe.

---

