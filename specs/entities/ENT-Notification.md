---
id: ENT-Notification
links:
  required_by:
    - ref: UC-19
      why: "Thông báo hóa đơn tới Customer"
---
# ENT-Notification: Notification
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1168-1185
# 51. `Notification`

**Ý nghĩa bảng:** Nội dung thông báo nghiệp vụ được tạo trong phạm vi một Transport.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `notification_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Notification`. |
| `transport_id` | `uuid` | FK | Yes | Transport làm ngữ cảnh chính của Notification. |
| `notification_type` | `notification_type` |  | Yes | Nhóm nghiệp vụ phát sinh Notification. Enum `notification_type`: BOOKING, TRANSPORT, ROUTE, HANDOVER, HORSE_HEALTH, INCIDENT, EMERGENCY_COST, PAYMENT, CLAIM, COMPLIANCE, DOCUMENT, SYSTEM. |
| `priority` | `notification_priority` |  | Yes | Mức độ ưu tiên của Notification. Enum `notification_priority`: LOW, NORMAL, HIGH, URGENT. |
| `title` | `varchar(200)` |  | Yes | Tiêu đề ngắn của bản ghi/nghiệp vụ. |
| `message` | `text` |  | Yes | Nội dung thông báo/yêu cầu gửi tới người nhận. |
| `reference_type` | `varchar(100)` |  | No | Tên loại entity nghiệp vụ mà Notification đang tham chiếu. |
| `reference_id` | `uuid` |  | No | ID của entity được tham chiếu bởi Notification; được kiểm tra bằng business logic. |
| `action_url` | `varchar(1000)` |  | No | URL/deep-link đưa người dùng tới màn hình liên quan. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `expires_at` | `timestamp` |  | No | Thời điểm token/notification hết hạn tùy bảng. |

