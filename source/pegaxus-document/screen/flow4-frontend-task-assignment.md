# Phân công công việc giao diện người dùng — Flow 4 (+ UC-62)

> **Mục tiêu:** Chia Flow 4 (UC-49, 51, 52, 53, 54) và UC-62 (biên bản bàn giao chặng) thành các feature hoàn toàn độc lập: **mỗi feature là một thư mục theo đúng một use case (hoặc một phía của use case), mỗi thư mục chỉ có đúng một chủ**: Dương phụ trách `ongoing-transport` (UC-49: danh sách chuyến, Tab Tổng quan, Tab Track đường đi) và `location-sharing` (UC-53 phía Driver gửi vị trí); Khuyên phụ trách `horse-health` (UC-51, 52, 54: Home Escort/Driver, form ghi nhật ký, chụp ảnh, Tab Track sức khỏe, lịch sử kiểm tra); Uyên phụ trách `handover` (UC-62: biên bản bàn giao) và `live-tracking` (UC-53 phía xem bản đồ, Tab GPS). Mỗi người có thư mục riêng, **route riêng, hằng/kiểu dữ liệu riêng, component riêng, service riêng; không import bất cứ thứ gì của feature khác**. Các feature chỉ biết nhau qua **đường dẫn URL** (bảng 1.1). Mục đích: lúc merge không conflict, lúc nối route không phải chờ ai, không lặp lại tình trạng phụ thuộc component chéo của Flow 2 và Flow 3.
>
> **Nguồn đối chiếu:** `screen/flow4-flow62-screen-inventory.md`, UC-49/51/52/53/54 (`use-case/use-case-details/flow4/`), UC-62 (`flow6/`), ERD V8 (`dbdiagram/racehorse_transport_physical_erd_final_v8.dbml`), `api-contract/flow4.md`, `business/business-rules.md` (BR-044…BR-049), và `screen/flow6-frontend-task-assignment.md` (làm mẫu cách chia). Khi tên field/endpoint/trạng thái trong UC hoặc screen khác API contract, **FE dùng API contract**; **DB V8 là nguồn chuẩn**.

## ⚠️ Điểm lệch cần đọc trước

Đã đối chiếu UC, screen, API contract và DB V8 của Flow 4. Mã `E`, `B-xx`, `O-F4-xx` là mã trong `api-contract/flow4.md` (đọc ba bảng đầu file đó trước). Các điểm lệch **không chặn việc bắt đầu code**. **Phần DB chưa hỗ trợ (B-03…B-07) vẫn được chia cho người làm ngay: dựng đủ giao diện và service bằng mock, bật cờ khi BE xong** (xem "Quyết định chung"). **Contract Flow 4 ngày 15–16/10 còn đổi một số API của Flow 1, 2, 3, 6** (Booking chọn điểm trên map, VND, BACKUP, hồ sơ `EXTRA`…): việc FE phía đó nằm ở **mục F** bên dưới, **chưa có người nhận**. **Contract ngày 19/10 đổi thêm nghiệp vụ mốc thời gian chặng và bàn giao** (giờ ký là mốc chính thức, cùng Driver thì miễn biên bản, popup ở điểm cuối chặng, API mới HO7): việc FE nằm ở **mục G**, đã chia cho Dương và Uyên.

### A. Enum lệch DB (FE dùng giá trị DB/contract)

| Mã  | UC/screen ghi                                         | FE dùng                                                                                                                                            |
| --- | ----------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| E1  | Role `VEHICLE_DRIVER`                                 | `DRIVER` (so sánh role theo `employee_role` của DB: `LOGISTICS_MANAGER`, `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`)    |
| E2  | Trạng thái chặng `PLANNED`, `IN_TRANSIT`, `COMPLETED` | Dùng đúng 3 giá trị này (`segment.status`). BE tính theo M9 (O-F4-37): `IN_TRANSIT` khi có giờ đi và chưa có giờ đến; `COMPLETED` khi có giờ đến (chỉ có khi ranh giới đã xong: ký biên bản, hoặc miễn biên bản vì cùng Driver). Ranh giới cần biên bản thì GPS không ghi giờ, nên chưa ký là chặng vẫn `IN_TRANSIT`. **FE chỉ hiển thị, không tự suy; không đổi gì khi DB có cột `status`.** Không dùng `PENDING`/`IN_PROGRESS` cho chặng. Màu: xám nhạt / xanh dương + "Đang di chuyển" / vàng |
| E4  | `LIVE`/`DELAYED`/`LOST` | **FE tự tính** từ `recordedAt` của điểm nhận gần nhất: `LIVE` ≤ 30 giây, `DELAYED` > 30 giây đến 2 phút, `LOST` > 2 phút hoặc chưa có điểm (O-F4-18). Không phải enum DB/API, giữ trong `live-tracking/constants.ts` |
| E5  | Bên giao/nhận là đối tác `PROVIDER` (BR-047) | `handover_party_type` DB V8 chỉ có `CUSTOMER`, `EMPLOYEE`. FE khai báo sẵn `PROVIDER` trong `handover/constants.ts`, chỉ dùng khi BE cho phép (B-03) |
| E11 | Loại hồ sơ pháp lý `MAIN`, `EXTRA` (BR-048) | DB V8 chưa có cột (B-07). FE chỉ **hiển thị** `complianceDossiers[].dossierType` khi khác `null`; **không có ô nhập** loại hồ sơ (BE tự gán) |

### B. Cần team/BA chốt (ảnh hưởng thiết kế FE)

| ID   | Điểm lệch                                                                                             | FE xử lý tạm                                                                                                                                      | Ai chốt    | Mã contract |
| ---- | ----------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- | ----------- |
| L-01 | Ai ghi giờ khởi hành/đến của chặng khi UC-50 đã bỏ | **Đổi 19/10 (M1–M9, thay BR-045):** giờ ký biên bản là mốc kết thúc chặng trước = bắt đầu chặng sau (ranh giới cần biên bản: GPS **không** ghi giờ); GPS 500 m chỉ ghi giờ đến **tạm** ở ranh giới miễn biên bản (cùng Driver). FE hiển thị `actualDepartureAt`/`actualArrivalAt` từ OT4; **không có màn "cập nhật chặng"** (UC-50 vẫn bỏ), chỉ có popup điểm cuối chặng hiện **một lần** lúc vào 500 m (xem mục G); không có nút cập nhật giờ đến ở chỗ nào khác | BA/PO + BE | O-F4-01 ✅ |
| L-02 | Hiển thị cho Customer: ẩn gì?                                                                         | FE hiển thị đúng field BE trả; BE đã ẩn `phone`, `note`, `vehicles`, `veterinarianNote`, mô tả sự cố. **FE không tự lọc**                         | BA/PO      | O-F4-04 ✅ |
| L-03 | Driver Home Menu không còn trong screen                                                               | Khuyên làm Home tối thiểu cho Driver (4 nút)                                                                                                      | BA/PO      | O-F4-13     |
| L-04 | Link sang báo cáo sự cố (Flow 5), nộp chứng từ kiểm dịch (Flow 2 UC-28a), Notification Inbox (Flow 8) | Nút hiển thị **vô hiệu** + nhãn "Sắp có" cho tới khi route tồn tại; hằng URL nằm trong feature của người dùng nút                                 | Cả nhóm    | O-F4-16     |
| L-05 | Polling Tab 1–3, WebSocket Tab 4 | Tab 1–3: `refetchInterval` 30 giây khi tab đang mở, tắt khi tab trình duyệt ẩn. Tab 4: một lần GP1 rồi nhận điểm xe qua WebSocket | BE + FE | O-F4-17 |
| L-06 | Kênh WebSocket theo chuyến chưa có tên hub/event | Uyên viết adapter WebSocket sau một hàm, cờ `FEATURES.realtimeStream = false` thì gọi lại GP1 mỗi 15 giây thay WebSocket. **Vị trí xe là cặp `latitude`/`longitude` do GPS trả về (chốt 16/10): FE vẽ đúng toạ độ đó trên bản đồ, không mong đợi `Location` gần nhất.** Geofence đã chốt (bán kính 500 m): FE chỉ gửi vị trí 15 giây/lần (GP2), BE tự tính và tự điền `actual_arrival_at` **tạm**; vừa vào bán kính thì GP2 trả `arrival` để FE mở popup (mục G) | BE | O-F4-20 |
| L-07 | Khoảng cách còn lại và ETA theo vị trí xe | **FE tự tính** bằng Geoapify routing (từ vị trí xe tới `nextStop`/đích); BE chỉ trả `etaAt` kế hoạch | BA/PO + FE | O-F4-25 |

### C. Screen v1 thiếu/lệch so với contract (FE làm theo contract; nên cập nhật screen)

| Màn hình (screen §) | Thiếu hoặc lệch                                                                                                                                 | FE làm                                                                                                            |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| §2 Tab 1            | Thiếu trạng thái chặng và danh sách `complianceDossiers[]` (UC-49, BR-048 có); `flight_no`/`ferry_ref` thành một `providerReference`                                 | Hiển thị `currentSegment.status`, từng hồ sơ trong `complianceDossiers[]` (`dossierCode`, `status`, nhãn loại khi `dossierType` khác `null`), `provider.providerReference`                        |
| §3 Tab 2            | `last_updated_by`, `gps_coordinates`, nút [Xem lịch sử chặng] không còn (UC-50 `NOT_USE`, BR-046 không có bảng log chặng) | Chỉ hiển thị `status`, giờ dự kiến/thực tế, `updatedAt`, `note` |
| §4 Segment History  | `[DEPRECATED]` (UC-50 `NOT_USE`) | **Không làm** |
| §7 Tab 4            | GPS gửi 15 giây/lần, không lưu DB (BR-046): không có vệt đường từ BE, tín hiệu/khoảng cách/ETA do FE tính | Uyên làm theo contract mục 7 (xem SCR-F4-007) |
| §5, §6              | `microchip_code` → `microchipNumber`; `passport_no` → `passportNumber`; `gps_coordinates` ⏳ (B-05); `photo_urls` → `photos[]` (hiện tối đa 1, đích 5) | Dùng bảng ánh xạ ở "Quyết định chung"                                                                             |
| §9 Health Log Form  | Thiếu `treatmentProvided`, `medicationGiven` (UC-54 hiển thị); thiếu `generalNote` ("mô tả chi tiết" của UC-52)                                 | Thêm khối "Xử lý tại chỗ" (hai ô tùy chọn) và ô "Mô tả chi tiết tình trạng"                                       |
| §10 Photo Capture   | "Tối đa 5 ảnh", geotag từng ảnh, [Thêm ảnh tiếp], [Bổ sung ảnh / Ghi chú hiện trường] (B-04)                                                    | **Khuyên làm đủ**: tối đa 5 ảnh, mô tả từng ảnh, geotag, [Bổ sung ảnh]; hằng `MAX_PHOTOS = 1` cho tới khi BE xong |
| §11, §12            | Bản ghi `PLANNED` do LM, RC, TS lên lịch (O-F4-08); `CARRIER_HANDOVER`, bên `PROVIDER` chưa tạo được (B-03); `BORDER_HANDOVER` làm được ngay (Driver ↔ Driver, O-F4-22)                                   | Uyên làm đủ 5 loại (trừ `OTHER`); loại nào hiện do `allowedHandoverTypes` của BE quyết định                       |
| §3 Tab 2, §7, §12   | Chưa có popup điểm cuối chặng (HO7), ranh giới miễn biên bản (`handoverRequired = false`, cùng Driver) và giờ ký là mốc chính thức (19/10)  | Làm theo mục G                                                                                                    |
| Toàn bộ             | Screen đặt tên cột theo DB; contract dùng camelCase                                                                                             | Dùng bảng ánh xạ ở "Quyết định chung"                                                                             |

### D. UC cũ hoặc tự lệch nhau (FE làm theo contract)

| UC                     | Nội dung cũ                                                   | Đúng theo                                                                                                       |
| ---------------------- | ------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| UC-49 (Tab 2)          | "các chặng còn lại màu đen"                                   | Theo screen §3: xám nhạt / xanh dương / vàng                                                                    |
| UC-62 (Precondition 1) | Customer ký "qua link xác nhận"                               | Customer ký trên thiết bị của Employee (O-F4-10)                                                                |
| UC-62 (Precondition 3) | Chặng trước phải có `actual_arrival_at` mới tạo được biên bản | Bỏ (O-F4-01); chỉ tin `canCreate` do BE trả                                                                     |
| UC-53, UC-62, BR-045   | Giờ đến do GPS ghi, biên bản chỉ là fallback; mọi ranh giới giữa đều có biên bản | Đổi 19/10: giờ ký biên bản là mốc chính thức, ghi đè giờ GPS (M6); cùng Driver thì miễn biên bản (M2); xem mục G |
| UC-51/52 (NFR)         | Bản ghi bất biến vs sửa/xóa ảnh 30 phút                       | Không có sửa/xóa nào (O-F4-12)                                                                                  |
| UC-53                  | Driver bật chia sẻ vị trí khi "bắt đầu chặng" (UC-50) | Dương làm trang `location-sharing`: bật chia sẻ **thủ công**, gửi GP2 mỗi **15 giây**, không gửi bù khi mất mạng (BR-046) |
| UC-53 (AC-004 và ALT-01) | AC-004 nói nối đoạn mất sóng bằng nội suy, ALT-01 cấm nội suy | Theo BR-046/ALT-01: vẽ tiếp từ điểm có tín hiệu trở lại, **không nối thẳng** qua đoạn mất sóng |

