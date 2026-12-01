# ENT-AccountNotification: AccountNotification
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1186-1198
# 52. `AccountNotification`

**Ý nghĩa bảng:** Bảng N-N giữa Account và Notification, đồng thời lưu trạng thái nhận/đọc theo từng Account.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `account_id` | `uuid` | FK | Yes | Account nhận Notification. |
| `notification_id` | `uuid` | FK | Yes | Notification được gửi tới Account. |
| `status` | `recipient_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `recipient_status`: PENDING, DELIVERED, READ, FAILED. |
| `delivered_at` | `timestamp` |  | No | Thời điểm Notification được giao tới Account. |
| `read_at` | `timestamp` |  | No | Thời điểm Account đọc Notification. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |

