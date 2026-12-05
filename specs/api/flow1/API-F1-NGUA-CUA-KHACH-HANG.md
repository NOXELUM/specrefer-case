---
id: API-F1-NGUA-CUA-KHACH-HANG
links:
  required_by:
    - ref: UC-09
      why: "H1 đến H5 quản lý hồ sơ ngựa"
---
# API-F1-NGUA-CUA-KHACH-HANG: 3. Ngựa của khách hàng
Nguồn: archive/split-sources/api/flow1.md:799-1010
Mã endpoint: H1, H2, H3, H4, H5
## 3. Ngựa của khách hàng

Danh sách ngựa riêng của từng Customer (bảng `Horse`). Khi tạo yêu cầu vận chuyển, khách chọn ngựa từ danh sách này.

| #   | API                                          | Method & Endpoint       | Role         |
| --- | -------------------------------------------- | ----------------------- | ------------ |
| H1  | [Danh sách ngựa](#h1-danh-sách-ngựa)         | `GET /horses`           | Customer     |
| H2  | [Thêm ngựa](#h2-thêm-ngựa)                   | `POST /horses`          | Customer     |
| H3  | [Sửa thông tin ngựa](#h3-sửa-thông-tin-ngựa) | `PUT /horses/{horseId}`    | Customer     |
| H4  | [Chi tiết ngựa](#h4-chi-tiết-ngựa)           | `GET /horses/{horseId}`    | Customer, LM |
| H5  | [Xóa mềm ngựa](#h5-xóa-mềm-ngựa)             | `DELETE /horses/{horseId}` | Customer     |

**Object `Horse`**

| Field                     | Type          | Bắt buộc (khi gửi) | Mô tả                                                    |
| ------------------------- | ------------- | ------------------ | -------------------------------------------------------- |
| `horseId`                 | number        | —                  | Chỉ có trong response                                    |
| `horseName`               | string        | Yes                | Tên ngựa, tối đa 150 ký tự                               |
| `sex`                     | string        | No                 | `HorseSex` (`MALE`, `FEMALE`, `GELDING`)                 |
| `breed`                   | string        | No                 | Giống ngựa                                               |
| `dateOfBirth`             | string (date) | No                 | Ngày sinh (`YYYY-MM-DD`)                                 |
| `color`                   | string        | No                 | Màu lông                                                 |
| `countryOfOrigin`         | string        | No                 | Nước xuất xứ                                             |
| `passportNumber`          | string        | Yes (khi tạo)      | Số hộ chiếu ngựa (15 ký tự chuẩn BR-019), không trùng toàn hệ thống (`is_deleted = false`), Read-only khi sửa |
| `microchipNumber`         | string        | Yes (khi tạo)      | Mã chip định danh cấy dưới da (15 chữ số chuẩn BR-019), không trùng toàn hệ thống (`is_deleted = false`), Read-only khi sửa |
| `identificationNotes`     | string        | No                 | Đặc điểm nhận dạng                                       |
| `avatar`                  | object        | No                 | Chỉ gửi khi thêm/sửa: `{ "publicId": "avatars/..." }` của ảnh vừa upload (xem mục Avatar ngựa) |
| `avatarUrl`               | string        | —                  | Chỉ có trong response: URL ảnh đại diện, `null` nếu chưa có |
| `createdAt` / `updatedAt` | string        | —                  | Chỉ có trong response                                    |

### H1. Danh sách ngựa

🔒 Lấy các con ngựa của Customer đang đăng nhập, dùng cho màn quản lý ngựa và ô chọn ngựa khi tạo yêu cầu.

`GET /api/v1/horses?pageIndex=1&pageSize=20&search=Golden`

| Query                    | Type   | Bắt buộc | Mô tả                                        |
| ------------------------ | ------ | -------- | -------------------------------------------- |
| `pageIndex` / `pageSize` | number | No       | Mặc định `1` / `10`                          |
| `search`                 | string | No       | Tìm theo tên ngựa, mã microchip, số hộ chiếu |

**`200 OK`** — chỉ các field đủ để dựng bảng danh sách và ô chọn ngựa. Xem đầy đủ thì gọi [H4](#h4-chi-tiết-ngựa).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horses retrieved successfully",
  "value": {
    "items": [
      {
        "horseId": 71,
        "horseName": "Golden Thunder",
        "sex": "MALE",
        "breed": "Thoroughbred",
        "microchipNumber": "985112003456781",
        "avatarUrl": "https://res.cloudinary.com/.../image/upload/v1/avatars/.../golden.png"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### H2. Thêm ngựa

`POST /api/v1/horses`

```json
{
  "horseName": "Silver Arrow",
  "sex": "FEMALE",
  "breed": "Thoroughbred",
  "dateOfBirth": "2022-10-02",
  "color": "Grey",
  "countryOfOrigin": "FR",
  "weightKg": 520.5,
  "heightCm": 165.2,
  "passportNumber": "250TB2022000001",
  "microchipNumber": "985112003456782",
  "identificationNotes": "White mark on forehead",
  "avatar": { "publicId": "avatars/9b2e4a10-6c3d-4e8f-a1b2-7d9c0e5f3a21/5f1d8c2a7b3e4c9d8a6b1e2f3c4d5a6b" }
}
```

**`201 Created`** — trả `horseId` để FE chèn ngựa mới vào ô chọn hoặc gọi tiếp [B2](#b2-thêm-ngựa-vào-yêu-cầu).

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Horse added successfully",
  "value": { "horseId": 72, "horseName": "Silver Arrow" }
}
```

| HTTP | errorCode             | Message                                  |
| ---- | --------------------- | ---------------------------------------- |
| 409  | `DUPLICATE_MICROCHIP` | The microchip number already exists      |
| 409  | `DUPLICATE_PASSPORT`  | The horse passport number already exists |


Số microchip và số hộ chiếu chỉ so trùng với ngựa **chưa xóa**. Ngựa đã xóa mềm không còn chặn việc thêm lại cùng số (tạo ngựa mới, bản cũ giữ làm lịch sử); áp dụng cho cả thêm và sửa ngựa.

#### Avatar ngựa (ảnh đại diện)

Ảnh ngựa dùng đúng luồng upload avatar của tài khoản, không có API upload riêng:

1. `POST /api/v1/uploads/signature` với `{ "entity": "avatar", "contentType": "image/png", "sizeBytes": 123456 }`. Chỉ nhận JPG/PNG, tối đa 10 MB. Response trả `publicId` (dạng `avatars/{accountId}/...`) và tham số ký.
2. FE upload thẳng ảnh lên Cloudinary bằng tham số đó.
3. Gửi `avatar: { "publicId": "..." }` trong H2 (thêm) hoặc H3 (sửa). BE xác nhận ảnh với Cloudinary rồi lưu URL công khai vào `avatarUrl`.

- Không gửi `avatar` ở H3: giữ nguyên ảnh hiện tại. Gửi `avatar` mới: thay ảnh. Hiện chưa có thao tác xóa ảnh.
- `avatarUrl` có trong H1 (danh sách) và H4 (chi tiết). Ngựa chưa có ảnh trả `null`.
- `publicId` phải thuộc tài khoản đang đăng nhập (`avatars/{accountId}/...`), nếu không `400 INVALID_PUBLIC_ID`.

| HTTP | errorCode | Khi nào |
| ---- | --------- | ------- |
| 400 | `INVALID_PUBLIC_ID` | `publicId` không thuộc tài khoản này |
| 400 | `INVALID_FILE_TYPE` | Không phải JPG/PNG |
| 400 | `INVALID_FILE` | Nội dung ảnh không khớp thông tin Cloudinary đã xác nhận |
| 404 | `UPLOAD_NOT_FOUND` | Ảnh chưa được upload lên Cloudinary |
| 413 | `FILE_TOO_LARGE` | Ảnh quá 10 MB |

### H3. Sửa thông tin ngựa

Request dùng cùng cấu trúc H2 và cập nhật toàn bộ field

- Có giá trị thì cập nhật.
- Gửi null thì xóa giá trị nullable.
  Bổ sung validation:
  - weightKg không âm.
  - heightCm không âm.
  - Giới hạn độ dài cho color, identificationNotes.

`PUT /api/v1/horses/{horseId}`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse information updated successfully",
  "value": null
}
```

| HTTP | errorCode                 | Message                                                                            |
| ---- | ------------------------- | ---------------------------------------------------------------------------------- |
| 404  | `HORSE_NOT_FOUND`         | Horse not found                                                                    |
| 409  | `HORSE_IN_ACTIVE_BOOKING` | The horse belongs to an active booking (PENDING or APPROVED) and cannot be updated |

Cùng các lỗi của H2 (`passportNumber` và `microchipNumber` là Read-only không được sửa).

> Chặn sửa khi ngựa đã nằm trong yêu cầu đang hoạt động (`PENDING` hoặc `APPROVED` — quy tắc R5): bảo vệ hồ sơ thẩm định và chứng từ pháp lý không bị sai lệch với dữ liệu gốc của ngựa.

### H4. Chi tiết ngựa

🔒 Xem đầy đủ thông tin một con ngựa. Dùng cho màn chi tiết, form sửa ngựa và popup sửa ngựa trong yêu cầu. **Customer** chỉ xem được ngựa của mình, **LM** xem được mọi con ngựa để đối chiếu khi duyệt.

`GET /api/v1/horses/{horseId}`

**`200 OK`** — `value` là object `Horse` đầy đủ.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse information retrieved successfully",
  "value": {
    "horseId": 71,
    "horseName": "Golden Thunder",
    "sex": "MALE",
    "breed": "Thoroughbred",
    "weightKg": 520.5,
    "heightCm": 165.2,
    "dateOfBirth": "2021-09-14",
    "color": "Bay",
    "countryOfOrigin": "GB",
    "passportNumber": "826ABC123456789",
    "microchipNumber": "985112003456781",
    "identificationNotes": "Đốm trắng trên trán",
    "avatarUrl": "https://res.cloudinary.com/.../image/upload/v1/avatars/.../golden.png",
    "createdAt": "2026-09-10T02:00:00Z",
    "updatedAt": "2026-09-10T02:00:00Z"
  }
}
```

| HTTP | errorCode         | Message         |
| ---- | ----------------- | --------------- |
| 404  | `HORSE_NOT_FOUND` | Horse not found |

### H5. Xóa mềm ngựa

🔒 Customer xóa mềm con ngựa thuộc quyền sở hữu của mình (`Horse.is_deleted = true`, BR-080). Bị chặn nếu con ngựa đang thuộc bất kỳ Booking nào ở trạng thái `PENDING` hoặc `APPROVED` (R5). Sau khi xóa mềm, `passportNumber` và `microchipNumber` không còn chặn tạo hồ sơ ngựa mới.

`DELETE /api/v1/horses/{horseId}`

**`200 OK`** — `{ "isSuccess": true, "code": 200, "message": "Horse deleted successfully", "value": null }`

| HTTP | errorCode                 | Message                                                                            |
| ---- | ------------------------- | ---------------------------------------------------------------------------------- |
| 404  | `HORSE_NOT_FOUND`         | Horse not found                                                                    |
| 409  | `HORSE_IN_ACTIVE_BOOKING` | The horse belongs to an active booking (PENDING or APPROVED) and cannot be deleted |

---