### E. Block ⏳ (DB V8 chưa hỗ trợ) — **vẫn chia việc, làm bằng mock, bật cờ khi BE xong**

Có 7 block (B-03 → B-09); **B-08, B-09 không có việc ở Flow 4** (thuộc Flow 1/3, xem mục F).

| Mã   | Hạng mục                                 | Người làm (feature)         | Việc phải làm ngay                                                                                                                            | Cờ bật khi BE xong                                                |
| ---- | ---------------------------------------- | --------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| B-03 | Bên giao/nhận là đối tác (`PROVIDER`)    | Uyên (`handover`)           | Hỗ trợ đủ `CARRIER_HANDOVER`, bên `PROVIDER` trong nhãn, form, danh sách (`BORDER_HANDOVER` không thuộc B-03: bên giao/nhận là Driver ↔ Driver như `TRANSFER`); bên đối tác nhập `partyName`, `contactName`, `contactPhone` | Tự hiện khi `allowedHandoverTypes` có các loại này (không cần cờ) |
| B-04 | Nhiều ảnh, geotag ảnh, bổ sung ảnh (HL3) | Khuyên (`horse-health`)     | UI tối đa 5 ảnh, mô tả từng ảnh, geotag; nút [Bổ sung ảnh / Ghi chú hiện trường] (HL3 mock); Lightbox nhiều ảnh                               | `MAX_PHOTOS` 1 → 5, `FEATURES.appendPhoto`                        |
| B-05 | Tọa độ GPS lúc kiểm tra sức khỏe         | Khuyên (`horse-health`)     | Lấy `getCurrentPosition`, gửi `latitude`, `longitude` (BE bỏ qua), hiển thị `gpsCoordinates` khi khác `null`. **BA chưa chốt giữ hay bỏ** (làm mức tối thiểu) | `FEATURES.geotag`                                                 |
| B-06 | `RoutePlanRoute.status`                  | Không ai                    | Không có việc FE: BE trả sẵn `PLANNED/IN_TRANSIT/COMPLETED`, cột DB chỉ đổi nguồn dữ liệu                                                  | Không có                                                          |
| B-07 | Hồ sơ pháp lý `MAIN`/`EXTRA`            | Dương (`ongoing-transport`) | Tab 1 hiển thị danh sách `complianceDossiers[]`, nhãn "Bổ sung (quay đầu)" khi `dossierType = EXTRA`; không có ô nhập loại hồ sơ             | Không cần cờ (hiện nhãn khi `dossierType` khác `null`)           |
| B-08 | `TransportPlan` trỏ tới `Location` | Mục F (Flow 3) | Xem mục F, dòng X2–X5 | Không có |
| B-09 | `Booking` lưu toạ độ điểm đi/đến | Mục F (Flow 1) | Xem mục F, dòng X14 | Không có |

**Việc chờ BE nhưng không phải block DB:** tên hub/event WebSocket vị trí (O-F4-20; vị trí xe là cặp long/lat đã chốt). Bán kính geofence đã chốt 500 m, BE tự tính (O-F4-21). Uyên dùng `FEATURES.realtimeStream` (xem L-06).

### F. Việc FE ở Flow 1, 2, 3, 6 do contract Flow 4 đổi — **chưa phân người**

Chi tiết request/response nằm ở mục đầu `api-contract/flow4.md` ("API của flow cũ phải sửa", các mã X). Các việc này **không thuộc ba feature của Flow 4** nên chưa có chủ; cả nhóm chọn người (gợi ý cột cuối theo người đang giữ feature đó). Nhiều dòng có **thay đổi phá FE cũ** nên phải sửa cùng lúc với BE, không thì màn hình hiện tại vỡ.

| Mã | API (Flow) | FE phải đổi | Phá FE cũ? | Gợi ý |
| -- | ---------- | ----------- | ---------- | ----- |
| X14 | Booking B1, B5, B8 (Flow 1) | Màn tạo/sửa Booking **bỏ dropdown nước/tỉnh/thành phố** (`country-state-city`, danh sách EU viết cứng) và **thêm map cho Customer chọn điểm đi, điểm đến**, gọi cùng Geoapify (`reverseGeocodeGeoapify` như trang tạo route). Gửi thêm `originLatitude`, `originLongitude`, `destinationLatitude`, `destinationLongitude`; địa chỉ chữ và nước lấy từ kết quả Geoapify. Hiển thị lại 4 field này ở chi tiết/sửa Booking (`null` với Booking cũ). Xử lý `400 INVALID_COORDINATES` | Có (form Booking) | Chưa phân |
| X2 | TP1 `POST /bookings/{id}/transport-plans` (Flow 3) | Form LM tạo Transport Plan thêm hai ô chọn **điểm đi/điểm đến theo `Location`** (tuỳ chọn; để trống thì BE tự khớp theo toạ độ Booking). ⏳ B-08 | Không | Dương (`transport-plan`) |
| X3, X5 | TP3, AB2 (Flow 3) | **`complianceDossier` (object) đổi thành `complianceDossiers[]`** (`MAIN` trước, `EXTRA` sau; sidebar TS của AB1 giữ một object). Dùng `originLocation`/`destinationLocation` (`locationId`) cho trang tạo/sửa RoutePlan thay vì khớp địa chỉ chữ: **sửa lỗi "origin/destination could not be matched to valid map locations"** (`route-plan/api-adapters.ts`); khi hai field là `null` (B-08 chưa xong) cho RC **tự chọn `Location`** thay vì ném lỗi. Object `booking` có thêm 4 field toạ độ | **Có** (`complianceDossier`) | Dương (`transport-plan`), Khuyên (`route-plan`) |
| X4 | TP4 `PUT /transport-plans/{id}` | Thêm hai ô chọn `originLocationId`, `destinationLocationId` để LM sửa điểm đi/đến sau khi tạo plan | Không | Dương |
| X13 | RP1, RP4, EC2 (Flow 3) | Form lập BACKUP: mỗi chặng có `routeType` (`PRIMARY` cho chặng sao chép từ primary, `BACKUP` cho đoạn rẽ; bắt buộc có ít nhất một chặng `BACKUP`). **Bỏ `replacesSequenceNo`**; hiển thị `branchLocation` (điểm rẽ) và `branchSequenceNo`. Xử lý `422 BACKUP_NOT_ANCHORED` (hai đầu phải trùng primary), `422 BACKUP_SEGMENT_MISMATCH`, `409 IDENTICAL_CONTINGENCY_ROUTE` | Có (`replacesSequenceNo`) | Khuyên (`route-plan`) |
| X7 | RP7 (Flow 3) | Sau khi TS xác nhận PRIMARY, các BACKUP `DRAFT` tự thành `CONFIRMED` (response `confirmedBackupRoutePlanIds`): làm mới danh sách RoutePlan. Với RETURN: response có `complianceDossier` (`EXTRA`) và `customerUploadEnabled = true` | Không | Khuyên / TS |
| X8, X9 | EC2, EC3 (Flow 3) | LM duyệt RETURN: response `complianceDossier` là hồ sơ `EXTRA` mới (không còn là `MAIN` quay về `DRAFT`). Nút kích hoạt RETURN (EC3) xử lý `422 RETURN_DOSSIER_NOT_APPROVED` (chờ `EXTRA` được duyệt). ⏳ B-07: tới khi DB xong, EC2 RETURN + APPROVE trả `422 EXTRA_DOSSIER_NOT_SUPPORTED` | Có (nội dung `complianceDossier`) | Khuyên / LM |
| X10, X11, X12 | D1, D2, D7, K1 (Flow 2) | **D1: `value` từ một object đổi thành `items[]`** (`MAIN` + `EXTRA`; Customer không thấy `DRAFT`): màn kiểm tra hồ sơ của Booking/Transport phải hiển thị danh sách. Mọi response hồ sơ có thêm `dossierType`, `transportId`. Khi có Return, TS **không** thao tác `MAIN` (đã `APPROVED`), làm việc trên `EXTRA`; upload chỉ Customer | **Có** (D1) | Chưa phân (Flow 2) |
| X15 | IV1–IV12 (Flow 6), EC1 (Flow 3) | **Chỉ VND, số nguyên** (SePay không hỗ trợ EUR và số thập phân): bỏ bộ chọn tiền tệ ở form hóa đơn (IV2, IV3), ghi nhận thanh toán (IV8) và yêu cầu đổi lộ trình (EC1); **bỏ field `currency` khỏi request**; ô tiền chỉ nhận chữ số (không dấu thập phân, `step = 1`); hiển thị VND có dấu phân cách hàng nghìn; `quantity` hóa đơn là số nguyên (O-F4-35). Bỏ xử lý `CURRENCY_MISMATCH` | **Có** (request không còn `currency`) | Chưa phân (Flow 6) |

Mọi dòng ⏳ (B-07, B-08, B-09) làm theo mock-first và cờ riêng như phần Flow 4. Các điểm BE còn nợ (O-F4-33 xe đã qua điểm rẽ, O-F4-34 khớp `Location` theo toạ độ) **không đổi giao diện**; FE cứ làm theo contract hiện tại.

### G. Đổi nghiệp vụ 19/10: mốc thời gian chặng, miễn biên bản, popup điểm cuối chặng (M1–M9)

Chi tiết ở mục "Đổi nghiệp vụ mốc thời gian chặng & bàn giao" đầu `api-contract/flow4.md` (quy tắc M1–M9), API mới **HO7**, GP2 (trả thêm `arrival`), OT4 (`HandoverBoundary` thêm `handoverRequired`, `arrivalAt`). O-F4-36 → O-F4-40 đã chốt 19/10 (O-F4-38: HO7 gửi toạ độ chỉ để BE kiểm 500 m, không lưu; không lưu nguồn giờ).

**Quy tắc FE cần biết (BE tính, FE chỉ hiển thị):**

- Mọi chặng đều có `actualDepartureAt`/`actualArrivalAt`. **Giờ ký biên bản (HO5) là mốc chính thức**: giờ đến của chặng trước = giờ đi của chặng sau = giờ ký (ranh giới cần biên bản không có giờ GPS hay giờ Driver ghi trước). Sau mỗi HO5, HO7 FE **làm mới OT4, OT3** (giờ có thể đã đổi).
- **Biên bản là cổng giữa hai chặng có đổi người tiếp nhận:** hai bên ký rồi bấm hoàn tất thì chặng sau mới mở. Chưa `COMPLETED` thì chặng cũ chưa kết thúc (vẫn "Đang di chuyển") và chặng sau chưa bắt đầu (`PLANNED`, `actualDepartureAt = null`); FE có thể gắn nhãn "Chờ bàn giao" lên thẻ chặng sau khi `existingHandover` chưa `COMPLETED` (chỉ hiển thị, không tự mở/đóng chặng). Giờ hoàn tất biên bản vừa là giờ kết thúc chặng cũ vừa là giờ bắt đầu chặng mới.
- **Vòng đời biên bản (Tab 5 là nơi chính):** Driver/Escort được phân công **tự tạo được** (HO3 `startNow = true` → `IN_PROGRESS` ngay), không cần chờ ai lên lịch; LM, RC, TS **có thể** lên lịch trước (`PLANNED`, không bắt buộc, TS chỉ lên lịch được) để giúp Driver, khi đó Driver bấm **[Bắt đầu]** (HO4) → `IN_PROGRESS` → nhập kiểm đếm (sức khỏe ngựa, chứng từ, thiết bị, sai lệch) → hai bên ký → bấm **[Hoàn tất]** (HO5) → `COMPLETED`. **[Hoàn tất] chỉ bật khi đủ hai chữ ký và thiết bị còn trong 500 m** quanh điểm bàn giao (FE tính từ `geofence`, BE kiểm lại, `422 NOT_IN_HANDOVER_RADIUS`). `PLANNED` chưa có form hoàn tất và không hoàn tất thẳng được. Popup ở điểm cuối chặng chỉ gợi ý.
- **Cùng một Driver chạy liền hai chặng thì không có biên bản** (`handoverRequired = false`, `allowedHandoverTypes = []`, `canCreate = false`). Biên bản chỉ sinh khi bàn giao giữa hai người khác nhau. `PICKUP`, `DELIVERY` luôn có biên bản; ranh giới sang/từ chặng thuê ngoài luôn có biên bản.
- Xe vào bán kính 500 m: GP2 trả `value.arrival` để FE mở popup, **một** lựa chọn theo `arrival.handoverRequired`, không hiện cả hai. **Một Driver đi xuyên suốt (`handoverRequired = false`):** GP2 tự ghi giờ đến **tạm** và trả `arrival` đúng **một lần**; popup **nhắc cập nhật giờ đến**; Driver bấm khi còn trong 500 m thì giờ lúc bấm thay giờ GPS, và giờ đến chặng trước = giờ đi chặng sau (cùng một giá trị, đồng bộ với biên bản). Popup **tự biến mất khi xe sắp ra khỏi 500 m**, trước đó hiện thông báo kèm thanh đếm ngược; Driver đóng popup hoặc không bấm gì thì giờ GPS đã ghi lúc vào 500 m là giờ chính thức (để giờ không lệch khi Driver quên rồi cập nhật muộn). **Bắt buộc biên bản (`handoverRequired = true`, gồm đầu và cuối chuyến):** **GPS không ghi giờ gì** (`arrival.arrivalAt = null`), `arrival` được trả ở mọi lần gọi khi xe còn trong 500 m nên FE tự chỉ mở popup **một lần** cho mỗi `fromRoutePlanRouteId`; popup chỉ **gợi ý** tạo biên bản; Driver lỡ đóng popup vẫn tạo được ở **Tab 5 Handover** (hoặc thẻ chặng Tab 2).
- `segment.status` theo M9: `IN_TRANSIT` cho tới khi có giờ đến; ranh giới cần biên bản chỉ có giờ đến sau khi ký (HO5).

