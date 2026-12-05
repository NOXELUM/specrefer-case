---
id: API-F2-PRICE-LIST
links:
  depends_on:
    - ref: BR-073
      why: "Kích hoạt và khóa bảng giá đang hoạt động"
    - ref: ENT-PriceList
      why: "Các trường và trạng thái của bảng giá"
    - ref: ENT-PriceListItem
      why: "Mã, đơn vị và giá của từng dòng"
  required_by:
    - ref: UC-40
      why: "API tạo, sửa, kích hoạt và nhân bản bảng giá"
    - ref: UC-41
      why: "API thêm, sửa và xóa dòng giá"
  related:
    - ref: API-F1-HOA-DON-THANH-TOAN
      why: "Hóa đơn dùng bảng giá đang hoạt động"
---
# API-F2-PRICE-LIST: Quản lý bảng giá định mức (Price List)

> Tài liệu tổng hợp tính năng cho phép Logistics Manager quản lý bảng giá dùng để tự động sinh dòng phí của hóa đơn `QUOTATION`, `DEPOSIT`, `FINAL`.
> Nguồn chuẩn nghiệp vụ: [UC-40](../../use-cases/use-case-details/flow2/UC-40-manage-price-list.md) (bảng giá) và [UC-41](../../use-cases/use-case-details/flow2/UC-41-manage-price-list-item.md) (dòng giá). Công thức báo giá xem [API hóa đơn Flow 1](../flow1/API-F1-HOA-DON-THANH-TOAN.md).
> Trước đây các đơn giá nằm cứng trong source code. Nay chúng nằm trong DB. Công thức tính (phân tier theo số ngựa, số lượng theo đơn vị tính) vẫn nằm trong code.
> Cập nhật: 04/11/2026.

---

## 1. Tổng quan

| Mục | Nội dung |
|---|---|
| Mô hình | `PriceList` (header: tên, tiền tệ, VAT, tỷ lệ cọc, cờ `is_active`) có nhiều `PriceListItem` (dòng giá). Mỗi thời điểm đúng một bảng active. |
| Thao tác | Xem danh sách/chi tiết, tạo, sửa header, kích hoạt, nhân bản; thêm, sửa, xóa dòng giá. 10 endpoint dưới `/api/v1/price-lists`. |
| Quyền | Chỉ `LOGISTICS_MANAGER`. |
| Bảng active bị khóa | Bị khóa hoàn toàn 100% (cả header và mọi dòng giá). Không sửa header, không thêm, không sửa, không xóa dòng giá. Mọi thay đổi đều phải nhân bản, sửa bản sao rồi kích hoạt. |
| Ảnh hưởng tới hóa đơn | Hóa đơn tự sinh lấy dòng phí, VAT (`tax_rate`) và tỷ lệ cọc (`deposit_rate`) từ bảng active. Hóa đơn đã lưu giữ nguyên (snapshot giá, số lượng, thuế). |
| Lịch sử | Mỗi thay đổi ghi `CatalogAuditLog` (`entity_type` = `PriceList` hoặc `PriceListItem`). Chưa có API đọc. |
| Giới hạn tần suất | 30 request/phút/người dùng cho API bảng giá, 60 request/phút/người dùng cho API dòng giá. Vượt thì `429 TOO_MANY_REQUESTS`. |
| Dữ liệu khởi tạo | Migration `AddPriceLists` tạo "Default price list" (VND, VAT 20%, cọc 40%, active) với 11 dòng giá bằng bảng giá cũ, nên báo giá không đổi cho tới khi có người đổi bảng active. |

### 1.1 Những chỗ khác với văn bản UC (đã chốt khi triển khai)

| # | UC ghi | Triển khai |
|---|---|---|
| 1 | `item_code` chuẩn có 8 mã | 11 mã: thêm `COMPLIANCE_FILING`, `CLINICAL_CHECK`, `INSURANCE` (công thức cũ có 9 dòng phí). UC-41 đã cập nhật. |
| 2 | Không nhắc `sort_order` | Thêm cột `sort_order` để giữ thứ tự dòng phí trên hóa đơn. |
| 3 | "Kích hoạt/vô hiệu hoá" | Không có nút vô hiệu hoá riêng; muốn đổi thì kích hoạt bảng khác (BR-010: luôn đúng một bảng active). |
| 4 | Điều kiện kích hoạt: có ít nhất một dòng | Thêm: đủ dòng cho tier S, M, L và `currency = VND`. |
| 5 | Lịch sử thay đổi ngoài phạm vi | Vẫn ghi `CatalogAuditLog` (chưa có API đọc). |
| 6 | `unit` là chuỗi tự do | Chỉ nhận `TRIP`, `HORSE`, `HORSE_DAY` vì công thức cần biết cách tính số lượng. |
| 7 | UC-18: QUOTATION do Logistics Manager lập sau khi Booking được duyệt | Booking phải `APPROVED` và có 1–9 ngựa. Server dựng dòng phí theo bảng giá active; các dòng này chỉ đọc, không cho sửa thủ công (IV2/IV3). |

