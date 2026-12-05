---
id: API-F4-BIEN-BAN-BAN-GIAO-CHANG
links:
  required_by:
  - ref: UC-72
    why: HO3 và HO5 trả mã lỗi xe bận
  depends_on:
  - ref: BR-038
    why: Xử lý đồng thời khi hoàn tất bàn giao
  - ref: BR-046
    why: Cập nhật trạng thái chặng
---
# API-F4-BIEN-BAN-BAN-GIAO-CHANG: 8. Biên bản bàn giao chặng (UC-72)
Nguồn: archive/split-sources/api/flow4.md:1241-1592
Mã endpoint: HO1, HO2, HO3, HO4, HO5, HO6, HO7, EP1
## 8. Biên bản bàn giao chặng (UC-72)

| #   | API                                   | Method & Endpoint                                  | Role                            |
| --- | ------------------------------------- | -------------------------------------------------- | ------------------------------- |
| HO1 | Danh sách biên bản của chuyến         | `GET /transports/{transportId}/handover-records`   | LM, RC, TS, DRV, ESC, CUS       |
| HO2 | Chi tiết biên bản                     | `GET /handover-records/{handoverRecordId}`         | LM, RC, TS, DRV, ESC, CUS       |
| HO3 | Tạo biên bản (Create Handover Record) | `POST /transports/{transportId}/handover-records`  | LM, RC, TS (TS chỉ lên lịch), DRV, ESC |
| HO4 | Bắt đầu xử lý biên bản `PLANNED`      | `POST /handover-records/{handoverRecordId}/start`  | LM, RC, DRV, ESC                |
| HO5 | Hoàn tất bàn giao (Complete Handover) | `POST /handover-records/{handoverRecordId}/complete` | LM, RC, DRV, ESC              |
| HO6 | Hủy mốc bàn giao (Cancel Handover)    | `POST /handover-records/{handoverRecordId}/cancel` | LM, RC                          |
| HO7 | Driver xác nhận đã đến điểm cuối chặng (miễn biên bản) | `POST /transports/{transportId}/segments/{routePlanRouteId}/arrival` | DRV |
| EP1 | Tải biên bản e-POD (PDF)              | `GET /handover-records/{handoverRecordId}/epod`    | LM, RC, TS, DRV, ESC, CUS       |

**Popup ở điểm cuối chặng (M3–M5):** khi GP2 trả `arrival`, FE mở popup **một** lựa chọn theo `handoverRequired` (ranh giới miễn biên bản: `arrival` trả đúng một lần lúc vào 500 m; ranh giới cần biên bản: `arrival` trả mỗi lần gọi trong 500 m nên FE tự chỉ mở một lần cho mỗi `fromRoutePlanRouteId`). Đóng popup là bỏ, giờ GPS đã ghi (nếu có, chỉ ở ranh giới miễn biên bản) giữ nguyên; FE không lưu popup để mở lại và không có nút nào khác ở Tab 2 để cập nhật giờ đến. `handoverRequired = false` → **Cập nhật giờ đến** (HO7; popup tự biến mất khi xe sắp ra khỏi 500 m, kèm thông báo đếm ngược, M4). `handoverRequired = true` → gợi ý theo `arrival.existingHandover`: chưa có → **Tạo biên bản** (HO3 `startNow = true`); `PLANNED` (LM/RC/TS đã lên lịch) → **Bắt đầu bàn giao** (HO4); `IN_PROGRESS` → **Mở biên bản**. Hoàn tất (HO5) chỉ khi còn trong 500 m và đủ hai chữ ký. Popup chỉ là gợi ý: đóng popup thì tab **Handover** (HO1) là nơi chính để Driver tạo/bắt đầu biên bản và để LM, RC, TS lên lịch `PLANNED`; thẻ chặng Tab 2 cũng có nút (`canCreate`).

**Lấy `handoverRecordId` và biết khi nào được tạo:** từ `handoverBoundaries[].existingHandover` / `canCreate` của OT4 (nút ở thẻ chặng, Tab 2), hoặc HO1 (tab **Handover** của Ongoing Transport, kèm nút tạo; cũng là trang "Handover Records" mở từ Transport Plan Details). Quy tắc R7–R12.

**Lỗi dùng chung (HO1–HO7):**