| Mã | Việc | Người | Chi tiết |
| -- | ---- | ----- | -------- |
| G1 | **Popup điểm cuối chặng** (trang `location-sharing`) | Dương | Mở khi GP2 trả `arrival` khác `null`: `handoverRequired = false` thì BE chỉ trả một lần lúc vào 500 m; `handoverRequired = true` thì BE trả ở mọi lần gọi trong 500 m, FE tự dedupe theo `fromRoutePlanRouteId` (mỗi ranh giới một lần). Chỉ hiện **một** loại popup theo `handoverRequired`. Không lưu bền, tải lại trang là mất. `arrival` có `location` (điểm cuối chặng), `radiusMeters` (500) để FE tự tính khoảng cách (Haversine) từ mỗi điểm `watchPosition`, và `existingHandover`. **Một Driver đi xuyên suốt (`handoverRequired = false`):** popup nhắc cập nhật giờ đến, hiện giờ GPS `arrival.arrivalAt`, nút **[Cập nhật giờ đến]** (HO7, gửi toạ độ hiện tại; thành công thì giờ đến chặng trước và giờ đi chặng sau cùng đổi thành một giá trị) và **[Đóng]** (giữ giờ GPS). Popup **tự biến mất khi xe sắp ra khỏi bán kính**: khi xe đang rời đi và cách ≥ `ARRIVAL_WARN_METERS` (đề xuất 400 m) thì chuyển thành thông báo "Giờ đến sẽ được cập nhật mặc định khi xe rời khu vực kết thúc chặng này" kèm **thanh đếm ngược theo giây ước tính** (quãng đường còn lại tới `radiusMeters` ÷ tốc độ hiện tại từ `coords.speed`, hoặc suy từ hai điểm liền nhau; xe đứng yên thì không đếm, popup giữ nguyên); tới `radiusMeters` thì biến mất, giữ giờ GPS (O-F4-39). `409 ARRIVAL_LOCKED` cũng đóng popup. **Bắt buộc biên bản (`handoverRequired = true`):** popup chỉ là **gợi ý**, nút theo `arrival.existingHandover`: `null` → **[Tạo biên bản bàn giao]** (mở `.../handovers/new?...` của Uyên); `PLANNED` (LM/RC/TS đã lên lịch) → **[Bắt đầu bàn giao]** (mở `.../handovers/{id}`, nơi bấm HO4); `IN_PROGRESS` → **[Mở biên bản]**; kèm nút **[Đóng]**. Không có nút HO7, không đếm ngược. Đóng thì Tab 5 Handover vẫn là nơi chính để tạo/bắt đầu. Không có nút cập nhật giờ đến ở nơi nào khác |
| G2 | Lỗi HO7 | Dương | `409 ARRIVAL_LOCKED` hoặc `422 NOT_IN_ARRIVAL_RADIUS` (đã ra khỏi 500 m): đóng popup, thông báo "Đã rời quá 500 m, hệ thống giữ giờ GPS", không thử lại. `422 HANDOVER_REQUIRED` (chuyển sang nút tạo biên bản), `409 SEGMENT_NOT_STARTED`, `404 SEGMENT_NOT_FOUND`, `403 FORBIDDEN`, `409 INVALID_TRANSPORT_STATUS` hiển thị `message`. Xử lý theo `errorCode`. Thành công thì đóng popup và làm mới OT4, OT3 |
| G3 | `handover`: vòng đời và ranh giới miễn biên bản | Uyên | Không có nút tạo cho ranh giới `canCreate = false`. Tạo theo `createModes`: `START_NOW` → [Bắt đầu ngay] (HO3 `startNow = true`); `SCHEDULE` → chọn `plannedHandoverAt` rồi [Lên lịch] (`startNow = false`); TS chỉ thấy `SCHEDULE`. Biên bản `PLANNED` (từ danh sách hoặc từ popup) chỉ có nút **[Bắt đầu xử lý]** (HO4, Driver/Escort); chưa có form kiểm đếm. Biên bản `IN_PROGRESS`: form kiểm đếm + hai chữ ký + **[Hoàn tất]** (HO5 gửi thêm `latitude`, `longitude` từ `getCurrentPosition`); nút chỉ bật khi đủ chữ ký và khoảng cách tới `geofence` ≤ `radiusMeters`, ngoài bán kính hiện "Bạn chưa ở trong 500 m quanh điểm bàn giao (còn X m)"; xử lý `422 NOT_IN_HANDOVER_RADIUS`. HO3, HO5 trả `422 HANDOVER_NOT_REQUIRED` (link cũ tới ranh giới cùng Driver): hiển thị `message` rồi về Tab 2. Form hoàn tất nhắc "Giờ bấm Hoàn tất là giờ kết thúc chặng trước và bắt đầu chặng sau, thay giờ GPS đã ghi"; sau HO5 làm mới OT4/OT3 |
| G4 | Chi tiết biên bản | Uyên | "Giờ bàn giao" hiển thị `actualHandoverAt` (= giờ ký). Không đổi bố cục |
| G5 | **Tab 5 "Handover"** trong thanh tab của Ongoing Transport | Dương, Uyên, Khuyên (mỗi người thêm một mục vào `TransportTabs` của feature mình) | Thêm tab thứ 5 **"Handover"** cho cả ba audience, mở trang danh sách biên bản của Uyên (`SCR-F4-011`): `admin` `/admin/ongoing-transports/{transportId}/handovers`, `crew` và `customer` tương ứng. Thanh tab: 4 mục (`crew`: Tổng quan, Track đường đi, Track sức khỏe, Handover) hoặc 5 mục (`admin`, `customer`: thêm GPS). **Đây là khu vực chính để tạo/bắt đầu biên bản:** LM, RC, TS lên lịch `PLANNED` ở đây, Driver/Escort bấm [Bắt đầu] ở đây; popup chỉ là gợi ý. Customer chỉ xem (BE lọc `PICKUP`/`DELIVERY`). Nút chỉ theo `canCreate`, `createModes`, `availableActions` |

**Mock-first:** BE chưa có HO7, `arrival` của GP2, hai field mới của OT4 (`handoverRequired`, `arrivalAt`). Dương dựng bằng `mock/` và cờ `FEATURES.segmentArrival` trong `location-sharing/constants.ts` (và cờ cùng tên trong `ongoing-transport/constants.ts` cho hai field mới của OT4): `false` → adapter mock cùng shape contract. Khi BE chưa trả field mới, FE coi `handoverRequired ?? true`, `arrival ?? null`; mock của `arrival` có đủ `location` và `radiusMeters`. Uyên không cần cờ riêng (chỉ thêm một mã lỗi và dòng nhắc). Khuyên không có việc.

---

### Quyết định chung cho cả ba người

- **Ba feature độc lập, không import chéo.** Không import component, hook, hằng, kiểu dữ liệu, service, schema của feature khác. Cần cái gì thì **viết lại trong feature của mình** (trùng lặp vài chục dòng là chấp nhận được; conflict thì không). Được dùng chung duy nhất: thư viện bên ngoài, `shared/components/ui`, `shared/components/common`, `shared/components/map`, `shared/layouts`, `lib/*` **có sẵn trong repo và không ai sửa**.
- **API contract là nguồn chuẩn cho field, enum, endpoint** (`api-contract/flow4.md`). UC và screen chỉ dùng để dựng giao diện và luồng.
- **Enum dùng đúng giá trị DB V8, không tự thêm.** Mỗi feature có file hằng riêng chứa **phần enum mình cần** (kể cả khi trùng với feature khác): `horse-health/constants.ts` (`horse_health_log_type`, `horse_health_status`, `hydration_status`), `handover/constants.ts` (`handover_type`, `handover_status`, `handover_party_type`, kèm `PROVIDER` định sẵn ⏳ B-03), `ongoing-transport/constants.ts` (`transport_status` tập `READY, IN_TRANSIT, COMPLETED`, `route_type`, `incident_category`, `incident_status`, `segment.status`). Không ai so sánh chuỗi `"CRITICAL"`, `"COMPLETED"`… rải rác trong component.
- **Nút hành động chỉ theo cờ BE trả:** `handoverBoundaries[].canCreate`, `handoverRequired`, `allowedHandoverTypes`, `HandoverRecord.availableActions` (`START`, `COMPLETE`, `CANCEL`), `canViewGpsTab`, `effects.canReportIncident`. FE không tự suy từ role + status. Đây không phải enum DB mà là khái niệm của API.
- **Audience theo nhóm route, không theo role rải rác.** Mỗi trang nhận `audience` ∈ `"admin"` (LM, RC, TS), `"crew"` (DRIVER, ESCORT), `"customer"` do file `routes.tsx` của feature đó truyền vào. Dữ liệu ẩn cho Customer do BE lọc, FE không tự lọc.
- **Không tự kiểm tra quy tắc nghiệp vụ nặng:** quyền theo chặng, cặp chặng hợp lệ, ngưỡng sinh hiệu, trạng thái Transport, chữ ký bắt buộc ở server. FE chỉ validate dạng dữ liệu (bắt buộc, độ dài, kiểu số, ảnh ≤ 10 MB, chữ ký ≤ 200 KB, `cancellationReason` ≥ 10 ký tự) rồi hiển thị `errorCode`/`message`/`errors[]` từ BE. **Xử lý lỗi theo `errorCode`, không rẽ nhánh theo HTTP status.**
- **Server tính, FE chỉ hiển thị:** `status` chặng, `isCurrent`, `displayOrder`, `horseHealthSummary`, `etaAt`, `effects`, `serverTime`. FE không tự tính tiến độ. Ngoại lệ riêng Tab GPS: FE tự tính tín hiệu (`LIVE/DELAYED/LOST`), vệt đường, khoảng cách còn lại và ETA theo vị trí xe (O-F4-18, O-F4-25).
- **Chống ghi đè biên bản:** giữ `updatedAt`, gửi lại thành `lastUpdatedAt` ở HO5, HO6; `409 HANDOVER_MODIFIED` → hộp thoại "Please reload the page" rồi tải lại.
- **Polling:** `refetchInterval` 30 giây cho Tab Overview/Route/Health đang mở; Tab GPS nhận điểm xe qua WebSocket sau một lần GP1 (không polling; cờ `realtimeStream` xem L-06); tắt khi `document.hidden`. Mất mạng (crew): giữ dữ liệu cũ + thanh vàng "Đang hiển thị dữ liệu đã lưu lúc [HH:mm]…" dùng `serverTime` của lần tải gần nhất (UC-49 EXC-01).
- **Không thêm thư viện mới** (không sửa `package.json`/lockfile): chữ ký dùng `<canvas>` thuần, nén ảnh bằng `canvas.toBlob`, bản đồ dùng `shared/components/map` (maplibre + Geoapify) hiện có. Cần thêm thư viện thì cả nhóm chọn **một** người sửa, không ba người.
- **Mobile-first cho crew (Driver/Escort):** nút ≥ 60 × 60 px (vùng bấm ≥ 48 × 48 px), cỡ chữ ≥ 16 px, độ tương phản cao, **không animation**, trường số dùng `inputMode="decimal"`/`numeric`. Màu trạng thái luôn đi kèm biểu tượng + nhãn chữ (UC-54 NFR).
- **Mỗi feature có `mock/` riêng** để dựng giao diện khi API chưa sẵn sàng; không dùng chung mock.
- **Hạng mục ⏳ làm mock-first với cờ riêng của feature.** Mỗi `constants.ts` xuất một đối tượng `FEATURES` (ví dụ `{ appendPhoto: false }`). Cờ `false` → `services.ts` gọi adapter mock cùng shape contract; cờ `true` → gọi API thật. Field ⏳ trong request cứ gửi (BE bỏ qua). Khi BE báo xong chỉ đổi cờ, không sửa component. Cờ không được đọc từ feature khác.
- Nhánh và tiêu đề PR theo `RULESET.md` (`feat/`, không dùng `feature/`).

