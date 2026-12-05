---
id: API-F3-THAY-DOI-LO-TRINH-KHAN-CAP
links:
  depends_on:
    - ref: BR-036
      why: "Quy tắc phê duyệt đổi lộ trình"
    - ref: BR-048
      why: "Hồ sơ EXTRA khi RETURN"
  required_by:
    - ref: UC-58
      why: "API EC1–EC4: bật BACKUP và RETURN"
    - ref: UC-59
      why: "API EC1–EC3: kích hoạt BACKUP và RETURN"
---
# API-F3-THAY-DOI-LO-TRINH-KHAN-CAP: 12. Thay đổi lộ trình khẩn cấp (UC-58)
Nguồn: archive/split-sources/api/flow3.md:2800-3038
Mã endpoint: EC1, EC2, EC3, EC4
## 12. Thay đổi lộ trình khẩn cấp (UC-58)

> V7 không có bảng đề xuất đổi lộ trình, nên mục này chỉ dùng bảng có sẵn: `RoutePlan` + `RoutePlanRoute.route_type` (`BACKUP`/`RETURN`) + `Notification` + `AuditDossier`. Thay đổi lệch **< 50 km và < 1 giờ** do Driver tự chọn được ghi nhận ở Flow 4 (BR-036), không qua các API này. Chỉ áp dụng khi `Transport.status = IN_TRANSIT`.

Có hai phương án, chuẩn bị ở hai thời điểm khác nhau:

| | BACKUP | RETURN |
| --- | --- | --- |
| Lập RoutePlan | **Trước khi khởi hành** (RP1); RP7 của PRIMARY xác nhận luôn BACKUP (R16) | **Giữa đường**, khi có sự cố (RP1 do RC tạo lúc đó, R17) |
| Giấy tờ | Dùng chung hồ sơ `MAIN` đã soạn từ đầu | BE tạo hồ sơ `EXTRA`; TS soạn thêm yêu cầu, Customer nộp giấy tờ bổ sung |
| Yêu cầu | EC1 (RC) | RP1 `routeType = RETURN` kèm lý do ở `routeNote` |
| LM quyết định | EC2: duyệt thì `CONFIRMED → ACTIVE`, chặng primary chưa đi bị `superseded_at` | EC2: duyệt thì BE tạo hồ sơ `EXTRA` (`DRAFT`), `MAIN` giữ `APPROVED` |
| Kích hoạt | Ngay khi EC2 duyệt | EC3 (LM), sau khi TS xác nhận ở RP7 và `EXTRA` đã `APPROVED` |

### 12.1. BACKUP

1. Trước khi khởi hành: RC lập RoutePlan `BACKUP` (RP1); RP7 của PRIMARY xác nhận luôn BACKUP. Khi primary gặp sự cố, RC gửi yêu cầu bật backup (EC1); LM nhận thông báo `URGENT`.
2. LM quyết định (EC2 — hoặc LM chủ động gọi thẳng EC2 trên `BACKUP` `CONFIRMED` mà không cần EC1 trước): duyệt thì backup `CONFIRMED → ACTIVE`, thông báo RC, Customer, Driver và Escort của chặng hiện tại; từ chối thì RC được thông báo để lập phương án khác (`BACKUP` vẫn `CONFIRMED`).

### 12.2. RETURN (quay đầu khẩn cấp, UC-58 EXC-01)

RETURN xảy ra giữa đường nên không thể chuẩn bị sẵn. Hồ sơ `MAIN` lúc này đã `APPROVED` nên bị khóa (Flow 2, UC-25) và không bao giờ quay về `DRAFT` (BR-048); luồng dưới đây tạo hồ sơ `EXTRA` riêng.

