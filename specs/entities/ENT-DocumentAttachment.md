---
id: ENT-DocumentAttachment
links:
  required_by:
    - ref: UC-27
      why: "Nhiều tệp thuộc một phiên bản chứng từ"
    - ref: UC-28
      why: "Nhiều tệp thuộc một phiên bản chứng từ"
---
# ENT-DocumentAttachment: DocumentAttachment
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:960-974
# 41. `DocumentAttachment`

**Ý nghĩa bảng:** DocumentAttachment: Một file vật lý cụ thể thuộc một `DocumentVersion`. Một version có thể có nhiều attachment, ví dụ nhiều ảnh của các trang hộ chiếu ngựa.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `document_attachment_id` | `uuid` | PK | No | Khóa chính định danh duy nhất file attachment. |
| `document_version_id` | `uuid` | FK | Yes | `DocumentVersion` mà file này thuộc về. |
| `file_name` | `varchar(255)` |  | Yes | Tên file vật lý. |
| `file_url` | `varchar(1000)` |  | Yes | URL/vị trí lưu file. |
| `mime_type` | `varchar(100)` |  | No | MIME type của file. |
| `file_size_bytes` | `bigint` |  | No | Kích thước file tính bằng byte. |
| `sort_order` | `int` |  | Yes | Thứ tự hiển thị/xử lý file trong cùng một `DocumentVersion`; unique theo `document_version_id`. |
| `created_at` | `timestamp` |  | Yes | Thời điểm attachment được tạo. |