**Ánh xạ tên UC/screen → contract:**

| UC/screen               | Contract                            | UC/screen                | Contract                                   |
| ----------------------- | ----------------------------------- | ------------------------ | ------------------------------------------ |
| `horse_health_log_type` | `logType`                           | `microchip_code`         | `horse.microchipNumber`                    |
| `horse_health_status`   | `healthStatus`                      | `passport_no`            | `horse.passportNumber`                     |
| `hydration_status`      | `hydrationStatus`                   | `checked_by`             | `checkedBy.fullName`                       |
| `photo_urls`            | `photos[].photoUrl` (hiện tối đa 1) | `latest_note`            | `latestLog.latestNote`                     |
| `latest_location`       | `latestLog.locationDescription`     | `latest_checked_at`      | `latestLog.checkedAt`                      |
| `flight_no`/`ferry_ref` | `provider.providerReference`        | `segment_status`         | `status` (`PLANNED/IN_TRANSIT/COMPLETED`) |
| `route_plan_type`       | `routeType`                         | `current_segment`        | `currentSegment`                           |
| `active_incident_count` | `activeIncidentCount`               | `horse_count`            | `horseCount`                               |
| `departure_at`          | `departureAt`                       | `eta`                    | `etaAt`                                    |
| `handover_code`         | `handoverCode`                      | `from_party_name`        | `from.partyName`                           |
| `sender_signature_url`  | `senderSignatureUrl`                | `receiver_signature_url` | `receiverSignatureUrl`                     |
| `horse_condition_note`  | `horseConditionNote`                | `cancellation_reason`    | `cancellationReason`                       |
| `planned_handover_at`   | `plannedHandoverAt`                 | `actual_handover_at`     | `actualHandoverAt`                         |

---

## 1. Cách chia tổng thể

| Thành viên | Feature                                  | Phạm vi dễ hiểu                                                                                                                                                                                                                                                                                                                                        |
| ---------- | ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Uyên**   | `handover` + `live-tracking`             | UC-62: danh sách biên bản, form hoàn tất (chữ ký e-POD), chi tiết, hủy, `BORDER_HANDOVER` (Driver ↔ Driver, như `TRANSFER`) và hai loại bàn giao ngoài công ty ⏳ (`CARRIER_HANDOVER`, bên `PROVIDER`). UC-53 phía **xem**: Tab 4 GPS (xe chạy thật qua GP1 + WebSocket, FE tự vẽ vệt đường, tính tín hiệu, khoảng cách còn lại, ETA). Tự nối route hai feature của mình |
| **Dương**  | `ongoing-transport` + `location-sharing` | UC-49: danh sách chuyến, Tab Tổng quan (kèm danh sách hồ sơ pháp lý), Tab Track đường đi (kèm nút sang biên bản). UC-53 phía **gửi**: Driver bật chia sẻ vị trí, gửi 15 giây/lần. Điểm vào: menu sidebar "Ongoing Transports", hai link ở Transport Plan Details (Dương sở hữu `transport-plan`), link "Tracking" ở Booking Details. Tự nối route |
| **Khuyên** | `horse-health`                           | UC-51, 52, 54: Home di động Escort/Driver (UC-51 AC-001), form ghi nhật ký, chụp nhiều ảnh + geotag, bổ sung ảnh ⏳, Tab Track sức khỏe, lịch sử kiểm tra + chi tiết. Đưa Driver/Escort về `/crew` sau đăng nhập. Tự nối route                                                                                                                         |

Luồng nối giữa các feature (chỉ bằng URL, không bằng code):

```text
Dương                                   Khuyên                          Uyên
ongoing-transport, location-sharing     horse-health                    handover, live-tracking

Danh sách chuyến ─► Tab Tổng quan       Home /crew ─► [Xem chặng] ────► (Dương) /crew/transports/:id
Tab Track đường đi ─► thẻ chặng         Home ─► [Ghi nhận trạng thái]   Danh sách / Form / Chi tiết biên bản
   └ "Create / Xem biên bản" ──────────────────────────────────────────► /handovers/new?..., /handovers/:id
                                        Tab Track sức khỏe              Tab 4 GPS (xem bản đồ)
location-sharing (Driver gửi vị trí) ◄─ Home (Driver) nút [Chia sẻ vị trí]
Transport Plan Details ─ link ─► /handovers (Uyên)
```

### Phân công theo use case để đưa lên board

| Module   | Use case | Tên use case                                                                   | FE phụ trách              | Feature             |
| -------- | -------- | ------------------------------------------------------------------------------ | ------------------------- | ------------------- |
| Journey  | `UC-49`  | View Transport Journey Progress (gồm danh sách chuyến)       | **Dương**                 | `ongoing-transport` |
| Journey  | `UC-53`  | Track Real-time Location — phía **Driver gửi vị trí** (gửi 15 giây/lần) | **Dương**                 | `location-sharing`  |
| Journey  | `UC-53`  | Track Real-time Location — phía **xem bản đồ** Tab 4 (WebSocket)  | **Uyên**                  | `live-tracking`     |
| Journey  | `UC-51`  | Record Horse Health Log (gồm Home Escort/Driver)                               | **Khuyên**                | `horse-health`      |
| Journey  | `UC-52`  | Add Horse Condition Notes and Photos                                           | **Khuyên**                | `horse-health`      |
| Journey  | `UC-54`  | View Horse Health Status & History                                             | **Khuyên**                | `horse-health`      |
| Handover | `UC-62`  | Process Route Leg Handover Record                                              | **Uyên**                  | `handover`          |
| —        | `UC-50`  | Update Leg Status                                                              | **Không làm** (`NOT_USE`) | —                   |

### 1. Cấu trúc thư mục đề xuất

```text
src/features/
├── ongoing-transport/        # Dương   (UC-49)
│   ├── components/           # TransportTabs, SegmentCard, IncidentList, HealthSummary…
│   ├── hooks/
│   ├── mock/
│   ├── pages/
│   ├── constants.ts          # enum DB cần dùng, nhãn, màu, FEATURES
│   ├── types.ts
│   ├── schemas.ts
│   ├── services.ts
│   ├── routes.tsx            # xuất mảng route tuyệt đối của feature
│   └── index.ts
├── location-sharing/         # Dương   (UC-53 phía Driver gửi vị trí; cùng cấu trúc, nhỏ)
├── live-tracking/            # Uyên    (UC-53 phía xem bản đồ Tab 4; cùng cấu trúc, nhỏ)
├── horse-health/             # Khuyên  (UC-51, 52, 54; cùng cấu trúc; thêm utils/image.ts, utils/geolocation.ts)
└── handover/                 # Uyên    (UC-62; cùng cấu trúc; thêm components/SignatureCanvas.tsx)
```

Mỗi `routes.tsx` xuất **một mảng `RouteObject[]` gồm các route tuyệt đối, tự mang guard và layout của chính feature** (không có route cha dùng chung giữa các feature, nên không ai phải chờ ai):

```ts
// src/features/horse-health/routes.tsx (ví dụ)
export const horseHealthRoutes: RouteObject[] = [
  { path: "/admin/ongoing-transports/:transportId/health", element: <ProtectedRoute allowedRoles={[...LM, RC, TS]}><AdminLayout><HealthTabPage audience="admin" /></AdminLayout></ProtectedRoute> },
  { path: "/crew/transports/:transportId/health", element: <ProtectedRoute allowedRoles={["DRIVER", "ESCORT"]}><CrewShell><HealthTabPage audience="crew" /></CrewShell></ProtectedRoute> },
  { path: "/bookings/:bookingId/transports/:transportId/health", element: <ProtectedRoute allowedRoles={["CUSTOMER"]}>…</ProtectedRoute> },
  // …
]
```

**Mỗi người tự nối vào `router.tsx` bằng đúng một dòng cho mỗi feature của mình** (ví dụ `...horseHealthRoutes`) trong danh sách route cấp cao nhất. Mỗi feature có thể có `CrewShell` riêng (header + nút quay lại, không animation) trong `components/` của mình; **không** dùng chung layout crew. Đường dẫn là bảng 1.1; phần `ProtectedRoute`/`AdminLayout` dùng đúng như nhóm `transportPlans` đang làm.

---

## 2. Uyên — Features `handover` (UC-62) và `live-tracking` (UC-53, phía xem)

### Phạm vi công việc

1. Danh sách biên bản bàn giao của một chuyến, có lọc `handoverType`, `status` (screen §11).
2. Màn hình bắt đầu / tạo biên bản: nhận `handoverType`, `fromRoutePlanRouteId`, `toRoutePlanRouteId` từ query, xác nhận rồi gọi HO3.
3. Form hoàn tất biên bản: thông tin các bên (sửa snapshot), kiểm đếm tình trạng ngựa / giấy tờ / thiết bị, sai lệch, **hai khung chữ ký e-POD**, [Hoàn tất bàn giao], [Hủy mốc bàn giao] (screen §12).
4. Chi tiết biên bản chỉ đọc sau `COMPLETED`/`CANCELLED` (screen §13), cho cả ba audience.
5. **Các loại bàn giao với bên ngoài** (`CARRIER_HANDOVER`, bên `PROVIDER`, ⏳ B-03). `BORDER_HANDOVER` **không** phải bên ngoài: cửa khẩu hay trạm kiểm dịch vẫn là Driver ↔ Driver (O-F4-22), hiện cùng `TRANSFER` ở ranh giới giữa: làm sẵn nhãn, form, danh sách; hiện khi BE đưa vào `allowedHandoverTypes`.
6. **Tab GPS** (screen §7, UC-53 phía xem, feature `live-tracking`): chỉ Desktop (`admin`, `customer`); bản đồ bằng `shared/components/map`; lộ trình quy hoạch + vị trí xe thật từ GP1, điểm mới qua WebSocket; FE tự vẽ vệt đường từ các điểm nhận được, tính tín hiệu GPS, khoảng cách còn lại và ETA (Geoapify).

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 62: Xử lý biên bản bàn giao chặng hành trình.
- Trường hợp sử dụng 53: Theo dõi vị trí thực tế — **phía xem bản đồ** (Tab 4). Phía Driver gửi vị trí là của Dương (`location-sharing`).

### Màn hình phụ trách

| Mã màn hình  | Màn hình                                                        | Công việc chính                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| ------------ | --------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `SCR-F4-011` | Tab 5: Handover Record List (screen §11)                               | Bảng `sequenceNo`, `handoverCode`, `handoverType`, `fromPartyName` → `toPartyName`, `locationName`, `status` (badge), `plannedHandoverAt`, `actualHandoverAt`; lọc `handoverType`, `status`; nhấn dòng → chi tiết. Nút **[+ Create Handover Record]** chỉ cho `audience ∈ {admin (LM, RC, TS), crew}` và chỉ khi có ranh giới `canCreate = true`; mở bộ chọn ranh giới (mục dưới)                                                                                                                                                                                                                                                                                                                          |
| `SCR-F4-012` | Handover Record Form (screen §12)                               | **Bước bắt đầu** (`.../handovers/new`): hiển thị loại, hai chặng, địa điểm từ query/OT4 rồi nút **[Bắt đầu bàn giao]** gọi HO3 (`startNow = true`); `409 HANDOVER_ALREADY_EXISTS` → chuyển sang bản ghi hiện có. **Bước hoàn tất** (`.../handovers/:id` khi `availableActions` có `COMPLETE`): nhập `horseConditionNote`, `documentHandoverNote`, `equipmentHandoverNote` (bắt buộc), `discrepancyNote` (tùy chọn), sửa snapshot `from`/`to`, **hai canvas chữ ký** (bên giao / bên nhận, phân biệt màu, tối thiểu 300 × 150 px, nút **[Xóa chữ ký để ký lại]**), gửi HO5 `multipart` kèm `latitude`, `longitude` (nút Hoàn tất chỉ bật khi đủ hai chữ ký và thiết bị trong `geofence.radiusMeters` quanh điểm bàn giao); `PLANNED` chỉ có nút **[Bắt đầu xử lý]** (HO4) và chưa có form kiểm đếm; nút **[Hủy mốc bàn giao]** (HO6) khi `availableActions` có `CANCEL` |
| `SCR-F4-007` | Tab 4: Real-time GPS Track (screen §7), feature `live-tracking` | Chỉ `admin` và `customer`; `crew` không có route. Bản đồ bằng `shared/components/map`: đường quy hoạch từ `plannedRoute.segments` (FE vẽ đường qua Geoapify như Flow 3), điểm dừng kế tiếp, `etaAt`, `plannedRemainingDistanceKm`. `truck` (xe có mũi tên hướng, nhấp nháy khi `LIVE`) lấy từ GP1 rồi cập nhật bằng điểm WebSocket (cờ `FEATURES.realtimeStream = false` thì gọi lại GP1 mỗi 15 giây). **FE tự tính:** vệt đường nét đứt xanh nhạt (nối các điểm nhận được từ lúc mở Tab, không nối thẳng qua đoạn mất sóng), `gpsSignal` (xanh/vàng/xám + thời điểm), khoảng cách còn lại và ETA (HUD nổi, Geoapify). Zoom in/out. Customer: không ghi chú nội bộ. Có thanh tab (`TransportTabs`)                                                                                                                        |
| `SCR-F4-013` | Handover Record Detail (screen §13)                             | Chỉ đọc: thông tin chung, các bên, chặng liên quan, kiểm đếm, ảnh hai chữ ký, `cancelledAt`/`cancellationReason` nếu `CANCELLED`. Customer chỉ thấy `PICKUP`/`DELIVERY` (BE lọc)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |

### Giao diện lập trình phụ trách

| Hành động                         | Phương thức và đường dẫn                                    | Role                      |
| --------------------------------- | ----------------------------------------------------------- | ------------------------- |
| HO1 Danh sách biên bản            | `GET /api/v1/transports/{transportId}/handover-records`     | LM, RC, TS, DRV, ESC, CUS |
| HO2 Chi tiết biên bản             | `GET /api/v1/handover-records/{handoverRecordId}`           | như trên                  |
| HO3 Tạo biên bản                  | `POST /api/v1/transports/{transportId}/handover-records`    | LM, RC, TS (TS chỉ lên lịch), DRV, ESC |
| HO4 Bắt đầu xử lý `PLANNED`       | `POST /api/v1/handover-records/{handoverRecordId}/start`    | LM, RC, DRV, ESC          |
| HO5 Hoàn tất bàn giao (multipart) | `POST /api/v1/handover-records/{handoverRecordId}/complete` | LM, RC, DRV, ESC          |
| HO6 Hủy mốc bàn giao              | `POST /api/v1/handover-records/{handoverRecordId}/cancel`   | LM, RC                    |
| GP1 Dữ liệu bản đồ (Tab 4)        | `GET /api/v1/transports/{transportId}/tracking`             | LM, RC, TS, CUS           |
| Luồng vị trí realtime             | WebSocket theo chuyến (tên hub/event do BE chốt, O-F4-20)   | LM, RC, TS, CUS           |

Uyên còn **đọc** OT4 `GET /api/v1/transports/{transportId}/segments` bằng một hàm GET riêng trong `handover/services.ts`, chỉ để lấy `handoverBoundaries[]` cho bộ chọn ranh giới của nút **[+ Create Handover Record]** ở màn danh sách (Dương cũng gọi OT4 ở feature của Dương; hai bên không chia sẻ code, chỉ trùng một lời gọi đọc).

### File thuộc quyền sở hữu của Uyên

```text
src/features/handover/**                 # gồm routes.tsx của feature
src/features/live-tracking/**            # gồm routes.tsx của feature
src/app/router.tsx                       # chỉ thêm 2 dòng ...handoverRoutes, ...liveTrackingRoutes
src/app/route-config.ts                  # chỉ thêm tiêu đề header cho các trang của hai feature trên
```

Uyên **không cần sidebar** và không sửa trang nào ngoài hai feature của mình: danh sách biên bản là **Tab 5 "Handover"** của thanh tab (vào từ thanh tab, từ Tab Track đường đi và từ Transport Plan Details bằng link của Dương), Tab GPS vào từ thanh tab. Trang crew của `handover` dùng `CrewShell` do Uyên tự viết trong `handover/components/`. Nếu `router.tsx`/`route-config.ts` conflict khi merge thì chỉ là các dòng thêm, ghép lại.

### Điều kiện hoàn thành của feature `handover`

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công ở mọi màn hình.
- Danh sách: `items: []` hiển thị empty state; Customer không thấy nút tạo; TS chỉ thấy chế độ [Lên lịch] (`createModes = ["SCHEDULE"]`), không có [Bắt đầu]/[Hoàn tất].
- Bắt đầu: chỉ cho chọn loại có trong `allowedHandoverTypes` của ranh giới (hiện `PICKUP`/`TRANSFER`/`BORDER_HANDOVER`/`DELIVERY`; `CARRIER_HANDOVER` tự xuất hiện khi BE bật, B-03). `BORDER_HANDOVER` giống `TRANSFER`: không có bên ngoài. Với loại có đối tác, bên ngoài nhập `partyName`, `contactName`, `contactPhone`; xử lý `422 HANDOVER_TYPE_NOT_SUPPORTED`; `409 HANDOVER_ALREADY_EXISTS` mở bản ghi cũ; `422 INVALID_SEGMENT_PAIR`, `422 OUTSOURCED_SEGMENT`, `422 HANDOVER_NOT_REQUIRED` (ranh giới cùng Driver, quay về Tab 2), `409 INVALID_TRANSPORT_STATUS` hiển thị `message`.
- Form hoàn tất: ba ô ghi chú bắt buộc kiểm trước khi gửi; `discrepancyNote` để trống nếu không có sai lệch; **không cho gửi khi thiếu chữ ký**, đồng thời xử lý `400 SIGNATURE_REQUIRED` bằng cách cuộn tới khung ký còn thiếu; chữ ký xuất PNG nén ≤ 200 KB; gửi `lastUpdatedAt`; thành công thì chuyển sang chế độ chỉ đọc theo response (`status = COMPLETED`, `availableActions = []`) và hiển thị `effects` (ví dụ "Chuyến đã hoàn tất" khi `DELIVERY`).
- Customer **không** có nút tạo/ký riêng; Customer ký trên thiết bị của Employee (O-F4-10). Mọi nút theo `availableActions`.
- Tab 5 "Handover" (mục G): nằm trong `TransportTabs` của feature `handover`; nút **[+ Create Handover Record]** luôn dùng được theo `canCreate` dù Driver có đóng popup điểm cuối chặng hay không (popup chỉ là gợi ý).
- Vòng đời (mục G): `PLANNED` chỉ có [Bắt đầu xử lý]; `IN_PROGRESS` mới có form và [Hoàn tất]; gửi `latitude`, `longitude` ở HO5, nút bật khi đủ hai chữ ký **và** trong bán kính `geofence`; lỗi `422 NOT_IN_HANDOVER_RADIUS` hiển thị `message`; tạo theo `createModes`.
- Mốc thời gian (mục G): form hoàn tất có dòng nhắc giờ bấm Hoàn tất là giờ chuyển giao (thay giờ GPS đã ghi); sau HO5 làm mới OT4/OT3; ranh giới cùng Driver (`handoverRequired = false`) không có nút tạo, vào link cũ nhận `422 HANDOVER_NOT_REQUIRED` thì hiển thị `message` và về Tab 2.
- Hủy: `cancellationReason` ≥ 10 ký tự sau trim chặn trước khi gửi; `409 HANDOVER_MODIFIED` hiển thị hộp thoại tải lại.
- Biên bản `COMPLETED`/`CANCELLED` chỉ đọc, không còn bất kỳ nút ghi nào.
- Giữ nội dung form đang nhập trong `sessionStorage` (khóa theo `handoverRecordId`) phòng khi tải lại ở vùng sóng yếu (UC-62 Resilience); **không** tự gửi lại sau khi mất mạng.
- Tab GPS: không tải thư viện bản đồ ở route `crew` (route không tồn tại); FE tự tính `gpsSignal` theo O-F4-18 (`LIVE` ≤ 30 giây, `DELAYED` ≤ 2 phút, `LOST` còn lại); mất sóng thì giữ vị trí cuối, thẻ vàng "Tín hiệu gián đoạn lúc [HH:mm]", có lại thì bắt đầu nét vệt mới, không nối thẳng (UC-53 ALT-01, BR-046); chưa có điểm nào thì "Chưa có tín hiệu"; cờ `realtimeStream = false` thì gọi lại GP1 mỗi 15 giây, tắt khi `document.hidden`; ngắt WebSocket thì nối lại và gọi lại GP1; `DRV`/`ESC` không có route này (BE trả `403`).
- Dùng được trên điện thoại (crew, riêng `handover`) và Desktop (admin).

---

## 3. Dương — Features `ongoing-transport` (UC-49) và `location-sharing` (UC-53, phía gửi)

### Phạm vi công việc

1. Danh sách chuyến đang vận chuyển cho Back Office (screen §1).
2. Tab Tổng quan (screen §2): chặng hiện tại, loại lộ trình, tóm tắt sức khỏe, giờ khởi hành / ETA, Driver + Escort hoặc Provider, danh sách hồ sơ pháp lý (`MAIN`, `EXTRA`), sự cố đang xử lý.
3. Tab Track đường đi (screen §3): danh sách chặng tô màu theo trạng thái; trên thẻ chặng có **nút/link sang biên bản bàn giao** (chỉ là link tới trang của Uyên, dựa trên `handoverBoundaries`).
4. **Driver gửi vị trí** (feature `location-sharing`, UC-53 bước 1 & EXC-01): trang riêng cho Driver với công tắc "Bật chia sẻ vị trí hành trình", `navigator.geolocation.watchPosition`, gửi GP2 mỗi 15 giây (không gửi bù khi mất mạng), từ chối quyền gọi GP3. **Khi GP2 trả `arrival`: popup điểm cuối chặng, hiện một lần** (G1, HO7).
   - **Thêm 20/10 (API contract Flow 5, mục C9, FE giao cho Dương):** sau bàn giao BE chỉ nhận điểm của Driver đang phụ trách chặng `IN_TRANSIT` (GP2 trả `accepted`), Driver 1 không cần tắt vị trí; Driver 2 bị khóa mọi chức năng trừ Thông báo tới khi bật vị trí, chạm vào chuyến thì hiện popup chặn. Chi tiết và checklist: `api-contract/flow5.md` mục E, phần Dương.
5. **Điểm vào của Flow 4** (không thuộc feature nào, Dương nối): menu sidebar "Ongoing Transports", hai link ở Transport Plan Details, link "Tracking" ở Booking Details của Customer.
6. Ba audience cho `ongoing-transport`: `admin` (danh sách, Tab 1–2), `crew` (Tab 1–2), `customer` (Tab 1–2). Trang `location-sharing` chỉ `crew` (Driver).

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 49: Xem tiến độ hành trình (danh sách chuyến, các tab).
- Trường hợp sử dụng 53: Theo dõi vị trí thực tế — **phía Driver gửi vị trí**. Phía xem bản đồ (Tab 4) là của Uyên (`live-tracking`).

### Màn hình phụ trách

| Mã màn hình  | Màn hình                                                                   | Công việc chính                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| ------------ | -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `SCR-F4-001` | Ongoing Transport List (screen §1)                                         | Bảng `transportCode`, `bookingCode`, `customerName`, chặng hiện tại, `status` (`READY`, `IN_TRANSIT`, `COMPLETED`), `activeIncidentCount`, `horseCount`, `departureAt`; ô `search`, lọc `status` (mặc định `READY,IN_TRANSIT`), checkbox "Có sự cố" (`hasActiveIncident`), phân trang `pageSize` 20, sắp xếp `departureAt`; nhấn dòng → Tab Tổng quan. Chỉ `admin`                                                                                                                                                                                                                                                                                           |
| `SCR-F4-002` | Tab 1: Tổng quan (screen §2)                                               | Thẻ chặng hiện tại (tên "điểm đi → điểm đến", trạng thái, `routeType`), tóm tắt sức khỏe `normal / total` (+ số ngựa bất thường), `departureAt`/`etaAt`, Driver + Escort (tên, SĐT) hoặc Provider (tên, `serviceType`, `providerReference`), danh sách hồ sơ pháp lý `complianceDossiers[]` (`MAIN` trước `EXTRA`, nhãn "Bổ sung (quay đầu)" khi `dossierType = EXTRA`, mỗi hồ sơ một dòng `dossierCode` + `status`), khối sự cố đang xử lý (đỏ/cam) hoặc nhãn xanh "Hành trình an toàn, không có sự cố ghi nhận." Link chi tiết sự cố **vô hiệu** (Flow 5 chưa có route). Thanh tab 4 hoặc 5 mục theo `canViewGpsTab` (thêm Tab "Handover", mục G)                                                                                                                                                                                      |
| `SCR-F4-003` | Tab 2: Track đường đi (screen §3)                                          | Danh sách `segments` theo `displayOrder`, Accordion mỗi chặng: Driver/Escort hoặc Provider, `status`, giờ dự kiến / thực tế, `updatedAt`, `note`. Chặng hiện tại viền xanh dương + nhãn "Đang di chuyển", chặng đã xong xám nhạt, sắp tới vàng. **Nút ở thẻ chặng** theo `handoverBoundaries`: `canCreate = true` → **[Create Handover Record]** (link `.../handovers/new?...`, chỉ khi `audience ≠ "customer"`); `existingHandover` có → **[Xem biên bản bàn giao]** (link `.../handovers/{id}`); `handoverRequired = false` → nhãn "Cùng Driver, không cần biên bản"; hiển thị `arrivalAt` của ranh giới |
| `SCR-F4-014` | Driver chia sẻ vị trí (UC-53 phía gửi), feature `location-sharing` | Route `crew` `{T}/location`, chỉ `DRIVER` được phân công. Công tắc **[Bật chia sẻ vị trí hành trình]**, trạng thái "Đang chia sẻ / Đã dừng", thời điểm gửi gần nhất. Gửi GP2 **mỗi 15 giây** bằng `watchPosition`; mất mạng thì bỏ điểm lỡ, có mạng lại gửi điểm hiện tại (không gửi bù, BR-046). Bị từ chối quyền vị trí: cảnh báo đỏ toàn màn hình "Ứng dụng bắt buộc quyền truy cập vị trí GPS…" và gọi GP3. **Popup điểm cuối chặng khi GP2 trả `arrival`** (mục G, G1): `handoverRequired = false` → [Cập nhật giờ đến] (HO7) / [Đóng]; `handoverRequired = true` → [Tạo biên bản bàn giao] (link sang trang của Uyên) / [Đóng]. Cùng Driver: popup nhắc cập nhật, tự biến mất khi xe sắp ra khỏi 500 m (thông báo đếm ngược trước đó); khác Driver: popup chỉ gợi ý, đóng thì vẫn tạo biên bản ở Tab 5 Handover. Dựng bằng `mock/` khi BE chưa xong GP2/GP3/HO7 |

