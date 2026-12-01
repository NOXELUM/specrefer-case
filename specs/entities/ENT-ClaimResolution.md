# ENT-ClaimResolution: ClaimResolution
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:787-804
# 33. `ClaimResolution`

**Ý nghĩa bảng:** ClaimResolution: Kết quả xử lý/thỏa thuận cuối cùng của một Claim, ví dụ mức bồi thường thực tế sau khi hai bên trao đổi trực tiếp.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `claim_resolution_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `ClaimResolution`. |
| `claim_id` | `uuid` | FK | Yes | Claim được giải quyết; mỗi Claim có tối đa một ClaimResolution theo model hiện tại. |
| `resolution_type` | `claim_resolution_type` |  | Yes | Hình thức giải quyết Claim. Enum `claim_resolution_type`: COMPENSATION, PARTIAL_COMPENSATION, REFUND, SERVICE_RECOVERY, NO_COMPENSATION, OTHER. |
| `resolution_summary` | `text` |  | Yes | Tóm tắt cách sự cố/claim được giải quyết. |
| `approved_compensation_amount` | `decimal(18,2)` |  | No | Mức bồi thường cuối cùng được chấp thuận/thỏa thuận. |
| `currency` | `varchar(3)` |  | No | Mã tiền tệ, thường theo chuẩn 3 ký tự như USD/VND. |
| `corrective_action` | `text` |  | No | Biện pháp khắc phục được thống nhất. |
| `internal_note` | `text` |  | No | Ghi chú nội bộ. |
| `resolved_at` | `timestamp` |  | Yes | Thời điểm nghiệp vụ được xử lý xong. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

