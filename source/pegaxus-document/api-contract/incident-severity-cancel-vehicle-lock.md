# Sự cố: hạ mức độ, hủy báo nhầm và khóa xe

> Ngày: 27/10/2026 · Nguồn: code BE `IncidentService/Lifecycle.cs`, `IncidentService/CostCommands.cs`, `IncidentService/Reporting.cs`, `IncidentsController.cs`
> Test: `Pegaxus.Service.Test/Incident/IncidentManagementRulesTests.cs`
> Liên quan: `api-contract/flow5.md` (IN1, IN10, IN12, CO3), `Backend.Everything/VEHICLE_REPLACEMENT_MID_TRIP_FLOW.md`

## 1. Tóm tắt

**Không thêm API nào, không thêm trường request hay response, không đổi DB** (chỉ thêm một giá trị `LOWER_SEVERITY` trong mảng `availableActions`, xem mục 10). Ba quy tắc thay đổi trong các endpoint có sẵn:

| # | Thay đổi | Endpoint |
|---|---|---|
| 1 | **LM được hạ mức độ nghiêm trọng.** Người khác vẫn chỉ nâng được | `POST /incidents/{id}/raise-severity` (IN12) |
| 2 | **Tài xế/hộ tống được gán vào chuyến tự hủy sự cố báo nhầm**, khi sự cố còn `REPORTED` và chưa có chi phí | `POST /incidents/{id}/cancel` (IN10) |
| 3 | **Xe chỉ bị khóa `OUT_OF_SERVICE` khi LM duyệt chi phí `REPLACEMENT_VEHICLE`**, không còn khóa lúc báo cáo | `POST /incidents/vehicle` (IN1) và `POST /emergency-cost-requests/{id}/decision` (CO3) |
| 4 | Đổi xe giữa chặng từ chối xe mới đang nằm trong sự cố báo không chạy được | `PATCH /route-plans/{id}/vehicles` |

## 2. So sánh với trước đây

| Việc | Trước | Sau |
|---|---|---|
| Hạ mức độ | Không ai hạ được. Gửi mức thấp hơn nhận `422 SEVERITY_CANNOT_DECREASE` | Chỉ **LM** hạ được. Người khác nhận `403 SEVERITY_LOWER_MANAGER_ONLY`. Mã `SEVERITY_CANNOT_DECREASE` không còn |
| Nâng mức độ | LM, RC, tài xế, hộ tống được gán | Không đổi |
| Hủy sự cố | Chỉ LM (kể cả lớp quyền của endpoint chỉ cho LM) | LM như cũ; thêm **tài xế/hộ tống được gán** (xem mục 4). RC vẫn không hủy được |
| Báo nhầm của crew | Chỉ `self-resolve`, sự cố bị ghi là **đã giải quyết** | Hủy được, sự cố ghi là **`CANCELLED`** nên không tính vào số liệu sự cố thật |
| Xe lúc báo sự cố xe (`vehicleOperable = false` và `replacementVehicleRequired = true`) | Xe sang `OUT_OF_SERVICE` ngay lập tức | Xe **giữ nguyên** trạng thái; `effects.vehicleStatusChanged` luôn `false` |
| Xe bị khóa khi nào | Lúc báo cáo | Khi LM **duyệt** chi phí `REPLACEMENT_VEHICLE` (CO3) |
| Báo nhầm có để lại xe kẹt | Có: xe `OUT_OF_SERVICE`, phải đổi tay | Không: xe chưa bao giờ bị khóa |
| Đổi xe giữa chặng, xe mới đang nằm trong sự cố mở báo không chạy được | Cho phép (trong khoảng LM chưa duyệt) | `422 VEHICLE_UNAVAILABLE` |

## 3. IN12 — Đổi mức độ nghiêm trọng

`POST /api/v1/incidents/{incidentReportId}/raise-severity` · Role: `LM`, `RC` (được phân công), `DRV`, `ESC` (được phân công)

Route và body **không đổi**; endpoint nay vừa nâng vừa hạ tùy `severity` gửi lên so với mức hiện tại.

### Request

```json
{
  "lastUpdatedAt": "2026-10-27T06:42:10Z",
  "severity": "MEDIUM",
  "reason": "The fire was put out and no horse was hurt, so the risk is lower now."
}
```

| Trường | Kiểu | Bắt buộc | Ghi chú |
|---|---|---|---|
| `lastUpdatedAt` | datetime | có | `updatedAt` của sự cố lúc FE tải, chống ghi đè |
| `severity` | string | có | `LOW`, `MEDIUM`, `HIGH` hoặc `CRITICAL`. Cao hơn mức hiện tại là nâng, thấp hơn là hạ |
| `reason` | string | có | Từ 10 đến 2000 ký tự sau khi trim. BE nối vào `description` kèm tên người làm và giờ UTC |

### Quy tắc

| Gửi mức | Người gọi | Kết quả |
|---|---|---|
| Cao hơn | LM, RC được gán, tài xế/hộ tống được gán | Nâng, như cũ |
| Thấp hơn | **LM** | Hạ |
| Thấp hơn | RC, tài xế, hộ tống | `403 SEVERITY_LOWER_MANAGER_ONLY` |
| Bằng | Bất kỳ | `422 SEVERITY_UNCHANGED` |

Chỉ làm được khi sự cố `REPORTED` hoặc `PENDING`. `status` không đổi.

### Response `200` khi LM hạ mức

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident INC-20261027-0042 severity lowered from CRITICAL to MEDIUM",
  "value": {
    "incidentReportId": "c7d1e5a2-3b4f-4a60-9e8d-1f2a3b4c5d6e",
    "incidentCode": "INC-20261027-0042",
    "severity": "MEDIUM",
    "status": "PENDING",
    "description": "… \n[2026-10-27T06:50:00Z · Văng Khánh Khuyên] The fire was put out and no horse was hurt, so the risk is lower now.",
    "updatedAt": "2026-10-27T06:50:00Z",
    "effects": { "customerNotified": false, "notifiedPriority": "NORMAL", "emailQueued": false },
    "…": "các trường còn lại như Incident (flow5.md mục 3.2)"
  }
}
```

**Khác với khi nâng mức:**

| | Nâng | Hạ |
|---|---|---|
| Chữ trong `message` | `severity raised from X to Y` | `severity lowered from X to Y` |
| `effects.customerNotified` | `true` khi mức mới là `HIGH` hoặc `CRITICAL` | Luôn `false` (không thu hồi thông báo đã gửi cho khách) |
| `effects.emailQueued` | `true` khi mức mới là `HIGH`/`CRITICAL` (email cho LM) | Luôn `false` |
| `effects.notifiedPriority` | `NORMAL` hoặc `URGENT` | `NORMAL` |
| Thông báo trong app | LM, RC, TS (ưu tiên theo mức mới) | RC và TS, trừ người vừa hạ. Tiêu đề "Incident … severity lowered" |

### Lỗi

| HTTP | `errorCode` | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `severity` sai giá trị; `reason` rỗng hoặc dưới 10 ký tự |
| 403 | `FORBIDDEN` | Sai vai trò, hoặc RC/tài xế/hộ tống không được gán vào chuyến |
| 403 | `SEVERITY_LOWER_MANAGER_ONLY` | **Mới.** Không phải LM mà gửi mức thấp hơn mức hiện tại |
| 404 | `INCIDENT_NOT_FOUND` | Không có sự cố |
| 409 | `INCIDENT_MODIFIED` | `lastUpdatedAt` đã cũ |
| 422 | `SEVERITY_UNCHANGED` | Mức gửi lên bằng mức hiện tại |
| 422 | `INVALID_INCIDENT_STATUS` | Sự cố đã `RESOLVED` hoặc `CANCELLED` |

> Mã `422 SEVERITY_CANNOT_DECREASE` đã bỏ. FE xử lý `403 SEVERITY_LOWER_MANAGER_ONLY` thay cho nó.

## 4. IN10 — Hủy sự cố báo nhầm

`POST /api/v1/incidents/{incidentReportId}/cancel` · Role: `LM`, `DRV`, `ESC` (được gán). RC vẫn nhận `403`.

Route và body **không đổi**. Lớp quyền của endpoint trước chỉ cho LM vào; nay cho `LM`, `RC`, `DRV`, `ESC` vào rồi BE kiểm tiếp theo bảng dưới.

### Request

```json
{
  "lastUpdatedAt": "2026-10-27T06:42:10Z",
  "cancellationReason": "Reported by mistake, the truck only stopped for a routine check."
}
```

| Trường | Kiểu | Bắt buộc | Ghi chú |
|---|---|---|---|
| `lastUpdatedAt` | datetime | có | `updatedAt` của sự cố |
| `cancellationReason` | string | có | Từ 10 đến 2000 ký tự sau khi trim |

### Ai hủy được và khi nào

| Người gọi | Điều kiện hủy được | Không đạt |
|---|---|---|
| LM | Sự cố `REPORTED` hoặc `PENDING`, không có chi phí `APPROVED`. Chi phí `PENDING` tự `CANCELLED` theo | `422 INVALID_INCIDENT_STATUS`, `422 HAS_APPROVED_EMERGENCY_COST` (như cũ) |
| Tài xế/hộ tống được gán vào chuyến | Sự cố còn **`REPORTED`** (LM chưa nhận) **và** không có chi phí `PENDING` hoặc `APPROVED` | `422 INVALID_INCIDENT_STATUS` (đã `PENDING` hoặc đã đóng), `422 HAS_OPEN_EMERGENCY_COSTS` |
| RC | Không | `403 FORBIDDEN` |
| Tài xế/hộ tống không được gán vào chuyến | Không | `403 FORBIDDEN` |

Không cần Transport đang `IN_TRANSIT` để hủy.

### Response `200`

Như cũ: `value` là `Incident` với `status = CANCELLED`, `cancelledAt`, `cancellationReason`, `canResolve = false`, `availableActions = []`.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident INC-20261027-0042 cancelled",
  "value": {
    "incidentReportId": "c7d1e5a2-3b4f-4a60-9e8d-1f2a3b4c5d6e",
    "incidentCode": "INC-20261027-0042",
    "status": "CANCELLED",
    "cancelledAt": "2026-10-27T06:55:00Z",
    "cancellationReason": "Reported by mistake, the truck only stopped for a routine check.",
    "canResolve": false,
    "availableActions": [],
    "updatedAt": "2026-10-27T06:55:00Z",
    "…": "các trường còn lại như Incident"
  }
}
```

### Lỗi

| HTTP | `errorCode` | Khi nào |
|---|---|---|
| 400 | `VALIDATION_ERROR` | `cancellationReason` rỗng hoặc dưới 10 ký tự |
| 403 | `FORBIDDEN` | RC, hoặc tài xế/hộ tống không được gán, hoặc vai trò khác |
| 404 | `INCIDENT_NOT_FOUND` | Không có sự cố |
| 409 | `INCIDENT_MODIFIED` | `lastUpdatedAt` đã cũ |
| 422 | `INVALID_INCIDENT_STATUS` | Sự cố đã đóng. Với crew: sự cố đã `PENDING` (message "The incident has already been accepted or closed. Ask the logistics manager to cancel it") |
| 422 | `HAS_OPEN_EMERGENCY_COSTS` | **Chỉ với crew.** Sự cố có chi phí `PENDING` hoặc `APPROVED`. `value.requests[]` = `{ emergencyCostRequestId, requestCode, status }`. Crew phải nhờ LM hủy hoặc đóng |
| 422 | `HAS_APPROVED_EMERGENCY_COST` | Chỉ với LM. Có chi phí `APPROVED`, phải đóng sự cố bằng IN9 |

