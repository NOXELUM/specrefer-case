---
id: ENT-TransportPlan
links:
  required_by:
    - ref: UC-12
      why: "Trạng thái kế hoạch khi hủy hoặc trả cọc"
    - ref: UC-21
      why: "Trạng thái kế hoạch khi hủy hoặc trả cọc"
---
# ENT-TransportPlan: TransportPlan
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:222-243
# 10. `TransportPlan`

**Ý nghĩa bảng:** Kế hoạch vận hành của một Transport; có thể có nhiều phiên kế hoạch theo thời gian.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `transport_plan_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `TransportPlan`. |
| `transport_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Transport.transport_id`. |
| `plan_code` | `varchar(50)` |  | Yes | Mã duy nhất của TransportPlan. |
| `status` | `transport_plan_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `transport_plan_status`: DRAFT, PENDING, APPROVED, IN_PROGRESS, COMPLETED, CANCELLED. |
| `planned_start_at` | `timestamp` |  | No | Thời điểm dự kiến bắt đầu TransportPlan. |
| `planned_end_at` | `timestamp` |  | No | Thời điểm dự kiến kết thúc TransportPlan. |
| `planning_note` | `text` |  | No | Ghi chú trong quá trình lập TransportPlan. |
| `estimated_duration_minutes` | `int` |  | No | Thời lượng ước tính, tính bằng phút. |
| `estimated_distance_km` | `decimal(10,2)` |  | No | Tổng khoảng cách ước tính của TransportPlan, đơn vị km. |
| `origin_location_id` | `uuid` | FK | No | Location điểm đi của plan (V9); khớp từ toạ độ Booking hoặc LM chọn. NULL nếu chưa xác định. |
| `destination_location_id` | `uuid` | FK | No | Location điểm đến của plan (V9). |
| `approved_by_employee_id` | `uuid` | FK | No | Employee đã phê duyệt TransportPlan. |
| `approved_at` | `timestamp` |  | No | Thời điểm được phê duyệt. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

