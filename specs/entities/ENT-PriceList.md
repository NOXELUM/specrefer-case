---
id: ENT-PriceList
links:
  required_by:
    - ref: UC-18
      why: "Chọn bảng giá đang hoạt động"
    - ref: UC-40
      why: "Trạng thái kích hoạt và thuế suất bảng giá"
    - ref: UC-41
      why: "Trạng thái kích hoạt và thuế suất bảng giá"
    - ref: API-F2-PRICE-LIST
      why: "Các trường và trạng thái của bảng giá"
---
# ENT-PriceList: PriceList
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1248-1264
# 56. `PriceList`

**Ý nghĩa bảng:** Header của một bảng giá định mức cho hóa đơn `QUOTATION`, `DEPOSIT`, `FINAL`. Tại mỗi thời điểm chỉ có đúng một bảng `is_active = true`, được DB bảo vệ bằng partial unique index `PriceList_single_active_idx`. Bảng active bị khóa: Logistics Manager clone, sửa bản sao rồi kích hoạt. Migration tạo sẵn bảng "Default price list" (VND, VAT 20%, cọc 40%) với 11 dòng giá bằng bảng giá cũ trong `business/quotation.md`. Mỗi thay đổi được ghi vào `CatalogAuditLog` với `entity_type = PriceList`.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `price_list_id` | `uuid` | PK | No | Khóa chính định danh bảng giá. |
| `name` | `varchar(200)` |  | Yes | Tên bảng giá, ví dụ "Bảng Giá Q1-2027". |
| `currency` | `char(3)` |  | Yes | Mã tiền tệ ISO 4217, mặc định `VND`. Chỉ bảng VND được kích hoạt. |
| `tax_rate` | `decimal(5,2)` |  | Yes | VAT %, từ 0 đến 100 (CHECK). Áp dụng cho hóa đơn tạo hoặc lưu khi bảng này active; `CREDIT_NOTE` luôn 0%. |
| `deposit_rate` | `decimal(5,2)` |  | Yes | Tỷ lệ cọc % trên subtotal báo giá, từ 0 đến 100 (CHECK). |
| `is_active` | `boolean` |  | Yes | Bảng giá đang dùng để sinh hóa đơn. Tối đa một dòng `true`. |
| `created_at` | `timestamp` |  | Yes | Thời điểm tạo. |
| `updated_at` | `timestamp` |  | Yes | Lần sửa gần nhất; API dùng làm version (`lastUpdatedAt`). |
| `created_by_account_id` | `uuid` | FK | No | Account tạo bảng giá; NULL với bảng giá khởi tạo bởi migration. |
| `updated_by_account_id` | `uuid` | FK | No | Account sửa hoặc kích hoạt gần nhất. |

