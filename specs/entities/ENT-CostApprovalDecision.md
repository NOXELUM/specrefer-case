# ENT-CostApprovalDecision: CostApprovalDecision
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:642-656
# 26. `CostApprovalDecision`

**Ý nghĩa bảng:** Quyết định duyệt hoặc từ chối một EmergencyCostRequest.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `cost_approval_decision_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `CostApprovalDecision`. |
| `emergency_cost_request_id` | `uuid` | FK | Yes | EmergencyCostRequest được quyết định; một request có tối đa một decision theo model hiện tại. |
| `employee_id` | `uuid` | FK | Yes | Employee đưa ra quyết định. |
| `decision` | `approval_decision` |  | Yes | Kết quả quyết định duyệt hoặc từ chối. Enum `approval_decision`: APPROVED, REJECTED. |
| `approved_amount` | `decimal(18,2)` |  | No | Số tiền thực tế được phê duyệt. |
| `decision_reason` | `text` |  | No | Lý do của quyết định. |
| `decided_at` | `timestamp` |  | Yes | Thời điểm đưa ra quyết định. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |

