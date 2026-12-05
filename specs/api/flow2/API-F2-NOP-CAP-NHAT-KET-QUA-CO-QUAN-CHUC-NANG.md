---
id: API-F2-NOP-CAP-NHAT-KET-QUA-CO-QUAN-CHUC-NANG
links:
  required_by:
    - ref: UC-32
      why: "S1/S2 ghi nhận nộp cho cơ quan"
    - ref: UC-33
      why: "S3 cập nhật kết quả cơ quan"
---
# API-F2-NOP-CAP-NHAT-KET-QUA-CO-QUAN-CHUC-NANG: 11. Nộp & Cập nhật kết quả cơ quan chức năng — AuthoritySubmission (UC-32, UC-33)
Nguồn: archive/split-sources/api/flow2.md:1220-1338
Mã endpoint: S1, S2, S3
## 11. Nộp & Cập nhật kết quả cơ quan chức năng — AuthoritySubmission (UC-32, UC-33)

| #      | API                                                      | Method & Endpoint                                                    | Auth | Role |
| ------- | --------------------------------------------------------- | --------------------------------------------------------------------- | ---- | ---- |
| **S1** | [Ghi nhận nộp hồ sơ](#s1-ghi-nhận-nộp-hồ-sơ)             | `POST /compliance-dossiers/{dossierId}/authority-submissions`         | 🔒   | TS   |
| **S2** | [Danh sách lần nộp](#s2-danh-sách-lần-nộp)               | `GET /compliance-dossiers/{dossierId}/authority-submissions`         | 🔒   | CUS, TS, LM |
| **S3** | [Cập nhật kết quả xét duyệt](#s3-cập-nhật-kết-quả-xét-duyệt) | `PATCH /authority-submissions/{submissionId}/decision`                | 🔒   | TS   |

### S1. Ghi nhận nộp hồ sơ

Lần nộp đầu yêu cầu `ComplianceDossier.status = READY_FOR_SUBMISSION`; lần nộp bổ sung cho cơ quan khác cho phép khi CDos đang `SUBMITTED`/`PENDING`. `submissionNo` tự tăng theo unique index `(compliance_dossier_id, submission_no)`.

`POST /api/v1/compliance-dossiers/{dossierId}/authority-submissions` · `multipart/form-data`

| Field                  | Type   | Bắt buộc | Mô tả                                              |
| ------------------------ | ------ | -------- | ------------------------------------------------------ |
| `authorityName`        | string | Yes      | VD: `TRACES-NT`, `APHA IPAFFS`, `CDS`                |
| `submissionReference`  | string | Yes      | CHED-A / MRN, không được đang gắn với CDos khác (EXC-02); cùng một CDos được dùng lại          |
| `submissionMethod`     | string | No       |                                                          |
| `submittedAt`          | timestamp | Yes  |                                                          |
| `isRequired`           | boolean | Yes      | Có phải cơ quan bắt buộc để CDos được `APPROVED`; lưu vào `AuthoritySubmission.is_required` (mặc định `true`) |
| `proofFile`            | file   | Yes      | Biên nhận nộp; lưu thành `AuthoritySubmissionEvidenceFile` với `evidenceType = OTHER` |
| `decisionNote`         | string | No       |                                                          |

**Xử lý:** tạo `AuthoritySubmission` (`status = SUBMITTED`, `submitted_by_account_id` lấy từ access token) và `AuthoritySubmissionEvidenceFile` cho `proofFile`. Nếu CDos đang `READY_FOR_SUBMISSION` (lần nộp đầu, hoặc nộp lại sau `RETURNED`) → đặt `ComplianceDossier.status = SUBMITTED`; các lần nộp bổ sung cho cơ quan khác giữ `SUBMITTED`/`PENDING` hiện tại (R5).

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Authority submission recorded successfully",
  "value": { "authoritySubmissionId": 61, "submissionNo": 1, "status": "SUBMITTED", "dossierStatus": "SUBMITTED" }
}
```

| HTTP | errorCode                      | Message                                                                    |
| ---- | --------------------------------- | --------------------------------------------------------------------------------- |
| 409  | `DOSSIER_NOT_READY`             | Cannot submit ComplianceDossier. All mandatory DossierRequirements must be SATISFIED or WAIVED first, and the dossier must be READY_FOR_SUBMISSION (or SUBMITTED/PENDING for an additional authority) (EXC-01) |
| 413  | `FILE_TOO_LARGE` / 400 `INVALID_FILE_TYPE` | Như U1 cho `proofFile` |
| 409  | `DUPLICATE_SUBMISSION_REFERENCE` | This submission reference number is already linked to another ComplianceDossier (EXC-02). Cùng một CDos được dùng lại mã này cho các lần nộp sau; BE kiểm tra ở tầng ứng dụng vì DB không có unique index — G33 |

### S2. Danh sách lần nộp

`GET /api/v1/compliance-dossiers/{dossierId}/authority-submissions` — trả mảng, mới nhất trước (không phân trang).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Authority submissions retrieved successfully",
  "value": {
    "items": [
      {
        "authoritySubmissionId": 61,
        "submissionNo": 1,
        "authorityName": "TRACES-NT",
        "submissionReference": "CHEDA.GB.2026.0012345",
        "submissionMethod": "ONLINE_PORTAL",
        "status": "APPROVED",
        "isRequired": true,
        "submittedAt": "2026-09-27T02:00:00Z",
        "responseReceivedAt": "2026-09-28T02:00:00Z",
        "permitNumber": "PMT-2026-001",
        "permitIssuedDate": "2026-09-28",
        "permitExpiryDate": "2026-12-28",
        "revisionDueDate": null,
        "decisionNote": null,
        "rejectionReason": null,
        "submittedBy": { "accountId": 402, "fullName": "<MEMBER_2>" },
        "evidenceFiles": [
          { "evidenceType": "OTHER", "fileName": "receipt.pdf", "fileUrl": "https://.../receipt.pdf", "mimeType": "application/pdf", "fileSizeBytes": 120345, "note": null },
          { "evidenceType": "ACCEPTANCE", "fileName": "approval.pdf", "fileUrl": "https://.../approval.pdf", "mimeType": "application/pdf", "fileSizeBytes": 220345, "note": null }
        ]
      }
    ]
  }
}
```

### S3. Cập nhật kết quả xét duyệt

`PATCH /api/v1/authority-submissions/{submissionId}/decision` · `multipart/form-data`

| Field                    | Type   | Bắt buộc | Mô tả                                                             |
| -------------------------- | ------ | -------- | --------------------------------------------------------------------- |
| `decision`               | string | Yes      | `APPROVED` \| `REJECTED` \| `RETURNED`; không nhận `ADDITIONAL_INFO_REQUIRED` |
| `permitNumber`           | string | Yes nếu `APPROVED` | Lưu `permit_number`                                       |
| `permitIssuedDate`       | date   | No       |                                                                         |
| `permitExpiryDate`       | date   | No       |                                                                         |
| `decisionFile`           | file   | Yes      | Lưu thành `AuthoritySubmissionEvidenceFile` với `evidenceType` tương ứng (AC-003) |
| `decisionNote`           | string | No       |                                                                         |
| `rejectionReason`        | string | Yes nếu `REJECTED` |                                                             |
| `revisionDueDate`        | date   | Yes nếu `RETURNED` |                                             |

**Mapping (R5):**

- `APPROVED` → submission hiện tại `APPROVED`; chỉ đặt CDos `APPROVED` khi **tất cả** submission `isRequired = true` đều `APPROVED` (khi `MAIN` đạt `APPROVED`, nếu `RoutePlan PRIMARY` đã `CONFIRMED` và đủ nhân sự Đợt 2 thì mở khóa chuyển `Transport = READY` / `PICKUP` ở UC-72), nếu chưa đủ các cơ quan bắt buộc thì CDos `PENDING` (trả `200` với `dossierStatus = "PENDING"`, không phải lỗi).
- File `decisionFile` lưu ở `AuthoritySubmissionEvidenceFile` (`uploaded_by_employee_id` = TS hiện tại) với `evidenceType`: `APPROVED` → `ACCEPTANCE`, `REJECTED` → `REJECTION`, `RETURNED` → `ADDITIONAL_INFORMATION`.
- `REJECTED` (**TS chọn** khi từ chối hẳn) → submission hiện tại `REJECTED`; nếu là submission bắt buộc thì **đóng vĩnh viễn CDos** (`CLOSED`, ghi `rejectedAt`, `rejectionReason`, `closedAt`; R5/R25 — không giữ trạng thái `REJECTED` trên CDos), `value.dossierStatus = "CLOSED"`. Nếu là submission không bắt buộc thì CDos giữ nguyên trạng thái.
- `RETURNED` (**TS chọn** khi cho sửa và nộp lại; không giới hạn số lần) → submission hiện tại `RETURNED`, CDos về `IN_PREPARATION` để sửa/bổ sung hồ sơ rồi nộp lại (R25).

**`200 OK`**

```json
{ "isSuccess": true, "code": 200, "message": "Authority decision recorded successfully for ComplianceDossier", "value": { "authoritySubmissionId": 61, "submissionStatus": "APPROVED", "dossierStatus": "APPROVED" } }
```

`dossierStatus` là `APPROVED` \| `PENDING` \| `CLOSED` \| `IN_PREPARATION` tùy `decision` và các submission bắt buộc còn lại. Server đặt `response_received_at = now`.

| HTTP | errorCode                    | Message                                                    |
| ---- | ------------------------------ | ----------------------------------------------------------------- |
| 400  | `DECISION_FILE_REQUIRED`     | Please upload the official authority decision document (AC-003) |
| 400  | `PERMIT_NUMBER_REQUIRED` / `REJECTION_REASON_REQUIRED` / `REVISION_DUE_DATE_REQUIRED` | Field bắt buộc theo `decision` bị thiếu |
| 409  | `SUBMISSION_ALREADY_DECIDED` | This AuthoritySubmission already has a decision and is read-only (R19) |

---