### Giao diện lập trình phụ trách

| Hành động                          | Phương thức và đường dẫn                                                   | Role                      |
| ---------------------------------- | -------------------------------------------------------------------------- | ------------------------- |
| OT1 Danh sách chuyến               | `GET /api/v1/transports/ongoing`                                           | LM, RC, TS                |
| OT3 Tổng quan (Tab 1)              | `GET /api/v1/transports/{transportId}/overview`                            | LM, RC, TS, DRV, ESC, CUS |
| OT4 Các chặng + ranh giới (Tab 2)  | `GET /api/v1/transports/{transportId}/segments`                            | như trên                  |
| GP2 Driver gửi vị trí           | `POST /api/v1/transports/{transportId}/locations`                          | DRV                       |
| GP3 Driver từ chối quyền vị trí | `POST /api/v1/transports/{transportId}/locations/permission-denied`        | DRV                       |
| HO7 Cập nhật giờ đến điểm cuối chặng (từ popup, miễn biên bản) | `POST /api/v1/transports/{transportId}/segments/{routePlanRouteId}/arrival` | DRV |

GP2, GP3, HO7 viết trong `services.ts` của `location-sharing`. GP2 giờ trả `value: { serverTime, arrival }`. Dương không đọc dữ liệu sức khỏe chi tiết (chỉ dùng `horseHealthSummary` của OT3).

### Việc nối của Dương (Dương tự làm, không chờ ai)

- **Route:** `ongoing-transport/routes.tsx` và `location-sharing/routes.tsx` + 2 dòng `...ongoingTransportRoutes`, `...locationSharingRoutes` trong `router.tsx`; thêm tiêu đề header trong `route-config.ts` cho các trang `admin` của mình.
- **Sidebar:** thêm mục **"Ongoing Transports"** → `/admin/ongoing-transports` trong `AdminSidebar.tsx` cho `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST` (một mục, không hiện cho Customer/Driver/Escort).
- **Customer:** thêm nút/link **"Tracking"** vào `BookingDetailsPage.tsx` khi `audience === "customer"` và `booking.transport.status ∈ {READY, IN_TRANSIT, COMPLETED}` → `/bookings/{bookingId}/transports/{transportId}`. Chỉ một link.
- **Crew:** tự viết `CrewShell` (header + nút quay lại) trong `ongoing-transport/components/` và `location-sharing/components/`. (Home `/crew` và redirect sau đăng nhập là của Khuyên.)

### File thuộc quyền sở hữu của Dương

```text
src/features/ongoing-transport/**
src/features/location-sharing/**
src/features/transport-plan/pages/TransportPlanDetailsPage.tsx   # chỉ thêm hai link (H2)
src/shared/components/AdminSidebar.tsx                          # chỉ thêm mục "Ongoing Transports"
src/features/booking/pages/BookingDetailsPage.tsx                # chỉ thêm link "Tracking" (Customer)
src/app/router.tsx, src/app/route-config.ts                     # chỉ thêm phần của feature mình (2 dòng route, header)
```

### H2 — Transport Plan Details: hai link (Dương)

- **Trang chủ:** `src/features/transport-plan/pages/TransportPlanDetailsPage.tsx` (route `/admin/transport-plans/:transportPlanId`), Dương đang sở hữu feature `transport-plan` từ Flow 3. Dữ liệu từ Flow 3 TP3, có `transport.transportId` và `transport.status`.
- **Thêm hai nút (chỉ là `<Link>`, không nhúng component):**
  1. **"Live Progress"** → `/admin/ongoing-transports/{transportId}`.
  2. **"Handover Records"** → `/admin/ongoing-transports/{transportId}/handovers` (trang của Uyên).
- **Hiện khi:** `transport.status ∈ {READY, IN_TRANSIT, COMPLETED}`; vai trò LM, RC, TS (cùng nhóm đang vào được trang này).
- **Không làm:** không import bất cứ thứ gì từ `handover`/`horse-health`/`live-tracking`; không gọi thêm API ở trang này.
- **Xong khi:** hai nút đúng điều kiện, mở đúng trang; các tab hiện có (`general`, `personnel`, `invoices` nếu Flow 6 đã gắn) vẫn hoạt động.

### Điều kiện hoàn thành

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công ở mọi màn hình; danh sách rỗng `items: []` hiển thị empty state.
- Ba `audience` dùng chung trang, khác ở: thanh tab (4 hay 5 mục, có Tab "Handover"), nút bàn giao, ẩn/hiện dữ liệu do BE quyết định. FE **không** tự ẩn SĐT, ghi chú.
- Tab Tổng quan: `activeIncidents = []` hiển thị nhãn xanh; sự cố `HORSE_HEALTH`, `ROUTE_CHANGE`, `VEHICLE`, `BOTH` có nhãn/biểu tượng riêng; chặng thuê ngoài hiển thị Provider thay Driver/Escort (UC-49 ALT-03), **không** hiển thị "trạng thái tiếp nhận từ nhà vận chuyển" (O-F4-15); `complianceDossiers = []` hiển thị "Chưa có hồ sơ", nhiều hồ sơ thì `MAIN` trước.
- Tab Track đường đi: màu theo `status` (E2) kèm nhãn chữ; các nút bàn giao **chỉ theo `canCreate`/`existingHandover`**; ranh giới thuộc chặng thuê ngoài không có nút (BE trả `canCreate = false`).
- Driver chia sẻ vị trí (`SCR-F4-014`): chỉ hiện cho `DRIVER` được phân công; không tải thư viện bản đồ; hỏi quyền vị trí đúng lúc; mất mạng thì bỏ điểm lỡ, có mạng lại gửi điểm hiện tại; từ chối quyền thì cảnh báo đỏ và gọi GP3; không gửi bù khi mất mạng.
- Điểm cuối chặng (mục G): GP2 trả `arrival` khác `null` thì mở popup (không lưu, tải lại là mất). Cùng Driver: [Cập nhật giờ đến]/[Đóng], tự biến mất khi xe sắp ra khỏi 500 m, trước đó có thông báo kèm thanh đếm ngược "Giờ đến sẽ được cập nhật mặc định khi xe rời khu vực kết thúc chặng này"; không có nút cập nhật giờ đến ở Tab 2. Bắt buộc biên bản: [Tạo biên bản]/[Đóng] chỉ là gợi ý, tạo được ở Tab 5. Xử lý đủ lỗi G2; sau HO7 làm mới OT4/OT3; `status` chặng hiển thị đúng theo BE (chặng cũ vẫn "Đang di chuyển" và chặng sau `PLANNED` cho tới khi biên bản `COMPLETED`).
- `refetchInterval` 30 giây cho Tab 1–2, tắt khi `document.hidden`. `crew`: khi mất mạng hiển thị dữ liệu đã tải cùng thanh vàng "Đang hiển thị dữ liệu đã lưu lúc [HH:mm]. Đang tự động kết nối lại khi có mạng…" (UC-49 EXC-01).
- `403`/`404` hiển thị trang không có quyền / không tìm thấy; Customer vào chuyến của người khác nhận `404 TRANSPORT_NOT_FOUND`.
- Hiệu năng: Tab tải < 1 giây qua 4G; `crew` dùng thẻ lớn, chữ ≥ 16 px, không animation.

---

## 4. Khuyên — Feature `horse-health` (UC-51, 52, 54)

### Phạm vi công việc

1. **Home di động của Escort (5 nút) và Driver (4 nút)** (screen §8, UC-51 AC-001, O-F4-13): route `/crew`, kèm đưa Driver/Escort về `/crew` sau đăng nhập.
2. Form ghi nhật ký sức khỏe một ngựa, chụp **nhiều ảnh** (tối đa 5) kèm mô tả từng ảnh và geotag, **[Đánh dấu tất cả bình thường]** (screen §9, §10). Phần nhiều ảnh / geotag dựng sẵn, BE hiện chỉ nhận 1 ảnh (B-04, B-05).
3. Tab Track sức khỏe (Accordion từng ngựa, đổi màu theo `latestHealthStatus`) — screen §5.
4. Lịch sử kiểm tra một ngựa (danh sách + lọc + drawer chi tiết có Lightbox ảnh) — screen §6.
5. **Bổ sung ảnh / ghi chú hiện trường** vào bản ghi đã lưu (UC-52 ALT-01, HL3 mock, ⏳ B-04): nút trong drawer chi tiết lịch sử, chỉ Escort đã tạo bản ghi.
6. Cả ba audience: `crew` (đủ quyền với Escort; Driver chỉ đọc), `admin` (chỉ đọc), `customer` (chỉ đọc).

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 51: Ghi nhật ký sức khỏe ngựa.
- Trường hợp sử dụng 52: Thêm ghi chú và hình ảnh tình trạng ngựa (làm đủ 5 ảnh; BE hiện nhận 1 ảnh, B-04).
- Trường hợp sử dụng 54: Xem trạng thái sức khỏe ngựa và lịch sử.

### Màn hình phụ trách

