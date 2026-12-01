# API đổi xe của Route Plan

> Ngày: 26/10/2026 · Nguồn: code BE `RoutePlanService/Vehicles.cs`, `RoutePlansController.cs`
> Hai chế độ: **trước khi khởi hành** (Route Plan `CONFIRMED`) và **giữa chuyến sau sự cố** (Route Plan `ACTIVE`).
> Luồng nghiệp vụ giữa chuyến (sự cố, chi phí, duyệt, đổi xe): xem `Backend.Everything/VEHICLE_REPLACEMENT_MID_TRIP_FLOW.md`.

## 1. Bối cảnh

**Trước khi khởi hành.** Sau khi TS duyệt pháp lý (RP7), Route Plan chuyển `CONFIRMED` và bị khóa: `PUT /route-plans/{id}` chỉ cho sửa khi `DRAFT`. Ví dụ điển hình: xe X được gán trước cho chuyến B trong lúc còn chạy chuyến A, A trễ nên tới giờ `PICKUP` của B xe X chưa về (biên bản `PICKUP` bị chặn `VEHICLE_STILL_ON_ANOTHER_TRIP`). RC cần đổi B sang xe Y.

**Giữa chuyến.** Xe hỏng trên đường, tài xế báo sự cố, Logistics Manager (LM) duyệt chi phí thuê xe thay thế, RC đổi xe cho chặng đang chạy và các chặng sau.

## 2. Endpoint

| | |
|---|---|
| Method / URL | `PATCH /api/v1/route-plans/{routePlanId}/vehicles` |
| Auth | Bearer token của **Route Coordinator** (`FLEET_ROUTE_COORDINATOR`). Vai trò khác nhận `403` |
| Chế độ trước khi khởi hành | Route Plan là `PRIMARY` và đang `CONFIRMED` |
| Chế độ giữa chuyến | Route Plan (loại nào cũng được) đang `ACTIVE` và Transport đang `IN_TRANSIT` |

BE chọn chế độ theo trạng thái của Route Plan trong URL. FE không gửi cờ chế độ.

Path:

| Tham số | Kiểu | Ghi chú |
|---|---|---|
| `routePlanId` | uuid | Id của Route Plan. Giữa chuyến: dùng Route Plan đang `ACTIVE` mà FE đang mở |

## 3. Request body

Trước khi khởi hành:

```json
{
  "lastUpdatedAt": "2030-01-02T09:30:00Z",
  "reason": "Xe X chưa về từ chuyến A",
  "segments": [
    { "sequenceNo": 2, "vehicleIds": ["3f1c0d52-8a41-4c7e-9b1a-2d6e5f7a8b90"] }
  ]
}
```

Giữa chuyến:

```json
{
  "lastUpdatedAt": "2030-01-02T09:30:00Z",
  "reason": "Xe chết máy tại km 120",
  "incidentReportId": "c7d1e5a2-3b4f-4a60-9e8d-1f2a3b4c5d6e",
  "segments": [
    { "routePlanRouteId": "5a6b7c8d-9e0f-4a1b-8c2d-3e4f5a6b7c8d", "vehicleIds": ["3f1c0d52-8a41-4c7e-9b1a-2d6e5f7a8b90"] },
    { "routePlanRouteId": "6b7c8d9e-0f1a-4b2c-9d3e-4f5a6b7c8d9e", "vehicleIds": ["3f1c0d52-8a41-4c7e-9b1a-2d6e5f7a8b90"] }
  ]
}
```

| Trường | Kiểu | Bắt buộc | Ghi chú |
|---|---|---|---|
| `lastUpdatedAt` | datetime (ISO 8601) | có | `updatedAt` của Route Plan trong URL lúc FE tải; dùng chống ghi đè |
| `reason` | string | có | Lý do đổi xe; ghi vào audit và thông báo |
| `incidentReportId` | uuid | **bắt buộc khi Route Plan `ACTIVE`**; không được gửi khi `CONFIRMED` | Sự cố của chính Transport này |
| `segments` | array | có, ≥ 1 phần tử | Mỗi chặng chỉ xuất hiện 1 lần |
| `segments[].sequenceNo` | int | một trong hai | Số thứ tự chặng trong Route Plan của URL. **Chỉ dùng khi `CONFIRMED`**; khi `ACTIVE` bị từ chối `400` |
| `segments[].routePlanRouteId` | uuid | một trong hai | Id chặng. Dùng được ở cả hai chế độ; chặng có thể thuộc bất kỳ Route Plan nào của cùng kế hoạch vận chuyển (ví dụ BACKUP/RETURN `CONFIRMED`) |
| `segments[].vehicleIds` | uuid[] | có, ≥ 1 phần tử | **Thay toàn bộ** danh sách xe của chặng đó (trùng id sẽ được gộp) |

Mỗi phần tử `segments` phải có đúng một trong `sequenceNo` hoặc `routePlanRouteId`. Chặng không có trong `segments` giữ nguyên xe.

### Chặng nào đổi được khi `ACTIVE`

| Chặng | Đổi được? |
|---|---|
| Đang chạy (đã `ActualDepartureAt`, chưa `ActualArrivalAt`) | Có |
| Chưa khởi hành của Route Plan `ACTIVE` (PRIMARY, BACKUP hoặc RETURN đã kích hoạt) | Có |
| Chặng của Route Plan BACKUP hoặc RETURN đang `CONFIRMED` (chưa kích hoạt) | Có, trong cùng một lần gọi |
| Chặng đã đến (`ActualArrivalAt`) | Không: `422 SEGMENT_ALREADY_COMPLETED` |
| Chặng đã bị thay thế (`supersededAt`), hoặc chặng của Route Plan BACKUP nằm trước điểm rẽ (không bao giờ chạy) | Không: `422 SEGMENT_NOT_IN_ITINERARY` |
| Chặng thuê ngoài | Không: `422 OUTSOURCED_SEGMENT` |
| Route Plan `DRAFT`, `COMPLETED`, `CANCELLED`... | Không: `409 INVALID_ROUTE_PLAN_STATUS` |

### Tự đổi theo (luôn bật)

Khi RC đổi xe cho PRIMARY, các Route Plan khác của cùng kế hoạch vận chuyển (BACKUP, RETURN) có thể vẫn giữ xe cũ. BE luôn tự thay xe cũ bằng xe mới ở mọi chặng khác **cùng kế hoạch vận chuyển** còn giữ xe đó, ngoài các chặng đã liệt kê trong `segments` (không có cờ tắt, vì xe hỏng thì mọi chặng còn dùng nó đều phải đổi):

- Chỉ áp dụng cho chặng thuộc Route Plan `CONFIRMED` hoặc `ACTIVE`, chưa đến, chưa bị thay thế, và không nằm trước điểm rẽ của BACKUP. Gồm cả chặng khác của chính Route Plan trong URL còn giữ xe đó.
- Chỉ thay đúng xe bị gỡ; các xe khác trong chặng giữ nguyên.
- Áp dụng cả khi Route Plan `CONFIRMED` và khi `ACTIVE`.
- Muốn một chặng BACKUP/RETURN dùng xe khác: liệt kê chặng đó trong `segments` bằng `routePlanRouteId` với xe riêng. Chặng đã liệt kê không bị tự đổi đè.
- Mỗi chặng được tự đổi qua đúng các kiểm tra xe như chặng RC liệt kê (trạng thái, loại, tải trọng, giấy tờ, lịch). Một chặng không hợp lệ thì **cả lần gọi thất bại**, không đổi gì.
- Không đụng kế hoạch vận chuyển của chuyến khác dù cùng dùng xe đó.
- Nếu cùng một xe bị gỡ ở nhiều chặng RC liệt kê nhưng được thay bằng các xe khác nhau (A→B ở chặng 2, A→C ở chặng 3), và còn chặng chưa liệt kê đang giữ xe A, thì trả `422 AMBIGUOUS_REPLACEMENT`. Khi đó RC liệt kê tường minh các chặng còn lại. Liệt kê hết thì không lỗi.
- Xe bị gỡ mà không có xe thay (ví dụ `[A, B]` thành `[B]`), hoặc xe vẫn còn ở một chặng RC liệt kê, thì không áp dụng sang chặng khác.
- Id các chặng được tự đổi trả về trong `appliedSegmentIds`.