| HTTP | errorCode                       | Message                                                                                                                                             | Dùng ở             |
| ---- | ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------ |
| 404  | `HANDOVER_RECORD_NOT_FOUND`     | Handover record not found                                                                                                                           | HO2, HO4–HO6       |
| 404  | `TRANSPORT_NOT_FOUND`           | Transport not found                                                                                                                                 | HO1, HO3           |
| 403  | `FORBIDDEN`                     | You are not allowed to perform this action on this handover record                                                                                  | HO3–HO6            |
| 409  | `INVALID_TRANSPORT_STATUS`      | Handover records can only be created when the transport is READY (PICKUP) or IN_TRANSIT                                                             | HO1 (R2), HO3      |
| 409  | `INVALID_HANDOVER_STATUS`       | This action cannot be performed while the handover record is in {status} status                                                                     | HO4–HO6            |
| 409  | `VEHICLE_STILL_ON_ANOTHER_TRIP` | The assigned vehicle is still on another trip; change the vehicle before PICKUP | HO3, HO5 (PICKUP) |
| 409  | `HANDOVER_ALREADY_EXISTS`       | A handover record already exists for this segment pair. `value.handoverRecordId` trả bản ghi hiện có                                                | HO3                |
| 409  | `HANDOVER_MODIFIED`             | The handover record was just modified. Please reload the page                                                                                       | HO5, HO6           |
| 422  | `INVALID_SEGMENT_PAIR`          | Segment assignment error: the segment order or the responsible driver does not match the approved route plan. Please check the personnel assignment. | HO3                |
| 422  | `HANDOVER_NOT_REQUIRED`         | The two segments are driven by the same driver, so no handover record is needed. Confirm the arrival instead                                         | HO3, HO5           |
| 422  | `HANDOVER_REQUIRED`             | A handover record is required at this boundary                                                                                                      | HO7                |
| 404  | `SEGMENT_NOT_FOUND`             | Segment not found in the effective route of this transport                                                                                          | HO7                |
| 409  | `SEGMENT_NOT_STARTED`           | The segment has not started yet                                                                                                                     | HO7                |
| 409  | `ARRIVAL_LOCKED`                | The vehicle has left the 500 m arrival radius, so the recorded arrival time can no longer be changed                                                | HO7                |
| 422  | `NOT_IN_ARRIVAL_RADIUS`         | The vehicle is not within 500 m of the segment destination                                                                                          | HO7                |
| 422  | `NOT_IN_HANDOVER_RADIUS`        | The device is not within 500 m of the handover location, so the handover cannot be completed here                                                    | HO5                |
| 422  | `OUTSOURCED_SEGMENT`            | Outsourced segments have no internal driver; internal handover cannot be created for this boundary                                                  | HO3                |
| 422  | `HANDOVER_TYPE_NOT_SUPPORTED`   | This handover type is not supported yet (B-03)                                                                                                      | HO3                |
| 400  | `SIGNATURE_REQUIRED`            | Both the sender's and the receiver's electronic signatures are required to complete the handover record.                                            | HO5                |
| 400  | `INVALID_IMAGE`                 | Only PNG signature images up to 200KB are accepted                                                                                                  | HO5                |

### HO1. Danh sách biên bản của chuyến

Screen §11. Mặc định sắp theo `sequenceNo:asc`.

`GET /api/v1/transports/{transportId}/handover-records`

| Query                   | Type    | Bắt buộc | Mô tả                                               |
| ----------------------- | ------- | -------- | --------------------------------------------------- |
| `handoverType`          | string  | No       | CSV `handover_type`                                 |
| `status`                | string  | No       | CSV `handover_status`                               |
| `pageIndex`, `pageSize` | number  | No       | Mặc định `0`, `20`                                  |
| `sortBy`                | string  | No       | `sequenceNo:asc` (mặc định), `sequenceNo:desc`      |

`CUS`: BE chỉ trả `PICKUP` và `DELIVERY` (R15); yêu cầu lọc loại khác → danh sách rỗng, không lỗi.

