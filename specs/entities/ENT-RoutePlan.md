# ENT-RoutePlan: RoutePlan
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:244-263
# 11. `RoutePlan`

**Cập nhật BE:** bổ sung `primary_route_plan_id` (FK tự tham chiếu) và các trạng thái `PENDING_LEGAL_REVIEW`, `PENDING_MANAGER_APPROVAL`, `REJECTED_BY_MANAGER`, `APPROVED`.

**Ý nghĩa bảng:** RoutePlan: Một phương án kế hoạch tuyến đường thuộc một TransportPlan. Một TransportPlan có thể có nhiều RoutePlan, ví dụ phương án PRIMARY, BACKUP hoặc RETURN. Mỗi RoutePlan là tập hợp các RoutePlanRoute được sắp xếp nối tiếp từ điểm đầu đến điểm cuối.

**Business rule quan trọng:** `RoutePlan.transport_plan_id` không unique; quan hệ là `TransportPlan 1-N RoutePlan`. Việc giới hạn số lượng PRIMARY/BACKUP/RETURN đang hoạt động được kiểm tra ở business layer hoặc bằng constraint/index phù hợp, không bằng unique đơn trên `transport_plan_id`.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `route_plan_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `RoutePlan`. |
| `transport_plan_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `TransportPlan.transport_plan_id`. Một TransportPlan có thể được tham chiếu bởi nhiều RoutePlan. |
| `route_plan_code` | `varchar(50)` |  | Yes | Mã nghiệp vụ duy nhất của `RoutePlan`. |
| `status` | `route_plan_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `route_plan_status`: DRAFT, CONFIRMED, ACTIVE, COMPLETED, CANCELLED. |
| `total_distance_km` | `decimal(10,2)` |  | No | Tổng khoảng cách của RoutePlan, đơn vị km. |
| `estimated_duration_minutes` | `int` |  | No | Thời lượng ước tính, tính bằng phút. |
| `route_note` | `text` |  | No | Ghi chú về Route/RoutePlan. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