## 4. Response thành công `200`

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Route plan vehicles changed successfully",
  "value": {
    "routePlanId": "9b2e4a10-6c3d-4e8f-a1b2-7d9c0e5f3a21",
    "status": "ACTIVE",
    "releasedVehicleIds": ["a41d77c9-0b5e-4f23-8c6a-1e9d3b7f5a02"],
    "maintenanceVehicleIds": [],
    "appliedSegmentIds": [],
    "updatedAt": "2030-01-02T09:45:12Z"
  },
  "traceId": "00-...",
  "timestamp": "2030-01-02T09:45:12Z"
}
```

| Trường `value` | Kiểu | Ghi chú |
|---|---|---|
| `routePlanId` | uuid | |
| `status` | string | Trạng thái Route Plan trong URL, không đổi (`CONFIRMED` hoặc `ACTIVE`) |
| `releasedVehicleIds` | uuid[] | Xe cũ đã về `AVAILABLE`. Rỗng nếu không xe nào được trả |
| `maintenanceVehicleIds` | uuid[] | Xe cũ đã sang `MAINTENANCE` (chỉ giữa chuyến, khi sự cố ghi cần sửa, kéo xe hoặc xe không chạy được). Rỗng nếu không có |
| `appliedSegmentIds` | uuid[] | Các chặng được tự đổi theo (không gồm chặng RC liệt kê). Rỗng nếu không có chặng nào |
| `updatedAt` | datetime | Phiên bản mới; FE nên tải lại chi tiết Route Plan |

## 5. Lỗi

Body lỗi theo envelope chung của API (có `errorCode`).

| HTTP | `errorCode` | Khi nào |
|---|---|---|
| 400 | (không mã) | Thiếu `lastUpdatedAt` hoặc `reason`; `segments` rỗng; `vehicleIds` rỗng; phần tử thiếu hoặc thừa selector (`sequenceNo`/`routePlanRouteId`); trùng chặng; chặng không tồn tại; dùng `sequenceNo` khi `ACTIVE` |
| 400 | `INCIDENT_REQUIRED` | Route Plan `ACTIVE` mà không có `incidentReportId` |
| 400 | `VALIDATION_ERROR` | Gửi `incidentReportId` khi Route Plan `CONFIRMED` |
| 403 | | Không phải Route Coordinator |
| 404 | `ROUTE_PLAN_NOT_FOUND` | Không có Route Plan |
| 404 | `INCIDENT_NOT_FOUND` | Không có sự cố, hoặc sự cố thuộc Transport khác |
| 404 | `VEHICLE_NOT_FOUND` | Xe không tồn tại hoặc đã xóa |
| 409 | `INVALID_ROUTE_PLAN_STATUS` | Route Plan không phải `CONFIRMED`/`ACTIVE` (hoặc chặng thuộc Route Plan không còn hiệu lực) |
| 409 | `INVALID_ROUTE_PLAN_TYPE` | Khi `CONFIRMED`: không phải `PRIMARY` |
| 409 | `TRANSPORT_NOT_IN_TRANSIT` | Route Plan `ACTIVE` nhưng Transport không `IN_TRANSIT` |
| 409 | `ROUTE_PLAN_MODIFIED` | `lastUpdatedAt` đã cũ; FE tải lại rồi thử lại |
| 409 | `VEHICLE_SCHEDULE_CONFLICT` | Xe mới trùng lịch với kế hoạch vận chuyển khác, hoặc chặng của kế hoạch khác đã khởi hành nhưng quá giờ đến dự kiến mà chưa đến |
| 409 | `SEGMENT_TIMES_MISSING` | Chặng thiếu giờ khởi hành hoặc đến dự kiến |
| 422 | `AMBIGUOUS_REPLACEMENT` | Một xe bị gỡ được thay bằng các xe khác nhau ở các chặng liệt kê, mà còn chặng chưa liệt kê đang giữ xe đó |
| 422 | `INVALID_INCIDENT_STATUS` | Sự cố đã `RESOLVED` hoặc `CANCELLED` |
| 422 | `VEHICLE_NOT_IN_INCIDENT` | Có xe bị gỡ mà sự cố không báo xe đó (`VehicleIncidentDetail`) |
| 422 | `REPLACEMENT_COST_NOT_APPROVED` | Sự cố chưa có chi phí `REPLACEMENT_VEHICLE` nào ở trạng thái `APPROVED` |
| 422 | `SEGMENT_ALREADY_COMPLETED` | Chặng đã đến |
| 422 | `SEGMENT_NOT_IN_ITINERARY` | Chặng đã bị thay thế hoặc nằm trước điểm rẽ của Route Plan BACKUP |
| 422 | `VEHICLE_UNAVAILABLE` | Trạng thái xe mới không phải `AVAILABLE`, `ASSIGNED` hoặc `IN_USE`. Khi Route Plan `ACTIVE`: xe `IN_USE` mà không đang đi cùng Transport này bị từ chối ở mọi chặng được đổi (kể cả chặng sau và chặng tự đổi theo) |
| 422 | `SEGMENT_REQUIRES_OUTSOURCING` | Chặng `SEA`/`AIR` không nhận xe nội bộ (đội xe nội bộ chỉ có xe đường bộ), phải thuê ngoài |
| 422 | `VEHICLE_CAPACITY_EXCEEDED` | Tổng tải trọng xe thấp hơn số ngựa của booking |
| 422 | `VEHICLE_DOCUMENT_EXPIRED` | Đăng ký hoặc bảo hiểm hết hạn trước ngày khởi hành |
| 422 | `OUTSOURCED_SEGMENT` | Chặng thuê ngoài không dùng xe nội bộ |

## 6. Hành vi phía BE

1. Kiểm xe mới bằng đúng các quy tắc khi lập kế hoạch: trạng thái, chặng phải là đường bộ, tải trọng, giấy tờ còn hạn, không trùng lịch với kế hoạch vận chuyển khác (các chặng cùng `TransportPlan` không tính là trùng). Với chặng đang chạy mà quá giờ đến dự kiến, khoảng giờ tính tới hiện tại.
2. **Giữa chuyến**, thêm các kiểm tra sự cố (theo thứ tự): sự cố tồn tại và thuộc Transport này, còn mở (`REPORTED`/`PENDING`), mọi xe bị gỡ đều là xe sự cố báo, sự cố có chi phí `REPLACEMENT_VEHICLE` đã `APPROVED`. Một chi phí đã duyệt dùng được cho nhiều lần đổi của cùng sự cố.
3. Xe mới: `AVAILABLE` chuyển `ASSIGNED`; nếu được gán vào chặng đang chạy thì chuyển `IN_USE` (xe `ASSIGNED` cũng lên `IN_USE`). Xe đang `IN_USE` giữ nguyên.
4. Xe cũ bị gỡ, **nếu không còn chặng chưa đến nào của Route Plan `CONFIRMED`/`ACTIVE` khác (hoặc chặng không bị đổi) giữ nó**:
   - `ASSIGNED` → `AVAILABLE` (vào `releasedVehicleIds`).
   - Giữa chuyến, `IN_USE` → `MAINTENANCE` nếu `VehicleIncidentDetail` có `repairRequired`, `towingRequired` hoặc `vehicleOperable = false` (vào `maintenanceVehicleIds`), ngược lại → `AVAILABLE`.
   - Các trạng thái khác (`OUT_OF_SERVICE`, `MAINTENANCE`...) giữ nguyên.
   Chặng BACKUP nằm trước điểm rẽ không tính là đang giữ xe. Nếu một Route Plan BACKUP/RETURN `CONFIRMED` vẫn còn dùng xe hỏng ở chặng mà request không đổi, xe hỏng giữ nguyên trạng thái. BE tự đổi các chặng đó nên trường hợp này chỉ còn khi chặng đó thuộc kế hoạch vận chuyển khác.
5. Ghi audit `ROUTE_PLAN_VEHICLES_CHANGED` vào `CatalogAuditLog`: `beforeData.segments` (xe trước theo từng chặng) và `afterData` (`incidentReportId`, `segments` với `routePlanRouteId`, `sequenceNo`, `vehicleIds`).
6. Thông báo "Route plan vehicles changed" (loại `ROUTE`) cho nhân viên của kế hoạch vận chuyển và tài xế/hộ tống của các chặng bị đổi, trừ người thao tác. Ưu tiên `HIGH` khi `CONFIRMED`; khi `ACTIVE` là `URGENT` và gửi thêm cho mọi LM đang hoạt động.
7. Toàn bộ trong một transaction Serializable, khóa theo thứ tự Transport → TransportPlan → mọi RoutePlan của kế hoạch (id tăng dần) → các xe (id tăng dần).

Không thay đổi: tài xế, hộ tống, giờ chạy, lộ trình, GPS tracking (theo Transport và tài xế của chặng, không theo xe). Muốn đổi các thứ đó dùng luồng gán nhân sự hoặc đổi lộ trình sẵn có. Biên bản bàn giao khi đổi xe giữa chuyến chưa nằm trong API này.

## 7. API liên quan để FE dựng hộp chọn xe

`GET /api/v1/vehicles` (có sẵn). Query dùng được:

| Query | Kiểu | Ghi chú |
|---|---|---|
| `availableFrom` | date `yyyy-MM-dd` | Ngày bắt đầu khoảng cần xe |
| `availableTo` | date `yyyy-MM-dd` | Ngày kết thúc; dùng cùng `availableFrom` |
| `transportPlanId` | uuid | Truyền `transportPlanId` của Route Plan để không tự loại chính các xe đang gán cho kế hoạch này |

Khi có `availableFrom`, danh sách chỉ gồm xe `AVAILABLE`, `ASSIGNED` hoặc `IN_USE` (xe `IN_USE` chỉ hiện nếu lịch chuyến của nó không giao khoảng ngày), còn hạn đăng ký và bảo hiểm. Giữa chuyến, BE vẫn kiểm lại lúc đổi: xe `IN_USE` ở chuyến khác bị `422 VEHICLE_UNAVAILABLE` nếu chặng đang chạy.

## 8. Gợi ý luồng FE

1. Hiện nút **Đổi xe** khi Route Plan `PRIMARY` + `CONFIRMED`, hoặc khi Route Plan `ACTIVE` và sự cố xe đang mở có chi phí `REPLACEMENT_VEHICLE` đã duyệt.
2. Mở hộp chọn xe: gọi `GET /vehicles` với ngày của chặng cần đổi và `transportPlanId`.
3. Giữa chuyến: cho RC chọn sự cố, liệt kê các chặng chưa đến (kể cả chặng của BACKUP/RETURN `CONFIRMED`) và gửi `routePlanRouteId` của từng chặng cần đổi. BACKUP/RETURN tự đổi theo, FE chỉ cần hiển thị `appliedSegmentIds` trong kết quả.
4. Gửi `PATCH` kèm `updatedAt` hiện tại của Route Plan.
5. Thành công: tải lại `GET /api/v1/route-plans/{id}`. Gặp `409 ROUTE_PLAN_MODIFIED`: tải lại và cho người dùng thử lại.

## 9. Liên quan: chặn `PICKUP`

Khi hoàn tất biên bản `PICKUP`, nếu một xe của chuyến còn chặng chưa xong, đã khởi hành, ở chuyến khác thì BE trả `422 VEHICLE_STILL_ON_ANOTHER_TRIP` ("A vehicle of this transport is still on another unfinished trip"). Khi gặp lỗi này, RC dùng API trong tài liệu này để đổi xe, rồi hoàn tất `PICKUP` lại.