---

## 2. Use case (tóm tắt)

| Mục | Nội dung |
|---|---|
| Actor | Logistics Manager |
| Precondition | Đăng nhập tài khoản Employee role `LOGISTICS_MANAGER`. |
| Postcondition | Bảng giá/dòng giá đổi theo yêu cầu, mỗi thay đổi có một dòng `CatalogAuditLog`. Hóa đơn tạo hoặc lưu sau khi bảng active đổi dùng bảng mới. |

### 2.1 Luồng chính

1. **Tạo bảng giá** (UC-40): nhập tên, tiền tệ, `taxRate`, `depositRate`. Hệ thống tạo bảng `is_active = false`, chưa có dòng.
2. **Thêm dòng giá** (UC-41): nhập `itemCode`, `itemName`, `itemType`, `unit`, `unitPrice`, `vehicleTier` (nếu cần), `sortOrder` (tùy chọn).
3. **Kích hoạt** (UC-40 ALT-02): hệ thống kiểm tra điều kiện, tắt bảng cũ rồi bật bảng mới trong một transaction.

### 2.2 Luồng phụ

| Mã | Tình huống | Kết quả |
|---|---|---|
| ALT-01 | Sửa header bảng chưa active | Cập nhật, đổi `updatedAt`, ghi audit. Gửi lại dữ liệu cũ thì không đổi gì. |
| ALT-02 | Kích hoạt bảng đang active | Không làm gì (idempotent). |
| ALT-03 | Nhân bản | Tạo bản sao `"[tên] (Copy)"` không active, sao chép toàn bộ dòng giá (id mới), giữ tiền tệ, thuế và tỷ lệ cọc. |
| ALT-04 | Cố sửa dòng giá của bảng active | Bị chặn, trả `422 ACTIVE_PRICELIST_LOCKED`. Muốn sửa phải nhân bản (ALT-03). |
| ALT-05 | Xóa dòng giá | Chỉ bảng không active. Hóa đơn đã tạo từ dòng đó giữ nguyên. |

### 2.3 Luồng ngoại lệ

| Tình huống | HTTP | `errorCode` |
|---|:---:|---|
| Dữ liệu sai hoặc thiếu | 400 | `VALIDATION_ERROR` (kèm `errors[]` theo trường) |
| Chưa đăng nhập | 401 | `UNAUTHORIZED` |
| Không phải Logistics Manager | 403 | `FORBIDDEN` |
| Bảng giá không tồn tại | 404 | `PRICE_LIST_NOT_FOUND` |
| Dòng giá không tồn tại (trong bảng đó) | 404 | `PRICE_LIST_ITEM_NOT_FOUND` |
| `lastUpdatedAt` của bảng giá cũ | 409 | `PRICE_LIST_MODIFIED` |
| `lastUpdatedAt` của dòng giá cũ | 409 | `PRICE_LIST_ITEM_MODIFIED` |
| Trùng `itemCode` trong cùng bảng | 409 | `DUPLICATE_ITEM_CODE` |
| Sửa header hoặc thêm/sửa/xóa dòng trên bảng đang active | 422 | `ACTIVE_PRICELIST_LOCKED` |
| Kích hoạt bảng không có dòng nào | 422 | `PRICE_LIST_EMPTY` |
| Kích hoạt bảng thiếu dòng cho một tier | 422 | `PRICE_LIST_TIER_MISSING` |
| Kích hoạt bảng không phải VND | 422 | `PRICE_LIST_CURRENCY_UNSUPPORTED` |
| Đã có bảng giá nhưng không bảng nào active, lúc tạo hóa đơn tự sinh | 422 | `NO_ACTIVE_PRICE_LIST` |
| Dòng giá có `unit` không hỗ trợ (dữ liệu hỏng) | 422 | `PRICE_LIST_UNIT_UNSUPPORTED` |
| Vượt giới hạn tần suất | 429 | `TOO_MANY_REQUESTS` (kèm header `Retry-After`) |

### 2.4 Business rules

| Mã | Quy tắc |
|---|---|
| BR-001 | Chỉ `LOGISTICS_MANAGER` quản lý bảng giá và dòng giá. |
| BR-010 | Đúng một `PriceList` active tại mọi thời điểm; DB bảo vệ bằng partial unique index. |
| BR-011 | Kích hoạt cần ít nhất một dòng; thêm vào đó là đủ ba tier S, M, L và tiền tệ VND. |
| BR-012 | `taxRate`, `depositRate` từ 0 đến 100, tối đa 2 chữ số thập phân. |
| BR-013 | `itemCode` unique trong một bảng giá, được trùng giữa các bảng giá. |
| BR-014 | Đổi giá không ảnh hưởng `InvoiceItem` đã lưu. |
| BR-015 | Bảng active bị khóa hoàn toàn 100%: không thêm, không sửa, không xóa dòng giá. |
| BR-016 | `vehicleTier` ∈ {S, M, L}: S 1–3 ngựa, M 4–6, L 7–9. Việc chọn tier theo số ngựa nằm trong code. |
| BR-PL-01 | `taxRate` của bảng active áp dụng cho hóa đơn tạo hoặc lưu lại sau đó (trừ `CREDIT_NOTE` luôn 0%); giá trị được ghi vào `Invoice.tax_rate`. |
| BR-PL-04 | Chưa có bảng giá nào trong DB thì dùng bảng giá mặc định trong code; có bảng nhưng không bảng nào active thì từ chối tạo hóa đơn tự sinh. |
| BR-PL-05 | `unit`: `TRIP` (số lượng 1), `HORSE` (= số ngựa), `HORSE_DAY` (= số ngựa × số ngày hành trình). |

---

## 3. API contract

- **Base path**: `/api/v1/price-lists`
- **Xác thực**: `Authorization: Bearer <JWT>`, policy `LogisticsManagerPolicy` cho cả controller.
- **Envelope** (mọi response): `{ isSuccess, code, errorCode?, message, errors?, value, traceId, timestamp }`. JSON dùng camelCase.
- **Tiền**: số nguyên VND. `taxRate`, `depositRate` là phần trăm (ví dụ `20` hoặc `37.5`).
- **Phân trang**: `pageIndex` (từ 1), `pageSize` (1–100).
- **Version**: dùng `updatedAt` của lần đọc gần nhất làm `lastUpdatedAt` khi sửa (so ở độ chính xác micro giây).

| # | Method | Path | Mô tả | Thành công | Rate limit |
|:-:|---|---|---|:-:|:-:|
| 1 | GET | `/price-lists` | Danh sách bảng giá | 200 | 30/phút |
| 2 | GET | `/price-lists/{priceListId}` | Chi tiết kèm dòng giá | 200 | 30/phút |
| 3 | POST | `/price-lists` | Tạo bảng giá (không active, rỗng) | 201 | 30/phút |
| 4 | PUT | `/price-lists/{priceListId}` | Sửa header (bảng chưa active) | 200 | 30/phút |
| 5 | POST | `/price-lists/{priceListId}/activate` | Kích hoạt | 200 | 30/phút |
| 6 | POST | `/price-lists/{priceListId}/clone` | Nhân bản | 201 | 30/phút |
| 7 | GET | `/price-lists/{priceListId}/items` | Danh sách dòng giá | 200 | 60/phút |
| 8 | POST | `/price-lists/{priceListId}/items` | Thêm dòng giá | 201 | 60/phút |
| 9 | PUT | `/price-lists/{priceListId}/items/{priceListItemId}` | Sửa dòng giá (bảng chưa active) | 200 | 60/phút |
| 10 | DELETE | `/price-lists/{priceListId}/items/{priceListItemId}` | Xóa dòng giá (bảng chưa active) | 200 | 60/phút |

### 3.1 `GET /price-lists`

Query: `pageIndex` (mặc định 1), `pageSize` (10), `isActive` (true/false, tùy chọn), `search` (theo tên, tùy chọn), `sortBy` (`createdAt:desc` mặc định; còn `createdAt:asc`, `updatedAt:asc|desc`, `name:asc|desc`).

```json
{
  "isSuccess": true, "code": 200, "message": "Price lists retrieved successfully.",
  "value": {
    "items": [
      {
        "priceListId": "00000000-0000-0000-0000-00000000b001",
        "name": "Default price list", "currency": "VND",
        "taxRate": 20.00, "depositRate": 40.00, "isActive": true, "itemCount": 11,
        "createdAt": "2026-11-04T00:00:00+00:00", "updatedAt": "2026-11-04T00:00:00+00:00"
      }
    ],
    "pageIndex": 1, "pageSize": 10, "totalItems": 1, "totalPages": 1
  },
  "traceId": "0HN...", "timestamp": "2026-11-04T10:00:00+00:00"
}
```