1. **Tạo RoutePlan RETURN** bằng RP1 (`routeType = RETURN`, `routeNote` là lý do ≥ 10 ký tự, `action = SAVE_DRAFT`, tùy chọn `incidentReportId`; RC hoặc LM đều được tạo). Điều kiện: `Transport.status = IN_TRANSIT`, đã có PRIMARY, CDos `APPROVED`, chưa có RETURN ở trạng thái khác `CANCELLED`/`REJECTED_BY_MANAGER`. RoutePlan ở `DRAFT`; CDos **chưa đổi**. Nếu RC tạo thì thông báo LM (`URGENT`). TS chưa được báo ở bước này.
2. **LM quyết định (EC2).** `APPROVE`: BE tạo hồ sơ `EXTRA` ở `DRAFT` (kế thừa yêu cầu của `MAIN`, ghi `AuditDossier`; `MAIN` giữ `APPROVED`), thông báo TS (để bổ sung yêu cầu) và RC. `REJECT`: RoutePlan RETURN `DRAFT → REJECTED_BY_MANAGER` (trạng thái cuối, không còn giữ lịch/chỗ), `note` (LM Note, ≥ 10 ký tự) ghi vào `route_note`, thông báo RC (`HIGH`) và gửi thông báo khẩn cấp (`ROUTE`, `URGENT`) nhúng nguyên văn `note` cho **Driver và Escort của chặng hiện tại** yêu cầu tạm dừng và làm theo chỉ dẫn (không tạo bản ghi hold có đồng hồ đếm ngược); RC hoặc LM có thể tạo RETURN mới sau đó.
3. **RC và TS soạn song song.** RC chỉnh lộ trình RETURN nếu cần (RP4, `SUBMIT_FOR_LEGAL_REVIEW` để báo TS). TS làm việc trên hồ sơ `EXTRA` (Flow 2): thêm/sửa/miễn yêu cầu; không thao tác trên `MAIN`. Customer chưa thấy `EXTRA` khi còn `DRAFT`.
4. **TS xác nhận (RP7, `isFeasible = true`).** Cùng transaction: `EXTRA` `DRAFT → IN_PREPARATION` (dừng ở đây), RoutePlan RETURN `DRAFT → CONFIRMED`. Mở upload cho Customer (giấy tờ bổ sung của `EXTRA`), không mở phân công đợt 2. Thông báo Customer, LM và RC. `EXTRA` đi tiếp vòng đời như `MAIN` (Customer nộp, TS thẩm định, nộp cơ quan, duyệt).
5. **LM kích hoạt (EC3).** Chỉ khi `EXTRA` đã `APPROVED` (không thì `422 RETURN_DOSSIER_NOT_APPROVED`). Gán thêm xe/provider cho các chặng RETURN (nếu cần), RoutePlan `CONFIRMED → ACTIVE`, thông báo Customer đã áp dụng lộ trình RETURN và RC.
6. **RC báo Driver (EC4).** Driver đang phụ trách chuyến biết hồ sơ `EXTRA` đã duyệt, RoutePlan RETURN đã có, bắt đầu quay về.

Từ lúc RC tạo yêu cầu đến khi LM kích hoạt, `Transport` vẫn `IN_TRANSIT` (DB không có trạng thái tạm dừng). Khi RETURN `ACTIVE`, lộ trình hiệu lực = các chặng đã đi + chặng `RETURN`; các chặng chưa đi của primary bị bỏ (R17). Yêu cầu RETURN **không có API riêng**: chính là RP1. LM mở yêu cầu từ thông báo (deep link tới RoutePlan) hoặc xem RP2 của TransportPlan (`routeType = RETURN`, `status = DRAFT`); không có danh sách yêu cầu toàn hệ thống.

| #   | API                                  | Method & Endpoint                                   | Role |
| --- | ------------------------------------ | --------------------------------------------------- | ---- |
| EC1 | RC gửi yêu cầu bật BACKUP            | `POST /route-plans/{routePlanId}/change-request`    | RC   |
| EC2 | LM quyết định (BACKUP hoặc RETURN)   | `POST /route-plans/{routePlanId}/change-decision`   | LM   |
| EC3 | LM kích hoạt RETURN, báo Customer    | `POST /route-plans/{routePlanId}/return-activation` | LM   |
| EC4 | RC báo Driver bắt đầu quay về        | `POST /route-plans/{routePlanId}/driver-notice`     | RC   |

**Lỗi dùng chung của EC1–EC4** (ngoài lỗi chung mục 0):

