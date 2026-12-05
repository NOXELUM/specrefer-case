---
id: ENT-DocumentVersion
links:
  required_by:
    - ref: UC-27
      why: "Tệp và số phiên bản chứng từ"
    - ref: UC-28
      why: "Tệp và số phiên bản chứng từ"
    - ref: UC-29
      why: "Tệp và số phiên bản chứng từ"
    - ref: UC-39
      why: "Tệp và số phiên bản chứng từ"
---
# ENT-DocumentVersion: DocumentVersion
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:942-959
# 40. `DocumentVersion`

**Ý nghĩa bảng:** DocumentVersion: Một phiên bản file cụ thể của ComplianceDocument. Khi giấy tờ bị sửa hoặc upload lại thì tạo version mới, không tạo ComplianceDocument mới.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `document_version_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `DocumentVersion`. |
| `compliance_document_id` | `uuid` | FK | Yes | ComplianceDocument logic mà file/version này thuộc về. |
| `version_no` | `int` |  | Yes | Số phiên bản. |
| `file_name` | `varchar(255)` |  | Yes | Tên file đã upload. |
| `file_url` | `varchar(1000)` |  | Yes | URL/vị trí lưu file. |
| `mime_type` | `varchar(100)` |  | No | MIME type của file, ví dụ application/pdf. |
| `file_size_bytes` | `bigint` |  | No | Kích thước file tính bằng byte. |
| `upload_note` | `text` |  | No | Ghi chú khi upload phiên bản file. |
| `uploaded_by_account_id` | `uuid` | FK | Yes | Account thực hiện upload version; có thể là Customer hoặc Transport Specialist. |
| `uploaded_at` | `timestamp` |  | Yes | Thời điểm upload file. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |

