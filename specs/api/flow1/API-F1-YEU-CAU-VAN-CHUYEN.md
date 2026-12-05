---
id: API-F1-YEU-CAU-VAN-CHUYEN
links:
  required_by:
    - ref: UC-08
      why: "B1 tạo Booking"
    - ref: UC-10
      why: "B2/B3/B4 quản lý ngựa trong Booking"
    - ref: UC-11
      why: "B5 cập nhật Booking"
    - ref: UC-12
      why: "B6/B12 hủy Booking"
    - ref: UC-13
      why: "B7 lọc và phân trang Booking"
    - ref: UC-14
      why: "B8 xem chi tiết Booking"
    - ref: UC-15
      why: "B9 phê duyệt Booking"
    - ref: UC-16
      why: "B10 từ chối Booking"
    - ref: UC-17
      why: "B11 xem lịch sử Booking"
---
# API-F1-YEU-CAU-VAN-CHUYEN: 4. Yêu cầu vận chuyển (Booking)
Nguồn: archive/split-sources/api/flow1.md:1011-1516
Mã endpoint: B1, B2, B3, B4, B5, B6, B7, B8, B9, B10, B11, B12
## 4. Yêu cầu vận chuyển (Booking)

| #   | API                                                    | Method & Endpoint                               | Role         |
| --- | ------------------------------------------------------ | ----------------------------------------------- | ------------ |
| B1  | [Tạo yêu cầu](#b1-tạo-yêu-cầu)                         | `POST /bookings`                                | Customer     |
| B2  | [Thêm ngựa vào yêu cầu](#b2-thêm-ngựa-vào-yêu-cầu)     | `POST /bookings/{bookingId}/horses`             | Customer     |
| B3  | [Sửa ghi chú ngựa](#b3-sửa-ghi-chú-ngựa-trong-yêu-cầu) | `PATCH /bookings/{bookingId}/horses/{horseId}`  | Customer     |
| B4  | [Gỡ ngựa khỏi yêu cầu](#b4-gỡ-ngựa-khỏi-yêu-cầu)       | `DELETE /bookings/{bookingId}/horses/{horseId}` | Customer     |
| B5  | [Cập nhật yêu cầu](#b5-cập-nhật-yêu-cầu)               | `PATCH /bookings/{bookingId}`                   | Customer     |
| B6  | [Hủy yêu cầu](#b6-hủy-yêu-cầu)                         | `POST /bookings/{bookingId}/cancel`             | Customer     |
| B7  | [Danh sách](#b7-danh-sách-yêu-cầu)                     | `GET /bookings`                                 | Customer, LM |
| B8  | [Chi tiết](#b8-chi-tiết-yêu-cầu)                       | `GET /bookings/{bookingId}`                     | Customer, LM |
| B9  | [Phê duyệt](#b9-phê-duyệt)                             | `POST /bookings/{bookingId}/approve`            | LM           |
| B10 | [Từ chối](#b10-từ-chối)                                | `POST /bookings/{bookingId}/reject`             | LM           |
| B11 | [Lịch sử](#b11-lịch-sử-yêu-cầu)                        | `GET /bookings/{bookingId}/histories`           | Customer, LM |
| B12 | [Hủy đàm phán sau duyệt](#b12-hủy-đàm-phán-sau-duyệt)  | `PATCH /bookings/{bookingId}/negotiated-status` | LM           |

> Tất cả đều 🔒. **LM** = Logistics Manager.

**Lỗi dùng chung cho module này:**

| HTTP | errorCode                     | Message                                                                     | Dùng ở           |
| ---- | ----------------------------- | --------------------------------------------------------------------------- | ---------------- |
| 400  | `DEPARTURE_DATE_OUT_OF_RANGE` | A domestic booking needs a departure date at least 3 weeks from today / An international booking needs a departure date at least 2 months from today | B1, B5           |
| 400  | `ARRIVAL_DATE_INVALID`        | The arrival date cannot be earlier than the departure date                  | B1, B5           |
| 404  | `BOOKING_NOT_FOUND`           | Booking not found                                                           | B2 → B12         |
| 404  | `HORSE_NOT_FOUND`             | Horse not found                                                             | B1, B2           |
| 409  | `INVALID_BOOKING_STATUS`      | This action cannot be performed while the booking is in {statusName} status | B2 → B6, B9, B10 |

### 4.0. Object `Booking`

Trả về ở B1, B5, B8.

| Field                                       | Type                  | Mô tả                                                                                                                   |
| ------------------------------------------- | --------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `bookingId`                                 | number                | ID yêu cầu                                                                                                              |
| `bookingCode`                               | string                | Mã yêu cầu, hệ thống tự sinh (ví dụ `REQ-20260917-0001`)                                                                |
| `status` / `statusName`                     | string                | `BookingStatus` và tên hiển thị Tiếng Anh (`Pending`, `Approved`, `Rejected`, `Cancelled`)                              |
| `customer`                                  | object                | `customerId`, `fullName`, `phone`                                                                                       |
| `originAddress` / `originCountry`           | string                | Điểm đi và mã quốc gia ISO 3166-1 alpha-2 (27 nước EU + `GB`)                                                           |
| `originLatitude` / `originLongitude`        | number \| null        | Toạ độ điểm đi Customer chọn trên bản đồ (`decimal(10,4)`)                                                              |
| `destinationAddress` / `destinationCountry` | string                | Điểm đến và mã quốc gia ISO 3166-1 alpha-2 (27 nước EU + `GB`)                                                          |
| `destinationLatitude` / `destinationLongitude` | number \| null    | Toạ độ điểm đến (`decimal(10,4)`)                                                                                       |
| `requestedDepartureDate`                    | string (date)         | Ngày mong muốn khởi hành (`YYYY-MM-DD`)                                                                                 |
| `requestedArrivalDate`                      | string (date) \| null | Ngày mong muốn đến nơi (`YYYY-MM-DD`)                                                                                   |
| `totalHorses`                               | number                | Tổng số ngựa (`1–9`), hệ thống tự đếm                                                                                   |
| `horses`                                    | array                 | Ngựa trong yêu cầu: `horseId`, `horseName`, `sex`, `breed`, `dateOfBirth`, `weightKg`, `heightCm`, `microchipNumber`, `passportNumber`, `specialHandlingNotes` |
| `specialRequirements`                       | string \| null        | Yêu cầu đặc biệt cho cả chuyến (xe chuyên dụng, khoang đơn…)                                                            |
| `customerNote`                              | string \| null        | Ghi chú của khách                                                                                                       |
| `assignedEmployee`                          | object \| null        | LM đã duyệt / từ chối: `employeeId`, `fullName`                                                                         |
| `submittedAt`                               | string                | Thời điểm gửi yêu cầu (= lúc tạo)                                                                                       |
| `approvedAt` / `rejectedAt` / `cancelledAt` | string \| null        | Thời điểm duyệt / từ chối / hủy                                                                                         |
| `rejectionReason` / `cancellationReason`    | string \| null        | Lý do từ chối / hủy                                                                                                     |
| `transport`                                 | object \| null        | Chuyến vận chuyển tạo ra khi duyệt (`TR-YYYYMMDD-XXXX`): `transportId`, `transportCode`, `status`                       |
| `createdAt` / `updatedAt`                   | string                | Thời điểm tạo / sửa gần nhất. `updatedAt` dùng ở B5 để chống ghi đè                                                     |

```json
{
  "bookingId": 1024,
  "bookingCode": "REQ-20260917-0001",
  "status": "PENDING",
  "statusName": "Pending",
  "customer": {
    "customerId": 301,
    "fullName": "David Michael",
    "email": "<EMAIL_3>",
    "phone": "<PHONE_1>"
  },
  "originAddress": "Paris Stables, 14 Avenue Foch, Paris",
  "originCountry": "FR",
  "originLatitude": 48.8566,
  "originLongitude": 2.3522,
  "destinationAddress": "Aachen Equestrian Center, Albert-Servais-Allee 50",
  "destinationCountry": "DE",
  "destinationLatitude": 50.7753,
  "destinationLongitude": 6.0839,
  "requestedDepartureDate": "2026-10-20",
  "requestedArrivalDate": "2026-10-22",
  "totalHorses": 1,
  "horses": [
    {
      "horseId": 71,
      "horseName": "Golden Thunder",
      "sex": "MALE",
      "breed": "Thoroughbred",
      "microchipNumber": "985112003456781",
      "passportNumber": "826ABC123456789",
      "specialHandlingNotes": "Hay only, no grain"
    }
  ],
  "specialRequirements": "Air-conditioned single stall with temperature stability",
  "customerNote": null,
  "assignedEmployee": null,
  "submittedAt": "2026-09-17T02:15:30Z",
  "approvedAt": null,
  "rejectedAt": null,
  "cancelledAt": null,
  "rejectionReason": null,
  "cancellationReason": null,
  "transport": null,
  "createdAt": "2026-09-17T02:15:30Z",
  "updatedAt": "2026-09-17T02:15:30Z"
}
```

### B1. Tạo yêu cầu

Customer tạo yêu cầu mới, chọn ngựa từ danh sách của mình (H1, tối đa **9 ngựa** mỗi yêu cầu). Yêu cầu mới có trạng thái `PENDING`, hệ thống ghi lịch sử `SUBMIT` (`previous_status = null → new_status = PENDING`).

`POST /api/v1/bookings`

| Field                    | Type          | Bắt buộc | Mô tả                                                                                        |
| ------------------------ | ------------- | -------- | -------------------------------------------------------------------------------------------- |
| `originAddress`          | string        | Yes      | Địa chỉ điểm đi                                                                              |
| `originCountry`          | string        | Yes      | Mã quốc gia điểm đi ISO 3166-1 alpha-2 (27 nước EU + `GB`)                                   |
| `destinationAddress`     | string        | Yes      | Địa chỉ điểm đến                                                                             |
| `destinationCountry`     | string        | Yes      | Mã quốc gia điểm đến ISO 3166-1 alpha-2 (27 nước EU + `GB`)                                  |
| `originLatitude`         | number        | Yes      | −90 … 90. Điểm đi Customer chọn trên bản đồ (`decimal(10,4)`)                                |
| `originLongitude`        | number        | Yes      | −180 … 180 (`decimal(10,4)`)                                                                 |
| `destinationLatitude`    | number        | Yes      | −90 … 90. Điểm đến (`decimal(10,4)`)                                                         |
| `destinationLongitude`   | number        | Yes      | −180 … 180 (`decimal(10,4)`)                                                                 |
| `requestedDepartureDate` | string (date) | Yes      | Ngày khởi hành `YYYY-MM-DD` theo quy tắc R8                                                  |
| `requestedArrivalDate`   | string (date) | No       | Ngày đến `YYYY-MM-DD`, không trước ngày khởi hành                                            |
| `horses`                 | array         | No       | `[{ horseId, specialHandlingNotes }]`. `horseId` phải là ngựa của chính khách, không lặp lại, tối đa **9 con** |
| `specialRequirements`    | string        | No       | Yêu cầu đặc biệt cho cả chuyến                                                               |
| `customerNote`           | string        | No       | Ghi chú                                                                                      |

```json
{
  "originAddress": "Paris Stables, 14 Avenue Foch, Paris",
  "originCountry": "FR",
  "originLatitude": 48.8566,
  "originLongitude": 2.3522,
  "destinationAddress": "Aachen Equestrian Center, Albert-Servais-Allee 50",
  "destinationCountry": "DE",
  "destinationLatitude": 50.7753,
  "destinationLongitude": 6.0839,
  "requestedDepartureDate": "2026-10-20",
  "requestedArrivalDate": "2026-10-22",
  "horses": [
    { "horseId": 71, "specialHandlingNotes": "Hay only, no grain" }
  ],
  "specialRequirements": "Air-conditioned single stall with temperature stability"
}
```

**`201 Created`** — chỉ trả ID và mã yêu cầu. FE chuyển sang màn chi tiết rồi gọi [B8](#b8-chi-tiết-yêu-cầu).

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Booking created successfully",
  "value": { "bookingId": 1024, "bookingCode": "REQ-20260917-0001" }
}
```

| HTTP | errorCode                    | Message                                       |
| ---- | ---------------------------- | --------------------------------------------- |
| 400  | `DUPLICATE_HORSE_IN_BOOKING` | A horse can only be selected once per booking |
| 400  | `HORSE_LIMIT_EXCEEDED`       | A booking cannot exceed 9 horses              |
| 400  | `INVALID_COORDINATES`        | Latitude/longitude is invalid                 |

Thiếu một trong 4 field toạ độ → `400 VALIDATION_ERROR`. Cùng các lỗi `DEPARTURE_DATE_OUT_OF_RANGE`, `ARRIVAL_DATE_INVALID`, `HORSE_NOT_FOUND`.

### B2. Thêm ngựa vào yêu cầu

Thêm 1 con ngựa (của khách) vào yêu cầu đang `PENDING` (tổng số ngựa sau khi thêm $\le 9$ con). Hệ thống tính lại `totalHorses`, cập nhật `Booking.updated_at` và giữ nguyên trạng thái `PENDING` (không ghi dòng lịch sử mới).

`POST /api/v1/bookings/{bookingId}/horses`

| Field                  | Type   | Bắt buộc | Mô tả                                              |
| ---------------------- | ------ | -------- | -------------------------------------------------- |
| `horseId`              | number | Yes      | Ngựa lấy từ H1                                     |
| `specialHandlingNotes` | string | No       | Lưu ý chăm sóc riêng cho con ngựa này trong chuyến |

```json
{
  "horseId": 72,
  "specialHandlingNotes": "Hay căng thẳng khi lên xe, cần người dắt quen"
}
```

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Horse added to the booking successfully",
  "value": null
}
```

| HTTP | errorCode                  | Message                             |
| ---- | -------------------------- | ----------------------------------- |
| 400  | `HORSE_LIMIT_EXCEEDED`     | A booking cannot exceed 9 horses    |
| 409  | `HORSE_ALREADY_IN_BOOKING` | The horse is already in the booking |

Cùng các lỗi `BOOKING_NOT_FOUND`, `HORSE_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B3. Sửa ghi chú ngựa trong yêu cầu

Sửa lưu ý chăm sóc của 1 con ngựa **trong yêu cầu này**. Thông tin gốc của ngựa sửa ở H3. Cập nhật `Booking.updated_at`, không ghi dòng lịch sử chuyển trạng thái.

`PATCH /api/v1/bookings/{bookingId}/horses/{horseId}`

```json
{ "specialHandlingNotes": "Cần băng chân khi di chuyển" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse notes updated successfully",
  "value": null
}
```

| HTTP | errorCode              | Message                         |
| ---- | ---------------------- | ------------------------------- |
| 404  | `HORSE_NOT_IN_BOOKING` | The horse is not in the booking |

Cùng các lỗi `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B4. Gỡ ngựa khỏi yêu cầu

Gỡ ngựa khỏi yêu cầu (xóa dòng `BookingHorse`), cập nhật `Booking.updated_at` (không ghi dòng lịch sử mới). Ngựa **vẫn còn** trong danh sách ngựa của khách.

`DELETE /api/v1/bookings/{bookingId}/horses/{horseId}`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse removed from the booking successfully",
  "value": null
}
```

Lỗi riêng: giống B3.

### B5. Cập nhật yêu cầu

Sửa thông tin chung của yêu cầu đang `PENDING`, chỉ gửi field cần đổi. Hệ thống kiểm tra khóa đồng thời `lastUpdatedAt`, cập nhật `updatedAt` và giữ nguyên trạng thái `PENDING` (không ghi bản ghi vào `BookingStatusHistory` - R11).

`PATCH /api/v1/bookings/{bookingId}`

| Field                                       | Type          | Bắt buộc | Mô tả                                                                                                   |
| ------------------------------------------- | ------------- | -------- | ------------------------------------------------------------------------------------------------------- |
| `lastUpdatedAt`                             | string        | Yes      | Giá trị `updatedAt` FE đang giữ. Nếu dữ liệu đã bị thay đổi sau thời điểm này thì từ chối, tránh ghi đè |
| `originAddress` / `originCountry`           | string        | No       | Điểm đi                                                                                                 |
| `destinationAddress` / `destinationCountry` | string        | No       | Điểm đến                                                                                                |
| `originLatitude` / `originLongitude`        | number        | No       | Phải gửi **cùng nhau**; chỉ gửi một → `400 VALIDATION_ERROR`. Khi Customer chọn lại điểm trên bản đồ, gửi đủ địa chỉ, nước và toạ độ của điểm đó |
| `destinationLatitude` / `destinationLongitude` | number     | No       | Như trên                                                                                                |
| `requestedDepartureDate`                    | string (date) | No       | Theo quy tắc R8                                                                                         |
| `requestedArrivalDate`                      | string (date) | No       | Không trước ngày khởi hành                                                                              |
| `specialRequirements`                       | string        | No       | Yêu cầu đặc biệt cho cả chuyến                                                                          |
| `customerNote`                              | string        | No       | Ghi chú                                                                                                 |

```json
{
  "lastUpdatedAt": "2026-09-17T02:15:30Z",
  "requestedDepartureDate": "2026-10-25",
  "requestedArrivalDate": "2026-10-27"
}
```

**`200 OK`** — trả `updatedAt` mới để FE dùng cho lần sửa kế tiếp.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Booking updated successfully",
  "value": { "updatedAt": "2026-09-17T04:10:00Z" }
}
```

| HTTP | errorCode          | Message                                               |
| ---- | ------------------ | ----------------------------------------------------- |
| 409  | `BOOKING_MODIFIED` | The booking was just modified. Please reload the page |
| 400  | `INVALID_COORDINATES` | Latitude/longitude is invalid                      |

Cùng các lỗi `DEPARTURE_DATE_OUT_OF_RANGE`, `ARRIVAL_DATE_INVALID`, `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B6. Hủy yêu cầu

Customer hủy yêu cầu đang `PENDING` (lý do bắt buộc tối thiểu 10 ký tự). Hệ thống lưu `cancelled_at`, `cancellation_reason` và ghi lịch sử `CANCEL` (`PENDING → CANCELLED`).

`POST /api/v1/bookings/{bookingId}/cancel`

```json
{ "reason": "Event postponed by race organizer, transport no longer needed" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Booking cancelled successfully",
  "value": null
}
```

| HTTP | errorCode         | Message                                        |
| ---- | ----------------- | ---------------------------------------------- |
| 400  | `REASON_REQUIRED` | Please provide a reason (minimum 10 characters) |

Cùng các lỗi `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B7. Danh sách yêu cầu

Customer chỉ thấy yêu cầu của mình, LM thấy toàn bộ.

`GET /api/v1/bookings?pageIndex=1&pageSize=10&status=PENDING&search=REQ-2026&sortBy=requestedDepartureDate:asc`

| Query       | Type   | Bắt buộc | Mô tả                                                                    |
| ----------- | ------ | -------- | ------------------------------------------------------------------------ |
| `pageIndex` | number | No       | Mặc định `1`                                                             |
| `pageSize`  | number | No       | Mặc định `10`                                                            |
| `search`    | string | No       | Tìm theo mã yêu cầu. LM tìm thêm theo tên khách hàng                     |
| `status`    | string | No       | Lọc theo `BookingStatus`                                                 |
| `sortBy`    | array  | No       | `createdAt` hoặc `requestedDepartureDate`. Mặc định `["createdAt:desc"]` |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Bookings retrieved successfully",
  "value": {
    "items": [
      {
        "bookingId": 1024,
        "bookingCode": "REQ-20260917-0001",
        "status": "PENDING",
        "statusName": "Pending",
        "customerName": "David Michael",
        "originCountry": "FR",
        "destinationCountry": "DE",
        "requestedDepartureDate": "2026-10-20",
        "totalHorses": 2,
        "createdAt": "2026-09-17T02:15:30Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 10,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

| HTTP | errorCode                | Message                       |
| ---- | ------------------------ | ----------------------------- |
| 400  | `INVALID_SORT_PARAMETER` | The sort parameter is invalid |

### B8. Chi tiết yêu cầu

`GET /api/v1/bookings/{bookingId}`

**`200 OK`** — `value` là [`Booking`](#40-object-booking) đầy đủ.

Lỗi riêng: `BOOKING_NOT_FOUND`.

### B9. Phê duyệt

LM duyệt yêu cầu. Hệ thống:

1. Chuyển trạng thái sang `APPROVED`, lưu `assigned_employee_id` = LM và `approved_at`.
2. Tạo `Transport` mới (trạng thái `CREATED`) gắn với yêu cầu (R12).
3. Ghi lịch sử `APPROVED` và gửi email báo khách.

Không cần body.

`POST /api/v1/bookings/{bookingId}/approve`

**`200 OK`** — `transport` là dữ liệu server vừa tạo, LM cần thấy mã chuyến.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Booking approved successfully",
  "value": {
    "status": "APPROVED",
    "transport": {
      "transportId": 88,
      "transportCode": "TR-20260917-0001",
      "status": "CREATED"
    }
  }
}
```

| HTTP | errorCode              | Message                                         |
| ---- | ---------------------- | ----------------------------------------------- |
| 422  | `BOOKING_HAS_NO_HORSE` | A booking without any horses cannot be approved |

Cùng các lỗi `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B10. Từ chối

LM từ chối yêu cầu đang `PENDING` (kể cả khi thấy yêu cầu không thể thực hiện), bắt buộc có lý do tối thiểu 10 ký tự. Hệ thống lưu `assigned_employee_id`, `rejected_at`, `rejection_reason`, ghi lịch sử `REJECT` (`PENDING → REJECTED`) và gửi email báo khách.

`POST /api/v1/bookings/{bookingId}/reject`

```json
{ "reason": "No specialized vehicle available for the requested departure window" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Booking rejected successfully",
  "value": null
}
```

| HTTP | errorCode         | Message                                        |
| ---- | ----------------- | ---------------------------------------------- |
| 400  | `REASON_REQUIRED` | Please provide a reason (minimum 10 characters) |

Cùng các lỗi `BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`.

### B11. Lịch sử yêu cầu

Toàn bộ lịch sử **chuyển trạng thái** của yêu cầu từ bảng `BookingStatusHistory` (`booking_history_type` `{ SUBMIT, APPROVE, REJECT, CANCEL }`), sắp xếp từ cũ đến mới (`changed_at ASC`). *(Các thao tác cập nhật nội dung/ngựa khi `PENDING` không tạo dòng lịch sử mới theo R11).*

Luồng ghi nhận:

1. BE xác thực quyền thao tác và trạng thái hiện tại của Booking.
2. Khi Booking chuyển trạng thái (Tạo `SUBMIT`, Duyệt `APPROVE`, Từ chối `REJECT`, Hủy `CANCEL`), BE cập nhật Booking và tạo một dòng `BookingStatusHistory` trong **cùng database transaction**.
3. `changed_by_account_id` lấy từ access token; `changed_at` do server tạo; `previous_status` và `new_status` phản ánh trạng thái trước/sau thao tác; `reason` lưu lý do từ chối hoặc hủy (`null` khi tạo/duyệt).
4. Nếu cập nhật Booking hoặc ghi lịch sử thất bại, transaction rollback toàn bộ để không có thay đổi thiếu audit trail.
5. B11 đọc các dòng lịch sử theo `changed_at` tăng dần và trả về người thao tác, thời điểm, trạng thái trước/sau và lý do.

`GET /api/v1/bookings/{bookingId}/histories`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Booking history retrieved successfully",
  "value": [
    {
      "historyId": 5001,
      "previousStatus": null,
      "newStatus": "PENDING",
      "reason": null,
      "changedBy": {
        "accountId": 501,
        "fullName": "David Michael",
        "role": "CUSTOMER"
      },
      "changedAt": "2026-09-17T02:15:30Z"
    },
    {
      "historyId": 5002,
      "previousStatus": "PENDING",
      "newStatus": "APPROVED",
      "reason": null,
      "changedBy": {
        "accountId": 402,
        "fullName": "Trần Anh Tuấn",
        "role": "LOGISTICS_MANAGER"
      },
      "changedAt": "2026-09-17T07:00:00Z"
    }
  ]
}
```

Lỗi riêng: `BOOKING_NOT_FOUND`.

### B12. Hủy đàm phán sau duyệt

🔒 **Chỉ LM.** Thực hiện Cascade Cancellation cho Booking đang `APPROVED` khi khách hàng yêu cầu hủy qua hotline trước lúc xe khởi hành (`Transport` chưa `IN_TRANSIT` hoặc `COMPLETED`). Chi tiết chuỗi hủy xem `business-rules/BOOKING_CANCELLATION_CASCADE.md` và `BR-078`.

`PATCH /api/v1/bookings/{bookingId}/negotiated-status`

```json
{
  "status": "CANCELLED",
  "reason": "Customer requested cancellation via hotline before departure"
}
```

**`200 OK`** — trả `bookingId`, `status = CANCELLED`, `complianceDossierId` (`null` nếu đơn bị hủy trước khi TS khởi tạo `ComplianceDossier` ở UC-24), `dossierStatus` (`"CLOSED"` hoặc `null`), `reason` và ghi lịch sử `CANCEL` (`APPROVED → CANCELLED`). Trả `409 TRANSPORT_ALREADY_DEPARTED` nếu chuyến đã `IN_TRANSIT` hoặc `COMPLETED` (hướng dẫn dùng tuyến `RETURN`).

---