| HTTP | errorCode                   | Message                                                                        | Dùng ở        |
| ---- | --------------------------- | ------------------------------------------------------------------------------ | ------------- |
| 404  | `ROUTE_PLAN_NOT_FOUND`      | Route Plan not found                                                           | EC1–EC4       |
| 409  | `INVALID_ROUTE_PLAN_STATUS` | This action cannot be performed while the route plan is in {status} status     | EC1–EC4       |
| 409  | `ROUTE_PLAN_MODIFIED`       | The route plan was just modified. Please reload the page                       | EC2, EC3      |
| 409  | `TRANSPORT_NOT_IN_TRANSIT`  | The transport is not in transit                                                | EC1–EC3       |
| 409  | `DOSSIER_NOT_APPROVED`      | The compliance dossier must be approved to approve a return route plan         | EC2           |
| 409  | `EXTRA_DOSSIER_ALREADY_EXISTS` | An extra compliance dossier already exists for this transport               | EC2           |
| 422  | `RETURN_DOSSIER_NOT_APPROVED` | The extra compliance dossier must be approved before the return route can be activated | EC3 |
| 422  | `APPROVAL_NOT_REQUIRED`     | The change is below the approval threshold (BR-036)                            | EC1           |
| 422  | `INVALID_INCIDENT_STATUS`   | Sự cố không cùng Transport hoặc không ở `REPORTED`/`PENDING`                  | EC1, EC2      |

### EC1. RC gửi yêu cầu bật BACKUP

Chỉ cho phương án **BACKUP đã `CONFIRMED`**. Không ghi bảng mới: tạo `Notification` (`ROUTE`, `URGENT`, `reference_type = RoutePlan`, `reference_id = routePlanId`) gửi LM (kèm `incidentCode` trong nội dung nếu có `incidentReportId`). `422 APPROVAL_NOT_REQUIRED` khi dưới ngưỡng BR-036 (không đổi BCP, không thêm trạm nghỉ 24h, lệch < 50 km, trễ < 1 giờ).

`POST /api/v1/route-plans/{routePlanId}/change-request`

| Field                   | Type   | Bắt buộc | Mô tả                                       |
| ----------------------- | ------ | -------- | ------------------------------------------- |
| `reason`                | string | Yes      | Lý do đổi lộ trình, ≥ 10 ký tự              |
| `newEstimatedArrivalAt` | string | Yes      | ETA mới                                     |
| `estimatedExtraCost`    | number | No       | Chi phí phát sinh ước tính, **số nguyên VND `≥ 0`** (chỉ vào thông báo). Có phần thập phân (kể cả `1000.0`) → `400 VALIDATION_ERROR` — `Amount must be a whole number of VND` |
| `incidentReportId`      | uuid   | No       | Sự cố gắn với yêu cầu đổi lộ trình. Có thì BE kiểm cùng Transport và còn `REPORTED`/`PENDING` (`422 INVALID_INCIDENT_STATUS`), rồi chuyển `REPORTED → PENDING` |
| `note`                  | string | No       |                                             |

```json
{
  "reason": "Snow closed the primary road section near Calais",
  "newEstimatedArrivalAt": "2026-10-28T10:00:00Z",
  "estimatedExtraCost": 30000000,
  "incidentReportId": "uuid",
  "note": "Driver informed by phone"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Route change request sent successfully",
  "value": {
    "routePlanId": "uuid",
    "routeType": "BACKUP",
    "status": "CONFIRMED",
    "requestedAt": "2026-10-28T02:10:00Z"
  }
}
```

### EC2. LM quyết định

`POST /api/v1/route-plans/{routePlanId}/change-decision`

| Field              | Type   | Bắt buộc        | Mô tả                                              |
| ------------------ | ------ | --------------- | -------------------------------------------------- |
| `lastUpdatedAt`    | string | Yes             | `updatedAt` của RoutePlan                          |
| `decision`         | string | Yes             | `APPROVE` \| `REJECT`                              |
| `incidentReportId` | uuid   | No              | Sự cố liên quan (cùng Transport, `REPORTED`/`PENDING`; chuyển `REPORTED → PENDING`) |
| `note`             | string | Khi `REJECT`    | ≥ 10 ký tự; với `RETURN` là **LM Note** ghi vào `route_note` và gửi nguyên văn cho tổ lái |

