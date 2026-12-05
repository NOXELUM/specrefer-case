---
id: ENT-DocumentRequest
links:
  required_by:
    - ref: UC-27
      why: "Yêu cầu sửa hoặc nộp lại chứng từ"
    - ref: UC-28
      why: "Yêu cầu sửa hoặc nộp lại chứng từ"
    - ref: UC-30
      why: "Yêu cầu sửa hoặc nộp lại chứng từ"
    - ref: UC-39
      why: "Yêu cầu sửa hoặc nộp lại chứng từ"
---
# ENT-DocumentRequest: DocumentRequest
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:989-1011
# 43. `DocumentRequest`

**Ý nghĩa bảng:** DocumentRequest: Yêu cầu gửi tới Customer để cung cấp, sửa, upload lại hoặc bổ sung thông tin cho một DossierRequirement.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `document_request_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `DocumentRequest`. |
| `document_review_id` | `uuid` | FK, UQ | No | DocumentReview tạo ra yêu cầu này; một review chỉ gắn tối đa một DocumentRequest. |
| `dossier_requirement_id` | `uuid` | FK | Yes | DossierRequirement cần Customer bổ sung/sửa giấy tờ. |
| `error_category` | `varchar(40)` |  | No | Nhóm lỗi của giấy tờ bị từ chối hoặc cần chỉnh sửa. |
| `request_code` | `varchar(50)` |  | Yes | Mã yêu cầu bổ sung/sửa giấy tờ. |
| `request_type` | `document_request_type` |  | Yes | Loại yêu cầu gửi Customer. Enum `document_request_type`: MISSING_DOCUMENT, REVISION, REUPLOAD, ADDITIONAL_INFORMATION. |
| `status` | `document_request_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `document_request_status`: OPEN, FULFILLED, CANCELLED. |
| `message` | `text` |  | Yes | Nội dung thông báo/yêu cầu gửi tới người nhận. |
| `requested_at` | `timestamp` |  | Yes | Thời điểm yêu cầu được tạo/gửi. |
| `due_date` | `date` |  | No | Ngày đến hạn thanh toán hoặc hoàn thành yêu cầu, tùy bảng. |
| `fulfilled_at` | `timestamp` |  | No | Thời điểm DocumentRequest được đáp ứng. |
| `cancelled_at` | `timestamp` |  | No | Thời điểm nghiệp vụ/bản ghi bị hủy. |
| `cancellation_reason` | `text` |  | No | Lý do hủy. |
| `requested_by_account_id` | `uuid` | FK | Yes | Account tạo DocumentRequest; theo contract là Transport Specialist. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

