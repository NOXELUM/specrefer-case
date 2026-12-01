# Cập nhật FE theo contract mới 27/10/2026 (sửa/bổ sung Flow 1, 2, 3, 4, 5, 6)

> **Đây không phải flow mới.** File này chỉ liệt kê việc **sửa hoặc thêm** trên các màn đã làm ở Flow 1 đến Flow 6, sau khi BE đổi contract.
> **Nguồn contract mới:**
>
> - `api-contract/route-plan-change-vehicles.md` và `Backend.Everything/VEHICLE_REPLACEMENT_MID_TRIP_FLOW.md`: đổi xe trước khi khởi hành và giữa chuyến.
> - `api-contract/dossier-template-recommendation.md`: gợi ý template khi tạo CDos.
> - `api-contract/incident-severity-cancel-vehicle-lock.md`: hạ mức độ, hủy báo nhầm, khóa xe.
> - `api-contract/datetime-utc-convention.md`: mọi thời điểm là UTC có `Z`, hiển thị giờ UTC có nhãn, luật ngày theo ngày UTC (mục 10).
> - `Backend.Everything/BOOKING_CANCELLATION_CASCADE.md`: LM hủy booking đã duyệt.
> - Diff nhỏ ở `api-contract/flow1.md`, `flow2.md`, `flow4.md`, `flow5.md`, `flow6.md` (hạn ngày khởi hành, avatar ngựa, upload 10 MB, `dueDate` ngày giờ).
>
> **Khi tên field hay mã lỗi trong file này khác `api-contract/*.md`, FE bám contract mới nhất.**

---

## Mục lục

**Đọc trước**

- [1. Ai làm gì](#ai-lam-gi): bảng tóm tắt 3 người, số task, feature.
- [2. Tra cứu theo flow](#theo-flow): flow nào bị sửa, việc nằm ở task nào.
- [3. Điều cần biết trước khi code](#can-biet): các lệch và rủi ro ảnh hưởng nhiều task.

**Việc của từng người**

- [4. Khuyên (K-01 → K-08)](#khuyen): service và dialog đổi xe, enum xe của route-plan, hạ mức độ sự cố, hằng sự cố, avatar ngựa, ảnh sức khỏe ngựa.
  - [K-01](#k-01) Service đổi xe `PATCH /route-plans/{id}/vehicles` (làm trước D-01, D-02)
  - [K-02](#k-02) `VehicleStatus` của route-plan thiếu 3 giá trị
  - [K-03](#k-03) `ChangeVehiclesDialog` dùng chung (Dương gắn vào trang)
  - [K-04](#k-04) `RaiseSeverityButton` thành "Đổi mức độ" (LM hạ được)
  - [K-05](#k-05) Hằng `LOWER_SEVERITY` và kiểu `effects`
  - [K-06](#k-06) Gợi ý ở form báo sự cố xe
  - [K-07](#k-07) Avatar ngựa (Flow 1)
  - [K-08](#k-08) Ngưỡng nén ảnh sức khỏe ngựa 10 MB
- [5. Dương (D-01 → D-07)](#duong): nút đổi xe trên trang Route Plan, chi phí khẩn cấp, rà upload 10 MB toàn hệ thống.
  - [D-01](#d-01) Nút "Đổi xe" trước khi khởi hành
  - [D-02](#d-02) Đổi xe giữa chuyến trên trang Route Plan
  - [D-03](#d-03) Làm mới dữ liệu sau khi đổi xe
  - [D-04](#d-04) Nút "Đổi xe" ở màn sự cố cho RC
  - [D-05](#d-05) Duyệt chi phí thay xe (xe bị khóa lúc duyệt)
  - [D-06](#d-06) Rà toàn hệ thống giới hạn upload 10 MB
  - [D-07](#d-07) Badge `CANCELLED` của TransportPlan
- [6. Uyên (U-01 → U-12)](#uyen): màn sự cố, fleet, handover, template dossier, booking, invoice.
  - [U-01](#u-01) Gắn component thật vào trang chi tiết sự cố
  - [U-02](#u-02) Crew hủy sự cố báo nhầm
  - [U-03](#u-03) Huy hiệu "Đã duyệt, chờ đổi xe" cho RC
  - [U-04](#u-04) Thông báo mới của sự cố
  - [U-05](#u-05) Fleet: trạng thái `OUT_OF_SERVICE`
  - [U-06](#u-06) Handover: lỗi `VEHICLE_STILL_ON_ANOTHER_TRIP`
  - [U-07](#u-07) Template dossier: gợi ý theo booking (UC-18)
  - [U-08](#u-08) Tạo dossier D2: bỏ `manualRequirements`
  - [U-09](#u-09) Booking: hạn ngày khởi hành
  - [U-10](#u-10) Booking: LM hủy booking đã duyệt
  - [U-11](#u-11) Invoice: phần còn lại
  - [U-12](#u-12) Personnel: ẩn thao tác khi kế hoạch bị hủy

**Giao diện đề xuất và triển khai**

- [7. Giao diện đề xuất](#giao-dien): 8 khung ASCII (dialog đổi xe, đổi mức độ, hủy báo cáo, hạn ngày khởi hành, hủy booking, thẻ template, avatar ngựa).
- [8. Thứ tự triển khai](#thu-tu): 3 giai đoạn, việc nào làm trước.
- [9. Điểm còn mở](#diem-mo): chỗ cần BE hoặc BA chốt.
- [10. Quy ước ngày giờ UTC](#utc): chỗ hiển thị giờ hoặc so ngày sai so với quy ước UTC của BE, áp dụng mọi flow.
  - [10.1 Quy tắc cần nhớ](#utc-quy-tac): 5 quy tắc, đọc trước khi sửa.
  - [10.2 Ai làm gì](#utc-ai-lam-gi): số task và feature của từng người.
  - [10.3 Helper dùng chung](#utc-helper): hàm và component hiển thị giờ, làm trước (UTC-K1).
  - [10.4 Ba nhóm lỗi hay gặp](#utc-nhom-loi): nhận ra nhanh chỗ cần sửa.
  - [10.5 Khuyên](#utc-khuyen)
    - [UTC-K1](#utc-k1) Tạo helper `shared/utils/datetime.ts`
    - [UTC-K2](#utc-k2) Horse health
    - [UTC-K3](#utc-k3) Incident report: ô nhập giờ sự cố
    - [UTC-K4](#utc-k4) Clearance, authority, quarantine
    - [UTC-K5](#utc-k5) Ảnh bằng chứng: nhãn giờ và dấu đóng trên ảnh
    - [UTC-K6](#utc-k6) Transport audit
    - [UTC-K7](#utc-k7) Hóa đơn: phần thanh toán
    - [UTC-K8](#utc-k8) Horse, profile
  - [10.6 Dương](#utc-duong)
    - [UTC-D1](#utc-d1) Dossier
    - [UTC-D2](#utc-d2) Ongoing transport, location sharing
    - [UTC-D3](#utc-d3) Incident response
    - [UTC-D4](#utc-d4) Transport plan, route view
    - [UTC-D5](#utc-d5) Hóa đơn: phần xem
    - [UTC-D6](#utc-d6) Financial report
  - [10.7 Uyên](#utc-uyen)
    - [UTC-U1](#utc-u1) Fleet: "hôm nay" phải là ngày UTC
    - [UTC-U2](#utc-u2) Handover
    - [UTC-U3](#utc-u3) Live tracking
    - [UTC-U4](#utc-u4) Incident management, notification
    - [UTC-U5](#utc-u5) Booking, accounts
    - [UTC-U6](#utc-u6) Compliance catalog
    - [UTC-U7](#utc-u7) Hóa đơn: phần tạo, và Claim (feature của Uyên)
    - [UTC-U8](#utc-u8) Personnel
  - [10.8 Giao diện đề xuất](#utc-giao-dien)
  - [10.9 Thứ tự và cách kiểm](#utc-thu-tu)
  - [10.10 Đã đúng, không cần sửa](#utc-da-dung)

---

<a id="ai-lam-gi"></a>

## 1. Ai làm gì

| Người      | Task             | Feature (đã làm ở flow trước)                                                                                                                               | Trọng tâm đợt này                                                                                  |
| ---------- | ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| **Khuyên** | 8 (K-01 → K-08)  | `route-plan` (Flow 3), `incident-report` và `shared/incident` (Flow 5), `horse-health` (Flow 4), `horse`                                                    | Service và dialog đổi xe, enum xe route-plan, đổi mức độ sự cố, hằng sự cố, avatar ngựa, ảnh ngựa  |
| **Dương**  | 7 (D-01 → D-07)  | `route-view` và `transport-plan` (Flow 3), `incident-response` (Flow 5), `ongoing-transport` (Flow 4)                                                       | Nút đổi xe (trang Route Plan, màn sự cố), duyệt chi phí thay xe, **rà upload 10 MB cả hệ thống** |
| **Uyên**   | 12 (U-01 → U-12) | `incident-management` (Flow 5), `fleet`, `personnel` (Flow 3), `handover` (Flow 4), `compliance-catalog` (Flow 2), `booking`, `invoice-compose` (Flow 1, 6) | Màn sự cố, crew hủy sự cố, trạng thái xe, template dossier, hạn ngày khởi hành, LM hủy booking     |

Nguyên tắc chia: **Khuyên viết service và dialog đổi xe (`route-plan`), Dương chỉ gắn dialog vào trang Route Plan.** Enum và nhãn trạng thái xe thì mỗi người tự thêm ở feature của mình (Khuyên `route-plan`, Uyên `fleet`, Dương `route-view` và `incident-response`), không có file chung. Hằng sự cố (`shared/incident`) của Khuyên; hằng upload 10 MB nằm trong phần rà soát của Dương. Không import `services.ts` hay hook của feature khác. Bảng trên chưa tính các task UTC ở [mục 10](#utc) (Khuyên 8, Dương 6, Uyên 8); mục 10 chia theo cùng nguyên tắc: ai sở hữu feature thì sửa feature đó.

---

<a id="theo-flow"></a>

## 2. Tra cứu theo flow

| Flow                                   | Phần bị sửa/bổ sung                                                                                                | Task                                                                                                                                  |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------- |
| **Flow 1** (Booking, Horse, Profile)   | Hạn ngày khởi hành mới; LM hủy booking; avatar ngựa; upload 10 MB                                                  | [U-09](#u-09), [U-10](#u-10), [K-07](#k-07), [D-06](#d-06)                                                                            |
| **Flow 2** (Dossier)                   | Gợi ý template theo booking; D2 bỏ `manualRequirements`; proof 10 MB                                               | [U-07](#u-07), [U-08](#u-08), [D-06](#d-06)                                                                                           |
| **Flow 3** (Route, Fleet, Personnel)   | **Đổi xe** trước khi khởi hành và giữa chuyến; trạng thái xe `IN_USE`, `OUT_OF_SERVICE`; TransportPlan `CANCELLED` | [K-01](#k-01), [K-02](#k-02), [K-03](#k-03), [D-01](#d-01), [D-02](#d-02), [D-03](#d-03), [D-07](#d-07), [U-05](#u-05), [U-12](#u-12) |
| **Flow 4** (Ongoing, Handover, Health) | Lỗi `VEHICLE_STILL_ON_ANOTHER_TRIP` ở biên bản `PICKUP`; làm mới theo dõi chuyến sau khi đổi xe; ảnh 10 MB         | [U-06](#u-06), [D-03](#d-03), [K-08](#k-08), [D-06](#d-06)                                                                            |
| **Flow 5** (Sự cố)                     | Hạ mức độ; hủy báo nhầm; xe chỉ khóa khi LM duyệt chi phí; nút đổi xe cho RC                                       | [K-04](#k-04), [K-05](#k-05), [K-06](#k-06), [D-04](#d-04), [D-05](#d-05), [U-01](#u-01), [U-02](#u-02), [U-03](#u-03), [U-04](#u-04) |
| **Flow 6** (Hóa đơn)                   | `dueDate` ngày giờ (đã làm phần lớn); `isLocked`; không tạo hóa đơn khi chuyến bị hủy                              | [U-11](#u-11)                                                                                                                         |

---

<a id="can-biet"></a>

## 3. Điều cần biết trước khi code

| Mã   | Điều cần biết                                                                                                                                                                                             | FE xử lý                                                                    |
| ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| A-01 | Tài liệu BE gọi endpoint duyệt chi phí là "CO3". Trong `flow5.md`, **CO3 là GET chi tiết, CO5 mới là duyệt**.                                                                                             | File này dùng **CO5**.                                                      |
| A-02 | Mọi API ghi gửi `lastUpdatedAt`. Gặp `409` (`ROUTE_PLAN_MODIFIED`, `INCIDENT_MODIFIED`) thì hiện "dữ liệu đã đổi, tải lại", **không tự ghi đè**.                                                          | Giữ như các flow trước.                                                     |
| A-03 | Xử lý lỗi theo `errorCode`, không rẽ nhánh theo HTTP status. Mỗi feature có bảng lỗi riêng, thêm mã mới vào bảng đó.                                                                                      | Mỗi task ghi rõ file chứa bảng lỗi.                                         |

---

<a id="khuyen"></a>

## 4. Khuyên (K-01 → K-08)

<a id="k-01"></a>

### K-01 · Flow 3 · Service đổi xe của Route Plan

- **API:** `PATCH /api/v1/route-plans/{routePlanId}/vehicles`. Chỉ Route Coordinator (RC) gọi được.
- **File:** `features/route-plan/services.ts`, `types.ts`, `schemas.ts`, `constants.ts`, thêm hook mutation trong `route-plan/hooks`. Dương gọi qua dialog [K-03](#k-03), không import trực tiếp service này.
- **Cũ → Mới:** hiện **chưa có** hàm nào gọi API này. Thêm `changeRoutePlanVehicles`.
- **Request:**
  - Chung: `lastUpdatedAt`, `reason`, `segments[]` (mỗi chặng xuất hiện một lần), mỗi phần tử có `vehicleIds[]` (≥ 1, **thay toàn bộ** danh sách xe của chặng).
  - Trước khi khởi hành (`PRIMARY` + `CONFIRMED`): chặng chọn bằng `sequenceNo`; **không** gửi `incidentReportId` (gửi thì `400 VALIDATION_ERROR`).
  - Giữa chuyến (`ACTIVE`, Transport `IN_TRANSIT`): chặng chọn bằng `routePlanRouteId` (dùng `sequenceNo` thì `400`); **bắt buộc** `incidentReportId`.
  - Mỗi phần tử `segments` chỉ có **đúng một** trong `sequenceNo` hoặc `routePlanRouteId`.
- **Response `200`:** `routePlanId`, `status`, `releasedVehicleIds` (xe về `AVAILABLE`), `maintenanceVehicleIds` (xe sang `MAINTENANCE`), `appliedSegmentIds` (chặng khác **tự đổi theo**), `updatedAt`.
- **Mã lỗi cần thêm vào `ROUTE_PLAN_ERROR_MESSAGES` (`route-plan/constants.ts`):**
  `INCIDENT_REQUIRED`, `INCIDENT_NOT_FOUND`, `INVALID_INCIDENT_STATUS`, `VEHICLE_NOT_IN_INCIDENT`, `REPLACEMENT_COST_NOT_APPROVED`, `TRANSPORT_NOT_IN_TRANSIT`, `INVALID_ROUTE_PLAN_TYPE`, `SEGMENT_ALREADY_COMPLETED`, `SEGMENT_NOT_IN_ITINERARY`, `OUTSOURCED_SEGMENT`, `SEGMENT_TIMES_MISSING`, `AMBIGUOUS_REPLACEMENT`, `VEHICLE_UNAVAILABLE`, `VEHICLE_MODE_MISMATCH`, `VEHICLE_CAPACITY_EXCEEDED`, `VEHICLE_DOCUMENT_EXPIRED`, `VEHICLE_SCHEDULE_CONFLICT`, `ROUTE_PLAN_MODIFIED`, `VEHICLE_NOT_FOUND`.
- **Helper:** `canChangeVehiclesBeforeDeparture(plan)` = `PRIMARY` + `CONFIRMED`; `canChangeVehiclesMidTrip(plan)` = `ACTIVE`. Đặt cạnh `canEditRoutePlan` (hiện các helper đó chỉ đúng cho `DRAFT`).
- **Lý do:** `CONFIRMED` bị khóa nên `PUT /route-plans/{id}` không sửa được; xe hỏng giữa đường cần đổi cho chặng đang chạy và chặng sau.
- **Quy tắc tự đổi theo (FE chỉ cần hiểu, không tự tính):** BE luôn thay xe cũ bằng xe mới ở **mọi chặng chưa đến** của cùng kế hoạch vận chuyển còn giữ xe đó (kể cả BACKUP, RETURN `CONFIRMED`), trừ chặng đã liệt kê trong `segments`. Một chặng không hợp lệ thì **cả lần gọi thất bại**. Một xe bị thay bằng các xe khác nhau mà còn chặng chưa liệt kê thì `422 AMBIGUOUS_REPLACEMENT`.

<a id="k-02"></a>

### K-02 · Flow 3 · `VehicleStatus` của route-plan thiếu 3 giá trị

- **File:** `features/route-plan/types.ts:61-62` và `:114`, `:301`; các chỗ trong `route-plan` đang hiển thị nhãn trạng thái xe.
- **Cũ → Mới:** `VehicleStatus` ở route-plan là `AVAILABLE | ASSIGNED | MAINTENANCE | INACTIVE`. **Phải khớp enum của BE (DB V8), đủ 7 giá trị:** `AVAILABLE`, `ASSIGNED`, `IN_USE`, `MAINTENANCE`, `INACTIVE`, `SUSPENDED`, `OUT_OF_SERVICE`. Thêm 3 giá trị còn thiếu (`IN_USE`, `SUSPENDED`, `OUT_OF_SERVICE`).
- **Việc:** thêm 3 giá trị vào kiểu `VehicleStatus`, và thêm nhãn cho chúng ở chỗ `route-plan` đang hiển thị trạng thái xe (`IN_USE` = "In use", `OUT_OF_SERVICE` = "Out of service", `SUSPENDED` = "Suspended").
- **Chỉ làm trong `route-plan`.** Enum xe ở `fleet` do Uyên thêm ([U-05](#u-05)), ở `route-view` và `incident-response` do Dương thêm ([D-01](#d-01), [D-05](#d-05)). Mỗi người tự khai báo trong feature của mình, không tạo file dùng chung.
- **Lý do:** sau khi đổi xe giữa chuyến, xe mới có thể là `IN_USE`; xe hỏng sang `OUT_OF_SERVICE`. Kiểu cũ làm nhãn và zod lệch.
- **Làm ở giai đoạn 1** (xem [mục 8](#thu-tu)).

<a id="k-03"></a>

### K-03 · Flow 3/5 · `ChangeVehiclesDialog` dùng chung

- **API:** gọi [K-01](#k-01); lấy danh sách xe bằng `GET /api/v1/vehicles?availableFrom=yyyy-MM-dd&availableTo=yyyy-MM-dd&transportPlanId={uuid}` (có sẵn, `route-plan/services.ts:112` `getVehicles` và `api-adapters.ts:39` `loadAllVehicles`).
- **File:** tạo `features/route-plan/components/ChangeVehiclesDialog.tsx`, export từ `route-plan/index.ts`. Dương chỉ gắn dialog vào trang Route Plan ([D-01](#d-01), [D-02](#d-02)).
- **Props:** `mode` (`"before-departure"` | `"mid-trip"`), `routePlan` (id, `updatedAt`, `transportPlanId`), `segments` (các chặng đủ điều kiện), `incidentReportId?`, `onChanged`.
- **Logic:**
  - Mỗi chặng chọn một hoặc nhiều xe (checkbox, theo mẫu `route-view/components/emergency/ReturnResourceSelection.tsx`).
  - **Không** lọc `status === "AVAILABLE"` như `RoutePlanBuilder.tsx:292-307`: BE nhận `AVAILABLE`, `ASSIGNED`, `IN_USE` (xe `IN_USE` chỉ hiện nếu lịch chuyến của nó không giao ngày). Hiển thị nhãn trạng thái để người dùng biết.
  - Truyền `transportPlanId` để BE không tự loại chính các xe đang gán cho kế hoạch này.
  - Chế độ giữa chuyến: BE chặn xe `IN_USE` ở chuyến khác (`VEHICLE_UNAVAILABLE`) ở mọi chặng, kể cả chặng sau; xe `IN_USE` đi cùng Transport này thì được. FE chỉ hiển thị lỗi BE trả.
  - Thành công: panel kết quả "Xe được giải phóng", "Xe đưa vào bảo trì", "N chặng khác đã tự đổi theo" (từ `appliedSegmentIds`).
  - `409 ROUTE_PLAN_MODIFIED`: nút "Tải lại" rồi cho thử lại, không tự gửi lại.
- **UI:** xem [khung 1](#giao-dien).

<a id="k-04"></a>

### K-04 · Flow 5 · `RaiseSeverityButton` thành "Đổi mức độ" (LM hạ được)

- **API:** `POST /api/v1/incidents/{incidentReportId}/raise-severity` (IN12), body **không đổi**: `lastUpdatedAt`, `severity`, `reason` (10 đến 2000 ký tự sau trim).
- **File:** `features/incident-report/components/RaiseSeverityButton.tsx`, `services.ts:181-199`, `hooks/useIncidentMutations.ts:120-135`, `constants/incident.mock.ts`.
- **Cũ → Mới:**

|                      | Cũ                                                                   | Mới                                                 |
| -------------------- | -------------------------------------------------------------------- | --------------------------------------------------- |
| Mức liệt kê          | Chỉ mức cao hơn hiện tại (`:33-38`, `:62-65`)                        | Cao hơn (ai cũng có) và thấp hơn (chỉ LM)           |
| Điều kiện hiện nút   | `availableActions` có `RAISE_SEVERITY`                               | `RAISE_SEVERITY` hoặc `LOWER_SEVERITY`              |
| Chữ trên UI          | "Severity can only move upward" (`:105`), tiêu đề và nút chỉ "Raise" | Tiêu đề "Change severity"; nhãn nút theo chiều chọn |
| Lỗi hạ mức sai quyền | `422 SEVERITY_CANNOT_DECREASE`                                       | `403 SEVERITY_LOWER_MANAGER_ONLY` (mã cũ bị bỏ)     |
| Lỗi bằng mức         | `422 SEVERITY_UNCHANGED`                                             | Giữ nguyên                                          |

- **Response khi LM hạ:** `message` ghi "lowered from X to Y"; `effects.customerNotified` và `effects.emailQueued` luôn `false`; thông báo trong app chỉ gửi RC và TS. Khách **không** bị thu hồi thông báo đã gửi.
- **Bắt lỗi:** `SEVERITY_LOWER_MANAGER_ONLY` ("Chỉ quản lý mới được hạ mức độ"), `SEVERITY_UNCHANGED`, `INVALID_INCIDENT_STATUS`, `INCIDENT_MODIFIED`. Hiện nay lỗi chỉ hiển thị `mutation.error.message` (`:147`), thêm bảng mã lỗi.
- **Quy tắc danh sách mức (chốt):** LM (có `LOWER_SEVERITY`) thấy mọi mức khác mức hiện tại. Người khác chỉ thấy mức cao hơn. Nếu vì lý do nào đó vẫn gửi mức thấp hơn thì bắt `403 SEVERITY_LOWER_MANAGER_ONLY`, hiện "Chỉ quản lý mới được hạ mức độ".
- **Lý do sửa chữ cũ:** `flow5.md` (ghi chú FE ở IN12, R20 dòng cũ) còn ghi "dropdown chỉ liệt kê các mức cao hơn" và "không có API hạ mức". Hai câu này đã sai sau thay đổi 27/10, FE bỏ theo.
- **Lưu ý:** component này **chưa được gắn** vào trang thật (chỉ có trong `src/Test.tsx`). Uyên gắn ở [U-01](#u-01).
- **UI:** xem [khung 3](#giao-dien).

<a id="k-05"></a>

### K-05 · Flow 5 · Hằng `LOWER_SEVERITY` và kiểu `effects`

- **File:** `shared/constants/incident.ts` (`INCIDENT_ACTION` dòng ~65-78, `INCIDENT_ACTION_LABELS` ~141-154), `shared/types/incident.ts` (`IncidentEffects` ~373-378).
- **Việc:** thêm `LOWER_SEVERITY: "LOWER_SEVERITY"` vào `INCIDENT_ACTION` **và** nhãn tương ứng (map là `Record<IncidentAction, string>` nên thiếu nhãn sẽ lỗi typecheck). Thêm `emailQueued?: boolean`, `vehicleStatusChanged?: boolean` vào `IncidentEffects`.
- **`availableActions`:** giữ `string[]` ở schema của `incident-management` (`schemas.ts:206`) để giá trị lạ không làm hỏng parse.
- **Giá trị mới của `availableActions`:** `LOWER_SEVERITY` (chỉ LM, khi mức khác `LOW`); `CANCEL_INCIDENT` nay có thể đến cả crew (xem [U-02](#u-02)).
- **Làm ở giai đoạn 1.**

<a id="k-06"></a>

### K-06 · Flow 5 · Gợi ý ở form báo sự cố xe (IN1)

- **API:** `POST /api/v1/incidents/vehicle`. Request **không đổi**.
- **Response khác:** `value.effects.vehicleStatusChanged` luôn `false`; `vehicleDetail.vehicle.status` giữ trạng thái hiện có (thường `IN_USE`), **không còn** `OUT_OF_SERVICE` ngay lúc báo cáo.
- **File:** `features/incident-report/components/vehicle/VehicleIncidentFields.tsx:117-120`.
- **Việc:** thêm dòng chữ nhỏ dưới ô "Replacement vehicle required": "Xe vẫn được giữ cho đến khi quản lý duyệt chi phí thay xe." Trang thành công (`VehicleIncidentPage.tsx:169`) không đọc `effects`, không cần sửa; **không** thêm chữ "xe đã bị khóa".
- **Lý do:** khóa xe lúc báo cáo làm một báo cáo nhầm để lại xe kẹt `OUT_OF_SERVICE` sau khi hủy.
- **Sửa thêm ở form bổ sung thông tin xe (IN4):** `features/incident-report/components/VehicleDetailSection.tsx:204-207` cho sửa `vehicleOperable` và `replacementVehicleRequired` sau khi báo. Thêm dòng chữ nhỏ cạnh hai ô: "Đổi hai ô này không đổi trạng thái xe. Xe chỉ bị khóa khi quản lý duyệt chi phí thay xe." Lý do: `flow5.md` (R4 và ghi chú IN4) vẫn ghi cũ "xe `OUT_OF_SERVICE` ngay khi báo và không tự hoàn tác". Phần đó đã sai, đúng là như `incident-severity-cancel-vehicle-lock.md` mục 5 và 6.

<a id="k-07"></a>

### K-07 · Flow 1 · Avatar ngựa

- **API:**
  1. `POST /api/v1/uploads/signature`, body `{ entity: "avatar", contentType: "image/png" | "image/jpeg", sizeBytes }`, chỉ JPG/PNG, ≤ 10 MB. Trả `publicId` (dạng `avatars/{accountId}/...`) và tham số ký.
  2. FE upload thẳng lên Cloudinary.
  3. H2 `POST` (thêm) hoặc H3 `PUT` (sửa) gửi `avatar: { "publicId": "..." }`. H1 (danh sách) và H4 (chi tiết) trả `avatarUrl` (`null` nếu chưa có).
- **Cũ → Mới:** `features/horse` hiện **không có** avatar (`types.ts` không có `avatar`/`avatarUrl`). H3 **không gửi `avatar`** nghĩa là giữ ảnh cũ; gửi `avatar` mới thì thay ảnh. Hiện chưa có thao tác xóa ảnh.
- **File:**
  - `types.ts`: thêm `avatar?: { publicId: string }` vào `CreateHorseRequest`, `avatarUrl: string | null` vào `Horse`.
  - `pages/AddHorsePage.tsx` (form dùng chung cho thêm/sửa): ô chọn ảnh, preview, upload qua `presignedUpload.upload({ file, entity: "avatar" })` (`shared/utils/presigned`). **Mẫu:** `features/profile/pages/ProfileSettingsPage.tsx:228-241` và `profile/hooks/useProfile.ts:68-77`.
  - `components/HorseTable.tsx`: thêm cột ảnh nhỏ.
  - `pages/HorseDetailPage.tsx:6,110`: thay ảnh tĩnh `@/assets/image.png` bằng `avatarUrl`, fallback giữ ảnh cũ.
  - `utils/horse-api-error.ts:23`: 409 chỉ còn nghĩa "trùng microchip/passport với ngựa **chưa xóa**" (ngựa đã xóa mềm không còn chặn thêm lại).
- **Mã lỗi avatar:** `INVALID_PUBLIC_ID` (400), `INVALID_FILE_TYPE` (400), `INVALID_FILE` (400), `UPLOAD_NOT_FOUND` (404), `FILE_TOO_LARGE` (413).
- **Giới hạn dung lượng:** dùng hằng `UPLOAD_MAX_BYTES` của [D-06](#d-06).
- **UI:** xem [khung 8](#giao-dien).

<a id="k-08"></a>

### K-08 · Flow 4 · Ngưỡng nén ảnh sức khỏe ngựa

- **Không đổi API.** DB đổi `HorseHealthLog.photo_url` thành mảng `photo_urls` (tối đa 5), nhưng API vẫn trả `photos[]`, FE đã đọc `photos[].photoUrl` nên không sửa kiểu.
- **File:** `features/horse-health` (chỗ nén ảnh bằng `canvas.toBlob` ≤ 5 MB theo `flow4-frontend-task-assignment.md` SCR-F4-010) và `horse-health/constants.ts:16` `PHOTO_MAX_BYTES` (không ai dùng).
- **Việc:** đổi ngưỡng nén lên 10 MB bằng `UPLOAD_MAX_BYTES` của [D-06](#d-06); xóa `PHOTO_MAX_BYTES` hoặc thay bằng hằng chung. Cập nhật câu `INVALID_IMAGE` "Only JPG, JPEG, PNG images up to 10MB are accepted. Please try again."

---

<a id="duong"></a>

## 5. Dương (D-01 → D-07)

<a id="d-01"></a>

### D-01 · Flow 3 · Nút "Đổi xe" trên trang Route Plan (trước khi khởi hành)

- **API:** `PATCH /route-plans/{id}/vehicles` (K-01), chế độ `sequenceNo`, không có `incidentReportId`.
- **Điều kiện hiện nút:** vai trò RC, Route Plan `PRIMARY` + `CONFIRMED`. LM và TS không thấy.
- **File:** trang `features/route-view/pages/RoutePlanDetailPage.tsx` (`/admin/route-plans/:routePlanId`); gắn nút vào `components/RouteManagementActions.tsx` (cạnh nút hủy, dùng `getWorkspaceRole`) và/hoặc `segmentActions` của `RouteSegmentList.tsx:149` (mẫu `RouteSegmentOutsourceAction`). Dialog là [K-03](#k-03) (Khuyên viết, export từ `route-plan`), Dương chỉ gắn vào đây.
- **Schema:** `route-view/schemas.ts:47-94`, `vehicles` của chặng hiện không có `status`; thêm `status` với **đủ 7 giá trị enum của BE** (`AVAILABLE`, `ASSIGNED`, `IN_USE`, `MAINTENANCE`, `INACTIVE`, `SUSPENDED`, `OUT_OF_SERVICE`) và nhãn trong `route-view` để hiển thị trạng thái xe hiện tại.
- **Bảng lỗi:** thêm mã còn thiếu vào `getEmergencyError` (`VEHICLE_DOCUMENT_EXPIRED`, `SEGMENT_TIMES_MISSING`, `AMBIGUOUS_REPLACEMENT`…); các mã khác ở [K-01](#k-01) nằm trong `route-plan/constants.ts` của Khuyên, Dương chỉ thêm vào map của `route-view`.
- **Lý do/tình huống:** xe X được gán sẵn cho chuyến B, nhưng chuyến A trễ nên xe X chưa về; biên bản `PICKUP` của B bị chặn bằng `422 VEHICLE_STILL_ON_ANOTHER_TRIP` (xem [U-06](#u-06)). RC đổi B sang xe Y rồi hoàn tất `PICKUP` lại.

<a id="d-02"></a>

### D-02 · Flow 3/5 · Đổi xe giữa chuyến trên trang Route Plan

- **API:** `PATCH /route-plans/{id}/vehicles`, chế độ `routePlanRouteId` + `incidentReportId`.
- **Điều kiện:** RC, Route Plan `ACTIVE`, Transport `IN_TRANSIT`, và sự cố xe còn mở (`REPORTED`/`PENDING`) có chi phí `REPLACEMENT_VEHICLE` đã `APPROVED`. Gate theo kiểu `route-view/emergency-policy.ts`.
- **Cách vào:** trang nhận query `?changeVehicle={incidentReportId}` (do [D-04](#d-04) điều hướng tới) rồi mở dialog K-03 ở chế độ `mid-trip`.
- **Danh sách chặng trong dialog:**

| Chặng                                                                             | Hiện trong dialog?                    |
| --------------------------------------------------------------------------------- | ------------------------------------- |
| Đang chạy                                                                         | Có                                    |
| Chưa khởi hành của Route Plan `ACTIVE` (PRIMARY, BACKUP/RETURN đã kích hoạt)      | Có                                    |
| Chặng của BACKUP/RETURN `CONFIRMED` chưa kích hoạt                                | Có (đổi trong **cùng một lần gọi**)   |
| Đã đến, đã bị thay thế (`supersededAt`), nằm trước điểm rẽ của BACKUP, thuê ngoài | **Không** (hiện mờ kèm lý do hoặc ẩn) |

- **Sau khi thành công:** hiển thị `appliedSegmentIds` ("N chặng khác đã tự đổi theo"). BACKUP/RETURN tự đổi theo nên **RC không phải quay lại sửa BACKUP**; muốn BACKUP dùng xe khác thì liệt kê chặng đó với xe riêng.
- **Lưu ý:** một sự cố chỉ báo **một xe**. Muốn đổi thêm xe khác phải có sự cố riêng. Chi phí đã duyệt dùng được cho nhiều lần đổi của cùng sự cố.

<a id="d-03"></a>

### D-03 · Flow 3/4/5 · Làm mới dữ liệu sau khi đổi xe

- **File:** `features/route-view/hooks/useEmergencyRoute.ts:147-257` (`refreshEmergencyQueries`). Hiện chỉ nhánh `"activation"` mới invalidate xe (`vehicleKeys.lists()` và chi tiết xe).
- **Việc:** thêm nhánh `"change-vehicles"` (hoặc dùng lại nhánh `management`) và bổ sung các khóa sau khi `PATCH` thành công:
  - Route plan: chi tiết (`routeViewKeys.detail`), danh sách theo `transportPlanId`.
  - Theo dõi chuyến (Flow 4): `ongoing-transports` (overview, segments) qua `refreshTransportProgress(client, transportId)`, **và** `["transport-tracking", "snapshot" | "segments" | "overview", transportId]` của `live-tracking` (hàm trên **không** bao phủ khóa này). Invalidate bằng tiền tố khóa, không import từ feature `live-tracking`.
  - Xe: `vehicleKeys.lists()` và chi tiết của `releasedVehicleIds`, `maintenanceVehicleIds` và xe mới.
  - Sự cố: chi tiết sự cố khi có `incidentReportId`.
- **Lý do:** xe đổi trạng thái (`AVAILABLE`/`ASSIGNED`/`IN_USE`/`MAINTENANCE`) và danh sách xe của chặng đổi ở nhiều màn.

<a id="d-04"></a>

### D-04 · Flow 5 · Nút "Đổi xe" ở màn sự cố cho RC

- **File:** `features/incident-response/components/IncidentResponseActions.tsx` (đã có cờ `coordinator` và helper `has(action)`; chỉ hiện khi sự cố `REPORTED`/`PENDING` và Transport `IN_TRANSIT`).
- **Điều kiện hiện nút:** RC + sự cố xe còn mở + **có chi phí `REPLACEMENT_VEHICLE` ở trạng thái `APPROVED`** (đọc từ danh sách chi phí trong IN8, không suy từ role).
- **Hành vi:** bấm nút điều hướng tới trang Route Plan `ACTIVE` của chuyến kèm `?changeVehicle={incidentReportId}` ([D-02](#d-02)). Tìm id Route Plan `ACTIVE` bằng service danh sách của `route-view` theo `transportPlanId`; sự cố chỉ có `routeChanges[]` (không có id plan `ACTIVE`).
- **Chưa duyệt thì sao:** nếu chưa có chi phí `APPROVED` thì **ẩn nút** và hiện dòng giải thích "Chờ quản lý duyệt chi phí thay xe"; nếu cố gọi, BE trả `422 REPLACEMENT_COST_NOT_APPROVED`.
- **Lưu ý:** `IncidentResponseActions` thật chưa được gắn vào trang ([U-01](#u-01)).

<a id="d-05"></a>

### D-05 · Flow 5 · Duyệt chi phí thay xe: xe bị khóa lúc duyệt

- **API:** `POST /api/v1/emergency-cost-requests/{emergencyCostRequestId}/decision` (**CO5** trong `flow5.md`). Request và response **không đổi**: `lastUpdatedAt`, `decision: "APPROVE" | "REJECT"`, `approvedAmount`, `decisionReason`.
- **Cũ → Mới:**

|                                                                                      | Cũ                                  | Mới                                                                                                                                |
| ------------------------------------------------------------------------------------ | ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Xe `OUT_OF_SERVICE`                                                                  | Ngay lúc tài xế **báo** sự cố (IN1) | Khi LM **duyệt** chi phí `REPLACEMENT_VEHICLE`, nếu sự cố báo `vehicleOperable = false` **và** `replacementVehicleRequired = true` |
| Từ chối, hoặc xe còn chạy được, hoặc chi phí loại khác (`TOWING`, `VEHICLE_REPAIR`…) | n/a                                 | Xe giữ nguyên                                                                                                                      |

- **File:** `features/incident-response/components/EmergencyCostActionDialogs.tsx:222-383` (`DecisionCostDialog`), `EmergencyCostDetailSections.tsx:163-175`, `mocks/repository.ts:559`.
- **Việc:**
  1. `DecisionCostDialog`: khi `category = REPLACEMENT_VEHICLE` và sự cố có `vehicleOperable = false` + `replacementVehicleRequired = true`, hiện cảnh báo "Phê duyệt sẽ khóa xe {vehicleCode} (Out of service)".
  2. Sau khi duyệt thành công, response **không** nói xe đã khóa; `onChanged` phải làm mới sự cố và danh sách xe.
  3. `EmergencyCostDetailSections.tsx` hiện in chuỗi trạng thái xe thô (`incident.vehicle?.status`); thêm bảng nhãn đủ 7 trạng thái xe ngay trong `incident-response` (không import từ feature khác).
  4. Mock `mocks/repository.ts:559` đang gán cứng `OUT_OF_SERVICE`; chỉ đúng **sau khi duyệt**, đổi lại cho khớp. Lý do: ví dụ response IN1/IN8/CO3 trong `flow5.md` (quanh dòng 1353, 1381, 1866, 2508) vẫn ghi `vehicle.status: "OUT_OF_SERVICE"` và `vehicleStatusChanged: true` ngay lúc báo sự cố. Các ví dụ đó cũ, đúng là xe vẫn `IN_USE` và `vehicleStatusChanged = false` cho tới khi LM duyệt. Đừng copy từ đó vào mock.
- **Thông báo:** BE chỉ gửi cho người đề xuất chi phí, **không** gửi RC ([U-03](#u-03)).

<a id="d-06"></a>

### D-06 · Mọi flow · Rà TOÀN HỆ THỐNG giới hạn upload 10 MB

- **Thay đổi BE:** mọi upload nay có chung giới hạn **≤ 10 MB** (trước đây avatar 2 MB, ảnh proof/sự cố/sức khỏe 5 MB): avatar, proof/quyết định của authority, ảnh proof, giấy tờ, ảnh sự cố và sức khỏe, signed upload. **Riêng chữ ký bàn giao vẫn ≤ 200 KB.**
- **Việc 1:** tạo `shared/constants/upload.ts` với `UPLOAD_MAX_BYTES = 10 * 1024 * 1024` và `UPLOAD_MAX_MB = 10`; báo Khuyên và Uyên dùng.
- **Việc 2:** thay mọi chỗ (danh sách đã quét ngày 27/10):

| File                                                                                                                                                      | Hiện tại                                                                                         | Làm gì                                                                                                                        |
| --------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------- |
| `shared/components/PhotoCaptureSection.tsx:32`                                                                                                            | `DEFAULT_MAX_SIZE` 5 MB; chữ "Image must be 5 MB or smaller." ở `:154`, `:203`                   | Dùng hằng chung, sửa cả hai thông báo. Ảnh sự cố, quarantine (BCP), clearance (hải quan), horse-health đều dùng mặc định này  |
| `features/clearance/pages/CustomsClearanceProofPage.tsx:111`, `features/quarantine/pages/BcpQuarantineProofPage.tsx:135`                                  | Chữ trong map `FILE_TOO_LARGE` ghi 5 MB                                                          | Sửa chữ thành 10 MB                                                                                                           |
| `features/incident-response/components/EmergencyCostForm.tsx:49,302,321`, `EmergencyCostEvidence.tsx:83,88`, `services.ts:556`, `mocks/repository.ts:467` | 5 MB                                                                                             | Dùng hằng chung, sửa hint và thông báo                                                                                        |
| `features/horse-health/constants.ts:16`                                                                                                                   | `PHOTO_MAX_BYTES` 5 MB, không ai dùng                                                            | Xóa hoặc thay bằng hằng chung (cùng [K-08](#k-08))                                                                            |
| `features/profile/pages/ProfileSettingsPage.tsx:313-316`                                                                                                  | Không kiểm dung lượng ở FE                                                                       | Thêm kiểm JPG/PNG ≤ 10 MB trước khi upload; thông báo "Avatar image must be in JPG or PNG format and less than 10MB in size." |
| `shared/components/FileUploader.tsx` và `file-uploader/useFileUploader.ts`                                                                                | `maxSize` không có giá trị mặc định                                                              | Đặt mặc định 10 MB                                                                                                            |
| `shared/constants/viewer.ts:6-7`                                                                                                                          | `MAX_IMAGE_FILE_SIZE` 5 MB, `MAX_PDF_FILE_SIZE` 1 MB (giới hạn **xem trước**, không phải upload) | Kiểm xem có chặn nhầm file 10 MB đã upload không; nếu có thì nâng giới hạn hoặc cho tải về                                    |
| `features/authority/components/RecordAuthoritySubmissionDialog.tsx:32`, `UpdateAuthorityReviewDialog.tsx:50`, `features/dossier/constants.ts:10`          | Đã 10 MB                                                                                         | Chuyển sang dùng hằng chung                                                                                                   |
| `features/handover/constants.ts:46`                                                                                                                       | Chữ ký 200 KB                                                                                    | **Giữ nguyên**                                                                                                                |

- **Việc 3:** sau khi sửa, chạy `grep -rniE "5 ?MB|2 ?MB|5 \* 1024|2 \* 1024|1024 \* 1024" src` để chắc không sót (kể cả test, mock, `Test.tsx`, chữ trong zod message và hint trong form).
- **Lưu ý:** ảnh sự cố/chi phí vẫn **chưa được BE lưu** (B-F5-01); FE vẫn upload và gửi `photoFiles` như contract.

<a id="d-07"></a>

### D-07 · Flow 3 · Badge `CANCELLED` của TransportPlan

- **Thay đổi BE:** khi LM hủy booking đã duyệt, TransportPlan chuyển `CANCELLED` (**trước đây chưa từng có trong dữ liệu thật**), RoutePlan chưa kết thúc cũng `CANCELLED`.
- **File:** `features/transport-plan/components/TransportPlanStatusBadge.tsx` (chỉ `IN_PROGRESS`, `COMPLETED` đi qua `ApprovedBookingBadge`; mọi trạng thái khác qua `BookingStatusBadge` kiểu manager nên `CANCELLED` ra nhãn "Cancelled by customer" sai).
- **Việc:** cho `CANCELLED` dùng tone đỏ của `ApprovedBookingBadge` (đã có), nhãn "Cancelled". Bộ lọc trạng thái trong danh sách (`constants.ts:121-127`) đã lấy từ enum nên đã có.
- **Rà:** các hành động trên kế hoạch `CANCELLED` (sửa kế hoạch `transport-plan.form.ts:109`, gán nhân sự, tạo hóa đơn) phải ẩn hoặc vô hiệu; sau khi hủy, không cho thao tác tiếp.
- **Cùng nhóm:** `route-plan` đã xử lý `CANCELLED` (badge đỏ, `canEdit` chỉ `DRAFT`), `handover` đã có nhánh `CANCELLED`, dossier `CLOSED` đã có nhãn. Chỉ TransportPlan là sai.

---

<a id="uyen"></a>

## 6. Uyên (U-01 → U-12)

<a id="u-01"></a>

### U-01 · Flow 5 · Gắn component thật vào trang chi tiết sự cố

- **File:** `features/incident-management/components/slots.tsx` (`IncidentResponseActions` ~`:169` đang `return null`; `EmergencyCostSection` ~`:107-166` là bảng chỉ đọc), `pages/IncidentDetailPage.tsx:94-114,157`.
- **Hiện trạng (theo thiết kế Flow 5, không phải lỗi):** trang chi tiết sự cố là của Uyên, các khối bên trong là của người khác. Uyên đã để sẵn "chỗ cắm" trong `slots.tsx`, mỗi chỗ là một bản tạm đọc dữ liệu từ IN8 (ví dụ `IncidentResponseActions` đang `return null`, `EmergencyCostSection` là bảng chỉ đọc). Chính chú thích đầu file ghi: khi component của Khuyên và Dương lên `dev` thì chỉ cần đổi `export` trong file này. Component thật của Dương đã có trong `incident-response/index.ts`, nhưng chưa ai nối vào đây.
- **Hệ quả cho đợt này:** khi chưa nối, trang sự cố **không hiện** nút "Đổi xe" ([D-04](#d-04)), hộp duyệt chi phí thay xe ([D-05](#d-05)) và nút "Đổi mức độ" ([K-04](#k-04)). Nên các task đó chỉ test được trọn vẹn sau khi U-01 xong.
- **Việc:** đổi các export trong `slots.tsx` sang component thật của `incident-response` (`IncidentResponseActions`, `EmergencyCostSection`); gắn `RaiseSeverityButton` của Khuyên. Sửa `hasButtons` (`IncidentDetailPage.tsx:116`, hiện là `canResolve || canCancel`) để người chỉ có nút đổi mức độ hoặc nút của Dương không bị ẩn cả khối nút. Làm ở **giai đoạn 3**.

<a id="u-02"></a>

### U-02 · Flow 5 · Crew hủy sự cố báo nhầm

- **API:** `POST /api/v1/incidents/{incidentReportId}/cancel` (IN10), body **không đổi**: `lastUpdatedAt`, `cancellationReason` (10 đến 2000 ký tự).
- **Cũ → Mới:**

| Người gọi                   | Cũ                                                                                  | Mới                                                                                                                                              |
| --------------------------- | ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| LM                          | `REPORTED`/`PENDING`, không có chi phí `APPROVED`; chi phí `PENDING` tự `CANCELLED` | Giữ nguyên                                                                                                                                       |
| Tài xế/hộ tống **được gán** | Không hủy được; chỉ `self-resolve` (sự cố ghi là "đã giải quyết")                   | Hủy được khi sự cố còn **`REPORTED`** và **không có** chi phí `PENDING`/`APPROVED`; sự cố ghi `CANCELLED`, **không tính vào số liệu sự cố thật** |
| RC                          | `403`                                                                               | `403 FORBIDDEN` (không đổi)                                                                                                                      |

- **File:** `features/incident-management/pages/IncidentDetailPage.tsx:97` (`canCancel = can(CANCEL_INCIDENT)`, đã chỉ phụ thuộc `availableActions`), `components/CancelIncidentDialog.tsx:32,75-78`, `errors.ts`, `constants.ts:38-47`, `mock.ts`.
- **Việc:**
  1. Nút "Hủy báo cáo" cho crew: trang crew `/crew/incidents/:id` đã tồn tại (`routes.tsx:32-39`) và có `CrewActionBar`; nút tự hiện khi BE gửi `CANCEL_INCIDENT`. Không suy từ role.
  2. `CancelIncidentDialog`: câu mô tả "Pending cost requests will be cancelled automatically" chỉ đúng cho LM; theo `audience`, crew thấy "Báo cáo sẽ được ghi là đã hủy, không tính vào số liệu sự cố".
  3. Bảng lỗi `INCIDENT_ERROR_MESSAGES`: thêm `FORBIDDEN`; chữ riêng cho crew ở `INVALID_INCIDENT_STATUS` ("Sự cố đã được tiếp nhận hoặc đã đóng. Hãy nhờ quản lý hủy"); `HAS_OPEN_EMERGENCY_COSTS` **đã có**, `IncidentErrorAlert` đã liệt kê `value.requests[]` (`{ emergencyCostRequestId, requestCode, status }`), thêm câu "Hãy nhờ quản lý hủy sự cố này".
  4. `mock.ts`: crew chỉ nhận `CANCEL_INCIDENT` khi `REPORTED` và không chi phí `PENDING`/`APPROVED` (hiện crew không có, `:264`); `mockCancelIncident` (`:381-398`) thêm nhánh crew (`FORBIDDEN`, `INVALID_INCIDENT_STATUS`, `HAS_OPEN_EMERGENCY_COSTS`; mẫu `mockSelfResolveIncident` `:371-379`); thêm `LOWER_SEVERITY` cho LM khi mức khác `LOW` (`:258`).
- **Lý do sửa `mock.ts` và logic nút:** `flow5.md` R15 (danh sách `availableActions`) còn ghi `CANCEL_INCIDENT` chỉ cho LM và chưa có `LOWER_SEVERITY`. Đã cũ; đúng theo `incident-severity-cancel-vehicle-lock.md` mục 10: `CANCEL_INCIDENT` cho LM và crew được gán (khi `REPORTED`, không chi phí `PENDING`/`APPROVED`); `LOWER_SEVERITY` chỉ LM, khi mức khác `LOW`.
- **Thông báo khi hủy:** LM hủy báo crew, người báo, RC, TS (như cũ); crew hủy báo **LM, RC, TS** (không gồm người hủy) với nội dung "The assigned crew cancelled the incident report."
- **UI:** xem [khung 4](#giao-dien).

<a id="u-03"></a>

### U-03 · Flow 5 · Huy hiệu "Đã duyệt, chờ đổi xe" cho RC

- **Vì sao:** BE **không** gửi thông báo riêng cho RC khi LM duyệt chi phí thay xe (chỉ người đề xuất nhận). Nếu tài xế là người đề xuất thì RC không biết.
- **File:** `features/incident-management/pages/IncidentDetailPage.tsx` (khu vực tiêu đề/badge của trang admin).
- **Việc:** khi vai trò RC và sự cố có ít nhất một chi phí `REPLACEMENT_VEHICLE` có `status = APPROVED` (đã có trong dữ liệu IN8), hiện huy hiệu "Đã duyệt, chờ đổi xe" cạnh trạng thái. Danh sách sự cố (IN7) có thể thêm chấm nhỏ nếu dữ liệu có sẵn; không bắt buộc.
- **UI:** xem [khung 2](#giao-dien).

<a id="u-04"></a>

### U-04 · Flow 5 · Thông báo mới của sự cố

- **Mới:** "Incident … severity lowered" (RC, TS, trừ người vừa hạ) và "The assigned crew cancelled the incident report" (LM, RC, TS).
- **File:** `features/incident-management/notification-routes.ts` (đăng ký theo `referenceType = IncidentReport`; LM/RC/TS đến `/admin/incidents/{id}`, DRV/ESC đến `/crew/incidents/{id}`), `constants.ts:49` (`ALERT_NOTIFICATION_TYPES`).
- **Việc:** không cần thêm route nếu BE gửi `referenceType = IncidentReport`. **Xác nhận với BE** loại thông báo (`type`) của hai thông báo này; nếu khác các loại trong `ALERT_NOTIFICATION_TYPES` thì chúng sẽ không bật banner khẩn, cân nhắc có cần hay không.

<a id="u-05"></a>

### U-05 · Flow 3 · Fleet: trạng thái `OUT_OF_SERVICE`

- **Vấn đề:** `features/fleet/types.ts:8` chỉ có `AVAILABLE, ASSIGNED, IN_USE, MAINTENANCE, INACTIVE`, **thiếu `SUSPENDED` và `OUT_OF_SERVICE`** so với enum của BE (DB V8, đủ 7 giá trị). Grep toàn `src` không thấy `OUT_OF_SERVICE` ngoài mock. Từ nay BE đặt xe sang `OUT_OF_SERVICE` khi LM duyệt chi phí thay xe, nên `GET /vehicles` có thể trả giá trị này và zod enum lỗi parse cả danh sách.
- **Việc:**
  1. `VEHICLE_STATUSES` (`types.ts:8`): thêm `SUSPENDED` và `OUT_OF_SERVICE` cho đủ 7 giá trị, giống BE.
  2. `fleet/constants/fleet.constants.ts:36-42` `VEHICLE_STATUS_LABEL` và `components/VehicleBadges.tsx`: thêm nhãn và tone đỏ cho `OUT_OF_SERVICE`.
  3. Bộ lọc trạng thái trong danh sách xe.
  4. `VehicleStatusDialog.tsx:46`: `OUT_OF_SERVICE` là trạng thái do hệ thống đặt, **không** cho đổi tay thành `AVAILABLE` nếu `MANUAL_VEHICLE_STATUSES` không cho; xe này do bộ phận xe tự xử lý ("giữ nguyên" khi đổi xe).
- **Làm ở giai đoạn 1** (đừng để zod làm hỏng cả danh sách xe).

<a id="u-06"></a>

### U-06 · Flow 4 · Handover: lỗi `VEHICLE_STILL_ON_ANOTHER_TRIP`

- **API:** HO3 (tạo, `startNow`), HO4 (bắt đầu), HO5 (hoàn tất) của biên bản loại `PICKUP`.
- **Mới:** khi hoàn tất `PICKUP`, nếu một xe của chuyến còn chặng chưa xong đã khởi hành ở **chuyến khác**, BE trả `422 VEHICLE_STILL_ON_ANOTHER_TRIP` ("A vehicle of this transport is still on another unfinished trip").
- **File:** `features/handover/components/CompleteForm.tsx:117-135,201-205`, `pages/HandoverRecordPage.tsx`, `pages/HandoverStartPage.tsx:28-41`, `utils.ts:132-151` (`describeError`).
- **Cũ → Mới:** feature handover **không có** bảng mã lỗi, chỉ in `message` của BE nên lỗi này đã hiện được nhưng khó hiểu. Thêm nhánh riêng: hộp thông báo kèm hướng dẫn "Xe của chuyến này còn ở chuyến khác. Nhờ Route Coordinator đổi xe cho Route Plan, rồi hoàn tất biên bản PICKUP lại", kèm link tới trang Route Plan của chuyến nếu người dùng có quyền. `CompleteForm.tsx:201` hiện chỉ ẩn hộp lỗi chung cho `SIGNATURE_REQUIRED`, `INVALID_IMAGE`, `HANDOVER_MODIFIED`; thêm mã mới vào đây nếu dựng hộp riêng.
- **Liên quan:** lối ra là [D-01](#d-01).

<a id="u-07"></a>

### U-07 · Flow 2 · Template dossier: gợi ý theo booking (UC-18, SCR-F2-007)

- **API:** `GET /api/v1/dossier-templates?bookingId={uuid}&sortBy=recommendation:desc&pageIndex=1&pageSize=20` (Transport Specialist). Không có `bookingId` thì là danh sách quản trị T1, không đổi. **FE đã gọi đúng endpoint này** (`compliance-catalog/template-services.ts:176-186`) và đã có kiểu bốn trường gợi ý (`template-types.ts:19-23`); endpoint cũ `GET /bookings/{id}/dossier-templates` không còn ai dùng, không cần làm gì.
- **Bốn trường mới trong mỗi item:** `isRecommended` (tối đa một template, chỉ nhóm 1 hoặc 2), `recommendationRank` (hạng trong toàn bộ kết quả), `matchedCountries[]`, `recommendationReason` (tiếng Anh, hiển thị thẳng).
- **Bốn nhóm xếp hạng (BE tính, FE không tự tính):**

| Nhóm | Ý nghĩa                                                       | Gợi ý?                                     |
| ---- | ------------------------------------------------------------- | ------------------------------------------ |
| 1    | Mọi yêu cầu có nước đều nằm trên tuyến, khớp **cả hai** đầu   | Có (nếu hạng 1)                            |
| 2    | Như trên, khớp **một** đầu                                    | Có (nếu hạng 1)                            |
| 3    | Chỉ yêu cầu dùng chung                                        | Không                                      |
| 4    | Có yêu cầu của nước **ngoài tuyến**, hoặc không khớp nước nào | **Không bao giờ**, vẫn nằm trong danh sách |

- **File:** `features/compliance-catalog/components/SelectTemplateStep.tsx`, `template-utils.ts`, `hooks/useApplyDossier.ts:38-45`.
- **Việc:**
  1. Bỏ `status: "ACTIVE"` và `country: "ALL"` khỏi params (`SelectTemplateStep.tsx:51`) khi có `bookingId`: ở chế độ gợi ý BE chỉ trả template áp dụng được và bỏ qua `status`.
  2. Hiển thị `recommendationReason` cho **mọi** template, tô cảnh báo cho nhóm 4 ("This template also requires GB, which is not on the booking route"). Không có template `isRecommended` thì **không** hiện thẻ "Recommended", vẫn liệt kê như thường.
  3. Template khớp tuyến hiện nhãn `matchedCountries` (ví dụ `EU`, `GB`).
  4. `pageSize=20` theo contract; giữ phân trang hiện có nếu `totalItems > 20` (`rank` tính trên toàn bộ kết quả, không phải theo trang).
  5. Lỗi: thêm `BOOKING_NOT_FOUND` vào `templateErrorMessages` (`template-utils.ts:11-23`); `404 BOOKING_NOT_FOUND` và `409 BOOKING_NOT_APPROVED` thì báo lỗi rồi **đưa người dùng về danh sách booking** (hiện `ApplyTemplatePage.tsx:186-205` chỉ làm mới dữ liệu).
- **Giới hạn đã biết (ghi trên UI nếu cần):** template "EU sang GB" và chuyến "GB sang EU" khớp như nhau vì template không có trường nước.
- **UI:** xem [khung 7](#giao-dien).

<a id="u-08"></a>

### U-08 · Flow 2 · Tạo dossier D2: bỏ `manualRequirements`

- **API:** `POST /api/v1/bookings/{bookingId}/compliance-dossier` (xem trước: `POST /api/v1/transports/{transportId}/compliance-dossier/preview`).
- **Cũ → Mới:**

| Trường hợp                    | Cũ (FE)                                                             | Mới (BE)                                                                                                                                                             |
| ----------------------------- | ------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Từ template, giữ một phần     | `dossierTemplateId` + `selectedTemplateItemIds`                     | Giữ. Id không thuộc template, rỗng hoặc trùng → `400 TEMPLATE_ITEM_INVALID`                                                                                          |
| Từ template, ghi đè hoặc thêm | Gửi `selectedTemplateItemIds` rồi `POST .../requirements` từng dòng | Có thể gửi `items[]` `{ complianceRequirementId, isMandatory, appliesPerHorse, instruction }`. **Gửi cả hai thì `items` thắng, `selectedTemplateItemIds` bị bỏ qua** |
| Không template                | Gửi `manualRequirements[]` (kèm `horseId`, `dueDate`)               | **BE chưa hỗ trợ `manualRequirements`.** Gửi `items[]`                                                                                                               |
| Không gửi cả hai              | n/a                                                                 | BE tạo **toàn bộ** item của template                                                                                                                                 |

- **File:** `features/compliance-catalog/dossier-services.ts:20,28-45,238-242,273-291`, `pages/ApplyTemplatePage.tsx:163-169`.
- **Việc:**
  1. Chế độ "custom" (không template, `mode === "custom"`) gửi `items[]` thay `manualRequirements`.
  2. Kiểm `templateItemKey` (`ApplyTemplatePage.tsx:167`) luôn trả UUID thật của `DossierTemplateItem`, không phải khóa dự phòng kiểu `seq-N`, nếu không `400 TEMPLATE_ITEM_INVALID`.
  3. `createdDossierEnvelopeSchema` (`:46-57`) đã đọc `generatedRequirementCount`; thêm `requirements[]` (`dossierRequirementId`, `complianceRequirementId`, `horseId`, `isMandatory`…) để hiển thị ngay sau khi tạo (tùy chọn).
- **Câu hỏi mở:** `horseId`/`dueDate` theo từng ngựa của `manualRequirements` sẽ mất; cần BA/BE chốt đường thay thế (xem [mục 9](#diem-mo)).

<a id="u-09"></a>

### U-09 · Flow 1 · Booking: hạn ngày khởi hành

- **API:** `POST /bookings`, `PUT /bookings/{id}` (BE kiểm cả tạo và sửa); lỗi `400 DEPARTURE_DATE_OUT_OF_RANGE`.
- **Luật:**

|                                  | Cũ (bản đang deploy)                     | Nhánh `fix/156` (chưa commit) | **Luật BE chốt** |
| -------------------------------- | ---------------------------------------- | ----------------------------- | ---------------- |
| Nội địa (cùng nước, hiện chỉ UK) | ≥ 21 ngày                                | 21 ngày đến 2 tháng           | **≥ 21 ngày**    |
| Quốc tế (hai nước khác nhau)     | ≥ 3 tháng                                | 21 ngày đến 2 tháng           | **≥ 2 tháng**    |
| Ngày tối đa                      | Chưa rõ (BE cũ ghi "3 tuần đến 2 tháng") | Có (2 tháng)                  | **Không có**     |
| Tính theo                        |                                          |                               | UTC              |

- **File:**
  - `features/booking/lib/departure-rule.ts`: khôi phục phân loại nội địa/quốc tế (`kind`), `INTERNATIONAL_MIN_MONTHS = 2`; **bỏ** `DEPARTURE_MAX_MONTHS`, `maxDate` trong `getDepartureWindow()`, `DEPARTURE_TOO_FAR_MESSAGE`.
  - `schemas.ts:57-66`: bỏ nhánh `maxDate`.
  - `pages/BookingFormPage.tsx:631`: bỏ thuộc tính `max=...`; giữ logic kiểm lại khi đổi nước ở `:313-315`.
  - `components/DepartureDateGuide.tsx`: chỉ hiển thị "Earliest departure" theo loại tuyến, bỏ dòng "Latest departure".
  - `booking/utils.ts:30`: `DEPARTURE_DATE_OUT_OF_RANGE` hiện cứng "between 3 weeks and 2 months". BE trả **hai message khác nhau** ("A domestic booking needs a departure date at least 3 weeks from today" và "An international booking needs ... at least 2 months from today"); ưu tiên hiển thị `message` của BE, bỏ chuỗi cứng.
- **Câu hỏi mở:** nút gửi duyệt `DRAFT → PENDING` BE **chưa kiểm lại ngày**, nhưng form FE sẽ chặn bản nháp cũ có ngày không còn hợp lệ. Cần chốt có chặn hay chỉ cảnh báo.
- **Làm trước khi commit nhánh `fix/156`.**
- **UI:** xem [khung 5](#giao-dien).

<a id="u-10"></a>

### U-10 · Flow 1 · Booking: LM hủy booking đã duyệt

- **API:** `PATCH /api/v1/bookings/{bookingId}/negotiated-status`, body `{ "status": "CANCELLED", "reason": "..." }` (LM; `reason` bắt buộc, ≤ 2000 ký tự). `status = DRAFT` (trả về cho khách sửa) giữ hành vi cũ. Response `200`: `bookingId`, `status`, `complianceDossierId`, `dossierStatus` (`CLOSED`), `reason`.
- **Cũ → Mới:** FE hiện **không có** nút này (grep `negotiated-status` và `TRANSPORT_ALREADY_DEPARTED` đều không thấy). Chỉ có `cancelBooking` của Customer (`booking/services.ts:391-403`, `POST bookings/{id}/cancel`).
- **File:** `booking/pages/BookingDetailsPage.tsx:133-153` (khối hành động của manager), tạo `components/ManagerCancelBookingDialog.tsx`, `booking/services.ts`, `utils.ts:15,22-38`.
- **Điều kiện hiện nút:** LM, Booking `APPROVED`. Ẩn hoặc vô hiệu khi Transport `IN_TRANSIT`/`COMPLETED`.
- **Lỗi:** `409 TRANSPORT_ALREADY_DEPARTED` → "Chuyến đã khởi hành, hãy tạo tuyến RETURN"; `409 INVALID_BOOKING_STATUS`; `400` (reason). Chuyến đã khởi hành thì BE không đổi gì trong DB.
- **BE tự đóng kéo theo (cùng transaction):** Transport, TransportPlan, RoutePlan chưa kết thúc (`CANCELLED`); dossier `MAIN` và `EXTRA` (`CLOSED`); DocumentRequest đang `OPEN` (`CANCELLED`); biên bản bàn giao `PLANNED`/`IN_PROGRESS` (`CANCELLED`); hóa đơn `DRAFT`/`ISSUED`/`OVERDUE` chưa có biên lai (`CANCELLED`); xe `ASSIGNED` về `AVAILABLE`. **Tiền đã trả không hoàn** (hóa đơn `PAID`/`PARTIALLY_PAID` giữ nguyên).
- **Nhãn:** `booking/utils.ts:15` đặt nhãn manager cho `CANCELLED` là "Cancelled by customer", sai khi LM hủy; đổi thành "Cancelled".
- **Sau khi hủy:** làm mới booking, transport plan, route plan, dossier, handover, invoice (các màn đó sẽ thấy trạng thái đã đóng, xem [D-07](#d-07), [U-12](#u-12)).
- **Thông báo:** Customer và TS nhận như cũ; RC, tài xế, hộ tống, LM được gán nhận mới "Booking cancelled" (`HIGH`), link tới Booking.
- **UI:** xem [khung 6](#giao-dien).

<a id="u-11"></a>

### U-11 · Flow 6 · Invoice: phần còn lại

- **Đã làm (không đọc lại):** `dueDate` ngày giờ (ô ngày + giờ, đổi sang UTC ISO, `invoice/utils.ts:65-76`, `schemas.ts:236-257,302-333`); không gửi `items` cho `QUOTATION` (1 đến 9 ngựa), `DEPOSIT`, `FINAL`; `transitDays`; bảng mã lỗi `QUOTATION_REQUIRED`, `PENDING_EMERGENCY_COSTS`, `INVOICE_ITEMS_GENERATED`, `HORSE_COUNT_UNSUPPORTED`, `INVOICE_SOURCE_CHANGED`.
- **Còn lại:**
  1. Dùng `isLocked` của IV1 (`GET /bookings/{id}/invoices/suggestion?type=`) để quyết định khóa bảng dòng phí, thay `isGeneratedInvoiceType` (`invoice/types.ts:306`, `constants.ts:62-64`). Lý do: từ 10 ngựa thì `QUOTATION` có `isLocked = false` (LM nhập tay, bắt buộc có `note`), còn `DEPOSIT`/`FINAL` vẫn `true`.
  2. Lỗi `dueDate` quá khứ ("Due date must not be in the past.", `400 VALIDATION_ERROR` trường `dueDate`): đảm bảo hiện đúng ô (`InvoiceFormDialog.tsx:130-134`). Luôn gửi `dueDate` kèm `Z` hoặc offset.
  3. Ẩn/vô hiệu nút tạo hóa đơn khi Transport `CANCELLED` (sau khi LM hủy booking); BE đã chặn bằng lỗi, FE chỉ cần hiển thị đẹp.
- **Theo dõi:** 5 câu hỏi BE đang mở trong `api-contract/flow6.md` (1, 8, 10, 11, 12) không chặn FE; riêng **câu 12** (khách bấm "Thanh toán ngay" lần hai, SePay có từ chối `order_invoice_number` trùng không) là rủi ro thật cho `invoice-payment` của Khuyên, chỉ cần để ý khi test.
- **Thông báo:** LM nhận thêm "Payment received" trong app khi thanh toán xong (hóa đơn cọc ghi kế hoạch được duyệt tự động). FE đã xử lý nếu BE dùng `referenceType` sẵn có (`Invoice`/`TransportPlan`); chỉ xác nhận.

<a id="u-12"></a>

### U-12 · Flow 3 · Personnel: ẩn thao tác khi kế hoạch bị hủy

- **File:** `features/personnel` (gán và đổi nhân sự theo chặng; `ReplaceSegmentDialog.tsx`).
- **Việc:** khi TransportPlan hoặc RoutePlan là `CANCELLED`, ẩn hoặc vô hiệu các hành động gán và đổi nhân sự; hiển thị nhãn trạng thái đã đóng. `EmployeeTransportPlan` (nhân sự được gán) được BE **giữ làm lịch sử**, nên danh sách nhân sự vẫn hiển thị, chỉ không cho sửa.

---

<a id="giao-dien"></a>

## 7. Giao diện đề xuất

**Khung 1 · Dialog đổi xe (K-03, D-01, D-02)**

```text
┌─ Change vehicles ────────────────────────────────────────────┐
│ Route plan: RP-0012 (PRIMARY · ACTIVE)                       │
│ Incident:   INC-20261027-0042 · replacement cost approved    │  ← chỉ khi giữa chuyến
│ Reason *    [ Xe chết máy tại km 120                       ] │
│                                                              │
│ Segment 2 · Paris → Calais · In transit                      │
│   Current:  VH-0003 (In use)                                 │
│   New:      [x] VH-0007 (Available)   [ ] VH-0011 (Assigned) │
│ Segment 3 · Calais → Dover · Planned                         │
│   Current:  VH-0003                    New: [x] VH-0007      │
│ BACKUP · Segment 2 (CONFIRMED)         ← auto-replaced       │
│ ⓘ Other segments still using VH-0003 will switch to the     │
│   new vehicle automatically.                                 │
│                              [ Cancel ]   [ Change vehicles ]│
└──────────────────────────────────────────────────────────────┘
Thành công: "Released: VH-0003 · Maintenance: none · 1 more segment updated"
```

**Khung 2 · Trang sự cố của RC (U-03, D-04)**

```text
INC-20261027-0042  [HIGH]  [PENDING]  [● Approved - waiting for vehicle change]
                                   [ Change vehicle ]     ← chỉ khi có chi phí REPLACEMENT_VEHICLE đã duyệt
Emergency costs: ECR-1 · Replacement vehicle · 30,000,000 VND · APPROVED
```

**Khung 3 · Hộp đổi mức độ (K-04)**

```text
Change severity   (hiện tại: CRITICAL)
Severity  [ MEDIUM v ]   LM: thấy mọi mức khác mức hiện tại
                         RC/DRV/ESC: chỉ thấy mức cao hơn
Reason *  [ ≥ 10 characters ............................... ]
ⓘ Lowering does not notify the customer again.      ← chỉ khi chọn mức thấp hơn
                                  [ Cancel ]  [ Lower severity ]  (hoặc [ Raise severity ])
```

**Khung 4 · Crew hủy báo cáo (U-02)** (thanh hành động cố định phía dưới màn crew)

```text
[ Self-resolve ]  [ Cancel report ]     ← "Cancel report" chỉ khi availableActions có CANCEL_INCIDENT
Dialog: "Cancel this report? It will be recorded as cancelled and not counted as a real incident."
Reason * [ ......... ]       Lỗi: "Ask the logistics manager to cancel it" (đã PENDING / có chi phí mở)
```

**Khung 5 · Khối hạn ngày khởi hành (U-09)**

```text
Departure date  [ 2026-12-30 ]
Domestic (UK to UK):     earliest departure  2026-11-17 (21 days from today)
International route:     earliest departure  2026-12-27 (2 months from today)
(không có dòng "Latest departure")
```

**Khung 6 · Dialog LM hủy booking (U-10)**

```text
Cancel booking BK-0042?
This will close: transport plan, route plans, dossier, pending handovers, unpaid invoices.
Vehicles on unused plans will be released.
⚠ Payments already made are NOT refunded.
Reason * [ ................................................ ] (≤ 2000)
                                   [ Back ]   [ Cancel booking ]
```

**Khung 7 · Thẻ template (U-07)**

```text
(●) TPL-DEMO-EU-GB  EU to GB Equine Transport     [Recommended]   Matched: EU · GB
    Requirements in this template match both FR and GB on the booking route
( ) TPL-OLD-UK      UK Only                                        Matched: —
    ⚠ This template also requires GB, which is not on the booking route      ← viền vàng, nhóm 4
```

**Khung 8 · Avatar ngựa (K-07)**

```text
Form:    (   ◯ 96 px   ) [ Choose image ]  JPG/PNG, up to 10 MB     (chưa có ảnh: chữ cái đầu tên ngựa)
Bảng:    [◯ 32 px] Golden Star   Mare   ...
Chi tiết: ảnh lớn bên trái thông tin; chưa có ảnh dùng ảnh mặc định hiện tại
```

---

<a id="thu-tu"></a>

## 8. Thứ tự triển khai

| Giai đoạn                              | Việc                                                                                                                                                    | Vì sao                                                                        |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| **1. Làm trước**                       | Thêm đủ 7 enum xe ở feature của mình: K-02, U-05, phần schema của D-01. K-05 (`LOWER_SEVERITY`, `effects`). D-06 phần tạo hằng upload 10 MB. K-01 (service đổi xe), K-03 (dialog) | Enum thiếu làm zod hỏng cả danh sách xe; U-02 cần `LOWER_SEVERITY`; D-01, D-02 cần dialog K-03 để gắn |
| **2. Song song**                       | **Khuyên:** K-04, K-06, K-07, K-08. **Dương:** D-01, D-03, D-05, D-06, D-07. **Uyên:** U-02, U-05, U-06, U-07, U-08, U-09, U-10, U-11, U-12             | Mỗi người trong feature của mình, dùng mock trước                             |
| **3. Tích hợp**                        | U-01 (gắn component thật vào trang sự cố), D-02 + D-04 (luồng giữa chuyến nối sự cố sang trang Route Plan), U-03, U-04                                  | Cần K-03 và K-04 xong                                                         |

**Kịch bản kiểm thử cuối (Flow 5 + Flow 3, theo `VEHICLE_REPLACEMENT_MID_TRIP_FLOW.md` mục 10):** chuyến X đang ở chặng 2, xe V1 chết máy, BACKUP cũng dùng V1.

1. Tài xế báo sự cố xe: V1 vẫn `IN_USE`, `vehicleStatusChanged = false`.
2. Tài xế gửi chi phí `REPLACEMENT_VEHICLE`: `PENDING`.
3. RC thử đổi xe ngay: `422 REPLACEMENT_COST_NOT_APPROVED` (nút ẩn, hoặc báo lỗi).
4. LM duyệt: V1 sang `OUT_OF_SERVICE`; RC thấy huy hiệu "Đã duyệt, chờ đổi xe".
5. RC đổi chặng 2 sang V2: V2 `IN_USE`, chặng 2 của BACKUP tự đổi (`appliedSegmentIds`), V1 vẫn `OUT_OF_SERVICE`.

---

<a id="diem-mo"></a>

## 9. Điểm còn mở

| Mã   | Điểm mở                                                                                                                                        | Ai chốt                     | FE xử lý tạm                                         |
| ---- | ---------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------- | ---------------------------------------------------- |
| O-01 | `manualRequirements` (kèm `horseId`, `dueDate` theo ngựa) bị BE bỏ, chưa có đường thay thế                                                     | BA, BE                      | U-08 gửi `items[]`; ghi chú mất dữ liệu theo ngựa    |
| O-02 | Nút gửi duyệt `DRAFT → PENDING` BE chưa kiểm lại ngày khởi hành                                                                                | BA, BE                      | U-09: form FE vẫn kiểm; quyết định chặn hay cảnh báo |
| O-03 | Sự cố chỉ có `routeChanges[]`, không có id Route Plan `ACTIVE`; D-04 phải tra bằng service danh sách của `route-view`                          | BE (có thể thêm id vào IN8) | D-04 tra danh sách theo `transportPlanId`            |
| O-04 | Loại thông báo (`type`) của "severity lowered" và "crew cancelled" chưa rõ, ảnh hưởng banner khẩn                                              | BE                          | U-04: giữ như cũ, xác nhận khi test                  |
| O-06 | `SUSPENDED` và `OUT_OF_SERVICE` có hay không trong luồng đổi trạng thái tay của UC-46 (xe `OUT_OF_SERVICE` do bộ phận xe tự xử lý)             | BA                          | U-05: chỉ hiển thị, không cho đổi tay thành khác     |
| O-07 | Biên bản bàn giao khi đổi xe giữa chuyến chưa nằm trong API (cùng tài xế nên `TRANSFER` không dùng được, chỉ `OTHER` phù hợp)                  | BA                          | Chưa làm                                             |
| O-09 | Ảnh sự cố và chi phí (`photoFiles`) BE chưa lưu (B-F5-01)                                                                                      | BE                          | FE vẫn upload và gửi                                 |
| O-10 | Câu hỏi 1, 8, 10, 11, 12 trong `flow6.md` (đặc biệt câu 12: SePay có chấp nhận `order_invoice_number` trùng khi bấm "Thanh toán ngay" lần hai) | BA, BE                      | Theo dõi khi test `invoice-payment`                  |

**Không cần sửa FE (đã xác nhận):** `HorseHealthLog.photo_urls` (API vẫn trả `photos[]`); thông báo "Payment received" cho LM (đã đi theo `referenceType`); trạng thái `CLOSED` của dossier, `CANCELLED` của RoutePlan và biên bản (đã có nhánh xử lý); các API báo sự cố ngựa, `self-resolve`, `resolve` (IN9), tạo chi phí (CO1), hủy chi phí (CO2).

---

<a id="utc"></a>

## 10. Quy ước ngày giờ UTC (áp dụng mọi flow)

BE thêm `api-contract/datetime-utc-convention.md`: **không có endpoint mới, không đổi tên field, không đổi kiểu**. Chỉ có hai thay đổi thực sự: (1) mọi thời điểm trong response nay **luôn kết thúc bằng `Z`** (trước đây vài field như `uploadedAt` của dossier thiếu `Z`); (2) FE phải **hiển thị giờ UTC có nhãn** và dùng **ngày UTC** cho luật ngày.

**Phạm vi:** chỉ liệt kê chỗ FE đang **hiển thị giờ hoặc so ngày sai** so với quy ước. Chỗ đã đúng nằm ở [mục 10.10](#utc-da-dung), không phải làm. Mã task UTC dùng tiền tố `UTC-` (`UTC-K1`, `UTC-D1`, `UTC-U1`…), tách khỏi `K-`, `D-`, `U-` ở trên. Số dòng đã đối chiếu với code ngày 27/10; dòng có thể lệch vài đơn vị sau khi merge, tìm theo tên hàm. **Khi chỗ nào khác `datetime-utc-convention.md`, FE bám file đó.**

<a id="utc-quy-tac"></a>

### 10.1 Quy tắc cần nhớ

| #   | Quy tắc                                                                                                                                                                                                                                               |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| R1  | **Đọc**: `new Date(value)` như cũ. Chuỗi nào cũng có `Z` nên đúng ở mọi máy. Không tự cộng trừ múi giờ.                                                                                                                                                |
| R2  | **Hiển thị thời điểm**: dòng chính là **giờ UTC có nhãn**, dòng phụ nhỏ là **giờ theo máy người xem kèm múi giờ**. Không in giờ máy người xem mà không có nhãn.                                                                                          |
| R3  | **Gửi lên**: `date.toISOString()` (ra `...Z`) hoặc chuỗi có offset. **Cấm** gửi chuỗi trần `2026-10-27T15:00` không có `Z`/offset.                                                                                                                       |
| R4  | **Ngày thuần** (`yyyy-MM-dd`: ngày khởi hành, hạn giấy tờ, ngày cấp…): không đổi múi giờ, in đúng như nhận.                                                                                                                                            |
| R5  | **Luật ngày phía FE** ("không ở quá khứ", "phải ở tương lai", cận trên, cận dưới) so theo **ngày UTC** bằng `todayUtc()`, khớp BE. Ở Việt Nam từ 00:00 đến 07:00 sáng thì ngày UTC vẫn là hôm qua, nên **thông báo lỗi về ngày phải ghi rõ "UTC"**.     |

**Không làm đợt này:** giờ địa phương theo từng địa điểm (múi giờ IANA trong `Location`). BE ghi là giai đoạn sau.

---

<a id="utc-ai-lam-gi"></a>

### 10.2 Ai làm gì

Chia theo feature mỗi người đã sở hữu ở các flow trước (nguồn: `flow3-frontend-task-assignment.md` mục phân công: Uyên giữ `fleet` + `personnel`; `flow6-frontend-task-assignment.md` mục phân công: Uyên giữ `invoice-compose` + `claim`, Dương giữ `invoice-view` + `financial-report` + `management-report`, Khuyên giữ `invoice-payment`). Riêng `features/invoice` là **một thư mục chung** cho cả tạo, xem, thanh toán, nên chia theo **hàm và file**: phần tạo (Uyên), phần xem (Dương), phần thanh toán (Khuyên).

| Người      | Task | Feature                                                                                                                                                       | Trọng tâm                                                            |
| ---------- | ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| **Khuyên** | 8    | `shared/utils`, `horse-health`, `incident-report`, `clearance`, `authority`, `quarantine`, `transport-audit`, `horse`, `profile`, thanh toán trong `invoice` | **Tạo helper dùng chung trước**, rồi sửa feature của mình             |
| **Dương**  | 6    | `dossier`, `ongoing-transport`, `location-sharing`, `incident-response`, `transport-plan`, `route-view`, `financial-report`, phần xem trong `invoice`    | Chuyển `dossier` (đã có mẫu hai dòng) sang helper, thêm nhãn UTC       |
| **Uyên**   | 8    | `fleet`, `handover`, `live-tracking`, `incident-management`, `notification`, `booking`, `accounts`, `compliance-catalog`, `personnel`, `claim`, phần tạo trong `invoice` | Sửa "hôm nay UTC" ở fleet, chuyển formatter sang helper. Phần lớn chỉ sửa trong một file util, nơi gọi không đổi |

Helper (UTC-K1) giao cho Khuyên vì Khuyên giữ `shared/utils` từ Flow 2. Muốn đổi người thì đổi tên ở UTC-K1; các task khác không đổi.

---

<a id="utc-helper"></a>

### 10.3 Helper dùng chung

Hiện **không có** helper chung: mỗi feature tự viết formatter riêng (hơn 30 chỗ). Mẫu tốt nhất đang có: `features/dossier/utils.ts:66-87` (`formatUtcDateTime` + `formatLocalDateTime`) và `dossier/components/AuditTimeline.tsx:65-66` (hai dòng).

**Làm ở** `src/shared/utils/datetime.ts` (+ component `src/shared/components/DateTimeUtc.tsx`):

| Tên                               | Việc                                                                                                                      | Ví dụ ra                    |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | --------------------------- |
| `formatUtcDateTime(value)`        | Một dòng, giờ UTC có nhãn. Dùng trong bảng, tooltip, CSV.                                                                 | `08:00 UTC, 27 Oct 2026`    |
| `formatLocalDateTimeLabel(value)` | Giờ theo máy người xem kèm múi giờ (`timeZoneName: "shortOffset"`).                                                       | `15:00 GMT+7 (your time)`   |
| `formatUtcTime(value)`            | Chỉ giờ, có nhãn.                                                                                                         | `08:00 UTC`                 |
| `formatUtcDate(value)`            | Ngày của một thời điểm theo UTC. Với ngày thuần `yyyy-MM-dd` thì in nguyên, không đổi múi giờ.                            | `27 Oct 2026`               |
| `<DateTimeUtc value />`           | Hai dòng: chính UTC, phụ nhỏ giờ máy. Prop `compact` chỉ một dòng, giờ máy đưa vào `title`.                               | xem [khung 1](#utc-giao-dien)   |
| `todayUtc()`                      | Ngày hôm nay theo UTC, `yyyy-MM-dd`. Thay mọi `format(new Date(), "yyyy-MM-dd")` và `toISOString().slice(0,10)` rời rạc.  | `2026-10-27`                |
| `toUtcIso(localValue)`            | Đổi giá trị `datetime-local` của ô nhập sang `...Z`. Chuỗi không hợp lệ thì trả `undefined`.                              | `2026-10-27T08:00:00.000Z`  |

Quy tắc viết: giá trị rỗng hoặc không parse được thì trả `"—"` (như `dossier/utils.ts:70-87`). Format ngày dùng `en-GB` như hiện tại cho đồng bộ.

---

<a id="utc-nhom-loi"></a>

### 10.4 Ba nhóm lỗi hay gặp

| Nhóm | Dấu hiệu trong code                                                                                         | Hậu quả                                                       | Cách sửa                                              |
| ---- | ----------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- | ----------------------------------------------------- |
| **A** | `Intl.DateTimeFormat(…)` hoặc `toLocale…String` **không có** `timeZone: "UTC"`                              | In giờ máy người xem, không nhãn                              | Dùng helper                                           |
| **B** | `date-fns` `format(parseISO(value), "HH:mm")`: `invoice/utils.ts`, `personnel/utils.ts`, `InvoiceStatusHistory.tsx` | Cũng là giờ máy, không nhãn. Khó thấy vì không có chữ `Intl`   | Dùng helper                                           |
| **C** | `formatBookingDate(value, true)` hoặc `formatBookingTime(value)`: **đã UTC nhưng không có chữ `UTC`**       | Người đọc không biết đó là giờ nào. Khoảng 20 chỗ              | Mỗi người đổi chỗ gọi của mình sang helper            |

Lưu ý nhóm C: **đừng sửa thẳng `formatBookingDate`** để thêm nhãn trong lúc người khác chưa chuyển, vì `dossier/DossierOverview.tsx:155,305,325` và `transport-plan/format.ts:12` đang tự nối `" UTC"`, sẽ in ra `UTC UTC`. Cách làm: mỗi người chuyển các chỗ gọi của mình sang helper; Uyên xóa tham số `includeTime` ở cuối cùng ([UTC-U5](#utc-u5)).

---

<a id="utc-khuyen"></a>

### 10.5 Khuyên

<a id="utc-k1"></a>

#### UTC-K1 · Tạo helper dùng chung (làm trước)

- **File:** tạo `src/shared/utils/datetime.ts`, `src/shared/components/DateTimeUtc.tsx`. Bảng hàm ở [mục 10.3](#utc-helper).
- **Lý do:** các hàm trong `dossier/utils.ts`, `compliance-catalog/utils.ts`, `booking/utils.ts`, `booking/history/utils.ts` đang làm cùng một việc. Có helper chung thì các feature còn lại chỉ cần đổi import.
- **Đóng băng tên export** sau khi xong và báo hai người kia. Chưa cần xóa hàm cũ ở feature khác, từng người tự chuyển.

<a id="utc-k2"></a>

#### UTC-K2 · Horse health (nhóm A)

- **File:** `components/HorseHealthAccordion.tsx:10`, `pages/HealthHistoryPage.tsx:51`, `pages/CrewHomePage.tsx:12`, `pages/AssignedTransportsPage.tsx:13` → helper.
- `HealthLogPage.tsx:106,123,175` đã gửi `toISOString()`, đúng R3, không sửa.

<a id="utc-k3"></a>

#### UTC-K3 · Incident report: ô nhập giờ sự cố

- **File:** `pages/VehicleIncidentPage.tsx:28-31`, `pages/HorseHealthIncidentPage.tsx:32-35` (hàm `nowLocal`), gửi ở `:161`, `:162`, `:187`.
- **Hiện trạng:** ô `datetime-local` nhập **giờ máy**, gửi `new Date(value).toISOString()` → đúng R3. Chỉ thiếu cho người dùng biết giờ đó là giờ nào.
- **Việc:** thêm dòng phụ dưới ô: `Your local time. Sent as 08:00 UTC` (dùng `toUtcIso` + `formatUtcDateTime`). **Không đổi logic gửi.** Xem [khung 2](#utc-giao-dien).
- **Kèm:** mọi chỗ in `occurredAt`, `reportedAt`, `veterinarianContactedAt` trong `incident-report` và `shared/incident` dùng helper.

<a id="utc-k4"></a>

#### UTC-K4 · Clearance, authority, quarantine

- **Hiển thị (nhóm A):**
  - `clearance/pages/CustomsClearanceReviewPage.tsx:38` (`toLocaleString('en-GB')`)
  - `quarantine/pages/QuarantineReviewPage.tsx:27`
  - `quarantine/components/PhotographicProofSection.tsx:18`
  - `quarantine/pages/BcpQuarantineProofPage.tsx:279` (`toLocaleTimeString`)
  - `authority/components/UpdateAuthorityReviewDialog.tsx:767` và `:816`: có chuỗi cứng `"05 Oct 2026 14:30 (UTC+7)"` làm giá trị dự phòng khi thiếu dữ liệu. **Xóa**, thay bằng `"—"`.
- **Luật ngày (R5):** các chỗ so "trong N năm quanh hôm nay" dùng `new Date()` + `getFullYear()` giờ máy:
  - `clearance/pages/CustomsClearanceReviewPage.tsx:31`
  - `authority/components/UpdateAuthorityReviewDialog.tsx:175-211`
  - `authority/components/RecordAuthoritySubmissionDialog.tsx:130-139`

  Đổi sang so theo `todayUtc()` (hoặc `getUTCFullYear()`). Chênh lệch chỉ lộ ra quanh 00:00 UTC ngày 1/1, ưu tiên thấp. `RecordAuthoritySubmissionDialog.tsx:53` đã dùng UTC, giữ.

<a id="utc-k5"></a>

#### UTC-K5 · Ảnh bằng chứng: nhãn giờ và dấu đóng trên ảnh

- **File:** `shared/components/PhotoCaptureSection.tsx:35`, `shared/utils/photo-stamp.ts:11-21` (`formatStampDate`).
- **Hiện trạng:** dấu giờ **in thẳng vào ảnh** theo giờ máy, không nhãn. Ảnh là bằng chứng (hải quan, kiểm dịch, sức khỏe ngựa), người xem ở múi giờ khác sẽ đọc sai.
- **Việc:**
  1. `formatStampDate`: in UTC có nhãn, ví dụ `TIME: 27 Oct 2026 08:00:00 UTC` (`timeZone: "UTC"` và hậu tố `UTC`).
  2. `PhotoCaptureSection.tsx:35`: dòng chú thích dưới ảnh dùng `formatUtcDateTime`.
- Ảnh đã đóng dấu trước đây không đổi được, chấp nhận.

<a id="utc-k6"></a>

#### UTC-K6 · Transport audit

- **File:** `transport-audit/utils.ts:5`, `components/blocks/AuditHorsesBlock.tsx:219` (`new Date(...).toLocaleString()`), `components/AuditOverviewHeader.tsx:17` (`toLocaleDateString`). Các `toLocaleString()` trong `AuditRoutingBlock.tsx:126`, `AuditBookingBlock.tsx:97`, `AuditHorsesBlock.tsx:171` là **số tiền**, giữ.
- **Việc:** chuyển sang helper. Mốc kiểm toán nên dùng `<DateTimeUtc>` hai dòng vì người đọc cần đối chiếu.

<a id="utc-k7"></a>

#### UTC-K7 · Hóa đơn: phần thanh toán

- **File:** `invoice/utils.ts:172-180` (`formatPaymentDate`, `en-US`, giờ máy, nhóm A), `invoice/components/RecordPaymentDialog.tsx:16-18`.
- **Việc:**
  1. `formatPaymentDate` → `formatUtcDateTime`.
  2. `RecordPaymentDialog` dùng `getTimezoneOffset()` để điền giờ hiện tại vào ô; gửi qua `toPaymentTimestamp` (`toISOString`) đã đúng R3. Chỉ thêm dòng phụ "Your local time. Sent as … UTC" như UTC-K3.
- **Kèm (kiểm nhãn):** `route-plan/components/RoutePlanBuilderParts.tsx:94,107` và `LegalFeasibilityPanel.tsx:49` đã `timeZone: "UTC"`; rà xem chuỗi in ra có hậu tố `UTC` chưa, chưa có thì thêm.

<a id="utc-k8"></a>

#### UTC-K8 · Horse, profile (ưu tiên thấp)

`horse` là feature Khuyên đang làm avatar ở K-07 (mục 4); `profile` chưa có người sở hữu rõ, giao cùng chỗ cho gọn.

- `profile/pages/ProfileSettingsPage.tsx:59-86`: formatter đã `timeZone: "UTC"` nhưng ba ô `MEMBER SINCE`, `LAST LOGIN`, `UPDATED AT` (`:342-344`) **không có chữ `UTC`** → thêm hậu tố `UTC`. Phần tuổi (`:197-208`) so ngày sinh với `new Date()` giờ máy; BE chưa nêu luật này theo UTC nên có thể bỏ qua.
- `horse/utils/format-horse-date.ts:8-11`: ngày thuần, in đúng ngày nhận, **đúng, giữ**. `horse/pages/AddHorsePage.tsx:41-46` so ngày sinh với hôm nay giờ máy: chuyển sang `todayUtc()` nếu tiện.

---

<a id="utc-duong"></a>

### 10.6 Dương

<a id="utc-d1"></a>

#### UTC-D1 · Dossier

- **Hiện trạng:** `dossier` là nơi duy nhất đã làm đúng mẫu hai dòng; việc là bỏ bản riêng, dùng helper, và vá hai chỗ nhóm C.
- **File:**
  - `dossier/utils.ts:66-87`: thay ba formatter bằng import từ `shared/utils/datetime`. Giữ tên export cũ (`formatDossierDate`, `formatUtcDateTime`, `formatLocalDateTime`) dưới dạng re-export nếu nhiều nơi đang dùng.
  - `dossier/components/AuditTimeline.tsx:65-66`: thay hai thẻ bằng `<DateTimeUtc>`.
  - `dossier/components/DossierOverview.tsx:155,305,325`: đang `formatBookingDate(..., true)` rồi nối `" UTC"` bằng tay → helper.
  - **Nhóm C chưa có nhãn:** `dossier/components/DocumentRequestComments.tsx:98` (giờ bình luận), `dossier/components/DossierRequirementDetailsDialog.tsx:86` (`satisfiedAt`) → helper.
- **Luật ngày (R5):** `dossier/schemas.ts:42` (`utcToday`), `RequestMissingDocumentsDialog.tsx:414`, `RejectDocumentDialog.tsx:229`, `DocumentReviewDialog.tsx:72` đều đã `new Date().toISOString().slice(0,10)` = ngày UTC, đúng. Đổi thành `todayUtc()` cho gọn.
- **Từ BE:** `uploadedAt`, `reviewedAt`, `readyForSubmissionAt`, `requestedAt`, `createdAt` (comment), `satisfiedAt`, `updatedAt` của document nay có `Z`. Schema là `z.string()` nên không cần sửa.

<a id="utc-d2"></a>

#### UTC-D2 · Ongoing transport, location sharing (nhóm A)

- **File:**
  - `ongoing-transport/format.ts:1` và `:15` (`Intl.DateTimeFormat(undefined, …)` = giờ máy)
  - `ongoing-transport/components/TransportHandoverBoundary.tsx:157` (`new Date(boundary.arrivalAt).toLocaleString()`)
  - `ongoing-transport/components/TransportRouteTimeline.tsx` (phần in giờ chặng; `distanceKm.toLocaleString()` là số, giữ)
  - `location-sharing/components/LocationWorkflowDialogs.tsx:192` (`toLocaleString()` trong câu "Giờ đến tạm do máy chủ ghi…")
- **Việc:** chuyển sang helper. Câu ở `LocationWorkflowDialogs.tsx:192` nên in giờ UTC vì đó là giờ máy chủ ghi.

<a id="utc-d3"></a>

#### UTC-D3 · Incident response (nhóm A)

- **File:** `incident-response/components/EmergencyCostResults.tsx:25`, `EmergencyCostDetailSections.tsx:19` (hai `Intl.DateTimeFormat(undefined, …)`), dòng `date(incident.occurredAt)` ở `:148`.
- **Việc:** chuyển sang helper. Các `toLocaleString("en-US")` / `("en-GB")` trong `EmergencyCostForm`, `EmergencyCostActionDialogs`, `RerouteComparison`, `RerouteHoldDialog`, `RerouteEscalationDialog`, `EmergencyCostList` là **số**, giữ nguyên.
- `EmergencyReroutePage.tsx`, `RerouteHoldAction.tsx`, `RerouteDecisionContext.tsx`, `RerouteComparison.tsx` dùng `formatPlanDate` (đã có nhãn UTC), tự đúng sau UTC-D4.

<a id="utc-d4"></a>

#### UTC-D4 · Transport plan, route view

- **Transport plan:**
  - `transport-plan/format.ts:11-13` (`formatPlanDate`): đang `formatBookingDate(value, true) + " UTC"`. Đổi sang helper, giữ tên export (hơn 10 chỗ gọi ở `TransportPlanGeneral`, `TransportOverview`, `TransportPlansTable`…, không phải sửa).
  - `components/ApprovedBookingsTable.tsx:138`: `formatBookingDate(approvedAt, true)` không nhãn (nhóm C) → helper.
  - `format.ts:3-9` (`toLocalDateTime`), `components/TransportPlanMetadataForm.tsx:202`, `:288`: ô giờ kế hoạch nhập **giờ máy**, gửi `new Date(...).toISOString()` (`transport-plan.form.ts:50-51,75,77`) → đúng R3. Giữ câu ghi chú "Dates use your local time zone and are submitted in UTC", thêm dòng xem trước `= 08:00 UTC` dưới mỗi ô.
- **Route view (nhóm C, thiếu nhãn):**
  - `components/RouteSegmentList.tsx:49,54,65,70,173` (giờ dự kiến và thực tế của chặng)
  - `components/RoutePlanOverview.tsx:69,77` (giờ khởi hành, đến dự kiến)
  - `components/RouteLegalReview.tsx:43` (`reviewedAt`)

  → đổi sang `<DateTimeUtc compact>`. Giờ chặng là thông tin điều phối, rất dễ bị đọc nhầm.
- **Route view (nhập):** `components/emergency/BackupActivationRequestDialog.tsx:50-53` (`newEstimatedArrivalAt`, `datetime-local`): **đã kiểm**, `emergency-form.ts:41` gửi `new Date(...).toISOString()` → đúng R3. Chỉ thêm dòng xem trước UTC; câu ghi chú ở `:203` ("local time zone") giữ.

<a id="utc-d5"></a>

#### UTC-D5 · Hóa đơn: phần xem

`features/invoice` dùng chung một thư mục; phần xem là của Dương.

- **File và hàm:**
  - `invoice/utils.ts:18-24` hàm `invoiceDate`: dùng `date-fns` `format(parseISO(value), …)` → **giờ máy, không nhãn** (nhóm B). Đổi: ngày thuần (`value.length === 10`) giữ nguyên (R4), thời điểm thì dùng helper.
  - Nơi gọi: `InvoiceTable.tsx:162,165`, `pages/InvoiceDetailPage.tsx:123-125`, `InvoiceDetailSections.tsx:47-70,221,224`, `IssueInvoiceDialog.tsx:130` (`dueDate`).
  - `components/InvoiceStatusHistory.tsx:147-151`: `format(parseISO(event.changedAt), "dd MMM yyyy, HH:mm:ss")` → giờ máy → `<DateTimeUtc>`; giữ `dateTime={event.changedAt}` của thẻ `<time>`.
- **Lưu ý:** `dueDate` nay là instant `...Z` (có giờ). Hạn thanh toán là thông tin pháp lý nên bắt buộc hiện UTC có nhãn.

<a id="utc-d6"></a>

#### UTC-D6 · Financial report (nhóm A)

`financial-report` là feature của Dương theo Flow 6.

- `financial-report/presentation.ts:53-62` (`financialTime`: `dateStyle: "medium", timeStyle: "medium"`, **giờ máy**, không nhãn) → `formatUtcDateTime`.
- `management-report/presentation.ts:52-56` đã UTC có nhãn, giữ.

---

<a id="utc-uyen"></a>

### 10.7 Uyên

<a id="utc-u1"></a>

#### UTC-U1 · Fleet: "hôm nay" phải là ngày UTC (R5, quan trọng nhất)

- **File:** `fleet/utils.ts:8-10` (`todayIso()` = `format(new Date(), "yyyy-MM-dd")`, **giờ máy**), dùng ở `fleet/schemas.ts:25` (`value > todayIso()` → "must be in the future" cho hạn giấy tờ xe).
- **Lỗi thực tế:** 05:00 sáng ở Việt Nam, ngày UTC vẫn là hôm qua, BE tính "hạn giấy tờ phải sau hôm nay (UTC)" khác FE → FE cho qua một ngày mà BE từ chối (hoặc ngược lại).
- **Việc:**
  1. `todayIso()` → `todayUtc()` từ helper.
  2. Thông báo lỗi ghi rõ: `… must be in the future (UTC date).`
  3. `fleet/utils.ts:13-17` `computeExpiryStatus` (chỉ mock) lấy `now.getFullYear/getMonth/getDate` giờ máy → đổi sang `getUTC*` cho khớp BE.
- **Kiểm:** chọn hạn giấy tờ đúng ngày UTC hôm nay lúc 05:00 giờ Việt Nam → FE chặn trước khi gửi, không chờ `400` từ BE.

<a id="utc-u2"></a>

#### UTC-U2 · Handover (nhóm A)

- **File:** `handover/utils.ts:72-91` (hai formatter `Intl.DateTimeFormat("en-GB")` giờ máy), dùng ở `HandoverTable.tsx:51` (cột "PLANNED AT") và `RecordSummary.tsx:31`.
- **Việc:**
  1. Hai formatter → helper.
  2. `components/StartForm.tsx:186` ô `datetime-local` "Planned at": thêm dòng xem trước `= 08:00 UTC`. Gửi qua `toIso` (`:29`, `:83`) đã đúng R3, không sửa.
  3. `StartForm.tsx:65-71` so ngày dự kiến với hôm nay bằng `getFullYear()` giờ máy: đổi sang so theo UTC.

<a id="utc-u3"></a>

#### UTC-U3 · Live tracking (nhóm A)

- **File:** `live-tracking/lib/format.ts:1,2,20,23-27` (`clock`, `clockWithSeconds`, `dateTime`, `formatDateTime`, giờ máy, không nhãn).
- **Việc:** nhãn giờ trên bản đồ ("cập nhật lúc 08:04") phải có `UTC`. Chỗ hẹp dùng `<DateTimeUtc compact>` (giờ máy trong `title`). Giờ GPS do máy chủ gửi nên dùng UTC làm chuẩn.

<a id="utc-u4"></a>

#### UTC-U4 · Incident management, notification (nhóm A)

- **File:** `incident-management/utils.ts:1-9` (`formatDateTime`, `formatDate`, `formatTime`, giờ máy), `notification/utils.ts:56-63` (`formatNotificationTime`: tính "hôm nay" theo `getFullYear/getMonth/getDate` giờ máy rồi in giờ hoặc ngày).
- **Nơi dùng `incident-management`:** `IncidentInfoPanels.tsx:42,43,66,76`, `IncidentDetailPage.tsx:54`, `ResolveIncidentDialog.tsx:114`, `IncidentHoldNotice.tsx:35`, `IncidentTimeline.tsx:43`, `slots.tsx:81`, và **`IncidentTable.tsx:132-133`, `IncidentCardList.tsx:50`** (hai chỗ này tách ngày và giờ thành hai dòng nên giờ `formatTime` phải mang nhãn `UTC`).
- **Việc:**
  1. Ba hàm trong `incident-management/utils.ts` đổi bên trong sang helper; nơi gọi không phải sửa. Giữ `timeAgo` (dùng `serverTime`, không phụ thuộc múi giờ).
  2. `formatNotificationTime`: dùng ngày UTC để quyết định "hôm nay hay ngày khác", in giờ/ngày bằng `formatUtcTime` / `formatUtcDate`, giờ máy trong `title`. Dùng ở `alerts/AlertsDrawer.tsx:71`.

<a id="utc-u5"></a>

#### UTC-U5 · Booking, accounts (nhóm C, và dọn dẹp cuối)

- **Chỗ gọi nhóm C trong phần của Uyên:**
  - `booking/pages/BookingDetailsPage.tsx:190,191,303,304,305` (`createdAt`, `updatedAt`, `approvedAt`, `rejectedAt`, `cancelledAt`) → helper.
  - `booking/components/BookingHistoryDialog.tsx:49` → helper.
  - `booking/components/BookingTable.tsx:162`: in `formatBookingTime(requestedDepartureDate)` mà **ngày khởi hành là ngày thuần** (không có giờ) nên cột luôn ra `00:00`, vô nghĩa. **Xóa dòng này**. `:184` (`createdAt`) giữ giờ, dùng helper.
  - `accounts/components/UserAccountsTable.tsx:200`: cột có tiêu đề "CREATED AT (UTC)" nên đúng; để nguyên.
- **Dọn dẹp cuối (sau khi Khuyên, Dương xong phần của họ):** xóa tham số `includeTime` của `formatBookingDate` và `formatBookingTime`; những chỗ còn lại in giờ phải dùng helper. Bước này làm **sau cùng** để không in `UTC UTC` (xem [mục 10.4](#utc-nhom-loi)).
- **Đã đúng, giữ:** `booking/lib/departure-rule.ts` tính từ ngày UTC; `BookingFormPage.tsx:631` `min={departureRule.minDate}`; `booking/services.ts:65` `toUtcZ`.
- **Kèm (U-09, mục 6):** `DepartureDateGuide.tsx` và thông báo lỗi ngày khởi hành ghi rõ `Earliest departure (UTC date)`, vì từ 00:00 đến 07:00 ở Việt Nam mốc sớm nhất vẫn là ngày UTC của hôm qua.

<a id="utc-u6"></a>

#### UTC-U6 · Compliance catalog

- **File:** `compliance-catalog/utils.ts:60,64`, `template-utils.ts:35` (đã `timeZone: "UTC"`), `template-services.ts:89` (`toISOString().slice(0,10)` = ngày UTC, đúng).
- **Việc:** `utils.ts:64` chỉ in giờ (`hour:minute`) **không có nhãn `UTC`** (nhóm C) → `formatUtcTime`. Hai formatter ngày chuyển sang helper cho thống nhất.

<a id="utc-u7"></a>

#### UTC-U7 · Hóa đơn: phần tạo, và Claim

`features/invoice` chung thư mục; phần tạo (`invoice-compose`) và `claim` đều là của Uyên theo Flow 6.

- **File và hàm (nhóm B, giờ máy, không nhãn):**
  - `invoice/utils.ts:45-55`: `formatInvoiceDate` (`"MMMM dd, yyyy"`) và `formatInvoiceDateTime` (`"dd/MM/yyyy HH:mm"`) dùng `date-fns`. Ngày thuần giữ (R4); thời điểm → helper.
  - `invoice/components/IssueInvoiceDialog.tsx:31` (hàm cục bộ `day`) dùng ở `:118` ("Created on…", "Last updated…").
- **`claim` dùng chung `formatInvoiceDateTime`:** sửa hàm này một lần là xong phần lớn `claim` (16 chỗ: `ClaimDetailSections`, `ClaimProgress`, `ClaimTable`, `BookingClaimsSection`, `ClaimResolvePage`, `CustomerClaimDetailPage`, `CustomerClaimNewPage`, `ClaimBillingPanel`). **Ưu tiên `claimDeadline`** (`BookingClaimsSection.tsx:62`, `CustomerClaimNewPage.tsx:58`): hạn nộp khiếu nại là instant, hiện UTC có nhãn kèm giờ máy, nếu không Customer ở múi giờ khác sẽ tưởng còn hạn.
- **Ô nhập hạn thanh toán:** `invoice/utils.ts:64-75` (`splitDueDateTime`, `dueDateTimeToIso`), `schemas.ts:239,255`, `components/InvoiceFormDialog.tsx:264`. Người dùng chọn ngày và giờ **máy**, gửi `...Z` → đúng R3. Thêm dòng xem trước dưới ô: `Due at 16:59 UTC`. `todayIsoDate()` giữ giờ máy được vì so với ngày chọn bằng giờ máy; lỗi `Due date must not be in the past` do BE trả vẫn hiển thị ở ô hạn (đã có ở U-11, mục 6).

<a id="utc-u8"></a>

#### UTC-U8 · Personnel (nhóm B)

- **File:** `personnel/utils.ts:13-20` (`safeFormat` = `date-fns` `format(parseISO(value), …)`, giờ máy; `formatDateTime` `dd/MM/yyyy HH:mm`, `formatDate` `dd/MM/yyyy`).
- **Nơi dùng:** `Phase2AssignDialog.tsx:190`, `ScheduleConflictDialog.tsx:87,100`, `PersonnelAssignmentPanel.tsx:53,247`, `PersonnelUi.tsx:144`, `ReplaceSegmentDialog.tsx:168`.
- **Việc:** đổi hai hàm bên trong sang helper; nơi gọi không phải sửa. **Quan trọng ở `ScheduleConflictDialog`** (hiện khoảng giờ trùng lịch): hai người ở hai múi giờ đọc cùng một "xung đột" nhưng thấy giờ khác nhau, dễ cãi nhau. In giờ UTC làm chính.
- `personnel/utils.ts:131-133` so sánh khoảng thời gian bằng `new Date(...)` trên chuỗi có `Z`, đúng, không sửa.

---

<a id="utc-giao-dien"></a>

### 10.8 Giao diện đề xuất

**Khung 1 · Hiển thị một thời điểm** (`<DateTimeUtc>`; mọi nơi đang in `occurredAt`, `updatedAt`, `uploadedAt`…)

```
Đủ chỗ (chi tiết, timeline)            Chỗ hẹp (bảng, `compact`)
┌──────────────────────────────┐        ┌────────────────────────────┐
│ 08:00 UTC, 27 Oct 2026       │        │ 08:00 UTC, 27 Oct 2026     │
│ 15:00 GMT+7 (your time)      │        └────────────────────────────┘
└──────────────────────────────┘          rê chuột (title): 15:00 GMT+7 (your time)
  dòng 1: chữ thường, đậm vừa
  dòng 2: chữ nhỏ, màu nhạt
```

**Khung 2 · Ô nhập giờ máy có xem trước UTC** (incident-report, handover, transport-plan, route-view, invoice, payment)

```
Occurred at
┌───────────────────────────┐
│ 27/10/2026   15:00     ▾ │   ← giờ máy (datetime-local)
└───────────────────────────┘
 Your local time. Sent as 08:00 UTC, 27 Oct 2026
```

**Khung 3 · Lỗi luật ngày**

```
Expiry date
┌───────────────────────────┐
│ 2026-10-27                │
└───────────────────────────┘
 ⚠ Must be after today (UTC date: 27 Oct 2026).
```

---

<a id="utc-thu-tu"></a>

### 10.9 Thứ tự và cách kiểm

| Giai đoạn         | Việc                                                                                                   | Vì sao                                                    |
| ----------------- | ------------------------------------------------------------------------------------------------------ | --------------------------------------------------------- |
| **1. Làm trước**  | **UTC-K1** (helper). Song song: **UTC-U1** (fleet, chỉ cần `todayUtc`, viết tạm cũng được)              | Hai người kia chờ tên export; U1 là lỗi sai thật           |
| **2. Song song**  | Toàn bộ task còn lại, mỗi người trong feature của mình                                                  | Phần lớn chỉ đổi import và thêm nhãn, không phụ thuộc nhau |
| **3. Dọn dẹp**   | **UTC-U5** xóa tham số `includeTime`, sau khi Khuyên và Dương xong                                      | Tránh in `UTC UTC`                                        |
| **4. Rà cuối**    | Mỗi người chạy lệnh rà ở dưới trên thư mục của mình                                                     | Bảo đảm không sót                                         |

**Lệnh rà** (chạy trong `src/features/<feature-của-mình>`; mỗi dòng còn lại phải là số/tiền hoặc nằm ở mục 10.10):

```
grep -rnE "toLocale(Date|Time)?String|Intl\.DateTimeFormat\(|formatBookingDate\(.*true|formatBookingTime\(|from \"date-fns\"" . | grep -v "timeZone"
```

Dòng ra từ `date-fns` chỉ chấp nhận khi dùng để **tính** (cộng ngày, so sánh), không phải để **in** giờ.

**Kiểm tay (đổi múi giờ máy sang `America/Los_Angeles` rồi `Asia/Ho_Chi_Minh`):**

1. Mở một dossier có `uploadedAt`: dòng chính phải là giờ UTC giống hệt ở hai múi giờ, dòng phụ khác nhau.
2. Fleet: chọn hạn giấy tờ bằng đúng ngày UTC hôm nay lúc 05:00 giờ Việt Nam → FE báo lỗi "(UTC date)", không để BE trả `400`.
3. Báo sự cố xe: nhập 15:00 giờ máy → bắt request, `occurredAt` phải là `...08:00:00.000Z`.
4. Chụp một ảnh bằng chứng: dấu trên ảnh có chữ `UTC`.
5. Mở hóa đơn có `dueDate`, một khiếu nại có hạn nộp, và dialog xung đột lịch của personnel: giờ hiện UTC có nhãn.

---

<a id="utc-da-dung"></a>

### 10.10 Đã đúng, không cần sửa

| Chỗ                                                                                                                                                                  | Vì sao đúng                                                       |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| Mọi chỗ gửi `toISOString()`: `transport-plan.form.ts`, `route-view/emergency-form.ts:41`, `HealthLogPage`, `StartForm.toIso`, `dueDateTimeToIso`, `toPaymentTimestamp`, hai trang báo sự cố | R3                                                                |
| `booking/lib/departure-rule.ts`, `BookingFormPage.tsx:631`                                                                                                           | Mốc khởi hành theo ngày UTC, khớp BE                              |
| `booking/services.ts:65` `toUtcZ`                                                                                                                                    | Đổi `+00:00` thành `Z` cho `lastUpdatedAt`                        |
| `dossier/schemas.ts:42`, các `minDate` dossier, `authority/RecordAuthoritySubmissionDialog.tsx:53`                                                                    | Đã lấy ngày UTC                                                   |
| `management-report/*`, `accounts/*` ("CREATED AT (UTC)"), `booking/history/*`                                                                                         | Đã `timeZone: "UTC"` và có nhãn                                   |
| `personnel/utils.ts:131-133`, `incident-management` `timeAgo`                                                                                                        | So sánh/đo khoảng thời gian, không in giờ                         |
| `horse/utils/format-horse-date.ts`                                                                                                                                   | Ngày thuần, in đúng ngày nhận                                     |
| `Footer.tsx`, `LandingFooter.tsx`, `date-picker.tsx:45` (năm hiện tại)                                                                                               | Chỉ lấy năm, không ảnh hưởng                                      |
| Mock/fixture                                                                                                                                                         | Đã grep: không còn chuỗi giờ thiếu `Z` ngoài `src/Test.tsx`       |
