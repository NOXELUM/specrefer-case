# ENT-HorseHealthLog: HorseHealthLog
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:490-521
# 21. `HorseHealthLog`

**Ý nghĩa bảng:** Nhật ký kiểm tra sức khỏe Horse trong quá trình vận chuyển.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `horse_health_log_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `HorseHealthLog`. |
| `transport_id` | `uuid` | FK | Yes | Transport mà health log này phát sinh trong đó. |
| `horse_id` | `uuid` | FK | Yes | Horse được kiểm tra. |
| `employee_id` | `uuid` | FK | Yes | Employee thực hiện/ghi nhận lần kiểm tra sức khỏe. |
| `log_type` | `horse_health_log_type` |  | Yes | Loại health check/log theo thời điểm nghiệp vụ. Enum `horse_health_log_type`: PRE_TRIP_CHECK, ROUTINE_CHECK, BORDER_CHECK, REST_STOP_CHECK, INCIDENT_FOLLOWUP, POST_TRIP_CHECK, OTHER. |
| `health_status` | `horse_health_status` |  | Yes | Đánh giá tổng quát sức khỏe Horse tại lần kiểm tra. Enum `horse_health_status`: NORMAL, OBSERVATION_REQUIRED, AT_RISK, CRITICAL. |
| `checked_at` | `timestamp` |  | Yes | Thời điểm thực hiện kiểm tra sức khỏe. |
| `temperature_celsius` | `decimal(4,1)` |  | No | Nhiệt độ cơ thể Horse, đơn vị °C. |
| `heart_rate_bpm` | `int` |  | No | Nhịp tim, số nhịp mỗi phút. |
| `respiratory_rate_bpm` | `int` |  | No | Nhịp thở, số nhịp mỗi phút. |
| `hydration_status` | `hydration_status` |  | No | Mức độ mất nước của Horse. Enum `hydration_status`: NORMAL, MILD_DEHYDRATION, MODERATE_DEHYDRATION, SEVERE_DEHYDRATION. |
| `behavior_note` | `text` |  | No | Ghi chú hành vi của Horse. |
| `symptom_note` | `text` |  | No | Ghi chú triệu chứng. |
| `injury_note` | `text` |  | No | Ghi chú chấn thương. |
| `feeding_note` | `text` |  | No | Ghi chú việc cho ăn. |
| `hydration_note` | `text` |  | No | Ghi chú bổ sung về tình trạng/cách bù nước. |
| `treatment_provided` | `text` |  | No | Biện pháp điều trị/chăm sóc đã thực hiện. |
| `medication_given` | `text` |  | No | Thuốc đã sử dụng. |
| `veterinarian_required` | `boolean` |  | Yes | Cho biết có cần bác sĩ thú y hay không. |
| `veterinarian_note` | `text` |  | No | Ghi chú của/liên quan tới bác sĩ thú y. |
| `location_description` | `varchar(500)` |  | No | Mô tả vị trí nơi thực hiện health check. |
| `photo_urls` | `varchar(500)[]` |  | Yes | Danh sách tối đa 5 URL ảnh bằng chứng/minh họa của lần kiểm tra; mặc định mảng rỗng, không có phần tử null. |
| `general_note` | `text` |  | No | Ghi chú chung. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