### 3.2 `GET /price-lists/{priceListId}`

`value` = header + `createdByAccountId`, `updatedByAccountId` (null với bảng khởi tạo) + `items[]` (xếp theo `sortOrder`, rồi `itemCode`).

```json
{
  "priceListId": "…", "name": "Default price list", "currency": "VND",
  "taxRate": 20.00, "depositRate": 40.00, "isActive": true,
  "createdAt": "2026-11-04T00:00:00+00:00", "updatedAt": "2026-11-04T00:00:00+00:00",
  "createdByAccountId": null, "updatedByAccountId": null,
  "items": [
    {
      "priceListItemId": "…", "priceListId": "…", "itemCode": "TRUCK_S",
      "itemName": "Base vehicle fare, Tier S", "itemType": "TRANSPORT_FEE", "unit": "TRIP",
      "unitPrice": 1600, "vehicleTier": "S", "sortOrder": 10,
      "createdAt": "2026-11-04T00:00:00+00:00", "updatedAt": "2026-11-04T00:00:00+00:00"
    }
  ]
}
```

Lỗi: 404 `PRICE_LIST_NOT_FOUND`.

### 3.3 `POST /price-lists`

```json
{ "name": "Bảng Giá Q1-2027", "currency": "VND", "taxRate": 20, "depositRate": 40 }
```

201 Created, `value` như 3.2 với `isActive = false`, `items = []`, header `Location` trỏ tới `GET /price-lists/{id}`.

| Trường | Quy tắc |
|---|---|
| `name` | Bắt buộc, tối đa 200 ký tự (cắt khoảng trắng hai đầu) |
| `currency` | Bắt buộc, đúng 3 chữ cái (lưu viết hoa) |
| `taxRate`, `depositRate` | Bắt buộc, 0 đến 100, tối đa 2 chữ số thập phân |

### 3.4 `PUT /price-lists/{priceListId}`

```json
{ "name": "Bảng Giá Q1-2027 (sửa)", "currency": "VND", "taxRate": 10, "depositRate": 35, "lastUpdatedAt": "2026-11-04T10:00:00+00:00" }
```

200 OK, `value` như 3.2. `lastUpdatedAt` bắt buộc. Lỗi: 400, 404, 409 `PRICE_LIST_MODIFIED`, 422 `ACTIVE_PRICELIST_LOCKED`.

### 3.5 `POST /price-lists/{priceListId}/activate`

Không có body. 200 OK, `value` là bảng vừa kích hoạt. Bảng đang active gọi lại: 200, không đổi gì. Lỗi: 404, 422 `PRICE_LIST_EMPTY` | `PRICE_LIST_TIER_MISSING` | `PRICE_LIST_CURRENCY_UNSUPPORTED`.

### 3.6 `POST /price-lists/{priceListId}/clone`

Không có body. 201 Created, `value` là bản sao: tên `"[tên] (Copy)"`, `isActive = false`, mọi dòng giá được sao chép với `priceListItemId` mới. Lỗi: 404.

### 3.7 `GET /price-lists/{priceListId}/items`

200 OK, `value` là mảng dòng giá (cấu trúc như phần tử `items` ở 3.2). Lỗi: 404.

### 3.8 `POST /price-lists/{priceListId}/items`

```json
{
  "itemCode": "STRAW", "itemName": "Extra straw", "itemType": "OTHER",
  "unit": "HORSE_DAY", "unitPrice": 10, "vehicleTier": null, "sortOrder": null
}
```

201 Created, `value` là dòng vừa tạo. Bảng đang active: 422 `ACTIVE_PRICELIST_LOCKED`. Trùng mã: 409 `DUPLICATE_ITEM_CODE`.

| Trường | Quy tắc |
|---|---|
| `itemCode` | Bắt buộc, 1–50 ký tự `A-Z`, `0-9`, `_` (không chấp nhận chữ thường) |
| `itemName` | Bắt buộc, tối đa 200 ký tự |
| `itemType` | Bắt buộc: `TRANSPORT_FEE`, `HORSE_SERVICE_FEE`, `HANDLING_FEE`, `COMPLIANCE_FEE`, `EMERGENCY_COST`, `OTHER` (không nhận số) |
| `unit` | Bắt buộc: `TRIP`, `HORSE`, `HORSE_DAY` |
| `unitPrice` | Bắt buộc, số nguyên VND, lớn hơn 0 và tối đa 10.000.000.000 |
| `vehicleTier` | Tùy chọn: `S`, `M`, `L` (không phân biệt hoa thường); rỗng = áp dụng mọi tier |
| `sortOrder` | Tùy chọn, 0–1.000.000; bỏ trống thì cách dòng cuối 10 |

