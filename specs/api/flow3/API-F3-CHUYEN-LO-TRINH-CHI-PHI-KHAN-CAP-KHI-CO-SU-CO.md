---
id: API-F3-CHUYEN-LO-TRINH-CHI-PHI-KHAN-CAP-KHI-CO-SU-CO
links:
  depends_on:
    - ref: BR-033
      why: "Giờ lái khi đánh giá phương án chuyển tuyến"
    - ref: BR-034
      why: "Nghỉ 24h khi đánh giá phương án"
    - ref: BR-048
      why: "Hồ sơ pháp lý khi chuyển lộ trình"
    - ref: BR-058
      why: "Số tiền chi phí VND số nguyên"
  required_by:
    - ref: UC-59
      why: "API RT1–RT3: ngữ cảnh và quyết định chuyển lộ trình"
    - ref: UC-60
      why: "API CO1–CO4: đề xuất và hủy chi phí khẩn cấp"
    - ref: UC-61
      why: "API CO5: duyệt hoặc từ chối chi phí"
---
# API-F3-CHUYEN-LO-TRINH-CHI-PHI-KHAN-CAP-KHI-CO-SU-CO: 13. Chuyển lộ trình & Chi phí khẩn cấp khi có sự cố (UC-59, UC-60, UC-61)
Nguồn: archive/split-sources/api/flow3.md:3039-3638
Mã endpoint: RT1, RT2, RT3, CO1, CO2, CO3, CO4, CO5
## 13. Chuyển lộ trình & Chi phí khẩn cấp khi có sự cố (UC-59, UC-60, UC-61)

UC-59 dùng lại bộ API chuyển lộ trình của Flow 3 (mục 12). Bảng dưới liệt kê **bước nào dùng API nào**; Flow 3 thêm 3 API (RT1–RT3).

> **Chặng "đã đi" / "chưa đi" (RETURN, `superseded_at`):** theo `actual_departure_at`, xem mục C8 ở đầu file. Chặng đã tới điểm cuối nhưng biên bản chưa ký thì chưa có giờ đến nên vẫn tính là đã đi.
>
> **Phụ thuộc Flow 3 (mục A, B1–B5 ở đầu file):** EC2/EC3 chỉ kích hoạt được BACKUP/RETURN khi Flow 3 đã sửa kiểm tra xung đột lịch (B1–B5) và EC1/EC2 nhận `incidentReportId` (D1, D2). Chưa sửa thì UC-59 gặp `409 SCHEDULE_CONFLICT` giả. "Chặng hiện tại" trong RT1 theo quy tắc M9 của Flow 4 (mục C).

| Bước UC-59                                                      | API                                                                                           | Ghi chú                                                                             |
| --------------------------------------------------------------- | --------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| 1. RC xem sự cố + vị trí xe + chặng còn lại                     | IN8, **RT1**, Flow 4 GP1 (vị trí xe), OT4 (chặng)                                             |                                                                                     |
| 2–3. Chọn BACKUP, kiểm giờ lái (BR-033), trạm nghỉ 24h (BR-034) | **RT1** (`checks[]`)                                                                          | Kết quả kiểm từ Flow 3 (R5–R8 khi tạo BACKUP), RT1 chỉ trả lại, không tính theo GPS |
| 4. RC trình LM                                                  | Flow 3 **EC1**                                                  | Không đổi trạng thái RoutePlan                                            |
| 5–6. LM duyệt, kích hoạt                                        | Flow 3 **EC2** (BACKUP), cuối cùng `ACTIVE`; chặng primary chưa đi gán `superseded_at`        | LM tự duyệt không qua EC1: ALT-03                                                   |
| ALT-01.2 RC báo PRIMARY + BACKUP không khả thi                  | **RT2**                                                                                       |                                                                                     |
| ALT-01.5 LM quyết định tạm dừng chờ                             | **RT3**                                                                                       |                                                                                     |
| ALT-01.6 → ALT-02 LM quyết định quay đầu                        | Flow 3 **RP1** (RETURN) → **EC2** → **RP7** → **EC3** → **EC4**                               | `EXTRA` phải `APPROVED` trước khi kích hoạt                                |
| EXC-01 không có xe thay                                         | Flow 3 **OS1** (thuê ngoài, UC-52) hoặc CO1 danh mục `EMERGENCY_STABLE`/`REPLACEMENT_VEHICLE` |                                                                                     |
| Phí đổi tuyến / thuê xe thay                                    | **CO1**                                                                                       |                                                                                     |

