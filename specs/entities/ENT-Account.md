---
id: ENT-Account
links:
  required_by:
    - ref: UC-01
      why: "Trạng thái, email và quyền tài khoản"
    - ref: UC-02
      why: "Trạng thái, email và quyền tài khoản"
    - ref: UC-03
      why: "Trạng thái, email và quyền tài khoản"
    - ref: UC-04
      why: "Trạng thái, email và quyền tài khoản"
    - ref: UC-05
      why: "Trạng thái, email và quyền tài khoản"
    - ref: UC-06
      why: "Trạng thái, email và quyền tài khoản"
---
# ENT-Account: Account
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:27-48
# 1. `Account`

**Ý nghĩa bảng:** Tài khoản đăng nhập dùng chung cho Customer hoặc Employee.

**Soft delete:** Bảng này thuộc scope soft delete của V6. Record không bị xóa vật lý khi user thực hiện thao tác xóa.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `account_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Account`. |
| `email` | `varchar(255)` |  | Yes | Địa chỉ email dùng cho liên hệ/đăng nhập tùy ngữ cảnh của bảng. |
| `password_hash` | `varchar(255)` |  | Yes | Mật khẩu đã băm; không lưu mật khẩu thô. |
| `account_type` | `account_type` |  | Yes | Loại tài khoản: Customer hoặc Employee. Enum `account_type`: CUSTOMER, EMPLOYEE. |
| `status` | `account_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `account_status`: ACTIVE, INACTIVE, SUSPENDED. |
| `last_login_at` | `timestamp` |  | No | Thời điểm đăng nhập gần nhất. |
| `email_verified_at` | `timestamp` |  | No | Thời điểm email được xác thực; NULL nếu chưa xác thực. |
| `avatar_url` | `varchar(500)` |  | No | URL ảnh đại diện của tài khoản. |
| `is_deleted` | `boolean` |  | Yes | Cờ soft delete. `false` = record đang hoạt động/tồn tại về mặt logic; `true` = đã bị xóa logic nhưng vẫn giữ trong database để bảo toàn lịch sử và các FK. |
| `deleted_at` | `timestamp` |  | No | Thời điểm record bị soft delete; NULL nếu record chưa bị xóa logic. |
| `deleted_by_account_id` | `uuid` | FK | No | Account thực hiện thao tác soft delete; NULL nếu record chưa bị xóa hoặc việc xóa không có actor được ghi nhận. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

