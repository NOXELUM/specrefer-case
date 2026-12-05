---
id: ENT-Employee
links:
  required_by:
    - ref: UC-05
      why: "Vai trò và hồ sơ nhân viên"
    - ref: UC-06
      why: "Vai trò và hồ sơ nhân viên"
---
# ENT-Employee: Employee
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:90-113
# 4. `Employee`

**Cập nhật BE:** bổ sung `date_of_birth date`, `address varchar(500)` và `country varchar(100)`.

**Ý nghĩa bảng:** Hồ sơ nghiệp vụ của nhân viên và vai trò trong hệ thống.

**Soft delete:** Bảng này thuộc scope soft delete của V6. Record không bị xóa vật lý khi user thực hiện thao tác xóa.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `employee_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Employee`. |
| `account_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Account.account_id`. |
| `employee_code` | `varchar(50)` |  | Yes | Mã nhân viên duy nhất. |
| `full_name` | `varchar(150)` |  | Yes | Họ và tên đầy đủ. |
| `phone` | `varchar(30)` |  | No | Số điện thoại liên hệ. |
| `date_of_birth` | `date` |  | No | Ngày sinh. |
| `role` | `employee_role` |  | Yes | Vai trò nghiệp vụ của Employee. Enum `employee_role`: LOGISTICS_MANAGER, TRANSPORT_SPECIALIST, FLEET_ROUTE_COORDINATOR, DRIVER, ESCORT. |
| `is_active` | `boolean` |  | Yes | Cho biết bản ghi nhân viên còn đang hoạt động hay không. |
| `is_deleted` | `boolean` |  | Yes | Cờ soft delete. `false` = record đang hoạt động/tồn tại về mặt logic; `true` = đã bị xóa logic nhưng vẫn giữ trong database để bảo toàn lịch sử và các FK. |
| `deleted_at` | `timestamp` |  | No | Thời điểm record bị soft delete; NULL nếu record chưa bị xóa logic. |
| `deleted_by_account_id` | `uuid` | FK | No | Account thực hiện thao tác soft delete; NULL nếu record chưa bị xóa hoặc việc xóa không có actor được ghi nhận. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

