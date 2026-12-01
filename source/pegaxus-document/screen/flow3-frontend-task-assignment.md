# Phân công công việc giao diện người dùng — Flow 3

> **Mục tiêu:** Chia Flow 3 (UC-32 → UC-48) theo ba cụm tính năng độc lập: Uyên phụ trách **nguồn lực** (đội xe, đối tác vận chuyển, phân công nhân sự), Dương phụ trách **kế hoạch vận chuyển và xem lộ trình** (booking đã duyệt, TransportPlan, chi tiết lộ trình, các danh sách/hàng đợi, đổi lộ trình khẩn cấp), Khuyên phụ trách **lập lộ trình** (route builder, lộ trình dự phòng, thuê ngoài theo chặng, thẩm định pháp lý của TS) **và bản đồ/thành phần lộ trình dùng chung**. Mỗi người sở hữu thư mục feature riêng; điểm giao giữa các feature là component công khai có owner rõ ràng để khi merge chỉ gộp ba cụm thư mục khác nhau.
>
> **Nguồn đối chiếu:** `screen/flow3-screen-inventory.md`, UC-32 → UC-48 (`use-case/use-case-details/flow3/`), ERD V7 (`dbdiagram/racehorse_transport_physical_erd_final_v7.dbml`), `api-contract/flow3.md` (đã bám ERD V7: bỏ bước Manager duyệt lộ trình, bỏ báo giá) và `screen/flow2-frontend-task-assignment.md` (làm mẫu cách chia). Khi tên field/endpoint/trạng thái trong UC hoặc screen khác API contract, **FE dùng API contract**; **DB V7 là nguồn chuẩn**; các điểm đã chốt và còn mở ở mục 9.

### Quyết định chung cho cả ba người

- **API contract là nguồn chuẩn cho field, enum, endpoint** (`api-contract/flow3.md`). UC và screen inventory chỉ dùng để dựng giao diện và luồng thao tác. Điểm lệch xem mục 9.
- **Mọi enum trạng thái, nhãn hiển thị và điều kiện hiện/ẩn nút của `RoutePlan` nằm ở một file duy nhất do Khuyên sở hữu** (`src/shared/constants/route-plan-status.ts`), theo bộ trạng thái ERD V7 `DRAFT/CONFIRMED/ACTIVE/COMPLETED/CANCELLED`. Không ai so sánh chuỗi `"DRAFT"`, `"CONFIRMED"`… rải rác trong component.
- **Ưu tiên cờ do BE trả hơn tự suy luận trạng thái:** dùng `phase2.enabled`, `customerUploadEnabled`, `personnelAssignmentPhase2Enabled`, `warnings`, `isOutsourced`… để quyết định khóa/mở giao diện.
- **Server tính, FE chỉ hiển thị:** `totalDistanceKm`, `estimatedDurationMinutes`, `dwellAfterMinutes`, `isPersonnelComplete`, `isInternational`. Tình trạng cọc xem ở `TransportPlan.status` (`APPROVED` = đã cọc), lập lộ trình xem ở `routePlan.status`; không còn field `depositStatus`/`routePlanningStatus`. FE không tự tính và không gửi các giá trị này lên.
- **Không tự kiểm tra quy tắc nghiệp vụ nặng:** BR-033/BR-034 (nghỉ ngơi/24h), BCP bắt buộc, sức chứa xe, trùng lịch xe/tài xế, hạn đăng kiểm/bảo hiểm, cổng đặt cọc. FE chỉ validate dạng dữ liệu (bắt buộc, độ dài, thứ tự thời gian) rồi hiển thị `errorCode`/`message`/`errors[]` từ BE (trỏ lỗi vào đúng chặng theo `errors[].field`, ví dụ `segments[1]`).
- **Xử lý lỗi theo `errorCode`, không rẽ nhánh theo HTTP status** (UC-35 yêu cầu `400` nhưng contract trả `409 PLAN_LOCKED`, xem C22).
- **Chống ghi đè:** giữ `updatedAt` của lần đọc gần nhất và gửi lại thành `lastUpdatedAt` ở mọi PUT/PATCH/POST ghi. Gặp `409 *_MODIFIED` thì hiển thị hộp thoại "Please reload the page" và tải lại dữ liệu, không tự ghi đè.
- **Xe nội bộ chỉ có ROAD:** UC-43/44/45 và screen quy định công ty chỉ sở hữu xe tải đường bộ. FE ẩn lựa chọn `transportMode` ở form xe, gửi hằng `ROAD`, và cố định bộ lọc danh sách `transportMode=ROAD`. Chặng AIR/SEA luôn là chặng thuê ngoài.
- **Đặt cọc và báo giá không thuộc Flow 3** (thuộc Flow 6). Không có API phía Customer (đồng ý, đặt cọc) trong contract. `TransportPlan.status` chuyển `PENDING → APPROVED` do luồng đặt cọc. Khi dev/test các màn hình cần plan đã cọc (tạo RoutePlan, phân công đợt 1), dùng mock hoặc dữ liệu seed `TransportPlan.status = APPROVED`.
- **Presigned/file:** Flow 3 không có upload tệp. Chỉ xuất PDF lộ trình (`GET /route-plans/{id}/export`) trả `application/pdf` không bọc envelope JSON; FE tải dưới dạng blob.
- **Notification:** Flow 3 không có endpoint inbox. BE đẩy thông báo qua SignalR (`/hubs/notifications`, event `ReceiveNotification`, FE gửi `AcknowledgeDelivered`), danh sách/đếm/đánh dấu đã đọc qua REST `/api/v1/notifications`: toàn bộ phần này thuộc Notification Inbox của Flow 8, Flow 3 không làm lại. FE chỉ cần mở đúng trang khi người dùng bấm vào `action_url`, nên route của Flow 3 phải ổn định ngay từ Giai đoạn 1.
- **Bản đồ:** đề xuất Leaflet + OpenStreetMap (không cần khóa API). Một mình Khuyên thêm thư viện và chỉnh `package.json`/lockfile (mục 5).
- **Cả hai vai trò RC và LM cùng thao tác trên nhiều màn hình**, nên phân quyền hiển thị nút phải dựa vào role trong `ProtectedRoute`/policy hiện có, và BE vẫn là nơi quyết định cuối cùng (`403 FORBIDDEN`).

---

## 1. Cách chia tổng thể

| Thành viên | Feature                                                          | Phạm vi dễ hiểu                                                                                                                                                                       |
| ---------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Uyên**   | `fleet` + `personnel`                                            | UC-36, 41, 43, 44, 45, 46: đối tác vận chuyển, đội xe chuyên dụng, phân công nhân sự hai đợt; **cộng router và điều hướng của Flow 3**                                              |
| **Dương**  | `transport-plan` + `route-view`                              | UC-32, 34, 35, 38, 48: booking đã duyệt, TransportPlan, trang chi tiết lộ trình (khung trang), danh sách/hàng đợi, đổi lộ trình khẩn cấp                                    |
| **Khuyên** | `route-plan` + `shared/components/route-map` + hằng trạng thái   | UC-33, 37, 39, 40, 42: lập/sửa/hủy lộ trình, lộ trình dự phòng, thuê ngoài theo chặng; **cộng bản đồ, timeline, so sánh tuyến và hằng trạng thái RoutePlan dùng chung**            |

Luồng nối giữa ba feature:

```text
Dương
Booking đã duyệt → TransportPlan
        │
        ▼
Khuyên
Lập lộ trình (DRAFT) → TS thẩm định pháp lý
   ├─ không khả thi: route giữ DRAFT, RC sửa lại
   └─ khả thi: route CONFIRMED (mở upload cho Customer, mở phân công đợt 2)
        │
        ▼
Uyên
Phân công Driver/Escort đợt 2 theo chặng, dùng xe và đối tác từ đội xe
        │
        ▼
Dương
Xem lộ trình → (khi đang vận chuyển) đổi lộ trình khẩn cấp
```

### Phân công theo use case để đưa lên board

| Module          | Use case | Tên use case                                                      | FE phụ trách | Feature           |
| --------------- | -------- | ----------------------------------------------------------------- | ------------ | ----------------- |
| Route & Fleet   | `UC-32`  | View Approved Transport Bookings                                  | **Dương**    | `transport-plan`  |
| Route & Fleet   | `UC-33`  | Create Route Plan                                                 | **Khuyên**   | `route-plan`      |
| Route & Fleet   | `UC-34`  | Create Overall Transport Plan (phân công đợt 1 làm sau khi plan APPROVED) | **Dương**    | `transport-plan`  |
| Route & Fleet   | `UC-35`  | Edit Overall Transport Plan                                       | **Dương**    | `transport-plan`  |
| Route & Fleet   | `UC-36`  | Assign Personnel (đợt 1 và đợt 2)                                 | **Uyên**     | `personnel`       |
| Route & Fleet   | `UC-37`  | Manage Contingency Route Plans                                    | **Khuyên**   | `route-plan`      |
| Route & Fleet   | `UC-38`  | View Route Plan                                                   | **Dương**    | `route-view`  |
| Route & Fleet   | `UC-39`  | Update Route Plan                                                 | **Khuyên**   | `route-plan`      |
| Route & Fleet   | `UC-40`  | Cancel Draft Route Plan                                           | **Khuyên**   | `route-plan`      |
| Route & Fleet   | `UC-41`  | Manage Transport Providers                                        | **Uyên**     | `fleet`           |
| Route & Fleet   | `UC-42`  | Select Outsource Transport Services                               | **Khuyên**   | `route-plan`      |
| Route & Fleet   | `UC-43`  | View Specialized Vehicles                                         | **Uyên**     | `fleet`           |
| Route & Fleet   | `UC-44`  | Add Specialized Vehicle                                           | **Uyên**     | `fleet`           |
| Route & Fleet   | `UC-45`  | Update Vehicle Information                                        | **Uyên**     | `fleet`           |
| Route & Fleet   | `UC-46`  | Update Vehicle Status                                             | **Uyên**     | `fleet`           |
| Route & Fleet   | `UC-47`  | ~~Approve Route Plan Before Departure~~ — **đã bỏ**, gộp vào UC-33 (TS xác nhận = `CONFIRMED`) | —            | —                 |
| Route & Fleet   | `UC-48`  | Approve Route Plan Change During Transit                                | **Dương**    | `route-view`  |

