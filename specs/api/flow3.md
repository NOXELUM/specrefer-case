# API Contract — Flow 3: Lập kế hoạch lộ trình & Điều phối phương tiện

> **Căn cứ:** Physical ERD **V7** (`dbdiagram/racehorse_transport_physical_erd_final_v7.dbml`: `Transport`, `TransportPlan`, `RoutePlan`, `RoutePlanRoute`, `RoutePlanRouteVehicle`, `Location`, `Route`, `Vehicle`, `TransportProvider`, `EmployeeTransportPlan`, `Notification`, `AccountNotification`) + UC-32 → UC-48 (`use-case/use-case-details/flow3/`) + `screen/flow3-screen-inventory.md` + quy ước của `api-contract/flow1.md` và `flow2.md`.
>
> **Thông báo:** Flow 3 không có endpoint thông báo. Các API ghi (PS1, PS3, PS4, PS5, RP1, RP4, RP7, OS1, TP4, EC1–EC4…) phải tự gọi `NotificationService.Queue` cho từng người nhận, `SaveChanges` cùng transaction, rồi `FlushAsync` (đẩy SignalR) sau khi commit; cơ chế đầy đủ, người nhận, loại và mức ưu tiên xem [bảng Thông báo](#thông-báo-mà-be-tự-ghi-trong-các-api-không-có-endpoint) ngay bên dưới.

## Field BE tính khi trả response (không lưu DB)

Các field dưới đây **không có cột trong DB V7**; BE tính từ các bảng có sẵn mỗi lần trả response.

| Field (API)                                                                  | Công thức                                                                                                                                                                                                     | Bảng nguồn                                                                       |
| ---------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| `isInternational` (AB1, AB2, TP3)                                            | `Booking.origin_country ≠ Booking.destination_country`                                                                                                                                                        | `Booking`                                                                        |
| `transportId`, `transportPlan`, `routePlan`, `complianceDossier` (AB1, AB2)  | Nối `Booking → Transport → TransportPlan → RoutePlan`, `ComplianceDossier` theo `transport_id` (AB1 trả hồ sơ `MAIN` dạng một object; AB2 và TP3 trả `complianceDossiers[]`, `MAIN` trước `EXTRA` sau). `routePlan` là RoutePlan **chính** chưa hủy (mọi chặng `PRIMARY`, `status ≠ CANCELLED`); `null` nếu chưa có   | `Transport`, `TransportPlan`, `RoutePlan`, `RoutePlanRoute`, `ComplianceDossier` |
| `hasTransportPlan`, `hasRoutePlan`, `hasComplianceDossier` (bộ lọc AB1)      | `true` nếu bản ghi tương ứng tồn tại (RoutePlan: chính chưa hủy)                                                                                                                                              | như trên                                                                         |
| `assignedEmployees` (TP3)                                                    | Các dòng `EmployeeTransportPlan` của plan nối `Employee`; `responsibility` = `employee_role`                                                                                                                  | `EmployeeTransportPlan`, `Employee`                                              |
| `routeType` (RoutePlan, RP2, RP3)                                            | Mọi chặng `PRIMARY` → `PRIMARY`; có chặng `BACKUP` → `BACKUP`; có chặng `RETURN` → `RETURN`                                                                                                                   | `RoutePlanRoute.route_type`                                                      |
| `isCrossBorder` (RoutePlan)                                                  | Có ít nhất một chặng mà `fromLocation.country ≠ toLocation.country`                                                                                                                                           | `RoutePlanRoute`, `Route`, `Location`                                            |
| `totalDistanceKm`, `estimatedDurationMinutes` (RoutePlan)                    | `totalDistanceKm` = tổng `Route.distance_km` các chặng; `estimatedDurationMinutes` = `planned_arrival_at` chặng cuối − `planned_departure_at` chặng đầu (phút). Ghi vào cột có sẵn của `RoutePlan` khi lưu    | `Route`, `RoutePlanRoute`, `RoutePlan`                                           |
| `plannedDepartureAt`, `plannedArrivalAt` (RoutePlan)                         | `planned_departure_at` chặng đầu / `planned_arrival_at` chặng cuối                                                                                                                                            | `RoutePlanRoute`                                                                 |
| `branchSequenceNo`, `branchLocation` (RoutePlan BACKUP) | `branchSequenceNo` = `sequence_no` nhỏ nhất trong các chặng `BACKUP` của RoutePlan; `branchLocation` = `fromLocation` của chặng đó = **điểm rẽ**. `null` với loại khác | `RoutePlanRoute`, `Location` |
| `segment.status` (Segment) | `actual_departure_at` null → `PLANNED`; có `actual_departure_at`, chưa có `actual_arrival_at` → `IN_TRANSIT`; có `actual_arrival_at` → `COMPLETED` (DB V9 có cột `RoutePlanRoute.status` cùng 3 giá trị) | `RoutePlanRoute` |
| `segment.dwellAfterMinutes`                                                  | `planned_departure_at` chặng kế − `planned_arrival_at` chặng này (phút); `null` ở chặng cuối                                                                                                                  | `RoutePlanRoute`                                                                 |
| `segment.isOutsourced`                                                       | `transport_provider_id IS NOT NULL`                                                                                                                                                                           | `RoutePlanRoute`                                                                 |
| `segment.vehicles`                                                           | Các `Vehicle` gán cho chặng                                                                                                                                                                                   | `RoutePlanRouteVehicle`, `Vehicle`                                               |
| `isPersonnelComplete` (RoutePlan)                                            | Mọi chặng **nội bộ** (`transport_provider_id IS NULL`) có cả `driver_employee_id` và `escort_employee_id`                                                                                                     | `RoutePlanRoute`                                                                 |
| `phase2.enabled`, `personnelAssignmentPhase2Enabled` (PS2, RP7)              | RoutePlan chính (`routeType = PRIMARY`) có `status ∈ {CONFIRMED, ACTIVE}`                                                                                                                                     | `RoutePlan`                                                                      |
| `customerUploadEnabled` (RP7) | `true` khi `isFeasible = true` với RoutePlan `PRIMARY` (cho hồ sơ `MAIN`) và `RETURN` (cho hồ sơ `EXTRA`); luôn `false` với `BACKUP` và khi `isFeasible = false` | `ComplianceDossier` |
| `phase1.isAssigned`, `phase1.isLocked`, `phase2.segments[].isComplete` (PS2) | `isAssigned`: plan có dòng `EmployeeTransportPlan` cho cả TS và RC. `isLocked` = `phase2.enabled`. `isComplete`: chặng thuê ngoài, hoặc đã có Driver và Escort                                                | `EmployeeTransportPlan`, `RoutePlanRoute`                                        |
| `email`, `avatarUrl` (`EmployeeBrief`, trả ở PS2, PS6, PS1, PS5) | `Account.email`, `Account.avatar_url` của tài khoản `Employee.account_id` (nullable) | `Employee`, `Account` |
| `phase1.transportSpecialist.assignedAt`, `phase1.routeCoordinator.assignedAt` (PS2) | `EmployeeTransportPlan.assigned_at` của dòng phân công đợt 1 | `EmployeeTransportPlan` |
| `complianceDossier` (PS2) | `ComplianceDossier` của `Transport` thuộc TransportPlan: `dossier_code`, `status`; `null` khi Transport chưa có CDos | `ComplianceDossier`, `Transport` |
| `value` của `409 SCHEDULE_CONFLICT` (PS3, PS4) | Chặng `RoutePlanRoute` thuộc **TransportPlan khác** đang làm trùng lịch của người đó (RoutePlan `CONFIRMED`/`ACTIVE`; chặng cùng `TransportPlan` không bao giờ tính, xem quy tắc "Trùng lịch" ở mục 11.0): `TransportPlan.plan_code`, `planned_departure_at`, `planned_arrival_at`, tên `Location` đầu/cuối của `Route` | `RoutePlanRoute`, `RoutePlan`, `TransportPlan`, `Route`, `Location` |
| `legalReview` (RP3, RP7)                                                     | Lấy từ dòng `AuditDossier` mới nhất của CDos có `action_type` là thẩm định lộ trình: `reviewedBy`/`reviewedAt` = `actor_account_id`/`created_at`; `isFeasible`, `note`, `blockedSegments` ở `details` (jsonb) | `AuditDossier`                                                                   |
| `registrationStatus`, `insuranceStatus` (Vehicle)                            | Ngày hết hạn `≤` hôm nay → `EXPIRED`; còn `< 7` ngày → `EXPIRING_SOON`; còn lại `VALID`; ngày hết hạn `null` → `VALID`                                                                                        | `Vehicle.registration_expiry_date`, `insurance_expiry_date`                      |
| `warnings` (Vehicle)                                                         | Từ hai trạng thái trên: `REGISTRATION_EXPIRED`, `REGISTRATION_EXPIRING_SOON`, `INSURANCE_EXPIRED`, `INSURANCE_EXPIRING_SOON`                                                                                  | như trên                                                                         |
| `isAvailable` (Vehicle, VH1 khi có `availableFrom/To`)                       | `status ∈ {AVAILABLE, ASSIGNED}`, không chồng lịch với chặng của TransportPlan khác (bỏ qua chặng của `transportPlanId` trong query) trong khoảng, đăng kiểm/bảo hiểm chưa hết hạn                                                                                               | `Vehicle`, `RoutePlanRouteVehicle`, `RoutePlanRoute`                             |
| `upcomingAssignments` (VH2)                                                  | Các chặng gán cho xe thuộc RoutePlan `status ∉ {CANCELLED, COMPLETED}` và `planned_arrival_at ≥` hôm nay                                                                                                      | `RoutePlanRouteVehicle`, `RoutePlanRoute`, `RoutePlan`, `TransportPlan`          |
| `supportedModes` (Provider)                                                  | Mảng ↔ chuỗi CSV `supported_modes` (`"AIR,ROAD"`)                                                                                                                                                             | `TransportProvider`                                                              |
| Danh sách PS6 (Driver/Escort chỉ trả người rảnh)                             | Loại nhân viên có chặng `RoutePlanRoute` (RoutePlan `CONFIRMED`/`ACTIVE`) thuộc **TransportPlan khác `transportPlanId` trong query** và giao thật sự với khoảng `availableFrom`–`availableTo` (theo `driver_employee_id` hoặc `escort_employee_id`); chặng cùng `transportPlanId` không bị loại | `Employee`, `RoutePlanRoute`, `RoutePlan`                                        |

## Quy tắc trùng lịch Driver / Escort / Xe

**Quy tắc áp dụng cho Driver, Escort và Xe:**

1. **Chỉ trùng lịch với TransportPlan khác.** Một người/xe bị coi là bận khi có chặng thuộc **booking (TransportPlan) khác**, RoutePlan còn hiệu lực, và khoảng thời gian giao nhau thật sự.
2. **Cùng TransportPlan thì không bao giờ trùng**: nhiều chặng trong một RoutePlan (nối tiếp nhau), hoặc giữa các RoutePlan PRIMARY / BACKUP / RETURN (phương án thay thế nhau). Công ty được gán một Driver/Escort/xe cho nhiều chặng, kể cả cả đơn hàng.
3. **Giao nhau chặt:** `A.departure < B.arrival` và `A.arrival > B.departure`. Chặng này đến đúng lúc chặng kia đi (chạm đầu mút) **không** phải trùng.

**Luồng xử lý (Driver/Escort; xe làm tương tự ở RP1, RP4, VH1):**

1. LM mở form phân công đợt 2. Với mỗi chặng nội bộ, FE gọi PS6 (`role`, `availableFrom/To` = giờ đi/đến của chặng, `transportPlanId`, `country`). BE trả người **không bận ở booking khác**; người đã được gán cho chặng khác của chính booking này **vẫn có trong danh sách**.
2. LM chọn người cho từng chặng, được chọn cùng một người cho nhiều chặng (hoặc tất cả chặng nội bộ), rồi gửi **một** request PS3. Đổi người một chặng dùng PS4.
3. BE kiểm tra từng chặng, từng người (Driver và Escort) bằng truy vấn kiểm tra trùng lịch với các TransportPlan khác, không so chặng này với các chặng khác của cùng RoutePlan/TransportPlan.
4. Có chặng bận → `409 SCHEDULE_CONFLICT` kèm `value` mô tả chặng của booking khác; không ghi gì. Không bận → ghi `driver_employee_id`/`escort_employee_id`, `EmployeeTransportPlan`, thông báo.

```text
isBusy(person, S = chặng đang gán, P = TransportPlan đang gán):
  tồn tại chặng R sao cho
    (R.driver = person hoặc R.escort = person)
    và R.RoutePlan.TransportPlanId <> P
    và R.RoutePlan.Status thuộc {CONFIRMED, ACTIVE}
    và R.ActualArrivalAt là null
    và TransportPlan, Transport của R chưa COMPLETED/CANCELLED
    và ( R thiếu giờ, hoặc R.arrival <= R.departure,
         hoặc R đã khởi hành (có ActualDepartureAt) mà R.PlannedArrivalAt < bây giờ,
         hoặc R.PlannedDepartureAt < S.PlannedArrivalAt và R.PlannedArrivalAt > S.PlannedDepartureAt )
```
*(Các `RoutePlan` ở trạng thái kết thúc/loại bỏ `CANCELLED` hoặc `REJECTED_BY_MANAGER` không bao giờ tính là bận.)*

Ví dụ: booking A có chặng 1 Brussels→Paris 05:00–09:00 và chặng 2 Paris→Lyon 09:00–14:00, cùng Driver Nam. Booking B có chặng Lyon→Milan 13:00–20:00 đã gán Nam.

| Tình huống                                                         | Kết quả                                       |
| ------------------------------------------------------------------ | --------------------------------------------- |
| Gán Nam cho chặng 1 và chặng 2 của A (09:00 chạm nhau)             | **Được** (cùng booking)                       |
| Gán Nam cho chặng 2 của A khi B đã giữ Nam 13:00–20:00             | `409` (13:00–14:00 giao nhau với booking B)   |
| Như trên nhưng B bắt đầu 14:00                                     | **Được** (chạm đầu mút, không giao)          |
| Gán Nam cho chặng 1 của A (05:00–09:00)                            | **Được** (không giao với B)                   |
| Lập BACKUP/RETURN của A dùng lại Nam                               | **Được** (cùng booking)                       |
| B bị hủy (`CANCELLED` / `REJECTED_BY_MANAGER`) rồi gán lại Nam cho chặng 2 của A | **Được**                                      |

## Thông báo mà BE tự ghi trong các API (không có endpoint)

Theo cơ chế SignalR của BE (`SIGNALR_NOTIFICATION.md`): mọi thông báo của Flow 3 là **persistent notification** (người dùng xem lại được trong inbox kể cả khi offline). Flow 3 không có endpoint thông báo; các API ghi dưới đây tự phát thông báo như sau:

1. Xác định `AccountId` của từng người nhận (`Employee.account_id`, `Customer.account_id`); **mỗi người nhận một lần** gọi `NotificationService.Queue(...)`.
2. Truyền đủ `Type`, `Priority`, `Title`, `Message`, `ReferenceType`, `ReferenceId`, `ActionUrl`.
3. `SaveChangesAsync` lưu cùng lúc dữ liệu nghiệp vụ, `Notification` và `AccountNotification` (cùng transaction, R14).
4. **Chỉ sau khi commit thành công** mới gọi `FlushAsync` để đẩy SignalR (`ReceiveNotification`). Lỗi nghiệp vụ/`SaveChanges` thất bại thì không đẩy. Người nhận offline thì bản ghi vẫn ở `PENDING`.
5. Không gọi `IHubContext` trực tiếp trong business service; không dùng `Clients.All`.

Phía FE (Flow 8, không thuộc Flow 3): giữ một kết nối SignalR `/hubs/notifications`, nhận `ReceiveNotification`, gửi `AcknowledgeDelivered`, và dùng REST `GET /notifications`, `GET /notifications/unread-count`, `PATCH /notifications/{id}/read`, `PATCH /notifications/read-all`. Flow 3 chỉ cần `ActionUrl` mở đúng trang.

Bảng chỉ dùng enum có sẵn của DB (`notification_type`, `priority`), không có tên sự kiện riêng. `Title`/`Message` do BE viết (cột "Title gợi ý" chỉ là ví dụ). `ReferenceType` dùng tên entity (`TransportPlan` hoặc `RoutePlan`); `ReferenceId` là uuid của entity đó.

| API gây ra | Người nhận | `Type` | `Priority` | Title gợi ý | `ReferenceType` | `ActionUrl` | Nguồn |
| ---------- | ---------- | ------ | ---------- | ----------- | --------------- | ----------- | ----- |
| TP4 (sửa TransportPlan) | TS, RC (nếu đã được phân công) | `TRANSPORT` | `NORMAL` | Transport plan updated | `TransportPlan` | `/admin/transport-plans/{transportPlanId}` | UC-35 bước 7 |
| TP4 | Customer | `TRANSPORT` | `NORMAL` | Transport plan updated | `TransportPlan` | trang của Flow 1 | UC-35 bước 7 |
| PS1 (phân công đợt 1) | TS, RC | `TRANSPORT` | `NORMAL` | You have been assigned to a transport | `TransportPlan` | `/admin/approved-bookings/{bookingId}` | UC-36 bước 4 |
| PS5 (đổi TS/RC đợt 1) | TS, RC (người mới và người bị thay) | `TRANSPORT` | `NORMAL` | Transport assignment changed | `TransportPlan` | `/admin/approved-bookings/{bookingId}` | Đổi nhân sự đợt 1 |
| RP1 / RP4 với `SUBMIT_FOR_LEGAL_REVIEW` | TS được phân công | `ROUTE` | `HIGH` | Route plan waiting for legal review | `RoutePlan` | `/admin/route-plans/{routePlanId}` | UC-33 bước 6, UC-39 bước 6, UC-37 bước 7. RETURN: chỉ sau khi LM duyệt ở EC2 |
| RP7 với `isFeasible = false` | RC | `ROUTE` | `HIGH` | Route plan rejected by Transport Specialist | `RoutePlan` | `/admin/route-plans/{routePlanId}` | UC-33 ALT-01 bước 2 |
| RP7 với `isFeasible = true` (PRIMARY) | Customer | `ROUTE` | `HIGH` | Route confirmed, please upload legal documents | `RoutePlan` | trang của Flow 2 | UC-33 / RP7 (BACKUP dùng chung hồ sơ `MAIN`) |
| RP7 với `isFeasible = true` | RC | `ROUTE` | `HIGH` | Route confirmed | `RoutePlan` | `/admin/route-plans/{routePlanId}` | RP7 |
| RP7 với `isFeasible = true` (PRIMARY) | LM | `ROUTE` | `HIGH` | Route confirmed, ready for driver and escort assignment | `RoutePlan` | `/admin/personnel-assignment/{transportPlanId}` | UC-33 bước 8 |
| RP7 với `isFeasible = true` (RETURN) | Customer | `ROUTE` | `HIGH` | Please upload the additional documents for the return route | `RoutePlan` | trang của Flow 2 | `EXTRA` vừa mở upload cho Customer |
| RP7 với `isFeasible = true` (RETURN) | LM | `ROUTE` | `HIGH` | Return route confirmed, please assign vehicles and activate | `RoutePlan` | `/admin/route-plans/{routePlanId}` | Luồng RETURN (mục 12.2 bước 4) |
| OS1 (gán thuê ngoài) | RC | `ROUTE` | `NORMAL` | Segment outsourced to a transport provider | `RoutePlan` | `/admin/route-plans/{routePlanId}` | UC-42 bước 9 |
| PS3 (phân công đợt 2) | Driver, Escort | `ROUTE` | `HIGH` | You have been assigned to a route | `RoutePlan` | trang của Flow 4 | UC-36 bước 9 |
| PS4 (đổi Driver/Escort một chặng) | Driver/Escort mới | `ROUTE` | `HIGH` | You have been assigned to a route | `RoutePlan` | trang của Flow 4 | UC-36 ALT-01 bước 4 |
| PS4 | Driver/Escort cũ | `ROUTE` | `NORMAL` | You have been removed from a route | `RoutePlan` | trang của Flow 4 | Đổi nhân sự đợt 2 |
| RP8 (đổi xe RoutePlan) | Nhân sự được phân công của TransportPlan và Driver/Escort các chặng bị đổi (trừ người thao tác); khi `ACTIVE` gửi thêm mọi LM đang hoạt động | `ROUTE` | `HIGH` (`CONFIRMED`) / `URGENT` (`ACTIVE`) | Route plan vehicles changed | `RoutePlan` | `/admin/route-plans/{routePlanId}` | RP8 |
| RP1 với `routeType = RETURN` (do RC tạo) | LM | `ROUTE` | `URGENT` | Emergency return request | `RoutePlan` | `/admin/route-plans/{routePlanId}` | Luồng RETURN (mục 12.2 bước 1) |
| EC1 (RC gửi yêu cầu bật BACKUP) | LM | `ROUTE` | `URGENT` | Route change request | `RoutePlan` | `/admin/route-plans/{routePlanId}` | UC-48 (kèm `incidentCode` nếu có `incidentReportId`) |
| EC2 `APPROVE` (BACKUP) | RC | `ROUTE` | `HIGH` | Route change approved | `RoutePlan` | `/admin/route-plans/{routePlanId}` | UC-48 bước 5 |
| EC2 `APPROVE` (RETURN) | TS | `ROUTE` | `URGENT` | Extra dossier ready for the return route | `RoutePlan` | `/admin/route-plans/{routePlanId}` | Luồng RETURN (mục 12.2 bước 2) |
| EC2 `APPROVE` (RETURN) | RC | `ROUTE` | `HIGH` | Return route approved, please finalize the route | `RoutePlan` | `/admin/route-plans/{routePlanId}` | Luồng RETURN (mục 12.2 bước 2) |
| EC2 `APPROVE` (BACKUP) | Customer, Driver và Escort của chặng hiện tại | `ROUTE` | `URGENT` | Route changed during transit | `RoutePlan` | trang của Flow 1 / Flow 4 | UC-48 bước 5 |
| EC2 `REJECT` (BACKUP, RETURN) | RC | `ROUTE` | `HIGH` | Route change request rejected | `RoutePlan` | `/admin/route-plans/{routePlanId}` | UC-48 ALT-01 bước 3 |
| EC2 `REJECT` (RETURN) | Driver và Escort của chặng hiện tại | `ROUTE` | `URGENT` | `[MANAGER INSTRUCTION] Hold and follow the instructions` | `RoutePlan` | `/crew/incidents/{incidentReportId}` (nếu có) hoặc `/crew/transports/{transportId}` | UC-48 EXC-01 (nội dung nhúng nguyên văn `note` từ LM) |
| EC3 | Customer | `ROUTE` | `URGENT` | Return route applied | `RoutePlan` | trang của Flow 1 | Luồng RETURN (mục 12.2 bước 5) |
| EC3 | RC | `ROUTE` | `HIGH` | Return route activated | `RoutePlan` | `/admin/route-plans/{routePlanId}` | Luồng RETURN (mục 12.2 bước 5) |
| EC4 | Driver | `ROUTE` | `URGENT` | Return route is ready, start returning | `RoutePlan` | trang của Flow 4 | Luồng RETURN (mục 12.2 bước 6) |
| RT2 (RC leo thang)                                                                                               | LM, TS được phân công                                                                                             | `ROUTE`          | `URGENT`                                                                                                                                      | Primary and backup routes are not feasible                                                                                                                            | `IncidentReport`       | `/admin/incidents/{id}/reroute`                                                                                                        | UC-58 ALT-01 bước 2–3                                     |
| RT3 (LM tạm dừng chờ)                                                                                            | Driver, Escort của chặng hiện tại                                                                                 | `ROUTE`          | `URGENT`                                                                                                                                      | Hold at the nearest safe stop                                                                                                                                         | `IncidentHold`         | `/crew/incidents/{id}`                                                                                                                 | UC-58 ALT-01 bước 5 (kèm `monitorIntervalMinutes`)        |
| RT3                                                                                                              | RC, TS được phân công                                                                                             | `ROUTE`          | `HIGH`                                                                                                                                        | Transport on hold, waiting for the backup route                                                                                                                       | `IncidentHold`         | `/admin/incidents/{id}/reroute`                                                                                                        | UC-58 ALT-01                                              |
| CO1                                                                                                              | LM                                                                                                                | `EMERGENCY_COST` | `HIGH`                                                                                                                                        | `[YÊU CẦU DUYỆT CHI PHÍ KHẨN] Mã: ECR-…`                                                                                                                              | `EmergencyCostRequest` | `/admin/emergency-costs/{id}`                                                                                                          | UC-59 bước 5; UC-57 (nằm trong trigger)                   |
| CO5 `APPROVE`                                                                                                    | Người đề xuất                                                              | `EMERGENCY_COST` | `HIGH`                                                                                                                                        | `[CHI PHÍ ĐÃ ĐƯỢC DUYỆT] Mã ECR: ECR-…`                                                                                                                               | `EmergencyCostRequest` | `/crew/incidents/{id}` hoặc `/admin/incidents/{id}` theo role                                                                          | UC-61 bước 6                                              |
| CO5 `REJECT`                                                                                                     | như trên                                                                                                          | `EMERGENCY_COST` | `HIGH`                                                                                                                                        | Emergency cost request rejected                                                                                                                                       | `EmergencyCostRequest` | như trên                                                                                                                               | UC-61 ALT-01 bước 5                                       |

**Provider thuê ngoài không nhận thông báo:** hệ thống không quản lý bên thứ 3 (ngoài phạm vi), nên không gửi gì cho Provider.

## Mục lục

- [Field BE tính khi trả response (không lưu DB)](#field-be-tính-khi-trả-response-không-lưu-db)
- [Quy tắc trùng lịch Driver / Escort / Xe](#quy-tắc-trùng-lịch-driver--escort--xe)
- [Thông báo mà BE tự ghi trong các API](#thông-báo-mà-be-tự-ghi-trong-các-api-không-có-endpoint)
- [0. Quy ước chung](#0-quy-ước-chung)
- [2. Quy tắc nghiệp vụ & state machine](#2-quy-tắc-nghiệp-vụ--state-machine)
- [3. Object dùng chung](#3-object-dùng-chung)
- [4. Location & Route master, Map](#4-location--route-master-map)
- [5. Booking đã duyệt (UC-32)](#5-booking-đã-duyệt-uc-32)
- [6. Transport Plan (UC-34, UC-35)](#6-transport-plan-uc-34-uc-35)
- [7. Transport Provider (UC-41) & thuê ngoài (UC-42)](#7-transport-provider-uc-41--thuê-ngoài-uc-42)
- [8. Vehicle (UC-43 → UC-46)](#8-vehicle-uc-43--uc-46)
- [9. Route Plan (UC-33, UC-37 → UC-40)](#9-route-plan-uc-33-uc-37--uc-40)
- [10. Xác nhận pháp lý của TS (UC-33, UC-39)](#10-xác-nhận-pháp-lý-của-ts-uc-33-uc-39)
- [11. Phân công nhân sự (UC-36)](#11-phân-công-nhân-sự-uc-36)
- [12. Thay đổi lộ trình khẩn cấp (UC-48)](#12-thay-đổi-lộ-trình-khẩn-cấp-uc-48)
- [13. Chuyển lộ trình & Chi phí khẩn cấp (UC-58, UC-59, UC-61-a)](#13-chuyển-lộ-trình--chi-phí-khẩn-cấp-khi-có-sự-cố-uc-58-uc-59-uc-61-a)
- [14. Mapping UC → API](#14-mapping-uc--api)

---

## 0. Quy ước chung

Kế thừa `api-contract/flow1.md` và `flow2.md`: Base URL `/api/v1`, ID `uuid` (toàn bộ ID là uuid; cột `bigint` trong file `.dbml` V7 là sót, BE sẽ đổi), timestamp ISO 8601 UTC, ngày `YYYY-MM-DD`, field camelCase bám tên cột ERD, tất cả endpoint 🔒 `Authorization: Bearer <accessToken>`.

**Response thành công / lỗi** (đúng format flow1; `errorCode` và `errors` nằm **ngoài** `value`, không như bản flow3 cũ):

```json
{ "isSuccess": true, "code": 200, "message": "Result message", "value": {} }
```

```json
{
  "isSuccess": false,
  "code": 400,
  "errorCode": "VALIDATION_ERROR",
  "message": "The request data is invalid",
  "errors": [
    {
      "field": "segments[1]",
      "message": "plannedArrivalAt must be after plannedDepartureAt"
    }
  ],
  "value": null
}
```

**Phân trang:** query `pageIndex`, `pageSize`, `sortBy` (dạng `createdAt:desc`); response `items`, `pageIndex`, `pageSize`, `totalItems`, `totalPages`. Danh sách rỗng trả `200` với `items: []`, không trả `404`.

**Chống ghi đè (optimistic locking):** API sửa gửi `lastUpdatedAt` (giá trị `updatedAt` FE đang giữ), giống B5 của flow1. Lệch → `409 *_MODIFIED`. Response ghi trả `updatedAt` mới.

**Lỗi chung** (không lặp lại ở từng API):

| HTTP | errorCode          | Khi nào                                                                                       |
| ---- | ------------------ | --------------------------------------------------------------------------------------------- |
| 400  | `VALIDATION_ERROR` | Thiếu field bắt buộc / sai kiểu / sai khoảng giá trị; `errors[]` liệt kê `{ field, message }` |
| 401  | `UNAUTHORIZED`     | Token sai hoặc hết hạn                                                                        |
| 403  | `FORBIDDEN`        | Sai role, hoặc RC/TS/Driver/Escort không được phân công vào Transport Plan đó                 |
| 500  | `SYSTEM_ERROR`     | Lỗi hệ thống                                                                                  |

**Quy ước HTTP cho lỗi nghiệp vụ** (theo tiền lệ flow1: `422 BOOKING_HAS_NO_HORSE`): `404` không tìm thấy · `409` xung đột trạng thái / trùng dữ liệu / bị khóa / bị sửa trước · `422` vi phạm quy tắc nghiệp vụ (đặt cọc, nghỉ ngơi, sức chứa, pháp lý…).

**Actor viết tắt:** `LM` = Logistics Manager, `RC` = Fleet & Route Coordinator, `TS` = Transport Specialist, `DRV` = Driver, `ESC` = Escort, `CUS` = Customer.

**Mã tự sinh (BR-016):** `planCode = TP-YYYYMMDD-XXXX`; `routePlanCode = RP-YYYYMMDD-XXXX`; `XXXX` 4 chữ số, unique, retry tối đa 20 lần. Mã do server sinh, client không gửi.

**Bỏ qua trong contract này:** không trả `statusName` (FE tự map nhãn hiển thị); không có API/bảng audit cho TransportPlan, RoutePlan, Vehicle (DB V7 chưa có).

---

## 2. Quy tắc nghiệp vụ & state machine

### 2.0. Luồng tổng thể

```text
Booking APPROVED → sinh Transport
  ↓
LM tạo TransportPlan                                              [TP1]            → TransportPlan DRAFT
  ↓
Customer đồng ý và đặt cọc                                        [ngoài Flow 3]   → TransportPlan APPROVED (thuộc Flow 1)
  ↓
LM phân công đợt 1: TS + RC                                       [PS1]            (chỉ sau khi APPROVED)
  ├─ TS: Apply Dossier Template cho TransportPlan → tạo CDos thật  [Flow 2 D2]      → CDos DRAFT
  └─ RC: lập RoutePlan PRIMARY (và BACKUP nếu cần)                [RP1]            → RoutePlan DRAFT
  ↓
TS thẩm định rồi chuyển CDos sang IN_PREPARATION                  [RP7]
  ├─ khả thi:   CDos DRAFT → IN_PREPARATION (CDos chuyển trước), kéo theo RoutePlan tự DRAFT → CONFIRMED; mọi BACKUP DRAFT cùng TransportPlan cũng → CONFIRMED (không đụng CDos)
  └─ không khả thi: CDos và RoutePlan giữ DRAFT, RC sửa lộ trình
  ↓
LM phân công đợt 2: Driver + Escort theo chặng                    [PS3, PS4]       (chỉ khi RoutePlan PRIMARY CONFIRMED)
  ↓
TS hoàn tất thẩm định & nộp cơ quan → MAIN CDos APPROVED           [Flow 2 V4/S1/S3] → Transport PLANNING → READY (khi đã đủ Đợt 2 + MAIN APPROVED)
```

LM không duyệt RoutePlan. TS và RC chỉ được phân công **sau khi** `TransportPlan.status = APPROVED`, nên TS Apply Template và RC lập RoutePlan đều cần trạng thái này. Flow 3 chỉ **đọc** `PENDING/APPROVED`; không có API báo giá, đặt cọc hay đồng ý của Customer.

### 2.1. Enum

Mọi enum dùng **đúng giá trị V7**. Các giá trị chỉ suy ra (chặng thuê ngoài hay nội bộ, đã đủ nhân sự chưa, chuyến quốc tế hay nội địa, hết hạn đăng kiểm hay chưa, loại RoutePlan, trạng thái chặng) được trả bằng boolean/timestamp hoặc giá trị suy ra, không lưu thêm cột.

| Enum                  | Giá trị                                                       | Ghi chú                                                                                                             |
| --------------------- | ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| `TransportPlanStatus` | `DRAFT, PENDING, APPROVED, IN_PROGRESS, COMPLETED, CANCELLED` | Flow 3 chỉ tạo `DRAFT`. `PENDING → APPROVED` do luồng đặt cọc (ngoài Flow 3)                                        |
| `RoutePlanStatus`     | `DRAFT, CONFIRMED, ACTIVE, COMPLETED, CANCELLED, REJECTED_BY_MANAGER` | `CONFIRMED` = TS xác nhận khả thi pháp lý; từ đây mở upload giấy tờ cho Customer và phân công đợt 2. `REJECTED_BY_MANAGER` là trạng thái cuối khi LM từ chối phương án `RETURN` tại EC2 (xử lý như `CANCELLED`: không tính trùng lịch, không tính là RETURN chưa hủy) |
| `RouteType`           | `PRIMARY, BACKUP, RETURN`                                     | Chỉ lưu ở `RoutePlanRoute.route_type` (cấp chặng). `RoutePlan` **không có** cột loại: suy ra từ các chặng (xem R11) |
| `TransportMode`       | `ROAD, SEA, AIR`                                              |                                                                                                                     |
| `VehicleStatus`       | `AVAILABLE, ASSIGNED, IN_USE, MAINTENANCE, INACTIVE`          | Đổi thủ công chỉ `AVAILABLE`, `MAINTENANCE`, `INACTIVE`; `ASSIGNED`, `IN_USE` do hệ thống                           |
| `ProviderStatus`      | `ACTIVE, INACTIVE, SUSPENDED`                                 |                                                                                                                     |

### 2.2. State machine RoutePlan

```text
          SAVE_DRAFT (không báo TS) / SUBMIT_FOR_LEGAL_REVIEW (route vẫn DRAFT, notify TS)
   (tạo) ─────────────────────────────────────────────► DRAFT ◄───────────┐
                                                           │               │ RC sửa & lưu (RP4)
                                                           │ TS: FEASIBLE  │ TS: NOT_FEASIBLE
                                                           ▼               │ (kèm lý do, notify RC; route giữ DRAFT)
                                                       CONFIRMED ──(Flow 4 khởi hành)──► ACTIVE ──► COMPLETED

   Hủy (UC-40): chỉ từ DRAFT ─► CANCELLED
   Từ chối RETURN (EC2 REJECT): DRAFT ─► REJECTED_BY_MANAGER (trạng thái cuối)
```

`CONFIRMED` = TS xác nhận "xin được hết" (với PRIMARY, kèm chuyển `ComplianceDossier` `MAIN` `DRAFT → IN_PREPARATION`; BACKUP không đụng CDos). Từ `CONFIRMED`: mở upload giấy tờ cho Customer, mở phân công đợt 2 (Driver + Escort), notify LM. **Sau `CONFIRMED` không có API nào sửa chặng, provider hay xe của RoutePlan đó** (đổi khi đang chạy: UC-48, mục 12). Không còn trạng thái chờ Manager duyệt.

Khi RC **tạo mới một RoutePlan `BACKUP`** (RP1), `ComplianceDossier` **không bị đụng**: CDos không bao giờ quay về `DRAFT` (BR-048) và đã bỏ `409 DOSSIER_LOCKED`. BACKUP được chuẩn bị cùng PRIMARY, dùng chung hồ sơ `MAIN` nên **không cần TS thẩm định lại**: RP7 của PRIMARY khả thi xác nhận luôn mọi BACKUP `DRAFT` của cùng TransportPlan (`DRAFT → CONFIRMED`, cùng transaction). RP7 gọi trực tiếp trên BACKUP chỉ còn dùng khi BACKUP được lập sau lúc PRIMARY đã `CONFIRMED`, và cũng không đổi CDos.

**RETURN** (giữa đường, `MAIN` đã `APPROVED`) đi theo luồng riêng ở [mục 12.2](#122-return-quay-đầu-khẩn-cấp-uc-48-exc-01): RP1 **không** đổi CDos; LM duyệt ở EC2 thì BE **tạo CDos `EXTRA`** ở `DRAFT` (kế thừa yêu cầu của `MAIN`, `MAIN` giữ `APPROVED`); RP7 (khả thi) đưa `EXTRA` `DRAFT → IN_PREPARATION`, mở upload cho Customer và RoutePlan `→ CONFIRMED`, **không** tự chạy `EXTRA` tới `APPROVED`; `EXTRA` đi đủ vòng đời như `MAIN`; EC3 chỉ kích hoạt `CONFIRMED → ACTIVE` khi `EXTRA` đã `APPROVED`.

### 2.3. Quy tắc

| #   | Quy tắc                                                                                                                                                                                                                                                                                                                                                                                    |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| R1  | **Phân quyền:** LM: UC-32, 34, 35, 36, 41, 42, 43–46, 48, UC-37 (backup), RETURN (RP1, RP4) và EC3. RC: UC-32, 33, 37–40, 43–46, RETURN (RP1, RP4), EC1, EC4 và CRUD Location/Route master (LOC3–5, ROT3–5). TS: xem Route Plan + RP7. Server luôn kiểm tra role; RC/TS chỉ truy cập Transport Plan mình được phân công (`EmployeeTransportPlan`), LM xem tất cả. |
| R2  | **Điều kiện lập plan:** `Booking.status = APPROVED` và đã có `Transport` (R12 flow1). Mỗi Booking chỉ có **1 TransportPlan chưa hủy** (UC-34 EXC-01).                                                                                                                                                                                                                                      |
| R3  | **Cổng đặt cọc (UC-33):** tạo RoutePlan chỉ khi `TransportPlan.status = APPROVED`. Chưa đạt → `422 DEPOSIT_REQUIRED`.                                                                                                                                                                                                                                                                      |
| R4  | **Phân công 2 đợt (UC-36):** Đợt 1 (TS + RC) chỉ gán khi `TransportPlan.status = APPROVED`; không gán lúc tạo TransportPlan. Đợt 2 (Driver + Escort theo chặng) chỉ khi RoutePlan **PRIMARY** `CONFIRMED`. Chặng thuê ngoài **không** nhận Driver/Escort.                                                                                                                                  |
| R5  | **Chặng liên tục:** chặng `i+1` phải bắt đầu tại nơi chặng `i` kết thúc (`fromLocationId[i+1] = toLocationId[i]`), `plannedDepartureAt[i+1] ≥ plannedArrivalAt[i]`, `sequenceNo` liền từ 1 (mỗi RoutePlan có `sequence_no` riêng).                                                                                                                                                         |
| R6  | **BR-033 (ROAD): không còn kiểm khi lập Route Plan (06/11/2026):** RP1/RP4 không còn chặn chặng `ROAD` dài quá 24 giờ hay thiếu khoảng nghỉ 45 phút. Luật nghỉ vẫn được tính khi gợi ý lộ trình thay thế lúc có sự cố.                                                                                                                                          |
| R7  | **BR-034: không còn kiểm khi lập Route Plan (06/11/2026):** RP1/RP4 không còn bắt điểm dừng ≥ 24 giờ cho hành trình dài hơn 24 giờ và không còn trả `422 REST_RULE_VIOLATION`.                                                                                                                    |
| R8  | **BCP xuyên biên giới: không còn bắt buộc (06/11/2026):** Booking quốc tế không cần điểm dừng/điểm nối thuộc `location_type ∈ {BORDER_GATE, AIRPORT, SEAPORT}`; BE không còn trả `422 BCP_REQUIRED`. Trạm dừng/BCP vẫn không có bảng riêng: là `Location` nối hai chặng, thời gian dừng suy ra từ `dwellAfterMinutes`.                                                                                                        |
| R9  | **Vehicle trên chặng:** **chặng `SEA`/`AIR` không nhận xe nội bộ** (đội xe nội bộ chỉ có xe đường bộ nên chặng đó phải thuê ngoài; vi phạm → `422 SEGMENT_REQUIRES_OUTSOURCING`, thay cho `VEHICLE_MODE_MISMATCH`); xe `AVAILABLE` hoặc `ASSIGNED` nhưng **không chồng lịch** với chặng của **TransportPlan khác** (so khoảng `[plannedDepartureAt, plannedArrivalAt]` trên `RoutePlanRouteVehicle`, giao nhau thật sự: chạm đầu mút không tính). Chặng cùng TransportPlan (mọi RoutePlan) không bao giờ tính trùng, một xe được dùng cho nhiều chặng của plan; đăng kiểm/bảo hiểm chưa hết hạn tại ngày chặng; tổng `capacityHorses` ≥ số ngựa của Booking. Chặng thuê ngoài **không** nhận `vehicleIds`.              |
| R10 | **Trạng thái xe tự động:** `AVAILABLE → ASSIGNED` khi gán vào chặng thuộc RoutePlan `CONFIRMED`; `ASSIGNED → IN_USE` khi chuyến khởi hành (Flow 4); trả về `AVAILABLE` khi không còn chặng nào chưa hoàn thành. Không có API đổi thủ công sang `ASSIGNED/IN_USE`.                                                                                                                          |
| R11 | **Loại RoutePlan suy ra từ `RoutePlanRoute.route_type`:** mọi chặng `PRIMARY` ⇒ lộ trình chính; có chặng `BACKUP` ⇒ lộ trình dự phòng; `RETURN` ⇒ phương án quay đầu. Mỗi TransportPlan tối đa **1 PRIMARY chưa hủy**; BACKUP cần đã có PRIMARY chưa hủy. Lý do lập backup/RETURN lưu ở `RoutePlan.route_note`. Một RoutePlan là `BACKUP` khi **có ít nhất một chặng `BACKUP`** (có thể có cả chặng `PRIMARY`); `route_type` đặt **theo từng chặng** (`segments[].routeType`). BACKUP là lộ trình đầy đủ: xem R16. |
| R12 | **Hủy RoutePlan (UC-40):** chỉ `DRAFT`, có lý do (gửi trong request, ghi vào `route_note`); không đổi trạng thái Booking/TransportPlan; bản ghi giữ lại (`status = CANCELLED`). Sau khi hủy PRIMARY, `hasRoutePlan` về `false`.                                                                                                                                                            |
| R13 | **Route master tái sử dụng:** chặng gửi `routeId` có sẵn, hoặc `fromLocationId + toLocationId + transportMode` để BE tìm/tạo `Route` (distance/duration lấy từ Map service).                                                                                                                                                                                                               |
| R14 | **Atomic:** các side effect của một API ghi (đổi status + gán nhân sự/xe + đổi status CDos + `Queue` thông báo) được lưu bằng một lần `SaveChanges`/transaction; `FlushAsync` đẩy SignalR chỉ chạy **sau khi commit thành công**. Chi tiết ở bảng Thông báo đầu file. |
| R15 | **Server tính toán:** `totalDistanceKm`, `estimatedDurationMinutes`, `dwellAfterMinutes`, các giá trị suy ra đều do server tính, không tin giá trị client gửi (V7 ghi chú 9).                                                                                                                                                                                                              |
| R16 | **BACKUP là lộ trình hỗn hợp, đầy đủ.** RoutePlan `BACKUP` có cùng điểm đầu và điểm cuối với primary; các chặng `PRIMARY` trong BACKUP trùng chặng primary (cùng `routeId`), các chặng `BACKUP` là đoạn khác. **Điểm rẽ** = `fromLocation` của chặng `BACKUP` có `sequence_no` nhỏ nhất (`branchSequenceNo`, `branchLocation`). Khi bật BACKUP (EC2), các chặng primary **chưa đi** bị gán `superseded_at`; lộ trình hiệu lực = chặng đã đi của primary + chặng BACKUP từ `branchSequenceNo` trở đi, **không ghép theo đoạn thay thế**. Việc đưa xe quay về điểm rẽ do RC/Driver thực hiện; hệ thống không kiểm vị trí xe. R5–R8 (liên tục, nghỉ, 24h, BCP) tính trên **chính RoutePlan BACKUP**. Kiểm tra: hai đầu không khớp primary → `422 BACKUP_NOT_ANCHORED`; chặng `PRIMARY` không trùng chặng nào của primary → `422 BACKUP_SEGMENT_MISMATCH`; chuỗi `routeId` trùng hệt primary → `409 IDENTICAL_CONTINGENCY_ROUTE`. Primary và BACKUP của cùng TransportPlan là hai phương án thay thế nhau nên **không kiểm trùng xe/nhân sự giữa chúng** (RP1, RP4, PS3, PS4). |
| R17 | **RETURN: quay đầu khẩn cấp giữa đường.** RETURN không lập sẵn: RC (hoặc LM khi xử lý khẩn cấp) tạo RoutePlan `RETURN` (RP1) khi `Transport` đang `IN_TRANSIT`, kèm lý do ở `routeNote`. Chặng đầu của RETURN bắt đầu tại vị trí hiện tại (một `Location`, RC có thể tạo bằng LOC3/ROT3), chặng cuối kết thúc tại điểm xuất phát. `MAIN` lúc này `APPROVED` và không bao giờ quay về `DRAFT` (BR-048), nên RETURN đi qua cổng LM và có hồ sơ riêng: LM duyệt (EC2) thì BE tạo CDos `EXTRA` (`DRAFT`); LM từ chối (`REJECT`) thì RoutePlan chuyển `REJECTED_BY_MANAGER` (không giữ chỗ/lịch, gửi LM Note `URGENT` cho Driver và Escort chặng hiện tại); TS xác nhận ở RP7 thì `EXTRA` `DRAFT → IN_PREPARATION`, Customer nộp giấy tờ bổ sung, `EXTRA` đi tiếp như `MAIN` tới `APPROVED`; LM kích hoạt (EC3) khi `EXTRA` đã `APPROVED`; RC báo Driver (EC4). Mỗi Transport tối đa **1 RETURN chưa hủy và chưa bị LM từ chối** (`status ∉ {CANCELLED, REJECTED_BY_MANAGER}`). Thứ tự sự cố: primary gặp sự cố → bật backup; backup cũng gặp sự cố → RETURN (không giao hàng nữa). Khi bật RETURN, lộ trình hiệu lực = các chặng đã đi + chặng `RETURN`, các chặng chưa đi bị bỏ. **Driver/Escort giữ nguyên người đang phụ trách chuyến**, không dùng PS3. **Xe:** RETURN thường dùng chính xe đang chở ngựa (`IN_USE`) và lịch chồng với các chặng chưa đi của primary; R9 và `SCHEDULE_CONFLICT` bỏ qua hai trường hợp này khi xe đã gán cho PRIMARY của cùng Transport. |
| R18 | **Nước của Driver / Escort / xe (UX, không chặn):** `Employee.country` và `Vehicle.country` là nước họ **đang công tác / đang đóng hiện tại** (ISO-2), không phải quốc tịch. Lý do: nhân sự hoặc xe đang ở Anh mà gán chạy chặng ở Ý thì phải mất công đi về. PS6 và VH1 trả `country` cho từng dòng để RC thấy người/xe có đang ở cùng nước với chặng hay không (chặng so với `fromLocation.country`). **BE không chặn và không có lỗi riêng khi khác nước.** Quyết định thuộc RC: FE hiển thị `country` ở dropdown; nếu RC chọn người/xe khác nước với chặng thì FE hiện popup xác nhận, RC đồng ý thì vẫn gán bình thường qua PS3, PS4, RP1, RP4. `country` = `null` thì FE không so sánh. Query `country` của PS6/VH1 chỉ là bộ lọc tùy chọn, FE không gửi mặc định. |

---

## 3. Object dùng chung

Mọi `...Id` là `uuid` (string).

### 3.1. `EmployeeBrief`

```json
{
  "employeeId": "uuid",
  "employeeCode": "EMP-2026-021",
  "fullName": "Nguyen Van A",
  "role": "TRANSPORT_SPECIALIST",
  "email": "<EMAIL_4>",
  "avatarUrl": null,
  "country": "BE"
}
```

`email` (`Account.email`) và `avatarUrl` (`Account.avatar_url`, `null` nếu chưa có ảnh) là **nullable**, lấy từ tài khoản của nhân viên. FE dùng để hiển thị thẻ nhân sự ở màn phân công (UC-36); các API không cần thì BE có thể bỏ qua hai field này.

`country` (`Employee.country`, có từ DB V8) là **nước nhân viên đang công tác hiện tại**, không phải quốc tịch. Mã 2 chữ ISO 3166-1 alpha-2 (ví dụ `BE`), **nullable**, cùng định dạng với `Location.country`. FE hiển thị ở dropdown phân công để RC biết Driver/Escort có đang ở cùng nước với chặng không (R18).

### 3.2. `LocationBrief`

| Field                    | Type           | Mô tả                                                           |
| ------------------------ | -------------- | --------------------------------------------------------------- |
| `locationId`             | uuid           |                                                                 |
| `locationName`           | string         |                                                                 |
| `locationType`           | string \| null | `CITY, BORDER_GATE, AIRPORT, SEAPORT, STABLE, REST_STOP, OTHER` |
| `city` / `country`       | string         |                                                                 |
| `latitude` / `longitude` | number \| null | FE dùng để gọi Geoapify vẽ đường (không lưu geometry)           |

### 3.3. `Provider`

| Field                                                                    | Type           | Mô tả                      |
| ------------------------------------------------------------------------ | -------------- | -------------------------- |
| `transportProviderId`                                                    | uuid           |                            |
| `providerCode`                                                           | string         | Duy nhất trên bản chưa xóa |
| `providerName`                                                           | string         |                            |
| `status`                                                                 | string         | `ProviderStatus`           |
| `supportedModes`                                                         | string[]       | `ROAD`, `SEA`, `AIR`       |
| `taxCode`, `contactName`, `phone`, `email`, `address`, `country`, `note` | string \| null |                            |
| `createdAt`, `updatedAt`                                                 | string         |                            |

### 3.4. `Vehicle`

| Field                                                                  | Type                   | Mô tả                                                                                    |
| ---------------------------------------------------------------------- | ---------------------- | ---------------------------------------------------------------------------------------- |
| `vehicleId`, `vehicleCode`, `vehicleName`                              |                        |                                                                                          |
| `transportMode`                                                        | string                 | `ROAD, SEA, AIR`                                                                         |
| `licensePlate`, `vehicleType`, `manufacturer`, `model`                 | string \| null         |                                                                                          |
| `capacityHorses`                                                       | number                 | 2–9 (BR-BOOKING-02)                                                                      |
| `status`                                                               | string                 | `VehicleStatus`                                                                          |
| `registrationNumber` / `registrationExpiryDate` / `registrationStatus` | string / date / string | `registrationStatus`: `VALID`, `EXPIRING_SOON`, `EXPIRED` (suy ra)                       |
| `insuranceNumber` / `insuranceExpiryDate` / `insuranceStatus`          | string / date / string | Như trên                                                                                 |
| `specialEquipment`                                                     | string \| null         |                                                                                          |
| `country`                                                              | string \| null         | **Nước xe đang đóng/hoạt động hiện tại**, mã ISO-2 (R18); cột `vehicle.country` BE đã thêm, DB V9 chưa có |
| `warnings`                                                             | string[]               | Ví dụ `["REGISTRATION_EXPIRED"]`, `["INSURANCE_EXPIRING_SOON"]`                          |
| `isAvailable`                                                          | boolean                | Chỉ có khi list gọi kèm `availableFrom/availableTo`: không chồng lịch và status cho phép |
| `createdAt`, `updatedAt`                                               | string                 |                                                                                          |

### 3.5. `Segment` (một `RoutePlanRoute`)

| Field                                     | Type                    | Mô tả                                                                                                                        |
| ----------------------------------------- | ----------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- | ---------------------------------------------- |
| `routePlanRouteId`                        | uuid                    |                                                                                                                              |
| `sequenceNo`                              | number                  | 1…n (mỗi RoutePlan có dãy riêng)                                                                                             |
| `routeType`                               | string                  | `PRIMARY` / `BACKUP` / `RETURN` (`route_type` của chặng)                                                                |
| `route`                                   | object                  | `routeId`, `routeCode`, `routeName`, `transportMode`, `distanceKm`, `estimatedDurationMinutes`                               |
| `fromLocation` / `toLocation`             | `LocationBrief`         | Có `latitude`/`longitude`                                                                                                    |
| `plannedDepartureAt` / `plannedArrivalAt` | string                  |                                                                                                                              |
| `actualDepartureAt` / `actualArrivalAt`   | string \| null          | Flow 4 ghi                                                                                                                   |
| `status`                                  | string                  | **Suy ra, không lưu**: `PENDING` (chưa có `actualDepartureAt`), `IN_PROGRESS` (đã khởi hành, chưa đến), `COMPLETED` (đã đến) |
| `dwellAfterMinutes`                       | number \| null          | Thời gian dừng sau chặng này; `null` ở chặng cuối                                                                            |
| `isOutsourced`                            | boolean                 | `true` khi `transport_provider_id` có giá trị (suy ra)                                                                       |
| `vehicles`                                | array                   | `vehicleId`, `vehicleCode`, `vehicleName`, `licensePlate`, `transportMode`, `capacityHorses`. Rỗng với chặng thuê ngoài      |
| `outsourcing`                             | object \| null          | `provider` (`Provider`). `null` với chặng nội bộ. Số chuyến bay/AWB/ghi chú dịch vụ nằm ở `note` của chặng                   |
| `driver` / `escort`                       | `EmployeeBrief` \| null | `null` nếu chưa gán hoặc chặng thuê ngoài                                                                                    |
| `note`                                    | string \| null          |                                                                                                                              |

### 3.6. `RoutePlan`

| Field                                          | Type           | Mô tả                                                                                                                                     |
| ---------------------------------------------- | -------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| `routePlanId`, `routePlanCode`                 |                |                                                                                                                                           |
| `transportPlanId`                              | uuid           |                                                                                                                                           |
| `bookingId`, `bookingCode`                     |                |                                                                                                                                           |
| `routeType`                                    | string         | **Suy ra** từ `route_type` các chặng (R11): `PRIMARY` / `BACKUP` / `RETURN`                                                               |
| `status`                                       | string         | `RoutePlanStatus`                                                                                                                         |
| `isCrossBorder`                                | boolean        |                                                                                                                                           |
| `totalDistanceKm` / `estimatedDurationMinutes` | number         | Server tính                                                                                                                               |
| `plannedDepartureAt` / `plannedArrivalAt`      | string         | Chặng đầu / chặng cuối                                                                                                                    |
| `segments`                                     | `Segment[]`    | Theo `sequenceNo`                                                                                                                         |
| `isPersonnelComplete`                          | boolean        | `true` khi mọi chặng nội bộ đã có Driver và Escort (chặng thuê ngoài không cần)                                                           |
| `legalReviewRequested`                         | boolean        | `true` khi RoutePlan đã gửi TS thẩm định (`SUBMIT_FOR_LEGAL_REVIEW`), bị xóa khi RP7 trả kết quả                                        |
| `legalReviewRequestedAt`                       | string \| null | Thời điểm gửi TS thẩm định gần nhất (UTC)                                                                                                 |
| `submittedForReviewAt`                         | string \| null | Cùng giá trị với `legalReviewRequestedAt` (tương thích ngược)                                                                             |
| `legalReview`                                  | object \| null | Suy ra từ `ComplianceDossier`, không có bảng riêng: `isFeasible`, `note`, `blockedSegments`, `reviewedBy` (`EmployeeBrief`), `reviewedAt` |
| `branchSequenceNo`                             | integer \| null | Chỉ BACKUP: `sequenceNo` của chặng `BACKUP` đầu tiên (R16)                                                                  |
| `branchLocation`                               | `LocationBrief` \| null | Chỉ BACKUP: `fromLocation` của chặng đó = điểm rẽ (R16)                                                              |
| `routeNote`                                    | string \| null | `route_note`; với BACKUP là lý do lập dự phòng, với RETURN là lý do quay đầu khẩn cấp                                                                                            |
| `createdAt`, `updatedAt`                       | string         | `updatedAt` dùng cho `lastUpdatedAt`                                                                                                      |

### 3.7. `TransportPlan`

| Field                                              | Type                                     | Mô tả                                                                                                                                                                                                                                            |
| -------------------------------------------------- | ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `transportPlanId`, `planCode`                      |                                          |                                                                                                                                                                                                                                                  |
| `status`                                           | string                                   | `TransportPlanStatus`                                                                                                                                                                                                                            |
| `booking`                                          | object                                   | `bookingId`, `bookingCode`, `status`, `isInternational`, `customerName`, `originAddress`/`originCountry`, `destinationAddress`/`destinationCountry`, `totalHorses`, `requestedDepartureDate`/`requestedArrivalDate`, `specialRequirements` (TP3) |
| `transport`                                        | object                                   | `transportId`, `transportCode`, `status`                                                                                                                                                                                                         |
| `plannedStartAt` / `plannedEndAt`                  | string \| null                           |                                                                                                                                                                                                                                                  |
| `planningNote`                                     | string \| null                           |                                                                                                                                                                                                                                                  |
| `estimatedDistanceKm` / `estimatedDurationMinutes` | number \| null                           | LM nhập ở TP1/TP4 (UC-34/35)                                                                                                                                                                                                                     |
| `assignedEmployees`                                | array                                    | `EmployeeBrief` + `responsibility`, `isPrimary`, `assignedAt`                                                                                                                                                                                    |
| `approvedBy` / `approvedAt`                        | `EmployeeBrief` \| null / string \| null |                                                                                                                                                                                                                                                  |
| `createdAt`, `updatedAt`                           | string                                   |                                                                                                                                                                                                                                                  |

### 3.8. `EmergencyCostRequest`

| Field                                   | Type                    | Mô tả                                                                                                                  |
| --------------------------------------- | ----------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `emergencyCostRequestId`, `requestCode` |                         | `ECR-YYYYMMDD-XXXX`                                                                                                    |
| `incident`                              | object                  | `{ incidentReportId, incidentCode, category, severity, status, transportId }`                                          |
| `category`                              | string                  | `emergency_cost_category`                                                                                              |
| `description`, `justification`          | string                  |                                                                                                                        |
| `requestedAmount`                       | integer                 | VND                                                                                                                    |
| `approvedAmount`                        | integer \| null         | `null` khi `PENDING`/`CANCELLED`; `0` khi `REJECTED`                                                         |
| `currency`                              | string                  | Luôn `VND`                                                                                                             |
| `status`                                | string                  | `emergency_cost_status`                                                                                                |
| `requestedAt`                           | string                  |                                                                                                                        |
| `requestedBy`                           | `EmployeeBrief` \| null | ⏳ tạm luôn `null`                                                                                            |
| `decision`                              | object \| null          | `{ decision, approvedAmount, decisionReason, decidedBy (EmployeeBrief), decidedAt }`; `null` khi `PENDING`/`CANCELLED` |
| `cancelledAt`, `cancellationReason`     | string \| null          |                                                                                                                        |
| `availableActions`                      | string[]                | Chỉ ở CO3: `DECIDE` (LM, `PENDING`), `CANCEL` (người đề xuất, `PENDING`)                                               |
| `invoiceRequired`                       | boolean \| null         | Screen §7. ⏳ tạm luôn `null` (dòng "Cần hóa đơn VAT" nằm cuối `description`)                                 |
| `createdAt`, `updatedAt`                | string                  | `updatedAt` dùng cho `lastUpdatedAt`                                                                                   |

---

---

## 4. Location & Route master, Map

Dữ liệu master dùng cho Route Builder (SCR-F3-008, UC-33 bước 3) và bản đồ lộ trình (SCR-F3-032). Thuộc **Flow 3**: RC (`FLEET_ROUTE_COORDINATOR`) tạo/sửa/xóa trực tiếp trên bản đồ (không có UC/screen riêng); RC, LM, TS đọc để lập/xem RoutePlan.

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

## 5. Booking đã duyệt (UC-32)

| #   | API                        | Method & Endpoint                    | Role       |
| --- | -------------------------- | ------------------------------------ | ---------- |
| AB1 | Danh sách booking đã duyệt | `GET /bookings/approved`             | LM, RC, TS |
| AB2 | Chi tiết booking đã duyệt  | `GET /bookings/approved/{bookingId}` | LM, RC, TS |

> **Endpoint riêng, B7/B8 của Flow 1 không đổi** (LM và Customer vẫn dùng `/bookings`). AB1/AB2 là danh sách công việc của LM, RC, TS và gắn thêm `transportPlan`, `complianceDossier`, `routePlan`.
>
> **Phạm vi dữ liệu theo role (UC-32):**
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
| `transportPlanStatus`           | string  | No       | `transport_plan_status` của DB (`DRAFT, PENDING, APPROVED, ...`). `APPROVED` = khách đã đồng ý/cọc (UC-32 ALT-01)                           |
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

Không có dữ liệu → `200`, `items: []` (FE hiển thị "Hiện chưa có yêu cầu vận chuyển nào được phân công.", UC-32 EXC-01).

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

## 6. Transport Plan (UC-34, UC-35)

> Theo UC-34/35 và DB V7, `TransportPlan` **chỉ lưu các cột của bảng `TransportPlan`** (thời gian, quãng đường/thời gian ước tính, ghi chú). Báo giá và đặt cọc không thuộc Flow 3 (xem giả định ở Mục 1); không có API báo giá.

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

UC-34. Một transaction: tạo `TransportPlan` (`status = DRAFT`), sinh `planCode` (BR-016), đặt `Transport.status = PLANNING`. **Không phân công TS/RC ở bước này**: LM phân công đợt 1 bằng [PS1](#ps1-phân-công-đợt-1-lần-đầu) sau khi `TransportPlan.status = APPROVED`.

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

UC-35. Sửa metadata (thời gian, quãng đường/thời gian ước tính, ghi chú). Provider **không** gắn ở cấp plan: chỉ gắn trên từng chặng `RoutePlanRoute` qua [OS1](#os1-gán--gỡ-thuê-ngoài-cho-chặng) hoặc `outsourcing` của RP1/RP4. **Không** đổi người phân công (dùng [PS1](#ps1-phân-công-đợt-1-lần-đầu)/[PS5](#ps5-đổi-nhân-sự-đợt-1)).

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

## 7. Transport Provider (UC-41) & thuê ngoài (UC-42)

| #   | API                           | Method & Endpoint                                                        | Role                                    |
| --- | ----------------------------- | ------------------------------------------------------------------------ | --------------------------------------- |
| PV1 | Danh sách provider            | `GET /transport-providers`                                               | LM; RC (chỉ đọc, để chọn khi lập route) |
| PV2 | Chi tiết provider             | `GET /transport-providers/{providerId}`                                  | LM, RC                                  |
| PV3 | Thêm provider                 | `POST /transport-providers`                                              | LM                                      |
| PV4 | Sửa provider                  | `PUT /transport-providers/{providerId}`                                  | LM                                      |
| PV5 | Đổi trạng thái                | `PATCH /transport-providers/{providerId}/status`                         | LM                                      |
| PV6 | Xóa mềm                       | `DELETE /transport-providers/{providerId}`                               | LM                                      |
| OS1 | Gán / gỡ thuê ngoài cho chặng | `PUT /route-plans/{routePlanId}/segments/{routePlanRouteId}/outsourcing` | LM                                      |

**Lỗi dùng chung (PV):**

| HTTP | errorCode                  | Message                                                                         |
| ---- | -------------------------- | ------------------------------------------------------------------------------- |
| 404  | `PROVIDER_NOT_FOUND`       | Transport Provider not found                                                    |
| 409  | `TAX_CODE_DUPLICATED`      | Transport Provider with this Code / Tax ID already exists. (cho `taxCode`)      |
| 409  | `PROVIDER_MODIFIED`        | The provider was just modified. Please reload the page                          |

> Hệ thống chỉ quản lý **master** của provider; không có API/field cho tài xế hay phương tiện nội bộ của bên thứ 3 (UC-41 AC-002).

### PV1. Danh sách provider

`GET /api/v1/transport-providers?pageIndex=1&pageSize=20&status=ACTIVE&supportedMode=AIR&search=lufthansa&sortBy=providerName:asc`

| Query           | Type   | Bắt buộc | Mô tả                                                                    |
| --------------- | ------ | -------- | ------------------------------------------------------------------------ |
| `status`        | string | No       | `ACTIVE`, `INACTIVE`, `SUSPENDED`. RC chỉ nhận `ACTIVE` (bị ép)          |
| `supportedMode` | string | No       | `ROAD`, `SEA`, `AIR` — provider có chứa mode này                         |
| `search`        | string | No       | `providerCode`, `providerName`, `taxCode`                                |
| `sortBy`        | string | No       | `providerName`, `providerCode`, `createdAt`. Mặc định `providerName:asc` |

Chỉ trả bản ghi `is_deleted = false`.

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport providers retrieved successfully",
  "value": {
    "items": [
      {
        "transportProviderId": "uuid",
        "providerCode": "PRV-LUFTHANSA-01",
        "providerName": "Lufthansa Cargo",
        "status": "ACTIVE",
        "supportedModes": ["AIR"],
        "taxCode": "DE123456789",
        "contactName": "Operations",
        "phone": "<PHONE_4>",
        "email": "ops@example.com",
        "address": "Frankfurt",
        "country": "DE",
        "note": "IATA carrier",
        "createdAt": "2026-09-20T03:00:00Z",
        "updatedAt": "2026-09-20T03:00:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### PV2. Chi tiết provider

`GET /api/v1/transport-providers/{providerId}`

**`200 OK`** — `value` là object [`Provider`](#33-provider) (cùng field như 1 phần tử `items` của PV1).

### PV3. Thêm provider

`POST /api/v1/transport-providers`

**Mã nhà cung cấp do BE sinh.** `providerCode` **không phải field của request**: FE không nhập, không gửi. BE tự sinh khi tạo (ví dụ `PRV-yyyyMMdd-0001`), duy nhất trên bản chưa xóa, trả trong response `201` và các API đọc. FE chỉ hiển thị, không phụ thuộc vào định dạng. Các mã trong ví dụ chỉ để minh họa.

| Field                                                              | Type     | Bắt buộc | Mô tả                                   |
| ------------------------------------------------------------------ | -------- | -------- | --------------------------------------- |
| `providerName`                                                     | string   | Yes      | ≤ 200                                   |
| `supportedModes`                                                   | string[] | Yes      | ≥ 1; `ROAD`, `SEA`, `AIR`               |
| `taxCode`                                                          | string   | Yes      | ≤ 100, duy nhất trên bản chưa xóa       |
| `contactName` / `phone` / `email` / `address` / `country` / `note` | string   | No       | `email` đúng định dạng                  |

```json
{
  "providerName": "Lufthansa Cargo",
  "supportedModes": ["AIR"],
  "taxCode": "DE123456789",
  "contactName": "Operations",
  "phone": "<PHONE_4>",
  "email": "ops@example.com",
  "address": "Frankfurt",
  "country": "DE",
  "note": "IATA carrier"
}
```

**`201 Created`** — mặc định `status = ACTIVE`, `is_deleted = false`.

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Transport provider created successfully",
  "value": {
    "transportProviderId": "uuid",
    "providerCode": "PRV-LUFTHANSA-01",
    "providerName": "Lufthansa Cargo",
    "status": "ACTIVE",
    "supportedModes": ["AIR"],
    "taxCode": "DE123456789",
    "contactName": "Operations",
    "phone": "<PHONE_4>",
    "email": "ops@example.com",
    "address": "Frankfurt",
    "country": "DE",
    "note": "IATA carrier",
    "createdAt": "2026-09-20T03:00:00Z",
    "updatedAt": "2026-09-20T03:00:00Z"
  }
}
```

Lỗi riêng: `409 TAX_CODE_DUPLICATED` (mã nhà cung cấp do BE sinh nên không còn lỗi trùng mã).

### PV4. Sửa provider

`PUT /api/v1/transport-providers/{providerId}` — `providerCode` **bất biến**, request **không có** field này (FE không gửi). Không đổi `status` ở đây (dùng PV5).

| Field                                                              | Type     | Bắt buộc | Mô tả                   |
| ------------------------------------------------------------------ | -------- | -------- | ----------------------- |
| `lastUpdatedAt`                                                    | string   | Yes      |                         |
| `providerName`                                                     | string   | Yes      |                         |
| `supportedModes`                                                   | string[] | Yes      | ≥ 1                     |
| `taxCode`                                                          | string   | Yes      | Kiểm tra unique nếu đổi |
| `contactName` / `phone` / `email` / `address` / `country` / `note` | string   | No       |                         |

```json
{
  "lastUpdatedAt": "2026-09-20T03:00:00Z",
  "providerName": "Lufthansa Cargo AG",
  "supportedModes": ["AIR", "ROAD"],
  "taxCode": "DE123456789",
  "contactName": "Operations Desk",
  "phone": "<PHONE_5>",
  "email": "ops@example.com",
  "address": "Frankfurt Airport",
  "country": "DE",
  "note": "IATA carrier, road feeder added"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport provider updated successfully",
  "value": {
    "transportProviderId": "uuid",
    "updatedAt": "2026-09-25T04:00:00Z"
  }
}
```

### PV5. Đổi trạng thái provider

`PATCH /api/v1/transport-providers/{providerId}/status`

```json
{ "status": "INACTIVE", "reason": "Contract ended" }
```

| Field    | Type   | Bắt buộc                     | Mô tả                             |
| -------- | ------ | ---------------------------- | --------------------------------- |
| `status` | string | Yes                          | `ACTIVE`, `INACTIVE`, `SUSPENDED` |
| `reason` | string | Yes khi `INACTIVE/SUSPENDED` |                                   |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Provider status updated successfully",
  "value": {
    "transportProviderId": "uuid",
    "status": "INACTIVE",
    "updatedAt": "2026-09-26T04:00:00Z"
  }
}
```

Provider `INACTIVE/SUSPENDED` bị ẩn khỏi danh sách chọn mới (PV1 cho RC, OS1) nhưng tham chiếu cũ giữ nguyên.

### PV6. Xóa mềm provider

`DELETE /api/v1/transport-providers/{providerId}` — đặt `is_deleted = true`, `deleted_at`, `deleted_by_account_id`. Không xóa tham chiếu lịch sử (UC-41 ALT-02). Provider đang gán cho chặng của route **chưa `COMPLETED/CANCELLED`** → `409 PROVIDER_IN_USE`.

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport provider deleted successfully",
  "value": null
}
```

| HTTP | errorCode         | Message                                                                        |
| ---- | ----------------- | ------------------------------------------------------------------------------ |
| 409  | `PROVIDER_IN_USE` | The provider is assigned to route segments that are not completed or cancelled |

### OS1. Gán / gỡ thuê ngoài cho chặng

UC-42. Chỉ ghi `transport_provider_id` (và `note`) trên `RoutePlanRoute`. DB V7 không có `service_type`/`provider_reference`: số chuyến bay / AWB / mã booking dịch vụ thuê ngoài ghi vào `note`. Chặng thuê ngoài **không** có Driver/Escort/Vehicle: nếu chặng đang có sẽ bị **gỡ** (response trả `clearedPersonnel`/`clearedVehicles`).

`PUT /api/v1/route-plans/{routePlanId}/segments/{routePlanRouteId}/outsourcing`

Chỉ khi RoutePlan `status = DRAFT`; sau `CONFIRMED` không còn sửa chặng (đổi khi đang chạy: UC-48, mục 12; RoutePlan RETURN đã `CONFIRMED` gán provider qua EC3) → `409 ROUTE_LOCKED`. Không đổi status route.

| Field                 | Type    | Bắt buộc                | Mô tả                                                              |
| --------------------- | ------- | ----------------------- | ------------------------------------------------------------------ |
| `lastUpdatedAt`       | string  | Yes                     | `updatedAt` của RoutePlan                                          |
| `outsourced`          | boolean | Yes                     | `true` = thuê ngoài; `false` = chuyển về nội bộ                    |
| `transportProviderId` | uuid    | Khi `outsourced = true` | Provider `ACTIVE`, `supportedModes` chứa `transportMode` của chặng |
| `note`                | string  | No                      | Số chuyến bay / AWB / mã booking dịch vụ thuê ngoài (UC-42 bước 6) |

```json
{
  "lastUpdatedAt": "2026-10-08T08:00:00Z",
  "outsourced": true,
  "transportProviderId": "uuid",
  "note": "Lufthansa Cargo CDG-LHR"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Outsourcing assigned successfully",
  "value": {
    "routePlanId": "uuid",
    "routePlanStatus": "DRAFT",
    "segment": {
      "routePlanRouteId": "uuid",
      "sequenceNo": 2,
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
      "note": "Lufthansa Cargo CDG-LHR"
    },
    "clearedPersonnel": false,
    "clearedVehicles": false,
    "updatedAt": "2026-10-08T09:00:00Z"
  }
}
```

Gỡ về nội bộ: body `{ "lastUpdatedAt": "…", "outsourced": false }` → `isOutsourced: false`, `outsourcing: null`; hệ thống bật lại yêu cầu gán Driver/Escort ở [PS3](#ps3-phân-công-đợt-2-lần-đầu-cả-route).

| HTTP | errorCode                                    | Message                                                               |
| ---- | -------------------------------------------- | --------------------------------------------------------------------- |
| 400  | `PROVIDER_REQUIRED`                          | Please select a valid Transport Provider for this outsourced segment. |
| 404  | `ROUTE_PLAN_NOT_FOUND` / `SEGMENT_NOT_FOUND` | Route Plan / Segment not found                                        |
| 409  | `ROUTE_LOCKED`                               | The route plan can no longer be modified (use emergency change)       |
| 409  | `ROUTE_PLAN_MODIFIED`                        | The route plan was just modified. Please reload the page              |
| 409  | `PROVIDER_INACTIVE`                          | Provider is not ACTIVE                                                |
| 422  | `PROVIDER_MODE_MISMATCH`                     | The provider does not support the transport mode of this segment      |

---

## 8. Vehicle (UC-43 → UC-46)

| #   | API                     | Method & Endpoint                    | Role   |
| --- | ----------------------- | ------------------------------------ | ------ |
| VH1 | Danh sách phương tiện   | `GET /vehicles`                      | RC, LM |
| VH2 | Chi tiết phương tiện    | `GET /vehicles/{vehicleId}`          | RC, LM |
| VH3 | Thêm phương tiện        | `POST /vehicles`                     | RC, LM |
| VH4 | Sửa thông tin           | `PUT /vehicles/{vehicleId}`          | RC, LM |
| VH5 | Đổi trạng thái thủ công | `PATCH /vehicles/{vehicleId}/status` | RC, LM |

**Lỗi dùng chung:**

| HTTP | errorCode                  | Message                                                                                                                     | Dùng ở        |
| ---- | -------------------------- | --------------------------------------------------------------------------------------------------------------------------- | ------------- |
| 404  | `VEHICLE_NOT_FOUND`        | Vehicle not found                                                                                                           | VH2, VH4, VH5 |
| 409  | `LICENSE_PLATE_DUPLICATED` | License plate is already assigned to another vehicle.                                                                       | VH3, VH4      |
| 409  | `VEHICLE_MODIFIED`         | The vehicle was just modified. Please reload the page                                                                       | VH4, VH5      |
| 409  | `VEHICLE_IN_USE`           | The transport mode cannot be changed while the vehicle is assigned to unfinished route segments                             | VH4           |
| 409  | `VEHICLE_STATUS_LOCKED`    | Vehicle is currently assigned/IN_USE on an active trip. Status is managed automatically by the trip execution system. | VH5           |

### VH1. Danh sách phương tiện

`GET /api/v1/vehicles?pageIndex=1&pageSize=20&transportMode=ROAD&status=AVAILABLE&vehicleType=HORSE_TRUCK&minCapacity=4&availableFrom=2026-10-27&availableTo=2026-11-01&transportPlanId={uuid}&search=VEH-ROAD&sortBy=vehicleCode:asc`

Chỉ trả `is_deleted = false`.

| Query                           | Type          | Bắt buộc          | Mô tả                                                                                                                                                                                     |
| ------------------------------- | ------------- | ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `transportMode`                 | string        | No                | `ROAD`, `SEA`, `AIR`                                                                                                                                                                      |
| `status`                        | string        | No                | `VehicleStatus` (`AVAILABLE`, `ASSIGNED`, `IN_USE`, `MAINTENANCE`, `INACTIVE`, `SUSPENDED`, `OUT_OF_SERVICE`)                                                                                                              |
| `vehicleType`                   | string        | No                |                                                                                                                                                                                           |
| `minCapacity`                   | number        | No                | `capacityHorses ≥` giá trị này (route builder truyền số ngựa của Booking)                                                                                                                 |
| `availableFrom` / `availableTo` | string (date) | Cả hai hoặc không | Bật chế độ **sẵn sàng theo lịch**: trả xe `AVAILABLE`, `ASSIGNED` (hoặc `IN_USE` nếu lịch không chồng khoảng ngày), **không chồng lịch** chặng nào của TransportPlan khác trong khoảng này và chưa hết đăng kiểm/bảo hiểm. Khi bật, mỗi item có `isAvailable` |
| `transportPlanId`               | uuid          | No                | Chỉ dùng cùng `availableFrom/To`. Màn lập RoutePlan luôn gửi id TransportPlan đang lập: chặng của plan này **không** bị tính là bận, nên xe đã gán cho chặng 1 vẫn hiện ra để gán cho chặng 2 và cho BACKUP/RETURN. Màn quản lý xe (không thuộc plan nào) không gửi |
| `country`                       | string        | No                | Lọc theo `Vehicle.country` (ISO-2). Màn lập RoutePlan **không gửi mặc định** để RC thấy cả xe ở nước khác (R18); mỗi item luôn trả `country`. Sai định dạng → `400 VALIDATION_ERROR` |
| `search`                        | string        | No                | `vehicleCode`, `licensePlate`, `vehicleName`                                                                                                                                              |
| `sortBy`                        | string        | No                | `vehicleCode`, `capacityHorses`, `updatedAt`, `bestFit` (xe nhỏ nhất còn đủ chỗ trước, xe rảnh trước xe đã gán; dùng cùng `minCapacity`). Mặc định `vehicleCode:asc`                                                                                                                  |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Vehicles retrieved successfully",
  "value": {
    "items": [
      {
        "vehicleId": "uuid",
        "vehicleCode": "VEH-ROAD-005",
        "vehicleName": "Horse Truck 05",
        "transportMode": "ROAD",
        "licensePlate": "29C-99988",
        "vehicleType": "HORSE_TRUCK",
        "manufacturer": "MAN",
        "model": "TGX",
        "capacityHorses": 6,
        "status": "AVAILABLE",
        "registrationNumber": "REG-005",
        "registrationExpiryDate": "2027-10-01",
        "registrationStatus": "VALID",
        "insuranceNumber": "INS-005",
        "insuranceExpiryDate": "2027-10-01",
        "insuranceStatus": "VALID",
        "specialEquipment": "Ventilation, partitions",
        "country": "BE",
        "warnings": [],
        "isAvailable": true,
        "createdAt": "2026-09-10T03:00:00Z",
        "updatedAt": "2026-09-10T03:00:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

Không có xe phù hợp → `200`, `items: []` (FE hiển thị "No available vehicles matching the search criteria.", UC-43 EXC-02).

| HTTP | errorCode                | Message                                                                                |
| ---- | ------------------------ | -------------------------------------------------------------------------------------- |
| 400  | `INVALID_DATE_RANGE`     | `availableTo` must not be earlier than `availableFrom`, and both are required together |
| 400  | `INVALID_SORT_PARAMETER` | The sort parameter is invalid                                                          |

### VH2. Chi tiết phương tiện

`GET /api/v1/vehicles/{vehicleId}`

**`200 OK`** — object [`Vehicle`](#34-vehicle) + `upcomingAssignments` (lịch các chặng đã gán, UC-43 bước 5).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Vehicle retrieved successfully",
  "value": {
    "vehicleId": "uuid",
    "vehicleCode": "VEH-ROAD-005",
    "vehicleName": "Horse Truck 05",
    "transportMode": "ROAD",
    "licensePlate": "29C-99988",
    "vehicleType": "HORSE_TRUCK",
    "manufacturer": "MAN",
    "model": "TGX",
    "capacityHorses": 6,
    "status": "ASSIGNED",
    "registrationNumber": "REG-005",
    "registrationExpiryDate": "2026-10-10",
    "registrationStatus": "EXPIRING_SOON",
    "insuranceNumber": "INS-005",
    "insuranceExpiryDate": "2027-10-01",
    "insuranceStatus": "VALID",
    "specialEquipment": "Ventilation, partitions",
    "country": "BE",
    "warnings": ["REGISTRATION_EXPIRING_SOON"],
    "upcomingAssignments": [
      {
        "routePlanRouteId": "uuid",
        "routePlanId": "uuid",
        "routePlanCode": "RP-20261001-0001",
        "transportPlanId": "uuid",
        "planCode": "TP-20261001-0001",
        "sequenceNo": 1,
        "fromLocationName": "Paris Stable",
        "toLocationName": "Paris CDG Airport",
        "plannedDepartureAt": "2026-10-27T06:00:00Z",
        "plannedArrivalAt": "2026-10-27T08:00:00Z"
      }
    ],
    "createdAt": "2026-09-10T03:00:00Z",
    "updatedAt": "2026-10-06T08:00:00Z"
  }
}
```

`warnings` có thể gồm: `REGISTRATION_EXPIRED`, `REGISTRATION_EXPIRING_SOON`, `INSURANCE_EXPIRED`, `INSURANCE_EXPIRING_SOON` (UC-43 EXC-01).

### VH3. Thêm phương tiện

UC-44.

`POST /api/v1/vehicles`

**Mã xe do BE sinh.** `vehicleCode` **không phải field của request**: FE không nhập, không gửi. BE tự sinh khi tạo (ví dụ `VEH-yyyyMMdd-0001`), duy nhất trên bản chưa xóa, trả trong response `201` và các API đọc. FE chỉ hiển thị, không phụ thuộc vào định dạng. Các mã trong ví dụ chỉ để minh họa.

| Field                    | Type          | Bắt buộc     | Mô tả                             |
| ------------------------ | ------------- | ------------ | --------------------------------- |
| `vehicleName`            | string        | No           | ≤ 200                             |
| `transportMode`          | string        | Yes          | `ROAD`, `SEA`, `AIR`              |
| `licensePlate`           | string        | Có điều kiện | **Bắt buộc khi `ROAD`**; duy nhất |
| `vehicleType`            | string        | No           |                                   |
| `manufacturer` / `model` | string        | No           |                                   |
| `capacityHorses`         | number        | Yes          | Số nguyên **2–9** (BR-BOOKING-02) |
| `registrationNumber`     | string        | No           |                                   |
| `registrationExpiryDate` | string (date) | No           | Nếu có phải **sau hôm nay**       |
| `insuranceNumber`        | string        | No           |                                   |
| `insuranceExpiryDate`    | string (date) | No           | Nếu có phải **sau hôm nay**       |
| `specialEquipment`       | string        | No           |                                   |
| `country`                | string        | No           | Nước xe đang đóng, mã ISO-2 (R18). Sai định dạng → `400 VALIDATION_ERROR` |

Không nhận `status` (luôn `AVAILABLE`), `isDeleted`.

```json
{
  "vehicleName": "Horse Truck 05",
  "transportMode": "ROAD",
  "licensePlate": "29C-99988",
  "vehicleType": "HORSE_TRUCK",
  "manufacturer": "MAN",
  "model": "TGX",
  "capacityHorses": 6,
  "registrationNumber": "REG-005",
  "registrationExpiryDate": "2027-10-01",
  "insuranceNumber": "INS-005",
  "insuranceExpiryDate": "2027-10-01",
  "specialEquipment": "Ventilation, partitions",
  "country": "BE"
}
```

**`201 Created`** — `value` là object `Vehicle` vừa tạo (cùng field như VH1, `status: "AVAILABLE"`, `isAvailable` không có).

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Vehicle VEH-ROAD-005 (29C-99988) created successfully",
  "value": {
    "vehicleId": "uuid",
    "vehicleCode": "VEH-ROAD-005",
    "vehicleName": "Horse Truck 05",
    "transportMode": "ROAD",
    "licensePlate": "29C-99988",
    "vehicleType": "HORSE_TRUCK",
    "manufacturer": "MAN",
    "model": "TGX",
    "capacityHorses": 6,
    "status": "AVAILABLE",
    "registrationNumber": "REG-005",
    "registrationExpiryDate": "2027-10-01",
    "registrationStatus": "VALID",
    "insuranceNumber": "INS-005",
    "insuranceExpiryDate": "2027-10-01",
    "insuranceStatus": "VALID",
    "specialEquipment": "Ventilation, partitions",
    "country": "BE",
    "warnings": [],
    "createdAt": "2026-10-06T08:00:00Z",
    "updatedAt": "2026-10-06T08:00:00Z"
  }
}
```

Lỗi `400 VALIDATION_ERROR` có `errors[]` theo từng field, ví dụ:

```json
{
  "isSuccess": false,
  "code": 400,
  "errorCode": "VALIDATION_ERROR",
  "message": "The input data is invalid",
  "errors": [
    {
      "field": "capacityHorses",
      "message": "Vehicle capacity must be between 2 and 9 racehorses (BR-BOOKING-02)."
    },
    {
      "field": "insuranceExpiryDate",
      "message": "Expiry date must be in the future."
    }
  ],
  "value": null
}
```

### VH4. Sửa thông tin phương tiện

UC-45. Gửi đủ các field cho phép sửa. **Không sửa** `vehicleId`, `vehicleCode` (do BE sinh, request không có), `status` (gửi giá trị khác → `400 VALIDATION_ERROR`; đổi status dùng VH5). Đổi `transportMode` khi xe đang gán cho chặng chưa hoàn thành → `409 VEHICLE_IN_USE`.

`PUT /api/v1/vehicles/{vehicleId}`

| Field                                                                     | Type          | Bắt buộc     | Mô tả                                        |
| ------------------------------------------------------------------------- | ------------- | ------------ | -------------------------------------------- |
| `lastUpdatedAt`                                                           | string        | Yes          |                                              |
| `vehicleName`, `vehicleType`, `manufacturer`, `model`, `specialEquipment` | string        | No           |                                              |
| `country`                                                                 | string        | No           | Mã ISO-2; gửi `null`/rỗng để xóa            |
| `transportMode`                                                           | string        | Yes          |                                              |
| `licensePlate`                                                            | string        | Có điều kiện | Bắt buộc khi `ROAD`; kiểm tra unique nếu đổi |
| `capacityHorses`                                                          | number        | Yes          | 2–9                                          |
| `registrationNumber` / `registrationExpiryDate`                           | string / date | No           | Hạn phải ở tương lai                         |
| `insuranceNumber` / `insuranceExpiryDate`                                 | string / date | No           | Hạn phải ở tương lai                         |

```json
{
  "lastUpdatedAt": "2026-09-10T03:00:00Z",
  "vehicleName": "Horse Truck 05",
  "transportMode": "ROAD",
  "licensePlate": "29C-99988",
  "vehicleType": "HORSE_TRUCK",
  "manufacturer": "MAN",
  "model": "TGX",
  "capacityHorses": 6,
  "registrationNumber": "REG-005-R",
  "registrationExpiryDate": "2027-10-01",
  "insuranceNumber": "INS-005-R",
  "insuranceExpiryDate": "2027-10-01",
  "specialEquipment": "Ventilation, partitions, CCTV",
  "country": "BE"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Vehicle VEH-ROAD-005 (29C-99988) updated successfully",
  "value": {
    "vehicleId": "uuid",
    "registrationStatus": "VALID",
    "insuranceStatus": "VALID",
    "warnings": [],
    "updatedAt": "2026-10-06T09:00:00Z"
  }
}
```

### VH5. Đổi trạng thái thủ công

UC-46.

`PATCH /api/v1/vehicles/{vehicleId}/status`

| Field           | Type   | Bắt buộc | Mô tả                                                                          |
| --------------- | ------ | -------- | ------------------------------------------------------------------------------ |
| `lastUpdatedAt` | string | Yes      |                                                                                |
| `status`        | string | Yes      | Trạng thái đích, **chỉ** `AVAILABLE`, `MAINTENANCE`, `INACTIVE`. Gửi `ASSIGNED`, `IN_USE`, `SUSPENDED`, `OUT_OF_SERVICE` → `400 VALIDATION_ERROR` (`OUT_OF_SERVICE` do hệ thống đặt khi duyệt thay xe, không đổi tay) |
| `reason`        | string | Yes      | Ghi chú / lý do thay đổi (DB V7 không có cột lưu riêng; đưa vào log/thông báo) |

```json
{
  "lastUpdatedAt": "2026-10-06T09:00:00Z",
  "status": "MAINTENANCE",
  "reason": "Scheduled air-conditioning maintenance"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Vehicle status updated successfully",
  "value": {
    "vehicleId": "uuid",
    "previousStatus": "AVAILABLE",
    "status": "MAINTENANCE",
    "updatedAt": "2026-10-06T10:00:00Z"
  }
}
```

Xe sang trạng thái khác `AVAILABLE` tự động bị ẩn khỏi danh sách gợi ý khi lập route/phân công (UC-46 ALT-01). Xe **hiện đang** `ASSIGNED` hoặc `IN_USE` → `409 VEHICLE_STATUS_LOCKED` (khác với trạng thái đích ở trên). Thiếu `reason` → `400 VALIDATION_ERROR`.

---

## 9. Route Plan (UC-33, UC-37 → UC-40)

| #   | API                               | Method & Endpoint                                     | Role                              |
| --- | --------------------------------- | ----------------------------------------------------- | --------------------------------- |
| RP1 | Tạo Route Plan (chính / dự phòng / quay về) | `POST /transport-plans/{transportPlanId}/route-plans` | RC (PRIMARY, BACKUP, RETURN); LM (BACKUP, RETURN) |
| RP2 | Danh sách Route Plan của plan     | `GET /transport-plans/{transportPlanId}/route-plans`  | RC, LM, TS                        |
| RP3 | Chi tiết Route Plan               | `GET /route-plans/{routePlanId}`                      | RC, LM, TS                        |
| RP4 | Sửa Route Plan                    | `PUT /route-plans/{routePlanId}`                      | RC (PRIMARY, BACKUP, RETURN); LM (BACKUP, RETURN) |
| RP5 | Hủy Route Plan                    | `POST /route-plans/{routePlanId}/cancel`              | RC; LM (BACKUP)                   |
| RP6 | Xuất PDF                          | `GET /route-plans/{routePlanId}/export`               | RC, LM                            |

> RP7 (TS xác nhận pháp lý) ở [Mục 10](#10-xác-nhận-pháp-lý-của-ts-uc-33-uc-39). Không còn bước Manager duyệt riêng.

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
| 409  | `ROUTE_LOCKED`                                                 | Transport is currently in transit. Please use Emergency Route Change (UC-48) for in-transit modifications.                                    | RP4       |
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
| `outsourcing`                     | object | No           | Chặng thuê ngoài: `{ transportProviderId, note }` (UC-33 bước 4). Có field này ⇒ chặng thuê ngoài |
| `note`                            | string | No           | Ví dụ "BCP Calais"                                                                                |

> Trạm dừng nghỉ/BCP **không** là mảng riêng: chúng là `Location` nối giữa 2 chặng liên tiếp, thời gian dừng = khoảng cách giữa `plannedArrivalAt` chặng trước và `plannedDepartureAt` chặng sau.

### RP1. Tạo Route Plan (chính / dự phòng)

UC-33 (PRIMARY), UC-37 (BACKUP) và UC-48 (RETURN, R17). `route_type` đặt theo từng chặng (`segments[].routeType`); bỏ trống thì lấy `routeType` của request (R11). `routeType` = `PRIMARY` thì mọi chặng phải `PRIMARY`; `BACKUP` thì phải có ít nhất một chặng `BACKUP` (các chặng còn lại `PRIMARY` hoặc `BACKUP`); `RETURN` thì mọi chặng `RETURN`; vi phạm → `400 VALIDATION_ERROR`.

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

**Backup (UC-37).** Ví dụ request thay toàn tuyến (qua Dunkirk):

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

Response `201` cùng cấu trúc, `routeType: "BACKUP"`, `status: "DRAFT"`, `branchSequenceNo` và `branchLocation` (điểm rẽ). Với BACKUP hỗn hợp, `segments[]` gồm các chặng `PRIMARY` giữ nguyên từ lộ trình chính và các chặng `BACKUP` ở đoạn thay thế. Khi `SUBMIT_FOR_LEGAL_REVIEW` hệ thống notify TS (UC-37 bước 7, AC-002).

**Return (UC-48 EXC-01, R17).** Cùng cấu trúc request với `"routeType": "RETURN"` và `"action": "SAVE_DRAFT"`; `routeNote` là lý do (có thể gửi thêm `incidentReportId`). Response `201` cùng cấu trúc, `routeType: "RETURN"`, `status: "DRAFT"`. Đây chính là yêu cầu gửi LM; LM duyệt ở [EC2](#12-thay-đổi-lộ-trình-khẩn-cấp-uc-48).

### RP2. Danh sách Route Plan của Transport Plan

UC-38 (chuyển tab tuyến chính / dự phòng), UC-37 (danh sách dự phòng, SCR-F3-013).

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

Chưa có route nào → `200`, `items: []` (FE hiển thị "This booking does not have a Route Plan created yet. Please create a Route Plan first.", UC-38 EXC-01).

### RP3. Chi tiết Route Plan

UC-38. Dữ liệu cho bản đồ + timeline (SCR-F3-009, SCR-F3-032).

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

UC-39 (PRIMARY), UC-37 (BACKUP) và RETURN (sau khi LM duyệt ở EC2). Ghi đè toàn bộ `segments` (thêm/sửa/xóa chặng). Chỉ khi `status = DRAFT` (kể cả sau khi TS báo không khả thi). `CONFIRMED` trở đi → `409 ROUTE_LOCKED` (đổi lộ trình khi đang chạy dùng UC-48). Chặng cũ bị xóa trong lần sửa được ghi audit (AC-002 UC-33). RoutePlan `RETURN` chỉ gửi thẩm định (`SUBMIT_FOR_LEGAL_REVIEW`) được sau khi LM duyệt ở EC2 (đã có hồ sơ `EXTRA` ở `DRAFT`); trước đó → `409 RETURN_NOT_APPROVED`. `segments[].routeType` như RP1 (bỏ trống thì giữ loại hiện có của chặng cùng `sequenceNo`).

`PUT /api/v1/route-plans/{routePlanId}`

| Field           | Type   | Bắt buộc | Mô tả                                                                                    |
| --------------- | ------ | -------- | ---------------------------------------------------------------------------------------- |
| `lastUpdatedAt` | string | Yes      | Optimistic locking (UC-39 Non-Functional)                                                |
| `updateReason`  | string | Yes      | Lý do cập nhật lộ trình (UC-39 bước 4); đưa vào thông báo cho TS, không có cột lưu riêng |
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

> Response thu gọn để FE cập nhật nhanh; cần dữ liệu đầy đủ thì gọi lại RP3. Khi `SUBMIT_FOR_LEGAL_REVIEW` hệ thống notify TS (UC-39 bước 6).

### RP5. Hủy Route Plan

UC-40 (PRIMARY, RC) và UC-37 (BACKUP, soft-cancel). Chỉ khi `DRAFT`; RoutePlan `RETURN` đã được LM duyệt ở EC2 (CDos đã mở lại) không hủy được → `409 RETURN_ALREADY_APPROVED`; `CONFIRMED` trở đi → `409 INVALID_ROUTE_PLAN_STATUS` (message "Cannot cancel a Confirmed Route Plan. Please contact Logistics Manager if a route change is required."). Giải phóng xe đã giữ chỗ. Không đổi trạng thái Booking hay TransportPlan.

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

UC-38 ALT-01 (SCR-F3-033).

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

## 10. Xác nhận pháp lý của TS (UC-33, UC-39)

| #   | API                           | Method & Endpoint                              | Role                |
| --- | ----------------------------- | ---------------------------------------------- | ------------------- |
| RP7 | TS xác nhận / từ chối pháp lý | `POST /route-plans/{routePlanId}/legal-review` | TS (được phân công) |
| RP8 | Đổi xe của Route Plan | `PATCH /route-plans/{routePlanId}/vehicles` | RC |

> Đã **bỏ** bước Manager duyệt/từ chối. Theo UC-33/36 và ERD V7, việc TS xác nhận khả thi chính là `CONFIRMED`, và `CONFIRMED` mở upload cho Customer + phân công đợt 2 . Kết quả thẩm định **không có bảng riêng** (C07): lưu ở audit và `ComplianceDossier`.

**Lỗi dùng chung:**

| HTTP | errorCode                   | Message                                                                                        |
| ---- | --------------------------- | ---------------------------------------------------------------------------------------------- |
| 404  | `ROUTE_PLAN_NOT_FOUND`      | Route Plan not found                                                                           |
| 409  | `INVALID_ROUTE_PLAN_STATUS` | This action cannot be performed while the route plan is in {status} status                     |
| 409  | `ROUTE_PLAN_MODIFIED`       | The route plan was just modified. Please reload the page                                       |
| 409  | `DOSSIER_NOT_INITIALIZED`   | Apply a Dossier Template (create the ComplianceDossier) before confirming the route plan (RP7) |
| 409  | `ROUTE_PLAN_NOT_SUBMITTED`  | The route plan has not been submitted for legal review                                         |

### RP7. TS xác nhận / từ chối tính khả thi pháp lý

UC-33 bước 7 và ALT-01; UC-39 bước 7. Chỉ khi `DRAFT`. Atomic (R14). Áp dụng cho RoutePlan PRIMARY, BACKUP và RETURN (nhánh RETURN ở cuối mục).

**Điều kiện đã gửi review (05/11/2026):** PRIMARY và BACKUP phải đã được gửi thì TS mới thẩm định được (`legalReviewRequested = true`; `legalReviewRequestedAt` là thời điểm gửi; `submittedForReviewAt` vẫn trả cùng giá trị để tương thích). Gửi bằng `action = SUBMIT_FOR_LEGAL_REVIEW` ở RP1/RP4 (cả hai đều báo và gửi email cho TS). Lưu nháp lại (`SAVE_DRAFT` ở RP4) **giữ nguyên** dấu đã gửi. Dấu chỉ bị xóa khi TS trả kết quả ở RP7: `isFeasible = true` (plan chuyển `CONFIRMED`, các BACKUP được tự xác nhận cũng về `legalReviewRequested = false`) hoặc `isFeasible = false` (plan vẫn `DRAFT`, RC sửa rồi gửi lại). Chưa gửi mà gọi RP7 thì `409 ROUTE_PLAN_NOT_SUBMITTED`. Đổi outsourcing (`PUT /route-plans/{routePlanId}/segments/{routePlanRouteId}/outsourcing`) không gửi review và không đổi dấu; response trả đúng giá trị hiện tại. `RETURN` đi theo luồng LM duyệt (EC2): RP1 chỉ `SAVE_DRAFT`, sau khi LM duyệt RC gửi bằng RP4, và RP7 không bắt `legalReviewRequested` cho RETURN. Hai field `legalReviewRequested` (boolean) và `legalReviewRequestedAt` (UTC hoặc `null`) có trong mọi response chứa Route Plan: RP1, RP2, RP3, RP4, RP7, đổi outsourcing, và Route Plan lồng trong Transport Plan và booking đã duyệt. Plan `DRAFT` có từ trước ngày 04/11/2026 được coi là chưa gửi.

`POST /api/v1/route-plans/{routePlanId}/legal-review`

| Field             | Type     | Bắt buộc                 | Mô tả                                                     |
| ----------------- | -------- | ------------------------ | --------------------------------------------------------- |
| `lastUpdatedAt`   | string   | Yes                      |                                                           |
| `isFeasible`      | boolean  | Yes                      | `true` = "xin được hết"                                   |
| `note`            | string   | Khi `isFeasible = false` | Lý do cụ thể (quốc gia/cửa khẩu không xin được giấy phép) |
| `blockedSegments` | number[] | No                       | `sequenceNo` các chặng có vấn đề                          |

```json
{
  "lastUpdatedAt": "2026-10-08T12:00:00Z",
  "isFeasible": true,
  "note": "All required permits are obtainable"
}
```

```json
{
  "lastUpdatedAt": "2026-10-08T12:00:00Z",
  "isFeasible": false,
  "note": "Calais BCP cannot be permitted due to local disease restriction",
  "blockedSegments": [1]
}
```

**`isFeasible = true`** — trong cùng transaction, theo loại RoutePlan: **PRIMARY:** `ComplianceDossier` `MAIN` `DRAFT → IN_PREPARATION` (**CDos phải tồn tại ở `DRAFT`**, chưa có → `409 DOSSIER_NOT_INITIALIZED`: TS cần Apply Template trước), RoutePlan `DRAFT → CONFIRMED`, **mọi RoutePlan `BACKUP` đang `DRAFT` của cùng TransportPlan cũng `DRAFT → CONFIRMED`** (không đụng CDos, không thẩm định riêng), mở upload cho Customer, mở phân công đợt 2 (PS3), gán xe `ASSIGNED` (R10), ghi `AuditDossier`, notify Customer ("Lộ trình di chuyển đã được xác nhận. Vui lòng tải lên các giấy tờ pháp lý theo yêu cầu."), RC và LM. **BACKUP** (gọi trực tiếp, khi BACKUP được lập sau lúc PRIMARY đã `CONFIRMED`): chỉ `DRAFT → CONFIRMED`, không đổi CDos, không mở upload, không mở phân công đợt 2. Response thêm `complianceDossier` (`{ complianceDossierId, dossierCode, dossierType, status }`; `null` với BACKUP) và `confirmedBackupRoutePlanIds` (mảng, luôn `[]` với BACKUP và RETURN).

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Route plan confirmed successfully",
  "value": {
    "routePlanId": "uuid",
    "status": "CONFIRMED",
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
    "complianceDossier": {
      "complianceDossierId": "uuid",
      "dossierCode": "CD-20261005-7731",
      "dossierType": "MAIN",
      "status": "IN_PREPARATION"
    },
    "confirmedBackupRoutePlanIds": ["uuid"],
    "customerUploadEnabled": true,
    "personnelAssignmentPhase2Enabled": true,
    "updatedAt": "2026-10-09T08:00:00Z"
  }
}
```

**`isFeasible = false`** — route **giữ `DRAFT`**, ghi `AuditDossier`, notify RC kèm `note` để chỉnh lộ trình (RP4). Response `status: "DRAFT"`, `legalReview.isFeasible: false`, `customerUploadEnabled: false`, `personnelAssignmentPhase2Enabled: false`.

| HTTP | errorCode          | Message                                      |
| ---- | ------------------ | -------------------------------------------- |
| 400  | `VALIDATION_ERROR` | `note` là bắt buộc khi `isFeasible = false`  |
| 403  | `FORBIDDEN`        | Chỉ TS được phân công vào Transport Plan này |
| 409  | `RETURN_NOT_APPROVED` | RoutePlan RETURN chưa được LM duyệt (chưa có hồ sơ `EXTRA`, EC2) |

**Nhánh RETURN (R17, mục 12.2 bước 4).** Chỉ khi LM đã duyệt ở EC2 (có hồ sơ `EXTRA` ở `DRAFT`), nếu không → `409 RETURN_NOT_APPROVED`. `isFeasible = true`: cùng transaction `EXTRA` `DRAFT → IN_PREPARATION` (**dừng ở đây**, không tự chạy tiếp: `EXTRA` đi đủ vòng đời), RoutePlan `DRAFT → CONFIRMED`. **Mở** upload cho Customer cho hồ sơ `EXTRA` (`customerUploadEnabled: true`) và thông báo Customer; **không** mở phân công đợt 2 (`personnelAssignmentPhase2Enabled: false`, Driver/Escort giữ nguyên). Thông báo LM (để gán xe/provider; kích hoạt bằng EC3 khi `EXTRA` đã `APPROVED`) và RC. `isFeasible = false` như trên: route giữ `DRAFT`, notify RC.

---

## 11. Phân công nhân sự (UC-36)

> **Lưu ý kế hoạch bị hủy (U-12):** Khi `TransportPlan` hoặc `RoutePlan` ở trạng thái `CANCELLED` (do LM hủy booking đã duyệt B12), toàn bộ thao tác phân công (PS1, PS3) và đổi nhân sự (PS4, PS5) đều bị vô hiệu/khóa. Dữ liệu `EmployeeTransportPlan` được giữ lại làm lịch sử.



Phân công 2 đợt. Quy tắc dưới đây dựa trên UC-34/36, `EmployeeTransportPlan` và `RoutePlanRoute` của DB V7. **Phân công lần đầu dùng `POST`, đổi người dùng `PUT`** (đổi bắt buộc `reason`).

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
| Khi nào phân công đợt 1 | Sau khi khách đã đồng ý/cọc: `TransportPlan.status = APPROVED` (UC-36 precondition). Chưa đạt → `422 DEPOSIT_REQUIRED`. LM chọn 1 TS + 1 RC. Đợt 1 không phải lúc tạo TransportPlan (TP1 không còn nhận TS/RC).                                                                                                                                              |
| Ai thấy gì sau đợt 1    | TS và RC được thông báo và thấy booking/plan trong AB1/AB2 (UC-32); trước khi được phân công họ không thấy.                                                                                                                                                                                                                                                  |
| Kích hoạt đợt 2         | **Tự động, không có API riêng**: khi RoutePlan PRIMARY `CONFIRMED` (TS thẩm định RP7, CDos `IN_PREPARATION`) thì `phase2.enabled = true` trong PS2.                                                                                                                                                                                                          |
| Đổi đợt 1               | Được, **chỉ khi chưa mở đợt 2** (`phase2.enabled = false`). Đã mở đợt 2 → `409 PHASE1_LOCKED` (khóa đợt 1). |
| Đổi đợt 2               | Được trước khi khởi hành, **theo từng chặng** (PS4), bắt buộc `reason` (UC-36 ALT-01). Chặng đã `IN_PROGRESS/COMPLETED` → `409 SEGMENT_LOCKED`; plan đã `IN_PROGRESS/COMPLETED/CANCELLED` → `409 PLAN_LOCKED`.                                                                                                                                               |
| Trùng lịch              | Đợt 2 (PS3/PS4): `409 SCHEDULE_CONFLICT` **chỉ khi** Driver/Escort đã có chặng thuộc **TransportPlan khác** (booking khác) mà RoutePlan `CONFIRMED`/`ACTIVE` và khoảng thời gian **giao nhau thật sự** (`other.planned_departure_at < new.planned_arrival_at` và `other.planned_arrival_at > new.planned_departure_at`; chạm đầu mút, ví dụ chặng này đến đúng lúc chặng kia đi, không tính; UC-36 EXC-02 nêu Driver, áp dụng cả Escort). Chặng thuộc **cùng TransportPlan** (mọi RoutePlan: PRIMARY, BACKUP, RETURN) **không bao giờ** tính là trùng: cùng một Driver/Escort được gán cho nhiều chặng, kể cả toàn bộ chặng nội bộ của một TransportPlan; các chặng trong một RoutePlan tuần tự nhau nên tự không giao nhau (R5). Đợt 1 (TS/RC): không kiểm tra lịch; PS6 trả mọi nhân viên đang hoạt động đúng role. PS6 đã lọc sẵn Driver/Escort rảnh, lúc lưu BE kiểm tra lại. |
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

UC-36: dropdown chọn nhân sự theo role. BE đã **lọc sẵn**, FE chỉ hiển thị danh sách trả về, không có màn hình quản lý lịch nhân sự. Flow 1 A12 (`GET /employees`) chỉ phục vụ quản lý tài khoản nên không dùng cho dropdown phân công.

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

UC-36 luồng đợt 1. LM mở Transport Plan Detail → tab Personnel → Phân công đợt 1. Chỉ khi `TransportPlan.status = APPROVED`; chưa có phân công đợt 1 (đã có → `409 PHASE1_ALREADY_ASSIGNED`). Ghi 2 dòng `EmployeeTransportPlan` (`responsibility` = `TRANSPORT_SPECIALIST` / `FLEET_ROUTE_COORDINATOR`, `is_primary = true`) và notify TS, RC.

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

Dùng cho tab Personnel của Transport Plan Detail và màn hình phân công nhân sự (2 tab đợt 1 / đợt 2). Driver và Escort cũng xem được để biết mình được giao chặng nào (UC-36 bước 9); **chỉ xem Transport Plan mình được phân công**, ngoài phạm vi trả `403 FORBIDDEN`.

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
- `phase2.enabled = false` (và `routePlanId = null`, `segments = []`) khi RoutePlan PRIMARY chưa `CONFIRMED`: FE khóa giao diện chọn Driver/Escort (UC-36 AC-001).

### PS3. Phân công đợt 2 lần đầu (cả route)

UC-36 luồng đợt 2 ("Xác nhận & Giao nhiệm vụ Chuyến đi"). Atomic: kiểm tra từng chặng, ghi `driver_employee_id`/`escort_employee_id`, ghi `EmployeeTransportPlan` (`responsibility` = `DRIVER` / `ESCORT`), thông báo Driver/Escort.

`POST /api/v1/route-plans/{routePlanId}/personnel`

Điều kiện: RoutePlan PRIMARY `status = CONFIRMED` (chưa → `422 ROUTE_NOT_CONFIRMED`). Mỗi chặng **nội bộ** phải gửi `driverEmployeeId` **và** `escortEmployeeId`; chặng thuê ngoài **không** gửi (UC-36 AC-002). Chặng đã có người → `409 SEGMENT_ALREADY_ASSIGNED` (đổi dùng PS4). Cùng một Driver/Escort được phép gán cho nhiều chặng trong request (và cho chặng của RoutePlan khác cùng TransportPlan); `SCHEDULE_CONFLICT` chỉ khi trùng với TransportPlan khác (mục 11.0).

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

UC-36 ALT-01 ("Thay đổi / Điều động nhân sự bổ sung"). Dùng cho Driver/Escort ốm/bận trước khi khởi hành; hoạt động cả khi route đã `CONFIRMED`. Chặng phải đã có phân công (PS3). Không sửa khi chặng đã `IN_PROGRESS/COMPLETED` (`409 SEGMENT_LOCKED`). Kiểm tra `SCHEDULE_CONFLICT` cho người mới (chỉ tính chặng của TransportPlan khác, mục 11.0); người mới đã phụ trách chặng khác của chính plan này thì hợp lệ; notify người mới và người cũ.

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

## 12. Thay đổi lộ trình khẩn cấp (UC-48)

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

### 12.2. RETURN (quay đầu khẩn cấp, UC-48 EXC-01)

RETURN xảy ra giữa đường nên không thể chuẩn bị sẵn. Hồ sơ `MAIN` lúc này đã `APPROVED` nên bị khóa (Flow 2, UC-19) và không bao giờ quay về `DRAFT` (BR-048); luồng dưới đây tạo hồ sơ `EXTRA` riêng.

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
5. **Không có ngoại lệ mở lại `MAIN`:** CDos không bao giờ quay về `DRAFT` (BR-048). TS không thao tác trên `MAIN` khi có Return vì `MAIN` đang `APPROVED` đã bị khóa theo luật UC-19; EC2 chỉ tạo `EXTRA` mới.
6. **Xe của RETURN:** thường là chính xe đang chở ngựa (`IN_USE`) và lịch chồng với các chặng chưa đi của primary. R9 (RP1) và kiểm trùng lịch của EC1–EC3 (`409 SCHEDULE_CONFLICT`) bỏ qua hai trường hợp này khi xe đã gán cho PRIMARY của cùng Transport; chặng cùng TransportPlan không bao giờ tính trùng.

---

## 13. Chuyển lộ trình & Chi phí khẩn cấp khi có sự cố (UC-58, UC-59, UC-61-a)

UC-58 dùng lại bộ API chuyển lộ trình của Flow 3 (mục 12). Bảng dưới liệt kê **bước nào dùng API nào**; Flow 3 thêm 3 API (RT1–RT3).

> **Chặng "đã đi" / "chưa đi" (RETURN, `superseded_at`):** theo `actual_departure_at`, xem mục C8 ở đầu file. Chặng đã tới điểm cuối nhưng biên bản chưa ký thì chưa có giờ đến nên vẫn tính là đã đi.
>
> **Phụ thuộc Flow 3 (mục A, B1–B5 ở đầu file):** EC2/EC3 chỉ kích hoạt được BACKUP/RETURN khi Flow 3 đã sửa kiểm tra xung đột lịch (B1–B5) và EC1/EC2 nhận `incidentReportId` (D1, D2). Chưa sửa thì UC-58 gặp `409 SCHEDULE_CONFLICT` giả. "Chặng hiện tại" trong RT1 theo quy tắc M9 của Flow 4 (mục C).

| Bước UC-58                                                      | API                                                                                           | Ghi chú                                                                             |
| --------------------------------------------------------------- | --------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| 1. RC xem sự cố + vị trí xe + chặng còn lại                     | IN8, **RT1**, Flow 4 GP1 (vị trí xe), OT4 (chặng)                                             |                                                                                     |
| 2–3. Chọn BACKUP, kiểm giờ lái (BR-033), trạm nghỉ 24h (BR-034) | **RT1** (`checks[]`)                                                                          | Kết quả kiểm từ Flow 3 (R5–R8 khi tạo BACKUP), RT1 chỉ trả lại, không tính theo GPS |
| 4. RC trình LM                                                  | Flow 3 **EC1**                                                  | Không đổi trạng thái RoutePlan                                            |
| 5–6. LM duyệt, kích hoạt                                        | Flow 3 **EC2** (BACKUP), cuối cùng `ACTIVE`; chặng primary chưa đi gán `superseded_at`        | LM tự duyệt không qua EC1: ALT-03                                                   |
| ALT-01.2 RC báo PRIMARY + BACKUP không khả thi                  | **RT2**                                                                                       |                                                                                     |
| ALT-01.5 LM quyết định tạm dừng chờ                             | **RT3**                                                                                       |                                                                                     |
| ALT-01.6 → ALT-02 LM quyết định quay đầu                        | Flow 3 **RP1** (RETURN) → **EC2** → **RP7** → **EC3** → **EC4**                               | `EXTRA` phải `APPROVED` trước khi kích hoạt                                |
| EXC-01 không có xe thay                                         | Flow 3 **OS1** (thuê ngoài, UC-42) hoặc CO1 danh mục `EMERGENCY_STABLE`/`REPLACEMENT_VEHICLE` |                                                                                     |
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

UC-58 bước 1–3. Gộp một lần gọi cho màn **Xử lý Lộ trình Khẩn cấp**: sự cố, chặng hiện tại (có `actual_departure_at`, chưa có `actual_arrival_at`; mục C8) và chặng còn lại (chưa có `actual_departure_at`), các phương án BACKUP/RETURN của TransportPlan kèm kết quả kiểm tra, hồ sơ pháp lý, hold. Không ghi DB. Vị trí xe tức thời lấy từ Flow 4 GP1 (`truck`) để vẽ bản đồ.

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
            "message": "Longest continuous driving is 6h 30m (limit 8h)"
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

- `backupPlans`: mọi RoutePlan `BACKUP` chưa hủy của TransportPlan. `isAvailable = true` khi `status = CONFIRMED` (hoặc `ACTIVE` đang áp dụng), `false` kèm `unavailableReason` (`NOT_CONFIRMED`, `ALREADY_ACTIVE`, `SEGMENT_LOCKED`…). `etaDelayMinutes` = `plannedArrivalAt` mới − `plannedArrivalAt` của PRIMARY (có thể âm). `checks[]` là kết quả kiểm tra tĩnh của chính plan (BR-033 giờ lái liên tục ≤ 8h, nghỉ ≥ 45 phút; BR-034 trạm 24h khi hành trình > 24h), **không** tính theo vị trí GPS.
- `returnPlan`: RoutePlan `RETURN` chưa hủy của TransportPlan (cùng shape `backupPlans[]` trừ `branch*`), `null` nếu chưa có. Dùng để FE biết đã tạo RETURN qua RP1 chưa và trạng thái EC2/RP7/EC3.
- `complianceDossiers`: để LM thấy `MAIN` giữ `APPROVED`, `EXTRA` (nếu có) ở trạng thái nào (BR-048, EXC-02). Thiếu hồ sơ `EXTRA` mà chọn RETURN thì FE hiển thị cảnh báo tái nhập qua biên giới (UC-58 EXC-02).
- `availableActions`: `REQUEST_BACKUP` (EC1; RC, có ≥ 1 backup khả dụng), `APPROVE_BACKUP` (EC2; LM), `ESCALATE_REROUTE` (RT2; RC), `HOLD_ROUTE` (RT3; LM), `CREATE_RETURN` (RP1; RC hoặc LM, chưa có RETURN), `ACTIVATE_RETURN` (EC3; LM, `EXTRA` `APPROVED`). Mỗi lần có một trong các việc trên thì tên xuất hiện đúng role.

### RT2. RC báo PRIMARY và BACKUP đều không khả thi

UC-58 ALT-01 bước 2–3. Chỉ gửi thông báo cho LM và chuyển quyền quyết định sang LM; **không** đổi RoutePlan. Cùng transaction: `REPORTED → PENDING`, `Notification` `ROUTE` `URGENT` cho mọi LM `is_active`.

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

UC-58 ALT-01 bước 5. LM chỉ đạo xe vào bãi an toàn gần nhất, đặt thời gian chờ tối đa. Cùng transaction: `REPORTED → PENDING` (nếu cần), ghi hold, thông báo Driver + Escort của chặng hiện tại (kèm `monitorIntervalMinutes` để Escort đo sinh hiệu theo Flow 4 HL1) và RC. **Không** đổi Transport (R16). Khi hết giờ, job `HOLD_EXPIRED` gửi LM + RC `URGENT`.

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

### 13.1. Chi phí khẩn cấp (UC-59, UC-61-a)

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

UC-59 Main Flow bước 2–6, ALT-01. FE mở form từ Chi tiết sự cố (IN8) hoặc màn Xử lý lộ trình (RT1). Một transaction: sinh `requestCode`, tạo `EmergencyCostRequest` (`status = PENDING`, `currency = 'VND'`, `requested_at = now()`), `REPORTED → PENDING` nếu người tạo là RC, ghi `Notification` cho mọi LM (bảng Thông báo).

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

UC-59 ALT-02. Người đề xuất tự khắc phục được sự cố hoặc có bảo hiểm trả trực tiếp. Chỉ khi `PENDING` (R12).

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

UC-61-a Main Flow bước 4–7, ALT-01, ALT-02. Một transaction (R8): tạo `CostApprovalDecision` (`employee_id` = LM, `decided_at = now()`), cập nhật `EmergencyCostRequest` (`status`, `approved_amount`, `updated_at`), `REPORTED → PENDING`, ghi `Notification` cho người đề xuất. Số `approvedAmount` được dùng khi đóng sự cố ở Flow 4 (UC-60) và khi lập hóa đơn ở Flow 1 (UC-67); Flow 3 không có số thực chi.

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

## 14. Mapping UC → API

| UC    | API                                            |
| ----- | ---------------------------------------------- |
| UC-32 | AB1, AB2                                       |
| UC-33 | LOC1, ROT1, VH1, PV1, RP1, RP4, RP7 |
| UC-34 | TP1                                            |
| UC-35 | TP3, TP4                                       |
| UC-36 | PS6, PS1, PS5 (đợt 1), PS2, PS3, PS4 (đợt 2)   |
| UC-37 | RP1, RP2, RP3, RP4, RP5 (`routeType = BACKUP`) |
| UC-38 | RP2, RP3, RP6                                  |
| UC-39 | RP4                                            |
| UC-40 | RP5                                            |
| UC-41 | PV1 → PV6                                      |
| UC-42 | OS1 (+ `outsourcing` trong RP1/RP4)            |
| UC-43 | VH1, VH2                                       |
| UC-44 | VH3                                            |
| UC-45 | VH4                                            |
| UC-46 | VH5                                            |
| UC-47 | Đã bỏ: hiệu ứng nằm ở RP7 (UC-33)              |
| UC-48 | RP1 (`routeType = RETURN`), RP4, RP7, RP8, EC1, EC2, EC3, EC4 |
| UC-58 | RT1, RT2, RT3 (+ EC1–EC4, RP1, RP7) |
| UC-59 | CO1, CO2, CO3, CO4 |
| UC-61-a | CO2, CO3, CO5 |
| UC-61-b | RP8 |

**Tổng endpoint:** 10 Location/Route master (LOC1–5, ROT1–5) + 2 booking + 4 TransportPlan + 6 personnel + 6 provider + 1 outsourcing + 5 vehicle + 8 route plan + 4 đổi lộ trình khẩn cấp (EC1–EC4) = **46 endpoint**.
