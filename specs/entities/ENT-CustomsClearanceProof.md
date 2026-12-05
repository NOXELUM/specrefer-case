---
id: ENT-CustomsClearanceProof
links:
  required_by:
    - ref: UC-36
      why: "Minh chứng và kết quả thông quan hải quan"
    - ref: UC-37
      why: "Minh chứng và kết quả thông quan hải quan"
---
# ENT-CustomsClearanceProof: CustomsClearanceProof
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:1085-1113
# 47. `CustomsClearanceProof`

**Ý nghĩa bảng:** CustomsClearanceProof: Bằng chứng và kết quả thông quan hải quan do Driver nộp và Transport Specialist xác minh. Đây là entity riêng cho UC-36/UC-37; kết quả thông quan, tạm giữ hoặc từ chối đều lưu tại đây và không ghi vào trạng thái CDos.

**Nhiều file:** Các file của proof được lưu ở bảng `ProofAttachment`, không lưu trực tiếp trong bảng này.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `customs_clearance_proof_id` | `uuid` | PK | No | Khóa chính định danh bằng chứng thông quan hải quan. |
| `compliance_dossier_id` | `uuid` | FK | Yes | Dossier của chuyến đi mà bằng chứng hải quan thuộc về. |
| `status` | `customs_clearance_proof_status` |  | Yes | Trạng thái: PENDING_VERIFICATION, CLEARED, HELD hoặc REJECTED. |
| `customs_lane` | `customs_lane` |  | No | Phân luồng hải quan: GREEN_LANE, ORANGE_LANE hoặc RED_LANE. |
| `submitted_by_employee_id` | `uuid` | FK | Yes | Driver nộp bằng chứng. |
| `verified_by_employee_id` | `uuid` | FK | No | Transport Specialist xác minh/chốt bằng chứng. |
| `location_id` | `uuid` | FK | No | Location của cửa khẩu/cảng hải quan. |
| `customs_port_name` | `varchar(200)` |  | Yes | Tên cửa khẩu/cảng hải quan. |
| `mrn_number` | `varchar(150)` |  | No | Mã MRN hoặc mã tham chiếu tờ khai hải quan. |
| `submitted_note` | `text` |  | No | Ghi chú nhanh do Driver gửi cùng proof, đặc biệt khi shipment bị giữ. |
| `ata_carnet_expiry_date` | `date` |  | No | Ngày hết hạn ATA Carnet cần đối chiếu trong quy trình thông quan. |
| `clearance_at` | `timestamp` |  | No | Thời điểm thông quan hoặc có kết quả kiểm tra. |
| `submitted_at` | `timestamp` |  | Yes | Thời điểm Driver gửi proof. |
| `verified_at` | `timestamp` |  | No | Thời điểm TS xác minh/chốt proof. |
| `verification_note` | `text` |  | No | Ghi chú của TS khi xác minh. |
| `rejection_reason` | `text` |  | No | Lý do proof bị từ chối. |
| `is_finalized` | `boolean` |  | Yes | Đã chốt bất biến hay chưa; mặc định false. |
| `finalized_at` | `timestamp` |  | No | Thời điểm proof được chốt bất biến. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

