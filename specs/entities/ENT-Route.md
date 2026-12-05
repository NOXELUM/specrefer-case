# ENT-Route: Route
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:288-310
# 13. `Route`

**Ý nghĩa bảng:** Route: Một tuyến đường có hướng nối từ một Location bắt đầu đến một Location kết thúc. Route có thể được tái sử dụng trong nhiều RoutePlan.

**Soft delete:** Bảng này thuộc scope soft delete của V6. Record không bị xóa vật lý khi user thực hiện thao tác xóa.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `route_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Route`. |
| `route_code` | `varchar(50)` |  | Yes | Mã nghiệp vụ duy nhất của `Route`. |
| `from_location_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Location.location_id`. |
| `to_location_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Location.location_id`. |
| `route_name` | `varchar(200)` |  | No | Tên mô tả của Route. |
| `transport_mode` | `transport_mode` |  | Yes | Phương thức vận chuyển: ROAD, SEA hoặc AIR. Enum `transport_mode`: ROAD, SEA, AIR. |
| `distance_km` | `decimal(10,2)` |  | No | Khoảng cách của tuyến, tính bằng km. |
| `estimated_duration_minutes` | `int` |  | No | Thời lượng ước tính, tính bằng phút. |
| `route_note` | `text` |  | No | Ghi chú về Route/RoutePlan. |
| `is_deleted` | `boolean` |  | Yes | Cờ soft delete. `false` = record đang hoạt động/tồn tại về mặt logic; `true` = đã bị xóa logic nhưng vẫn giữ trong database để bảo toàn lịch sử và các FK. |
| `deleted_at` | `timestamp` |  | No | Thời điểm record bị soft delete; NULL nếu record chưa bị xóa logic. |
| `deleted_by_account_id` | `uuid` | FK | No | Account thực hiện thao tác soft delete; NULL nếu record chưa bị xóa hoặc việc xóa không có actor được ghi nhận. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

