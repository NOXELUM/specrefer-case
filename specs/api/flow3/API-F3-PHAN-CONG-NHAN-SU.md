---
id: API-F3-PHAN-CONG-NHAN-SU
links:
  required_by:
    - ref: UC-46
      why: "API PS1–PS6: phân công hai đợt"
---
# API-F3-PHAN-CONG-NHAN-SU: 11. Phân công nhân sự (UC-46)
Nguồn: archive/split-sources/api/flow3.md:2416-2799
Mã endpoint: PS6, PS1, PS5, PS2, PS3, PS4
## 11. Phân công nhân sự (UC-46)

> **Lưu ý kế hoạch bị hủy (U-12):** Khi `TransportPlan` hoặc `RoutePlan` ở trạng thái `CANCELLED` (do LM hủy booking đã duyệt B12), toàn bộ thao tác phân công (PS1, PS3) và đổi nhân sự (PS4, PS5) đều bị vô hiệu/khóa. Dữ liệu `EmployeeTransportPlan` được giữ lại làm lịch sử.



Phân công 2 đợt. Quy tắc dưới đây dựa trên UC-44/46, `EmployeeTransportPlan` và `RoutePlanRoute` của DB V7. **Phân công lần đầu dùng `POST`, đổi người dùng `PUT`** (đổi bắt buộc `reason`).

| #   | API                                | Method & Endpoint                                                      | Role                       |
| --- | ---------------------------------- | ---------------------------------------------------------------------- | -------------------------- |
| PS6 | Danh sách nhân sự có thể phân công | `GET /employees/assignable`                                            | LM                         |
| PS1 | Phân công đợt 1 lần đầu (TS + RC)  | `POST /transport-plans/{transportPlanId}/assignments/phase-1`          | LM                         |
| PS5 | Đổi nhân sự đợt 1 (TS và/hoặc RC)  | `PUT /transport-plans/{transportPlanId}/assignments/phase-1`           | LM                         |
| PS2 | Xem phân công (cả 2 đợt)           | `GET /transport-plans/{transportPlanId}/assignments`                   | LM, RC, TS, Driver, Escort |
| PS3 | Phân công đợt 2 lần đầu (cả route) | `POST /route-plans/{routePlanId}/personnel`                            | LM                         |
| PS4 | Đổi nhân sự một chặng (đợt 2)      | `PUT /route-plans/{routePlanId}/segments/{routePlanRouteId}/personnel` | LM                         |

### 11.0. Quy tắc nghiệp vụ (tóm tắt)