UC-32 → UC-48 còn **16 use case** (UC-47 đã bỏ theo ERD V7), mỗi use case có đúng một FE owner: **Uyên 6, Dương 5, Khuyên 5**. Dương ít hơn một use case nhưng nhận khung hai trang chi tiết và các màn hình danh sách/hàng đợi bổ sung; Khuyên nhận thêm bản đồ, timeline, so sánh tuyến và hằng trạng thái dùng chung, và UC-33 (route builder) là phần phức tạp nhất của Flow 3.

### Cấu trúc thư mục đề xuất

```text
src/features/
├── fleet/                    # Uyên
│   ├── components/
│   ├── hooks/
│   ├── pages/
│   ├── constants.ts
│   ├── schemas.ts
│   ├── services.ts
│   ├── types.ts
│   └── index.ts
├── personnel/                # Uyên; xuất PersonnelAssignmentPanel cho Dương gắn vào tab Personnel
│   └── (cùng cấu trúc)
├── transport-plan/           # Dương
│   └── (cùng cấu trúc)
├── route-view/           # Dương; sở hữu RoutePlanDetailPage (khung trang chi tiết lộ trình)
│   └── (cùng cấu trúc)
└── route-plan/               # Khuyên; xuất các component gắn vào RoutePlanDetailPage
    └── (cùng cấu trúc)

src/shared/                   # Khuyên sở hữu hai khu vực dưới đây; Uyên/Dương chỉ import
├── components/route-map/     # RouteMapViewer, RouteSegmentTimeline, RouteCompare, RouteStatusBadge, kiểu RouteSegment/RoutePlanView
└── constants/route-plan-status.ts
```

---

## 2. Uyên — Feature `fleet` + `personnel`

### Phạm vi công việc

Uyên phụ trách nguồn lực mà lộ trình và kế hoạch sử dụng:

1. Danh mục đối tác vận chuyển bên thứ 3 (thêm, sửa, đổi trạng thái, xóa mềm).
2. Danh sách, chi tiết, thêm, sửa và đổi trạng thái thủ công phương tiện chuyên dụng.
3. Cảnh báo hết hạn đăng kiểm/bảo hiểm và dashboard tổng quan đội xe.
4. Phân công nhân sự hai đợt: đợt 1 (TS + RC) và đợt 2 (Driver + Escort theo từng chặng), đổi nhân sự và cảnh báo trùng lịch.
5. Router và thanh điều hướng của Flow 3 (kể cả menu cho `FLEET_ROUTE_COORDINATOR`, hiện sidebar chỉ có menu quản lý và TS).

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 36: Phân công nhân sự (đợt 1 và đợt 2, thay đổi nhân sự).
- Trường hợp sử dụng 41: Quản lý đối tác vận chuyển bên thứ 3.
- Trường hợp sử dụng 43: Xem danh sách phương tiện chuyên dụng.
- Trường hợp sử dụng 44: Thêm phương tiện chuyên dụng.
- Trường hợp sử dụng 45: Cập nhật thông tin phương tiện.
- Trường hợp sử dụng 46: Cập nhật trạng thái phương tiện.

### Màn hình phụ trách

| Mã màn hình  | Màn hình                                  | Công việc chính                                                                                                                                                |
| ------------ | ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `SCR-F3-020` | Danh sách đối tác vận chuyển              | Danh sách, tìm kiếm, lọc theo loại dịch vụ/trạng thái, thêm, sửa, đổi trạng thái, xóa mềm                                                                       |
| `SCR-F3-021` | Thêm/sửa đối tác vận chuyển               | Biểu mẫu mã, tên, mã số thuế, `supportedModes`, liên hệ; mã đối tác bất biến khi sửa; hiển thị lỗi trùng mã/mã thuế từ BE                                       |
| `SCR-F3-023` | Danh sách phương tiện chuyên dụng         | Bảng + bộ lọc (`status`, `vehicleType`, `minCapacity`, khoảng ngày khả dụng, tìm kiếm); nhãn đỏ hết hạn; empty state                                            |
| `SCR-F3-024` | Chi tiết phương tiện                      | Thông tin kỹ thuật, đăng kiểm, bảo hiểm, `upcomingAssignments`, nút sửa và đổi trạng thái                                                                       |
| `SCR-F3-025` | Thêm phương tiện                          | Biểu mẫu; ẩn `transportMode` (gửi `ROAD`); `capacityHorses` 2–9; hạn đăng kiểm/bảo hiểm ở tương lai                                                             |
| `SCR-F3-026` | Sửa thông tin phương tiện                 | Trường chỉ đọc `vehicleCode`, `status`; hiển thị `409 VEHICLE_MODIFIED`/`LICENSE_PLATE_DUPLICATED`                                                              |
| `SCR-F3-027` | Đổi trạng thái phương tiện                | Chỉ các giá trị thủ công trong DB: `AVAILABLE`, `MAINTENANCE`, `INACTIVE`; bắt buộc lý do; hiển thị `409 VEHICLE_STATUS_LOCKED`                          |
| `SCR-F3-015` | Dashboard phân công nhân sự (hai tab)     | Tab Phase 1 (TS + RC) chỉ mở khi `TransportPlan.status = APPROVED` (khách đã cọc, chưa cọc BE trả `422 DEPOSIT_REQUIRED`) và Tab Phase 2 (Driver + Escort theo chặng) khóa khi `phase2.enabled = false`                                                |
| `SCR-F3-016` | Biểu mẫu phân công đợt 1 (sau khi khách cọc) | LM chọn TS và RC khi plan đã `APPROVED`; gửi lần đầu bằng PS1; thay người dùng PS5 và bắt buộc `reason`                                                                         |
| `SCR-F3-017` | Biểu mẫu phân công đợt 2 theo chặng       | Chặng nội bộ chọn Driver + Escort (cho phép chọn cùng một người cho nhiều chặng; có nút "áp dụng cho mọi chặng nội bộ" là tùy chọn); chặng thuê ngoài ẩn hai ô và hiển thị provider; gửi một lần cho cả route |
| `SCR-F3-018` | Đổi/điều động nhân sự một chặng           | Chọn nhân sự thay thế, nhập lý do; chặng đã `IN_PROGRESS/COMPLETED` bị `409 SEGMENT_LOCKED`                                                                     |
| `SCR-F3-019` | Cảnh báo trùng lịch tài xế                | Hiển thị `message` và `value` của `409 SCHEDULE_CONFLICT` (người đó đang giữ chặng của **booking khác**), nút "Chọn tài xế khác"                                                                                         |

### Giao diện lập trình phụ trách

#### Đối tác vận chuyển

| Hành động                | Phương thức và đường dẫn | Role |
| ------------------------ | -------------------------------------------------- | --- |
| Lấy danh sách đối tác    | `GET /api/v1/transport-providers` | LM; RC (chỉ đọc, để chọn khi lập route) |
| Lấy chi tiết đối tác     | `GET /api/v1/transport-providers/{providerId}` | LM, RC |
| Thêm đối tác             | `POST /api/v1/transport-providers` | LM |
| Sửa đối tác              | `PUT /api/v1/transport-providers/{providerId}` | LM |
| Đổi trạng thái           | `PATCH /api/v1/transport-providers/{providerId}/status` | LM |
| Xóa mềm                  | `DELETE /api/v1/transport-providers/{providerId}` | LM |

#### Phương tiện chuyên dụng

| Hành động                       | Phương thức và đường dẫn | Role |
| ------------------------------- | ---------------------------------------------- | --- |
| Lấy danh sách phương tiện       | `GET /api/v1/vehicles` | RC, LM |
| Lấy chi tiết phương tiện        | `GET /api/v1/vehicles/{vehicleId}` | RC, LM |
| Thêm phương tiện                | `POST /api/v1/vehicles` | RC, LM |
| Sửa thông tin                   | `PUT /api/v1/vehicles/{vehicleId}` | RC, LM |
| Đổi trạng thái thủ công         | `PATCH /api/v1/vehicles/{vehicleId}/status` | RC, LM |

#### Phân công nhân sự

| Hành động                         | Phương thức và đường dẫn | Role |
| --------------------------------- | --------------------------------------------------------------------------------- | --- |
| Danh sách nhân sự có thể phân công | `GET /api/v1/employees/assignable?role=...` | LM |
| Phân công đợt 1 lần đầu (TS + RC)  | `POST /api/v1/transport-plans/{transportPlanId}/assignments/phase-1` | LM |
| Đổi nhân sự đợt 1 (chỉ khi chưa mở đợt 2) | `PUT /api/v1/transport-plans/{transportPlanId}/assignments/phase-1` | LM |
| Xem phân công hai đợt             | `GET /api/v1/transport-plans/{transportPlanId}/assignments` | LM, RC, TS, Driver, Escort (chỉ plan được phân công) |
| Phân công đợt 2 lần đầu (cả route) | `POST /api/v1/route-plans/{routePlanId}/personnel` | LM |
| Đổi nhân sự một chặng (đợt 2)     | `PUT /api/v1/route-plans/{routePlanId}/segments/{routePlanRouteId}/personnel` | LM |

`PS6 GET /api/v1/employees/assignable?role=...` là **một API dùng chung cho cả bốn dropdown** TS, RC, Driver và Escort. FE chỉ thay query `role` theo đúng enum `employee_role` của DB: `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`.

BE đã lọc sẵn: TS và RC trả mọi nhân viên đang hoạt động đúng role; Driver và Escort chỉ trả người **rảnh** trong khoảng thời gian của chặng (FE truyền `availableFrom`/`availableTo` = `plannedDepartureAt`/`plannedArrivalAt` của chặng và `transportPlanId` đang phân công; **không** gửi `country` làm bộ lọc, để RC thấy cả người ở nước khác). Một Driver/Escort được gán cho nhiều chặng của cùng TransportPlan; chỉ chặng của TransportPlan khác giao thời gian mới bị coi là trùng lịch. Response chỉ gồm `employeeId`, `employeeCode`, `fullName`, `role`; không có `isAvailable`/`currentAssignments`. BE vẫn kiểm tra lần cuối khi PS1/PS3/PS4/PS5 ghi dữ liệu (`409 SCHEDULE_CONFLICT`). Không cần bốn endpoint riêng và không dùng A12 `GET /employees` cho dropdown phân công.

### File thuộc quyền sở hữu của Uyên

```text
src/features/fleet/**
src/features/personnel/**
src/app/router.tsx
src/app/route-config.ts
src/shared/components/AdminSidebar.tsx
```

Uyên là người duy nhất nối đường dẫn và thanh điều hướng của Flow 3 (tương tự Flow 2). Dương và Khuyên không sửa ba file trên; chỉ gửi cho Uyên tên trang, đường dẫn, role được vào và nhãn menu. Uyên thay hai menu giữ chỗ `/admin/transport-plans` và `/admin/transport-partners` hiện có trong `route-config.ts`/`AdminSidebar.tsx` bằng route thật, và bổ sung menu + trang mặc định sau đăng nhập cho `FLEET_ROUTE_COORDINATOR`.

Uyên xuất công khai (Dương gắn vào tab Personnel của `TransportPlanDetailPage`):

```text
src/features/personnel/components/PersonnelAssignmentPanel.tsx
```

### Điều kiện hoàn thành

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công ở mọi danh sách và biểu mẫu.
- Danh sách phương tiện: `transportMode=ROAD` cố định, cảnh báo đỏ dựa trên `warnings`/`registrationStatus`/`insuranceStatus` do BE trả, không tự so sánh ngày. Có banner `UX-006`; khi lọc theo `availableFrom/availableTo` cần gửi cả hai và hiển thị `isAvailable`.
- Biểu mẫu thêm/sửa xe: có ô `country` (tùy chọn, mã nước 2 chữ, nước xe đang đóng); danh sách xe hiển thị cột `country`; không có ô `status`; `licensePlate` bắt buộc; hiển thị lỗi trùng mã/biển số từ BE; `capacityHorses` chặn ngoài 2–9 trước khi gửi; hạn quá khứ bị chặn trước khi gửi và vẫn hiển thị `errors[]` của BE.
- Đổi trạng thái xe: dropdown chỉ 3 giá trị thủ công (`AVAILABLE`, `MAINTENANCE`, `INACTIVE`); xe đang `ASSIGNED` hoặc đang chạy bị BE từ chối bằng `409 VEHICLE_STATUS_LOCKED`, FE hiển thị lỗi đó.
- Đối tác: `providerCode` không sửa được; đổi trạng thái `INACTIVE/SUSPENDED` bắt buộc `reason`; xóa mềm hiển thị `409 PROVIDER_IN_USE` từ BE; đối tác `INACTIVE/SUSPENDED` không xuất hiện ở danh sách chọn mới (BE đã lọc).
- Phân công đợt 2: chỉ mở khi `phase2.enabled = true` (đọc từ `GET …/assignments`, không tự so sánh trạng thái route); chặng `isOutsourced = true` ẩn Driver/Escort; chặng nội bộ gửi đủ `driverEmployeeId` và `escortEmployeeId`; không tự tạo trạng thái `PARTIALLY_ASSIGNED` vì đây không phải enum trong DB/contract.
- Luồng chọn nhân sự đợt 2: (1) với mỗi chặng nội bộ gọi PS6 kèm `availableFrom/To` của chặng, `transportPlanId`, `country`; (2) người đã chọn cho chặng khác của cùng plan vẫn có trong dropdown, FE không gạch/ẩn họ; (3) cho chọn cùng một người cho nhiều chặng, có thể thêm nút "Áp dụng cho mọi chặng nội bộ"; (4) gửi PS3 một lần, đổi một chặng dùng PS4; (5) `409 SCHEDULE_CONFLICT` nghĩa là người đó bận ở booking khác, mở `SCR-F3-019`, giữ nguyên các ô đã chọn.
- **Cảnh báo khác nước (contract R18, UX, không chặn):** `country` của Driver/Escort (PS6) và của xe (VH1) là nước họ **đang công tác/đang đóng**, không phải quốc tịch. (1) Dropdown chọn Driver, Escort và xe luôn hiển thị `country` của từng dòng, `null` hiển thị "Chưa rõ"; dòng cùng nước với chặng có thể đánh dấu nhẹ để RC dễ nhìn. (2) Khi RC bấm chọn, FE so `country` của người/xe với `country` của `fromLocation` của chặng; nếu cả hai có giá trị và khác nhau thì mở popup xác nhận, ví dụ "Tài xế này đang ở Anh, chặng bắt đầu ở Ý. Bạn vẫn muốn tiếp tục chọn?" với hai nút "Tiếp tục chọn" / "Chọn người khác". (3) "Tiếp tục chọn" thì giữ lựa chọn như bình thường, BE vẫn nhận (không có lỗi khác nước); "Chọn người khác" thì bỏ lựa chọn. (4) `country` = `null` thì không so sánh, không popup. (5) Áp dụng cho Driver/Escort ở SCR-F3-017, SCR-F3-018 và xe ở route builder; nếu RC dùng "Áp dụng cho mọi chặng nội bộ" thì hỏi một lần cho các chặng khác nước. FE không gửi `country` làm bộ lọc.
- Mọi lần gọi PS6 cho Driver/Escort đều truyền `transportPlanId`; FE không tự chặn việc chọn cùng một Driver/Escort cho nhiều chặng của plan (BE mới là nơi kiểm tra, xem contract 11.0).
- `SCHEDULE_CONFLICT` (chỉ khi trùng với TransportPlan khác) mở `SCR-F3-019` kèm message của BE và cho chọn người khác mà không mất các lựa chọn khác.
- `PersonnelAssignmentPanel` export được dùng độc lập: nhận `transportPlanId` và hoạt động ở cả trang riêng lẫn tab Personnel của Dương, không phụ thuộc kiến trúc trang của `transport-plan`.
- `UX-002` (lịch nhân sự) **không làm**: chỉ có màn hình phân công 2 tab Phase 1/Phase 2, BE tự lọc người rảnh; `UX-003` (dashboard KPI đội xe) chỉ làm khi chấp nhận gom số liệu từ `GET /vehicles`; `UX-007` hoãn vì thiếu dữ liệu.

---

## 3. Dương — Feature `transport-plan` + `route-view`

### Phạm vi công việc

Dương phụ trách vòng đời kế hoạch của Logistics Manager và phần xem/duyệt lộ trình:

1. Danh sách và chi tiết booking đã duyệt (điểm khởi đầu của Flow 3 cho RC/LM).
2. Tạo TransportPlan (metadata thời gian, quãng đường, ghi chú). Phân công TS + RC (đợt 1) làm sau khi plan `APPROVED`.
3. Danh sách, chi tiết hai tab (General, Personnel) và sửa TransportPlan.
4. **Khung trang chi tiết lộ trình** (bản đồ + timeline + tab tuyến chính/dự phòng), gắn các component của Khuyên.
5. Danh sách TransportPlan (`SCR-F3-037`, có trong Figma) và bộ lọc sẵn cho menu RC/TS trên `SCR-F3-001`.
6. Đề xuất và phê duyệt thay đổi lộ trình khẩn cấp khi đang vận chuyển.

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 32: Xem booking đã duyệt.
- Trường hợp sử dụng 34: Tạo kế hoạch tổng quát.
- Trường hợp sử dụng 35: Chỉnh sửa kế hoạch tổng quát.
- Trường hợp sử dụng 38: Xem lộ trình.
- Trường hợp sử dụng 48: Phê duyệt thay đổi lộ trình khi đang vận chuyển.

### Màn hình phụ trách

| Mã màn hình   | Màn hình                                         | Công việc chính                                                                                                                                                               |
| ------------- | ------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `SCR-F3-001`  | Danh sách booking đã duyệt (LM, RC, TS)          | Bảng dùng chung cho LM, RC, TS; tìm kiếm theo mã/tên khách (`search`), sắp xếp, phân trang; mỗi dòng hiển thị `transportPlanId`, `complianceDossier`, `routePlan` để từng role biết bước kế tiếp; empty state theo UC-32 EXC-01                                                                      |
| `SCR-F3-002`  | Chi tiết booking đã duyệt (chỉ đọc)              | Thông tin khách, ngựa, tuyến, ngày, yêu cầu đặc biệt (AB2); nút "Tạo Kế hoạch Tổng quát" (LM), "Tạo Lộ trình" (RC, khi TransportPlan đã cọc, điều hướng sang trang của Khuyên); TS: chưa có CDos thì nút Apply Template, có CDos thì nút View CDos (điều hướng sang màn hình Flow 2, không làm trong Flow 3)                                                         |
| `SCR-F3-003`  | Tạo TransportPlan (metadata)                     | `plannedStartAt`, `plannedEndAt`, `estimatedDistanceKm`, `estimatedDurationMinutes`, `planningNote` (không chọn TS/RC, không có đối tác ở cấp plan); không có `action`, plan sinh ra ở `DRAFT`; chặn tạo trùng (`409 TRANSPORT_PLAN_ALREADY_EXISTS`) |
| `SCR-F3-005`  | Chi tiết TransportPlan (2 tab)                   | Tab General, Tab Personnel (gắn `PersonnelAssignmentPanel` của Uyên); khung trang này do Dương sở hữu                                                                         |
| `SCR-F3-006`  | Sửa metadata TransportPlan                       | Gửi `lastUpdatedAt` và `updateReason`; `409 PLAN_LOCKED`/`TRANSPORT_PLAN_MODIFIED`                                                                                             |
| `SCR-F3-009`  | Chi tiết lộ trình (bản đồ + timeline, 3 tab)     | **Khung trang**: Tab Map View, Tab Segment List, Tab Contingency (component của Khuyên); chuyển tuyến chính/dự phòng; gắn nút Edit/Cancel/Outsource/Legal panel của Khuyên      |
| `SCR-F3-030`  | Phê duyệt đổi lộ trình khi đang vận chuyển | LM duyệt yêu cầu (EC2): **BACKUP** `CONFIRMED` (so với tuyến hiện tại bằng `RouteCompare` của Khuyên, lý do, ETA mới) hoặc **RETURN** `DRAFT` (lý do quay đầu, lộ trình quay về). `APPROVE`/`REJECT`; `REJECT` bắt buộc `note` ≥ 10 ký tự. RETURN `APPROVE` mở lại CDos nên cần hộp thoại xác nhận |
| `SCR-F3-031`  | Kích hoạt lộ trình quay về                         | LM xử lý RETURN `CONFIRMED` sau khi TS xác nhận (EC3): gán thêm xe/provider cho các chặng nếu cần, bấm kích hoạt để báo Customer. Cần Khuyên cung cấp dữ liệu chặng RETURN |

