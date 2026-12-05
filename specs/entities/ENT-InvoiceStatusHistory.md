---
id: ENT-InvoiceStatusHistory
links:
  required_by:
    - ref: UC-18
      why: "Lưu chuyển trạng thái hóa đơn"
    - ref: UC-19
      why: "Lưu chuyển trạng thái hóa đơn"
    - ref: UC-21
      why: "Lưu chuyển trạng thái hóa đơn"
---
# ENT-InvoiceStatusHistory: InvoiceStatusHistory
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:724-741
# 30. `InvoiceStatusHistory`

**Ý nghĩa bảng:** InvoiceStatusHistory: Lịch sử thay đổi trạng thái Invoice. type cho biết hành động nghiệp vụ gây ra thay đổi; changed_by_account_id có thể null nếu hệ thống tự động thực hiện, ví dụ MARK_OVERDUE.

**Lưu ý:** đây là business history/audit cho thay đổi trạng thái. Hệ thống không có centralized `AuditLog`; riêng compliance dossier có `AuditDossier` append-only.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `invoice_status_history_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `InvoiceStatusHistory`. |
| `invoice_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Invoice.invoice_id`. |
| `type` | `invoice_history_type` |  | Yes | Loại hành động gây thay đổi Invoice: CREATE, ISSUE, RECORD_PAYMENT, MARK_OVERDUE hoặc CANCEL. Enum `invoice_history_type`: CREATE, ISSUE, RECORD_PAYMENT, MARK_OVERDUE, CANCEL. |
| `previous_status` | `invoice_status` |  | No | Trạng thái trước khi hành động xảy ra. Enum `invoice_status`: DRAFT, ISSUED, PARTIALLY_PAID, PAID, OVERDUE, CANCELLED. |
| `new_status` | `invoice_status` |  | Yes | Trạng thái sau khi hành động xảy ra. Enum `invoice_status`: DRAFT, ISSUED, PARTIALLY_PAID, PAID, OVERDUE, CANCELLED. |
| `changed_by_account_id` | `uuid` | FK | No | Account thực hiện thay đổi; có thể NULL nếu hệ thống tự động thực hiện, ví dụ MARK_OVERDUE. |
| `reason` | `text` |  | No | Lý do của hành động/thay đổi. |
| `changed_at` | `timestamp` |  | Yes | Thời điểm thay đổi trạng thái. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |

