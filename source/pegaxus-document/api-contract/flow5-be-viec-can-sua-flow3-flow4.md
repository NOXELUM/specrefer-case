# Flow 5 — Việc BE phải sửa ở Flow 3 và Flow 4

> Bản rút gọn **chỉ dành cho BE**, lấy từ phần "Việc phải sửa" ở đầu `flow5.md` (chi tiết request / response nằm ở đó, mỗi mục ghi mã B1…D5 để tra).
> Đối chiếu với code `pegaxus-be` nhánh `pegaxus-dev` ngày 19/10: ✅ đã có · ❌ chưa có · ❓ chưa kiểm.
> Số dòng chỉ gần đúng, tìm theo tên hàm.

## 0. Quy tắc trùng lịch (hiểu cái này là hiểu 70% việc)

Áp dụng cho **Driver, Escort, Xe**. Hiện BE đang sai cả ba điều dưới đây.

1. Chỉ coi là trùng khi chặng kia thuộc **TransportPlan khác**. Cùng một TransportPlan (nhiều chặng trong RoutePlan, hoặc PRIMARY / BACKUP / RETURN) thì **không bao giờ** trùng, vì các chặng nối tiếp nhau.
2. Giao nhau phải **chặt**: `A.departure < B.arrival` **và** `A.arrival > B.departure`. Chạm đầu mút (chặng này đến đúng lúc chặng kia đi) **không** phải trùng. Hiện code dùng `<=` / `>=` nên báo trùng sai.
3. "Chặng chưa xong" vẫn là `ActualArrivalAt == null`. **Giữ nguyên**, không đổi.

Hậu quả khi chưa sửa: gán cùng một Driver cho nhiều chặng của cùng một plan bị `409 SCHEDULE_CONFLICT`, và LM duyệt BACKUP / kích hoạt RETURN (Flow 5, UC-58) cũng bị `409` sai vì đuôi lộ trình kế thừa chính Driver, xe của tuyến chính.

---

## 1. Flow 3 — sửa logic trùng lịch (chặn Flow 5, làm đầu tiên)

| Mã | API | File, hàm | Sửa gì | Trạng thái |
| -- | --- | --------- | ------ | ---------- |
| B1 | PS6 `GET /employees/assignable` | `PersonnelAssignmentService/Request.cs`, `Service.cs` `GetAssignableAsync` | Thêm `Guid? TransportPlanId` vào `AssignableRequest`. Trong điều kiện loại người bận (`db.RoutePlanRoutes.Any(...)`) thêm `segment.RoutePlan.TransportPlanId != request.TransportPlanId` khi query có giá trị. Đổi `segment.PlannedDepartureAt <= to && segment.PlannedArrivalAt >= from` thành `<` và `>` | ❌ |
| B2 | PS3 `POST …/personnel`, PS4 `PUT …/segments/{id}/personnel` | `PersonnelAssignmentService/Service.cs` (~L160-190, L373) | (1) **Xóa** đoạn tìm `conflict` (kiểm chặng này với các chặng khác của chính RoutePlan) và mọi chỗ dùng biến `conflict`. (2) **Xóa** hàm `Overlaps`. (3) Truy vấn `external` chỉ còn `x.RoutePlan.TransportPlanId != planId`, bỏ vế `|| x.RouteType == RouteType.RETURN`. (4) `<=` / `>=` thành `<` / `>`. Giữ các điều kiện còn lại: RoutePlan `CONFIRMED` / `ACTIVE`, `ActualArrivalAt == null`, plan / transport chưa `COMPLETED` / `CANCELLED` | ❌ |
| B3 | VH1 `GET /vehicles` | `VehicleService/Request.cs`, `Service.cs` `List` (~L56-72, `UnfinishedAssignments()`) | Thêm `Guid? TransportPlanId`; trong `!assignments.Any(...)` thêm `a.RoutePlanRoute.RoutePlan.TransportPlanId != request.TransportPlanId` khi query có giá trị. Không gửi thì giữ hành vi cũ | ❌ |
| B4 | RP1 `POST …/route-plans`, RP4 `PUT /route-plans/{id}` | `RoutePlanService/Validation.cs` `ValidateVehicleAndProviderAsync` (~L145) | Điều kiện gọn lại: `item.RoutePlanRoute.RoutePlan.TransportPlanId != plan.TransportPlanId`. **Xóa** `alternativesAreExclusive` và vế `RoutePlanRoutes.Any(RETURN)`. Giữ `<` / `>` và `RoutePlan.Status != CANCELLED`. Khi `routeType == RETURN` mà xe đang gán cho chặng của **chính plan**, chấp nhận thêm trạng thái xe `IN_USE`. Mã lỗi `VEHICLE_SCHEDULE_CONFLICT` đã đúng, không đổi | ❌ (mã lỗi ✅) |
| B5 | EC2 duyệt BACKUP, EC3 kích hoạt RETURN | `RouteChangeService/Execution.cs` `ValidateResourcesAsync` (~L60-95; gọi từ `Service.cs`) | (E1) **Xóa** khối `proposed.Any(...)` ("Resources overlap within this itinerary"). (E2) truy vấn `RoutePlanRoutes…AnyAsync` thêm `x.RoutePlan.TransportPlanId != plan.TransportPlanId` (khi đó `!ownRemaining.Contains(...)` và `x.RoutePlanId != plan.RoutePlanId` thừa, xóa). (E3) `<=` / `>=` thành `<` / `>`; **giữ** vế "chặng thiếu giờ" và vế "đã khởi hành thuộc RoutePlan `ACTIVE` của TransportPlan khác vẫn bận" | ❌ |
| — | Test | `Pegaxus.Service.Test` | Sửa `Schedule_SamePlanOverlapsRejected_…` thành "cùng plan → thành công". Thêm: khác plan chạm đầu mút → thành công; khác plan giao thật → `409`; PS6 có `transportPlanId` vẫn trả người đã gán. EC: sửa `Return_InvalidResourcesFailWithoutChangingRoute` ca `"conflict"` sang plan khác, thêm ca cùng plan dùng cùng xe / Driver / Escort → thành công | ❌ |

