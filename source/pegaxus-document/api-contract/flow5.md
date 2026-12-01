# API Contract — Flow 5: Xử lý sự cố & điều chỉnh lộ trình khẩn cấp (Incident, Emergency Route, Emergency Cost)

## Mục lục

- [⚠️ Việc phải sửa / fix ở Flow 3 và Flow 4 trước khi làm Flow 5](#️-việc-phải-sửa--fix-ở-flow-3-và-flow-4-trước-khi-làm-flow-5--fe--be-đọc-trước) (A: Flow 3, các mục B1–B8 · C: Flow 4, các mục C1–C9 · D: Flow 5 yêu cầu D1–D7 · E: phân công FE sửa flow cũ, chia theo API)
- [Việc DB phải làm (BE thêm cột bằng migration)](#việc-db-phải-làm-be-thêm-cột-bằng-migration)
- [Enum / giá trị trong UC lệch DB V9](#enum--giá-trị-trong-uc-lệch-db-v9--đọc-trước)
- [Screen → API: tên field và chỗ lệch](#screen--api-tên-field-và-chỗ-lệch--fe-đọc-trước)
- [Field BE tính khi trả response](#field-be-tính-khi-trả-response-không-lưu-db--be-đọc-trước)
- [Thông báo mà BE tự ghi](#thông-báo-mà-be-tự-ghi-trong-các-api-không-có-endpoint--be-đọc-trước)
- [0. Quy ước chung](#0-quy-ước-chung)
- [1. Tài liệu khác cần cập nhật](#1-tài-liệu-khác-cần-cập-nhật)
- [2. Quy tắc nghiệp vụ & state machine](#2-quy-tắc-nghiệp-vụ--state-machine)
- [3. Object dùng chung](#3-object-dùng-chung)
- [4. Báo cáo sự cố (UC-55, UC-56)](#4-báo-cáo-sự-cố-uc-55-uc-56)
- [5. Xem và tiếp nhận sự cố (UC-57)](#5-xem-và-tiếp-nhận-sự-cố-uc-57)
- [6. Chuyển lộ trình khẩn cấp (UC-58)](#6-chuyển-lộ-trình-khẩn-cấp-uc-58)
- [7. Chi phí khẩn cấp (UC-59, UC-61)](#7-chi-phí-khẩn-cấp-uc-59-uc-61)
- [8. Đóng / hủy sự cố (UC-60)](#8-đóng--hủy-sự-cố-uc-60)
- [9. Mapping UC → API](#9-mapping-uc--api)

---

> **Căn cứ:** Physical ERD **V9** (`dbdiagram/racehorse_transport_physical_erd_final_v9.dbml`: `IncidentReport`, `VehicleIncidentDetail`, `HorseHealthIncidentDetail`, `EmergencyCostRequest`, `CostApprovalDecision`; đọc thêm `Transport`, `TransportPlan`, `EmployeeTransportPlan`, `RoutePlan`, `RoutePlanRoute`, `RoutePlanRouteVehicle`, `Vehicle`, `Location`, `Horse`, `BookingHorse`, `HorseHealthLog`, `ComplianceDossier`, `Employee`, `Account`, `Notification`, `AccountNotification`, `OutboxMessage`) + UC-55 → UC-61 (`use-case/use-case-details/flow5/`, commit `usecase: flow 5` 18/10/2026) + **BR-033, BR-034, BR-036, BR-048, BR-049, BR-050, BR-051, BR-058** (`business/business-rules.md`) + **`screen/flow5-screen-inventory.md` mục 1–9** (commit `screen: flow 5+half of 6`, 19/10/2026; mục 10–16 của file đó thuộc Flow 6) + `business/Role_Permission_Matrix_And_RACI.md` (bảng Flow 5) + quy ước của `api-contract/flow1.md`, `flow2.md`, `flow3.md`, `flow4.md`, `flow6.md`.
>
> **Nguyên tắc:** DB V9 là nguồn chuẩn. **Mọi enum trong contract dùng đúng giá trị DB V9, không tự thêm giá trị.** UC ghi khác DB thì contract theo DB và ghi vào bảng [Enum / giá trị lệch DB V9](#enum--giá-trị-trong-uc-lệch-db-v9--đọc-trước). Cái gì DB V9 chưa hỗ trợ thì gom ở bảng [Việc DB phải làm](#việc-db-phải-làm-be-thêm-cột-bằng-migration) và đánh dấu **⏳** ở mọi chỗ dùng.
>
> **Phạm vi:** UC-55 (báo cáo sự cố xe/giao thông), UC-56 (báo cáo sự cố sức khỏe ngựa), UC-57 (nhận cảnh báo khẩn cấp), UC-58 (đề xuất/quyết định chuyển lộ trình khẩn cấp), UC-59 (đề xuất chi phí khẩn cấp), UC-60 (xác nhận quyết toán và đóng sự cố), UC-61 (duyệt/từ chối chi phí khẩn cấp). Không nằm trong file này: hộp thư thông báo (Notification Inbox, **Flow 8**: `GET /notifications`, `/unread-count`, `PATCH /notifications/{id}/read`, `/read-all`, SignalR `/hubs/notifications`); tổng hợp tài chính `FinancialReport` và hóa đơn phụ thu (UC-66, UC-67, Flow 6). Hủy sự cố (`incident_status.CANCELLED`) **không có UC nhưng screen §2 có nút [Hủy sự cố]** nên contract có IN10.
>
> **Đã đối chiếu `screen/flow5-screen-inventory.md` (19/10/2026).** Screen có nhiều field **không có cột trong DB V9** (`estimated_repair_hours`, `driver_safety_status`, `cargo_condition_note`, `isolation_required`, `invoice_required`, `receipt_photos`) và đặt tên khác DB (`estimated_amount` = `requested_amount`). Cách xử lý: [B-F5-04](#việc-db-phải-làm-be-thêm-cột-bằng-migration), [bảng đổi tên field screen → API](#screen--api-tên-field-và-chỗ-lệch-fe-đọc-trước). Screen khác UC ở vài chỗ (Customer có xem sự cố, LM độc quyền đóng sự cố, ảnh không bắt buộc): xem O-F5-18…O-F5-22.
>
> **Đánh số Flow:** DB V9 đặt nhóm bảng sự cố dưới nhãn "FLOW 4 - INCIDENT / EMERGENCY". Contract này theo **tên thư mục use case** (`flow5/` = UC-55…UC-61). Chuyển lộ trình khẩn cấp **không có API riêng cho kích hoạt**: dùng lại EC1–EC4 và RP1/RP7 của Flow 3 (mục 12), Flow 5 chỉ thêm ngữ cảnh sự cố, leo thang và tạm dừng chờ (mục 6).
>
> **Thông báo:** Flow 5 không có endpoint inbox. Mọi API ghi đều phải tự ghi `Notification` + `AccountNotification` (và `OutboxMessage` cho email `URGENT`); xem [bảng Thông báo](#thông-báo-mà-be-tự-ghi-trong-các-api-không-có-endpoint--be-đọc-trước).

## ⚠️ Việc phải sửa / fix ở Flow 3 và Flow 4 TRƯỚC khi làm Flow 5 — FE & BE đọc trước

> **Nguồn:** (a) phần **chưa commit** trong `api-contract/flow3.md` và `flow4.md` (đổi ngày 18–19/10/2026, đã pull về local); (b) chỗ Flow 5 cần Flow 3/4 sửa hoặc thêm. **Chỉ ghi chỗ có đổi**, không nhắc lại phần không đổi. Quy tắc đầy đủ, ví dụ dài và bảng lỗi vẫn nằm ở contract gốc (có link); ở đây ghi đủ để làm việc.
>
> **Ký hiệu:** 🔧 = sửa API đang có · ➕ = thêm mới · **BE** / **FE** = việc phải làm. Mã `D1…D6`, `V1…V4`, `E1…E4` là mã việc BE trong `flow3.md` mục "Sửa logic trùng lịch"; mã `M1…M9`, `#1…#13` là mã trong `flow4.md` mục "Đổi nghiệp vụ mốc thời gian chặng & bàn giao".
>
> **DB:** vẫn là Physical ERD **V9**. Thay đổi dưới đây là logic BE + contract. Riêng `Vehicle.country` (mục B7) **đã có trong DB V9** từ 19/10 (BE Huy, commit `c5d852f`).
>
> **Cập nhật lần 2 (19/10/2026):** `flow3.md` vừa thêm quy tắc **R18 — nước của Driver / Escort / xe** (chỉ cảnh báo FE, BE không chặn). Đã sửa lại B1 (PS6 `country` không còn "FE luôn gửi", chỉ là bộ lọc tùy chọn), B3 (VH1 thêm `country`), B6 (lý do `EmployeeBrief.country`) và thêm **B7** (`Vehicle.country` ở VH1–VH4). Phần còn lại của Flow 3 không đổi.
>
> **Cập nhật lần 3 (19/10, sau khi pull commit `c5d852f` của BE Huy):** (1) `Vehicle.country` đã có trong DB V9, B-F5-05 xong; (2) HO5 chuyển sang JSON + presigned (mục C5, FU3); (3) BE (Huy) bảo FE truyền `country` làm bộ lọc, **ngược R18**: team đã chốt **theo R18**, FE **không** gửi `country` (O-F5-26); (4) upload ảnh multipart → presigned: đã chốt **dùng presigned** cho IN1–IN4, CO1 (O-F5-27), request đổi sang JSON với `photoFiles`; (5) BE trả `country` ở thêm nhiều chỗ: `EmployeeBrief` (assignable, phase 1, driver/escort của segment), Employee detail, Vehicle list/detail/create; `POST/PATCH /employees` và `PATCH /accounts/me` nhận `country`; provider `country` bắt buộc ISO-2 (Flow 5 không dùng các API này); (6) giới hạn nhập liệu chung (mục 0).

> **Cập nhật lần 4 (19/10):** `vehicleCode` (VH3) và `providerCode` (PV3) là **mã do BE sinh**, không còn là field của request (FE không nhập, không gửi); đã sửa ở `flow3.md`. Thêm mục B8, dòng 7 của bảng thứ tự, và phần FE của VH3, VH4, PV3, PV4 ở mục E.

> **Cập nhật lần 5 (20/10):** thêm 3 quyết định: (1) **DRV / ESC tự đánh dấu sự cố đã xử lý** (IN11, O-F5-28); (2) **chỉ được tăng mức độ nghiêm trọng, không giảm** (IN12, O-F5-29); (3) **Customer nhận thông báo khi sự cố `HIGH` / `CRITICAL`**, không nhận khi `LOW` / `MEDIUM` (O-F5-30). Sửa lại O-F5-10 và O-F5-16 cho khớp. Danh mục "thế nào là HIGH / CRITICAL" do Khuyên soạn (O-F5-31). Endpoint Flow 5 từ 18 lên **20**. Không có thay đổi Flow 3, 4.
> **Cập nhật 26/10:** (1) **LM được hạ mức độ nghiêm trọng**, chỉ LM; RC, Driver, Escort vẫn chỉ nâng được (IN12 trả `403 SEVERITY_LOWER_MANAGER_ONLY` khi người khác hạ; thay cho `422 SEVERITY_CANNOT_DECREASE`). (2) **Driver / Escort được gán vào chuyến tự hủy sự cố báo nhầm** (IN10) khi sự cố còn `REPORTED` và chưa có chi phí `PENDING`/`APPROVED`; LM vẫn hủy như cũ. (3) **Xe chỉ bị khóa `OUT_OF_SERVICE` khi LM duyệt chi phí `REPLACEMENT_VEHICLE`** (xe không chạy được và cần xe thay), không còn khóa ngay lúc báo cáo IN1, để báo nhầm không để lại xe kẹt. Đổi xe giữa chặng không nhận xe mới đang nằm trong sự cố mở báo không chạy được.

> **Cập nhật lần 6 (20/10):** (1) Customer nhận **mọi thông báo sự cố đã làm sạch từ `HIGH` trở lên**, kể cả khi `HIGH` lên `CRITICAL` (không còn "chỉ báo một lần"); (2) LM **không** mở lại sự cố đã đóng; (3) **không** có bảng lịch sử đổi mức độ. Chốt O-F5-30, O-F5-32.

> **Cập nhật lần 7 (20/10):** (1) **O-F5-07 chốt:** **Driver và Escort đều tạo được cả sự cố xe (IN1) lẫn sự cố ngựa (IN2)**; **RC không tạo** (RC chỉ đọc, bổ sung IN4 / IN5, tăng mức IN12); (2) **O-F5-25 chốt:** sự cố ngay tại điểm bàn giao **không** gửi thêm cảnh báo cho crew chặng sau; (3) **18 điểm O-F5-04 đến O-F5-24 đã được xác nhận** theo cột "Đề xuất". Chỉ còn O-F5-31 (danh mục HIGH / CRITICAL do Khuyên soạn), không chặn code.

> **Cập nhật lần 8 (20/10, TS cũng nhận mọi thông báo sự cố và đổi lộ trình khi được phân công Transport Plan):** **Customer xem được chi tiết sự cố (ẩn chi phí, nút hành động, SĐT); sự cố mới báo LM + RC, TS được phân công.** Khi sự cố `HIGH` / `CRITICAL`, Customer (chủ Booking của Transport) nhận thông báo (O-F5-30) và **bấm vào thông báo là xem chi tiết** bằng **IN8 chỉ đọc, ẩn chi phí / nút hành động / SĐT** (O-F5-16 sửa lại). Customer vẫn không gọi IN7 và mọi API ghi. Mục IN8 có phần "Customer".

> **Cập nhật lần 9 (20/10):** (1) **LM, RC, TS được phân công nhận cảnh báo sự cố ở mọi mức** (kể cả `LOW`, `MEDIUM`); Customer vẫn chỉ từ `HIGH`. (2) **Flow 3 EC2: LM từ chối RETURN thì RoutePlan chuyển `REJECTED_BY_MANAGER` (không còn `CANCELLED`) và báo thẳng Driver + Escort kèm LM Note**, theo UC-58 / BR-066 của Khuyên: mục **D6**. (3) **Flow 4 GPS bàn giao:** BE chỉ nhận vị trí của Driver đang phụ trách chặng `IN_TRANSIT`, Driver 1 không cần tắt vị trí, Driver 2 bị khóa tới khi bật vị trí: mục **C9**. (4) **O-F5-20 chốt lại:** field của screen và DB chủ yếu chỉ khác cách viết, DB còn nhiều field hơn, nên **screen được bổ sung đủ field DB**. (5) UC-59 đã sửa khớp contract. FE: D6 và C9 giao cho **Dương** (mục E).

> **Cập nhật lần 10 (20/10):** thêm **D7** (BE sửa cho khớp contract): Apply Template (Flow 2 D2) phải tạo CDos ở `DRAFT` và **chưa** báo Customer; RP7 là bước **duy nhất** đổi CDos sang `IN_PREPARATION` và RoutePlan sang `CONFIRMED`. BE đang tạo CDos `IN_PREPARATION` ngay lúc Apply Template nên hai trạng thái lệch nhau. RP7 chỉ nhận / từ chối cả RoutePlan, không duyệt từng chặng. Việc BE: `flow5-be-viec-can-sua-flow3-flow4.md` §4c (H1 → H4). Không có thay đổi contract Flow 2, Flow 3 và không có việc FE mới.

> **Mã `O-F5-xx`:** là mã các quyết định của team đã chốt hết (20/10); bảng "Điểm còn mở" đã xóa cho gọn, nội dung đã nằm trong chính contract. **Duy nhất O-F5-31 chưa xong** (danh mục "thế nào là `HIGH` / `CRITICAL`" do Khuyên soạn), không chặn code.

> **BE đọc file này cho nhanh:** [`flow5-be-viec-can-sua-flow3-flow4.md`](flow5-be-viec-can-sua-flow3-flow4.md) — danh sách việc BE phải sửa ở Flow 3 và Flow 4, theo file và hàm, kèm trạng thái đã làm / chưa làm trên `pegaxus-dev`.

### A. Flow 3 — thay đổi 18–19/10/2026 (chưa commit)

**Lý do chung:** test ngày 18/10, gán **cùng một Driver cho nhiều chặng của một TransportPlan** bị chặn `409 SCHEDULE_CONFLICT`, trong khi các chặng của một booking nối tiếp nhau nên không thể giao nhau. Quy tắc đúng cho **Driver, Escort và Xe**: (1) chỉ trùng lịch với chặng của **TransportPlan khác**; (2) cùng TransportPlan (nhiều chặng trong một RoutePlan, hoặc PRIMARY / BACKUP / RETURN) **không bao giờ** trùng; (3) giao nhau chặt: `A.departure < B.arrival` và `A.arrival > B.departure` (chạm đầu mút, ví dụ chặng này đến đúng lúc chặng kia đi, **không** phải trùng). Chi tiết luồng, giả mã `isBusy`, bảng ví dụ: `flow3.md` mục "Sửa logic trùng lịch Driver / Escort / Xe".

#### B1. 🔧 PS6 — Danh sách nhân sự có thể phân công

`GET /api/v1/employees/assignable` (Flow 3, mục 11)

**Request — query thêm / đổi:**

| Query                          | Type   | Bắt buộc                                     | Mô tả                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| ------------------------------ | ------ | -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `transportPlanId`              | uuid   | **Thêm.** FE luôn gửi với `DRIVER`, `ESCORT` | TransportPlan đang phân công. BE bỏ qua chặng của plan này khi xét "đang bận"                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `country`                      | string | **Thêm.** Không                              | **Bộ lọc theo nước (R18).** Mã 2 chữ ISO 3166-1 alpha-2 (ví dụ `FR`), không phân biệt hoa thường, BE tự trim. Có query này thì BE chỉ trả người có `Employee.country` **bằng** giá trị đó; người `country = null` hoặc ở nước khác **bị loại**. **Không gửi** thì không lọc (hành vi cũ). **FE chỉ gửi khi RC chủ động chọn** ở ô "Lọc theo nước" (mặc định "Tất cả nước", gợi ý chọn sẵn nước của `fromLocation` nhưng không tự áp). Sai định dạng (không phải 2 chữ cái, ví dụ `France`) → `400 INVALID_COUNTRY` |
| `availableFrom`, `availableTo` | string | Bắt buộc với `DRIVER`/`ESCORT`               | Thiếu hoặc `availableFrom >= availableTo` → `400 INVALID_DATE_RANGE` (**mới**)                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| `search`                       | string | Không                                        | **Ô tìm kiếm (BE đã có, FE dùng).** Tìm theo **mã nhân viên** (`EmployeeCode`, ví dụ `EMP-2026-081`) **hoặc tên** (`FullName`), chứa chuỗi, không phân biệt hoa thường, BE tự trim, tối đa 200 ký tự (quá → `400 VALIDATION_ERROR`). Kết hợp được với `country` (cả hai cùng áp). FE debounce 300 ms, đổi từ khóa thì về `pageIndex = 1`                                                                                                                                                                           |

```text
GET /api/v1/employees/assignable?role=DRIVER&availableFrom=2026-10-27T06:00:00Z&availableTo=2026-10-27T08:00:00Z&transportPlanId={uuid}&search=nam&pageIndex=1&pageSize=20
```

**Response — đổi:** mỗi item thêm `country` (`"BE"` hoặc `null`) = **nước nhân viên đang công tác hiện tại**, không phải quốc tịch; luôn trả dù query có `country` hay không. Chỉ trả tài khoản `ACTIVE`. `DRIVER`/`ESCORT` chỉ trả người **không bận ở TransportPlan khác**; người đã gán cho chặng khác của **chính plan này vẫn có trong danh sách**.

**Ví dụ lọc:** `GET /api/v1/employees/assignable?role=DRIVER&availableFrom=2026-10-27T06:00:00Z&availableTo=2026-10-27T08:00:00Z&transportPlanId={uuid}&country=FR` → chỉ tài xế có `country = "FR"`. Lọc ra rỗng thì FE hiện "Chưa có nhân sự ở nước này" (không phải lỗi) kèm nút "Bỏ lọc".

**Vì sao sửa:** BE cũ loại cả người đã gán chặng 1 của chính plan, nên người đó biến mất khỏi dropdown chặng 2 (lỗi D5). `country` để RC thấy người đang ở nước nào (R18, B7); người ở nước khác chặng **không bị loại**, FE chỉ hỏi xác nhận.

| BE                                                                                                                                                                                                                                                                                                                                                                                    | FE                                                                                                                                                                                                                                         |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| D5: thêm `Guid? TransportPlanId` vào `AssignableRequest` (query `transportPlanId`); trong điều kiện loại người bận thêm `segment.RoutePlan.TransportPlanId != request.TransportPlanId` khi query có giá trị; đổi `<=`/`>=` thành `<`/`>`. Thêm lọc `country` (tùy chọn), kiểm `INVALID_DATE_RANGE`, `INVALID_COUNTRY`; chỉ tài khoản `ACTIVE`. **Không** thêm lỗi khác nước ở PS3/PS4 | Màn phân công đợt 2 (`SCR-F3-017`): mỗi chặng gọi PS6 kèm `transportPlanId`, **không** gửi `country`; hiển thị `country` từng dòng (`null` = "Chưa rõ"); cảnh báo khác nước theo B7; xử lý `400 INVALID_DATE_RANGE`, `400 INVALID_COUNTRY` |

#### B2. 🔧 PS3, PS4 — Phân công / đổi nhân sự theo chặng

`POST /api/v1/route-plans/{routePlanId}/personnel` (PS3) · `PUT /api/v1/route-plans/{routePlanId}/segments/{routePlanRouteId}/personnel` (PS4)

**Request / Response:** **không đổi** cấu trúc. Đổi hành vi và nội dung `409 SCHEDULE_CONFLICT`:

- Cùng một Driver/Escort được gán cho **nhiều chặng trong cùng request** (kể cả toàn bộ chặng nội bộ) và cho chặng của RoutePlan khác cùng TransportPlan.
- `409 SCHEDULE_CONFLICT` **chỉ** khi người đó có chặng thuộc **TransportPlan khác** (RoutePlan `CONFIRMED`/`ACTIVE`, giao nhau thật sự). `message`: `Driver EMP-XXXX-XXX is already assigned to another Transport TP-YYYYMMDD-XXXX during this time slot.` `value` mô tả chặng của TransportPlan khác, ví dụ:

```json
{
  "isSuccess": false,
  "code": 409,
  "errorCode": "SCHEDULE_CONFLICT",
  "message": "Driver EMP-2026-081 is already assigned to another Transport TP-20261003-0002 during this time slot.",
  "value": {
    "employeeId": "uuid",
    "conflictingSegment": {
      "transportPlanCode": "TP-20261003-0002",
      "plannedDepartureAt": "2026-10-27T13:00:00Z",
      "plannedArrivalAt": "2026-10-27T20:00:00Z",
      "fromLocationName": "Lyon",
      "toLocationName": "Milan"
    }
  }
}
```

**Vì sao sửa:** lỗi vừa gặp khi test (xem lý do chung ở đầu mục A).

| BE                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | FE                                                                                                                                                                                                                                               |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `PersonnelAssignmentService/Service.cs`. **D1** xóa kiểm "chặng này với các chặng khác của chính RoutePlan đang lưu" và mọi chỗ dùng biến `conflict`. **D2** xóa hàm `Overlaps` (không còn nơi dùng). **D3** truy vấn `external` chỉ còn `x.RoutePlan.TransportPlanId != planId` (bỏ vế `RouteType == RETURN`). **D4** đổi `<=`/`>=` thành `<`/`>`; giữ nguyên các điều kiện còn lại (RoutePlan `CONFIRMED`/`ACTIVE`, `ActualArrivalAt == null`, plan/transport chưa `COMPLETED`/`CANCELLED`). **D6** sửa test `Schedule_SamePlanOverlapsRejected_...` thành "cùng plan → thành công", thêm ca khác plan chạm đầu mút → thành công, khác plan giao thật → `409`, PS6 có `transportPlanId` vẫn trả người đã gán | `SCR-F3-017`: cho chọn **cùng một người** ở nhiều chặng; nút "áp dụng cho mọi chặng nội bộ" là tùy chọn. `SCR-F3-019` (Driver schedule conflict): `value` luôn là chặng của TransportPlan **khác** nên không còn trường hợp "tự đụng chính mình" |

#### B3. 🔧 VH1 — Danh sách phương tiện

`GET /api/v1/vehicles` (Flow 3, mục 8)

**Request — query thêm:**

| Query             | Type   | Bắt buộc | Mô tả                                                                                                                                                                                                                                                                                                                                                                                              |
| ----------------- | ------ | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `transportPlanId` | uuid   | Không    | Chỉ có nghĩa khi gửi cùng `availableFrom` + `availableTo`. Màn lập RoutePlan luôn gửi                                                                                                                                                                                                                                                                                                              |
| `country`         | string | Không    | **Bộ lọc theo nước (R18).** Mã ISO-2, không phân biệt hoa thường. Có query này thì chỉ trả xe có `Vehicle.country` **bằng** giá trị đó; xe `country = null` hoặc ở nước khác **bị loại**. Không gửi thì không lọc. **FE chỉ gửi khi RC chủ động chọn** ở ô "Lọc theo nước" (mặc định "Tất cả nước"). Sai định dạng → `400 VALIDATION_ERROR` (lỗi tại field `country`, khác PS6: `INVALID_COUNTRY`) |
| `search`          | string | Không    | **Ô tìm kiếm (BE đã có, FE dùng).** Tìm theo **mã xe** (`vehicleCode`, ví dụ `VH-0003`), **biển số** (`licensePlate`) hoặc **tên xe** (`vehicleName`), chứa chuỗi, không phân biệt hoa thường, tối đa 200 ký tự. Kết hợp được với `country`                                                                                                                                                        |

```text
GET /api/v1/vehicles?pageIndex=1&pageSize=20&transportMode=ROAD&status=AVAILABLE&minCapacity=4&availableFrom=2026-10-27&availableTo=2026-11-01&transportPlanId={uuid}
```

**Response:** mỗi item thêm `country` (xem B7). `isAvailable` giờ chỉ tính chặng của **TransportPlan khác** (giao thật sự). Không gửi `transportPlanId` (màn quản lý xe) thì BE xét mọi plan như cũ.

**Vì sao sửa:** xe vừa gán cho chặng 1 biến mất khỏi dropdown chặng 2; xe của PRIMARY biến mất khi lập BACKUP / RETURN dù R9 cho phép (lỗi V2).

| BE                                                                                                                                                                                                                                                | FE                                                                                                                                           |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| **V2:** `VehicleService/Request.cs` thêm `Guid? TransportPlanId`; trong `!assignments.Any(...)` của `List` (~L56-72, `UnfinishedAssignments()`) thêm `a.RoutePlanRoute.RoutePlan.TransportPlanId != request.TransportPlanId` khi query có giá trị | Màn lập RoutePlan (RP1, RP4) luôn gửi `transportPlanId` của plan đang lập; không gửi `country`; xe khác nước với chặng thì hỏi xác nhận (B7) |

#### B4. 🔧 RP1, RP4 — Tạo / sửa RoutePlan: lỗi xe trùng lịch và xe của RETURN

`POST /api/v1/transport-plans/{transportPlanId}/route-plans` (RP1) · `PUT /api/v1/route-plans/{routePlanId}` (RP4)

**Request:** không đổi.
**Response lỗi — đổi tên mã:** xe trùng lịch trả **`409 VEHICLE_SCHEDULE_CONFLICT`** (trước ghi `SCHEDULE_CONFLICT`), message `A selected vehicle is already assigned to another Transport during this time slot`. `SCHEDULE_CONFLICT` giờ chỉ còn dành cho Driver/Escort (PS3, PS4) và EC1–EC3.
**Hành vi đổi (R9, V1, V3):** xe chỉ trùng lịch với chặng của **TransportPlan khác**; một xe dùng cho nhiều chặng của plan; **RETURN chọn được chính xe đang chở ngựa** (`Vehicle.status = IN_USE`) khi xe đó đã gán cho chặng của chính plan này (các trường hợp khác giữ `422 VEHICLE_UNAVAILABLE`).

**Vì sao sửa:** BE cũ coi chặng PRIMARY cùng plan là bận khi lập RETURN, và chỉ nhận xe `AVAILABLE`/`ASSIGNED`, nên RETURN không dùng lại được xe đang chở ngựa. Đây đúng là tình huống UC-58 (quay đầu giữa đường).

| BE                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        | FE                                                                                        |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| `RoutePlanService/Validation.cs`, `ValidateVehicleAndProviderAsync`. **V1** điều kiện gọn: `item.RoutePlanRoute.RoutePlan.TransportPlanId != plan.TransportPlanId`; xóa `alternativesAreExclusive` và vế `RoutePlanRoutes.Any(RETURN)`; giữ `<`/`>` và `RoutePlan.Status != CANCELLED`. **V3** (~L125) khi `routeType == RETURN` và xe đang gán cho chặng của chính plan, chấp nhận thêm `IN_USE`. **V4** không đổi code BE (BE đã trả `VEHICLE_SCHEDULE_CONFLICT`, contract sửa theo BE) | Xử lý theo `errorCode`: `VEHICLE_SCHEDULE_CONFLICT` (xe) khác `SCHEDULE_CONFLICT` (người) |

#### B5. 🔧 EC1, EC2, EC3 — Đổi lộ trình khẩn cấp: kiểm trùng lịch

`POST /api/v1/route-plans/{routePlanId}/change-request` (EC1) · `.../change-decision` (EC2) · `.../return-activation` (EC3) — Flow 3, mục 12. **UC-58 dùng chính các API này.**

**Request / Response:** không đổi cấu trúc. Đổi hành vi `409 SCHEDULE_CONFLICT` (EC2 khi LM duyệt BACKUP, EC3 khi kích hoạt RETURN): chỉ khi Driver / Escort / xe của lộ trình mới trùng chặng của **TransportPlan khác**; chặng chạm đầu mút không tính; các chặng cùng lộ trình nối tiếp nhau không phải so với nhau.

**Vì sao sửa:** phần đuôi lộ trình luôn kế thừa Driver/Escort của primary (`InheritPersonnel`), nên chặng nối tiếp sát nhau (đến đúng lúc chặng sau đi) bị chặn; thêm nữa BE cũ không lọc theo `TransportPlanId` nên RoutePlan khác của **cùng** TransportPlan cũng làm trùng. Kết quả: LM không duyệt / kích hoạt được trong lúc khẩn cấp.

| BE                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | FE                                                               |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| `RouteChangeService/Execution.cs`, `ValidateResourcesAsync` (gọi từ `Service.cs` ~L100 khi duyệt BACKUP, ~L189 khi kích hoạt RETURN). **E1** xóa khối `proposed.Any(...)` ("Resources overlap within this itinerary"). **E2** truy vấn `db.RoutePlanRoutes...AnyAsync` thêm `x.RoutePlan.TransportPlanId != plan.TransportPlanId` (khi đó `!ownRemaining.Contains(...)` và `x.RoutePlanId != plan.RoutePlanId` thừa, xóa được). **E3** `<=`/`>=` thành `<`/`>`; **giữ** vế chặng thiếu giờ và vế "đã khởi hành thuộc RoutePlan `ACTIVE` của TransportPlan khác vẫn bận". **E4** sửa test `Return_InvalidResourcesFailWithoutChangingRoute` ca `"conflict"` sang `TransportPlanId` khác, thêm ca cùng TransportPlan dùng cùng xe/Driver/Escort → thành công | Không đổi UI; vẫn hiển thị `message` của `409 SCHEDULE_CONFLICT` |

#### B6. ➕ `EmployeeBrief.country`

**Ở đâu:** mọi response có `EmployeeBrief` (Flow 3 mục 3.1: PS1, PS2, PS5, PS6, `Segment.driver/escort`, `assignedEmployees`…). Flow 5 dùng `EmployeeBrief` ở IN8 (`reportedBy`), RT1, IN6, CO3.

```json
{
  "employeeId": "uuid",
  "employeeCode": "EMP-2026-081",
  "fullName": "Tran Van Nam",
  "role": "DRIVER",
  "email": "nam.tran@example.com",
  "avatarUrl": null,
  "country": "BE"
}
```

`country` = `Employee.country` (có từ DB V8) = **nước nhân viên đang công tác hiện tại, không phải quốc tịch**; mã 2 chữ ISO-2, **nullable**, cùng định dạng `Location.country`. **Lý do:** để RC thấy Driver/Escort có đang ở cùng nước với chặng không (R18, B1, B7). **BE:** map `Employee.country`. **FE:** thêm field vào type `EmployeeBrief`; hiển thị là tùy chọn.

#### B7. ➕ `Vehicle.country` và cảnh báo khác nước (R18) — VH1, VH2, VH3, VH4

**Lý do:** nhân sự hoặc xe đang ở Anh mà gán chạy chặng ở Ý thì phải mất công đi về. RC cần thấy nước của người/xe lúc chọn. **BE không chặn và không có lỗi riêng khi khác nước**; quyết định thuộc RC.

| API                                    | Thay đổi                                                                                                        |
| -------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| VH1 `GET /api/v1/vehicles`             | Query thêm `country` (B3). Mỗi item trả `country`                                                               |
| VH2 `GET /api/v1/vehicles/{vehicleId}` | Response thêm `country`                                                                                         |
| VH3 `POST /api/v1/vehicles`            | Request thêm `country` (không bắt buộc, ISO-2). Sai định dạng → `400 VALIDATION_ERROR`. Response thêm `country` |
| VH4 `PUT /api/v1/vehicles/{vehicleId}` | Request thêm `country` (gửi `null` hoặc rỗng để xóa). Response thêm `country`                                   |

```json
{
  "vehicleId": "uuid",
  "vehicleCode": "VH-0003",
  "licensePlate": "AB-123-CD",
  "country": "BE",
  "…": "các field còn lại không đổi"
}
```

`country` = nước xe **đang đóng/hoạt động hiện tại**, nullable. Flow 5 không gọi trực tiếp VH1–VH4 nhưng UC-58 (RC lập BACKUP / RETURN bằng RP1, chọn xe thay thế) đi qua màn này.

| BE                                                                                                                                                               | FE                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Map `Vehicle.country` ở VH1–VH4 (DB V9 đã có cột từ 19/10, B-F5-05); validate ISO-2 (`400 VALIDATION_ERROR`); không thêm kiểm tra khác nước ở PS3, PS4, RP1, RP4 | Dropdown Driver / Escort / xe luôn hiển thị `country` từng dòng (`null` = "Chưa rõ"). Khi RC chọn, so `country` của người/xe với `country` của `fromLocation` của chặng: cả hai có giá trị và khác nhau thì mở popup "…đang ở {nước}, chặng bắt đầu ở {nước}. Bạn vẫn muốn tiếp tục chọn?" (**Tiếp tục chọn** giữ lựa chọn, **Chọn người khác** bỏ). `null` thì không popup. Áp dụng `SCR-F3-017`, `SCR-F3-018`, route builder; "Áp dụng cho mọi chặng nội bộ" thì hỏi một lần. Form thêm/sửa xe có ô `country`, danh sách xe có cột `country` |

#### B8. 🔧 VH3, PV3 — Mã xe và mã đối tác do BE sinh

**Lý do:** mã (`vehicleCode`, `providerCode`) là định danh hệ thống, người dùng không nên tự đặt; để FE nhập thì dễ trùng, sai định dạng. BE sinh khi tạo rồi trả trong response.

| API                                                | Request                                         | Response / lỗi                                                                                                                             |
| -------------------------------------------------- | ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| VH3 `POST /api/v1/vehicles`                        | **Bỏ** `vehicleCode`. FE không nhập, không gửi  | `201` trả `vehicleCode` do BE sinh (đề xuất `VEH-yyyyMMdd-0001`). Bỏ lỗi `409 VEHICLE_CODE_DUPLICATED`; còn `409 LICENSE_PLATE_DUPLICATED` |
| VH4 `PUT /api/v1/vehicles/{vehicleId}`             | Không có `vehicleCode` (vốn không sửa được)     | Không đổi                                                                                                                                  |
| PV3 `POST /api/v1/transport-providers`             | **Bỏ** `providerCode`. FE không nhập, không gửi | `201` trả `providerCode` do BE sinh (đề xuất `PRV-yyyyMMdd-0001`). Bỏ lỗi `409 PROVIDER_CODE_DUPLICATED`; còn `409 TAX_CODE_DUPLICATED`    |
| PV4 `PUT /api/v1/transport-providers/{providerId}` | Không có `providerCode` (bất biến)              | Không đổi                                                                                                                                  |

Dạng mã do BE chọn, FE chỉ hiển thị, **không phụ thuộc vào định dạng**. Các mã trong ví dụ của contract chỉ để minh họa. VH1, VH2, PV1, PV2 vẫn trả mã như cũ.

| BE                                                                                                                                                                                                                                                  | FE                                                                                                                                                                                                                                  |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Việc G1, G2, G3 trong `flow5-be-viec-can-sua-flow3-flow4.md`: bỏ `VehicleCode` / `ProviderCode` khỏi request tạo, sinh mã duy nhất (vòng lặp kiểm trùng như `GenerateCodeAsync` của Route, RoutePlan), bỏ hai lỗi trùng mã, sửa test và dữ liệu mẫu | Form thêm xe (VH3) và form thêm đối tác (PV3, `SCR-F3-021`): **bỏ ô nhập mã**, không gửi field mã. Form sửa và trang chi tiết hiện mã ở chế độ chỉ đọc. Sau khi tạo thành công, hiển thị mã trả về trong thông báo / trang chi tiết |

---

### C. Flow 4 — thay đổi 19/10/2026 (chưa commit)

**Lý do chung:** team chốt lại cách ghi `actual_departure_at` / `actual_arrival_at` để **xác định ai chịu trách nhiệm ngựa trong từng khoảng thời gian**. **Giờ ký biên bản là mốc chính thức**; một Driver chạy liền hai chặng thì **miễn biên bản**; GPS 500 m chỉ ghi giờ đến **tạm ở ranh giới miễn biên bản**, ranh giới cần biên bản thì GPS **không ghi gì**; popup ở điểm cuối chặng hiện **một** lựa chọn theo `handoverRequired`. Quy tắc M1–M9, bảng 13 việc BE và ví dụ theo thời gian: `flow4.md` mục "Đổi nghiệp vụ mốc thời gian chặng & bàn giao". Dưới đây chỉ ghi API có đổi.

> ✅ **19/10 (lần 2):** `flow4.md` đã sửa theo quy tắc team (GPS không ghi giờ ở ranh giới cần biên bản; popup một lựa chọn theo §handoverRequired§; bỏ việc #7, #9). C1, C2, C8 dưới đây khớp bản đã sửa.

#### C1. 🔧 GP2 — Driver gửi vị trí

`POST /api/v1/transports/{transportId}/locations` (Flow 4, mục 7)

**Request:** không đổi (`latitude`, `longitude`, `recordedAt`, `speedKmh?`, `headingDegrees?`, `accuracyMeters?`, `routePlanRouteId?`).

**Response — thêm `arrival`:**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Location accepted",
  "value": {
    "serverTime": "2026-10-14T15:40:15Z",
    "arrival": {
      "boundaryNo": 3,
      "fromRoutePlanRouteId": "uuid-seg-2",
      "toRoutePlanRouteId": "uuid-seg-3",
      "arrivalAt": "2026-10-14T15:40:05Z",
      "handoverRequired": false,
      "location": {
        "locationName": "Lille Rest Stop",
        "latitude": 50.6292,
        "longitude": 3.0573
      },
      "radiusMeters": 500,
      "existingHandover": null
    }
  }
}
```

`arrival = null` khi xe chưa vào 500 m điểm cuối chặng đang đi. **Ranh giới miễn biên bản** (`handoverRequired = false`): trả **đúng một lần** lúc xe vừa vào 500 m, BE vừa tự ghi `actual_arrival_at` tạm (ví dụ trên). **Ranh giới cần biên bản** (`handoverRequired = true`, gồm chặng cuối): BE **không ghi giờ**, `arrivalAt = null`, và `arrival` trả ở **mọi lần gọi** trong 500 m (FE tự chỉ mở popup một lần cho mỗi `fromRoutePlanRouteId`). `toRoutePlanRouteId = null` ở chặng cuối. `existingHandover` = `{ handoverRecordId, status }` hoặc `null`.

**Vì sao sửa:** FE cần biết lúc nào mở popup và popup nào: `handoverRequired = false` → "Cập nhật giờ đến" (HO7); `handoverRequired = true` → gợi ý "Tạo biên bản" (HO3). Chỉ hiện một loại, không hiện cả hai. **Liên quan Flow 5:** sự cố báo gần điểm cuối chặng; xem mục IN1 (R4).

| BE                                                                                                                                                                                                                                                                                                                                                                                                                                                                              | FE                                                                                                                                                                                                                                                                            |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `LocationTrackingService/Locations.cs:35-45` (#6): **chỉ khi ranh giới sau chặng miễn biên bản**: ghi `actual_arrival_at` chặng đã đi mà còn `null` (**không ghi đè** giờ đã có) và ghi luôn `actual_departure_at` chặng kế cùng giá trị (M8); ranh giới cần biên bản thì **không ghi gì** — trước đây chặng 2 trở đi của một Driver chạy suốt không bao giờ có `actual_departure_at` nên geofence không chạy. Trả `arrival` kèm `location`, `radiusMeters`, `existingHandover` | Feature `location-sharing`: mở popup khi `arrival != null` (không lưu, tải lại là mất). Tự tính khoảng cách (Haversine) để hiện đếm ngược khi xe sắp ra khỏi 500 m (O-F4-39, `ARRIVAL_WARN_METERS` = 400 m). Chi tiết popup: `screen/flow4-frontend-task-assignment.md` mục G |

#### C2. 🔧 OT4 (và OT3) — Các chặng + ranh giới bàn giao

`GET /api/v1/transports/{transportId}/segments` (OT4) · `GET /api/v1/transports/{transportId}/overview` (OT3)

**Request:** không đổi.

**Response OT4 — mỗi `handoverBoundaries[]` thêm / đổi:**

| Field                  | Đổi               | Mô tả                                                                                                                                            |
| ---------------------- | ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| `handoverRequired`     | ➕ boolean        | `false` chỉ ở ranh giới giữa mà hai chặng **cùng `driver_employee_id`** (Escort không tính; chặng thuê ngoài không bao giờ miễn). Còn lại `true` |
| `arrivalAt`            | ➕ string \| null | `actual_arrival_at` của chặng `from` (GPS hoặc HO7 ghi ở ranh giới miễn biên bản; HO5 ghi ở ranh giới cần biên bản, nên `null` cho tới khi ký)   |
| `createModes`          | ➕ string[]       | `START_NOW` (LM, RC, DRV, ESC), `SCHEDULE` (LM, RC, TS). `[]` khi `canCreate = false`                                                            |
| `canCreate`            | 🔧                | Thêm điều kiện `handoverRequired = true`                                                                                                         |
| `allowedHandoverTypes` | 🔧                | `[]` ở ranh giới miễn biên bản                                                                                                                   |

**Response OT4/OT3 — `segment.status` (M9):** `PLANNED` khi chưa có `actual_departure_at`; `IN_TRANSIT` khi có `actual_departure_at` và **chưa có** `actual_arrival_at`; `COMPLETED` khi có `actual_arrival_at` (giờ đến chỉ có khi ranh giới đã xong). `actualDepartureAt` / `actualArrivalAt` ở ranh giới cần biên bản là giờ ký (HO5); OT3 `transport.actualArrivalAt` = giờ ký biên bản `DELIVERY` (M7).

**Vì sao sửa:** FE cần `handoverRequired` để chọn popup và ẩn nút tạo biên bản ở ranh giới miễn biên bản. **Liên quan Flow 5:** IN1 kiểm xe theo chặng hiện tại, RT1 trả `currentSegment`; vì GPS không ghi giờ đến ở ranh giới cần biên bản nên luôn có đúng một chặng `IN_TRANSIT` (mục C8).

| BE                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | FE                                                                                                                                                                                                              |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| #4 `Common/TransportItinerary.cs:109` (`CanCreate`), record `Boundary`, `TransportService/Response.cs:78` (`HandoverBoundary`): thêm 3 field, ranh giới miễn có `allowedHandoverTypes = []`, `canCreate = false`. #7 `StatusOf`, `Current`, `Journey.cs`: **không cần sửa logic** (giờ đến chỉ có khi ranh giới xong). #8 cột `RoutePlanRoute.status` đã có nhưng service chưa ghi: hoặc ghi cột tại HO5, HO7, GP2 cùng lúc với giờ, hoặc suy theo M9 — **đừng để cột và API lệch nhau**. #9 điều kiện "chặng chưa xong" `ActualArrivalAt == null` ở `CompletionEffects.cs:98`, `VehicleService/Service.cs:190`, `PersonnelAssignmentService/Service.cs:165,168,293`: **giữ nguyên** | Tab 2 chỉ hiện nút tạo theo `canCreate` / `createModes`; thẻ chặng hiện `status` theo BE (ranh giới cần biên bản: chặng cũ vẫn "Đang di chuyển", chặng sau `PLANNED` tới khi ký). Làm mới OT3, OT4 sau HO5, HO7 |

#### C3. 🔧 HO3 — Tạo biên bản

`POST /api/v1/transports/{transportId}/handover-records`

**Request:** `startNow` đổi nghĩa: `true` = tạo và `IN_PROGRESS` ngay (LM, RC, DRV, ESC); `false` = lên lịch `PLANNED` (**LM, RC, TS**). **TS chỉ được `startNow = false`**, gửi `true` → `403 FORBIDDEN`.
**Response:** `201`, `HandoverRecord`; `availableActions` của `PLANNED` là `["START", "CANCEL"]` (không còn `COMPLETE`).
**Lỗi thêm:** `422 HANDOVER_NOT_REQUIRED` (ranh giới giữa mà hai chặng cùng Driver; không cho tạo tự nguyện).

**Vì sao sửa:** miễn biên bản khi cùng người (O-F4-36); TS được giúp lên lịch (O-F4-40).

| BE                                                                                                                                                                                                                                                                                                                                        | FE                                                                                                  |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| #3 `CompletionEffects.cs:36` (`ValidateBoundary`, gọi từ `Creation.cs:56`, `Completion.cs:37`): từ chối `TRANSFER`/`BORDER_HANDOVER` khi `from.DriverEmployeeId == to.DriverEmployeeId`. #13 `Creation.cs:25`, `JwtExtensions.cs:157` (`HandoverOperatorPolicy`): cho TS gọi HO3 nhưng chỉ `startNow = false` (TS vẫn không gọi HO4, HO5) | Nút tạo theo `createModes`; xử lý `422 HANDOVER_NOT_REQUIRED` bằng cách hiện `message` rồi về Tab 2 |

#### C4. 🔧 HO4 — Bắt đầu xử lý biên bản `PLANNED`

`POST /api/v1/handover-records/{handoverRecordId}/start`

**Request / Response:** không đổi. **Hành vi:** người bấm là Driver/Escort được phân công vào chặng `from` hoặc `to` (hoặc LM, RC); **TS không**. `PLANNED` bắt buộc qua HO4 mới sang `IN_PROGRESS` rồi mới hoàn tất được. **Lý do:** `PLANNED` không còn hoàn tất thẳng (O-F4-40). **BE:** #11 `Completion.cs:28`, `Mapping.cs:28-32`. **FE:** biên bản `PLANNED` chỉ có nút [Bắt đầu xử lý], chưa có form kiểm đếm.

#### C5. 🔧 HO5 — Hoàn tất bàn giao

`POST /api/v1/handover-records/{handoverRecordId}/complete` · `application/json` (đổi từ multipart 19/10)

**Request — thêm 2 field bắt buộc:**

| Field       | Type   | Mô tả                                                                                                       |
| ----------- | ------ | ----------------------------------------------------------------------------------------------------------- |
| `latitude`  | number | Vị trí thiết bị lúc bấm hoàn tất, −90…90. BE kiểm còn trong **500 m** quanh điểm bàn giao rồi bỏ, không lưu |
| `longitude` | number | −180…180                                                                                                    |

**Đổi định dạng body (BE Huy, 19/10, `FE_API_CHANGES_2026-10-18.md` mục 2.6):** HO5 **không còn nhận `multipart/form-data`** (gửi multipart → `415`). Body là JSON gồm `lastUpdatedAt`, `horseConditionNote`, `documentHandoverNote`, `equipmentHandoverNote`, `discrepancyNote`, các field bên giao / nhận (`locationName`, `address`, `country`, `fromPartyName`, `fromContactName`, `fromContactPhone`, `toPartyName`, `toContactName`, `toContactPhone`), cộng `latitude`, `longitude` ở trên, và `senderSignature`, `receiverSignature` = `{ "publicId": "…" }`. Ảnh chữ ký (PNG thật, ≤ 200 KB, hai lần upload riêng) upload trước qua `POST /uploads/signature` → upload thẳng lên Cloudinary → `POST /uploads/confirm`. `senderSignatureUrl` / `receiverSignatureUrl` trong `HandoverRecord` nay là **URL ký 5 phút**. **`flow4.md` HO5 (mục 8) vẫn ghi multipart: cần BE/BA cập nhật.**

**Response — `HandoverRecord` thêm** `geofence`: `{ "latitude": 50.6292, "longitude": 3.0573, "radiusMeters": 500 }` (`null` với `OTHER`) để FE tự tính khoảng cách bật/tắt nút [Hoàn tất].

**Hành vi đổi:** chỉ nhận biên bản `IN_PROGRESS` (`PLANNED` → `409 INVALID_HANDOVER_STATUS`); ngoài 500 m → `422 NOT_IN_HANDOVER_RADIUS` (`OTHER` không kiểm); giờ ký `T = completed_at` **gán thẳng** `actual_arrival_at` chặng `from`, `actual_departure_at` chặng `to`, `Transport.actual_departure_at` (`PICKUP`), `Transport.actual_arrival_at` + `completed_at` (`DELIVERY`); đặt `status` chặng theo M9.

**Vì sao sửa:** giờ ký là mốc chuyển trách nhiệm (M6, M7), đảo quy tắc cũ "GPS ưu tiên, biên bản là fallback".

| BE                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | FE                                                                                                                                                                                                                                                                                                                                                |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| #1 `HandoverService/CompletionEffects.cs:72-73` ghi đè vô điều kiện. #2 `CompletionEffects.cs:78,85` ghi đè giờ Transport. #12 `Completion.cs` / `Request.cs` / `Response.cs`: nhận `latitude`/`longitude`, tính khoảng cách tới điểm bàn giao (`toLocation` chặng `from`; `fromLocation` chặng 1 với `PICKUP`; `toLocation` chặng cuối với `DELIVERY`) ≤ `TrackingOptions.GeofenceRadiusMeters` (500). #10 đảo test `Complete_PreservesGpsArrivalAndExistingDepartureTimes` (`HandoverCompletionTests.cs:72`) và `LocationTrackingTests.cs:64`; thêm test cho M2, M3, M4, M8 | Gửi `latitude`/`longitude` từ `getCurrentPosition`; nút [Hoàn tất] chỉ bật khi đủ 2 chữ ký và khoảng cách tới `geofence` ≤ `radiusMeters` (ngoài: "Bạn chưa ở trong 500 m quanh điểm bàn giao (còn X m)"); xử lý `422 NOT_IN_HANDOVER_RADIUS`; nhắc "Giờ bấm Hoàn tất là giờ kết thúc chặng trước và bắt đầu chặng sau"; làm mới OT3, OT4 sau HO5 |

#### C6. ➕ HO7 — Driver xác nhận đã đến điểm cuối chặng (miễn biên bản)

`POST /api/v1/transports/{transportId}/segments/{routePlanRouteId}/arrival` · Role: `DRV` (Driver của chặng `from`)

**Request:**

```json
{ "latitude": 50.6301, "longitude": 3.0562 }
```

BE chỉ dùng toạ độ để kiểm xe còn trong 500 m rồi bỏ, **không lưu**; giờ ghi là giờ server.

**Response `200`:**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Segment arrival confirmed successfully",
  "value": {
    "boundaryNo": 3,
    "from": {
      "routePlanRouteId": "uuid-seg-2",
      "status": "COMPLETED",
      "actualDepartureAt": "2026-10-14T12:10:00Z",
      "actualArrivalAt": "2026-10-14T15:46:10Z"
    },
    "to": {
      "routePlanRouteId": "uuid-seg-3",
      "status": "IN_TRANSIT",
      "actualDepartureAt": "2026-10-14T15:46:10Z",
      "actualArrivalAt": null
    }
  }
}
```

**Lỗi:** `404 SEGMENT_NOT_FOUND`, `409 SEGMENT_NOT_STARTED`, `409 ARRIVAL_LOCKED` (xe đã ra khỏi 500 m, giữ giờ GPS), `422 NOT_IN_ARRIVAL_RADIUS`, `422 HANDOVER_REQUIRED` (ranh giới cần biên bản, dùng HO3), `400 VALIDATION_ERROR`, `403 FORBIDDEN`, `409 INVALID_TRANSPORT_STATUS`.

**Vì sao thêm:** cùng Driver chạy liền hai chặng thì không có biên bản, nhưng vẫn cần giờ đến chính xác để xác định trách nhiệm; Driver cập nhật giờ từ popup (M4).

| BE                                                                                                                                                                                                                                                                        | FE                                                                                                                                                                                                                                          |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| #5 thêm endpoint theo bốn bước kiểm của `flow4.md` HO7 (quyền → ranh giới miễn → bán kính 500 m → ghi `from.actual_arrival_at = now()` và `to.actual_departure_at = now()` (ghi đè giờ GPS tạm); không đổi `Transport`, `RoutePlan`, `Vehicle`, không ghi `Notification`) | Chỉ gọi từ popup điểm cuối chặng (feature `location-sharing`), không có nút ở nơi khác. Đóng popup hoặc `ARRIVAL_LOCKED` / `NOT_IN_ARRIVAL_RADIUS` → đóng, giữ giờ GPS, không thử lại. Cờ `FEATURES.segmentArrival` + mock khi BE chưa xong |

#### C7. Các thay đổi Flow 4 còn lại (không có request / response mới)

| Chỗ                                         | Đổi                                                                                           | Việc                          |
| ------------------------------------------- | --------------------------------------------------------------------------------------------- | ----------------------------- |
| Quyền Flow 4                                | HO3: TS thêm (chỉ `startNow = false`); HO7: chỉ DRV                                           | BE cập nhật policy (#13)      |
| Thông báo Flow 4                            | HO3 `startNow = false`: người lên lịch là LM/RC/**TS**                                        | BE: dòng "Handover scheduled" |
| Quy tắc Flow 4                              | R7 (HO3 thêm `422 HANDOVER_NOT_REQUIRED`), R9 (HO5 chỉ `IN_PROGRESS`, 500 m), R17 mới (M1–M9) | BE, FE đọc                    |
| Mục "Tài liệu khác cần cập nhật" của Flow 4 | UC-62, BR-045, BR-046, UC-53 AC, screen §3 §7 §12 cần sửa theo giờ ký là mốc chính thức       | BA/PO                         |

#### C8. ➕ Giờ đi / giờ đến thực tế (`actual_departure_at`, `actual_arrival_at`): Flow 5 dùng thế nào

**Quy tắc đã chốt (team 19/10, `flow4.md` M3, M9 đã sửa theo):**

1. **Ranh giới cần bàn giao (`handoverRequired = true`: khác Driver, có chặng thuê ngoài, đầu và cuối chuyến):** giờ đến chặng trước và giờ đi chặng sau **chỉ do giờ ký (HO5)**. **GPS 500 m tuyệt đối không ghi giờ.** Chưa ký = chưa có `actual_arrival_at` = chặng chưa xong.
2. **Ranh giới miễn biên bản (cùng một Driver chạy suốt):** mới dùng GPS 500 m (tạm) hoặc nút cập nhật của Driver (HO7) để ghi giờ đến chặng trước và giờ đi chặng sau.
3. **Popup một lựa chọn theo `handoverRequired`** (BE tính từ `driver_employee_id` hai chặng, trả ở GP2 `arrival.handoverRequired` và OT4): `true` → gợi ý **Tạo biên bản** (HO3); `false` → **Cập nhật giờ đến** (HO7). Không hiện cả hai.
4. Hệ quả: **chặng chưa xong = chưa có `actual_arrival_at`**, luôn đúng một chặng `IN_TRANSIT` khi Transport `IN_TRANSIT`. Flow 3 D4/E3 giữ `ActualArrivalAt == null` là đúng, không cần đổi.

**Định nghĩa Flow 5 dùng:**

| Khái niệm                                         | Định nghĩa                                                                                                   |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| **Chặng hiện tại**                                | Chặng có `actual_departure_at` và chưa có `actual_arrival_at` (`IN_TRANSIT`)                                 |
| **Chặng đã đi** (RETURN, EC2/EC3 `superseded_at`) | Chặng có `actual_departure_at` (kể cả đang `IN_TRANSIT`)                                                     |
| **Chặng chưa đi**                                 | Chặng chưa có `actual_departure_at` (`PLANNED`), kể cả khi ranh giới trước nó đang có biên bản `IN_PROGRESS` |
| **Còn bận** (kiểm trùng lịch, xe `IN_USE`)        | Chặng chưa có `actual_arrival_at` (đúng như Flow 3 D4/E3)                                                    |

**Chỗ Flow 5 dùng "chặng hiện tại":** IN1 (R4: xe thuộc chặng hiện tại), IN6 (Driver, Escort), RT1 `currentSegment`, thông báo gửi "Driver + Escort của chặng hiện tại" (IN1 `BOTH`, IN9, IN10, RT3, CO5), RT3 (hold).

**Trường hợp biên: sự cố ngay tại điểm bàn giao** (chặng k đã tới điểm cuối nhưng biên bản `IN_PROGRESS`, chặng k+1 `PLANNED`): chặng k chưa có giờ đến nên vẫn là chặng hiện tại, Driver k còn chịu trách nhiệm. Driver, Escort của k+1 **không** nhận cảnh báo (O-F5-25 đã chốt: chỉ crew chặng hiện tại).

| BE                                                                                                                                                                                                                                                 | FE                                                                                                                                     |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Dùng **một** hàm chung "chặng hiện tại / đã đi / còn bận" theo bảng trên và để IN1, IN6, RT1, RT3, hàm gửi thông báo cùng gọi. Flow 3 B1–B5 giữ nguyên `ActualArrivalAt == null`. Phần GP2 chỉ ghi giờ ở ranh giới miễn biên bản là việc Flow 4 #6 | Không có API mới. Màn báo sự cố (IN1) lấy xe từ `currentSegment` của OT3. Hiển thị `actualDepartureAt`/`actualArrivalAt` ở RT1 như OT4 |

---

#### C9. 🔧 GP2, OT2 — Sau bàn giao chỉ nhận vị trí của Driver đang phụ trách chặng (F5-X8)

`POST /api/v1/transports/{transportId}/locations` (GP2, Flow 4 mục 7) và `GET /api/v1/transports/assigned-to-me` (OT2)

> **Chốt 20/10 (đề xuất từ BE, team đồng ý).** Đây là thay đổi của Flow 4, không phải Flow 5; ghi ở đây để FE/BE sửa cùng đợt.

**Vấn đề hiện tại:** BE nhận vị trí từ **bất kỳ Driver được phân công** của Transport. Ở ranh giới bàn giao có 3 lỗi: (1) Driver 1 phải tự tắt, Driver 2 phải tự mở và bấm Start; Driver 2 quên thì không có vị trí nào được gửi mà không ai biết. (2) Driver 1 chưa tắt thì hai điện thoại cùng gửi, điểm trên bản đồ nhảy qua lại theo `recordedAt`, geofence của GP2 (500 m) cũng lấy điểm của máy nào đang gửi. (3) Điện thoại Driver 1 bỏ lại ở điểm bàn giao vẫn gửi vị trí cũ, xe trên bản đồ sai sau khi xe đã đi.

**Quyết định:** Driver 1 **không cần tắt** vị trí. BE chỉ nhận điểm của **Driver đang phụ trách chặng `IN_TRANSIT`**; điểm của Driver khác bị bỏ. Sau khi ký biên bản bàn giao (HO5), chặng kế thành `IN_TRANSIT` (M1, M9) và Driver 2 trở thành người được nhận. Đổi lại, **Driver 2 bắt buộc bật vị trí**: FE khóa các chức năng của Driver 2 cho tới khi bật (mục FE bên dưới).

**GP2 — request không đổi. Response thêm hai field:**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Location accepted",
  "value": {
    "serverTime": "2026-10-14T15:40:15Z",
    "arrival": null,
    "accepted": true
  }
}
```

Điểm của Driver **không** phải người phụ trách chặng hiện tại:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Location ignored",
  "value": {
    "serverTime": "2026-10-14T15:40:30Z",
    "arrival": null,
    "accepted": false,
    "reason": "NOT_CURRENT_SEGMENT_DRIVER"
  }
}
```

- `accepted = false`: BE **không** giữ điểm, **không** phát WebSocket, **không** chạy geofence / `arrival`, **không** ghi giờ. Trả `200` (không `403`) vì Driver 1 để app chạy là hợp lệ; FE không được hiện lỗi đỏ.
- "Chặng hiện tại" = chặng `IN_TRANSIT` duy nhất (C8, M9). Transport `READY` (chưa chặng nào `IN_TRANSIT`) thì theo hàm `CurrentSegment` hiện có (chặng `displayOrder` nhỏ nhất). Chặng hiện tại thuê ngoài (`driver = null`) thì mọi điểm bị bỏ.
- Trước khi ký biên bản, chặng k còn `IN_TRANSIT` nên **Driver 1 vẫn là người được nhận**: `arrival` và geofence ở điểm bàn giao vẫn chạy theo máy Driver 1 như cũ.
- Driver 2 chưa gửi điểm nào thì `truck` ở GP1 đứng ở điểm cuối của Driver 1; FE Tab 4 tính `LOST` theo `recordedAt` (E4 Flow 4) nên Back Office thấy mất tín hiệu. Chưa có cảnh báo riêng cho RC (không làm đợt này).
- `403 FORBIDDEN` (không phải Driver được phân công) và `409 INVALID_TRANSPORT_STATUS` giữ nguyên. GP3 giữ nguyên, Driver 2 từ chối quyền vẫn gọi GP3 báo RC. Không đổi DB.

**OT2 — thêm một field vào `currentSegment`:** `isMine` (boolean) = người gọi là Driver hoặc Escort của chặng này. FE dùng `myRole = "DRIVER"` và `currentSegment.isMine = true` và `status = "IN_TRANSIT"` để biết mình phải chia sẻ vị trí (hiện OT2 không cho biết chặng hiện tại có phải của mình không).

**Thông báo bàn giao (Flow 4 bảng Thông báo):** dòng `HO5 TRANSFER` (và `BORDER_HANDOVER`, `CARRIER_HANDOVER` khi B-03 xong) gửi Driver, Escort của chặng `to`: nội dung thêm câu nhắc cho **Driver** "Open the trip and turn on location sharing". Tiêu đề, `action_url` giữ nguyên.

**BE:** `LocationTrackingService/Locations.cs` `RecordAsync`: sau `DriverTransportAsync` và `EffectiveSegmentsAsync`, lấy `CurrentSegment(segments, transport.Status)`; nếu `DriverEmployeeId` của nó khác Driver đang gọi thì trả `accepted = false` ngay (trước khi cập nhật `entry.Latest`, geofence, `PublishAsync`). `LocationTrackingService/Response.cs`: thêm `Accepted`, `Reason`. OT2 (`TransportService/Queries.cs`, `Mapping.cs`, `Response.cs` `SegmentBrief`): thêm `isMine`. Nội dung thông báo ở `HandoverService` (HO5). Test: Driver 1 gửi sau khi ký HO5 thì `accepted = false`, `truck` không đổi; Driver 2 gửi thì `accepted = true`; trước khi ký, Driver 1 vẫn được nhận và vẫn có `arrival`.

**FE (Dương):** xem mục E.

---

### D. Flow 5 yêu cầu Flow 3 / 4 / 6 / 8 sửa hoặc thêm

Những mục này **do Flow 5 thêm**, chưa nằm ở contract Flow 3/4. Khi BE làm xong thì sửa luôn contract gốc.

#### D1. ➕ EC1 — thêm `incidentReportId` (F5-X1)

`POST /api/v1/route-plans/{routePlanId}/change-request` · Role: RC

**Request — thêm 1 field tùy chọn:**

| Field              | Type | Bắt buộc | Mô tả                                                                                                                                                      |
| ------------------ | ---- | -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `incidentReportId` | uuid | Không    | Sự cố gây ra yêu cầu đổi lộ trình. Có thì BE kiểm sự cố cùng Transport với RoutePlan và còn `REPORTED`/`PENDING` (nếu không `422 INVALID_INCIDENT_STATUS`) |

```json
{
  "reason": "Snow closed the primary road section near Calais",
  "newEstimatedArrivalAt": "2026-10-28T10:00:00Z",
  "estimatedExtraCost": 30000000,
  "incidentReportId": "uuid"
}
```

**Response:** không đổi (`routePlanId`, `routeType`, `status: "CONFIRMED"`, `requestedAt`). **Hành vi thêm:** `incidentCode` vào nội dung thông báo cho LM; sự cố `REPORTED → PENDING` (O-F5-05). Không đổi trạng thái RoutePlan (O-F5-04).
**Vì sao thêm:** UC-58 bước 4 gắn đề xuất chuyển lộ trình với sự cố; thiếu thì sự cố không biết đã có người xử lý.
**BE:** nhận field, kiểm, cập nhật trạng thái sự cố trong cùng transaction. **FE:** màn "Điều phối lộ trình" (RT1) gửi `incidentReportId` khi RC bấm [Gửi Đề Xuất Cho Quản Lý].

#### D2. 🔧 EC2 — `incidentReportId`, báo cả Escort, LM tự duyệt không cần EC1 (F5-X2)

`POST /api/v1/route-plans/{routePlanId}/change-decision` · Role: LM

**Request — thêm** `incidentReportId` (uuid, tùy chọn, giống D1). Các field khác (`lastUpdatedAt`, `decision`, `note`) không đổi.
**Response:** không đổi.
**Hành vi đổi:**

1. BACKUP `APPROVE`: thông báo gửi thêm cho **Escort** của chặng hiện tại (Flow 3 hiện chỉ Driver). UC-58 bước 6 yêu cầu báo cả hai.
2. Làm rõ: LM gọi thẳng EC2 với BACKUP `CONFIRMED` **không cần RC gửi EC1 trước** (UC-58 ALT-03: RC vắng).
3. `REJECT` chính là nút **[Từ chối / Yêu cầu lập phương án khác]** ở màn điều phối (screen §6), `note` ≥ 10 ký tự. **BACKUP:** RoutePlan vẫn `CONFIRMED`, RC được báo để lập phương án khác. **RETURN:** đổi theo **D6** (20/10): `REJECTED_BY_MANAGER` và báo cả Driver, Escort.

**Vì sao sửa:** UC-58 bước 6, ALT-03; screen §6. **BE:** thêm người nhận Escort, bỏ ràng buộc "phải có EC1 trước" nếu đang có, nhận `incidentReportId`. **FE:** nút duyệt / từ chối ở màn điều phối gọi EC2; hiện lỗi `422 INVALID_INCIDENT_STATUS`.

#### D3. 🔧 RP1 — LM cũng được tạo RoutePlan `RETURN` (F5-X3)

`POST /api/v1/transport-plans/{transportPlanId}/route-plans`

**Request:** không đổi cấu trúc (`routeType = "RETURN"`, `routeNote` ≥ 10 ký tự, `action = "SAVE_DRAFT"`, …); **thêm** `incidentReportId` (uuid, tùy chọn, chỉ cho `RETURN`).
**Hành vi đổi:** role gọi RP1 (và sửa bằng RP4 `PUT /route-plans/{routePlanId}`) với `routeType = RETURN` từ `RC` thành **`RC`, `LM`** (bảng endpoint Flow 3 hiện ghi "RC (PRIMARY, BACKUP, RETURN); LM (BACKUP)"), cùng điều kiện (`Transport = IN_TRANSIT`, CDos `APPROVED`, chưa có RETURN nào chưa hủy). Các bước sau (EC2 tạo `EXTRA`, RP7, Customer nộp, `EXTRA` `APPROVED`, EC3, EC4) **giữ nguyên** (O-F5-01).
**Vì sao sửa:** UC-58 ALT-03 (RC vắng, LM trực tiếp chọn phương án). **BE:** mở role + nhận `incidentReportId`. **FE:** nút [Kích hoạt Lộ Trình Quay Đầu] ở screen §6 hiện cho LM; gọi RP1 → EC2.

#### D4. 🔧 Flow 4 OT3 / OT1 — link chi tiết sự cố hết vô hiệu (F5-X4)

`GET /api/v1/transports/{transportId}/overview` (OT3)

**Request / Response:** không đổi (`activeIncidents[]`: `incidentReportId`, `incidentCode`, `category`, `status`, `title`, `occurredAt`, `severity`, `description`; `CUS` **không thấy mảng này** (luôn `[]`); Customer vào chi tiết từ thông báo qua IN8, O-F5-16).
**Đổi:** Flow 5 đã có route. **FE** bỏ trạng thái "vô hiệu": LM/RC/TS mở `/admin/incidents/{incidentReportId}`; DRV/ESC mở `/crew/incidents/{incidentReportId}`; Customer mở màn sự cố `/bookings/{bookingId}/transports/{transportId}/incidents/{incidentReportId}` từ thông báo (IN8, O-F5-16), không có link từ danh sách. Nút **[Khai báo Sự cố]** ở Tab 3 / Home dùng `effects.canReportIncident` (HL1) trỏ tới form IN1 / IN2. **BE:** Flow 4 OT3 trả `activeIncidents = []` cho `CUS` (sửa so với O-F4-04). Cập nhật mục O-F4-16 trong `flow4.md` thành "Flow 5 đã có route".

#### D5. Flow 6 — KHÔNG sửa; Flow 8 — cần filter thông báo (F5-X5, F5-X6)

- **Flow 6 (IV1–IV3, R16):** giữ nguyên quyết định team: LM **nhập tay** dòng `EMERGENCY_COST`, `emergencyCostRequestId` luôn `null`. Flow 5 chỉ cung cấp số chuẩn `approvedTotal` (IN7, IN8, CO2) để LM tham khảo. Không có việc cho BE/FE Flow 6 (O-F5-13).
- **Flow 8 `GET /notifications` (chưa có contract):** cần filter `type` (nhiều giá trị: `INCIDENT`, `HORSE_HEALTH`, `EMERGENCY_COST`, `ROUTE`), `priority`, `status`, và `unread-count` theo nhóm khẩn cấp cho Notification Center (UC-57 ALT-01). Fallback polling 15 giây dùng `unread-count`. **BE Flow 8** làm khi viết contract.

#### D6. 🔧 EC2 — LM từ chối RETURN: `REJECTED_BY_MANAGER` + báo thẳng Driver, Escort (F5-X7)

`POST /api/v1/route-plans/{routePlanId}/change-decision` · Role: LM · **chỉ nhánh `routeType = RETURN` và `decision = REJECT`**

> **Chốt 20/10:** đổi Flow 3 theo UC-58 kịch bản B và BR-066 của Khuyên. Mục này **thay D2 mục 3** cho riêng RETURN. `REJECT` của **BACKUP giữ nguyên** (RoutePlan vẫn `CONFIRMED`, chỉ báo RC).

**Request:** không đổi cấu trúc. `note` (≥ 10 ký tự, bắt buộc khi `REJECT`) **chính là LM Note** gửi cho tổ lái, nên FE phải gắn nhãn rõ.
**Response:** không đổi cấu trúc; `value.status` đổi từ `"CANCELLED"` thành **`"REJECTED_BY_MANAGER"`**.

|                             | Trước (Flow 3 hiện tại)              | Sau                                                                                                                                                    |
| --------------------------- | ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Trạng thái RoutePlan RETURN | `DRAFT → CANCELLED`                  | `DRAFT → REJECTED_BY_MANAGER`. Giá trị này **đã có** trong `route_plan_status` của DB V9 và trong enum BE, **không cần migration**. Là trạng thái cuối |
| `route_note`                | ghi `note`                           | giữ nguyên, ghi `note`                                                                                                                                 |
| Thông báo RC                | có (`HIGH`)                          | giữ nguyên                                                                                                                                             |
| Thông báo Driver + Escort   | **không**                            | **thêm** (xem dưới)                                                                                                                                    |
| Hồ sơ `EXTRA`, `MAIN`       | không đổi gì                         | không đổi gì                                                                                                                                           |
| Gửi lại RETURN              | RC (hoặc LM) tạo RETURN mới bằng RP1 | **vẫn như vậy**: `REJECTED_BY_MANAGER` không tính là "RETURN chưa hủy" (R17 Flow 3)                                                                    |

**Thông báo mới cho tổ lái (UC-58 kịch bản B bước 5):**

| Người nhận                                                                                      | `notification_type` | `priority` | Tiêu đề                                                  | Nội dung                                                                                                    | `action_url`                                                                                               |
| ----------------------------------------------------------------------------------------------- | ------------------- | ---------- | -------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Driver và Escort của **chặng hiện tại** (cùng hàm "chặng hiện tại" ở C8; cùng hàm với D2 mục 1) | `ROUTE`             | `URGENT`   | `[MANAGER INSTRUCTION] Hold and follow the instructions` | Nhúng **nguyên văn `note`**. Ý nghĩa: giữ an toàn, chờ, làm đúng chỉ dẫn của LM cho tới khi có cập nhật mới | Có `incidentReportId` thì `/crew/incidents/{incidentReportId}`, không thì `/crew/transports/{transportId}` |

Khác RT3: đây là **chỉ đạo chờ không có đồng hồ**, **không** ghi `IncidentHold`, nên IN8 `hold` vẫn `null`. Muốn có đồng hồ chờ (`holdMinutes`, nhắc đo sức khỏe) thì LM dùng RT3 như cũ. Hai đường này không loại trừ nhau.

**Nút "Đã Nhận Chỉ Đạo" (UC-57 AC-005):** chỉ là thao tác phía FE, bấm = **đánh dấu thông báo đã đọc** bằng API đọc/đã xem thông báo của Flow 8; **không có API và cột riêng**, LM không thấy được "đã nhận". Muốn LM thấy thì phải thêm cột (ngoài phạm vi, chưa làm).

**BE:**

1. `RouteChangeService/Service.cs` (~L121-124, nhánh `type == "RETURN"` của `REJECT`): đổi `RoutePlanStatus.CANCELLED` thành `RoutePlanStatus.REJECTED_BY_MANAGER`.
2. `RouteChangeService/Notifications.cs`: thêm hàm gửi Driver + Escort của chặng hiện tại và gọi ở nhánh trên (hàm hiện có `NotifyPrimaryDriversAsync` chỉ lấy Driver của **mọi** chặng PRIMARY; D2 mục 1 cũng đang cần hàm "Driver + Escort chặng hiện tại", làm một lần dùng chung).
3. **Quan trọng nhất:** nhiều chỗ đang dùng `Status != CANCELLED` để hiểu là "RoutePlan còn sống". RETURN bị từ chối mà không loại ở các chỗ này thì **vẫn bị coi là còn sống**: RC không tạo được RETURN mới, lịch Driver / xe / đối tác bị chiếm vô cớ. Gom thành **một** chỗ (ví dụ mảng tĩnh `DiscardedStatuses = [CANCELLED, REJECTED_BY_MANAGER]` hoặc extension, dùng `!DiscardedStatuses.Contains(x.Status)` để EF dịch được) rồi thay các chỗ sau (số dòng gần đúng, tìm theo `RoutePlanStatus.CANCELLED`):

| File                                    | Dòng               | Chỗ này làm gì                                                                                                                                                            |
| --------------------------------------- | ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `RoutePlanService/Plans.cs`             | 30, 168            | Tìm PRIMARY còn sống                                                                                                                                                      |
| `RoutePlanService/Plans.cs`             | **42**             | **"Mỗi Transport tối đa 1 RETURN chưa hủy"**: sai chỗ này thì RC không gửi lại được RETURN sau khi bị từ chối                                                             |
| `RoutePlanService/Plans.cs`             | 116                | Danh sách RoutePlan: ẩn mặc định, `includeCancelled = true` thì hiện. `REJECTED_BY_MANAGER` xử lý **giống `CANCELLED`** (ẩn mặc định, hiện khi `includeCancelled = true`) |
| `RoutePlanService/Validation.cs`        | 143                | Xe trùng lịch (`VEHICLE_SCHEDULE_CONFLICT`)                                                                                                                               |
| `PersonnelAssignmentService/Service.cs` | 314                | Người đã gán cho chặng của RoutePlan khác                                                                                                                                 |
| `TransportPlanService/Assignments.cs`   | 336                | Chặng còn hiệu lực khi phân công                                                                                                                                          |
| `TransportProviderService/Service.cs`   | 153                | Đối tác còn được dùng ở RoutePlan chưa xong                                                                                                                               |
| `VehicleService/Service.cs`             | 191                | Xe còn lịch ở RoutePlan chưa xong (`upcomingAssignments`)                                                                                                                 |
| `HandoverService/CompletionEffects.cs`  | 100                | Còn RoutePlan chưa xong của Transport                                                                                                                                     |
| `BookingService/ApprovedQueries.cs`     | 225, 229, 239, 313 | Lọc RoutePlan khi liệt kê Booking đã duyệt                                                                                                                                |

4. Test: thêm `HybridBackupTests` hoặc test tương đương: (a) `REJECT` RETURN → `REJECTED_BY_MANAGER`, `route_note` = `note`; (b) Driver + Escort chặng hiện tại nhận thông báo, có nội dung `note`; (c) RC tạo RETURN mới bằng RP1 được; (d) Driver / xe của RETURN bị từ chối không còn bị tính trùng lịch.

**Contract Flow 3 sửa sau khi BE xong** (`flow3.md`, số dòng gần đúng): R17 (~L363, "1 RETURN chưa hủy" thành "chưa hủy và chưa bị LM từ chối"); bảng `RoutePlanStatus` (~L318) và state machine (~L334) thêm `REJECTED_BY_MANAGER`; mục 12.2 bước 2 (~L2764); bảng rẽ nhánh EC2 (~L2845) và dòng `REJECT của RETURN trả status` (~L2879); các dòng "RoutePlan `CANCELLED` không tính trùng lịch" (~L42, L70, L85) thêm `REJECTED_BY_MANAGER`.

**FE (Dương):** màn LM duyệt đổi lộ trình gọi EC2, xem mục E. Màn crew hiện LM Note và nút [Đã Nhận Chỉ Đạo] thuộc màn chi tiết sự cố Flow 5 (`/crew/incidents/{id}`), **chưa chia FE Flow 5** nên để sau.

#### D7. 🔧 Flow 2 D2 (Apply Template) và Flow 3 RP7 — CDos tạo ở `DRAFT`, RP7 mới đổi CDos và RoutePlan (F5-X9)

`POST /api/v1/transports/{transportId}/compliance-dossier` (Flow 2 D2, TS) · `POST /api/v1/route-plans/{routePlanId}/legal-review` (Flow 3 RP7, TS)

> **Chốt 20/10:** đây **không phải đổi contract**. Flow 2 D2 (R5) và Flow 3 RP7 đã quy định đúng; **BE đang làm khác** nên ghi vào đây để BE sửa cho khớp.

**Nghiệp vụ (đã đúng trong contract):** CDos `IN_PREPARATION` nghĩa là TS đã xác nhận lộ trình RC lập. Vì vậy chỉ có **một** bước đổi cả hai trạng thái, là RP7 `isFeasible = true`, trong cùng transaction:

| Bước | Ai | CDos `MAIN` | RoutePlan PRIMARY | Customer |
| ---- | -- | ----------- | ----------------- | -------- |
| Apply Template (D2) | TS | **tạo mới ở `DRAFT`** | không đổi (`DRAFT`) | **chưa biết**, không thấy CDos `DRAFT` (D1 trả 404) |
| RC lập lộ trình (RP1, `SUBMIT_FOR_LEGAL_REVIEW`) | RC | không đổi | `DRAFT`, báo TS | chưa biết |
| TS xác nhận (RP7, `isFeasible = true`) | TS | `DRAFT → IN_PREPARATION` | `DRAFT → CONFIRMED` (kèm mọi BACKUP `DRAFT`), mở Phase 2 | nhận thông báo, được upload |
| TS từ chối (RP7, `isFeasible = false`) | TS | giữ `DRAFT` | giữ `DRAFT`, báo RC kèm `note` | chưa biết |

"Thẩm định pháp lý" trong tên endpoint `legal-review` chỉ là việc TS xác nhận xin được giấy phép cho các nước, cửa khẩu trên lộ trình. **Không** phải việc của cơ quan có thẩm quyền; cơ quan duyệt hồ sơ là bước sau của vòng đời CDos (nộp cơ quan → `APPROVED`).

**RP7 chỉ nhận hoặc từ chối cả RoutePlan.** `isFeasible` là một boolean cho toàn bộ lộ trình; `blockedSegments` (không bắt buộc) chỉ là danh sách `sequenceNo` để RC biết chặng nào có vấn đề, BE không duyệt từng chặng. Bị từ chối thì RoutePlan giữ `DRAFT`; RC sửa bằng RP4 và lưu với `SUBMIT_FOR_LEGAL_REVIEW` (có `updateReason`) để báo lại TS; TS gọi RP7 lần nữa. Không có API "nộp lại" riêng; lưu bằng `SAVE_DRAFT` thì TS **không** được báo.

**BE đang làm gì khác contract** (đã đối chiếu `pegaxus-dev` ngày 20/10):

| Chỗ | Contract | Code hiện tại |
| --- | -------- | ------------- |
| D2 `value.status` | `"DRAFT"` | `ComplianceDossierService/Initialization.cs` ~L63 tạo CDos `IN_PREPARATION` |
| Thông báo Customer | chỉ ở RP7 (bảng Thông báo Flow 3, dòng "RP7 với `isFeasible = true` (PRIMARY)") | `Initialization.cs` ~L78-80 báo Customer "Compliance dossier opened" và gửi mail ngay lúc Apply Template |
| RP7 điều kiện CDos | `DRAFT` | `RoutePlanService/LegalReview.cs` ~L71 nhận cả `DRAFT` và `IN_PREPARATION`, message vẫn ghi "must be in DRAFT" |

**Hậu quả khi chưa sửa:** sau Apply Template, CDos đã `IN_PREPARATION` và Customer đã nhận thông báo, nhưng RoutePlan còn `DRAFT` và Phase 2 vẫn khóa tới khi TS gọi RP7; hai trạng thái lệch nhau, và nếu TS từ chối ở RP7 thì CDos vẫn `IN_PREPARATION`.

**BE (chi tiết theo file: `flow5-be-viec-can-sua-flow3-flow4.md` §4c, mã H1 → H4):**

1. `Initialization.cs`: tạo CDos `DRAFT`, response trả `"DRAFT"`, **bỏ** thông báo và mail cho Customer ở hàm này.
2. `LegalReview.cs`: điều kiện CDos chỉ còn `DRAFT`; sửa message cho khớp.
3. Rà các chỗ khác giả định CDos đã `IN_PREPARATION` sau Apply Template (TS sửa yêu cầu khi `DRAFT`; Customer không thấy CDos `DRAFT`).
4. Test: Apply Template → `DRAFT`, chưa thông báo Customer, RoutePlan `DRAFT`; RP7 đúng / sai như bảng trên.

**Contract Flow 2 / Flow 3:** không phải sửa (đã đúng). Khi BE xong thì chỉ cần bỏ ghi chú này.

**FE:** không đổi API. Nút gọi RP7 đã có ở trang chi tiết route plan (`Review Legal Feasibility`, chỉ TS, RoutePlan `DRAFT`, đã có CDos). Nút "Compliance dossier" của Customer ở chi tiết booking gọi D1 nên tự hiện đúng lúc CDos không còn `DRAFT`.

---

### E. Phân công task Frontend để sửa các flow cũ (chia theo API)

> **Phạm vi:** chỉ việc **FE của Flow 3 và Flow 4** (mục A, C ở trên). **Chưa chia Flow 5 ở đây** (màn hình Flow 5 chia ở `screen/flow5-frontend-task-assignment.md`, Khuyên: báo cáo sự cố; Uyên: danh sách, chi tiết, cảnh báo; Dương: lộ trình và chi phí khẩn cấp), và mục D (EC1, EC2, RP1 thêm `incidentReportId`, link sự cố ở OT3) cũng để sau vì đi kèm màn Flow 5. **Ngoại lệ 20/10:** D6 (EC2 từ chối RETURN) và C9 (GPS sau bàn giao) giao ngay cho **Dương**, vì sửa đúng các API Dương đang giữ (EC2, GP2) và Dương đang ít việc nhất (6 API, khối việc ngắn nhất: Uyên 8 API, Khuyên 6 API nhưng nhiều file hơn).
>
> **Cách chia:** mỗi API có **đúng một người** lo toàn bộ phần FE của API đó (gọi, hiển thị, xử lý lỗi). **Không có việc dùng chung**: người nào gọi API nào thì tự làm popup, tự thêm field vào type của API đó. 20 API: Uyên 8 (thêm PV3, PV4), Dương 6, Khuyên 6.

| Người      | API phụ trách                                                                                                                                                                                  | Mục ở trên                     |
| ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------ |
| **Uyên**   | PS6, PS3, PS4 (phân công nhân sự) · HO3, HO4, HO5 (biên bản bàn giao) · PV3, PV4 (đối tác vận chuyển)                                                                                          | B1, B2, B7 · C3, C4, C5 · B8   |
| **Dương**  | GP2, HO7 (popup điểm cuối chặng) · OT3, OT4 (Ongoing Transport) · EC2, EC3 (duyệt đổi lộ trình; **EC2 từ chối RETURN: D6**) · **OT2 `isMine`, GP2 `accepted` (khóa Driver nhận bàn giao: C9)** | C1, C6 · C2 · B5 · **D6 · C9** |
| **Khuyên** | VH1, VH2, VH3, VH4 (phương tiện) · RP1, RP4 (lập / sửa RoutePlan)                                                                                                                              | B3, B7, B8 · B4                |

#### Uyên

**PS6 — `GET /api/v1/employees/assignable`** (SCR-F3-017)

| Gửi                                                                                                                                                                                                                                      | Nhận                                        | Xử lý                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `role`, `availableFrom`, `availableTo` (= giờ đi / đến của chặng), **`transportPlanId`** (plan đang phân công, **mới**). `search` (mã hoặc tên, debounce 300 ms) và `country` **chỉ khi RC chọn** ô "Lọc theo nước" (mặc định không gửi) | Mỗi item thêm `country` (ISO-2 hoặc `null`) | `400 INVALID_DATE_RANGE`, `400 INVALID_COUNTRY`. Người đã gán cho chặng khác **của cùng plan vẫn hiện**, không gạch, không ẩn. Hiển thị `country` từng dòng (`null` = "Chưa rõ"). Chọn người có `country` khác nước của chặng (`fromLocation.country`) thì hỏi "…đang ở {nước}, chặng bắt đầu ở {nước}. Bạn vẫn muốn tiếp tục chọn?" với **Tiếp tục chọn** / **Chọn người khác**; `null` thì không hỏi. `Location.country` và `Employee.country` đều là ISO-2 ("FR", "BE") nên so thẳng (chuẩn hóa viết hoa, trim); không so được thì coi như không rõ, không hỏi. Ô tìm kiếm đặt trên dropdown, placeholder "Tìm theo mã hoặc tên". Có tìm hoặc lọc mà rỗng là bình thường: "Chưa có nhân sự ở nước này" + nút "Bỏ lọc". Team chốt theo R18 (O-F5-26): lọc là **tùy chọn của RC**, không tự áp mặc định. **Chỉ cảnh báo khi chọn người khác nước, BE không chặn** (R18) |

**PS3 — `POST /api/v1/route-plans/{routePlanId}/personnel`** (SCR-F3-017, 019)

| Gửi                                              | Nhận      | Xử lý                                                                                                                                                                                                                                                                                                                                                           |
| ------------------------------------------------ | --------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Body **không đổi**. Một request cho tất cả chặng | Không đổi | Cho chọn **một người cho nhiều chặng** (kể cả toàn bộ chặng nội bộ); nút "Áp dụng cho mọi chặng nội bộ" là tùy chọn, dùng thì hỏi popup khác nước **một lần**. `409 SCHEDULE_CONFLICT` nghĩa mới: người đó bận ở **TransportPlan khác**; mở SCR-F3-019 với `message` và `value.conflictingSegment`, giữ nguyên các ô đã chọn. Không còn ca "tự đụng chính mình" |

**PS4 — `PUT /api/v1/route-plans/{routePlanId}/segments/{routePlanRouteId}/personnel`** (SCR-F3-018, 019)

| Gửi                                        | Nhận      | Xử lý                                                                                                                     |
| ------------------------------------------ | --------- | ------------------------------------------------------------------------------------------------------------------------- |
| Body **không đổi** (`reason` vẫn bắt buộc) | Không đổi | Người mới đã phụ trách chặng khác của chính plan thì **hợp lệ**. `409 SCHEDULE_CONFLICT` như PS3. Popup khác nước như PS6 |

**HO3 — `POST /api/v1/transports/{transportId}/handover-records`**

| Gửi                                                                                                                               | Nhận                                                                       | Xử lý                                                                                                                                                                                                                                                                              |
| --------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `startNow` đổi nghĩa: `true` = `IN_PROGRESS` ngay (LM, RC, DRV, ESC); `false` = `PLANNED` (LM, RC, **TS**). TS gửi `true` → `403` | `HandoverRecord`; `availableActions` của `PLANNED` là `["START","CANCEL"]` | Nút tạo theo `handoverBoundaries[].canCreate` và `createModes` (`START_NOW`, `SCHEDULE`). Ranh giới `handoverRequired = false` (cùng Driver, giữa chuyến): **không có nút**. `PICKUP` và `DELIVERY` **luôn** có biên bản. `422 HANDOVER_NOT_REQUIRED`: hiện `message` rồi về Tab 2 |

**HO4 — `POST /api/v1/handover-records/{handoverRecordId}/start`**

| Gửi       | Nhận      | Xử lý                                                                                             |
| --------- | --------- | ------------------------------------------------------------------------------------------------- |
| Không đổi | Không đổi | Biên bản `PLANNED` chỉ có nút **[Bắt đầu xử lý]**, **chưa có** form kiểm đếm. TS không có nút này |

**HO5 — `POST /api/v1/handover-records/{handoverRecordId}/complete`** (JSON, chữ ký upload presigned)

| Gửi                                                                                                                                                                                                                                                                                                                                                                         | Nhận                                                                                           | Xử lý                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Body **JSON** (không còn multipart, gửi multipart → 415): thêm `latitude`, `longitude` **bắt buộc** (từ `getCurrentPosition` lúc bấm [Hoàn tất]); `senderSignature` và `receiverSignature` = `{ "publicId": "…" }` sau khi upload 2 ảnh chữ ký PNG ≤ 200 KB qua presigned (`/uploads/signature` → upload → `/uploads/confirm`, `entity = attachment`, hai lần upload riêng) | `HandoverRecord` thêm `geofence` (`latitude`, `longitude`, `radiusMeters`; `null` với `OTHER`) | Nút [Hoàn tất] chỉ bật khi đủ **2 chữ ký** và khoảng cách tới `geofence` ≤ `radiusMeters`; ngoài: "Bạn chưa ở trong 500 m quanh điểm bàn giao (còn X m)". Lỗi `422 NOT_IN_HANDOVER_RADIUS`, `409 INVALID_HANDOVER_STATUS`. Nhắc "Giờ bấm Hoàn tất là giờ kết thúc chặng trước và bắt đầu chặng sau". Sau HO5 làm mới OT3, OT4. "Giờ bàn giao" hiển thị `actualHandoverAt`. Lỗi thêm `SIGNATURE_REQUIRED` (thiếu `publicId`), `INVALID_IMAGE` (không phải PNG hợp lệ hoặc quá 200 KB), `HANDOVER_MODIFIED`. `senderSignatureUrl`, `receiverSignatureUrl` là **URL ký hết hạn sau 5 phút**: không cache lâu, hết hạn thì gọi lại API (dữ liệu cũ vẫn là URL public) |

**PV3 — `POST /api/v1/transport-providers`** (`SCR-F3-021`)

| Gửi                                                              | Nhận                                  | Xử lý                                                                                                                                  |
| ---------------------------------------------------------------- | ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| **Bỏ** `providerCode` (BE sinh, B8). Các field còn lại không đổi | `providerCode` do BE sinh trong `201` | Form thêm đối tác **bỏ ô nhập mã**; sau khi tạo hiện mã trả về. Bỏ xử lý `409 PROVIDER_CODE_DUPLICATED`; còn `409 TAX_CODE_DUPLICATED` |

**PV4 — `PUT /api/v1/transport-providers/{providerId}`** (`SCR-F3-021`)

| Gửi                      | Nhận      | Xử lý                                                    |
| ------------------------ | --------- | -------------------------------------------------------- |
| Không gửi `providerCode` | Không đổi | Form sửa hiện `providerCode` chỉ đọc, không đưa vào body |

> PV3 và PV4 dùng chung một form (`SCR-F3-021`) nên giao **cùng một người** (Uyên) để khỏi hai người sửa một file. Muốn cân tải lại thì chuyển cả hai cho Dương hoặc Khuyên, không tách đôi.

#### Dương

**GP2 — `POST /api/v1/transports/{transportId}/locations`** (feature `location-sharing`)

| Gửi       | Nhận                                                                                                                                                                 | Xử lý                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Không đổi | Thêm `value.arrival` (`null` hoặc `{ boundaryNo, fromRoutePlanRouteId, toRoutePlanRouteId, arrivalAt, handoverRequired, location, radiusMeters, existingHandover }`) | Mở **một** popup theo `arrival.handoverRequired`, **không hiện cả hai**. **`false`** (cùng Driver giữa chuyến): popup **Cập nhật giờ đến** → HO7; BE trả `arrival` **đúng một lần**; tự tính khoảng cách (Haversine) để đếm ngược khi xe sắp ra khỏi 500 m (`ARRIVAL_WARN_METERS` = 400 m), popup biến mất khi ra khỏi 500 m. **`true`** (khác Driver, thuê ngoài, đầu và cuối chuyến): popup **chỉ gợi ý Tạo biên bản**, nút theo `existingHandover` (`null` → Tạo; `PLANNED` → Bắt đầu bàn giao; `IN_PROGRESS` → Mở biên bản); **GPS không ghi giờ** (`arrivalAt = null`) và BE trả `arrival` ở **mọi** lần gọi trong 500 m, nên FE tự **chỉ mở một lần** cho mỗi `fromRoutePlanRouteId`. Popup không lưu bền, tải lại là mất |

**GP2 (nhận `accepted`) và OT2 (`currentSegment.isMine`) — khóa Driver nhận bàn giao** (feature `location-sharing` + Home `/crew`, mục C9, thêm 20/10)

| Gửi                 | Nhận                                                                                                                              | Xử lý            |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------------- | ---------------- |
| GP2, OT2: không đổi | GP2: `value.accepted` (`true` / `false`), `value.reason = "NOT_CURRENT_SEGMENT_DRIVER"` khi `false`. OT2: `currentSegment.isMine` | Xem 5 ý bên dưới |

1. **Trạng thái "chờ bật vị trí":** `myRole = "DRIVER"` và `currentSegment.isMine = true` và `status = "IN_TRANSIT"` (OT2) mà chưa có luồng `watchPosition` đang gửi thành công (GP2 `accepted = true` gần nhất trong 60 giây). Quy tắc này áp dụng cho **mọi** Driver đang phụ trách chặng `IN_TRANSIT`, kể cả chặng đầu, để khỏi viết ngoại lệ.
2. **Khi đang chờ:** Home `/crew` **vô hiệu hóa mọi nút trừ [Thông báo]**; Driver vẫn mở và đọc được thông báo "You can start your segment". Home `/crew` là của Khuyên (SCR-F4-008): Dương chỉ thêm `disabled` đọc từ một hook `useLocationGate()` đặt trong `location-sharing`, và báo Khuyên trước khi sửa.
3. **Chỉ khi Driver chạm vào chuyến** (thẻ chuyến ở Home, hoặc mở link `/crew/transports/{transportId}` từ thông báo) mới hiện **popup chặn, không đóng được**: "Bật chia sẻ vị trí để bắt đầu chặng". Nút **[Bật chia sẻ vị trí]** xin quyền, bật `watchPosition`, gửi GP2 mỗi 15 giây. **Mở khóa khi GP2 đầu tiên trả `accepted = true`.** Từ chối quyền: cảnh báo đỏ như SCR-F4-014 và gọi GP3, vẫn khóa.
4. **Driver 1 không cần tắt vị trí.** GP2 trả `accepted = false` (`NOT_CURRENT_SEGMENT_DRIVER`) thì FE **tự dừng** `watchPosition`, không báo lỗi, hiện "Bạn đã bàn giao chặng này".
5. Escort không bị khóa; popup điểm cuối chặng G1 (`arrival`) giữ nguyên.

**HO7 — `POST /api/v1/transports/{transportId}/segments/{routePlanRouteId}/arrival`** (API mới, role DRV)

| Gửi                                                                                  | Nhận                                                                                                                                           | Xử lý                                                                                                                                                                                                                                                                                                                                                                   |
| ------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `{ "latitude": 50.6301, "longitude": 3.0562 }` (BE chỉ kiểm 500 m rồi bỏ, không lưu) | `boundaryNo`, `from` (`COMPLETED`, `actualDepartureAt`, `actualArrivalAt`), `to` (`IN_TRANSIT`, `actualDepartureAt`, `actualArrivalAt = null`) | Chỉ gọi từ popup `handoverRequired = false`, không có nút nơi khác. `409 ARRIVAL_LOCKED` hoặc `422 NOT_IN_ARRIVAL_RADIUS` → đóng popup, "Đã rời quá 500 m, hệ thống giữ giờ GPS", không thử lại. `422 HANDOVER_REQUIRED` → chuyển sang nút tạo biên bản. Còn lại hiện `message`. Mock sau cờ `FEATURES.segmentArrival` tới khi BE xong. Thành công thì làm mới OT3, OT4 |

**OT4 — `GET /api/v1/transports/{transportId}/segments`** và **OT3 — `GET /api/v1/transports/{transportId}/overview`** (feature `ongoing-transport`)

| Gửi       | Nhận                                                                                                                                                                                                         | Xử lý                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Không đổi | Mỗi `handoverBoundaries[]` thêm `handoverRequired`, `arrivalAt`, `createModes`; `canCreate` thêm điều kiện `handoverRequired = true`; `allowedHandoverTypes = []` ở ranh giới miễn. `segment.status` theo M9 | Hiển thị đúng `PLANNED`, `IN_TRANSIT`, `COMPLETED` do BE trả, **FE không tự suy**. `IN_TRANSIT` = có giờ đi, chưa có giờ đến. Ranh giới cần biên bản: chưa ký thì chặng cũ vẫn "Đang di chuyển", chặng sau `PLANNED` (có thể gắn nhãn "Chờ bàn giao" khi `existingHandover` chưa `COMPLETED`). Tab 2 chỉ hiện nút tạo theo `canCreate` / `createModes`. `actualDepartureAt`, `actualArrivalAt` của chặng và `transport.actualArrivalAt` (= giờ ký `DELIVERY`) lấy từ BE, giờ đến tạm của GPS có thể bị HO7 ghi đè. Làm mới sau HO5, HO7 |

**EC2 — `POST /api/v1/route-plans/{routePlanId}/change-decision`** và **EC3 — `POST /api/v1/route-plans/{routePlanId}/return-activation`** (UC-48)

| Gửi                | Nhận                                                                                         | Xử lý                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| ------------------ | -------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Không đổi cấu trúc | `value.status` của RETURN + `REJECT` là **`REJECTED_BY_MANAGER`** (trước là `CANCELLED`, D6) | **Chỉ đổi nhánh từ chối RETURN (D6, 20/10):** nút đổi nhãn thành **[Không Duyệt RETURN & Chỉ Đạo Chờ Đợi]**; ô `note` (≥ 10 ký tự) gắn nhãn "LM Note (gửi thẳng cho Driver và Escort)" kèm cảnh báo nội dung này tổ lái sẽ đọc; hiện trạng thái `REJECTED_BY_MANAGER` với nhãn "LM đã từ chối" và thêm giá trị này vào `route-plan-status.ts` (file của Khuyên: Dương chỉ thêm đúng một dòng, báo Khuyên). Từ chối BACKUP giữ nguyên. Phần còn lại không đổi giao diện: kiểm màn LM duyệt BACKUP (EC2) và kích hoạt RETURN (EC3) vẫn hiện `message` của `409 SCHEDULE_CONFLICT` (nghĩa mới: trùng chặng của TransportPlan khác). EC3 xử lý `422 RETURN_DOSSIER_NOT_APPROVED` nếu chưa có |

#### Khuyên

**VH1 — `GET /api/v1/vehicles`** (dropdown xe ở màn lập RoutePlan **và** danh sách trong quản lý xe)

| Gửi                                                                                                                                                                                                                                                                                                                                                                                | Nhận                                                                                                 | Xử lý                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Màn lập RoutePlan: luôn gửi `availableFrom`, `availableTo` và **`transportPlanId`** (mới). Màn quản lý xe: **không** gửi `transportPlanId`. Màn lập RoutePlan có ô tìm kiếm ("Tìm theo mã xe, biển số hoặc tên", gửi `search`, debounce 300 ms) và ô "Lọc theo nước" (mặc định "Tất cả nước"): **chỉ gửi `country` khi RC chọn**. Sai định dạng `country` → `400 VALIDATION_ERROR` | Mỗi item thêm `country` (ISO-2 hoặc `null`); `isAvailable` chỉ tính chặng của TransportPlan **khác** | Xe đã gán cho chặng khác **của chính plan** vẫn hiện (gán nhiều chặng, BACKUP, RETURN). Hiển thị `country` (`null` = "Chưa rõ"); chọn xe khác nước với `fromLocation` của chặng thì hỏi "Bạn vẫn muốn tiếp tục chọn?" như popup của Driver/Escort (tự viết trong `route-plan`). Có lọc mà rỗng thì hiện "Chưa có phương tiện ở nước này" + nút "Bỏ lọc". Danh sách quản lý xe thêm cột `country`. Khi lập `RETURN`, cho chọn xe đang chở ngựa (`IN_USE`) nếu BE trả về, **không** tự lọc ở FE |

**VH2 — `GET /api/v1/vehicles/{vehicleId}`**

| Gửi       | Nhận           | Xử lý                                                       |
| --------- | -------------- | ----------------------------------------------------------- |
| Không đổi | Thêm `country` | Hiển thị `country` ở trang chi tiết xe (`null` = "Chưa rõ") |

**VH3 — `POST /api/v1/vehicles`**

| Gửi                                                                        | Nhận                                     | Xử lý                                                                                                                           |
| -------------------------------------------------------------------------- | ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Thêm `country` (không bắt buộc, ISO-2). **Bỏ `vehicleCode`** (BE sinh, B8) | Thêm `country`. `vehicleCode` do BE sinh | Ô `country` ở form thêm xe; **bỏ ô nhập mã xe**, hiện mã trả về sau khi tạo. Sai định dạng → `400 VALIDATION_ERROR` hiện dưới ô |

**VH4 — `PUT /api/v1/vehicles/{vehicleId}`**

| Gửi                                                                   | Nhận           | Xử lý                                                                                    |
| --------------------------------------------------------------------- | -------------- | ---------------------------------------------------------------------------------------- |
| Thêm `country` (gửi `null` hoặc rỗng để xóa). Không gửi `vehicleCode` | Thêm `country` | Ô `country` ở form sửa xe; `vehicleCode` chỉ đọc. Sai định dạng → `400 VALIDATION_ERROR` |

> VH2, VH3, VH4 nằm trong thư mục `fleet` (trước đây của Uyên): Khuyên sửa 4 file (form thêm, form sửa, trang chi tiết, type `Vehicle`), Uyên **không sửa** các file này trong đợt này. DB V9 **đã có cột** `Vehicle.country` (19/10, B-F5-05); xe cũ có thể `null`, hiển thị "Chưa rõ", không coi là lỗi. VH4 là PUT thay toàn bộ: **bỏ trống `country` = xóa giá trị cũ**, nên form sửa phải gửi lại `country` hiện có.

**RP1 — `POST /api/v1/transport-plans/{transportPlanId}/route-plans`** và **RP4 — `PUT /api/v1/route-plans/{routePlanId}`**

| Gửi       | Nhận                                                                                                                                                     | Xử lý                                                                                                                                                                                                                                                                                                                                  |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Không đổi | Mã lỗi xe trùng lịch đổi thành **`409 VEHICLE_SCHEDULE_CONFLICT`** ("A selected vehicle is already assigned to another Transport during this time slot") | Phân biệt theo `errorCode`: `VEHICLE_SCHEDULE_CONFLICT` (**xe**, RP1/RP4) khác `SCHEDULE_CONFLICT` (**người**, PS3/PS4). Xe chỉ trùng với chặng của TransportPlan **khác**; một xe dùng cho nhiều chặng của cùng plan. `RETURN` chọn được chính xe đang chở ngựa; các trường hợp xe không dùng được khác vẫn `422 VEHICLE_UNAVAILABLE` |

---

## Việc DB phải làm (BE thêm cột bằng migration)

DB V9 thiếu một số cột/bảng mà UC bắt buộc. **BE thêm bằng migration EF (`Pegaxus.Repository/Migrations`) và cập nhật file `racehorse_transport_physical_erd_final_v9.dbml` cho khớp**, không cần chờ ai; contract đã viết sẵn shape. Dấu **⏳** nghĩa là field/hành vi **dùng được ngay khi migration xong**; tới lúc đó BE xử lý như cột "Tới khi DB có", FE không phụ thuộc.

| Block      | Thêm vào DB                                                                                                                                                                                                                                                                                                                                                                                                                                                     | API ảnh hưởng                           | Tới khi DB có (BE làm tạm)                                                                                                                                                                                                                                                          |
| ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| B-F5-01    | **Ảnh sự cố (BR-049, UC-55 AC-002, UC-56 bước 5).** V9 không có cột/bảng nào lưu ảnh của `IncidentReport`, `VehicleIncidentDetail`, `HorseHealthIncidentDetail` (chỉ `HorseHealthLog.photo_url`). Đề xuất bảng `IncidentPhoto(incident_photo_id uuid pk, incident_report_id uuid not null, horse_health_incident_detail_id uuid null, photo_url varchar(500) not null, caption varchar(500) null, sort_order int not null, created_at)`                         | IN1, IN2, IN3, IN4, IN8; `photos[]`     | BE **vẫn kiểm tra** file (định dạng, dung lượng, tối đa 5 ảnh), nhưng **không lưu** (ảnh không bắt buộc, O-F5-19). `photos` luôn `[]`, `photoCount = 0`. FE vẫn gửi `photoFiles` và hiển thị ảnh đã chụp từ bộ nhớ cục bộ tới khi tải xong                                          |
| B-F5-02 ✅ | **Hold & Wait (UC-58 ALT-01).** **Chốt 19/10: không thêm cột / bảng** (đã cân nhắc `route_hold_*` trên `IncidentReport` hoặc bảng `IncidentRouteHold`, không làm)                                                                                                                                                                                                                                                                                               | RT3, RT1, IN8                           | Ghi bằng `Notification` (`reference_type = 'IncidentHold'`, O-F5-03); `hold` suy ra từ dòng mới nhất của incident đó. Đây là cách chính thức, không còn chờ DB                                                                                                                      |
| B-F5-03    | **Người đề xuất chi phí.** `EmergencyCostRequest` không có `requested_by_employee_id` (UC-61 hiển thị "Người đề xuất", gửi kết quả cho người đề xuất; RACI DRV/ESC/FC chỉ xem request của mình). Đề xuất cột `requested_by_employee_id uuid not null` (FK `Employee`)                                                                                                                                                                                           | CO1–CO5                                 | `requestedBy = null`. Thông báo kết quả (CO5) gửi cho **Driver + Escort chặng hiện tại và RC được phân công** của Transport. CO2 cho DRV/ESC thấy request của incident mà họ đã báo hoặc được phân công; RC thấy request của Transport mình được phân công. CO4 (hủy) cho cùng nhóm |
| B-F5-04    | **Field của screen chưa có cột (O-F5-20).** Đề xuất thêm: `VehicleIncidentDetail.estimated_repair_hours decimal(4,1) null`, `driver_safety_status text null`, `cargo_condition_note text null`; `HorseHealthIncidentDetail.isolation_required boolean not null default false`; `EmergencyCostRequest.invoice_required boolean not null default true`; ảnh chứng từ chi phí (mở rộng `IncidentPhoto` thêm `emergency_cost_request_id uuid null` hoặc bảng riêng) | IN1, IN2, IN3, IN4, IN8, CO1, CO3       | BE nhận field, **ghép chữ** vào cột văn bản có sẵn (bảng dưới) và response trả field riêng `null`. Ảnh chứng từ chi phí: kiểm tra nhưng không lưu (như B-F5-01)                                                                                                                     |
| B-F5-05 ✅ | **`Vehicle.country` (Flow 3, R18, mục B7).** **Đã xong 19/10:** `Table Vehicle` của DB V9 có `country varchar(100)` (ISO-2, "nơi phương tiện hoạt động"). Không còn việc DB                                                                                                                                                                                                                                                                                     | Flow 3 VH1–VH4 (không thuộc API Flow 5) | Không chặn Flow 5. Xe cũ chưa có giá trị trả `null`; FE không so sánh, không popup                                                                                                                                                                                                  |

Bảng ghép chữ tạm của B-F5-04 (BE ghi theo đúng mẫu để sau này tách ra cột):

| Field API                         | Ghép vào cột                                      | Mẫu                                                                |
| --------------------------------- | ------------------------------------------------- | ------------------------------------------------------------------ |
| `estimatedRepairHours` (IN1, IN4) | `VehicleIncidentDetail.repair_note`               | Thêm dòng `Ước tính sửa chữa: {n} giờ`                             |
| `driverSafetyStatus` (IN1, IN4)   | `VehicleIncidentDetail.vehicle_condition`         | Thêm dòng `An toàn tài xế/phụ xe: {nội dung}`                      |
| `cargoConditionNote` (IN1, IN4)   | `VehicleIncidentDetail.vehicle_condition`         | Thêm dòng `Khoang chở ngựa: {nội dung}`                            |
| `isolationRequired` (IN2, IN3)    | `HorseHealthIncidentDetail.condition_description` | Thêm dòng cuối `Cần cách ly: Có` hoặc `Cần cách ly: Không`         |
| `invoiceRequired` (CO1)           | `EmergencyCostRequest.description`                | Thêm dòng cuối `Cần hóa đơn VAT: Có` hoặc `Cần hóa đơn VAT: Không` |

**Khi DB cập nhật:** bỏ dấu ⏳ ở các mục liên quan, báo FE đổi `null`/`[]` thành giá trị thật. Không đổi tên field đã nêu.

---

## Enum / giá trị trong UC lệch DB V9 — đọc trước

Đã đối chiếu từng enum trong UC-55…61 với `racehorse_transport_physical_erd_final_v9.dbml`. Cột "Contract dùng" là giá trị mà FE/BE phải dùng.

| #   | Nơi xuất hiện                                                             | UC ghi                                                                                           | DB V9 (nguồn chuẩn)                                                                                                                                                           | Contract dùng                                                                                                                             | Cần sửa ở              |
| --- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- |
| E1  | Role tài xế: catalog UC-55, UC-60 (Story)                                 | `Vehicle Driver` / `VEHICLE_DRIVER`                                                              | `employee_role` = `LOGISTICS_MANAGER, TRANSPORT_SPECIALIST, FLEET_ROUTE_COORDINATOR, DRIVER, ESCORT`                                                                          | **`DRIVER`** (như Flow 3, 4, 6)                                                                                                           | Catalog, UC story      |
| E2  | `incident_status`: UC-58 Precondition 3                                   | `REPORTED` hoặc `IN_PROGRESS`                                                                    | `incident_status` = `REPORTED, PENDING, RESOLVED, CANCELLED`                                                                                                                  | `PENDING` thay `IN_PROGRESS` (đang xử lý = `REPORTED`, `PENDING`)                                                                         | UC-58                  |
| E3  | Trạng thái chặng: UC-58 bước 6                                            | `RoutePlanRoute.status = 'CANCELLED'`                                                            | `route_segment_status` = `PLANNED, IN_TRANSIT, COMPLETED` (không có `CANCELLED`)                                                                                              | Chỉ gán `superseded_at`; **không đổi `status`** (O-F5-04)                                                                                 | UC-58                  |
| E4  | Trạng thái RoutePlan: UC-58 bước 4                                        | `PENDING_MANAGER_APPROVAL` khi RC trình                                                          | `route_plan_status` có giá trị này nhưng Flow 3 chưa dùng                                                                                                                     | EC1 không đổi trạng thái (O-F5-04)                                                                                                        | UC-58                  |
| E5  | Mức độ sự cố ngựa: UC-56                                                  | `severity` chỉ `HIGH` hoặc `CRITICAL` (screen §4 cho cả 4 mức)                                   | `incident_severity` = `LOW, MEDIUM, HIGH, CRITICAL`                                                                                                                           | IN1, IN2, IN3 nhận cả 4 mức (O-F5-18); thông báo sự cố ngựa luôn `URGENT`                                                                 | UC-56                  |
| E6  | Mức độ ưu tiên của `BOTH`: UC-55 ALT-01                                   | "ưu tiên mặc định là `CRITICAL`"                                                                 | `incident_severity`                                                                                                                                                           | `category = BOTH` → BE đặt `severity = CRITICAL` bất kể request                                                                           | —                      |
| E7  | Tên endpoint: UC-55 AC-003                                                | `POST /api/v1/incidents/vehicle`                                                                 | —                                                                                                                                                                             | Giữ đúng: IN1 `POST /incidents/vehicle`; IN2 `POST /incidents/horse-health` (đặt tương tự)                                                | —                      |
| E8  | Trạng thái nhận thông báo: UC-57 AC-001                                   | `AccountNotification` ban đầu `DELIVERED`                                                        | `recipient_status` = `PENDING, DELIVERED, READ, FAILED`, default `PENDING`                                                                                                    | Thuộc Flow 8: `PENDING` khi tạo, `DELIVERED` khi FE `AcknowledgeDelivered` (SignalR), `READ` khi đọc                                      | UC-57                  |
| E9  | Mã lỗi đóng sự cố: UC-59 EXC-01                                           | `422 INVALID_INCIDENT_STATUS`                                                                    | —                                                                                                                                                                             | Giữ `422 INVALID_INCIDENT_STATUS` cho **mọi** API ghi trên sự cố đã `RESOLVED`/`CANCELLED` (không dùng 409)                               | —                      |
| E10 | Tên field: UC-55 `damage_description`, `vehicle_condition`, `repair_note` | snake_case                                                                                       | cột `VehicleIncidentDetail`                                                                                                                                                   | camelCase: `damageDescription`, `vehicleCondition`, `repairNote`                                                                          | —                      |
| E11 | Tên UC-60                                                                 | File/catalog: "Ghi nhận sử dụng chi phí khẩn cấp" (`UC-60-record-emergency-cost-utilization.md`) | Nội dung UC-60: **xác nhận quyết toán và đóng sự cố**; DB v9 không có `actual_spent_amount`                                                                                   | IN9 = đóng sự cố; **không có API nhập số tiền thực chi**                                                                                  | Tên file/catalog UC-60 |
| E12 | Tiền tệ: UC-59, UC-61                                                     | `currency = 'VND'`, `decimal(18,2)`                                                              | cột `currency varchar(3)`                                                                                                                                                     | Response luôn `currency = "VND"`; request **không gửi `currency`**; số tiền là số nguyên VND (BR-058, `flow4.md` X15)                     | —                      |
| E13 | Trạng thái RoutePlan: screen §6                                           | PRIMARY chuyển `SUPERSEDED`                                                                      | `route_plan_status` = `DRAFT, CONFIRMED, ACTIVE, COMPLETED, CANCELLED, PENDING_LEGAL_REVIEW, PENDING_MANAGER_APPROVAL, REJECTED_BY_MANAGER, APPROVED` (không có `SUPERSEDED`) | PRIMARY giữ `ACTIVE`; chặng chưa đi gán `superseded_at` (Flow 3 EC2). Chỉ BACKUP `CONFIRMED → ACTIVE` (O-F5-24)                           | Screen §6              |
| E14 | Tên field chi phí: screen §2, §7, §8                                      | `estimated_amount`                                                                               | cột `EmergencyCostRequest.requested_amount`                                                                                                                                   | **`requestedAmount`** (API). FE đổi nhãn, không đổi tên field gửi lên                                                                     | Screen §2, §7, §8      |
| E15 | `veterinarian_contacted` (screen §2 khối 3)                               | boolean "đã liên hệ thú y chưa"                                                                  | cột `veterinarian_contacted_at timestamp`                                                                                                                                     | API trả `veterinarianContactedAt` (string \| null); FE hiển thị "Đã liên hệ" khi khác `null`                                              | Screen §2              |
| E16 | `towing_required`, `vehicle_operable` (screen §2, §3)                     | boolean                                                                                          | cột cùng tên                                                                                                                                                                  | Khớp. IN1: `vehicleOperable` bắt buộc; `towingRequired` mặc định `false` nếu FE không gửi (screen coi cả hai là bắt buộc nên FE luôn gửi) | —                      |

**Đã đối chiếu và khớp DB V9 (không cần sửa):** `incident_category` (`VEHICLE, HORSE_HEALTH, BOTH, ROUTE_CHANGE`), `vehicle_incident_type`, `horse_incident_type`, `emergency_cost_category`, `emergency_cost_status`, `approval_decision`, `notification_type` (`INCIDENT, HORSE_HEALTH, EMERGENCY_COST, ROUTE`), `notification_priority`, `vehicle_status.OUT_OF_SERVICE`, `route_type`, `dossier_type`.

## Screen → API: tên field và chỗ lệch — FE đọc trước

Screen Flow 5 đặt tên theo snake_case của DB và có vài field/nút khác contract. Bảng dưới là **cách gọi API cho từng màn** và field nào đổi tên hoặc chưa có cột (xem B-F5-04). Screen mục số trong `screen/flow5-screen-inventory.md`.

| Screen                                | Việc                                           | API                               | Lệch cần biết                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| ------------------------------------- | ---------------------------------------------- | --------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| §1 Danh sách sự cố                    | Tìm, lọc, sắp xếp, phân trang                  | IN7                               | `search` (gộp mã sự cố, mã chuyến, tên người báo, địa điểm); `occurred_from/to` → `occurredFrom/occurredTo`; thêm lọc `emergencySettlementRequired`. Mặc định sắp `severity` (CRITICAL trước) rồi `occurredAt` giảm dần. `cost_requests_count` → `costRequestCount`. Nút [Điều phối lộ trình] → RT1; [Duyệt chi phí] → CO2 với `incidentReportId`                                                                                                                                                                                                                                   |
| §2 Chi tiết sự cố (Back Office, Crew) | Xem 4 khối                                     | IN8                               | `vehicle_plate/model` → `vehicleDetail.vehicle.licensePlate`, `.vehicleName`; `estimated_repair_hours`, `driver_safety_status`, `cargo_condition_note`, `isolation_required` **chưa có cột** (B-F5-04): API trả `null`, nội dung nằm trong `vehicleCondition`, `repairNote`, `conditionDescription`; `vitals` → `bodyTemperatureCelsius`, `heartRateBpm`, `respiratoryRateBpm`; `first_aid_administered` → `firstAidProvided`; `symptom_description` → `symptoms` + `conditionDescription` (screen gộp một ô, DB tách hai cột); khối 4 `estimated_amount` → `requestedAmount` (E14) |
| §2 Chi tiết sự cố (Customer)          | Rút gọn                                        | IN8 bản Customer (O-F5-16)        | Screen §2 cho Customer xem chi tiết, ẩn khối chi phí, nút hành động, SĐT                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| §2 nút [Hủy sự cố]                    | LM hủy                                         | **IN10**                          | UC không có; thêm theo screen (O-F5-21)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| §3 Báo sự cố xe                       | Gửi form                                       | IN1                               | `location_snapshot` → `latitude`, `longitude`, `locationDescription` (O-F5-06); `photo_attachments` → `photoFiles` (≤ 5 ảnh, không bắt buộc, O-F5-19); các cột DB `vehicle_condition`, `damage_description`, `repair_required`, `replacement_vehicle_required`, `estimated_repair_cost`, `repair_note` **đã được bổ sung vào screen §3** (20/10, O-F5-20), đều không bắt buộc                                                                                                                                                                                                       |
| §4 Báo sự cố ngựa                     | Gửi form một ngựa                              | IN2 (`horses` có 1 phần tử)       | `horse_id` → `horses[0].horseId`; `temperature_celsius` → `bodyTemperatureCelsius`; `symptom_description` → `conditionDescription` (bắt buộc) + `symptoms` (tùy chọn); `first_aid_administered` → `firstAidProvided`; `isolation_required` → `isolationRequired` (B-F5-04). Screen §4 **đã bổ sung** `symptoms`, `veterinarian_contacted_at`, `veterinarian_instruction`, `medication_given`, `horse_transportable` (20/10, O-F5-20), đều không bắt buộc; `outcome_note` chỉ nhập ở IN5. Nhiều ngựa trong một báo cáo (UC-56 ALT-01) dùng `horses[]` hoặc IN3                       |
| §5 Banner / Drawer                    | Nhận cảnh báo, sự kiện `IncidentReportedEvent` | **Flow 8** + SignalR              | `IncidentReportedEvent` chính là thông báo `Notification` loại `INCIDENT` / `HORSE_HEALTH` đẩy qua SignalR của BE, không có hub/event riêng của Flow 5. Customer chỉ nhận thông báo đã làm sạch khi sự cố `HIGH` / `CRITICAL` (O-F5-30)                                                                                                                                                                                                                                                                                                                                             |
| §6 Modal điều phối lộ trình           | RC đề xuất, LM quyết định                      | RT1, EC1, EC2, RT2, RT3, RP1, EC3 | `proposal_note` → EC1 `reason` hoặc RT2 `reason`; `decision_reason` → EC2 `note`, RT3 `reason`. [Từ chối / Yêu cầu lập phương án khác] → EC2 `decision = REJECT`; với RETURN nút là **[Không Duyệt RETURN & Chỉ Đạo Chờ Đợi]** và `note` là LM Note gửi tổ lái (D6, `REJECTED_BY_MANAGER`). [Kích Hoạt Lộ Trình Quay Đầu] → RP1 (RETURN) rồi EC2, không kích hoạt ngay (O-F5-01). Screen ghi PRIMARY chuyển `SUPERSEDED`: sai DB (E13)                                                                                                                                              |
| §7 Form chi phí                       | Gửi đề xuất                                    | CO1                               | `estimated_amount` → `requestedAmount` (E14); `invoice_required` → `invoiceRequired` (B-F5-04); `receipt_photos` → `photoFiles` (≤ 5, kiểm nhưng chưa lưu, B-F5-01); `currency` read-only, **không gửi** (E12); `incident_report_id` nằm trên URL                                                                                                                                                                                                                                                                                                                                   |
| §8 Modal duyệt chi phí                | LM quyết định                                  | CO3 (xem), CO5 (quyết)            | `decision = APPROVED/REJECTED` → API gửi `APPROVE`/`REJECT`; `approved_amount` → `approvedAmount`; `decision_reason` → `decisionReason`. Tên người đề xuất: `requestedBy = null` tới khi B-F5-03 xong                                                                                                                                                                                                                                                                                                                                                                               |
| §9 Modal đóng sự cố                   | LM đóng                                        | IN8 (đối soát), IN9               | `resolution_summary` ≥ 20 ký tự; `emergency_settlement_confirmed` → `emergencySettlementConfirmed` (O-F5-22)                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |

---

## Field BE tính khi trả response (không lưu DB) — BE đọc trước

Các field dưới đây **không có cột riêng trong DB V9**; BE tính từ bảng có sẵn mỗi lần trả response. Cột "Công thức" là đề xuất, BE xác nhận trước khi implement.

| Field (API)              | Công thức                                                                                                                                                                                           | Bảng nguồn                                     |
| ------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------- |
| `reportedBy`             | `IncidentReport.employee_id → Employee` (`fullName`, `employeeCode`, `role`, `phone`)                                                                                                               | `IncidentReport`, `Employee`                   |
| `location`               | `IncidentReport.location_id → Location` (`LocationBrief`)                                                                                                                                           | `IncidentReport`, `Location`                   |
| `transport`              | `IncidentReport.transport_id → Transport` (+ `Booking.booking_code`). API luôn yêu cầu `transportId` dù cột nullable                                                                                | `Transport`, `Booking`                         |
| `vehicleDetail.vehicle`  | `VehicleIncidentDetail.vehicle_id → Vehicle` (`vehicleCode`, `licensePlate`, `status`)                                                                                                              | `Vehicle`                                      |
| `horseDetails[].horse`   | `HorseHealthIncidentDetail.horse_id → Horse` (`horseName`, `microchipNumber`) và số chuồng/ghi chú từ `BookingHorse`                                                                                | `Horse`, `BookingHorse`                        |
| `costRequests[]`         | Mọi `EmergencyCostRequest` của incident, sắp theo `requested_at` tăng dần; `decision` = `CostApprovalDecision` 1-1                                                                                  | `EmergencyCostRequest`, `CostApprovalDecision` |
| `costSummary`            | `requestedTotal` = Σ `requested_amount` các request ≠ `CANCELLED`; `approvedTotal` = Σ `approved_amount` các request `APPROVED`; `pendingCount` = số request `PENDING`                              | `EmergencyCostRequest`                         |
| `routeChanges[]`         | `RoutePlan` `BACKUP`/`RETURN` của `TransportPlan` mới nhất chưa hủy của Transport, có `updated_at ≥ IncidentReport.reported_at`: `routePlanId`, `routePlanCode`, `routeType`, `status`, `updatedAt` | `RoutePlan`, `RoutePlanRoute`                  |
| `hold`                   | Lấy `Notification` mới nhất có `reference_type = 'IncidentHold'` và `reference_id` = incident. `status` = `ACTIVE` nếu `expires_at > now()`, ngược lại `EXPIRED`; `null` nếu chưa từng hold         | `Notification`                                 |
| `availableActions` (IN8) | Xem [R15](#23-quy-tắc): suy ra từ `status`, `category`, role người gọi, có được phân công hay không, còn `PENDING` cost                                                                             | `IncidentReport`, …                            |
| `photos[]`, `photoCount` | ⏳ B-F5-01: tạm `[]`, `0`                                                                                                                                                                           | —                                              |
| `canResolve` (IN8)       | `status ∈ {REPORTED, PENDING}` và không còn request `PENDING` và người gọi đủ quyền (O-F5-10)                                                                                                       | `IncidentReport`, `EmergencyCostRequest`       |
| `serverTime`             | `now()` UTC                                                                                                                                                                                         | —                                              |

## Thông báo mà BE tự ghi trong các API (không có endpoint) — BE đọc trước

Dùng cùng cơ chế SignalR của BE như Flow 3, 4, 6 (`NotificationService.Queue` → `SaveChanges` cùng transaction → `FlushAsync` sau khi commit): mỗi người nhận một lần `Queue`, không gọi `IHubContext` trực tiếp, không `Clients.All`. Mọi thông báo của Flow 5 là **persistent notification**. Email (UC-57 ALT-03) do BE ghi một dòng `OutboxMessage` trong **cùng transaction**.

`Notification.transport_id` là `NOT NULL` ở DB: luôn lấy `transportId` của sự cố. `Type`/`Priority` chỉ dùng enum DB. `Title`/`Message` do BE viết; cột "Title gợi ý" chỉ là ví dụ (UC-55/59/61 đã nêu mẫu tiếng Việt). **Người nhận nội bộ:** "LM" = mọi `LOGISTICS_MANAGER` `is_active`; "RC" = `FLEET_ROUTE_COORDINATOR` được phân công Transport Plan (`EmployeeTransportPlan`). **Customer nhận mọi thông báo sự cố đã làm sạch khi sự cố từ `HIGH` trở lên** (O-F5-30, R21); không nhận khi `LOW` / `MEDIUM`, không bao giờ nhận thông báo kỹ thuật, chi phí, điều phối. UC-57 AC-003 và screen §5 cần sửa theo.

`ActionUrl` (route FE do FE chốt, các route dưới đây là đề xuất): `/admin/incidents/{incidentReportId}` (Back Office), `/admin/incidents/{incidentReportId}/reroute` (màn Xử lý lộ trình khẩn cấp), `/admin/emergency-costs/{emergencyCostRequestId}` (màn duyệt chi phí), `/crew/incidents/{incidentReportId}` (Driver/Escort, di động). UC-55 nêu `/transports/{transportId}/incidents/{incidentReportId}`: **đổi** cho khớp quy ước `/admin/...`, `/crew/...` của Flow 3, 4.

| API gây ra                                                                                                       | Người nhận                                                                                                        | `Type`           | `Priority`                                                                                                                                    | Title gợi ý                                                                                                                                                           | `ReferenceType`        | `ActionUrl`                                                                                                                            | Nguồn                                                     |
| ---------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | ---------------- | --------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| IN1 (sự cố xe)                                                                                                   | LM; RC, TS được phân công Transport Plan                                                                          | `INCIDENT`       | `URGENT` nếu `severity ∈ {HIGH, CRITICAL}` **hoặc** `incidentType = TEMPERATURE_CONTROL_FAILURE` **hoặc** `category = BOTH`; ngược lại `HIGH` | `[CẢNH BÁO SỰ CỐ XE] Mã: INC-… - Xe AB-123-CD`                                                                                                                        | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | UC-55 bước 6; UC-57 phân cấp ưu tiên                      |
| IN1 + email nếu `URGENT`                                                                                         | LM                                                                                                                | (email)          | —                                                                                                                                             | `[EMERGENCY ALERT - PEGAXUS] Vehicle incident - Transport TR-…`                                                                                                       | —                      | link vào hệ thống                                                                                                                      | UC-57 ALT-03 (qua `OutboxMessage`)                        |
| IN1 với `category = BOTH`                                                                                        | Escort của chặng hiện tại                                                                                         | `INCIDENT`       | `URGENT`                                                                                                                                      | Vehicle incident may affect the horses, please add horse details                                                                                                      | `IncidentReport`       | `/crew/incidents/{id}`                                                                                                                 | UC-55 ALT-01 bước 3                                       |
| IN2 / IN3                                                                                                        | LM; RC, TS được phân công Transport Plan                                                                          | `HORSE_HEALTH`   | `URGENT` (luôn)                                                                                                                               | `[CẢNH BÁO NGUY CẤP NGỰA ĐUA] Mã: INC-… - Ngựa: Pegasus Thunder`                                                                                                      | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | UC-56 bước 6; BR-051                                      |
| IN2 / IN3 + email                                                                                                | LM                                                                                                                | (email)          | —                                                                                                                                             | `[EMERGENCY ALERT - PEGAXUS] Horse health - Transport TR-…`                                                                                                           | —                      | link vào hệ thống                                                                                                                      | UC-57 ALT-03                                              |
| IN4 (bổ sung thông tin xe)                                                                                       | LM, RC, TS được phân công                                                                                         | `INCIDENT`       | `NORMAL`                                                                                                                                      | Vehicle incident updated                                                                                                                                              | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | UC-55 ALT-02 (ngoài UC nói thông báo)                     |
| IN5 (cập nhật kết quả thú y)                                                                                     | LM, RC, TS được phân công                                                                                         | `HORSE_HEALTH`   | `HIGH`                                                                                                                                        | Horse incident follow-up                                                                                                                                              | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | UC-56 ALT-02 bước 3                                       |
| IN9 (đóng sự cố)                                                                                                 | RC, TS được phân công, Driver + Escort của chặng hiện tại, người báo (LM là người đóng nên không nhận)            | `INCIDENT`       | `NORMAL`                                                                                                                                      | `[SỰ CỐ ĐÃ ĐÓNG] Mã sự cố: INC-…`                                                                                                                                     | `IncidentReport`       | `/admin/incidents/{id}` (Back Office), `/crew/incidents/{id}` (Driver/Escort)                                                          | UC-60 bước 6                                              |
| IN10 (hủy sự cố)                                                                                                 | RC, TS được phân công, Driver + Escort của chặng hiện tại, người báo, người đề xuất các yêu cầu chi phí bị tự hủy | `INCIDENT`       | `NORMAL`                                                                                                                                      | `[SỰ CỐ ĐÃ HỦY] Mã sự cố: INC-…`                                                                                                                                      | `IncidentReport`       | `/admin/incidents/{id}`, `/crew/incidents/{id}`                                                                                        | Screen §2 (ngoài UC)                                      |
| IN11 (crew tự xử lý xong)                                                                                        | LM, RC, TS được phân công                                                                                         | `INCIDENT`       | `HIGH` nếu `severity ∈ {HIGH, CRITICAL}`, ngược lại `NORMAL`                                                                                  | `[SỰ CỐ ĐÃ ĐƯỢC TỰ XỬ LÝ] Mã sự cố: INC-…`                                                                                                                            | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | O-F5-28                                                   |
| IN12 (tăng mức độ)                                                                                               | LM, RC, TS được phân công                                                                                         | `INCIDENT`       | `URGENT` nếu mức mới ∈ {HIGH, CRITICAL}, ngược lại `NORMAL`                                                                                   | `[NÂNG MỨC SỰ CỐ] INC-… : MEDIUM → HIGH`                                                                                                                              | `IncidentReport`       | `/admin/incidents/{id}`                                                                                                                | O-F5-29; `URGENT` kèm email LM (R7)                       |
| IN1 / IN2 (tạo ở `HIGH` / `CRITICAL`), IN12 (mỗi lần nâng lên `HIGH` hoặc `CRITICAL`, kể cả `HIGH` → `CRITICAL`) | **Customer** chủ Booking của Transport                                                                            | `INCIDENT`       | `HIGH` (không email)                                                                                                                          | `Chuyến TR-… gặp sự cố nghiêm trọng` (tạo) / `Mức độ sự cố đã tăng` (IN12): đội ngũ đang xử lý, sẽ cập nhật. Không nêu loại sự cố, ngựa, xe, chi phí, nhân sự, vị trí | `IncidentReport`       | `/bookings/{bookingId}/transports/{transportId}/incidents/{incidentReportId}` (IN8 bản Customer), **không** trỏ vào `/admin/incidents` | O-F5-30, R21                                              |
| IN9 / IN10 / IN11 khi sự cố đang ở `HIGH` / `CRITICAL`                                                           | **Customer**                                                                                                      | `INCIDENT`       | `NORMAL`                                                                                                                                      | Sự cố đã được xử lý / đã hủy (nội dung chung chung)                                                                                                                   | như trên               | như trên                                                                                                                               | O-F5-30 (c)                                               |
| RT2 (RC leo thang)                                                                                               | LM, TS được phân công                                                                                             | `ROUTE`          | `URGENT`                                                                                                                                      | Primary and backup routes are not feasible                                                                                                                            | `IncidentReport`       | `/admin/incidents/{id}/reroute`                                                                                                        | UC-58 ALT-01 bước 2–3                                     |
| RT3 (LM tạm dừng chờ)                                                                                            | Driver, Escort của chặng hiện tại                                                                                 | `ROUTE`          | `URGENT`                                                                                                                                      | Hold at the nearest safe stop                                                                                                                                         | `IncidentHold`         | `/crew/incidents/{id}`                                                                                                                 | UC-58 ALT-01 bước 5 (kèm `monitorIntervalMinutes`)        |
| RT3                                                                                                              | RC, TS được phân công                                                                                             | `ROUTE`          | `HIGH`                                                                                                                                        | Transport on hold, waiting for the backup route                                                                                                                       | `IncidentHold`         | `/admin/incidents/{id}/reroute`                                                                                                        | UC-58 ALT-01                                              |
| Job `HOLD_EXPIRED`                                                                                               | LM, RC, TS được phân công                                                                                         | `ROUTE`          | `URGENT`                                                                                                                                      | Hold time is over, decide the next route                                                                                                                              | `IncidentHold`         | `/admin/incidents/{id}/reroute`                                                                                                        | UC-58 ALT-01 bước 6 (đề xuất, O-F5-17)                    |
| CO1                                                                                                              | LM                                                                                                                | `EMERGENCY_COST` | `HIGH`                                                                                                                                        | `[YÊU CẦU DUYỆT CHI PHÍ KHẨN] Mã: ECR-…`                                                                                                                              | `EmergencyCostRequest` | `/admin/emergency-costs/{id}`                                                                                                          | UC-59 bước 5; UC-57 (nằm trong trigger)                   |
| CO4 (hủy)                                                                                                        | LM                                                                                                                | `EMERGENCY_COST` | `NORMAL`                                                                                                                                      | Emergency cost request cancelled                                                                                                                                      | `EmergencyCostRequest` | `/admin/emergency-costs/{id}`                                                                                                          | UC-59 ALT-02 bước 4                                       |
| CO5 `APPROVE`                                                                                                    | Người đề xuất (⏳ B-F5-03: crew chặng hiện tại + RC)                                                              | `EMERGENCY_COST` | `HIGH`                                                                                                                                        | `[CHI PHÍ ĐÃ ĐƯỢC DUYỆT] Mã ECR: ECR-…`                                                                                                                               | `EmergencyCostRequest` | `/crew/incidents/{id}` hoặc `/admin/incidents/{id}` theo role                                                                          | UC-61 bước 6                                              |
| CO5 `REJECT`                                                                                                     | như trên                                                                                                          | `EMERGENCY_COST` | `HIGH`                                                                                                                                        | Emergency cost request rejected                                                                                                                                       | `EmergencyCostRequest` | như trên                                                                                                                               | UC-61 ALT-01 bước 5                                       |
| EC1 (Flow 3, kèm `incidentReportId`)                                                                             | LM, TS được phân công                                                                                             | `ROUTE`          | `URGENT`                                                                                                                                      | Route change request (incident INC-…)                                                                                                                                 | `RoutePlan`            | `/admin/route-plans/{routePlanId}`                                                                                                     | Mục D1 (sửa Flow 3)                                       |
| EC2 BACKUP `APPROVE` (Flow 3)                                                                                    | thêm **Escort**                                                                                                   | `ROUTE`          | `URGENT`                                                                                                                                      | Route changed during transit                                                                                                                                          | `RoutePlan`            | `/crew/transports/{transportId}`                                                                                                       | UC-58 bước 6 (hiện chỉ Driver); mục D2                    |
| EC2 RETURN `REJECT` (Flow 3, D6)                                                                                 | Driver, Escort của chặng hiện tại                                                                                 | `ROUTE`          | `URGENT`                                                                                                                                      | [MANAGER INSTRUCTION] Hold and follow the instructions                                                                                                                | `RoutePlan`            | `/crew/incidents/{incidentReportId}` (có `incidentReportId`) hoặc `/crew/transports/{transportId}`                                     | UC-58 kịch bản B bước 5; mục D6 (nhúng nguyên văn `note`) |

---

## 0. Quy ước chung

Kế thừa `api-contract/flow1.md`, `flow2.md`, `flow3.md`, `flow4.md`, `flow6.md`: Base URL `/api/v1`, ID `uuid`, timestamp ISO 8601 UTC, ngày `YYYY-MM-DD`, field camelCase bám tên cột ERD, endpoint 🔒 `Authorization: Bearer <accessToken>`, response envelope `{ isSuccess, code, message, value }`, lỗi có `errorCode` và `errors` nằm **ngoài** `value`.

**Riêng Flow 5:**

- **Tiền:** chỉ **VND, số nguyên** (BR-058, `flow4.md` X15). Request **không gửi `currency`** (gửi cũng bị bỏ qua); response luôn `currency = "VND"`. `requestedAmount`, `approvedAmount`, `estimatedRepairCost` có phần thập phân (kể cả `1000.0`) → `400 VALIDATION_ERROR` ("Amount must be a whole number of VND"). DB vẫn là `decimal(18,2)` nhưng luôn lưu số nguyên.
- **Upload ảnh (O-F5-27, theo BE Huy 19/10):** Flow 5 **không dùng `multipart/form-data`** (gửi multipart → `415`). Mọi request là `application/json`. Ảnh upload trước qua presigned: (1) `POST /api/v1/uploads/signature` với `{ entity: "attachment", contentType: "image/jpeg" | "image/png", sizeBytes }`; (2) upload thẳng lên Cloudinary bằng `upload.url` + `upload.params`; (3) `POST /api/v1/uploads/confirm` với `{ publicId }`; (4) gửi `publicId` trong request nghiệp vụ dạng `photoFiles: [{ "publicId": "…" }]`. Ảnh JPG/JPEG/PNG ≤ 10 MB mỗi ảnh (BR-013), tối đa **5 ảnh** mỗi lần gửi (screen §3, §4; nén ở FE), **không bắt buộc** (O-F5-19). Lỗi: `400 INVALID_PUBLIC_ID`, `404 UPLOAD_NOT_FOUND`, `413 FILE_TOO_LARGE`, `400 INVALID_FILE_TYPE`, `400 INVALID_IMAGE`; quá 5 ảnh → `400 TOO_MANY_IMAGES`. ⏳ B-F5-01: BE kiểm `publicId` nhưng chưa lưu được ảnh.
- **Giới hạn nhập liệu chung (`api-contract/validation-limits.json`, BE đã áp dụng):** toạ độ `latitude`/`longitude` tối đa **4 chữ số thập phân**, **từ chối (0, 0)** → `400 VALIDATION_ERROR`; dấu thập phân là `.`, không dấu phân cách hàng nghìn; ghi chú `noteMaxLength` 2000 ký tự (khớp các giới hạn 2000 ký tự ở IN1–IN5); JSON body ≤ **1 MB** (quá → `413`).
- **Mã tự sinh:** `incidentCode = INC-YYYYMMDD-XXXX` (UC-55), `requestCode = ECR-YYYYMMDD-XXXX` (UC-59); `XXXX` 4 chữ số, unique, sinh bằng `RandomNumberGenerator`, retry tối đa 20 lần. Server sinh, client không gửi.
- **Chống ghi đè:** API sửa/đổi trạng thái gửi `lastUpdatedAt` (giá trị `updatedAt` FE đang giữ); lệch → `409 INCIDENT_MODIFIED` (IN4, IN5, IN9) hoặc `409 EMERGENCY_COST_MODIFIED` (CO5).
- **Phân trang:** như flow3 (`pageIndex`, `pageSize` mặc định 20, `sortBy` dạng `occurredAt:desc`; response `items`, `pageIndex`, `pageSize`, `totalItems`, `totalPages`). Danh sách rỗng trả `200` với `items: []`.
- **Offline (UC-55 EXC-01, UC-56 EXC-02):** FE lưu form + ảnh vào `IndexedDB`, gửi lại khi có mạng. BE chống trùng theo O-F5-11 (`200` với bản cũ). Số điện thoại khẩn cấp lấy từ IN6, FE cache sẵn trước khi mất sóng.
- **Mọi API đọc trả `serverTime`.**
- **Actor viết tắt:** `LM` = Logistics Manager, `RC` = Fleet & Route Coordinator, `TS` = Transport Specialist, `DRV` = Driver, `ESC` = Escort, `CUS` = Customer.

**Lỗi chung** (không lặp lại ở từng API):

| HTTP | errorCode             | Khi nào                                                                                                                                                                    |
| ---- | --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 400  | `VALIDATION_ERROR`    | Thiếu field bắt buộc / sai kiểu / sai khoảng giá trị; `errors[]` liệt kê `{ field, message }`                                                                              |
| 401  | `UNAUTHORIZED`        | Token sai hoặc hết hạn                                                                                                                                                     |
| 403  | `FORBIDDEN`           | Sai role; DRV/ESC không được phân công vào Transport (O-F4-05); RC không được phân công Transport Plan; `CUS` gọi API Flow 5 nào **ngoài IN8** (O-F5-16); `TS` gọi API ghi |
| 404  | `INCIDENT_NOT_FOUND`  | Sự cố không tồn tại (hoặc ngoài phạm vi người gọi: DRV/ESC/RC không liên quan trả `404`, không để lộ tồn tại)                                                              |
| 404  | `TRANSPORT_NOT_FOUND` | Transport không tồn tại                                                                                                                                                    |
| 500  | `SYSTEM_ERROR`        | Lỗi hệ thống                                                                                                                                                               |

**Quy ước HTTP cho lỗi nghiệp vụ:** như flow3, flow4 — `404` không tìm thấy · `409` xung đột trạng thái / trùng / bị sửa trước · `422` vi phạm quy tắc nghiệp vụ. Riêng `INVALID_INCIDENT_STATUS` là `422` theo UC-59 EXC-01 (E9).

**Bỏ qua trong contract này:** không trả `statusName`; **không có API xóa/sửa hồ sơ y tế ngựa gốc** (BR-051); **không có API nhập số tiền thực chi** (`actual_spent_amount` không tồn tại ở DB V9, E11); không có API tạo hóa đơn phụ thu (Flow 6); Customer chỉ có IN8 (ẩn chi phí / nút / SĐT, O-F5-16); không có gọi điện/SMS tự động (Out of Scope UC-55, UC-57). Hủy sự cố chỉ có IN10 (LM, theo screen §2).

---

## 1. Tài liệu khác cần cập nhật

Không phải conflict của contract: đây là chỗ UC/screen/contract cũ đang lệch với quyết định đã chốt, cần sửa cho khớp.

### 1.1. API của flow cũ phải sửa (BE đọc trước)

Đã chuyển lên đầu file, kèm request, response, lý do, việc BE/FE: xem mục **[Việc phải sửa / fix ở Flow 3 và Flow 4 trước khi làm Flow 5](#️-việc-phải-sửa--fix-ở-flow-3-và-flow-4-trước-khi-làm-flow-5--fe--be-đọc-trước)**. Bảng đối chiếu mã cũ:

| Mã cũ | Mã mới | API                                                                        |
| ----- | ------ | -------------------------------------------------------------------------- |
| F5-X1 | D1     | Flow 3 EC1 thêm `incidentReportId`                                         |
| F5-X2 | D2     | Flow 3 EC2 thêm `incidentReportId`, báo Escort, LM tự duyệt                |
| F5-X3 | D3     | Flow 3 RP1 (và RP4) cho LM tạo RETURN                                      |
| F5-X4 | D4     | Flow 4 OT3 mở link chi tiết sự cố                                          |
| F5-X5 | D5     | Flow 6 **không sửa** (LM nhập tay; đổi so với đề xuất trước)               |
| F5-X6 | D5     | Flow 8 filter thông báo                                                    |
| F5-X7 | D6     | Flow 3 EC2 `REJECT` của RETURN: `REJECTED_BY_MANAGER` + báo Driver, Escort |
| F5-X8 | C9     | Flow 4 GP2 / OT2: GPS sau bàn giao                                         |
| F5-X9 | D7     | Flow 2 D2 / Flow 3 RP7: CDos tạo ở `DRAFT`, RP7 mới đổi CDos và RoutePlan  |

### 1.2. UC / screen / DB cần sửa cho khớp

> **Đã sửa trực tiếp (20/10):** screen mục 2–7, UC-55, UC-56, UC-57, UC-58, UC-60, UC-61 và RACI bảng Flow 5 (cùng các dòng UC-55/56/57/60) theo các điểm đã chốt; bảng dưới là danh sách ban đầu, đọc kèm. **Các điểm đã chốt sau đó:** (a) **Đã chốt (20/10): LM, RC, TS được phân công nhận cảnh báo sự cố ở mọi mức** (kể cả `LOW`, `MEDIUM`); BR-065, UC-55/56/57, screen mục 3, 4, 5, catalog, RACI đã sửa theo contract; (b) **Đã sửa theo quyết định Customer (20/10):** `business-rules.md` BR-064, BR-065, BR-067, catalog (VI, EN) UC-55/56/57, Flow 4 `UC-49` và screen Flow 4; (c) **Đã chốt (20/10): theo Khuyên** (BR-066, UC-58): LM từ chối RETURN thì `REJECTED_BY_MANAGER` kèm LM Note gửi Driver, Escort; **Flow 3 EC2 phải đổi** (mục D6); UC-59 đã sửa (phân công, 409 trạng thái Transport, ảnh, người đề xuất, hủy chỉ người đề xuất).

| Tài liệu                                                       | Nội dung cần sửa                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Screen Flow 5** (`screen/flow5-screen-inventory.md` mục 1–9) | Đã có (19/10). **Cần sửa:** (1) **đã bổ sung đủ field DB vào screen (20/10, O-F5-20)**, sáu field screen chưa có cột trong V9 vẫn đánh dấu B-F5-04; (2) `estimated_amount` → `requested_amount` (E14); (3) §6 ghi PRIMARY chuyển `SUPERSEDED` (E13, O-F5-24); §6 nút [Kích hoạt Quay Đầu] không kích hoạt ngay (O-F5-01); (4) §7 thêm `ESCORT` (O-F5-23); (5) §3 đã có `ESCORT` và §4 đã có `DRIVER`, khớp contract (O-F5-07); (6) §2 cho **Customer xem, ẩn chi phí / nút hành động / SĐT** (IN8 bản Customer, O-F5-16), §5 giữ thông báo cho Customer từ `HIGH` trở lên; (7) **thiếu:** màn hướng dẫn an toàn sau khi gửi, màn danh sách yêu cầu chi phí chờ duyệt cho LM (CO2), Emergency Modal / âm thanh (UC-57), bộ lọc/đếm theo nhóm khẩn cấp ở Notification Center; (8) chưa có `screen/flow5-frontend-task-assignment.md` |
| Catalog (`usecase-catalog.md`, `usecase-catalog-english.md`)   | UC-60 vẫn ghi "Ghi nhận sử dụng chi phí khẩn cấp (Tài xế, Escort)" nhưng nội dung là xác nhận quyết toán và đóng sự cố (LM, DRV, RC); đổi tên + actor + file `UC-60-record-emergency-cost-utilization.md` (E11). UC-59 catalog còn "không vượt quỹ dự phòng thì chỉ ghi nhận" (O-F5-14). Catalog UC-55 ghi "Vehicle Driver" (E1)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| UC-55                                                          | AC-003 endpoint `/api/v1/incidents/vehicle` giữ; **sửa AC-003 "Chỉ DRIVER và FLEET_ROUTE_COORDINATOR" thành "DRIVER hoặc ESCORT"** (RC không tạo, O-F5-07); ảnh không bắt buộc, ≤ 5 (O-F5-19). Bước 6 `action_url` đổi sang route `/admin/incidents/{id}` (mục Thông báo). Thiếu: `location_id` lấy từ GPS thế nào (O-F5-06); lưu ảnh (B-F5-01); `occurred_at` cho phép lùi ≤ bao lâu                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| UC-56                                                          | Story / Precondition chỉ Escort: **thêm `DRIVER` được báo sự cố ngựa** (O-F5-07). Bước 3 lệch với thân nhiệt chặn của Flow 4 (O-F5-15); bước 6 "cập nhật trạng thái ngựa" thực hiện bằng `HorseHealthLog` `INCIDENT_FOLLOWUP` (O-F5-08); `severity` chỉ `HIGH`/`CRITICAL` (screen §4 cho 4 mức, O-F5-18); bắt buộc ≥ 1 ảnh (screen không bắt buộc, O-F5-19); thiếu `emergency_settlement_required` trên form; nhiều ngựa (ALT-01) và BOTH (UC-55 ALT-01) phải dùng IN3                                                                                                                                                                                                                                                                                                                                                             |
| UC-57                                                          | AC-001 "`AccountNotification` ban đầu `DELIVERED`" sai với `recipient_status` default `PENDING` (E8). Thuộc Flow 8: danh sách, đếm chưa đọc, đánh dấu đã đọc, SignalR, Fallback Polling. Âm thanh cảnh báo + Modal là việc của FE. AC-003 cấm Customer nhận thông báo: **cần sửa** thành "Customer chỉ nhận thông báo đã làm sạch khi sự cố `HIGH` / `CRITICAL`" (O-F5-30); screen §5 giữ phần này, bỏ phần Customer xem chi tiết                                                                                                                                                                                                                                                                                                                                                                                                  |
| UC-58                                                          | Context nêu "`RoutePlan` loại `PRIMARY`, `BACKUP`, `RETURN`": thực tế `route_type` nằm ở `RoutePlanRoute` (DB V9; RoutePlan hỗn hợp, Flow 4 O-F4-03). Bước 4 `PENDING_MANAGER_APPROVAL`, bước 6 `CANCELLED`, Precondition `IN_PROGRESS` sai DB (E2–E4). ALT-02 kích hoạt RETURN tức thì mâu thuẫn Flow 3 (O-F5-01). ALT-01 Hold & Wait chưa có chỗ lưu (B-F5-02). `primary_route_plan_id` không có ở `RoutePlan` V9 (RETURN không trỏ về primary)                                                                                                                                                                                                                                                                                                                                                                                  |
| UC-59                                                          | Precondition 2 chỉ cho `REPORTED`/`PENDING`; thiếu ai là "người đề xuất" trong DB (B-F5-03). Mã lỗi `INVALID_INCIDENT_STATUS` là `422` (E9)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| UC-60                                                          | Tên/mục tiêu (E11). Actor đóng sự cố có tiền chỉ còn LM (screen §9, O-F5-10); **thêm luồng DRV / ESC tự xử lý xong (IN11, O-F5-28)** cho sự cố chưa ai tiếp nhận và chưa có chi phí; `resolution_summary` ≥ 20 ký tự và checkbox xác nhận (O-F5-22). Cho phép `Transport = COMPLETED` (UC chỉ ghi `IN_TRANSIT` hoặc "vừa kết thúc chặng") vì hóa đơn `FINAL` xảy ra sau `DELIVERY` (R12)                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| UC-61                                                          | EXC-01 `409 CONFLICT` thành `409 EMERGENCY_COST_ALREADY_DECIDED`. Bảng "Người đề xuất" cần cột (B-F5-03). `approved_amount` của `REJECTED` = 0 (O-F5-12)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| `business/Role_Permission_Matrix_And_RACI.md`                  | Bảng Flow 5: `ESC` đang `-` trên `VehicleIncidentDetail` và `DRV` đang `-` trên `HorseHealthIncidentDetail`, cần `CRU.O` vì Escort tạo IN1 và Driver tạo IN2 (O-F5-07); `FC` giữ `RU.A` (không tạo); chưa ghi `TS` `R.A` đọc chi phí khẩn cấp. Chỉ `LM` đóng/hủy sự cố (O-F5-10, O-F5-21); `CUS` xem sự cố `HIGH` / `CRITICAL` của Booking mình ở bản chỉ đọc, ẩn chi phí / nút / SĐT (O-F5-16): giữ `R.P` trên `IncidentReport`, `HorseHealthIncidentDetail`                                                                                                                                                                                                                                                                                                                                                                      |
| `racehorse_transport_physical_erd_final_v9.dbml`               | Bảng [Việc DB phải làm](#việc-db-phải-làm-be-thêm-cột-bằng-migration) (B-F5-01 → 04). Nhãn "FLOW 4 - INCIDENT / EMERGENCY" lệch số Flow so với thư mục UC; `IncidentReport.transport_id` nullable nhưng `Notification.transport_id` `NOT NULL` (API bắt buộc `transportId`); comment `FLOW 5 - FINANCE / BILLING / PAYMENT` ở nhóm hóa đơn cũng lệch (Flow 6)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |

---

## 2. Quy tắc nghiệp vụ & state machine

### 2.0. Luồng tổng thể

```text
Transport IN_TRANSIT (Flow 4)
  ↓
[DRV/ESC] sự cố xe/giao thông ......................... IN1   ┐ INC-… `REPORTED` (+ Notification URGENT/HIGH + email nếu URGENT;
[ESC/DRV] sự cố y tế ngựa ................................ IN2   ┘  Customer nhận 1 thông báo đã làm sạch nếu `HIGH` / `CRITICAL`, O-F5-30) (BOTH: IN1 `category = BOTH`, ESC thêm chi tiết ngựa bằng IN3)
  ↓
[LM/RC/TS] nhận cảnh báo (Flow 8 + SignalR) → "Xử Lý Ngay" → xem chi tiết  IN7, IN8   (Customer: nhận thông báo `HIGH` / `CRITICAL` → xem IN8 (ẩn chi phí / nút / SĐT))
  ↓
Cần đổi lộ trình? ─ không → tiếp tục xử lý tại chỗ
  │
  └ có → [RC] RT1 xem ngữ cảnh + các phương án
        ├─ có BACKUP khả dụng ─ [RC] EC1 (Flow 3) → [LM] EC2 → BACKUP `ACTIVE`
        │      (hoặc LM tự duyệt luôn bằng EC2, ALT-03)
        └─ PRIMARY và BACKUP đều không khả thi ─ [RC] RT2 → [LM] quyết định:
               ├─ chờ: RT3 (Hold & Wait) → hết giờ chờ ─┬─ BACKUP thông → EC1/EC2
               │                                         └─ vẫn không → RETURN (RP1 → EC2 → RP7 → EC3 → EC4)
               └─ quay đầu ngay: RP1 (RETURN) → EC2 (tạo hồ sơ EXTRA) → RP7 → Customer nộp → EXTRA APPROVED → EC3 → EC4
  ↓
Phát sinh chi phí: [DRV/ESC/RC] CO1 → [LM] CO5 ........ lặp được nhiều lần cho cùng một sự cố (N-1)
  ↓
[DRV/ESC] tự xử lý xong (còn REPORTED, chưa có chi phí) ... IN11 → `RESOLVED` · tăng mức độ, không giảm ... IN12
[LM] đóng sự cố: không còn cost PENDING ................. IN9 → `RESOLVED`, `emergency_settlement_required = false`
[LM hoặc DRV/ESC được gán, khi còn REPORTED và chưa có chi phí] hủy sự cố báo nhầm ... IN10 → `CANCELLED`
  ↓
Flow 6: FinancialReport.total_emergency_cost = Σ approved_amount; hóa đơn phụ thu (UC-66, UC-67)
```

### 2.1. Enum

Mọi enum dùng **đúng giá trị DB V9** (đã đối chiếu `racehorse_transport_physical_erd_final_v9.dbml`).

| Enum (DB)                                       | Giá trị                                                                                                                     | Ghi chú                                                                                                                                       |
| ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `incident_category`                             | `VEHICLE, HORSE_HEALTH, BOTH, ROUTE_CHANGE`                                                                                 | IN1 ghi `VEHICLE`/`BOTH`; IN2 ghi `HORSE_HEALTH`. `ROUTE_CHANGE` **không** có API tạo trong Flow 5 (chỉ đọc nếu DB đã có)                     |
| `incident_severity`                             | `LOW, MEDIUM, HIGH, CRITICAL`                                                                                               | IN1, IN2, IN3: cả 4 (E5, O-F5-18)                                                                                                             |
| `incident_status`                               | `REPORTED, PENDING, RESOLVED, CANCELLED`                                                                                    | `REPORTED`, `PENDING` = đang xử lý. Flow 5 ghi `REPORTED` (IN1/IN2), `PENDING` (tự động, O-F5-05), `RESOLVED` (IN9, IN11), `CANCELLED` (IN10) |
| `vehicle_incident_type`                         | `BREAKDOWN, ACCIDENT, TIRE_DAMAGE, ENGINE_FAILURE, TEMPERATURE_CONTROL_FAILURE, EQUIPMENT_FAILURE, OTHER`                   |                                                                                                                                               |
| `horse_incident_type`                           | `INJURY, DEHYDRATION, RESPIRATORY_ISSUE, FEVER, STRESS, COLIC, FATIGUE, OTHER`                                              |                                                                                                                                               |
| `emergency_cost_category`                       | `VETERINARY, MEDICATION, VEHICLE_REPAIR, TOWING, REPLACEMENT_VEHICLE, EMERGENCY_STABLE, ROUTE_CHANGE, ACCOMMODATION, OTHER` |                                                                                                                                               |
| `emergency_cost_status`                         | `PENDING, APPROVED, REJECTED, CANCELLED`                                                                                    |                                                                                                                                               |
| `approval_decision`                             | `APPROVED, REJECTED`                                                                                                        | Cột `CostApprovalDecision.decision`                                                                                                           |
| `vehicle_status`                                | `AVAILABLE, ASSIGNED, IN_USE, MAINTENANCE, INACTIVE, SUSPENDED, OUT_OF_SERVICE`                                             | CO5 ghi `OUT_OF_SERVICE` khi LM duyệt `REPLACEMENT_VEHICLE` (R4, sửa 27/10)                                                                                                                 |
| `horse_health_log_type` / `horse_health_status` | `INCIDENT_FOLLOWUP` / `AT_RISK`, `CRITICAL`                                                                                 | IN2/IN3 ghi `HorseHealthLog` (O-F5-08)                                                                                                        |
| `transport_status`                              | `CREATED, PLANNING, READY, IN_TRANSIT, COMPLETED, CANCELLED`                                                                | Flow 5 **đọc**: ghi sự cố/chi phí khi `IN_TRANSIT`; đóng sự cố khi `IN_TRANSIT` hoặc `COMPLETED`                                              |
| `route_type` / `route_plan_status`              | `PRIMARY, BACKUP, RETURN` / (xem Flow 3)                                                                                    | RT1 đọc; kích hoạt do Flow 3                                                                                                                  |
| `employee_role`                                 | (gồm) `LOGISTICS_MANAGER, FLEET_ROUTE_COORDINATOR, TRANSPORT_SPECIALIST, DRIVER, ESCORT`                                    |                                                                                                                                               |
| `notification_type`                             | (gồm) `INCIDENT, HORSE_HEALTH, EMERGENCY_COST, ROUTE`                                                                       |                                                                                                                                               |
| `notification_priority`                         | `LOW, NORMAL, HIGH, URGENT`                                                                                                 | Flow 5 dùng `NORMAL`, `HIGH`, `URGENT`                                                                                                        |

> **Không phải enum DB (khái niệm của API):** `availableActions` (R15); `hold.status` = `ACTIVE`, `EXPIRED`; `checks[].code` (RT1); `suggestedAction` (RT2) = `HOLD`, `RETURN`.

### 2.2. State machine

```text
Sự cố (IncidentReport)
                    tự động (O-F5-05)               IN9 resolve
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

### 2.3. Quy tắc

| #   | Quy tắc                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| R1  | **Phân quyền (ma trận ở Mục 2.4).** Server luôn kiểm tra role và phạm vi, không chỉ ẩn nút ở FE. `LM` xem/ghi mọi sự cố. `RC`, `TS` xem mọi sự cố (Flow 4 R1: "LM, RC, TS xem mọi Transport"); `RC` chỉ **ghi** trên Transport mình được phân công Transport Plan. `DRV`, `ESC` chỉ Transport được phân công (O-F4-05); ngoài ra xem được sự cố do chính mình báo. `CUS` chỉ gọi được **IN8** (ẩn chi phí / nút / SĐT) cho sự cố `HIGH` / `CRITICAL` của Booking mình (O-F5-16); mọi API khác `403`. Người ngoài phạm vi: DRV/ESC `403`; sự cố ngoài phạm vi đọc: `404 INCIDENT_NOT_FOUND`.                                                                                                                                                                                                                                                                                                                                                                                                            |
| R2  | **Điều kiện Transport:** tạo sự cố (IN1, IN2) và yêu cầu chi phí (CO1) chỉ khi `Transport.status = IN_TRANSIT` (UC-55/56/59 Precondition), nếu không `409 INVALID_TRANSPORT_STATUS`. Bổ sung sự cố (IN3, IN4, IN5), quyết định chi phí (CO5), hủy yêu cầu (CO4), đóng sự cố (IN9) và hủy sự cố (IN10) **không** đòi `IN_TRANSIT` (vì có thể sau khi `COMPLETED`), chỉ đòi trạng thái sự cố/yêu cầu hợp lệ.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| R3  | **Trạng thái sự cố:** mọi API ghi trên sự cố `RESOLVED`/`CANCELLED` (trừ đọc) → `422 INVALID_INCIDENT_STATUS`. Tạo yêu cầu chi phí chỉ khi sự cố `REPORTED`/`PENDING` (UC-59 EXC-01).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| R4  | **Sự cố xe (IN1):** `vehicleId` phải là xe của **chặng hiện tại** (`IN_TRANSIT`: có `actual_departure_at`, chưa có `actual_arrival_at`; mục C8 ở đầu file) hoặc một chặng đã/đang gán cho Transport (`RoutePlanRouteVehicle`), nếu không `422 VEHICLE_NOT_IN_TRANSPORT`. **Sửa 27/10: IN1 không đổi `Vehicle.status`** (`effects.vehicleStatusChanged` luôn `false`, `vehicle.status` trong response giữ trạng thái hiện có, thường `IN_USE`). Xe chỉ sang `OUT_OF_SERVICE` ở CO5, khi LM `APPROVE` chi phí `REPLACEMENT_VEHICLE` của sự cố báo `vehicleOperable = false` **và** `replacementVehicleRequired = true` (cùng transaction, khóa dòng xe); từ chối, xe còn chạy được, hoặc chi phí loại khác thì xe giữ nguyên. Xe **không** tự trở lại `AVAILABLE` khi sự cố đóng; RC dùng API trạng thái xe của Flow 3 (VH, UC-46). `category = BOTH` → `severity` ép `CRITICAL` (E6). `incidentType = TEMPERATURE_CONTROL_FAILURE` luôn `URGENT` về thông báo. `description` ≥ 10 ký tự (UC-55 EXC-02).                                                                                                                                                                                                                                                                                                                       |
| R5  | **Sự cố ngựa (IN2, IN3):** mỗi `horses[].horseId` phải thuộc `BookingHorse` của Booking (`422 HORSE_NOT_IN_TRANSPORT`) và không trùng nhau trong cùng request. `conditionDescription` ≥ 10 ký tự. Ảnh **không bắt buộc**, ≤ 5 (screen §4; UC-56 bước 5 ghi bắt buộc: O-F5-19). Sinh hiệu: chặn ngoài khoảng O-F5-15 (`422 VITAL_SIGNS_OUT_OF_RANGE`); trong khoảng chặn nhưng ngoài ngưỡng bình thường BR-050 (thân nhiệt `37.5–38.5`, nhịp tim `28–44`, nhịp thở `8–16`) → vẫn lưu, trả `vitalWarnings[]`. `severity` nhận cả 4 mức (O-F5-18). `isolationRequired` (screen §4) chưa có cột: B-F5-04. `horseTransportable` tri-state: `true`, `false`, `null` (cần theo dõi thêm). Mỗi detail tạo một `HorseHealthLog` (O-F5-08). Thông báo sự cố ngựa luôn `URGENT` (BR-051, R7).                                                                                                                                                                                                                     |
| R6  | **Bất biến hồ sơ y tế (BR-051):** không có API xóa. IN5 không sửa sinh hiệu, `symptoms`, `conditionDescription`, `incidentType`, `firstAidProvided`, `veterinarianRequired` (O-F5-09): gửi các field này → `422 IMMUTABLE_MEDICAL_RECORD`. `outcomeNote`, `medicationGiven`, `veterinarianInstruction` **chỉ nối thêm**. `veterinarianContactedAt` chỉ đặt được khi đang `null`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| R7  | **Mức ưu tiên thông báo:** IN1 → `URGENT` nếu `severity ∈ {HIGH, CRITICAL}` hoặc `incidentType = TEMPERATURE_CONTROL_FAILURE` hoặc `category = BOTH`, ngược lại `HIGH`; IN2/IN3 → `URGENT`; CO1 → `HIGH`; RT2 → `URGENT`. `URGENT` đồng thời ghi `OutboxMessage` email cho LM (UC-57 ALT-03). Người nhận nội bộ theo bảng Thông báo.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| R8  | **Atomic:** mỗi API ghi lưu `IncidentReport` + detail + `HorseHealthLog` + `Vehicle.status` + `EmergencyCostRequest`/`CostApprovalDecision` + `Notification`/`AccountNotification`/`OutboxMessage` bằng **một** `SaveChanges`/transaction; lỗi thì rollback toàn bộ. Tệp ảnh lưu trước, lỗi ghi DB thì xóa tệp mồ côi (như Flow 4 R14). `FlushAsync` đẩy SignalR chỉ chạy sau commit.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| R9  | **Vị trí sự cố (O-F5-06):** `locationId` hoặc (`latitude` + `longitude`) bắt buộc một trong hai; thiếu cả hai → `400 VALIDATION_ERROR`. `locationId` không tồn tại/xóa mềm → `404 LOCATION_NOT_FOUND`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| R10 | **Yêu cầu chi phí (CO1):** người tạo `DRV`/`ESC` (được phân công) hoặc `RC` (được phân công). `requestedAmount` số nguyên VND `> 0`; `description`, `justification` ≥ 10 ký tự. Một sự cố nhiều yêu cầu (N-1) và **không** giới hạn số lần/loại (UC-59 ALT-01). Mọi yêu cầu vào `PENDING`, chờ LM (O-F5-14).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| R11 | **Quyết định chi phí (CO5):** chỉ `LM`. `APPROVE`: `approvedAmount` số nguyên `> 0` và `≤ requestedAmount` (mặc định = `requestedAmount` nếu không gửi); nhỏ hơn thì bắt buộc `decisionReason` ≥ 10 ký tự (UC-61 ALT-02). `REJECT`: `decisionReason` ≥ 10 ký tự, `approvedAmount = 0` (O-F5-12). Request đã `APPROVED`/`REJECTED`/`CANCELLED` hoặc đã có `CostApprovalDecision` → `409 EMERGENCY_COST_ALREADY_DECIDED` (kèm `decidedBy`, `decidedAt`). Sự cố đã `RESOLVED`/`CANCELLED` → `422 INVALID_INCIDENT_STATUS`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| R12 | **Hủy yêu cầu (CO4):** chỉ người đề xuất (⏳ B-F5-03: nhóm DRV/ESC/RC cùng Transport) và chỉ khi `PENDING`; `cancellationReason` ≥ 10 ký tự. Khác `PENDING` → `409 INVALID_EMERGENCY_COST_STATUS`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| R13 | **Đóng sự cố (IN9):** chỉ `LM` (screen §9, O-F5-10); DRV / ESC tự xử lý xong dùng IN11 (R19). Sự cố `REPORTED`/`PENDING`. Còn ≥ 1 yêu cầu `PENDING` → `422 UNRESOLVED_EMERGENCY_COSTS` (kèm `value.pendingRequests[]`). `resolutionSummary` ≥ **20** ký tự (O-F5-22); `emergencySettlementConfirmed` phải `true`. Transport `IN_TRANSIT` hoặc `COMPLETED`. Cùng transaction: `status = RESOLVED`, `emergency_settlement_required = false`, `resolution_summary`, `resolved_at = now()`. Sự cố không có yêu cầu chi phí vẫn đóng được (UC-60 ALT-01). Số tiền chốt cho Flow 6 là `Σ approved_amount` của request `APPROVED` (UC-60/61); Flow 5 **không** ghi `FinancialReport` (UC-66).                                                                                                                                                                                                                                                                                                                 |
| R14 | **Chuyển lộ trình khẩn cấp (UC-58):** **tuyệt đối không vẽ tuyến thủ công dọc đường**; mọi phương án là RoutePlan chuẩn hóa (`PRIMARY`/`BACKUP`/`RETURN`) của Flow 3. **Chỉ `LM` kích hoạt** (EC2/EC3); `RC`, `DRV` gọi kích hoạt → `403 FORBIDDEN` (UC-58 AC-003). Flow 5 không tạo, không kích hoạt RoutePlan; RT1 chỉ đọc, RT2 chỉ thông báo, RT3 chỉ ghi quyết định chờ. `RETURN`: hồ sơ `MAIN` không bao giờ về `DRAFT`, BE tạo `EXTRA` (BR-048, Flow 3 EC2).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| R15 | **`availableActions` (IN8) theo người gọi:** `ADD_HORSE_DETAIL` (IN3) — `ESC` được phân công, `category ∈ {HORSE_HEALTH, BOTH}`, sự cố hoạt động; `SUPPLEMENT_VEHICLE` (IN4) — `DRV`/`ESC` người báo, `RC`, `LM`, `category ∈ {VEHICLE, BOTH}`; `FOLLOW_UP_HORSE` (IN5) — `ESC` được phân công, `DRV` người báo, `RC`, `LM`, có horse detail; `REQUEST_COST` (CO1) — `DRV`/`ESC`/`RC` và `Transport = IN_TRANSIT`; `PROPOSE_REROUTE` (EC1) và `ESCALATE_REROUTE` (RT2) — `RC` và `Transport = IN_TRANSIT`; `HOLD_ROUTE` (RT3), `DECIDE_COST` (CO5, khi còn `PENDING`) — `LM`; `RESOLVE` (IN9) — `LM` và `canResolve`; `SELF_RESOLVE` (IN11) — `DRV`/`ESC` được phân công, sự cố `REPORTED`, không có chi phí `PENDING`/`APPROVED`, `Transport = IN_TRANSIT`; `RAISE_SEVERITY` (IN12) — `LM`, `RC`, `DRV`, `ESC` (được phân công), sự cố hoạt động, `severity` chưa là `CRITICAL`; `LOWER_SEVERITY` (IN12, sửa 27/10) — chỉ `LM`, sự cố hoạt động, `severity` chưa là `LOW`; `CANCEL_INCIDENT` (IN10) — `LM`, sự cố hoạt động; **và** `DRV`/`ESC` được phân công khi sự cố còn `REPORTED` và không có chi phí `PENDING`/`APPROVED`. Khác thì không có phần tử đó. `CUS` không nhận `availableActions`. |
| R16 | **Tạm dừng chờ (RT3):** chỉ `LM`; `Transport = IN_TRANSIT`; sự cố hoạt động; `holdMinutes` ∈ [15, 240]. Đã có hold `ACTIVE` → `409 HOLD_ALREADY_ACTIVE`. Hold **không** đổi trạng thái Transport (DB không có trạng thái tạm dừng, như Flow 3 mục 12). Hold hết hạn là sự kiện thông báo, không tự đổi dữ liệu; LM/RC quyết định bước tiếp (BACKUP hoặc RETURN).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| R19 | **Crew tự xử lý xong (IN11, O-F5-28).** (Đánh số tiếp R19 vì R18 là quy tắc nước của Flow 3.) Chỉ `DRV` / `ESC` được phân công Transport. Sự cố phải `REPORTED` (khác → `422 INVALID_INCIDENT_STATUS`, hướng dẫn nhờ LM đóng bằng IN9); không có yêu cầu chi phí nào `PENDING` hoặc `APPROVED` (→ `422 HAS_OPEN_EMERGENCY_COSTS`); `Transport` `IN_TRANSIT` (→ `409 INVALID_TRANSPORT_STATUS`); `resolutionSummary` ≥ 20 ký tự. Cùng transaction: `status = RESOLVED`, `resolved_at = now()`, `resolution_summary`, `emergency_settlement_required = false`, **`severity` giữ nguyên**. Không hoàn tác `Vehicle.status`, `HorseHealthLog`.                                                                                                                                                                                                                                                                                                                                                             |
| R20 | **Mức độ (IN12, O-F5-29, sửa 26/10).** Thứ tự `LOW < MEDIUM < HIGH < CRITICAL`. LM, RC, Driver, Escort được gán **nâng**; chỉ **LM được hạ** (người khác hạ → `403 SEVERITY_LOWER_MANAGER_ONLY`); bằng → `422 SEVERITY_UNCHANGED`. Chỉ khi sự cố `REPORTED` / `PENDING` (R3). `category = BOTH` đã `CRITICAL`. `reason` ≥ 10 ký tự, nối vào `description` cùng người và giờ. Hạ mức chỉ báo trong app cho nhân sự nội bộ (không email, không báo Customer vì không có gì để thu hồi); nâng lên `HIGH`/`CRITICAL` báo như R21. IN9, IN10, IN11 không đổi `severity`.  
| R21 | **Thông báo Customer theo mức độ (O-F5-30).** Khi `severity` của sự cố, **tại thời điểm xảy ra sự kiện**, là `HIGH` hoặc `CRITICAL`, mỗi sự kiện sau ghi **một** thông báo cho Customer chủ Booking của Transport (`Type = INCIDENT`, không email): tạo sự cố (IN1, IN2; `Priority = HIGH`); mỗi lần IN12 nâng lên `HIGH` hoặc `CRITICAL`, **kể cả `HIGH` → `CRITICAL`** (`HIGH`); sự cố `RESOLVED` qua IN9, IN11 hoặc `CANCELLED` qua IN10 (`NORMAL`). `LOW` / `MEDIUM`: không ghi gì. Mức chỉ tăng (R20) nên đã từ `HIGH` thì nhận đến hết sự cố; **không cần kiểm "đã báo chưa"**. Nội dung không chứa loại sự cố, ngựa, xe, chi phí, nhân sự, vị trí; thông báo nội bộ khác (chi phí, lộ trình, hold, IN4, IN5) không gửi Customer. Customer chỉ đọc qua IN8 bản rút gọn (R1, O-F5-16).                                                                                                                                                                                                            |
| R17 | **Hủy sự cố (IN10, screen §2, sửa 26/10):** `LM` (sự cố `REPORTED`/`PENDING`) **hoặc Driver/Escort được gán vào chuyến** (chỉ khi sự cố còn `REPORTED` và không có chi phí `PENDING`/`APPROVED`, nếu không `422 INVALID_INCIDENT_STATUS` hoặc `422 HAS_OPEN_EMERGENCY_COSTS`); `cancellationReason` ≥ 10 ký tự. LM: còn yêu cầu chi phí `APPROVED` → `422 HAS_APPROVED_EMERGENCY_COST`; các yêu cầu `PENDING` tự `CANCELLED`. Crew hủy thì báo LM, RC, TS trong app. Vì xe chỉ bị khóa khi LM duyệt chi phí `REPLACEMENT_VEHICLE`, một sự cố hủy được thì chưa từng khóa xe. Không hoàn tác `HorseHealthLog` đã ghi (bất biến, BR-051). Ghi `cancelled_at`, `cancellation_reason`; **không** đổi `emergency_settlement_required`.  

### 2.4. Ma trận quyền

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
| RT1 Ngữ cảnh chuyển lộ trình     | ✅          | ✅ (được phân công) | —        | —                            | —                            | —                                                                 |
| RT2 Leo thang (không khả thi)    | —           | ✅ (được phân công) | —        | —                            | —                            | —                                                                 |
| RT3 Tạm dừng chờ                 | ✅          | —                   | —        | —                            | —                            | —                                                                 |
| CO1 Đề xuất chi phí              | —           | ✅ (được phân công) | —        | ✅ (được phân công)          | ✅ (được phân công)          | —                                                                 |
| CO2, CO3 Xem yêu cầu chi phí     | ✅ (tất cả) | ✅ (được phân công) | ✅ (đọc) | ✅ (của mình\*)              | ✅ (của mình\*)              | —                                                                 |
| CO4 Hủy đề xuất                  | —           | ✅ (người đề xuất)  | —        | ✅ (người đề xuất)           | ✅ (người đề xuất)           | —                                                                 |
| CO5 Quyết định chi phí           | ✅          | —                   | —        | —                            | —                            | —                                                                 |

\* Tới khi B-F5-03 xong, "của mình" = request của sự cố mà họ đã báo hoặc được phân công.

---

## 3. Object dùng chung

Mọi `...Id` là `uuid` (string). Tái sử dụng: `EmployeeBrief` (Flow 3 mục 3.1; ở đây có thêm `phone`), `LocationBrief` (Flow 3 mục 3.2), `Segment` (Flow 3 mục 3.5), `RoutePlan` (Flow 3 mục 3.6).

### 3.1. `IncidentListItem` (IN7; trả về của IN1/IN2/IN9 ở dạng rút gọn)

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

### 3.2. `Incident` (chi tiết — IN8; trả về của IN1, IN2, IN3, IN4, IN5, IN9)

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
| `photos`                            | array                                                          | ⏳ B-F5-01: luôn `[]`. Dạng đích: `{ photoId, photoUrl, caption, horseHealthIncidentDetailId \| null, sortOrder }`                                                                  |
| `photoCount`                        | integer                                                        | ⏳ `0`                                                                                                                                                                              |
| `costRequests`                      | [`EmergencyCostRequest`](#35-emergencycostrequest)[]           |                                                                                                                                                                                     |
| `costSummary`                       | object                                                         | `{ requestedTotal, approvedTotal, pendingCount, currency }`                                                                                                                         |
| `routeChanges`                      | array                                                          | `[{ routePlanId, routePlanCode, routeType, status, updatedAt }]`                                                                                                                    |
| `hold`                              | object \| null                                                 | Suy ra từ `Notification` `IncidentHold` (O-F5-03, không có cột riêng). `{ status, startedAt, holdUntil, holdMinutes, monitorIntervalMinutes, reason, safeStopLocation, decidedBy }` |
| `canResolve`                        | boolean                                                        | R13                                                                                                                                                                                 |
| `availableActions`                  | string[]                                                       | R15                                                                                                                                                                                 |
| `serverTime`, `createdAt`           | string                                                         |                                                                                                                                                                                     |

### 3.3. `VehicleIncidentDetail`

| Field                                                                               | Type            | Mô tả                                                                                                  |
| ----------------------------------------------------------------------------------- | --------------- | ------------------------------------------------------------------------------------------------------ |
| `vehicleIncidentDetailId`                                                           | uuid            |                                                                                                        |
| `vehicle`                                                                           | object          | `{ vehicleId, vehicleCode, licensePlate, vehicleName, status }` (`status` = `vehicle_status` hiện tại; chỉ thành `OUT_OF_SERVICE` sau khi LM duyệt chi phí thay xe, xem R4) |
| `incidentType`                                                                      | string          | `vehicle_incident_type`                                                                                |
| `vehicleCondition`, `damageDescription`, `repairNote`                               | string \| null  | Có thể chứa các dòng ghép chữ của B-F5-04                                                              |
| `vehicleOperable`, `repairRequired`, `towingRequired`, `replacementVehicleRequired` | boolean         |                                                                                                        |
| `estimatedRepairCost`                                                               | integer \| null | VND                                                                                                    |
| `estimatedRepairHours`                                                              | number \| null  | Screen §3. ⏳ B-F5-04: tạm luôn `null` (giá trị nằm trong `repairNote`)                                |
| `driverSafetyStatus`, `cargoConditionNote`                                          | string \| null  | Screen §3. ⏳ B-F5-04: tạm luôn `null` (nằm trong `vehicleCondition`)                                  |
| `updatedAt`                                                                         | string          |                                                                                                        |

### 3.4. `HorseHealthIncidentDetail`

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
| `isolationRequired`                                         | boolean \| null | Screen §4. ⏳ B-F5-04: tạm luôn `null` (dòng "Cần cách ly: Có/Không" nằm cuối `conditionDescription`)                     |
| `veterinarianInstruction`, `medicationGiven`, `outcomeNote` | string \| null  | Văn bản nối thêm (R6)                                                                                                     |
| `horseTransportable`                                        | boolean \| null | `null` = cần theo dõi thêm                                                                                                |
| `vitalWarnings`                                             | string[]        | Chỉ trả ở IN2/IN3 (mã: `BODY_TEMPERATURE_OUTSIDE_NORMAL`, `HEART_RATE_OUTSIDE_NORMAL`, `RESPIRATORY_RATE_OUTSIDE_NORMAL`) |
| `updatedAt`                                                 | string          |                                                                                                                           |

### 3.5. `EmergencyCostRequest`

| Field                                   | Type                    | Mô tả                                                                                                                  |
| --------------------------------------- | ----------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `emergencyCostRequestId`, `requestCode` |                         | `ECR-YYYYMMDD-XXXX`                                                                                                    |
| `incident`                              | object                  | `{ incidentReportId, incidentCode, category, severity, status, transportId }`                                          |
| `category`                              | string                  | `emergency_cost_category`                                                                                              |
| `description`, `justification`          | string                  |                                                                                                                        |
| `requestedAmount`                       | integer                 | VND                                                                                                                    |
| `approvedAmount`                        | integer \| null         | `null` khi `PENDING`/`CANCELLED`; `0` khi `REJECTED` (O-F5-12)                                                         |
| `currency`                              | string                  | Luôn `VND`                                                                                                             |
| `status`                                | string                  | `emergency_cost_status`                                                                                                |
| `requestedAt`                           | string                  |                                                                                                                        |
| `requestedBy`                           | `EmployeeBrief` \| null | ⏳ B-F5-03: tạm luôn `null`                                                                                            |
| `decision`                              | object \| null          | `{ decision, approvedAmount, decisionReason, decidedBy (EmployeeBrief), decidedAt }`; `null` khi `PENDING`/`CANCELLED` |
| `cancelledAt`, `cancellationReason`     | string \| null          |                                                                                                                        |
| `availableActions`                      | string[]                | Chỉ ở CO3: `DECIDE` (LM, `PENDING`), `CANCEL` (người đề xuất, `PENDING`)                                               |
| `invoiceRequired`                       | boolean \| null         | Screen §7. ⏳ B-F5-04: tạm luôn `null` (dòng "Cần hóa đơn VAT" nằm cuối `description`)                                 |
| `createdAt`, `updatedAt`                | string                  | `updatedAt` dùng cho `lastUpdatedAt`                                                                                   |

---

## 4. Báo cáo sự cố (UC-55, UC-56)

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

### IN1. Báo cáo sự cố xe / giao thông

UC-55 Main Flow bước 2–7, ALT-01. FE đã có `transportId`, `currentSegment.vehicles` từ Flow 4 OT2/OT3 nên không gọi API riêng để điền sẵn (UC-55 bước 2: các trường chỉ đọc). Một transaction (R8): sinh `incidentCode`, tạo `IncidentReport` (`status = REPORTED`, `employee_id` = người gọi, `reported_at = now()`) + `VehicleIncidentDetail`, cập nhật `Vehicle.status` nếu R4, ghi `Notification` + email nếu `URGENT` (R7).

`POST /api/v1/incidents/vehicle` · `Content-Type: application/json`

| Field                                                            | Type     | Bắt buộc      | Mô tả                                                                                                                            |
| ---------------------------------------------------------------- | -------- | ------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| `transportId`                                                    | uuid     | Yes           | Phải `IN_TRANSIT` (R2)                                                                                                           |
| `category`                                                       | string   | No            | `VEHICLE` (mặc định) hoặc `BOTH` (xe ảnh hưởng tới ngựa, ALT-01); giá trị khác → `400`                                           |
| `vehicleId`                                                      | uuid     | Yes           | R4                                                                                                                               |
| `incidentType`                                                   | string   | Yes           | `vehicle_incident_type`                                                                                                          |
| `severity`                                                       | string   | Yes           | `incident_severity`; `BOTH` bị ép `CRITICAL` (E6). **`HIGH` / `CRITICAL` báo cả Customer** (R21): chọn theo danh mục của O-F5-31 |
| `vehicleOperable`                                                | boolean  | Yes           | `true` = xe còn tự chạy chậm được                                                                                                |
| `repairRequired`, `towingRequired`, `replacementVehicleRequired` | boolean  | No            | Mặc định `false`                                                                                                                 |
| `title`                                                          | string   | Yes           | ≤ 200 ký tự                                                                                                                      |
| `description`                                                    | string   | Yes           | ≥ 10 ký tự sau trim                                                                                                              |
| `immediateAction`                                                | string   | No            | Biện pháp an toàn đã làm                                                                                                         |
| `vehicleCondition`, `damageDescription`                          | string   | No            | ≤ 2000 ký tự                                                                                                                     |
| `estimatedRepairCost`                                            | integer  | No            | VND `≥ 0`                                                                                                                        |
| `estimatedRepairHours`                                           | number   | No            | Screen §3 (decimal 4,1), `0–999.9`. ⏳ B-F5-04: ghép vào `repairNote`                                                            |
| `driverSafetyStatus`                                             | string   | No            | Screen §3, ≤ 500 ký tự: tình trạng sức khỏe lái xe và phụ xe. ⏳ B-F5-04: ghép vào `vehicleCondition`                            |
| `cargoConditionNote`                                             | string   | No            | Screen §3, ≤ 500 ký tự: an toàn khoang chở ngựa. ⏳ B-F5-04: ghép vào `vehicleCondition`                                         |
| `emergencySettlementRequired`                                    | boolean  | No            | Mặc định `false` (cần giải ngân ngay)                                                                                            |
| `occurredAt`                                                     | string   | No            | Mặc định `now()`; không ở tương lai quá 5 phút; FE gửi thời điểm bấm gửi lần đầu để chống trùng (O-F5-11)                        |
| `locationId`                                                     | uuid     | Một trong hai | R9                                                                                                                               |
| `latitude`, `longitude`                                          | number   | Một trong hai | WGS84, 4 chữ số thập phân; O-F5-06. Screen §3 `location_snapshot` = GPS tự lấy                                                   |
| `locationDescription`                                            | string   | No            | ≤ 500 ký tự, cột mốc đường bộ / vị trí dừng xe (vào `address` nếu BE phải tạo `Location`)                                        |
| `country`                                                        | string   | No            | Chỉ dùng khi BE phải tạo `Location` (O-F5-06)                                                                                    |
| `photoFiles`                                                     | object[] | No            | Ảnh hiện trường: mảng `{ "publicId": "…" }` (upload presigned trước), **≤ 5 ảnh** (O-F5-19). ⏳ B-F5-01 chưa lưu                 |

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
      "phone": "+33 6 12 34 56 78"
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
          "phone": "+33 6 11 22 33 44"
        }
      ]
    }
  }
}
```

- `effects.canAddHorseDetails = true` khi `category = BOTH`: FE nhắc Driver phối hợp Escort; Escort nhận thông báo và mở IN3 (UC-55 ALT-01).
- `safety` luôn có (UC-55 bước 7); `emergencyContacts` giống IN6.
- Gửi lại cùng sự cố (O-F5-11) trả `200 OK` với bản cũ, `effects` đều `false`.

Lỗi riêng: `422 VEHICLE_NOT_IN_TRANSPORT` ("The vehicle is not assigned to this transport").

### IN2. Báo cáo sự cố sức khỏe ngựa khẩn cấp

UC-56 Main Flow bước 3–7, ALT-01. Một request tạo **một** `IncidentReport` (`category = HORSE_HEALTH`) và **một `HorseHealthIncidentDetail` cho mỗi ngựa** trong `horses[]` (quan hệ 1-N, ALT-01), cộng một `HorseHealthLog` mỗi ngựa (O-F5-08). Danh sách ngựa của chuyến lấy từ Flow 4 HH1.

`POST /api/v1/incidents/horse-health` · `Content-Type: application/json`

| Field                                                                       | Type     | Bắt buộc | Mô tả                                                                                                                                  |
| --------------------------------------------------------------------------- | -------- | -------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `transportId`                                                               | uuid     | Yes      | Phải `IN_TRANSIT`                                                                                                                      |
| `severity`                                                                  | string   | Yes      | `LOW`, `MEDIUM`, `HIGH`, `CRITICAL` (E5, O-F5-18). FE gợi ý `CRITICAL` khi sốt cao hoặc Colic cấp (screen §4)                          |
| `title`                                                                     | string   | No       | ≤ 200 ký tự. Screen §4 coi là bắt buộc nên FE luôn gửi. Bỏ trống thì BE sinh `[SỰ CỐ Y TẾ] Ngựa {tên} - {incidentType}` (UC-56 bước 6) |
| `immediateAction`                                                           | string   | No       | Bỏ trống thì lấy `firstAidProvided` của ngựa đầu tiên                                                                                  |
| `emergencySettlementRequired`                                               | boolean  | No       | Mặc định `false`                                                                                                                       |
| `occurredAt`                                                                | string   | No       | Như IN1 (O-F5-11)                                                                                                                      |
| `locationId` / `latitude` + `longitude` / `locationDescription` / `country` |          |          | Như IN1 (R9, O-F5-06)                                                                                                                  |
| `horses[i].horseId`                                                         | uuid     | Yes      | `i` = 0…n−1, tối thiểu 1 phần tử                                                                                                       |
| `horses[i].incidentType`                                                    | string   | Yes      | `horse_incident_type`                                                                                                                  |
| `horses[i].conditionDescription`                                            | string   | Yes      | ≥ 10 ký tự sau trim (hiện trạng, triệu chứng)                                                                                          |
| `horses[i].symptoms`                                                        | string   | No       | ≤ 2000 ký tự                                                                                                                           |
| `horses[i].bodyTemperatureCelsius`                                          | number   | No       | 1 chữ số thập phân, `35.0–43.0` (O-F5-15)                                                                                              |
| `horses[i].heartRateBpm`, `horses[i].respiratoryRateBpm`                    | integer  | No       | `10–200`, `2–100`                                                                                                                      |
| `horses[i].firstAidProvided`                                                | string   | No       | ≤ 2000 ký tự                                                                                                                           |
| `horses[i].veterinarianRequired`                                            | boolean  | No       | Mặc định `false` (screen §4 coi là bắt buộc nên FE luôn gửi)                                                                           |
| `horses[i].isolationRequired`                                               | boolean  | No       | Screen §4: cần cách ly sang khoang riêng. Mặc định `false`. ⏳ B-F5-04: ghép vào cuối `conditionDescription`                           |
| `horses[i].veterinarianContactedAt`, `horses[i].veterinarianInstruction`    | string   | No       | Chỉ khi đã gọi thú y từ xa                                                                                                             |
| `horses[i].medicationGiven`                                                 | string   | No       |                                                                                                                                        |
| `horses[i].horseTransportable`                                              | boolean  | No       | Bỏ trống = `null` (cần theo dõi thêm)                                                                                                  |
| `photoFiles`                                                                | object[] | No       | Ảnh vết thương / biểu hiện bất thường: mảng `{ "publicId": "…" }`, **≤ 5 ảnh**, không bắt buộc (O-F5-19). ⏳ B-F5-01 chưa lưu          |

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
          "phone": "+33 6 11 22 33 44"
        }
      ]
    }
  }
}
```

- `effects.firstAidGuide`: danh sách `incidentType` để FE hiển thị sổ tay sơ cứu tương ứng (nội dung tĩnh ở FE, UC-56 bước 7).
- `vitalWarnings` chỉ cảnh báo, không chặn (R5). Giá trị ngoài khoảng chặn → `422 VITAL_SIGNS_OUT_OF_RANGE` ("Body temperature is outside the biological range of a racehorse (35°C - 43°C). Please check the thermometer and enter the value again.", UC-56 EXC-01).
- Gửi lại cùng sự cố (O-F5-11) trả `200 OK` với bản cũ.

Lỗi riêng: `422 HORSE_NOT_IN_TRANSPORT`, `422 VITAL_SIGNS_OUT_OF_RANGE`, `400 TOO_MANY_IMAGES` ("At most 5 photos are accepted").

### IN3. Thêm chi tiết ngựa vào sự cố đã có

UC-55 ALT-01 bước 3 (Driver báo `BOTH`, Escort bổ sung) và UC-56 ALT-01 (thêm ngựa vào cùng báo cáo). Điều kiện: sự cố `REPORTED`/`PENDING`, `category ∈ {HORSE_HEALTH, BOTH}` (không thì `422 INCIDENT_CATEGORY_MISMATCH`). Escort được phân công vào Transport của sự cố (không cần là người báo). Driver không dùng IN3 (Driver báo sự cố ngựa bằng IN2 của chính mình). Mỗi ngựa chỉ có **một** detail trên một sự cố (ngựa đã có → `409 HORSE_DETAIL_ALREADY_EXISTS`, dùng IN5 để cập nhật).

`POST /api/v1/incidents/{incidentReportId}/horse-details` · `Content-Type: application/json`

Field: `horses[]` và `photoFiles` **giống IN2** (không có `transportId`, `severity`, `location*`). Ảnh không bắt buộc, ≤ 5. `lastUpdatedAt` không cần (chỉ thêm mới).

Cùng transaction: tạo các `HorseHealthIncidentDetail` + `HorseHealthLog` (O-F5-08); nếu `IncidentReport.severity` thấp hơn `horses`, **không** hạ/nâng `severity`; ghi `Notification` `HORSE_HEALTH` `URGENT` cho LM, RC (R7).

**`201 Created`** — `value` là `Incident` (mục 3.2) cộng `effects { healthLogsCreated, notifiedPriority, emailQueued }`.

Lỗi riêng: `409 HORSE_DETAIL_ALREADY_EXISTS` (`value.horseId`), `422 HORSE_NOT_IN_TRANSPORT`, `422 VITAL_SIGNS_OUT_OF_RANGE`, `400 TOO_MANY_IMAGES`.

### IN4. Bổ sung thông tin / ảnh sự cố xe

UC-55 ALT-02. Thợ sửa/xe cứu hộ tới hiện trường: Driver bổ sung biên lai, chi phí thực tế, ghi chú sửa chữa. `VehicleIncidentDetail` **không bất biến** (chỉ hồ sơ y tế bất biến, BR-051), nhưng mọi lần sửa đều đẩy `updatedAt` và thông báo `NORMAL` cho LM, RC.

`PATCH /api/v1/incidents/{incidentReportId}/vehicle-detail` · `Content-Type: application/json`

| Field                                                                               | Type            | Bắt buộc | Mô tả                                                                           |
| ----------------------------------------------------------------------------------- | --------------- | -------- | ------------------------------------------------------------------------------- |
| `lastUpdatedAt`                                                                     | string          | Yes      | `updatedAt` của sự cố                                                           |
| `repairNote`                                                                        | string          | No       | ≤ 2000 ký tự                                                                    |
| `estimatedRepairCost`                                                               | integer         | No       | VND `≥ 0` (cập nhật chi phí)                                                    |
| `vehicleOperable`, `repairRequired`, `towingRequired`, `replacementVehicleRequired` | boolean         | No       |                                                                                 |
| `vehicleCondition`, `damageDescription`                                             | string          | No       | ≤ 2000 ký tự                                                                    |
| `estimatedRepairHours`, `driverSafetyStatus`, `cargoConditionNote`                  | number / string | No       | Như IN1 (B-F5-04: nối thêm vào `repairNote` / `vehicleCondition`, không ghi đè) |
| `photoFiles`                                                                        | object[]        | No       | Ảnh bổ sung: mảng `{ "publicId": "…" }`, ≤ 5. ⏳ B-F5-01                        |

Gửi body rỗng (không có field nào ngoài `lastUpdatedAt` và `photoFiles`) → `400 VALIDATION_ERROR`. Đổi `vehicleOperable`/`replacementVehicleRequired` ở IN4 **không** đổi `Vehicle.status`: xe chỉ bị khóa ở CO5 khi LM duyệt chi phí `REPLACEMENT_VEHICLE` (R4, sửa 27/10), và xe đã `OUT_OF_SERVICE` không tự trở lại.

**`200 OK`** — `value` là `Incident` (mục 3.2).

Lỗi riêng: `422 INCIDENT_CATEGORY_MISMATCH` (sự cố không có `VehicleIncidentDetail`), `409 INCIDENT_MODIFIED`.

### IN5. Cập nhật kết quả khám thú y

UC-56 ALT-02. Bác sĩ thú y địa phương tới khám, Escort ghi chẩn đoán chính thức. **Chỉ nối thêm** (R6, O-F5-09).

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

### IN6. Số điện thoại khẩn cấp của chuyến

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
        "phone": "+33 6 11 22 33 44"
      },
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-030",
        "fullName": "Nguyen Thi Lan",
        "role": "FLEET_ROUTE_COORDINATOR",
        "phone": "+33 6 55 66 77 88"
      },
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-081",
        "fullName": "Tran Van Nam",
        "role": "DRIVER",
        "phone": "+33 6 12 34 56 78"
      },
      {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-090",
        "fullName": "Le Thi Mai",
        "role": "ESCORT",
        "phone": "+33 6 98 76 54 32"
      }
    ]
  }
}
```

`contacts`: mọi LM `is_active`; RC được phân công Transport Plan; Driver, Escort của chặng hiện tại (mục C8; O-F5-25: **không** gồm crew chặng kế khi đang bàn giao). `phone` nullable. Không phải trạng thái `IN_TRANSIT` vẫn gọi được (Transport `READY`/`IN_TRANSIT`/`COMPLETED`), nếu không `409 INVALID_TRANSPORT_STATUS`.

### IN12. Tăng mức độ nghiêm trọng

O-F5-29, R20. Crew (hoặc RC, LM) thấy tình hình xấu hơn thì nâng mức. **Từ 27/10 chỉ LM được hạ mức** (cùng endpoint, gửi mức thấp hơn); crew và RC hạ thì `403 SEVERITY_LOWER_MANAGER_ONLY`. Chi tiết, response khi hạ và thông báo: `incident-severity-cancel-vehicle-lock.md`.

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

**FE (sửa 27/10):** nút đổi mức độ hiện khi `availableActions` có `RAISE_SEVERITY` hoặc `LOWER_SEVERITY`. Người chỉ có `RAISE_SEVERITY` thấy dropdown các mức **cao hơn** hiện tại; LM (có `LOWER_SEVERITY`) thấy mọi mức khác mức hiện tại. Nếu vẫn gửi mức thấp hơn mà không phải LM thì bắt `403 SEVERITY_LOWER_MANAGER_ONLY`. Hiện gợi ý theo danh mục của O-F5-31 và cảnh báo: "Mức HIGH / CRITICAL sẽ báo cho khách hàng và quản lý".

---

## 5. Xem và tiếp nhận sự cố (UC-57)

UC-57 là **nhận cảnh báo thời gian thực** của LM/RC/TS (screen §5: Back Office có chuông + banner viền đỏ; Customer chỉ nhận thông báo đã làm sạch khi `HIGH` / `CRITICAL`, O-F5-30). Phần thông báo (danh sách, đếm chưa đọc, `AcknowledgeDelivered`, đánh dấu đã đọc, "Mark all as read", SignalR, Fallback Polling) **thuộc Flow 8**, xem mục D5. Flow 5 cung cấp:

- Dữ liệu `Notification` do các API ghi tự sinh (bảng Thông báo ở đầu file), `ActionUrl` mở đúng màn.
- Hai API đọc dưới đây: **IN7** (bảng điều hành sự cố, tab "Sự cố" của Notification Center, danh sách của Driver/Escort) và **IN8** (đích của `ActionUrl`, nguồn dữ liệu cho Emergency Modal).

**Phía FE (không phải API):** Emergency Modal toàn màn hình + âm thanh lặp lại khi `priority = URGENT` (autoplay bị chặn → hiện banner yêu cầu bật âm thanh, UC-57 EXC-02); Toast cam 15 giây khi `HIGH`; khi bấm **[Xử Lý Ngay]** FE gọi `PATCH /notifications/{id}/read` (Flow 8) rồi điều hướng tới `ActionUrl`, sau đó IN8 để lấy `incidentCode`, biển số, tên ngựa, `occurredAt`, vị trí cho Modal. Mất WebSocket → FE tự kết nối lại (2s, 4s, 8s…) và polling `unread-count` mỗi 15 giây.

| #   | API             | Method & Endpoint                   | Role                 |
| --- | --------------- | ----------------------------------- | -------------------- |
| IN7 | Danh sách sự cố | `GET /incidents`                    | LM, RC, TS, DRV, ESC |
| IN8 | Chi tiết sự cố  | `GET /incidents/{incidentReportId}` | LM, RC, TS, DRV, ESC |

### IN7. Danh sách sự cố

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

### IN8. Chi tiết sự cố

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
      "phone": "+33 6 12 34 56 78"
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
- Nếu `status` đang `REPORTED` thì giá trị giữ nguyên; IN8 **không** đổi trạng thái (O-F5-05).
- `DRV`/`ESC` không thuộc Transport và không phải người báo → `404 INCIDENT_NOT_FOUND`.

**Customer (O-F5-16):** `CUS` gọi IN8 **cho sự cố `HIGH` / `CRITICAL` của Transport thuộc Booking của mình** → `200`, **chỉ đọc**. Sự cố `LOW` / `MEDIUM`, hoặc Transport không thuộc Booking của mình → `404 INCIDENT_NOT_FOUND` (không lộ sự tồn tại). IN8 **không** đổi gì khi Customer gọi.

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

## 6. Chuyển lộ trình khẩn cấp (UC-58)

UC-58 dùng lại bộ API chuyển lộ trình của Flow 3 (mục 12). Bảng dưới liệt kê **bước nào dùng API nào**; Flow 5 thêm 3 API (RT1–RT3).

> **Chặng "đã đi" / "chưa đi" (RETURN, `superseded_at`):** theo `actual_departure_at`, xem mục C8 ở đầu file. Chặng đã tới điểm cuối nhưng biên bản chưa ký thì chưa có giờ đến nên vẫn tính là đã đi.
>
> **Phụ thuộc Flow 3 (mục A, B1–B5 ở đầu file):** EC2/EC3 chỉ kích hoạt được BACKUP/RETURN khi Flow 3 đã sửa kiểm tra xung đột lịch (B1–B5) và EC1/EC2 nhận `incidentReportId` (D1, D2). Chưa sửa thì UC-58 gặp `409 SCHEDULE_CONFLICT` giả. "Chặng hiện tại" trong RT1 theo quy tắc M9 của Flow 4 (mục C).

| Bước UC-58                                                      | API                                                                                           | Ghi chú                                                                             |
| --------------------------------------------------------------- | --------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| 1. RC xem sự cố + vị trí xe + chặng còn lại                     | IN8, **RT1**, Flow 4 GP1 (vị trí xe), OT4 (chặng)                                             |                                                                                     |
| 2–3. Chọn BACKUP, kiểm giờ lái (BR-033), trạm nghỉ 24h (BR-034) | **RT1** (`checks[]`)                                                                          | Kết quả kiểm từ Flow 3 (R5–R8 khi tạo BACKUP), RT1 chỉ trả lại, không tính theo GPS |
| 4. RC trình LM                                                  | Flow 3 **EC1** (+ `incidentReportId`, F5-X1)                                                  | Không đổi trạng thái RoutePlan (O-F5-04)                                            |
| 5–6. LM duyệt, kích hoạt                                        | Flow 3 **EC2** (BACKUP), cuối cùng `ACTIVE`; chặng primary chưa đi gán `superseded_at`        | LM tự duyệt không qua EC1: ALT-03                                                   |
| ALT-01.2 RC báo PRIMARY + BACKUP không khả thi                  | **RT2**                                                                                       |                                                                                     |
| ALT-01.5 LM quyết định tạm dừng chờ                             | **RT3**                                                                                       |                                                                                     |
| ALT-01.6 → ALT-02 LM quyết định quay đầu                        | Flow 3 **RP1** (RETURN) → **EC2** → **RP7** → **EC3** → **EC4**                               | O-F5-01: `EXTRA` phải `APPROVED` trước khi kích hoạt                                |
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

- `backupPlans`: mọi RoutePlan `BACKUP` chưa hủy của TransportPlan. `isAvailable = true` khi `status = CONFIRMED` (hoặc `ACTIVE` đang áp dụng), `false` kèm `unavailableReason` (`NOT_CONFIRMED`, `ALREADY_ACTIVE`, `SEGMENT_LOCKED`…). `etaDelayMinutes` = `plannedArrivalAt` mới − `plannedArrivalAt` của PRIMARY (có thể âm). `checks[]` là kết quả kiểm tra tĩnh của chính plan (BR-033 giờ lái liên tục ≤ 8h, nghỉ ≥ 45 phút; BR-034 trạm 24h khi hành trình > 24h), **không** tính theo vị trí GPS (O-F4-03).
- `returnPlan`: RoutePlan `RETURN` chưa hủy của TransportPlan (cùng shape `backupPlans[]` trừ `branch*`), `null` nếu chưa có. Dùng để FE biết đã tạo RETURN qua RP1 chưa và trạng thái EC2/RP7/EC3.
- `complianceDossiers`: để LM thấy `MAIN` giữ `APPROVED`, `EXTRA` (nếu có) ở trạng thái nào (BR-048, EXC-02). Thiếu hồ sơ `EXTRA` mà chọn RETURN thì FE hiển thị cảnh báo tái nhập qua biên giới (UC-58 EXC-02).
- `availableActions`: `REQUEST_BACKUP` (EC1; RC, có ≥ 1 backup khả dụng), `APPROVE_BACKUP` (EC2; LM), `ESCALATE_REROUTE` (RT2; RC), `HOLD_ROUTE` (RT3; LM), `CREATE_RETURN` (RP1; RC hoặc LM, chưa có RETURN), `ACTIVATE_RETURN` (EC3; LM, `EXTRA` `APPROVED`). Mỗi lần có một trong các việc trên thì tên xuất hiện đúng role.

### RT2. RC báo PRIMARY và BACKUP đều không khả thi

UC-58 ALT-01 bước 2–3. Chỉ gửi thông báo cho LM và chuyển quyền quyết định sang LM; **không** đổi RoutePlan. Cùng transaction: `REPORTED → PENDING` (O-F5-05), `Notification` `ROUTE` `URGENT` cho mọi LM `is_active`.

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

UC-58 ALT-01 bước 5. LM chỉ đạo xe vào bãi an toàn gần nhất, đặt thời gian chờ tối đa. Cùng transaction: `REPORTED → PENDING` (nếu cần), ghi hold (không thêm cột, O-F5-03: `Notification` `reference_type = 'IncidentHold'`, `expires_at = now + holdMinutes`), thông báo Driver + Escort của chặng hiện tại (kèm `monitorIntervalMinutes` để Escort đo sinh hiệu theo Flow 4 HL1) và RC. **Không** đổi Transport (R16). Khi hết giờ, job `HOLD_EXPIRED` gửi LM + RC `URGENT` (O-F5-17).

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

## 7. Chi phí khẩn cấp (UC-59, UC-61)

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

UC-59 Main Flow bước 2–6, ALT-01. FE mở form từ Chi tiết sự cố (IN8) hoặc màn Xử lý lộ trình (RT1). Một transaction: sinh `requestCode`, tạo `EmergencyCostRequest` (`status = PENDING`, `currency = 'VND'`, `requested_at = now()`), `REPORTED → PENDING` nếu người tạo là RC (O-F5-05), ghi `Notification` cho mọi LM (bảng Thông báo).

`POST /api/v1/incidents/{incidentReportId}/emergency-cost-requests` · `Content-Type: application/json`

| Field             | Type     | Bắt buộc | Mô tả                                                                                                                           |
| ----------------- | -------- | -------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `category`        | string   | Yes      | `emergency_cost_category`                                                                                                       |
| `requestedAmount` | integer  | Yes      | VND `> 0` (BR-058). Số thập phân/chữ → `400 VALIDATION_ERROR` ("Amount must be a whole number of VND")                          |
| `description`     | string   | Yes      | ≥ 10 ký tự: đơn vị cung cấp, nội dung việc                                                                                      |
| `justification`   | string   | Yes      | ≥ 10 ký tự: lý do bắt buộc chi ngay                                                                                             |
| `invoiceRequired` | boolean  | No       | Screen §7: cần hóa đơn VAT. Mặc định `false`. ⏳ B-F5-04: ghép dòng "Cần hóa đơn VAT: Có/Không" vào cuối `description`          |
| `photoFiles`      | object[] | No       | Screen §7: ảnh biên lai / báo giá: mảng `{ "publicId": "…" }` (upload presigned trước), ≤ 5, JPG/PNG ≤ 10MB. ⏳ B-F5-01 chưa lưu |

Không có `currency` trong request (E12). Người tạo gồm `DRV`, `ESC`, `RC` (O-F5-23).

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

Phạm vi theo role: `LM` thấy tất cả; `RC` request của Transport mình được phân công; `TS` đọc tất cả; `DRV`/`ESC` request của mình (⏳ B-F5-03: tạm = sự cố mình báo hoặc được phân công). `CUS` → `403`.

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

UC-61 Main Flow bước 4–7, ALT-01, ALT-02. Một transaction (R8): tạo `CostApprovalDecision` (`employee_id` = LM, `decided_at = now()`), cập nhật `EmergencyCostRequest` (`status`, `approved_amount`, `updated_at`), `REPORTED → PENDING` (O-F5-05), ghi `Notification` cho người đề xuất. Số `approvedAmount` là **số tiền chuẩn duy nhất** chuyển sang Flow 6 (UC-60/61); Flow 5 không có số thực chi.

`POST /api/v1/emergency-cost-requests/{emergencyCostRequestId}/decision` · `Content-Type: application/json`

**Khóa xe (sửa 27/10, request và response không đổi):** khi `decision = APPROVE` cho chi phí `category = REPLACEMENT_VEHICLE`, BE tra `VehicleIncidentDetail` của sự cố. Nếu sự cố báo `vehicleOperable = false` **và** `replacementVehicleRequired = true` thì xe đó sang `OUT_OF_SERVICE` (cùng transaction, khóa dòng xe); xe đã `OUT_OF_SERVICE` giữ nguyên. `REJECT`, xe còn chạy được, hoặc chi phí loại khác (`TOWING`, `VEHICLE_REPAIR`…) thì xe không đổi. Response không báo xe bị khóa; FE tải lại sự cố (IN8) hoặc xe (`GET /vehicles/{id}`) để thấy trạng thái mới. Chi tiết: `incident-severity-cancel-vehicle-lock.md` mục 6.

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

## 8. Đóng / hủy sự cố (UC-60)

| #    | API                               | Method & Endpoint                                 | Role     |
| ---- | --------------------------------- | ------------------------------------------------- | -------- |
| IN9  | Xác nhận quyết toán và đóng sự cố | `POST /incidents/{incidentReportId}/resolve`      | LM       |
| IN10 | Hủy sự cố báo nhầm                | `POST /incidents/{incidentReportId}/cancel`       | LM; DRV, ESC được gán (khi còn REPORTED, chưa có chi phí) |
| IN11 | Crew tự xử lý xong (không qua LM) | `POST /incidents/{incidentReportId}/self-resolve` | DRV, ESC |

### IN9. Đóng sự cố

UC-60 Main Flow bước 2–7, ALT-01; screen §9. FE hiển thị bảng đối soát từ IN8 (`costRequests[]`, `costSummary`), người dùng nhập `resolutionSummary`, tick xác nhận quyết toán, bấm **[Đóng Sự Cố & Hoàn Tất Quyết Toán]**. Quy tắc R13.

`POST /api/v1/incidents/{incidentReportId}/resolve` · `Content-Type: application/json`

| Field                          | Type    | Bắt buộc | Mô tả                                                                                                     |
| ------------------------------ | ------- | -------- | --------------------------------------------------------------------------------------------------------- |
| `lastUpdatedAt`                | string  | Yes      | `updatedAt` của sự cố                                                                                     |
| `resolutionSummary`            | string  | Yes      | **≥ 20** ký tự sau trim (screen §9, O-F5-22): kết quả can thiệp, khoản đã giải ngân theo `approvedAmount` |
| `emergencySettlementConfirmed` | boolean | Yes      | Phải `true`: LM xác nhận số tiền chốt cho Flow 6 là Σ `approved_amount`                                   |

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
| 400  | `VALIDATION_ERROR`           | `resolutionSummary` trống hoặc dưới 20 ký tự ("The incident resolution summary is required (at least 20 characters)", UC-60 EXC-02 ghi 10, screen §9 ghi 20: O-F5-22)                                                                                     |
| 403  | `FORBIDDEN`                  | Only the logistics manager can close this incident (screen §9, O-F5-10)                                                                                                                                                                                   |
| 400  | `SETTLEMENT_NOT_CONFIRMED`   | `emergencySettlementConfirmed` phải `true` (screen §9: checkbox xác nhận quyết toán)                                                                                                                                                                      |

### IN10. Hủy sự cố báo nhầm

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

Thông báo: `Notification` `NORMAL` cho người báo, RC được phân công, TS. Customer nhận thêm một thông báo chung chung nếu sự cố đang ở `HIGH` / `CRITICAL` (O-F5-30).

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

### IN11. Crew tự đánh dấu sự cố đã xử lý

O-F5-28, R19. Driver / Escort tự có biện pháp xử lý (ví dụ thay lốp xong, xe chạy lại bình thường) thì đóng luôn sự cố mà **không chờ LM**. Sự cố vẫn lưu `severity` ban đầu để Flow 6 thống kê. Có chi phí khẩn cấp thì **không** dùng API này, LM đóng bằng IN9.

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

## 9. Mapping UC → API

| UC    | API                                                                                                                    |
| ----- | ---------------------------------------------------------------------------------------------------------------------- |
| UC-55 | IN1 (+ IN6 hotline; Flow 4 OT2/OT3 điền sẵn chuyến/xe/chặng), IN4 (ALT-02), IN3 (ALT-01 `BOTH`), IN12 (tăng mức độ)    |
| UC-56 | IN2 (+ IN6; Flow 4 HH1 danh sách ngựa), IN3 (ALT-01 nhiều ngựa), IN5 (ALT-02)                                          |
| UC-57 | **Flow 8** (`GET /notifications`, `PATCH …/read`, `read-all`, SignalR) + IN7, IN8 (đích `ActionUrl`, Modal)            |
| UC-58 | IN8, **RT1**, **RT2**, **RT3** + Flow 3 EC1, EC2, EC3, EC4, RP1, RP7, OS1 (kích hoạt thực sự)                          |
| UC-59 | CO1, CO4 (ALT-02), CO2, CO3                                                                                            |
| UC-60 | IN9 (đóng sự cố); IN10 (hủy sự cố báo nhầm, theo screen); IN8 (bảng đối soát); IN11 (crew tự xử lý xong, không qua LM) |
| UC-61 | CO2, CO3, CO5                                                                                                          |

**Tổng endpoint:** 7 báo cáo/bổ sung/đổi mức sự cố (IN1–IN6, IN12) + 2 xem sự cố (IN7, IN8) + 3 đóng/hủy sự cố (IN9, IN10, IN11) + 3 chuyển lộ trình (RT1–RT3) + 5 chi phí (CO1–CO5) = **20 endpoint** (một số field ⏳ B-F5-01/02/03/04 tạm trả `null`/`[]`). Chưa tính các API Flow 3 (EC1–EC4, RP1, RP7) và Flow 8 (inbox) mà Flow 5 dựa vào, cùng các việc phải sửa ở Flow 3/4 ở đầu file. Mọi enum lấy từ DB V9; giá trị chưa có trong DB (ảnh sự cố, hold, người đề xuất chi phí, các field phụ của screen) đều đánh dấu ⏳.
