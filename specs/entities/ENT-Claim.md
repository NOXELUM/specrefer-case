# ENT-Claim: Claim
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:761-786
# 32. `Claim`

**Ý nghĩa bảng:** Claim: Khiếu nại do Customer gửi liên quan đến một lần bàn giao. Hệ thống chỉ lưu khiếu nại và kết quả; việc trao đổi/thương lượng giữa Customer và Manager diễn ra ngoài hệ thống.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `claim_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Claim`. |
| `claim_code` | `varchar(50)` |  | Yes | Mã nghiệp vụ duy nhất của `Claim`. |
| `customer_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Customer.customer_id`. |
| `handover_record_id` | `uuid` | FK | Yes | Lần bàn giao mà Claim liên quan tới. |
| `claim_type` | `claim_type` |  | Yes | Loại khiếu nại. Enum `claim_type`: HORSE_INJURY, HORSE_HEALTH, LOSS, DAMAGE, DELAY, DOCUMENT_ISSUE, SERVICE_ISSUE, OTHER. |
| `status` | `claim_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `claim_status`: PENDING, APPROVED, REJECTED, RESOLVED, CANCELLED. |
| `title` | `varchar(200)` |  | Yes | Tiêu đề ngắn của bản ghi/nghiệp vụ. |
| `description` | `text` |  | Yes | Mô tả chi tiết. |
| `requested_compensation_amount` | `decimal(18,2)` |  | No | Mức bồi thường Customer yêu cầu. |
| `currency` | `varchar(3)` |  | No | Mã tiền tệ, thường theo chuẩn 3 ký tự như USD/VND. |
| `evidence_note` | `text` |  | No | Ghi chú về bằng chứng hỗ trợ Claim. |
| `customer_note` | `text` |  | No | Ghi chú do Customer cung cấp. |
| `submitted_at` | `timestamp` |  | Yes | Thời điểm nghiệp vụ được gửi/submitted. |
| `reviewed_at` | `timestamp` |  | No | Thời điểm review. |
| `resolved_at` | `timestamp` |  | No | Thời điểm nghiệp vụ được xử lý xong. |
| `cancelled_at` | `timestamp` |  | No | Thời điểm nghiệp vụ/bản ghi bị hủy. |
| `cancellation_reason` | `text` |  | No | Lý do hủy. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