**`200 OK`** — `items[]` là [`HandoverRecordListItem`](#310-handoverrecordlistitem-ho1):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Handover records retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "items": [
      {
        "handoverRecordId": "uuid",
        "handoverCode": "HO-20261013-0001",
        "sequenceNo": 1,
        "handoverType": "PICKUP",
        "status": "COMPLETED",
        "fromPartyName": "Example Racing Club",
        "toPartyName": "Tran Van Nam",
        "locationName": "Haras de Chantilly",
        "plannedHandoverAt": "2026-10-13T06:00:00Z",
        "actualHandoverAt": "2026-10-13T06:30:00Z"
      },
      {
        "handoverRecordId": "uuid",
        "handoverCode": "HO-20261014-0002",
        "sequenceNo": 2,
        "handoverType": "TRANSFER",
        "status": "PLANNED",
        "fromPartyName": "Tran Van Nam",
        "toPartyName": "Pham Van Long",
        "locationName": "Lille Rest Stop",
        "plannedHandoverAt": "2026-10-14T05:00:00Z",
        "actualHandoverAt": null
      }
    ],
    "pageIndex": 0,
    "pageSize": 20,
    "totalItems": 2,
    "totalPages": 1
  }
}
```

### HO2. Chi tiết biên bản

Screen §13 (chỉ đọc sau `COMPLETED`). `value` là [`HandoverRecord`](#39-handoverrecord-chi-tiết--ho2-trả-về-của-ho3-ho4-ho5-ho6).

`GET /api/v1/handover-records/{handoverRecordId}`

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Handover record retrieved successfully",
  "value": {
    "handoverRecordId": "uuid",
    "handoverCode": "HO-20261014-0002",
    "transport": { "transportId": "uuid", "transportCode": "TR-20261001-0005", "status": "IN_TRANSIT" },
    "bookingId": "uuid",
    "sequenceNo": 2,
    "handoverType": "TRANSFER",
    "status": "IN_PROGRESS",
    "plannedHandoverAt": "2026-10-14T05:00:00Z",
    "actualHandoverAt": null,
    "completedAt": null,
    "from": { "type": "EMPLOYEE", "customerId": null, "employeeId": "uuid", "partyName": "Pegaxus Transport", "contactName": "Tran Van Nam", "contactPhone": "<PHONE_6>" },
    "to": { "type": "EMPLOYEE", "customerId": null, "employeeId": "uuid", "partyName": "Pegaxus Transport", "contactName": "Pham Van Long", "contactPhone": "<PHONE_8>" },
    "fromSegment": { "routePlanRouteId": "uuid-seg-1", "displayOrder": 1, "fromLocationName": "Haras de Chantilly", "toLocationName": "Lille Rest Stop" },
    "toSegment": { "routePlanRouteId": "uuid-seg-2", "displayOrder": 2, "fromLocationName": "Lille Rest Stop", "toLocationName": "Calais BCP" },
    "location": { "locationName": "Lille Rest Stop", "address": "Lille", "country": "France" },
    "horseConditionNote": null,
    "documentHandoverNote": null,
    "equipmentHandoverNote": null,
    "discrepancyNote": null,
    "senderSignatureUrl": null,
    "receiverSignatureUrl": null,
    "cancelledAt": null,
    "cancellationReason": null,
    "availableActions": ["COMPLETE", "CANCEL"],
    "createdAt": "2026-10-14T04:55:00Z",
    "updatedAt": "2026-10-14T04:55:00Z"
  }
}
```

Lỗi riêng: `404 HANDOVER_RECORD_NOT_FOUND` (kể cả `CUS` mở biên bản không phải `PICKUP`/`DELIVERY` hoặc của Booking khác).

### HO3. Tạo biên bản (Create Handover Record)

UC-72 bước 1–2. Chạy một transaction: kiểm R7, suy ra bên giao/nhận (R8), điền sẵn địa điểm theo ranh giới, sinh `handoverCode` và `sequenceNo` (R12), lưu với `status = IN_PROGRESS` (`startNow = true`) hoặc `PLANNED` (`startNow = false`). Chưa có hiệu ứng lên chuyến (chỉ HO5 mới có).

`POST /api/v1/transports/{transportId}/handover-records`

