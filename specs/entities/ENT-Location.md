# ENT-Location: Location
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:264-287
# 12. `Location`

**Ý nghĩa bảng:** Location: Địa điểm master trên bản đồ. Một địa điểm chỉ tạo một lần và có thể được nhiều Route tái sử dụng, ví dụ Thành phố Hồ Chí Minh.

**Soft delete:** Bảng này thuộc scope soft delete của V6. Record không bị xóa vật lý khi user thực hiện thao tác xóa.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `location_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Location`. |
| `location_name` | `varchar(200)` |  | Yes | Tên địa điểm. |
| `location_type` | `location_type` |  | No | Loại địa điểm trên bản đồ. Enum `location_type`: CITY, BORDER_GATE, AIRPORT, SEAPORT, STABLE, REST_STOP, OTHER. |
| `address` | `varchar(500)` |  | No | Địa chỉ chi tiết. |
| `city` | `varchar(100)` |  | No | Thành phố. |
| `state_province` | `varchar(100)` |  | No | Bang/tỉnh/thành hoặc đơn vị hành chính tương đương. |
| `country` | `varchar(100)` |  | Yes | Quốc gia. |
| `latitude` | `decimal(10,4)` |  | No | Vĩ độ của Location. |
| `longitude` | `decimal(10,4)` |  | No | Kinh độ của Location. |
| `location_note` | `text` |  | No | Ghi chú bổ sung về Location. |
| `is_deleted` | `boolean` |  | Yes | Cờ soft delete. `false` = record đang hoạt động/tồn tại về mặt logic; `true` = đã bị xóa logic nhưng vẫn giữ trong database để bảo toàn lịch sử và các FK. |
| `deleted_at` | `timestamp` |  | No | Thời điểm record bị soft delete; NULL nếu record chưa bị xóa logic. |
| `deleted_by_account_id` | `uuid` | FK | No | Account thực hiện thao tác soft delete; NULL nếu record chưa bị xóa hoặc việc xóa không có actor được ghi nhận. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