### 3.9 `PUT /price-lists/{priceListId}/items/{priceListItemId}`

```json
{
  "itemName": "Feed and electrolyte water", "itemType": "HORSE_SERVICE_FEE", "unit": "HORSE_DAY",
  "unitPrice": 40, "vehicleTier": null, "sortOrder": 30, "lastUpdatedAt": "2026-11-04T00:00:00+00:00"
}
```

`itemCode` không đổi được. Quy tắc trường như 3.8, cộng `lastUpdatedAt` bắt buộc; `sortOrder` bỏ trống thì giữ nguyên. 200 OK, `value` là dòng đã lưu. Gửi lại dữ liệu cũ thì không đổi gì.

Bảng đang active bị khóa 100%: mọi thao tác sửa dòng giá trên bảng active đều trả 422 `ACTIVE_PRICELIST_LOCKED` (muốn thay đổi giá, bắt buộc phải nhân bản bảng giá, chỉnh sửa trên bản sao rồi kích hoạt). Lỗi khác: 400 `VALIDATION_ERROR`, 404 `PRICE_LIST_NOT_FOUND` | `PRICE_LIST_ITEM_NOT_FOUND`, 409 `PRICE_LIST_ITEM_MODIFIED`.

### 3.10 `DELETE /price-lists/{priceListId}/items/{priceListItemId}`

200 OK, `value = null`. Bảng đang active: 422 `ACTIVE_PRICELIST_LOCKED`. Lỗi: 404.

### 3.11 Lỗi mẫu

```json
{
  "isSuccess": false, "code": 400, "errorCode": "VALIDATION_ERROR", "message": "The input data is invalid",
  "errors": [ { "field": "taxRate", "message": "Tax rate must be between 0 and 100." } ],
  "value": null, "traceId": "0HN...", "timestamp": "2026-11-04T10:00:00+00:00"
}
```

```json
{
  "isSuccess": false, "code": 429, "errorCode": "TOO_MANY_REQUESTS",
  "message": "Too many requests. Please try again later.", "value": null, "traceId": "0HN...", "timestamp": "…"
}
```

### 3.12 API hóa đơn bị ảnh hưởng

Không đổi route hay JSON, nhưng giá trị thay đổi:

| API | Thay đổi |
|---|---|
| `POST /bookings/{bookingId}/invoices` (QUOTATION, DEPOSIT, FINAL) | Dòng phí, VAT và tỷ lệ cọc lấy từ bảng active. `InvoiceItem.price_list_item_id` được ghi. |
| `PUT /invoices/{invoiceId}` (draft) | Dựng lại theo bảng active hiện tại; ghi lại `Invoice.tax_rate`. |
| `GET /bookings/{bookingId}/invoices/suggestion` | Dòng gợi ý và `pricing.depositRatePercent`, `pricing.taxRatePercent` từ bảng active. Hai trường này nay là số thập phân (ví dụ `40.00`). |
| `GET /invoices/{invoiceId}` | `summary.taxRatePercent` lấy từ `Invoice.tax_rate` (0 với `CREDIT_NOTE`). |
| Đề xuất dòng phí của `FinancialReport` | Dòng phí lấy từ bảng active; "basis" của mỗi dòng suy ra từ `unit` và `vehicleTier`. |
| Mọi API tạo hóa đơn tự sinh khi có bảng giá nhưng không bảng nào active | 422 `NO_ACTIVE_PRICE_LIST` |

Công thức sinh dòng phí: lấy các dòng giá của bảng active có `vehicleTier` rỗng hoặc bằng tier của booking, xếp theo `sortOrder` rồi `itemCode`. Số lượng theo `unit` (mục BR-PL-05), đơn giá = `unitPrice`, mô tả = `itemName`. `Deposit` = `round(subtotal QUOTATION × depositRate / 100)`, làm tròn xa số 0. VAT = `round(subtotal × taxRate / 100)`.

---

## 4. Entity (C#)

### 4.1 `PriceList` — `Pegaxus.Repository/Entities/PriceList.cs`

```csharp
public partial class PriceList
{
    public Guid PriceListId { get; set; }
    public string Name { get; set; } = null!;
    public string Currency { get; set; } = "VND";
    public decimal TaxRate { get; set; }
    public decimal DepositRate { get; set; }
    public bool IsActive { get; set; }
    public DateTime CreatedAt { get; set; }
    public DateTime UpdatedAt { get; set; }
    public Guid? CreatedByAccountId { get; set; }
    public Guid? UpdatedByAccountId { get; set; }
    public virtual ICollection<PriceListItem> PriceListItems { get; set; } = new List<PriceListItem>();
}
```

### 4.2 `PriceListItem` — `Pegaxus.Repository/Entities/PriceListItem.cs`

```csharp
public partial class PriceListItem
{
    public Guid PriceListItemId { get; set; }
    public Guid PriceListId { get; set; }
    public string ItemCode { get; set; } = null!;
    public string ItemName { get; set; } = null!;
    public InvoiceItemType ItemType { get; set; }
    public string Unit { get; set; } = null!;      // TRIP | HORSE | HORSE_DAY
    public decimal UnitPrice { get; set; }
    public string? VehicleTier { get; set; }       // S | M | L | null
    public int SortOrder { get; set; }
    public DateTime CreatedAt { get; set; }
    public DateTime UpdatedAt { get; set; }
    public virtual PriceList PriceList { get; set; } = null!;
}
```

### 4.3 Thay đổi entity có sẵn

| Entity | Thêm | Ý nghĩa |
|---|---|---|
| `Invoice` | `decimal TaxRate` (mặc định 20) | VAT % dùng để tính `TaxAmount` lần dựng gần nhất |
| `InvoiceItem` | `Guid? PriceListItemId` | Dòng giá nguồn, không có FK |

### 4.4 Cấu hình EF

`Pegaxus.Repository/Configurations/PriceListConfiguration.cs` (chứa `PriceListConfiguration` và `PriceListItemConfiguration`). `DbSet<PriceList> PriceLists`, `DbSet<PriceListItem> PriceListItems` trong `AppDbContext`. `PriceListItem.ItemType` ánh xạ sang enum Postgres `invoice_item_type` trong `AppDbContext.EnumColumns.cs`. Cột `Invoice.TaxRate` dùng sentinel `-1` để EF phân biệt "chưa đặt" với `0` hợp lệ (credit note).

### 4.5 Module service — `Pegaxus.Service/PriceListService/`

| File | Nội dung |
|---|---|
| `IPriceListService.cs` | 10 phương thức tương ứng 10 endpoint |
| `Service.cs` | Constructor, helper (khóa, kiểm tra tier, audit, snapshot JSON, mapping) |
| `PriceLists.cs` | Danh sách, chi tiết, tạo, sửa, kích hoạt, nhân bản |
| `Items.cs` | Danh sách, thêm, sửa, xóa dòng giá |
| `Request.cs`, `Response.cs` | DTO (request dùng kiểu nullable để phát hiện trường thiếu) |
| `Validator/RequestValidators.cs` | FluentValidation, lỗi theo từng trường (camelCase) |

Phần engine (`Pegaxus.Service/InvoiceService/`): `PriceListSnapshot.cs` (bảng giá active ở dạng bất biến + `LoadActivePriceListAsync` + bảng giá mặc định trong code) và `QuotationCatalog.cs` (công thức thuần, không đụng DB). `QuotationOptions` và cấu hình `Quotation` trong `appsettings` đã bị bỏ.

Controller: `Pegaxus.API/Controllers/PriceListsController.cs`. Rate limit: `Pegaxus.API/Extensions/RateLimitingExtensions.cs` (policy `PriceListManagement` 30/phút, `PriceListItemManagement` 60/phút, chia theo `accountId` của JWT; `app.UseRateLimiter()` trong `Program.cs`).

---

## 5. Bảng trong database

Migration: `20261104112459_AddPriceLists`.

### 5.1 `PriceList`

| Cột | Kiểu | Key | Null | Ràng buộc / ý nghĩa |
|---|---|:-:|:-:|---|
| `price_list_id` | `uuid` | PK | No | |
| `name` | `varchar(200)` |  | No | |
| `currency` | `char(3)` |  | No | Mặc định `'VND'` |
| `tax_rate` | `numeric(5,2)` |  | No | CHECK `0..100` |
| `deposit_rate` | `numeric(5,2)` |  | No | CHECK `0..100` |
| `is_active` | `boolean` |  | No | Tối đa một dòng `true` |
| `created_at` | `timestamp without time zone` |  | No | |
| `updated_at` | `timestamp without time zone` |  | No | Version cho `lastUpdatedAt` |
| `created_by_account_id` | `uuid` | FK | Yes | `Account`; NULL với dữ liệu khởi tạo |
| `updated_by_account_id` | `uuid` | FK | Yes | `Account` |

