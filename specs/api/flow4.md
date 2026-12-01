# API Contract — Flow 4: Theo dõi hành trình, nhật ký sức khỏe ngựa & bàn giao chặng

> **Căn cứ:** Physical ERD **V8** (`dbdiagram/racehorse_transport_physical_erd_final_v8.dbml`: `HorseHealthLog`, `HandoverRecord`, `Transport`, `TransportPlan`, `RoutePlan`, `RoutePlanRoute`, `RoutePlanRouteVehicle`, `Route`, `Location`, `TransportProvider`, `Vehicle`, `Employee`, `Customer`, `Account`, `Booking`, `BookingHorse`, `Horse`, `IncidentReport`, `ComplianceDossier`, `Notification`, `AccountNotification`, `OutboxMessage`) + UC-49, UC-51, UC-52, UC-53, UC-54 (`use-case/use-case-details/flow4/`) + UC-62 (file nằm ở `flow6/` nhưng screen gom vào "Flow 4+62") + `screen/flow4-flow62-screen-inventory.md` + **business rule BR-044 … BR-049** (`business/business-rules.md`, họp 14–15/10/2026) + quy ước của `api-contract/flow1.md`, `flow2.md`, `flow3.md`, `flow6.md`.
>
> **Nguyên tắc:** DB V8 là nguồn chuẩn. **Mọi enum trong contract dùng đúng giá trị DB V8, không tự thêm giá trị.** UC/screen/BR ghi khác DB thì contract theo DB và ghi vào bảng [Enum lệch DB](#enum--giá-trị-trong-uc--screen-lệch-db-v8--đọc-trước). Cái gì DB V8 chưa hỗ trợ thì gom ở bảng [Việc DB phải làm](#việc-db-phải-làm-v9-đã-chốt) và đánh dấu **⏳** ở mọi chỗ dùng.
>
> **Cập nhật 15/10/2026 (áp BR-044…BR-049 và các quyết định của team):** chỉ còn các block ở bảng [Việc DB phải làm](#việc-db-phải-làm-v9-đã-chốt). Block cũ B-01 (lịch sử chặng) và B-02 (GPS) đã giải quyết, đã xóa khỏi tài liệu. **Ngay dưới là mục [API của flow cũ phải sửa](#api-của-flow-cũ-phải-sửa-do-đổi-business-rule-15102026--be-đọc-trước):** BR-048 (`EXTRA`, BACKUP không đụng hồ sơ) và việc `TransportPlan` trỏ tới `Location` làm một số API Flow 1, 2, 3, 6 đổi; contract các flow đó chưa sửa, BE đọc mục này. **Transport Plan vẫn do LM bấm Tạo như flow cũ** (team chốt lại 16/10, không sinh lúc Booking `APPROVED`).
>
> **Phạm vi:** UC-49 (xem tiến độ), UC-51 (ghi nhật ký sức khỏe), UC-52 (ảnh & ghi chú), UC-53 (vị trí GPS), UC-54 (xem sức khỏe ngựa), UC-62 (biên bản bàn giao chặng). **UC-50 (cập nhật trạng thái chặng) đã chuyển `NOT_USE` nên không có API.** `screen/flow4-screen-inventory.md` đang rỗng; screen dùng là `flow4-flow62-screen-inventory.md`. Không nằm trong file này: UC-55/56/57 (báo cáo sự cố, Flow 5), UC-28a (nộp chứng từ kiểm dịch, Flow 2 mục 12), UC-63 (khiếu nại), UC-65 (email hoàn tất), UC-67 (hóa đơn `FINAL`), Notification Inbox (Flow 8). Các nút trên Escort Home dẫn tới những UC này chỉ là điều hướng.
>
> **Đánh số Flow:** DB V8 đặt `HandoverRecord`, `HorseHealthLog` dưới nhãn "FLOW 3 - EXECUTION" và nhóm sự cố dưới "FLOW 4 - INCIDENT". Contract này theo **tên thư mục use case** (Flow 4 = UC-49…UC-54, cộng UC-62).
>
> **Thông báo:** Flow 4 không có endpoint thông báo. HL1, HL2, HO3, HO5, HO6, GP3 phải tự ghi `Notification`; xem [bảng Thông báo](#thông-báo-mà-be-tự-ghi-trong-các-api-không-có-endpoint--be-đọc-trước).
>
> **Các điểm mở đều đã chốt (16/10):** **O-F4-33** (xe đã đi qua điểm rẽ rồi mới chuyển sang BACKUP: BE không kiểm vị trí xe, chặng primary đã đi giữ làm lịch sử, BACKUP nối tiếp từ điểm rẽ, X13) và **O-F4-34** (TP1 khớp `Location` theo toạ độ Booking trong bán kính **100 m**, không có thì BE **tự tạo** `Location` `OTHER`, X2, X14) đều theo đề xuất của contract. Chi tiết ở bảng [Điểm còn mở](#điểm-còn-mở-cần-team-chốt).
>
> **Đổi nghiệp vụ 19/10/2026 (mốc thời gian chặng & bàn giao):** giờ ký biên bản là mốc kết thúc chặng trước = bắt đầu chặng sau (ai giữ ngựa lúc nào thì chịu trách nhiệm lúc đó); một Driver chạy liền hai chặng thì **miễn biên bản**; ở ranh giới **cần biên bản** chỉ giờ ký quyết định (GPS **không** ghi giờ gì); ở ranh giới miễn biên bản (cùng Driver) GPS 500 m ghi giờ đến **tạm**, Driver có thể ghi đè bằng API mới **HO7**. Popup ở điểm cuối chặng hiện **một** lựa chọn theo `handoverRequired` (gợi ý tạo biên bản, hoặc nhắc cập nhật giờ đến). Mục [Đổi nghiệp vụ mốc thời gian chặng & bàn giao](#đổi-nghiệp-vụ-mốc-thời-gian-chặng--bàn-giao-19102026--be-đọc-trước) ghi BE `pegaxus-dev` đang làm gì và phải sửa gì. O-F4-36, O-F4-37, O-F4-38, O-F4-39, O-F4-40 đã chốt 19/10; **không còn điểm nào chưa chốt.**

---

## Mục lục

- [Đổi nghiệp vụ mốc thời gian chặng & bàn giao](#đổi-nghiệp-vụ-mốc-thời-gian-chặng--bàn-giao-19102026--be-đọc-trước) (OT4, GP2, HO3, HO5, **HO7 mới**, Mục 8.5; việc BE phải sửa)
- [API của flow cũ phải sửa do đổi business rule](#api-của-flow-cũ-phải-sửa-do-đổi-business-rule-15102026--be-đọc-trước) (Flow 1 B1, B5, object `Booking`; Flow 2 D1, D2, D7, K1; Flow 3 TP1, TP3, TP4, AB2, RP1, RP4, RP7, EC1, EC2, EC3; Flow 6 IV1–IV12)
- [Enum / giá trị trong UC & Screen lệch DB V8](#enum--giá-trị-trong-uc--screen-lệch-db-v8--đọc-trước)
- [Việc DB phải làm (V9, đã chốt)](#việc-db-phải-làm-v9-đã-chốt)
- [Điểm còn mở cần team chốt](#điểm-còn-mở-cần-team-chốt)
- [Field BE tính khi trả response](#field-be-tính-khi-trả-response-không-lưu-db--be-đọc-trước)
- [Thông báo mà BE tự ghi](#thông-báo-mà-be-tự-ghi-trong-các-api-không-có-endpoint--be-đọc-trước)
- [0. Quy ước chung](#0-quy-ước-chung)
- [1. Tài liệu khác cần cập nhật](#1-tài-liệu-khác-cần-cập-nhật)
- [2. Quy tắc nghiệp vụ & state machine](#2-quy-tắc-nghiệp-vụ--state-machine)
- [3. Object dùng chung](#3-object-dùng-chung)
- [4. Xem tiến độ hành trình (UC-49)](#4-xem-tiến-độ-hành-trình-uc-49)
- [5. Xem sức khỏe ngựa (UC-54)](#5-xem-sức-khỏe-ngựa-uc-54)
- [6. Ghi nhật ký sức khỏe & ảnh (UC-51, UC-52)](#6-ghi-nhật-ký-sức-khỏe--ảnh-uc-51-uc-52)
- [7. Theo dõi vị trí GPS (UC-53)](#7-theo-dõi-vị-trí-gps-uc-53)
- [8. Biên bản bàn giao chặng (UC-62)](#8-biên-bản-bàn-giao-chặng-uc-62)
- [9. Mapping UC → API](#9-mapping-uc--api)

---

## Đổi nghiệp vụ mốc thời gian chặng & bàn giao (19/10/2026) — BE đọc trước

Team chốt lại cách ghi `actual_departure_at` / `actual_arrival_at` của từng `RoutePlanRoute` và khi nào phải lập biên bản bàn giao. **Mục đích: xác định ai chịu trách nhiệm ngựa trong từng khoảng thời gian**, nên **giờ ký biên bản là mốc chính thức**; GPS và nút của Driver chỉ ghi giờ ở ranh giới **miễn biên bản** (cùng một Driver chạy suốt); ranh giới **cần biên bản** thì chỉ giờ ký quyết định, GPS tuyệt đối không ghi. Mục này gồm: quy tắc (M1–M9), việc BE `pegaxus-dev` (commit `0dcf321`, kéo về 19/10) phải sửa, và một ví dụ theo thời gian. Request/response chi tiết nằm ở OT4 (Mục 4), GP2 (Mục 7), HO3, HO5, **HO7 (API mới)** và Mục 8.5 (Mục 8).

**Không cần cột DB mới.** Cột `RoutePlanRoute.status` đã có (migration `20261016090000_AddFlow4Schema`).

### Quy tắc

| #  | Quy tắc |
| -- | ------- |
| M1 | **Mọi chặng đều phải có `actual_departure_at` và `actual_arrival_at`**, kể cả khi một Driver chạy suốt nhiều chặng. |
| M2 | **Miễn biên bản khi cùng một người.** Ranh giới đầu (`PICKUP`) và cuối (`DELIVERY`) **luôn** phải lập biên bản (một bên là Customer). Ranh giới giữa: chặng `from` và chặng `to` cùng một Driver (`driver_employee_id` trùng) thì **miễn biên bản** (`handoverRequired = false`); khác Driver, hoặc một trong hai chặng thuê ngoài, thì **bắt buộc** (`handoverRequired = true`). Người đi suốt 5 chặng thì chỉ có biên bản `PICKUP` và `DELIVERY`. (O-F4-36) |
| M3 | **Geofence 500 m, phân theo `handoverRequired`.** Driver gửi GP2 vào bán kính 500 m quanh điểm cuối của chặng đang đi. **(a) Ranh giới miễn biên bản (`handoverRequired = false`, cùng Driver):** BE tự ghi `actual_arrival_at` của chặng đó **(tạm)** nếu còn `null` (phòng Driver quên) và ghi luôn `actual_departure_at` chặng kế (M8); GP2 báo cho FE (field `arrival`, **chỉ đúng một lần**) để FE mở popup **Cập nhật giờ đến** (M4). **(b) Ranh giới cần biên bản (`handoverRequired = true`, gồm đầu và cuối chuyến):** BE **không ghi bất kỳ giờ nào**; `actual_arrival_at` chặng `from` và `actual_departure_at` chặng `to` chỉ do giờ ký (HO5) ghi. GP2 vẫn trả `arrival` (với `arrivalAt = null`) mỗi lần gọi khi xe còn trong 500 m; FE mở popup **gợi ý Tạo biên bản** (M5) **một lần** cho mỗi `fromRoutePlanRouteId`. Popup có **một** lựa chọn theo `handoverRequired`, không hiện cả hai, và **không có chỗ nào khác để mở lại** (tạo biên bản vẫn làm ở tab Handover, M5). |
| M4 | **Lựa chọn 1: Cập nhật giờ đến (HO7)**, chỉ khi `handoverRequired = false`. Driver bấm: `actual_arrival_at` của chặng `from` **bị ghi đè bằng giờ server lúc bấm** (mới và chính xác hơn giờ GPS tự ghi), `actual_departure_at` của chặng `to` = cùng giá trị. Chỉ bấm được khi xe **còn trong 500 m** và popup còn mở. Popup này là **nhắc Driver cập nhật giờ đến** và chỉ áp dụng khi **một Driver đi xuyên suốt**: popup **tự biến mất khi xe sắp ra khỏi 500 m**, và trước đó hiện thông báo kèm thanh đếm ngược theo giây ước tính ra tới 500 m (tốc độ xe) "Giờ đến sẽ được cập nhật mặc định khi xe rời khu vực kết thúc chặng này" (FE tự tính theo vị trí xe, O-F4-39). Driver có bấm thì giờ đến chặng trước và giờ đi chặng sau **cùng một giá trị**, đồng bộ với cách biên bản ghi giờ ký (M6). Driver **đóng popup** (FE không có nút nào khác để cập nhật giờ đến) hoặc **đi ra khỏi 500 m** thì **khóa**: giữ giờ GPS đã tự ghi lúc vào 500 m làm giờ chính thức, HO7 gọi muộn trả `409 ARRIVAL_LOCKED`. Lý do: để Driver không thể quên rồi cập nhật muộn khi giờ đó đã không còn đúng với lúc xe tới. (O-F4-38) |
| M5 | **Lựa chọn 2: Tạo biên bản (HO3 `startNow = true` → `IN_PROGRESS`)**, **bắt buộc** khi `handoverRequired = true` (có người tiếp nhận mới). **Biên bản là cổng giữa hai chặng:** hai bên ký rồi bấm hoàn tất (HO5) thì chặng sau mới mở; chưa `COMPLETED` thì chặng cũ chưa kết thúc (`IN_TRANSIT`) và chặng sau chưa bắt đầu (`PLANNED`, `actual_departure_at = null`). Popup lúc vào 500 m (chỉ hiện khi `handoverRequired = true`) chỉ **gợi ý** tạo biên bản; Driver lỡ đóng popup vẫn tạo được từ tab **Handover** của Ongoing Transport (hoặc thẻ chặng ở Tab 2) nhờ `canCreate`. Loại biên bản: `PICKUP` / `DELIVERY` (Customer ↔ Driver), `TRANSFER` (Driver ↔ Driver), `BORDER_HANDOVER` (Driver ↔ Driver tại cửa khẩu hoặc trạm kiểm dịch), `CARRIER_HANDOVER` ⏳ B-03 (có bên `PROVIDER`). **Vòng đời:** Driver/Escort được phân công **tự tạo được** (HO3 `startNow = true` → `IN_PROGRESS` ngay), không cần chờ ai lên lịch. LM, RC, TS **có thể** lên lịch trước (HO3 `startNow = false` → `PLANNED`, không bắt buộc) để giúp Driver; khi đó Driver bấm **Bắt đầu** (HO4) → `IN_PROGRESS`. Sau đó nhập kiểm đếm (sức khỏe ngựa, chứng từ, thiết bị); bấm **Hoàn tất** (HO5) thì `COMPLETED`, chỉ khi **còn trong 500 m** quanh điểm bàn giao và **đủ chữ ký hai bên**. `PLANNED` không hoàn tất thẳng được (phải HO4 trước). Nơi chính để tạo/bắt đầu biên bản là tab **Handover**; popup chỉ gợi ý. |
| M6 | **Giờ ký là mốc chuyển trách nhiệm.** Khi HO5 thành công, `T = completed_at`: `actual_arrival_at` chặng `from` **= T** và `actual_departure_at` chặng `to` **= T**, **ghi bằng `T`** (ranh giới cần biên bản không có giờ GPS hay giờ Driver ghi trước, M3). Như vậy giờ kết thúc chặng trước = giờ bắt đầu chặng sau = giờ ký; khoảng từ giờ ký này tới giờ ký sau là thời gian Driver đó chịu trách nhiệm ngựa. **Đảo quy tắc cũ** ("GPS ưu tiên, biên bản chỉ là fallback", BR-045, O-F4-01). |
| M7 | **Đầu và cuối chuyến cũng theo giờ ký:** `PICKUP` → `Transport.actual_departure_at = T` (kể cả khi đã có giá trị); `DELIVERY` → `Transport.actual_arrival_at = T` và `completed_at = T`. GPS **không** ghi giờ ở ranh giới đầu và cuối (luôn cần biên bản, M3). |
| M8 | **Cùng Driver, chặng sau bắt đầu theo chặng trước.** Với ranh giới miễn biên bản, mọi lần BE ghi `actual_arrival_at` của chặng `from` (GPS tự ghi ở M3 hoặc Driver bấm HO7 ở M4) thì **ghi luôn** `actual_departure_at` của chặng `to` bằng đúng giá trị đó. Nếu không, chặng `to` không bao giờ có `actual_departure_at` (chỉ HO5 mới ghi) và geofence M3 không chạy cho chặng đó. |
| M9 | **Trạng thái chặng (BR-046):** `PLANNED` khi chưa có `actual_departure_at`; `IN_TRANSIT` khi có `actual_departure_at` và **chưa có** `actual_arrival_at`; `COMPLETED` khi có `actual_arrival_at`. Vì ranh giới cần biên bản chỉ có giờ đến sau khi ký (M3), nên **chặng chưa xong = chưa có `actual_arrival_at`** và Transport luôn có đúng một chặng `IN_TRANSIT` (BR-046). (O-F4-37) |

### BE `pegaxus-dev` (`0dcf321`) phải sửa gì

| #  | Chỗ trong BE | Hiện tại | Phải sửa |
| -- | ------------ | -------- | -------- |
| 1  | `HandoverService/CompletionEffects.cs:72-73` (`ApplyEffectsAsync`) | `from.ActualArrivalAt` và `to.ActualDepartureAt` chỉ ghi khi đang `null` (giữ giờ GPS) | Ghi đè **vô điều kiện** bằng `now` (M6). Ghi luôn `status` chặng (M9) |
| 2  | `CompletionEffects.cs:78` và `:85` | `Transport.ActualDepartureAt` và `Transport.ActualArrivalAt` chỉ ghi khi `null` | `PICKUP` và `DELIVERY` ghi đè bằng `now` (M7) |
| 3  | `CompletionEffects.cs:36` (`ValidateBoundary`), gọi từ `Creation.cs:56` và `Completion.cs:37` | `TRANSFER`/`BORDER_HANDOVER` hợp lệ cả khi `from.DriverEmployeeId == to.DriverEmployeeId` (cùng một người giao cho chính mình) | Từ chối `422 HANDOVER_NOT_REQUIRED` ở HO3 (và kiểm lại ở HO5) (M2) |
| 4  | `Common/TransportItinerary.cs:109` (`CanCreate`), record `Boundary`; `TransportService/Response.cs:78` (`HandoverBoundary`) | Chưa có khái niệm miễn biên bản: ranh giới giữa luôn `allowedHandoverTypes = ["TRANSFER","BORDER_HANDOVER"]` | Thêm `handoverRequired`, `arrivalAt`, `createModes` (Mục 3.5). Ranh giới miễn biên bản: `allowedHandoverTypes = []`, `canCreate = false` |
| 5  | Chưa có | Không có API để Driver ghi đè giờ đến | Thêm **HO7** `POST /transports/{transportId}/segments/{routePlanRouteId}/arrival` (M4) |
| 6  | `LocationTrackingService/Locations.cs:35-45` (geofence GP2) | Ghi `ActualArrivalAt` cho chặng **đã có** `ActualDepartureAt` ở **mọi** ranh giới (kể cả cần biên bản). Chặng 2 trở đi của một Driver chạy suốt **không bao giờ có** `ActualDepartureAt` (chỉ HO5 ghi) nên geofence không chạy | **Chỉ ghi khi ranh giới sau chặng miễn biên bản** (M3a), và ghi luôn `actual_departure_at` chặng kế (M8). Ranh giới cần biên bản (kể cả cuối chuyến): **không ghi gì**. GP2 trả thêm `arrival` kèm `arrivalAt` (`null` khi cần biên bản), `handoverRequired`, `location`, `radiusMeters`, `existingHandover` (Mục 7, GP2) |
| 7  | `Common/TransportItinerary.cs:20` (`StatusOf`), `:70` (`Current`); `LocationTrackingService/Journey.cs:35` (`SegmentStatus`), `:37` (`CurrentSegment`) | `COMPLETED` ngay khi có `actual_arrival_at` | **Không cần sửa logic** (M9): sau khi #6 sửa, giờ đến chỉ có khi ranh giới đã xong, nên lúc nào cũng có đúng một chặng `IN_TRANSIT` và `currentSegment` không bị `null`. Chỉ cần kiểm lại sau #6 |
| 8  | Cột `RoutePlanRoute.status` | Migration đã thêm cột nhưng service **không ghi** (chỉ backfill một lần); mọi nơi suy từ hai cột thời gian | Hoặc ghi cột tại HO5, HO7, GP2 cùng lúc với giờ và đọc cột, hoặc tiếp tục suy theo M9. **Đừng để cột và API lệch nhau** |
| 9  | `CompletionEffects.cs:98`; `VehicleService/Service.cs:190`; `PersonnelAssignmentService/Service.cs:165`, `:168`, `:293` | Dùng `ActualArrivalAt == null` làm điều kiện "chặng chưa xong" (kiểm trùng lịch Driver/xe, xe còn bận) | **Không cần sửa**: giờ đến chỉ có khi ranh giới đã xong (M3), nên `ActualArrivalAt == null` vẫn đúng là "chặng chưa xong" |
| 10 | Test: `Pegaxus.Service.Test/Handover/HandoverCompletionTests.cs:72` (`Complete_PreservesGpsArrivalAndExistingDepartureTimes`); `LocationTracking/LocationTrackingTests.cs:64` | Khẳng định quy tắc cũ (HO5 giữ giờ GPS) | Đảo lại theo M6; thêm test cho M2, M3 (GPS **không** ghi giờ ở ranh giới cần biên bản), M4, M8 |
| 11 | `HandoverService/Completion.cs:28`; `Mapping.cs:28-32` (`availableActions`) | HO5 chấp nhận cả `PLANNED` lẫn `IN_PROGRESS`; `PLANNED` còn trả `COMPLETE` trong `availableActions` | HO5 chỉ nhận `IN_PROGRESS`, `PLANNED` → `409 INVALID_HANDOVER_STATUS`; `PLANNED` có `availableActions = ["START","CANCEL"]` |
| 12 | `Completion.cs` (`CompleteAsync`), `Request.cs` (request HO5), `Response.cs` (`HandoverRecord`) | Không kiểm vị trí lúc hoàn tất | HO5 nhận thêm `latitude`, `longitude`; khoảng cách tới điểm bàn giao của ranh giới (`toLocation` chặng `from`, hoặc `fromLocation` chặng 1 với `PICKUP`, `toLocation` chặng cuối với `DELIVERY`) ≤ `TrackingOptions.GeofenceRadiusMeters` (500) nếu không `422 NOT_IN_HANDOVER_RADIUS`; `OTHER` không kiểm. `HandoverRecord` trả thêm `geofence` (Mục 3.9) |
| 13 | `HandoverService/Creation.cs:25`; `Pegaxus.API/Extensions/JwtExtensions.cs:157` (`HandoverOperatorPolicy`); `Common/TransportItinerary.cs:109` (`CanCreate`) | `TRANSPORT_SPECIALIST` không tạo được; `!StartNow` chỉ cho `IsManager` (LM, RC) | Cho TS gọi HO3 nhưng **chỉ `startNow = false`** (`startNow = true` → `403 FORBIDDEN`); TS vẫn không gọi HO4, HO5. Thêm `createModes` vào `HandoverBoundary` (Mục 3.5) |

### Ví dụ: Driver A chạy chặng 1; Driver B chạy chặng 2 và 3; chặng 3 giao cho Customer

| Giờ   | Sự kiện | Ghi vào DB |
| ----- | ------- | ---------- |
| 06:30 | A và Customer ký `PICKUP` (HO5) | `Transport.actual_departure_at = 06:30`; chặng 1 `actual_departure_at = 06:30`, `IN_TRANSIT` |
| 11:58 | Xe A vào 500 m điểm cuối chặng 1 (GP2). Chặng 1 → 2 khác Driver nên `handoverRequired = true` | **BE không ghi gì**: chặng 1 `actual_arrival_at = null`, **vẫn `IN_TRANSIT`**. GP2 trả `arrival` (`arrivalAt = null`, `handoverRequired = true`); FE mở popup **chỉ gợi ý Tạo biên bản**, A chọn (HO3, `IN_PROGRESS`); nếu A đóng popup thì vẫn tạo được ở tab Handover |
| 12:10 | A và B ký `TRANSFER` (HO5) | Chặng 1 `actual_arrival_at = 12:10`, chặng 2 `actual_departure_at = 12:10`; chặng 1 `COMPLETED`, chặng 2 `IN_TRANSIT`. A chịu trách nhiệm 06:30 → 12:10 |
| 15:40 | Xe B vào 500 m điểm cuối chặng 2 (GP2). Chặng 2 → 3 cùng B nên `handoverRequired = false` | Chặng 2 `actual_arrival_at = 15:40` (tạm) **và** chặng 3 `actual_departure_at = 15:40` (M8); chặng 2 `COMPLETED`, chặng 3 `IN_TRANSIT`. GP2 trả `arrival` có `handoverRequired = false`; FE mở popup **chỉ nhắc Cập nhật giờ đến**, B chọn |
| 15:46 | B bấm (HO7), còn trong 500 m | Chặng 2 `actual_arrival_at = 15:46`, chặng 3 `actual_departure_at = 15:46` |
| 19:00 | Xe B vào 500 m điểm cuối chặng 3 (GP2) | **BE không ghi gì** (ranh giới cuối luôn cần biên bản): chặng 3 và `Transport` chưa có `actual_arrival_at`, chặng 3 vẫn `IN_TRANSIT`. Popup chỉ **gợi ý Tạo biên bản** |
| 19:12 | B và Customer ký `DELIVERY` (HO5) | Chặng 3 `actual_arrival_at = 19:12`, `Transport.actual_arrival_at = completed_at = 19:12`, Transport `COMPLETED`. B chịu trách nhiệm 12:10 → 19:12 |

Nếu ở 15:40 B đóng popup, hoặc không bấm gì (khi xe sắp ra khỏi 500 m popup chuyển thành thông báo đếm ngược rồi tự biến mất) thì không cập nhật được nữa (HO7 gọi muộn trả `409 ARRIVAL_LOCKED`); chặng 2 giữ `actual_arrival_at = 15:40`, chặng 3 giữ `actual_departure_at = 15:40`.

---

## API của flow cũ phải sửa do đổi business rule (15/10/2026) — BE đọc trước

Business rule mới (BR-048 và các quyết định team 14–15/10) làm một số API ở Flow 1, 2, 3, 6 không còn đúng. **Ngày 16/10 team chốt lại: Transport Plan KHÔNG sinh lúc Booking `APPROVED`; LM vẫn bấm Tạo (TP1) như flow cũ**, nên Flow 1 B9 và Flow 6 không đổi. **Contract của các flow đó chưa được sửa**; BE đọc mục này rồi sửa theo. Mỗi API ghi rõ: nằm ở flow nào, vì sao phải sửa, request/response **sau khi sửa**. API nào chỉ đổi hành vi, shape giữ nguyên, thì ghi "request/response giữ nguyên". **B9 (Flow 1) không đổi.** Flow 1 chỉ đổi B1, B5 và object `Booking` (X14); Flow 6 chỉ đổi phần tiền (X15).

**Các quy tắc mới đang áp dụng:**

1. **Transport Plan vẫn do LM bấm Tạo (TP1) như flow cũ** (chốt lại 16/10: **không** áp phần "Booking `APPROVED` sinh luôn `Transport` + `TransportPlan`" của BR-044). B9 và Flow 6 giữ nguyên.
2. **`ComplianceDossier` không bao giờ quay về `DRAFT`** (BR-048).
   - **BACKUP** được chuẩn bị cùng lúc với PRIMARY, khi cần thì dùng luôn: tạo BACKUP **không đụng CDos**, TS không thẩm định lại hồ sơ.
   - **RETURN** mới cần hồ sơ riêng: LM duyệt (EC2) thì BE **tạo CDos mới loại `EXTRA`**, kế thừa yêu cầu của `MAIN`. TS soạn thêm yêu cầu cho `EXTRA` nhưng **không tự nộp thay**: Customer nộp giấy tờ. `EXTRA` đi đủ vòng đời như `MAIN`. TS **không thao tác trên `MAIN`** khi có Return.
   - `dossier_type` do BE tự gán, FE không gửi. Chưa có `MAIN` thì `MAIN`; `EXTRA` chỉ do EC2 tạo.
3. **Route Plan tạo/sửa từ trang Transport Plan Detail**, và `TransportPlan` trỏ tới `Location` (mã `locationId`) thay vì địa chỉ chữ (block B-08).
4. **BACKUP là route plan hỗn hợp** (chốt 16/10): RoutePlan là PRIMARY khi mọi chặng `PRIMARY`, là BACKUP khi có ít nhất một chặng `BACKUP`; điểm rẽ = `fromLocation` của chặng BACKUP đầu tiên; xe quay về điểm rẽ rồi đi theo BACKUP (X13).
5. **Booking lưu toạ độ điểm đi/đến**: Customer chọn trên map Geoapify, BE thêm 4 field (X14).
6. **Chỉ VND, không số thập phân** (SePay không hỗ trợ EUR và số thập phân) ở mọi API có tiền (X15).

**EXTRA có tạo được khi LM duyệt RETURN không?** Được, và **không cần API mới**: gắn vào chính EC2 (`POST /route-plans/{id}/change-decision`, `decision = APPROVE`, RoutePlan `RETURN`). EC2 là chỗ cũ đang đưa CDos `APPROVED → DRAFT`; thay bằng tạo `EXTRA`. Làm trong cùng transaction nên LM bấm một lần là xong. Hiện **chưa có** API nào tạo `EXTRA` (D2 chỉ tạo `MAIN`, xem X11).

### Bảng tóm tắt

| #   | Flow | API | Việc phải sửa | Vì sao | Phá FE cũ? |
| --- | ---- | --- | ------------- | ------ | ---------- |
| X1  | — | *(đã bỏ 16/10)* | Booking `APPROVED` **không** sinh Transport Plan | LM tạo plan như flow cũ | — |
| X2  | 3 | **TP1** `POST /bookings/{bookingId}/transport-plans` | **Giữ API.** Thêm `originLocationId`/`destinationLocationId` (tuỳ chọn) ở request; response thêm `originLocation`/`destinationLocation` | Team: LocationId (B-08) | Không (chỉ thêm field) |
| X3  | 3 | **TP3** `GET /transport-plans/{id}` | Trả `originLocation`/`destinationLocation` (`locationId`); `complianceDossier` đơn → `complianceDossiers[]` | Team: LocationId; BR-048 | Có: đổi `complianceDossier` thành mảng |
| X4  | 3 | **TP4** `PUT /transport-plans/{id}` | Thêm `originLocationId`/`destinationLocationId` | Team: LocationId | Không (chỉ thêm field) |
| X5  | 3 | **AB2** `GET /bookings/approved/{id}` | `complianceDossiers[]`; thêm `originLocation`/`destinationLocation` trong `transportPlan`. **AB1 giữ nguyên** | BR-048, team: LocationId | Có: AB2 đổi `complianceDossier` thành mảng |
| X6  | 3 | **RP1** `POST /transport-plans/{id}/route-plans` | Tạo `BACKUP` **không** đưa CDos `IN_PREPARATION → DRAFT`; bỏ `409 DOSSIER_LOCKED` | BR-048; BACKUP chuẩn bị cùng PRIMARY | Không |
| X7  | 3 | **RP7** `POST /route-plans/{id}/legal-review` | `BACKUP` không đổi CDos; `RETURN` đưa `EXTRA` `DRAFT → IN_PREPARATION`, mở upload cho Customer, **không tự chạy tới `APPROVED`** | BR-048 | Có: RETURN trả thêm `complianceDossier`, `customerUploadEnabled = true` |
| X8  | 3 | **EC2** `POST /route-plans/{id}/change-decision` | `RETURN` + `APPROVE` **tạo CDos `EXTRA`** thay vì đưa `MAIN` về `DRAFT` | BR-048 | Có: response `complianceDossier` đổi nội dung |
| X9  | 3 | **EC3** `POST /route-plans/{id}/return-activation` | Thêm điều kiện `EXTRA` `APPROVED` (chốt 16/10, O-F4-30) | `EXTRA` đi đủ vòng đời | Không |
| X10 | 2 | **D1** `GET /bookings/{bookingId}/compliance-dossier` | Trả **danh sách** `MAIN` + `EXTRA` | BR-048: một chuyến nhiều hồ sơ | **Có**: `value` từ object đơn thành `items[]` |
| X11 | 2 | **D2** `POST /transports/{transportId}/compliance-dossier` | Chỉ tạo `MAIN`; response thêm `dossierType`; làm rõ `409 DOSSIER_ALREADY_EXISTS` | BR-048 | Không |
| X12 | 2 | **D7**, **K1** (và mọi response trả một CDos) | Thêm `dossierType`; quy tắc khóa/quyền theo loại hồ sơ | BR-048 | Không |
| X13 | 3 | **RP1, RP4, EC2, R11, R16** (RoutePlan hỗn hợp) | `segments[].routeType` (PRIMARY/BACKUP theo từng chặng); BACKUP đầy đủ cùng điểm đầu/cuối primary; RoutePlan trả `branchSequenceNo`, `branchLocation` (điểm rẽ), bỏ `replacesSequenceNo`; EC2 BACKUP `APPROVE` gán `superseded_at` chặng primary chưa đi; bỏ ghép; bỏ trùng lịch với primary cùng plan | Team 16/10; O-F4-03, O-F4-32 | Có: bỏ `replacesSequenceNo`; form BACKUP chọn loại từng chặng |
| X14 | 1 | **B1, B5, B8** (object `Booking`) | Thêm `originLatitude`, `originLongitude`, `destinationLatitude`, `destinationLongitude` (Customer chọn trên map Geoapify) | Team 16/10; B-09 | Có: FE bỏ dropdown nước/thành phố, thêm map |
| X15 | 6, 3 | **IV1–IV12 (Flow 6), EC1 (Flow 3)** | Chỉ `VND`, số nguyên; bỏ `currency` khỏi request (IV2, IV3, IV8, EC1); bỏ `CURRENCY_MISMATCH`; cổng thanh toán là SePay | Team 16/10: SePay không hỗ trợ EUR và số thập phân | Có: bỏ chọn tiền tệ, ô tiền chỉ nhận số nguyên |

Các điểm BE/BA phải chốt cho mục này: [O-F4-33, O-F4-34](#điểm-còn-mở-cần-team-chốt). Block DB mới: [B-08, B-09](#việc-db-phải-làm-v9-đã-chốt) và B-07 (nay chặn cả EC2 `RETURN`).

---

### X2. Flow 3 — TP1 Tạo Transport Plan (thêm điểm đi/đến theo Location)

> X1 (Flow 1 B9 sinh sẵn TransportPlan) đã **bỏ** ngày 16/10: Booking `APPROVED` không sinh Transport Plan, **LM vẫn bấm Tạo** như flow cũ. B9, C29 và Flow 6 giữ nguyên.

**Nằm ở:** `api-contract/flow3.md`, mục 6, TP1. **Vì sao sửa:** team chốt `TransportPlan` trỏ tới `Location` (**⏳ B-08**), nên lúc LM tạo plan phải có điểm đi/đến theo `locationId`.

`POST /api/v1/bookings/{bookingId}/transport-plans` — **request/response giữ nguyên**, thêm:

| Field | Type | Bắt buộc | Mô tả |
| ----- | ---- | -------- | ----- |
| `originLocationId` | uuid | No | **Mới ⏳ B-08.** Điểm đi của plan; phải là `Location` chưa xóa mềm. BE bỏ qua tới khi DB có cột. Bỏ trống: BE khớp **toạ độ** Booking (X14) với `Location` (O-F4-34); Booking không có toạ độ thì `null` và LM chọn bằng TP4 |
| `destinationLocationId` | uuid | No | **Mới ⏳ B-08.** Điểm đến của plan |

Response (`201`) thêm `originLocation`, `destinationLocation` (`LocationBrief` hoặc `null`), cùng dạng với TP3 (X3). Thêm lỗi `404 LOCATION_NOT_FOUND` khi id không tồn tại.

---

### X3. Flow 3 — TP3 Chi tiết Transport Plan

**Nằm ở:** `api-contract/flow3.md`, TP3 (và mục 3.7 object `TransportPlan`). **Vì sao sửa:**

- Team chốt: `GET /transport-plans/{id}` trả `locationId` của điểm đi/đến thay vì địa chỉ chữ, để FE dùng ngay khi tạo/sửa RoutePlan từ trang Plan Detail (**⏳ B-08**).
- BR-048: một chuyến có thể có `MAIN` + `EXTRA` nên `complianceDossier` (đơn) thành `complianceDossiers[]`.

`GET /api/v1/transport-plans/{transportPlanId}` — Role: LM, RC, TS (RC/TS chỉ plan được phân công; LM xem tất cả). Request giữ nguyên.

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport plan retrieved successfully",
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
    "originLocation": {
      "locationId": "uuid",
      "locationName": "Haras de Chantilly",
      "locationType": "STABLE",
      "city": "Chantilly",
      "country": "FR",
      "latitude": 49.1943,
      "longitude": 2.4716
    },
    "destinationLocation": {
      "locationId": "uuid",
      "locationName": "Newmarket Stables",
      "locationType": "STABLE",
      "city": "Newmarket",
      "country": "GB",
      "latitude": 52.2455,
      "longitude": 0.4062
    },
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "PLANNING"
    },
    "plannedStartAt": "2026-10-27T00:00:00Z",
    "plannedEndAt": "2026-11-01T23:59:59Z",
    "planningNote": "Temperature monitoring",
    "estimatedDistanceKm": null,
    "estimatedDurationMinutes": null,
    "assignedEmployees": [],
    "approvedBy": null,
    "approvedAt": null,
    "complianceDossiers": [
      {
        "complianceDossierId": "uuid",
        "dossierCode": "CD-20261005-7731",
        "dossierType": "MAIN",
        "status": "APPROVED"
      },
      {
        "complianceDossierId": "uuid",
        "dossierCode": "CD-20261028-0042",
        "dossierType": "EXTRA",
        "status": "IN_PREPARATION"
      }
    ],
    "routePlans": [
      {
        "routePlanId": "uuid",
        "routePlanCode": "RP-20261001-0001",
        "routeType": "PRIMARY",
        "status": "CONFIRMED"
      }
    ],
    "createdAt": "2026-10-01T03:00:00Z",
    "updatedAt": "2026-10-01T03:00:00Z"
  }
}
```

Thay đổi so với bản cũ:

| Field | Cũ | Mới |
| ----- | --- | --- |
| `originLocation`, `destinationLocation` | không có | `LocationBrief` (như `fromLocation` của `Segment`, thêm `latitude`/`longitude`) **hoặc `null`** khi chưa có (⏳ B-08: DB chưa có cột; Booking tạo trước X14 chưa có toạ độ nên không khớp được `Location`). `booking.originAddress`/`destinationAddress` **giữ lại** để hiển thị chữ khách nhập; bỏ hai field này sau khi B-08 xong nếu team muốn |
| `complianceDossier` (một object hoặc `null`) | có | **bỏ**, thay bằng `complianceDossiers[]` (`MAIN` trước, `EXTRA` sau; `[]` nếu TS chưa Apply Template). `dossierType` ⏳ B-07 tới khi DB đổi: trả `null`, mảng tối đa 1 phần tử |
| `booking.originLatitude`, `originLongitude`, `destinationLatitude`, `destinationLongitude` | không có | thêm vào object `booking` (⏳ B-09, `null` nếu chưa có), cùng với `originAddress`/`destinationAddress` giữ nguyên (X14) |

Lỗi giữ nguyên: `403 FORBIDDEN`, `404 TRANSPORT_PLAN_NOT_FOUND`.

---

### X4. Flow 3 — TP4 Sửa Transport Plan

**Nằm ở:** `api-contract/flow3.md`, TP4. **Vì sao sửa:** thêm điểm đi/đến theo `Location` (**⏳ B-08**) để LM chọn hoặc sửa sau khi tạo plan bằng TP1.

`PUT /api/v1/transport-plans/{transportPlanId}` — Role: LM. Điều kiện `status ∈ {DRAFT, PENDING, APPROVED}` (giữ nguyên, đã có `DRAFT`).

| Field | Type | Bắt buộc | Mô tả |
| ----- | ---- | -------- | ----- |
| `lastUpdatedAt` | string | Yes | Chống ghi đè (giữ nguyên) |
| `updateReason` | string | No | Lý do chỉnh sửa; chỉ vào nội dung thông báo (giữ nguyên) |
| `plannedStartAt` / `plannedEndAt` | string | No | `plannedEndAt` phải sau `plannedStartAt` (sau khi gộp giá trị cũ) |
| `estimatedDistanceKm` / `estimatedDurationMinutes` | number | No | Giữ nguyên |
| `planningNote` | string | No | Giữ nguyên |
| `originLocationId` | uuid | No | **Mới ⏳ B-08.** Điểm đi của plan; phải là `Location` chưa xóa mềm. BE bỏ qua tới khi DB có cột |
| `destinationLocationId` | uuid | No | **Mới ⏳ B-08.** Điểm đến của plan |

```json
{
  "lastUpdatedAt": "2026-10-01T03:00:00Z",
  "updateReason": "LM sets the pickup and delivery locations",
  "plannedStartAt": "2026-10-29T06:00:00Z",
  "plannedEndAt": "2026-11-03T18:00:00Z",
  "estimatedDistanceKm": 920.5,
  "estimatedDurationMinutes": 1260,
  "planningNote": "Customer requests temperature monitoring",
  "originLocationId": "uuid",
  "destinationLocationId": "uuid"
}
```

**`200 OK`** — trả **đúng object `TransportPlan` của TP3** (X3), `updatedAt` mới để FE dùng cho lần sửa sau.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport plan updated successfully",
  "value": {
    "transportPlanId": "uuid",
    "planCode": "TP-20261001-0001",
    "status": "DRAFT",
    "originLocation": { "locationId": "uuid", "locationName": "Haras de Chantilly", "locationType": "STABLE", "city": "Chantilly", "country": "FR", "latitude": 49.1943, "longitude": 2.4716 },
    "destinationLocation": { "locationId": "uuid", "locationName": "Newmarket Stables", "locationType": "STABLE", "city": "Newmarket", "country": "GB", "latitude": 52.2455, "longitude": 0.4062 },
    "plannedStartAt": "2026-10-29T06:00:00Z",
    "plannedEndAt": "2026-11-03T18:00:00Z",
    "estimatedDistanceKm": 920.5,
    "estimatedDurationMinutes": 1260,
    "planningNote": "Customer requests temperature monitoring",
    "updatedAt": "2026-10-01T04:00:00Z"
  }
}
```

> Ví dụ rút gọn các field không đổi (`booking`, `transport`, `assignedEmployees`, `complianceDossiers`, `routePlans`…); response thật trả đủ như TP3.

Lỗi giữ nguyên: `400 VALIDATION_ERROR`, `404 TRANSPORT_PLAN_NOT_FOUND`, `409 PLAN_LOCKED`, `409 TRANSPORT_PLAN_MODIFIED`. Thêm `404 LOCATION_NOT_FOUND` khi `originLocationId`/`destinationLocationId` không tồn tại.

---

### X5. Flow 3 — AB2 Chi tiết Booking đã duyệt (AB1 giữ nguyên)

**Nằm ở:** `api-contract/flow3.md`, mục 5. **Vì sao:** hồ sơ có thể là `MAIN` + `EXTRA` (BR-048); điểm đi/đến theo `Location`. **AB1** `GET /bookings/approved` (gồm query `hasTransportPlan` và `transportPlan = null` khi chưa lập plan) **giữ nguyên** vì LM vẫn tạo plan bằng TP1; `complianceDossier` của AB1 vẫn là bản ghi `MAIN` (một object).

**AB2** `GET /api/v1/bookings/approved/{bookingId}` — request giữ nguyên.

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
      "phone": "+33-000-000"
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
      "status": "DRAFT",
      "originLocation": { "locationId": "uuid", "locationName": "Haras de Chantilly", "locationType": "STABLE", "city": "Chantilly", "country": "FR", "latitude": 49.1943, "longitude": 2.4716 },
      "destinationLocation": { "locationId": "uuid", "locationName": "Newmarket Stables", "locationType": "STABLE", "city": "Newmarket", "country": "GB", "latitude": 52.2455, "longitude": 0.4062 },
      "plannedStartAt": "2026-10-27T00:00:00Z",
      "plannedEndAt": "2026-11-01T23:59:59Z",
      "estimatedDistanceKm": null,
      "estimatedDurationMinutes": null,
      "planningNote": "Temperature monitoring"
    },
    "complianceDossiers": [],
    "routePlans": []
  }
}
```

| Field | Cũ | Mới |
| ----- | --- | --- |
| `transportPlan` | `null` khi chưa lập plan | giữ nguyên; khi có thì thêm `originLocation`, `destinationLocation` (⏳ B-08, có thể `null`) |
| `booking.originLatitude`, `originLongitude`, `destinationLatitude`, `destinationLongitude` | không có | thêm vào object `booking` (⏳ B-09, `null` nếu chưa có) (X14) |
| `complianceDossier` | object hoặc `null` | **bỏ**, thay bằng `complianceDossiers[]` `{ complianceDossierId, dossierCode, dossierType, status }` (`MAIN` trước; `dossierType` ⏳ B-07 `null` tới khi DB đổi) |

Lỗi giữ nguyên: `403 FORBIDDEN`, `404 BOOKING_NOT_FOUND`, `409 INVALID_BOOKING_STATUS`. Phạm vi dữ liệu theo role giữ nguyên.

---

### X6. Flow 3 — RP1 Tạo Route Plan (đổi hành vi BACKUP)

**Nằm ở:** `api-contract/flow3.md`, RP1, mục 2.2 và R17. **Vì sao:** BR-048 cấm CDos quay về `DRAFT`; BACKUP chuẩn bị cùng PRIMARY, lỡ có sự cố thì dùng luôn nên **không cần TS thẩm định lại**.

**Request/response giữ nguyên.** Chỉ đổi side effect:

- **Bỏ** việc đưa `ComplianceDossier` `IN_PREPARATION → DRAFT` khi tạo `BACKUP` trong cùng transaction.
- **Bỏ** `409 DOSSIER_LOCKED` (lỗi cũ: CDos đã qua `IN_PREPARATION` nên không tạo thêm backup được). Vì CDos không còn bị đụng nên không còn lý do chặn.
- `RETURN` **không đổi**: vẫn chỉ khi `Transport.status = IN_TRANSIT`, đã có PRIMARY, chưa có RETURN chưa hủy, `routeNote` ≥ 10 ký tự, chỉ `SAVE_DRAFT`, thông báo LM `URGENT`. Điều kiện "CDos `APPROVED`" giữ (`MAIN` phải đã được duyệt thì mới Return).

---

### X7. Flow 3 — RP7 TS xác nhận tính khả thi pháp lý

**Nằm ở:** `api-contract/flow3.md`, RP7 và mục 12.2 bước 4. **Vì sao:** BR-048. TS chỉ còn đưa CDos `DRAFT → IN_PREPARATION` cho **PRIMARY** (và cho `EXTRA` của RETURN); không tự chạy hồ sơ tới `APPROVED` nữa vì `EXTRA` đi đủ vòng đời.

`POST /api/v1/route-plans/{routePlanId}/legal-review` — Role: TS được phân công. Request giữ nguyên:

```json
{
  "lastUpdatedAt": "2026-10-28T03:00:00Z",
  "isFeasible": true,
  "note": "Return route is legally feasible; extra permits are obtainable"
}
```

Hành vi `isFeasible = true` theo loại RoutePlan:

| Loại | Tác động lên CDos | RoutePlan | Mở upload Customer | Mở phân công đợt 2 |
| ---- | ----------------- | --------- | ------------------ | ------------------ |
| `PRIMARY` | **Giữ nguyên:** `MAIN` `DRAFT → IN_PREPARATION` (phải đang `DRAFT`, chưa có → `409 DOSSIER_NOT_INITIALIZED`) | `DRAFT → CONFIRMED`; **cùng transaction, mọi RoutePlan `BACKUP` đang `DRAFT` của cùng `TransportPlan` cũng `DRAFT → CONFIRMED`** (mới, O-F4-31) | Có (cho `MAIN`) | Có |
| `BACKUP` | **Không đổi CDos** (trước đây còn kéo `DRAFT → IN_PREPARATION`). Không bắt CDos phải tồn tại | `DRAFT → CONFIRMED` **nhờ RP7 của PRIMARY** (O-F4-31, chốt 16/10). Gọi RP7 trực tiếp trên BACKUP chỉ còn dùng khi BACKUP được lập **sau** lúc PRIMARY đã `CONFIRMED` (đề xuất của contract) | Không | Không |
| `RETURN` | **`EXTRA` `DRAFT → IN_PREPARATION`** (phải do EC2 tạo, chưa có → `409 RETURN_NOT_APPROVED`). **Dừng ở đây**, không tự chạy tiếp | `DRAFT → CONFIRMED` | **Có, cho `EXTRA`** (trước đây `false`) | Không (Driver/Escort giữ nguyên) |

**`200 OK` — RETURN, `isFeasible = true`:**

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
      "note": "Return route is legally feasible; extra permits are obtainable",
      "blockedSegments": [],
      "reviewedBy": {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-021",
        "fullName": "Nguyen Van A",
        "role": "TRANSPORT_SPECIALIST"
      },
      "reviewedAt": "2026-10-28T03:30:00Z"
    },
    "complianceDossier": {
      "complianceDossierId": "uuid",
      "dossierCode": "CD-20261028-0042",
      "dossierType": "EXTRA",
      "status": "IN_PREPARATION"
    },
    "customerUploadEnabled": true,
    "personnelAssignmentPhase2Enabled": false,
    "updatedAt": "2026-10-28T03:30:00Z"
  }
}
```

`complianceDossier` là field **mới**: có với `PRIMARY` (`MAIN`) và `RETURN` (`EXTRA`), `null` với `BACKUP`. Với `PRIMARY` còn thêm **`confirmedBackupRoutePlanIds`** (mảng `routePlanId` của các BACKUP vừa được xác nhận theo, `[]` nếu không có; luôn `[]` với `BACKUP` và `RETURN`). Các BACKUP này **không được TS thẩm định pháp lý riêng**; `isFeasible = false` của PRIMARY thì **không** xác nhận BACKUP nào. `isFeasible = false`: giữ nguyên (route giữ `DRAFT`, notify RC; không đổi CDos).

**Thông báo** (RETURN, `isFeasible = true`): Customer ("Vui lòng tải lên giấy tờ bổ sung cho lộ trình quay đầu", **mới**, vì `EXTRA` vừa hiện ra với Customer), LM, RC.

**Lỗi:** `409 RETURN_NOT_APPROVED` **đổi nghĩa**: RoutePlan RETURN chưa được LM duyệt ở EC2 nên **chưa có `EXTRA`** (cũ: "CDos chưa mở lại `DRAFT`"). `409 DOSSIER_NOT_INITIALIZED` chỉ còn áp cho `PRIMARY`.

---

### X8. Flow 3 — EC2 LM quyết định (RETURN + APPROVE tạo EXTRA)

**Nằm ở:** `api-contract/flow3.md`, EC2, mục 12.2 bước 2, "Quy ước cho BE" số 4 và 5, bảng 12 (dòng "LM quyết định"). **Vì sao:** BR-048. Đây là API **kích hoạt EXTRA khi LM duyệt RETURN**: không dùng cách cũ `MAIN` `APPROVED → DRAFT` (cấm), mà tạo hồ sơ mới. Không cần API riêng.

`POST /api/v1/route-plans/{routePlanId}/change-decision` — Role: LM. **Request giữ nguyên:**

```json
{
  "lastUpdatedAt": "2026-10-28T02:10:00Z",
  "decision": "APPROVE",
  "note": "Approved, return immediately"
}
```

Rẽ nhánh theo loại RoutePlan:

| Loại | Điều kiện | `APPROVE` | `REJECT` |
| ---- | --------- | --------- | -------- |
| `BACKUP` | `CONFIRMED` | `CONFIRMED → ACTIVE`; notify RC, Customer, Driver (giữ nguyên) | notify RC (giữ nguyên) |
| `RETURN` | `DRAFT`, Transport `IN_TRANSIT`, `MAIN` `APPROVED` | **Tạo CDos `EXTRA` (xem dưới).** `MAIN` **giữ nguyên `APPROVED`**. RoutePlan RETURN vẫn `DRAFT`; notify TS, RC | RoutePlan `→ CANCELLED`; notify RC (giữ nguyên) |

**`RETURN` + `APPROVE` — làm trong cùng một transaction:**

1. Khóa RoutePlan RETURN (kiểm `lastUpdatedAt`).
2. Tạo `ComplianceDossier`: cùng `transport_id`; `dossier_type = EXTRA` (BE tự gán vì Transport đã có `MAIN`, FE không gửi); `status = DRAFT`; `dossier_code` sinh như D2 (R20 flow2); `dossier_template_id` = của `MAIN`; `opened_at = now`; `note` = `routeNote` của RETURN.
3. **Kế thừa (O-F4-29):** sao chép các `DossierRequirement` chưa xóa mềm của `MAIN` sang `EXTRA` (cùng `complianceRequirementId`, `horseId`, `isMandatory`, `instruction`), trạng thái DR `PENDING`. **Không sao chép tài liệu đã nộp** (Customer nộp lại cho `EXTRA`). **Khi `MAIN` và `EXTRA` có yêu cầu trùng nhau (cùng `complianceRequirementId` + `horseId`) thì lấy bản của `EXTRA`** (sinh sau); chỗ nào gộp yêu cầu của hai hồ sơ để hiển thị hoặc tính đủ/thiếu đều theo quy tắc này. TS bỏ bớt yêu cầu không cần nộp lại bằng miễn trừ (D6).
4. Ghi `AuditDossier` cho `EXTRA`; **không** ghi gì lên `MAIN`.
5. `Queue` thông báo TS và RC (bảng dưới). Customer **chưa** được báo ở bước này (`EXTRA` `DRAFT` Customer không thấy; sẽ báo ở RP7).

**`200 OK`**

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

| Field | Cũ | Mới |
| ----- | --- | --- |
| `complianceDossier` | `{ complianceDossierId, status: "DRAFT" }` — chính là `MAIN` bị đưa về `DRAFT` | hồ sơ **`EXTRA` mới tạo**; thêm `dossierCode`, `dossierType`, `inheritedRequirementCount`. Với BACKUP hoặc `REJECT`: `null` như cũ |

Phần còn lại giữ nguyên: BACKUP `APPROVE` trả `status: "ACTIVE"`; `REJECT` của RETURN trả `status: "CANCELLED"`; `REJECT` của BACKUP giữ `CONFIRMED`.

**Lỗi:** `409 DOSSIER_NOT_APPROVED` giữ (`MAIN` phải `APPROVED`). **Mới:** `409 EXTRA_DOSSIER_ALREADY_EXISTS` (Transport đã có `EXTRA`; mỗi chuyến tối đa một RETURN chưa hủy nên chỉ có một `EXTRA`). **Tạm thời tới khi DB xong B-07:** trả `422 EXTRA_DOSSIER_NOT_SUPPORTED` cho RETURN + APPROVE (DB còn `unique(transport_id)` nên không tạo được hồ sơ thứ hai; **không** quay về cách cũ).

| Người nhận | `Type` | `Priority` | Nội dung | `ReferenceType` |
| ---------- | ------ | ---------- | -------- | --------------- |
| TS được phân công | `ROUTE` | `URGENT` | Đã có hồ sơ bổ sung cho lộ trình quay đầu, thêm yêu cầu cần thiết (D3) và thẩm định lộ trình (RP7) | `RoutePlan` |
| RC | `ROUTE` | `HIGH` | LM đã duyệt yêu cầu quay đầu | `RoutePlan` |

**Quyền với hồ sơ khi có Return (BR-048, đã kiểm với Flow 2):**

- **TS không thao tác `MAIN`:** `MAIN` đang `APPROVED` nên luật khóa sẵn có của UC-19 (Flow 2) đã chặn TS ghi (`409 DOSSIER_LOCKED`). Vì ngoại lệ `APPROVED → DRAFT` bị bỏ nên **không cần thêm code**; chỉ cần xóa ngoại lệ đó.
- **TS làm việc trên `EXTRA`:** thêm/sửa/miễn yêu cầu (D3, D4, D6), thẩm định giấy tờ Customer nộp (V1, V2), chuyển `READY_FOR_SUBMISSION` (V4), ghi nhận nộp cơ quan và kết quả (S1, S3).
- **TS không nộp giấy tờ thay Customer:** upload (U1, U3, U4) vẫn **chỉ role `CUS`** (đã đúng). Customer chỉ nộp được khi `EXTRA` `≠ DRAFT` (luật cũ: Customer chỉ thấy CDos khi `status ≠ DRAFT`).

---

### X9. Flow 3 — EC3 LM kích hoạt RETURN (thêm điều kiện hồ sơ)

**Nằm ở:** `api-contract/flow3.md`, EC3. **Vì sao:** `EXTRA` đi đủ vòng đời (BR-048) nên chuyến chỉ quay đầu khi hồ sơ bổ sung đã được duyệt. **Team chốt 16/10 (O-F4-30): chặn** cho tới khi hồ sơ bổ sung được duyệt.

**Request/response giữ nguyên** (`lastUpdatedAt`, `segments?`, `note?`; trả `segments` đầy đủ, RoutePlan `ACTIVE`). Thêm điều kiện: RoutePlan RETURN `CONFIRMED` **và `EXTRA` của Transport `APPROVED`**; không thì:

| HTTP | errorCode | Message |
| ---- | --------- | ------- |
| 422 | `RETURN_DOSSIER_NOT_APPROVED` | The extra compliance dossier must be approved before the return route can be activated |

---

### X10. Flow 2 — D1 Kiểm tra CDos của Booking (trả danh sách)

**Nằm ở:** `api-contract/flow2.md`, mục 5, D1 (và dòng ghi chú "`transport_id` unique, 1-1"). **Vì sao:** BR-048, một Booking/Transport có `MAIN` và có thể thêm `EXTRA`; Customer, TS, LM cần thấy cả hai.

`GET /api/v1/bookings/{bookingId}/compliance-dossier` — Role: CUS, TS, LM. Request giữ nguyên.

**`200 OK`** (có ít nhất một hồ sơ) — `value` là **`{ items: [...] }`** (cũ: một object `{ complianceDossierId, dossierCode, status }`).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "ComplianceDossiers retrieved successfully",
  "value": {
    "items": [
      {
        "complianceDossierId": "uuid",
        "dossierCode": "CD-20261005-7731",
        "dossierType": "MAIN",
        "status": "APPROVED"
      },
      {
        "complianceDossierId": "uuid",
        "dossierCode": "CD-20261028-0042",
        "dossierType": "EXTRA",
        "status": "IN_PREPARATION"
      }
    ]
  }
}
```

- Sắp `MAIN` trước, `EXTRA` sau.
- **Customer không thấy hồ sơ `DRAFT`** (luật sẵn có): `EXTRA` `DRAFT` bị lọc khỏi `items` của CUS; TS/LM thấy đủ.
- **`404 NOT_FOUND`** giữ nguyên khi Booking chưa có hồ sơ nào ("Waiting for transport booking approval…"). Customer chỉ có `EXTRA` mà không có `MAIN` là không xảy ra.
- **FE Flow 2 phải sửa:** lấy hồ sơ cần dùng bằng `items.find(d => d.dossierType === 'MAIN')`; nút **Apply DossierTemplate** hiện khi `404`. Tới khi B-07 xong, `dossierType` là `null` và mảng tối đa 1 phần tử: coi phần tử đầu là `MAIN`.

---

### X11. Flow 2 — D2 Khởi tạo CDos từ Template / thủ công (chỉ tạo MAIN)

**Nằm ở:** `api-contract/flow2.md`, mục 5, D2. **Vì sao:** BR-048, `dossier_type` do BE tự gán; `EXTRA` chỉ do EC2 tạo (X8) nên TS không tự tạo hồ sơ thứ hai.

`POST /api/v1/transports/{transportId}/compliance-dossier` — Role: TS. **Request giữ nguyên:**

```json
{
  "dossierTemplateId": "uuid",
  "selectedTemplateItemIds": ["uuid", "uuid", "uuid"]
}
```

**`201 Created`** — thêm `dossierType`:

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "ComplianceDossier initialized successfully. DossierRequirements generated for customer.",
  "value": {
    "complianceDossierId": "uuid",
    "dossierCode": "CD-20261005-7731",
    "dossierType": "MAIN",
    "status": "DRAFT",
    "generatedRequirementCount": 25
  }
}
```

- `dossierType` luôn `MAIN` ở D2. FE **không** gửi loại hồ sơ.
- `409 DOSSIER_ALREADY_EXISTS` **đổi nghĩa:** đã có hồ sơ `MAIN` cho Transport này (cũ: "đã có hồ sơ"). Đã có `MAIN` thì D2 **không** tạo `EXTRA` (khác câu "tự gán `EXTRA`" của BR-048, vì `EXTRA` chỉ do EC2 tạo).
- Primary và backup dùng chung hồ sơ `MAIN`.

---

### X12. Flow 2 — D7, K1 và mọi response trả CDos (thêm `dossierType`)

**Nằm ở:** `api-contract/flow2.md`, D7 (`GET /compliance-dossiers/{dossierId}`), K1 (`GET /compliance-dossiers/dashboard`), và các response có object tóm tắt CDos. **Vì sao:** một Transport có hai hồ sơ nên mọi nơi hiển thị CDos phải phân biệt được.

**D7** — request giữ nguyên; thêm hai field vào `value` (đặt sau `dossierCode`):

```json
{
  "complianceDossierId": "uuid",
  "dossierCode": "CD-20261028-0042",
  "dossierType": "EXTRA",
  "transportId": "uuid",
  "bookingId": "uuid",
  "bookingCode": "REQ-20261001-0005",
  "status": "IN_PREPARATION"
}
```

(các field còn lại của D7 giữ nguyên.)

**K1** — mỗi **hồ sơ** là một dòng (một Transport có thể ra hai dòng); mỗi dòng thêm `dossierType`. Ví dụ `"dossierType": "EXTRA"`. Hai hồ sơ cùng chuyến phân biệt bằng `dossierCode`.

**Các API ghi theo `dossierId`** (D3–D6, U1–U4, V1–V5, S1–S3, Q1–Q3, X1–X3): **shape giữ nguyên**, vốn đã nhận `dossierId` nên chạy được cho cả hai hồ sơ. Chỉ đổi quy tắc: xem "Quyền với hồ sơ khi có Return" ở X8.

`dossierType` ⏳ B-07: tới khi DB có cột, trả `null`.

---

### X13. Flow 3 — BACKUP là route plan hỗn hợp (chặng PRIMARY + chặng BACKUP) và điểm rẽ (RP1, RP4, EC2, R11, R16)

**Nằm ở:** `api-contract/flow3.md`: R11, R16, R5–R8, mục 2.2 (đoạn BACKUP), RP1, RP4, EC2, bảng lỗi `BACKUP_NOT_ANCHORED`, field `replacesSequenceNo`, phần kiểm trùng lịch `SCHEDULE_CONFLICT` (RP1, RP4, PS3, PS4). **Vì sao:** team chốt (16/10), giải quyết O-F4-03:

- **Loại RoutePlan suy từ từng chặng:** một RoutePlan là **PRIMARY khi và chỉ khi mọi chặng của nó là `PRIMARY`**; là **BACKUP nếu có ít nhất một chặng `BACKUP`**. Flow 3 R11 đang bắt mọi chặng nhận `route_type` = `routeType` của request, nên **đổi thành `route_type` theo từng chặng**.
- **BACKUP vẫn là lộ trình đầy đủ:** cùng điểm đầu và điểm cuối với primary; các chặng `PRIMARY` trong BACKUP trùng chặng primary, các chặng `BACKUP` là đoạn khác. Không còn "chỉ chứa đoạn thay thế" và không ghép (R16 cũ bỏ).
- **Điểm rẽ:** khi đang đi primary mà chuyển sang BACKUP, xe phải **quay về điểm rẽ** rồi mới đi theo BACKUP. Điểm rẽ = **điểm khởi hành (`fromLocation`) của chặng BACKUP đầu tiên**, tức chặng `BACKUP` có `sequence_no` nhỏ nhất của RoutePlan BACKUP đó.
- RETURN **không đổi** (R17: chặng đầu bắt đầu tại vị trí hiện tại, mọi chặng `RETURN`). **Không dùng GPS để định vị** ở luồng BACKUP; **không có** bước RC nhập lại toàn bộ khi bật BACKUP.

#### a) RP1 và RP4 (tạo/sửa) — `segments[].routeType`

Request RP1/RP4 **thêm** field ở mỗi phần tử `segments[]`:

| Field | Type | Bắt buộc | Mô tả |
| ----- | ---- | -------- | ----- |
| `segments[].routeType` | string | No | **Mới.** `PRIMARY` \| `BACKUP` (với RoutePlan `RETURN` luôn `RETURN`). Bỏ trống = bằng `routeType` ở cấp ngoài (giữ tương thích) |

Quy tắc: `routeType` ngoài = `PRIMARY` thì mọi chặng phải `PRIMARY`; = `BACKUP` thì phải có **ít nhất một chặng `BACKUP`**, vi phạm → `400 VALIDATION_ERROR`. Ví dụ RP1, `routeType = BACKUP`:

```json
{
  "routeType": "BACKUP",
  "segments": [
    { "sequenceNo": 1, "routeType": "PRIMARY", "routeId": "uuid-route-a", "plannedDepartureAt": "2026-10-27T06:00:00Z", "plannedArrivalAt": "2026-10-27T08:00:00Z", "vehicleIds": ["uuid"], "note": "Same as primary" },
    { "sequenceNo": 2, "routeType": "BACKUP",  "routeId": "uuid-route-x", "plannedDepartureAt": "2026-10-27T08:30:00Z", "plannedArrivalAt": "2026-10-27T13:00:00Z", "vehicleIds": ["uuid"], "note": "Detour via Dunkirk" },
    { "sequenceNo": 3, "routeType": "PRIMARY", "routeId": "uuid-route-c", "plannedDepartureAt": "2026-10-27T17:00:00Z", "plannedArrivalAt": "2026-10-27T19:30:00Z", "vehicleIds": ["uuid"], "note": "Same as primary" }
  ],
  "routeNote": "Snow on the primary road near Calais",
  "action": "SAVE_DRAFT"
}
```

Kiểm tra khi `BACKUP` (thay R16 cũ; **các mã lỗi mới là đề xuất của contract, BE chốt**):

| Quy tắc | Kiểm tra | Lỗi |
| ------- | -------- | --- |
| Neo hai đầu | `fromLocation` của chặng đầu = `fromLocation` chặng đầu primary; `toLocation` của chặng cuối = `toLocation` chặng cuối primary | `422 BACKUP_NOT_ANCHORED` — `The backup route must start and end at the same locations as the primary route` |
| Chặng `PRIMARY` trong BACKUP | Phải trùng một chặng của primary (cùng `routeId`) | `422 BACKUP_SEGMENT_MISMATCH` — `A primary segment in the backup route must match a segment of the primary route` |
| Không trùng hệt | Chuỗi `routeId` của cả BACKUP khác chuỗi của primary | `409 IDENTICAL_CONTINGENCY_ROUTE` (giữ) |
| R5–R8 (liên tục, nghỉ, 24 giờ, BCP) | Tính trên **chính BACKUP**, **bỏ phép ghép** | như cũ |

`RoutePlan` (RP1, RP2, RP3, RP4, EC2): **bỏ** `replacesSequenceNo`; **thêm** hai field chỉ có ở BACKUP (`null` với loại khác):

| Field | Type | Mô tả |
| ----- | ---- | ----- |
| `branchSequenceNo` | integer \| null | `sequenceNo` của chặng `BACKUP` đầu tiên |
| `branchLocation` | `LocationBrief` \| null | `fromLocation` của chặng đó = **điểm rẽ** |

#### b) EC2 — LM duyệt bật BACKUP

`POST /api/v1/route-plans/{routePlanId}/change-decision`, nhánh `BACKUP` + `APPROVE`. Request giữ nguyên. Cùng transaction: RoutePlan `CONFIRMED → ACTIVE` (như cũ); **mới:** các chặng của RoutePlan trước (primary) **chưa đi** (`actual_departure_at IS NULL`) gán `superseded_at = now`. Chặng đã đi giữ nguyên làm lịch sử. Thông báo RC, Customer, Driver như cũ.

`200 OK` — thêm `branchSequenceNo`, `branchLocation` (như trên):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Route change approved successfully",
  "value": {
    "routePlanId": "uuid",
    "routeType": "BACKUP",
    "decision": "APPROVE",
    "status": "ACTIVE",
    "complianceDossier": null,
    "branchSequenceNo": 2,
    "branchLocation": { "locationId": "uuid", "locationName": "Calais", "locationType": "CITY", "city": "Calais", "country": "FR", "latitude": 50.9513, "longitude": 1.8587 },
    "updatedAt": "2026-10-28T02:30:00Z"
  }
}
```

Hệ quả cho Flow 4: lộ trình hiệu lực = chặng đã đi của primary + các chặng của BACKUP **từ `branchSequenceNo` trở đi** (kể cả các chặng `PRIMARY` phía sau đoạn rẽ); công thức ở bảng "Field BE tính". Hai RoutePlan nối nhau ở điểm rẽ nên ghi chú DB #13 phải nới riêng cho chỗ nối này (O-F4-03).

#### c) Kiểm trùng lịch `SCHEDULE_CONFLICT` (xe, Driver, Escort)

Các chặng của cùng một `TransportPlan` không bao giờ tính là trùng lịch với nhau: các chặng trong một RoutePlan nối tiếp nhau, còn PRIMARY, BACKUP và RETURN là các phương án thay thế nhau, không chạy cùng lúc (BACKUP và RETURN còn dùng chung xe, nhân sự với primary). Vì vậy RP1, RP4, PS3, PS4 và EC1–EC3 chỉ báo `SCHEDULE_CONFLICT` khi người hoặc xe đó có chặng của **TransportPlan khác** với khoảng thời gian giao nhau thật sự (chạm đầu mút không tính). Áp dụng cho mọi loại RoutePlan, kể cả RETURN (xử lý lỗi E2E `BE-13`). Chi tiết logic BE hiện tại và cách sửa: `api-contract/flow3.md`, mục "Sửa logic trùng lịch Driver / Escort / Xe".

**FE Flow 3 bị ảnh hưởng:** bỏ hiển thị `replacesSequenceNo`; form lập BACKUP cho chọn `routeType` từng chặng (mặc định `PRIMARY` cho các chặng sao chép từ primary, `BACKUP` cho đoạn rẽ); hiển thị `branchLocation` là điểm rẽ.

---

### X14. Flow 1 — B1, B5, B8 (Booking lưu toạ độ điểm đi/đến; Customer chọn trên map)

**Nằm ở:** `api-contract/flow1.md`: B1 (tạo), B5 (cập nhật), mục 4.0 object `Booking` (trả ở B1, B5, B8). **Vì sao:** team chốt (16/10): màn tạo/sửa Booking **hiện map cho Customer chọn điểm đi và điểm đến**, gọi **cùng Geoapify** với lúc RC tạo route (reverse geocode ra nước, tỉnh, thành phố, địa chỉ và toạ độ). Nhờ cùng nguồn nên Booking và `Location` không còn lệch nhau; BE khớp `Location` theo toạ độ lúc lập Transport Plan (X2, O-F4-34). Dropdown nước/tỉnh/thành phố viết cứng (`country-state-city`) ở FE bỏ. BE thêm **4 field** lưu toạ độ (**⏳ B-09**).

Thêm 4 field vào `Booking`: `originLatitude`, `originLongitude`, `destinationLatitude`, `destinationLongitude` (number, `decimal(10,4)`, cùng kiểu `Location`; team chốt 16/10). `originAddress`, `originCountry`, `destinationAddress`, `destinationCountry` **giữ nguyên** (FE điền từ kết quả Geoapify: địa chỉ hiển thị và tên nước, như cũ API chỉ nhận tên nước EU).

#### B1. Tạo yêu cầu

`POST /api/v1/bookings` — thêm 4 field vào request:

| Field | Type | Bắt buộc | Mô tả |
| ----- | ---- | -------- | ----- |
| `originLatitude` | number | Yes | −90 … 90. Điểm đi Customer chọn trên map |
| `originLongitude` | number | Yes | −180 … 180 |
| `destinationLatitude` | number | Yes | −90 … 90. Điểm đến |
| `destinationLongitude` | number | Yes | −180 … 180 |

```json
{
  "originAddress": "Flemington Racecourse, 448 Epsom Rd, Melbourne",
  "originCountry": "Australia",
  "originLatitude": -37.7886000,
  "originLongitude": 144.9111000,
  "destinationAddress": "Sha Tin Racecourse, Tai Po Road, Sha Tin",
  "destinationCountry": "Hong Kong",
  "destinationLatitude": 22.4008000,
  "destinationLongitude": 114.2032000,
  "requestedDepartureDate": "2026-10-20",
  "requestedArrivalDate": "2026-10-22",
  "horses": [
    { "horseId": 71, "specialHandlingNotes": "Chỉ ăn cỏ khô, không ngũ cốc" }
  ],
  "specialRequirements": "Xe có điều hòa, khoang đơn; cần bác sĩ thú y đi kèm"
}
```

`201 Created` **giữ nguyên** (`{ bookingId, bookingCode }`). Lỗi thêm:

| HTTP | errorCode | Message |
| ---- | --------- | ------- |
| 400 | `INVALID_COORDINATES` | Latitude/longitude is invalid |

(`INVALID_COORDINATES` đã có ở Flow 3, cùng nghĩa.) Thiếu một trong 4 field → `400 VALIDATION_ERROR`.

#### B5. Cập nhật yêu cầu

`PATCH /api/v1/bookings/{bookingId}` — thêm 4 field **tuỳ chọn**, cùng kiểu như B1. Quy tắc: `originLatitude` và `originLongitude` phải **gửi cùng nhau** (và cặp `destination…` cũng vậy), chỉ gửi một → `400 VALIDATION_ERROR`. Khi Customer chọn lại điểm trên map, FE gửi đủ địa chỉ, nước và toạ độ của điểm đó. Response (`{ updatedAt }`) và các lỗi **giữ nguyên**, thêm `400 INVALID_COORDINATES`.

```json
{
  "lastUpdatedAt": "2026-09-17T02:15:30Z",
  "destinationAddress": "Happy Valley Racecourse, Wong Nai Chung Rd, Happy Valley",
  "destinationCountry": "Hong Kong",
  "destinationLatitude": 22.2706000,
  "destinationLongitude": 114.1836000
}
```

#### Object `Booking` (B8, và nơi nào trả `Booking`)

Thêm 4 field, `null` với Booking tạo trước khi có tính năng này (**⏳ B-09**: tới khi DB có cột, BE trả `null`):

| Field | Type | Mô tả |
| ----- | ---- | ----- |
| `originLatitude` / `originLongitude` | number \| null | Toạ độ điểm đi |
| `destinationLatitude` / `destinationLongitude` | number \| null | Toạ độ điểm đến |

Các API khác có object `booking` lồng bên trong (Flow 3 TP3, AB2) cũng thêm 4 field này (X3, X5). Danh sách B7 **không đổi**.

---

### X15. Flow 6, Flow 3 — Chỉ dùng VND, không số thập phân (SePay)

**Nằm ở:** `api-contract/flow6.md` (toàn bộ IV1–IV12) và `api-contract/flow3.md` (EC1). **Vì sao:** team chốt (16/10): thống nhất **VND**, bỏ EUR vì **SePay không hỗ trợ EUR**, và **không nhập số thập phân** vì SePay không hỗ trợ số thập phân.

**Quy tắc chung (mọi API có tiền):**

1. **Tiền tệ duy nhất là `VND`.** Request **bỏ field `currency`** (BE tự ghi `VND` vào mọi cột `currency`); response **giữ** `currency` và **luôn là `"VND"`**. Bỏ lựa chọn `EUR`.
2. **Số tiền là số nguyên VND**: JSON number không có dấu thập phân (`151800000`, không phải `151800000.00` hay chuỗi). Nhận số có phần thập phân (kể cả `1000.0`) → `400 VALIDATION_ERROR` — `Amount must be a whole number of VND`. Số tiền tối thiểu `≥ 1` khi có field `> 0`.
3. DB giữ `decimal(18,2)` và cột `currency` (không cần đổi DB); giá trị luôn `….00`. **Không phải block DB.**
4. **FE:** ô nhập tiền chỉ nhận chữ số (không dấu phẩy thập phân, `step = 1`), hiển thị `₫`/`VND` có dấu phân cách hàng nghìn; không còn bộ chọn tiền tệ.

**Flow 6 — các thay đổi:**

| API | Thay đổi |
| --- | -------- |
| **IV1** `GET /bookings/{id}/invoices/suggestion` | `currency` luôn `"VND"` (trước: tiền tệ của cọc, hoặc `null`). `price`, `total` của dòng khấu trừ là số nguyên |
| **IV2** `POST /bookings/{id}/invoices` | **Bỏ `currency` khỏi request** (xem ví dụ dưới). `items[].price` số nguyên `≥ 1`; `items[].quantity` số nguyên `≥ 1` (đề xuất, O-F4-35). Bỏ lỗi `422 CURRENCY_MISMATCH` (FINAL vs DEPOSIT) |
| **IV3** `PUT /invoices/{id}` | Như IV2 (không có `currency` trong body) |
| **IV4, IV5, IV6, IV7, IV9, IV10** | Response `currency` luôn `"VND"`; mọi `amount`/`price`/`total`/`subtotal`/`tax`/`grandTotal` là số nguyên |
| **IV8** `POST /invoices/{id}/receipts` | **Bỏ `currency` khỏi request**; `amount` số nguyên, phải bằng `grandTotal`. Bỏ `422 CURRENCY_MISMATCH` |
| **IV11** `POST /invoices/{id}/online-payments` | Response `receipt.currency = "VND"`, `amount` số nguyên. **Cổng thanh toán là SePay** (thay "CPay dự kiến", P-04): chỉ VND, số nguyên. Header chữ ký và body webhook theo SePay, BE bổ sung khi tích hợp |
| **IV12** webhook | So khớp số tiền: số nguyên VND với `Receipt.amount`; lệch → không xác nhận (như cũ) |
| **R8** (tính tiền) | `total = quantity × price` (nguyên, không làm tròn); `subtotal = Σ total`; `tax = round(subtotal × 20%)` **làm tròn half-up về VND nguyên** (O-F4-35); `grandTotal = subtotal + tax + depositDeduction`. Mọi giá trị là số nguyên |
| Flow 6 mục "Quy ước chung — Tiền" | Đổi thành: JSON số nguyên VND, bỏ "tối đa 2 chữ số thập phân", bỏ "`currency` chỉ nhận `EUR` hoặc `VND`", bỏ "FE chọn sẵn `EUR`" |

IV2 request **sau khi sửa** (so với bản cũ: bỏ `currency`, tiền là số nguyên):

```json
{
  "type": "FINAL",
  "dueDate": "2026-11-15",
  "note": "Final settlement for REQ-20261001-0005",
  "items": [
    {
      "itemType": "TRANSPORT_FEE",
      "description": "Transport fee: Haras de Chantilly, Paris to Newmarket Stables, London",
      "quantity": 1,
      "price": 120000000
    }
  ]
}
```

IV8 request **sau khi sửa**:

```json
{
  "amount": 151800000,
  "paymentMethod": "BANK_TRANSFER",
  "transactionReference": "FT26314123456",
  "paidAt": "2026-11-10T03:20:00Z",
  "note": "Matched with bank statement 10/11"
}
```

Response của IV2, IV8… **giữ shape cũ**; `currency` là `"VND"`, các số tiền là số nguyên (ví dụ mẫu trong flow6 vốn đã dùng VND, chỉ cần bỏ phần thập phân nếu có).

**Flow 3 — EC1** `POST /route-plans/{id}/change-request`: **bỏ field `currency`** khỏi request; `estimatedExtraCost` (tuỳ chọn) là **số nguyên VND**. Thông báo hiển thị `VND`. Ví dụ request **sau khi sửa**:

```json
{
  "reason": "Snow closed the primary road section near Calais",
  "newEstimatedArrivalAt": "2026-10-28T10:00:00Z",
  "estimatedExtraCost": 30000000,
  "note": "Driver informed by phone"
}
```

**Dữ liệu cũ:** hóa đơn/biên nhận đã tạo bằng `EUR` (nếu có trong môi trường dev/test) cần được chuyển hoặc xóa trước khi bật SePay (O-F4-35).

---

### Chỉ sửa chữ trong tài liệu (không đổi API) — Flow 1, 2, 3, 6

> ✅ **Đã sửa xong 16/10/2026 (HUY-07)** ở `flow1.md`, `flow2.md`, `flow3.md`, `flow6.md`: mỗi file có dòng "Cập nhật 16/10/2026" hoặc chú thích tương ứng. Riêng Flow 2 chỉ sửa D1/D2/D7/K1 (thêm `dossierType`, `complianceDossiers[]`).

Các chỗ dưới đây chỉ là câu chữ/sơ đồ còn mô tả luồng cũ; BE sửa cùng lúc với các API ở trên.

| Flow | Chỗ cần sửa | Nội dung |
| ---- | ----------- | -------- |
| 3 | Mục 2.2 (đoạn "tạo BACKUP → CDos về `DRAFT`", đoạn RETURN), R17, bảng đầu mục 12, mục 12.2, "Quy ước cho BE" số 4, 5 | Theo X6, X7, X8, X9: bỏ "CDos `APPROVED → DRAFT`", "Customer không nộp thêm", "RP7 tự chạy CDos tới `APPROVED`", ngoại lệ UC-19 |
| 3 | R11, R16, R5–R8, mục 2.2 (đoạn BACKUP), RP1 (câu "chỉ chứa **đoạn thay thế**"), bảng lỗi `BACKUP_NOT_ANCHORED`, `replacesSequenceNo`, bảng rẽ nhánh EC2, kiểm trùng lịch ở RP1/RP4/PS3/PS4 | Theo X13: `route_type` theo từng chặng; BACKUP đầy đủ, không ghép; điểm rẽ; bỏ trùng lịch với primary cùng plan |
| 3 | EC1 (bảng field, JSON mẫu có `currency: "EUR"`) | Theo X15 |
| 1 | Mục 4.0 object `Booking`, B1, B5 | Thêm 4 field toạ độ (X14); B9 phần mô tả không đổi |
| 6 | Mục "Riêng Flow 6 — Tiền", bảng enum `currency`, IV1 (câu "FE chọn sẵn `EUR`"), R5 (`CURRENCY_MISMATCH`), R8 (làm tròn 2 chữ số), IV8 (`CURRENCY_MISMATCH`), P-04 ("CPay"), IV11, IV12 | Theo X15: chỉ `VND`, số nguyên; cổng SePay |
| 2 | Dòng ghi chú trên D1 ("`transport_id` unique, 1-1 với `Transport`") | `transport_id` không còn unique; một Transport có `MAIN` + `EXTRA` (B-07) |

---

## Việc DB phải làm (V9, đã chốt)

Team đã chốt cách làm cho các hạng mục dưới đây (BR-046…049 và quyết định 15–16/10). DB V8 **chưa có** các cột/enum này (không có file v9 trong `dbdiagram/`); **DB owner thêm vào V9**, contract đã viết sẵn shape. Dấu **⏳** trong contract nghĩa là field/hành vi **dùng được ngay khi DB có cột**; tới lúc đó BE bỏ qua field ở request và trả `null` (hoặc `[]`) ở response, FE không phụ thuộc.

| Block | Thêm vào DB | API ảnh hưởng | Tới khi DB có (BE làm tạm) |
| ----- | ----------- | ------------- | -------------------------- |
| B-03 | `PROVIDER` vào `handover_party_type`; `from_transport_provider_id`, `to_transport_provider_id` ở `HandoverRecord` (tên cột DB owner chốt); nới ghi chú DB #12 thành XOR 3 nhánh (customer / employee / provider) | HO3, HO5, `HandoverBoundary`, `HandoverRecord` | `CARRIER_HANDOVER` và ranh giới có chặng thuê ngoài → `422 HANDOVER_TYPE_NOT_SUPPORTED` |
| B-04 | `HorseHealthLog.photo_url` thành danh sách URL (bảng con hoặc cột danh sách), tối đa 5 ảnh (UC-52). **Chưa chốt:** có giữ geotag/`captured_at`/mô tả từng ảnh không (giữ thì phải là bảng con) | HL1, HL2, HL3, HH2, HH3 | Tối đa 1 ảnh mỗi lần ghi; `photos[]` có `latitude`, `longitude`, `capturedAt`, `caption` = `null`; **HL3 chưa dùng** |
| B-05 | **Chưa chốt:** giữ hay bỏ tọa độ GPS khi ghi sức khỏe (UC-51 bước 7). Giữ thì thêm `latitude`, `longitude` (`decimal(10,4)`, như `Location`) vào `HorseHealthLog`; bỏ thì sửa UC-51 và screen §6 | HL1, HL2, HH1–HH3 | FE vẫn lấy GPS và gửi, BE bỏ qua; `gpsCoordinates` luôn `null` |
| B-06 | Cột `status` ở `RoutePlanRoute` với đúng 3 giá trị `PLANNED`, `IN_TRANSIT`, `COMPLETED` | OT1–OT4, GP1 | BE suy ra từ `actual_departure_at`/`actual_arrival_at` và trả đúng 3 giá trị |
| B-07 | `ComplianceDossier`: bỏ `unique` ở `transport_id` (thay bằng unique `(transport_id, dossier_type)`); thêm `dossier_type` (`MAIN`, `EXTRA`) | OT3; Flow 3 EC2, RP7, EC3, TP3, AB2; Flow 2 D1, D2, D7, K1 (X3, X5, X7–X12) | `dossierType` = `null`, mảng hồ sơ tối đa 1 phần tử. **EC2 `RETURN` + `APPROVE` trả `422 EXTRA_DOSSIER_NOT_SUPPORTED`** (chặn BE) |
| B-08 | `TransportPlan.origin_location_id`, `destination_location_id` (FK `Location`, nullable) | Flow 3 TP1, TP3, TP4, AB2 (X2–X5) | TP3, AB2 trả `originLocation`/`destinationLocation` = `null`; TP1, TP4 bỏ qua `originLocationId`/`destinationLocationId`; RC chọn `Location` khi lập RoutePlan |
| B-09 | `Booking.origin_latitude`, `origin_longitude`, `destination_latitude`, `destination_longitude` (`decimal(10,4)`, nullable) | Flow 1 B1, B5, B8; Flow 3 TP1, TP3, AB2 (X2, X3, X5, X14) | BE bỏ qua 4 field ở request, response trả `null` |
| #13 | Nới ghi chú DB #13 (`from/to_route_plan_route_id` cùng `RoutePlan`) cho riêng chỗ nối giữa hai RoutePlan ở điểm rẽ BACKUP (O-F4-03, X13) | HO3, HO5, OT4 | — |

**Chỉ còn 2 chỗ chờ team nói** (trong bảng trên): geotag từng ảnh ở B-04 và giữ/bỏ GPS ở B-05. Các hạng mục khác chỉ chờ DB owner thêm cột.

**Khi DB cập nhật:** bỏ dấu ⏳ ở các mục liên quan, cập nhật Mục 2.1 nếu có enum mới, báo FE đổi `null` thành giá trị thật. Không đổi tên field đã nêu.

---

## Enum / giá trị trong UC & Screen lệch DB V8 — đọc trước

Đã đối chiếu từng enum trong UC-49/51/52/53/54/62, screen và BR-044…049 với `racehorse_transport_physical_erd_final_v8.dbml`. Cột "Contract dùng" là giá trị mà FE/BE phải dùng. **Người sửa UC/screen/DB xem cột cuối.**

| #   | Nơi xuất hiện | UC / Screen / BR ghi | DB V8 (nguồn chuẩn) | Contract dùng | Cần sửa ở |
| --- | ------------- | -------------------- | ------------------- | ------------- | --------- |
| E1  | Role của tài xế: UC-49 (3 chỗ), UC-53, UC-54, screen §2, §3, §5, §7, §8, §12 (6 chỗ) | `VEHICLE_DRIVER` | `employee_role` = `LOGISTICS_MANAGER, TRANSPORT_SPECIALIST, FLEET_ROUTE_COORDINATOR, DRIVER, ESCORT` | **`DRIVER`** (giống Flow 3, Flow 6 và `PROFILE_ROLES` trong FE) | UC-49, 53, 54 và screen |
| E2  | Trạng thái chặng: UC-49 AC-003/004, screen §3 `segment_status`, BR-046 | `PLANNED`, `IN_TRANSIT`, `COMPLETED` ("lưu trực tiếp tại cột `status` của `RoutePlanRoute`") | **Không có** cột hay enum trạng thái chặng (`RoutePlanRoute` chỉ có `actual_departure_at`, `actual_arrival_at`). `IN_TRANSIT` chỉ có trong `transport_status` | Dùng đúng 3 giá trị `PLANNED, IN_TRANSIT, COMPLETED` do UC/screen quy định. **Chưa có trong DB → block B-06**; BE tạm suy từ `actual_*` (xem bảng "Field BE tính"). Lưu ý Flow 3 `Segment.status` đang dùng `PENDING/IN_PROGRESS/COMPLETED` → cần thống nhất khi B-06 xong | DB (B-06), UC-49 Context |
| E4  | Tín hiệu GPS: UC-53, screen §7 | `LIVE` (< 15 giây), `DELAYED` (> 30 giây), `LOST` | Không có trong DB và **không lưu** (BR-046) | Giá trị hiển thị do **FE tính** từ `recordedAt` điểm nhận gần nhất (O-F4-18); không phải enum API | UC-53 (khoảng 15–30 giây và ngưỡng `LOST` chưa nói) |
| E5  | Bên giao/nhận là đối tác: UC-62 (BR-047), screen §12 | `from_type`/`to_type` ∈ `CUSTOMER`, `EMPLOYEE`, **`PROVIDER`** | `handover_party_type` chỉ `CUSTOMER, EMPLOYEE`; `HandoverRecord` không có cột trỏ `TransportProvider`; ghi chú DB #12 bắt `*_employee_id`/`*_customer_id` theo type | Contract nhận `PROVIDER` ở `from.type`/`to.type` như **giá trị định sẵn ⏳ B-03**; BE trả `422 HANDOVER_TYPE_NOT_SUPPORTED` tới khi DB thêm. `BORDER_HANDOVER` xem O-F4-22 | DB (B-03); UC-62 ALT-02 (còn ghi `to_type = EMPLOYEE`) |
| E6  | Loại lộ trình: UC-49 Tab 1, screen §2 `route_plan_type` | `PRIMARY`, `BACKUP`, `RETURN` | `route_type` = `PRIMARY, BACKUP, RETURN` ✅ (cột nằm ở `RoutePlanRoute.route_type`, **không** ở `RoutePlan`) | Lấy từ `route_type` của chặng hiện tại (OT3 `routeType`) | — |
| E7  | Danh mục sự cố: UC-49 Tab 1 | `HORSE_HEALTH`, `ROUTE_CHANGE`, `VEHICLE`, `BOTH` | `incident_category` = `VEHICLE, HORSE_HEALTH, BOTH, ROUTE_CHANGE` ✅. **Nhưng** comment đầu file DBML và `Note` của `IncidentReport` vẫn ghi 3 giá trị | Dùng đủ 4 giá trị | DBML (comment), không phải UC. ✅ Đã sửa comment ở DBML v9 (16/10) |
| E8  | Tên field enum screen ↔ cột DB: screen §6, §9 | `horse_health_log_type`, `horse_health_status` | Tên **kiểu** enum đúng, nhưng tên **cột** là `log_type`, `health_status`. **Giá trị enum khớp 100%** | API dùng `logType`, `healthStatus` (camelCase của cột) | Screen (tên cột) |
| E9  | Ảnh sức khỏe: UC-52, screen §6, §10, BR-049 | Danh sách nhiều URL ảnh (`photo_urls`, tối đa 5; screen §10 còn geotag từng ảnh) | `HorseHealthLog.photo_url varchar(500)` — **một** URL; `HorseHealthIncidentDetail` cũng chưa có danh sách | `photos[]` nhưng tối đa 1 phần tử cho tới khi DB mở danh sách ảnh (B-04) | Screen §6, §10; DB (B-04) |
| E10 | Mốc thời gian thực tế: BR-045, UC-49, UC-53, UC-62, screen §3 (phần quy tắc) | `actual_start_at`, `actual_end_at` | `Transport.actual_departure_at`, `actual_arrival_at` và `RoutePlanRoute.actual_departure_at`, `actual_arrival_at` (không có `actual_start_at`/`actual_end_at`) | Dùng tên cột DB: `actualDepartureAt`, `actualArrivalAt`. Ánh xạ: `actual_start_at` = `actual_departure_at`, `actual_end_at` = `actual_arrival_at` (screen §3 bảng data đã dùng tên DB, phần quy tắc thì không) | BR-045, UC-49, UC-53, UC-62 (đổi tên cho khớp) |
| E11 | Loại hồ sơ pháp lý: BR-048, `overview/entities.md` | `dossier_type` ∈ `MAIN`, `EXTRA` | **Không có** cột; `ComplianceDossier.transport_id` là `unique` (một chuyến một hồ sơ) | Chỉ hiển thị ở Tab 1: `complianceDossiers[].dossierType` **⏳ B-07** luôn `null` tới khi DB đổi | DB (B-07). ✅ DB V9 đã có `dossier_type` + unique `(transport_id, dossier_type)` (16/10); API Flow 4 của Bảo dùng được |

**Đã đối chiếu và khớp DB V8 (không cần sửa):** `transport_status` (`READY, IN_TRANSIT, COMPLETED` là tập con dùng ở Flow 4), `horse_health_log_type`, `horse_health_status`, `hydration_status`, `handover_type`, `handover_status`, `incident_status` (`REPORTED`, `PENDING` = sự cố đang xử lý), `notification_priority` (`URGENT`), `notification_type` (`HORSE_HEALTH`, `HANDOVER`, `TRANSPORT`, `ROUTE`). `handover_party_type` **không còn khớp** sau BR-047 (E5).

---

## Điểm còn mở cần team chốt

Các điểm dưới đây UC/screen **chưa nói** hoặc nói mâu thuẫn. **Contract đang viết theo cột "Đề xuất"**; người chốt ghi ✅ hoặc ✏️ (kèm cách sửa) vào cột "Quyết định" rồi báo lại.

**Mức độ:** 🟡 ảnh hưởng hành vi API · ⚪ nhỏ, có mặc định an toàn.

| ID           | Mức | Vấn đề                                                                                                                                                                                                                                                                                                                                              | Đề xuất của contract                                                                                                                                                                                                                                                                                                                                                                                                                 | API ảnh hưởng      | Ai chốt     | Quyết định |
| ------------ | --- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------ | ----------- | ---------- |
| **O-F4-01**  | ✅  | **Ai ghi `RoutePlanRoute.actual_departure_at` / `actual_arrival_at` và chuyển `Transport` sang `IN_TRANSIT`** khi UC-50 đã bỏ. UC-62 Precondition 3 (chặng trước phải có `actual_arrival_at` trước khi lập biên bản) không đúng khi không có GPS | **Đã chốt theo BR-045 (15/10), SỬA LẠI 19/10 (M6, M7):** **giờ ký biên bản (HO5) là mốc chính thức** chứ không phải fallback của GPS: `actual_arrival_at` chặng `from` = `actual_departure_at` chặng `to` = giờ ký, (ranh giới cần biên bản không có giờ ghi trước đó). GPS (GP2, O-F4-21) chỉ ghi `actual_arrival_at` **tạm** ở ranh giới **miễn biên bản**; cùng một Driver chạy liền hai chặng thì Driver ghi giờ bằng HO7 (M4, M8). Cụ thể: `PICKUP` → `Transport.actual_departure_at` + chặng 1 `actual_departure_at`; bàn giao giữa → chặng `from.actual_arrival_at` + chặng `to.actual_departure_at`; `DELIVERY` (ranh giới cuối) → chặng cuối `actual_arrival_at` và `Transport.actual_arrival_at` (đều ghi đè). Contract **không chặn** tạo biên bản vì thiếu `actual_arrival_at` | HO5, GP2, OT3, OT4 | BA/PO + BE  | ✅ BR-045 |
| **O-F4-02**  | ✅  | UC-62 chỉ nêu hiệu ứng lên `Transport` và `RoutePlan` khi `PICKUP`/`DELIVERY`. Còn `TransportPlan`, `Vehicle`, `RoutePlan` chính khi `PICKUP`?                                                                                                                                                                                                       | Theo enum DB và Flow 3 (R10, state machine RoutePlan): `PICKUP` → `RoutePlan` chính `CONFIRMED → ACTIVE`, `TransportPlan` `APPROVED → IN_PROGRESS`, xe của các chặng `ASSIGNED → IN_USE`; `DELIVERY` → `RoutePlan` đang `ACTIVE` → `COMPLETED`, `TransportPlan` `IN_PROGRESS → COMPLETED`, xe `IN_USE → AVAILABLE` nếu không còn chặng chưa xong                                                                                    | HO5                | BE          | ✅ Team đồng ý (15/10) |
| **O-F4-03**  | ✅ | **Lộ trình hiệu lực khi có BACKUP/RETURN `ACTIVE`** (Flow 3 R16, R17 đang ghép nhiều RoutePlan). Ghi chú DB #13 yêu cầu `from/to_route_plan_route_id` cùng `RoutePlan` và `sequence_no` liên tiếp | **Đã chốt (team, 16/10):** RoutePlan là **PRIMARY** khi và chỉ khi mọi chặng `PRIMARY`; là **BACKUP** nếu có ít nhất một chặng `BACKUP`. **Điểm rẽ** = `fromLocation` của chặng BACKUP đầu tiên (`sequence_no` nhỏ nhất của chặng `BACKUP`). Đang đi primary mà chuyển sang BACKUP thì xe quay về điểm rẽ rồi đi tiếp theo BACKUP. **Không ghép** theo đoạn thay thế, **không** dùng GPS định vị, RC **không** nhập lại. Lộ trình hiệu lực = chặng **đã đi** (`actual_departure_at IS NOT NULL`) của primary + chặng của BACKUP **từ chặng BACKUP đầu tiên trở đi**; chặng primary chưa đi bị `superseded_at` khi LM duyệt ở EC2. RETURN không đổi (R17). Ranh giới giữa hai RoutePlan (chặng đã đi cuối → chặng BACKUP đầu tiên) vẫn khác `RoutePlan`: DB owner nới ghi chú #13 riêng cho chỗ nối này. Chi tiết API: [X13](#x13-flow-3--backup-là-route-plan-hỗn-hợp-chặng-primary--chặng-backup-và-điểm-rẽ-rp1-rp4-ec2-r11-r16) | OT4, HO3, HO5      | BE (DB owner) | ✅ Team (16/10) |
| **O-F4-04**  | ✅ | UC-54 ALT-02/UC-53 ALT-02 nói Customer "không thấy ghi chú nội bộ" nhưng **không liệt kê field nào là nội bộ**                                                                                                                                                                                                                                       | Với `CUS`, BE ẩn: `veterinarianNote`, `phone` của Driver/Escort, `note` và `vehicles` của chặng, `description` của sự cố (chỉ trả `incidentCode`, `category`, `title`, `status`, `occurredAt`), và các biên bản bàn giao ngoài `PICKUP`/`DELIVERY`. Mọi field còn lại giữ nguyên                                                                                                                                                       | OT3, OT4, HH*, HO* | BA/PO       | ✅ Team duyệt đề xuất (15/10) |
| **O-F4-05**  | ⚪  | "Được phân công" của Driver/Escort chưa định nghĩa. UC-51 nhắc `EmployeeTransportPlan`, nhưng Flow 3 R4 chỉ dùng bảng đó cho TS + RC; Driver/Escort nằm ở `RoutePlanRoute`                                                                                                                                                                              | Driver/Escort "được phân công vào Transport" khi là `driver_employee_id` hoặc `escort_employee_id` của **ít nhất một chặng** (không bị `superseded_at` mà chưa đi) thuộc RoutePlan `CONFIRMED`/`ACTIVE`/`COMPLETED` của Transport đó. Không được phân công: `403 FORBIDDEN`                                                                                                                                                              | Mọi API Driver/Escort | BE          | ✅ Theo đề xuất (16/10) |
| **O-F4-06**  | ⚪  | UC-51 EXC-01 cấm sinh hiệu "ngoài ngưỡng sinh học" nhưng chỉ nêu ví dụ 45 °C, 300 bpm; không có ngưỡng                                                                                                                                                                                                                                              | `temperatureCelsius` ∈ [30.0, 43.0]; `heartRateBpm` ∈ [10, 200]; `respiratoryRateBpm` ∈ [2, 100]. Ngoài khoảng → `422 VITAL_SIGNS_OUT_OF_RANGE`. (Khoảng bình thường của UC-51 chỉ để hiển thị cảnh báo, không chặn)                                                                                                                                                                                                                  | HL1                | BA/PO + TS  | ✅ Theo đề xuất (16/10) |
| **O-F4-07**  | ⚪  | Gửi lại sau khi mất mạng (UC-49 EXC-01, UC-62 Resilience): `HorseHealthLog` không có `client_request_id` → tạo trùng. Giới hạn của DB                                                                                                                                                                                                              | FE gửi `checkedAt` là thời điểm bấm lưu; BE coi trùng khi cùng (`transportId`, `horseId`, `employeeId`, `logType`, `checkedAt`) → trả lại bản ghi cũ (`200`, không `201`), không tạo thêm. Biên bản bàn giao chống trùng bằng `409 HANDOVER_ALREADY_EXISTS`                                                                                                                                                                           | HL1, HL2, HO3      | BE          | ✅ Theo đề xuất (16/10) |
| **O-F4-08**  | ⚪  | Bản ghi `HandoverRecord` `PLANNED` "sinh sẵn" (UC-62 Precondition 4, screen §11, §12) nhưng không UC/Flow nào sinh                                                                                                                                                                                                                                | BE **không tự sinh**. LM/RC/TS lên lịch bằng HO3 với `startNow = false` (→ `PLANNED`); Driver/Escort mở thì HO4 chuyển `IN_PROGRESS`. Nếu không ai lên lịch, bản ghi sinh ra thẳng `IN_PROGRESS` (`startNow = true`)                                                                                                                                                                                                                      | HO3, HO4           | BA/PO       | ✅ Theo đề xuất (16/10) |
| **O-F4-09**  | ⚪  | UC-62 cho Driver/Escort/LM/RC tạo biên bản, nhưng ghi chú DB #14 bắt `TRANSFER` có `from_employee_id`/`to_employee_id` = **Driver** của hai chặng. Escort tạo thì không phải bên nào                                                                                                                                                                | Người **tạo** ≠ bên giao/nhận. Người tạo hợp lệ: LM, RC, TS (chỉ lên lịch `PLANNED`, 19/10), hoặc Driver/Escort được phân công vào chặng `from` hoặc `to`. **Bên giao/nhận do BE suy ra từ chặng** (client không gửi, trừ `OTHER`)                                                                                                                                                                                                                                       | HO3                | BE          | ✅ Theo đề xuất (16/10) |
| **O-F4-10**  | ⚪  | UC-62 Precondition 1: Customer ký "qua link xác nhận được cấp quyền" — không có token/bảng nào                                                                                                                                                                                                                                                     | **Bỏ.** Customer ký trực tiếp trên thiết bị của Employee (UC-62 bước 7); API chỉ nhận ảnh chữ ký từ Employee                                                                                                                                                                                                                                                                                                                         | HO5                | BA/PO       | ✅ Theo đề xuất (16/10) |
| **O-F4-11**  | ⚪  | Cách tải ảnh/chữ ký: Flow 4 không có endpoint upload riêng                                                                                                                                                                                                                                                                                          | Tải trong chính API ghi bằng `multipart/form-data` (như Flow 2). Ảnh JPG/JPEG/PNG ≤ 10 MB (BR-013); chữ ký PNG ≤ 200 KB (UC-62 NFR). URL trả về dùng cách ký URL như Flow 2                                                                                                                                                                                                                                                           | HL1, HL2, HO5      | BE          | ✅ Theo đề xuất (16/10) |
| **O-F4-12**  | ⚪  | UC-51 NFR ghi bản ghi sức khỏe **bất biến**, UC-52 NFR cho sửa/xóa ảnh trong 30 phút, UC-52 ALT-01 cho bổ sung ảnh về sau                                                                                                                                                                                                                          | `HorseHealthLog` **bất biến hoàn toàn**: không có API sửa/xóa. Bổ sung ảnh chỉ qua HL3 (⏳ B-04) và là thêm mới, không ghi đè                                                                                                                                                                                                                                                                                                         | HL1–HL3            | BA/PO       | ✅ Theo đề xuất (16/10) |
| **O-F4-13**  | ⚪  | Driver Mobile Home Menu không còn trong screen (menu Driver thuộc UC-50 đã bỏ) nhưng UC-49/UC-53 vẫn cho Driver vào bằng nút **[Xem chặng]**                                                                                                                                                                                                       | Giữ một màn hình Home tối thiểu cho Driver: **[Xem chặng]**, **[Chia sẻ vị trí]** (UC-53), **[Báo cáo sự cố khẩn cấp]** (Flow 5), **[Thông báo]**                                                                                                                                                                                                                                                                                                                | Screen, OT2        | BA/PO       | ✅ Theo đề xuất (16/10) |
| **O-F4-14**  | ⚪  | "Mark All Normal" (UC-51 ALT-01): một ảnh toàn cảnh nhưng mỗi ngựa là một bản ghi, DB chỉ có `photo_url` theo bản ghi                                                                                                                                                                                                                              | Cùng một `photo_url` được lưu vào **mọi** bản ghi tạo ra                                                                                                                                                                                                                                                                                                                                                                              | HL2                | BE          | ✅ Theo đề xuất (16/10) |
| **O-F4-15**  | ⚪  | UC-49 ALT-03: Tab 1 và Tab 2 hiển thị "trạng thái tiếp nhận từ nhà vận chuyển" của chặng thuê ngoài. Hệ thống không quản lý bên thứ 3 (Flow 3) → không có dữ liệu                                                                                                                                                                                  | Chỉ hiển thị `provider` (`providerName`, `serviceType`, `providerReference`) và trạng thái chặng suy ra (E2). **Không** có "trạng thái tiếp nhận"                                                                                                                                                                                                                                                                                    | OT3, OT4           | BA/PO       | ✅ Theo đề xuất (16/10) |
| **O-F4-16**  | ⚪  | Sự cố đang xử lý: `IncidentReport` chỉ gắn `transport_id` (nullable), không gắn chặng hay ngựa. Link chi tiết sự cố thuộc Flow 5, chưa có route                                                                                                                                                                                                    | `activeIncidents` = `IncidentReport` của `transport_id` có `status ∈ {REPORTED, PENDING}`. FE hiển thị nhưng **vô hiệu** liên kết chi tiết cho tới khi Flow 5 có route                                                                                                                                                                                                                                                            | OT1, OT3           | BE + FE     | ✅ Theo đề xuất (16/10) |
| **O-F4-17**  | ⚪  | "Cập nhật gần như thời gian thực" (UC-49 hiệu năng, UC-53) nhưng `OutboxMessage` chỉ có `SIGNALR_ACCOUNT` (theo tài khoản), **không có kênh theo chuyến** | **Tab 1–3:** không thêm kênh; FE **polling** OT3/OT4/HH1 mỗi 30 giây khi tab đang mở và tab trình duyệt đang hiện. **Tab 4 (vị trí xe):** dùng luồng WebSocket (O-F4-20). Thông báo SignalR (persistent) chỉ để báo sự kiện lớn | OT3, OT4, HH1, GP1 | BE + FE     | ✅ Theo đề xuất (16/10) |
| **O-F4-18**  | ⚪  | Ngưỡng tín hiệu GPS: UC-53/screen §7 ghi Xanh "< 15 giây", Vàng "> 30 giây", Xám "mất tín hiệu"; **khoảng 15–30 giây và ngưỡng xám chưa định nghĩa** | **FE tính** từ `recordedAt` điểm mới nhất (chu kỳ gửi 15 giây): `LIVE` ≤ 30 giây (2 chu kỳ); `DELAYED` > 30 giây đến 2 phút; `LOST` > 2 phút hoặc chưa có điểm nào. Giá trị chỉ để hiển thị, không phải enum API/DB | Tab 4 (FE)         | BA/PO       | ✅ Theo đề xuất (16/10) |
| **O-F4-19**  | ⚪  | `treatmentProvided`, `medicationGiven` có trong DB và UC-54 hiển thị, nhưng form UC-51/screen §9 không có ô nhập                                                                                                                                                                                                                                    | API HL1 nhận hai field này **tùy chọn**; FE thêm ô nhập (khối "Xử lý tại chỗ") hoặc để trống tới khi screen cập nhật                                                                                                                                                                                                                                                                                                                | HL1                | BA/PO       | ✅ Theo đề xuất (16/10) |
| **O-F4-20**  | ✅ | **Kênh realtime vị trí xe:** UC-53/BR-046 ghi "WebSocket/SSE", BE assignee "WebSocket Location Stream"; nhưng chưa có kênh theo chuyến. Cũng chưa nói: người mở Tab 4 muộn lấy điểm xe gần nhất ở đâu khi **không lưu DB** | Dùng SignalR hiện có, group theo `transportId` (chỉ LM/RC/TS và CUS sở hữu Booking được nối; DRV/ESC → `403`). BE giữ **điểm mới nhất trong bộ nhớ** (không DB) để GP1 trả `truck`. **Đã chốt (team, 15/10):** người mở Tab 4 lấy **vị trí xe tức thời trả về từ GPS** (GP1 `truck` = điểm GP2 mới nhất) để theo dõi xe đang ở đâu; vị trí là **cặp `latitude`/`longitude`**, BE **không** tự suy ra hay gán `Location` gần nhất. Payload ở Mục 7.3; **tên hub/event do BE chốt** | GP1, GP2, Tab 4    | BE          | ✅ Team (16/10); tên hub/event BE đặt khi code |
| **O-F4-21**  | ✅ | **Geofence / bán kính điểm đến** (UC-53 bước 1: "tự động ghi `actual_end_at` khi xe đến tọa độ đích"; catalog: "vào bán kính điểm đến"): bán kính bao nhiêu, áp cho mọi chặng hay chỉ đích cuối, có ghi `actual_departure_at` khi xe rời trạm không | **Đã chốt (team, 15/10):** bán kính **500 m**. **FE tự gửi vị trí 15 giây/lần** (GP2), mỗi lần **một** request; **BE tự tính** xe đã vào bán kính `toLocation` của chặng nào (FE không gửi tên địa điểm, không quyết định "đã đến"). Xe vào bán kính của chặng có ranh giới sau **miễn biên bản** → **tự điền** `actual_arrival_at` nếu còn `null`. Ranh giới **cần biên bản** (kể cả chặng cuối): **không ghi gì**, `Transport.actual_arrival_at` do `DELIVERY` ghi. `actual_departure_at` do HO5 ghi (giờ ký, ghi đè), hoặc do BE ghi cùng lúc với `actual_arrival_at` của chặng trước khi ranh giới **miễn biên bản** (cùng Driver, M8). Giờ GPS ghi chỉ là **tạm** (sửa 19/10: M3, M6). Bán kính 500 m đặt thành cấu hình, không hard-code | GP2, OT3, OT4      | BE + BA/PO  | ✅ Team (15/10) |
| **O-F4-22**  | ✅ | **`BORDER_HANDOVER` (BCP): ai là bên giao/nhận?** BR-047 chỉ thêm `PROVIDER`; nhân viên thú y/hải quan cửa khẩu không phải Customer/Employee/Provider. UC-62 bước 2 chỉ ghi "thiết lập `from_type`, `to_type` phù hợp" | **Đã chốt (team, 15/10): không bàn giao qua nhân viên cửa khẩu hay trạm kiểm dịch; mọi bàn giao giữa chặng là Driver ↔ Driver**, kể cả khi đi qua cửa khẩu hoặc trạm kiểm dịch. `BORDER_HANDOVER` (đã có trong `handover_type` DB) giữ như `TRANSFER`: giao = Driver chặng `from`, nhận = Driver chặng `to` (`EMPLOYEE`); việc thú y/hải quan kiểm soát ghi vào `documentHandoverNote`/`discrepancyNote`. **Không** thêm giá trị `handover_party_type`, không có block mới | HO3, HO5           | BA/PO + BE  | ✅ Team (15/10) |
| **O-F4-23**  | ⚪  | Tab 1 hiển thị bộ hồ sơ pháp lý khi chuyến có `MAIN` + `EXTRA` (BR-048): hiển thị cái nào | Hiển thị **tất cả**, `MAIN` trước, `EXTRA` kèm nhãn "Bổ sung (quay đầu)"; mỗi hồ sơ một dòng `dossierCode` + `status` | OT3                | BA/PO       | ✅ Theo đề xuất (16/10) |
| **O-F4-24**  | ⚪  | Đại diện đối tác (`PRV`) ký biên bản: RACI cho `PRV` quyền `CRU.P`, nhưng `PRV` **không có tài khoản** (`employee_role` không có) | Giống Customer: `PRV` ký **trực tiếp trên thiết bị của Employee**; API chỉ nhận ảnh chữ ký từ Employee; thông tin `PRV` là snapshot (`partyName`, `contactName`, `contactPhone`). Không thêm role | HO5                | BA/PO       | ✅ Theo đề xuất (16/10) |
| **O-F4-25**  | ⚪  | Khoảng cách còn lại và ETA (UC-53 bước 4, nay **không còn** "nếu lấy được API thì làm"): ai tính khi BE không lưu GPS | **FE tính** từ vị trí xe hiện tại tới `nextStop`/đích bằng Geoapify routing (cùng nơi Flow 3 vẽ đường); ETA = giờ hiện tại + thời lượng Geoapify (ước tính, không có giao thông thời gian thực). BE chỉ trả `etaAt` kế hoạch | Tab 4 (FE)         | BA/PO + FE  | ✅ Theo đề xuất (16/10) |
| **O-F4-28**  | ✅ | **Trạng thái đầu của `EXTRA` và ai chuyển.** BR-048: `EXTRA` đi qua `DRAFT → IN_PREPARATION → …`. Team: "LM duyệt Return thì kích hoạt `EXTRA` luôn" | EC2 tạo `EXTRA` ở **`DRAFT`** (Customer chưa thấy); RP7 nhánh RETURN (`isFeasible = true`) chuyển `IN_PREPARATION` và mở upload cho Customer. Nếu team muốn Customer nộp ngay sau EC2 thì EC2 tạo thẳng `IN_PREPARATION` và RP7 chỉ đổi RoutePlan | Flow 3 EC2, RP7 (X7, X8) | BA/PO + BE | ✅ Team đồng ý (16/10) |
| **O-F4-29**  | ✅ | **Kế thừa `MAIN` sang `EXTRA`:** kế thừa "yêu cầu" nhưng Customer đã nộp và TS đã duyệt giấy tờ ở `MAIN` rồi; giấy tờ cũ còn dùng được không | **Đã chốt (team, 16/10):** `EXTRA` chỉ sao chép `DossierRequirement` của `MAIN` (không sao chép tài liệu), trạng thái `PENDING`. Yêu cầu trùng giữa `MAIN` và `EXTRA` thì lấy bản của `EXTRA` (sinh sau). TS bỏ bớt yêu cầu không cần nộp lại bằng miễn trừ (D6). **Không** làm kế thừa giấy tờ đã nộp (đã cân nhắc, bỏ ngày 16/10); muốn thì phải thêm quy tắc sao chép tài liệu/`SATISFIED` sau | Flow 3 EC2 (X8) | BA/PO + TS | ✅ Team (16/10) |
| **O-F4-30**  | ✅ | **EC3 có chặn kích hoạt RETURN khi `EXTRA` chưa `APPROVED` không?** Team nói `EXTRA` đi đủ vòng đời (Customer nộp, nộp cơ quan, duyệt) nhưng chưa nói chuyến có phải chờ không (xe đang dừng giữa đường, `Transport` vẫn `IN_TRANSIT`) | **Có chặn**: EC3 trả `422 RETURN_DOSSIER_NOT_APPROVED` tới khi `EXTRA` `APPROVED`. Nếu không chặn thì vòng đời `EXTRA` chỉ để lưu vết | Flow 3 EC3 (X9) | BA/PO | ✅ Team (16/10): chặn |
| **O-F4-31**  | ✅ | **BACKUP không còn TS thẩm định lại hồ sơ, vậy RoutePlan BACKUP `DRAFT → CONFIRMED` do ai?** RP7 hiện là chỗ duy nhất chuyển `CONFIRMED`; EC1 yêu cầu BACKUP đã `CONFIRMED` | **Đã chốt (team, 16/10): RP7 của PRIMARY xác nhận luôn mọi BACKUP `DRAFT` của cùng `TransportPlan`** ("confirm primary là confirm nốt backup"), cùng một transaction, **không đụng CDos**. BACKUP không còn qua thẩm định riêng. Chi tiết ở [X7](#x7-flow-3--rp7-ts-xác-nhận-tính-khả-thi-pháp-lý) | Flow 3 RP1, RP7, EC1 (X6, X7) | BA/PO | ✅ Team (16/10) |
| **O-F4-32**  | ✅ | **Hệ quả của O-F4-03 lên Flow 3.** Flow 3 đang ghi "BACKUP chỉ chứa đoạn thay thế" (R16), mọi chặng của RoutePlan nhận `route_type` của request (R11), R5–R8 tính trên bản **ghép**, có `replacesSequenceNo`, và kiểm trùng lịch chặn BACKUP dùng cùng xe/nhân sự với primary (E2E `BE-13`) | **Đã chốt, đã đưa vào [X13](#x13-flow-3--backup-là-route-plan-hỗn-hợp-chặng-primary--chặng-backup-và-điểm-rẽ-rp1-rp4-ec2-r11-r16):** `segments[].routeType`; BACKUP đầy đủ cùng điểm đầu/cuối primary (`422 BACKUP_NOT_ANCHORED`), chặng `PRIMARY` trùng primary (`422 BACKUP_SEGMENT_MISMATCH`, mã do contract đề xuất), R5–R8 trên chính BACKUP; RoutePlan trả `branchSequenceNo`, `branchLocation`, bỏ `replacesSequenceNo`; EC2 gán `superseded_at` chặng primary chưa đi; bỏ kiểm trùng lịch với primary cùng plan | Flow 3 RP1, RP4, EC2, R11, R16 | BA/PO + BE | ✅ Team (16/10); mã lỗi mới do BE chốt |
| **O-F4-33**  | ✅  | **Xe đã đi qua điểm rẽ khi chuyển sang BACKUP.** Team: "cần quay về location có thể rẽ sang lộ trình backup". Quãng xe quay lại điểm rẽ không có chặng nào mô tả (DB không có chặng đi lùi) | BE **không kiểm vị trí xe** và không chặn EC1/EC2. Chặng primary đã đi (kể cả sau điểm rẽ) giữ làm lịch sử; BACKUP nối tiếp từ `branchSequenceNo`. Việc đưa xe về điểm rẽ do RC/Driver thực hiện, không có chặng riêng. Muốn ghi lại quãng quay về thì phải thêm chặng (DB hiện cho phép thêm chặng RETURN, nhưng không phải BACKUP) | Flow 3 EC1, EC2 (X13); OT4 | BA/PO + BE | ✅ Team (16/10): theo đề xuất |
| **O-F4-34**  | ✅  | **Khớp Booking → `Location` theo toạ độ ở TP1 (X2, X14):** bán kính bao nhiêu, không có `Location` gần đó thì sao | BE tìm `Location` chưa xóa mềm **gần nhất trong bán kính 100 m** quanh toạ độ Booking; không có thì **tự tạo** `Location` (`locationType = OTHER`, `locationName` = phần đầu của địa chỉ, `address`/`country`/toạ độ lấy từ Booking) và gắn vào plan; RC sửa bằng LOC4. Booking không có toạ độ (tạo trước X14) → để trống, LM chọn bằng TP4 | Flow 3 TP1, TP3, TP4 | BE + BA/PO | ✅ Team (16/10): theo đề xuất |
| **O-F4-35**  | ⚪  | **VND số nguyên (X15):** làm tròn thuế 20%, `quantity` có cần số nguyên không, và dữ liệu `EUR` đã có | `tax = round(subtotal × 20%)` làm tròn half-up về VND nguyên; `quantity` số nguyên `≥ 1` (nếu cần số lượng lẻ, ví dụ 1,5 ngày, thì phải nói để đổi); hóa đơn/biên nhận `EUR` cũ chuyển hoặc xóa trước khi bật SePay | Flow 6 IV1–IV12; Flow 3 EC1 | BA/PO + BE | ✅ Theo đề xuất (16/10) |
| **O-F4-36**  | ✅ | **"Cùng một người" nghĩa là gì, và có cho lập biên bản giữa hai chặng cùng người không?** (M2) Team nói "1 người đi suốt 5 chặng thì miễn biên bản" nhưng chưa nói Escort có tính, chặng thuê ngoài thì sao, và có cho tạo biên bản tự nguyện không | "Cùng một người" = cùng `driver_employee_id` của hai chặng liền kề (Escort **không** tính). Chặng thuê ngoài (không có Driver nội bộ) **không bao giờ miễn**. Ranh giới miễn thì HO3 `TRANSFER`/`BORDER_HANDOVER` trả `422 HANDOVER_NOT_REQUIRED` (không cho tạo tự nguyện), vì miễn nghĩa là không có biên bản; Driver chỉ dùng HO7. **Đã chốt (team, 19/10):** cùng một người đi xuyên suốt thì không cần biên bản; biên bản chỉ sinh khi bàn giao giữa hai người khác nhau | OT4, HO3, HO5, HO7 | BA/PO | ✅ Team (19/10) |
| **O-F4-37**  | ✅ | **Trạng thái chặng khi xe đã vào 500 m nhưng biên bản chưa ký** (M9). BR-046: "`COMPLETED` = đã hoàn tất biên bản bàn giao hoặc mốc chuyển tiếp tương ứng" | **Đã chốt (team, 19/10, sửa lại lần 2):** GPS **không ghi giờ** ở ranh giới cần biên bản, nên không có khoảng "đã có giờ đến nhưng chưa ký". Chặng `IN_TRANSIT` cho tới khi có `actual_arrival_at` (giờ ký HO5, hoặc giờ GPS / HO7 ở ranh giới miễn biên bản), rồi `COMPLETED`. Luôn đúng một chặng `IN_TRANSIT` (BR-046), `currentSegment` không bị `null`. Ở ranh giới miễn biên bản, Driver không cập nhật thì lấy giờ GPS đã tự ghi lúc vào 500 m làm `actual_arrival_at` chính thức | OT3, OT4, GP1, HO5, HO7 | BA/PO + BE | ✅ Team (19/10) |
| **O-F4-38**  | ✅ | **Khóa HO7 khi Driver ra khỏi 500 m, và có cần lưu nguồn của giờ đến (GPS / Driver / biên bản) để audit không** (M4). BR-046: BE không lưu GPS nên không có cờ "đã rời bán kính" | Khóa bằng **toạ độ trong body của HO7** (tính khoảng cách tới điểm cuối chặng), **không thêm cột**. Không lưu nguồn của giờ (chỉ còn giá trị cuối); muốn audit nguồn thì phải thêm cột `actual_arrival_source` (chưa làm). Dùng điểm GP2 mới nhất trong bộ nhớ BE thì không cần body nhưng mất khi BE khởi động lại. **Đã chốt (team, 19/10):** toạ độ trong body **chỉ để BE kiểm khoảng cách rồi bỏ, không lưu ở đâu**; giờ ghi là giờ server `now()`, lưu vào `RoutePlanRoute.actual_arrival_at` / `actual_departure_at`; không lưu nguồn của giờ | HO7 | BE | ✅ Team (19/10) |
| **O-F4-39**  | ✅ | **"Sắp ra khỏi 500 m" tính thế nào và thanh đếm ngược đếm gì** (M4). Chỉ áp dụng khi một Driver đi xuyên suốt. BR-046: BE không lưu GPS, GP2 chỉ gửi 15 giây/lần (xe 80 km/h đi hơn 300 m giữa hai lần gửi) | **FE tự tính**, không việc BE: từ `arrival.location` và `radiusMeters`, FE tính khoảng cách bằng Haversine trên mỗi điểm `watchPosition`. Khi xe đang rời đi và cách ≥ **400 m** (80% bán kính, hằng `ARRIVAL_WARN_METERS`) thì popup chuyển thành thông báo "Giờ đến sẽ được cập nhật mặc định khi xe rời khu vực kết thúc chặng này" kèm thanh đếm ngược = **số giây ước tính** để xe ra tới 500 m (quãng đường còn lại tới 500 m ÷ tốc độ hiện tại, cập nhật mỗi điểm mới); tới 500 m thì popup biến mất, giữ giờ GPS. Nếu điểm kế tiếp đã nhảy ra ngoài 500 m thì popup tự đóng không qua thông báo. Xe đứng yên (không có tốc độ) thì không đếm, popup giữ nguyên. **Đã chốt (team, 19/10)** | GP2 (`arrival`), HO7, FE | BA/PO + FE | ✅ Team (19/10) |
| **O-F4-40**  | ✅ | **Vòng đời biên bản và quyền (19/10).** Team chốt: LM, TS lên lịch `PLANNED`; Driver bấm Bắt đầu (HO4) → `IN_PROGRESS`, nhập kiểm đếm; Hoàn tất (HO5) chỉ khi trong 500 m và đủ 2 chữ ký; `PLANNED` không hoàn tất thẳng. Chưa nói: RC còn lên lịch không, TS có được Bắt đầu/Hoàn tất không, người hoàn tất ở văn phòng (LM/RC desktop), `OTHER` không có điểm bàn giao | **RC giữ quyền như cũ** (lên lịch, tạo ngay, bắt đầu, hoàn tất, hủy). **TS chỉ lên lịch** (`startNow = false`), không HO4, HO5. HO5 bắt buộc `latitude`/`longitude` nên LM/RC trên desktop không hoàn tất được nếu không ở trong 500 m (hoàn tất là việc tại hiện trường, nơi có hai chữ ký). `OTHER` không kiểm bán kính. **Đã chốt (team, 19/10)** | HO3, HO4, HO5, OT4 | BA/PO + BE | ✅ Team (19/10) |

**Chặn code không?** Không điểm nào chặn FE. BE code theo cột "Đề xuất"; chỉ **B-03, B-04, B-05, B-06, B-07, B-08, B-09** phải chờ DB owner (B-07 còn chặn EC2 `RETURN` của Flow 3). O-F4-20 nên chốt trước khi BE làm GP2 (O-F4-21, O-F4-22 đã chốt 15/10); O-F4-33, O-F4-34 đã chốt ngày 16/10 (các điểm ⚪ cũng đã chốt theo đề xuất ngày 16/10) (O-F4-26, O-F4-27 đã bỏ 16/10 vì Transport Plan không còn sinh lúc Booking `APPROVED`). O-F4-36 → O-F4-40 đã chốt 19/10, không còn điểm nào chặn.

---

## Field BE tính khi trả response (không lưu DB) — BE đọc trước

Các field dưới đây **không có cột riêng trong DB V8** (hoặc đổi tên so với cột); BE tính từ bảng có sẵn mỗi lần trả response. Cột "Công thức" là đề xuất, BE xác nhận trước khi implement.

| Field (API)                                                                | Công thức                                                                                                                                                                                                                             | Bảng nguồn                                                          |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `effectiveSegments`, `displayOrder`                                        | **Lộ trình hiệu lực** (O-F4-03, chốt 16/10): lấy `RoutePlanRoute` của `RoutePlan` PRIMARY (`CONFIRMED`/`ACTIVE`/`COMPLETED`), giữ chặng có `superseded_at IS NULL` **hoặc** `actual_departure_at IS NOT NULL`. Khi có RoutePlan **BACKUP `ACTIVE`** (LM duyệt ở EC2, các chặng primary chưa đi đã `superseded_at`): lộ trình = chặng **đã đi** của primary + các chặng của BACKUP có `sequence_no ≥ branchSequenceNo` (chặng `BACKUP` đầu tiên; gồm cả chặng `PRIMARY` phía sau đoạn rẽ), **không ghép theo đoạn thay thế**. Khi có RoutePlan **RETURN `ACTIVE`**: chặng đã đi + toàn bộ chặng RETURN. BACKUP/RETURN chưa `ACTIVE` (kể cả `CONFIRMED`) **không** tính; `displayOrder` = 1…n theo thứ tự đó | `RoutePlanRoute`, `RoutePlan`, `TransportPlan`                      |
| `segment.status` | **BE đã có cột `status` (migration `AddFlow4Schema`) nhưng chưa ghi** (xem mục đầu file, #8). Quy tắc M9 (O-F4-37): `actual_departure_at` null → `PLANNED`; có `actual_departure_at`, chưa có `actual_arrival_at` → `IN_TRANSIT`; có `actual_arrival_at` → `COMPLETED` (giờ đến chỉ có khi ranh giới đã xong: ký biên bản, hoặc miễn biên bản). Ranh giới sau chặng cuối = `DELIVERY` | `RoutePlanRoute`, `HandoverRecord` |
| `currentSegment` / `segment.isCurrent`                                     | Chặng `IN_TRANSIT` (duy nhất). Không có thì: Transport `READY` → chặng `displayOrder` nhỏ nhất; Transport `COMPLETED` → chặng cuối; còn lại `null`                                                                                   | `RoutePlanRoute`, `Transport`                                       |
| `routeType` (OT3)                                                          | `route_type` của `currentSegment`                                                                                                                                                                                                     | `RoutePlanRoute`                                                    |
| `isOutsourced`, `provider`                                                 | `transport_provider_id IS NOT NULL`; `provider` = `TransportProvider.provider_name` + `RoutePlanRoute.service_type`, `provider_reference` (số chuyến bay / mã đặt phà nằm ở `provider_reference`; screen ghi `flight_no`/`ferry_ref`) | `RoutePlanRoute`, `TransportProvider`                               |
| `driver`, `escort`                                                         | `Employee` của `driver_employee_id`/`escort_employee_id` (`fullName`, `employeeCode`, `phone`, `role`). `null` nếu chặng thuê ngoài                                                                                                   | `RoutePlanRoute`, `Employee`                                        |
| `departureAt`                                                              | `Transport.actual_departure_at`; chưa có thì `planned_departure_at` của chặng `displayOrder = 1`                                                                                                                                      | `Transport`, `RoutePlanRoute`                                       |
| `etaAt`                                                                    | `planned_arrival_at` của **chặng cuối** (đích). ETA theo vị trí xe do FE tính (O-F4-25), BE không lưu GPS nên **không** tính                                                                                | `RoutePlanRoute`                                                    |
| `horseCount`                                                               | Số dòng `BookingHorse` của `Transport.booking_id`                                                                                                                                                                                     | `BookingHorse`                                                      |
| `horseHealthSummary`                                                       | Với mỗi ngựa của Transport lấy `HorseHealthLog` có `checked_at` mới nhất → đếm theo `health_status`; ngựa chưa có bản ghi → `noData`. Ví dụ UC-49 "5/5 bình thường" = `normal / total`                                                | `HorseHealthLog`, `BookingHorse`                                    |
| `latestLog` (HH1), `latestHealthStatus`                                    | Bản ghi `HorseHealthLog` có `checked_at` lớn nhất của (`transport_id`, `horse_id`); `null` nếu chưa có                                                                                                                              | `HorseHealthLog`                                                    |
| `latestNote` (HH1)                                                         | `general_note`, nếu `null` thì `behavior_note` (bản Customer: bỏ qua phần ghi chú nội bộ, xem O-F4-04)                                                                                                                              | `HorseHealthLog`                                                    |
| `activeIncidents`, `activeIncidentCount`                                   | `IncidentReport` có `transport_id` = Transport và `status ∈ {REPORTED, PENDING}`                                                                                                                                                      | `IncidentReport`                                                    |
| `complianceDossiers` (OT3)                                                 | Mọi `ComplianceDossier` của `Transport` (`dossier_code`, `status`; `dossierType` ⏳ B-07 `null`), `MAIN` trước `EXTRA`; `[]` nếu chưa có                                                                                                                                                    | `ComplianceDossier`                                                 |
| `customerName`                                                             | `Booking.customer_id → Customer.full_name`                                                                                                                                                                                            | `Booking`, `Customer`                                               |
| `handoverBoundaries` (OT4)                                                 | n chặng hiệu lực → n + 1 ranh giới: ranh giới đầu (`PICKUP`), n − 1 ranh giới giữa (`TRANSFER`), ranh giới cuối (`DELIVERY`). Ranh giới giữa **miễn biên bản** khi hai chặng cùng Driver (M2). `existingHandover` = bản ghi `HandoverRecord` mới nhất `status ≠ CANCELLED` có cùng (`from_route_plan_route_id`, `to_route_plan_route_id`) | `HandoverRecord`, `RoutePlanRoute`                                  |
| `handoverRequired` (`HandoverBoundary`) | Ranh giới đầu và cuối: `true`. Ranh giới giữa: `false` khi chặng `from` và chặng `to` đều là chặng nội bộ có `driver_employee_id` **trùng nhau**, ngược lại `true` (M2, O-F4-36) | `RoutePlanRoute` |
| `arrivalAt` (`HandoverBoundary`) | `actual_arrival_at` của chặng `from` (`null` ở ranh giới đầu hoặc khi chưa có). Dù do GPS, HO7 hay HO5 ghi | `RoutePlanRoute` |
| `canCreate` (`HandoverBoundary`)                                           | Role được phép tạo (O-F4-09) **và** `handoverRequired = true` **và** chưa có `existingHandover` **và** Transport `READY` (chỉ `PICKUP`) hoặc `IN_TRANSIT` (các loại còn lại)                                                                                          | `Transport`, `HandoverRecord`, `RoutePlanRoute`                     |
| `createModes` (`HandoverBoundary`) | Khi `canCreate = true`: `LM`, `RC` → `["START_NOW","SCHEDULE"]`; `TS` → `["SCHEDULE"]`; `DRV`, `ESC` (được phân công) → `["START_NOW"]`. Ngược lại `[]` | `RoutePlanRoute` |
| `availableActions` (`HandoverRecord`)                                      | `START` khi `PLANNED`; `COMPLETE` khi `PLANNED`/`IN_PROGRESS` (người gọi là LM/RC hoặc Driver/Escort được phân công); `CANCEL` khi `PLANNED`/`IN_PROGRESS` và người gọi là LM/RC. Khác thì `[]`                                    | `HandoverRecord`                                                    |
| `plannedRoute` (GP1)                                                       | Các điểm `Location` (`latitude`, `longitude`) của chặng hiệu lực theo `displayOrder`. FE vẽ đường bằng Geoapify như Flow 3, **không lưu geometry**                                                                                  | `RoutePlanRoute`, `Route`, `Location`                               |
| `checkedBy` (HH2, HH3)                                                     | `HorseHealthLog.employee_id → Employee.full_name, employee_code`                                                                                                                                                                      | `HorseHealthLog`, `Employee`                                        |
| `microchipNumber`, `passportNumber` (screen: `microchip_code`, `passport_no`) | `Horse.microchip_number`, `Horse.passport_number`                                                                                                                                                                                  | `Horse`                                                             |
| `from.partyName`… (`HandoverRecord`)                                       | `from_party_name`, `from_contact_name`, `from_contact_phone` (snapshot); BE điền sẵn khi tạo: Customer → `Customer.full_name`, `phone`; Employee → `Employee.full_name`, `phone`                                                   | `HandoverRecord`, `Customer`, `Employee`                            |
| `truck` (GP1)                                                              | Điểm GP2 gần nhất giữ **trong bộ nhớ BE** (không DB, BR-046); `null` nếu chưa nhận điểm nào hoặc BE vừa khởi động lại (O-F4-20)                                                                                                         | bộ nhớ BE                                                           |
| `gpsSignal`, khoảng cách còn lại, ETA theo vị trí xe                       | **Không phải field API.** FE tính từ `recordedAt` và Geoapify (O-F4-18, O-F4-25)                                                                                                                                                       | —                                                                   |

## Thông báo mà BE tự ghi trong các API (không có endpoint) — BE đọc trước

Dùng cùng cơ chế SignalR của BE như Flow 3 và Flow 6 (`NotificationService.Queue` → `SaveChanges` cùng transaction → `FlushAsync` sau khi commit): mỗi người nhận một lần `Queue`, không gọi `IHubContext` trực tiếp, không `Clients.All`. Mọi thông báo của Flow 4 là **persistent notification**. Email (chỉ `DELIVERY`) do BE ghi một dòng `OutboxMessage` trong cùng transaction.

`Notification.transport_id` là `NOT NULL`: luôn lấy `transportId` của API. `Type` và `Priority` chỉ dùng enum DB (`notification_type`, `notification_priority`). `ReferenceType` dùng tên entity, `ReferenceId` là uuid của entity đó. `Title`/`Message` do BE viết; cột "Title gợi ý" chỉ là ví dụ.

| API gây ra                                                         | Người nhận                                                      | `Type`         | `Priority` | Title gợi ý                             | `ReferenceType`  | `ActionUrl`                                                  | Nguồn                                                                                             |
| ------------------------------------------------------------------ | --------------------------------------------------------------- | -------------- | ---------- | --------------------------------------- | ---------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| HL1 / HL2 khi `healthStatus = CRITICAL` hoặc `veterinarianRequired = true` | Mọi LM `is_active`; RC được phân công Transport Plan (`EmployeeTransportPlan`); **Customer của booking** (thông báo `Your horse needs urgent attention` và email, chỉ nêu tên ngựa và tình trạng, không có `veterinarianNote`) | `HORSE_HEALTH` | `URGENT`   | Critical horse health alert             | `HorseHealthLog` | `/admin/ongoing-transports/{transportId}/health`              | UC-51 bước 7 (LM + RC), AC-004 (LM) → gửi cả hai. HL2 chỉ gửi một thông báo cho cả loạt        |
| HO3 với `startNow = false` (LM/RC/TS lên lịch)                        | Employee là bên giao và bên nhận                                | `HANDOVER`     | `NORMAL`   | Handover scheduled                      | `HandoverRecord` | `/crew/transports/{transportId}/handovers/{handoverRecordId}` | Ngoài UC                                                                                          |
| HO5 `PICKUP`                                                       | Customer                                                        | `TRANSPORT`    | `HIGH`     | Your horses have been picked up         | `HandoverRecord` | `/bookings/{bookingId}/transports/{transportId}`                             | Ngoài UC (UC-62 chỉ nêu `Transport → IN_TRANSIT`)                                                 |
| HO5 `PICKUP`                                                       | LM, RC                                                          | `TRANSPORT`    | `NORMAL`   | Transport started                       | `HandoverRecord` | `/admin/ongoing-transports/{transportId}`                    | Ngoài UC                                                                                          |
| HO5 `TRANSFER` (và `BORDER_HANDOVER`, `CARRIER_HANDOVER` khi B-03 xong) | Driver, Escort của chặng `to`                                   | `ROUTE`        | `HIGH`     | You can start your segment              | `HandoverRecord` | `/crew/transports/{transportId}`                             | UC-62 bước 9 (quyền chuyển cho chặng tiếp theo)                                                   |
| HO5 `DELIVERY`                                                     | Customer                                                        | `HANDOVER`     | `HIGH`     | Your horses have been delivered         | `HandoverRecord` | `/bookings/{bookingId}/transports/{transportId}`                             | UC-62 bước 9 + Email (UC-65) qua `OutboxMessage`; mở cổng khiếu nại 24 giờ (BR-037)              |
| HO5 `DELIVERY`                                                     | LM, RC                                                          | `HANDOVER`     | `NORMAL`   | Transport completed                     | `HandoverRecord` | `/admin/ongoing-transports/{transportId}`                    | UC-62 bước 9 (đủ điều kiện lập `FINAL`, UC-67)                                                    |
| HO6 (hủy mốc)                                                      | RC của Transport Plan; Employee là bên giao/nhận                | `HANDOVER`     | `HIGH`     | Handover cancelled                      | `HandoverRecord` | `/admin/ongoing-transports/{transportId}`                    | UC-62 ALT-03 bước 5 (RC lập mốc mới)                                                              |
| GP3 (Driver từ chối quyền vị trí)                                  | RC được phân công                                               | `TRANSPORT`    | `HIGH`     | Driver GPS sharing is disabled          | `Transport`      | `/admin/ongoing-transports/{transportId}`                    | UC-53 EXC-01 bước 3                                                                               |

---

## 0. Quy ước chung

Kế thừa `api-contract/flow1.md`, `flow2.md`, `flow3.md`, `flow6.md`: Base URL `/api/v1`, ID `uuid`, timestamp ISO 8601 UTC, ngày `YYYY-MM-DD`, field camelCase bám tên cột ERD, endpoint 🔒 `Authorization: Bearer <accessToken>`, response envelope `{ isSuccess, code, message, value }`, lỗi có `errorCode` và `errors` nằm **ngoài** `value`.

**Riêng Flow 4:**

- **Upload file:** `Content-Type: multipart/form-data`. Ảnh sức khỏe: field `files` (mảng, **tối đa 1** tới khi B-04 xong). Chữ ký: field `senderSignature`, `receiverSignature` (mỗi field một file). Ảnh: JPG/JPEG/PNG ≤ 10 MB (BR-013); chữ ký PNG ≤ 200 KB. Trường văn bản đi cùng là form field phẳng (không lồng JSON). API nhận file khác là JSON.
- **Phân trang:** như flow3 (`pageIndex`, `pageSize` mặc định 20, `sortBy` dạng `departureAt:asc`; response `items`, `pageIndex`, `pageSize`, `totalItems`, `totalPages`). Danh sách rỗng trả `200` với `items: []`.
- **Chống ghi đè:** API đổi trạng thái biên bản (HO5, HO6) gửi `lastUpdatedAt` (giá trị `updatedAt` FE đang giữ); lệch → `409 HANDOVER_MODIFIED` (BR-038).
- **Mã tự sinh:** `handoverCode = HO-YYYYMMDD-XXXX` (BR-016); `XXXX` 4 chữ số, unique, retry tối đa 20 lần. Server sinh, client không gửi. `sequenceNo` do server cấp (R12).
- **Không có kênh realtime theo chuyến:** FE polling (O-F4-17). Mọi API đọc trả thêm `serverTime` để FE hiển thị "Đang hiển thị dữ liệu lúc …" khi mất mạng (UC-49 EXC-01).
- **Tên field khác UC/screen:** `microchipNumber` (screen `microchip_code`), `passportNumber` (`passport_no`), `logType`/`healthStatus` (`horse_health_log_type`/`horse_health_status`), `providerReference` (`flight_no`/`ferry_ref`), `photos[]` (`photo_urls`).
- **Actor viết tắt:** `LM` = Logistics Manager, `RC` = Fleet & Route Coordinator, `TS` = Transport Specialist, `DRV` = Driver, `ESC` = Escort, `CUS` = Customer.

**Lỗi chung** (không lặp lại ở từng API):

| HTTP | errorCode                  | Khi nào                                                                                                                                                                                   |
| ---- | -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 400  | `VALIDATION_ERROR`         | Thiếu field bắt buộc / sai kiểu / sai khoảng giá trị; `errors[]` liệt kê `{ field, message }`                                                                                              |
| 401  | `UNAUTHORIZED`             | Token sai hoặc hết hạn                                                                                                                                                                    |
| 403  | `FORBIDDEN`                | Sai role, hoặc DRV/ESC không được phân công vào Transport (O-F4-05)                                                                                                                       |
| 404  | `TRANSPORT_NOT_FOUND`      | Transport không tồn tại, **hoặc là của Customer khác** (Customer không được biết Transport có tồn tại)                                                                                    |
| 500  | `SYSTEM_ERROR`             | Lỗi hệ thống                                                                                                                                                                              |

**Quy ước HTTP cho lỗi nghiệp vụ:** như flow3 — `404` không tìm thấy · `409` xung đột trạng thái / trùng / bị sửa trước · `422` vi phạm quy tắc nghiệp vụ.

**Bỏ qua trong contract này:** không trả `statusName`; không có API lịch sử chặng (đã bỏ theo BR-046); không có sửa/xóa `HorseHealthLog` (bất biến); không có sửa nội dung biên bản bàn giao ngoài HO5 (không lưu nháp); không có "link xác nhận" cho Customer ký (O-F4-10); không có hoàn tác biên bản `COMPLETED`.

---

## 1. Tài liệu khác cần cập nhật

Không phải conflict của contract: đây là chỗ UC/screen/DB cũ đang lệch với contract, cần sửa cho khớp.

| Tài liệu                                              | Nội dung cần sửa                                                                                                                                                                                                                                                                     |
| ----------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| UC-49 (3 chỗ), UC-53, UC-54, screen §2, 3, 5, 7, 8, 12 | Đổi `VEHICLE_DRIVER` → `DRIVER` (E1)                                                                                                                                                                                                                                                 |
| UC-49 (Context) và screen §3                          | Hai câu mâu thuẫn: tiến độ chặng "không phải status riêng trong CSDL" **và** "lưu trực tiếp tại cột `status` của `RoutePlanRoute`" (B-06). Screen §3 phần quy tắc dùng `actual_start_at`/`actual_end_at`, bảng data lại dùng `actual_departure_at`/`actual_arrival_at` (E10). Thống nhất một cách |
| UC-49 (Tab 1) và screen §2                            | UC-49 có "trạng thái chặng", "trạng thái bộ hồ sơ pháp lý"; screen §2 thiếu. Contract trả `currentSegment.status` và `complianceDossiers` (nhiều hồ sơ theo BR-048). Screen ghi `flight_no`/`ferry_ref` nhưng DB chỉ có `provider_reference`                                         |
| UC-49, screen §1, §2                                  | "Sự cố đang xử lý" chưa nói Customer thấy được gì (O-F4-04). Link sang báo cáo sự cố (Flow 5) chưa có route (O-F4-16)                                                                                                                                                                |
| UC-51 (Preconditions, bước 7)                         | Ghi `EmployeeTransportPlan` là bảng phân công Escort; thực tế Escort nằm ở `RoutePlanRoute.escort_employee_id` (O-F4-05). Bước 7 "lấy tọa độ GPS" không có cột lưu (B-05)                                                                                                             |
| UC-51 (NFR) và UC-52 (NFR, ALT-01)                    | UC-51: bản ghi bất biến. UC-52: sửa/xóa ảnh trong 30 phút, bổ sung ảnh sau. RACI cho ESC quyền `CRU.O` (sửa). Thống nhất theo O-F4-12                                                                                                                                                |
| UC-52, screen §6, §10                                 | "Tối đa 5 ảnh", `photo_urls`, geotag từng ảnh: BR-049 chỉ nói danh sách URL; DB chỉ có `photo_url` (B-04). Screen §6 `gps_coordinates` (B-05)                                                                                                                                          |
| UC-53                                                 | Preconditions còn `VEHICLE_DRIVER` và "đã bắt đầu chặng xe"; Trigger "Driver bắt đầu chặng" và Dependencies UC-50 không còn (UC-50 `NOT_USE`) → đổi thành Driver bấm **[Chia sẻ vị trí]** (O-F4-13). **AC-004** "hoàn chỉnh vệt đường đã qua" **mâu thuẫn** ALT-01/BR-046 (không nội suy). Thiếu ngưỡng 15–30 giây và `LOST` (O-F4-18); ai tính ETA/khoảng cách (O-F4-25); chọn một trong WebSocket/SSE (O-F4-20); bán kính geofence đã chốt 500 m (O-F4-21) |
| UC-54 ALT-02 và screen §5, §6                         | "Ghi chú nội bộ bảo mật" chưa định nghĩa (O-F4-04). Screen §5 `latest_location` chỉ có dạng chữ (`locationDescription`), `gps_coordinates` ⏳ (B-05)                                                                                                                                 |
| UC-62                                                 | Bước 9 `DELIVERY` ghi `actual_arrival_at = thời điểm hiện tại` là đúng (19/10: giờ ký là mốc chính thức), còn Context/BR-045 coi đó chỉ là **fallback** của GPS nên cần sửa; ALT-02 còn ghi `to_type = EMPLOYEE` (BR-047: `PROVIDER`, B-03); bước 2 `BORDER_HANDOVER`: bên giao/nhận là Driver ↔ Driver (O-F4-22, đã chốt); Precondition 3 chỉ đúng khi có GPS (O-F4-01); Precondition 1 "link xác nhận" bỏ (O-F4-10); thiếu hiệu ứng lên `TransportPlan`/`Vehicle` (O-F4-02); nên **chuyển file UC-62 vào `flow4/`** để khớp screen "Flow 4+62". **19/10:** thêm miễn biên bản khi cùng Driver ở ranh giới giữa, giờ ký ghi đè giờ GPS (M2, M6), và bước popup ở điểm cuối chặng (một lựa chọn theo `handoverRequired`) |
| `business/business-rules.md` BR-045, BR-046; UC-53 AC; screen §3, §7, §12 | BR-045 còn ghi `actual_end_at` do **GPS** ghi và biên bản chỉ là fallback; BR-046 ghi `COMPLETED` = "đã hoàn tất biên bản hoặc mốc chuyển tiếp". Sửa theo [mục đầu file](#đổi-nghiệp-vụ-mốc-thời-gian-chặng--bàn-giao-19102026--be-đọc-trước): giờ ký là mốc chính thức, GPS chỉ ghi tạm ở ranh giới miễn biên bản (cùng Driver), trạng thái chặng theo M9. UC-53 và screen §7: thêm popup khi xe vào 500 m điểm cuối chặng, **một** lựa chọn theo `handoverRequired` ("Tạo biên bản" khi `true`, "Cập nhật giờ đến" khi `false`); screen §3, §12: nút [Create Handover Record] ẩn ở ranh giới miễn biên bản |
| Screen §4                                             | Đã `[DEPRECATED]`; còn xóa nốt mã màn hình SCR-F4-004 trong các tài liệu phân công/prototype                                                                                                                                                                                         |
| Screen §11, §12                                       | `PLANNED` "sinh sẵn" không có nguồn sinh (O-F4-08). `from_type`/`to_type` có `PROVIDER` nhưng DB chưa có (B-03). Screen §12 liệt kê `handover_type` cho phép chọn cả `BORDER_HANDOVER`, `CARRIER_HANDOVER`. Tên cột screen theo DB (`from_party_name`…) khác tên field contract (xem `HandoverRecord` mục 3.9) |
| `racehorse_transport_physical_erd_final_v8.dbml`      | **Cần DB mới (V9):** `handover_party_type` + `PROVIDER` và cột provider ở `HandoverRecord` (B-03); nhiều ảnh cho `HorseHealthLog`/`HorseHealthIncidentDetail` (B-04); `latitude`/`longitude` ở `HorseHealthLog` (B-05); `RoutePlanRoute.status` (B-06); `ComplianceDossier.dossier_type` + bỏ `unique(transport_id)` (B-07). Ghi chú #13 nới cho lộ trình ghép (O-F4-03); comment `IncidentReport.category` 3 giá trị nhưng enum có 4 (E7); nhãn "FLOW 3 - EXECUTION"/"FLOW 4 - INCIDENT" lệch số Flow theo thư mục UC |
| `api-contract/flow3.md`                               | `Segment.actualDepartureAt/actualArrivalAt` ghi "Flow 4 ghi": làm rõ do HO5 và geofence GPS ghi (O-F4-01). `Segment.status` `PENDING/IN_PROGRESS` đổi sang `PLANNED/IN_TRANSIT` khi B-06 xong. **Các API Flow 3 phải sửa do BR-048, B-08, BACKUP hỗn hợp và VND (TP1, TP3, TP4, AB2, RP1, RP4, RP7, EC1, EC2, EC3): xem [API của flow cũ phải sửa](#api-của-flow-cũ-phải-sửa-do-đổi-business-rule-15102026--be-đọc-trước) ở đầu file.** Các `ActionUrl` "trang của Flow 4" nay là `/crew/transports/{transportId}` (Driver/Escort) và `/admin/ongoing-transports/{transportId}` (Back Office); Customer `/bookings/{bookingId}/transports/{transportId}` (route từng tab: `screen/flow4-frontend-task-assignment.md` mục 1.1) |
| `api-contract/flow1.md`                               | **B1, B5 và object `Booking` thêm 4 field toạ độ (X14, B-09).** B9 không đổi. Xem [API của flow cũ phải sửa](#api-của-flow-cũ-phải-sửa-do-đổi-business-rule-15102026--be-đọc-trước) |
| `api-contract/flow6.md`                               | **Chỉ VND, số nguyên, bỏ `currency` khỏi request IV2/IV3/IV8, cổng SePay (X15).** Xem mục đầu file này |

---

## 2. Quy tắc nghiệp vụ & state machine

### 2.0. Luồng tổng thể

```text
Flow 3: RoutePlan PRIMARY CONFIRMED, Driver + Escort đã gán → Transport READY (Flow 3 C29)
  ↓
[ESC] PRE_TRIP_CHECK cho từng ngựa                                              [HL1 / HL2]   (Transport READY)
  ↓
[DRV/ESC/LM/RC] Biên bản PICKUP: Customer → Employee, ký e-POD                  [HO3 → HO5]
  → Transport READY → IN_TRANSIT; chặng 1 khởi hành; RoutePlan CONFIRMED → ACTIVE (O-F4-01, 02)
  ↓
Trên đường, mỗi 4–6 giờ ở trạm dừng:
  [ESC] ROUTINE_CHECK / REST_STOP_CHECK / BORDER_CHECK ...                      [HL1 / HL2]
  [DRV] chia sẻ vị trí 15 giây/lần; BE geofence có thể ghi actual_arrival_at       [GP2]
  [LM/RC/TS/CUS] xem Tab 1–4                                                      [OT3, OT4, HH1–HH3, GP1]
  ↓
Cuối mỗi chặng nội bộ: Biên bản TRANSFER (Driver chặng n → Driver chặng n+1)    [HO3 → HO5]
  → chặng n đến, chặng n+1 khởi hành
  ↓
Chặng cuối: [ESC] POST_TRIP_CHECK → Biên bản DELIVERY: Employee → Customer      [HO3 → HO5]
  → Transport COMPLETED; RoutePlan COMPLETED; mở lập hóa đơn FINAL (UC-67); mở khiếu nại 24 giờ (UC-63)
```

### 2.1. Enum

Mọi enum dùng **đúng giá trị DB V8** (đã đối chiếu `racehorse_transport_physical_erd_final_v8.dbml`).

| Enum (DB)               | Giá trị                                                                                              | Ghi chú                                                                                                     |
| ----------------------- | ---------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `transport_status`      | `CREATED, PLANNING, READY, IN_TRANSIT, COMPLETED, CANCELLED`                                         | Flow 4 **đọc** `READY, IN_TRANSIT, COMPLETED`; **ghi** `IN_TRANSIT` (PICKUP), `COMPLETED` (DELIVERY)         |
| `route_type`            | `PRIMARY, BACKUP, RETURN`                                                                            | Cột của `RoutePlanRoute`                                                                                    |
| `route_plan_status`     | `DRAFT, CONFIRMED, ACTIVE, COMPLETED, CANCELLED, PENDING_LEGAL_REVIEW, PENDING_MANAGER_APPROVAL, REJECTED_BY_MANAGER, APPROVED` | Flow 4 ghi `CONFIRMED → ACTIVE` (PICKUP), `ACTIVE → COMPLETED` (DELIVERY). Flow 3 chỉ dùng 5 giá trị đầu (V7); V8 có thêm 4 giá trị chưa dùng ở Flow 3/4 |
| `transport_plan_status` | `DRAFT, PENDING, APPROVED, IN_PROGRESS, COMPLETED, CANCELLED`                                        | Flow 4 ghi `APPROVED → IN_PROGRESS → COMPLETED` (O-F4-02)                                                   |
| `vehicle_status`        | `AVAILABLE, ASSIGNED, IN_USE, MAINTENANCE, INACTIVE, SUSPENDED, OUT_OF_SERVICE`                      | Flow 4 ghi `ASSIGNED → IN_USE → AVAILABLE` (O-F4-02). V8 có thêm `SUSPENDED`, `OUT_OF_SERVICE` so với V7    |
| `transport_mode`        | `ROAD, SEA, AIR`                                                                                     |                                                                                                             |
| `horse_health_log_type` | `PRE_TRIP_CHECK, ROUTINE_CHECK, BORDER_CHECK, REST_STOP_CHECK, INCIDENT_FOLLOWUP, POST_TRIP_CHECK, OTHER` | Cột `log_type`                                                                                              |
| `horse_health_status`   | `NORMAL, OBSERVATION_REQUIRED, AT_RISK, CRITICAL`                                                    | Cột `health_status`. Màu: xanh lá / vàng hổ phách / cam / đỏ                                                |
| `hydration_status`      | `NORMAL, MILD_DEHYDRATION, MODERATE_DEHYDRATION, SEVERE_DEHYDRATION`                                 | DB cho phép `null`; API HL1 **bắt buộc** (screen §9)                                                        |
| `handover_type`         | `PICKUP, TRANSFER, BORDER_HANDOVER, CARRIER_HANDOVER, DELIVERY, OTHER`                               | `CARRIER_HANDOVER` ⏳ B-03 (cần `PROVIDER`); `BORDER_HANDOVER` Driver ↔ Driver (O-F4-22)                                   |
| `handover_status`       | `PLANNED, IN_PROGRESS, COMPLETED, CANCELLED`                                                         |                                                                                                             |
| `handover_party_type`   | `CUSTOMER, EMPLOYEE`                                                                                 | Cột `from_type`, `to_type`. **`PROVIDER` (BR-047) chưa có trong DB V8** ⏳ B-03: contract nhận làm giá trị định sẵn, BE từ chối tới khi DB thêm |
| `incident_category`     | `VEHICLE, HORSE_HEALTH, BOTH, ROUTE_CHANGE`                                                          |                                                                                                             |
| `incident_severity`     | `LOW, MEDIUM, HIGH, CRITICAL`                                                                        | Hiển thị cho nhân viên                                                                                      |
| `incident_status`       | `REPORTED, PENDING, RESOLVED, CANCELLED`                                                             | `REPORTED`, `PENDING` = đang xử lý (UC-49)                                                                  |
| `compliance_dossier_status` | `DRAFT, IN_PREPARATION, READY_FOR_SUBMISSION, SUBMITTED, PENDING, APPROVED, REJECTED, CLOSED`    | Chỉ để hiển thị ở Tab 1                                                                                     |
| `location_type`         | `CITY, BORDER_GATE, AIRPORT, SEAPORT, STABLE, REST_STOP, OTHER`                                      | `LocationBrief.locationType`                                                                                |
| `employee_role`         | (gồm) `LOGISTICS_MANAGER, TRANSPORT_SPECIALIST, FLEET_ROUTE_COORDINATOR, DRIVER, ESCORT`             | Dùng cho `CrewMember.role`                                                                                  |
| `notification_type`     | (gồm) `TRANSPORT, ROUTE, HANDOVER, HORSE_HEALTH`                                                     |                                                                                                             |
| `notification_priority` | `LOW, NORMAL, HIGH, URGENT`                                                                          | Flow 4 dùng `NORMAL`, `HIGH`, `URGENT`                                                                      |

> **Không phải enum DB (khái niệm của API):** `segment.status` = `PLANNED, IN_TRANSIT, COMPLETED` (UC/screen quy định, DB V8 chưa có cột — B-06, E2); `availableActions` của biên bản = `START, COMPLETE, CANCEL`; `allowedHandoverTypes`; `gpsSignal` = `LIVE, DELAYED, LOST` (FE tính, E4); `dossierType` = `MAIN, EXTRA` ⏳ B-07 (E11).

### 2.2. State machine biên bản bàn giao

```text
        HO3 startNow=false          HO4 start                 HO5 complete
 (tạo) ────────────────► PLANNED ──────────────► IN_PROGRESS ───────────────► COMPLETED   (bất biến)
   │                        │                        │
   │ HO3 startNow=true      │ HO6 cancel             │ HO6 cancel
   └───────────────────────────────────────────────► IN_PROGRESS
                            ▼                        ▼
                        CANCELLED  (terminal)    CANCELLED
```

`PLANNED` **không** sang `COMPLETED` trực tiếp: Driver/Escort phải bấm HO4 (`START`) rồi mới HO5 (đổi 19/10; BE hiện còn cho HO5 thẳng từ `PLANNED`, xem mục đầu file, #11). `COMPLETED` và `CANCELLED` là trạng thái cuối, **bất biến** (BR-025): mọi API ghi → `409 INVALID_HANDOVER_STATUS`.

### 2.3. Quy tắc

| #   | Quy tắc                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| R1  | **Phân quyền (ma trận ở Mục 2.4).** Server luôn kiểm tra role và phạm vi, không chỉ ẩn nút ở FE. `LM`, `RC`, `TS` xem **mọi** Transport (screen §1 ghi rõ; khác Flow 3 R1, nơi RC/TS chỉ thấy plan được phân công). `DRV`, `ESC` chỉ Transport được phân công (O-F4-05). `CUS` chỉ Transport thuộc Booking của mình. Customer truy cập Transport của người khác → `404 TRANSPORT_NOT_FOUND`; DRV/ESC không được phân công → `403 FORBIDDEN`.                                                                                                                           |
| R2  | **Trạng thái Transport được xem (UC-49 Precondition 2):** `READY`, `IN_TRANSIT`, `COMPLETED`. Transport `CREATED`, `PLANNING`, `CANCELLED` → `409 INVALID_TRANSPORT_STATUS` ở mọi API đọc theo `transportId` (kể cả Customer). RoutePlan phải `CONFIRMED`, `ACTIVE` hoặc `COMPLETED` (UC-49 Precondition 3 ghi `ACTIVE`; `READY` thì RoutePlan còn `CONFIRMED`).                                                                                                                                                                                                   |
| R3  | **Lộ trình hiệu lực (O-F4-03):** Tab 2, `currentSegment`, `HandoverBoundary` đều tính trên lộ trình hiệu lực (công thức ở bảng "Field BE tính"). Chặng `superseded_at` mà **chưa đi** thì ẩn; đã đi thì vẫn hiện với `status` như bình thường.                                                                                                                                                                                                                                                                                                                |
| R4  | **Ghi nhật ký sức khỏe (HL1, HL2):** chỉ `ESC` được phân công; Transport `READY` hoặc `IN_TRANSIT` (UC-51 Precondition 3), nếu không `409 INVALID_TRANSPORT_STATUS`. `horseId` phải thuộc `BookingHorse` của Booking (`422 HORSE_NOT_IN_TRANSPORT`). `logType`, `healthStatus`, `hydrationStatus` bắt buộc. `veterinarianNote` chỉ nhận khi `veterinarianRequired = true`, không thì `400 VALIDATION_ERROR`. Sinh hiệu ngoài khoảng ở O-F4-06 → `422 VITAL_SIGNS_OUT_OF_RANGE`. `checkedAt` mặc định `now()`; không được ở tương lai quá 5 phút. Mọi bản ghi `employee_id` = Escort gọi.              |
| R5  | **Cảnh báo khẩn cấp (UC-51 bước 7, AC-004):** `healthStatus = CRITICAL` **hoặc** `veterinarianRequired = true` → trong cùng transaction ghi `Notification` `URGENT` cho LM và RC (bảng Thông báo). Contract **không** tự tạo `IncidentReport`: khi `healthStatus = CRITICAL` response trả `effects.canReportIncident = true` để FE hiện nút sang UC-56 (Flow 5).                                                                                                                                                                                              |
| R6  | **Bất biến:** `HorseHealthLog` không có API sửa/xóa (O-F4-12, UC-51 NFR). `HandoverRecord` `COMPLETED` hoặc `CANCELLED` là chỉ đọc (BR-025).                                                                                                                                                                                                                                                                                                                                                                                                                       |
| R7  | **Tạo biên bản (HO3):** người tạo hợp lệ ở O-F4-09. `transportId` phải `READY` (chỉ ranh giới đầu) hoặc `IN_TRANSIT` (các ranh giới còn lại), nếu không `409 INVALID_TRANSPORT_STATUS`. **Cặp chặng theo ranh giới:** ranh giới đầu — `fromRoutePlanRouteId = null`, `toRoutePlanRouteId` = chặng `displayOrder = 1` (loại `PICKUP`; `CARRIER_HANDOVER` ⏳ B-03 khi chặng 1 thuê ngoài); ranh giới giữa — cả hai có giá trị, liền kề trong lộ trình hiệu lực (R3) (loại `TRANSFER`, `BORDER_HANDOVER`, `CARRIER_HANDOVER` ⏳); ranh giới cuối — `fromRoutePlanRouteId` = chặng cuối, `toRoutePlanRouteId = null` (loại `DELIVERY`; `CARRIER_HANDOVER` ⏳ khi chặng cuối thuê ngoài); `OTHER` — tùy ý. Sai mẫu → `422 INVALID_SEGMENT_PAIR`. **Ranh giới giữa mà hai chặng cùng một Driver → `422 HANDOVER_NOT_REQUIRED`** (M2, O-F4-36). Đã có bản ghi `status ≠ CANCELLED` cùng cặp chặng và loại → `409 HANDOVER_ALREADY_EXISTS` (`value.handoverRecordId`). **Hiệu ứng mở/đóng chuyến theo vị trí ranh giới** (đầu = mở chuyến, cuối = đóng chuyến), không theo tên loại (UC-62: "`DELIVERY` hoặc `CARRIER_HANDOVER` chặng cuối"). |
| R8  | **Các bên (DB ghi chú #12, #14; BR-047):** BE **tự suy ra** bên giao/nhận từ vị trí ranh giới và chặng; client không gửi (trừ `OTHER`). Ranh giới đầu: giao = `CUSTOMER` của Booking, nhận = Driver chặng 1 (`EMPLOYEE`) — hoặc `PROVIDER` của chặng 1 nếu thuê ngoài ⏳. `TRANSFER`/`BORDER_HANDOVER`: giao = Driver chặng `from`, nhận = Driver chặng `to` (`EMPLOYEE`). Ranh giới cuối: giao = Driver chặng cuối (`EMPLOYEE`) — hoặc `PROVIDER` của chặng cuối ⏳ — nhận = `CUSTOMER`. Ranh giới có chặng thuê ngoài ở giữa: `CARRIER_HANDOVER`, một bên `PROVIDER` ⏳. `OTHER`: client gửi `fromType`, `toType` và ID tương ứng. Quy tắc XOR: `*_type = CUSTOMER` thì chỉ `*_customer_id` có giá trị; `EMPLOYEE` thì chỉ `*_employee_id`; `PROVIDER` ⏳ thì chỉ `*_transport_provider_id`. Tạo `TRANSFER` ở ranh giới có chặng thuê ngoài → `422 OUTSOURCED_SEGMENT` (dùng `CARRIER_HANDOVER`); loại cần `PROVIDER` khi DB chưa có → `422 HANDOVER_TYPE_NOT_SUPPORTED` (B-03). |
| R9  | **Hoàn tất (HO5) — bắt buộc:** `horseConditionNote`, `documentHandoverNote`, `equipmentHandoverNote` (screen §12 ✅; mỗi trường ≥ 1 ký tự sau trim), cả hai ảnh chữ ký `senderSignature` và `receiverSignature` (thiếu → `400 SIGNATURE_REQUIRED`). `discrepancyNote` tùy chọn, **để trống/`null` nếu không có sai lệch**. Có `discrepancyNote` thì vẫn hoàn tất bình thường (UC-62 ALT-01). Người gọi: LM, RC, hoặc Driver/Escort được phân công vào chặng `from` hoặc `to`. **Chỉ khi biên bản `IN_PROGRESS`** (đã HO4, hoặc tạo `startNow = true`); `PLANNED` → `409 INVALID_HANDOVER_STATUS`. **Phải còn trong 500 m** quanh điểm bàn giao theo `latitude`/`longitude` gửi kèm (cùng bán kính với GP2), nếu không `422 NOT_IN_HANDOVER_RADIUS` (O-F4-40).                                                                                                                      |
| R10 | **Hiệu ứng khi HO5 thành công (O-F4-01, O-F4-02)**, trong **một** transaction (BR-038): bảng ở Mục 8.5.                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| R11 | **Hủy (HO6):** chỉ LM hoặc RC; biên bản `PLANNED`/`IN_PROGRESS`; `cancellationReason` ≥ 10 ký tự sau trim. Hủy biên bản `PICKUP`/`TRANSFER` không đổi dữ liệu chặng (chưa có hiệu ứng nào). Biên bản `COMPLETED` không hủy được → `409 INVALID_HANDOVER_STATUS`.                                                                                                                                                                                                                                                                                                  |
| R12 | **`sequenceNo`:** server cấp `max(sequence_no) + 1` của Transport (kể cả bản ghi đã hủy, để tôn trọng unique `(transport_id, sequence_no)`); retry khi trùng. Thứ tự này là **thứ tự tạo**, không nhất thiết trùng thứ tự địa lý (FE sắp theo `sequenceNo` ở HO1, còn Tab 2 sắp theo chặng).                                                                                                                                                                                                                                                                |
| R13 | **Atomic:** mỗi API ghi lưu `HorseHealthLog`/`HandoverRecord` + hiệu ứng lên `Transport`/`RoutePlan`/`RoutePlanRoute`/`TransportPlan`/`Vehicle` + `Notification`/`OutboxMessage` bằng **một** `SaveChanges`/transaction; `FlushAsync` đẩy SignalR sau khi commit. Lỗi thì rollback toàn bộ.                                                                                                                                                                                                                                                           |
| R14 | **Tải tệp:** lưu file trước, ghi URL vào `photo_url`/`sender_signature_url`/`receiver_signature_url`; lỗi ghi DB thì xóa tệp mồ côi. Sai định dạng/dung lượng → `400 INVALID_IMAGE` (message theo UC-52 EXC-01: "Only JPG, JPEG, PNG images up to 10MB are accepted. Please try again.").                                                                                                                                                                                                                                                                       |
| R15 | **Customer:** chỉ thấy biên bản `PICKUP` và `DELIVERY` của Booking mình (screen §13); các loại khác không xuất hiện ở HO1 và HO2 trả `404 HANDOVER_RECORD_NOT_FOUND`. Các field ẩn theo O-F4-04.                                                                                                                                                                                                                                                                                                                                                              |
| R16 | **Tab 4 / GPS (UC-53):** chỉ `LM`, `RC`, `TS`, `CUS`. `DRV`/`ESC` không gọi GP1 (`403 FORBIDDEN`) để tránh tải bản đồ trên di động (UC-53 AC-002). Server cũng chặn, không chỉ ẩn tab ở FE.                                                                                                                                                                                                                                                                                                                                                         |
| R17 | **Mốc thời gian chặng (M1–M9):** giờ ký (HO5) ghi đè giờ đến của chặng `from` và giờ đi của chặng `to`; GP2 chỉ ghi giờ đến tạm khi còn `null` **và chỉ ở ranh giới miễn biên bản** (cùng Driver), ghi luôn giờ đi chặng kế; ranh giới cần biên bản GP2 không ghi gì; HO7 cho Driver ghi đè giờ đến khi miễn biên bản và còn trong 500 m. Chi tiết và việc BE phải sửa: [mục đầu file](#đổi-nghiệp-vụ-mốc-thời-gian-chặng--bàn-giao-19102026--be-đọc-trước). |

### 2.4. Ma trận quyền

| API                       | LM  | RC  | TS  | DRV         | ESC         | CUS                  |
| ------------------------- | --- | --- | --- | ----------- | ----------- | -------------------- |
| OT1 Danh sách chuyến      | ✅  | ✅  | ✅  | —           | —           | —                    |
| OT2 Chuyến của tôi        | —   | —   | —   | ✅          | ✅          | —                    |
| OT3, OT4 Tab 1, Tab 2     | ✅  | ✅  | ✅  | ✅ (được phân công) | ✅ (được phân công) | ✅ (Booking của mình) |
| HH1–HH3 Tab 3             | ✅  | ✅  | ✅  | ✅ (được phân công) | ✅ (được phân công) | ✅ (Booking của mình, ẩn nội bộ) |
| HL1, HL2 Ghi nhật ký      | —   | —   | —   | —           | ✅ (được phân công) | —                    |
| HO1, HO2 Xem biên bản     | ✅  | ✅  | ✅  | ✅ (được phân công) | ✅ (được phân công) | ✅ (chỉ `PICKUP`/`DELIVERY`) |
| HO3 Tạo biên bản | ✅ | ✅ | ✅ (chỉ lên lịch `startNow = false`) | ✅ (được phân công) | ✅ (được phân công) | — |
| HO4, HO5 Bắt đầu / hoàn tất | ✅ | ✅ | — | ✅ (được phân công) | ✅ (được phân công) | — |
| HO6 Hủy                   | ✅  | ✅  | —   | —           | —           | —                    |
| HO7 Xác nhận đến điểm cuối chặng (miễn biên bản) | — | — | — | ✅ (Driver của chặng `from`) | — | — |
| GP1 Bản đồ (Tab 4)        | ✅  | ✅  | ✅  | —           | —           | ✅ (Booking của mình) |
| GP2, GP3 Gửi vị trí       | —   | —   | —   | ✅ (được phân công) | —           | —                    |

---

## 3. Object dùng chung

Mọi `...Id` là `uuid` (string).

### 3.1. `CrewMember`

```json
{
  "employeeId": "uuid",
  "employeeCode": "EMP-2026-081",
  "fullName": "Tran Van Nam",
  "role": "DRIVER",
  "phone": "+33 6 12 34 56 78"
}
```

`role` ∈ `DRIVER`, `ESCORT`. `phone` là `Employee.phone`, nullable; với `CUS` luôn `null` (O-F4-04).

### 3.2. `LocationBrief`

Như Flow 3 mục 3.2: `locationId`, `locationName`, `locationType`, `city`, `country`, `latitude`, `longitude`.

### 3.3. `ProviderBrief`

| Field                  | Type           | Mô tả                                                                        |
| ---------------------- | -------------- | ---------------------------------------------------------------------------- |
| `transportProviderId`  | uuid           |                                                                              |
| `providerName`         | string         | `TransportProvider.provider_name`                                            |
| `serviceType`          | string \| null | `RoutePlanRoute.service_type`                                                |
| `providerReference`    | string \| null | `RoutePlanRoute.provider_reference` (số chuyến bay, mã đặt phà…); ≤ 150 ký tự |

### 3.4. `TrackingSegment` (một chặng hiệu lực)

Cấu trúc mở rộng từ `Segment` của Flow 3 (mục 3.5), thêm `displayOrder`, `isCurrent`. **Không có** `lastUpdatedBy`, `gpsCoordinates` `status` chờ B-06.

| Field                                     | Type                    | Mô tả                                                                                                                                  |
| ----------------------------------------- | ----------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `routePlanRouteId`                        | uuid                    |                                                                                                                                        |
| `routePlanId`, `routePlanCode`            | uuid, string            | RoutePlan chứa chặng (có thể khác nhau giữa các chặng: chặng đã đi thuộc RoutePlan cũ, các chặng còn lại thuộc phương án BACKUP/RETURN `ACTIVE`)                                                        |
| `sequenceNo`                              | number                  | Thứ tự trong **RoutePlan của chính chặng**                                                                                             |
| `displayOrder`                            | number                  | Thứ tự trong **lộ trình hiệu lực**, 1…n. FE hiển thị "Chặng {displayOrder}"                                                             |
| `routeType`                               | string                  | `route_type`                                                                                                                           |
| `transportMode`                           | string                  | `transport_mode` của `Route`                                                                                                           |
| `fromLocation` / `toLocation`             | `LocationBrief`         |                                                                                                                                        |
| `distanceKm`                              | number \| null          | `Route.distance_km`                                                                                                                    |
| `status`                                  | string                  | `PLANNED`, `IN_TRANSIT`, `COMPLETED` theo M9 (O-F4-37): `IN_TRANSIT` khi có `actual_departure_at` và chưa có `actual_arrival_at`; `COMPLETED` khi có `actual_arrival_at` (chỉ có sau khi ranh giới đã xong: biên bản ký, hoặc miễn biên bản). BE đã có cột nhưng chưa ghi (mục đầu file, #8) |
| `isCurrent`                               | boolean                 | `true` đúng cho `currentSegment`. FE tô xanh dương + nhãn "Đang di chuyển"                                                              |
| `plannedDepartureAt` / `plannedArrivalAt` | string                  |                                                                                                                                        |
| `actualDepartureAt` / `actualArrivalAt`   | string \| null          | **Giờ ký (HO5) là mốc chính thức** và ghi đè mọi giờ khác (M6); GPS (GP2) chỉ ghi `actualArrivalAt` tạm ở ranh giới miễn biên bản, khi còn `null` (ranh giới cần biên bản: không ghi); Driver ghi đè bằng HO7 khi miễn biên bản (M4). Cùng một Driver: `actualDepartureAt` của chặng sau = `actualArrivalAt` của chặng trước (M8). Tên cột DB, không phải `actual_start_at`/`actual_end_at` (E10) |
| `driver` / `escort`                       | `CrewMember` \| null    | `null` nếu chặng thuê ngoài                                                                                                            |
| `isOutsourced`                            | boolean                 | `true` khi `transport_provider_id` có giá trị                                                                                          |
| `provider`                                | `ProviderBrief` \| null | `null` với chặng nội bộ                                                                                                                |
| `vehicles`                                | array                   | `vehicleId`, `vehicleCode`, `licensePlate`; rỗng với chặng thuê ngoài **và với `CUS`**                                                  |
| `note`                                    | string \| null          | `RoutePlanRoute.note`; `null` với `CUS`                                                                                                |
| `updatedAt`                               | string                  | `RoutePlanRoute.updated_at` ("cập nhật gần nhất")                                                                                      |

### 3.5. `HandoverBoundary`

Một ranh giới bàn giao giữa hai chặng hiệu lực (hoặc đầu/cuối chuyến). FE hiển thị nút **[Create Handover Record]** ở thẻ chặng tương ứng từ đây.

| Field                      | Type           | Mô tả                                                                                                                                                  |
| -------------------------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `boundaryNo`               | number         | 1…n + 1                                                                                                                                                |
| `fromRoutePlanRouteId`     | uuid \| null   | `null` ở ranh giới đầu (`PICKUP`)                                                                                                                      |
| `toRoutePlanRouteId`       | uuid \| null   | `null` ở ranh giới cuối (`DELIVERY`)                                                                                                                   |
| `location`                 | object         | `{ locationName, address, country }` — điểm bàn giao gợi ý: `toLocation` của chặng `from` (hoặc `fromLocation` chặng 1 với `PICKUP`)                   |
| `allowedHandoverTypes`     | string[]       | Ranh giới giữa **miễn biên bản** (`handoverRequired = false`): `[]`. `["PICKUP"]` · `["TRANSFER", "BORDER_HANDOVER"]` · `["DELIVERY"]`. Ranh giới có chặng thuê ngoài: `["CARRIER_HANDOVER"]` ⏳ B-03 (hiện `[]`). `BORDER_HANDOVER` Driver ↔ Driver (O-F4-22). `OTHER` không có ranh giới |
| `existingHandover`         | object \| null | `{ handoverRecordId, handoverCode, handoverType, status }` — bản ghi mới nhất `status ≠ CANCELLED`. Với `CUS`: chỉ khi là `PICKUP`/`DELIVERY`, không thì `null` |
| `handoverRequired`         | boolean        | `false` chỉ ở ranh giới giữa mà hai chặng cùng Driver (M2): không cần và không được lập biên bản (`422 HANDOVER_NOT_REQUIRED`); Driver dùng HO7. Còn lại `true` |
| `arrivalAt`                | string \| null | `actual_arrival_at` của chặng `from` (GPS hoặc HO7 ghi ở ranh giới miễn biên bản; HO5 ghi ở ranh giới cần biên bản). `null` cho tới khi ký nếu `handoverRequired = true`. FE dùng để dựng lại popup khi Driver mở lại app |
| `canCreate`                | boolean        | Xem bảng "Field BE tính". `false` với `CUS` và `false` ở ranh giới miễn biên bản                                                                                                            |
| `createModes`              | string[]       | Cách tạo biên bản được phép: `START_NOW` (HO3 `startNow = true`: LM, RC, DRV, ESC), `SCHEDULE` (HO3 `startNow = false`, lên lịch `PLANNED`: LM, RC, TS). `[]` khi `canCreate = false` |

### 3.6. `ActiveIncident`

`incidentReportId`, `incidentCode`, `category` (`incident_category`), `severity` (`incident_severity`; ẩn với `CUS`), `status` (`REPORTED`/`PENDING`), `title`, `occurredAt`, `description` (ẩn với `CUS`).

### 3.7. `HealthLogSummary` (dòng History List — HH2; trả về của HL2)

| Field                    | Type           | Mô tả                                                                  |
| ------------------------ | -------------- | ---------------------------------------------------------------------- |
| `horseHealthLogId`       | uuid           |                                                                        |
| `horse`                  | object         | `{ horseId, horseName, microchipNumber }`                              |
| `checkedAt`              | string         | `checked_at`                                                           |
| `logType`                | string         | `horse_health_log_type`                                                |
| `healthStatus`           | string         | `horse_health_status`                                                  |
| `hydrationStatus`        | string \| null | `hydration_status`                                                     |
| `checkedBy`              | object         | `{ employeeId, employeeCode, fullName }`                               |
| `veterinarianRequired`   | boolean        |                                                                        |
| `hasPhoto`               | boolean        | `photo_url IS NOT NULL`                                                |

### 3.8. `HealthLog` (chi tiết — HH3; trả về của HL1)

`HealthLogSummary` cộng:

| Field                                     | Type            | Mô tả                                                                                                   |
| ----------------------------------------- | --------------- | ------------------------------------------------------------------------------------------------------- |
| `transportId`                             | uuid            |                                                                                                         |
| `horse`                                   | object          | thêm `passportNumber`                                                                                   |
| `temperatureCelsius`                      | number \| null  | `decimal(4,1)`, °C                                                                                      |
| `heartRateBpm`, `respiratoryRateBpm`      | number \| null  |                                                                                                         |
| `behaviorNote`, `symptomNote`, `injuryNote`, `feedingNote`, `hydrationNote` | string \| null |                                                                              |
| `treatmentProvided`, `medicationGiven`    | string \| null  |                                                                                                         |
| `veterinarianNote`                        | string \| null  | `null` với `CUS` (O-F4-04)                                                                              |
| `locationDescription`                     | string \| null  | ≤ 500 ký tự                                                                                             |
| `gpsCoordinates`                          | object \| null  | ⏳ **B-05** — luôn `null`; dạng định sẵn `{ latitude, longitude }`                                      |
| `photos`                                  | array           | `{ photoUrl, latitude, longitude, capturedAt, caption }`. Hiện **tối đa 1 phần tử**; `latitude`, `longitude`, `capturedAt`, `caption` ⏳ **B-04** luôn `null` |
| `generalNote`                             | string \| null  | `general_note` — "Mô tả chi tiết tình trạng" của UC-52                                                  |
| `createdAt`, `updatedAt`                  | string          |                                                                                                         |

### 3.9. `HandoverRecord` (chi tiết — HO2; trả về của HO3, HO4, HO5, HO6)

| Field                               | Type            | Mô tả                                                                                                                                                              |
| ----------------------------------- | --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `handoverRecordId`, `handoverCode`  |                 | `HO-YYYYMMDD-XXXX`                                                                                                                                                 |
| `transport`                         | object          | `{ transportId, transportCode, status }`                                                                                                                           |
| `bookingId`                         | uuid            | Để Customer/FE điều hướng                                                                                                                                          |
| `sequenceNo`                        | number          | R12                                                                                                                                                                |
| `handoverType`, `status`            | string          | `handover_type`, `handover_status`                                                                                                                                 |
| `plannedHandoverAt`                 | string \| null  |                                                                                                                                                                    |
| `actualHandoverAt`, `completedAt`   | string \| null  | Cùng giá trị khi `COMPLETED`                                                                                                                                       |
| `from`, `to`                        | object          | `{ type, customerId, employeeId, transportProviderId, partyName, contactName, contactPhone }` — `type` ∈ `handover_party_type` (`PROVIDER` ⏳ B-03); đúng một trong ba ID có giá trị (R8); `transportProviderId` luôn `null` tới khi B-03 xong. `partyName`, `contactName`, `contactPhone` là snapshot, sửa được ở HO5 |
| `fromSegment`, `toSegment`          | object \| null  | `{ routePlanRouteId, displayOrder, fromLocationName, toLocationName }`; `null` theo R7                                                                              |
| `location`                          | object          | `{ locationName, address, country }`                                                                                                                               |
| `geofence`                          | object \| null  | `{ latitude, longitude, radiusMeters }` điểm bàn giao và bán kính (500) để FE tự tính khoảng cách bật/tắt nút [Hoàn tất]; BE kiểm lại ở HO5. `null` với `OTHER` không có cặp chặng |
| `horseConditionNote`, `documentHandoverNote`, `equipmentHandoverNote` | string \| null | Bắt buộc khi hoàn tất (R9)                                                                                                       |
| `discrepancyNote`                   | string \| null  | `null` = không có sai lệch                                                                                                                                         |
| `senderSignatureUrl`, `receiverSignatureUrl` | string \| null | `null` tới khi `COMPLETED`                                                                                                                              |
| `cancelledAt`, `cancellationReason` | string \| null  |                                                                                                                                                                    |
| `availableActions`                  | string[]        | `START`, `COMPLETE`, `CANCEL` (R: bảng "Field BE tính")                                                                                                            |
| `createdAt`, `updatedAt`            | string          | `updatedAt` dùng cho `lastUpdatedAt`                                                                                                                               |

### 3.10. `HandoverRecordListItem` (HO1)

`handoverRecordId`, `handoverCode`, `sequenceNo`, `handoverType`, `status`, `fromPartyName`, `toPartyName`, `locationName`, `plannedHandoverAt`, `actualHandoverAt`.

---

## 4. Xem tiến độ hành trình (UC-49)

| #   | API                                        | Method & Endpoint                          | Role                         |
| --- | ------------------------------------------ | ------------------------------------------ | ---------------------------- |
| OT1 | Danh sách chuyến đang vận chuyển           | `GET /transports/ongoing`                  | LM, RC, TS                   |
| OT2 | Chuyến được phân công của tôi (Home mobile) | `GET /transports/assigned-to-me`           | DRV, ESC                     |
| OT3 | Tab 1: Tổng quan                           | `GET /transports/{transportId}/overview`   | LM, RC, TS, DRV, ESC, CUS    |
| OT4 | Tab 2: Các chặng + ranh giới bàn giao      | `GET /transports/{transportId}/segments`   | LM, RC, TS, DRV, ESC, CUS    |

Tab 3 là Mục 5 (HH1–HH3), Tab 4 là Mục 7 (GP1).

**Lấy `transportId` ở đâu:**

| Lối vào                                                           | Lấy `transportId` từ                                                                  |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Sidebar "Ongoing Transports" (LM, RC, TS)                         | OT1                                                                                   |
| Transport Plan Details, nút/tab "Live Progress" (LM, RC, TS)      | Flow 3 TP3 `transport.transportId`                                                    |
| Booking Details → "Tracking" (Customer)                           | Flow 1 B8 `transport.transportId` (có khi Booking `APPROVED`; xem R2 cho trạng thái)  |
| Menu chính di động (Driver, Escort)                               | OT2                                                                                   |

**Lỗi dùng chung (OT3, OT4, HH1–HH3, HO1, GP1):**

| HTTP | errorCode                  | Message                                                          |
| ---- | -------------------------- | ---------------------------------------------------------------- |
| 404  | `TRANSPORT_NOT_FOUND`      | Transport not found                                              |
| 409  | `INVALID_TRANSPORT_STATUS` | The transport has not started yet or has been cancelled (R2)     |
| 403  | `FORBIDDEN`                | You are not assigned to this transport                           |

### OT1. Danh sách chuyến đang vận chuyển

Screen §1. Chỉ Back Office. `status` mặc định `READY,IN_TRANSIT` (màn hình "đang vận chuyển"); `COMPLETED` chỉ hiện khi lọc.

`GET /api/v1/transports/ongoing`

| Query               | Type    | Bắt buộc | Mô tả                                                                                              |
| ------------------- | ------- | -------- | -------------------------------------------------------------------------------------------------- |
| `search`            | string  | No       | Khớp một phần, không phân biệt hoa thường: `transportCode`, `bookingCode`, `customerName`          |
| `status`            | string  | No       | CSV của `transport_status`, chỉ nhận `READY`, `IN_TRANSIT`, `COMPLETED`. Giá trị khác → `400`      |
| `hasActiveIncident` | boolean | No       | `true` = chỉ chuyến có `activeIncidentCount > 0`                                                   |
| `pageIndex`, `pageSize` | number | No    | Mặc định `0`, `20`                                                                                 |
| `sortBy`            | string  | No       | `departureAt:asc` (mặc định), `departureAt:desc`, `transportCode:asc`                              |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Ongoing transports retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "items": [
      {
        "transportId": "uuid",
        "transportCode": "TR-20261001-0005",
        "bookingId": "uuid",
        "bookingCode": "REQ-20261001-0005",
        "customerName": "Example Racing Club",
        "status": "IN_TRANSIT",
        "routeType": "PRIMARY",
        "currentSegment": {
          "routePlanRouteId": "uuid",
          "displayOrder": 2,
          "fromLocationName": "Lille Rest Stop",
          "toLocationName": "Calais BCP",
          "status": "IN_TRANSIT"
        },
        "horseCount": 4,
        "activeIncidentCount": 1,
        "departureAt": "2026-10-13T06:30:00Z"
      }
    ],
    "pageIndex": 0,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

`currentSegment` là `null` nếu chưa có chặng (không xảy ra khi Transport `READY`). `routeType` là `route_type` của chặng hiện tại. Lỗi riêng: `400 VALIDATION_ERROR` khi `status` ngoài tập cho phép.

### OT2. Chuyến được phân công của tôi

Dùng cho Escort Mobile Home Menu (screen §8) và Driver Home (O-F4-13): hiển thị tên chuyến, chặng hiện tại, nút **[Xem chặng]**. Không phân trang (một người ít khi có hơn 1–2 chuyến cùng lúc).

`GET /api/v1/transports/assigned-to-me?status=READY,IN_TRANSIT`

| Query    | Type   | Bắt buộc | Mô tả                                                           |
| -------- | ------ | -------- | --------------------------------------------------------------- |
| `status` | string | No       | CSV `READY`, `IN_TRANSIT`, `COMPLETED`. Mặc định `READY,IN_TRANSIT` |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Assigned transports retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "items": [
      {
        "transportId": "uuid",
        "transportCode": "TR-20261001-0005",
        "bookingCode": "REQ-20261001-0005",
        "status": "IN_TRANSIT",
        "myRole": "ESCORT",
        "currentSegment": {
          "routePlanRouteId": "uuid",
          "displayOrder": 2,
          "fromLocationName": "Lille Rest Stop",
          "toLocationName": "Calais BCP",
          "status": "IN_TRANSIT"
        },
        "horseCount": 4,
        "departureAt": "2026-10-13T06:30:00Z",
        "etaAt": "2026-10-14T16:00:00Z"
      }
    ]
  }
}
```

`myRole` ∈ `DRIVER`, `ESCORT` (role của người gọi). Danh sách rỗng trả `items: []`. Role khác gọi → `403 FORBIDDEN`.

### OT3. Tab 1: Tổng quan

Screen §2, UC-49 bước 3. Một lần gọi cho cả thẻ chặng hiện tại, tóm tắt sức khỏe, hồ sơ pháp lý và sự cố đang xử lý.

`GET /api/v1/transports/{transportId}/overview`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport overview retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "IN_TRANSIT",
      "actualDepartureAt": "2026-10-13T06:30:00Z",
      "actualArrivalAt": null,
      "completedAt": null
    },
    "booking": {
      "bookingId": "uuid",
      "bookingCode": "REQ-20261001-0005",
      "customerName": "Example Racing Club",
      "originAddress": "Haras de Chantilly, Chantilly",
      "originCountry": "France",
      "destinationAddress": "Newmarket Stables, Newmarket",
      "destinationCountry": "United Kingdom"
    },
    "routeType": "PRIMARY",
    "routePlan": { "routePlanId": "uuid", "routePlanCode": "RP-20261003-0001", "status": "ACTIVE" },
    "currentSegment": {
      "routePlanRouteId": "uuid",
      "routePlanId": "uuid",
      "routePlanCode": "RP-20261003-0001",
      "sequenceNo": 2,
      "displayOrder": 2,
      "routeType": "PRIMARY",
      "transportMode": "ROAD",
      "fromLocation": { "locationId": "uuid", "locationName": "Lille Rest Stop", "locationType": "REST_STOP", "city": "Lille", "country": "France", "latitude": 50.6292, "longitude": 3.0573 },
      "toLocation": { "locationId": "uuid", "locationName": "Calais BCP", "locationType": "BORDER_GATE", "city": "Calais", "country": "France", "latitude": 50.9513, "longitude": 1.8587 },
      "distanceKm": 110.5,
      "status": "IN_TRANSIT",
      "isCurrent": true,
      "plannedDepartureAt": "2026-10-14T05:00:00Z",
      "plannedArrivalAt": "2026-10-14T07:30:00Z",
      "actualDepartureAt": "2026-10-14T05:10:00Z",
      "actualArrivalAt": null,
      "driver": { "employeeId": "uuid", "employeeCode": "EMP-2026-081", "fullName": "Tran Van Nam", "role": "DRIVER", "phone": "+33 6 12 34 56 78" },
      "escort": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai", "role": "ESCORT", "phone": "+33 6 98 76 54 32" },
      "isOutsourced": false,
      "provider": null,
      "vehicles": [{ "vehicleId": "uuid", "vehicleCode": "VH-0003", "licensePlate": "AB-123-CD" }],
      "note": null,
      "updatedAt": "2026-10-14T05:10:00Z"
    },
    "totalSegments": 4,
    "completedSegments": 1,
    "departureAt": "2026-10-13T06:30:00Z",
    "etaAt": "2026-10-14T16:00:00Z",
    "horseCount": 5,
    "horseHealthSummary": { "total": 5, "normal": 4, "observationRequired": 1, "atRisk": 0, "critical": 0, "noData": 0 },
    "complianceDossiers": [{ "complianceDossierId": "uuid", "dossierCode": "CDOS-20261002-0001", "dossierType": null, "status": "APPROVED" }],
    "activeIncidents": [
      {
        "incidentReportId": "uuid",
        "incidentCode": "INC-20261014-0001",
        "category": "HORSE_HEALTH",
        "severity": "MEDIUM",
        "status": "REPORTED",
        "title": "Horse refuses to eat",
        "occurredAt": "2026-10-14T06:20:00Z",
        "description": "Pegasus Thunder has not eaten since the last stop."
      }
    ],
    "canViewGpsTab": true
  }
}
```

- `canViewGpsTab`: `true` cho `LM`, `RC`, `TS`, `CUS`; `false` cho `DRV`, `ESC` (UC-53 AC-002). FE dựa vào cờ này để dựng 3 hay 4 tab, không tự suy từ role.
- `currentSegment`: chặng thuê ngoài thì `driver`/`escort` là `null`, `provider` có giá trị (UC-49 ALT-03). `null` nếu chưa có chặng. Đây là **Active `RoutePlanRoute`** (BR-046).
- `routeType`, `routePlan`: của `currentSegment`.
- `complianceDossiers`: mảng hồ sơ pháp lý của Transport (BR-048), `MAIN` trước rồi `EXTRA`; FE hiển thị từng hồ sơ kèm nhãn loại (O-F4-23). **⏳ B-07:** `dossierType` luôn `null` và mảng có tối đa 1 phần tử tới khi DB đổi. Mảng rỗng nếu chưa có hồ sơ.
- Khi `activeIncidents = []` FE hiển thị nhãn xanh "Hành trình an toàn, không có sự cố ghi nhận." (UC-49 bước 3).
- `CUS`: `driver.phone`, `escort.phone`, `vehicles`, `note`, `severity`, `description` bị ẩn (O-F4-04): `phone: null`, `vehicles: []`, `note: null`; `activeIncidents[]` chỉ còn `incidentReportId`, `incidentCode`, `category`, `status`, `title`, `occurredAt`.
- `etaAt` là `planned_arrival_at` chặng cuối (kế hoạch). ETA theo vị trí xe thuộc Tab 4 và do FE tính (O-F4-25). `transport.actualDepartureAt` = thời điểm hoàn tất biên bản `PICKUP` (BR-045); `actualArrivalAt` = giờ ký biên bản `DELIVERY` (M7; GPS không ghi giờ này).

### OT4. Tab 2: Các chặng + ranh giới bàn giao

Screen §3. Mọi chặng của lộ trình hiệu lực (R3), kèm các ranh giới để hiển thị nút **[Create Handover Record]** / **[Xem biên bản bàn giao]** (UC-62).

`GET /api/v1/transports/{transportId}/segments`

**`200 OK`** — `segments[]` là [`TrackingSegment`](#34-trackingsegment-một-chặng-hiệu-lực), `handoverBoundaries[]` là [`HandoverBoundary`](#35-handoverboundary):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport segments retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "transportId": "uuid",
    "transportStatus": "IN_TRANSIT",
    "segments": [
      {
        "routePlanRouteId": "uuid-seg-1",
        "displayOrder": 1,
        "routeType": "PRIMARY",
        "status": "COMPLETED",
        "isCurrent": false,
        "actualDepartureAt": "2026-10-13T06:30:00Z",
        "actualArrivalAt": "2026-10-14T05:10:00Z",
        "note": null,
        "updatedAt": "2026-10-14T05:10:00Z",
        "…": "các field còn lại như TrackingSegment (mục 3.4)"
      },
      {
        "routePlanRouteId": "uuid-seg-2",
        "displayOrder": 2,
        "routeType": "PRIMARY",
        "status": "IN_TRANSIT",
        "isCurrent": true,
        "actualDepartureAt": "2026-10-14T05:10:00Z",
        "actualArrivalAt": null,
        "…": "…"
      },
      {
        "routePlanRouteId": "uuid-seg-3",
        "displayOrder": 3,
        "routeType": "PRIMARY",
        "status": "PLANNED",
        "isCurrent": false,
        "actualDepartureAt": null,
        "actualArrivalAt": null,
        "isOutsourced": true,
        "provider": { "transportProviderId": "uuid", "providerName": "EuroTunnel Le Shuttle", "serviceType": "SHUTTLE", "providerReference": "ET-884211" },
        "driver": null,
        "escort": null,
        "…": "…"
      }
    ],
    "handoverBoundaries": [
      {
        "boundaryNo": 1,
        "fromRoutePlanRouteId": null,
        "toRoutePlanRouteId": "uuid-seg-1",
        "location": { "locationName": "Haras de Chantilly", "address": "Chantilly", "country": "France" },
        "allowedHandoverTypes": ["PICKUP"],
        "existingHandover": { "handoverRecordId": "uuid", "handoverCode": "HO-20261013-0001", "handoverType": "PICKUP", "status": "COMPLETED" },
        "handoverRequired": true,
        "arrivalAt": null,
        "createModes": [],
        "canCreate": false
      },
      {
        "boundaryNo": 2,
        "fromRoutePlanRouteId": "uuid-seg-1",
        "toRoutePlanRouteId": "uuid-seg-2",
        "location": { "locationName": "Lille Rest Stop", "address": "Lille", "country": "France" },
        "allowedHandoverTypes": ["TRANSFER", "BORDER_HANDOVER"],
        "existingHandover": { "handoverRecordId": "uuid", "handoverCode": "HO-20261014-0002", "handoverType": "TRANSFER", "status": "COMPLETED" },
        "handoverRequired": true,
        "arrivalAt": "2026-10-14T05:10:00Z",
        "createModes": [],
        "canCreate": false
      }
    ]
  }
}
```

- Trạng thái chặng (`status`) là `PLANNED`, `IN_TRANSIT`, `COMPLETED` (E2; DB chưa có cột → B-06, BE tạm suy). Màu: `COMPLETED` xám nhạt, `IN_TRANSIT` (`isCurrent`) xanh dương + nhãn "Đang di chuyển", `PLANNED` vàng. Chặng đang chạy chính là chặng `isCurrent` (Active `RoutePlanRoute`, BR-046).
- `actualDepartureAt`, `actualArrivalAt`, `updatedAt` do HO5 (mốc chính thức, ghi đè), HO7 và geofence GPS (tạm, chỉ ranh giới miễn biên bản) ghi (O-F4-01, O-F4-21, M1–M9). Ví dụ trên: chặng 1 kết thúc đúng lúc chặng 2 bắt đầu (`05:10`) vì cùng bằng giờ ký `TRANSFER`.
- **Ranh giới miễn biên bản** (`handoverRequired = false`, hai chặng cùng Driver): `allowedHandoverTypes = []`, `canCreate = false`, `existingHandover = null`. Driver cập nhật giờ đến bằng [HO7](#ho7-driver-xác-nhận-đã-đến-điểm-cuối-chặng-miễn-biên-bản) từ popup (không có nút ở Tab 2). **Không có** lịch sử cập nhật chặng và không có `lastUpdatedBy`, `gpsCoordinates` (BR-046).
- Chặng thuê ngoài (`isOutsourced = true`): hiển thị `provider` (tên hãng, `providerReference` là số chuyến bay/mã đặt phà). Ranh giới sang/từ chặng đó chỉ tạo được biên bản `CARRIER_HANDOVER` khi B-03 xong (hiện `allowedHandoverTypes = []`, `canCreate = false`).
- Mảng `segments` rỗng → `200` với `segments: []`, `handoverBoundaries: []`.

---
## 5. Xem sức khỏe ngựa (UC-54)

| #   | API                                  | Method & Endpoint                                            | Role                      |
| --- | ------------------------------------ | ------------------------------------------------------------ | ------------------------- |
| HH1 | Tab 3: Accordion từng ngựa           | `GET /transports/{transportId}/horse-health`                 | LM, RC, TS, DRV, ESC, CUS |
| HH2 | Lịch sử kiểm tra của một ngựa        | `GET /transports/{transportId}/horses/{horseId}/health-logs` | như trên                  |
| HH3 | Chi tiết một lần kiểm tra            | `GET /horse-health-logs/{horseHealthLogId}`                  | như trên                  |

Lỗi dùng chung: lỗi Mục 4 (cho HH1, HH2); `404 HORSE_NOT_FOUND` khi `horseId` không thuộc Transport (HH2); `404 HEALTH_LOG_NOT_FOUND` (HH3, kể cả bản ghi của Transport mà Customer không sở hữu).

### HH1. Tab 3: Accordion từng ngựa

Screen §5. Một dòng mỗi ngựa của Transport (`BookingHorse`), kể cả ngựa chưa có bản ghi.

`GET /api/v1/transports/{transportId}/horse-health`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse health overview retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "transportId": "uuid",
    "transportStatus": "IN_TRANSIT",
    "currentEscort": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai", "role": "ESCORT", "phone": "+33 6 98 76 54 32" },
    "horses": [
      {
        "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012", "passportNumber": "826GB123456789" },
        "latestHealthStatus": "OBSERVATION_REQUIRED",
        "latestLog": {
          "horseHealthLogId": "uuid",
          "logType": "REST_STOP_CHECK",
          "healthStatus": "OBSERVATION_REQUIRED",
          "hydrationStatus": "NORMAL",
          "checkedAt": "2026-10-14T06:25:00Z",
          "checkedBy": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai" },
          "locationDescription": "Lille Rest Stop",
          "latestNote": "Ate half of the hay; slightly restless.",
          "veterinarianRequired": false
        },
        "logCount": 4
      },
      {
        "horse": { "horseId": "uuid", "horseName": "Silver Arrow", "microchipNumber": "826123456789013", "passportNumber": "826GB123456790" },
        "latestHealthStatus": null,
        "latestLog": null,
        "logCount": 0
      }
    ]
  }
}
```

- Màu tiêu đề Accordion theo `latestHealthStatus`: `NORMAL` xanh lá, `OBSERVATION_REQUIRED` vàng hổ phách, `AT_RISK` cam, `CRITICAL` đỏ; `null` = xám trung tính "Chưa có dữ liệu kiểm tra. Đang chờ ghi nhận mốc xuất phát." (UC-54 EXC-01). Mỗi màu đi kèm biểu tượng + nhãn chữ (UC-54 NFR).
- `currentEscort`: `escort` của chặng hiện tại; `null` nếu chặng thuê ngoài hoặc chưa có chặng hiện tại. Với `CUS`, `phone` là `null`.
- `latestLog.checkedBy` là "Người cập nhật gần nhất"; `currentEscort` là "Người phụ trách hiện tại" (khác nhau khi đổi ca).
- Vị trí: `locationDescription` là văn bản; `gpsCoordinates` ⏳ B-05 nên **không** có trong `latestLog`.
- `logCount = 0` → FE vô hiệu nút **[Xem lịch sử kiểm tra]**.

### HH2. Lịch sử kiểm tra của một ngựa

Screen §6 (danh sách). Sắp **mới nhất lên đầu**, không đổi được (UC-54 AC-003).

`GET /api/v1/transports/{transportId}/horses/{horseId}/health-logs`

| Query           | Type   | Bắt buộc | Mô tả                                                                                                    |
| --------------- | ------ | -------- | -------------------------------------------------------------------------------------------------------- |
| `logType`       | string | No       | CSV `horse_health_log_type`                                                                              |
| `healthStatus`  | string | No       | CSV `horse_health_status`. "Chỉ xem bất thường" = `OBSERVATION_REQUIRED,AT_RISK,CRITICAL` (UC-54 ALT-01) |
| `pageIndex`, `pageSize` | number | No | Mặc định `0`, `20`                                                                                    |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse health logs retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012", "passportNumber": "826GB123456789" },
    "items": [
      {
        "horseHealthLogId": "uuid",
        "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012" },
        "checkedAt": "2026-10-14T06:25:00Z",
        "logType": "REST_STOP_CHECK",
        "healthStatus": "OBSERVATION_REQUIRED",
        "hydrationStatus": "NORMAL",
        "checkedBy": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai" },
        "veterinarianRequired": false,
        "hasPhoto": true
      }
    ],
    "pageIndex": 0,
    "pageSize": 20,
    "totalItems": 4,
    "totalPages": 1
  }
}
```

Giá trị `logType`/`healthStatus` ngoài enum DB → `400 VALIDATION_ERROR`.

### HH3. Chi tiết một lần kiểm tra

Screen §6 (Row Detail — modal/drawer, chỉ đọc). `value` là [`HealthLog`](#38-healthlog-chi-tiết--hh3-trả-về-của-hl1).

`GET /api/v1/horse-health-logs/{horseHealthLogId}`

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse health log retrieved successfully",
  "value": {
    "horseHealthLogId": "uuid",
    "transportId": "uuid",
    "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012", "passportNumber": "826GB123456789" },
    "checkedAt": "2026-10-14T06:25:00Z",
    "logType": "REST_STOP_CHECK",
    "healthStatus": "OBSERVATION_REQUIRED",
    "hydrationStatus": "NORMAL",
    "checkedBy": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai" },
    "temperatureCelsius": 38.2,
    "heartRateBpm": 38,
    "respiratoryRateBpm": 14,
    "behaviorNote": "Slightly restless, paws the floor.",
    "symptomNote": null,
    "injuryNote": "Minor 2 cm scratch on the left hind fetlock.",
    "feedingNote": "Ate half of the hay.",
    "hydrationNote": "Drank about 6 litres.",
    "treatmentProvided": "Cleaned with povidone-iodine.",
    "medicationGiven": null,
    "veterinarianRequired": false,
    "veterinarianNote": null,
    "locationDescription": "Lille Rest Stop",
    "gpsCoordinates": null,
    "photos": [
      { "photoUrl": "https://storage.example.com/health/abc.jpg", "latitude": null, "longitude": null, "capturedAt": null, "caption": null }
    ],
    "generalNote": "Scratch caused by rubbing against the stall partition.",
    "hasPhoto": true,
    "createdAt": "2026-10-14T06:25:10Z",
    "updatedAt": "2026-10-14T06:25:10Z"
  }
}
```

FE hiển thị ảnh bằng Lightbox toàn màn hình (UC-54 bước 5). Sinh hiệu bình thường để FE đánh dấu: nhiệt độ 37.5–38.5 °C, nhịp tim 28–44 bpm, nhịp thở 8–16 bpm (UC-51); đây là mốc **hiển thị**, không phải ngưỡng chặn (O-F4-06). `CUS`: `veterinarianNote` là `null`.

---

## 6. Ghi nhật ký sức khỏe & ảnh (UC-51, UC-52)

| #   | API                                         | Method & Endpoint                                                           | Role |
| --- | ------------------------------------------- | --------------------------------------------------------------------------- | ---- |
| HL1 | Ghi nhật ký sức khỏe một ngựa (kèm ảnh)     | `POST /transports/{transportId}/horse-health-logs`                          | ESC  |
| HL2 | Đánh dấu tất cả bình thường (Mark All Normal) | `POST /transports/{transportId}/horse-health-logs/mark-all-normal`        | ESC  |
| HL3 | ⏳ Bổ sung ảnh vào bản ghi đã lưu            | `POST /transports/{transportId}/horse-health-logs/{horseHealthLogId}/photos` | ESC  |

**Lỗi dùng chung (HL1, HL2, HL3):**

| HTTP | errorCode                    | Message                                                                                                       | Dùng ở        |
| ---- | ---------------------------- | ------------------------------------------------------------------------------------------------------------- | ------------- |
| 404  | `TRANSPORT_NOT_FOUND`        | Transport not found                                                                                           | HL1–HL3       |
| 403  | `FORBIDDEN`                  | Only the assigned escort can record horse health logs                                                         | HL1–HL3       |
| 409  | `INVALID_TRANSPORT_STATUS`   | Horse health logs can only be recorded while the transport is READY or IN_TRANSIT                             | HL1–HL3       |
| 422  | `HORSE_NOT_IN_TRANSPORT`     | The horse does not belong to this transport                                                                   | HL1           |
| 422  | `VITAL_SIGNS_OUT_OF_RANGE`   | Vital signs are outside the biological range. Please check the entered values again.                          | HL1           |
| 400  | `INVALID_IMAGE`              | Only JPG, JPEG, PNG images up to 10MB are accepted. Please try again.                                          | HL1–HL3       |

### HL1. Ghi nhật ký sức khỏe một ngựa

UC-51 Main Flow bước 5–8 và UC-52 Main Flow bước 7–8 (ảnh đi cùng bản ghi, không có bước lưu ảnh riêng). Một transaction (R13): lưu `HorseHealthLog` (`employee_id` = Escort gọi), lưu ảnh vào `photo_url`, ghi `Notification` nếu R5.

`POST /api/v1/transports/{transportId}/horse-health-logs` · `Content-Type: multipart/form-data`

| Field                  | Type     | Bắt buộc | Mô tả                                                                                                                         |
| ---------------------- | -------- | -------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `horseId`              | uuid     | Yes      | Phải thuộc Booking của Transport                                                                                              |
| `logType`              | string   | Yes      | `horse_health_log_type`                                                                                                       |
| `healthStatus`         | string   | Yes      | `horse_health_status`                                                                                                         |
| `hydrationStatus`      | string   | Yes      | `hydration_status`                                                                                                            |
| `checkedAt`            | string   | No       | Mặc định `now()`; FE gửi thời điểm bấm lưu để chống trùng khi gửi lại (O-F4-07)                                               |
| `temperatureCelsius`   | number   | No       | 1 chữ số thập phân, khoảng ở O-F4-06                                                                                          |
| `heartRateBpm`         | integer  | No       | Khoảng ở O-F4-06                                                                                                              |
| `respiratoryRateBpm`   | integer  | No       | Khoảng ở O-F4-06                                                                                                              |
| `behaviorNote`, `feedingNote`, `hydrationNote`, `symptomNote`, `injuryNote` | string | No | ≤ 2000 ký tự mỗi trường                                                                                  |
| `treatmentProvided`, `medicationGiven` | string | No   | ≤ 2000 ký tự; O-F4-19                                                                                                          |
| `veterinarianRequired` | boolean  | No       | Mặc định `false`                                                                                                              |
| `veterinarianNote`     | string   | Khi `veterinarianRequired = true` | ≤ 2000 ký tự. Gửi khi `veterinarianRequired = false` → `400`                                                  |
| `locationDescription`  | string   | No       | ≤ 500 ký tự. B-05: FE ghi tên địa điểm (có thể kèm tọa độ dạng chữ); BE không parse                                           |
| `generalNote`          | string   | No       | ≤ 2000 ký tự — "Mô tả chi tiết tình trạng" của ảnh (UC-52 bước 5)                                                             |
| `files`                | file[]   | No       | JPG/JPEG/PNG ≤ 10 MB mỗi ảnh. **Hiện BE chỉ nhận ảnh đầu tiên** (B-04); dạng đích là 1–5 ảnh ⏳                                   |
| `photoCaptions`, `photoLatitudes`, `photoLongitudes`, `photoCapturedAts` | string[] | No | ⏳ B-04: lặp form field theo thứ tự cùng `files` (phần tử thứ i thuộc ảnh thứ i). BE bỏ qua tới khi có bảng ảnh                  |
| `latitude`, `longitude` | number  | No       | ⏳ B-05: tọa độ GPS lúc kiểm tra (WGS84). BE bỏ qua tới khi có cột                                                              |

Các field ⏳ (`photo*`, `latitude`, `longitude`): FE vẫn gửi, BE bỏ qua tới khi B-04/B-05 xong.

Ví dụ (các form field, minh họa dạng JSON):

```json
{
  "horseId": "uuid",
  "logType": "REST_STOP_CHECK",
  "healthStatus": "OBSERVATION_REQUIRED",
  "hydrationStatus": "NORMAL",
  "checkedAt": "2026-10-14T06:25:00Z",
  "temperatureCelsius": 38.2,
  "heartRateBpm": 38,
  "respiratoryRateBpm": 14,
  "behaviorNote": "Slightly restless, paws the floor.",
  "feedingNote": "Ate half of the hay.",
  "hydrationNote": "Drank about 6 litres.",
  "injuryNote": "Minor 2 cm scratch on the left hind fetlock.",
  "veterinarianRequired": false,
  "locationDescription": "Lille Rest Stop",
  "generalNote": "Scratch caused by rubbing against the stall partition."
}
```

**`201 Created`** — `value` là [`HealthLog`](#38-healthlog-chi-tiết--hh3-trả-về-của-hl1) cộng `effects`:

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Horse health log for Pegasus Thunder saved successfully",
  "value": {
    "horseHealthLogId": "uuid",
    "transportId": "uuid",
    "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012", "passportNumber": "826GB123456789" },
    "healthStatus": "OBSERVATION_REQUIRED",
    "hydrationStatus": "NORMAL",
    "logType": "REST_STOP_CHECK",
    "checkedAt": "2026-10-14T06:25:00Z",
    "…": "các field còn lại như HealthLog (mục 3.8)",
    "effects": { "emergencyNotified": false, "canReportIncident": false }
  }
}
```

`effects.emergencyNotified = true` khi R5 kích hoạt thông báo `URGENT`. `effects.canReportIncident = true` khi `healthStatus = CRITICAL`: FE hiện nút đỏ **[Chuyển sang Báo cáo Sự Cố Y Tế Khẩn Cấp]** (UC-51 ALT-02, Flow 5 UC-56). Gửi lại cùng bản ghi (O-F4-07) trả `200 OK` với bản ghi cũ và `effects` đều `false`.

### HL2. Đánh dấu tất cả bình thường

UC-51 ALT-01, screen §9 **[Đánh dấu tất cả bình thường]**. Tạo **một bản ghi cho mỗi ngựa** của Transport, `healthStatus = NORMAL`, `hydrationStatus = NORMAL`, không có sinh hiệu, trong **một** transaction. Một ảnh toàn cảnh (nếu có) được lưu vào `photo_url` của mọi bản ghi (O-F4-14).

`POST /api/v1/transports/{transportId}/horse-health-logs/mark-all-normal` · `Content-Type: multipart/form-data`

| Field                 | Type    | Bắt buộc | Mô tả                                              |
| --------------------- | ------- | -------- | -------------------------------------------------- |
| `logType`             | string  | Yes      | `horse_health_log_type`                            |
| `checkedAt`           | string  | No       | Như HL1                                            |
| `locationDescription` | string  | No       | ≤ 500 ký tự                                        |
| `generalNote`         | string  | No       | ≤ 2000 ký tự                                       |
| `files`               | file    | No       | 1 ảnh toàn cảnh (BE chỉ nhận ảnh đầu tiên, B-04)    |
| `latitude`, `longitude` | number | No       | ⏳ B-05, BE bỏ qua tới khi có cột                    |

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Health logs for all 4 horses saved successfully",
  "value": {
    "transportId": "uuid",
    "logType": "ROUTINE_CHECK",
    "createdCount": 4,
    "logs": [
      {
        "horseHealthLogId": "uuid",
        "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012" },
        "checkedAt": "2026-10-14T09:00:00Z",
        "logType": "ROUTINE_CHECK",
        "healthStatus": "NORMAL",
        "hydrationStatus": "NORMAL",
        "checkedBy": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai" },
        "veterinarianRequired": false,
        "hasPhoto": true
      }
    ]
  }
}
```

Lỗi riêng: `422 NO_HORSES_IN_TRANSPORT` khi Booking không có ngựa. Không có thông báo `URGENT` (mọi bản ghi `NORMAL`).

### HL3. ⏳ Bổ sung ảnh vào bản ghi đã lưu

UC-52 ALT-01. **Chưa xài được: chờ B-04** (BR-049 đã cho phép nhiều URL ảnh nhưng DB V8 chỉ có một `photo_url`, nên chưa thêm được ảnh vào bản ghi). FE vẫn làm nút **[Bổ sung ảnh / Ghi chú hiện trường]** bằng mock tới khi DB xong. Dạng đích:

`POST /api/v1/transports/{transportId}/horse-health-logs/{horseHealthLogId}/photos` · `multipart/form-data`

| Field       | Type    | Bắt buộc | Mô tả                                                                    |
| ----------- | ------- | -------- | ------------------------------------------------------------------------ |
| `files`     | file[]  | Yes      | 1–5 ảnh; tổng ảnh của bản ghi ≤ 5                                        |
| `caption`   | string  | No       | Mô tả ảnh                                                                |
| `latitude`, `longitude`, `capturedAt` | number, number, string | No | Geotag của ảnh |

Chỉ chính Escort đã tạo bản ghi được gọi. Không sửa/xóa ảnh đã có (O-F4-12). Response: `value.photos[]` đầy đủ.

---

## 7. Theo dõi vị trí GPS (UC-53)

> **Không bị chặn bởi DB.** Theo BR-046, Driver gửi tọa độ mỗi **15 giây** và hệ thống **không lưu GPS vào CSDL**. BE nhận `latitude`/`longitude` ở GP2 để chạy các thủ tục nghiệp vụ (geofence, ghi `actual_arrival_at`, phát hiện vào/ra trạm — O-F4-21), giữ **điểm mới nhất trong bộ nhớ** và **phát lại cho người đang xem qua WebSocket** (Mục 7.3). Vì vậy **không có `breadcrumb` trong API**: FE tự vẽ vệt từ các điểm nhận được từ lúc mở Tab 4 (Mục 7.4). Việc còn lại của BE không thuộc DB: kênh WebSocket theo chuyến (O-F4-20). Bán kính geofence đã chốt 500 m, BE tự tính và tự điền (O-F4-21).

| #   | API                                       | Method & Endpoint                                            | Role                      | Trạng thái           |
| --- | ----------------------------------------- | ------------------------------------------------------------ | ------------------------- | -------------------- |
| GP1 | Tab 4: dữ liệu bản đồ (snapshot)          | `GET /transports/{transportId}/tracking` | LM, RC, TS, CUS, DRV/ESC được gán | ✅                   |
| GP2 | Driver gửi vị trí (15 giây/lần)           | `POST /transports/{transportId}/locations`                   | DRV                       | ✅                   |
| GP3 | Driver từ chối quyền vị trí               | `POST /transports/{transportId}/locations/permission-denied` | DRV                       | ✅                   |
| —   | Luồng vị trí realtime (WebSocket)         | Theo chuyến, Mục 7.3 (O-F4-20)                               | LM, RC, TS, CUS (của mình), DRV/ESC được gán | ✅ (tên kênh chờ BE) |

Quy tắc: không dùng cảm biến IoT; vị trí do trình duyệt Driver gửi qua `navigator.geolocation.watchPosition` (UC-53 AC-001); Tab 4 **chỉ Desktop** (R16). Từ 30/10, `DRV`/`ESC` **được gán vào chuyến** (có chặng nội bộ của chuyến đó) được gọi GP1 và nối luồng WebSocket; `DRV`/`ESC` không được gán vẫn nhận `403 FORBIDDEN`.

### GP1. Tab 4: dữ liệu bản đồ (snapshot)

Screen §7. FE gọi **một lần** khi mở Tab 4 (và mỗi lần nối lại WebSocket) để có lộ trình quy hoạch, điểm xe gần nhất và điểm dừng kế tiếp; sau đó nhận điểm mới qua WebSocket, không poll.

`GET /api/v1/transports/{transportId}/tracking`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport tracking retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "transportId": "uuid",
    "transportStatus": "IN_TRANSIT",
    "plannedRoute": {
      "segments": [
        {
          "routePlanRouteId": "uuid-seg-1",
          "displayOrder": 1,
          "status": "COMPLETED",
          "transportMode": "ROAD",
          "fromLocation": { "locationId": "uuid", "locationName": "Haras de Chantilly", "locationType": "STABLE", "city": "Chantilly", "country": "France", "latitude": 49.1942, "longitude": 2.4631 },
          "toLocation": { "locationId": "uuid", "locationName": "Lille Rest Stop", "locationType": "REST_STOP", "city": "Lille", "country": "France", "latitude": 50.6292, "longitude": 3.0573 }
        }
      ]
    },
    "nextStop": { "locationId": "uuid", "locationName": "Calais BCP", "locationType": "BORDER_GATE", "city": "Calais", "country": "France", "latitude": 50.9513, "longitude": 1.8587 },
    "etaAt": "2026-10-14T16:00:00Z",
    "plannedRemainingDistanceKm": 262.4,
    "truck": { "latitude": 50.7011, "longitude": 2.9124, "headingDegrees": 312, "speedKmh": 78.5, "accuracyMeters": 12, "recordedAt": "2026-10-14T07:59:50Z", "routePlanRouteId": "uuid-seg-2" }
  }
}
```

| Field                        | Mô tả                                                                                                                                                                  |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `plannedRoute.segments`      | Chặng hiệu lực theo `displayOrder`, kèm `LocationBrief` có tọa độ. FE tự vẽ đường bằng Geoapify (như Flow 3), đường liền màu xanh dương                                 |
| `nextStop`, `etaAt`          | `toLocation` của chặng hiện tại; `etaAt` là giờ dự kiến đến đích (kế hoạch, không phải ETA theo vị trí xe — O-F4-25)                                                    |
| `plannedRemainingDistanceKm` | Tổng `distance_km` của các chặng chưa `COMPLETED` (**theo kế hoạch**, không phải khoảng cách còn lại thực tế)                                                           |
| `truck`                      | Điểm GP2 gần nhất giữ trong bộ nhớ BE, **chỉ là cặp `latitude`/`longitude`** (không gán `Location` gần nhất); `null` nếu chưa nhận điểm nào hoặc BE vừa khởi động lại (O-F4-20) |

Không có `breadcrumb`, `gpsSignal`, `distanceRemainingKm` (xem 7.4). `CUS`: GP1 không trả `note` nội bộ nên không cần ẩn thêm (O-F4-04). Lỗi riêng: lỗi Mục 4.

### GP2. Driver gửi vị trí

UC-53 Main Flow bước 1. Gọi **mỗi 15 giây** khi chia sẻ vị trí đang bật (BR-046). **Không có gửi bù khi mất mạng**: điểm lỡ bị bỏ, khi có mạng lại FE gửi điểm hiện tại (UC-53 ALT-01: vẽ tiếp từ điểm có tín hiệu, không nội suy). BE **không lưu** điểm; tác dụng gồm: (1) phát tới người xem qua WebSocket, (2) giữ điểm mới nhất trong bộ nhớ, (3) chạy geofence bán kính 500 m, BE tự tính và tự điền (O-F4-21), có thể ghi `RoutePlanRoute.actual_arrival_at` / `Transport.actual_arrival_at` (BR-045).

`POST /api/v1/transports/{transportId}/locations`

| Field              | Type   | Bắt buộc | Mô tả                                                          |
| ------------------ | ------ | -------- | -------------------------------------------------------------- |
| `latitude`         | number | Yes      | −90…90 (WGS84)                                                 |
| `longitude`        | number | Yes      | −180…180                                                       |
| `recordedAt`       | string | Yes      | Thời điểm đo trên thiết bị; không ở tương lai quá 5 phút       |
| `speedKmh`         | number | No       | ≥ 0                                                            |
| `headingDegrees`   | number | No       | 0–359                                                          |
| `accuracyMeters`   | number | No       | ≥ 0                                                            |
| `routePlanRouteId` | uuid   | No       | Mặc định chặng hiện tại của Transport                          |

**`200 OK`** — `{ "isSuccess": true, "code": 200, "message": "Location accepted", "value": { "serverTime": "2026-10-14T08:00:15Z", "arrival": null } }`. Khi xe đang trong bán kính điểm cuối của chặng đang đi thì `arrival` có giá trị: ranh giới **miễn biên bản** → chỉ ở lần gọi làm xe **vừa vào** bán kính và BE tự ghi `actual_arrival_at` (M3a); ranh giới **cần biên bản** → BE không ghi, `arrivalAt = null` và `arrival` trả ở mọi lần gọi trong bán kính (FE chỉ mở popup một lần cho mỗi `fromRoutePlanRouteId`, M3b). Ví dụ (miễn biên bản), ví dụ `"arrival": { "boundaryNo": 3, "fromRoutePlanRouteId": "uuid-seg-2", "toRoutePlanRouteId": "uuid-seg-3", "arrivalAt": "2026-10-14T15:40:05Z", "handoverRequired": false, "location": { "locationName": "Lille Rest Stop", "latitude": 50.6292, "longitude": 3.0573 }, "radiusMeters": 500, "existingHandover": null }` (`toRoutePlanRouteId = null` ở chặng cuối). `location` (điểm cuối chặng) và `radiusMeters` để FE tự tính khoảng cách xe tới điểm cuối chặng, dùng cho thông báo đếm ngược (M4); BE không dùng để khóa, việc khóa vẫn theo HO7. `existingHandover` (`{ handoverRecordId, status }` hoặc `null`) cho popup chọn nút đúng: chưa có → tạo (HO3), `PLANNED` → bắt đầu (HO4), `IN_PROGRESS` → mở biên bản.

Điều kiện: Transport `IN_TRANSIT` (`409 INVALID_TRANSPORT_STATUS` nếu chưa/đã hết chuyến); người gọi là Driver được phân công (`403 FORBIDDEN`); `latitude`/`longitude` ngoài khoảng → `400 VALIDATION_ERROR`.

**Geofence (M3, M8, O-F4-21):** khi điểm gửi lên nằm trong 500 m quanh `toLocation` của chặng đã đi (`actual_departure_at` có giá trị) và chặng đó **chưa có** `actual_arrival_at`: **chỉ khi ranh giới sau chặng miễn biên bản** (`handoverRequired = false`) BE ghi `actual_arrival_at = recordedAt` (không ghi đè giờ đã có) và ghi luôn `actual_departure_at` chặng kế bằng cùng giá trị, để chặng đó bắt đầu chạy geofence. Giờ này chỉ là **tạm**: Driver có thể ghi đè bằng [HO7](#ho7-driver-xác-nhận-đã-đến-điểm-cuối-chặng-miễn-biên-bản). Ranh giới **cần biên bản** (`handoverRequired = true`, gồm chặng cuối): **BE không ghi gì**, giờ chỉ do giờ ký biên bản (HO5, M6) quyết định. FE mở popup **một** lựa chọn khi `arrival != null`: `handoverRequired = false` → **Cập nhật giờ đến** (HO7); `handoverRequired = true` → **Tạo biên bản** (HO3). Không hiện cả hai.

### GP3. Driver từ chối quyền vị trí

UC-53 EXC-01. BE ghi `Notification` cho RC (bảng Thông báo), không lưu bảng nào; mỗi (Transport, Driver) chỉ gửi một lần trong 10 phút.

`POST /api/v1/transports/{transportId}/locations/permission-denied` — không có body. **`200 OK`** — `{ notified: true }`.

### 7.3. Luồng vị trí realtime (WebSocket)

Mỗi điểm GP2 hợp lệ được BE phát tới những người đang xem chuyến (LM, RC, TS và CUS của Booking). **Tên hub/event và cách nối theo `transportId` do BE chốt (O-F4-20)**; payload định sẵn:

```json
{
  "transportId": "uuid",
  "routePlanRouteId": "uuid-seg-2",
  "latitude": 50.7011,
  "longitude": 2.9124,
  "headingDegrees": 312,
  "speedKmh": 78.5,
  "accuracyMeters": 12,
  "recordedAt": "2026-10-14T07:59:50Z"
}
```

Customer chỉ nhận chuyến của mình; DRV/ESC không nối được. Payload không có ghi chú nội bộ (O-F4-04).

### 7.4. Quy ước phía FE (không phải API)

- **Tín hiệu GPS:** FE tính từ `recordedAt` của điểm mới nhất và giờ hiện tại (ngưỡng ở O-F4-18): `LIVE` (xanh), `DELAYED` (vàng), `LOST` (xám). Chưa có điểm nào: `LOST` + "Chưa có tín hiệu". Đây là giá trị hiển thị, không phải enum API/DB.
- **Vệt đường (nét đứt xanh nhạt):** FE nối các điểm nhận được từ lúc mở Tab 4; **không lưu, không có API lịch sử** (BR-046). Khi mất tín hiệu rồi có lại, bắt đầu nét mới từ điểm đầu tiên nhận lại, không nối thẳng qua đoạn mất sóng (UC-53 ALT-01).
- **Khoảng cách còn lại và ETA (HUD):** FE tính từ vị trí xe hiện tại tới `nextStop` và đích bằng Geoapify routing; BE chỉ trả `etaAt` kế hoạch (O-F4-25).
- **Customer (ALT-02):** cùng dữ liệu, không có ghi chú nội bộ.

---

## 8. Biên bản bàn giao chặng (UC-62)

| #   | API                                   | Method & Endpoint                                  | Role                            |
| --- | ------------------------------------- | -------------------------------------------------- | ------------------------------- |
| HO1 | Danh sách biên bản của chuyến         | `GET /transports/{transportId}/handover-records`   | LM, RC, TS, DRV, ESC, CUS       |
| HO2 | Chi tiết biên bản                     | `GET /handover-records/{handoverRecordId}`         | LM, RC, TS, DRV, ESC, CUS       |
| HO3 | Tạo biên bản (Create Handover Record) | `POST /transports/{transportId}/handover-records`  | LM, RC, TS (TS chỉ lên lịch), DRV, ESC |
| HO4 | Bắt đầu xử lý biên bản `PLANNED`      | `POST /handover-records/{handoverRecordId}/start`  | LM, RC, DRV, ESC                |
| HO5 | Hoàn tất bàn giao (Complete Handover) | `POST /handover-records/{handoverRecordId}/complete` | LM, RC, DRV, ESC              |
| HO6 | Hủy mốc bàn giao (Cancel Handover)    | `POST /handover-records/{handoverRecordId}/cancel` | LM, RC                          |
| HO7 | Driver xác nhận đã đến điểm cuối chặng (miễn biên bản) | `POST /transports/{transportId}/segments/{routePlanRouteId}/arrival` | DRV |

**Popup ở điểm cuối chặng (M3–M5):** khi GP2 trả `arrival`, FE mở popup **một** lựa chọn theo `handoverRequired` (ranh giới miễn biên bản: `arrival` trả đúng một lần lúc vào 500 m; ranh giới cần biên bản: `arrival` trả mỗi lần gọi trong 500 m nên FE tự chỉ mở một lần cho mỗi `fromRoutePlanRouteId`). Đóng popup là bỏ, giờ GPS đã ghi (nếu có, chỉ ở ranh giới miễn biên bản) giữ nguyên; FE không lưu popup để mở lại và không có nút nào khác ở Tab 2 để cập nhật giờ đến. `handoverRequired = false` → **Cập nhật giờ đến** (HO7; popup tự biến mất khi xe sắp ra khỏi 500 m, kèm thông báo đếm ngược, M4, O-F4-39). `handoverRequired = true` → gợi ý theo `arrival.existingHandover`: chưa có → **Tạo biên bản** (HO3 `startNow = true`); `PLANNED` (LM/RC/TS đã lên lịch) → **Bắt đầu bàn giao** (HO4); `IN_PROGRESS` → **Mở biên bản**. Hoàn tất (HO5) chỉ khi còn trong 500 m và đủ hai chữ ký. Popup chỉ là gợi ý: đóng popup thì tab **Handover** (HO1) là nơi chính để Driver tạo/bắt đầu biên bản và để LM, RC, TS lên lịch `PLANNED`; thẻ chặng Tab 2 cũng có nút (`canCreate`).

**Lấy `handoverRecordId` và biết khi nào được tạo:** từ `handoverBoundaries[].existingHandover` / `canCreate` của OT4 (nút ở thẻ chặng, Tab 2), hoặc HO1 (tab **Handover** của Ongoing Transport, kèm nút tạo; cũng là trang "Handover Records" mở từ Transport Plan Details). Quy tắc R7–R12.

**Lỗi dùng chung (HO1–HO7):**

| HTTP | errorCode                       | Message                                                                                                                                             | Dùng ở             |
| ---- | ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------ |
| 404  | `HANDOVER_RECORD_NOT_FOUND`     | Handover record not found                                                                                                                           | HO2, HO4–HO6       |
| 404  | `TRANSPORT_NOT_FOUND`           | Transport not found                                                                                                                                 | HO1, HO3           |
| 403  | `FORBIDDEN`                     | You are not allowed to perform this action on this handover record                                                                                  | HO3–HO6            |
| 409  | `INVALID_TRANSPORT_STATUS`      | Handover records can only be created when the transport is READY (PICKUP) or IN_TRANSIT                                                             | HO1 (R2), HO3      |
| 409  | `INVALID_HANDOVER_STATUS`       | This action cannot be performed while the handover record is in {status} status                                                                     | HO4–HO6            |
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
    "from": { "type": "EMPLOYEE", "customerId": null, "employeeId": "uuid", "partyName": "Pegaxus Transport", "contactName": "Tran Van Nam", "contactPhone": "+33 6 12 34 56 78" },
    "to": { "type": "EMPLOYEE", "customerId": null, "employeeId": "uuid", "partyName": "Pegaxus Transport", "contactName": "Pham Van Long", "contactPhone": "+33 6 55 44 33 22" },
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

UC-62 bước 1–2. Chạy một transaction: kiểm R7, suy ra bên giao/nhận (R8), điền sẵn địa điểm theo ranh giới, sinh `handoverCode` và `sequenceNo` (R12), lưu với `status = IN_PROGRESS` (`startNow = true`) hoặc `PLANNED` (`startNow = false`). Chưa có hiệu ứng lên chuyến (chỉ HO5 mới có).

`POST /api/v1/transports/{transportId}/handover-records`

| Field                         | Type    | Bắt buộc                  | Mô tả                                                                                                                                                  |
| ----------------------------- | ------- | ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `handoverType`                | string  | Yes                       | `PICKUP`, `TRANSFER`, `BORDER_HANDOVER` (Driver ↔ Driver như `TRANSFER`, O-F4-22), `DELIVERY`, `OTHER`. `CARRIER_HANDOVER` hoặc ranh giới có chặng thuê ngoài → `422 HANDOVER_TYPE_NOT_SUPPORTED` (B-03) |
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

Lỗi riêng: `422 VEHICLE_STILL_ON_ANOTHER_TRIP` (khi loại biên bản là `PICKUP`, một xe của chuyến còn chặng chưa xong đã khởi hành ở chuyến khác), `422 INVALID_SEGMENT_PAIR`, `422 OUTSOURCED_SEGMENT`, `422 HANDOVER_TYPE_NOT_SUPPORTED`, **`422 HANDOVER_NOT_REQUIRED`** (ranh giới giữa mà hai chặng cùng Driver, M2), `409 HANDOVER_ALREADY_EXISTS` (FE mở bản ghi hiện có từ `value.handoverRecordId`), `409 INVALID_TRANSPORT_STATUS`, `403 FORBIDDEN` (O-F4-09).

### HO4. Bắt đầu xử lý biên bản `PLANNED`

Screen §12 "Từ Handover Record List → nhấn vào bản ghi `PLANNED` để bắt đầu xử lý" (UC-62 bước 1: `PLANNED → IN_PROGRESS`). Không có body.

`POST /api/v1/handover-records/{handoverRecordId}/start`

**`200 OK`** — `value` là `HandoverRecord` với `status = IN_PROGRESS`. Chỉ `PLANNED`, nếu không `409 INVALID_HANDOVER_STATUS`. Người bấm: Driver/Escort được phân công vào chặng `from` hoặc `to` (hoặc LM, RC); TS không. Đây là bước Driver nhận biên bản mà LM/RC/TS đã lên lịch, rồi mới nhập kiểm đếm.

### HO5. Hoàn tất bàn giao (Complete Handover)

UC-62 bước 3–9. Chỉ khi biên bản `IN_PROGRESS` và thiết bị còn trong 500 m quanh điểm bàn giao (R9). Lưu nội dung kiểm đếm, hai chữ ký, đặt `status = COMPLETED`, `actual_handover_at = completed_at = now()` (**giờ ký, mốc chuyển trách nhiệm**, M6) và áp **hiệu ứng theo `handoverType`** (Mục 8.5), ghi đè giờ đi/giờ đến mà GPS hoặc Driver đã ghi, tất cả trong một transaction (R10, R13).

`POST /api/v1/handover-records/{handoverRecordId}/complete` · `Content-Type: multipart/form-data`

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
| `fromPartyName`, `fromContactName`, `fromContactPhone`, `toPartyName`, `toContactName`, `toContactPhone` | string | No | Hiệu chỉnh snapshot người đại diện thực tế (UC-62 bước 2)                          |
| `senderSignature`                       | file    | Yes      | Ảnh chữ ký bên giao, PNG ≤ 200 KB → lưu `sender_signature_url`                                           |
| `receiverSignature`                     | file    | Yes      | Ảnh chữ ký bên nhận, PNG ≤ 200 KB → lưu `receiver_signature_url`                                         |

Ví dụ (các form field, minh họa dạng JSON; hai file đi kèm):

```json
{
  "lastUpdatedAt": "2026-10-14T04:55:00Z",
  "latitude": 50.6292,
  "longitude": 3.0573,
  "horseConditionNote": "All 4 horses in good condition, breathing evenly, no new injuries after segment 1.",
  "documentHandoverNote": "Handed over 4 original horse passports and 1 EU BCP health certificate.",
  "equipmentHandoverNote": "4 hoof protection sets and 4 thermal rugs, intact.",
  "discrepancyNote": null,
  "toContactPhone": "+33 6 55 44 33 22"
}
```

**`200 OK`** — `value` là `HandoverRecord` với `status = COMPLETED` (cả hai URL chữ ký có giá trị, `availableActions = []`) cộng `effects`. Ví dụ `DELIVERY`:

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
    "senderSignatureUrl": "https://storage.example.com/handover/sender-abc.png",
    "receiverSignatureUrl": "https://storage.example.com/handover/receiver-abc.png",
    "availableActions": [],
    "updatedAt": "2026-10-14T16:05:00Z",
    "…": "các field còn lại như HandoverRecord (mục 3.9)",
    "effects": {
      "transportStatus": "COMPLETED",
      "routePlanStatus": "COMPLETED",
      "transportPlanStatus": "COMPLETED",
      "closedRoutePlanRouteId": "uuid-seg-4",
      "activatedRoutePlanRouteId": null,
      "claimWindowEndsAt": "2026-10-15T16:05:00Z"
    }
  }
}
```

Lỗi riêng: `400 SIGNATURE_REQUIRED` (thiếu một trong hai file — FE điều hướng tới vùng ký còn thiếu), `400 VALIDATION_ERROR` (thiếu ghi chú bắt buộc), `400 INVALID_IMAGE`, `409 HANDOVER_MODIFIED`, `409 INVALID_HANDOVER_STATUS` (kể cả `PLANNED`: phải HO4 trước), **`422 NOT_IN_HANDOVER_RADIUS`** (thiết bị ngoài 500 m quanh điểm bàn giao), `422 INVALID_SEGMENT_PAIR` (kiểm lại R7–R8 vào lúc hoàn tất).

`effects.claimWindowEndsAt` chỉ có với `DELIVERY` (= `completed_at` + 24 giờ, BR-037); DB không có cột này, BE tính và để UC-63 dùng `HandoverRecord.completed_at`. Không có trường nào trong `effects` được lưu thêm ngoài các cột đã nêu ở Mục 8.5.

### HO6. Hủy mốc bàn giao (Cancel Handover)

UC-62 ALT-03. Chỉ LM/RC; `PLANNED`/`IN_PROGRESS` (R11).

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

### 8.5. Hiệu ứng khi HO5 thành công (O-F4-01, O-F4-02, M6, M7)

Mốc thời gian dùng chung: `T = HandoverRecord.completed_at` (= `actual_handover_at`, giờ server lúc bấm hoàn tất, tức **giờ ký**). Theo M6, M7: **mọi bước ghi `actual_departure_at` / `actual_arrival_at` dưới đây gán thẳng `T`**, không còn điều kiện "chỉ khi `null`" (ranh giới cần biên bản không có giờ GPS hay giờ Driver ghi trước, M3b). Mỗi lần ghi giờ cũng ghi `RoutePlanRoute.updated_at` và `status` chặng theo M9.

| Ranh giới / `handoverType`                                                           | `Transport`                                                                       | `RoutePlanRoute`                                                                                                                     | `RoutePlan`                           | `TransportPlan`                    | `Vehicle` (qua `RoutePlanRouteVehicle`)                              | Khác                                                                                                         |
| ------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------- | ---------------------------------- | -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| Ranh giới đầu: `PICKUP` (`CARRIER_HANDOVER` ⏳ B-03 khi chặng 1 thuê ngoài)           | `READY → IN_TRANSIT`; `actual_departure_at = T`                                   | Chặng 1: `actual_departure_at = T`, `status = IN_TRANSIT`                                                                            | RoutePlan chính `CONFIRMED → ACTIVE`  | `APPROVED → IN_PROGRESS`           | Xe các chặng: `ASSIGNED → IN_USE`                                    | Thông báo Customer, LM, RC (bảng Thông báo)                                                                  |
| Ranh giới giữa: `TRANSFER`, `BORDER_HANDOVER` (O-F4-22), `CARRIER_HANDOVER` ⏳ B-03    | —                                                                                 | Chặng `from`: `actual_arrival_at = T`, `status = COMPLETED`; chặng `to`: `actual_departure_at = T`, `status = IN_TRANSIT`            | —                                     | —                                  | —                                                                    | Thông báo Driver/Escort chặng `to`. Không tồn tại khi cùng Driver (M2, `422 HANDOVER_NOT_REQUIRED`)           |
| Ranh giới cuối: `DELIVERY` (`CARRIER_HANDOVER` ⏳ B-03 khi chặng cuối thuê ngoài)      | `IN_TRANSIT → COMPLETED`; `completed_at = T`; `actual_arrival_at = T`             | Chặng cuối: `actual_arrival_at = T`, `status = COMPLETED`                                                                            | RoutePlan đang `ACTIVE` → `COMPLETED` | `IN_PROGRESS → COMPLETED`          | `IN_USE → AVAILABLE` khi xe không còn chặng chưa xong                 | Email cho Customer qua `OutboxMessage` (UC-65); mở lập hóa đơn `FINAL` (UC-67); mở khiếu nại 24 giờ (UC-63)   |
| `OTHER`                                                                              | —                                                                                 | —                                                                                                                                    | —                                     | —                                  | —                                                                    | Chỉ lưu biên bản                                                                                             |

Thứ tự thời gian luôn đúng vì `T` là giờ hiện tại của server, không bao giờ sớm hơn giờ GPS hay giờ Driver bấm đã ghi trước đó. Mọi thay đổi trong bảng thực hiện trong cùng transaction với việc đặt `COMPLETED`; lỗi thì không biên bản nào được hoàn tất (BR-038).

> **Flow 6 bổ sung (21/10/2026):** với `DELIVERY` (UC-65), `effects` có thêm `hasDiscrepancy` và `releasedVehicles`, xe có thể vào `MAINTENANCE`, thông báo LM/RC đổi nội dung, có thêm thông báo cho TS và `FinancialReport` được tạo sau commit. Chi tiết ở `flow6.md` Mục 11; không đổi gì khác ở bảng trên.

---

## 9. Mapping UC → API

| UC    | API                                                                                                                                  |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------ |
| UC-49 | OT1, OT2, OT3, OT4 (+ HH1–HH3 cho Tab 3, GP1 và luồng WebSocket cho Tab 4, HO1/`handoverBoundaries` cho nút bàn giao ở Tab 2)            |
| UC-51 | OT2 (chọn chuyến), HH1 (danh sách ngựa + badge), HL1, HL2                                                                            |
| UC-52 | HL1 (ảnh đi cùng bản ghi), HL3 ⏳ (bổ sung ảnh, chờ B-04)                                                                            |
| UC-53 | GP1, GP2, GP3 + luồng WebSocket vị trí (Mục 7.3)                                                                                     |
| UC-54 | HH1, HH2, HH3                                                                                                                        |
| UC-62 | OT4 (`handoverBoundaries`), HO1, HO2, HO3, HO4, HO5, HO6, HO7                                                                              |
| UC-50 | **Không có API** (`NOT_USE`)                                                                                                         |

**Tổng endpoint:** 4 xem tiến độ (OT1–OT4) + 3 xem sức khỏe (HH1–HH3) + 2 ghi nhật ký (HL1, HL2) + 7 bàn giao (HO1–HO7) + 3 vị trí (GP1–GP3) = **19 endpoint dùng được** (một số field/loại bàn giao vẫn ⏳ trả `null` hoặc từ chối, xem bảng Block) + 1 luồng WebSocket; **1 endpoint ⏳ chưa xài được** (HL3, chờ B-04); FE vẫn làm UI và dùng mock cho tới khi BE bật. Không có API lịch sử cập nhật chặng (UC-50 `NOT_USE`). Mọi enum lấy từ DB V8; giá trị chưa có trong DB (`PLANNED/IN_TRANSIT/COMPLETED` của chặng, `PROVIDER`, `MAIN/EXTRA`) đều đánh dấu ⏳.
