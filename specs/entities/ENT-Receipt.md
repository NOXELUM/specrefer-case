---
id: ENT-Receipt
links:
  required_by:
    - ref: UC-20
      why: "Trạng thái và số tiền biên nhận"
    - ref: UC-21
      why: "Trạng thái và số tiền biên nhận"
---
# ENT-Receipt: Receipt
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:704-723
# 29. `Receipt`

**Ý nghĩa bảng:** Một lần ghi nhận thanh toán cho Invoice.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `receipt_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Receipt`. |
| `receipt_code` | `varchar(50)` |  | Yes | Mã nghiệp vụ duy nhất của `Receipt`. |
| `invoice_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Invoice.invoice_id`. |
| `amount` | `decimal(18,2)` |  | Yes | Số tiền của giao dịch/bản ghi. |
| `currency` | `varchar(3)` |  | Yes | Mã tiền tệ, thường theo chuẩn 3 ký tự như USD/VND. |
| `payment_method` | `payment_method` |  | Yes | Phương thức thanh toán. Enum `payment_method`: CASH, BANK_TRANSFER, OTHER. |
| `status` | `receipt_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `receipt_status`: PENDING, CONFIRMED, FAILED, REFUNDED. |
| `transaction_reference` | `varchar(150)` |  | No | Mã tham chiếu giao dịch từ ngân hàng/cổng thanh toán/hệ thống ngoài. |
| `paid_at` | `timestamp` |  | No | Thời điểm ghi nhận thanh toán. |
| `confirmed_at` | `timestamp` |  | No | Thời điểm giao dịch được xác nhận. |
| `note` | `text` |  | No | Ghi chú bổ sung. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

