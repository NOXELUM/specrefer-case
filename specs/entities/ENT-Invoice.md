---
id: ENT-Invoice
links:
  required_by:
    - ref: UC-12
      why: "Loại, trạng thái và tổng tiền hóa đơn"
    - ref: UC-18
      why: "Loại, trạng thái và tổng tiền hóa đơn"
    - ref: UC-19
      why: "Loại, trạng thái và tổng tiền hóa đơn"
    - ref: UC-20
      why: "Loại, trạng thái và tổng tiền hóa đơn"
    - ref: UC-21
      why: "Loại, trạng thái và tổng tiền hóa đơn"
    - ref: UC-40
      why: "Thuế suất và bảng giá chụp tại lúc lập"
---
# ENT-Invoice: Invoice
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:657-683
# 27. `Invoice`

**Ý nghĩa bảng:** Hóa đơn phát sinh cho Booking.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `invoice_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Invoice`. |
| `invoice_code` | `varchar(50)` |  | Yes | Mã nghiệp vụ duy nhất của `Invoice`. |
| `booking_id` | `uuid` | FK | Yes | Booking mà hóa đơn này được lập cho. |
| `employee_id` | `uuid` | FK | Yes | Employee phụ trách/lập hóa đơn. |
| `type` | `invoice_type` |  | Yes | Loại chứng từ tài chính: QUOTATION (báo giá), DEPOSIT (đặt cọc), FINAL (quyết toán cuối), SUPPLEMENTARY (phát sinh thêm) hoặc CREDIT_NOTE (điều chỉnh giảm/hoàn tiền). Mặc định là QUOTATION. Các loại hóa đơn của cùng một Booking được truy xuất qua `booking_id`. |
| `status` | `invoice_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `invoice_status`: DRAFT, ISSUED, PARTIALLY_PAID, PAID, OVERDUE, CANCELLED. |
| `currency` | `varchar(3)` |  | Yes | Mã tiền tệ, thường theo chuẩn 3 ký tự như USD/VND. |
| `subtotal` | `decimal(18,2)` |  | Yes | Tổng tiền trước giảm giá và thuế. |
| `discount_amount` | `decimal(18,2)` |  | Yes | Số tiền giảm giá. |
| `tax_amount` | `decimal(18,2)` |  | Yes | Số tiền thuế. |
| `tax_rate` | `decimal(5,2)` |  | Yes | VAT % dùng để tính `tax_amount`, lấy từ `PriceList` đang active khi hóa đơn được dựng hoặc lưu lại; `CREDIT_NOTE` là 0. Mặc định 20 cho hóa đơn cũ. |
| `total_amount` | `decimal(18,2)` |  | Yes | Tổng tiền cuối cùng của hóa đơn. |
| `issued_at` | `timestamp` |  | No | Thời điểm hóa đơn được phát hành. |
| `due_date` | `timestamp` |  | No | Thời điểm đến hạn thanh toán (UTC, có cả giờ). Job nền chạy mỗi giờ đánh dấu hóa đơn `OVERDUE` khi quá hạn. |
| `paid_at` | `timestamp` |  | No | Thời điểm ghi nhận thanh toán. |
| `cancelled_at` | `timestamp` |  | No | Thời điểm nghiệp vụ/bản ghi bị hủy. |
| `cancellation_reason` | `text` |  | No | Lý do hủy. |
| `billing_note` | `text` |  | No | Ghi chú liên quan đến hóa đơn/thanh toán. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

