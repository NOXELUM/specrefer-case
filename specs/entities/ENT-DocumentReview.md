---
id: ENT-DocumentReview
links:
  required_by:
    - ref: UC-28
      why: "Kết quả thẩm định phiên bản chứng từ"
    - ref: UC-29
      why: "Kết quả thẩm định phiên bản chứng từ"
    - ref: UC-30
      why: "Kết quả thẩm định phiên bản chứng từ"
    - ref: UC-39
      why: "Kết quả thẩm định phiên bản chứng từ"
---
# ENT-DocumentReview: DocumentReview
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:975-988
# 42. `DocumentReview`

**Ý nghĩa bảng:** DocumentReview: Kết quả kiểm tra của một DocumentVersion cụ thể, ví dụ APPROVED, REJECTED hoặc REVISION_REQUIRED.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `document_review_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `DocumentReview`. |
| `document_version_id` | `uuid` | FK | Yes | DocumentVersion được kiểm tra. |
| `result` | `document_review_result` |  | Yes | Kết quả review của DocumentVersion. Enum `document_review_result`: APPROVED, REJECTED, REVISION_REQUIRED, REVOKED. |
| `review_comment` | `text` |  | No | Nhận xét của lần review. |
| `reviewed_by_account_id` | `uuid` | FK | Yes | Account thực hiện review; theo contract là Transport Specialist. |
| `reviewed_at` | `timestamp` |  | Yes | Thời điểm review. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |

