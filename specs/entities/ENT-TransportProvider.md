# ENT-TransportProvider: TransportProvider
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:386-411
# 17. `TransportProvider`

**Ý nghĩa bảng:** Master đơn vị/carrier/provider cung cấp dịch vụ vận chuyển.

**Soft delete:** Bảng này thuộc scope soft delete của V6. Record không bị xóa vật lý khi user thực hiện thao tác xóa.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `transport_provider_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `TransportProvider`. |
| `provider_code` | `varchar(50)` |  | Yes | Mã TransportProvider duy nhất. |
| `provider_name` | `varchar(200)` |  | Yes | Tên đơn vị vận chuyển/provider. |
| `status` | `provider_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `provider_status`: ACTIVE, INACTIVE, SUSPENDED. |
| `contact_name` | `varchar(150)` |  | No | Tên người liên hệ. |
| `phone` | `varchar(30)` |  | No | Số điện thoại liên hệ. |
| `email` | `varchar(255)` |  | No | Địa chỉ email dùng cho liên hệ/đăng nhập tùy ngữ cảnh của bảng. |
| `address` | `varchar(500)` |  | No | Địa chỉ chi tiết. |
| `country` | `varchar(100)` |  | No | Quốc gia. |
| `tax_code` | `varchar(100)` |  | No | Mã số thuế. |
| `supported_modes` | `varchar(100)` |  | No | Các phương thức vận chuyển provider hỗ trợ. |
| `note` | `text` |  | No | Ghi chú bổ sung. |
| `is_deleted` | `boolean` |  | Yes | Cờ soft delete. `false` = record đang hoạt động/tồn tại về mặt logic; `true` = đã bị xóa logic nhưng vẫn giữ trong database để bảo toàn lịch sử và các FK. |
| `deleted_at` | `timestamp` |  | No | Thời điểm record bị soft delete; NULL nếu record chưa bị xóa logic. |
| `deleted_by_account_id` | `uuid` | FK | No | Account thực hiện thao tác soft delete; NULL nếu record chưa bị xóa hoặc việc xóa không có actor được ghi nhận. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