| Field                         | Type    | Bắt buộc                  | Mô tả                                                                                                                                                  |
| ----------------------------- | ------- | ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `handoverType`                | string  | Yes                       | `PICKUP`, `TRANSFER`, `BORDER_HANDOVER` (Driver ↔ Driver như `TRANSFER`), `DELIVERY`, `OTHER`. `CARRIER_HANDOVER` hoặc ranh giới có chặng thuê ngoài → `422 HANDOVER_TYPE_NOT_SUPPORTED` (B-03) |
| `fromRoutePlanRouteId`        | uuid    | Theo loại (R7)            | `null`/bỏ trống với `PICKUP`; bắt buộc với `TRANSFER`, `DELIVERY`                                                                                      |
| `toRoutePlanRouteId`          | uuid    | Theo loại (R7)            | Bắt buộc với `PICKUP`, `TRANSFER`; `null`/bỏ trống với `DELIVERY`                                                                                      |
| `startNow`                    | boolean | No                        | Mặc định `true`. `false` = LM, RC, TS lên lịch (`PLANNED`); TS chỉ được `false`, nếu `true` → `403 FORBIDDEN`                                                                                                   |
| `plannedHandoverAt`           | string  | Khi `startNow = false`    | Mặc định `now()` khi `startNow = true`                                                                                                                 |
| `locationName`, `address`, `country` | string | No               | BE điền theo ranh giới; gửi để ghi đè (≤ 200, 500, 100 ký tự)                                                                                          |
| `fromPartyName`, `fromContactName`, `fromContactPhone`, `toPartyName`, `toContactName`, `toContactPhone` | string | No | Ghi đè snapshot BE điền sẵn (≤ 200, 150, 30 ký tự)                                                              |
| `fromType`, `fromCustomerId`, `fromEmployeeId`, `toType`, `toCustomerId`, `toEmployeeId` | string, uuid… | Chỉ khi `handoverType = OTHER` | R8, XOR. Các loại khác BE bỏ qua nếu FE gửi                                                                               |

```json
{
  "handoverType": "TRANSFER",
  "fromRoutePlanRouteId": "uuid-seg-1",
  "toRoutePlanRouteId": "uuid-seg-2",
  "startNow": true
}
```

**`201 Created`** — `value` là `HandoverRecord` (đầy đủ như HO2), `status = IN_PROGRESS`, `from`/`to`/`location` đã điền sẵn để FE hiển thị form (screen §12); `availableActions = ["COMPLETE", "CANCEL"]` (hoặc `["START", "CANCEL"]` khi `PLANNED`: phải bắt đầu rồi mới hoàn tất được).

Lỗi riêng: `409 VEHICLE_STILL_ON_ANOTHER_TRIP` (HO3 khi tạo `PICKUP`, xe được phân công còn chặng chưa xong ở chuyến khác), `422 INVALID_SEGMENT_PAIR`, `422 OUTSOURCED_SEGMENT`, `422 HANDOVER_TYPE_NOT_SUPPORTED`, **`422 HANDOVER_NOT_REQUIRED`** (ranh giới giữa mà hai chặng cùng Driver, M2), `409 HANDOVER_ALREADY_EXISTS` (FE mở bản ghi hiện có từ `value.handoverRecordId`), `409 INVALID_TRANSPORT_STATUS`, `403 FORBIDDEN`.

### HO4. Bắt đầu xử lý biên bản `PLANNED`

Screen §12 "Từ Handover Record List → nhấn vào bản ghi `PLANNED` để bắt đầu xử lý" (UC-72 bước 1: `PLANNED → IN_PROGRESS`). Không có body.

`POST /api/v1/handover-records/{handoverRecordId}/start`

**`200 OK`** — `value` là `HandoverRecord` với `status = IN_PROGRESS`. Chỉ `PLANNED`, nếu không `409 INVALID_HANDOVER_STATUS`. Người bấm: Driver/Escort được phân công vào chặng `from` hoặc `to` (hoặc LM, RC); TS không. Đây là bước Driver nhận biên bản mà LM/RC/TS đã lên lịch, rồi mới nhập kiểm đếm.

### HO5. Hoàn tất bàn giao (Complete Handover)

UC-72 bước 3–9. Chỉ khi biên bản `IN_PROGRESS` và thiết bị còn trong 500 m quanh điểm bàn giao (R9). Lưu nội dung kiểm đếm, hai chữ ký đã upload trước (presigned Cloudinary), đặt `status = COMPLETED`, `actual_handover_at = completed_at = now()` (**giờ ký, mốc chuyển trách nhiệm**, M6) và áp **hiệu ứng theo `handoverType`** (Mục 8.5), ghi đè giờ đi/giờ đến mà GPS hoặc Driver đã ghi, tất cả trong một transaction (R10, R13).

`POST /api/v1/handover-records/{handoverRecordId}/complete` · `Content-Type: application/json` *(gửi `multipart/form-data` trả `415 Unsupported Media Type`)*

| Field                                   | Type    | Bắt buộc | Mô tả                                                                                                   |
| --------------------------------------- | ------- | -------- | ------------------------------------------------------------------------------------------------------- |
| `lastUpdatedAt`                         | string  | Yes      | `updatedAt` của biên bản                                                                                 |
| `latitude`                              | number  | Yes      | Vị trí thiết bị lúc bấm hoàn tất, −90…90. BE kiểm còn trong 500 m quanh điểm bàn giao (BR-046: không lưu GPS)  |
| `longitude`                             | number  | Yes      | −180…180                                                                                                |
| `horseConditionNote`                    | string  | Yes      | Tình trạng thực tế của ngựa. ≥ 1 ký tự sau trim                                                         |
| `documentHandoverNote`                  | string  | Yes      | Danh mục chứng từ bàn giao                                                                              |
| `equipmentHandoverNote`                 | string  | Yes      | Danh mục trang thiết bị bàn giao                                                                        |
| `discrepancyNote`                       | string  | No       | Sai lệch / bất thường; bỏ trống nếu không có (R9)                                                        |
| `locationName`, `address`, `country`    | string  | No       | Ghi đè địa điểm tại hiện trường                                                                         |
| `fromPartyName`, `fromContactName`, `fromContactPhone`, `toPartyName`, `toContactName`, `toContactPhone` | string | No | Hiệu chỉnh snapshot người đại diện thực tế (UC-72 bước 2)                          |
| `senderSignature`                       | object  | Yes      | `{ "publicId": "..." }` — ảnh chữ ký bên giao (PNG thật ≤ 200 KB) đã upload qua `POST /uploads/signature` → Cloudinary → `POST /uploads/confirm` |
| `receiverSignature`                     | object  | Yes      | `{ "publicId": "..." }` — ảnh chữ ký bên nhận (PNG thật ≤ 200 KB) đã upload trước tương tự `senderSignature` |

```json
{
  "lastUpdatedAt": "2026-10-14T04:55:00Z",
  "latitude": 50.6292,
  "longitude": 3.0573,
  "horseConditionNote": "All 4 horses in good condition, breathing evenly, no new injuries after segment 1.",
  "documentHandoverNote": "Handed over 4 original horse passports and 1 EU BCP health certificate.",
  "equipmentHandoverNote": "4 hoof protection sets and 4 thermal rugs, intact.",
  "discrepancyNote": null,
  "toContactPhone": "<PHONE_8>",
  "senderSignature": { "publicId": "signatures/sender-abc" },
  "receiverSignature": { "publicId": "signatures/receiver-abc" }
}
```

