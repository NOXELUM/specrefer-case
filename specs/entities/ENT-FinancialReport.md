# ENT-FinancialReport: FinancialReport
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:742-760
# 31. `FinancialReport`

**Ý nghĩa bảng:** FinancialReport: Báo cáo tài chính tổng hợp theo một Transport, được hệ thống sinh từ dữ liệu Invoice, InvoiceItem, Receipt và chi phí liên quan; không có trạng thái lưu nháp.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `financial_report_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `FinancialReport`. |
| `report_code` | `varchar(50)` |  | Yes | Mã báo cáo duy nhất. |
| `transport_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Transport.transport_id`. |
| `currency` | `varchar(3)` |  | Yes | Mã tiền tệ, thường theo chuẩn 3 ký tự như USD/VND. |
| `total_invoiced_amount` | `decimal(18,2)` |  | Yes | Tổng giá trị đã xuất hóa đơn cho Transport. |
| `total_paid_amount` | `decimal(18,2)` |  | Yes | Tổng số tiền đã thanh toán/xác nhận. |
| `total_emergency_cost` | `decimal(18,2)` |  | Yes | Tổng chi phí khẩn cấp liên quan đến Transport. |
| `outstanding_amount` | `decimal(18,2)` |  | Yes | Số tiền còn phải thu/chưa thanh toán. |
| `summary_note` | `text` |  | No | Ghi chú tổng hợp của báo cáo. |
| `generated_at` | `timestamp` |  | Yes | Thời điểm hệ thống sinh báo cáo. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

