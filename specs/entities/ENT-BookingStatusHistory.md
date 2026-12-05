---
id: ENT-BookingStatusHistory
links:
  required_by:
    - ref: UC-08
      why: "Lưu chuyển trạng thái yêu cầu vận chuyển"
    - ref: UC-11
      why: "Lưu chuyển trạng thái yêu cầu vận chuyển"
    - ref: UC-12
      why: "Lưu chuyển trạng thái yêu cầu vận chuyển"
    - ref: UC-15
      why: "Lưu chuyển trạng thái yêu cầu vận chuyển"
    - ref: UC-16
      why: "Lưu chuyển trạng thái yêu cầu vận chuyển"
    - ref: UC-17
      why: "Lưu chuyển trạng thái yêu cầu vận chuyển"
---
# ENT-BookingStatusHistory: BookingStatusHistory
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:187-203
# 8. `BookingStatusHistory`

**Ý nghĩa bảng:** BookingStatusHistory: Lịch sử thay đổi trạng thái Booking. type cho biết hành động nghiệp vụ nào đã gây ra thay đổi status.

**Lưu ý:** đây là business history/audit cho thay đổi trạng thái. Hệ thống không có centralized `AuditLog`; riêng compliance dossier có `AuditDossier` append-only.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `booking_status_history_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `BookingStatusHistory`. |
| `booking_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Booking.booking_id`. |
| `type` | `booking_history_type` |  | Yes | Loại hành động gây ra thay đổi Booking: SUBMIT, APPROVE, REJECT hoặc CANCEL. Enum `booking_history_type`: SUBMIT, APPROVE, REJECT, CANCEL. |
| `previous_status` | `booking_status` |  | No | Trạng thái trước khi hành động xảy ra. Enum `booking_status`: PENDING, APPROVED, REJECTED, CANCELLED. |
| `new_status` | `booking_status` |  | Yes | Trạng thái sau khi hành động xảy ra. Enum `booking_status`: PENDING, APPROVED, REJECTED, CANCELLED. |
| `changed_by_account_id` | `uuid` | FK | Yes | Account thực hiện hành động thay đổi trạng thái Booking. |
| `reason` | `text` |  | No | Lý do của hành động/thay đổi. |
| `changed_at` | `timestamp` |  | Yes | Thời điểm thay đổi trạng thái. |

