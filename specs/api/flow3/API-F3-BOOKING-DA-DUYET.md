---
id: API-F3-BOOKING-DA-DUYET
links:
  required_by:
    - ref: UC-42
      why: "API AB1, AB2: danh sách và chi tiết booking đã duyệt"
---
# API-F3-BOOKING-DA-DUYET: 5. Booking đã duyệt (UC-42)
Nguồn: archive/split-sources/api/flow3.md:663-834
Mã endpoint: AB1, AB2
## 5. Booking đã duyệt (UC-42)

| #   | API                        | Method & Endpoint                    | Role       |
| --- | -------------------------- | ------------------------------------ | ---------- |
| AB1 | Danh sách booking đã duyệt | `GET /bookings/approved`             | LM, RC, TS |
| AB2 | Chi tiết booking đã duyệt  | `GET /bookings/approved/{bookingId}` | LM, RC, TS |

> **Endpoint riêng, B7/B8 của Flow 1 không đổi** (LM và Customer vẫn dùng `/bookings`). AB1/AB2 là danh sách công việc của LM, RC, TS và gắn thêm `transportPlan`, `complianceDossier`, `routePlan`.
>
> **Phạm vi dữ liệu theo role (UC-42):**
>
> - **LM:** mọi Booking `APPROVED` (để lập TransportPlan, phân công TS/RC).
> - **RC, TS:** chỉ Booking có `TransportPlan.status = APPROVED` (khách đã đồng ý/cọc) **và** người dùng đang đăng nhập đã được LM phân công đợt 1 vào plan đó (`EmployeeTransportPlan`). Ngoài phạm vi: AB1 không trả dòng đó, AB2 trả `403 FORBIDDEN`.

### AB1. Danh sách booking đã duyệt

`GET /api/v1/bookings/approved?pageIndex=1&pageSize=20&search=REQ-2026&isInternational=true&transportPlanStatus=APPROVED&routePlanStatus=DRAFT&departureFrom=2026-10-20&departureTo=2026-11-30&sortBy=requestedDepartureDate:asc`

Chỉ trả Booking `status = APPROVED` (không cần truyền `status`).

| Query                           | Type    | Bắt buộc | Mô tả                                                                                                                                       |
| ------------------------------- | ------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `pageIndex` / `pageSize`        | number  | No       | Phân trang (mặc định `1` / `20`)                                                                                                            |
| `search`                        | string  | No       | Mã Booking hoặc tên khách hàng                                                                                                              |
| `isInternational`               | boolean | No       | `true` = đi/đến khác quốc gia (suy ra từ `origin_country` ≠ `destination_country`; `Booking` lưu địa chỉ dạng text, không có `location_id`) |
| `transportPlanStatus`           | string  | No       | `transport_plan_status` của DB (`DRAFT, PENDING, APPROVED, ...`). `APPROVED` = khách đã đồng ý/cọc (UC-42 ALT-01)                           |
| `routePlanStatus`               | string  | No       | `route_plan_status` của DB (`DRAFT, CONFIRMED, ACTIVE, COMPLETED, CANCELLED`) của RoutePlan chính                                           |
| `hasRoutePlan`                  | boolean | No       | `false` = chưa có RoutePlan chính chưa hủy                                                                                                  |
| `hasTransportPlan`              | boolean | No       | `false` = LM chưa lập TransportPlan                                                                                                         |
| `hasComplianceDossier`          | boolean | No       | `false` = TS chưa Apply Template                                                                                                            |
| `complianceDossierStatus`       | string  | No       | `compliance_dossier_status` của CDos (`DRAFT, IN_PREPARATION, …`)                                                                           |
| `departureFrom` / `departureTo` | date    | No       | Lọc `requestedDepartureDate`                                                                                                                |
| `sortBy`                        | string  | No       | `requestedDepartureDate`, `approvedAt` hoặc `createdAt`. Mặc định `requestedDepartureDate:asc`                                              |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Approved bookings retrieved successfully",
  "value": {
    "items": [
      {
        "bookingId": "uuid",
        "bookingCode": "REQ-20261001-0005",
        "status": "APPROVED",
        "customerName": "Example Racing Club",
        "customerCode": "CUS-2026-892",
        "originAddress": "Haras de Chantilly, Paris",
        "originCountry": "FR",
        "destinationAddress": "Newmarket Stables, London",
        "destinationCountry": "GB",
        "isInternational": true,
        "totalHorses": 4,
        "requestedDepartureDate": "2026-10-27",
        "requestedArrivalDate": "2026-11-01",
        "specialRequirements": "Temperature monitoring",
        "approvedAt": "2026-10-01T03:00:00Z",
        "transportId": "uuid",
        "transportPlan": {
          "transportPlanId": "uuid",
          "planCode": "TP-20261001-0001",
          "status": "APPROVED",
          "plannedStartAt": "2026-10-27T06:00:00Z",
          "plannedEndAt": "2026-11-01T18:00:00Z",
          "estimatedDistanceKm": 920.5,
          "estimatedDurationMinutes": 1260,
          "planningNote": "Temperature monitoring"
        },
        "routePlan": {
          "routePlanId": "uuid",
          "routePlanCode": "RP-20261001-0001",
          "status": "DRAFT"
        },
        "complianceDossier": {
          "complianceDossierId": "uuid",
          "status": "DRAFT"
        }
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

`transportPlan`, `routePlan`, `complianceDossier` là `null` khi chưa có (ví dụ LM chưa lập plan; TS chưa Apply Template; RC chưa lập RoutePlan). `routePlan` là RoutePlan chính (PRIMARY) chưa hủy. TS dùng `complianceDossier` để chọn nút: `null` → **Apply Template**, có → **View CDos**.

**Bộ lọc sẵn cho menu sidebar** (FE gọi AB1 với query cố định, không có màn hình danh sách riêng): RC "Route Plans List" → `routePlanStatus=DRAFT` hoặc `hasRoutePlan=false`; TS "Legal Feasibility Feedback" → `routePlanStatus=DRAFT`; TS "chưa Apply Template" → `hasComplianceDossier=false`; LM "chưa lập plan" → `hasTransportPlan=false`.

Không có dữ liệu → `200`, `items: []` (FE hiển thị "Hiện chưa có yêu cầu vận chuyển nào được phân công.", UC-42 EXC-01).

| HTTP | errorCode                | Message                       |
| ---- | ------------------------ | ----------------------------- |
| 400  | `INVALID_SORT_PARAMETER` | The sort parameter is invalid |

### AB2. Chi tiết booking đã duyệt

`GET /api/v1/bookings/approved/{bookingId}`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Approved booking retrieved successfully",
  "value": {
    "bookingId": "uuid",
    "bookingCode": "REQ-20261001-0005",
    "status": "APPROVED",
    "customer": {
      "customerId": "uuid",
      "customerCode": "CUS-2026-892",
      "fullName": "Example Racing Club",
      "phone": "<PHONE_3>"
    },
    "originAddress": "Haras de Chantilly, Paris",
    "originCountry": "FR",
    "destinationAddress": "Newmarket Stables, London",
    "destinationCountry": "GB",
    "isInternational": true,
    "requestedDepartureDate": "2026-10-27",
    "requestedArrivalDate": "2026-11-01",
    "specialRequirements": "Temperature monitoring",
    "customerNote": null,
    "totalHorses": 4,
    "horses": [
      {
        "horseId": "uuid",
        "horseName": "Golden Thunder",
        "sex": "MALE",
        "breed": "Thoroughbred",
        "microchipNumber": "985112003456781",
        "passportNumber": "FR-TB-2021-0457",
        "specialHandlingNotes": "Hay only"
      }
    ],
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "PLANNING"
    },
    "transportPlan": {
      "transportPlanId": "uuid",
      "planCode": "TP-20261001-0001",
      "status": "PENDING",
      "plannedStartAt": "2026-10-27T06:00:00Z",
      "plannedEndAt": "2026-11-01T18:00:00Z",
      "estimatedDistanceKm": 920.5,
      "estimatedDurationMinutes": 1260,
      "planningNote": "Temperature monitoring"
    },
    "complianceDossier": null,
    "routePlans": []
  }
}
```

`transportPlan` là `null` khi LM chưa lập plan (khi đó chưa thể phân công TS/RC); khi đã có plan thì như mẫu trên; `complianceDossier` = `{ "complianceDossierId", "status" }` hoặc `null` nếu TS chưa Apply Template; `routePlans` = mảng `{ "routePlanId", "routePlanCode", "routeType", "status" }`.

| HTTP | errorCode                | Message                                                                                                      |
| ---- | ------------------------ | ------------------------------------------------------------------------------------------------------------ |
| 403  | `FORBIDDEN`              | RC/TS chưa được phân công vào Transport Plan của booking này, hoặc Transport Plan chưa được khách đồng ý/cọc |
| 404  | `BOOKING_NOT_FOUND`      | Booking not found                                                                                            |
| 409  | `INVALID_BOOKING_STATUS` | This action cannot be performed while the booking is in {statusName} status (booking chưa `APPROVED`)        |

---

