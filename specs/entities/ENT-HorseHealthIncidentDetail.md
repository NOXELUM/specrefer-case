# ENT-HorseHealthIncidentDetail: HorseHealthIncidentDetail
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:573-598
# 24. `HorseHealthIncidentDetail`

**Ý nghĩa bảng:** Chi tiết ảnh hưởng sức khỏe lên từng Horse trong một IncidentReport.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `horse_health_incident_detail_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `HorseHealthIncidentDetail`. |
| `incident_report_id` | `uuid` | FK | Yes | IncidentReport chứa sự cố sức khỏe này. |
| `horse_id` | `uuid` | FK | Yes | Horse bị ảnh hưởng. |
| `incident_type` | `horse_incident_type` |  | Yes | Loại sự cố chi tiết của Vehicle hoặc Horse tùy bảng. Enum `horse_incident_type`: INJURY, DEHYDRATION, RESPIRATORY_ISSUE, FEVER, STRESS, COLIC, FATIGUE, OTHER. |
| `condition_description` | `text` |  | Yes | Mô tả tình trạng Horse trong sự cố. |
| `symptoms` | `text` |  | No | Các triệu chứng quan sát được. |
| `body_temperature_celsius` | `decimal(4,1)` |  | No | Nhiệt độ cơ thể Horse tại sự cố, đơn vị °C. |
| `heart_rate_bpm` | `int` |  | No | Nhịp tim, số nhịp mỗi phút. |
| `respiratory_rate_bpm` | `int` |  | No | Nhịp thở, số nhịp mỗi phút. |
| `first_aid_provided` | `text` |  | No | Sơ cứu đã thực hiện. |
| `veterinarian_required` | `boolean` |  | Yes | Cho biết có cần bác sĩ thú y hay không. |
| `veterinarian_contacted_at` | `timestamp` |  | No | Thời điểm liên hệ bác sĩ thú y. |
| `veterinarian_instruction` | `text` |  | No | Chỉ dẫn của bác sĩ thú y. |
| `medication_given` | `text` |  | No | Thuốc đã sử dụng. |
| `horse_transportable` | `boolean` |  | No | Cho biết Horse còn đủ điều kiện tiếp tục vận chuyển hay không. |
| `isolation_required` | `boolean` |  | Yes | Có cần cách ly ngựa hay không. Mặc định `false`. |
| `outcome_note` | `text` |  | No | Ghi chú kết quả sau xử lý sự cố. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