### Thông báo khi hủy

| Người hủy | Ai nhận trong app | Nội dung |
|---|---|---|
| LM | Crew của chặng, người báo, RC, TS (như cũ) | "The logistics manager cancelled the incident." |
| Tài xế/hộ tống | **LM, RC, TS** (không gồm người hủy) | "The assigned crew cancelled the incident report." |

Khách chỉ nhận thông báo chung ("Transport incident cancelled") khi sự cố đang `HIGH` hoặc `CRITICAL`, như trước.

## 5. IN1 — Báo sự cố xe: xe không còn bị khóa

`POST /api/v1/incidents/vehicle` · Role: `DRV`, `ESC` (được gán)

Request **không đổi**. Hai trường `vehicleOperable` và `replacementVehicleRequired` vẫn nhận như cũ.

### Thay đổi trong response `201`

| Trường | Trước | Sau |
|---|---|---|
| `value.vehicleDetail.vehicle.status` khi `vehicleOperable = false` và `replacementVehicleRequired = true` | `OUT_OF_SERVICE` | Trạng thái hiện có của xe (thường `IN_USE`), **không đổi** |
| `value.effects.vehicleStatusChanged` | `true` trong trường hợp trên | **Luôn `false`** |

```json
{
  "value": {
    "status": "REPORTED",
    "vehicleDetail": { "vehicle": { "status": "IN_USE" }, "vehicleOperable": false, "replacementVehicleRequired": true },
    "effects": { "notifiedPriority": "URGENT", "emailQueued": true, "vehicleStatusChanged": false, "canAddHorseDetails": false }
  }
}
```

Thông báo cho LM, RC, TS và các email khẩn không đổi.

## 6. CO3 — LM duyệt chi phí: lúc xe bị khóa

`POST /api/v1/emergency-cost-requests/{emergencyCostRequestId}/decision` · Role: `LM`

Request và response **không đổi**:

```json
{ "lastUpdatedAt": "2026-10-27T07:10:00Z", "decision": "APPROVE", "approvedAmount": 30000000 }
```

### Hành vi mới

Khi `decision = APPROVE` cho chi phí `category = REPLACEMENT_VEHICLE`, BE tra `VehicleIncidentDetail` của sự cố. Nếu sự cố báo **`vehicleOperable = false`** và **`replacementVehicleRequired = true`**, xe đó sang **`OUT_OF_SERVICE`** (cùng transaction, khóa dòng xe). Xe đã `OUT_OF_SERVICE` thì giữ nguyên.

| Chi phí | Quyết định | Sự cố báo | Xe |
|---|---|---|---|
| `REPLACEMENT_VEHICLE` | `APPROVE` | không chạy được + cần xe thay | **Bị khóa `OUT_OF_SERVICE`** |
| `REPLACEMENT_VEHICLE` | `REJECT` | bất kỳ | Giữ nguyên |
| `REPLACEMENT_VEHICLE` | `APPROVE` | còn chạy được, hoặc không cần xe thay | Giữ nguyên |
| Loại khác (`TOWING`, `VEHICLE_REPAIR`...) | bất kỳ | bất kỳ | Giữ nguyên |

Response `200` không báo xe bị khóa. FE muốn hiện trạng thái xe mới thì tải lại sự cố (IN8) hoặc xe (`GET /vehicles/{id}`).

### Vì sao

Khóa xe ngay lúc báo cáo làm một báo cáo nhầm để lại xe kẹt `OUT_OF_SERVICE` sau khi hủy. BE chặn hủy sự cố đã có chi phí `APPROVED`, nên một sự cố hủy được thì xe chưa bao giờ bị khóa.

Xe đã bị khóa từ trước (do luồng cũ) giữ nguyên trạng thái trong DB.

## 7. Đổi xe giữa chặng

