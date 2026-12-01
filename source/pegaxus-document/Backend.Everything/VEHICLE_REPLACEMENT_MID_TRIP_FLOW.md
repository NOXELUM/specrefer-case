# Đổi xe giữa chuyến khi xe gặp sự cố

> Ngày: 26/10/2026 · Dành cho: FE (soạn Use Case, API contract, màn hình) và BE
> Nguồn: `RoutePlanService/Vehicles.cs`, `IncidentService/CostCommands.cs`, `IncidentService/Reporting.cs`
> Test: `Pegaxus.Service.Test/RouteChange/RoutePlanMidTripVehicleChangeTests.cs`
> API chi tiết (request, response, lỗi): `api-contract/route-plan-change-vehicles.md`

## 1. Tóm tắt

Khi xe chở ngựa hỏng trên đường, luồng là:

1. Tài xế (hoặc hộ tống) **báo sự cố xe**.
2. Tài xế **gửi yêu cầu chi phí phát sinh loại `REPLACEMENT_VEHICLE`** (thuê xe thay thế) cho sự cố đó.
3. Route Coordinator (RC) **thấy yêu cầu**.
4. Logistics Manager (LM) **duyệt chi phí**.
5. RC vào Route Plan và **đổi phương tiện** cho chặng đang chạy và các chặng sau.

BE ép thứ tự: RC chỉ đổi xe được khi sự cố có ít nhất một chi phí `REPLACEMENT_VEHICLE` đã `APPROVED`. LM không duyệt lần thứ hai ở bước đổi xe; việc duyệt tiền chính là sự đồng ý của LM.

Không có bảng hay cột mới. `EmergencyCostRequest` đã có loại `REPLACEMENT_VEHICLE` từ trước (DBML v10, `emergency_cost_category`) và API đổi xe sẵn có được mở rộng.

## 2. Tác nhân

| Vai trò | Việc làm trong luồng |
|---|---|
| Tài xế / Hộ tống (`DRIVER`, `ESCORT`) được gán vào kế hoạch | Báo sự cố xe; gửi và hủy yêu cầu chi phí của chính mình |
| Route Coordinator (`FLEET_ROUTE_COORDINATOR`) | Xem mọi chi phí của Transport mình phụ trách; **đổi xe**; có thể tự gửi yêu cầu chi phí |
| Logistics Manager (`LOGISTICS_MANAGER`) | Duyệt hoặc từ chối chi phí; nhận thông báo khi xe bị đổi |

## 3. Luồng từng bước

| # | Ai | Việc | API | Kết quả |
|---|---|---|---|---|
| 1 | Tài xế / hộ tống | Báo sự cố xe: xe nào, loại sự cố, còn chạy được không, cần sửa/kéo/thay xe | `POST /api/v1/incidents/vehicle` | Sự cố `REPORTED`, có `VehicleIncidentDetail` (xe hỏng). Xe **chưa** bị khóa lúc báo cáo. Xe chỉ sang `OUT_OF_SERVICE` ở bước 4 khi LM duyệt chi phí `REPLACEMENT_VEHICLE` và sự cố báo `vehicleOperable = false` cùng `replacementVehicleRequired = true` |
| 2 | Tài xế / hộ tống | Gửi yêu cầu chi phí `category = REPLACEMENT_VEHICLE` | `POST /api/v1/incidents/{incidentReportId}/emergency-cost-requests` | Chi phí `PENDING`; mọi LM nhận thông báo `[YÊU CẦU DUYỆT CHI PHÍ KHẨN]` |
| 3 | RC | Thấy yêu cầu | `GET /api/v1/emergency-cost-requests?incidentReportId={id}` | Xem danh sách chi phí của sự cố |
| 4 | LM | Duyệt hoặc từ chối | `POST /api/v1/emergency-cost-requests/{id}/decision` | Chi phí `APPROVED` hoặc `REJECTED`; sự cố chuyển `PENDING`; người đề xuất nhận thông báo. Khi duyệt `REPLACEMENT_VEHICLE` cho xe không chạy được và cần xe thay thì xe sang `OUT_OF_SERVICE` |
| 5 | RC | Đổi xe | `PATCH /api/v1/route-plans/{routePlanId}/vehicles` (kèm `incidentReportId`) | Xe mới gán vào các chặng; xe hỏng được giải phóng hoặc đưa vào bảo trì; mọi người liên quan nhận thông báo |

Chi phí được duyệt và đổi xe là hai thao tác tách rời. BE không tự đổi xe khi LM duyệt, và không tự đổi trạng thái chi phí khi RC đổi xe.

## 4. Điều kiện để RC đổi xe thành công

Tất cả phải đúng, BE kiểm theo thứ tự này (lỗi đầu tiên gặp được trả về):

| Điều kiện | Lỗi nếu sai |
|---|---|
| Người gọi là RC | `403` |
| Route Plan trong URL đang `ACTIVE` | Nếu `CONFIRMED` thì chạy chế độ "trước khi khởi hành" (không dùng sự cố). Trạng thái khác: `409 INVALID_ROUTE_PLAN_STATUS` |
| Transport `IN_TRANSIT` | `409 TRANSPORT_NOT_IN_TRANSIT` |
| Có `incidentReportId` | `400 INCIDENT_REQUIRED` |
| `lastUpdatedAt` khớp Route Plan | `409 ROUTE_PLAN_MODIFIED` |
| Chặng chưa đến, chưa bị thay thế, không nằm trước điểm rẽ của BACKUP, không thuê ngoài | `422 SEGMENT_ALREADY_COMPLETED`, `422 SEGMENT_NOT_IN_ITINERARY`, `422 OUTSOURCED_SEGMENT` |
| Sự cố thuộc Transport này | `404 INCIDENT_NOT_FOUND` |
| Sự cố còn mở (`REPORTED` hoặc `PENDING`) | `422 INVALID_INCIDENT_STATUS` |
| Mọi xe bị gỡ đều là xe mà sự cố báo | `422 VEHICLE_NOT_IN_INCIDENT` |
| Sự cố có chi phí `REPLACEMENT_VEHICLE` đã `APPROVED` | `422 REPLACEMENT_COST_NOT_APPROVED` |
| Xe mới không nằm trong sự cố đang mở (`REPORTED`/`PENDING`) báo không chạy được | `422 VEHICLE_UNAVAILABLE` |
| Xe mới qua các kiểm tra khi lập kế hoạch (trạng thái, chặng phải là đường bộ, tải trọng, giấy tờ, lịch) | `422 VEHICLE_UNAVAILABLE`, `SEGMENT_REQUIRES_OUTSOURCING`, `VEHICLE_CAPACITY_EXCEEDED`, `VEHICLE_DOCUMENT_EXPIRED`, `409 VEHICLE_SCHEDULE_CONFLICT` |

Ghi chú:

- Một sự cố xe chỉ báo **một xe** (`VehicleIncidentDetail` một-một với sự cố). Muốn đổi thêm xe khác phải có sự cố riêng cho xe đó.
- Chi phí đã duyệt không bị "dùng hết": cùng sự cố có thể đổi xe nhiều lần (ví dụ đổi chặng đang chạy trước, đổi chặng sau sau).
- Chi phí không gắn với xe cụ thể (`EmergencyCostRequest` chỉ gắn với sự cố). BE không so khớp xe thuê với số tiền.
- Xe nội bộ (không tốn tiền) vẫn cần một yêu cầu chi phí `REPLACEMENT_VEHICLE` được duyệt để đổi. Nếu nghiệp vụ muốn bỏ ràng buộc này thì đó là một điều kiện có thể gỡ trong `EnsureIncidentAllowsReplacementAsync`.

## 5. Đổi những chặng nào

RC dùng `routePlanRouteId` (không dùng `sequenceNo` khi `ACTIVE`). Trong **một lần gọi** có thể đổi nhiều chặng, thuộc nhiều Route Plan của cùng kế hoạch vận chuyển:

| Chặng | Đổi được |
|---|---|
| Đang chạy | Có |
| Chưa khởi hành của Route Plan `ACTIVE` (PRIMARY, hoặc BACKUP / RETURN đã kích hoạt) | Có |
| Chặng của Route Plan BACKUP / RETURN `CONFIRMED` chưa kích hoạt | Có (nên đưa vào cùng lần gọi, xem mục 6) |
| Đã đến | Không |
| Đã bị thay thế hoặc nằm trước điểm rẽ của BACKUP | Không |

**Tự đổi theo các kế hoạch khác (luôn bật, không có cờ tắt).** Khi RC đổi xe, BE thay xe hỏng bằng xe mới ở mọi chặng chưa đến của cùng kế hoạch vận chuyển còn giữ xe đó (chặng của Route Plan `CONFIRMED` hoặc `ACTIVE`, trừ chặng BACKUP nằm trước điểm rẽ), kể cả BACKUP/RETURN `CONFIRMED` chưa kích hoạt. Các chặng này qua đúng các kiểm tra xe như chặng RC chọn; một chặng không hợp lệ thì cả lần gọi thất bại. Muốn một chặng BACKUP/RETURN dùng xe khác thì RC liệt kê chặng đó trong request với xe riêng (không bị tự đổi đè). Nếu cùng một xe bị thay bằng các xe khác nhau và còn chặng chưa liệt kê giữ xe đó thì báo `422 AMBIGUOUS_REPLACEMENT`. Response trả `appliedSegmentIds`. BACKUP còn giữ xe hỏng (`OUT_OF_SERVICE`/`MAINTENANCE`) sẽ bị `422 VEHICLE_UNAVAILABLE` khi kích hoạt, nên việc tự đổi theo giúp RC không phải quay lại đổi BACKUP.

Khi BACKUP hoặc RETURN đã kích hoạt, route đang chạy là kết hợp của các Route Plan. FE chọn chặng theo `routePlanRouteId` lấy từ chi tiết các Route Plan (`GET /api/v1/route-plans/{id}`), nên chặng nào thuộc plan nào không cần FE tự suy luận. Route Plan trong URL chỉ là plan mà FE đang mở (phải `ACTIVE`), còn việc đổi áp dụng cho các chặng được liệt kê.

## 6. Trạng thái xe sau khi đổi

| Xe | Điều kiện | Trạng thái sau |
|---|---|---|
| Xe mới | Gán vào chặng đang chạy | `IN_USE` |
| Xe mới | Chỉ gán vào chặng chưa khởi hành | `ASSIGNED` (đang `AVAILABLE`); giữ nguyên nếu đã `ASSIGNED` hoặc `IN_USE` |
| Xe hỏng bị gỡ, đang `IN_USE` | Sự cố có `repairRequired`, `towingRequired` hoặc `vehicleOperable = false` | `MAINTENANCE` |
| Xe hỏng bị gỡ, đang `IN_USE` | Sự cố không cần sửa, kéo; xe còn chạy được | `AVAILABLE` |
| Xe bị gỡ, đang `ASSIGNED` | Không còn nơi nào giữ | `AVAILABLE` |
| Xe bị gỡ, đang `OUT_OF_SERVICE` | Xe đã bị khóa khi LM duyệt chi phí `REPLACEMENT_VEHICLE` (sự cố báo `vehicleOperable = false` + `replacementVehicleRequired = true`) | Giữ `OUT_OF_SERVICE` (bộ phận xe tự xử lý) |
| Xe bị gỡ nhưng vẫn còn trong chặng chưa đến của Route Plan `CONFIRMED`/`ACTIVE` khác | Xe hỏng còn nằm trong chặng của kế hoạch vận chuyển khác | Giữ nguyên trạng thái |

Hai danh sách trong response cho FE biết kết quả: `releasedVehicleIds` (về `AVAILABLE`), `maintenanceVehicleIds` (sang `MAINTENANCE`).

Xe mới đang `IN_USE` ở **chuyến khác** không được gán vào **bất kỳ chặng nào** khi đổi giữa chuyến (`422 VEHICLE_UNAVAILABLE`), kể cả chặng sau và chặng BACKUP/RETURN tự đổi theo: sự cố cần xe ngay, xe đang chạy chuyến khác chưa chắc về kịp. Xe `IN_USE` đang đi cùng Transport này thì được (ví dụ đoàn nhiều xe hoán đổi). Xe `ASSIGNED` cho chuyến sau vẫn được nếu lịch không giao. Luật này chỉ áp cho chế độ `ACTIVE`; khi lập kế hoạch hoặc đổi xe trước khi khởi hành, xe `IN_USE` vẫn được gán nếu lịch không giao.

