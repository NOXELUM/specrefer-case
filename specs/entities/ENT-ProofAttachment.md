# ENT-ProofAttachment: ProofAttachment
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1114-1131
# 48. `ProofAttachment`

**Ý nghĩa bảng:** ProofAttachment: File vật lý thuộc một `QuarantineProof` hoặc `CustomsClearanceProof`. Một proof có thể có nhiều file.

**Ràng buộc:** Mỗi record phải tham chiếu đúng một trong hai FK `quarantine_proof_id` hoặc `customs_clearance_proof_id`; không được đồng thời có cả hai hoặc cùng để NULL. `sort_order` là duy nhất trong phạm vi từng proof.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `proof_attachment_id` | `uuid` | PK | No | Khóa chính định danh file proof. |
| `quarantine_proof_id` | `uuid` | FK | No | Proof kiểm dịch mà file thuộc về; chỉ được có giá trị khi `customs_clearance_proof_id` là NULL. |
| `customs_clearance_proof_id` | `uuid` | FK | No | Proof hải quan mà file thuộc về; chỉ được có giá trị khi `quarantine_proof_id` là NULL. |
| `file_name` | `varchar(255)` |  | Yes | Tên file vật lý. |
| `file_url` | `varchar(1000)` |  | Yes | URL/vị trí lưu file. |
| `mime_type` | `varchar(100)` |  | No | MIME type của file. |
| `file_size_bytes` | `bigint` |  | No | Kích thước file tính bằng byte. |
| `sort_order` | `int` |  | Yes | Thứ tự hiển thị/xử lý file trong cùng một proof. |
| `created_at` | `timestamp` |  | Yes | Thời điểm file được ghi nhận. |