LM có thể gọi thẳng EC2 với `BACKUP` `CONFIRMED` mà **không cần** RC gọi EC1 trước. Rẽ nhánh theo loại RoutePlan:

| Loại     | Điều kiện                                         | `APPROVE`                                         | `REJECT`                           |
| -------- | ------------------------------------------------- | ------------------------------------------------- | ---------------------------------- |
| `BACKUP` | `CONFIRMED`                                       | `CONFIRMED → ACTIVE`; các chặng primary **chưa đi** gán `superseded_at`; notify RC, Customer, Driver và Escort của chặng hiện tại | RoutePlan giữ `CONFIRMED`; notify RC |
| `RETURN` | `DRAFT`, Transport `IN_TRANSIT`, `MAIN` `APPROVED` | **Tạo CDos `EXTRA`** (`DRAFT`, kế thừa yêu cầu của `MAIN`); `MAIN` giữ `APPROVED`; RoutePlan vẫn `DRAFT`; notify TS, RC | RoutePlan `→ REJECTED_BY_MANAGER`; ghi `note` vào `route_note`; notify RC (`HIGH`) và **Driver + Escort chặng hiện tại** (`URGENT`, `[MANAGER INSTRUCTION] Hold and follow the instructions` kèm nguyên văn `note`) |

```json
{
  "lastUpdatedAt": "2026-10-28T02:10:00Z",
  "decision": "APPROVE",
  "incidentReportId": "uuid",
  "note": "Approved, return immediately"
}
```

**`200 OK`** — `status` là trạng thái RoutePlan sau quyết định; `complianceDossier` là hồ sơ `EXTRA` mới tạo, chỉ có với RETURN + `APPROVE`.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Route change approved successfully",
  "value": {
    "routePlanId": "uuid",
    "routeType": "RETURN",
    "decision": "APPROVE",
    "status": "DRAFT",
    "complianceDossier": {
      "complianceDossierId": "uuid",
      "dossierCode": "CD-20261028-0042",
      "dossierType": "EXTRA",
      "status": "DRAFT",
      "inheritedRequirementCount": 18
    },
    "updatedAt": "2026-10-28T02:30:00Z"
  }
}
```

BACKUP `APPROVE` trả `status: "ACTIVE"`, `complianceDossier: null`, kèm `branchSequenceNo` và `branchLocation`; `REJECT` của RETURN trả `status: "REJECTED_BY_MANAGER"`; `REJECT` của BACKUP giữ `status: "CONFIRMED"`.

> **Khác biệt với chỉ đạo tạm chờ có đồng hồ:** khi LM từ chối `RETURN`, thông báo gửi tổ lái chỉ mang nội dung `LM Note` yêu cầu chờ và làm theo hướng dẫn, **không** tạo bản ghi tạm chờ có thời lượng đếm ngược.

### EC3. LM kích hoạt RETURN

Điều kiện: RoutePlan RETURN ở `CONFIRMED` (đã qua RP7), Transport `IN_TRANSIT` và hồ sơ `EXTRA` của Transport đã `APPROVED` (`422 RETURN_DOSSIER_NOT_APPROVED`). Đây là chỗ **duy nhất** sau `CONFIRMED` cho phép đổi xe và provider của chặng RETURN (RP4, OS1 vẫn `ROUTE_LOCKED`). Áp dụng R9, R10 và R17 cho xe; chặng thuê ngoài không nhận xe.

`POST /api/v1/route-plans/{routePlanId}/return-activation`

| Field           | Type   | Bắt buộc | Mô tả                                                                                       |
| --------------- | ------ | -------- | ------------------------------------------------------------------------------------------- |
| `lastUpdatedAt` | string | Yes      | `updatedAt` của RoutePlan                                                                   |
| `segments`      | array  | No       | `{ routePlanRouteId, vehicleIds?, outsourcing? { transportProviderId, note } }`; bỏ trống = giữ nguyên |
| `note`          | string | No       |                                                                                             |

```json
{
  "lastUpdatedAt": "2026-10-28T04:00:00Z",
  "segments": [
    {
      "routePlanRouteId": "uuid",
      "vehicleIds": ["uuid"]
    }
  ],
  "note": "Same truck continues to the origin stable"
}
```

**`200 OK`** — `segments` là mảng [`Segment`](#35-segment-một-routeplanroute) đầy đủ.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Return route activated successfully",
  "value": {
    "routePlanId": "uuid",
    "routeType": "RETURN",
    "status": "ACTIVE",
    "segments": ["…cùng cấu trúc Segment như RP1…"],
    "updatedAt": "2026-10-28T04:10:00Z"
  }
}
```