| #   | API                                        | Method & Endpoint                                       | Role   |
| --- | ------------------------------------------ | ------------------------------------------------------- | ------ |
| RT1 | Ngữ cảnh chuyển lộ trình của sự cố         | `GET /incidents/{incidentReportId}/reroute-context`     | LM, RC |
| RT2 | RC báo PRIMARY và BACKUP đều không khả thi | `POST /incidents/{incidentReportId}/reroute-escalation` | RC     |
| RT3 | LM quyết định tạm dừng chờ (Hold & Wait)   | `POST /incidents/{incidentReportId}/route-hold`         | LM     |

**Lỗi dùng chung (RT1–RT3):**

| HTTP | errorCode                  | Message                                                                          | Dùng ở   |
| ---- | -------------------------- | -------------------------------------------------------------------------------- | -------- |
| 404  | `INCIDENT_NOT_FOUND`       | Incident not found                                                               | RT1–RT3  |
| 403  | `FORBIDDEN`                | Only the assigned coordinator / logistics manager can access emergency rerouting | RT1–RT3  |
| 409  | `TRANSPORT_NOT_IN_TRANSIT` | The transport is not in transit                                                  | RT2, RT3 |
| 422  | `INVALID_INCIDENT_STATUS`  | The incident is already resolved or cancelled                                    | RT2, RT3 |

### RT1. Ngữ cảnh chuyển lộ trình của sự cố

UC-59 bước 1–3. Gộp một lần gọi cho màn **Xử lý Lộ trình Khẩn cấp**: sự cố, chặng hiện tại (có `actual_departure_at`, chưa có `actual_arrival_at`; mục C8) và chặng còn lại (chưa có `actual_departure_at`), các phương án BACKUP/RETURN của TransportPlan kèm kết quả kiểm tra, hồ sơ pháp lý, hold. Không ghi DB. Vị trí xe tức thời lấy từ Flow 4 GP1 (`truck`) để vẽ bản đồ.