| Nội dung                | Quy tắc                                                                                                                                                                                                                                                                                                                                                      |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Khi nào phân công đợt 1 | Sau khi khách đã đồng ý/cọc: `TransportPlan.status = APPROVED` (UC-46 precondition). Chưa đạt → `422 DEPOSIT_REQUIRED`. LM chọn 1 TS + 1 RC. Đợt 1 không phải lúc tạo TransportPlan (TP1 không còn nhận TS/RC).                                                                                                                                              |
| Ai thấy gì sau đợt 1    | TS và RC được thông báo và thấy booking/plan trong AB1/AB2 (UC-42); trước khi được phân công họ không thấy.                                                                                                                                                                                                                                                  |
| Kích hoạt đợt 2         | **Tự động, không có API riêng**: khi RoutePlan PRIMARY `CONFIRMED` (TS thẩm định RP7, CDos `IN_PREPARATION`) thì `phase2.enabled = true` trong PS2.                                                                                                                                                                                                          |
| Đổi đợt 1               | Được, **chỉ khi chưa mở đợt 2** (`phase2.enabled = false`). Đã mở đợt 2 → `409 PHASE1_LOCKED` (khóa đợt 1). |
| Đổi đợt 2               | Được trước khi khởi hành, **theo từng chặng** (PS4), bắt buộc `reason` (UC-46 ALT-01). Chặng đã `IN_PROGRESS/COMPLETED` → `409 SEGMENT_LOCKED`; plan đã `IN_PROGRESS/COMPLETED/CANCELLED` → `409 PLAN_LOCKED`.                                                                                                                                               |
| Trùng lịch              | Đợt 2 (PS3/PS4): `409 SCHEDULE_CONFLICT` **chỉ khi** Driver/Escort đã có chặng thuộc **TransportPlan khác** (booking khác) mà RoutePlan `CONFIRMED`/`ACTIVE` và khoảng thời gian **giao nhau thật sự** (`other.planned_departure_at < new.planned_arrival_at` và `other.planned_arrival_at > new.planned_departure_at`; chạm đầu mút, ví dụ chặng này đến đúng lúc chặng kia đi, không tính; UC-46 EXC-02 nêu Driver, áp dụng cả Escort). Chặng thuộc **cùng TransportPlan** (mọi RoutePlan: PRIMARY, BACKUP, RETURN) **không bao giờ** tính là trùng: cùng một Driver/Escort được gán cho nhiều chặng, kể cả toàn bộ chặng nội bộ của một TransportPlan; các chặng trong một RoutePlan tuần tự nhau nên tự không giao nhau (R5). Đợt 1 (TS/RC): không kiểm tra lịch; PS6 trả mọi nhân viên đang hoạt động đúng role. PS6 đã lọc sẵn Driver/Escort rảnh, lúc lưu BE kiểm tra lại. |
| Nước đang công tác      | Mỗi Driver/Escort trả `country` ở PS6. Khác nước với chặng **không** bị `409`: chỉ FE cảnh báo và RC tự quyết định (R18). |
| Chặng thuê ngoài        | Không gán Driver/Escort (`transport_provider_id` có giá trị) → `422 OUTSOURCED_SEGMENT`.                                                                                                                                                                                                                                                                     |
| Lưu ở đâu               | `EmployeeTransportPlan` `(employee_id, transport_plan_id)` (mỗi nhân viên 1 dòng/plan, `responsibility` = giá trị `employee_role`, `is_primary = true` cho TS/RC) và `RoutePlanRoute.driver_employee_id` / `escort_employee_id`.                                                                                                                             |
| Employee role           | Dùng đúng `employee_role` của DB: `LOGISTICS_MANAGER`, `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`.                                                                                                                                                                                                                                |

**Lỗi dùng chung:**

| HTTP | errorCode                                                                                        | Message                                                                                        | Dùng ở             |
| ---- | ------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------- | ------------------ |
| 404  | `TRANSPORT_PLAN_NOT_FOUND` / `ROUTE_PLAN_NOT_FOUND` / `SEGMENT_NOT_FOUND` / `EMPLOYEE_NOT_FOUND` | Not found                                                                                      | tất cả             |
| 409  | `PLAN_LOCKED`                                                                                    | Cannot change assignments once the transport is in progress, completed or cancelled            | PS1, PS5, PS3, PS4 |
| 422  | `DEPOSIT_REQUIRED`                                                                               | The deposit must be paid before the Transport Specialist and Route Coordinator can be assigned | PS1                |
| 409  | `PHASE1_ALREADY_ASSIGNED`                                                                        | Phase 1 has already been assigned. Use PUT to change personnel                                 | PS1                |
| 409  | `PHASE1_NOT_ASSIGNED`                                                                            | Phase 1 has not been assigned yet. Use POST to assign                                          | PS5                |
| 409  | `PHASE1_LOCKED`                                                                                  | Phase 1 cannot be changed once Phase 2 is open (Route Plan confirmed)                          | PS5                |
| 409  | `TRANSPORT_PLAN_MODIFIED` / `ROUTE_PLAN_MODIFIED`                                                | The plan was just modified. Please reload the page                                             | PS5 / PS3, PS4     |
| 422  | `ROUTE_NOT_CONFIRMED`                                                                            | Cannot assign Driver and Escort until Route Plan is Confirmed                                  | PS3, PS4           |
| 409  | `SEGMENT_ALREADY_ASSIGNED`                                                                       | The segment already has a Driver/Escort. Use PUT on the segment to change personnel            | PS3                |
| 409  | `SEGMENT_LOCKED`                                                                                 | The segment is in progress or completed                                                        | PS4                |
| 409  | `SCHEDULE_CONFLICT`                                                                              | Driver EMP-XXXX-XXX is already assigned to another Transport TP-YYYYMMDD-XXXX during this time slot. | PS3, PS4           |
| 422  | `INVALID_ROLE_ASSIGNMENT`                                                                        | The selected employee does not have the required role or is not active                         | PS1, PS5, PS3, PS4 |
| 422  | `OUTSOURCED_SEGMENT`                                                                             | An outsourced segment cannot have a driver or escort                                           | PS3, PS4           |

