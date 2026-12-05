# ENT-TransportPlanProvider: TransportPlanProvider
# 18. `TransportPlanProvider`

**Ý nghĩa bảng:** Bảng N-N gán TransportProvider vào TransportPlan.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `transport_plan_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `TransportPlan.transport_plan_id`. |
| `transport_provider_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `TransportProvider.transport_provider_id`. |
| `service_type` | `varchar(100)` |  | No | Loại dịch vụ provider cung cấp trong plan này. |
| `assigned_at` | `timestamp` |  | Yes | Thời điểm được phân công/gán vào nghiệp vụ. |
| `note` | `text` |  | No | Ghi chú bổ sung. |

