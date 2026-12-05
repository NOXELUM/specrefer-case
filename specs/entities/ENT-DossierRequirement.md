---
id: ENT-DossierRequirement
links:
  required_by:
    - ref: UC-22
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: UC-24
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: UC-25
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: UC-26
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: UC-27
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: UC-28
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: UC-29
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: UC-30
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: UC-31
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: UC-38
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
---
# ENT-DossierRequirement: DossierRequirement
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:895-918
# 38. `DossierRequirement`

**Ý nghĩa bảng:** DossierRequirement: Một yêu cầu pháp lý thực tế đã được sinh ra trong ComplianceDossier của chuyến đi cụ thể, dựa trên loại ComplianceRequirement.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `dossier_requirement_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `DossierRequirement`. |
| `compliance_dossier_id` | `uuid` | FK | Yes | ComplianceDossier thực tế chứa requirement này. |
| `compliance_requirement_id` | `uuid` | FK | Yes | Loại requirement master mà instance thực tế này dựa trên. |
| `horse_id` | `uuid` | FK | No | Horse cụ thể mà requirement áp dụng. NULL nghĩa là requirement chung cho toàn chuyến; có giá trị nghĩa là requirement riêng cho Horse đó. |
| `status` | `dossier_requirement_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `dossier_requirement_status`: PENDING, REQUESTED, PROVIDED, SATISFIED, REJECTED, WAIVED. |
| `is_mandatory` | `boolean` |  | Yes | Cho biết requirement có bắt buộc hay không. |
| `is_deleted` | `boolean` |  | Yes | Cờ soft delete cho Optional DossierRequirement; requirement mandatory không được xóa logic. |
| `deleted_at` | `timestamp` |  | No | Thời điểm requirement bị soft delete. |
| `deleted_by_account_id` | `uuid` | FK | No | Account thực hiện soft delete requirement. |
| `due_date` | `date` |  | No | Ngày đến hạn thanh toán hoặc hoàn thành yêu cầu, tùy bảng. |
| `valid_until` | `date` |  | No | Ngày hết hiệu lực của requirement instance, được backend tính khi áp dụng từ `ComplianceRequirement.validity_period_days`. |
| `instruction` | `text` |  | No | Hướng dẫn chi tiết cách đáp ứng requirement. |
| `satisfied_at` | `timestamp` |  | No | Thời điểm requirement được xác nhận đã đáp ứng. |
| `waived_reason` | `text` |  | No | Lý do requirement được miễn/waive. |
| `note` | `text` |  | No | Ghi chú bổ sung. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