## 7. Thông báo

| Người nhận | Khi nào | Nội dung | Ưu tiên |
|---|---|---|---|
| Mọi LM | Tài xế gửi yêu cầu chi phí | `[YÊU CẦU DUYỆT CHI PHÍ KHẨN]` | `HIGH` |
| Người đề xuất chi phí | LM duyệt / từ chối | `[CHI PHÍ ĐÃ ĐƯỢC DUYỆT]` hoặc "Emergency cost request rejected" | `HIGH` |
| Nhân viên của kế hoạch vận chuyển, tài xế và hộ tống của các chặng bị đổi, mọi LM đang hoạt động (trừ RC đang thao tác) | RC đổi xe giữa chuyến | "Route plan vehicles changed" kèm lý do | `URGENT` |

Lưu ý cho FE: BE **không** gửi thông báo riêng cho RC khi chi phí thay xe được duyệt (chỉ người đề xuất nhận). Nếu tài xế là người đề xuất thì RC cần thấy trạng thái qua danh sách `GET /emergency-cost-requests?incidentReportId=...` hoặc làm mới trang chi tiết sự cố. Nên hiện huy hiệu "Đã duyệt, chờ đổi xe" trên màn sự cố của RC.

## 8. Gợi ý Use Case

### UC: Đổi xe giữa chuyến (RC)

| Mục | Nội dung |
|---|---|
| Tác nhân chính | Route Coordinator |
| Tác nhân phụ | Tài xế/hộ tống (đã báo sự cố, đề xuất chi phí), Logistics Manager (duyệt chi phí) |
| Tiền điều kiện | Transport `IN_TRANSIT`; Route Plan `ACTIVE`; có sự cố xe còn mở của Transport; sự cố có chi phí `REPLACEMENT_VEHICLE` `APPROVED`; còn xe phù hợp để thay |
| Hậu điều kiện | Các chặng chọn có danh sách xe mới; xe hỏng được giải phóng hoặc đưa vào bảo trì; audit `ROUTE_PLAN_VEHICLES_CHANGED` được ghi; thông báo `URGENT` đã gửi |

Luồng chính:

1. RC mở sự cố xe, thấy chi phí thuê xe thay thế đã được duyệt.
2. RC chọn "Đổi xe".
3. Hệ thống liệt kê các chặng chưa đến (kể cả chặng của BACKUP/RETURN đã `CONFIRMED`) và xe hiện đang gán cho từng chặng.
4. RC chọn các chặng cần đổi và chọn xe mới cho từng chặng (từ `GET /vehicles`). BACKUP/RETURN tự đổi theo.
5. RC nhập lý do và xác nhận.
6. Hệ thống đổi xe, cập nhật trạng thái xe, ghi audit, gửi thông báo.
7. Hệ thống hiển thị kết quả: xe được giải phóng, xe đưa vào bảo trì.

Luồng thay thế:

| Mã | Tình huống | Xử lý |
|---|---|---|
| ALT-1 | Chi phí chưa duyệt (`PENDING`), bị từ chối hoặc đã hủy | Chặn nút hoặc báo `REPLACEMENT_COST_NOT_APPROVED`; hướng dẫn chờ LM duyệt hoặc tạo yêu cầu mới |
| ALT-2 | Sự cố đã `RESOLVED`/`CANCELLED` | Báo `INVALID_INCIDENT_STATUS` |
| ALT-3 | Xe mới không đạt (trạng thái, tải trọng, giấy tờ, trùng lịch) | Hiện lỗi `VEHICLE_*` tương ứng, cho chọn xe khác |
| ALT-4 | Người khác vừa sửa Route Plan | `ROUTE_PLAN_MODIFIED`: tải lại và thử lại |
| ALT-5 | Chặng đã đến hoặc không còn trong lộ trình | `SEGMENT_ALREADY_COMPLETED` / `SEGMENT_NOT_IN_ITINERARY`: tải lại danh sách chặng |
| ALT-6 | Xe cần gỡ không phải xe sự cố báo | `VEHICLE_NOT_IN_INCIDENT`: chỉ được thay xe mà sự cố ghi nhận |

### UC liên quan đã có sẵn (chỉ tham chiếu)

- Báo sự cố xe (UC-55), đề xuất chi phí khẩn cấp (UC-59), duyệt chi phí khẩn cấp (UC-61) trong `use-case/use-case-details/flow5/`.

## 9. Màn hình FE cần chỉnh

| Màn | Việc |
|---|---|
| Chi tiết sự cố (RC) | Hiện chi phí `REPLACEMENT_VEHICLE` và trạng thái; nút "Đổi xe" khi sự cố còn mở và có chi phí đó `APPROVED` |
| Chi tiết Route Plan (RC) | Nút "Đổi xe" khi Route Plan `ACTIVE`; hộp chọn chặng (theo `routePlanRouteId`) và xe |
| Hộp chọn xe | `GET /vehicles` với ngày của chặng và `transportPlanId`; hiện cả xe `IN_USE` (BE sẽ chặn nếu không hợp lệ) |
| Gửi chi phí (tài xế/hộ tống) | Cho chọn `category = REPLACEMENT_VEHICLE` (đã có trong enum FE `shared/constants/incident.ts`) |
| Hàng đợi duyệt chi phí (LM) | Không đổi; chi phí `REPLACEMENT_VEHICLE` đã có nhãn "Replacement Vehicle" |
| Kiểu dữ liệu | `VehicleStatus` ở `features/route-plan/types.ts` đang thiếu `IN_USE`; cần thêm |

## 10. Kịch bản mẫu

Chuyến X đang ở chặng 2, xe V1 chết máy. BACKUP đã `CONFIRMED` và cũng dùng V1.

1. Tài xế `POST /incidents/vehicle` → sự cố `INC-1`, V1 vẫn `IN_USE` (chưa bị khóa).
2. Tài xế `POST /incidents/INC-1/emergency-cost-requests` với `category = REPLACEMENT_VEHICLE`, `requestedAmount = 30000000` → `ECR-1 PENDING`.
3. RC thấy `ECR-1`. Thử đổi xe ngay → `422 REPLACEMENT_COST_NOT_APPROVED`.
4. LM `POST /emergency-cost-requests/{id}/decision` `{ "decision": "APPROVE", "lastUpdatedAt": "..." }` → `APPROVED`. V1 sang `OUT_OF_SERVICE` vì sự cố báo xe không chạy được và cần xe thay.
5. RC `PATCH /route-plans/{RP-ACTIVE}/vehicles`:

```json
{
  "lastUpdatedAt": "2030-01-02T09:30:00Z",
  "reason": "Xe V1 chết máy, thuê xe V2",
  "incidentReportId": "<INC-1>",
  "segments": [
    { "routePlanRouteId": "<chặng 2 của plan ACTIVE>", "vehicleIds": ["<V2>"] }
  ]
}
```

6. Kết quả: V2 `IN_USE` (chặng 2 đang chạy); chặng 2 của BACKUP `CONFIRMED` cũng chuyển sang V2 (`appliedSegmentIds` có id chặng đó); V1 vẫn `OUT_OF_SERVICE` (đã hỏng, không đổi); thông báo `URGENT` tới tài xế, hộ tống, LM, TS.

Nếu RC muốn BACKUP dùng xe khác V2, RC liệt kê chặng 2 của BACKUP trong `segments` với xe riêng; khi đó chặng này không bị tự đổi.

## 11. Chưa nằm trong phạm vi

- **Biên bản bàn giao khi đổi xe giữa chuyến.** Cùng tài xế nên loại `TRANSFER` không dùng được (`HANDOVER_NOT_REQUIRED`); hiện chỉ loại `OTHER` phù hợp. Cần quyết định nghiệp vụ riêng.
- Tự động đổi tài xế/hộ tống cùng lúc. API chỉ đổi xe.
- Tự gắn chi phí `REPLACEMENT_VEHICLE` với xe cụ thể, hoặc tự gửi thông báo riêng cho RC khi LM duyệt.
- Liên kết "một lần duyệt = một lần đổi". Một chi phí đã duyệt dùng cho nhiều lần đổi.
- Đổi xe khi Transport không `IN_TRANSIT`: đã `PICKUP` rồi mới dùng chế độ này; trước đó dùng chế độ `CONFIRMED` (không cần sự cố).
