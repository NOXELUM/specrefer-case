# ENT-Vehicle: Vehicle
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:343-374
# 15. `Vehicle`

**Cập nhật BE:** enum `vehicle_status` bổ sung `SUSPENDED` và `OUT_OF_SERVICE`.

**Ý nghĩa bảng:** Vehicle: Phương tiện vận chuyển master dùng chung cho ROAD, AIR hoặc SEA, ví dụ xe tải chở ngựa, máy bay hoặc tàu. Vehicle không thuộc cố định một TransportPlan; phương tiện được gán vào từng chặng RoutePlanRoute.

**Soft delete:** Bảng này thuộc scope soft delete của V6. Record không bị xóa vật lý khi user thực hiện thao tác xóa.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `vehicle_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Vehicle`. |
| `vehicle_code` | `varchar(50)` |  | Yes | Mã phương tiện duy nhất. |
| `vehicle_name` | `varchar(200)` |  | No | Tên/nhãn hiển thị của phương tiện. |
| `transport_mode` | `transport_mode` |  | Yes | Phương thức vận chuyển: ROAD, SEA hoặc AIR. Enum `transport_mode`: ROAD, SEA, AIR. |
| `license_plate` | `varchar(50)` |  | No | Biển số/định danh dạng biển số nếu phương tiện có. |
| `vehicle_type` | `varchar(100)` |  | No | Loại phương tiện cụ thể trong từng mode. |
| `manufacturer` | `varchar(100)` |  | No | Nhà sản xuất phương tiện. |
| `model` | `varchar(100)` |  | No | Model/dòng phương tiện. |
| `capacity_horses` | `int` |  | No | Số lượng Horse tối đa phương tiện có thể chở theo cấu hình hệ thống. |
| `status` | `vehicle_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `vehicle_status`: AVAILABLE, ASSIGNED, IN_USE, MAINTENANCE, INACTIVE. |
| `registration_number` | `varchar(100)` |  | No | Số đăng ký của phương tiện. |
| `registration_expiry_date` | `date` |  | No | Ngày hết hạn đăng ký phương tiện. |
| `insurance_number` | `varchar(100)` |  | No | Số hợp đồng/chứng nhận bảo hiểm phương tiện. |
| `insurance_expiry_date` | `date` |  | No | Ngày hết hạn bảo hiểm phương tiện. |
| `special_equipment` | `text` |  | No | Mô tả thiết bị đặc biệt có trên phương tiện. |
| `country` | `varchar(100)` |  | No | Mã quốc gia ISO-2 (ví dụ `FR`, `GB`) nơi phương tiện đang hoạt động; dùng để lọc phương tiện theo quốc gia xuất phát của chặng khi phân công. NULL nếu chưa xác định. |
| `is_deleted` | `boolean` |  | Yes | Cờ soft delete. `false` = record đang hoạt động/tồn tại về mặt logic; `true` = đã bị xóa logic nhưng vẫn giữ trong database để bảo toàn lịch sử và các FK. |
| `deleted_at` | `timestamp` |  | No | Thời điểm record bị soft delete; NULL nếu record chưa bị xóa logic. |
| `deleted_by_account_id` | `uuid` | FK | No | Account thực hiện thao tác soft delete; NULL nếu record chưa bị xóa hoặc việc xóa không có actor được ghi nhận. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