`PATCH /api/v1/route-plans/{routePlanId}/vehicles` (khi Route Plan `ACTIVE`)

Request và response không đổi. Thêm một kiểm tra: xe mới không được nằm trong sự cố đang `REPORTED` hoặc `PENDING` mà báo `vehicleOperable = false`; nếu có thì `422 VEHICLE_UNAVAILABLE`. Lý do: trước khi LM duyệt chi phí, xe hỏng vẫn `IN_USE`, nên cần chặn việc gán chính xe hỏng làm xe thay thế.

## 8. Tóm tắt thay đổi quyền

| Hành động | LM | RC được gán | Tài xế/hộ tống được gán |
|---|---|---|---|
| Nâng mức độ | có | có | có |
| Hạ mức độ | **có (mới)** | không | không |
| Hủy sự cố `REPORTED` chưa có chi phí | có | không | **có (mới)** |
| Hủy sự cố `PENDING` hoặc có chi phí | có | không | không |
| Tự đóng sự cố đã xử lý (`self-resolve`) | không | không | có (như cũ) |
| Đóng sự cố có quyết toán (`resolve`) | có | không | không |

## 9. Việc cho FE

1. **Màn sự cố của crew:** thêm nút "Hủy báo cáo", hiện khi `availableActions` của sự cố (IN7/IN8) có `CANCEL_INCIDENT`. Trước đây chỉ LM nhận giá trị này; nay crew được gán cũng nhận khi sự cố còn `REPORTED` và chưa có chi phí `PENDING`/`APPROVED`. Xử lý `422 HAS_OPEN_EMERGENCY_COSTS` bằng thông báo "Hãy nhờ quản lý hủy sự cố này".
2. **Màn LM:** `availableActions` có thêm giá trị **`LOWER_SEVERITY`** (chỉ LM nhận, khi mức hiện tại khác `LOW`). Khi có giá trị này cho hiện hộp hạ mức: chọn mức thấp hơn kèm lý do, gọi `raise-severity`. Giá trị `RAISE_SEVERITY` vẫn như cũ (mọi vai trò nâng được, ẩn khi đã `CRITICAL`). Hiển thị thông báo "lowered" khi hạ.
3. **Mọi vai trò khác LM:** nếu hộp đổi mức độ còn cho chọn mức thấp hơn thì ẩn các mức đó, hoặc bắt `403 SEVERITY_LOWER_MANAGER_ONLY` và báo "Chỉ quản lý mới được hạ mức độ".
4. **Sau khi báo sự cố xe:** không dùng `effects.vehicleStatusChanged` để hiện "xe đã bị khóa" nữa. Xe chỉ bị khóa sau khi LM duyệt chi phí thay xe.
5. **Sau khi LM duyệt chi phí `REPLACEMENT_VEHICLE`:** tải lại trạng thái xe nếu màn đang hiển thị.
6. **Thông báo mới:** "severity lowered" (RC, TS) và "crew cancelled the incident report" (LM, RC, TS) nằm trong danh sách thông báo thường.

## 10. `availableActions` thay đổi

Đây không phải API mới, chỉ là giá trị trong mảng `availableActions` của `Incident` (flow5 R15):

| Giá trị | Trước | Sau |
|---|---|---|
| `CANCEL_INCIDENT` | Chỉ LM | LM; **và tài xế/hộ tống được gán** khi sự cố còn `REPORTED` và không có chi phí `PENDING`/`APPROVED` |
| `LOWER_SEVERITY` | Chưa có | **Mới.** Chỉ LM, khi mức hiện tại khác `LOW` |
| `RAISE_SEVERITY` | LM, RC, crew được gán, ẩn khi `CRITICAL` | Không đổi |

## 11. Không đổi

Các API báo sự cố ngựa, nâng mức độ, `self-resolve`, `resolve` (IN9), tạo chi phí (CO1), hủy chi phí (CO2), và toàn bộ cấu trúc `Incident`. Không có migration nào.
