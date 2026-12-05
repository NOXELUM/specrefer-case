---
id: ENT-AuthoritySubmissionEvidenceFile
links:
  required_by:
    - ref: UC-32
      why: "Tệp chứng minh việc nộp hồ sơ"
    - ref: UC-33
      why: "Tệp chứng minh việc nộp hồ sơ"
---
# ENT-AuthoritySubmissionEvidenceFile: AuthoritySubmissionEvidenceFile
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1038-1054
# 45. `AuthoritySubmissionEvidenceFile`

**Ý nghĩa bảng:** AuthoritySubmissionEvidenceFile: File vật lý là bằng chứng phản hồi của cơ quan chức năng cho một lần `AuthoritySubmission`, ví dụ văn bản chấp nhận, từ chối hoặc yêu cầu bổ sung.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `authority_submission_evidence_file_id` | `uuid` | PK | No | Khóa chính định danh duy nhất file bằng chứng. |
| `authority_submission_id` | `uuid` | FK | Yes | Lần `AuthoritySubmission` mà file phản hồi thuộc về. |
| `evidence_type` | `authority_evidence_type` |  | Yes | Loại văn bản: ACCEPTANCE, REJECTION, ADDITIONAL_INFORMATION hoặc OTHER. |
| `uploaded_by_employee_id` | `uuid` | FK | Yes | Employee upload/lưu văn bản phản hồi vào hệ thống. |
| `file_name` | `varchar(255)` |  | Yes | Tên file vật lý. |
| `file_url` | `varchar(1000)` |  | Yes | URL/vị trí lưu file. |
| `mime_type` | `varchar(100)` |  | No | MIME type của file. |
| `file_size_bytes` | `bigint` |  | No | Kích thước file tính bằng byte. |
| `note` | `text` |  | No | Ghi chú về file hoặc phản hồi của cơ quan. |
| `created_at` | `timestamp` |  | Yes | Thời điểm file được ghi nhận. |

