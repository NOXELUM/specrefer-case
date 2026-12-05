---
id: ENT-InvoiceItem
links:
  required_by:
    - ref: UC-18
      why: "Dòng phí và khoản khấu trừ hóa đơn"
    - ref: UC-19
      why: "Dòng phí và khoản khấu trừ hóa đơn"
    - ref: UC-20
      why: "Dòng phí và khoản khấu trừ hóa đơn"
    - ref: UC-41
      why: "Đơn giá được chụp khi tạo báo giá"
---
# ENT-InvoiceItem: InvoiceItem
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:684-703
# 28. `InvoiceItem`

**Ý nghĩa bảng:** Một dòng phí/chi phí chi tiết trong Invoice.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `invoice_item_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `InvoiceItem`. |
| `invoice_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Invoice.invoice_id`. |
| `horse_id` | `uuid` | FK | No | Horse liên quan trực tiếp tới dòng phí; có thể NULL với phí chung. |
| `emergency_cost_request_id` | `uuid` | FK | No | EmergencyCostRequest được billing vào dòng này; NULL nếu không phải emergency cost. |
| `price_list_item_id` | `uuid` |  | No | `PriceListItem` mà dòng phí được sinh ra từ đó; NULL với dòng nhập tay hoặc dòng khấu trừ. Chỉ để truy vết, không có FK nên có thể trỏ tới dòng giá đã bị xóa. |
| `item_type` | `invoice_item_type` |  | Yes | Loại dòng phí của InvoiceItem. Enum `invoice_item_type`: TRANSPORT_FEE, HORSE_SERVICE_FEE, HANDLING_FEE, COMPLIANCE_FEE, EMERGENCY_COST, OTHER. |
| `description` | `varchar(500)` |  | Yes | Mô tả chi tiết. |
| `quantity` | `decimal(10,2)` |  | Yes | Số lượng tính phí của dòng InvoiceItem. |
| `unit_price` | `decimal(18,2)` |  | Yes | Đơn giá. |
| `line_amount` | `decimal(18,2)` |  | Yes | Thành tiền của dòng InvoiceItem. |
| `note` | `text` |  | No | Ghi chú bổ sung. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

