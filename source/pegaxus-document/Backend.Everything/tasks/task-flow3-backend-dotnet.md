# Phân chia task Backend .NET — Flow 3

## 1. Mục tiêu

Chia việc cho Huy và Bảo theo luồng nghiệp vụ liên tiếp của Flow 3, từ booking đã được duyệt đến khi chuyến đang vận chuyển và phát sinh thay đổi khẩn cấp.

Nguồn chuẩn:

- `api-contract/flow3.md`
- `use-case/use-case-details/flow3/UC-32...UC-48`
- `dbdiagram/racehorse_transport_physical_erd_final_v7.dbml`
- `business/business-rules.md`
- `business/Role_Permission_Matrix_And_RACI.md`

## 2. Luồng nghiệp vụ tổng thể

```text
Booking APPROVED + Transport được tạo
    ↓
TransportPlan DRAFT
    ↓
Customer approval/deposit ngoài Flow 3 → TransportPlan APPROVED
    ↓
Phase-1 assignment (TS + RC)
    ↓
Provider/Vehicle master và lựa chọn nguồn lực
    ↓
Nhiều RoutePlan thuộc một TransportPlan
    ├── RoutePlan loại PRIMARY
    ├── RoutePlan loại BACKUP
    └── RoutePlan loại RETURN
        └── mỗi RoutePlan có nhiều RoutePlanRoute theo sequence
    ↓
TS legal review / ComplianceDossier
    ↓
RoutePlan CONFIRMED (nếu khả thi)
    ↓
Phase-2 Driver/Escort assignment
    ↓
Transport đang IN_PROGRESS
    ↓
Emergency route change nếu cần
```

Quy ước quan trọng: `TransportPlan` là kế hoạch tổng quát và có thể gắn nhiều `RoutePlan`. DB v7 đã cho phép nhiều RoutePlan trên một TransportPlan. `RouteType` chỉ lưu ở `RoutePlanRoute.route_type` và được suy ra ở API thành `PRIMARY`, `BACKUP` hoặc `RETURN`; `RoutePlan` không có cột `routeType` riêng.

## 3. Nguyên tắc chung cho cả hai bạn

- Base URL `/api/v1`, JSON camelCase, ID `uuid` theo API contract, timestamp ISO 8601 UTC.
- Response dùng envelope của contract; danh sách rỗng trả `200` với `items: []`.
- PUT/PATCH nhận `lastUpdatedAt`; conflict trả `409 *_MODIFIED`.
- Server tự sinh code, tính các field dẫn xuất như ETA, availability và `depositStatus`; Flow 3 không có API quotation/deposit.
- Tất cả endpoint phải có authentication, role policy, validation và structured logging. Chỉ ghi audit/outbox ở nơi DB/contract đã định nghĩa; notification phải queue trong transaction và flush sau commit.
- Mỗi task phải có unit test, integration test và contract test tương ứng.
- Các thao tác tạo/sửa route, assignment, legal confirmation và emergency change phải transaction atomic.

## 4. Phân chia trách nhiệm

| Người | Phần chính | UC chính |
|---|---|---|
| **Huy** | Booking, TransportPlan, RoutePlan lifecycle và legal confirmation flow | UC-32, UC-33, UC-34, UC-35, UC-37, UC-38, UC-39, UC-40, UC-47 |
| **Bảo** | Provider, vehicle, outsourcing, personnel assignment và emergency route change | UC-41, UC-42, UC-43, UC-44, UC-45, UC-46, UC-36, UC-48 |
| **Cùng review** | Shared contract, migration, authorization, transaction, notification/outbox, integration/UAT | Toàn bộ Flow 3 |

Huy xây dựng luồng điều phối chính. Bảo cung cấp nguồn lực để Huy sử dụng trong RoutePlan; sau khi TS xác nhận RoutePlan `CONFIRMED`, Bảo hoàn tất personnel phase 2 và xử lý thay đổi khi đang vận chuyển.

## 5. Task của Huy — luồng booking đến RoutePlan được xác nhận