`GET /api/v1/incidents/{incidentReportId}/reroute-context`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Reroute context retrieved successfully",
  "value": {
    "serverTime": "2026-10-18T07:20:00Z",
    "incident": {
      "incidentReportId": "uuid",
      "incidentCode": "INC-20261018-0042",
      "category": "VEHICLE",
      "severity": "HIGH",
      "status": "PENDING",
      "title": "Engine failure on motorway A1",
      "vehicleOperable": false,
      "occurredAt": "2026-10-18T06:40:00Z"
    },
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "IN_TRANSIT",
      "transportPlanId": "uuid"
    },
    "currentSegment": {
      "routePlanRouteId": "uuid",
      "routePlanId": "uuid",
      "sequenceNo": 2,
      "routeType": "PRIMARY",
      "fromLocation": {
        "locationId": "uuid",
        "locationName": "Lille Rest Stop",
        "locationType": "REST_STOP",
        "city": "Lille",
        "country": "FR",
        "latitude": 50.6292,
        "longitude": 3.0573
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
      "status": "IN_TRANSIT",
      "plannedArrivalAt": "2026-10-18T09:30:00Z"
    },
    "remainingSegments": [
      {
        "routePlanRouteId": "uuid",
        "sequenceNo": 3,
        "routeType": "PRIMARY",
        "fromLocation": {
          "locationId": "uuid",
          "locationName": "Calais BCP",
          "country": "FR",
          "latitude": 50.9513,
          "longitude": 1.8587
        },
        "toLocation": {
          "locationId": "uuid",
          "locationName": "Newmarket Stables",
          "country": "GB",
          "latitude": 52.245,
          "longitude": 0.405
        },
        "status": "PLANNED",
        "plannedArrivalAt": "2026-10-19T08:00:00Z"
      }
    ],
    "backupPlans": [
      {
        "routePlanId": "uuid",
        "routePlanCode": "RP-20261003-0002",
        "status": "CONFIRMED",
        "branchSequenceNo": 3,
        "branchLocation": {
          "locationId": "uuid",
          "locationName": "Lille Rest Stop",
          "locationType": "REST_STOP",
          "city": "Lille",
          "country": "FR",
          "latitude": 50.6292,
          "longitude": 3.0573
        },
        "totalDistanceKm": 360.5,
        "estimatedDurationMinutes": 480,
        "plannedArrivalAt": "2026-10-19T11:00:00Z",
        "etaDelayMinutes": 180,
        "isAvailable": true,
        "unavailableReason": null,
        "checks": [
          {
            "code": "DRIVING_HOURS_BR033",
            "passed": true,
            "message": "Longest continuous driving is 6h 30m (limit 24h)"
          },
          {
            "code": "REST_STOP_24H_BR034",
            "passed": true,
            "message": "Total trip is longer than 24h and the route has a 24h rest stop"
          }
        ]
      }
    ],
    "returnPlan": null,
    "complianceDossiers": [
      {
        "complianceDossierId": "uuid",
        "dossierCode": "CDOS-20261002-0001",
        "dossierType": "MAIN",
        "status": "APPROVED"
      }
    ],
    "hold": null,
    "availableActions": ["REQUEST_BACKUP", "ESCALATE_REROUTE", "CREATE_RETURN"]
  }
}
```

- `backupPlans`: mọi RoutePlan `BACKUP` chưa hủy của TransportPlan. `isAvailable = true` khi `status = CONFIRMED` (hoặc `ACTIVE` đang áp dụng), `false` kèm `unavailableReason` (`NOT_CONFIRMED`, `ALREADY_ACTIVE`, `SEGMENT_LOCKED`…). `etaDelayMinutes` = `plannedArrivalAt` mới − `plannedArrivalAt` của PRIMARY (có thể âm). `checks[]` là kết quả kiểm tra tĩnh của chính plan (BR-033 giờ lái liên tục ≤ 24h, nghỉ ≥ 45 phút; BR-034 trạm 24h khi hành trình > 24h), **không** tính theo vị trí GPS.
- `returnPlan`: RoutePlan `RETURN` chưa hủy của TransportPlan (cùng shape `backupPlans[]` trừ `branch*`), `null` nếu chưa có. Dùng để FE biết đã tạo RETURN qua RP1 chưa và trạng thái EC2/RP7/EC3.
- `complianceDossiers`: để LM thấy `MAIN` giữ `APPROVED`, `EXTRA` (nếu có) ở trạng thái nào (BR-048, EXC-02). Thiếu hồ sơ `EXTRA` mà chọn RETURN thì FE hiển thị cảnh báo tái nhập qua biên giới (UC-59 EXC-02).
- `availableActions`: `REQUEST_BACKUP` (EC1; RC, có ≥ 1 backup khả dụng), `APPROVE_BACKUP` (EC2; LM), `ESCALATE_REROUTE` (RT2; RC), `HOLD_ROUTE` (RT3; LM), `CREATE_RETURN` (RP1; RC hoặc LM, chưa có RETURN), `ACTIVATE_RETURN` (EC3; LM, `EXTRA` `APPROVED`). Mỗi lần có một trong các việc trên thì tên xuất hiện đúng role.

### RT2. RC báo PRIMARY và BACKUP đều không khả thi

UC-59 ALT-01 bước 2–3. Chỉ gửi thông báo cho LM và chuyển quyền quyết định sang LM; **không** đổi RoutePlan. Cùng transaction: `REPORTED → PENDING`, `Notification` `ROUTE` `URGENT` cho mọi LM `is_active`.

`POST /api/v1/incidents/{incidentReportId}/reroute-escalation` · `Content-Type: application/json`

| Field                  | Type    | Bắt buộc | Mô tả                                                        |
| ---------------------- | ------- | -------- | ------------------------------------------------------------ |
| `reason`               | string  | Yes      | Tình trạng PRIMARY và BACKUP, ≥ 10 ký tự                     |
| `suggestedAction`      | string  | No       | `HOLD` hoặc `RETURN` (đề xuất của RC, LM không bị ràng buộc) |
| `suggestedHoldMinutes` | integer | No       | Khi `suggestedAction = HOLD`, 15–240                         |
| `blockedRoutePlanIds`  | uuid[]  | No       | Các RoutePlan RC đã kiểm và thấy không khả thi               |

```json
{
  "reason": "Snow closed both mountain passes. The backup route via Reims is blocked by a major accident.",
  "suggestedAction": "HOLD",
  "suggestedHoldMinutes": 180,
  "blockedRoutePlanIds": ["uuid"]
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Escalation sent to the logistics manager",
  "value": {
    "incidentReportId": "uuid",
    "incidentStatus": "PENDING",
    "notifiedLogisticsManagers": [
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-001",
        "fullName": "Pham Quang Minh",
        "role": "LOGISTICS_MANAGER"
      }
    ],
    "sentAt": "2026-10-18T07:25:00Z"
  }
}
```

### RT3. LM quyết định tạm dừng chờ (Hold & Wait)

UC-59 ALT-01 bước 5. LM chỉ đạo xe vào bãi an toàn gần nhất, đặt thời gian chờ tối đa. Cùng transaction: `REPORTED → PENDING` (nếu cần), ghi hold, thông báo Driver + Escort của chặng hiện tại (kèm `monitorIntervalMinutes` để Escort đo sinh hiệu theo Flow 4 HL1) và RC. **Không** đổi Transport (R16). Khi hết giờ, job `HOLD_EXPIRED` gửi LM + RC `URGENT`.

`POST /api/v1/incidents/{incidentReportId}/route-hold` · `Content-Type: application/json`

| Field                    | Type    | Bắt buộc | Mô tả                                                  |
| ------------------------ | ------- | -------- | ------------------------------------------------------ |
| `holdMinutes`            | integer | Yes      | 15–240                                                 |
| `reason`                 | string  | Yes      | ≥ 10 ký tự                                             |
| `monitorIntervalMinutes` | integer | No       | Chu kỳ đo sinh hiệu, 10–120, mặc định 30               |
| `safeStopLocationId`     | uuid    | No       | `Location` bãi đỗ/trạm dịch vụ an toàn gần nhất (LOC1) |

```json
{
  "holdMinutes": 180,
  "reason": "Both routes are closed by snow. Horses are stable. Wait for the backup road to reopen.",
  "monitorIntervalMinutes": 30,
  "safeStopLocationId": "uuid"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport put on hold successfully",
  "value": {
    "incidentReportId": "uuid",
    "incidentStatus": "PENDING",
    "hold": {
      "status": "ACTIVE",
      "startedAt": "2026-10-18T07:30:00Z",
      "holdUntil": "2026-10-18T10:30:00Z",
      "holdMinutes": 180,
      "monitorIntervalMinutes": 30,
      "reason": "Both routes are closed by snow. Horses are stable. Wait for the backup road to reopen.",
      "safeStopLocation": {
        "locationId": "uuid",
        "locationName": "Lille Service Area",
        "locationType": "REST_STOP",
        "city": "Lille",
        "country": "FR",
        "latitude": 50.631,
        "longitude": 3.06
      },
      "decidedBy": {
        "employeeId": "uuid",
        "fullName": "Pham Quang Minh",
        "role": "LOGISTICS_MANAGER"
      }
    },
    "notified": [
      { "employeeId": "uuid", "fullName": "Tran Van Nam", "role": "DRIVER" },
      { "employeeId": "uuid", "fullName": "Le Thi Mai", "role": "ESCORT" },
      {
        "employeeId": "uuid",
        "fullName": "Nguyen Thi Lan",
        "role": "FLEET_ROUTE_COORDINATOR"
      }
    ]
  }
}
```

Lỗi riêng: `409 HOLD_ALREADY_ACTIVE` ("The transport is already on hold until {holdUntil}"), `404 LOCATION_NOT_FOUND`.

---

### 13.1. Chi phí khẩn cấp (UC-60, UC-61)

| #   | API                       | Method & Endpoint                                                 | Role                         |
| --- | ------------------------- | ----------------------------------------------------------------- | ---------------------------- |
| CO1 | Đề xuất chi phí khẩn cấp  | `POST /incidents/{incidentReportId}/emergency-cost-requests`      | DRV, ESC, RC                 |
| CO2 | Danh sách yêu cầu chi phí | `GET /emergency-cost-requests`                                    | LM, RC, TS, DRV, ESC         |
| CO3 | Chi tiết yêu cầu chi phí  | `GET /emergency-cost-requests/{emergencyCostRequestId}`           | LM, RC, TS, DRV, ESC         |
| CO4 | Hủy đề xuất               | `POST /emergency-cost-requests/{emergencyCostRequestId}/cancel`   | DRV, ESC, RC (người đề xuất) |
| CO5 | LM duyệt hoặc từ chối     | `POST /emergency-cost-requests/{emergencyCostRequestId}/decision` | LM                           |

**Lỗi dùng chung (CO1–CO5):**

| HTTP | errorCode                  | Message                                                                                 | Dùng ở   |
| ---- | -------------------------- | --------------------------------------------------------------------------------------- | -------- |
| 404  | `INCIDENT_NOT_FOUND`       | Incident not found                                                                      | CO1      |
| 404  | `EMERGENCY_COST_NOT_FOUND` | Emergency cost request not found                                                        | CO2–CO5  |
| 403  | `FORBIDDEN`                | You are not allowed to perform this action on emergency costs                           | CO1–CO5  |
| 422  | `INVALID_INCIDENT_STATUS`  | Cannot create or decide an emergency cost for an incident that is resolved or cancelled | CO1, CO5 |
| 409  | `INVALID_TRANSPORT_STATUS` | Emergency cost can only be requested while the transport is IN_TRANSIT                  | CO1      |

### CO1. Đề xuất chi phí khẩn cấp

UC-60 Main Flow bước 2–6, ALT-01. FE mở form từ Chi tiết sự cố (IN8) hoặc màn Xử lý lộ trình (RT1). Một transaction: sinh `requestCode`, tạo `EmergencyCostRequest` (`status = PENDING`, `currency = 'VND'`, `requested_at = now()`), `REPORTED → PENDING` nếu người tạo là RC, ghi `Notification` cho mọi LM (bảng Thông báo).

`POST /api/v1/incidents/{incidentReportId}/emergency-cost-requests` · `Content-Type: application/json`

| Field             | Type     | Bắt buộc | Mô tả                                                                                                                           |
| ----------------- | -------- | -------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `category`        | string   | Yes      | `emergency_cost_category`                                                                                                       |
| `requestedAmount` | integer  | Yes      | VND `> 0` (BR-058). Số thập phân/chữ → `400 VALIDATION_ERROR` ("Amount must be a whole number of VND")                          |
| `description`     | string   | Yes      | ≥ 10 ký tự: đơn vị cung cấp, nội dung việc                                                                                      |
| `justification`   | string   | Yes      | ≥ 10 ký tự: lý do bắt buộc chi ngay                                                                                             |
| `invoiceRequired` | boolean  | No       | Screen §7: cần hóa đơn VAT. Mặc định `false`. ⏳ ghép dòng "Cần hóa đơn VAT: Có/Không" vào cuối `description`          |
| `photoFiles`      | object[] | No       | Screen §7: ảnh biên lai / báo giá: mảng `{ "publicId": "…" }` (upload presigned trước), ≤ 5, JPG/PNG ≤ 10MB. ⏳ chưa lưu |

Không có `currency` trong request (E12). Người tạo gồm `DRV`, `ESC`, `RC`.

```json
{
  "category": "TOWING",
  "requestedAmount": 15000000,
  "description": "Specialised tow truck for the 5-ton horse truck from motorway A1 to the nearest authorised garage in Lille.",
  "justification": "The truck cannot move and the horses must leave the hard shoulder as soon as possible."
}
```

**`201 Created`** — `value` là [`EmergencyCostRequest`](#35-emergencycostrequest):

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Emergency cost request ECR-20261018-0007 sent to the logistics manager",
  "value": {
    "emergencyCostRequestId": "uuid",
    "requestCode": "ECR-20261018-0007",
    "incident": {
      "incidentReportId": "uuid",
      "incidentCode": "INC-20261018-0042",
      "category": "VEHICLE",
      "severity": "HIGH",
      "status": "REPORTED",
      "transportId": "uuid"
    },
    "category": "TOWING",
    "description": "Specialised tow truck for the 5-ton horse truck from motorway A1 to the nearest authorised garage in Lille.",
    "justification": "The truck cannot move and the horses must leave the hard shoulder as soon as possible.",
    "requestedAmount": 15000000,
    "approvedAmount": null,
    "currency": "VND",
    "status": "PENDING",
    "requestedAt": "2026-10-18T06:50:00Z",
    "requestedBy": null,
    "decision": null,
    "createdAt": "2026-10-18T06:50:00Z",
    "updatedAt": "2026-10-18T06:50:00Z"
  }
}
```

