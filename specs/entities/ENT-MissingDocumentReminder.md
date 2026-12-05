---
id: ENT-MissingDocumentReminder
links:
  required_by:
    - ref: UC-31
      why: "Lịch sử nhắc nộp giấy tờ còn thiếu"
---
# ENT-MissingDocumentReminder: MissingDocumentReminder
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1211-1229
# 54. `MissingDocumentReminder`

**Ý nghĩa bảng:** Hàng đợi durable cho email nhắc Customer bổ sung hồ sơ còn thiếu. Worker cập nhật trạng thái gửi và retry khi lỗi.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `missing_document_reminder_id` | `uuid` | PK | No | Khóa chính của reminder. |
| `compliance_dossier_id` | `uuid` | FK | Yes | ComplianceDossier có tài liệu còn thiếu. |
| `recipient_account_id` | `uuid` | FK | Yes | Account nhận email nhắc. |
| `requirement_ids` | `uuid[]` |  | Yes | Danh sách DossierRequirement còn thiếu. |
| `due_date` | `date` |  | Yes | Hạn bổ sung hồ sơ. |
| `note` | `varchar(2000)` |  | No | Ghi chú trong reminder. |
| `automatic_date` | `date` |  | No | Ngày reminder tự động được tạo. |
| `created_at` | `timestamp` |  | Yes | Thời điểm tạo reminder. |
| `last_attempt_at` | `timestamp` |  | No | Lần gửi email gần nhất. |
| `email_sent_at` | `timestamp` |  | No | Thời điểm gửi email thành công. |
| `cancelled_at` | `timestamp` |  | No | Thời điểm reminder bị hủy. |
| `email_attempts` | `int` |  | Yes | Số lần worker thử gửi email. |

