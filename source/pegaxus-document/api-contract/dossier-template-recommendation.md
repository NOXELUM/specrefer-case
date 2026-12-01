# API gợi ý template dossier theo booking

> Ngày: 26/10/2026 · Nguồn: code BE `DossierTemplateService/Service.cs`, `DossierTemplateService/Recommendation.cs`, `DossierTemplatesController.cs`
> Test: `Pegaxus.Service.Test/DossierTemplate/DossierTemplateRecommendationTests.cs`
> Liên quan: `api-contract/flow2.md` mục T1 (danh sách template) và D2 (khởi tạo dossier)

## 1. Mục đích

Khi Transport Specialist (TS) tạo compliance dossier cho một booking đã duyệt, màn "Apply Dossier Template" (SCR-F2-007, UC-18) cần gợi ý template hợp với tuyến của booking. API nhận `bookingId`, BE tự tra điểm đi và điểm đến, quét các template có sẵn, rồi trả danh sách template xếp theo độ phù hợp, kèm template nào được gợi ý và lý do.

FE không gửi nước đi hay nước đến. Hai giá trị này luôn lấy từ booking ở BE để không lệch dữ liệu.

## 2. Endpoint

| | |
|---|---|
| Method / URL | `GET /api/v1/dossier-templates` |
| Auth | Bearer token của **Transport Specialist**. Vai trò khác nhận `403` |
| Chế độ gợi ý | Bật khi có query `bookingId`. Không có thì là danh sách quản trị thường (T1), response không đổi |

### Query

| Tham số | Kiểu | Bắt buộc | Ghi chú |
|---|---|---|---|
| `bookingId` | uuid | Không | Booking `APPROVED` cần gợi ý. Có tham số này là bật chế độ gợi ý |
| `sortBy` | string | Không | Chỉ `recommendation:desc` có tác dụng và **bắt buộc có `bookingId`**. Giá trị khác thì giữ thứ tự mặc định (theo `templateCode`) |
| `pageIndex` | int | Không | Mặc định `1` |
| `pageSize` | int | Không | Mặc định `10`, tối đa `100` |
| `search` | string | Không | Tìm theo `templateCode` hoặc `templateName` |
| `status` | string | Không | Ở chế độ gợi ý bị bỏ qua về mặt kết quả: luôn chỉ trả template `ACTIVE` áp dụng được |

Ví dụ:

```
GET /api/v1/dossier-templates?bookingId=e1ce73bd-d58a-432f-95c4-20e1a23cf245&sortBy=recommendation:desc&pageIndex=1&pageSize=20
```

## 3. Response `200`

Mỗi phần tử trong `items[]` là template đầy đủ như T1, **thêm bốn trường gợi ý** khi có `bookingId`.

| Trường | Kiểu | Ghi chú |
|---|---|---|
| `isRecommended` | bool | `true` chỉ cho template xếp hạng 1 và chỉ khi thuộc nhóm 1 hoặc 2 (xem mục 4). Tối đa một template |
| `recommendationRank` | int | Thứ hạng trong toàn bộ kết quả (không phải trong trang), bắt đầu từ `1` |
| `matchedCountries` | string[] | Các nhãn nước của yêu cầu trong template khớp với tuyến, ví dụ `["EU","GB"]`. Rỗng nếu không khớp |
| `recommendationReason` | string | Lý do bằng tiếng Anh, hiển thị thẳng cho người dùng |

Bốn trường này **không xuất hiện** trong JSON khi gọi không có `bookingId`.

Các trường còn lại không đổi: `dossierTemplateId`, `templateCode`, `templateName`, `description`, `status`, `versionNo`, `effectiveFrom`, `effectiveTo`, `canDelete`, `createdAt`, `updatedAt`, `items[]` (các item của template) và `itemCount`. Phân trang: `pageIndex`, `pageSize`, `totalItems`, `totalPages`; `totalItems` là số template áp dụng được cho booking.

Ví dụ, chuyến Pháp sang Anh:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "DossierTemplates retrieved successfully.",
  "value": {
    "items": [
      {
        "dossierTemplateId": "7b0e3a52-1f04-4d6c-9a2e-5c8d1e4f6a10",
        "templateCode": "TPL-DEMO-EU-GB",
        "templateName": "EU to GB Equine Transport",
        "description": "Seeded demo dossier template for Swagger testing.",
        "status": "ACTIVE",
        "versionNo": 1,
        "effectiveFrom": "2026-01-01",
        "effectiveTo": null,
        "canDelete": false,
        "createdAt": "2026-10-01T02:00:00Z",
        "updatedAt": "2026-10-01T02:00:00Z",
        "items": [ { "dossierTemplateItemId": "…", "requirementCode": "EQUINE_PASSPORT", "sequenceNo": 1, "isMandatory": true, "appliesPerHorse": true } ],
        "itemCount": 4,
        "isRecommended": true,
        "recommendationRank": 1,
        "matchedCountries": ["EU", "GB"],
        "recommendationReason": "Requirements in this template match both FR and GB on the booking route"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

## 4. Cách BE chọn và xếp hạng

### 4.1 Template nào được xét

Chỉ các template **áp dụng được**, đúng điều kiện để khởi tạo dossier không bị lỗi:

- `status = ACTIVE`, chưa xóa mềm.
- Còn hiệu lực hôm nay (`effectiveFrom` và `effectiveTo`).
- Có ít nhất 1 item.
- Mọi yêu cầu (`ComplianceRequirement`) trong template đều còn `ACTIVE` và chưa xóa.

### 4.2 Nhãn của tuyến

BE đổi nước của booking sang mã ISO (27 nước EU và `GB`; booking đã lưu sẵn mã cũng nhận). Mỗi đầu tuyến có một tập "nhãn":

| Nước | Nhãn |
|---|---|
| Pháp | `FR`, `EU` |
| Đức | `DE`, `EU` |
| Vương quốc Anh | `GB` |

Yêu cầu có `country` (`EU`, `GB` hoặc mã một nước EU) áp dụng cho đầu tuyến nào có nhãn đó. Yêu cầu `country = null` là dùng chung, không tính là khớp và cũng không bị coi là ngoài tuyến.

### 4.3 Bốn nhóm

Nhóm nhỏ xếp trước. Trong cùng nhóm: khớp nhiều nước hơn, rồi `updatedAt` mới hơn, rồi `templateCode`.

| Nhóm | Điều kiện | `recommendationReason` |
|---|---|---|
| 1 | Mọi yêu cầu có nước đều nằm trên tuyến, và khớp **cả hai** đầu tuyến | `Requirements in this template match both FR and GB on the booking route` |
| 2 | Mọi yêu cầu có nước đều nằm trên tuyến, và khớp **một** đầu tuyến | `Requirements in this template match GB on the booking route` |
| 3 | Chỉ gồm yêu cầu dùng chung | `This template only holds shared requirements that apply to every route` |
| 4 | Có yêu cầu của nước **không nằm trên tuyến**, hoặc không khớp nước nào | `This template also requires GB, which is not on the booking route` hoặc `Active template without a country match for this route` |

`isRecommended = true` chỉ cho template xếp hạng 1 nếu nó thuộc nhóm 1 hoặc 2. Template nhóm 4 không bao giờ được gợi ý nhưng vẫn nằm trong danh sách (hạng thấp) để TS tự chọn nếu muốn.

### 4.4 Ví dụ trên dữ liệu seed

Template `TPL-DEMO-EU-GB` có yêu cầu `EU` và `GB`:

| Tuyến | Nhóm | Gợi ý? | Lý do |
|---|---|---|---|
| Pháp sang Anh | 1 | Có | `EU` khớp Pháp, `GB` khớp Anh |
| Anh sang Pháp | 1 | Có | Như trên, chiều ngược lại |
| Pháp sang Đức | 4 | Không | Có yêu cầu `GB` nằm ngoài tuyến (tuyến nội EU) |

## 5. Lỗi

Body lỗi theo envelope chung của API (có `errorCode`). Các lỗi dưới đây chỉ xảy ra khi có `bookingId`.

| HTTP | `errorCode` | Khi nào |
|---|---|---|
| 400 | (không mã) | `sortBy=recommendation:desc` mà thiếu `bookingId`; `bookingId` là uuid rỗng; `pageIndex` hoặc `pageSize` không hợp lệ |
| 403 | | Không phải Transport Specialist |
| 404 | `BOOKING_NOT_FOUND` | Không có booking |
| 409 | `BOOKING_NOT_APPROVED` | Booking chưa `APPROVED` |

## 6. Gợi ý cho FE

1. Vào màn Apply Template, gọi một lần `GET /dossier-templates?bookingId={bookingId}&sortBy=recommendation:desc&pageSize=20`.
2. Template có `isRecommended = true` hiện thẻ "Recommended" kèm `recommendationReason`, và chọn sẵn (như thiết kế). Không có template nào `isRecommended` thì không hiện thẻ gợi ý, vẫn liệt kê danh sách như thường.
3. Các template còn lại hiện theo thứ tự `recommendationRank`. Có thể hiện `matchedCountries` làm nhãn.
4. Chọn template xong, tạo dossier bằng D2 (`POST /bookings/{bookingId}/compliance-dossier`) với `dossierTemplateId` và `selectedTemplateItemIds` (xem `flow2.md` mục D2).
5. Gặp `409 BOOKING_NOT_APPROVED` hoặc `404 BOOKING_NOT_FOUND`: báo lỗi và đưa người dùng về danh sách booking.

## 7. Giới hạn đã biết

- **Chưa phân biệt chiều đi.** Template "EU sang GB" và chuyến "GB sang EU" khớp như nhau, vì `DossierTemplate` không có trường nước (theo thiết kế ở T1). Muốn phân biệt cần thêm trường điểm đi và điểm đến vào template, kèm migration và sửa form quản trị template.
- **Nước ngoài EU và GB.** Booking chỉ nhận 27 nước EU và Vương quốc Anh. Một nước lạ (dữ liệu cũ) không đổi được sang mã, nên template có yêu cầu theo nước sẽ rơi vào nhóm 4.
- **Endpoint cũ** `GET /api/v1/bookings/{bookingId}/dossier-templates` vẫn dùng cách đếm theo chữ cũ, chưa dùng bộ chấm điểm này. FE nên dùng endpoint trong tài liệu này.
