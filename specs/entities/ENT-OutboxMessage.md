# ENT-OutboxMessage: OutboxMessage
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1230-1247
# 55. `OutboxMessage`

**Ý nghĩa bảng:** Lưu integration event trong cùng transaction với thay đổi nghiệp vụ. Worker xử lý sau commit cho email và SignalR.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `outbox_message_id` | `uuid` | PK | No | Khóa chính của outbox message. |
| `message_type` | `varchar(100)` |  | Yes | Loại message, hiện gồm `EMAIL` và `SIGNALR_ACCOUNT`. |
| `payload` | `text` |  | Yes | Payload JSON dành cho integration tương ứng. |
| `status` | `varchar(20)` |  | Yes | Trạng thái xử lý: `PENDING`, `PROCESSING`, `FAILED`, `PROCESSED`, `DEAD`. |
| `attempts` | `int` |  | Yes | Số lần xử lý thất bại. |
| `available_at` | `timestamp` |  | Yes | Thời điểm message đủ điều kiện xử lý/retry. |
| `locked_at` | `timestamp` |  | No | Thời điểm worker claim message. |
| `processed_at` | `timestamp` |  | No | Thời điểm xử lý thành công. |
| `last_error` | `text` |  | No | Lỗi gần nhất khi xử lý. |
| `created_at` | `timestamp` |  | Yes | Thời điểm tạo message trong transaction nghiệp vụ. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm cập nhật message gần nhất. |