## 2. Flow 3 — `country` (đã xong phần lớn)

| Mã | Việc | Trạng thái |
| -- | ---- | ---------- |
| B6 | `EmployeeBrief.country` trong response | ✅ |
| B7 | `Vehicle.country`: cột DB, VH1–VH4 nhận / trả `country`, validate ISO-2 | ✅ |
| B1, B3 | Query `country` (bộ lọc tùy chọn), `INVALID_COUNTRY` / `VALIDATION_ERROR`, `search` theo mã hoặc tên | ✅ |
| — | **Không** thêm lỗi "khác nước" ở PS3, PS4, RP1, RP4 (chỉ FE cảnh báo, BE không chặn) | giữ nguyên |
| — | PS6: kiểm `availableFrom`, `availableTo` cho DRIVER / ESCORT (`400 INVALID_DATE_RANGE`) | ✅ |

## 2b. Flow 3 — mã xe và mã nhà cung cấp do BE sinh

`vehicleCode` (VH3) và `providerCode` (PV3) **không còn là field của request**: BE tự sinh khi tạo, trả trong response. Hiện BE đang bắt FE gửi lên (`VehicleService/Request.cs` `VehicleCode` bắt buộc, `TransportProviderService/Request.cs` `ProviderCode` bắt buộc).

| Mã | API | File | Sửa gì | Trạng thái |
| -- | --- | ---- | ------ | ---------- |
| G1 | VH3 `POST /vehicles` | `VehicleService/Request.cs` (`VehicleFields`), `Service.cs` (~L118-125, L146), validator | Bỏ `VehicleCode` khỏi request tạo. Sinh mã khi tạo, ví dụ `VEH-yyyyMMdd-0001` (vòng lặp kiểm trùng như `GenerateCodeAsync` của Route / RoutePlan), duy nhất trên bản chưa xóa. Bỏ nhánh "trùng mã → `409 VEHICLE_CODE_DUPLICATED`" (chỉ còn `LICENSE_PLATE_DUPLICATED`). VH4: giữ không sửa mã | ❌ |
| G2 | PV3 `POST /transport-providers` | `TransportProviderService/Request.cs`, `Service.cs` (~L82, L100) | Bỏ `ProviderCode` khỏi request tạo, sinh mã ví dụ `PRV-yyyyMMdd-0001` như trên. Bỏ `409 PROVIDER_CODE_DUPLICATED` (chỉ còn `TAX_CODE_DUPLICATED`). PV4: không nhận `providerCode` | ❌ |
| G3 | Test | `VehicleServiceTests`, `TransportProviderServiceTests`, seed data | Sửa test và dữ liệu mẫu đang gửi `vehicleCode` / `providerCode` trong request tạo | ❌ |

## 3. Flow 3 — để Flow 5 gắn được với sự cố

| Mã | API | Sửa gì | Trạng thái |
| -- | --- | ------ | ---------- |
| D1 | EC1 `POST /route-plans/{id}/change-request` (RC) | Nhận thêm `incidentReportId` (tùy chọn). Có thì kiểm sự cố **cùng Transport** với RoutePlan và còn `REPORTED` / `PENDING` (sai → `422 INVALID_INCIDENT_STATUS`). Cùng transaction: sự cố `REPORTED → PENDING`; thêm mã sự cố vào thông báo cho LM. **Không** đổi trạng thái RoutePlan | ❓ |
| D2 | EC2 `POST /route-plans/{id}/change-decision` (LM) | (a) Nhận `incidentReportId` như D1. (b) Duyệt BACKUP: thông báo gửi thêm cho **Escort** của chặng hiện tại (đang chỉ Driver). (c) **LM gọi thẳng EC2 không cần RC gửi EC1 trước**: bỏ ràng buộc "phải có EC1" nếu đang có. (d) `REJECT` (BACKUP hoặc RETURN): `note` ≥ 10 ký tự, báo RC để lập phương án khác | ❓ |
| D3 | RP1 `POST …/route-plans`, RP4 | Role tạo / sửa RoutePlan `routeType = RETURN`: từ `RC` thành **`RC` và `LM`** (điều kiện giữ nguyên: Transport `IN_TRANSIT`, CDos `APPROVED`, chưa có RETURN nào chưa hủy). Nhận thêm `incidentReportId` (chỉ cho `RETURN`). Các bước sau giữ nguyên: EC2 tạo hồ sơ `EXTRA` → RP7 → Customer nộp → `EXTRA` được duyệt → EC3 → EC4 | ❓ |
| D4 | Flow 4 OT3 `GET /transports/{id}/overview` | `activeIncidents` trả `[]` cho Customer (Customer không xem sự cố). Mảng này cho LM, RC, TS, DRV, ESC giữ nguyên | ❓ |
| D5 | Flow 6 | **Không sửa** (LM nhập tay dòng `EMERGENCY_COST`) | — |
| D5 | Flow 8 | Thêm filter cho danh sách thông báo (xem `flow5.md` D5) | ❓ |

## 4. Flow 4 — giờ đi / giờ đến thực tế và biên bản bàn giao

**Quy tắc cốt lõi:** ở ranh giới giữa hai chặng, BE tính `handoverRequired`:
- ranh giới **đầu tiên** và **cuối cùng** (PICKUP, DELIVERY): luôn `true`;
- ranh giới ở **giữa**: `false` chỉ khi cả hai chặng đều nội bộ và **cùng** `driver_employee_id`; còn lại `true`.

Ranh giới `handoverRequired = true`: **chỉ ký biên bản (HO5) mới ghi** `actual_arrival_at` chặng trước và `actual_departure_at` chặng sau; **GPS tuyệt đối không ghi**.
Ranh giới `handoverRequired = false`: GPS vào 500 m ghi giờ đến **tạm** + giờ đi chặng sau; Driver bấm HO7 có thể ghi đè (khóa sau khi ra khỏi 500 m).

| Mã | API | File | Sửa gì | Trạng thái |
| -- | --- | ---- | ------ | ---------- |
| C1 | GP2 `POST /transports/{id}/locations` | `LocationTrackingService/Locations.cs` (~L35-45) | **Chỉ ở ranh giới miễn biên bản**: ghi `actual_arrival_at` chặng đã đi mà còn `null` (**không ghi đè** giờ đã có) và ghi luôn `actual_departure_at` chặng kế cùng giá trị. Ranh giới cần biên bản: **không ghi gì**. Response thêm `arrival` (xem `flow5.md` C1: `boundaryNo`, `fromRoutePlanRouteId`, `toRoutePlanRouteId`, `arrivalAt`, `handoverRequired`, `location`, `radiusMeters`, `existingHandover`). Miễn biên bản: trả `arrival` **một lần**; cần biên bản: trả ở **mọi** lần gọi trong 500 m | ❌ |
| C2 | OT4, OT3 | `Common/TransportItinerary.cs` (`CanCreate`, record `Boundary`), `TransportService/Response.cs` (`HandoverBoundary`) | Thêm 3 field `handoverRequired`, `arrivalAt`, `createModes`. Ranh giới miễn: `allowedHandoverTypes = []`, `canCreate = false`. `StatusOf`, `Current`, `Journey.cs` **không cần sửa logic**. Cột `RoutePlanRoute.status` đã có nhưng chưa ghi: hoặc ghi tại HO5 / HO7 / GP2 cùng lúc với giờ, hoặc suy ra theo quy tắc `PLANNED` (chưa đi) / `IN_TRANSIT` (có giờ đi, chưa đến) / `COMPLETED` (có giờ đến). **Đừng để cột và API lệch nhau** | ❌ |
| C3 | HO3 `POST /transports/{id}/handover-records` | `CompletionEffects.cs` `ValidateBoundary` (gọi từ `Creation.cs`, `Completion.cs`); `Creation.cs`, `JwtExtensions.cs` (`HandoverOperatorPolicy`) | Từ chối `TRANSFER` / `BORDER_HANDOVER` khi `from.DriverEmployeeId == to.DriverEmployeeId` → `422 HANDOVER_NOT_REQUIRED`. `PICKUP`, `DELIVERY` **luôn** được tạo. Cho **TS** gọi HO3 nhưng chỉ `startNow = false` (TS vẫn không gọi HO4, HO5; `startNow = true` → `403`). `startNow = false` → `PLANNED`; `true` → `IN_PROGRESS` ngay | ❌ |
| C4 | HO4 `POST /handover-records/{id}/start` | `Completion.cs`, `Mapping.cs` | Biên bản `PLANNED` **bắt buộc** qua HO4 mới sang `IN_PROGRESS`, rồi mới hoàn tất được. `availableActions` của `PLANNED` là `["START","CANCEL"]` (bỏ `COMPLETE`). TS không gọi HO4 | ❌ |
| C5 | HO5 `POST /handover-records/{id}/complete` | `CompletionEffects.cs`, `Completion.cs`, `Request.cs`, `Response.cs` | (1) Nhận **`latitude`, `longitude` bắt buộc**; tính khoảng cách tới điểm bàn giao ≤ `TrackingOptions.GeofenceRadiusMeters` (500): `toLocation` của chặng `from`; `fromLocation` chặng 1 với `PICKUP`; `toLocation` chặng cuối với `DELIVERY`. Ngoài → `422 NOT_IN_HANDOVER_RADIUS`. BE chỉ kiểm rồi bỏ, không lưu. (2) Chỉ hoàn tất biên bản đang `IN_PROGRESS`. (3) Giờ ký `completed_at` **gán thẳng** `from.actual_arrival_at` và `to.actual_departure_at` (ghi đè giờ GPS tạm); và `Transport.actual_arrival_at` khi `DELIVERY`. (4) Response `HandoverRecord` thêm `geofence { latitude, longitude, radiusMeters }` (`null` với `OTHER`). (5) Body JSON + chữ ký `publicId`, URL chữ ký có hạn 5 phút | JSON + presigned ✅ · lat/long, bán kính, ghi giờ theo biên bản ❌ |
| C6 | HO7 (mới) `POST /transports/{id}/segments/{routePlanRouteId}/arrival` | endpoint mới, role DRV | Body `{ latitude, longitude }` (kiểm 500 m rồi bỏ). Bốn bước kiểm: quyền (Driver của chặng `from`) → ranh giới phải miễn biên bản (`422 HANDOVER_REQUIRED` nếu cần) → trong 500 m (`422 NOT_IN_ARRIVAL_RADIUS`) → chưa khóa (`409 ARRIVAL_LOCKED`, khóa sau khi xe ra khỏi 500 m). Thành công: ghi `from.actual_arrival_at = now()` và `to.actual_departure_at = now()` (ghi đè giờ GPS tạm). **Không** đổi `Transport`, `RoutePlan`, `Vehicle`; **không** ghi `Notification` | ❌ |
| C7 | Test | `HandoverCompletionTests.cs`, `LocationTrackingTests.cs` | Đảo test `Complete_PreservesGpsArrivalAndExistingDepartureTimes` (HO5 giờ ghi đè giờ GPS, không giữ). Thêm test cho quy tắc ranh giới miễn / cần biên bản, HO5 bán kính, HO7 | ❌ |
| C7 | Thông báo | — | HO3 `startNow = false`: dòng "Handover scheduled" cho người lên lịch là LM / RC / **TS** | ❌ |