**`200 OK`** — `value` là `HandoverRecord` với `status = COMPLETED` (`senderSignatureUrl` và `receiverSignatureUrl` là URL ký 5 phút, `geofence` là tọa độ + bán kính điểm bàn giao hoặc `null` với `OTHER`, `availableActions = []`) cộng `effects`. Ví dụ `DELIVERY`:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Handover completed successfully",
  "value": {
    "handoverRecordId": "uuid",
    "handoverCode": "HO-20261014-0005",
    "handoverType": "DELIVERY",
    "status": "COMPLETED",
    "actualHandoverAt": "2026-10-14T16:05:00Z",
    "completedAt": "2026-10-14T16:05:00Z",
    "senderSignatureUrl": "https://res.cloudinary.com/.../signed-5m-sender.png",
    "receiverSignatureUrl": "https://res.cloudinary.com/.../signed-5m-receiver.png",
    "geofence": { "latitude": 50.6292, "longitude": 3.0573, "radiusMeters": 500 },
    "availableActions": [],
    "updatedAt": "2026-10-14T16:05:00Z",
    "…": "các field còn lại như HandoverRecord (mục 3.9)",
    "effects": {
      "transportStatus": "COMPLETED",
      "routePlanStatus": "COMPLETED",
      "transportPlanStatus": "COMPLETED",
      "closedRoutePlanRouteId": "uuid-seg-4",
      "activatedRoutePlanRouteId": null,
      "hasDiscrepancy": false,
      "releasedVehicles": [
        {
          "vehicleId": "uuid",
          "vehicleCode": "VH-0003",
          "licensePlate": "AB-123-CD",
          "newStatus": "AVAILABLE"
        }
      ]
    }
  }
}
```

Lỗi riêng: `400 SIGNATURE_REQUIRED` (thiếu `senderSignature` hoặc `receiverSignature` — FE điều hướng tới vùng ký còn thiếu), `400 VALIDATION_ERROR` (thiếu ghi chú bắt buộc), `400 INVALID_IMAGE` (`publicId` không hợp lệ hoặc ảnh chữ ký không đúng chuẩn PNG ≤ 200 KB), `409 HANDOVER_MODIFIED`, `409 INVALID_HANDOVER_STATUS` (kể cả `PLANNED`: phải HO4 trước), **`422 NOT_IN_HANDOVER_RADIUS`** (thiết bị ngoài 500 m quanh điểm bàn giao), `422 INVALID_SEGMENT_PAIR` (kiểm lại R7–R8 vào lúc hoàn tất), `409 VEHICLE_STILL_ON_ANOTHER_TRIP` (HO5 khi hoàn tất `PICKUP`, kiểm tra lại xe còn bận ở chuyến khác).

Với `DELIVERY`:
- `effects.hasDiscrepancy` (`boolean`): `true` nếu `discrepancyNote` có nội dung sau khi trim.
- `effects.releasedVehicles[]` (`{ vehicleId, vehicleCode, licensePlate, newStatus }`): xe `IN_USE` không còn chặng chưa xong chuyển sang `MAINTENANCE` nếu có `VehicleIncidentDetail.repair_required = true` thuộc `IncidentReport` `≠ CANCELLED` của chính Transport này, ngược lại `AVAILABLE` (xe đang `OUT_OF_SERVICE`/`INACTIVE`/`SUSPENDED` giữ nguyên); mảng rỗng nếu không có xe nội bộ.

### HO6. Hủy mốc bàn giao (Cancel Handover)

UC-72 ALT-03. Chỉ LM/RC; `PLANNED`/`IN_PROGRESS` (R11).

`POST /api/v1/handover-records/{handoverRecordId}/cancel`

| Field                | Type   | Bắt buộc | Mô tả                                |
| -------------------- | ------ | -------- | ------------------------------------ |
| `lastUpdatedAt`      | string | Yes      | `updatedAt` của biên bản             |
| `cancellationReason` | string | Yes      | ≥ 10 ký tự sau trim                  |

```json
{ "lastUpdatedAt": "2026-10-14T04:55:00Z", "cancellationReason": "Primary road closed; route changed to backup plan." }
```

**`200 OK`** — `value` là `HandoverRecord` với `status = CANCELLED`, `cancelledAt`, `cancellationReason`, `availableActions = []`. Lỗi riêng: `400 VALIDATION_ERROR` (lý do < 10 ký tự), `409 HANDOVER_MODIFIED`, `409 INVALID_HANDOVER_STATUS`.

### HO7. Driver xác nhận đã đến điểm cuối chặng (miễn biên bản)

Quy tắc M4. Đây là nút của popup hiện ra khi GP2 báo `arrival` với `handoverRequired = false` (khi `true` popup chỉ gợi ý HO3, không có nút này). Chỉ dùng cho ranh giới giữa hai chặng **không cần biên bản** (cùng Driver, M2). Chỉ gọi được từ popup (không có nút ở Tab 2); popup tự biến mất khi xe sắp ra khỏi 500 m (M4). Driver đóng popup hoặc quên bấm rồi ra khỏi 500 m thì giờ GPS đã tự ghi (M3) được giữ làm giờ chính thức.

`POST /api/v1/transports/{transportId}/segments/{routePlanRouteId}/arrival` · Role: `DRV`. `{routePlanRouteId}` là chặng vừa đi tới điểm cuối (chặng `from` của ranh giới).

| Field       | Type   | Bắt buộc | Mô tả                                                                                          |
| ----------- | ------ | -------- | ---------------------------------------------------------------------------------------------- |
| `latitude`  | number | Yes      | Vị trí hiện tại của xe, −90…90 (WGS84). BE chỉ dùng để kiểm xe còn trong 500 m rồi bỏ, **không lưu** (BR-046: BE không lưu GPS nên không có cờ "đã rời bán kính"). Giờ ghi xuống là giờ server, không phải giờ client gửi |
| `longitude` | number | Yes      | −180…180                                                                                       |

```json
{ "latitude": 50.6301, "longitude": 3.0562 }
```

Một transaction, theo thứ tự:

1. Quyền và trạng thái: người gọi là Driver được phân công chặng này (`driver_employee_id`), nếu không `403 FORBIDDEN`. Transport `IN_TRANSIT` (`409 INVALID_TRANSPORT_STATUS`). Chặng thuộc lộ trình hiệu lực (`404 SEGMENT_NOT_FOUND`) và đã có `actual_departure_at` (`409 SEGMENT_NOT_STARTED`).
2. Ranh giới sau chặng phải miễn biên bản (M2). Chặng cuối, hoặc khác Driver, hoặc có chặng thuê ngoài → `422 HANDOVER_REQUIRED` (dùng HO3).
3. Khoảng cách từ (`latitude`, `longitude`) tới `toLocation` của chặng ≤ **500 m** (cùng ngưỡng với GP2). Ngoài bán kính: nếu chặng **đã có** `actual_arrival_at` (GPS đã tự ghi lúc xe vào bán kính, giờ xe đã rời đi) → `409 ARRIVAL_LOCKED`, giữ nguyên giờ GPS; nếu chưa có → `422 NOT_IN_ARRIVAL_RADIUS`.
4. Ghi: chặng `from` `actual_arrival_at = now()` (**ghi đè** giờ GPS), chặng `to` `actual_departure_at = now()` (cùng giá trị, M8), `status` theo M9 (`from` → `COMPLETED`, `to` → `IN_TRANSIT`), `updated_at`. Gọi lại khi còn trong 500 m thì ghi đè tiếp bằng giờ mới. **Không** đổi `Transport`, `RoutePlan`, `Vehicle`; **không** ghi `Notification`.

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Segment arrival confirmed successfully",
  "value": {
    "boundaryNo": 3,
    "from": { "routePlanRouteId": "uuid-seg-2", "status": "COMPLETED", "actualDepartureAt": "2026-10-14T12:10:00Z", "actualArrivalAt": "2026-10-14T15:46:10Z" },
    "to":   { "routePlanRouteId": "uuid-seg-3", "status": "IN_TRANSIT", "actualDepartureAt": "2026-10-14T15:46:10Z", "actualArrivalAt": null }
  }
}
```

Lỗi riêng: `404 SEGMENT_NOT_FOUND`, `409 SEGMENT_NOT_STARTED`, `409 ARRIVAL_LOCKED`, `422 NOT_IN_ARRIVAL_RADIUS`, `422 HANDOVER_REQUIRED`, `400 VALIDATION_ERROR` (toạ độ ngoài khoảng), cùng `403 FORBIDDEN`, `409 INVALID_TRANSPORT_STATUS`.

### EP1. Tải biên bản e-POD (PDF)

UC-72 / tải chứng từ e-POD điện tử sau khi hoàn tất bàn giao. Quy ước file nhị phân tương tự xuất PDF ở Flow 3. Chỉ áp dụng cho biên bản `COMPLETED` (đã đủ hai chữ ký). Nội dung PDF gồm: mã biên bản/chuyến/đơn, hai bên giao nhận, địa điểm, thời điểm ký (`completed_at`, đóng dấu thời gian), danh sách ngựa của Booking, `horseConditionNote`, `documentHandoverNote`, `equipmentHandoverNote`, `discrepancyNote`, hai ảnh chữ ký. **Customer** chỉ nhận PDF với các field được phép xem như HO2 (R15) và chỉ tải được `PICKUP`/`DELIVERY` của Booking mình (mở loại khác hoặc của Booking khác → `404 HANDOVER_RECORD_NOT_FOUND`).

`GET /api/v1/handover-records/{handoverRecordId}/epod?format=pdf`

