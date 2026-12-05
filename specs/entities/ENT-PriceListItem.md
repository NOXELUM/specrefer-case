---
id: ENT-PriceListItem
links:
  required_by:
    - ref: UC-18
      why: "Dựng dòng phí báo giá từ bảng giá"
    - ref: UC-40
      why: "Mã, đơn vị tính và giá từng dòng"
    - ref: UC-41
      why: "Mã, đơn vị tính và giá từng dòng"
    - ref: API-F2-PRICE-LIST
      why: "Mã, đơn vị và giá của từng dòng"
---
# ENT-PriceListItem: PriceListItem
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1265-1282
# 57. `PriceListItem`

**Ý nghĩa bảng:** Một dòng giá định mức trong `PriceList`. Khi sinh hóa đơn, mỗi dòng giá thành một `InvoiceItem` (trừ dòng có `vehicle_tier` khác tier của booking). `item_name`, `unit_price` và số lượng được snapshot vào `InvoiceItem`; `InvoiceItem.price_list_item_id` trỏ ngược về dòng này nhưng không có FK nên xóa dòng giá không ảnh hưởng hóa đơn đã lập.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `price_list_item_id` | `uuid` | PK | No | Khóa chính định danh dòng giá. |
| `price_list_id` | `uuid` | FK | Yes | `PriceList` chứa dòng giá; xóa bảng giá thì xóa các dòng (cascade). |
| `item_code` | `varchar(50)` |  | Yes | Mã dòng giá, ký tự `A-Z`, `0-9`, `_`; unique trong cùng `price_list_id`. Mã chuẩn: `TRUCK_S`, `TRUCK_M`, `TRUCK_L`, `HORSE_LOAD`, `FEEDING`, `MEDICAL`, `HANDLING`, `DISINFECTION`, `COMPLIANCE_FILING`, `CLINICAL_CHECK`, `INSURANCE`. |
| `item_name` | `varchar(200)` |  | Yes | Tên hiển thị, dùng làm `description` của `InvoiceItem`. |
| `item_type` | `invoice_item_type` |  | Yes | Loại phí. Enum `invoice_item_type`: TRANSPORT_FEE, HORSE_SERVICE_FEE, HANDLING_FEE, COMPLIANCE_FEE, EMERGENCY_COST, OTHER. |
| `unit` | `varchar(50)` |  | Yes | Đơn vị tính: `TRIP` (số lượng 1), `HORSE` (theo số ngựa), `HORSE_DAY` (số ngựa x số ngày hành trình). |
| `unit_price` | `decimal(18,2)` |  | Yes | Đơn giá, lớn hơn 0 (CHECK); API chỉ nhận số nguyên VND. |
| `vehicle_tier` | `varchar(10)` |  | No | `S`, `M`, `L` (CHECK) hoặc NULL. Dòng có tier chỉ áp dụng khi booking thuộc tier đó: S 1-3 ngựa, M 4-6, L 7-9. |
| `sort_order` | `int` |  | Yes | Thứ tự dòng phí trên hóa đơn (tăng dần, sau đó theo `item_code`). |
| `created_at` | `timestamp` |  | Yes | Thời điểm tạo. |
| `updated_at` | `timestamp` |  | Yes | Lần sửa gần nhất; API dùng làm version. |

