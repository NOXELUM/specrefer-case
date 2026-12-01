# ENT-CatalogAuditLog: CatalogAuditLog
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1151-1167
# 50. `CatalogAuditLog`

**Ý nghĩa bảng:** CatalogAuditLog: Nhật ký append-only cho các thay đổi trên bảng catalog/master như `ComplianceRequirement`. Bảng này không thay thế `AuditDossier`, vì `AuditDossier` dùng cho các sự kiện trong phạm vi một `ComplianceDossier` cụ thể.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `catalog_audit_log_id` | `uuid` | PK | No | Khóa chính định danh dòng audit catalog. |
| `entity_type` | `varchar(100)` |  | Yes | Tên loại entity catalog bị thay đổi, ví dụ `ComplianceRequirement`. |
| `entity_id` | `uuid` |  | Yes | ID của entity catalog bị thay đổi. |
| `action_type` | `varchar(100)` |  | Yes | Loại hành động, ví dụ CREATE, UPDATE hoặc STATUS_CHANGED. |
| `actor_account_id` | `uuid` | FK | Yes | Account thực hiện thay đổi catalog. |
| `summary` | `varchar(500)` |  | No | Tóm tắt ngắn của thay đổi. |
| `before_data` | `jsonb` |  | Yes | Snapshot dữ liệu trước khi thay đổi. |
| `after_data` | `jsonb` |  | Yes | Snapshot dữ liệu sau khi thay đổi. |
| `reference_count_snapshot` | `jsonb` |  | No | Snapshot số lượng reference tại thời điểm thay đổi, nếu có. |
| `created_at` | `timestamp` |  | Yes | Thời điểm audit event được ghi nhận. |

