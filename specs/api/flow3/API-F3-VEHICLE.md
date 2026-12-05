---
id: API-F3-VEHICLE
links:
  depends_on:
    - ref: BR-BOOKING-02
      why: "Giới hạn sức chứa xe 2 đến 9 ngựa"
  required_by:
    - ref: UC-53
      why: "API VH1, VH2: danh sách và chi tiết xe"
    - ref: UC-54
      why: "API VH3: thêm phương tiện"
    - ref: UC-55
      why: "API VH4: sửa thông tin phương tiện"
    - ref: UC-56
      why: "API VH5: đổi trạng thái thủ công"
---
# API-F3-VEHICLE: 8. Vehicle (UC-53 → UC-56)
Nguồn: archive/split-sources/api/flow3.md:1320-1650
Mã endpoint: VH1, VH2, VH3, VH4, VH5
## 8. Vehicle (UC-53 → UC-56)

| #   | API                     | Method & Endpoint                    | Role   |
| --- | ----------------------- | ------------------------------------ | ------ |
| VH1 | Danh sách phương tiện   | `GET /vehicles`                      | RC, LM |
| VH2 | Chi tiết phương tiện    | `GET /vehicles/{vehicleId}`          | RC, LM |
| VH3 | Thêm phương tiện        | `POST /vehicles`                     | RC, LM |
| VH4 | Sửa thông tin           | `PUT /vehicles/{vehicleId}`          | RC, LM |
| VH5 | Đổi trạng thái thủ công | `PATCH /vehicles/{vehicleId}/status` | RC, LM |

**Lỗi dùng chung:**

| HTTP | errorCode                  | Message                                                                                                                     | Dùng ở        |
| ---- | -------------------------- | --------------------------------------------------------------------------------------------------------------------------- | ------------- |
| 404  | `VEHICLE_NOT_FOUND`        | Vehicle not found                                                                                                           | VH2, VH4, VH5 |
| 409  | `LICENSE_PLATE_DUPLICATED` | License plate is already assigned to another vehicle.                                                                       | VH3, VH4      |
| 409  | `VEHICLE_MODIFIED`         | The vehicle was just modified. Please reload the page                                                                       | VH4, VH5      |
| 409  | `VEHICLE_IN_USE`           | The transport mode cannot be changed while the vehicle is assigned to unfinished route segments                             | VH4           |
| 409  | `VEHICLE_STATUS_LOCKED`    | Vehicle is currently assigned/IN_USE on an active trip. Status is managed automatically by the trip execution system. | VH5           |

### VH1. Danh sách phương tiện

`GET /api/v1/vehicles?pageIndex=1&pageSize=20&transportMode=ROAD&status=AVAILABLE&vehicleType=HORSE_TRUCK&minCapacity=4&availableFrom=2026-10-27&availableTo=2026-11-01&transportPlanId={uuid}&search=VEH-ROAD&sortBy=vehicleCode:asc`

Chỉ trả `is_deleted = false`.

| Query                           | Type          | Bắt buộc          | Mô tả                                                                                                                                                                                     |
| ------------------------------- | ------------- | ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `transportMode`                 | string        | No                | `ROAD`, `SEA`, `AIR`                                                                                                                                                                      |
| `status`                        | string        | No                | `VehicleStatus` (`AVAILABLE`, `ASSIGNED`, `IN_USE`, `MAINTENANCE`, `INACTIVE`, `SUSPENDED`, `OUT_OF_SERVICE`)                                                                                                              |
| `vehicleType`                   | string        | No                |                                                                                                                                                                                           |
| `minCapacity`                   | number        | No                | `capacityHorses ≥` giá trị này (route builder truyền số ngựa của Booking)                                                                                                                 |
| `availableFrom` / `availableTo` | string (date) | Cả hai hoặc không | Bật chế độ **sẵn sàng theo lịch**: trả xe `AVAILABLE`, `ASSIGNED` (hoặc `IN_USE` nếu lịch không chồng khoảng ngày), **không chồng lịch** chặng nào của TransportPlan khác trong khoảng này và chưa hết đăng kiểm/bảo hiểm. Khi bật, mỗi item có `isAvailable` |
| `transportPlanId`               | uuid          | No                | Chỉ dùng cùng `availableFrom/To`. Màn lập RoutePlan luôn gửi id TransportPlan đang lập: chặng của plan này **không** bị tính là bận, nên xe đã gán cho chặng 1 vẫn hiện ra để gán cho chặng 2 và cho BACKUP/RETURN. Màn quản lý xe (không thuộc plan nào) không gửi |
| `country`                       | string        | No                | Lọc theo `Vehicle.country` (ISO-2). Màn lập RoutePlan **không gửi mặc định** để RC thấy cả xe ở nước khác (R18); mỗi item luôn trả `country`. Sai định dạng → `400 VALIDATION_ERROR` |
| `search`                        | string        | No                | `vehicleCode`, `licensePlate`, `vehicleName`                                                                                                                                              |
| `sortBy`                        | string        | No                | `vehicleCode`, `capacityHorses`, `updatedAt`, `bestFit` (xe nhỏ nhất còn đủ chỗ trước, xe rảnh trước xe đã gán; dùng cùng `minCapacity`). Mặc định `vehicleCode:asc`                                                                                                                  |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Vehicles retrieved successfully",
  "value": {
    "items": [
      {
        "vehicleId": "uuid",
        "vehicleCode": "VEH-ROAD-005",
        "vehicleName": "Horse Truck 05",
        "transportMode": "ROAD",
        "licensePlate": "29C-99988",
        "vehicleType": "HORSE_TRUCK",
        "manufacturer": "MAN",
        "model": "TGX",
        "capacityHorses": 6,
        "status": "AVAILABLE",
        "registrationNumber": "REG-005",
        "registrationExpiryDate": "2027-10-01",
        "registrationStatus": "VALID",
        "insuranceNumber": "INS-005",
        "insuranceExpiryDate": "2027-10-01",
        "insuranceStatus": "VALID",
        "specialEquipment": "Ventilation, partitions",
        "country": "BE",
        "warnings": [],
        "isAvailable": true,
        "createdAt": "2026-09-10T03:00:00Z",
        "updatedAt": "2026-09-10T03:00:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

Không có xe phù hợp → `200`, `items: []` (FE hiển thị "No available vehicles matching the search criteria.", UC-53 EXC-02).

| HTTP | errorCode                | Message                                                                                |
| ---- | ------------------------ | -------------------------------------------------------------------------------------- |
| 400  | `INVALID_DATE_RANGE`     | `availableTo` must not be earlier than `availableFrom`, and both are required together |
| 400  | `INVALID_SORT_PARAMETER` | The sort parameter is invalid                                                          |

### VH2. Chi tiết phương tiện

`GET /api/v1/vehicles/{vehicleId}`

**`200 OK`** — object [`Vehicle`](#34-vehicle) + `upcomingAssignments` (lịch các chặng đã gán, UC-53 bước 5).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Vehicle retrieved successfully",
  "value": {
    "vehicleId": "uuid",
    "vehicleCode": "VEH-ROAD-005",
    "vehicleName": "Horse Truck 05",
    "transportMode": "ROAD",
    "licensePlate": "29C-99988",
    "vehicleType": "HORSE_TRUCK",
    "manufacturer": "MAN",
    "model": "TGX",
    "capacityHorses": 6,
    "status": "ASSIGNED",
    "registrationNumber": "REG-005",
    "registrationExpiryDate": "2026-10-10",
    "registrationStatus": "EXPIRING_SOON",
    "insuranceNumber": "INS-005",
    "insuranceExpiryDate": "2027-10-01",
    "insuranceStatus": "VALID",
    "specialEquipment": "Ventilation, partitions",
    "country": "BE",
    "warnings": ["REGISTRATION_EXPIRING_SOON"],
    "upcomingAssignments": [
      {
        "routePlanRouteId": "uuid",
        "routePlanId": "uuid",
        "routePlanCode": "RP-20261001-0001",
        "transportPlanId": "uuid",
        "planCode": "TP-20261001-0001",
        "sequenceNo": 1,
        "fromLocationName": "Paris Stable",
        "toLocationName": "Paris CDG Airport",
        "plannedDepartureAt": "2026-10-27T06:00:00Z",
        "plannedArrivalAt": "2026-10-27T08:00:00Z"
      }
    ],
    "createdAt": "2026-09-10T03:00:00Z",
    "updatedAt": "2026-10-06T08:00:00Z"
  }
}
```

`warnings` có thể gồm: `REGISTRATION_EXPIRED`, `REGISTRATION_EXPIRING_SOON`, `INSURANCE_EXPIRED`, `INSURANCE_EXPIRING_SOON` (UC-53 EXC-01).

### VH3. Thêm phương tiện

UC-54.

`POST /api/v1/vehicles`

**Mã xe do BE sinh.** `vehicleCode` **không phải field của request**: FE không nhập, không gửi. BE tự sinh khi tạo (ví dụ `VEH-yyyyMMdd-0001`), duy nhất trên bản chưa xóa, trả trong response `201` và các API đọc. FE chỉ hiển thị, không phụ thuộc vào định dạng. Các mã trong ví dụ chỉ để minh họa.

| Field                    | Type          | Bắt buộc     | Mô tả                             |
| ------------------------ | ------------- | ------------ | --------------------------------- |
| `vehicleName`            | string        | No           | ≤ 200                             |
| `transportMode`          | string        | Yes          | `ROAD`, `SEA`, `AIR`              |
| `licensePlate`           | string        | Có điều kiện | **Bắt buộc khi `ROAD`**; duy nhất |
| `vehicleType`            | string        | No           |                                   |
| `manufacturer` / `model` | string        | No           |                                   |
| `capacityHorses`         | number        | Yes          | Số nguyên **2–9** (BR-BOOKING-02) |
| `registrationNumber`     | string        | No           |                                   |
| `registrationExpiryDate` | string (date) | No           | Nếu có phải **sau hôm nay**       |
| `insuranceNumber`        | string        | No           |                                   |
| `insuranceExpiryDate`    | string (date) | No           | Nếu có phải **sau hôm nay**       |
| `specialEquipment`       | string        | No           |                                   |
| `country`                | string        | No           | Nước xe đang đóng, mã ISO-2 (R18). Sai định dạng → `400 VALIDATION_ERROR` |

Không nhận `status` (luôn `AVAILABLE`), `isDeleted`.

```json
{
  "vehicleName": "Horse Truck 05",
  "transportMode": "ROAD",
  "licensePlate": "29C-99988",
  "vehicleType": "HORSE_TRUCK",
  "manufacturer": "MAN",
  "model": "TGX",
  "capacityHorses": 6,
  "registrationNumber": "REG-005",
  "registrationExpiryDate": "2027-10-01",
  "insuranceNumber": "INS-005",
  "insuranceExpiryDate": "2027-10-01",
  "specialEquipment": "Ventilation, partitions",
  "country": "BE"
}
```

**`201 Created`** — `value` là object `Vehicle` vừa tạo (cùng field như VH1, `status: "AVAILABLE"`, `isAvailable` không có).

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Vehicle VEH-ROAD-005 (29C-99988) created successfully",
  "value": {
    "vehicleId": "uuid",
    "vehicleCode": "VEH-ROAD-005",
    "vehicleName": "Horse Truck 05",
    "transportMode": "ROAD",
    "licensePlate": "29C-99988",
    "vehicleType": "HORSE_TRUCK",
    "manufacturer": "MAN",
    "model": "TGX",
    "capacityHorses": 6,
    "status": "AVAILABLE",
    "registrationNumber": "REG-005",
    "registrationExpiryDate": "2027-10-01",
    "registrationStatus": "VALID",
    "insuranceNumber": "INS-005",
    "insuranceExpiryDate": "2027-10-01",
    "insuranceStatus": "VALID",
    "specialEquipment": "Ventilation, partitions",
    "country": "BE",
    "warnings": [],
    "createdAt": "2026-10-06T08:00:00Z",
    "updatedAt": "2026-10-06T08:00:00Z"
  }
}
```

Lỗi `400 VALIDATION_ERROR` có `errors[]` theo từng field, ví dụ:

```json
{
  "isSuccess": false,
  "code": 400,
  "errorCode": "VALIDATION_ERROR",
  "message": "The input data is invalid",
  "errors": [
    {
      "field": "capacityHorses",
      "message": "Vehicle capacity must be between 2 and 9 racehorses (BR-BOOKING-02)."
    },
    {
      "field": "insuranceExpiryDate",
      "message": "Expiry date must be in the future."
    }
  ],
  "value": null
}
```

### VH4. Sửa thông tin phương tiện

UC-55. Gửi đủ các field cho phép sửa. **Không sửa** `vehicleId`, `vehicleCode` (do BE sinh, request không có), `status` (gửi giá trị khác → `400 VALIDATION_ERROR`; đổi status dùng VH5). Đổi `transportMode` khi xe đang gán cho chặng chưa hoàn thành → `409 VEHICLE_IN_USE`.

`PUT /api/v1/vehicles/{vehicleId}`

| Field                                                                     | Type          | Bắt buộc     | Mô tả                                        |
| ------------------------------------------------------------------------- | ------------- | ------------ | -------------------------------------------- |
| `lastUpdatedAt`                                                           | string        | Yes          |                                              |
| `vehicleName`, `vehicleType`, `manufacturer`, `model`, `specialEquipment` | string        | No           |                                              |
| `country`                                                                 | string        | No           | Mã ISO-2; gửi `null`/rỗng để xóa            |
| `transportMode`                                                           | string        | Yes          |                                              |
| `licensePlate`                                                            | string        | Có điều kiện | Bắt buộc khi `ROAD`; kiểm tra unique nếu đổi |
| `capacityHorses`                                                          | number        | Yes          | 2–9                                          |
| `registrationNumber` / `registrationExpiryDate`                           | string / date | No           | Hạn phải ở tương lai                         |
| `insuranceNumber` / `insuranceExpiryDate`                                 | string / date | No           | Hạn phải ở tương lai                         |

```json
{
  "lastUpdatedAt": "2026-09-10T03:00:00Z",
  "vehicleName": "Horse Truck 05",
  "transportMode": "ROAD",
  "licensePlate": "29C-99988",
  "vehicleType": "HORSE_TRUCK",
  "manufacturer": "MAN",
  "model": "TGX",
  "capacityHorses": 6,
  "registrationNumber": "REG-005-R",
  "registrationExpiryDate": "2027-10-01",
  "insuranceNumber": "INS-005-R",
  "insuranceExpiryDate": "2027-10-01",
  "specialEquipment": "Ventilation, partitions, CCTV",
  "country": "BE"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Vehicle VEH-ROAD-005 (29C-99988) updated successfully",
  "value": {
    "vehicleId": "uuid",
    "registrationStatus": "VALID",
    "insuranceStatus": "VALID",
    "warnings": [],
    "updatedAt": "2026-10-06T09:00:00Z"
  }
}
```

### VH5. Đổi trạng thái thủ công

UC-56.

`PATCH /api/v1/vehicles/{vehicleId}/status`

| Field           | Type   | Bắt buộc | Mô tả                                                                          |
| --------------- | ------ | -------- | ------------------------------------------------------------------------------ |
| `lastUpdatedAt` | string | Yes      |                                                                                |
| `status`        | string | Yes      | Trạng thái đích, **chỉ** `AVAILABLE`, `MAINTENANCE`, `INACTIVE`. Gửi `ASSIGNED`, `IN_USE`, `SUSPENDED`, `OUT_OF_SERVICE` → `400 VALIDATION_ERROR` (`OUT_OF_SERVICE` do hệ thống đặt khi duyệt thay xe, không đổi tay) |
| `reason`        | string | Yes      | Ghi chú / lý do thay đổi (DB V7 không có cột lưu riêng; đưa vào log/thông báo) |

```json
{
  "lastUpdatedAt": "2026-10-06T09:00:00Z",
  "status": "MAINTENANCE",
  "reason": "Scheduled air-conditioning maintenance"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Vehicle status updated successfully",
  "value": {
    "vehicleId": "uuid",
    "previousStatus": "AVAILABLE",
    "status": "MAINTENANCE",
    "updatedAt": "2026-10-06T10:00:00Z"
  }
}
```

Xe sang trạng thái khác `AVAILABLE` tự động bị ẩn khỏi danh sách gợi ý khi lập route/phân công (UC-56 ALT-01). Xe **hiện đang** `ASSIGNED` hoặc `IN_USE` → `409 VEHICLE_STATUS_LOCKED` (khác với trạng thái đích ở trên). Thiếu `reason` → `400 VALIDATION_ERROR`.

---