Một sự cố có thể có nhiều yêu cầu (ALT-01: lần 1 `TOWING` của Driver, lần 2 `REPLACEMENT_VEHICLE` của RC); không giới hạn số lần. Lỗi riêng: `422 INVALID_INCIDENT_STATUS`, `409 INVALID_TRANSPORT_STATUS`.

### CO2. Danh sách yêu cầu chi phí

UC-61 Trigger: mục **Emergency Cost Approvals** ở sidebar/dashboard của LM; cũng là danh sách của người đề xuất.

`GET /api/v1/emergency-cost-requests`

| Query                             | Type   | Bắt buộc | Mô tả                                                                            |
| --------------------------------- | ------ | -------- | -------------------------------------------------------------------------------- |
| `status`                          | string | No       | `emergency_cost_status`, nhiều giá trị cách nhau dấu phẩy. LM mặc định `PENDING` |
| `category`                        | string | No       | `emergency_cost_category`                                                        |
| `incidentReportId`, `transportId` | uuid   | No       |                                                                                  |
| `fromDate`, `toDate`              | string | No       | Lọc theo `requestedAt`                                                           |
| `keyword`                         | string | No       | Khớp `requestCode`, `incidentCode`                                               |
| `pageIndex`, `pageSize`, `sortBy` |        | No       | Mặc định `sortBy = requestedAt:desc`                                             |

