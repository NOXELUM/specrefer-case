# ENT-IncidentPhoto: IncidentPhoto
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:624-641
# 56. `IncidentPhoto`

**Ý nghĩa bảng:** Bảng ảnh dùng chung cho ảnh sự cố, ảnh chi tiết xe/ngựa và ảnh chứng từ chi phí khẩn cấp.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `incident_photo_id` | `uuid` | PK | No | Khóa chính của ảnh sự cố. |
| `incident_report_id` | `uuid` | FK | Yes | IncidentReport sở hữu ảnh. |
| `vehicle_incident_detail_id` | `uuid` | FK | No | Chi tiết sự cố xe liên quan; NULL nếu ảnh không thuộc nhóm xe. |
| `horse_health_incident_detail_id` | `uuid` | FK | No | Chi tiết sức khỏe ngựa liên quan; NULL nếu ảnh không thuộc nhóm ngựa. |
| `emergency_cost_request_id` | `uuid` | FK | No | Yêu cầu chi phí có ảnh biên lai/báo giá; NULL nếu ảnh không thuộc nhóm chi phí. |
| `photo_url` | `varchar(500)` |  | Yes | URL công khai của ảnh. |
| `caption` | `varchar(500)` |  | No | Chú thích ảnh. |
| `sort_order` | `int` |  | Yes | Thứ tự hiển thị, mặc định `0`. |
| `created_at` | `timestamp` |  | Yes | Thời điểm ảnh được tạo. |

**Quy tắc:** mỗi ảnh chỉ liên kết tối đa một nhóm chi tiết (`vehicle_incident_detail_id`, `horse_health_incident_detail_id` hoặc `emergency_cost_request_id`); cả ba có thể NULL nếu ảnh gắn chung cho IncidentReport.

