---
id: ENT-QuarantineProof
links:
  required_by:
    - ref: UC-34
      why: "Minh chứng và kết quả kiểm dịch BCP"
    - ref: UC-35
      why: "Minh chứng và kết quả kiểm dịch BCP"
    - ref: UC-36
      why: "Minh chứng và kết quả kiểm dịch BCP"
---
# ENT-QuarantineProof: QuarantineProof
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1055-1084
# 46. `QuarantineProof`

**Ý nghĩa bảng:** QuarantineProof: Bằng chứng và kết quả kiểm dịch tại trạm BCP do Driver hoặc Escort nộp và Transport Specialist xác minh. Đây là entity riêng cho UC-34/UC-35; mọi kết quả đạt, tạm giữ, thất bại hoặc từ chối đều lưu tại đây và không ghi vào trạng thái CDos.

**Nhiều file:** Các file của proof được lưu ở bảng `ProofAttachment`, không lưu trực tiếp trong bảng này.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `quarantine_proof_id` | `uuid` | PK | No | Khóa chính định danh bằng chứng kiểm dịch. |
| `compliance_dossier_id` | `uuid` | FK | Yes | Dossier của chuyến đi mà bằng chứng kiểm dịch thuộc về. |
| `status` | `quarantine_proof_status` |  | Yes | Trạng thái: PENDING_VERIFICATION, PASSED, PASSED_WITH_CONDITIONS, HOLDBACK, FAILED hoặc REJECTED. |
| `submitted_by_employee_id` | `uuid` | FK | Yes | Driver/Escort nộp bằng chứng. Business logic phải kiểm tra role phù hợp. |
| `verified_by_employee_id` | `uuid` | FK | No | Transport Specialist xác minh/chốt bằng chứng. |
| `location_id` | `uuid` | FK | No | Location của trạm BCP hoặc nơi kiểm dịch. |
| `bcp_name` | `varchar(200)` |  | Yes | Tên trạm kiểm soát biên giới BCP. |
| `official_veterinarian_name` | `varchar(200)` |  | No | Tên bác sĩ thú y chính thức tại BCP. |
| `bcp_receipt_number` | `varchar(150)` |  | No | Số biên nhận/tờ khai kiểm dịch BCP. |
| `submitted_note` | `text` |  | No | Ghi chú nhanh do Driver/Escort gửi cùng proof, đặc biệt khi BCP holdback. |
| `microchip_checklist` | `jsonb` |  | No | Checklist đối chiếu microchip theo từng Horse trong dossier. |
| `inspection_at` | `timestamp` |  | No | Thời điểm kiểm tra thực tế tại BCP. |
| `submitted_at` | `timestamp` |  | Yes | Thời điểm Driver/Escort gửi proof. |
| `verified_at` | `timestamp` |  | No | Thời điểm TS xác minh/chốt proof. |
| `conditions` | `text` |  | No | Điều kiện di chuyển kèm theo nếu kết quả PASSED_WITH_CONDITIONS. |
| `verification_note` | `text` |  | No | Ghi chú của TS khi xác minh. |
| `rejection_reason` | `text` |  | No | Lý do proof bị từ chối. |
| `is_finalized` | `boolean` |  | Yes | Đã chốt bất biến hay chưa; mặc định false. |
| `finalized_at` | `timestamp` |  | No | Thời điểm proof được chốt bất biến. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

