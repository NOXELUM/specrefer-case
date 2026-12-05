---
id: ENT-RefreshToken
links:
  required_by:
    - ref: UC-01
      why: "Thu hồi token khi liên kết Google chưa xác thực"
    - ref: UC-02
      why: "Lưu và thu hồi phiên đăng nhập"
    - ref: UC-03
      why: "Lưu và thu hồi phiên đăng nhập"
    - ref: UC-06
      why: "Lưu và thu hồi phiên đăng nhập"
    - ref: UC-07
      why: "Lưu và thu hồi phiên đăng nhập"
---
# ENT-RefreshToken: RefreshToken
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:49-65
# 2. `RefreshToken`

**Ý nghĩa bảng:** RefreshToken: Token dùng để cấp lại Access Token cho một Account. Một Account có thể có nhiều RefreshToken cho nhiều thiết bị/phiên đăng nhập. Database chỉ lưu token_hash, không lưu raw token.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `refresh_token_id` | `uuid` | PK | No | Khóa chính của refresh token/session record. |
| `account_id` | `uuid` | FK | Yes | Account sở hữu refresh token này. |
| `token_hash` | `varchar(255)` |  | Yes | Giá trị refresh token đã được băm; không lưu raw token. |
| `expires_at` | `timestamp` |  | Yes | Thời điểm token/notification hết hạn tùy bảng. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `revoked_at` | `timestamp` |  | No | Thời điểm refresh token bị thu hồi. |
| `replaced_by_token_id` | `uuid` | FK | No | RefreshToken mới thay thế token hiện tại khi sử dụng token rotation; NULL nếu chưa bị thay thế. |
| `created_by_ip` | `varchar(64)` |  | No | Địa chỉ IP tại thời điểm refresh token được tạo. |
| `revoked_by_ip` | `varchar(64)` |  | No | Địa chỉ IP tại thời điểm refresh token bị thu hồi. |
| `device_info` | `varchar(500)` |  | No | Thông tin thiết bị/browser gắn với refresh token. |