### HUY-01 — Xem approved booking

- **UC:** UC-32.
- **API contract:**
  - `GET /api/v1/bookings/approved`
  - `GET /api/v1/bookings/approved/{bookingId}`
- **Mục đích:** Cho RC/LM lấy đúng các booking đã `APPROVED` để bắt đầu lập kế hoạch.
- **Công việc:**
  - Read model gồm customer, horse, origin/destination, requested dates, transport scope.
  - Filter theo contract: `search`, `isInternational`, `transportPlanStatus`, `routePlanStatus`, `departureFrom`, `departureTo`.
  - Pagination và sorting theo contract.
  - Chỉ trả dữ liệu đúng scope của RC/LM; không dùng endpoint cũ `/bookings?status=APPROVED`.
- **Hoàn thành khi:** UC-32 AC-001/AC-002, empty list, filter, pagination và forbidden test pass.

### HUY-02 — Tạo TransportPlan và assignment phase 1

- **UC:** UC-34, một phần UC-36.
- **API contract:**
  - `POST /api/v1/bookings/{bookingId}/transport-plans`
  - `POST /api/v1/transport-plans/{transportPlanId}/assignments/phase-1`
  - `PUT /api/v1/transport-plans/{transportPlanId}/assignments/phase-1`
  - `GET /api/v1/transport-plans/{transportPlanId}/assignments`
- **Mục đích:** Sau khi chọn approved booking, tạo kế hoạch tổng quát và phân công TS + RC phụ trách.
- **Công việc:**
  - Resolve `Booking → Transport → TransportPlan`.
  - Kiểm booking `APPROVED`, đã có `Transport`, không trùng TransportPlan chưa hủy.
  - Tạo `TransportPlan` với code server-generated.
  - Upsert đúng một TS và một RC vào `EmployeeTransportPlan`.
  - Phase 1 chỉ được phân công khi `TransportPlan.status = APPROVED`; lần đầu dùng PS1, thay người dùng PS5.
  - Transaction atomic cho dữ liệu plan/assignment và notification queue; không thêm quotation/deposit vào Flow 3.
- **Phụ thuộc:** HUY-01 và employee/role data của Bảo hoặc shared seed.
- **Hoàn thành khi:** UC-34 AC-001/AC-002 và UC-36 AC-001 pass; retry phase 1 đúng cặp phải idempotent.

### HUY-03 — CRUD và chỉnh sửa TransportPlan

- **UC:** UC-34, UC-35.
- **API contract:**
  - `GET /api/v1/transport-plans`
  - `GET /api/v1/transport-plans/{transportPlanId}`
  - `PUT /api/v1/transport-plans/{transportPlanId}`
- **Mục đích:** Tạo, xem danh sách, xem chi tiết và cập nhật TransportPlan theo contract; quotation/deposit thuộc luồng khác.
- **Công việc:**
  - CRUD/query TransportPlan theo quyền LM/RC/TS.
  - Tạo/sửa plan chỉ theo field có trong TP1/TP4; code server-generated.
  - Chặn sửa khi plan đang `IN_PROGRESS`, `COMPLETED` hoặc `CANCELLED`.
  - Dùng optimistic concurrency; thay đổi plan queue notification cho TS/RC/Customer theo contract.
  - Không tự chuyển `TransportPlan` sang `APPROVED`; trạng thái này đến từ luồng ngoài Flow 3.
- **Hoàn thành khi:** UC-34/UC-35 AC tương ứng, plan lock và modified conflict pass.

### HUY-04 — Tạo RoutePlan chính/dự phòng/quay về

- **UC:** UC-33, UC-37.
- **API contract:**
  - `POST /api/v1/transport-plans/{transportPlanId}/route-plans`
  - `GET /api/v1/transport-plans/{transportPlanId}/route-plans`
  - `GET /api/v1/route-plans/{routePlanId}`
- **Mục đích:** Sau khi có TransportPlan và nguồn lực, tạo một hoặc nhiều phương án RoutePlan hoàn chỉnh.
- **Công việc:**
  - Một TransportPlan được gắn nhiều RoutePlan.
  - `RoutePlanRoute.route_type` nhận `PRIMARY/BACKUP/RETURN`; loại RoutePlan trả về được suy ra từ các chặng. Lý do backup/return lưu ở `RoutePlan.route_note`.
  - Mỗi RoutePlan có nhiều `RoutePlanRoute` với `sequenceNo`, locations, thời gian và mode.
  - Mỗi `RoutePlanRoute` hiện lưu tối đa một `driverEmployeeId`, một `escortEmployeeId` và một `transportProviderId`; do đó một RoutePlan có thể có nhiều Driver/Escort khác nhau theo từng chặng.
  - Validate continuity giữa các route liên tiếp.
  - Validate BCP, driving/rest rules BR-033/BR-034, capacity và vehicle/provider mode.
  - RoutePlan `BACKUP`/`RETURN` có lý do trong `RoutePlan.route_note`; không giả định cột liên kết `primaryRoutePlanId` vì DB v7 không có cột này.
  - Route outsource lưu `transport_provider_id` và thông tin tham chiếu trong `RoutePlanRoute.note`; không tạo field `service_type` ngoài DB v7.
  - Hỗ trợ `SAVE_DRAFT` và `SUBMIT_FOR_LEGAL_REVIEW`; tạo RoutePlan chỉ khi TransportPlan đã `APPROVED`.
- **Phụ thuộc:** Bảo hoàn thành provider/vehicle lookup và outsourcing contract.
- **Hoàn thành khi:** UC-33 AC-001/AC-002/AC-003 và UC-37 AC-001/AC-002 pass.

### HUY-05 — Sửa, xem, hủy và export RoutePlan

- **UC:** UC-38, UC-39, UC-40.
- **API contract:**
  - `PUT /api/v1/route-plans/{routePlanId}`
  - `POST /api/v1/route-plans/{routePlanId}/cancel`
  - `GET /api/v1/route-plans/{routePlanId}/export?format=pdf`
- **Mục đích:** Điều chỉnh RoutePlan theo phản hồi của TS trước khi RoutePlan `CONFIRMED`.
- **Công việc:**
  - Sửa toàn bộ aggregate RoutePlan và các RoutePlanRoute chỉ khi còn `DRAFT`.
  - Không cho sửa route `CONFIRMED`/`ACTIVE`/`COMPLETED`; thay đổi khi đang vận chuyển dùng UC-48.
  - Cancel chỉ bản nháp, không xóa booking hoặc TransportPlan.
  - Export đủ route/chặng, provider, vehicle, personnel và thời gian dừng suy ra.
- **Hoàn thành khi:** UC-38 AC-001/AC-002, UC-39 AC-001/AC-002 và UC-40 AC-001/AC-002 pass.

### HUY-06 — TS legal confirmation và mở phase 2

- **UC:** UC-47 theo context nghiệp vụ hiện tại; endpoint thực thi là RP7 trong API contract.
- **API contract:**
  - `POST /api/v1/route-plans/{routePlanId}/legal-review`
- **Mục đích:** TS xác nhận tính khả thi pháp lý, cập nhật ComplianceDossier và mở phase 2 khi RoutePlan được `CONFIRMED`.
- **Công việc:**
  - TS ghi `isFeasible`, note và blocked segments.
  - `isFeasible = true`: ComplianceDossier chuyển `DRAFT → IN_PREPARATION`, RoutePlan chuyển `DRAFT → CONFIRMED`.
  - `isFeasible = false`: giữ RoutePlan ở `DRAFT`, lưu note/blocked segments và notify RC.
  - Không có bước/API Manager approval trong contract hiện tại; không triển khai endpoint `/approval`.
  - Transaction phải cập nhật dossier/RoutePlan và notification queue cùng nhau; phase 2 chỉ mở với PRIMARY `CONFIRMED`.
- **Phụ thuộc:** HUY-04/05 và notification/outbox shared.
- **Hoàn thành khi:** legal confirmation, dossier transition, phase-2 gating, rollback và notification test pass.

## 6. Task của Bảo — nguồn lực, nhân sự và thay đổi khi vận chuyển

### BAO-01 — Quản lý TransportProvider

- **UC:** UC-41.
- **API contract:**
  - `GET/POST/PUT /api/v1/transport-providers`
  - `GET /api/v1/transport-providers/{providerId}`
  - `PATCH /api/v1/transport-providers/{providerId}/status`
  - `DELETE /api/v1/transport-providers/{providerId}`
- **Mục đích:** Cung cấp danh mục provider hợp lệ cho Huy chọn vào từng route outsource.
- **Công việc:** filter status/mode/search, unique code/tax code, status transition và soft delete.
- **Hoàn thành khi:** UC-41 AC-001/AC-002 và provider-in-use test pass.

### BAO-02 — Quản lý Vehicle và availability

- **UC:** UC-43, UC-44, UC-45, UC-46.
- **API contract:**
  - `GET /api/v1/vehicles`, `GET /api/v1/vehicles/{vehicleId}`
  - `POST /api/v1/vehicles`
  - `PUT /api/v1/vehicles/{vehicleId}`
  - `PATCH /api/v1/vehicles/{vehicleId}/status`
- **Mục đích:** Cung cấp xe phù hợp để Huy gắn vào các route nội bộ.
- **Công việc:**
  - Capacity 2–9; ROAD bắt buộc license plate.
  - Kiểm expiry registration/insurance và trả warnings.
  - Tính availability theo khoảng thời gian assignment, không chỉ theo status.
  - Không cho sửa code/status qua PUT; manual status không được đổi `ASSIGNED/IN_USE`.
  - Ghi `updated_at`/structured log và chống concurrency khi hai route cùng chọn xe; không giả định audit table riêng cho Vehicle.
- **Hoàn thành khi:** UC-43…UC-46 acceptance criteria, overlap, expiry, status lock pass.

### BAO-03 — Gán/gỡ outsourcing cho route

- **UC:** UC-42, hỗ trợ UC-33/37.
- **API contract:** `PUT /api/v1/route-plans/{routePlanId}/segments/{routePlanRouteId}/outsourcing`
- **Mục đích:** Sau khi Huy tạo route, chọn provider cho từng route/chặng không dùng nguồn lực nội bộ.
- **Công việc:**
  - Validate provider active và supported mode.
  - Ghi `transport_provider_id` và thông tin tham chiếu trong `RoutePlanRoute.note`; không tạo `service_type` ngoài DB v7.
  - Upsert liên kết `TransportPlanProvider` nếu cần theo contract.
  - Khi outsource: không cho vehicle/driver/escort nội bộ.
  - Khi chuyển internal: gỡ provider link và cho phép chọn vehicle/personnel.
- **Phụ thuộc:** BAO-01 và HUY-04.
- **Hoàn thành khi:** UC-42 AC-001/AC-002 và provider/mode mismatch test pass.

### BAO-04 — Assignment phase 2 Driver/Escort

- **UC:** UC-36.
- **API contract:**
  - `POST /api/v1/route-plans/{routePlanId}/personnel`
  - `PUT /api/v1/route-plans/{routePlanId}/segments/{routePlanRouteId}/personnel`
  - `GET /api/v1/transport-plans/{transportPlanId}/assignments`
- **Mục đích:** Sau khi TS xác nhận PRIMARY RoutePlan `CONFIRMED`, phân công nhân sự thực hiện từng chặng nội bộ.
- **Công việc:**
  - Chỉ mở khi PRIMARY RoutePlan `CONFIRMED`.
  - Mỗi route/chặng nội bộ được gán một Driver và một Escort; nhiều route/chặng có thể dùng nhiều Driver/Escort khác nhau.
  - Outsource không có personnel nội bộ.
  - Kiểm role, employee active và schedule overlap.
  - Lưu `driver_employee_id`, `escort_employee_id` và `EmployeeTransportPlan` atomic.
  - Hỗ trợ thay người một chặng trước khi chặng hoàn tất, bắt buộc reason.
- **Phụ thuộc:** HUY-06.
- **Hoàn thành khi:** UC-36 AC-001/AC-002/AC-003, `SCHEDULE_CONFLICT`, `ROUTE_NOT_APPROVED` và `OUTSOURCED_SEGMENT` pass.

### BAO-05 — Emergency route change

- **UC:** UC-48.
- **API contract:**
  - `POST /api/v1/route-plans/{routePlanId}/change-request` *(EC1, đề xuất C11)*
  - `POST /api/v1/route-plans/{routePlanId}/change-decision` *(EC2, đề xuất C11)*
- **Mục đích:** Xử lý thay đổi route khi Transport đang `IN_TRANSIT` và cần Manager quyết định; API vẫn chờ BE xác nhận theo conflict C11.
- **Công việc:**
  - RC gửi reason, ETA mới, chi phí ước tính và note; contract hiện tại dùng RoutePlan BACKUP/RETURN đã `CONFIRMED`, chưa có bảng request riêng.
  - LM approve/reject/emergency return.
  - BR-036: lệch dưới 50 km và trễ dưới 1 giờ do Flow 4 ghi nhận; đổi BCP hoặc thêm rest 24h phải qua approval.
  - Khi approve, phương án mới chuyển `ACTIVE`, route cũ giữ timestamp lịch sử; notification gửi TS/Customer/Driver.
  - Idempotency cho mobile retry và không áp dụng request hai lần.
- **Phụ thuộc:** BAO-03/04, HUY-04/06 và outbox shared.
- **Hoàn thành khi:** UC-48 AC-001/AC-002, reject, emergency return, rollback và retry tests pass.

## 7. Handoff giữa Huy và Bảo

| Mốc | Huy bàn giao | Bảo thực hiện tiếp |
|---|---|---|
| H1 | Approved booking và TransportPlan đã tạo | Có plan ID để liên kết provider/vehicle |
| H2 | RoutePlan draft và danh sách route/chặng | Cung cấp provider/vehicle/outsourcing hợp lệ |
| H3 | RoutePlan PRIMARY đã được TS xác nhận `CONFIRMED` | Gán Driver/Escort phase 2 |
| H4 | Transport chuyển `IN_PROGRESS` | Tiếp nhận và xử lý emergency change |

Mỗi handoff phải có integration test bằng dữ liệu thật qua API contract, không chỉ mock service nội bộ.

## 8. Shared task và Definition of Done

- Cùng thống nhất DTO/envelope, error mapping, role policy và migration trước khi code dependent controller.
- Dùng `TransportPlan` làm aggregate cấp kế hoạch; một TransportPlan có nhiều RoutePlan. `RoutePlanRoute.route_type` phân biệt `PRIMARY/BACKUP/RETURN`; `RoutePlanRoute` mô tả từng chặng và lưu tối đa một Driver, một Escort, một Provider cho mỗi chặng.
- Không tự mở rộng DB v7 trong task Flow 3. Các điểm chưa có bảng như audit riêng cho TransportPlan/RoutePlan/Vehicle và route-change request phải theo đúng conflict trong API contract.
- Implement notification queue/outbox theo contract; không giả định có API Manager approval hay quotation trong Flow 3.
- Unit test business rule; integration test transaction/concurrency; contract test response/error.
- Chạy `dotnet build`, test, migration apply/rollback và kiểm tra Swagger/OpenAPI.

## 9. Trình tự thực hiện và nghiệm thu

1. Cùng làm shared foundation, schema decision và seed.
2. Huy hoàn thành HUY-01 → HUY-03.
3. Bảo hoàn thành BAO-01 → BAO-03 để cung cấp nguồn lực.
4. Huy hoàn thành HUY-04 → HUY-05.
5. Huy hoàn thành HUY-06 và bàn giao RoutePlan PRIMARY `CONFIRMED`.
6. Bảo hoàn thành BAO-04.
7. Bảo hoàn thành BAO-05.
8. Cùng chạy full flow:

   `UC-32 → UC-34 → UC-35 → UC-41/43/44/45/46 → UC-33/37 → UC-39 → RP7/legal confirmation → UC-36 → UC-48`

Nghiệm thu đạt khi toàn bộ endpoint đúng contract, đúng role, đúng trạng thái, có rollback transaction và không tạo notification/outbox trùng.

## 10. Issue và branch đề xuất cho Huy

Các issue dưới đây gom các chức năng cùng một aggregate hoặc cùng một CRUD lifecycle. Không tách mỗi endpoint thành một issue riêng.

### [BE] - Approved Booking

- **Task:** HUY-01 / UC-32.
- **Chức năng:**
  - `GET /api/v1/bookings/approved`.
  - `GET /api/v1/bookings/approved/{bookingId}`.
  - Filter, sorting, pagination, empty list và scope authorization cho RC/LM.
  - Read model nối Booking → Transport → TransportPlan → RoutePlan chính → ComplianceDossier theo contract.
- **Branch:** `feature/approved-booking`.

### [BE] - Transport Plan & Phase 1 Assignment

- **Task:** HUY-02, HUY-03 / UC-34, UC-35 và phần phase 1 của UC-36.
- **Chức năng:**
  - `POST /api/v1/bookings/{bookingId}/transport-plans`.
  - `GET /api/v1/transport-plans` và `GET /api/v1/transport-plans/{transportPlanId}`.
  - `PUT /api/v1/transport-plans/{transportPlanId}` với optimistic locking và plan lock.
  - `POST/PUT /api/v1/transport-plans/{transportPlanId}/assignments/phase-1`.
  - `GET /api/v1/transport-plans/{transportPlanId}/assignments` cho phase 1 và phase 2 read model.
  - Không triển khai quotation/deposit API; TransportPlan chỉ được dùng tiếp khi trạng thái đã `APPROVED` từ luồng ngoài Flow 3.
- **Branch:** `feature/transport-plan-phase-1-assignment`.

### [BE] - Route Plan Lifecycle

- **Task:** HUY-04, HUY-05 / UC-33, UC-37, UC-38, UC-39, UC-40.
- **Chức năng:**
  - `POST /api/v1/transport-plans/{transportPlanId}/route-plans`.
  - `GET /api/v1/transport-plans/{transportPlanId}/route-plans` và `GET /api/v1/route-plans/{routePlanId}`.
  - `PUT /api/v1/route-plans/{routePlanId}`.
  - `POST /api/v1/route-plans/{routePlanId}/cancel`.
  - `GET /api/v1/route-plans/{routePlanId}/export?format=pdf`.
  - Tạo/sửa nhiều chặng, continuity, BCP, driving/rest rules, vehicle/provider compatibility, PRIMARY/BACKUP/RETURN suy ra từ `RoutePlanRoute.route_type`.
  - Chỉ sửa/hủy khi `DRAFT`; backup bị trùng tuyến chính phải bị chặn; không sửa RoutePlan `CONFIRMED`/`ACTIVE`.
- **Branch:** `feature/route-plan-lifecycle`.

### [BE] - Legal Confirmation & Phase 2 Enablement

- **Task:** HUY-06 / UC-47 theo context mới và RP7 trong API contract.
- **Chức năng:**
  - `POST /api/v1/route-plans/{routePlanId}/legal-review`.
  - Lưu kết quả `isFeasible`, note, blocked segments qua ComplianceDossier/AuditDossier theo DB v7.
  - Khả thi: `ComplianceDossier DRAFT → IN_PREPARATION`, RoutePlan `DRAFT → CONFIRMED`.
  - Không khả thi: giữ `DRAFT`, notify RC.
  - Mở customer upload và phase-2 assignment chỉ với PRIMARY RoutePlan `CONFIRMED`.
  - Không tạo endpoint Manager approval `/approval`; conflict C11 của emergency change vẫn chờ BE xác nhận riêng.
- **Branch:** `feature/legal-confirmation-phase-2-enablement`.
