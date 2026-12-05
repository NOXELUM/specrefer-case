---
id: ENT-ComplianceDocument
links:
  required_by:
    - ref: UC-25
      why: "Metadata và trạng thái chứng từ đã nộp"
    - ref: UC-26
      why: "Metadata và trạng thái chứng từ đã nộp"
    - ref: UC-27
      why: "Metadata và trạng thái chứng từ đã nộp"
    - ref: UC-28
      why: "Metadata và trạng thái chứng từ đã nộp"
    - ref: UC-29
      why: "Metadata và trạng thái chứng từ đã nộp"
    - ref: UC-30
      why: "Metadata và trạng thái chứng từ đã nộp"
---
# ENT-ComplianceDocument: ComplianceDocument
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:919-941
# 39. `ComplianceDocument`

**Ý nghĩa bảng:** ComplianceDocument: Giấy tờ thực tế được cung cấp để đáp ứng một DossierRequirement. Đây là document logic, không phải từng file upload.

**Context:** đây là **document logic**; file upload cụ thể nằm ở `DocumentVersion`.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `compliance_document_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `ComplianceDocument`. |
| `dossier_requirement_id` | `uuid` | FK | Yes | DossierRequirement mà giấy tờ này dùng để đáp ứng; hiện model 1-0..1. |
| `document_code` | `varchar(50)` |  | Yes | Mã document logic. |
| `document_name` | `varchar(200)` |  | Yes | Tên giấy tờ thực tế. |
| `status` | `compliance_document_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `compliance_document_status`: PROVIDED, PENDING, APPROVED, REJECTED, EXPIRED. |
| `document_number` | `varchar(150)` |  | No | Số hiệu/số văn bản của giấy tờ. |
| `issuing_authority` | `varchar(200)` |  | No | Cơ quan ban hành/cấp giấy tờ hoặc requirement. |
| `issued_date` | `date` |  | No | Ngày giấy tờ được cấp. |
| `expiry_date` | `date` |  | No | Ngày hết hạn của giấy tờ. |
| `note` | `text` |  | No | Ghi chú bổ sung. |
| `created_by_account_id` | `uuid` | FK | Yes | Account tạo ComplianceDocument; dùng để lưu actor khi thao tác thay Customer. |
| `updated_by_account_id` | `uuid` | FK | Yes | Account cập nhật ComplianceDocument gần nhất. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