**Chi tiết `409 SCHEDULE_CONFLICT` (PS3, PS4).** Ngoài `message`, BE trả thêm `value` mô tả chặng đang làm trùng lịch (luôn thuộc TransportPlan **khác** với plan đang gán), để FE dựng màn "Driver schedule conflict" (`SCR-F3-019`) và chỉ đúng ô nhân sự bị trùng. `value` là tùy chọn: thiếu thì FE chỉ hiển thị `message`.

```json
{
  "isSuccess": false,
  "code": 409,
  "errorCode": "SCHEDULE_CONFLICT",
  "message": "Driver EMP-2026-081 is already assigned to Transport TP-20261003-0007 during this time slot.",
  "value": {
    "employeeId": "uuid",
    "employeeCode": "EMP-2026-081",
    "role": "DRIVER",
    "routePlanRouteId": "uuid",
    "conflictingTransportPlanCode": "TP-20261003-0007",
    "conflictingFromLocationName": "Brussels",
    "conflictingToLocationName": "Amsterdam",
    "conflictingPlannedDepartureAt": "2026-10-27T05:00:00Z",
    "conflictingPlannedArrivalAt": "2026-10-27T08:00:00Z"
  }
}
```

| Field | Nguồn DB | Hiển thị ở |
| ----- | -------- | ---------- |
| `employeeId`, `employeeCode`, `role` | `Employee` bị từ chối | Dòng "Driver"/"Escort" của `SCR-F3-019`; xác định ô cần đổi |
| `routePlanRouteId` | Chặng đang định gán (có trong request PS3/PS4) | Dòng "Attempted assignment" |
| `conflictingTransportPlanCode` | `TransportPlan.plan_code` của chặng trùng | Dòng "Conflict found with" |
| `conflictingFromLocationName`, `conflictingToLocationName` | `Location.location_name` đầu/cuối của `Route` ở chặng trùng | Dòng "Existing assignment route" |
| `conflictingPlannedDepartureAt`, `conflictingPlannedArrivalAt` | `RoutePlanRoute.planned_departure_at`, `planned_arrival_at` của chặng trùng | Dòng "Overlap period" (FE lấy phần giao với khoảng đang gán) |

### PS6. Danh sách nhân sự có thể phân công

UC-46: dropdown chọn nhân sự theo role. BE đã **lọc sẵn**, FE chỉ hiển thị danh sách trả về, không có màn hình quản lý lịch nhân sự. Flow 1 A12 (`GET /employees`) chỉ phục vụ quản lý tài khoản nên không dùng cho dropdown phân công.

`GET /api/v1/employees/assignable?role=DRIVER&availableFrom=2026-10-27T06:00:00Z&availableTo=2026-10-27T08:00:00Z&transportPlanId={uuid}&search=nam&pageIndex=1&pageSize=20`

| Query                           | Type   | Bắt buộc     | Mô tả                                                                                                                                                            |
| ------------------------------- | ------ | ------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `role`                          | string | Yes          | `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER` hoặc `ESCORT` (giá trị `employee_role`)                                                              |
| `availableFrom` / `availableTo` | string | Có điều kiện | Bắt buộc với `DRIVER`/`ESCORT`: FE truyền `plannedDepartureAt`/`plannedArrivalAt` của chặng cần gán. Bỏ qua với `TRANSPORT_SPECIALIST`/`FLEET_ROUTE_COORDINATOR` |
| `transportPlanId`               | uuid   | Có điều kiện | FE luôn gửi với `DRIVER`/`ESCORT`: id TransportPlan đang phân công. Khi xét "người này có đang bận không", BE bỏ qua chặng của plan này, nên người đã gán cho chặng 1 vẫn hiện ra để gán tiếp cho chặng 2. Bỏ trống: BE xét chặng của mọi plan |
| `country`                       | string | No           | Bộ lọc tùy chọn theo mã nước 2 chữ (ISO 3166-1 alpha-2, ví dụ `BE`). **FE không gửi mặc định**: RC phải thấy cả người ở nước khác để tự quyết định (R18). Sai định dạng → `400 INVALID_COUNTRY` |
| `search`                        | string | No           | Tên hoặc mã nhân viên                                                                                                                                            |
| `pageIndex` / `pageSize`        | number | No           | Mặc định `1` / `20`                                                                                                                                              |

**Quy tắc lọc (BE):**

- Mọi role: chỉ trả nhân viên `is_active = true`, `is_deleted = false` đúng `role`, tài khoản `ACTIVE`.
- `country` (nếu có): chỉ trả nhân viên có `Employee.country` bằng giá trị này; nhân viên chưa có `country` bị loại. Áp dụng cho mọi role. Không có `country` trong query thì **không** lọc theo nước, mỗi dòng vẫn trả `country` của nhân viên để FE hiển thị.
- `DRIVER`/`ESCORT` thiếu `availableFrom`/`availableTo` hoặc `availableFrom >= availableTo` → `400 INVALID_DATE_RANGE`.
- `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`: trả tất cả nhân viên thỏa điều kiện trên, không kiểm tra lịch.
- `DRIVER`, `ESCORT`: **chỉ trả người rảnh** trong khoảng `availableFrom`–`availableTo`, tức không có chặng (`RoutePlanRoute` của RoutePlan `CONFIRMED`/`ACTIVE`) **thuộc TransportPlan khác `transportPlanId`** giao thật sự với khoảng đó. Người đã được gán cho chặng khác của **chính plan này** vẫn được trả (không bị coi là bận).
- Kiểm tra trùng lịch vẫn được chạy lại khi lưu (PS1/PS3/PS4/PS5) để chặn tranh chấp → `409 SCHEDULE_CONFLICT`.

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Assignable employees retrieved successfully",
  "value": {
    "items": [
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-081",
        "fullName": "Tran Van Nam",
        "role": "DRIVER",
        "email": "<EMAIL_5>",
        "avatarUrl": null,
        "country": "BE"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### PS1. Phân công đợt 1 lần đầu

UC-46 luồng đợt 1. LM mở Transport Plan Detail → tab Personnel → Phân công đợt 1. Chỉ khi `TransportPlan.status = APPROVED`; chưa có phân công đợt 1 (đã có → `409 PHASE1_ALREADY_ASSIGNED`). Ghi 2 dòng `EmployeeTransportPlan` (`responsibility` = `TRANSPORT_SPECIALIST` / `FLEET_ROUTE_COORDINATOR`, `is_primary = true`) và notify TS, RC.

`POST /api/v1/transport-plans/{transportPlanId}/assignments/phase-1`

| Field                   | Type | Bắt buộc | Mô tả                                              |
| ----------------------- | ---- | -------- | -------------------------------------------------- |
| `transportSpecialistId` | uuid | Yes      | Role `TRANSPORT_SPECIALIST`, `is_active = true`    |
| `routeCoordinatorId`    | uuid | Yes      | Role `FLEET_ROUTE_COORDINATOR`, `is_active = true` |

```json
{ "transportSpecialistId": "uuid", "routeCoordinatorId": "uuid" }
```

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Phase 1 personnel assigned successfully",
  "value": {
    "transportPlanId": "uuid",
    "assignedEmployees": [
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-021",
        "fullName": "Nguyen Van A",
        "role": "TRANSPORT_SPECIALIST",
        "responsibility": "TRANSPORT_SPECIALIST",
        "isPrimary": true,
        "assignedAt": "2026-10-06T08:00:00Z"
      },
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-035",
        "fullName": "Pham Hoang Nam",
        "role": "FLEET_ROUTE_COORDINATOR",
        "responsibility": "FLEET_ROUTE_COORDINATOR",
        "isPrimary": true,
        "assignedAt": "2026-10-06T08:00:00Z"
      }
    ],
    "updatedAt": "2026-10-06T08:00:00Z"
  }
}
```

### PS5. Đổi nhân sự đợt 1

Thay TS và/hoặc RC. Chỉ khi đã có phân công đợt 1 (chưa có → `409 PHASE1_NOT_ASSIGNED`) và **đợt 2 chưa mở** (`phase2.enabled = false`; đã mở → `409 PHASE1_LOCKED`). Bản ghi cũ bị thay; notify cả người cũ và người mới. Trường bỏ trống = giữ nguyên.

`PUT /api/v1/transport-plans/{transportPlanId}/assignments/phase-1`

| Field                   | Type   | Bắt buộc | Mô tả                 |
| ----------------------- | ------ | -------- | --------------------- |
| `lastUpdatedAt`         | string | Yes      | `updatedAt` của TransportPlan |
| `transportSpecialistId` | uuid   | No       | Bỏ trống = giữ nguyên |
| `routeCoordinatorId`    | uuid   | No       | Bỏ trống = giữ nguyên |
| `reason`                | string | Yes      | Lý do thay người      |

```json
{
  "lastUpdatedAt": "2026-10-06T08:00:00Z",
  "routeCoordinatorId": "uuid",
  "reason": "Previous coordinator is on leave"
}
```

**`200 OK`** — cùng cấu trúc response PS1 (`assignedEmployees`, `updatedAt`).

### PS2. Xem phân công

Dùng cho tab Personnel của Transport Plan Detail và màn hình phân công nhân sự (2 tab đợt 1 / đợt 2). Driver và Escort cũng xem được để biết mình được giao chặng nào (UC-46 bước 9); **chỉ xem Transport Plan mình được phân công**, ngoài phạm vi trả `403 FORBIDDEN`.

`GET /api/v1/transport-plans/{transportPlanId}/assignments`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Assignments retrieved successfully",
  "value": {
    "transportPlanId": "uuid",
    "complianceDossier": {
      "complianceDossierId": "uuid",
      "dossierCode": "CDOS-20261001-0001",
      "status": "IN_PREPARATION"
    },
    "phase1": {
      "isAssigned": true,
      "isLocked": false,
      "transportSpecialist": {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-021",
        "fullName": "Nguyen Van A",
        "role": "TRANSPORT_SPECIALIST",
        "email": "<EMAIL_4>",
        "avatarUrl": null,
        "assignedAt": "2026-10-06T08:00:00Z"
      },
      "routeCoordinator": {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-035",
        "fullName": "Pham Hoang Nam",
        "role": "FLEET_ROUTE_COORDINATOR",
        "email": "<EMAIL_6>",
        "avatarUrl": null,
        "assignedAt": "2026-10-06T08:00:00Z"
      }
    },
    "phase2": {
      "enabled": true,
      "routePlanId": "uuid",
      "isPersonnelComplete": false,
      "segments": [
        {
          "routePlanRouteId": "uuid",
          "sequenceNo": 1,
          "isOutsourced": false,
          "plannedDepartureAt": "2026-10-27T06:00:00Z",
          "plannedArrivalAt": "2026-10-27T08:00:00Z",
          "driver": {
            "employeeId": "uuid",
            "employeeCode": "EMP-2026-081",
            "fullName": "Tran Van Nam",
            "role": "DRIVER"
          },
          "escort": null,
          "provider": null,
          "isComplete": false
        },
        {
          "routePlanRouteId": "uuid",
          "sequenceNo": 2,
          "isOutsourced": true,
          "plannedDepartureAt": "2026-10-27T14:00:00Z",
          "plannedArrivalAt": "2026-10-27T15:30:00Z",
          "driver": null,
          "escort": null,
          "provider": {
            "transportProviderId": "uuid",
            "providerCode": "PRV-LUFTHANSA-01",
            "providerName": "Lufthansa Cargo"
          },
          "isComplete": true
        }
      ]
    }
  }
}
```

- `phase1.isAssigned = false`: chưa phân công đợt 1 (hai object TS/RC là `null`). Tab đợt 1 chỉ cho phân công khi `TransportPlan.status = APPROVED`.
- `phase1.isLocked = true` khi `phase2.enabled = true`: FE ẩn/khóa nút đổi đợt 1.
- `complianceDossier`: `null` khi Transport chưa có CDos. `status` là `compliance_dossier_status` của DB (`DRAFT`, `IN_PREPARATION`, `READY_FOR_SUBMISSION`, `SUBMITTED`, `PENDING`, `APPROVED`, `REJECTED`, `CLOSED`); FE chỉ hiển thị chip, không rẽ nhánh theo giá trị này.
- `phase1.*.assignedAt`: thời điểm gán (`EmployeeTransportPlan.assigned_at`), FE hiển thị "Assigned on …".
- `phase2.enabled = false` (và `routePlanId = null`, `segments = []`) khi RoutePlan PRIMARY chưa `CONFIRMED`: FE khóa giao diện chọn Driver/Escort (UC-46 AC-001).

### PS3. Phân công đợt 2 lần đầu (cả route)

UC-46 luồng đợt 2 ("Xác nhận & Giao nhiệm vụ Chuyến đi"). Atomic: kiểm tra từng chặng, ghi `driver_employee_id`/`escort_employee_id`, ghi `EmployeeTransportPlan` (`responsibility` = `DRIVER` / `ESCORT`), thông báo Driver/Escort.

`POST /api/v1/route-plans/{routePlanId}/personnel`

Điều kiện: RoutePlan PRIMARY `status = CONFIRMED` (chưa → `422 ROUTE_NOT_CONFIRMED`). Mỗi chặng **nội bộ** phải gửi `driverEmployeeId` **và** `escortEmployeeId`; chặng thuê ngoài **không** gửi (UC-46 AC-002). Chặng đã có người → `409 SEGMENT_ALREADY_ASSIGNED` (đổi dùng PS4). Cùng một Driver/Escort được phép gán cho nhiều chặng trong request (và cho chặng của RoutePlan khác cùng TransportPlan); `SCHEDULE_CONFLICT` chỉ khi trùng với TransportPlan khác (mục 11.0).

| Field           | Type   | Bắt buộc | Mô tả                                                                            |
| --------------- | ------ | -------- | -------------------------------------------------------------------------------- |
| `lastUpdatedAt` | string | Yes      | Chống ghi đè                                                                     |
| `segments`      | array  | Yes      | `{ routePlanRouteId, driverEmployeeId, escortEmployeeId }` cho từng chặng nội bộ |

```json
{
  "lastUpdatedAt": "2026-10-09T10:00:00Z",
  "segments": [
    {
      "routePlanRouteId": "uuid",
      "driverEmployeeId": "uuid",
      "escortEmployeeId": "uuid"
    },
    {
      "routePlanRouteId": "uuid",
      "driverEmployeeId": "uuid",
      "escortEmployeeId": "uuid"
    }
  ]
}
```

**`201 Created`** — `segments[]` cùng cấu trúc `phase2.segments` của PS2.

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Phase 2 personnel assigned successfully",
  "value": {
    "routePlanId": "uuid",
    "isPersonnelComplete": true,
    "segments": [
      {
        "routePlanRouteId": "uuid",
        "sequenceNo": 1,
        "isOutsourced": false,
        "driver": {
          "employeeId": "uuid",
          "employeeCode": "EMP-2026-081",
          "fullName": "Tran Van Nam",
          "role": "DRIVER"
        },
        "escort": {
          "employeeId": "uuid",
          "employeeCode": "EMP-2026-090",
          "fullName": "Le Van Binh",
          "role": "ESCORT"
        },
        "provider": null
      }
    ],
    "updatedAt": "2026-10-09T10:30:00Z"
  }
}
```

### PS4. Đổi nhân sự một chặng (đợt 2)

UC-46 ALT-01 ("Thay đổi / Điều động nhân sự bổ sung"). Dùng cho Driver/Escort ốm/bận trước khi khởi hành; hoạt động cả khi route đã `CONFIRMED`. Chặng phải đã có phân công (PS3). Không sửa khi chặng đã `IN_PROGRESS/COMPLETED` (`409 SEGMENT_LOCKED`). Kiểm tra `SCHEDULE_CONFLICT` cho người mới (chỉ tính chặng của TransportPlan khác, mục 11.0); người mới đã phụ trách chặng khác của chính plan này thì hợp lệ; notify người mới và người cũ.

`PUT /api/v1/route-plans/{routePlanId}/segments/{routePlanRouteId}/personnel`

| Field              | Type   | Bắt buộc | Mô tả                 |
| ------------------ | ------ | -------- | --------------------- |
| `lastUpdatedAt`    | string | Yes      | `updatedAt` của RoutePlan |
| `driverEmployeeId` | uuid   | No       | Bỏ trống = giữ nguyên |
| `escortEmployeeId` | uuid   | No       | Bỏ trống = giữ nguyên |
| `reason`           | string | Yes      | Lý do điều động       |

```json
{
  "lastUpdatedAt": "2026-10-09T10:00:00Z",
  "driverEmployeeId": "uuid",
  "reason": "Previous driver is sick"
}
```

**`200 OK`** — trả `routePlanId`, `segment` (cấu trúc như một phần tử `phase2.segments` của PS2), `isPersonnelComplete`, `updatedAt`.

---

