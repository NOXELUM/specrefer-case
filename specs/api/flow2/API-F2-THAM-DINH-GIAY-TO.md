---
id: API-F2-THAM-DINH-GIAY-TO
links:
  required_by:
    - ref: UC-29
      why: "V1/V4 thẩm định và chốt hồ sơ"
    - ref: UC-30
      why: "V2 từ chối và yêu cầu sửa chứng từ"
---
# API-F2-THAM-DINH-GIAY-TO: 9. Thẩm định giấy tờ — DocumentReview & DocumentRequest (UC-29, UC-30)
Nguồn: archive/split-sources/api/flow2.md:1075-1184
Mã endpoint: V1, V2, V4
## 9. Thẩm định giấy tờ — DocumentReview & DocumentRequest (UC-29, UC-30)

> **Cập nhật Backend:** Backend phân tách rõ ràng thành các action riêng biệt trong `ComplianceDossiersController.Reviews.cs` (`V1` Approve, `V2` Reject, và `V4` Ready for submission qua `POST`). Bản ghi `DocumentReview` và chứng từ đã duyệt Đạt là **bất biến (`Immutable`)**, không cung cấp API thu hồi (`Revoke`).

| #      | API                                                        | Method & Endpoint                                        | Auth | Role |
| ------- | --------------------------------------------------------------- | -------------------------------------------------------------- | ---- | ---- |
| **V1** | [Duyệt Đạt (Approve)](#v1-duyệt-đạt-approve)                 | `POST /compliance-dossiers/{dossierId}/requirements/{requirementId}/versions/{versionId}/approve` | 🔒   | TS   |
| **V2** | [Từ chối (Reject) + Tạo DocumentRequest](#v2-từ-chối)        | `POST /compliance-dossiers/{dossierId}/requirements/{requirementId}/versions/{versionId}/reject`  | 🔒   | TS   |
| **V4** | [Chuyển CDos sang READY_FOR_SUBMISSION](#v4-chuyển-cdos)    | `POST /compliance-dossiers/{dossierId}/ready-for-submission`   | 🔒   | TS   |

### V1. Duyệt Đạt (Approve)

`POST /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/versions/{versionId}/approve`

```json
{ "result": "APPROVED", "reviewComment": "Signature and stamp verified against OV register" }
```

**Xử lý:** tạo `DocumentReview` (`reviewed_by_account_id` = TS hiện tại) → `ComplianceDocument.status = APPROVED` (R7) → DR tương ứng chuyển `SATISFIED`, `satisfiedAt = now` (R6).

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "DocumentReview recorded: APPROVED. DossierRequirement status updated to SATISFIED.",
  "value": { "documentReviewId": 900, "dossierRequirementStatus": "SATISFIED" }
}
```

> Do U1/U3/U4 đã chặn cứng metadata hết hạn theo R21, V1 không có cơ chế xác nhận ngoại lệ. Nếu dữ liệu cũ vi phạm, trả `409 DOCUMENT_EXPIRY_INVALID` và yêu cầu sửa metadata/tải lại trước khi duyệt.

| HTTP | errorCode | Message |
| ---- | --------- | ------- |
| 409  | `DOCUMENT_EXPIRY_INVALID` | Document expiry date is no longer valid; ask the customer to update it before approval |
| 409  | `VERSION_NOT_LATEST` | Only the latest DocumentVersion can be reviewed |
| 409  | `VERSION_ALREADY_REVIEWED` | This DocumentVersion has already been reviewed |
| 409  | `DOSSIER_LOCKED` | Cannot review documents after dossier submission to official authorities |

### V2. Từ chối + Tạo DocumentRequest

```json
{
  "result": "REJECTED",
  "reviewComment": "Stamp is unclear on page 2",
  "documentRequest": {
    "requestType": "REUPLOAD",
    "message": "File scan bị mờ mộc đỏ phòng lab. Vui lòng chụp lại khổ đứng rõ nét.",
    "dueDate": "2026-10-05"
  }
}
```

| Field                              | Type   | Bắt buộc | Mô tả                                                                      |
| ------------------------------------ | ------ | -------- | ------------------------------------------------------------------------------ |
| `result`                           | string | Yes      | `REJECTED` hoặc `REVISION_REQUIRED`                                          |
| `documentRequest.requestType`      | string | Yes      | `MISSING_DOCUMENT` \| `REVISION` \| `REUPLOAD` \| `ADDITIONAL_INFORMATION` |
| `documentRequest.message`          | string | Yes      | Tối thiểu 15 ký tự (EXC-01)                                                 |
| `documentRequest.dueDate`          | date   | No       |                                                                                |

**Xử lý:** tạo `DocumentReview` (`result`) + tạo `DocumentRequest` (`requested_by_account_id` = TS hiện tại, `requestCode` tự sinh — R20) → `ComplianceDocument.status = REJECTED` → DR chuyển `REJECTED` → CDos chuyển về `IN_PREPARATION` nếu đang khác (R5). UC-30 còn wording "IN_PREPARATION (hoặc REJECTED)"; contract chọn luôn `IN_PREPARATION`.

Endpoint phân cấp: `POST /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/versions/{versionId}/reject`.

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "DocumentReview recorded: REJECTED. DocumentRequest created and customer notified.",
  "value": {
    "documentReviewId": 901,
    "documentRequestId": 15,
    "requestCode": "DREQ-20260926-0003",
    "dossierRequirementStatus": "REJECTED",
    "dossierStatus": "IN_PREPARATION"
  }
}
```

| HTTP | errorCode                    | Message                                                                                          |
| ---- | ------------------------------ | ------------------------------------------------------------------------------------------------------ |
| 400  | `REQUEST_MESSAGE_TOO_SHORT`   | Please provide detailed instructions in the DocumentRequest (minimum 15 characters)                    |
| 409  | `DOSSIER_LOCKED`              | Cannot create DocumentRequests after dossier submission to official authorities (EXC-02)                |
| 400  | `DOCUMENT_REQUEST_REQUIRED`   | `documentRequest` is required when result is REJECTED or REVISION_REQUIRED                             |
| 409  | `VERSION_NOT_LATEST` / `VERSION_ALREADY_REVIEWED` | Như V1                                                                  |

### V4. Chuyển CDos sang READY_FOR_SUBMISSION

TS chủ động bấm sau khi review xong DR mandatory cuối cùng (UC-29 bước 9 — hệ thống **không** tự động chuyển).

`POST /api/v1/compliance-dossiers/{dossierId}/ready-for-submission`

**`200 OK`** (server tự kiểm tra R4 = 100% trước khi chuyển; trả `DossierReadinessResponse` hoặc `null`)

```json
{ "isSuccess": true, "code": 200, "message": "ComplianceDossier is now READY_FOR_SUBMISSION", "value": null }
```

| HTTP | errorCode                | Message                                                                |
| ---- | -------------------------- | --------------------------------------------------------------------------- |
| 409  | `MANDATORY_DR_NOT_DONE`  | All mandatory DossierRequirements must be SATISFIED or WAIVED first        |
| 409  | `INVALID_DOSSIER_STATUS` | Only a dossier in IN_PREPARATION can be moved to READY_FOR_SUBMISSION      |

Request không có body. Thành công đặt `ready_for_submission_at = now` và ghi audit `DOSSIER_STATUS_CHANGED`.

---