**Màn hình bổ sung đề xuất** (có API trong contract nhưng chưa có trong screen inventory, xem mục 9; cần cập nhật `flow3-screen-inventory.md`):

| Mã đề xuất   | Màn hình                                   | API dùng        | Ghi chú                                                                                           |
| ------------ | ------------------------------------------ | --------------- | ------------------------------------------------------------------------------------------------- |
| `SCR-F3-037` | Danh sách TransportPlan (LM) — **có trong Figma** | TP2 | Menu "Transport Plans" của LM; screen inventory chưa có mã (cùng với trang chi tiết `SCR-F3-005`) |
| `SCR-F3-040` | Hộp thoại gửi yêu cầu bật BACKUP (RC) trên `SCR-F3-009` | EC1 | UC-48 precondition cần RC gửi yêu cầu; là dialog, không phải trang riêng. Yêu cầu **RETURN** không có dialog riêng: RC tạo RoutePlan RETURN bằng `SCR-F3-014` (RP1) |
| `SCR-F3-041` | Hộp thoại báo Driver quay về (RC) trên `SCR-F3-009` | EC4 | Chỉ hiện với RoutePlan RETURN `CONFIRMED`/`ACTIVE`; chưa có trong screen inventory |

### Giao diện lập trình phụ trách

#### Booking đã duyệt

| Hành động                   | Phương thức và đường dẫn | Role |
| --------------------------- | ------------------------------------------- | --- |
| Danh sách booking đã duyệt  | `GET /api/v1/bookings/approved` | LM, RC, TS |
| Chi tiết booking đã duyệt   | `GET /api/v1/bookings/approved/{bookingId}` | LM, RC, TS |

#### TransportPlan

| Hành động                | Phương thức và đường dẫn | Role |
| ------------------------ | ---------------------------------------------------------------- | --- |
| Tạo TransportPlan        | `POST /api/v1/bookings/{bookingId}/transport-plans` | LM |
| Danh sách TransportPlan  | `GET /api/v1/transport-plans` | LM (tất cả); RC, TS (plan được phân công) |
| Chi tiết TransportPlan   | `GET /api/v1/transport-plans/{transportPlanId}` | LM, RC, TS |
| Sửa TransportPlan        | `PUT /api/v1/transport-plans/{transportPlanId}` | LM |

Luồng UC-34: một màn hình tạo (`SCR-F3-003`) gọi `POST …/transport-plans` (không có `action`, plan sinh ra ở `DRAFT`). Không gửi `status`, `approvedBy`.

#### Lộ trình và đổi lộ trình khẩn cấp

| Hành động                        | Phương thức và đường dẫn | Role |
| -------------------------------- | --------------------------------------------------------------- | --- |
| Chi tiết lộ trình                | `GET /api/v1/route-plans/{routePlanId}` | RC, LM, TS |
| RC gửi yêu cầu bật BACKUP (phương án đã `CONFIRMED`) | `POST /api/v1/route-plans/{routePlanId}/change-request` | RC |
| LM quyết định `APPROVE`/`REJECT` (BACKUP hoặc RETURN) | `POST /api/v1/route-plans/{routePlanId}/change-decision` | LM |
| LM kích hoạt RETURN, báo Customer | `POST /api/v1/route-plans/{routePlanId}/return-activation` | LM |
| RC báo Driver bắt đầu quay về | `POST /api/v1/route-plans/{routePlanId}/driver-notice` | RC |
| RC gửi yêu cầu RETURN | `POST /api/v1/transport-plans/{transportPlanId}/route-plans` với `routeType = RETURN` (RP1, Khuyên làm ở `SCR-F3-014`) | RC |

Dương cũng gọi (chỉ đọc, trong `services.ts` của mình) `GET /transport-plans/{id}/route-plans` (RP2) để dựng tab tuyến chính/dự phòng; endpoint này do Khuyên sở hữu logic ghi/tạo.

#### Handoff sang Flow 2: D1/D2 của Compliance Dossier

D1/D2 là **API do FE Flow 2 sở hữu và gọi**, không phải phần Dương triển khai. Dương chỉ cần để `SCR-F3-002` điều hướng TS sang màn CDos Flow 2 với đúng định danh:

- D1 dùng `bookingId`: `GET /api/v1/bookings/{bookingId}/compliance-dossier`.
- D2 dùng `transportId`: `POST /api/v1/transports/{transportId}/compliance-dossier`.

AB1/AB2/TP3 phải giữ `transportId` trong model/dữ liệu điều hướng cho D2; FE không đổi D1 sang `transportId`.

### File thuộc quyền sở hữu của Dương

```text
src/features/transport-plan/**
src/features/route-view/**
```

Dương là người duy nhất sở hữu hai trang khung:

```text
src/features/transport-plan/pages/TransportPlanDetailPage.tsx
src/features/route-view/pages/RoutePlanDetailPage.tsx
```

Uyên và Khuyên không sửa trực tiếp hai file này. Hai người xuất component tab/dialog công khai, Dương gắn vào trang khung. Dương gắn:

- Uyên: `PersonnelAssignmentPanel` vào tab Personnel của `TransportPlanDetailPage`.
- Khuyên: `ContingencyRoutesTab`, `LegalFeasibilityPanel`, `CancelRoutePlanDialog`, `OutsourceSegmentDialog` và các nút điều hướng tới trang tạo/sửa lộ trình vào `RoutePlanDetailPage`.

Dương dùng `RouteMapViewer`, `RouteSegmentTimeline`, `RouteCompare`, `RouteStatusBadge` từ `shared/components/route-map` của Khuyên, không tự viết bản đồ/timeline riêng.

### Điều kiện hoàn thành

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công ở mọi màn hình.
- `SCR-F3-001`: gọi `GET /bookings/approved` (LM, RC, TS), chỉ Booking `APPROVED`; dùng đúng query AB1: `search`, `isInternational`, `transportPlanStatus`, `routePlanStatus`, `hasRoutePlan`, `departureFrom`, `departureTo`, `sortBy`, phân trang (không truyền `status`, không dùng enum `depositStatus`/`routePlanningStatus`). `SCR-F3-002` gọi `GET /bookings/approved/{bookingId}`. Hiển thị trạng thái RoutePlan và CDos từ response; nút theo role: LM tạo TransportPlan, RC tạo lộ trình (khi TransportPlan đã `APPROVED`, đã cọc), TS điều hướng Apply Template / View CDos sang Flow 2. B7/B8 của Flow 1 (`/bookings`) vẫn dành cho LM và Customer, không dùng cho màn hình này.
- Form tạo/sửa TransportPlan: `plannedEndAt` sau `plannedStartAt`; hiển thị `TRANSPORT_PLAN_ALREADY_EXISTS`, `PLAN_LOCKED`, `TRANSPORT_PLAN_MODIFIED` theo `errorCode`.
- `SCR-F3-005`: nút sửa bị ẩn/khóa khi plan `IN_PROGRESS/COMPLETED/CANCELLED`; Tab Personnel chỉ gắn component Uyên, không gọi API phân công.
- `RoutePlanDetailPage`: chuyển được tuyến chính/dự phòng; hiển thị `legalReview` từ BE; nút Edit/Cancel/Outsource/Create contingency chỉ hiển thị khi role và trạng thái cho phép (đọc từ `shared/constants/route-plan-status.ts` của Khuyên); empty state đúng UC-38 EXC-01 khi `items: []`.
- Menu RC "Route Plans List" và TS "Legal Feasibility Feedback" **dùng lại `SCR-F3-001`** (AB1) với bộ lọc sẵn (`routePlanStatus`, `hasRoutePlan`, `hasComplianceDossier`, `complianceDossierStatus`); không có màn hình danh sách lộ trình riêng. Chi tiết mở bằng RP2/RP3.
- Đổi lộ trình khẩn cấp (contract mục 12): BACKUP: RC gửi yêu cầu (EC1), xử lý `422 APPROVAL_NOT_REQUIRED`; LM chọn `APPROVE`/`REJECT` (EC2). RETURN: RC tạo RoutePlan RETURN (RP1, `SCR-F3-014`); LM duyệt (EC2, mở lại CDos); sau khi TS xác nhận (RP7) LM kích hoạt (EC3); RC báo Driver (EC4). `REJECT` bắt buộc `note` ≥ 10 ký tự.
- Không tự gửi/hiển thị thao tác của Driver tự chọn đường tránh dưới 50 km và 1 giờ (thuộc Flow 4, không có endpoint ở Flow 3, ngoài phạm vi Flow 3).
- `UX-008` (thanh tiến trình toàn quy trình) dựng từ các trạng thái BE đã trả (`status`, `routePlan.status`, `isPersonnelComplete`), không tự gọi thêm API.

---