Phạm vi theo role: `LM` thấy tất cả; `RC` request của Transport mình được phân công; `TS` đọc tất cả; `DRV`/`ESC` request của mình. `CUS` → `403`.

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Emergency cost requests retrieved successfully",
  "value": {
    "serverTime": "2026-10-18T07:00:00Z",
    "counts": { "pending": 2, "approved": 5, "rejected": 1, "cancelled": 0 },
    "items": [
      {
        "emergencyCostRequestId": "uuid",
        "requestCode": "ECR-20261018-0007",
        "incident": {
          "incidentReportId": "uuid",
          "incidentCode": "INC-20261018-0042",
          "category": "VEHICLE",
          "severity": "HIGH",
          "status": "PENDING",
          "transportId": "uuid"
        },
        "transportCode": "TR-20261001-0005",
        "category": "TOWING",
        "requestedAmount": 15000000,
        "approvedAmount": null,
        "currency": "VND",
        "status": "PENDING",
        "requestedAt": "2026-10-18T06:50:00Z",
        "requestedBy": null,
        "updatedAt": "2026-10-18T06:50:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### CO3. Chi tiết yêu cầu chi phí

UC-61 bước 1–2. Trả đủ hồ sơ để LM thẩm định: yêu cầu, sự cố, các yêu cầu khác của cùng sự cố, vị trí xe, sức khỏe đàn ngựa, lộ trình đang áp dụng.

`GET /api/v1/emergency-cost-requests/{emergencyCostRequestId}`

**`200 OK`** — `value` là `EmergencyCostRequest` (mục 3.5, có `availableActions`) cộng:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Emergency cost request retrieved successfully",
  "value": {
    "emergencyCostRequestId": "uuid",
    "requestCode": "ECR-20261018-0007",
    "category": "TOWING",
    "requestedAmount": 15000000,
    "approvedAmount": null,
    "currency": "VND",
    "status": "PENDING",
    "justification": "The truck cannot move and the horses must leave the hard shoulder as soon as possible.",
    "requestedAt": "2026-10-18T06:50:00Z",
    "requestedBy": null,
    "decision": null,
    "availableActions": ["DECIDE"],
    "incidentSummary": {
      "incidentReportId": "uuid",
      "incidentCode": "INC-20261018-0042",
      "category": "VEHICLE",
      "severity": "HIGH",
      "status": "PENDING",
      "title": "Engine failure on motorway A1",
      "occurredAt": "2026-10-18T06:40:00Z",
      "location": {
        "locationId": "uuid",
        "locationName": "Lille Rest Stop",
        "locationType": "REST_STOP",
        "city": "Lille",
        "country": "FR",
        "latitude": 50.6292,
        "longitude": 3.0573
      },
      "vehicle": {
        "vehicleId": "uuid",
        "vehicleCode": "VH-0003",
        "licensePlate": "AB-123-CD",
        "status": "IN_USE"
      }
    },
    "otherRequests": [
      {
        "emergencyCostRequestId": "uuid",
        "requestCode": "ECR-20261018-0008",
        "category": "REPLACEMENT_VEHICLE",
        "requestedAmount": 30000000,
        "approvedAmount": null,
        "status": "PENDING"
      }
    ],
    "horseHealthSummary": {
      "total": 5,
      "normal": 4,
      "observationRequired": 0,
      "atRisk": 1,
      "critical": 0,
      "noData": 0
    },
    "currentRoute": {
      "routePlanId": "uuid",
      "routePlanCode": "RP-20261003-0001",
      "routeType": "PRIMARY",
      "status": "ACTIVE"
    },
    "serverTime": "2026-10-18T07:00:00Z",
    "createdAt": "2026-10-18T06:50:00Z",
    "updatedAt": "2026-10-18T06:50:00Z"
  }
}
```

`horseHealthSummary` giống Flow 4 OT3 (đếm theo `HorseHealthLog` mới nhất mỗi ngựa).

### CO4. Hủy đề xuất

UC-60 ALT-02. Người đề xuất tự khắc phục được sự cố hoặc có bảo hiểm trả trực tiếp. Chỉ khi `PENDING` (R12).

`POST /api/v1/emergency-cost-requests/{emergencyCostRequestId}/cancel` · `Content-Type: application/json`

| Field                | Type   | Bắt buộc | Mô tả                   |
| -------------------- | ------ | -------- | ----------------------- |
| `lastUpdatedAt`      | string | Yes      | `updatedAt` của request |
| `cancellationReason` | string | Yes      | ≥ 10 ký tự sau trim     |

```json
{
  "lastUpdatedAt": "2026-10-18T06:50:00Z",
  "cancellationReason": "The insurer sent a free tow truck, no payment needed."
}
```

**`200 OK`** — `value` là `EmergencyCostRequest` với `status = CANCELLED`, `cancelledAt`, `cancellationReason`; notification `NORMAL` cho LM.

Lỗi riêng: `409 INVALID_EMERGENCY_COST_STATUS` ("Only a pending request can be cancelled"), `409 EMERGENCY_COST_MODIFIED`, `403 FORBIDDEN` (không phải người đề xuất).

### CO5. LM duyệt hoặc từ chối

UC-61 Main Flow bước 4–7, ALT-01, ALT-02. Một transaction (R8): tạo `CostApprovalDecision` (`employee_id` = LM, `decided_at = now()`), cập nhật `EmergencyCostRequest` (`status`, `approved_amount`, `updated_at`), `REPORTED → PENDING`, ghi `Notification` cho người đề xuất. Số `approvedAmount` được dùng khi đóng sự cố ở Flow 4 (UC-71) và khi lập hóa đơn ở Flow 1 (UC-18); Flow 3 không có số thực chi.

`POST /api/v1/emergency-cost-requests/{emergencyCostRequestId}/decision` · `Content-Type: application/json`

**Khóa xe:** khi `decision = APPROVE` cho chi phí `category = REPLACEMENT_VEHICLE`, BE tra `VehicleIncidentDetail` của sự cố. Nếu sự cố báo `vehicleOperable = false` **và** `replacementVehicleRequired = true` thì xe đó sang `OUT_OF_SERVICE` (cùng transaction, khóa dòng xe); xe đã `OUT_OF_SERVICE` giữ nguyên. `REJECT`, xe còn chạy được, hoặc chi phí loại khác (`TOWING`, `VEHICLE_REPAIR`…) thì xe không đổi. Response không báo xe bị khóa; FE tải lại sự cố (IN8) hoặc xe (`GET /vehicles/{id}`) để thấy trạng thái mới. Chi tiết: `incident-severity-cancel-vehicle-lock.md` mục 6.

| Field            | Type    | Bắt buộc                                                            | Mô tả                                                                      |
| ---------------- | ------- | ------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| `lastUpdatedAt`  | string  | Yes                                                                 | `updatedAt` của request                                                    |
| `decision`       | string  | Yes                                                                 | `APPROVE` hoặc `REJECT` (map sang `approval_decision.APPROVED`/`REJECTED`) |
| `approvedAmount` | integer | Khi `APPROVE` (mặc định = `requestedAmount`)                        | VND `> 0` và `≤ requestedAmount`. `REJECT` thì bỏ qua (BE đặt `0`)         |
| `decisionReason` | string  | Khi `REJECT`, hoặc `APPROVE` với `approvedAmount < requestedAmount` | ≥ 10 ký tự sau trim                                                        |

```json
{
  "lastUpdatedAt": "2026-10-18T06:50:00Z",
  "decision": "APPROVE",
  "approvedAmount": 15000000,
  "decisionReason": "Approved the tow to the authorised garage. Please keep the official invoice."
}
```

**`200 OK`** — `value` là `EmergencyCostRequest` (mục 3.5) sau quyết định:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Emergency cost request ECR-20261018-0007 approved",
  "value": {
    "emergencyCostRequestId": "uuid",
    "requestCode": "ECR-20261018-0007",
    "category": "TOWING",
    "requestedAmount": 15000000,
    "approvedAmount": 15000000,
    "currency": "VND",
    "status": "APPROVED",
    "decision": {
      "decision": "APPROVED",
      "approvedAmount": 15000000,
      "decisionReason": "Approved the tow to the authorised garage. Please keep the official invoice.",
      "decidedBy": {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-001",
        "fullName": "Pham Quang Minh",
        "role": "LOGISTICS_MANAGER"
      },
      "decidedAt": "2026-10-18T07:00:00Z"
    },
    "updatedAt": "2026-10-18T07:00:00Z"
  }
}
```

Lỗi riêng:

| HTTP | errorCode                        | Message                                                                                                                                                 |
| ---- | -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 409  | `EMERGENCY_COST_ALREADY_DECIDED` | This request was already processed by {name} at {time}. Please reload the page (UC-61 EXC-01; kèm `value.decidedBy`, `value.decidedAt`, `value.status`) |
| 409  | `EMERGENCY_COST_MODIFIED`        | The request was just modified. Please reload the page                                                                                                   |
| 422  | `AMOUNT_EXCEEDS_REQUESTED`       | The approved amount must not exceed the requested amount and must be greater than 0 (UC-61 EXC-03)                                                      |
| 400  | `VALIDATION_ERROR`               | `decisionReason` thiếu/ngắn khi `REJECT` hoặc duyệt giảm                                                                                                |

---

---

