# API Contract — Flow 4: Theo dõi hành trình, nhật ký sức khỏe ngựa & bàn giao chặng

> **Căn cứ:** Physical ERD **V8** (`dbdiagram/racehorse_transport_physical_erd_final_v8.dbml`: `HorseHealthLog`, `HandoverRecord`, `Transport`, `TransportPlan`, `RoutePlan`, `RoutePlanRoute`, `RoutePlanRouteVehicle`, `Route`, `Location`, `TransportProvider`, `Vehicle`, `Employee`, `Customer`, `Account`, `Booking`, `BookingHorse`, `Horse`, `IncidentReport`, `ComplianceDossier`, `Notification`, `AccountNotification`, `OutboxMessage`) + UC-49, UC-51, UC-52, UC-53, UC-54 (`use-case/use-case-details/flow4/`) + UC-62 + `screen/flow4-flow62-screen-inventory.md` + **business rule BR-044 … BR-049** (`business/business-rules.md`) + quy ước của `api-contract/flow1.md`, `flow2.md`, `flow3.md`.
>
> **Nguyên tắc:** DB V8 là nguồn chuẩn. **Mọi enum trong contract dùng đúng giá trị DB V8, không tự thêm giá trị.** Các trường mở rộng chưa có cột trong DB V8 được liệt kê tại [Ghi chú mở rộng DB (⏳)](#ghi-chú-mở-rộng-db-) và đánh dấu **⏳** ở mọi chỗ dùng.
>
> **Phạm vi:** UC-49 (xem tiến độ), UC-51 (ghi nhật ký sức khỏe), UC-52 (ảnh & ghi chú), UC-53 (vị trí GPS), UC-54 (xem sức khỏe ngựa), UC-55/56/57/60 (báo cáo, tiếp nhận và đóng sự cố), UC-62 (biên bản bàn giao chặng). Không nằm trong file này: UC-28a (nộp chứng từ kiểm dịch, Flow 2 mục 12), UC-67 (hóa đơn `FINAL`, Flow 1), Notification Inbox (Flow 8). Các nút trên Escort Home dẫn tới những UC này chỉ là điều hướng.
>
> **Đánh số Flow:** DB V8 đặt `HandoverRecord`, `HorseHealthLog` dưới nhãn "FLOW 3 - EXECUTION" và nhóm sự cố dưới "FLOW 4 - INCIDENT". Contract này theo **tên thư mục use case** (Flow 4 = UC-49…UC-57, UC-60 và UC-62).
>
> **Thông báo:** Flow 4 không có endpoint thông báo. HL1, HL2, HO3, HO5, HO6, GP3 phải tự ghi `Notification`; xem [bảng Thông báo](#thông-báo-mà-be-tự-ghi-trong-các-api-không-có-endpoint).

---

## Mục lục

- [Mốc thời gian chặng & bàn giao](#mốc-thời-gian-chặng--bàn-giao) (OT4, GP2, HO3, HO5, HO7, Mục 8.5)
- [Ghi chú mở rộng DB (⏳)](#ghi-chú-mở-rộng-db-)
- [Field BE tính khi trả response](#field-be-tính-khi-trả-response-không-lưu-db)
- [Thông báo mà BE tự ghi](#thông-báo-mà-be-tự-ghi-trong-các-api-không-có-endpoint)
- [0. Quy ước chung](#0-quy-ước-chung)
- [2. Quy tắc nghiệp vụ & state machine](#2-quy-tắc-nghiệp-vụ--state-machine)
- [3. Object dùng chung](#3-object-dùng-chung)
- [4. Xem tiến độ hành trình (UC-49)](#4-xem-tiến-độ-hành-trình-uc-49)
- [5. Xem sức khỏe ngựa (UC-54)](#5-xem-sức-khỏe-ngựa-uc-54)
- [6. Ghi nhật ký sức khỏe & ảnh (UC-51, UC-52)](#6-ghi-nhật-ký-sức-khỏe--ảnh-uc-51-uc-52)
- [7. Theo dõi vị trí GPS (UC-53)](#7-theo-dõi-vị-trí-gps-uc-53)
- [8. Biên bản bàn giao chặng (UC-62)](#8-biên-bản-bàn-giao-chặng-uc-62)
- [9. Báo cáo & xử lý sự cố (UC-55, UC-56, UC-57, UC-60)](#9-báo-cáo--xử-lý-sự-cố-uc-55-uc-56-uc-57-uc-60)
- [10. Mapping UC → API](#10-mapping-uc--api)

---

## Mốc thời gian chặng & bàn giao

Quy tắc ghi `actual_departure_at` / `actual_arrival_at` của từng `RoutePlanRoute` và điều kiện lập biên bản bàn giao nhằm xác định trách nhiệm giữ ngựa trong từng khoảng thời gian: **giờ ký biên bản là mốc chính thức**; GPS và thao tác cập nhật giờ đến của Driver chỉ ghi giờ ở ranh giới **miễn biên bản** (cùng một Driver chạy suốt); ranh giới **cần biên bản** thì chỉ giờ ký quyết định, GPS không ghi. Request/response chi tiết nằm ở OT4 (Mục 4), GP2 (Mục 7), HO3, HO5, HO7 và Mục 8.5 (Mục 8).

### Quy tắc

| #  | Quy tắc |
| -- | ------- |
| M1 | **Mọi chặng đều phải có `actual_departure_at` và `actual_arrival_at`**, kể cả khi một Driver chạy suốt nhiều chặng. |
| M2 | **Miễn biên bản khi cùng một người.** Ranh giới đầu (`PICKUP`) và cuối (`DELIVERY`) **luôn** phải lập biên bản (một bên là Customer). Ranh giới giữa: chặng `from` và chặng `to` cùng một Driver (`driver_employee_id` trùng, Escort không tính) thì **miễn biên bản** (`handoverRequired = false`); khác Driver, hoặc một trong hai chặng thuê ngoài, thì **bắt buộc** (`handoverRequired = true`). Người đi suốt 5 chặng thì chỉ có biên bản `PICKUP` và `DELIVERY`. |
| M3 | **Geofence 500 m, phân theo `handoverRequired`.** Driver gửi GP2 vào bán kính 500 m quanh điểm cuối của chặng đang đi. **(a) Ranh giới miễn biên bản (`handoverRequired = false`, cùng Driver):** BE tự ghi `actual_arrival_at` của chặng đó **(tạm)** nếu còn `null` (phòng Driver quên) và ghi luôn `actual_departure_at` chặng kế (M8); GP2 báo cho FE (field `arrival`, **chỉ đúng một lần**) để FE mở popup **Cập nhật giờ đến** (M4). **(b) Ranh giới cần biên bản (`handoverRequired = true`, gồm đầu và cuối chuyến):** BE **không ghi bất kỳ giờ nào**; `actual_arrival_at` chặng `from` và `actual_departure_at` chặng `to` chỉ do giờ ký (HO5) ghi. GP2 vẫn trả `arrival` (với `arrivalAt = null`) mỗi lần gọi khi xe còn trong 500 m; FE mở popup **gợi ý Tạo biên bản** (M5) **một lần** cho mỗi `fromRoutePlanRouteId`. Popup có **một** lựa chọn theo `handoverRequired`, không hiện cả hai, và **không có chỗ nào khác để mở lại** (tạo biên bản vẫn làm ở tab Handover, M5). |
| M4 | **Lựa chọn 1: Cập nhật giờ đến (HO7)**, chỉ khi `handoverRequired = false`. Driver bấm: `actual_arrival_at` của chặng `from` **bị ghi đè bằng giờ server lúc bấm** (mới và chính xác hơn giờ GPS tự ghi), `actual_departure_at` của chặng `to` = cùng giá trị. Chỉ bấm được khi xe **còn trong 500 m** và popup còn mở. Popup này là **nhắc Driver cập nhật giờ đến** và chỉ áp dụng khi **một Driver đi xuyên suốt**: khi xe rời đi và cách tâm ≥ 400 m (80% bán kính), popup hiện thông báo kèm thanh đếm ngược ước tính ra tới 500 m "Giờ đến sẽ được cập nhật mặc định khi xe rời khu vực kết thúc chặng này" rồi **tự biến mất khi xe ra khỏi 500 m** (FE tự tính theo vị trí xe). Driver có bấm thì giờ đến chặng trước và giờ đi chặng sau **cùng một giá trị**, đồng bộ với cách biên bản ghi giờ ký (M6). Driver **đóng popup** (FE không có nút nào khác để cập nhật giờ đến) hoặc **đi ra khỏi 500 m** thì **khóa**: giữ giờ GPS đã tự ghi lúc vào 500 m làm giờ chính thức, HO7 gọi muộn trả `409 ARRIVAL_LOCKED`. |
| M5 | **Lựa chọn 2: Tạo biên bản (HO3 `startNow = true` → `IN_PROGRESS`)**, **bắt buộc** khi `handoverRequired = true` (có người tiếp nhận mới). **Biên bản là cổng giữa hai chặng:** hai bên ký rồi bấm hoàn tất (HO5) thì chặng sau mới mở; chưa `COMPLETED` thì chặng cũ chưa kết thúc (`IN_TRANSIT`) và chặng sau chưa bắt đầu (`PLANNED`, `actual_departure_at = null`). Popup lúc vào 500 m (chỉ hiện khi `handoverRequired = true`) chỉ **gợi ý** tạo biên bản; Driver lỡ đóng popup vẫn tạo được từ tab **Handover** của Ongoing Transport (hoặc thẻ chặng ở Tab 2) nhờ `canCreate`. Loại biên bản: `PICKUP` / `DELIVERY` (Customer ↔ Driver), `TRANSFER` (Driver ↔ Driver), `BORDER_HANDOVER` (Driver ↔ Driver tại cửa khẩu hoặc trạm kiểm dịch), `CARRIER_HANDOVER` ⏳ B-03 (có bên `PROVIDER`). **Vòng đời:** Driver/Escort được phân công **tự tạo được** (HO3 `startNow = true` → `IN_PROGRESS` ngay), không cần chờ ai lên lịch. LM, RC, TS **có thể** lên lịch trước (HO3 `startNow = false` → `PLANNED`, không bắt buộc) để hỗ trợ Driver; khi đó Driver/Escort/LM/RC bấm **Bắt đầu** (HO4) → `IN_PROGRESS`. Sau đó nhập kiểm đếm (sức khỏe ngựa, chứng từ, thiết bị); bấm **Hoàn tất** (HO5) thì `COMPLETED`, chỉ khi **còn trong 500 m** quanh điểm bàn giao và **đủ chữ ký hai bên**. `PLANNED` không hoàn tất thẳng được (phải HO4 trước). Nơi chính để tạo/bắt đầu biên bản là tab **Handover**; popup chỉ gợi ý. |
| M6 | **Giờ ký là mốc chuyển trách nhiệm.** Khi HO5 thành công, `T = completed_at`: `actual_arrival_at` chặng `from` **= T** và `actual_departure_at` chặng `to` **= T**, **ghi bằng `T`** (ranh giới cần biên bản không có giờ GPS hay giờ Driver ghi trước, M3). Như vậy giờ kết thúc chặng trước = giờ bắt đầu chặng sau = giờ ký; khoảng từ giờ ký này tới giờ ký sau là thời gian Driver đó chịu trách nhiệm ngựa. |
| M7 | **Đầu và cuối chuyến cũng theo giờ ký:** `PICKUP` → `Transport.actual_departure_at = T` (kể cả khi đã có giá trị); `DELIVERY` → `Transport.actual_arrival_at = T` và `completed_at = T`. GPS **không** ghi giờ ở ranh giới đầu và cuối (luôn cần biên bản, M3). |
| M8 | **Cùng Driver, chặng sau bắt đầu theo chặng trước.** Với ranh giới miễn biên bản, mọi lần BE ghi `actual_arrival_at` của chặng `from` (GPS tự ghi ở M3 hoặc Driver bấm HO7 ở M4) thì **ghi luôn** `actual_departure_at` của chặng `to` bằng đúng giá trị đó. Nếu không, chặng `to` không bao giờ có `actual_departure_at` (chỉ HO5 mới ghi) và geofence M3 không chạy cho chặng đó. |
| M9 | **Trạng thái chặng (BR-046):** `PLANNED` khi chưa có `actual_departure_at`; `IN_TRANSIT` khi có `actual_departure_at` và **chưa có** `actual_arrival_at`; `COMPLETED` khi có `actual_arrival_at`. Vì ranh giới cần biên bản chỉ có giờ đến sau khi ký (M3), nên **chặng chưa xong = chưa có `actual_arrival_at`** và Transport luôn có đúng một chặng `IN_TRANSIT` (BR-046). |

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

## Ghi chú mở rộng DB (⏳)

Một số trường/loại bàn giao được đánh dấu **⏳** khi DB V8 chưa có cột hoặc giá trị enum tương ứng. Tới khi DB bổ sung, BE bỏ qua trường đó ở request và trả `null` (hoặc `[]`) ở response.

| Mã | Mở rộng DB | API ảnh hưởng | Hành vi mặc định khi chưa có cột/enum |
| -- | ---------- | ------------- | ------------------------------------- |
| B-03 | `PROVIDER` vào `handover_party_type`; `from_transport_provider_id`, `to_transport_provider_id` ở `HandoverRecord` | HO3, HO5, `HandoverBoundary`, `HandoverRecord` | `CARRIER_HANDOVER` và ranh giới có chặng thuê ngoài → `422 HANDOVER_TYPE_NOT_SUPPORTED` |
| B-04 | Danh sách URL ảnh trên `HorseHealthLog`, tối đa 5 ảnh | HL1, HL2, HL3, HH2, HH3 | Tối đa 1 ảnh mỗi lần ghi; `photos[]` có `latitude`, `longitude`, `capturedAt`, `caption` = `null`; HL3 chưa hỗ trợ |
| B-05 | Tọa độ GPS (`latitude`, `longitude`) trên `HorseHealthLog` | HL1, HL2, HH1–HH3 | FE vẫn lấy GPS và gửi, BE bỏ qua; `gpsCoordinates` luôn `null` |
| B-06 | Cột `status` ở `RoutePlanRoute` (`PLANNED`, `IN_TRANSIT`, `COMPLETED`) | OT1–OT4, GP1 | BE suy ra từ `actual_departure_at`/`actual_arrival_at` và trả đúng 3 giá trị |
| B-07 | `ComplianceDossier`: bỏ `unique` ở `transport_id` (thay bằng unique `(transport_id, dossier_type)`); thêm `dossier_type` (`MAIN`, `EXTRA`) | OT3 | `dossierType` = `null`, mảng hồ sơ tối đa 1 phần tử |

---

## Field BE tính khi trả response (không lưu DB)

Các field dưới đây **không có cột riêng trong DB V8** (hoặc đổi tên so với cột); BE tính từ bảng có sẵn mỗi lần trả response.

| Field (API)                                                                | Công thức                                                                                                                                                                                                                             | Bảng nguồn                                                          |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| `effectiveSegments`, `displayOrder`                                        | **Lộ trình hiệu lực:** lấy `RoutePlanRoute` của `RoutePlan` PRIMARY (`CONFIRMED`/`ACTIVE`/`COMPLETED`), giữ chặng có `superseded_at IS NULL` **hoặc** `actual_departure_at IS NOT NULL`. Khi có RoutePlan **BACKUP `ACTIVE`** (LM duyệt ở EC2, các chặng primary chưa đi đã `superseded_at`): lộ trình = chặng **đã đi** của primary + các chặng của BACKUP có `sequence_no ≥ branchSequenceNo` (chặng `BACKUP` đầu tiên; gồm cả chặng `PRIMARY` phía sau đoạn rẽ), **không ghép theo đoạn thay thế**. Khi có RoutePlan **RETURN `ACTIVE`**: chặng đã đi + toàn bộ chặng RETURN. BACKUP/RETURN chưa `ACTIVE` (kể cả `CONFIRMED`) **không** tính; `displayOrder` = 1…n theo thứ tự đó | `RoutePlanRoute`, `RoutePlan`, `TransportPlan`                      |
| `segment.status` | Quy tắc M9: `actual_departure_at` null → `PLANNED`; có `actual_departure_at`, chưa có `actual_arrival_at` → `IN_TRANSIT`; có `actual_arrival_at` → `COMPLETED` (giờ đến chỉ có khi ranh giới đã xong: ký biên bản, hoặc miễn biên bản). Ranh giới sau chặng cuối = `DELIVERY` | `RoutePlanRoute`, `HandoverRecord` |
| `currentSegment` / `segment.isCurrent`                                     | Chặng `IN_TRANSIT` (duy nhất). Không có thì: Transport `READY` → chặng `displayOrder` nhỏ nhất; Transport `COMPLETED` → chặng cuối; còn lại `null`                                                                                   | `RoutePlanRoute`, `Transport`                                       |
| `routeType` (OT3)                                                          | `route_type` của `currentSegment`                                                                                                                                                                                                     | `RoutePlanRoute`                                                    |
| `isOutsourced`, `provider`                                                 | `transport_provider_id IS NOT NULL`; `provider` = `TransportProvider.provider_name` + `RoutePlanRoute.service_type`, `provider_reference` (số chuyến bay / mã đặt phà nằm ở `provider_reference`) | `RoutePlanRoute`, `TransportProvider`                               |
| `driver`, `escort`                                                         | `Employee` của `driver_employee_id`/`escort_employee_id` (`fullName`, `employeeCode`, `phone`, `role`). `null` nếu chặng thuê ngoài                                                                                                   | `RoutePlanRoute`, `Employee`                                        |
| `departureAt`                                                              | `Transport.actual_departure_at`; chưa có thì `planned_departure_at` của chặng `displayOrder = 1`                                                                                                                                      | `Transport`, `RoutePlanRoute`                                       |
| `etaAt`                                                                    | `planned_arrival_at` của **chặng cuối** (đích). ETA theo vị trí xe do FE tính, BE không lưu GPS nên **không** tính                                                                                | `RoutePlanRoute`                                                    |
| `horseCount`                                                               | Số dòng `BookingHorse` của `Transport.booking_id`                                                                                                                                                                                     | `BookingHorse`                                                      |
| `horseHealthSummary`                                                       | Với mỗi ngựa của Transport lấy `HorseHealthLog` có `checked_at` mới nhất → đếm theo `health_status`; ngựa chưa có bản ghi → `noData`. Ví dụ UC-49 "5/5 bình thường" = `normal / total`                                                | `HorseHealthLog`, `BookingHorse`                                    |
| `latestLog` (HH1), `latestHealthStatus`                                    | Bản ghi `HorseHealthLog` có `checked_at` lớn nhất của (`transport_id`, `horse_id`); `null` nếu chưa có                                                                                                                              | `HorseHealthLog`                                                    |
| `latestNote` (HH1)                                                         | `general_note`, nếu `null` thì `behavior_note` (bản Customer: bỏ qua phần ghi chú nội bộ)                                                                                                                              | `HorseHealthLog`                                                    |
| `activeIncidents`, `activeIncidentCount`                                   | `IncidentReport` có `transport_id` = Transport và `status ∈ {REPORTED, PENDING}`                                                                                                                                                      | `IncidentReport`                                                    |
| `complianceDossiers` (OT3)                                                 | Mọi `ComplianceDossier` của `Transport` (`dossier_code`, `status`; `dossierType` ⏳ B-07 `null`), `MAIN` trước `EXTRA`; `[]` nếu chưa có                                                                                                                                                    | `ComplianceDossier`                                                 |
| `customerName`                                                             | `Booking.customer_id → Customer.full_name`                                                                                                                                                                                            | `Booking`, `Customer`                                               |
| `handoverBoundaries` (OT4)                                                 | n chặng hiệu lực → n + 1 ranh giới: ranh giới đầu (`PICKUP`), n − 1 ranh giới giữa (`TRANSFER`), ranh giới cuối (`DELIVERY`). Ranh giới giữa **miễn biên bản** khi hai chặng cùng Driver (M2). `existingHandover` = bản ghi `HandoverRecord` mới nhất `status ≠ CANCELLED` có cùng (`from_route_plan_route_id`, `to_route_plan_route_id`) | `HandoverRecord`, `RoutePlanRoute`                                  |
| `handoverRequired` (`HandoverBoundary`) | Ranh giới đầu và cuối: `true`. Ranh giới giữa: `false` khi chặng `from` và chặng `to` đều là chặng nội bộ có `driver_employee_id` **trùng nhau**, ngược lại `true` (M2) | `RoutePlanRoute` |
| `arrivalAt` (`HandoverBoundary`) | `actual_arrival_at` của chặng `from` (`null` ở ranh giới đầu hoặc khi chưa có). Dù do GPS, HO7 hay HO5 ghi | `RoutePlanRoute` |
| `canCreate` (`HandoverBoundary`)                                           | Role được phép tạo (LM, RC, TS — chỉ `startNow = false`, hoặc DRV/ESC được phân công vào chặng `from`/`to`) **và** `handoverRequired = true` **và** chưa có `existingHandover` **và** Transport `READY` (chỉ `PICKUP`) hoặc `IN_TRANSIT` (các loại còn lại) | `Transport`, `HandoverRecord`, `RoutePlanRoute`                     |
| `createModes` (`HandoverBoundary`) | Khi `canCreate = true`: `LM`, `RC` → `["START_NOW","SCHEDULE"]`; `TS` → `["SCHEDULE"]`; `DRV`, `ESC` (được phân công) → `["START_NOW"]`. Ngược lại `[]` | `RoutePlanRoute` |
| `availableActions` (`HandoverRecord`)                                      | `START` khi `PLANNED`; `COMPLETE` khi `PLANNED`/`IN_PROGRESS` (người gọi là LM/RC hoặc Driver/Escort được phân công); `CANCEL` khi `PLANNED`/`IN_PROGRESS` và người gọi là LM/RC. Khác thì `[]`                                    | `HandoverRecord`                                                    |
| `plannedRoute` (GP1)                                                       | Các điểm `Location` (`latitude`, `longitude`) của chặng hiệu lực theo `displayOrder`. FE vẽ đường bằng Geoapify như Flow 3, **không lưu geometry**                                                                                  | `RoutePlanRoute`, `Route`, `Location`                               |
| `checkedBy` (HH2, HH3)                                                     | `HorseHealthLog.employee_id → Employee.full_name, employee_code`                                                                                                                                                                      | `HorseHealthLog`, `Employee`                                        |
| `microchipNumber`, `passportNumber` (screen: `microchip_code`, `passport_no`) | `Horse.microchip_number`, `Horse.passport_number`                                                                                                                                                                                  | `Horse`                                                             |
| `from.partyName`… (`HandoverRecord`)                                       | `from_party_name`, `from_contact_name`, `from_contact_phone` (snapshot); BE điền sẵn khi tạo: Customer → `Customer.full_name`, `phone`; Employee → `Employee.full_name`, `phone`                                                   | `HandoverRecord`, `Customer`, `Employee`                            |
| `truck` (GP1)                                                              | Điểm GP2 gần nhất giữ **trong bộ nhớ BE** (không DB, BR-046); `null` nếu chưa nhận điểm nào hoặc BE vừa khởi động lại                                                                                                         | bộ nhớ BE                                                           |
| `gpsSignal`, khoảng cách còn lại, ETA theo vị trí xe                       | **Không phải field API.** FE tính từ `recordedAt` và Geoapify                                                                                                                                                       | —                                                                   |

## Thông báo mà BE tự ghi trong các API (không có endpoint)

Dùng cùng cơ chế SignalR của BE như Flow 3 và Flow 1 (`NotificationService.Queue` → `SaveChanges` cùng transaction → `FlushAsync` sau khi commit): mỗi người nhận một lần `Queue`, không gọi `IHubContext` trực tiếp, không `Clients.All`. Mọi thông báo của Flow 4 là **persistent notification**. Email (chỉ `DELIVERY`) do BE ghi một dòng `OutboxMessage` trong cùng transaction.

`Notification.transport_id` là `NOT NULL`: luôn lấy `transportId` của API. `Type` và `Priority` chỉ dùng enum DB (`notification_type`, `notification_priority`). `ReferenceType` dùng tên entity, `ReferenceId` là uuid của entity đó. `Title`/`Message` do BE viết; cột "Title gợi ý" chỉ là ví dụ.

| API gây ra                                                         | Người nhận                                                      | `Type`         | `Priority` | Title gợi ý                             | `ReferenceType`  | `ActionUrl`                                                  | Nguồn                                                                                             |
| ------------------------------------------------------------------ | --------------------------------------------------------------- | -------------- | ---------- | --------------------------------------- | ---------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| HL1 / HL2 khi `healthStatus = CRITICAL` hoặc `veterinarianRequired = true` | Mọi LM `is_active`; RC được phân công Transport Plan (`EmployeeTransportPlan`); **Customer của booking** (thông báo `Your horse needs urgent attention` và email, chỉ nêu tên ngựa và tình trạng, không có `veterinarianNote`) | `HORSE_HEALTH` | `URGENT`   | Critical horse health alert             | `HorseHealthLog` | `/admin/ongoing-transports/{transportId}/health`              | UC-51 bước 7 (LM + RC), AC-004 (LM). HL2 chỉ gửi một thông báo cho cả loạt        |
| HO3 với `startNow = false` (LM/RC/TS lên lịch)                        | Employee là bên giao và bên nhận                                | `HANDOVER`     | `NORMAL`   | Handover scheduled                      | `HandoverRecord` | `/crew/transports/{transportId}/handovers/{handoverRecordId}` | HO3 (`startNow = false`)                                                                          |
| HO5 `PICKUP`                                                       | Customer                                                        | `TRANSPORT`    | `HIGH`     | Your horses have been picked up         | `HandoverRecord` | `/bookings/{bookingId}/transports/{transportId}`                             | UC-62 (`Transport → IN_TRANSIT`)                                                 |
| HO5 `PICKUP`                                                       | LM, RC                                                          | `TRANSPORT`    | `NORMAL`   | Transport started                       | `HandoverRecord` | `/admin/ongoing-transports/{transportId}`                    | HO5 `PICKUP`                                                                                      |
| HO5 `TRANSFER` (và `BORDER_HANDOVER`, `CARRIER_HANDOVER` khi B-03 xong) | Driver, Escort của chặng `to` | `ROUTE` | `HIGH` | You can start your segment | `HandoverRecord` | `/crew/transports/{transportId}` | UC-62 bước 9; nội dung nhắc Driver `"Open the trip and turn on location sharing"` |
| HO5 `DELIVERY` | Customer | `HANDOVER` | `HIGH` | Your horses have been delivered | `HandoverRecord` | `/bookings/{bookingId}/transports/{transportId}` | UC-62 bước 9 + Email qua `OutboxMessage` (kèm link tải e-POD `EP1`) |
| HO5 `DELIVERY` | LM | `HANDOVER` | `NORMAL` | `Chuyến TR-… đã hoàn tất: rà soát thu chi và lập hóa đơn FINAL` | `HandoverRecord` | `/admin/transports/{transportId}/financial-summary` | Khi `effects.hasDiscrepancy = true`, kèm cảnh báo rà soát ghi chú hiện trường trước khi lập `FINAL` |
| HO5 `DELIVERY` | RC | `HANDOVER` | `NORMAL` | `Chuyến TR-… đã hoàn tất` | `HandoverRecord` | `/admin/ongoing-transports/{transportId}` | Kèm danh sách `effects.releasedVehicles` (`AVAILABLE` hoặc `MAINTENANCE`) |
| HO5 `DELIVERY` | TS được phân công Transport Plan (`EmployeeTransportPlan`) | `TRANSPORT` | `NORMAL` | `Chuyến TR-… đã hoàn tất: rà soát hồ sơ pháp lý` | `HandoverRecord` | `/admin/transports/{transportId}` | Nhắc TS rà soát hồ sơ pháp lý sau khi chuyến hoàn tất |
| HO6 (hủy mốc)                                                      | RC của Transport Plan; Employee là bên giao/nhận                | `HANDOVER`     | `HIGH`     | Handover cancelled                      | `HandoverRecord` | `/admin/ongoing-transports/{transportId}`                    | UC-62 ALT-03 bước 5 (RC lập mốc mới)                                                              |
| GP3 (Driver từ chối quyền vị trí)                                  | RC được phân công                                               | `TRANSPORT`    | `HIGH`     | Driver GPS sharing is disabled          | `Transport`      | `/admin/ongoing-transports/{transportId}`                    | UC-53 EXC-01 bước 3                                                                               |
| IN1 (sự cố xe)                                                                                                   | LM; RC, TS được phân công Transport Plan                                                                          | `INCIDENT`       | `URGENT` nếu `severity ∈ {HIGH, CRITICAL}` **hoặc** `incidentType = TEMPERATURE_CONTROL_FAILURE` **hoặc** `category = BOTH`; ngược lại `HIGH` | `[CẢNH BÁO SỰ CỐ XE] Mã: INC-… - Xe AB-123-CD`                                                                                                                        | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | UC-55 bước 6; UC-57 phân cấp ưu tiên                      |
| IN1 + email nếu `URGENT`                                                                                         | LM                                                                                                                | (email)          | —                                                                                                                                             | `[EMERGENCY ALERT - PEGAXUS] Vehicle incident - Transport TR-…`                                                                                                       | —                      | link vào hệ thống                                                                                                                      | UC-57 ALT-03 (qua `OutboxMessage`)                        |
| IN1 với `category = BOTH`                                                                                        | Escort của chặng hiện tại                                                                                         | `INCIDENT`       | `URGENT`                                                                                                                                      | Vehicle incident may affect the horses, please add horse details                                                                                                      | `IncidentReport`       | `/crew/incidents/{id}`                                                                                                                 | UC-55 ALT-01 bước 3                                       |
| IN2 / IN3                                                                                                        | LM; RC, TS được phân công Transport Plan                                                                          | `HORSE_HEALTH`   | `URGENT` (luôn)                                                                                                                               | `[CẢNH BÁO NGUY CẤP NGỰA ĐUA] Mã: INC-… - Ngựa: Pegasus Thunder`                                                                                                      | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | UC-56 bước 6; BR-051                                      |
| IN2 / IN3 + email                                                                                                | LM                                                                                                                | (email)          | —                                                                                                                                             | `[EMERGENCY ALERT - PEGAXUS] Horse health - Transport TR-…`                                                                                                           | —                      | link vào hệ thống                                                                                                                      | UC-57 ALT-03                                              |
| IN4 (bổ sung thông tin xe)                                                                                       | LM, RC, TS được phân công                                                                                         | `INCIDENT`       | `NORMAL`                                                                                                                                      | Vehicle incident updated                                                                                                                                              | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | UC-55 ALT-02 (ngoài UC nói thông báo)                     |
| IN5 (cập nhật kết quả thú y)                                                                                     | LM, RC, TS được phân công                                                                                         | `HORSE_HEALTH`   | `HIGH`                                                                                                                                        | Horse incident follow-up                                                                                                                                              | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | UC-56 ALT-02 bước 3                                       |
| IN9 (đóng sự cố)                                                                                                 | RC, TS được phân công, Driver + Escort của chặng hiện tại, người báo (LM là người đóng nên không nhận)            | `INCIDENT`       | `NORMAL`                                                                                                                                      | `[SỰ CỐ ĐÃ ĐÓNG] Mã sự cố: INC-…`                                                                                                                                     | `IncidentReport`       | `/admin/incidents/{id}` (Back Office), `/crew/incidents/{id}` (Driver/Escort)                                                          | UC-60 bước 6                                              |
| IN10 (hủy sự cố)                                                                                                 | RC, TS được phân công, Driver + Escort của chặng hiện tại, người báo, người đề xuất các yêu cầu chi phí bị tự hủy | `INCIDENT`       | `NORMAL`                                                                                                                                      | `[SỰ CỐ ĐÃ HỦY] Mã sự cố: INC-…`                                                                                                                                      | `IncidentReport`       | `/admin/incidents/{id}`, `/crew/incidents/{id}`                                                                                        | Screen §2 (ngoài UC)                                      |
| IN11 (crew tự xử lý xong)                                                                                        | LM, RC, TS được phân công                                                                                         | `INCIDENT`       | `HIGH` nếu `severity ∈ {HIGH, CRITICAL}`, ngược lại `NORMAL`                                                                                  | `[SỰ CỐ ĐÃ ĐƯỢC TỰ XỬ LÝ] Mã sự cố: INC-…`                                                                                                                            | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | |
| IN12 (tăng mức độ)                                                                                               | LM, RC, TS được phân công                                                                                         | `INCIDENT`       | `URGENT` nếu mức mới ∈ {HIGH, CRITICAL}, ngược lại `NORMAL`                                                                                   | `[NÂNG MỨC SỰ CỐ] INC-… : MEDIUM → HIGH`                                                                                                                              | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | `URGENT` kèm email LM (R7)                       |
| IN1 / IN2 (tạo ở `HIGH` / `CRITICAL`), IN12 (mỗi lần nâng lên `HIGH` hoặc `CRITICAL`, kể cả `HIGH` → `CRITICAL`) | **Customer** chủ Booking của Transport                                                                            | `INCIDENT`       | `HIGH` (không email)                                                                                                                          | `Chuyến TR-… gặp sự cố nghiêm trọng` (tạo) / `Mức độ sự cố đã tăng` (IN12): đội ngũ đang xử lý, sẽ cập nhật. Không nêu loại sự cố, ngựa, xe, chi phí, nhân sự, vị trí | `IncidentReport`       | `/bookings/{bookingId}/transports/{transportId}/incidents/{incidentReportId}` (IN8 bản Customer), **không** trỏ vào `/admin/incidents` | R21                                              |
| IN9 / IN10 / IN11 khi sự cố đang ở `HIGH` / `CRITICAL`                                                           | **Customer**                                                                                                      | `INCIDENT`       | `NORMAL`                                                                                                                                      | Sự cố đã được xử lý / đã hủy (nội dung chung chung)                                                                                                                   | như trên               | như trên                                                                                                                               | (c)                                               |

---

## 0. Quy ước chung

Kế thừa `api-contract/flow1.md`, `flow2.md`, `flow3.md`: Base URL `/api/v1`, ID `uuid`, timestamp ISO 8601 UTC, ngày `YYYY-MM-DD`, field camelCase bám tên cột ERD, endpoint 🔒 `Authorization: Bearer <accessToken>`, response envelope `{ isSuccess, code, message, value }`, lỗi có `errorCode` và `errors` nằm **ngoài** `value`.

**Riêng Flow 4:**

- **Upload file & chữ ký:** HL1–HL3 dùng `Content-Type: multipart/form-data` với field `files` (ảnh JPG/JPEG/PNG ≤ 10 MB, BR-013; tối đa 1 tới khi B-04 xong) và các form field phẳng đi kèm. Riêng **HO5** dùng `Content-Type: application/json`: chữ ký (PNG thật ≤ 200 KB) upload trước qua `POST /uploads/signature` → upload lên Cloudinary → `POST /uploads/confirm`, rồi gửi `{ "publicId": "..." }` cho `senderSignature` và `receiverSignature`. API không nhận file là JSON.
- **Phân trang:** như flow3 (`pageIndex`, `pageSize` mặc định 20, `sortBy` dạng `departureAt:asc`; response `items`, `pageIndex`, `pageSize`, `totalItems`, `totalPages`). Danh sách rỗng trả `200` với `items: []`.
- **Chống ghi đè:** API đổi trạng thái biên bản (HO5, HO6) gửi `lastUpdatedAt` (giá trị `updatedAt` FE đang giữ); lệch → `409 HANDOVER_MODIFIED` (BR-038).
- **Mã tự sinh:** `handoverCode = HO-YYYYMMDD-XXXX` (BR-016); `XXXX` 4 chữ số, unique, retry tối đa 20 lần. Server sinh, client không gửi. `sequenceNo` do server cấp (R12).
- **Không có kênh realtime theo chuyến:** FE polling OT3/OT4/HH1 mỗi 30 giây khi tab đang mở (Tab 4 dùng WebSocket theo `transportId`). Mọi API đọc trả thêm `serverTime` để FE hiển thị "Đang hiển thị dữ liệu lúc …" khi mất mạng (UC-49 EXC-01).
- **Tên field khác UC/screen:** `microchipNumber` (screen `microchip_code`), `passportNumber` (`passport_no`), `logType`/`healthStatus` (`horse_health_log_type`/`horse_health_status`), `providerReference` (`flight_no`/`ferry_ref`), `photos[]` (`photo_urls`).
- **Actor viết tắt:** `LM` = Logistics Manager, `RC` = Fleet & Route Coordinator, `TS` = Transport Specialist, `DRV` = Driver, `ESC` = Escort, `CUS` = Customer.

**Lỗi chung** (không lặp lại ở từng API):

| HTTP | errorCode                  | Khi nào                                                                                                                                                                                   |
| ---- | -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 400  | `VALIDATION_ERROR`         | Thiếu field bắt buộc / sai kiểu / sai khoảng giá trị; `errors[]` liệt kê `{ field, message }`                                                                                              |
| 401  | `UNAUTHORIZED`             | Token sai hoặc hết hạn                                                                                                                                                                    |
| 403  | `FORBIDDEN`                | Sai role, hoặc DRV/ESC không được phân công vào Transport                                                                                                                       |
| 404  | `TRANSPORT_NOT_FOUND`      | Transport không tồn tại, **hoặc là của Customer khác** (Customer không được biết Transport có tồn tại)                                                                                    |
| 500  | `SYSTEM_ERROR`             | Lỗi hệ thống                                                                                                                                                                              |

**Quy ước HTTP cho lỗi nghiệp vụ:** như flow3 — `404` không tìm thấy · `409` xung đột trạng thái / trùng / bị sửa trước · `422` vi phạm quy tắc nghiệp vụ.

**Bỏ qua trong contract này:** không trả `statusName`; không có API lịch sử chặng (BR-046); không có sửa/xóa `HorseHealthLog` (bất biến); không có sửa nội dung biên bản bàn giao ngoài HO5 (không lưu nháp); không có "link xác nhận" cho Customer ký; không có hoàn tác biên bản `COMPLETED`.

---

## 2. Quy tắc nghiệp vụ & state machine

### 2.0. Luồng tổng thể

```text
Flow 3 + Flow 2: RoutePlan PRIMARY CONFIRMED, Driver + Escort đã gán, và MAIN ComplianceDossier APPROVED → Transport READY
  ↓
[ESC] PRE_TRIP_CHECK cho từng ngựa                                              [HL1 / HL2]   (Transport READY)
  ↓
[DRV/ESC/LM/RC] Biên bản PICKUP: Customer → Employee, ký e-POD                  [HO3 → HO5]
  → Transport READY → IN_TRANSIT; chặng 1 khởi hành; RoutePlan CONFIRMED → ACTIVE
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
  → Transport COMPLETED; RoutePlan COMPLETED; mở lập hóa đơn FINAL (UC-67)
```

### 2.1. Enum

Mọi enum dùng **đúng giá trị DB V8** (đã đối chiếu `racehorse_transport_physical_erd_final_v8.dbml`).

| Enum (DB)               | Giá trị                                                                                              | Ghi chú                                                                                                     |
| ----------------------- | ---------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `transport_status`      | `CREATED, PLANNING, READY, IN_TRANSIT, COMPLETED, CANCELLED`                                         | Flow 4 **đọc** `READY, IN_TRANSIT, COMPLETED`; **ghi** `IN_TRANSIT` (PICKUP), `COMPLETED` (DELIVERY)         |
| `route_type`            | `PRIMARY, BACKUP, RETURN`                                                                            | Cột của `RoutePlanRoute`                                                                                    |
| `route_plan_status`     | `DRAFT, CONFIRMED, ACTIVE, COMPLETED, CANCELLED, PENDING_LEGAL_REVIEW, PENDING_MANAGER_APPROVAL, REJECTED_BY_MANAGER, APPROVED` | Flow 4 ghi `CONFIRMED → ACTIVE` (PICKUP), `ACTIVE → COMPLETED` (DELIVERY). Flow 3 chỉ dùng 5 giá trị đầu (V7); V8 có thêm 4 giá trị chưa dùng ở Flow 3/4 |
| `transport_plan_status` | `DRAFT, PENDING, APPROVED, IN_PROGRESS, COMPLETED, CANCELLED`                                        | Flow 4 ghi `APPROVED → IN_PROGRESS → COMPLETED`                                                   |
| `vehicle_status`        | `AVAILABLE, ASSIGNED, IN_USE, MAINTENANCE, INACTIVE, SUSPENDED, OUT_OF_SERVICE`                      | Flow 4 ghi `ASSIGNED → IN_USE → AVAILABLE`. V8 có thêm `SUSPENDED`, `OUT_OF_SERVICE` so với V7    |
| `transport_mode`        | `ROAD, SEA, AIR`                                                                                     |                                                                                                             |
| `horse_health_log_type` | `PRE_TRIP_CHECK, ROUTINE_CHECK, BORDER_CHECK, REST_STOP_CHECK, INCIDENT_FOLLOWUP, POST_TRIP_CHECK, OTHER` | Cột `log_type`                                                                                              |
| `horse_health_status`   | `NORMAL, OBSERVATION_REQUIRED, AT_RISK, CRITICAL`                                                    | Cột `health_status`. Màu: xanh lá / vàng hổ phách / cam / đỏ                                                |
| `hydration_status`      | `NORMAL, MILD_DEHYDRATION, MODERATE_DEHYDRATION, SEVERE_DEHYDRATION`                                 | DB cho phép `null`; API HL1 **bắt buộc** (screen §9)                                                        |
| `handover_type`         | `PICKUP, TRANSFER, BORDER_HANDOVER, CARRIER_HANDOVER, DELIVERY, OTHER`                               | `CARRIER_HANDOVER` ⏳ B-03 (cần `PROVIDER`); `BORDER_HANDOVER` Driver ↔ Driver                                   |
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

> **Không phải enum DB (khái niệm của API):** `segment.status` = `PLANNED, IN_TRANSIT, COMPLETED` (DB V8 chưa có cột — ⏳ B-06); `availableActions` của biên bản = `START, COMPLETE, CANCEL`; `allowedHandoverTypes`; `gpsSignal` = `LIVE, DELAYED, LOST` (FE tính); `dossierType` = `MAIN, EXTRA` ⏳ B-07.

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

`PLANNED` **không** sang `COMPLETED` trực tiếp: Driver/Escort/LM/RC phải bấm HO4 (`START`) rồi mới HO5. `COMPLETED` và `CANCELLED` là trạng thái cuối, **bất biến** (BR-025): mọi API ghi → `409 INVALID_HANDOVER_STATUS`.

### 2.3. Quy tắc

| #   | Quy tắc                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| R1  | **Phân quyền (ma trận ở Mục 2.4).** Server luôn kiểm tra role và phạm vi, không chỉ ẩn nút ở FE. `LM`, `RC`, `TS` xem **mọi** Transport. `DRV`, `ESC` chỉ Transport được phân công (khi là `driver_employee_id` hoặc `escort_employee_id` của ít nhất một chặng không bị `superseded_at` mà chưa đi thuộc RoutePlan `CONFIRMED`/`ACTIVE`/`COMPLETED` của Transport đó). `CUS` chỉ Transport thuộc Booking của mình. Customer truy cập Transport của người khác → `404 TRANSPORT_NOT_FOUND`; DRV/ESC không được phân công → `403 FORBIDDEN`. |
| R2  | **Trạng thái Transport được xem (UC-49 Precondition 2):** `READY`, `IN_TRANSIT`, `COMPLETED`. Transport `CREATED`, `PLANNING`, `CANCELLED` → `409 INVALID_TRANSPORT_STATUS` ở mọi API đọc theo `transportId` (kể cả Customer). RoutePlan phải `CONFIRMED`, `ACTIVE` hoặc `COMPLETED` (`READY` thì RoutePlan còn `CONFIRMED`). |
| R3  | **Lộ trình hiệu lực:** Tab 2, `currentSegment`, `HandoverBoundary` đều tính trên lộ trình hiệu lực (công thức ở bảng "Field BE tính"). Chặng `superseded_at` mà **chưa đi** thì ẩn; đã đi thì vẫn hiện với `status` như bình thường. |
| R4  | **Ghi nhật ký sức khỏe (HL1, HL2):** chỉ `ESC` được phân công; Transport `READY` hoặc `IN_TRANSIT` (UC-51 Precondition 3), nếu không `409 INVALID_TRANSPORT_STATUS`. `horseId` phải thuộc `BookingHorse` của Booking (`422 HORSE_NOT_IN_TRANSPORT`). `logType`, `healthStatus`, `hydrationStatus` bắt buộc. `veterinarianNote` chỉ nhận khi `veterinarianRequired = true`, không thì `400 VALIDATION_ERROR`. Sinh hiệu ngoài khoảng (`temperatureCelsius` ∈ [30.0, 43.0]; `heartRateBpm` ∈ [10, 200]; `respiratoryRateBpm` ∈ [2, 100]) → `422 VITAL_SIGNS_OUT_OF_RANGE`. `checkedAt` mặc định `now()`; không được ở tương lai quá 5 phút. Mọi bản ghi `employee_id` = Escort gọi. |
| R5  | **Cảnh báo khẩn cấp (UC-51 bước 7, AC-004):** `healthStatus = CRITICAL` **hoặc** `veterinarianRequired = true` → trong cùng transaction ghi `Notification` `URGENT` cho LM và RC (bảng Thông báo). Contract **không** tự tạo `IncidentReport`: khi `healthStatus = CRITICAL` response trả `effects.canReportIncident = true` để FE hiện nút sang UC-56 (Flow 4). |
| R6  | **Bất biến:** `HorseHealthLog` không có API sửa/xóa (UC-51 NFR). `HandoverRecord` `COMPLETED` hoặc `CANCELLED` là chỉ đọc (BR-025). |
| R7  | **Tạo biên bản (HO3):** người tạo hợp lệ là LM, RC, TS (chỉ lên lịch `startNow = false`), hoặc Driver/Escort được phân công vào chặng `from` hoặc `to`. `transportId` phải `READY` (chỉ ranh giới đầu; đòi hỏi đã gán đủ Đợt 2 và `MAIN` `ComplianceDossier.status = APPROVED`, nếu `MAIN` chưa `APPROVED` → `409 DOSSIER_NOT_APPROVED`) hoặc `IN_TRANSIT` (các ranh giới còn lại), nếu không `409 INVALID_TRANSPORT_STATUS`. **Cặp chặng theo ranh giới:** ranh giới đầu — `fromRoutePlanRouteId = null`, `toRoutePlanRouteId` = chặng `displayOrder = 1` (loại `PICKUP`; `CARRIER_HANDOVER` ⏳ B-03 khi chặng 1 thuê ngoài); ranh giới giữa — cả hai có giá trị, liền kề trong lộ trình hiệu lực (R3) (loại `TRANSFER`, `BORDER_HANDOVER`, `CARRIER_HANDOVER` ⏳); ranh giới cuối — `fromRoutePlanRouteId` = chặng cuối, `toRoutePlanRouteId = null` (loại `DELIVERY`; `CARRIER_HANDOVER` ⏳ khi chặng cuối thuê ngoài); `OTHER` — tùy ý. Sai mẫu → `422 INVALID_SEGMENT_PAIR`. **Ranh giới giữa mà hai chặng cùng một Driver → `422 HANDOVER_NOT_REQUIRED`** (M2). Đã có bản ghi `status ≠ CANCELLED` cùng cặp chặng và loại → `409 HANDOVER_ALREADY_EXISTS` (`value.handoverRecordId`). **Hiệu ứng mở/đóng chuyến theo vị trí ranh giới** (đầu = mở chuyến, cuối = đóng chuyến), không theo tên loại (`DELIVERY` hoặc `CARRIER_HANDOVER` chặng cuối). |
| R8  | **Các bên (DB ghi chú #12, #14; BR-047):** BE **tự suy ra** bên giao/nhận từ vị trí ranh giới và chặng; client không gửi (trừ `OTHER`). Ranh giới đầu: giao = `CUSTOMER` của Booking, nhận = Driver chặng 1 (`EMPLOYEE`) — hoặc `PROVIDER` của chặng 1 nếu thuê ngoài ⏳. `TRANSFER`/`BORDER_HANDOVER`: giao = Driver chặng `from`, nhận = Driver chặng `to` (`EMPLOYEE`). Ranh giới cuối: giao = Driver chặng cuối (`EMPLOYEE`) — hoặc `PROVIDER` của chặng cuối ⏳ — nhận = `CUSTOMER`. Ranh giới có chặng thuê ngoài ở giữa: `CARRIER_HANDOVER`, một bên `PROVIDER` ⏳. `OTHER`: client gửi `fromType`, `toType` và ID tương ứng. Quy tắc XOR: `*_type = CUSTOMER` thì chỉ `*_customer_id` có giá trị; `EMPLOYEE` thì chỉ `*_employee_id`; `PROVIDER` ⏳ thì chỉ `*_transport_provider_id`. Tạo `TRANSFER` ở ranh giới có chặng thuê ngoài → `422 OUTSOURCED_SEGMENT` (dùng `CARRIER_HANDOVER`); loại cần `PROVIDER` khi DB chưa có → `422 HANDOVER_TYPE_NOT_SUPPORTED` (B-03). |
| R9  | **Hoàn tất (HO5) — bắt buộc:** `horseConditionNote`, `documentHandoverNote`, `equipmentHandoverNote` (mỗi trường ≥ 1 ký tự sau trim), cả hai chữ ký `senderSignature` và `receiverSignature` dạng `{ "publicId": "..." }` (thiếu → `400 SIGNATURE_REQUIRED`). `discrepancyNote` tùy chọn, **để trống/`null` nếu không có sai lệch**. Có `discrepancyNote` thì vẫn hoàn tất bình thường (UC-62 ALT-01). Người gọi: LM, RC, hoặc Driver/Escort được phân công vào chặng `from` hoặc `to`. **Chỉ khi biên bản `IN_PROGRESS`** (đã HO4, hoặc tạo `startNow = true`); `PLANNED` → `409 INVALID_HANDOVER_STATUS`. **Phải còn trong 500 m** quanh điểm bàn giao theo `latitude`/`longitude` gửi kèm (cùng bán kính với GP2), nếu không `422 NOT_IN_HANDOVER_RADIUS` (`OTHER` không kiểm bán kính). |
| R10 | **Hiệu ứng khi HO5 thành công**, trong **một** transaction (BR-038): bảng ở Mục 8.5. |
| R11 | **Hủy (HO6):** chỉ LM hoặc RC; biên bản `PLANNED`/`IN_PROGRESS`; `cancellationReason` ≥ 10 ký tự sau trim. Hủy biên bản `PICKUP`/`TRANSFER` không đổi dữ liệu chặng (chưa có hiệu ứng nào). Biên bản `COMPLETED` không hủy được → `409 INVALID_HANDOVER_STATUS`. |
| R12 | **`sequenceNo`:** server cấp `max(sequence_no) + 1` của Transport (kể cả bản ghi đã hủy, để tôn trọng unique `(transport_id, sequence_no)`); retry khi trùng. Thứ tự này là **thứ tự tạo**, không nhất thiết trùng thứ tự địa lý (FE sắp theo `sequenceNo` ở HO1, còn Tab 2 sắp theo chặng). |
| R13 | **Atomic:** mỗi API ghi lưu `HorseHealthLog`/`HandoverRecord` + hiệu ứng lên `Transport`/`RoutePlan`/`RoutePlanRoute`/`TransportPlan`/`Vehicle` + `Notification`/`OutboxMessage` bằng **một** `SaveChanges`/transaction; `FlushAsync` đẩy SignalR sau khi commit. Lỗi thì rollback toàn bộ. |
| R14 | **Tải tệp:** với ảnh sức khỏe (HL1–HL3), lưu file trước, ghi URL vào `photo_url`; lỗi ghi DB thì xóa tệp mồ côi; sai định dạng/dung lượng → `400 INVALID_IMAGE` ("Only JPG, JPEG, PNG images up to 10MB are accepted. Please try again."). Với chữ ký (HO5), client upload ảnh PNG thật ≤ 200 KB qua `POST /uploads/signature` → Cloudinary → `POST /uploads/confirm` trước khi gửi `publicId` trong JSON của HO5. |
| R15 | **Customer:** chỉ thấy biên bản `PICKUP` và `DELIVERY` của Booking mình (screen §13); các loại khác không xuất hiện ở HO1 và HO2/EP1 trả `404 HANDOVER_RECORD_NOT_FOUND`. Các trường nội bộ bị ẩn với `CUS`: `veterinarianNote`, `phone` của Driver/Escort, `note` và `vehicles` của chặng; ở OT3, `activeIncidents` luôn trả `[]` cho `CUS`. |
| R16 | **Tab 4 / GPS (UC-53):** chỉ `LM`, `RC`, `TS`, `CUS`. `DRV`/`ESC` không gọi GP1 (`403 FORBIDDEN`) để tránh tải bản đồ trên di động (UC-53 AC-002). Server cũng chặn, không chỉ ẩn tab ở FE. |
| R17 | **Mốc thời gian chặng (M1–M9):** giờ ký (HO5) ghi đè giờ đến của chặng `from` và giờ đi của chặng `to`; GP2 chỉ ghi giờ đến tạm khi còn `null` **và chỉ ở ranh giới miễn biên bản** (cùng Driver), ghi luôn giờ đi chặng kế; ranh giới cần biên bản GP2 không ghi gì; HO7 cho Driver ghi đè giờ đến khi miễn biên bản và còn trong 500 m. Chi tiết: [Mốc thời gian chặng & bàn giao](#mốc-thời-gian-chặng--bàn-giao). |

### 2.4. Ma trận quyền

| API                       | LM  | RC  | TS  | DRV         | ESC         | CUS                  |
| ------------------------- | --- | --- | --- | ----------- | ----------- | -------------------- |
| OT1 Danh sách chuyến      | ✅  | ✅  | ✅  | —           | —           | —                    |
| OT2 Chuyến của tôi        | —   | —   | —   | ✅          | ✅          | —                    |
| OT3, OT4 Tab 1, Tab 2     | ✅  | ✅  | ✅  | ✅ (được phân công) | ✅ (được phân công) | ✅ (Booking của mình) |
| HH1–HH3 Tab 3             | ✅  | ✅  | ✅  | ✅ (được phân công) | ✅ (được phân công) | ✅ (Booking của mình, ẩn nội bộ) |
| HL1, HL2 Ghi nhật ký      | —   | —   | —   | —           | ✅ (được phân công) | —                    |
| HO1, HO2 Xem biên bản & EP1 Tải e-POD PDF | ✅  | ✅  | ✅  | ✅ (được phân công) | ✅ (được phân công) | ✅ (chỉ `PICKUP`/`DELIVERY`) |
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
  "phone": "<PHONE_6>"
}
```

`role` ∈ `DRIVER`, `ESCORT`. `phone` là `Employee.phone`, nullable; với `CUS` luôn `null`.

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
| `status`                                  | string                  | `PLANNED`, `IN_TRANSIT`, `COMPLETED` theo M9: `IN_TRANSIT` khi có `actual_departure_at` và chưa có `actual_arrival_at`; `COMPLETED` khi có `actual_arrival_at` (chỉ có sau khi ranh giới đã xong: biên bản ký, hoặc miễn biên bản) |
| `isCurrent`                               | boolean                 | `true` đúng cho `currentSegment`. FE tô xanh dương + nhãn "Đang di chuyển"                                                              |
| `plannedDepartureAt` / `plannedArrivalAt` | string                  |                                                                                                                                        |
| `actualDepartureAt` / `actualArrivalAt`   | string \| null          | **Giờ ký (HO5) là mốc chính thức** và ghi đè mọi giờ khác (M6); GPS (GP2) chỉ ghi `actualArrivalAt` tạm ở ranh giới miễn biên bản, khi còn `null` (ranh giới cần biên bản: không ghi); Driver ghi đè bằng HO7 khi miễn biên bản (M4). Cùng một Driver: `actualDepartureAt` của chặng sau = `actualArrivalAt` của chặng trước (M8) |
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
| `allowedHandoverTypes`     | string[]       | Ranh giới giữa **miễn biên bản** (`handoverRequired = false`): `[]`. `["PICKUP"]` · `["TRANSFER", "BORDER_HANDOVER"]` · `["DELIVERY"]`. Ranh giới có chặng thuê ngoài: `["CARRIER_HANDOVER"]` ⏳ B-03 (hiện `[]`). `BORDER_HANDOVER` là Driver ↔ Driver. `OTHER` không có ranh giới |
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
| `veterinarianNote`                        | string \| null  | `null` với `CUS`                                                                                        |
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
| `senderSignatureUrl`, `receiverSignatureUrl` | string \| null | URL ký 5 phút tới ảnh chữ ký khi `COMPLETED`; `null` trước khi hoàn tất                                                                |
| `cancelledAt`, `cancellationReason` | string \| null  |                                                                                                                                                                    |
| `availableActions`                  | string[]        | `START`, `COMPLETE`, `CANCEL` (R: bảng "Field BE tính")                                                                                                            |
| `createdAt`, `updatedAt`            | string          | `updatedAt` dùng cho `lastUpdatedAt`                                                                                                                               |

### 3.10. `HandoverRecordListItem` (HO1)

`handoverRecordId`, `handoverCode`, `sequenceNo`, `handoverType`, `status`, `fromPartyName`, `toPartyName`, `locationName`, `plannedHandoverAt`, `actualHandoverAt`.

Mọi `...Id` là `uuid` (string). Tái sử dụng: `EmployeeBrief` (Flow 3 mục 3.1; ở đây có thêm `phone`), `LocationBrief` (Flow 3 mục 3.2), `Segment` (Flow 3 mục 3.5), `RoutePlan` (Flow 3 mục 3.6).

### 3.11. `IncidentListItem` (IN7; trả về của IN1/IN2/IN9 ở dạng rút gọn)

| Field                              | Type            | Mô tả                                                                          |
| ---------------------------------- | --------------- | ------------------------------------------------------------------------------ |
| `incidentReportId`, `incidentCode` |                 | `INC-YYYYMMDD-XXXX`                                                            |
| `transport`                        | object          | `{ transportId, transportCode, status, bookingCode }`                          |
| `category`, `severity`, `status`   | string          | `incident_category`, `incident_severity`, `incident_status`                    |
| `title`                            | string          | ≤ 200 ký tự                                                                    |
| `occurredAt`, `reportedAt`         | string          |                                                                                |
| `location`                         | `LocationBrief` |                                                                                |
| `reportedBy`                       | object          | `{ employeeId, employeeCode, fullName, role }`                                 |
| `vehicle`                          | object \| null  | `{ vehicleId, vehicleCode, licensePlate }` nếu có `VehicleIncidentDetail`      |
| `horses`                           | array           | `[{ horseId, horseName }]` từ `HorseHealthIncidentDetail`                      |
| `emergencySettlementRequired`      | boolean         |                                                                                |
| `costRequestCount`                 | integer         | Số yêu cầu chi phí (mọi trạng thái), cho cột "cost_requests_count" ở screen §1 |
| `pendingCostCount`                 | integer         | Số request `PENDING`                                                           |
| `approvedTotal`                    | integer         | VND, Σ `approved_amount` request `APPROVED`                                    |
| `updatedAt`                        | string          |                                                                                |

### 3.12. `Incident` (chi tiết — IN8; trả về của IN1, IN2, IN3, IN4, IN5, IN9)

`IncidentListItem` cộng:

| Field                               | Type                                                           | Mô tả                                                                                                                                                                               |
| ----------------------------------- | -------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `description`                       | string                                                         |                                                                                                                                                                                     |
| `immediateAction`                   | string \| null                                                 | Hành động xử lý ngay (UC-55) / sơ cứu (UC-56)                                                                                                                                       |
| `resolutionSummary`, `resolvedAt`   | string \| null                                                 |                                                                                                                                                                                     |
| `cancelledAt`, `cancellationReason` | string \| null                                                 | Chỉ đọc                                                                                                                                                                             |
| `reportedBy`                        | `EmployeeBrief`                                                | Có `phone`                                                                                                                                                                          |
| `vehicleDetail`                     | [`VehicleIncidentDetail`](#33-vehicleincidentdetail) \| null   | `null` nếu không phải `VEHICLE`/`BOTH`                                                                                                                                              |
| `horseDetails`                      | [`HorseHealthIncidentDetail`](#34-horsehealthincidentdetail)[] | `[]` nếu không phải `HORSE_HEALTH`/`BOTH`                                                                                                                                           |
| `photos`                            | array                                                          | ⏳ luôn `[]`. Dạng đích: `{ photoId, photoUrl, caption, horseHealthIncidentDetailId \| null, sortOrder }`                                                                  |
| `photoCount`                        | integer                                                        | ⏳ `0`                                                                                                                                                                              |
| `costRequests`                      | [`EmergencyCostRequest`](#35-emergencycostrequest)[]           |                                                                                                                                                                                     |
| `costSummary`                       | object                                                         | `{ requestedTotal, approvedTotal, pendingCount, currency }`                                                                                                                         |
| `routeChanges`                      | array                                                          | `[{ routePlanId, routePlanCode, routeType, status, updatedAt }]`                                                                                                                    |
| `hold`                              | object \| null                                                 | Suy ra từ `Notification` `IncidentHold`. `{ status, startedAt, holdUntil, holdMinutes, monitorIntervalMinutes, reason, safeStopLocation, decidedBy }` |
| `canResolve`                        | boolean                                                        | R13                                                                                                                                                                                 |
| `availableActions`                  | string[]                                                       | R15                                                                                                                                                                                 |
| `serverTime`, `createdAt`           | string                                                         |                                                                                                                                                                                     |

### 3.13. `VehicleIncidentDetail`

| Field                                                                               | Type            | Mô tả                                                                                                  |
| ----------------------------------------------------------------------------------- | --------------- | ------------------------------------------------------------------------------------------------------ |
| `vehicleIncidentDetailId`                                                           | uuid            |                                                                                                        |
| `vehicle`                                                                           | object          | `{ vehicleId, vehicleCode, licensePlate, vehicleName, status }` (`status` = `vehicle_status` hiện tại; chỉ thành `OUT_OF_SERVICE` sau khi LM duyệt chi phí thay xe, xem R4) |
| `incidentType`                                                                      | string          | `vehicle_incident_type`                                                                                |
| `vehicleCondition`, `damageDescription`, `repairNote`                               | string \| null  | Có thể chứa các dòng ghép chữ của |
| `vehicleOperable`, `repairRequired`, `towingRequired`, `replacementVehicleRequired` | boolean         |                                                                                                        |
| `estimatedRepairCost`                                                               | integer \| null | VND                                                                                                    |
| `estimatedRepairHours`                                                              | number \| null  | Screen §3. ⏳ tạm luôn `null` (giá trị nằm trong `repairNote`)                                |
| `driverSafetyStatus`, `cargoConditionNote`                                          | string \| null  | Screen §3. ⏳ tạm luôn `null` (nằm trong `vehicleCondition`)                                  |
| `updatedAt`                                                                         | string          |                                                                                                        |

### 3.14. `HorseHealthIncidentDetail`

| Field                                                       | Type            | Mô tả                                                                                                                     |
| ----------------------------------------------------------- | --------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `horseHealthIncidentDetailId`                               | uuid            |                                                                                                                           |
| `horse`                                                     | object          | `{ horseId, horseName, microchipNumber, breed, stallNo }`; `stallNo` nullable (từ `BookingHorse`)                         |
| `incidentType`                                              | string          | `horse_incident_type`                                                                                                     |
| `conditionDescription`, `symptoms`                          | string \| null  | `conditionDescription` luôn có                                                                                            |
| `bodyTemperatureCelsius`                                    | number \| null  | 1 chữ số thập phân                                                                                                        |
| `heartRateBpm`, `respiratoryRateBpm`                        | integer \| null |                                                                                                                           |
| `firstAidProvided`                                          | string \| null  |                                                                                                                           |
| `veterinarianRequired`                                      | boolean         |                                                                                                                           |
| `veterinarianContactedAt`                                   | string \| null  | Khác `null` = "đã liên hệ thú y" (screen §2, E15)                                                                         |
| `isolationRequired`                                         | boolean \| null | Screen §4. ⏳ tạm luôn `null` (dòng "Cần cách ly: Có/Không" nằm cuối `conditionDescription`)                     |
| `veterinarianInstruction`, `medicationGiven`, `outcomeNote` | string \| null  | Văn bản nối thêm (R6)                                                                                                     |
| `horseTransportable`                                        | boolean \| null | `null` = cần theo dõi thêm                                                                                                |
| `vitalWarnings`                                             | string[]        | Chỉ trả ở IN2/IN3 (mã: `BODY_TEMPERATURE_OUTSIDE_NORMAL`, `HEART_RATE_OUTSIDE_NORMAL`, `RESPIRATORY_RATE_OUTSIDE_NORMAL`) |
| `updatedAt`                                                 | string          |                                                                                                                           |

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

Dùng cho Escort Mobile Home Menu (screen §8) và Driver Home: hiển thị tên chuyến, chặng hiện tại, nút **[Xem chặng]**. Không phân trang (một người ít khi có hơn 1–2 chuyến cùng lúc).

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
          "status": "IN_TRANSIT",
          "isMine": true
        },
        "horseCount": 4,
        "departureAt": "2026-10-13T06:30:00Z",
        "etaAt": "2026-10-14T16:00:00Z"
      }
    ]
  }
}
```

`myRole` ∈ `DRIVER`, `ESCORT` (role của người gọi). `currentSegment.isMine` (`boolean`) cho biết người gọi có phải là Driver hoặc Escort phụ trách chính chặng hiện tại hay không (giúp app Driver nhận biết khi nào cần bật chia sẻ vị trí). Danh sách rỗng trả `items: []`. Role khác gọi → `403 FORBIDDEN`.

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
      "driver": { "employeeId": "uuid", "employeeCode": "EMP-2026-081", "fullName": "Tran Van Nam", "role": "DRIVER", "phone": "<PHONE_6>" },
      "escort": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai", "role": "ESCORT", "phone": "<PHONE_7>" },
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
- `complianceDossiers`: mảng hồ sơ pháp lý của Transport (BR-048), `MAIN` trước rồi `EXTRA` (kèm nhãn "Bổ sung (quay đầu)"); mỗi hồ sơ một dòng `dossierCode` + `status`. **⏳ B-07:** `dossierType` luôn `null` và mảng có tối đa 1 phần tử tới khi DB đổi. Mảng rỗng nếu chưa có hồ sơ.
- Khi `activeIncidents = []` FE hiển thị nhãn xanh "Hành trình an toàn, không có sự cố ghi nhận." (UC-49 bước 3).
- `CUS`: `driver.phone`, `escort.phone`, `vehicles`, `note` bị ẩn (`phone: null`, `vehicles: []`, `note: null`); `activeIncidents` luôn trả `[]` (Customer xem chi tiết sự cố từ thông báo khi được phép).
- `etaAt` là `planned_arrival_at` chặng cuối (kế hoạch). ETA theo vị trí xe thuộc Tab 4 và do FE tính. `transport.actualDepartureAt` = thời điểm hoàn tất biên bản `PICKUP` (BR-045); `actualArrivalAt` = giờ ký biên bản `DELIVERY` (M7; GPS không ghi giờ này).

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

- Trạng thái chặng (`status`) là `PLANNED`, `IN_TRANSIT`, `COMPLETED` (⏳ B-06: DB chưa có cột, BE tạm suy). Màu: `COMPLETED` xám nhạt, `IN_TRANSIT` (`isCurrent`) xanh dương + nhãn "Đang di chuyển", `PLANNED` vàng. Chặng đang chạy chính là chặng `isCurrent` (Active `RoutePlanRoute`, BR-046).
- `actualDepartureAt`, `actualArrivalAt`, `updatedAt` do HO5 (mốc chính thức, ghi đè), HO7 và geofence GPS (tạm, chỉ ranh giới miễn biên bản) ghi (M1–M9). Ví dụ trên: chặng 1 kết thúc đúng lúc chặng 2 bắt đầu (`05:10`) vì cùng bằng giờ ký `TRANSFER`.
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
    "currentEscort": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai", "role": "ESCORT", "phone": "<PHONE_7>" },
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

FE hiển thị ảnh bằng Lightbox toàn màn hình (UC-54 bước 5). Sinh hiệu bình thường để FE đánh dấu: nhiệt độ 37.5–38.5 °C, nhịp tim 28–44 bpm, nhịp thở 8–16 bpm (UC-51); đây là mốc **hiển thị**, không phải ngưỡng chặn. `CUS`: `veterinarianNote` là `null`.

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
| `checkedAt`            | string   | No       | Mặc định `now()`; FE gửi thời điểm bấm lưu để chống trùng khi gửi lại                                                        |
| `temperatureCelsius`   | number   | No       | 1 chữ số thập phân, khoảng [30.0, 43.0]                                                                                       |
| `heartRateBpm`         | integer  | No       | Khoảng [10, 200]                                                                                                              |
| `respiratoryRateBpm`   | integer  | No       | Khoảng [2, 100]                                                                                                               |
| `behaviorNote`, `feedingNote`, `hydrationNote`, `symptomNote`, `injuryNote` | string | No | ≤ 2000 ký tự mỗi trường                                                                                  |
| `treatmentProvided`, `medicationGiven` | string | No   | ≤ 2000 ký tự                                                                                                                  |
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

`effects.emergencyNotified = true` khi R5 kích hoạt thông báo `URGENT`. `effects.canReportIncident = true` khi `healthStatus = CRITICAL`: FE hiện nút đỏ **[Chuyển sang Báo cáo Sự Cố Y Tế Khẩn Cấp]** (UC-51 ALT-02, Flow 4 UC-56). Gửi lại cùng bản ghi trả `200 OK` với bản ghi cũ và `effects` đều `false`.

### HL2. Đánh dấu tất cả bình thường

UC-51 ALT-01, screen §9 **[Đánh dấu tất cả bình thường]**. Tạo **một bản ghi cho mỗi ngựa** của Transport, `healthStatus = NORMAL`, `hydrationStatus = NORMAL`, không có sinh hiệu, trong **một** transaction. Một ảnh toàn cảnh (nếu có) được lưu vào `photo_url` của mọi bản ghi.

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

Chỉ chính Escort đã tạo bản ghi được gọi. Không sửa/xóa ảnh đã có. Response: `value.photos[]` đầy đủ.

---

## 7. Theo dõi vị trí GPS (UC-53)

> **Không bị chặn bởi DB.** Theo BR-046, Driver gửi tọa độ mỗi **15 giây** và hệ thống **không lưu GPS vào CSDL**. BE nhận `latitude`/`longitude` ở GP2 để chạy các thủ tục nghiệp vụ (geofence bán kính 500 m, ghi `actual_arrival_at`), giữ **điểm mới nhất trong bộ nhớ** và **phát lại cho người đang xem qua WebSocket** (Mục 7.3). Vì vậy **không có `breadcrumb` trong API**: FE tự vẽ vệt từ các điểm nhận được từ lúc mở Tab 4 (Mục 7.4).

| #   | API                                       | Method & Endpoint                                            | Role                      | Trạng thái           |
| --- | ----------------------------------------- | ------------------------------------------------------------ | ------------------------- | -------------------- |
| GP1 | Tab 4: dữ liệu bản đồ (snapshot)          | `GET /transports/{transportId}/tracking` | LM, RC, TS, CUS, DRV/ESC được gán | ✅                   |
| GP2 | Driver gửi vị trí (15 giây/lần)           | `POST /transports/{transportId}/locations`                   | DRV                       | ✅                   |
| GP3 | Driver từ chối quyền vị trí               | `POST /transports/{transportId}/locations/permission-denied` | DRV                       | ✅                   |
| —   | Luồng vị trí realtime (WebSocket)         | Theo chuyến, Mục 7.3                                         | LM, RC, TS, CUS (của mình), DRV/ESC được gán | ✅                   |

Quy tắc: không dùng cảm biến IoT; vị trí do trình duyệt Driver gửi qua `navigator.geolocation.watchPosition` (UC-53 AC-001); Tab 4 **chỉ Desktop** (R16). `DRV`/`ESC` **được gán vào chuyến** (có chặng nội bộ của chuyến đó) được gọi GP1 và nối luồng WebSocket; `DRV`/`ESC` không được gán vẫn nhận `403 FORBIDDEN`.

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
| `nextStop`, `etaAt`          | `toLocation` của chặng hiện tại; `etaAt` là giờ dự kiến đến đích (kế hoạch, không phải ETA theo vị trí xe)                                                    |
| `plannedRemainingDistanceKm` | Tổng `distance_km` của các chặng chưa `COMPLETED` (**theo kế hoạch**, không phải khoảng cách còn lại thực tế)                                                           |
| `truck`                      | Điểm GP2 gần nhất giữ trong bộ nhớ BE, **chỉ là cặp `latitude`/`longitude`** (không gán `Location` gần nhất); `null` nếu chưa nhận điểm nào hoặc BE vừa khởi động lại |

Không có `breadcrumb`, `gpsSignal`, `distanceRemainingKm` (xem 7.4). `CUS`: GP1 không trả `note` nội bộ nên không cần ẩn thêm. Lỗi riêng: lỗi Mục 4.

### GP2. Driver gửi vị trí

UC-53 Main Flow bước 1. Gọi **mỗi 15 giây** khi chia sẻ vị trí đang bật (BR-046). **Không có gửi bù khi mất mạng**: điểm lỡ bị bỏ, khi có mạng lại FE gửi điểm hiện tại (UC-53 ALT-01: vẽ tiếp từ điểm có tín hiệu, không nội suy). BE **không lưu** điểm; tác dụng gồm: (1) phát tới người xem qua WebSocket, (2) giữ điểm mới nhất trong bộ nhớ, (3) chạy geofence bán kính 500 m, BE tự tính và tự điền, có thể ghi `RoutePlanRoute.actual_arrival_at` / `Transport.actual_arrival_at` (BR-045).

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

**`200 OK` (chấp nhận điểm):** `{ "isSuccess": true, "code": 200, "message": "Location accepted", "value": { "serverTime": "2026-10-14T08:00:15Z", "arrival": null, "accepted": true } }`. Khi xe đang trong bán kính điểm cuối của chặng đang đi thì `arrival` có giá trị: ranh giới **miễn biên bản** → chỉ ở lần gọi làm xe **vừa vào** bán kính và BE tự ghi `actual_arrival_at` (M3a); ranh giới **cần biên bản** → BE không ghi, `arrivalAt = null` và `arrival` trả ở mọi lần gọi trong bán kính (FE chỉ mở popup một lần cho mỗi `fromRoutePlanRouteId`, M3b). Ví dụ (miễn biên bản): `"arrival": { "boundaryNo": 3, "fromRoutePlanRouteId": "uuid-seg-2", "toRoutePlanRouteId": "uuid-seg-3", "arrivalAt": "2026-10-14T15:40:05Z", "handoverRequired": false, "location": { "locationName": "Lille Rest Stop", "latitude": 50.6292, "longitude": 3.0573 }, "radiusMeters": 500, "existingHandover": null }` (`toRoutePlanRouteId = null` ở chặng cuối). `location` (điểm cuối chặng) và `radiusMeters` để FE tự tính khoảng cách xe tới điểm cuối chặng, dùng cho thông báo đếm ngược (M4); BE không dùng để khóa, việc khóa vẫn theo HO7. `existingHandover` (`{ handoverRecordId, status }` hoặc `null`) cho popup chọn nút đúng: chưa có → tạo (HO3), `PLANNED` → bắt đầu (HO4), `IN_PROGRESS` → mở biên bản.

**`200 OK` (bỏ qua điểm — không phải Driver của chặng hiện tại):**
Nếu người gọi là Driver được phân công vào Transport nhưng **không phải** `driverEmployeeId` của `currentSegment` (ví dụ Driver chặng 1 chưa tắt GPS sau khi ký `TRANSFER`, hoặc `currentSegment` là chặng thuê ngoài), BE trả `200 OK`: `{ "isSuccess": true, "code": 200, "message": "Location ignored", "value": { "serverTime": "2026-10-14T15:40:30Z", "arrival": null, "accepted": false, "reason": "NOT_CURRENT_SEGMENT_DRIVER" } }`. Khi `accepted = false`, BE **không** lưu điểm vào bộ nhớ `truck`, **không** phát WebSocket, **không** chạy geofence/`arrival` và **không** ghi giờ.

Điều kiện: Transport `IN_TRANSIT` (`409 INVALID_TRANSPORT_STATUS` nếu chưa/đã hết chuyến); người gọi là Driver được phân công (`403 FORBIDDEN`); `latitude`/`longitude` ngoài khoảng → `400 VALIDATION_ERROR`.

**Geofence (M3, M8):** khi điểm gửi lên nằm trong 500 m quanh `toLocation` của chặng đã đi (`actual_departure_at` có giá trị) và chặng đó **chưa có** `actual_arrival_at`: **chỉ khi ranh giới sau chặng miễn biên bản** (`handoverRequired = false`) BE ghi `actual_arrival_at = recordedAt` (không ghi đè giờ đã có) và ghi luôn `actual_departure_at` chặng kế bằng cùng giá trị, để chặng đó bắt đầu chạy geofence. Giờ này chỉ là **tạm**: Driver có thể ghi đè bằng [HO7](#ho7-driver-xác-nhận-đã-đến-điểm-cuối-chặng-miễn-biên-bản). Ranh giới **cần biên bản** (`handoverRequired = true`, gồm chặng cuối): **BE không ghi gì**, giờ chỉ do giờ ký biên bản (HO5, M6) quyết định. FE mở popup **một** lựa chọn khi `arrival != null`: `handoverRequired = false` → **Cập nhật giờ đến** (HO7); `handoverRequired = true` → **Tạo biên bản** (HO3). Không hiện cả hai.

### GP3. Driver từ chối quyền vị trí

UC-53 EXC-01. BE ghi `Notification` cho RC (bảng Thông báo), không lưu bảng nào; mỗi (Transport, Driver) chỉ gửi một lần trong 10 phút.

`POST /api/v1/transports/{transportId}/locations/permission-denied` — không có body. **`200 OK`** — `{ notified: true }`.

### 7.3. Luồng vị trí realtime (WebSocket)

Mỗi điểm GP2 hợp lệ được BE phát tới những người đang xem chuyến (LM, RC, TS và CUS của Booking) qua SignalR group theo `transportId`; payload:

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

Customer chỉ nhận chuyến của mình; DRV/ESC không nối được. Payload không có ghi chú nội bộ.

### 7.4. Quy ước phía FE (không phải API)

- **Tín hiệu GPS:** FE tính từ `recordedAt` của điểm mới nhất và giờ hiện tại: `LIVE` (< 15 giây, xanh), `DELAYED` (15–30 giây, vàng), `LOST` (> 30 giây hoặc chưa có điểm nào, xám). Chưa có điểm nào: `LOST` + "Chưa có tín hiệu". Đây là giá trị hiển thị, không phải enum API/DB.
- **Vệt đường (nét đứt xanh nhạt):** FE nối các điểm nhận được từ lúc mở Tab 4; **không lưu, không có API lịch sử** (BR-046). Khi mất tín hiệu rồi có lại, bắt đầu nét mới từ điểm đầu tiên nhận lại, không nối thẳng qua đoạn mất sóng (UC-53 ALT-01).
- **Khoảng cách còn lại và ETA (HUD):** FE tính từ vị trí xe hiện tại tới `nextStop` và đích bằng Geoapify routing; BE chỉ trả `etaAt` kế hoạch.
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

UC-62 bước 1–2. Chạy một transaction: kiểm R7, suy ra bên giao/nhận (R8), điền sẵn địa điểm theo ranh giới, sinh `handoverCode` và `sequenceNo` (R12), lưu với `status = IN_PROGRESS` (`startNow = true`) hoặc `PLANNED` (`startNow = false`). Chưa có hiệu ứng lên chuyến (chỉ HO5 mới có).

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

Lỗi riêng: `422 VEHICLE_STILL_ON_ANOTHER_TRIP` (khi loại biên bản là `PICKUP`, một xe của chuyến còn chặng chưa xong đã khởi hành ở chuyến khác), `422 INVALID_SEGMENT_PAIR`, `422 OUTSOURCED_SEGMENT`, `422 HANDOVER_TYPE_NOT_SUPPORTED`, **`422 HANDOVER_NOT_REQUIRED`** (ranh giới giữa mà hai chặng cùng Driver, M2), `409 HANDOVER_ALREADY_EXISTS` (FE mở bản ghi hiện có từ `value.handoverRecordId`), `409 INVALID_TRANSPORT_STATUS`, `403 FORBIDDEN`.

### HO4. Bắt đầu xử lý biên bản `PLANNED`

Screen §12 "Từ Handover Record List → nhấn vào bản ghi `PLANNED` để bắt đầu xử lý" (UC-62 bước 1: `PLANNED → IN_PROGRESS`). Không có body.

`POST /api/v1/handover-records/{handoverRecordId}/start`

**`200 OK`** — `value` là `HandoverRecord` với `status = IN_PROGRESS`. Chỉ `PLANNED`, nếu không `409 INVALID_HANDOVER_STATUS`. Người bấm: Driver/Escort được phân công vào chặng `from` hoặc `to` (hoặc LM, RC); TS không. Đây là bước Driver nhận biên bản mà LM/RC/TS đã lên lịch, rồi mới nhập kiểm đếm.

### HO5. Hoàn tất bàn giao (Complete Handover)

UC-62 bước 3–9. Chỉ khi biên bản `IN_PROGRESS` và thiết bị còn trong 500 m quanh điểm bàn giao (R9). Lưu nội dung kiểm đếm, hai chữ ký đã upload trước (presigned Cloudinary), đặt `status = COMPLETED`, `actual_handover_at = completed_at = now()` (**giờ ký, mốc chuyển trách nhiệm**, M6) và áp **hiệu ứng theo `handoverType`** (Mục 8.5), ghi đè giờ đi/giờ đến mà GPS hoặc Driver đã ghi, tất cả trong một transaction (R10, R13).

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
| `fromPartyName`, `fromContactName`, `fromContactPhone`, `toPartyName`, `toContactName`, `toContactPhone` | string | No | Hiệu chỉnh snapshot người đại diện thực tế (UC-62 bước 2)                          |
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

Lỗi riêng: `400 SIGNATURE_REQUIRED` (thiếu `senderSignature` hoặc `receiverSignature` — FE điều hướng tới vùng ký còn thiếu), `400 VALIDATION_ERROR` (thiếu ghi chú bắt buộc), `400 INVALID_IMAGE` (`publicId` không hợp lệ hoặc ảnh chữ ký không đúng chuẩn PNG ≤ 200 KB), `409 HANDOVER_MODIFIED`, `409 INVALID_HANDOVER_STATUS` (kể cả `PLANNED`: phải HO4 trước), **`422 NOT_IN_HANDOVER_RADIUS`** (thiết bị ngoài 500 m quanh điểm bàn giao), `422 INVALID_SEGMENT_PAIR` (kiểm lại R7–R8 vào lúc hoàn tất).

Với `DELIVERY`:
- `effects.hasDiscrepancy` (`boolean`): `true` nếu `discrepancyNote` có nội dung sau khi trim.
- `effects.releasedVehicles[]` (`{ vehicleId, vehicleCode, licensePlate, newStatus }`): xe `IN_USE` không còn chặng chưa xong chuyển sang `MAINTENANCE` nếu có `VehicleIncidentDetail.repair_required = true` thuộc `IncidentReport` `≠ CANCELLED` của chính Transport này, ngược lại `AVAILABLE` (xe đang `OUT_OF_SERVICE`/`INACTIVE`/`SUSPENDED` giữ nguyên); mảng rỗng nếu không có xe nội bộ.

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

### EP1. Tải biên bản e-POD (PDF)

UC-62 / tải chứng từ e-POD điện tử sau khi hoàn tất bàn giao. Quy ước file nhị phân tương tự xuất PDF ở Flow 3. Chỉ áp dụng cho biên bản `COMPLETED` (đã đủ hai chữ ký). Nội dung PDF gồm: mã biên bản/chuyến/đơn, hai bên giao nhận, địa điểm, thời điểm ký (`completed_at`, đóng dấu thời gian), danh sách ngựa của Booking, `horseConditionNote`, `documentHandoverNote`, `equipmentHandoverNote`, `discrepancyNote`, hai ảnh chữ ký. **Customer** chỉ nhận PDF với các field được phép xem như HO2 (R15) và chỉ tải được `PICKUP`/`DELIVERY` của Booking mình (mở loại khác hoặc của Booking khác → `404 HANDOVER_RECORD_NOT_FOUND`).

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

## 9. Báo cáo & xử lý sự cố (UC-55, UC-56, UC-57, UC-60)

### 9.0. Enum, State machine, Quy tắc & Ma trận quyền sự cố

Mọi enum dùng **đúng giá trị DB V9** (đã đối chiếu `racehorse_transport_physical_erd_final_v9.dbml`).

| Enum (DB)                                       | Giá trị                                                                                                                     | Ghi chú                                                                                                                                       |
| ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `incident_category`                             | `VEHICLE, HORSE_HEALTH, BOTH, ROUTE_CHANGE`                                                                                 | IN1 ghi `VEHICLE`/`BOTH`; IN2 ghi `HORSE_HEALTH`. `ROUTE_CHANGE` **không** có API tạo trong Flow 4 (chỉ đọc nếu DB đã có)                     |
| `incident_severity`                             | `LOW, MEDIUM, HIGH, CRITICAL`                                                                                               | IN1, IN2, IN3: cả 4                                                                                                             |
| `incident_status`                               | `REPORTED, PENDING, RESOLVED, CANCELLED`                                                                                    | `REPORTED`, `PENDING` = đang xử lý. Flow 4 ghi `REPORTED` (IN1/IN2), `PENDING`, `RESOLVED` (IN9, IN11), `CANCELLED` (IN10) |
| `vehicle_incident_type`                         | `BREAKDOWN, ACCIDENT, TIRE_DAMAGE, ENGINE_FAILURE, TEMPERATURE_CONTROL_FAILURE, EQUIPMENT_FAILURE, OTHER`                   |                                                                                                                                               |
| `horse_incident_type`                           | `INJURY, DEHYDRATION, RESPIRATORY_ISSUE, FEVER, STRESS, COLIC, FATIGUE, OTHER`                                              |                                                                                                                                               |
| `emergency_cost_category`                       | `VETERINARY, MEDICATION, VEHICLE_REPAIR, TOWING, REPLACEMENT_VEHICLE, EMERGENCY_STABLE, ROUTE_CHANGE, ACCOMMODATION, OTHER` |                                                                                                                                               |
| `emergency_cost_status`                         | `PENDING, APPROVED, REJECTED, CANCELLED`                                                                                    |                                                                                                                                               |
| `approval_decision`                             | `APPROVED, REJECTED`                                                                                                        | Cột `CostApprovalDecision.decision`                                                                                                           |
| `vehicle_status`                                | `AVAILABLE, ASSIGNED, IN_USE, MAINTENANCE, INACTIVE, SUSPENDED, OUT_OF_SERVICE`                                             | CO5 ghi `OUT_OF_SERVICE` khi LM duyệt `REPLACEMENT_VEHICLE`                                                                                                                 |
| `horse_health_log_type` / `horse_health_status` | `INCIDENT_FOLLOWUP` / `AT_RISK`, `CRITICAL`                                                                                 | IN2/IN3 ghi `HorseHealthLog`                                                                                                        |
| `transport_status`                              | `CREATED, PLANNING, READY, IN_TRANSIT, COMPLETED, CANCELLED`                                                                | Flow 4 **đọc**: ghi sự cố/chi phí khi `IN_TRANSIT`; đóng sự cố khi `IN_TRANSIT` hoặc `COMPLETED`                                              |
| `route_type` / `route_plan_status`              | `PRIMARY, BACKUP, RETURN` / (xem Flow 3)                                                                                    | RT1 đọc; kích hoạt do Flow 3                                                                                                                  |
| `employee_role`                                 | (gồm) `LOGISTICS_MANAGER, FLEET_ROUTE_COORDINATOR, TRANSPORT_SPECIALIST, DRIVER, ESCORT`                                    |                                                                                                                                               |
| `notification_type`                             | (gồm) `INCIDENT, HORSE_HEALTH, EMERGENCY_COST, ROUTE`                                                                       |                                                                                                                                               |
| `notification_priority`                         | `LOW, NORMAL, HIGH, URGENT`                                                                                                 | Flow 4 dùng `NORMAL`, `HIGH`, `URGENT`                                                                                                        |

> **Không phải enum DB (khái niệm của API):** `availableActions` (R15); `hold.status` = `ACTIVE`, `EXPIRED`; `checks[].code` (RT1); `suggestedAction` (RT2) = `HOLD`, `RETURN`.

#### 9.0.2. State machine

```text
Sự cố (IncidentReport)
                    tự động               IN9 resolve
 IN1 / IN2 ──► REPORTED ─────────────────► PENDING ─────────────► RESOLVED   (bất biến)
                  │                           │
                  └───────────────────────────┴── IN9 cũng được gọi từ REPORTED
 IN11 self-resolve (DRV/ESC, chỉ từ REPORTED, chưa có chi phí): REPORTED ──► RESOLVED   (bất biến)
 IN12 raise-severity: không đổi status, đổi mức độ nghiêm trọng (nâng: LM, RC, DRV, ESC; hạ: chỉ LM)
 IN10 cancel (báo nhầm: LM khi REPORTED/PENDING; DRV/ESC khi REPORTED và chưa có chi phí): REPORTED / PENDING ──► CANCELLED (bất biến)

Yêu cầu chi phí (EmergencyCostRequest)
                 CO5 APPROVE ──► APPROVED   (có CostApprovalDecision, approved_amount > 0)
 CO1 ──► PENDING ─ CO5 REJECT ───► REJECTED   (có CostApprovalDecision, approved_amount = 0)
                 CO4 ───────────► CANCELLED  (người đề xuất, không có decision)
```

`RESOLVED`, `CANCELLED` (sự cố) và `APPROVED`, `REJECTED`, `CANCELLED` (yêu cầu chi phí) là trạng thái cuối. Một sự cố có **nhiều** yêu cầu chi phí (N-1); mỗi yêu cầu có **tối đa một** `CostApprovalDecision` (1-1, `emergency_cost_request_id` `unique`).

#### 9.0.3. Quy tắc

| #   | Quy tắc                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| R1  | **Phân quyền (ma trận ở Mục 2.4).** Server luôn kiểm tra role và phạm vi, không chỉ ẩn nút ở FE. `LM` xem/ghi mọi sự cố. `RC`, `TS` xem mọi sự cố (Flow 4 R1: "LM, RC, TS xem mọi Transport"); `RC` chỉ **ghi** trên Transport mình được phân công Transport Plan. `DRV`, `ESC` chỉ Transport được phân công; ngoài ra xem được sự cố do chính mình báo. `CUS` chỉ gọi được **IN8** (ẩn chi phí / nút / SĐT) cho sự cố `HIGH` / `CRITICAL` của Booking mình; mọi API khác `403`. Người ngoài phạm vi: DRV/ESC `403`; sự cố ngoài phạm vi đọc: `404 INCIDENT_NOT_FOUND`.                                                                                                                                                                                                                                                                                                                                                                                                            |
| R2  | **Điều kiện Transport:** tạo sự cố (IN1, IN2) và yêu cầu chi phí (CO1) chỉ khi `Transport.status = IN_TRANSIT` (UC-55/56/59 Precondition), nếu không `409 INVALID_TRANSPORT_STATUS`. Bổ sung sự cố (IN3, IN4, IN5), quyết định chi phí (CO5), hủy yêu cầu (CO4), đóng sự cố (IN9) và hủy sự cố (IN10) **không** đòi `IN_TRANSIT` (vì có thể sau khi `COMPLETED`), chỉ đòi trạng thái sự cố/yêu cầu hợp lệ.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| R3  | **Trạng thái sự cố:** mọi API ghi trên sự cố `RESOLVED`/`CANCELLED` (trừ đọc) → `422 INVALID_INCIDENT_STATUS`. Tạo yêu cầu chi phí chỉ khi sự cố `REPORTED`/`PENDING` (UC-59 EXC-01).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| R4  | **Sự cố xe (IN1):** `vehicleId` phải là xe của **chặng hiện tại** (`IN_TRANSIT`: có `actual_departure_at`, chưa có `actual_arrival_at`; mục C8 ở đầu file) hoặc một chặng đã/đang gán cho Transport (`RoutePlanRouteVehicle`), nếu không `422 VEHICLE_NOT_IN_TRANSPORT`. **Sửa 27/10: IN1 không đổi `Vehicle.status`** (`effects.vehicleStatusChanged` luôn `false`, `vehicle.status` trong response giữ trạng thái hiện có, thường `IN_USE`). Xe chỉ sang `OUT_OF_SERVICE` ở CO5, khi LM `APPROVE` chi phí `REPLACEMENT_VEHICLE` của sự cố báo `vehicleOperable = false` **và** `replacementVehicleRequired = true` (cùng transaction, khóa dòng xe); từ chối, xe còn chạy được, hoặc chi phí loại khác thì xe giữ nguyên. Xe **không** tự trở lại `AVAILABLE` khi sự cố đóng; RC dùng API trạng thái xe của Flow 3 (VH, UC-46). `category = BOTH` → `severity` ép `CRITICAL` (E6). `incidentType = TEMPERATURE_CONTROL_FAILURE` luôn `URGENT` về thông báo. `description` ≥ 10 ký tự (UC-55 EXC-02).                                                                                                                                                                                                                                                                                                                       |
| R5  | **Sự cố ngựa (IN2, IN3):** mỗi `horses[].horseId` phải thuộc `BookingHorse` của Booking (`422 HORSE_NOT_IN_TRANSPORT`) và không trùng nhau trong cùng request. `conditionDescription` ≥ 10 ký tự. Ảnh **không bắt buộc**, ≤ 5. Sinh hiệu: chặn ngoài khoảng (`422 VITAL_SIGNS_OUT_OF_RANGE`); trong khoảng chặn nhưng ngoài ngưỡng bình thường BR-050 (thân nhiệt `37.5–38.5`, nhịp tim `28–44`, nhịp thở `8–16`) → vẫn lưu, trả `vitalWarnings[]`. `severity` nhận cả 4 mức. `isolationRequired` (screen §4) chưa có cột: . `horseTransportable` tri-state: `true`, `false`, `null` (cần theo dõi thêm). Mỗi detail tạo một `HorseHealthLog`. Thông báo sự cố ngựa luôn `URGENT` (BR-051, R7).                                                                                                                                                                                                                     |
| R6  | **Bất biến hồ sơ y tế (BR-051):** không có API xóa. IN5 không sửa sinh hiệu, `symptoms`, `conditionDescription`, `incidentType`, `firstAidProvided`, `veterinarianRequired`: gửi các field này → `422 IMMUTABLE_MEDICAL_RECORD`. `outcomeNote`, `medicationGiven`, `veterinarianInstruction` **chỉ nối thêm**. `veterinarianContactedAt` chỉ đặt được khi đang `null`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| R7  | **Mức ưu tiên thông báo:** IN1 → `URGENT` nếu `severity ∈ {HIGH, CRITICAL}` hoặc `incidentType = TEMPERATURE_CONTROL_FAILURE` hoặc `category = BOTH`, ngược lại `HIGH`; IN2/IN3 → `URGENT`; CO1 → `HIGH`; RT2 → `URGENT`. `URGENT` đồng thời ghi `OutboxMessage` email cho LM (UC-57 ALT-03). Người nhận nội bộ theo bảng Thông báo.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| R8  | **Atomic:** mỗi API ghi lưu `IncidentReport` + detail + `HorseHealthLog` + `Vehicle.status` + `EmergencyCostRequest`/`CostApprovalDecision` + `Notification`/`AccountNotification`/`OutboxMessage` bằng **một** `SaveChanges`/transaction; lỗi thì rollback toàn bộ. Tệp ảnh lưu trước, lỗi ghi DB thì xóa tệp mồ côi (như Flow 4 R14). `FlushAsync` đẩy SignalR chỉ chạy sau commit.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| R9  | **Vị trí sự cố:** `locationId` hoặc (`latitude` + `longitude`) bắt buộc một trong hai; thiếu cả hai → `400 VALIDATION_ERROR`. `locationId` không tồn tại/xóa mềm → `404 LOCATION_NOT_FOUND`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| R10 | **Yêu cầu chi phí (CO1):** người tạo `DRV`/`ESC` (được phân công) hoặc `RC` (được phân công). `requestedAmount` số nguyên VND `> 0`; `description`, `justification` ≥ 10 ký tự. Một sự cố nhiều yêu cầu (N-1) và **không** giới hạn số lần/loại (UC-59 ALT-01). Mọi yêu cầu vào `PENDING`, chờ LM.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| R11 | **Quyết định chi phí (CO5):** chỉ `LM`. `APPROVE`: `approvedAmount` số nguyên `> 0` và `≤ requestedAmount` (mặc định = `requestedAmount` nếu không gửi); nhỏ hơn thì bắt buộc `decisionReason` ≥ 10 ký tự (UC-61 ALT-02). `REJECT`: `decisionReason` ≥ 10 ký tự, `approvedAmount = 0`. Request đã `APPROVED`/`REJECTED`/`CANCELLED` hoặc đã có `CostApprovalDecision` → `409 EMERGENCY_COST_ALREADY_DECIDED` (kèm `decidedBy`, `decidedAt`). Sự cố đã `RESOLVED`/`CANCELLED` → `422 INVALID_INCIDENT_STATUS`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| R12 | **Hủy yêu cầu (CO4):** chỉ người đề xuất và chỉ khi `PENDING`; `cancellationReason` ≥ 10 ký tự. Khác `PENDING` → `409 INVALID_EMERGENCY_COST_STATUS`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| R13 | **Đóng sự cố (IN9):** chỉ `LM`; DRV / ESC tự xử lý xong dùng IN11 (R19). Sự cố `REPORTED`/`PENDING`. Còn ≥ 1 yêu cầu `PENDING` → `422 UNRESOLVED_EMERGENCY_COSTS` (kèm `value.pendingRequests[]`). `resolutionSummary` ≥ **20** ký tự; `emergencySettlementConfirmed` phải `true`. Transport `IN_TRANSIT` hoặc `COMPLETED`. Cùng transaction: `status = RESOLVED`, `emergency_settlement_required = false`, `resolution_summary`, `resolved_at = now()`. Sự cố không có yêu cầu chi phí vẫn đóng được (UC-60 ALT-01). |
| R14 | **Chuyển lộ trình khẩn cấp (UC-58):** **tuyệt đối không vẽ tuyến thủ công dọc đường**; mọi phương án là RoutePlan chuẩn hóa (`PRIMARY`/`BACKUP`/`RETURN`) của Flow 3. **Chỉ `LM` kích hoạt** (EC2/EC3); `RC`, `DRV` gọi kích hoạt → `403 FORBIDDEN` (UC-58 AC-003). Flow 4 không tạo, không kích hoạt RoutePlan; RT1 chỉ đọc, RT2 chỉ thông báo, RT3 chỉ ghi quyết định chờ. `RETURN`: hồ sơ `MAIN` không bao giờ về `DRAFT`, BE tạo `EXTRA` (BR-048, Flow 3 EC2).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| R15 | **`availableActions` (IN8) theo người gọi:** `ADD_HORSE_DETAIL` (IN3) — `ESC` được phân công, `category ∈ {HORSE_HEALTH, BOTH}`, sự cố hoạt động; `SUPPLEMENT_VEHICLE` (IN4) — `DRV`/`ESC` người báo, `RC`, `LM`, `category ∈ {VEHICLE, BOTH}`; `FOLLOW_UP_HORSE` (IN5) — `ESC` được phân công, `DRV` người báo, `RC`, `LM`, có horse detail; `REQUEST_COST` (CO1) — `DRV`/`ESC`/`RC` và `Transport = IN_TRANSIT`; `PROPOSE_REROUTE` (EC1) và `ESCALATE_REROUTE` (RT2) — `RC` và `Transport = IN_TRANSIT`; `HOLD_ROUTE` (RT3), `DECIDE_COST` (CO5, khi còn `PENDING`) — `LM`; `RESOLVE` (IN9) — `LM` và `canResolve`; `SELF_RESOLVE` (IN11) — `DRV`/`ESC` được phân công, sự cố `REPORTED`, không có chi phí `PENDING`/`APPROVED`, `Transport = IN_TRANSIT`; `RAISE_SEVERITY` (IN12) — `LM`, `RC`, `DRV`, `ESC` (được phân công), sự cố hoạt động, `severity` chưa là `CRITICAL`; `LOWER_SEVERITY` — chỉ `LM`, sự cố hoạt động, `severity` chưa là `LOW`; `CANCEL_INCIDENT` (IN10) — `LM`, sự cố hoạt động; **và** `DRV`/`ESC` được phân công khi sự cố còn `REPORTED` và không có chi phí `PENDING`/`APPROVED`. Khác thì không có phần tử đó. `CUS` không nhận `availableActions`. |
| R16 | **Tạm dừng chờ (RT3):** chỉ `LM`; `Transport = IN_TRANSIT`; sự cố hoạt động; `holdMinutes` ∈ [15, 240]. Đã có hold `ACTIVE` → `409 HOLD_ALREADY_ACTIVE`. Hold **không** đổi trạng thái Transport (DB không có trạng thái tạm dừng, như Flow 3 mục 12). Hold hết hạn là sự kiện thông báo, không tự đổi dữ liệu; LM/RC quyết định bước tiếp (BACKUP hoặc RETURN).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| R19 | **Crew tự xử lý xong.** (Đánh số tiếp R19 vì R18 là quy tắc nước của Flow 3.) Chỉ `DRV` / `ESC` được phân công Transport. Sự cố phải `REPORTED` (khác → `422 INVALID_INCIDENT_STATUS`, hướng dẫn nhờ LM đóng bằng IN9); không có yêu cầu chi phí nào `PENDING` hoặc `APPROVED` (→ `422 HAS_OPEN_EMERGENCY_COSTS`); `Transport` `IN_TRANSIT` (→ `409 INVALID_TRANSPORT_STATUS`); `resolutionSummary` ≥ 20 ký tự. Cùng transaction: `status = RESOLVED`, `resolved_at = now()`, `resolution_summary`, `emergency_settlement_required = false`, **`severity` giữ nguyên**. Không hoàn tác `Vehicle.status`, `HorseHealthLog`.                                                                                                                                                                                                                                                                                                                                                             |
| R20 | **Mức độ.** Thứ tự `LOW < MEDIUM < HIGH < CRITICAL`. LM, RC, Driver, Escort được gán **nâng**; chỉ **LM được hạ** (người khác hạ → `403 SEVERITY_LOWER_MANAGER_ONLY`); bằng → `422 SEVERITY_UNCHANGED`. Chỉ khi sự cố `REPORTED` / `PENDING` (R3). `category = BOTH` đã `CRITICAL`. `reason` ≥ 10 ký tự, nối vào `description` cùng người và giờ. Hạ mức chỉ báo trong app cho nhân sự nội bộ (không email, không báo Customer vì không có gì để thu hồi); nâng lên `HIGH`/`CRITICAL` báo như R21. IN9, IN10, IN11 không đổi `severity`.
| R21 | **Thông báo Customer theo mức độ.** Khi `severity` của sự cố, **tại thời điểm xảy ra sự kiện**, là `HIGH` hoặc `CRITICAL`, mỗi sự kiện sau ghi **một** thông báo cho Customer chủ Booking của Transport (`Type = INCIDENT`, không email): tạo sự cố (IN1, IN2; `Priority = HIGH`); mỗi lần IN12 nâng lên `HIGH` hoặc `CRITICAL`, **kể cả `HIGH` → `CRITICAL`** (`HIGH`); sự cố `RESOLVED` qua IN9, IN11 hoặc `CANCELLED` qua IN10 (`NORMAL`). `LOW` / `MEDIUM`: không ghi gì. Mức chỉ tăng (R20) nên đã từ `HIGH` thì nhận đến hết sự cố; **không cần kiểm "đã báo chưa"**. Nội dung không chứa loại sự cố, ngựa, xe, chi phí, nhân sự, vị trí; thông báo nội bộ khác (chi phí, lộ trình, hold, IN4, IN5) không gửi Customer. Customer chỉ đọc qua IN8 bản rút gọn.                                                                                                                                                                                                            |
| R17 | **Hủy sự cố:** `LM` (sự cố `REPORTED`/`PENDING`) **hoặc Driver/Escort được gán vào chuyến** (chỉ khi sự cố còn `REPORTED` và không có chi phí `PENDING`/`APPROVED`, nếu không `422 INVALID_INCIDENT_STATUS` hoặc `422 HAS_OPEN_EMERGENCY_COSTS`); `cancellationReason` ≥ 10 ký tự. LM: còn yêu cầu chi phí `APPROVED` → `422 HAS_APPROVED_EMERGENCY_COST`; các yêu cầu `PENDING` tự `CANCELLED`. Crew hủy thì báo LM, RC, TS trong app. Vì xe chỉ bị khóa khi LM duyệt chi phí `REPLACEMENT_VEHICLE`, một sự cố hủy được thì chưa từng khóa xe. Không hoàn tác `HorseHealthLog` đã ghi (bất biến, BR-051). Ghi `cancelled_at`, `cancellation_reason`; **không** đổi `emergency_settlement_required`.

#### 9.0.4. Ma trận quyền

| API                              | LM          | RC                  | TS       | DRV                          | ESC                          | CUS                                                               |
| -------------------------------- | ----------- | ------------------- | -------- | ---------------------------- | ---------------------------- | ----------------------------------------------------------------- |
| IN1 Báo sự cố xe                 | —           | —                   | —        | ✅ (được phân công)          | ✅ (được phân công)          | —                                                                 |
| IN2 Báo sự cố y tế ngựa          | —           | —                   | —        | ✅ (được phân công)          | ✅ (được phân công)          | —                                                                 |
| IN3 Thêm chi tiết ngựa vào sự cố | —           | —                   | —        | —                            | ✅ (được phân công)          | —                                                                 |
| IN4 Bổ sung thông tin xe         | ✅          | ✅ (được phân công) | —        | ✅ (người báo)               | ✅ (người báo)               | —                                                                 |
| IN5 Cập nhật kết quả thú y       | ✅          | ✅ (được phân công) | —        | ✅ (người báo)               | ✅ (được phân công)          | —                                                                 |
| IN6 Số điện thoại khẩn cấp       | ✅          | ✅                  | —        | ✅ (được phân công)          | ✅ (được phân công)          | —                                                                 |
| IN7 Danh sách sự cố              | ✅          | ✅                  | ✅       | ✅ (của mình/được phân công) | ✅ (của mình/được phân công) | —                                                                 |
| IN8 Chi tiết sự cố               | ✅          | ✅                  | ✅       | ✅ (của mình/được phân công) | ✅ (của mình/được phân công) | ✅ (chủ Booking, chỉ `HIGH` / `CRITICAL`, ẩn chi phí / nút / SĐT) |
| IN9 Đóng sự cố                   | ✅          | —                   | —        | —                            | —                            | —                                                                 |
| IN10 Hủy sự cố                   | ✅          | —                   | —        | —                            | —                            | —                                                                 |
| IN11 Crew tự xử lý xong          | —           | —                   | —        | ✅ (được phân công)          | ✅ (được phân công)          | —                                                                 |
| IN12 Tăng mức độ nghiêm trọng    | ✅          | ✅ (được phân công) | —        | ✅ (được phân công)          | ✅ (được phân công)          | —                                                                 |

\* Tới khi xong, "của mình" = request của sự cố mà họ đã báo hoặc được phân công.

---


### 9.1. Báo cáo sự cố (UC-55, UC-56)

| #    | API                                   | Method & Endpoint                                                                 | Role                                           |
| ---- | ------------------------------------- | --------------------------------------------------------------------------------- | ---------------------------------------------- |
| IN1  | Báo cáo sự cố xe / giao thông         | `POST /incidents/vehicle`                                                         | DRV, ESC                                       |
| IN2  | Báo cáo sự cố sức khỏe ngựa khẩn cấp  | `POST /incidents/horse-health`                                                    | ESC, DRV                                       |
| IN3  | Thêm chi tiết ngựa vào sự cố đã có    | `POST /incidents/{incidentReportId}/horse-details`                                | ESC                                            |
| IN4  | Bổ sung thông tin / ảnh sự cố xe      | `PATCH /incidents/{incidentReportId}/vehicle-detail`                              | LM, RC, DRV / ESC (người báo)                  |
| IN5  | Cập nhật kết quả khám thú y           | `PATCH /incidents/{incidentReportId}/horse-details/{horseHealthIncidentDetailId}` | LM, RC, ESC (được phân công) / DRV (người báo) |
| IN6  | Số điện thoại khẩn cấp của chuyến     | `GET /transports/{transportId}/emergency-contacts`                                | LM, RC, DRV, ESC                               |
| IN12 | Đổi mức độ nghiêm trọng (nâng: LM, RC, DRV, ESC; hạ: chỉ LM) | `POST /incidents/{incidentReportId}/raise-severity`                               | LM, RC, DRV, ESC                               |

**Lỗi dùng chung (IN1–IN5):**

| HTTP | errorCode                    | Message                                                                                                                                     | Dùng ở        |
| ---- | ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------- |
| 404  | `TRANSPORT_NOT_FOUND`        | Transport not found                                                                                                                         | IN1, IN2      |
| 404  | `INCIDENT_NOT_FOUND`         | Incident not found                                                                                                                          | IN3–IN5       |
| 404  | `LOCATION_NOT_FOUND`         | Location not found                                                                                                                          | IN1, IN2      |
| 403  | `FORBIDDEN`                  | Only the assigned driver / escort can report incidents for this transport (IN4, IN5: the coordinator and logistics manager can also update) | IN1–IN5       |
| 409  | `INVALID_TRANSPORT_STATUS`   | Incidents can only be reported while the transport is IN_TRANSIT                                                                            | IN1, IN2      |
| 422  | `INVALID_INCIDENT_STATUS`    | The incident is already resolved or cancelled                                                                                               | IN3–IN5       |
| 422  | `INCIDENT_CATEGORY_MISMATCH` | This incident does not accept this kind of detail                                                                                           | IN3, IN4, IN5 |
| 409  | `INCIDENT_MODIFIED`          | The incident was just modified. Please reload the page                                                                                      | IN4, IN5      |
| 400  | `INVALID_IMAGE`              | Only JPG, JPEG, PNG images up to 10MB are accepted. Please try again.                                                                        | IN1–IN4       |

#### IN1. Báo cáo sự cố xe / giao thông

UC-55 Main Flow bước 2–7, ALT-01. FE đã có `transportId`, `currentSegment.vehicles` từ Flow 4 OT2/OT3 nên không gọi API riêng để điền sẵn (UC-55 bước 2: các trường chỉ đọc). Một transaction (R8): sinh `incidentCode`, tạo `IncidentReport` (`status = REPORTED`, `employee_id` = người gọi, `reported_at = now()`) + `VehicleIncidentDetail`, cập nhật `Vehicle.status` nếu R4, ghi `Notification` + email nếu `URGENT` (R7).

`POST /api/v1/incidents/vehicle` · `Content-Type: application/json`

| Field                                                            | Type     | Bắt buộc      | Mô tả                                                                                                                            |
| ---------------------------------------------------------------- | -------- | ------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| `transportId`                                                    | uuid     | Yes           | Phải `IN_TRANSIT` (R2)                                                                                                           |
| `category`                                                       | string   | No            | `VEHICLE` (mặc định) hoặc `BOTH` (xe ảnh hưởng tới ngựa, ALT-01); giá trị khác → `400`                                           |
| `vehicleId`                                                      | uuid     | Yes           | R4                                                                                                                               |
| `incidentType`                                                   | string   | Yes           | `vehicle_incident_type`                                                                                                          |
| `severity`                                                       | string   | Yes           | `incident_severity`; `BOTH` bị ép `CRITICAL` (E6). **`HIGH` / `CRITICAL` báo cả Customer** (R21): chọn theo danh mục của |
| `vehicleOperable`                                                | boolean  | Yes           | `true` = xe còn tự chạy chậm được                                                                                                |
| `repairRequired`, `towingRequired`, `replacementVehicleRequired` | boolean  | No            | Mặc định `false`                                                                                                                 |
| `title`                                                          | string   | Yes           | ≤ 200 ký tự                                                                                                                      |
| `description`                                                    | string   | Yes           | ≥ 10 ký tự sau trim                                                                                                              |
| `immediateAction`                                                | string   | No            | Biện pháp an toàn đã làm                                                                                                         |
| `vehicleCondition`, `damageDescription`                          | string   | No            | ≤ 2000 ký tự                                                                                                                     |
| `estimatedRepairCost`                                            | integer  | No            | VND `≥ 0`                                                                                                                        |
| `estimatedRepairHours`                                           | number   | No            | Screen §3 (decimal 4,1), `0–999.9`. ⏳ ghép vào `repairNote`                                                            |
| `driverSafetyStatus`                                             | string   | No            | Screen §3, ≤ 500 ký tự: tình trạng sức khỏe lái xe và phụ xe. ⏳ ghép vào `vehicleCondition`                            |
| `cargoConditionNote`                                             | string   | No            | Screen §3, ≤ 500 ký tự: an toàn khoang chở ngựa. ⏳ ghép vào `vehicleCondition`                                         |
| `emergencySettlementRequired`                                    | boolean  | No            | Mặc định `false` (cần giải ngân ngay)                                                                                            |
| `occurredAt`                                                     | string   | No            | Mặc định `now()`; không ở tương lai quá 5 phút; FE gửi thời điểm bấm gửi lần đầu để chống trùng                        |
| `locationId`                                                     | uuid     | Một trong hai | R9                                                                                                                               |
| `latitude`, `longitude`                                          | number   | Một trong hai | WGS84, 4 chữ số thập phân; . Screen §3 `location_snapshot` = GPS tự lấy                                                   |
| `locationDescription`                                            | string   | No            | ≤ 500 ký tự, cột mốc đường bộ / vị trí dừng xe (vào `address` nếu BE phải tạo `Location`)                                        |
| `country`                                                        | string   | No            | Chỉ dùng khi BE phải tạo `Location`                                                                                    |
| `photoFiles`                                                     | object[] | No            | Ảnh hiện trường: mảng `{ "publicId": "…" }` (upload presigned trước), **≤ 5 ảnh**. ⏳ chưa lưu                 |

Ví dụ:

```json
{
  "transportId": "uuid",
  "category": "VEHICLE",
  "vehicleId": "uuid",
  "incidentType": "ENGINE_FAILURE",
  "severity": "HIGH",
  "vehicleOperable": false,
  "repairRequired": true,
  "towingRequired": true,
  "replacementVehicleRequired": true,
  "title": "Engine failure on motorway A1",
  "description": "Engine overheated and stopped completely. Truck is on the hard shoulder, horses are calm.",
  "immediateAction": "Hazard lights on, warning triangle placed, rear ventilation opened manually.",
  "estimatedRepairCost": 15000000,
  "estimatedRepairHours": 6.5,
  "driverSafetyStatus": "Driver and co-driver are fine, no injuries.",
  "cargoConditionNote": "Horses are calm, ventilation opened, temperature stable.",
  "emergencySettlementRequired": true,
  "occurredAt": "2026-10-18T06:40:00Z",
  "latitude": 50.6292,
  "longitude": 3.0573,
  "locationDescription": "A1 motorway, km 214, near Lille"
}
```

**`201 Created`** — `value` là [`Incident`](#32-incident-chi-tiết--in8-trả-về-của-in1-in2-in3-in4-in5-in9) cộng `effects` và `safety`:

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Vehicle incident INC-20261018-0042 reported successfully",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "IN_TRANSIT",
      "bookingCode": "REQ-20261001-0005"
    },
    "category": "VEHICLE",
    "severity": "HIGH",
    "status": "REPORTED",
    "title": "Engine failure on motorway A1",
    "occurredAt": "2026-10-18T06:40:00Z",
    "reportedAt": "2026-10-18T06:42:10Z",
    "location": {
      "locationId": "uuid",
      "locationName": "Lille Rest Stop",
      "locationType": "REST_STOP",
      "city": "Lille",
      "country": "FR",
      "latitude": 50.6292,
      "longitude": 3.0573
    },
    "reportedBy": {
      "employeeId": "uuid",
      "employeeCode": "EMP-2026-081",
      "fullName": "Tran Van Nam",
      "role": "DRIVER",
      "phone": "<PHONE_6>"
    },
    "vehicleDetail": {
      "vehicleIncidentDetailId": "uuid",
      "vehicle": {
        "vehicleId": "uuid",
        "vehicleCode": "VH-0003",
        "licensePlate": "AB-123-CD",
        "vehicleName": "Horse truck 5T",
        "status": "IN_USE"
      },
      "incidentType": "ENGINE_FAILURE",
      "vehicleCondition": "An toàn tài xế/phụ xe: Driver and co-driver are fine, no injuries.\nKhoang chở ngựa: Horses are calm, ventilation opened, temperature stable.",
      "vehicleOperable": false,
      "repairRequired": true,
      "towingRequired": true,
      "replacementVehicleRequired": true,
      "estimatedRepairCost": 15000000,
      "estimatedRepairHours": null,
      "driverSafetyStatus": null,
      "cargoConditionNote": null,
      "repairNote": "Ước tính sửa chữa: 6.5 giờ",
      "updatedAt": "2026-10-18T06:42:10Z"
    },
    "horseDetails": [],
    "photos": [],
    "photoCount": 0,
    "costRequests": [],
    "costSummary": {
      "requestedTotal": 0,
      "approvedTotal": 0,
      "pendingCount": 0,
      "currency": "VND"
    },
    "emergencySettlementRequired": true,
    "updatedAt": "2026-10-18T06:42:10Z",
    "effects": {
      "vehicleStatusChanged": false,
      "notifiedPriority": "URGENT",
      "emailQueued": true,
      "canAddHorseDetails": false
    },
    "safety": {
      "message": "Báo cáo sự cố đã được gửi khẩn cấp về Trung tâm Điều hành. Quản lý Logistics và Điều phối viên đang xử lý.",
      "emergencyContacts": [
        {
          "employeeId": "uuid",
          "fullName": "Pham Quang Minh",
          "role": "LOGISTICS_MANAGER",
          "phone": "<PHONE_9>"
        }
      ]
    }
  }
}
```

- `effects.canAddHorseDetails = true` khi `category = BOTH`: FE nhắc Driver phối hợp Escort; Escort nhận thông báo và mở IN3 (UC-55 ALT-01).
- `safety` luôn có (UC-55 bước 7); `emergencyContacts` giống IN6.
- Gửi lại cùng sự cố trả `200 OK` với bản cũ, `effects` đều `false`.

Lỗi riêng: `422 VEHICLE_NOT_IN_TRANSPORT` ("The vehicle is not assigned to this transport").

#### IN2. Báo cáo sự cố sức khỏe ngựa khẩn cấp

UC-56 Main Flow bước 3–7, ALT-01. Một request tạo **một** `IncidentReport` (`category = HORSE_HEALTH`) và **một `HorseHealthIncidentDetail` cho mỗi ngựa** trong `horses[]` (quan hệ 1-N, ALT-01), cộng một `HorseHealthLog` mỗi ngựa. Danh sách ngựa của chuyến lấy từ Flow 4 HH1.

`POST /api/v1/incidents/horse-health` · `Content-Type: application/json`

| Field                                                                       | Type     | Bắt buộc | Mô tả                                                                                                                                  |
| --------------------------------------------------------------------------- | -------- | -------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `transportId`                                                               | uuid     | Yes      | Phải `IN_TRANSIT`                                                                                                                      |
| `severity`                                                                  | string   | Yes      | `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`. FE gợi ý `CRITICAL` khi sốt cao hoặc Colic cấp (screen §4)                          |
| `title`                                                                     | string   | No       | ≤ 200 ký tự. Screen §4 coi là bắt buộc nên FE luôn gửi. Bỏ trống thì BE sinh `[SỰ CỐ Y TẾ] Ngựa {tên} - {incidentType}` (UC-56 bước 6) |
| `immediateAction`                                                           | string   | No       | Bỏ trống thì lấy `firstAidProvided` của ngựa đầu tiên                                                                                  |
| `emergencySettlementRequired`                                               | boolean  | No       | Mặc định `false`                                                                                                                       |
| `occurredAt`                                                                | string   | No       | Như IN1                                                                                                                      |
| `locationId` / `latitude` + `longitude` / `locationDescription` / `country` |          |          | Như IN1                                                                                                                  |
| `horses[i].horseId`                                                         | uuid     | Yes      | `i` = 0…n−1, tối thiểu 1 phần tử                                                                                                       |
| `horses[i].incidentType`                                                    | string   | Yes      | `horse_incident_type`                                                                                                                  |
| `horses[i].conditionDescription`                                            | string   | Yes      | ≥ 10 ký tự sau trim (hiện trạng, triệu chứng)                                                                                          |
| `horses[i].symptoms`                                                        | string   | No       | ≤ 2000 ký tự                                                                                                                           |
| `horses[i].bodyTemperatureCelsius`                                          | number   | No       | 1 chữ số thập phân, `35.0–43.0`                                                                                              |
| `horses[i].heartRateBpm`, `horses[i].respiratoryRateBpm`                    | integer  | No       | `10–200`, `2–100`                                                                                                                      |
| `horses[i].firstAidProvided`                                                | string   | No       | ≤ 2000 ký tự                                                                                                                           |
| `horses[i].veterinarianRequired`                                            | boolean  | No       | Mặc định `false` (screen §4 coi là bắt buộc nên FE luôn gửi)                                                                           |
| `horses[i].isolationRequired`                                               | boolean  | No       | Screen §4: cần cách ly sang khoang riêng. Mặc định `false`. ⏳ ghép vào cuối `conditionDescription`                           |
| `horses[i].veterinarianContactedAt`, `horses[i].veterinarianInstruction`    | string   | No       | Chỉ khi đã gọi thú y từ xa                                                                                                             |
| `horses[i].medicationGiven`                                                 | string   | No       |                                                                                                                                        |
| `horses[i].horseTransportable`                                              | boolean  | No       | Bỏ trống = `null` (cần theo dõi thêm)                                                                                                  |
| `photoFiles`                                                                | object[] | No       | Ảnh vết thương / biểu hiện bất thường: mảng `{ "publicId": "…" }`, **≤ 5 ảnh**, không bắt buộc. ⏳ chưa lưu          |

```json
{
  "transportId": "uuid",
  "severity": "CRITICAL",
  "immediateAction": "Walked the horse, cold water on the legs, electrolytes given.",
  "emergencySettlementRequired": true,
  "occurredAt": "2026-10-18T07:05:00Z",
  "latitude": 50.9513,
  "longitude": 1.8587,
  "locationDescription": "Calais BCP waiting area",
  "horses": [
    {
      "horseId": "uuid",
      "incidentType": "COLIC",
      "conditionDescription": "Pawing the floor, looking at the belly, sweating, tries to lie down.",
      "symptoms": "Sweating, rolling, no gut sounds on the left side.",
      "bodyTemperatureCelsius": 39.8,
      "heartRateBpm": 68,
      "respiratoryRateBpm": 32,
      "firstAidProvided": "Walked the horse, no feed, cold compress.",
      "veterinarianRequired": true,
      "isolationRequired": true,
      "veterinarianContactedAt": "2026-10-18T07:10:00Z",
      "veterinarianInstruction": "Keep walking, do not allow to roll, monitor heart rate every 10 minutes.",
      "horseTransportable": false
    }
  ]
}
```

**`201 Created`** — `value` là `Incident` (mục 3.2) cộng `effects` và `safety`:

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Horse health incident INC-20261018-0043 reported successfully",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0043",
    "category": "HORSE_HEALTH",
    "severity": "CRITICAL",
    "status": "REPORTED",
    "title": "[SỰ CỐ Y TẾ] Ngựa Pegasus King - COLIC",
    "horseDetails": [
      {
        "horseHealthIncidentDetailId": "uuid",
        "horse": {
          "horseId": "uuid",
          "horseName": "Pegasus King",
          "microchipNumber": "826123456789012",
          "breed": "Thoroughbred",
          "stallNo": "2"
        },
        "incidentType": "COLIC",
        "conditionDescription": "Pawing the floor, looking at the belly, sweating, tries to lie down.\nCần cách ly: Có",
        "bodyTemperatureCelsius": 39.8,
        "heartRateBpm": 68,
        "respiratoryRateBpm": 32,
        "veterinarianRequired": true,
        "isolationRequired": null,
        "veterinarianContactedAt": "2026-10-18T07:10:00Z",
        "horseTransportable": false,
        "vitalWarnings": [
          "BODY_TEMPERATURE_OUTSIDE_NORMAL",
          "HEART_RATE_OUTSIDE_NORMAL",
          "RESPIRATORY_RATE_OUTSIDE_NORMAL"
        ],
        "updatedAt": "2026-10-18T07:12:00Z"
      }
    ],
    "photos": [],
    "photoCount": 0,
    "costRequests": [],
    "…": "các field còn lại như Incident (mục 3.2)",
    "effects": {
      "healthLogsCreated": 1,
      "notifiedPriority": "URGENT",
      "emailQueued": true,
      "firstAidGuide": ["COLIC"]
    },
    "safety": {
      "message": "Báo cáo y tế khẩn cấp đã được gửi. Hãy ưu tiên sơ cứu theo hướng dẫn bên dưới.",
      "emergencyContacts": [
        {
          "employeeId": "uuid",
          "fullName": "Pham Quang Minh",
          "role": "LOGISTICS_MANAGER",
          "phone": "<PHONE_9>"
        }
      ]
    }
  }
}
```

- `effects.firstAidGuide`: danh sách `incidentType` để FE hiển thị sổ tay sơ cứu tương ứng (nội dung tĩnh ở FE, UC-56 bước 7).
- `vitalWarnings` chỉ cảnh báo, không chặn (R5). Giá trị ngoài khoảng chặn → `422 VITAL_SIGNS_OUT_OF_RANGE` ("Body temperature is outside the biological range of a racehorse (35°C - 43°C). Please check the thermometer and enter the value again.", UC-56 EXC-01).
- Gửi lại cùng sự cố trả `200 OK` với bản cũ.

Lỗi riêng: `422 HORSE_NOT_IN_TRANSPORT`, `422 VITAL_SIGNS_OUT_OF_RANGE`, `400 TOO_MANY_IMAGES` ("At most 5 photos are accepted").

#### IN3. Thêm chi tiết ngựa vào sự cố đã có

UC-55 ALT-01 bước 3 (Driver báo `BOTH`, Escort bổ sung) và UC-56 ALT-01 (thêm ngựa vào cùng báo cáo). Điều kiện: sự cố `REPORTED`/`PENDING`, `category ∈ {HORSE_HEALTH, BOTH}` (không thì `422 INCIDENT_CATEGORY_MISMATCH`). Escort được phân công vào Transport của sự cố (không cần là người báo). Driver không dùng IN3 (Driver báo sự cố ngựa bằng IN2 của chính mình). Mỗi ngựa chỉ có **một** detail trên một sự cố (ngựa đã có → `409 HORSE_DETAIL_ALREADY_EXISTS`, dùng IN5 để cập nhật).

`POST /api/v1/incidents/{incidentReportId}/horse-details` · `Content-Type: application/json`

Field: `horses[]` và `photoFiles` **giống IN2** (không có `transportId`, `severity`, `location*`). Ảnh không bắt buộc, ≤ 5. `lastUpdatedAt` không cần (chỉ thêm mới).

Cùng transaction: tạo các `HorseHealthIncidentDetail` + `HorseHealthLog`; nếu `IncidentReport.severity` thấp hơn `horses`, **không** hạ/nâng `severity`; ghi `Notification` `HORSE_HEALTH` `URGENT` cho LM, RC (R7).

**`201 Created`** — `value` là `Incident` (mục 3.2) cộng `effects { healthLogsCreated, notifiedPriority, emailQueued }`.

Lỗi riêng: `409 HORSE_DETAIL_ALREADY_EXISTS` (`value.horseId`), `422 HORSE_NOT_IN_TRANSPORT`, `422 VITAL_SIGNS_OUT_OF_RANGE`, `400 TOO_MANY_IMAGES`.

#### IN4. Bổ sung thông tin / ảnh sự cố xe

UC-55 ALT-02. Thợ sửa/xe cứu hộ tới hiện trường: Driver bổ sung biên lai, chi phí thực tế, ghi chú sửa chữa. `VehicleIncidentDetail` **không bất biến** (chỉ hồ sơ y tế bất biến, BR-051), nhưng mọi lần sửa đều đẩy `updatedAt` và thông báo `NORMAL` cho LM, RC.

`PATCH /api/v1/incidents/{incidentReportId}/vehicle-detail` · `Content-Type: application/json`

| Field                                                                               | Type            | Bắt buộc | Mô tả                                                                           |
| ----------------------------------------------------------------------------------- | --------------- | -------- | ------------------------------------------------------------------------------- |
| `lastUpdatedAt`                                                                     | string          | Yes      | `updatedAt` của sự cố                                                           |
| `repairNote`                                                                        | string          | No       | ≤ 2000 ký tự                                                                    |
| `estimatedRepairCost`                                                               | integer         | No       | VND `≥ 0` (cập nhật chi phí)                                                    |
| `vehicleOperable`, `repairRequired`, `towingRequired`, `replacementVehicleRequired` | boolean         | No       |                                                                                 |
| `vehicleCondition`, `damageDescription`                                             | string          | No       | ≤ 2000 ký tự                                                                    |
| `estimatedRepairHours`, `driverSafetyStatus`, `cargoConditionNote`                  | number / string | No       | Như IN1 |
| `photoFiles`                                                                        | object[]        | No       | Ảnh bổ sung: mảng `{ "publicId": "…" }`, ≤ 5. ⏳ |

Gửi body rỗng (không có field nào ngoài `lastUpdatedAt` và `photoFiles`) → `400 VALIDATION_ERROR`. Đổi `vehicleOperable`/`replacementVehicleRequired` ở IN4 **không** đổi `Vehicle.status`: xe chỉ bị khóa ở CO5 khi LM duyệt chi phí `REPLACEMENT_VEHICLE`, và xe đã `OUT_OF_SERVICE` không tự trở lại.

**`200 OK`** — `value` là `Incident` (mục 3.2).

Lỗi riêng: `422 INCIDENT_CATEGORY_MISMATCH` (sự cố không có `VehicleIncidentDetail`), `409 INCIDENT_MODIFIED`.

#### IN5. Cập nhật kết quả khám thú y

UC-56 ALT-02. Bác sĩ thú y địa phương tới khám, Escort ghi chẩn đoán chính thức. **Chỉ nối thêm**.

`PATCH /api/v1/incidents/{incidentReportId}/horse-details/{horseHealthIncidentDetailId}` · `Content-Type: application/json`

| Field                     | Type            | Bắt buộc | Mô tả                                                                                                               |
| ------------------------- | --------------- | -------- | ------------------------------------------------------------------------------------------------------------------- |
| `lastUpdatedAt`           | string          | Yes      | `updatedAt` của sự cố                                                                                               |
| `outcomeNote`             | string          | No       | Kết quả chẩn đoán chính thức; nối thêm                                                                              |
| `medicationGiven`         | string          | No       | Thuốc đã tiêm/cho uống; nối thêm                                                                                    |
| `veterinarianInstruction` | string          | No       | Chỉ định bổ sung của thú y; nối thêm                                                                                |
| `veterinarianContactedAt` | string          | No       | Chỉ đặt được khi đang `null`                                                                                        |
| `horseTransportable`      | boolean \| null | No       | Được ghi đè (đây là trạng thái, không phải chẩn đoán): `true` đi tiếp, `false` dừng/nhập viện, `null` theo dõi thêm |

Phải có ít nhất một field ngoài `lastUpdatedAt`. Mỗi lần nối: `\n[2026-10-18T09:30:00Z · Le Thi Mai] {nội dung}`. Gửi bất kỳ field bất biến nào (`bodyTemperatureCelsius`, `heartRateBpm`, `respiratoryRateBpm`, `symptoms`, `conditionDescription`, `incidentType`, `firstAidProvided`, `veterinarianRequired`) → `422 IMMUTABLE_MEDICAL_RECORD` ("The original medical record cannot be changed. Only follow-up information can be added").

```json
{
  "lastUpdatedAt": "2026-10-18T07:12:00Z",
  "outcomeNote": "Local vet diagnosed spasmodic colic, treated with analgesics, improving.",
  "medicationGiven": "Flunixin 500 mg IV at 09:20.",
  "horseTransportable": false
}
```

**`200 OK`** — `value` là `Incident` (mục 3.2).

Lỗi riêng: `404 HORSE_DETAIL_NOT_FOUND`, `422 IMMUTABLE_MEDICAL_RECORD`, `409 INCIDENT_MODIFIED`.

#### IN6. Số điện thoại khẩn cấp của chuyến

UC-55 bước 7, UC-55 EXC-01, UC-56 EXC-02: số hotline hiện cho Driver/Escort sau khi gửi hoặc khi mất sóng. FE gọi và **cache** khi vào màn Báo cáo sự cố. Chỉ nhân viên nội bộ, không trả cho Customer.

`GET /api/v1/transports/{transportId}/emergency-contacts`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Emergency contacts retrieved successfully",
  "value": {
    "serverTime": "2026-10-18T06:30:00Z",
    "transportId": "uuid",
    "contacts": [
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-001",
        "fullName": "Pham Quang Minh",
        "role": "LOGISTICS_MANAGER",
        "phone": "<PHONE_9>"
      },
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-030",
        "fullName": "Nguyen Thi Lan",
        "role": "FLEET_ROUTE_COORDINATOR",
        "phone": "<PHONE_10>"
      },
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-081",
        "fullName": "Tran Van Nam",
        "role": "DRIVER",
        "phone": "<PHONE_6>"
      },
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-090",
        "fullName": "Le Thi Mai",
        "role": "ESCORT",
        "phone": "<PHONE_7>"
      }
    ]
  }
}
```

`contacts`: mọi LM `is_active`; RC được phân công Transport Plan; Driver, Escort của chặng hiện tại. `phone` nullable. Không phải trạng thái `IN_TRANSIT` vẫn gọi được (Transport `READY`/`IN_TRANSIT`/`COMPLETED`), nếu không `409 INVALID_TRANSPORT_STATUS`.

#### IN12. Tăng mức độ nghiêm trọng

R20. Crew (hoặc RC, LM) thấy tình hình xấu hơn thì nâng mức. **Từ 27/10 chỉ LM được hạ mức** (cùng endpoint, gửi mức thấp hơn); crew và RC hạ thì `403 SEVERITY_LOWER_MANAGER_ONLY`. Chi tiết, response khi hạ và thông báo: `incident-severity-cancel-vehicle-lock.md`.

`POST /api/v1/incidents/{incidentReportId}/raise-severity` · `Content-Type: application/json` · Role: `LM`, `RC` (được phân công), `DRV`, `ESC` (được phân công)

| Field           | Type   | Bắt buộc | Mô tả                                                                |
| --------------- | ------ | -------- | -------------------------------------------------------------------- |
| `lastUpdatedAt` | string | Yes      | `updatedAt` của sự cố                                                |
| `severity`      | string | Yes      | Mức mới: cao hơn mức hiện tại là nâng; **thấp hơn là hạ, chỉ LM** (xem R20) |
| `reason`        | string | Yes      | ≥ 10 ký tự sau trim, ≤ 2000. Nối vào `description` cùng người và giờ |

```json
{
  "lastUpdatedAt": "2026-10-18T06:42:10Z",
  "severity": "HIGH",
  "reason": "Engine fire started, the driver cannot move the truck and the horses are still inside."
}
```

**`200 OK`** — `value` là `Incident` (mục 3.2) với `severity` mới, `updatedAt` mới, cộng `effects`:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident INC-20261018-0042 severity raised from MEDIUM to HIGH",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "severity": "HIGH",
    "status": "REPORTED",
    "updatedAt": "2026-10-18T06:50:00Z",
    "effects": {
      "customerNotified": true,
      "notifiedPriority": "URGENT",
      "emailQueued": true
    },
    "…": "các field còn lại như Incident (mục 3.2)"
  }
}
```

`effects.customerNotified` = `true` khi mức **mới** là `HIGH` hoặc `CRITICAL` (R21), kể cả `HIGH` → `CRITICAL`. Thông báo: LM, RC (mục Thông báo). Không đổi `status`.

Lỗi riêng:

| HTTP | errorCode                  | Message                                                   |
| ---- | -------------------------- | --------------------------------------------------------- |
| 403  | `FORBIDDEN`                | Sai role, hoặc DRV / ESC / RC không được phân công        |
| 404  | `INCIDENT_NOT_FOUND`       | Incident not found                                        |
| 403  | `SEVERITY_LOWER_MANAGER_ONLY` | Only the logistics manager can lower the severity         |
| 422  | `SEVERITY_UNCHANGED`       | The incident already has this severity                    |
| 422  | `INVALID_INCIDENT_STATUS`  | Only a reported or pending incident can be updated        |
| 409  | `INCIDENT_MODIFIED`        | The incident was just modified. Please reload the page    |
| 400  | `VALIDATION_ERROR`         | `severity` sai giá trị; `reason` trống hoặc dưới 10 ký tự |

**FE:** nút đổi mức độ hiện khi `availableActions` có `RAISE_SEVERITY` hoặc `LOWER_SEVERITY`. Người chỉ có `RAISE_SEVERITY` thấy dropdown các mức **cao hơn** hiện tại; LM (có `LOWER_SEVERITY`) thấy mọi mức khác mức hiện tại. Nếu vẫn gửi mức thấp hơn mà không phải LM thì bắt `403 SEVERITY_LOWER_MANAGER_ONLY`. Hiện gợi ý theo danh mục của và cảnh báo: "Mức HIGH / CRITICAL sẽ báo cho khách hàng và quản lý".

---

### 9.2. Xem và tiếp nhận sự cố (UC-57)

UC-57 là **nhận cảnh báo thời gian thực** của LM/RC/TS. Phần thông báo (danh sách, đếm chưa đọc, `AcknowledgeDelivered`, đánh dấu đã đọc, "Mark all as read", SignalR, Fallback Polling) **thuộc Flow 8**, xem mục D5. Flow 4 cung cấp:

- Dữ liệu `Notification` do các API ghi tự sinh (bảng Thông báo ở đầu file), `ActionUrl` mở đúng màn.
- Hai API đọc dưới đây: **IN7** (bảng điều hành sự cố, tab "Sự cố" của Notification Center, danh sách của Driver/Escort) và **IN8** (đích của `ActionUrl`, nguồn dữ liệu cho Emergency Modal).

**Phía FE (không phải API):** Emergency Modal toàn màn hình + âm thanh lặp lại khi `priority = URGENT` (autoplay bị chặn → hiện banner yêu cầu bật âm thanh, UC-57 EXC-02); Toast cam 15 giây khi `HIGH`; khi bấm **[Xử Lý Ngay]** FE gọi `PATCH /notifications/{id}/read` (Flow 8) rồi điều hướng tới `ActionUrl`, sau đó IN8 để lấy `incidentCode`, biển số, tên ngựa, `occurredAt`, vị trí cho Modal. Mất WebSocket → FE tự kết nối lại (2s, 4s, 8s…) và polling `unread-count` mỗi 15 giây.

| #   | API             | Method & Endpoint                   | Role                 |
| --- | --------------- | ----------------------------------- | -------------------- |
| IN7 | Danh sách sự cố | `GET /incidents`                    | LM, RC, TS, DRV, ESC |
| IN8 | Chi tiết sự cố  | `GET /incidents/{incidentReportId}` | LM, RC, TS, DRV, ESC |

#### IN7. Danh sách sự cố

Screen §1 (Incident Management Dashboard & List).

`GET /api/v1/incidents`

| Query                             | Type    | Bắt buộc | Mô tả                                                                                                                                    |
| --------------------------------- | ------- | -------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `status`                          | string  | No       | `incident_status`, nhiều giá trị cách nhau dấu phẩy. Mặc định tất cả; `REPORTED,PENDING` = đang xử lý                                    |
| `category`                        | string  | No       | `incident_category`                                                                                                                      |
| `severity`                        | string  | No       | `incident_severity`                                                                                                                      |
| `transportId`                     | uuid    | No       |                                                                                                                                          |
| `hasPendingCost`                  | boolean | No       | `true` = còn ≥ 1 yêu cầu chi phí `PENDING`                                                                                               |
| `emergencySettlementRequired`     | boolean | No       | Screen §1 "Cần quyết toán chi phí"                                                                                                       |
| `occurredFrom`, `occurredTo`      | string  | No       | Ngày `YYYY-MM-DD`, lọc theo `occurredAt` (screen §1 `occurred_from`, `occurred_to`)                                                      |
| `search`                          | string  | No       | Khớp `incidentCode`, `title`, `transportCode`, tên người báo, tên địa điểm, biển số (cùng tên query với Flow 3: `search`)                |
| `pageIndex`, `pageSize`, `sortBy` |         | No       | Mặc định `sortBy = severity:desc,occurredAt:desc` (CRITICAL trước, rồi mới nhất). Hỗ trợ `occurredAt`, `severity`, `status`, `updatedAt` |

Phạm vi theo role (R1): `LM`, `RC`, `TS` thấy mọi sự cố; `DRV`, `ESC` chỉ sự cố do **mình báo** hoặc thuộc Transport mình được phân công; `CUS` → `403` (Customer không gọi IN7).

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incidents retrieved successfully",
  "value": {
    "serverTime": "2026-10-18T07:20:00Z",
    "counts": { "reported": 1, "pending": 2, "resolved": 14, "urgentOpen": 2 },
    "items": [
      {
        "incidentReportId": "uuid",
        "incidentCode": "INC-20261018-0043",
        "transport": {
          "transportId": "uuid",
          "transportCode": "TR-20261001-0005",
          "status": "IN_TRANSIT",
          "bookingCode": "REQ-20261001-0005"
        },
        "category": "HORSE_HEALTH",
        "severity": "CRITICAL",
        "status": "REPORTED",
        "title": "[SỰ CỐ Y TẾ] Ngựa Pegasus King - COLIC",
        "occurredAt": "2026-10-18T07:05:00Z",
        "reportedAt": "2026-10-18T07:12:00Z",
        "location": {
          "locationId": "uuid",
          "locationName": "Calais BCP",
          "locationType": "BORDER_GATE",
          "city": "Calais",
          "country": "FR",
          "latitude": 50.9513,
          "longitude": 1.8587
        },
        "reportedBy": {
          "employeeId": "uuid",
          "employeeCode": "EMP-2026-090",
          "fullName": "Le Thi Mai",
          "role": "ESCORT"
        },
        "vehicle": null,
        "horses": [{ "horseId": "uuid", "horseName": "Pegasus King" }],
        "emergencySettlementRequired": true,
        "costRequestCount": 1,
        "pendingCostCount": 1,
        "approvedTotal": 0,
        "updatedAt": "2026-10-18T07:12:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

`counts` tính trên toàn bộ phạm vi người gọi thấy (không phụ thuộc `pageIndex`/`status`): `urgentOpen` = số sự cố `REPORTED`/`PENDING` có `severity ∈ {HIGH, CRITICAL}`.

#### IN8. Chi tiết sự cố

Đích của `ActionUrl` `/admin/incidents/{id}` và `/crew/incidents/{id}`; cũng là màn hình hồ sơ để UC-58/59/60/61 làm việc.

`GET /api/v1/incidents/{incidentReportId}`

**`200 OK`** — `value` là [`Incident`](#32-incident-chi-tiết--in8-trả-về-của-in1-in2-in3-in4-in5-in9):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident retrieved successfully",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "IN_TRANSIT",
      "bookingCode": "REQ-20261001-0005"
    },
    "category": "VEHICLE",
    "severity": "HIGH",
    "status": "PENDING",
    "title": "Engine failure on motorway A1",
    "description": "Engine overheated and stopped completely.",
    "immediateAction": "Hazard lights on, warning triangle placed.",
    "occurredAt": "2026-10-18T06:40:00Z",
    "reportedAt": "2026-10-18T06:42:10Z",
    "resolvedAt": null,
    "resolutionSummary": null,
    "location": {
      "locationId": "uuid",
      "locationName": "Lille Rest Stop",
      "locationType": "REST_STOP",
      "city": "Lille",
      "country": "FR",
      "latitude": 50.6292,
      "longitude": 3.0573
    },
    "reportedBy": {
      "employeeId": "uuid",
      "employeeCode": "EMP-2026-081",
      "fullName": "Tran Van Nam",
      "role": "DRIVER",
      "phone": "<PHONE_6>"
    },
    "vehicleDetail": {
      "vehicleIncidentDetailId": "uuid",
      "vehicle": {
        "vehicleId": "uuid",
        "vehicleCode": "VH-0003",
        "licensePlate": "AB-123-CD",
        "vehicleName": "Horse truck 5T",
        "status": "IN_USE"
      },
      "incidentType": "ENGINE_FAILURE",
      "vehicleOperable": false,
      "repairRequired": true,
      "towingRequired": true,
      "replacementVehicleRequired": true,
      "estimatedRepairCost": 15000000,
      "estimatedRepairHours": null,
      "driverSafetyStatus": null,
      "cargoConditionNote": null,
      "repairNote": null,
      "updatedAt": "2026-10-18T06:42:10Z"
    },
    "horseDetails": [],
    "photos": [],
    "photoCount": 0,
    "emergencySettlementRequired": true,
    "costRequests": [
      {
        "emergencyCostRequestId": "uuid",
        "requestCode": "ECR-20261018-0007",
        "category": "TOWING",
        "requestedAmount": 15000000,
        "approvedAmount": 15000000,
        "currency": "VND",
        "status": "APPROVED",
        "requestedAt": "2026-10-18T06:50:00Z",
        "requestedBy": null,
        "decision": {
          "decision": "APPROVED",
          "approvedAmount": 15000000,
          "decisionReason": "Approved the tow to the authorised garage.",
          "decidedBy": {
            "employeeId": "uuid",
            "fullName": "Pham Quang Minh",
            "role": "LOGISTICS_MANAGER"
          },
          "decidedAt": "2026-10-18T07:00:00Z"
        }
      }
    ],
    "costSummary": {
      "requestedTotal": 15000000,
      "approvedTotal": 15000000,
      "pendingCount": 0,
      "currency": "VND"
    },
    "routeChanges": [
      {
        "routePlanId": "uuid",
        "routePlanCode": "RP-20261003-0002",
        "routeType": "BACKUP",
        "status": "ACTIVE",
        "updatedAt": "2026-10-18T07:10:00Z"
      }
    ],
    "hold": null,
    "canResolve": true,
    "availableActions": [
      "SUPPLEMENT_VEHICLE",
      "REQUEST_COST",
      "PROPOSE_REROUTE",
      "ESCALATE_REROUTE",
      "HOLD_ROUTE",
      "RESOLVE"
    ],
    "serverTime": "2026-10-18T07:20:00Z",
    "createdAt": "2026-10-18T06:42:10Z",
    "updatedAt": "2026-10-18T07:00:00Z"
  }
}
```

- `availableActions` là danh sách tên khái niệm (R15); FE dựng nút theo cờ này, không tự suy từ role.
- Nếu `status` đang `REPORTED` thì giá trị giữ nguyên; IN8 **không** đổi trạng thái.
- `DRV`/`ESC` không thuộc Transport và không phải người báo → `404 INCIDENT_NOT_FOUND`.

**Customer:** `CUS` gọi IN8 **cho sự cố `HIGH` / `CRITICAL` của Transport thuộc Booking của mình** → `200`, **chỉ đọc**. Sự cố `LOW` / `MEDIUM`, hoặc Transport không thuộc Booking của mình → `404 INCIDENT_NOT_FOUND` (không lộ sự tồn tại). IN8 **không** đổi gì khi Customer gọi.

**Bản Customer = cùng `Incident` như trên, nhưng BE bỏ các phần sau** (dựng DTO riêng, không trả rồi để FE ẩn):

- **Chi phí:** `costRequests`, `costSummary`, `emergencySettlementRequired`.
- **Nút hành động:** `canResolve`, `availableActions`.
- **Số điện thoại:** mọi trường `phone` (`reportedBy.phone` và bất kỳ SĐT nào trong `vehicleDetail`, `hold`). Lý do: tránh Customer gọi thẳng Driver / Escort. `reportedBy` chỉ còn **danh tính**: `fullName`, `role`.
- **`horseDetails[]`:** chỉ ngựa thuộc Booking của Customer.

Customer **vẫn thấy**: `status`, `severity`, `category`, `title`, `description`, thời điểm, `location`, `reportedBy` (tên, vai trò), `vehicleDetail`, `routeChanges`, `hold`, `photos`, `resolutionSummary` / `resolvedAt`, `cancellationReason` / `cancelledAt` (nếu có).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident retrieved successfully",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "category": "VEHICLE",
    "severity": "HIGH",
    "status": "PENDING",
    "title": "Engine failure on motorway A1",
    "description": "Engine overheated and stopped completely.",
    "occurredAt": "2026-10-18T06:40:00Z",
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "IN_TRANSIT",
      "bookingCode": "REQ-20261001-0005"
    },
    "location": {
      "locationName": "Lille Rest Stop",
      "city": "Lille",
      "country": "FR",
      "latitude": 50.6292,
      "longitude": 3.0573
    },
    "reportedBy": { "fullName": "Tran Van Nam", "role": "DRIVER" },
    "vehicleDetail": {
      "vehicle": {
        "licensePlate": "AB-123-CD",
        "vehicleName": "Horse truck 5T"
      },
      "incidentType": "ENGINE_FAILURE"
    },
    "horseDetails": [],
    "routeChanges": [
      {
        "routePlanCode": "RP-20261003-0002",
        "routeType": "BACKUP",
        "status": "ACTIVE"
      }
    ],
    "hold": null,
    "serverTime": "2026-10-18T07:20:00Z",
    "updatedAt": "2026-10-18T07:00:00Z"
  }
}
```

FE Customer: mở từ `action_url` của thông báo (`/bookings/{bookingId}/transports/{transportId}/incidents/{incidentReportId}`); **không có nút hành động**; Customer chỉ vào được từ thông báo (Flow 4 OT3 vẫn trả `activeIncidents = []`).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident retrieved successfully",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "IN_TRANSIT",
      "bookingCode": "REQ-20261001-0005"
    },
    "category": "VEHICLE",
    "status": "PENDING",
    "title": "Kiểm tra kỹ thuật an toàn",
    "occurredAt": "2026-10-18T06:40:00Z",
    "resolvedAt": null,
    "area": { "city": "Lille", "country": "FR" },
    "publicMessage": "Chuyến vận chuyển TR-20261001-0005 đang tạm dừng tại Lille để thực hiện kiểm tra kỹ thuật an toàn định kỳ. Lộ trình dự kiến đang được cập nhật.",
    "serverTime": "2026-10-18T07:20:00Z"
  }
}
```

---

### 9.3. Đóng / hủy sự cố (IN9–IN11)

| #    | API                               | Method & Endpoint                                 | Role     |
| ---- | --------------------------------- | ------------------------------------------------- | -------- |
| IN9  | Xác nhận quyết toán và đóng sự cố | `POST /incidents/{incidentReportId}/resolve`      | LM       |
| IN10 | Hủy sự cố báo nhầm                | `POST /incidents/{incidentReportId}/cancel`       | LM; DRV, ESC được gán (khi còn REPORTED, chưa có chi phí) |
| IN11 | Crew tự xử lý xong (không qua LM) | `POST /incidents/{incidentReportId}/self-resolve` | DRV, ESC |

#### IN9. Đóng sự cố

UC-60 Main Flow bước 2–7, ALT-01; screen §9. FE hiển thị bảng đối soát từ IN8 (`costRequests[]`, `costSummary`), người dùng nhập `resolutionSummary`, tick xác nhận quyết toán, bấm **[Đóng Sự Cố & Hoàn Tất Quyết Toán]**. Quy tắc R13.

`POST /api/v1/incidents/{incidentReportId}/resolve` · `Content-Type: application/json`

| Field                          | Type    | Bắt buộc | Mô tả                                                                                                     |
| ------------------------------ | ------- | -------- | --------------------------------------------------------------------------------------------------------- |
| `lastUpdatedAt`                | string  | Yes      | `updatedAt` của sự cố                                                                                     |
| `resolutionSummary`            | string  | Yes      | **≥ 20** ký tự sau trim: kết quả can thiệp, khoản đã giải ngân theo `approvedAmount` |
| `emergencySettlementConfirmed` | boolean | Yes      | Phải `true`: LM xác nhận số tiền chốt cho Flow 1 là Σ `approved_amount`                                   |

```json
{
  "lastUpdatedAt": "2026-10-18T07:00:00Z",
  "emergencySettlementConfirmed": true,
  "resolutionSummary": "Truck towed to the authorised garage in Lille, horses moved to a replacement truck. Towing cost 15,000,000 VND approved and paid."
}
```

**`200 OK`** — `value` là `Incident` (mục 3.2) với `status = RESOLVED`, `resolvedAt`, `emergencySettlementRequired = false`, `canResolve = false`, `availableActions = []`:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident INC-20261018-0042 resolved. Approved emergency costs are ready for the financial report.",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "status": "RESOLVED",
    "emergencySettlementRequired": false,
    "resolutionSummary": "Truck towed to the authorised garage in Lille, horses moved to a replacement truck. Towing cost 15,000,000 VND approved and paid.",
    "resolvedAt": "2026-10-18T09:15:00Z",
    "costSummary": {
      "requestedTotal": 45000000,
      "approvedTotal": 37000000,
      "pendingCount": 0,
      "currency": "VND"
    },
    "canResolve": false,
    "availableActions": [],
    "updatedAt": "2026-10-18T09:15:00Z",
    "…": "các field còn lại như Incident (mục 3.2)"
  }
}
```

Lỗi riêng:

| HTTP | errorCode                    | Message                                                                                                                                                                                                                                                   |
| ---- | ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 422  | `UNRESOLVED_EMERGENCY_COSTS` | Cannot close the incident while emergency cost request {requestCode} has not been approved or rejected. Please finish the approval first (UC-60 EXC-01). `value.pendingRequests[]` = `{ emergencyCostRequestId, requestCode, category, requestedAmount }` |
| 422  | `INVALID_INCIDENT_STATUS`    | The incident is already resolved or cancelled                                                                                                                                                                                                             |
| 409  | `INVALID_TRANSPORT_STATUS`   | The transport must be IN_TRANSIT or COMPLETED to close an incident                                                                                                                                                                                        |
| 409  | `INCIDENT_MODIFIED`          | The incident was just modified. Please reload the page                                                                                                                                                                                                    |
| 400  | `VALIDATION_ERROR`           | `resolutionSummary` trống hoặc dưới 20 ký tự ("The incident resolution summary is required (at least 20 characters)") |
| 403  | `FORBIDDEN`                  | Only the logistics manager can close this incident                                                                                                                                                                                   |
| 400  | `SETTLEMENT_NOT_CONFIRMED`   | `emergencySettlementConfirmed` phải `true` (screen §9: checkbox xác nhận quyết toán)                                                                                                                                                                      |

#### IN10. Hủy sự cố báo nhầm

Screen §2 (nút Hủy sự cố, `incident_status = CANCELLED`). DB đã có `cancelled_at`, `cancellation_reason`, nên không cần đổi schema. Quy tắc R17.

`POST /api/v1/incidents/{incidentReportId}/cancel` · `Content-Type: application/json` · Role: `LM`; **từ 27/10 cả `DRV`, `ESC` được gán vào chuyến** (khi sự cố còn `REPORTED` và chưa có chi phí `PENDING`/`APPROVED`, xem R17 và `incident-severity-cancel-vehicle-lock.md`)

| Field                | Type   | Bắt buộc | Mô tả                 |
| -------------------- | ------ | -------- | --------------------- |
| `lastUpdatedAt`      | string | Yes      | `updatedAt` của sự cố |
| `cancellationReason` | string | Yes      | ≥ 10 ký tự sau trim   |

```json
{
  "lastUpdatedAt": "2026-10-18T06:42:10Z",
  "cancellationReason": "Driver reported by mistake, the truck only stopped for a routine check."
}
```

**`200 OK`** — `value` là `Incident` (mục 3.2) với `status = CANCELLED`, `cancelledAt`, `cancellationReason`, `canResolve = false`, `availableActions = []`; các yêu cầu chi phí `PENDING` trong `costRequests[]` đã `CANCELLED`:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident INC-20261018-0042 cancelled",
  "value": {
    "incidentReportId": "uuid",
    "incidentCode": "INC-20261018-0042",
    "status": "CANCELLED",
    "cancelledAt": "2026-10-18T06:55:00Z",
    "cancellationReason": "Driver reported by mistake, the truck only stopped for a routine check.",
    "canResolve": false,
    "availableActions": [],
    "updatedAt": "2026-10-18T06:55:00Z",
    "…": "các field còn lại như Incident (mục 3.2)"
  }
}
```

Thông báo: `Notification` `NORMAL` cho người báo, RC được phân công, TS. Customer nhận thêm một thông báo chung chung nếu sự cố đang ở `HIGH` / `CRITICAL`.

Lỗi riêng:

| HTTP | errorCode                     | Message                                                                                                                                                        |
| ---- | ----------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 403  | `FORBIDDEN`                   | RC, hoặc DRV / ESC không được gán vào chuyến                                                                                                                   |
| 404  | `INCIDENT_NOT_FOUND`          | Incident not found                                                                                                                                             |
| 422  | `INVALID_INCIDENT_STATUS`     | Only a reported or pending incident can be cancelled                                                                                                           |
| 422  | `HAS_APPROVED_EMERGENCY_COST` | An approved emergency cost already exists. Close the incident instead (`value.approvedRequests[]` = `{ emergencyCostRequestId, requestCode, approvedAmount }`) |
| 422  | `HAS_OPEN_EMERGENCY_COSTS`    | Chỉ khi DRV / ESC hủy: sự cố có chi phí `PENDING` hoặc `APPROVED`, LM phải hủy hoặc đóng (`value.requests[]` = `{ emergencyCostRequestId, requestCode, status }`) |
| 409  | `INCIDENT_MODIFIED`           | The incident was just modified. Please reload the page                                                                                                         |
| 400  | `VALIDATION_ERROR`            | `cancellationReason` trống hoặc dưới 10 ký tự                                                                                                                  |

#### IN11. Crew tự đánh dấu sự cố đã xử lý

R19. Driver / Escort tự có biện pháp xử lý (ví dụ thay lốp xong, xe chạy lại bình thường) thì đóng luôn sự cố mà **không chờ LM**. Sự cố vẫn lưu `severity` ban đầu để Flow 1 thống kê. Có chi phí khẩn cấp thì **không** dùng API này, LM đóng bằng IN9.

`POST /api/v1/incidents/{incidentReportId}/self-resolve` · `Content-Type: application/json` · Role: `DRV`, `ESC` (được phân công Transport)

| Field               | Type   | Bắt buộc | Mô tả                                                |
| ------------------- | ------ | -------- | ---------------------------------------------------- |
| `lastUpdatedAt`     | string | Yes      | `updatedAt` của sự cố                                |
| `resolutionSummary` | string | Yes      | **≥ 20** ký tự sau trim: biện pháp đã làm và kết quả |

```json
{
  "lastUpdatedAt": "2026-10-18T06:42:10Z",
  "resolutionSummary": "Changed the flat tyre with the spare wheel, checked the horses, the truck runs normally again."
}
```

**`200 OK`** — `value` là `Incident` (mục 3.2) với `status = RESOLVED`, `resolvedAt`, `emergencySettlementRequired = false`, `severity` **giữ nguyên**, `canResolve = false`, `availableActions = []`. Thông báo: LM, RC (mục Thông báo).

Lỗi riêng:

| HTTP | errorCode                  | Message                                                                                                                                                                         |
| ---- | -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 403  | `FORBIDDEN`                | Chỉ Driver / Escort được phân công mới tự xử lý xong sự cố                                                                                                                      |
| 404  | `INCIDENT_NOT_FOUND`       | Incident not found                                                                                                                                                              |
| 422  | `INVALID_INCIDENT_STATUS`  | Sự cố đã được tiếp nhận hoặc đã đóng. Nhờ quản lý logistics đóng sự cố (IN9)                                                                                                    |
| 422  | `HAS_OPEN_EMERGENCY_COSTS` | Incident has an emergency cost request that is pending or approved. The logistics manager must close it. `value.requests[]` = `{ emergencyCostRequestId, requestCode, status }` |
| 409  | `INVALID_TRANSPORT_STATUS` | The transport must be IN_TRANSIT                                                                                                                                                |
| 409  | `INCIDENT_MODIFIED`        | The incident was just modified. Please reload the page                                                                                                                          |
| 400  | `VALIDATION_ERROR`         | `resolutionSummary` trống hoặc dưới 20 ký tự                                                                                                                                    |

**FE:** nút [Đã xử lý xong] chỉ hiện khi `availableActions` có `SELF_RESOLVE`; xác nhận trước khi gửi vì `RESOLVED` không mở lại được.

---

---

## 10. Mapping UC → API

| UC    | API                                                                                                                                  |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------ |
| UC-49 | OT1, OT2, OT3, OT4 (+ HH1–HH3 cho Tab 3, GP1 và luồng WebSocket cho Tab 4, HO1/`handoverBoundaries` cho nút bàn giao ở Tab 2)            |
| UC-51 | OT2 (chọn chuyến), HH1 (danh sách ngựa + badge), HL1, HL2                                                                            |
| UC-52 | HL1 (ảnh đi cùng bản ghi), HL3 ⏳ (bổ sung ảnh, chờ B-04)                                                                            |
| UC-53 | GP1, GP2, GP3 + luồng WebSocket vị trí (Mục 7.3)                                                                                     |
| UC-54 | HH1, HH2, HH3                                                                                                                        |
| UC-55 | IN1 (+ IN6; OT2/OT3), IN3, IN4, IN9, IN10, IN11, IN12 |
| UC-56 | IN2 (+ IN6; HH1), IN3, IN5, IN9, IN10, IN11, IN12 |
| UC-57 | IN7, IN8 |
| UC-60 | IN9, IN11 (đóng sự cố sau khi xử lý xong chi phí hoặc tự xử lý tại hiện trường) |
| UC-62 | OT4 (`handoverBoundaries`), HO1, HO2, HO3, HO4, HO5, HO6, HO7, EP1                                                                   |

**Tổng endpoint:** Mục 4–8 có **20 endpoint dùng được** (một số field/loại bàn giao vẫn ⏳ trả `null` hoặc từ chối, xem [Ghi chú mở rộng DB (⏳)](#ghi-chú-mở-rộng-db-)) và một luồng WebSocket; Mục 9 bổ sung **12 endpoint sự cố** (IN1–IN12). **Một endpoint ⏳** (HL3, chờ B-04). Không có API lịch sử cập nhật chặng.
