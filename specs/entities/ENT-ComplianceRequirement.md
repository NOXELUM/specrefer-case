---
id: ENT-ComplianceRequirement
links:
  required_by:
    - ref: UC-22
      why: "Mã và phạm vi loại giấy tờ pháp lý"
    - ref: UC-23
      why: "Mã và phạm vi loại giấy tờ pháp lý"
    - ref: UC-25
      why: "Mã và phạm vi loại giấy tờ pháp lý"
---
# ENT-ComplianceRequirement: ComplianceRequirement
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:805-830
# 34. `ComplianceRequirement`

**Ý nghĩa bảng:** ComplianceRequirement: Danh mục master các loại yêu cầu pháp lý hoặc loại giấy tờ mà hệ thống biết có thể cần trong hồ sơ.

**Soft delete:** Bảng này thuộc scope soft delete của V6. Record không bị xóa vật lý khi user thực hiện thao tác xóa.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `compliance_requirement_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `ComplianceRequirement`. |
| `requirement_code` | `varchar(50)` |  | Yes | Mã master của loại yêu cầu pháp lý. |
| `requirement_name` | `varchar(200)` |  | Yes | Tên loại yêu cầu pháp lý. |
| `description` | `text` |  | No | Mô tả chi tiết. |
| `country` | `varchar(100)` |  | No | Quốc gia/phạm vi quốc gia áp dụng requirement; có thể lưu mã ISO hoặc tên quốc gia theo quy ước backend. |
| `category` | `compliance_requirement_category` |  | Yes | Nhóm requirement: QUARANTINE, CUSTOMS, TRANSPORT, HORSE_HEALTH, HORSE_IDENTITY hoặc OTHER. |
| `issuing_authority` | `varchar(200)` |  | No | Cơ quan ban hành/cấp giấy tờ hoặc requirement. |
| `bcp_code` | `varchar(50)` |  | No | Mã BCP liên quan đến requirement kiểm dịch. |
| `legal_basis` | `text` |  | No | Căn cứ pháp lý của requirement. |
| `validity_required` | `boolean` |  | Yes | Cho biết loại giấy tờ/yêu cầu này có cần kiểm tra thời hạn hiệu lực hay không. |
| `validity_period_days` | `int` |  | No | Số ngày hiệu lực mặc định khi requirement được áp dụng vào một dossier; NULL nếu không có quy định số ngày cố định. |
| `status` | `compliance_requirement_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `compliance_requirement_status`: ACTIVE, INACTIVE. |
| `is_deleted` | `boolean` |  | Yes | Cờ soft delete. `false` = record đang hoạt động/tồn tại về mặt logic; `true` = đã bị xóa logic nhưng vẫn giữ trong database để bảo toàn lịch sử và các FK. |
| `deleted_at` | `timestamp` |  | No | Thời điểm record bị soft delete; NULL nếu record chưa bị xóa logic. |
| `deleted_by_account_id` | `uuid` | FK | No | Account thực hiện thao tác soft delete; NULL nếu record chưa bị xóa hoặc việc xóa không có actor được ghi nhận. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