| Tên | Loại | Nội dung |
|---|---|---|
| `PriceList_pkey` | PK | `price_list_id` |
| `PriceList_tax_rate_check` | CHECK | `tax_rate >= 0 AND tax_rate <= 100` |
| `PriceList_deposit_rate_check` | CHECK | `deposit_rate >= 0 AND deposit_rate <= 100` |
| `PriceList_single_active_idx` | Unique index | `is_active` với `WHERE is_active = true` |
| `PriceList_created_at_idx` | Index | `created_at` |
| `PriceList_created_by_account_id_fkey`, `PriceList_updated_by_account_id_fkey` | FK | tới `Account.account_id` |

### 5.2 `PriceListItem`

| Cột | Kiểu | Key | Null | Ràng buộc / ý nghĩa |
|---|---|:-:|:-:|---|
| `price_list_item_id` | `uuid` | PK | No | |
| `price_list_id` | `uuid` | FK | No | `ON DELETE CASCADE` |
| `item_code` | `varchar(50)` |  | No | Unique trong cùng `price_list_id` |
| `item_name` | `varchar(200)` |  | No | Mô tả của `InvoiceItem` được sinh |
| `item_type` | `invoice_item_type` |  | No | Enum Postgres có sẵn |
| `unit` | `varchar(50)` |  | No | `TRIP`, `HORSE`, `HORSE_DAY` (API kiểm tra) |
| `unit_price` | `numeric(18,2)` |  | No | CHECK `> 0`; API chỉ nhận số nguyên VND ≤ 10 tỷ |
| `vehicle_tier` | `varchar(10)` |  | Yes | CHECK `IS NULL OR IN ('S','M','L')` |
| `sort_order` | `integer` |  | No | |
| `created_at` | `timestamp without time zone` |  | No | |
| `updated_at` | `timestamp without time zone` |  | No | Version cho `lastUpdatedAt` |

| Tên | Loại | Nội dung |
|---|---|---|
| `PriceListItem_pkey` | PK | `price_list_item_id` |
| `PriceListItem_unit_price_check` | CHECK | `unit_price > 0` |
| `PriceListItem_vehicle_tier_check` | CHECK | `vehicle_tier IS NULL OR vehicle_tier IN ('S','M','L')` |
| `PriceListItem_price_list_id_item_code_key` | Unique index | `(price_list_id, item_code)` |
| `PriceListItem_price_list_id_fkey` | FK | tới `PriceList.price_list_id`, cascade |

### 5.3 Cột mới ở bảng có sẵn

| Bảng | Cột | Kiểu | Ghi chú |
|---|---|---|---|
| `Invoice` | `tax_rate` | `numeric(5,2) NOT NULL DEFAULT 20` | Migration đặt `0` cho các `CREDIT_NOTE` đã có |
| `InvoiceItem` | `price_list_item_id` | `uuid NULL` | **Không có FK**: dòng giá có thể bị xóa, hóa đơn vẫn giữ snapshot |

### 5.4 Dữ liệu khởi tạo

Bảng `PriceList`: id `00000000-0000-0000-0000-00000000b001`, tên "Default price list", `VND`, `tax_rate 20.00`, `deposit_rate 40.00`, `is_active = true`.

| `item_code` | `item_name` | `item_type` | `unit` | `unit_price` | `vehicle_tier` | `sort_order` |
|---|---|---|---|--:|:-:|--:|
| `TRUCK_S` | Base vehicle fare, Tier S | `TRANSPORT_FEE` | TRIP | 1,600 | S | 10 |
| `TRUCK_M` | Base vehicle fare, Tier M | `TRANSPORT_FEE` | TRIP | 2,400 | M | 10 |
| `TRUCK_L` | Base vehicle fare, Tier L | `TRANSPORT_FEE` | TRIP | 3,400 | L | 10 |
| `HORSE_LOAD` | Load and compartment surcharge | `TRANSPORT_FEE` | HORSE | 120 | | 20 |
| `FEEDING` | Feed and electrolyte water | `HORSE_SERVICE_FEE` | HORSE_DAY | 35 | | 30 |
| `MEDICAL` | Veterinary care and sterile bedding | `HORSE_SERVICE_FEE` | HORSE | 110 | | 40 |
| `HANDLING` | Hydraulic lift handling and e-POD | `HANDLING_FEE` | HORSE | 50 | | 50 |
| `DISINFECTION` | Vehicle biosecurity disinfection | `HANDLING_FEE` | TRIP | 150 | | 60 |
| `COMPLIANCE_FILING` | TRACES-NT and customs filing | `COMPLIANCE_FEE` | TRIP | 250 | | 70 |
| `CLINICAL_CHECK` | Clinical exam and microchip check at BCP | `COMPLIANCE_FEE` | HORSE | 90 | | 80 |
| `INSURANCE` | Equine transit liability insurance | `OTHER` | HORSE | 80 | | 90 |