| Mã màn hình  | Màn hình                                                       | Công việc chính                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| ------------ | -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `SCR-F4-008` | Escort / Driver Mobile Home (screen §8, UC-51 AC-001, O-F4-13) | Route `/crew`. Tên người đăng nhập, chuyến đang phụ trách và chặng hiện tại (OT2); nhiều chuyến thì chọn chuyến trước. **Escort — 5 nút lớn:** [Ghi nhận trạng thái ngựa] → `/crew/transports/{transportId}/health/new` (cùng feature); [Ghi nhận giấy tờ kiểm dịch] (UC-28a, Flow 2, vô hiệu "Sắp có" nếu chưa có route); [Báo cáo sự cố khẩn cấp] (UC-56, Flow 5, như trên); [Thông báo] (Flow 8, như trên); [Xem chặng] → `/crew/transports/{transportId}` (trang của Dương). **Driver — 4 nút:** [Xem chặng], [Chia sẻ vị trí] → `/crew/transports/{transportId}/location` (trang của Dương), [Báo cáo sự cố khẩn cấp], [Thông báo]. Nút ≥ 60 × 60 px, không animation                                                                                                                                                                                                                                                                                             |
| `SCR-F4-009` | Horse Health Log Form (screen §9)                              | Danh sách ngựa của chuyến (tên, `microchipNumber`, badge `latestHealthStatus`) để chọn (HH1). Nhóm trường: `logType`, `healthStatus` (thẻ màu chọn nhanh), `hydrationStatus`, `temperatureCelsius`, `heartRateBpm`, `respiratoryRateBpm` (bàn phím số), `behaviorNote`, `feedingNote`/`hydrationNote`, `symptomNote`/`injuryNote`, khối "Xử lý tại chỗ" (`treatmentProvided`, `medicationGiven`, tùy chọn), `veterinarianRequired` (toggle) + `veterinarianNote` (chỉ hiện khi bật), `generalNote`. Cảnh báo mềm khi sinh hiệu ngoài khoảng bình thường (37.5–38.5 °C, 28–44 bpm, 8–16 bpm); lỗi cứng theo BE (`422 VITAL_SIGNS_OUT_OF_RANGE`). [Lưu nhật ký sức khỏe] (HL1) → thông báo "Đã lưu nhật ký sức khỏe cho [Tên ngựa]!" + [Kiểm tra tiếp ngựa khác] / [Quay lại màn hình chính]. `effects.canReportIncident = true` → nút đỏ **[Chuyển sang Báo cáo Sự Cố Y Tế Khẩn Cấp]** (vô hiệu "Sắp có" nếu Flow 5 chưa có route). [Đánh dấu tất cả bình thường] (HL2) |
| `SCR-F4-010` | Photo Capture & Condition Note (screen §10)                    | Là một **khối trong form** (không route riêng): [Chụp ảnh] mở camera trực tiếp (`<input type="file" accept="image/*" capture="environment">`), xem trước thumbnail, [Xóa / Chụp lại], ô "Mô tả chi tiết tình trạng" (→ `generalNote`). **Tối đa 5 ảnh**: [Chụp ảnh mới], [Chọn từ thư viện], [Thêm ảnh tiếp], mô tả từng ảnh, [Xóa / Chụp lại]; mỗi ảnh nén ≤ 10 MB (JPG/PNG) bằng `canvas.toBlob`; lấy `getCurrentPosition` gắn `latitude`, `longitude`, `capturedAt` cho từng ảnh và cho bản ghi (B-04, B-05, gửi đúng tên field ở contract HL1). Hằng `MAX_PHOTOS = 1` (đổi thành 5 khi BE xong) quyết định số ảnh thực sự cho chọn; khi `MAX_PHOTOS = 1` FE hiển thị "Hiện tối đa 1 ảnh"                                                                                                                                                                                                                                                                            |
| `SCR-F4-005` | Tab 3: Track sức khỏe (screen §5)                              | Accordion từng ngựa (HH1): tiêu đề đổi màu + biểu tượng + nhãn theo `latestHealthStatus` (xanh lá / vàng hổ phách / cam / đỏ; `null` xám "Chưa có dữ liệu kiểm tra. Đang chờ ghi nhận mốc xuất phát."). Mở ra: Escort phụ trách (`currentEscort`), trạng thái, `checkedAt`, `checkedBy`, `locationDescription`, `latestNote`, nút **[Xem lịch sử kiểm tra]** (vô hiệu khi `logCount = 0`) → `.../health/:horseId`. Cả ba audience                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `SCR-F4-006` | Horse Health History List & Detail (screen §6)                 | Danh sách (HH2) mới nhất lên đầu: `checkedAt`, `logType`, `healthStatus`, `hydrationStatus`, `checkedBy`; lọc `logType`, `healthStatus` (preset "chỉ bất thường": `OBSERVATION_REQUIRED,AT_RISK,CRITICAL`); phân trang. Nhấn dòng → mở **drawer chi tiết** (HH3, đặt `?logId=` trên URL) đủ sinh hiệu, ghi chú, xử lý tại chỗ, `veterinarianRequired`, vị trí (chữ) và ảnh phóng to Lightbox toàn màn hình. Có nút **[Bổ sung ảnh / Ghi chú hiện trường]** (chỉ Escort đã tạo bản ghi; HL3 mock, `FEATURES.appendPhoto`). Hiển thị `gpsCoordinates` và geotag từng ảnh khi khác `null`. **Không** có nút sửa/xóa                                                                                                                                                                                                                                                                                                                                                       |

### Giao diện lập trình phụ trách

| Hành động                                                      | Phương thức và đường dẫn                                                            | Role                      |
| -------------------------------------------------------------- | ----------------------------------------------------------------------------------- | ------------------------- |
| OT2 Chuyến được phân công của tôi (Home)                       | `GET /api/v1/transports/assigned-to-me`                                             | DRV, ESC                  |
| HH1 Tab 3: Accordion từng ngựa                                 | `GET /api/v1/transports/{transportId}/horse-health`                                 | LM, RC, TS, DRV, ESC, CUS |
| HH2 Lịch sử kiểm tra của một ngựa                              | `GET /api/v1/transports/{transportId}/horses/{horseId}/health-logs`                 | như trên                  |
| HH3 Chi tiết một lần kiểm tra                                  | `GET /api/v1/horse-health-logs/{horseHealthLogId}`                                  | như trên                  |
| HL1 Ghi nhật ký sức khỏe (multipart)                           | `POST /api/v1/transports/{transportId}/horse-health-logs`                           | ESC                       |
| HL2 Đánh dấu tất cả bình thường (multipart)                    | `POST /api/v1/transports/{transportId}/horse-health-logs/mark-all-normal`           | ESC                       |
| HL3 ⏳ Bổ sung ảnh vào bản ghi đã lưu (mock tới khi B-04 xong) | `POST /api/v1/transports/{transportId}/horse-health-logs/{horseHealthLogId}/photos` | ESC                       |

HL3 viết trong `services.ts`, gọi mock khi `FEATURES.appendPhoto = false`. Field ⏳ trong HL1/HL2 (`photoCaptions`, `photoLatitudes`, `photoLongitudes`, `photoCapturedAts`, `latitude`, `longitude`) **luôn gửi** (BE bỏ qua).

### Việc nối của Khuyên (Khuyên tự làm, không chờ ai)

- **Route:** `horse-health/routes.tsx` (Home `/crew`, Tab Track sức khỏe, lịch sử một ngựa, form ghi nhật ký — theo bảng 1.1) + 1 dòng `...horseHealthRoutes` trong `router.tsx`; tiêu đề header trong `route-config.ts` cho trang `admin` của mình.
- **Redirect sau đăng nhập:** trong `route-config.ts`, `getPostLoginPath` đưa `DRIVER`/`ESCORT` về `/crew` khi đường dẫn yêu cầu là `/`. Home `/crew` đóng vai trò "sidebar" của Driver/Escort.
- **Crew:** tự viết `CrewShell` (header + nút quay lại, không animation) trong `horse-health/components/`.

### File thuộc quyền sở hữu của Khuyên

```text
src/features/horse-health/**                 # gồm routes.tsx của feature
src/app/router.tsx, src/app/route-config.ts   # chỉ thêm phần của feature mình
```

Khuyên không sửa file nào ngoài các file trên. Các URL ngoài feature (`/crew/transports/{id}` và `/location` của Dương, route Flow 2/5/8) khai báo trong `horse-health/constants.ts` dạng hằng chuỗi.

### Điều kiện hoàn thành

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công ở mọi màn hình.
- Home: đúng **5 nút lớn** (Escort) / 4 nút (Driver), nút ≥ 60 × 60 px, không animation (UC-51 AC-001); nút thuộc Flow khác vô hiệu có nhãn rõ ràng thay vì dẫn tới 404; chỉ gọi OT2 của chính người đăng nhập; đăng nhập Escort/Driver rơi vào `/crew`.
- Form: chỉ `ESCORT` thấy; `logType`, `healthStatus`, `hydrationStatus` bắt buộc; đủ 7 giá trị `logType`, 4 `healthStatus`, 4 `hydrationStatus` đúng DB (UC-51 AC-002); `veterinarianNote` chỉ hiện khi toggle bật; gửi `checkedAt` = lúc bấm lưu; nút lưu khóa khi đang gửi (tránh bấm đúp); xử lý `422 VITAL_SIGNS_OUT_OF_RANGE`, `422 HORSE_NOT_IN_TRANSPORT`, `409 INVALID_TRANSPORT_STATUS`, `400 INVALID_IMAGE`; ảnh đã nén ≤ 10 MB; thành công thì làm mới HH1 để badge cập nhật.
- `CRITICAL` hoặc `veterinarianRequired`: hiển thị rõ "Đã gửi cảnh báo khẩn cấp tới Quản lý" khi `effects.emergencyNotified = true`.
- Tab 3 và lịch sử: màu **luôn kèm biểu tượng + nhãn chữ**; danh sách mới nhất ở trên; lọc hoạt động; drawer đóng mở bằng `?logId=` (tải lại vẫn mở đúng); Lightbox phóng to ảnh; `audience = "customer"` chỉ đọc (BE đã ẩn `veterinarianNote`, FE hiển thị đúng field có).
- `crew` chỉ gọi OT2 / HH* / HL* của chuyến được phân công; `403 FORBIDDEN` hiển thị trang không có quyền.
- Không có bất kỳ API sửa/xóa nào; không tự tạo `IncidentReport`.
- Nhiều ảnh: tối đa theo `MAX_PHOTOS`; mỗi ảnh có mô tả, geotag; Lightbox duyệt nhiều ảnh; nhãn "geotag chưa lưu" không cần, chỉ hiển thị geotag khi BE trả khác `null`. Bổ sung ảnh chạy được với mock.
- Thao tác chạm tối ưu một tay, vùng bấm ≥ 48 × 48 px.

## 6. Thứ tự triển khai

### Giai đoạn 1 — Phát triển song song, không phụ thuộc nhau

- **Uyên**: `handover` — danh sách, bắt đầu, form + canvas chữ ký, chi tiết, hủy, ba loại bàn giao ngoài công ty (dùng mock đến khi HO1–HO6 sẵn sàng); `live-tracking` — Tab 4 GPS (GP1 thật, WebSocket sau adapter có cờ `realtimeStream`).
- **Dương**: `ongoing-transport` — danh sách chuyến, Tab Tổng quan, Tab Track đường đi; `location-sharing` — Driver gửi vị trí; hai link H2, sidebar, link Tracking.
- **Khuyên**: `horse-health` — Home crew, form + nhiều ảnh + geotag, Tab Track sức khỏe, lịch sử + drawer + bổ sung ảnh (mock).
- Mỗi người **tự nối route, header, sidebar/Home phần của mình** (mục "Việc nối" ở phần của từng người), mở PR độc lập, merge bất kỳ thứ tự nào. Muốn trang chạy được trước khi người khác xong chỉ cần route của mình (các link sang trang người khác tạm trỏ 404 cho tới khi họ merge).
- Khi merge, file chung duy nhất có thể conflict là `router.tsx`, `route-config.ts` (và một mục trong `AdminSidebar.tsx`); ai merge sau chỉ việc giữ cả các dòng thêm của mọi người.

### Giai đoạn 2 — Kiểm tra liên kết chéo (chỉ kiểm thử, không sửa code của nhau)

1. Dương → Uyên: nút **[Create Handover Record]** ở Tab Track đường đi mở đúng `.../handovers/new?...`; nút **[Xem biên bản bàn giao]** mở đúng chi tiết.
2. Khuyên → Dương: nút [Xem chặng] và [Chia sẻ vị trí] (Driver) ở Home crew mở đúng `/crew/transports/{transportId}` và `/crew/transports/{transportId}/location`.
3. Thanh tab ở ba feature trỏ đúng nhau cho cả `admin`, `crew`, `customer` (5 tab, gồm Tab "Handover"); Tab GPS ẩn với `crew`.
4. Transport Plan Details: "Live Progress" và "Handover Records" mở đúng trang.
5. Luồng Escort: đăng nhập → `/crew` → ghi nhật ký (HL1, HL2) → Tab Track sức khỏe đổi màu.
6. Luồng bàn giao: `PICKUP` → Tab Tổng quan chuyển `IN_TRANSIT` → `TRANSFER` → `DELIVERY` → `COMPLETED` (O-F4-01, O-F4-02 đã chốt).
7. Luồng Customer: Booking Details → Tracking → Tổng quan / Track đường đi / Track sức khỏe / GPS / biên bản `PICKUP`, `DELIVERY`.
8. Điều hướng từ thông báo (Flow 8) vào đúng `ActionUrl`.
9. Phân quyền: Customer chuyến người khác nhận `404`; Driver/Escort chuyến không được phân công nhận `403`; TS chỉ lên lịch được biên bản (không Bắt đầu, Hoàn tất).
10. Luồng vị trí: Driver bật chia sẻ → Tab 4 hiện xe di chuyển, vệt đường, tín hiệu; mất sóng rồi có lại thì nét vệt mới (cần BE chốt kênh WebSocket, O-F4-20).
11. Luồng cùng Driver (mục G): xe vào 500 m → popup nhắc → [Cập nhật giờ đến] → giờ đến chặng trước và giờ đi chặng sau cùng đổi thành giờ bấm, chặng sau thành "Đang di chuyển". Không bấm: xe sắp ra khỏi 500 m → thông báo đếm ngược → popup tự biến mất, giữ giờ GPS (đóng popup cũng vậy; gọi HO7 muộn nhận `ARRIVAL_LOCKED`); ranh giới này không có nút tạo biên bản.
12. Luồng khác Driver (mục G): xe vào 500 m → popup gợi ý → [Tạo biên bản bàn giao] (hoặc đóng popup rồi tạo ở Tab 5 Handover) → hai bên ký, bấm hoàn tất → giờ đến chặng trước = giờ đi chặng sau = giờ ký (ghi đè giờ GPS). Trước khi hoàn tất: chặng trước vẫn "Đang di chuyển", chặng sau chưa mở (`PLANNED`).
13. Luồng lên lịch (mục G): LM/TS tạo biên bản `PLANNED` ở Tab 5 → Driver mở Tab 5 (hoặc bấm nút trong popup) → [Bắt đầu] → `IN_PROGRESS` → nhập kiểm đếm, ký hai bên → ngoài 500 m thì [Hoàn tất] bị chặn (`NOT_IN_HANDOVER_RADIUS`) → vào 500 m → [Hoàn tất] → `COMPLETED`; `PLANNED` không có nút Hoàn tất.

### Giai đoạn 3 — Bật phần ⏳ khi BE xong (từng phần, không phụ thuộc nhau)

| Khi BE báo xong          | Ai bật  | Việc làm                                                                                 |
| ------------------------ | ------- | ---------------------------------------------------------------------------------------- |
| Kênh WebSocket (O-F4-20) | Uyên    | `FEATURES.realtimeStream = true`; kiểm thử Driver gửi vị trí → Tab 4 nhận điểm mới         |
| B-03 (đối tác)           | Uyên    | Không cần cờ; kiểm tra ba loại hiện đúng theo `allowedHandoverTypes` và form bên ngoài     |
| B-04 (nhiều ảnh)         | Khuyên  | `MAX_PHOTOS = 5`, `FEATURES.appendPhoto = true`                                           |
| B-05 (tọa độ sức khỏe)   | Khuyên  | `FEATURES.geotag = true` (chỉ để hiển thị thêm); không sửa gì khác                         |
| B-07 (MAIN/EXTRA)        | Dương   | Không cần cờ; kiểm tra nhãn hiện khi `dossierType` khác `null`                             |
| HO7, `arrival` của GP2, 2 field mới của OT4 (mục G) | Dương | `FEATURES.segmentArrival = true` ở `location-sharing` và `ongoing-transport`; kiểm thử popup G1 với BE thật |

---

## 7. Thẻ kỹ thuật bổ sung nên có trên board

| Thẻ kỹ thuật                                                                              | Owner                          | Lý do không gắn riêng vào một UC                           |
| ----------------------------------------------------------------------------------------- | ------------------------------ | ---------------------------------------------------------- |
| Hai link "Live Progress", "Handover Records" ở Transport Plan Details                     | **Dương**                      | Giao giữa Flow 3 và Flow 4                                 |
| Việc FE ở Flow 1/2/3/6 do contract đổi (mục F): map ở Booking, VND, `complianceDossiers[]`, form BACKUP | **Cả nhóm chọn người** | Không thuộc ba feature của Flow 4; một số dòng phá FE cũ |
| Menu sidebar "Ongoing Transports", link "Tracking" ở Booking Details                      | **Dương**                      | Điểm vào Back Office và Customer của Flow 4                |
| Redirect Driver/Escort về `/crew` sau đăng nhập                                           | **Khuyên**                     | Home `/crew` là của Khuyên                                 |
| `TransportTabs.tsx` (mỗi feature một bản, cùng nội dung bảng 1.2)                         | **Mỗi người**                  | Trùng lặp có chủ ý để không phải import chéo               |
| GP2, GP3 gửi vị trí của Driver (`location-sharing`)                                       | **Dương**                      | Gửi 15 giây/lần, không gửi bù                              |
| Popup điểm cuối chặng, hiện một lần (HO7), mục G | **Dương** | Nghiệp vụ mốc thời gian chặng 19/10; Uyên chỉ thêm mã lỗi `HANDOVER_NOT_REQUIRED` và dòng nhắc giờ ký |
| Tab 4 GPS bản đồ (`live-tracking`): GP1 + WebSocket, vệt đường, tín hiệu, ETA do FE tính | **Uyên**                       | Bật `realtimeStream` khi BE chốt kênh                      |
| HL3 bổ sung ảnh ⏳ — mock-first                                                           | **Khuyên**                     | Bật cờ khi B-04 xong                                       |
| `CARRIER_HANDOVER`, bên `PROVIDER` ⏳ — làm sẵn                                        | **Uyên**                       | Tự hiện khi B-03 xong                                      |
| Cập nhật `flow4-flow62-screen-inventory.md`: thêm mã `SCR-F4-xxx`, sửa mục A–C ở đầu file | Cả nhóm chọn một người         | Inventory chưa có mã màn hình và còn lệch contract         |
| Confirmation/Error/Success components                                                     | **Owner của UC gọi component** | Tái sử dụng shared UI có sẵn, không phải nghiệp vụ độc lập |
| Notification Inbox                                                                        | **Flow 8**                     | Flow 4 chỉ cần `ActionUrl` mở đúng trang                   |

---

## 8. Đồng bộ DB V8 và điểm còn mở

**Nguyên tắc:** DB V8 là nguồn chuẩn → `api-contract/flow4.md` bám DB → FE bám contract. Điểm chưa chốt nằm ở nhóm B và E phía đầu file; chi tiết ở đầu `api-contract/flow4.md` (mục "API của flow cũ phải sửa", "Việc DB phải làm", "Điểm còn mở").

### 8.1. Đã chốt — FE làm theo DB/contract

| Chủ đề           | FE làm                                                                                                                                                   |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| UC-50 `NOT_USE`  | Không có màn hình/nút cập nhật trạng thái chặng. Chặng chuyển trạng thái nhờ biên bản bàn giao hoàn tất (đổi 19/10: giờ ký biên bản là mốc chính thức, ghi đè giờ GPS; cùng Driver thì miễn biên bản; xem mục G)                        |
| Role tài xế      | `DRIVER`, không dùng `VEHICLE_DRIVER`                                                                                                                    |
| Nhật ký sức khỏe | Bất biến; không sửa/xóa; một ảnh/lần                                                                                                                     |
| Chữ ký e-POD     | Bắt buộc cả hai bên; Customer ký trên thiết bị của Employee                                                                                              |
| Tab GPS          | Chỉ Desktop (`admin`, `customer`); `crew` không có route, không tải bản đồ                                                                               |
| ID               | Tất cả ID là `uuid` (kiểu `string` trong TypeScript)                                                                                                     |
| GPS              | Driver gửi 15 giây/lần, **không lưu DB**; mất sóng thì vẽ tiếp từ điểm có lại tín hiệu (BR-046)                                                          |
| Ngoài phạm vi    | Báo cáo sự cố (Flow 5), nộp chứng từ kiểm dịch (Flow 2), Notification Inbox (Flow 8), khiếu nại (UC-63), hóa đơn `FINAL` (UC-67), email hoàn tất (UC-65) |
| Customer thấy gì | Hiển thị field BE trả; BE ẩn `phone`, `note`, `vehicles`, `veterinarianNote`, mô tả sự cố (O-F4-04, chốt 15/10) |
| Ngưỡng sinh hiệu | Cảnh báo mềm theo khoảng bình thường; lỗi cứng do BE (`422 VITAL_SIGNS_OUT_OF_RANGE`, O-F4-06, theo đề xuất 16/10) |
| Biên bản `PLANNED` | Chỉ hiển thị nút **[Bắt đầu xử lý]** khi `availableActions` có `START`; BE không tự sinh bản ghi: LM, RC, TS lên lịch (O-F4-08, O-F4-40). `PLANNED` phải bắt đầu rồi mới hoàn tất; hoàn tất cần ở trong 500 m và đủ hai chữ ký |
| Driver Home | Bản tối thiểu 4 nút trong Home `/crew` (O-F4-13, theo đề xuất 16/10) |
| Bàn giao | Mọi bàn giao giữa chặng là Driver ↔ Driver, kể cả qua cửa khẩu (O-F4-22); geofence 500 m, BE tự điền `actual_arrival_at` **tạm** và GP2 trả `arrival` để mở popup (O-F4-21, mục G). Cùng Driver chạy liền hai chặng thì không có biên bản; chặng chỉ hoàn tất khi ký hoặc Driver cập nhật giờ đến, không cập nhật thì giữ giờ GPS (O-F4-36, O-F4-37, chốt 19/10) |

### 8.2. Còn mở (đang chờ BE/team)

| ID              | Nội dung                                                             | FE xử lý tạm                                                           |
| --------------- | -------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| O-F4-20         | Tên hub/event WebSocket (vị trí xe là cặp long/lat đã chốt 16/10)   | Tab 4 dùng cờ `realtimeStream` (L-06)                                  |
| O-F4-38         | Khóa HO7 khi ra khỏi 500 m theo toạ độ gửi kèm; không lưu nguồn của giờ (GPS / Driver / biên bản) | Không đổi giao diện; xử lý `409 ARRIVAL_LOCKED`, `422 NOT_IN_ARRIVAL_RADIUS`. **Đã chốt 19/10** |
| O-F4-39         | "Sắp ra khỏi 500 m" tính thế nào và thanh đếm ngược đếm gì (FE tự tính, cùng Driver) | FE dùng `ARRIVAL_WARN_METERS` = 400 m và đếm ngược theo giây ước tính (quãng đường còn lại tới 500 m ÷ tốc độ hiện tại). **Đã chốt 19/10**; đổi hằng nếu team chốt khác |
| O-F4-40         | RC còn lên lịch không, TS có Bắt đầu/Hoàn tất không, LM/RC desktop hoàn tất ở văn phòng được không | FE theo đề xuất: RC như cũ, TS chỉ lên lịch, HO5 luôn cần toạ độ trong 500 m; nút theo `createModes`/`availableActions` nên đổi quyền không sửa giao diện. **Đã chốt 19/10** |
| B-03 → B-09     | Việc DB phải làm, xem mục E và mục F                                 | Như bảng E                                                             |
| O-F4-33, O-F4-34 | Xe đã qua điểm rẽ; khớp `Location` theo toạ độ (BE chốt, ghi đầu `api-contract/flow4.md`) | Không đổi giao diện, làm theo contract hiện tại |

Tất cả trang phải gọi máy chủ qua `services.ts` của feature, không gọi trực tiếp thư viện HTTP.

---

## 9. Luồng hoạt động của Flow 4

### 9.1. Tổng quan theo thời gian

```text
[Flow 3] RoutePlan PRIMARY CONFIRMED, Driver + Escort đã gán → Transport READY
   │
   ▼
[ESC]  /crew ─► Ghi nhận trạng thái ngựa: PRE_TRIP_CHECK từng ngựa              (Khuyên: SCR-F4-008 Home, 009, 010)
   │
   ▼
[Biên bản PICKUP]  Tab Track đường đi: [Create Handover Record] ─► form + 2 chữ ký ─► Hoàn tất
   │                 (Dương: SCR-F4-003)                              (Uyên: SCR-F4-012)
   ▼  Transport IN_TRANSIT, chặng 1 khởi hành
[LM/RC/TS/CUS]  Tab Tổng quan, Track đường đi, Track sức khỏe, GPS                (Dương: 002, 003; Uyên: 007; Khuyên: 005, 006)
[ESC]           mỗi 4–6 giờ: ROUTINE/REST_STOP/BORDER_CHECK, hoặc Mark All Normal   (Khuyên: 009)
   │
   ▼
[Biên bản TRANSFER]  cuối mỗi chặng nội bộ khi **khác Driver**: Driver n → Driver n+1 (Uyên). Cùng Driver: xe vào 500 m → popup → [Cập nhật giờ đến], không biên bản (Dương)
   │
   ▼
[ESC]  POST_TRIP_CHECK ─► [Biên bản DELIVERY]: Employee → Customer ─► Transport COMPLETED
                                                                  └─ mở hóa đơn FINAL (Flow 6), khiếu nại 24 giờ
```

### 9.2. Driver

Home `/crew` (4 nút: Xem chặng, Chia sẻ vị trí, Báo cáo sự cố, Thông báo) → Tab Tổng quan / Track đường đi / Track sức khỏe (chỉ đọc) và Tab Handover (tạo / hoàn tất biên bản). Bật chia sẻ vị trí ở trang `location-sharing` (gửi 15 giây/lần). Không có Tab GPS. Tạo / hoàn tất biên bản `TRANSFER` ở thẻ chặng khi bàn giao cho Driver khác. Tới điểm cuối chặng (vào 500 m) thì hiện popup: cùng Driver chạy tiếp → [Cập nhật giờ đến]; khác Driver → popup gợi ý [Tạo biên bản bàn giao] (đóng popup vẫn tạo được ở Tab 5 Handover) (mục G).

### 9.3. Escort

Home `/crew` (5 nút) → ghi nhật ký sức khỏe, chụp ảnh, Mark All Normal; [Xem chặng]; tạo / hoàn tất biên bản. Các nút Flow 2/5/8 vô hiệu tới khi có route.

### 9.4. Customer

Booking Details → "Tracking" → Tổng quan / Track đường đi / Track sức khỏe / GPS, và danh sách biên bản `PICKUP`, `DELIVERY` (chỉ đọc). Không có nút tạo, ký, sửa.

### 9.5. LM, RC, TS

Sidebar "Ongoing Transports" → danh sách chuyến → Tab Tổng quan, Track đường đi, Track sức khỏe, GPS. LM, RC lên lịch / tạo / hoàn tất / hủy biên bản; TS lên lịch `PLANNED` và xem.
