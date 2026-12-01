# ENT-VehicleIncidentDetail: VehicleIncidentDetail
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:549-572
# 23. `VehicleIncidentDetail`

**Ý nghĩa bảng:** Chi tiết phần Vehicle của một IncidentReport.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `vehicle_incident_detail_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `VehicleIncidentDetail`. |
| `incident_report_id` | `uuid` | FK | Yes | IncidentReport mà chi tiết Vehicle này thuộc về; tối đa một VehicleIncidentDetail cho một IncidentReport. |
| `vehicle_id` | `uuid` | FK | Yes | Vehicle bị ảnh hưởng trong sự cố. |
| `incident_type` | `vehicle_incident_type` |  | Yes | Loại sự cố chi tiết của Vehicle hoặc Horse tùy bảng. Enum `vehicle_incident_type`: BREAKDOWN, ACCIDENT, TIRE_DAMAGE, ENGINE_FAILURE, TEMPERATURE_CONTROL_FAILURE, EQUIPMENT_FAILURE, OTHER. |
| `vehicle_condition` | `text` |  | No | Mô tả tình trạng phương tiện sau sự cố. |
| `damage_description` | `text` |  | No | Mô tả thiệt hại/hư hỏng phương tiện. |
| `vehicle_operable` | `boolean` |  | Yes | Cho biết phương tiện còn có thể vận hành hay không. |
| `repair_required` | `boolean` |  | Yes | Cho biết có cần sửa chữa phương tiện hay không. |
| `towing_required` | `boolean` |  | Yes | Cho biết có cần cứu hộ/kéo phương tiện hay không. |
| `replacement_vehicle_required` | `boolean` |  | Yes | Cho biết có cần phương tiện thay thế hay không. |
| `estimated_repair_cost` | `decimal(18,2)` |  | No | Chi phí sửa chữa ước tính. |
| `estimated_repair_hours` | `decimal(4,1)` |  | No | Số giờ sửa chữa ước tính. |
| `driver_safety_status` | `text` |  | No | Tình trạng an toàn của tài xế/phụ xe. |
| `cargo_condition_note` | `text` |  | No | Ghi chú tình trạng an toàn khoang chở ngựa. |
| `repair_note` | `text` |  | No | Ghi chú về việc sửa chữa. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

