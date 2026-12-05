---
id: API-F3-TRANSPORT-PLAN
links:
  depends_on:
    - ref: BR-016
      why: "Sinh mã Transport Plan"
  required_by:
    - ref: UC-44
      why: "API TP1: tạo Transport Plan"
    - ref: UC-45
      why: "API TP4: sửa Transport Plan"
---
# API-F3-TRANSPORT-PLAN: 6. Transport Plan (UC-44, UC-45)
Nguồn: archive/split-sources/api/flow3.md:835-1027
Mã endpoint: TP1, TP2, TP3, TP4
## 6. Transport Plan (UC-44, UC-45)

> Theo UC-44/45 và DB V7, `TransportPlan` **chỉ lưu các cột của bảng `TransportPlan`** (thời gian, quãng đường/thời gian ước tính, ghi chú). Báo giá và đặt cọc không thuộc Flow 3 (xem giả định ở Mục 1); không có API báo giá.

| #   | API                      | Method & Endpoint                            | Role                                |
| --- | ------------------------ | -------------------------------------------- | ----------------------------------- |
| TP1 | Tạo Transport Plan       | `POST /bookings/{bookingId}/transport-plans` | LM                                  |
| TP2 | Danh sách Transport Plan | `GET /transport-plans`                       | LM (tất cả), RC/TS (được phân công) |
| TP3 | Chi tiết Transport Plan  | `GET /transport-plans/{transportPlanId}`     | LM, RC, TS                          |
| TP4 | Sửa Transport Plan       | `PUT /transport-plans/{transportPlanId}`     | LM                                  |

**Lỗi dùng chung:**

| HTTP | errorCode                       | Message                                                                             | Dùng ở   |
| ---- | ------------------------------- | ----------------------------------------------------------------------------------- | -------- |
| 404  | `BOOKING_NOT_FOUND`             | Booking not found                                                                   | TP1      |
| 404  | `TRANSPORT_PLAN_NOT_FOUND`      | Transport Plan not found                                                            | TP3, TP4 |
| 409  | `INVALID_BOOKING_STATUS`        | Booking must be APPROVED                                                            | TP1      |
| 409  | `TRANSPORT_PLAN_ALREADY_EXISTS` | Transport Plan already exists for this booking. Please edit the existing plan.      | TP1      |
| 409  | `PLAN_LOCKED`                   | Cannot edit Transport Plan once the transport is in transit, completed or cancelled | TP4      |
| 409  | `TRANSPORT_PLAN_MODIFIED`       | The transport plan was just modified. Please reload the page                        | TP4      |

### TP1. Tạo Transport Plan

UC-44. Một transaction: tạo `TransportPlan` (`status = DRAFT`), sinh `planCode` (BR-016), đặt `Transport.status = PLANNING`. **Không phân công TS/RC ở bước này**: LM phân công đợt 1 bằng [PS1](#ps1-phân-công-đợt-1-lần-đầu) sau khi `TransportPlan.status = APPROVED`.

`POST /api/v1/bookings/{bookingId}/transport-plans`

| Field                      | Type   | Bắt buộc | Mô tả                                                            |
| -------------------------- | ------ | -------- | ---------------------------------------------------------------- |
| `plannedStartAt`           | string | Yes      | `planned_start_at`                                               |
| `plannedEndAt`             | string | Yes      | `planned_end_at`; phải sau `plannedStartAt`                      |
| `estimatedDistanceKm`      | number | No       | Tổng quãng đường ước tính (`estimated_distance_km`)              |
| `estimatedDurationMinutes` | number | No       | Tổng thời gian di chuyển ước tính (`estimated_duration_minutes`) |
| `planningNote`             | string | No       | Ghi chú chỉ đạo / lập kế hoạch                                   |

```json
{
  "plannedStartAt": "2026-10-27T06:00:00Z",
  "plannedEndAt": "2026-11-01T18:00:00Z",
  "estimatedDistanceKm": 920.5,
  "estimatedDurationMinutes": 1260,
  "planningNote": "Customer requests temperature monitoring"
}
```

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Transport plan created successfully",
  "value": {
    "transportPlanId": "uuid",
    "planCode": "TP-20261001-0001",
    "status": "DRAFT",
    "booking": {
      "bookingId": "uuid",
      "bookingCode": "REQ-20261001-0005",
      "status": "APPROVED",
      "isInternational": true,
      "customerName": "Example Racing Club",
      "originAddress": "Haras de Chantilly, Paris",
      "originCountry": "FR",
      "destinationAddress": "Newmarket Stables, London",
      "destinationCountry": "GB",
      "totalHorses": 4,
      "requestedDepartureDate": "2026-10-27",
      "requestedArrivalDate": "2026-11-01",
      "specialRequirements": "Temperature monitoring"
    },
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "PLANNING"
    },
    "plannedStartAt": "2026-10-27T06:00:00Z",
    "plannedEndAt": "2026-11-01T18:00:00Z",
    "planningNote": "Customer requests temperature monitoring",
    "estimatedDistanceKm": 920.5,
    "estimatedDurationMinutes": 1260,
    "assignedEmployees": [],
    "approvedBy": null,
    "approvedAt": null,
    "createdAt": "2026-10-06T08:00:00Z",
    "updatedAt": "2026-10-06T08:00:00Z"
  }
}
```

Thêm `400 VALIDATION_ERROR` khi `plannedEndAt ≤ plannedStartAt` hoặc thiếu field bắt buộc.

`plannedStartAt` không được ở quá khứ (`400 PLANNED_START_IN_PAST`) và không được sớm hơn ngày tạo booking cộng 3 tuần (booking nội địa) hoặc cộng 2 tháng (booking quốc tế), cùng quy tắc ngày khởi hành của booking (`400 PLANNED_START_TOO_EARLY`). Mốc tính từ **ngày tạo booking**, không phải từ hôm nay. Không có ngày muộn nhất.

### TP2. Danh sách Transport Plan

`GET /api/v1/transport-plans?pageIndex=1&pageSize=20&status=APPROVED&search=TP-2026&sortBy=createdAt:desc`

| Query             | Type   | Bắt buộc | Mô tả                                                        |
| ----------------- | ------ | -------- | ------------------------------------------------------------ |
| `status`          | string | No       | `TransportPlanStatus`                                        |
| `search`          | string | No       | `planCode`, `bookingCode`, tên khách hàng                    |
| `routePlanStatus` | string | No       | `route_plan_status` của RoutePlan chính                      |
| `sortBy`          | string | No       | `createdAt` hoặc `plannedStartAt`. Mặc định `createdAt:desc` |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport plans retrieved successfully",
  "value": {
    "items": [
      {
        "transportPlanId": "uuid",
        "planCode": "TP-20261001-0001",
        "status": "APPROVED",
        "bookingId": "uuid",
        "bookingCode": "REQ-20261001-0005",
        "customerName": "Example Racing Club",
        "plannedStartAt": "2026-10-27T06:00:00Z",
        "plannedEndAt": "2026-11-01T18:00:00Z",
        "updatedAt": "2026-10-06T08:00:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### TP3. Chi tiết Transport Plan

`GET /api/v1/transport-plans/{transportPlanId}`

**`200 OK`** — `value` là object [`TransportPlan`](#37-transportplan) đầy đủ (xem ví dụ ở TP1), trong đó `booking` kèm thông tin để hiển thị ngay: tên khách hàng, điểm đi → điểm đến, tổng số ngựa, ngày khởi hành/đến mong muốn, yêu cầu đặc biệt; dùng cho SCR-F3-005 (tab General, tab Personnel). Tab Personnel dùng thêm [PS2](#ps2-xem-phân-công).

### TP4. Sửa Transport Plan

UC-45. Sửa metadata (thời gian, quãng đường/thời gian ước tính, ghi chú). Provider **không** gắn ở cấp plan: chỉ gắn trên từng chặng `RoutePlanRoute` qua [OS1](#os1-gán--gỡ-thuê-ngoài-cho-chặng) hoặc `outsourcing` của RP1/RP4. **Không** đổi người phân công (dùng [PS1](#ps1-phân-công-đợt-1-lần-đầu)/[PS5](#ps5-đổi-nhân-sự-đợt-1)).

`PUT /api/v1/transport-plans/{transportPlanId}`

Chỉ sửa khi `status ∈ {DRAFT, PENDING, APPROVED}` (trước `IN_PROGRESS`).

| Field                                              | Type   | Bắt buộc | Mô tả                                                                               |
| -------------------------------------------------- | ------ | -------- | ----------------------------------------------------------------------------------- |
| `lastUpdatedAt`                                    | string | Yes      | Chống ghi đè                                                                        |
| `updateReason`                                     | string | No       | Lý do chỉnh sửa; đưa vào nội dung thông báo, **không có cột lưu riêng** trong DB V7 |
| `plannedStartAt` / `plannedEndAt`                  | string | No       |                                                                                     |
| `estimatedDistanceKm` / `estimatedDurationMinutes` | number | No       |                                                                                     |
| `planningNote`                                     | string | No       |                                                                                     |

```json
{
  "lastUpdatedAt": "2026-10-06T08:00:00Z",
  "updateReason": "Customer moved departure by 2 days",
  "plannedStartAt": "2026-10-29T06:00:00Z",
  "plannedEndAt": "2026-11-03T18:00:00Z",
  "planningNote": "Updated schedule"
}
```

Thêm `400 VALIDATION_ERROR` khi `plannedEndAt ≤ plannedStartAt` (sau khi gộp với giá trị cũ).

Khi request **đổi** `plannedStartAt`, áp dụng cùng quy tắc với TP1 (`400 PLANNED_START_IN_PAST`, `400 PLANNED_START_TOO_EARLY`). Request không đổi giá trị này thì không kiểm, nên sửa field khác của plan cũ không bị chặn.

**`200 OK`** — trả `TransportPlan` đầy đủ (cùng cấu trúc TP3). Hệ thống gửi thông báo cập nhật cho Customer, TS, RC.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport plan updated successfully",
  "value": {
    "transportPlanId": "uuid",
    "planCode": "TP-20261001-0001",
    "status": "APPROVED",
    "plannedStartAt": "2026-10-29T06:00:00Z",
    "plannedEndAt": "2026-11-03T18:00:00Z",
    "updatedAt": "2026-10-07T09:00:00Z"
  }
}
```

> Ví dụ trên rút gọn các field không đổi; FE dùng `updatedAt` mới cho lần sửa kế tiếp. Response thực tế trả đủ các field của object `TransportPlan`.

---

