---
id: ENT-AuditDossier
links:
  required_by:
    - ref: UC-39
      why: "Bản ghi kiểm toán hồ sơ pháp lý"
---
# ENT-AuditDossier: AuditDossier
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1132-1150
# 49. `AuditDossier`

**Ý nghĩa bảng:** AuditDossier: Nhật ký append-only của `ComplianceDossier`. Bản ghi chỉ được thêm mới, không được sửa/xóa qua API.

**Polymorphic target:** `target_entity + target_id` trỏ tới entity bị tác động, ví dụ `ComplianceDossier`, `DossierRequirement`, `DocumentVersion`, `AuthoritySubmission`, `QuarantineProof` hoặc `CustomsClearanceProof`. Cặp này phải được backend validate.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `audit_dossier_id` | `uuid` | PK | No | Khóa chính định danh dòng audit. |
| `compliance_dossier_id` | `uuid` | FK | Yes | Dossier làm phạm vi của sự kiện audit. |
| `action_type` | `varchar(100)` |  | Yes | Loại hành động, ví dụ DOSSIER_INITIALIZED, DOCUMENT_VERSION_SUBMITTED, DOCUMENT_REVIEW_APPROVED, AUTHORITY_SUBMITTED, PROOF_VERIFIED. |
| `target_entity` | `varchar(100)` |  | Yes | Tên entity bị tác động. |
| `target_id` | `uuid` |  | No | ID của target entity; nullable nếu sự kiện không gắn một record cụ thể. |
| `actor_account_id` | `uuid` | FK | Yes | Account thực hiện hành động. |
| `summary` | `varchar(500)` |  | No | Tóm tắt ngắn của sự kiện. |
| `details` | `jsonb` |  | No | Chi tiết mở rộng trước/sau, metadata hoặc nội dung audit. |
| `visibility` | `audit_visibility` |  | Yes | PUBLIC hoặc INTERNAL; dùng để giới hạn nội dung Customer được xem. |
| `created_at` | `timestamp` |  | Yes | Thời điểm sự kiện được ghi nhận. |