## 4b. Quyết định 20/10 — EC2 từ chối RETURN và GPS sau bàn giao

Chi tiết ở `flow5.md`: mục **D6** và **C9**.

| Mã | API | File, hàm | Sửa gì | Trạng thái |
| -- | --- | --------- | ------ | ---------- |
| D6 | EC2 `REJECT` của RETURN | `RouteChangeService/Service.cs` (~L121-124) | Đổi `RoutePlanStatus.CANCELLED` thành `REJECTED_BY_MANAGER` (giá trị đã có trong enum và DB V9, không migration) | ❌ |
| D6 | EC2 `REJECT` của RETURN | `RouteChangeService/Notifications.cs` | Thêm thông báo `ROUTE` `URGENT` cho **Driver + Escort chặng hiện tại**, nội dung nhúng nguyên `note`; dùng chung hàm với D2 mục 1 (Escort của BACKUP) | ❌ |
| D6 | Mọi chỗ `!= CANCELLED` | `Plans.cs` L30, **L42**, L116, L168; `Validation.cs` L143; `PersonnelAssignmentService/Service.cs` L314; `TransportPlanService/Assignments.cs` L336; `TransportProviderService/Service.cs` L153; `VehicleService/Service.cs` L191; `HandoverService/CompletionEffects.cs` L100; `BookingService/ApprovedQueries.cs` L225, 229, 239, 313 | Gom thành một mảng `DiscardedStatuses = [CANCELLED, REJECTED_BY_MANAGER]` và dùng ở tất cả. Thiếu thì RETURN bị từ chối vẫn bị coi là còn sống (RC không gửi lại được, lịch bị chiếm) | ❌ |
| D6 | Test | `Pegaxus.Service.Test/RouteChange` | `REJECT` RETURN → `REJECTED_BY_MANAGER`; tổ lái nhận thông báo; RC tạo RETURN mới được; Driver / xe không còn bị tính trùng lịch | ❌ |
| C9 | GP2 | `LocationTrackingService/Locations.cs` `RecordAsync`, `Response.cs` | Sau `EffectiveSegmentsAsync`, nếu Driver gọi không phải `DriverEmployeeId` của `CurrentSegment` thì trả `200`, `accepted = false`, `reason = NOT_CURRENT_SEGMENT_DRIVER` **trước** khi cập nhật `entry.Latest`, geofence, `PublishAsync`. Điểm hợp lệ trả `accepted = true` | ❌ |
| C9 | OT2 | `TransportService/Queries.cs`, `Mapping.cs`, `Response.cs` (`SegmentBrief`) | Thêm `currentSegment.isMine` (người gọi là Driver hoặc Escort của chặng) | ❌ |
| C9 | Thông báo HO5 `TRANSFER` | `HandoverService` | Thêm câu nhắc Driver "Open the trip and turn on location sharing" | ❌ |
| C9 | Test | `LocationTrackingTests.cs` | Driver 1 gửi sau khi ký HO5 → `accepted = false`, `truck` không đổi; Driver 2 gửi → `accepted = true`; trước khi ký Driver 1 vẫn có `arrival` | ❌ |

## 4c. Quyết định 20/10 (2) — Apply Template tạo CDos ở `DRAFT`, RP7 là bước duy nhất đổi CDos và RoutePlan

Chi tiết ở `flow5.md`: mục **D7**. Contract (Flow 2 D2, Flow 3 RP7) đã đúng, **BE đang làm khác contract**.

**Hiện tượng:** TS Apply Template xong thì CDos đã `IN_PREPARATION` và Customer đã nhận thông báo, nhưng RoutePlan PRIMARY vẫn `DRAFT`, Phase 2 vẫn khóa, cho tới khi TS gọi RP7. CDos `IN_PREPARATION` và RoutePlan `CONFIRMED` phải là **một sự kiện** (TS xác nhận lộ trình của RC), không được tách đôi.

| Mã | API | File, hàm | Sửa gì | Trạng thái |
| -- | --- | --------- | ------ | ---------- |
| H1 | Flow 2 D2 `POST /transports/{id}/compliance-dossier` (Apply Template) | `ComplianceDossierService/Initialization.cs` (~L63, L78-80) | (1) Tạo CDos `MAIN` với `Status = ComplianceDossierStatus.DRAFT` (đang là `IN_PREPARATION`); response `value.status` trả `"DRAFT"` như contract. Giữ `openedAt = now`. (2) **Bỏ** thông báo "Compliance dossier opened" và `QueueDossierUpdateMailAsync(... Opened ...)` ở hàm này: Customer chưa được biết về CDos khi nó còn `DRAFT` (D1 cũng không trả CDos `DRAFT` cho Customer). Thông báo Customer nằm ở RP7 (`QueueLegalReviewNotificationsAsync`, đã có) | ❌ |
| H2 | RP7 `POST /route-plans/{id}/legal-review` | `RoutePlanService/LegalReview.cs` (~L71-72) | Chỉ cần `DRAFT` để chuyển sang `IN_PREPARATION`, nên sau H1 đổi điều kiện `Status is not (DRAFT or IN_PREPARATION)` thành `Status != DRAFT` và sửa message cho khớp ("must be in DRAFT"; hiện message nói DRAFT nhưng code nhận cả hai). Mã lỗi `INVALID_DOSSIER_STATUS` giữ nguyên | ❌ |
| H3 | Chỗ khác giả định CDos đã `IN_PREPARATION` ngay sau Apply Template | `ComplianceDossierService` (sửa / thêm / miễn yêu cầu), `RoutePlanService`, `BookingService` (trả `complianceDossier` cho Customer) | Rà lại: TS phải thêm / sửa / miễn yêu cầu được khi CDos `DRAFT` (Flow 2); Customer **không** thấy CDos `DRAFT` (D1 trả 404); các API Customer không được lọt CDos `DRAFT` qua đường khác | ❓ |
| H4 | Test | `Pegaxus.Service.Test` | Apply Template → CDos `DRAFT`, **chưa** có thông báo Customer, RoutePlan vẫn `DRAFT`. RP7 `isFeasible = true` → CDos `IN_PREPARATION` + RoutePlan `CONFIRMED` + backup `CONFIRMED` cùng transaction + Customer nhận thông báo. RP7 `isFeasible = false` → CDos và RoutePlan giữ `DRAFT`, RC nhận thông báo. RP7 khi CDos đã `IN_PREPARATION` → `409 INVALID_DOSSIER_STATUS` | ❌ |

**Không đổi:** RP7 vẫn là toàn bộ hoặc không gì (một `isFeasible` cho cả RoutePlan; `blockedSegments` chỉ để đánh dấu chặng cho RC, BE không duyệt từng phần). Bị từ chối thì RoutePlan giữ `DRAFT`, RC sửa (RP4) rồi lưu với `SUBMIT_FOR_LEGAL_REVIEW` để báo lại TS, TS gọi RP7 lần nữa (không có API "nộp lại" riêng).

**FE:** không phải sửa API. Nút gọi RP7 đã có sẵn ở trang chi tiết route plan (`Review Legal Feasibility`, chỉ TS, RoutePlan `DRAFT`, đã có CDos).

## 5. Thứ tự làm đề xuất

1. **§1 (B1 → B5)**: chặn Flow 5. Một người làm hết trong một PR, vì cùng một quy tắc.
2. **§3 (D1 → D3)**: để Flow 5 gắn đề xuất đổi lộ trình với sự cố.
3. **§4 (C1 → C7)**: không chặn Flow 5 nhưng IN1 / RT1 cần "chặng hiện tại" đúng; sửa cùng một đợt để khỏi sửa màn Ongoing Transport hai lần.
4. §2 gần xong, chỉ còn rà lại.
5. **§4b (D6, C9)**: không chặn Flow 5. D6 làm cùng lúc với D2 vì dùng chung hàm thông báo "Driver + Escort chặng hiện tại"; C9 làm cùng đợt với §4.
6. **§4c (H1 → H4)**: sửa nhỏ, độc lập (một file chính `Initialization.cs`), nhưng **chặn Flow 3 chạy đúng**: chưa sửa thì CDos và RoutePlan lệch trạng thái sau Apply Template. Nên làm sớm, cùng PR với bất kỳ đợt nào.
