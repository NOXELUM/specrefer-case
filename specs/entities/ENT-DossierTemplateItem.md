---
id: ENT-DossierTemplateItem
links:
  required_by:
    - ref: UC-22
      why: "Các mục giấy tờ gắn vào bộ mẫu"
    - ref: UC-23
      why: "Các mục giấy tờ gắn vào bộ mẫu"
    - ref: UC-24
      why: "Các mục giấy tờ gắn vào bộ mẫu"
---
# ENT-DossierTemplateItem: DossierTemplateItem
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:853-868
# 36. `DossierTemplateItem`

**Ý nghĩa bảng:** DossierTemplateItem: Một dòng yêu cầu nằm trong DossierTemplate, dùng để liên kết Template với ComplianceRequirement và đánh dấu yêu cầu bắt buộc hay không.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `dossier_template_item_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `DossierTemplateItem`. |
| `dossier_template_id` | `uuid` | FK | Yes | DossierTemplate chứa requirement này. |
| `compliance_requirement_id` | `uuid` | FK | Yes | Loại ComplianceRequirement được đưa vào template. |
| `sequence_no` | `int` |  | Yes | Thứ tự requirement trong template. |
| `is_mandatory` | `boolean` |  | Yes | Cho biết requirement có bắt buộc hay không. |
| `applies_per_horse` | `boolean` |  | Yes | Cho biết khi Apply Template có tạo một `DossierRequirement` riêng cho từng Horse hay chỉ tạo một requirement chung; mặc định `false`. |
| `instruction` | `text` |  | No | Hướng dẫn chi tiết cách đáp ứng requirement. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