Item id cố định `00000000-0000-0000-0000-00000000b101` … `b10b`.

### 5.5 Quan hệ

```
PriceList (1) ──< PriceListItem            (cascade)
Account   (1) ──< PriceList.created_by_account_id / updated_by_account_id
PriceListItem ··· InvoiceItem.price_list_item_id   (liên kết lỏng, không FK)
PriceList / PriceListItem ··· CatalogAuditLog      (entity_type + entity_id, liên kết lỏng)
```

### 5.6 Audit trong `CatalogAuditLog`

| `entity_type` | `action_type` | Khi nào |
|---|---|---|
| `PriceList` | `CREATE`, `UPDATE`, `ACTIVATE`, `DEACTIVATE`, `CLONE` | Tạo, sửa header, kích hoạt (bảng mới) / bị thay thế (bảng cũ), nhân bản |
| `PriceListItem` | `CREATE`, `UPDATE`, `DELETE` | Thêm, sửa, xóa dòng giá (kèm `summary` nêu `itemCode` và bảng giá) |

`before_data` / `after_data` là snapshot JSON (bảng giá: `Name`, `Currency`, `TaxRate`, `DepositRate`, `IsActive`; dòng giá: `ItemCode`, `ItemName`, `ItemType`, `Unit`, `UnitPrice`, `VehicleTier`, `SortOrder`).

```sql
SELECT created_at, entity_type, action_type, actor_account_id, summary
FROM "CatalogAuditLog"
WHERE entity_type IN ('PriceList', 'PriceListItem')
ORDER BY created_at DESC;
```

---

## 6. Kiểm thử

| File | Nội dung |
|---|---|
| `PriceList/PriceListTests.cs` | Tạo/sửa/kích hoạt/nhân bản/danh sách; validate; khóa bảng active; trùng `itemCode`; mất tier; audit; hóa đơn dùng bảng active (giá, VAT, tỷ lệ cọc lẻ, `price_list_item_id`, draft giữ `tax_rate` cho tới khi lưu lại); fallback mặc định và `NO_ACTIVE_PRICE_LIST` |
| `PriceList/PriceListHttpTests.cs` | Quyền (401/403), envelope lỗi 400/409, rate limit 30/phút và 60/phút theo từng người dùng, mỗi action có policy rate limit đúng |
| `Invoice/InvoiceQuotationTests.cs` | Bảng giá mặc định đủ tier và đơn vị hợp lệ, công thức theo dòng giá (đổi giá, tier, thứ tự, dòng thêm, unit lạ), tỷ lệ cọc lẻ; golden table 2–9 ngựa giữ nguyên |

Chưa có test chạy trên PostgreSQL thật cho: migration (up/down), partial unique index một bảng active, khóa dòng và transaction Serializable. Cần chạy bộ test Postgres (`PEGAXUS_TEST_CONNECTION_STRING`) trước khi deploy.

---

## 7. Lưu ý vận hành

- App tự chạy `MigrateAsync()` khi khởi động, nên bảng, cột mới và bảng giá mặc định xuất hiện ngay lần deploy đầu.
- Cấu hình `Quotation` trong `appsettings` không còn được đọc; bảng giá nằm trong DB.
- Đổi `taxRate` ảnh hưởng mọi hóa đơn (trừ `CREDIT_NOTE`) được tạo hoặc lưu lại sau khi kích hoạt, không chỉ báo giá. Draft DEPOSIT/FINAL tạo trước khi đổi vẫn giữ số cũ cho tới khi mở và lưu lại; khi issue, nếu dòng phí tính lại (ví dụ tiền cọc theo `depositRate` mới) khác draft thì trả `409 INVOICE_SOURCE_CHANGED`.
- Nhãn `pricing.version = "QUOTATION_V1"` trong response hóa đơn vẫn là hằng số.
- Không có API vô hiệu hóa bảng giá; để "tắt" bảng active phải kích hoạt bảng khác.
