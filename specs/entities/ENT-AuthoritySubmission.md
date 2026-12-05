---
id: ENT-AuthoritySubmission
links:
  required_by:
    - ref: UC-32
      why: "Lần nộp và kết quả cơ quan chức năng"
    - ref: UC-33
      why: "Lần nộp và kết quả cơ quan chức năng"
    - ref: UC-39
      why: "Lần nộp và kết quả cơ quan chức năng"
---
# ENT-AuthoritySubmission: AuthoritySubmission
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1012-1037
# 44. `AuthoritySubmission`

**Ý nghĩa bảng:** AuthoritySubmission: Một lần thực tế gửi ComplianceDossier tới cơ quan có thẩm quyền. Một dossier có thể được gửi nhiều lần nếu bị trả về hoặc từ chối.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `authority_submission_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `AuthoritySubmission`. |
| `compliance_dossier_id` | `uuid` | FK | Yes | ComplianceDossier được gửi trong lần submission này. |
| `submission_no` | `int` |  | Yes | Số thứ tự lần gửi dossier tới cơ quan. |
| `authority_name` | `varchar(200)` |  | Yes | Tên cơ quan có thẩm quyền nhận hồ sơ. |
| `status` | `authority_submission_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `authority_submission_status`: DRAFT, SUBMITTED, PENDING, APPROVED, REJECTED, RETURNED. |
| `submission_reference` | `varchar(150)` |  | No | Mã tham chiếu của lần nộp/gửi hồ sơ. |
| `submission_method` | `varchar(100)` |  | No | Phương thức nộp hồ sơ, ví dụ trực tiếp/portal/email tùy nghiệp vụ. |
| `submitted_by_account_id` | `uuid` | FK | Yes | Account ghi nhận lần nộp hồ sơ. |
| `is_required` | `boolean` |  | Yes | Cho biết authority submission có bắt buộc để ComplianceDossier được APPROVED hay không; mặc định `true`. |
| `permit_number` | `varchar(150)` |  | No | Số giấy phép/quyết định của cơ quan; bắt buộc khi decision là APPROVED. |
| `permit_issued_date` | `date` |  | No | Ngày cấp giấy phép/quyết định. |
| `permit_expiry_date` | `date` |  | No | Ngày hết hạn giấy phép/quyết định. |
| `revision_due_date` | `date` |  | No | Hạn phải bổ sung/sửa hồ sơ khi authority trả về yêu cầu chỉnh sửa. |
| `submitted_at` | `timestamp` |  | No | Thời điểm nghiệp vụ được gửi/submitted. |
| `response_received_at` | `timestamp` |  | No | Thời điểm nhận phản hồi từ cơ quan. |
| `decision_note` | `text` |  | No | Ghi chú/kết quả phản hồi của cơ quan. |
| `rejection_reason` | `text` |  | No | Lý do bị từ chối. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