## 4. Khuyên — Feature `route-plan` + `shared/components/route-map`

### Phạm vi công việc

Khuyên phụ trách việc lập lộ trình của Route Coordinator và các thành phần lộ trình dùng chung:

1. Route builder: dựng chuỗi chặng trên bản đồ, đánh dấu chặng nội bộ/thuê ngoài, chọn xe cho chặng nội bộ, lưu nháp hoặc gửi thẩm định pháp lý.
2. Cập nhật lộ trình (ghi đè chuỗi chặng) và hủy lộ trình nháp.
3. Lộ trình dự phòng (tạo, sửa, xóa mềm, danh sách).
4. Thuê ngoài theo chặng cho lộ trình đã tạo (UC-42, OS1).
5. Panel thẩm định pháp lý của TS cho từng lộ trình.
6. **Location/Route master và bản đồ:** lookup `LOC1/LOC2`, `ROT1/ROT2`; CRUD master `LOC3–LOC5`, `ROT3–ROT5` cho `FLEET_ROUTE_COORDINATOR`; Geoapify `MAP1–MAP3`.
7. **Bản đồ, timeline chặng, so sánh tuyến và hằng trạng thái RoutePlan dùng chung** (mục 4.1).

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 33: Tạo lộ trình (route builder, gồm TS xác nhận khả thi → `CONFIRMED` và phản hồi không khả thi ở ALT-01).
- Trường hợp sử dụng 37: Quản lý lộ trình dự phòng.
- Trường hợp sử dụng 39: Cập nhật lộ trình.
- Trường hợp sử dụng 40: Hủy lộ trình nháp.
- Trường hợp sử dụng 42: Chọn dịch vụ thuê ngoài cho chặng.

### Màn hình phụ trách

| Mã màn hình   | Màn hình                                         | Công việc chính                                                                                                                                                                     |
| ------------- | ------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `SCR-F3-008`  | Tạo lộ trình (bản đồ + builder chặng)            | Bản đồ, danh sách `Route` gợi ý, thêm/sắp xếp chặng, chọn xe, đánh dấu thuê ngoài; "Lưu nháp" = `SAVE_DRAFT`, "Gửi thẩm định" = `SUBMIT_FOR_LEGAL_REVIEW`; wizard 4 bước (`UX-001`) |
| `SCR-F3-010`  | Cập nhật lộ trình (sửa chặng)                    | Ghi đè toàn bộ `segments`, bắt buộc `updateReason`; `UX-004` so sánh trước/sau; "Lưu & gửi thẩm định"                                                                                |
| `SCR-F3-011`  | Xác nhận hủy lộ trình nháp                       | Dialog bắt buộc `reason`; chỉ `DRAFT` (kể cả sau khi TS báo không khả thi); xuất công khai để Dương gắn                                                                                            |
| `SCR-F3-012`  | Panel thẩm định pháp lý của TS                   | TS đánh dấu khả thi/không khả thi, nhập lý do, chọn chặng bị chặn; RC xem phản hồi để sửa lộ trình; xuất công khai để Dương gắn. Khả thi → RoutePlan `CONFIRMED` và CDos của booking `IN_PREPARATION` (LM không duyệt RoutePlan); không khả thi → RoutePlan và CDos giữ `DRAFT`, RC sửa lộ trình. RoutePlan RETURN: chỉ xác nhận được sau khi LM duyệt (`409 RETURN_NOT_APPROVED`); khả thi thì CDos tự chạy tới `APPROVED`, không mở upload cho Customer                                                     |
| `SCR-F3-013`  | Danh sách lộ trình dự phòng (tab/section)        | Danh sách tuyến dự phòng gắn với lộ trình chính, tạo/sửa/xóa; xuất công khai `ContingencyRoutesTab`                                                                                  |
| `SCR-F3-014`  | Tạo/sửa lộ trình dự phòng và quay về            | Chọn loại **BACKUP** hoặc **RETURN**. BACKUP: chọn điểm bắt đầu và kết thúc **trên lộ trình chính**, lập trước khi khởi hành. RETURN: RC lập **giữa đường** (Transport `IN_TRANSIT`), bắt đầu tại vị trí hiện tại (có thể tạo `Location` mới bằng LOC3/ROT3), kết thúc tại điểm xuất phát; lý do ≥ 10 ký tự (gửi qua `routeNote`) chính là yêu cầu gửi LM. Hiển thị lộ trình ghép trước/sau; lỗi `422 BACKUP_NOT_ANCHORED`, `409 IDENTICAL_CONTINGENCY_ROUTE`, `409 DOSSIER_NOT_APPROVED`, `409 RETURN_ROUTE_PLAN_EXISTS`, `409 TRANSPORT_NOT_IN_TRANSIT` |
| `SCR-F3-022`  | Chọn dịch vụ thuê ngoài cho chặng                | Đánh dấu thuê ngoài hoặc đổi về nội bộ, chọn provider phù hợp `transportMode`, nhập `note` (số chuyến bay/AWB/mã booking dịch vụ); xuất công khai `OutsourceSegmentDialog`                    |
| `SCR-F3-032`  | Bản đồ lộ trình tương tác (dùng chung)           | Icon theo loại điểm, mã màu trạng thái chặng, zoom/pan, click điểm xem chi tiết — xem mục 4.1                                                                                       |
| `SCR-F3-033`  | Xuất PDF lộ trình                                | Dialog chọn nội dung; tải blob từ `GET …/export?format=pdf`; lỗi vẫn trả JSON                                                                                                       |

Khuyên không có màn hình bổ sung: TS mở `LegalFeasibilityPanel` (`SCR-F3-012`) từ trang chi tiết lộ trình, vào trang đó từ `SCR-F3-001` (lọc `routePlanStatus=DRAFT`).

### Giao diện lập trình phụ trách

#### Lộ trình

| Hành động                              | Phương thức và đường dẫn | Role |
| -------------------------------------- | ----------------------------------------------------------------- | --- |
| Tạo lộ trình chính, dự phòng hoặc quay về | `POST /api/v1/transport-plans/{transportPlanId}/route-plans` | RC (PRIMARY, BACKUP, RETURN); LM (chỉ BACKUP) |
| Danh sách lộ trình của một TransportPlan | `GET /api/v1/transport-plans/{transportPlanId}/route-plans` | RC, LM, TS |
| Sửa lộ trình                           | `PUT /api/v1/route-plans/{routePlanId}` | RC (PRIMARY, BACKUP, RETURN); LM (chỉ BACKUP) |
| Hủy lộ trình                           | `POST /api/v1/route-plans/{routePlanId}/cancel` | RC; LM (chỉ BACKUP) |
| Xuất PDF lộ trình                      | `GET /api/v1/route-plans/{routePlanId}/export` | RC, LM |
| TS thẩm định pháp lý                   | `POST /api/v1/route-plans/{routePlanId}/legal-review` | TS (được phân công) |

#### Thuê ngoài và dữ liệu tra cứu

| Hành động                       | Phương thức và đường dẫn | Role |
| ------------------------------- | ---------------------------------------------------------------------------- | --- |
| Gán/gỡ thuê ngoài một chặng      | `PUT /api/v1/route-plans/{routePlanId}/segments/{routePlanRouteId}/outsourcing` | LM |
| Danh sách `Location`            | `GET /api/v1/locations` | RC, LM, TS |
| Danh sách `Route` master        | `GET /api/v1/routes` | RC, LM, TS |

Location/Route master và Geoapify (mục 4 của `api-contract/flow3.md`, đã gộp từ `additional-API.md`) được tích hợp như sau:

- **Khuyên sở hữu toàn bộ nhóm API này** trong `src/features/route-plan/**` và `src/shared/components/route-map/**`; Uyên/Dương chỉ dùng component hoặc dữ liệu public mà Khuyên export.
- `LOC1/LOC2` và `ROT1/ROT2` dùng trong route builder và RoutePlan detail. Coordinator, LM, TS được đọc theo quyền BE.
- `LOC3–LOC5` và `ROT3–ROT5` là phần quản trị master, chỉ hiện thao tác ghi cho `FLEET_ROUTE_COORDINATOR`; không mở nút CRUD cho LM/TS.
- `MAP1` autocomplete và `MAP2` reverse geocoding dùng trong form nhập địa điểm; `MAP3` dùng để vẽ tuyến trên `SCR-F3-032`. Đây là FE gọi trực tiếp Geoapify, không phải endpoint backend.
- `GET /api/v1/route-plans/{routePlanId}` phải trả tọa độ `fromLocation`/`toLocation` trong từng segment để FE gọi MAP3. FE không mock geometry, không gửi geometry hoặc tọa độ vào API Route.

Khuyên còn đọc (trong `services.ts` của `route-plan`, chỉ để chọn trong builder, không import từ feature khác): `GET /vehicles` (lọc `availableFrom/To` kèm `transportPlanId`, `minCapacity`, `transportMode=ROAD`), `GET /transport-providers` (chỉ `ACTIVE`), `GET /bookings/approved/{bookingId}` (lấy `totalHorses`, điểm đi/đến, `isInternational`) và `GET /route-plans/{id}` để nạp dữ liệu sửa.

Quy tắc tạo `segments[]` theo contract 9.1: gửi `routeId`, hoặc bộ ba `fromLocationId + toLocationId + transportMode`; chặng thuê ngoài gửi `outsourcing` và không gửi `vehicleIds`. Điểm dừng/BCP không phải mảng riêng mà là `Location` nối giữa hai chặng; UI có thể trình bày như "điểm dừng" nhưng khi gửi phải đổi thành hai chặng liên tiếp, thời gian dừng = chênh giữa `plannedArrivalAt` chặng trước và `plannedDepartureAt` chặng sau.

### File thuộc quyền sở hữu của Khuyên

```text
src/features/route-plan/**
src/shared/components/route-map/**
src/shared/constants/route-plan-status.ts
package.json, pnpm-lock.yaml        # chỉ Khuyên thêm thư viện bản đồ cho Flow 3
```

Khuyên xuất công khai để Dương gắn vào `RoutePlanDetailPage` (Dương không sửa nội dung bên trong):

```text
src/features/route-plan/components/ContingencyRoutesTab.tsx
src/features/route-plan/components/LegalFeasibilityPanel.tsx
src/features/route-plan/components/CancelRoutePlanDialog.tsx
src/features/route-plan/components/OutsourceSegmentDialog.tsx
```

Khuyên không sửa trực tiếp `RoutePlanDetailPage.tsx`, `TransportPlanDetailPage.tsx`, `router.tsx`, `route-config.ts`.

### 4.1. Bản đồ, timeline và hằng trạng thái RoutePlan dùng chung

> **Lý do:** Bản đồ lộ trình (`SCR-F3-032`) dùng chung cho tạo, xem và sửa (UC-33, 38, 39, 48). Để không có ba cách vẽ bản đồ, ba bản timeline và ba bộ nhãn trạng thái khác nhau, **Khuyên làm một lần**, Dương chỉ import. Bộ trạng thái RoutePlan tập trung vào một file giúp đổi một chỗ khi ERD thay đổi.

**File thuộc quyền sở hữu của Khuyên:**

```text
src/shared/components/route-map/**          # bản đồ, timeline, so sánh, badge, kiểu dữ liệu chặng
src/shared/constants/route-plan-status.ts   # enum, nhãn, màu, hàm điều kiện nút theo role + trạng thái
```

**Public API đề xuất (chốt ở Giai đoạn 1, không đổi tên sau khi Dương đã dùng):**

| Export                                                | Việc làm                                                                                                              |
| ----------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `<RouteMapViewer segments={...} highlightId? />`      | Bản đồ chỉ đọc: điểm xuất phát, dừng, BCP/cửa khẩu, trạm nghỉ, điểm đích; màu theo trạng thái chặng                   |
| `<RouteSegmentTimeline segments={...} />`             | Bảng timeline chặng: thứ tự, điểm đi/đến, km, ETA, phương tiện/nhân sự/provider, trạng thái chặng                      |
| `<RouteCompare left={...} right={...} />`             | So sánh hai tuyến cạnh nhau cho `SCR-F3-UX-004` (Dương dùng ở UC-48, Khuyên dùng ở UC-39)                             |
| `<RouteStatusBadge status={...} />`                   | Badge trạng thái lộ trình theo hằng tập trung                                                                         |
| `<ComplianceIndicator ... />`                         | Chỉ báo pháp lý theo chặng/quốc gia cho `SCR-F3-UX-005` (đọc từ `legalReview.blockedSegments`)                         |
| `ROUTE_PLAN_STATUS`, `canEditRoutePlan(role, status)`… | Hằng và hàm điều kiện nút; đổi bộ trạng thái chỉ sửa tại đây                                                           |

Kiểu dữ liệu chặng chung (khớp `Segment` ở contract 3.5; Khuyên chốt trước Giai đoạn 2):

```ts
type RouteSegment = {
  routePlanRouteId: string; // uuid
  sequenceNo: number;
  routeType: "PRIMARY" | "BACKUP" | "RETURN";
  fromLocation: LocationBrief;
  toLocation: LocationBrief;
  plannedDepartureAt: string;
  plannedArrivalAt: string;
  status: "PENDING" | "IN_PROGRESS" | "COMPLETED";
  isOutsourced: boolean;
  dwellAfterMinutes: number | null;
  // vehicles, outsourcing, driver, escort … theo contract 3.5
};
```

**Điều kiện hoàn thành:**

- Một nơi duy nhất vẽ bản đồ lộ trình, timeline chặng và nhãn trạng thái; Dương không tự vẽ lại.
- Thư viện bản đồ chọn và thêm một lần (đề xuất Leaflet + OpenStreetMap), có xử lý tọa độ `null` (điểm không có latitude/longitude vẫn hiển thị trong timeline, không làm vỡ bản đồ).
- Dùng được trên điện thoại (BR-004: Responsive Web), bản đồ thu gọn ở màn hình nhỏ.
- Có README ngắn trong thư mục và ví dụ dùng cho Dương.
- Dữ liệu mock cho `RoutePlanView` và `RouteSegment` để Dương dựng trang chi tiết/phê duyệt ngay từ Giai đoạn 1 khi API chưa sẵn sàng.

### Điều kiện hoàn thành

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công ở mọi màn hình.
- Builder: dữ liệu gửi đúng cấu trúc `segments[]`; `sequenceNo` liền từ 1; chặng sau bắt đầu tại điểm kết thúc của chặng trước (chặn trước khi gửi để giảm lỗi, BE vẫn kiểm `422 SEGMENT_NOT_CONTINUOUS`); `plannedArrivalAt` sau `plannedDepartureAt`.
- Không tự tính BR-033/BR-034: chỉ hiển thị `422 SEGMENT_REQUIRES_OUTSOURCING`, `VEHICLE_CAPACITY_EXCEEDED`, `SCHEDULE_CONFLICT`… kèm `errors[].field` đánh dấu đúng chặng; không chặn lưu nháp bằng quy tắc tự suy.
- Cổng đặt cọc: nút tạo lộ trình bị khóa/cảnh báo khi `TransportPlan.status ≠ APPROVED` (đọc từ dữ liệu TransportPlan), nhưng quyết định cuối là `422 DEPOSIT_REQUIRED` của BE.
- Chọn xe chỉ hiển thị xe `isAvailable = true` khi truyền khoảng thời gian; chặng thuê ngoài không có ô chọn xe, Driver, Escort; RoutePlan RETURN: BE cho chọn cả xe đang chở ngựa (`IN_USE`) và không báo trùng lịch với chặng chưa đi của primary, nên không tự lọc xe ở client; mọi lần gọi `GET /vehicles` trong builder đều truyền `transportPlanId` để xe đã chọn cho chặng khác của cùng plan vẫn hiện ra, một xe được chọn cho nhiều chặng (BE chỉ báo `VEHICLE_SCHEDULE_CONFLICT` khi trùng với TransportPlan khác); chuyển chặng sang thuê ngoài sẽ xóa các lựa chọn xe cũ ở client và hiển thị `clearedVehicles`/`clearedPersonnel` BE trả về (OS1).
- Provider chọn được phải `ACTIVE` và `supportedModes` chứa `transportMode` của chặng (BE trả `422 PROVIDER_MODE_MISMATCH`).
- `SCR-F3-010`: chỉ cho sửa khi `DRAFT` (theo `canEditRoutePlan`, kể cả sau khi TS báo không khả thi); gặp `409 ROUTE_LOCKED` hướng người dùng sang đổi lộ trình khẩn cấp (UC-48). RoutePlan RETURN chỉ có nút "Gửi thẩm định" sau khi LM duyệt (`409 RETURN_NOT_APPROVED`).
- `SCR-F3-011`: chặn hủy lộ trình không còn `DRAFT` (đã `CONFIRMED`, đang chạy) bằng cách ẩn nút theo `canCancelRoutePlan` **và** hiển thị lỗi BE; sau hủy cập nhật `routePlan`/`hasRoutePlan` theo giá trị BE trả. RoutePlan RETURN đã được LM duyệt không hủy được (`409 RETURN_ALREADY_APPROVED`).
- `SCR-F3-012`: `note` bắt buộc khi không khả thi; chặng bị chặn gửi bằng `blockedSegments` (số `sequenceNo`); chỉ TS được phân công mới thấy nút (BE `403` nếu sai). Khi khả thi, đọc `status = CONFIRMED`, `customerUploadEnabled` và `personnelAssignmentPhase2Enabled` từ response; khi không khả thi route giữ `DRAFT` và RC thấy lý do. Panel không giả định có dữ liệu theo từng quốc gia vì contract chỉ có `blockedSegments`.
- Lộ trình dự phòng/quay về: `routeType = BACKUP` hoặc `RETURN` áp cho mọi chặng, lý do ≥ 10 ký tự gửi qua `routeNote` (RETURN chỉ `SAVE_DRAFT`, TS chưa được báo cho tới khi LM duyệt); chỉ dùng trường của contract, không dùng `is_contingency`, `primaryRoutePlanId`, `replacesRoutePlanRouteId`. Backup đã tạo sẽ đưa CDos về `DRAFT` (hiển thị cảnh báo trước khi gửi); RETURN không đổi CDos lúc tạo, LM duyệt mới mở lại CDos.
- `SCR-F3-033`: xử lý phản hồi `application/pdf` bằng blob và tên tệp từ `Content-Disposition`; lỗi vẫn là JSON envelope.
- `UX-001` wizard là bố cục của `SCR-F3-008`, không thêm API.

---

## 5. Quy tắc tránh xung đột khi gộp mã

| File hoặc khu vực                                         | Người sở hữu duy nhất | Quy tắc                                                                                                          |
| --------------------------------------------------------- | --------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `src/app/router.tsx`                                      | Uyên                  | Dương và Khuyên không sửa trực tiếp                                                                              |
| `src/app/route-config.ts`                                 | Uyên                  | Tất cả đường dẫn Flow 3 được tích hợp tập trung                                                                  |
| `src/shared/components/AdminSidebar.tsx`                  | Uyên                  | Chỉ tích hợp sau khi đường dẫn của ba người đã thống nhất; bổ sung menu cho RC                                    |
| `src/features/fleet/**`, `src/features/personnel/**`      | Uyên                  | Hai người còn lại không chỉnh sửa                                                                                |
| `src/features/transport-plan/**`                          | Dương                 | Hai người còn lại không chỉnh sửa                                                                                |
| `src/features/route-view/**`                          | Dương                 | Ngoại lệ không có; component của Khuyên chỉ được gắn vào                                                         |
| `src/features/route-plan/**`                              | Khuyên                | Hai người còn lại không chỉnh sửa                                                                                |
| `TransportPlanDetailPage.tsx`                             | Dương                 | Uyên chỉ xuất `PersonnelAssignmentPanel`, Dương gắn vào tab Personnel                                                   |
| `RoutePlanDetailPage.tsx`                                 | Dương                 | Khuyên chỉ xuất các component công khai ở mục 4, Dương gắn vào                                                   |
| `PersonnelAssignmentPanel.tsx`                            | Uyên                  | Dương chỉ sử dụng, không sửa nội dung bên trong                                                                  |
| `ContingencyRoutesTab.tsx`, `LegalFeasibilityPanel.tsx`, `CancelRoutePlanDialog.tsx`, `OutsourceSegmentDialog.tsx` | Khuyên | Dương chỉ sử dụng, không sửa nội dung bên trong |
| `src/shared/components/route-map/**`                      | Khuyên                | Dương chỉ import public export, không sửa                                                                        |
| `src/shared/constants/route-plan-status.ts`               | Khuyên                | Mọi enum/nhãn/điều kiện nút RoutePlan chỉ sửa ở đây                                                              |
| `package.json`, `pnpm-lock.yaml`                          | Khuyên (cho Flow 3)   | Uyên/Dương cần thêm thư viện thì báo Khuyên để tránh xung đột lockfile                                           |