| Query    | Type   | Bắt buộc | Mô tả                     |
| -------- | ------ | -------- | ------------------------- |
| `format` | string | No       | Hiện chỉ `pdf` (mặc định) |

**`200 OK`** — **không** dùng envelope JSON:

```http
Content-Type: application/pdf
Content-Disposition: attachment; filename="HO-20261014-0005-epod.pdf"
```

Lỗi (trả JSON envelope lỗi): `404 HANDOVER_RECORD_NOT_FOUND`, `409 INVALID_HANDOVER_STATUS` (biên bản chưa `COMPLETED`: "This action cannot be performed while the handover record is in {status} status"), `400 VALIDATION_ERROR` (`format` khác `pdf`), `403 FORBIDDEN` (role hoặc phạm vi không được xem biên bản, như HO2).

### 8.5. Hiệu ứng khi HO5 thành công (M6, M7)

Mốc thời gian dùng chung: `T = HandoverRecord.completed_at` (= `actual_handover_at`, giờ server lúc bấm hoàn tất, tức **giờ ký**). Theo M6, M7: **mọi bước ghi `actual_departure_at` / `actual_arrival_at` dưới đây gán thẳng `T`**, không còn điều kiện "chỉ khi `null`" (ranh giới cần biên bản không có giờ GPS hay giờ Driver ghi trước, M3b). Mỗi lần ghi giờ cũng ghi `RoutePlanRoute.updated_at` và `status` chặng theo M9.

| Ranh giới / `handoverType`                                                           | `Transport`                                                                       | `RoutePlanRoute`                                                                                                                     | `RoutePlan`                           | `TransportPlan`                    | `Vehicle` (qua `RoutePlanRouteVehicle`)                              | Khác                                                                                                         |
| ------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------- | ---------------------------------- | -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Ranh giới đầu: `PICKUP` (`CARRIER_HANDOVER` ⏳ B-03 khi chặng 1 thuê ngoài)           | `READY → IN_TRANSIT`; `actual_departure_at = T`                                   | Chặng 1: `actual_departure_at = T`, `status = IN_TRANSIT`                                                                            | RoutePlan chính `CONFIRMED → ACTIVE`  | `APPROVED → IN_PROGRESS`           | Xe các chặng: `ASSIGNED → IN_USE`                                    | Thông báo Customer, LM, RC (bảng Thông báo)                                                                  |
| Ranh giới giữa: `TRANSFER`, `BORDER_HANDOVER`, `CARRIER_HANDOVER` ⏳ B-03    | —                                                                                 | Chặng `from`: `actual_arrival_at = T`, `status = COMPLETED`; chặng `to`: `actual_departure_at = T`, `status = IN_TRANSIT`            | —                                     | —                                  | —                                                                    | Thông báo Driver/Escort chặng `to`. Không tồn tại khi cùng Driver (M2, `422 HANDOVER_NOT_REQUIRED`)           |
| Ranh giới cuối: `DELIVERY` (`CARRIER_HANDOVER` ⏳ B-03 khi chặng cuối thuê ngoài)      | `IN_TRANSIT → COMPLETED`; `completed_at = T`; `actual_arrival_at = T`             | Chặng cuối: `actual_arrival_at = T`, `status = COMPLETED`                                                                            | RoutePlan đang `ACTIVE` → `COMPLETED` | `IN_PROGRESS → COMPLETED`          | `IN_USE → MAINTENANCE` (nếu có sự cố `repair_required = true` chưa hủy trên Transport) hoặc `AVAILABLE` khi không còn chặng chưa xong | Email cho Customer qua `OutboxMessage` (kèm link tải e-POD `EP1`); thông báo LM, RC, TS; mở lập hóa đơn `FINAL` |
| `OTHER`                                                                              | —                                                                                 | —                                                                                                                                    | —                                     | —                                  | —                                                                    | Chỉ lưu biên bản                                                                                             |

Thứ tự thời gian luôn đúng vì `T` là giờ hiện tại của server, không bao giờ sớm hơn giờ GPS hay giờ Driver bấm đã ghi trước đó. Mọi thay đổi trong bảng thực hiện trong cùng transaction với việc đặt `COMPLETED`; lỗi thì không biên bản nào được hoàn tất (BR-038).

---

