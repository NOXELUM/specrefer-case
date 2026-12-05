---
id: ENT-Customer
links:
  required_by:
    - ref: UC-01
      why: "Thông tin chủ tài khoản Customer"
    - ref: UC-05
      why: "Thông tin chủ tài khoản Customer"
---
# ENT-Customer: Customer
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:66-89
# 3. `Customer`

**Cập nhật BE:** bổ sung `customer_code varchar(20) NOT NULL UNIQUE`, format sinh mã `CUS-YYYYMMDD-XXXX`.

**Ý nghĩa bảng:** Hồ sơ nghiệp vụ của khách hàng.

**Soft delete:** Bảng này thuộc scope soft delete của V6. Record không bị xóa vật lý khi user thực hiện thao tác xóa.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `customer_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Customer`. |
| `account_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Account.account_id`. |
| `full_name` | `varchar(150)` |  | Yes | Họ và tên đầy đủ. |
| `phone` | `varchar(30)` |  | No | Số điện thoại liên hệ. |
| `date_of_birth` | `date` |  | No | Ngày sinh. |
| `address` | `varchar(500)` |  | No | Địa chỉ chi tiết. |
| `country` | `varchar(100)` |  | No | Quốc gia. |
| `identity_number` | `varchar(100)` |  | No | Số giấy tờ định danh của khách hàng. |
| `is_deleted` | `boolean` |  | Yes | Cờ soft delete. `false` = record đang hoạt động/tồn tại về mặt logic; `true` = đã bị xóa logic nhưng vẫn giữ trong database để bảo toàn lịch sử và các FK. |
| `deleted_at` | `timestamp` |  | No | Thời điểm record bị soft delete; NULL nếu record chưa bị xóa logic. |
| `deleted_by_account_id` | `uuid` | FK | No | Account thực hiện thao tác soft delete; NULL nếu record chưa bị xóa hoặc việc xóa không có actor được ghi nhận. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