Lỗi riêng: `409 SCHEDULE_CONFLICT`, `409 PROVIDER_INACTIVE`, `422 OUTSOURCED_SEGMENT`, `422 VEHICLE_MODE_MISMATCH`, `422 VEHICLE_UNAVAILABLE`, `422 VEHICLE_CAPACITY_EXCEEDED`, `422 PROVIDER_MODE_MISMATCH`.

### EC4. RC báo Driver bắt đầu quay về

Không đổi trạng thái; chỉ tạo `Notification` (`ROUTE`, `URGENT`) gửi Driver đang phụ trách chuyến (Driver của các chặng PRIMARY, R17). Điều kiện: RoutePlan RETURN ở `CONFIRMED` hoặc `ACTIVE`; RC phải được phân công vào Transport Plan này (`403 FORBIDDEN`).

`POST /api/v1/route-plans/{routePlanId}/driver-notice`

| Field     | Type   | Bắt buộc | Mô tả                                |
| --------- | ------ | -------- | ------------------------------------ |
| `message` | string | No       | Lời nhắn thêm vào nội dung thông báo |

```json
{ "message": "Dossier approved, follow the return route plan" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Driver notified successfully",
  "value": {
    "routePlanId": "uuid",
    "notifiedDrivers": [
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-081",
        "fullName": "Tran Van Nam",
        "role": "DRIVER"
      }
    ],
    "sentAt": "2026-10-28T04:15:00Z"
  }
}
```

### Quy ước bổ sung

1. **RoutePlan chính khi bật backup/RETURN:** bật phương án không hủy primary. RoutePlan chính **giữ nguyên trạng thái** (`ACTIVE`); phương án chuyển `→ ACTIVE`. BACKUP: các chặng primary chưa đi bị `superseded_at`, lộ trình hiệu lực = chặng đã đi của primary + chặng BACKUP từ điểm rẽ trở đi (R16), không ghép theo đoạn. RETURN: lộ trình hiệu lực = chặng đã đi + chặng RETURN (R17). Mỗi lúc chỉ có một backup `ACTIVE`; bật backup thứ hai khi primary không còn chặng chưa đi → `409 SEGMENT_LOCKED`.
2. **Danh sách yêu cầu chờ LM duyệt:** không có bảng, nên không có API danh sách toàn hệ thống. BACKUP: LM mở từ `Notification` (`notification_type = ROUTE`, `priority = URGENT`, `reference_id` = phương án). RETURN: từ `Notification` hoặc RP2 của TransportPlan.
3. **Chi phí phát sinh (`estimatedExtraCost`, EC1):** chỉ nằm trong `Notification.message`; ghi nhận chính thức thuộc Flow 3.
4. **RP7 nhánh RETURN chỉ đưa `EXTRA` `DRAFT → IN_PREPARATION`**, không tự chạy tiếp: `EXTRA` đi đủ vòng đời (Customer nộp, TS thẩm định, nộp cơ quan, duyệt) và EC3 chờ `EXTRA` `APPROVED`.
5. **Không có ngoại lệ mở lại `MAIN`:** CDos không bao giờ quay về `DRAFT` (BR-048). TS không thao tác trên `MAIN` khi có Return vì `MAIN` đang `APPROVED` đã bị khóa theo luật UC-25; EC2 chỉ tạo `EXTRA` mới.
6. **Xe của RETURN:** thường là chính xe đang chở ngựa (`IN_USE`) và lịch chồng với các chặng chưa đi của primary. R9 (RP1) và kiểm trùng lịch của EC1–EC3 (`409 SCHEDULE_CONFLICT`) bỏ qua hai trường hợp này khi xe đã gán cho PRIMARY của cùng Transport; chặng cùng TransportPlan không bao giờ tính trùng.

---

