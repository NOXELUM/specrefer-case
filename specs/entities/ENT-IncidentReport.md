# ENT-IncidentReport: IncidentReport
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:522-548
# 22. `IncidentReport`

**Cập nhật BE:** bổ sung `transport_id`, `emergency_settlement_required`; `incident_category` bổ sung `ROUTE_CHANGE`.

**Ý nghĩa bảng:** IncidentReport: Báo cáo sự cố phát sinh trong quá trình vận chuyển. category gồm VEHICLE, HORSE_HEALTH hoặc BOTH.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `incident_report_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `IncidentReport`. |
| `incident_code` | `varchar(50)` |  | Yes | Mã nghiệp vụ duy nhất của `IncidentReport`. |
| `employee_id` | `uuid` | FK | Yes | Employee báo cáo sự cố. |
| `location_id` | `uuid` | FK | Yes | Location nơi sự cố xảy ra/được ghi nhận. |
| `category` | `incident_category` |  | Yes | Phạm vi sự cố: VEHICLE, HORSE_HEALTH hoặc BOTH. Enum `incident_category`: VEHICLE, HORSE_HEALTH, BOTH. |
| `severity` | `incident_severity` |  | Yes | Mức độ nghiêm trọng của sự cố. Enum `incident_severity`: LOW, MEDIUM, HIGH, CRITICAL. |
| `status` | `incident_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `incident_status`: REPORTED, PENDING, RESOLVED, CANCELLED. |
| `title` | `varchar(200)` |  | Yes | Tiêu đề ngắn của bản ghi/nghiệp vụ. |
| `description` | `text` |  | Yes | Mô tả chi tiết. |
| `occurred_at` | `timestamp` |  | Yes | Thời điểm sự cố xảy ra. |
| `reported_at` | `timestamp` |  | Yes | Thời điểm sự cố được báo cáo. |
| `immediate_action` | `text` |  | No | Hành động xử lý tức thời sau khi phát hiện sự cố. |
| `resolution_summary` | `text` |  | No | Tóm tắt cách sự cố/claim được giải quyết. |
| `resolved_at` | `timestamp` |  | No | Thời điểm nghiệp vụ được xử lý xong. |
| `cancelled_at` | `timestamp` |  | No | Thời điểm nghiệp vụ/bản ghi bị hủy. |
| `cancellation_reason` | `text` |  | No | Lý do hủy. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