### Quy tắc import giữa các feature

- `transport-plan` được phép dùng `PersonnelAssignmentPanel` từ `personnel`.
- `route-view` được phép dùng component công khai của `route-plan` và `shared/components/route-map`.
- `route-plan`, `fleet`, `personnel` không import trang, hook hay service nội bộ của feature khác.
- `fleet` và `personnel` không import `route-plan`; dữ liệu chặng cho phân công đợt 2 lấy từ API `GET …/assignments`, không dùng component route của Khuyên.
- Việc gọi chéo dữ liệu (chọn xe, chọn đối tác, danh sách nhân viên, danh sách route plan theo plan, `bookings/approved`) được phép bằng **hàm GET nhỏ nằm trong `services.ts` của chính feature đang dùng**, không import `services.ts` của feature khác; mọi API ghi chỉ do owner của endpoint gọi.
- Không tạo một file `types.ts` hoặc `services.ts` chung cho toàn bộ Flow 3.
- Mọi lời gọi máy chủ đi qua `services.ts` của feature, không gọi trực tiếp thư viện HTTP trong component. Enum và DTO dùng đúng tên trong `api-contract/flow3.md`.
- Thành phần chỉ được chuyển vào `src/shared` khi có từ hai feature cùng sử dụng và đã chỉ định một người sở hữu.
- Nhánh và tiêu đề PR theo `RULESET.md` (dùng tiền tố `feat/`, không dùng `feature/`).

---

## 6. Thành phần dùng chung

Ba màn hình dùng chung sau không tạo thành feature riêng:

| Mã màn hình  | Thành phần                | Cách xử lý                                                                          |
| ------------ | ------------------------- | ----------------------------------------------------------------------------------- |
| `SCR-F3-034` | Hộp thoại xác nhận chung  | Dùng lại thành phần xác nhận hiện có trong `src/shared/components/common`/`ui`       |
| `SCR-F3-035` | Thông báo lỗi nghiệp vụ   | Dùng lại thành phần lỗi hoặc thông báo nổi hiện có; hiển thị `message` và `errors[]` |
| `SCR-F3-036` | Thông báo thành công      | Dùng lại hệ thống thông báo thành công hiện có (sonner)                              |

Nếu cần thay đổi thành phần dùng chung, cả nhóm phải chọn một người thực hiện thay vì ba người cùng sửa.

---

## 7. Thứ tự triển khai

### Giai đoạn 1 — Thống nhất điểm nối

1. Chốt tên năm feature và đường dẫn trang (bảng ở mục 7.1) để Uyên có thể nối router sớm.
2. Chốt các mã định danh truyền giữa trang: `bookingId`, `transportPlanId`, `routePlanId`, `routePlanRouteId`, `vehicleId`, `providerId`.
3. **Khuyên làm sớm nhất** `route-plan-status.ts` và bản `RouteMapViewer`/`RouteSegmentTimeline` dùng được (mock cũng được); đóng băng tên export và kiểu `RouteSegment` trước khi Dương gắn vào.
4. Dương tạo trước khung `RoutePlanDetailPage` và `TransportPlanDetailPage` với vị trí gắn component của Khuyên/Uyên.
5. Khuyên tạo trước tệp xuất rỗng cho bốn component công khai; Uyên tạo trước `PersonnelAssignmentPanel` bản khung.
6. Cả nhóm chốt các điểm còn mở ở mục 9 (C05, C29) nếu có ảnh hưởng thiết kế.

#### 7.1. Đề xuất đường dẫn trang (để chốt, Uyên là người nối vào `router.tsx`)

| Trang                                         | Đường dẫn đề xuất                                          | Role                | Feature          |
| --------------------------------------------- | ---------------------------------------------------------- | ------------------- | ---------------- |
| Danh sách booking đã duyệt                    | `/admin/approved-bookings`                                 | LM, RC, TS          | `transport-plan` |
| Chi tiết booking đã duyệt                     | `/admin/approved-bookings/:bookingId`                      | LM, RC, TS          | `transport-plan` |
| Danh sách TransportPlan                       | `/admin/transport-plans`                                   | LM, RC, TS          | `transport-plan` |
| Tạo TransportPlan                             | `/admin/transport-plans/new/:bookingId`                    | LM                  | `transport-plan` |
| Chi tiết TransportPlan (2 tab)                | `/admin/transport-plans/:transportPlanId`                  | LM, RC, TS          | `transport-plan` |
| Chi tiết lộ trình                             | `/admin/route-plans/:routePlanId`                          | RC, LM, TS          | `route-view` |
| Tạo lộ trình                                  | `/admin/route-plans/new/:transportPlanId`                  | RC                  | `route-plan`     |
| Sửa lộ trình                                  | `/admin/route-plans/:routePlanId/edit`                     | RC                  | `route-plan`     |
| Tạo/sửa lộ trình dự phòng hoặc quay về        | `/admin/route-plans/:routePlanId/contingency/new` (thêm `?type=RETURN` cho quay về) và `/…/:backupId/edit` | RC, LM (chỉ BACKUP) | `route-plan`     |
| Duyệt đổi lộ trình khẩn cấp (`SCR-F3-030`)    | `/admin/route-plans/:routePlanId/change-decision`          | LM                  | `route-view`     |
| Kích hoạt lộ trình quay về (`SCR-F3-031`)     | `/admin/route-plans/:routePlanId/return-activation`        | LM                  | `route-view`     |
| Phân công nhân sự                             | `/admin/personnel-assignment/:transportPlanId`             | LM                  | `personnel`      |
| Danh sách đối tác vận chuyển (đã nối router)  | `/transport-providers`                                     | LM                  | `fleet`          |
| Phương tiện: danh sách, thêm, chi tiết, sửa (đã nối router) | `/vehicles`, `/vehicles/new`, `/vehicles/:vehicleId`, `/vehicles/:vehicleId/edit` | RC, LM | `fleet` |
| Dashboard đội xe (tùy chọn)                   | `/admin/fleet-dashboard`                                   | RC, LM              | `fleet`          |

### Giai đoạn 2 — Phát triển song song

- Uyên làm trong `fleet` và `personnel`.
- Dương làm trong `transport-plan` và `route-view`; dùng `route-map` của Khuyên và `PersonnelAssignmentPanel` của Uyên.
- Khuyên làm trong `route-plan`, `shared/components/route-map` và `shared/constants/route-plan-status.ts`.
- Chỉ Uyên sửa bộ định tuyến và thanh điều hướng trung tâm.

### Giai đoạn 3 — Tích hợp

1. Dương gắn `ContingencyRoutesTab`, `LegalFeasibilityPanel`, `CancelRoutePlanDialog`, `OutsourceSegmentDialog` vào `RoutePlanDetailPage`; gắn `PersonnelAssignmentPanel` vào `TransportPlanDetailPage`.
2. Uyên thêm toàn bộ đường dẫn và mục điều hướng cho LM, RC và TS (kể cả Flow 2 TS menu hiện có).
3. Kiểm tra điều hướng: booking đã duyệt → tạo TransportPlan → tạo lộ trình → chi tiết lộ trình.
4. Kiểm tra điều hướng: chi tiết lộ trình → sửa/hủy/dự phòng/thuê ngoài → quay lại chi tiết.
5. Kiểm tra điều hướng: TS xác nhận khả thi (route `CONFIRMED`) → phân công đợt 2.
6. Kiểm tra điều hướng từ thông báo của Flow 8 tới đúng trang Flow 3 (`action_url`).
7. Kiểm tra quyền truy cập của từng vai trò LM, RC, TS và bảo đảm RC/TS chỉ vào được TransportPlan được phân công (BE trả `403`).

---

## 8. Thẻ kỹ thuật bổ sung nên có trên board

| Thẻ kỹ thuật                                                                 | Owner                 | Lý do không gắn riêng vào một UC                                            |
| ---------------------------------------------------------------------------- | --------------------- | ---------------------------------------------------------------------------- |
| Tích hợp router và sidebar Flow 3 (kể cả menu cho RC)                         | **Uyên**              | Dùng chung UC-32→48                                                          |
| Khung `RoutePlanDetailPage` và điểm gắn component                             | **Dương**             | Điểm tích hợp giữa UC-33/37/39/40/42 và UC-38/47                              |
| Khung `TransportPlanDetailPage` và điểm gắn tab nhân sự                       | **Dương**             | Điểm tích hợp giữa UC-34/35 và UC-36                                          |
| `PersonnelAssignmentPanel` contract                                           | **Uyên**              | Component dùng trong trang do Dương sở hữu                                    |
| Bốn component công khai của `route-plan`                                      | **Khuyên**            | Component dùng trong trang do Dương sở hữu                                    |
| Shared route-map + hằng `route-plan-status.ts` + thư viện bản đồ              | **Khuyên**            | Dùng cho UC-33, 38, 39, 48                                                |
| Cập nhật `flow3-screen-inventory.md`: thêm `SCR-F3-037` (có trong Figma), dialog `SCR-F3-040`/`041`, đổi `SCR-F3-031` thành "Kích hoạt lộ trình quay về"; sidebar RC/TS trỏ về `SCR-F3-001` | Cả nhóm chọn một người | Inventory chưa có mã cho các màn hình này |
| Confirmation/Error/Success components (`SCR-F3-034`→`036`)                    | **Owner của UC gọi component** | Tái sử dụng shared UI, không phải nghiệp vụ độc lập              |
| Notification Inbox                                                            | **Flow 8**            | Flow 3 chỉ cần `ActionUrl` (trong bảng Thông báo của contract) mở đúng trang                               |

---

## 9. Đồng bộ với DB V7 và điểm còn mở

**Nguyên tắc:** DB V7 là nguồn chuẩn → `api-contract/flow3.md` bám DB → FE bám contract. Những điểm UC/screen lệch DB nhưng đã chốt thì FE làm theo contract (bảng 9.1). Chỉ các điểm chưa chốt mới nằm ở 9.2 (mã `C…` là mã trong `api-contract/flow3.md` mục 1).

### 9.1. Đã chốt — FE làm theo DB/contract

| Chủ đề | FE làm |
| ------ | ------ |
| Báo giá, đặt cọc | **Không thuộc Flow 3** (thuộc Flow 6). Không làm `SCR-F3-004/007`, không có tab Quotation, không có `depositStatus`. `TransportPlan.status = APPROVED` (đã cọc) chỉ đọc; dev/test dùng dữ liệu seed hoặc mock. |
| TransportPlan | Chỉ các trường của bảng `TransportPlan`: `plannedStartAt/EndAt`, `estimatedDistanceKm`, `estimatedDurationMinutes`, `planningNote`. Không có `transportModeOptions`, không liên kết provider cấp plan. Tạo ra `DRAFT`, không có `action`. |
| RoutePlan status | `DRAFT/CONFIRMED/ACTIVE/COMPLETED/CANCELLED`. TS xác nhận khả thi → `CONFIRMED` (mở upload cho Customer, mở phân công đợt 2). **Bỏ UC-47, `SCR-F3-028/029`, menu "Route Approvals"**. Sau `CONFIRMED` không có thao tác sửa chặng/provider/xe. |
| Lộ trình chính/dự phòng/quay về | Chỉ có `RoutePlanRoute.route_type` (`PRIMARY/BACKUP/RETURN`). `RoutePlan.routeType` do BE **suy ra**; không có `primaryRoutePlanId`, `replacesRoutePlanRouteId`, `reason`, `is_contingency`. **Backup chỉ chứa đoạn thay thế** (ví dụ primary `A→B→C→D→E`, backup `C→D'→E`; bật backup ra `A→B→C→D'→E`), hai đầu phải nằm trên primary (BE trả `replacesSequenceNo`). Lý do lập backup/RETURN gửi qua `routeNote`. **BACKUP lập sẵn trước khi khởi hành**: tạo backup đưa CDos `IN_PREPARATION → DRAFT` (TS thẩm định lại), CDos đã qua `IN_PREPARATION` thì BE trả `409 DOSSIER_LOCKED`; giấy tờ Customer nộp luôn. **RETURN lập giữa đường** (Transport `IN_TRANSIT`): RC tạo bằng RP1, LM duyệt (EC2) mới mở lại CDos `APPROVED → DRAFT`, TS bổ sung giấy tờ, RP7 xác nhận và CDos tự chạy tới `APPROVED` (Customer không nộp thêm), LM kích hoạt (EC3), RC báo Driver (EC4). Thứ tự sự cố: primary → backup → RETURN (không giao nữa). Driver/Escort giữ nguyên, không phân công lại. |
| Thuê ngoài | Chặng chỉ có `transportProviderId` và `note` (số chuyến bay/AWB ghi vào `note`); không có `serviceType`, `providerReference`. Chỉ gán/gỡ khi RoutePlan `DRAFT` (RETURN `CONFIRMED`: đổi xe/provider qua EC3). |
| Trạng thái chặng | Không lưu: `PENDING/IN_PROGRESS/COMPLETED` do BE suy ra từ `actualDepartureAt/actualArrivalAt`. |
| Điểm dừng/BCP | Là `Location` nối hai chặng, `dwellAfterMinutes` do BE tính; UI "thêm điểm dừng" khi gửi đổi thành hai chặng liên tiếp. |
| Xe | Công ty chỉ có xe ROAD: ẩn `transportMode`, gửi `ROAD`, list lọc `transportMode=ROAD`. Trạng thái `AVAILABLE/ASSIGNED/IN_USE/MAINTENANCE/INACTIVE`; nhãn "In transit" ứng với `IN_USE`. |
| Danh sách lộ trình (RC "Route Plans List", TS "Legal Feasibility Feedback") | Dùng lại `SCR-F3-001`: `GET /bookings/approved` với bộ lọc `routePlanStatus`/`hasRoutePlan`/`hasComplianceDossier`/`complianceDossierStatus` (AB1 đã trả tóm tắt `routePlan` và `complianceDossier`); không có và không cần `GET /route-plans` toàn cục. Chi tiết dùng RP2/RP3. |
| ID | Tất cả ID là `uuid` (kiểu `string` trong TypeScript), không dùng `number`. |
| Location/Route master | RC tạo/sửa/xóa trực tiếp trên bản đồ (`LOC3–5`, `ROT3–5`), **không cần screen riêng**. |
| Audit | DB V7 chưa có bảng audit cho TransportPlan/RoutePlan/Vehicle; FE vẫn gửi `updateReason`/`reason` theo contract, không có màn hình xem lịch sử. |
| Lỗi | Rẽ nhánh theo `errorCode` (UC-35 yêu cầu `400`, contract trả `409 PLAN_LOCKED`). |
| Ngoài phạm vi | Driver tự chọn đường tránh < 50 km / < 1 giờ (Flow 4); Notification Inbox (Flow 8); `UX-002` lịch nhân sự (không làm); `UX-007` thẻ năng lực đối tác (thiếu dữ liệu); `UX-009` panel chi phí (không còn báo giá); `UX-003` chỉ làm nếu gom số liệu từ `GET /vehicles`. |

### 9.2. Còn mở (đang chờ BE/team)

| ID | Nội dung | FE xử lý tạm |
| -- | -------- | ------------ |
| C05 | Hai nơi lưu phân công đợt 1 (`BookingEmployeeAssignment` và `EmployeeTransportPlan`). | FE chỉ dùng PS1/PS2/PS5. |
| C29 | Ai chuyển `Transport` sang `READY`. | Không có thao tác FE; chỉ đọc `transport.status`. |
| C25, C20, C21, C22 | Khóa đổi trạng thái xe `ASSIGNED`; unique `tax_code`; quy ước mã `RP-`/`TR-`; `409` thay `400`. | Làm theo contract hiện tại. |

Tất cả trang phải gọi máy chủ qua `services.ts` của feature, không gọi trực tiếp thư viện HTTP. Enum và DTO dùng đúng tên trong `api-contract/flow3.md`; không dùng `is_contingency`, `QUOTED_PENDING_DEPOSIT`, `DEPOSIT_PENDING/DEPOSIT_PAID`, `IN_TRANSIT` (xe), `serviceType`, `transportModeOptions` trong code mới.


---

## 10. Luồng hoạt động của Flow 3

### 10.1. Tổng quan theo thời gian

```text
[LM]  Booking APPROVED ─► tạo TransportPlan (DRAFT)
        │
        ▼   (ngoài Flow 3: Customer đồng ý + đặt cọc ─► TransportPlan APPROVED)
[LM]  phân công đợt 1: TS + RC
        ├─► [TS] Apply Template ─► ComplianceDossier DRAFT          (F2)
        └─► [RC] lập RoutePlan PRIMARY (DRAFT) [+ BACKUP]
                    │
                    ▼
              [TS] thẩm định pháp lý
                ├─ không khả thi ─► [RC] sửa lộ trình, gửi lại
                └─ khả thi ─► RoutePlan CONFIRMED, CDos IN_PREPARATION
                                │  (Customer upload giấy tờ ─ Flow 2)
                                ▼
[LM]  phân công đợt 2: Driver + Escort theo từng chặng
        │
        ▼   Flow 4 (khởi hành, RoutePlan ACTIVE)
        └─ khi cần đổi lộ trình khẩn cấp (UC-48):
             BACKUP (lập sẵn từ trước):
               [RC] gửi yêu cầu (EC1) ─► [LM] duyệt (EC2) ─► BACKUP ACTIVE
             RETURN (lập giữa đường):
               [RC] tạo RoutePlan RETURN (RP1, SCR-F3-014) ─► [LM] duyệt (EC2, SCR-F3-030), CDos mở lại DRAFT
                 ─► [RC] soạn lộ trình + [TS] bổ sung giấy tờ ─► [TS] xác nhận (RP7), CDos tự chạy tới APPROVED
                 ─► [LM] kích hoạt, báo Customer (EC3, SCR-F3-031) ─► [RC] báo Driver (EC4, SCR-F3-041)
```

### 10.2. Driver và Escort

Flow 3 **không có màn hình FE** cho Driver/Escort. Họ chỉ nhận thông báo (`Notification` loại `ROUTE`, do PS3/PS4 tạo; thêm EC2 cho BACKUP và EC4 cho RETURN) qua Notification inbox (Flow 8), và xem lịch được giao qua PS2 `GET /transport-plans/{id}/assignments` (chỉ plan của mình); màn hình dùng thực tế thuộc Flow 4.

### 10.3. Customer

Flow 3 không có màn hình Customer. Customer chỉ nhận thông báo (`Notification` do TP4, RP7 tạo; thêm EC2 cho BACKUP và EC3 cho RETURN); việc đồng ý, đặt cọc và upload giấy tờ nằm ở Flow 1, Flow 2, Flow 6.
