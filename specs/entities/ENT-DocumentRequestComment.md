---
id: ENT-DocumentRequestComment
links:
  required_by:
    - ref: UC-30
      why: "Phản hồi về yêu cầu sửa chứng từ"
---
# ENT-DocumentRequestComment: DocumentRequestComment
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1199-1210
# 53. `DocumentRequestComment`

**Ý nghĩa bảng:** Lưu trao đổi giữa Customer và Transport Specialist trong phạm vi một `DocumentRequest`.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `document_request_comment_id` | `uuid` | PK | No | Khóa chính của bình luận. |
| `document_request_id` | `uuid` | FK | Yes | DocumentRequest mà bình luận thuộc về. |
| `author_account_id` | `uuid` | FK | Yes | Account tạo bình luận. |
| `message` | `varchar(2000)` |  | Yes | Nội dung trao đổi. |
| `created_at` | `timestamp` |  | Yes | Thời điểm tạo bình luận. |

