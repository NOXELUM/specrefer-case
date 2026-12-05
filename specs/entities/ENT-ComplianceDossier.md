---
id: ENT-ComplianceDossier
links:
  required_by:
    - ref: UC-24
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: UC-25
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: UC-26
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: UC-27
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: UC-29
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: UC-31
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: UC-32
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: UC-33
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: UC-34
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: UC-36
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: UC-38
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: UC-39
      why: "Trạng thái và loại hồ sơ pháp lý"
---
# ENT-ComplianceDossier: ComplianceDossier
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:869-894
# 37. `ComplianceDossier`

**Cập nhật BE:** bổ sung `dossier_template_id uuid` nullable, liên kết tới `DossierTemplate`; **V9:** thêm `dossier_type`; `transport_id` không còn unique riêng mà unique theo cặp `(transport_id, dossier_type)`, nên một `Transport` có tối đa một hồ sơ `MAIN` và một hồ sơ `EXTRA`.

**Ý nghĩa bảng:** ComplianceDossier: Bộ hồ sơ pháp lý do Transport Specialist lập và chịu trách nhiệm hoàn thiện trước khi Transport xuất phát.

**Context:** đây là **bộ hồ sơ chuẩn bị trước chuyến của một Transport**, không phải template và không phải trạng thái tổng của toàn chuyến. Kết quả phát sinh tại cửa khẩu nằm ở `QuarantineProof` và `CustomsClearanceProof`.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `compliance_dossier_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `ComplianceDossier`. |
| `dossier_code` | `varchar(50)` |  | Yes | Mã bộ hồ sơ pháp lý thực tế. |
| `transport_id` | `uuid` | FK | Yes | Transport sở hữu bộ hồ sơ pháp lý thực tế này; quan hệ 1-N (tối đa một hồ sơ cho mỗi `dossier_type`). |
| `dossier_type` | `dossier_type` |  | Yes | Loại hồ sơ (V9). Enum `dossier_type`: MAIN, EXTRA. `MAIN` là hồ sơ của chuyến; `EXTRA` là hồ sơ bổ sung mở khi LM duyệt RoutePlan RETURN (BR-048). Mặc định MAIN. |
| `dossier_template_id` | `uuid` | FK | No | Template dùng làm cơ sở sinh các yêu cầu pháp lý cho dossier; có thể NULL. |
| `status` | `compliance_dossier_status` |  | Yes | Trạng thái vòng đời bộ hồ sơ trước chuyến/AuthoritySubmission. Enum: DRAFT, IN_PREPARATION, READY_FOR_SUBMISSION, SUBMITTED, PENDING, APPROVED, REJECTED, CLOSED. Không cập nhật field này từ kết quả BCP/Hải quan. |
| `opened_at` | `timestamp` |  | Yes | Thời điểm bộ hồ sơ thực tế được mở/tạo để xử lý. |
| `ready_for_submission_at` | `timestamp` |  | No | Thời điểm dossier đạt trạng thái sẵn sàng gửi cơ quan. |
| `approved_at` | `timestamp` |  | No | Thời điểm được phê duyệt. |
| `rejected_at` | `timestamp` |  | No | Thời điểm bị từ chối. |
| `closed_at` | `timestamp` |  | No | Thời điểm dossier được đóng. |
| `rejection_reason` | `text` |  | No | Lý do bị từ chối. |
| `note` | `text` |  | No | Ghi chú bổ sung. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

