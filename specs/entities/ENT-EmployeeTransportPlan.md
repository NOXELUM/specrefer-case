# ENT-EmployeeTransportPlan: EmployeeTransportPlan
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:424-436
# 19. `EmployeeTransportPlan`

**Ý nghĩa bảng:** Bảng N-N phân công Employee tham gia một TransportPlan.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `employee_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Employee.employee_id`. |
| `transport_plan_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `TransportPlan.transport_plan_id`. |
| `responsibility` | `varchar(150)` |  | No | Trách nhiệm/vai trò cụ thể của Employee trong TransportPlan. |
| `assigned_at` | `timestamp` |  | Yes | Thời điểm được phân công/gán vào nghiệp vụ. |
| `is_primary` | `boolean` |  | Yes | Cho biết đây có phải nhân sự chính của phân công hay không. |
| `note` | `text` |  | No | Ghi chú bổ sung. |

