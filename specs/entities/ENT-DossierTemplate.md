---
id: ENT-DossierTemplate
links:
  required_by:
    - ref: UC-23
      why: "Trạng thái và tiêu chí bộ mẫu hồ sơ"
    - ref: UC-24
      why: "Trạng thái và tiêu chí bộ mẫu hồ sơ"
---
# ENT-DossierTemplate: DossierTemplate
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:831-852
# 35. `DossierTemplate`

**Ý nghĩa bảng:** DossierTemplate: Bộ hồ sơ pháp lý mẫu cho một kịch bản vận chuyển. Template xác định thông thường cần những loại yêu cầu nào.

**Soft delete:** Bảng này thuộc scope soft delete của V6. Record không bị xóa vật lý khi user thực hiện thao tác xóa.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `dossier_template_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `DossierTemplate`. |
| `template_code` | `varchar(50)` |  | Yes | Mã bộ hồ sơ mẫu. |
| `template_name` | `varchar(200)` |  | Yes | Tên bộ hồ sơ mẫu. |
| `description` | `text` |  | No | Mô tả chi tiết. |
| `version_no` | `int` |  | Yes | Số phiên bản. |
| `status` | `dossier_template_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `dossier_template_status`: DRAFT, ACTIVE, INACTIVE. |
| `effective_from` | `date` |  | No | Ngày bắt đầu hiệu lực. |
| `effective_to` | `date` |  | No | Ngày kết thúc hiệu lực. |
| `is_deleted` | `boolean` |  | Yes | Cờ soft delete. `false` = record đang hoạt động/tồn tại về mặt logic; `true` = đã bị xóa logic nhưng vẫn giữ trong database để bảo toàn lịch sử và các FK. |
| `deleted_at` | `timestamp` |  | No | Thời điểm record bị soft delete; NULL nếu record chưa bị xóa logic. |
| `deleted_by_account_id` | `uuid` | FK | No | Account thực hiện thao tác soft delete; NULL nếu record chưa bị xóa hoặc việc xóa không có actor được ghi nhận. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

