---
id: API-F2-NOP-CAP-NHAT-COMPLIANCEDOCUMENT
links:
  required_by:
    - ref: UC-27
      why: "U1/U2/U2b nộp chứng từ và xem trước"
    - ref: UC-28
      why: "U3/U4 thay thế tệp và sửa metadata"
---
# API-F2-NOP-CAP-NHAT-COMPLIANCEDOCUMENT: 8. Nộp & Cập nhật ComplianceDocument (UC-27, UC-28)
Nguồn: archive/split-sources/api/flow2.md:908-1074
Mã endpoint: U1, U2, U2b, U3, U4
## 8. Nộp & Cập nhật ComplianceDocument (UC-27, UC-28)

> **Cập nhật Kiến trúc RESTful Phân cấp (Implementation-Led):** Mã nguồn Backend (`ComplianceDossiersController.Documents.cs`) và Frontend (`features/dossier/services.ts`) đã chuẩn hóa toàn bộ các thao tác tài liệu lồng trực tiếp theo bộ hồ sơ và yêu cầu cụ thể: `/api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/...`.

| #      | API                                                              | Method & Endpoint                                                              | Auth | Role |
| ------- | ------------------------------------------------------------------- | ----------------------------------------------------------------------------------- | ---- | ---- |
| **U1** | [Nộp giấy tờ lần đầu (v1)](#u1-nộp-giấy-tờ-lần-đầu-v1)          | `POST /compliance-dossiers/{dossierId}/requirements/{requirementId}/document`     | 🔒   | CUS  |
| **U2** | [Lịch sử versions & link preview](#u2-lịch-sử-versions--preview)    | `GET /compliance-dossiers/{dossierId}/requirements/{requirementId}/document/versions` | 🔒   | CUS, TS, LM |
| **U2b**| [Xem trước file có chữ ký (Presigned Preview)](#u2b-presigned-preview)| `GET /compliance-dossiers/{dossierId}/requirements/{requirementId}/versions/{versionId}/preview` | 🔒   | CUS, TS, LM |
| **U3** | [Nộp version mới sau khi bị từ chối](#u3-nộp-version-mới)        | `POST /compliance-dossiers/{dossierId}/requirements/{requirementId}/document/versions` | 🔒   | CUS  |
| **U4** | [Sửa metadata tại chỗ (Edit-in-place)](#u4-sửa-metadata-tại-chỗ)  | `PATCH /compliance-dossiers/{dossierId}/requirements/{requirementId}/document/metadata` | 🔒   | CUS  |

> TS không được upload/sửa giấy tờ thay Customer. U1/U3/U4 chỉ nhận Customer sở hữu Booking (R12); TS/LM gọi → `403 FORBIDDEN`. Các cột `created_by_account_id`, `updated_by_account_id`, `uploaded_by_account_id` của ERD V7 luôn là tài khoản Customer.

### U1. Nộp giấy tờ lần đầu (v1)

`POST /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/document` · `Content-Type: multipart/form-data`

| Field              | Type       | Bắt buộc | Mô tả                                             |
| -------------------- | ---------- | -------- | ---------------------------------------------------- |
| `files`            | file[]     | Yes      | ≥ 1 file, PDF/JPG/JPEG/PNG, ≤ 10MB/file (BR-039)   |
| `documentName`     | string     | No       | Tối đa 200 ký tự; `ComplianceDocument.document_name` là cột bắt buộc, bỏ trống thì BE dùng `requirementName` của DR |
| `documentNumber`   | string     | No       |                                                        |
| `issuingAuthority` | string     | No       |                                                        |
| `issuedDate`       | date       | No       |                                                        |
| `expiryDate`       | date       | Conditional | Bắt buộc khi CR yêu cầu validity; phải không sớm hơn ngày khởi hành và `DossierRequirement.validUntil` |

> **R21:** ngày hết hạn không hợp lệ bị chặn cứng. FE validate trước để phản hồi sớm, BE vẫn bắt buộc kiểm tra lại; không có luồng override.
>
> **Điều kiện CDos cho phép nộp** (UC-27/28 ghi "`IN_PREPARATION` hoặc `REJECTED`"): contract này chỉ chấp nhận `IN_PREPARATION`. CDos bị cơ quan từ chối hẳn thì `CLOSED` (không nộp được nữa); CDos bị trả về (`RETURNED`) quay lại `IN_PREPARATION` nên Customer nộp bổ sung được (R25).

**Xử lý:** tạo `ComplianceDocument` (`documentCode` tự sinh — R20, `dossierRequirementId = drId`) + `DocumentVersion` `v1` chứa file primary + N-1 dòng `DocumentAttachment` (BR-039/R8) → DR chuyển `PROVIDED` (R6).

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "ComplianceDocument uploaded successfully (Version v1). Pending DocumentReview by Transport Specialist.",
  "value": {
    "complianceDocumentId": 1200,
    "documentCode": "DOC-20260925-1183",
    "documentVersionId": 3300,
    "versionNo": 1
  }
}
```

| HTTP | errorCode              | Message                                                          |
| ---- | ------------------------ | --------------------------------------------------------------------- |
| 413  | `FILE_TOO_LARGE`        | File size exceeds the maximum limit of 10MB                          |
| 400  | `INVALID_FILE_TYPE`    | Invalid file format. Only PDF, JPG, JPEG, and PNG files are accepted |
| 400  | `DOCUMENT_EXPIRES_BEFORE_DEPARTURE` | Document expiry date must be on or after the planned transport departure date |
| 400  | `DOCUMENT_VALIDITY_INSUFFICIENT` | Document expiry date does not satisfy the DossierRequirement valid-until date |
| 409  | `DR_ALREADY_HAS_DOCUMENT` | This DossierRequirement already has a ComplianceDocument — use [U3](#u3-nộp-file-edit-in-place-hoặc-version-mới) instead |
| 409  | `DOSSIER_LOCKED` | Cannot submit documents unless the ComplianceDossier is IN_PREPARATION |
| 404  | `DR_NOT_FOUND` | DossierRequirement not found in this ComplianceDossier (hoặc đã bị soft-delete) |

### U2. Chi tiết CDoc + lịch sử version

`GET /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/document/versions` *(kèm `U2b` lấy link xem trước có chữ ký: `GET /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/versions/{versionId}/preview`)*

**`200 OK`** — object `ComplianceDocument` đầy đủ + mảng `versions[]` (mới nhất trước), mỗi version kèm `files[]` đã hợp nhất từ file primary và `DocumentAttachment` (`fileName`, `fileUrl`, `mimeType`, `fileSizeBytes`, `sortOrder`) và `review` (nếu có): `{ documentReviewId, result, reviewComment, reviewedBy, reviewedAt }`.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "ComplianceDocument retrieved successfully",
  "value": {
    "complianceDocumentId": 1200,
    "documentCode": "DOC-20260925-1183",
    "dossierRequirementId": 8101,
    "documentName": "Horse Passport",
    "status": "REJECTED",
    "documentNumber": "PP-2026-00981",
    "issuingAuthority": "Weatherbys",
    "issuedDate": "2025-03-01",
    "expiryDate": "2027-03-01",
    "note": null,
    "updatedAt": "2026-09-26T04:10:00Z",
    "versions": [
      {
        "documentVersionId": 3300,
        "versionNo": 1,
        "uploadNote": null,
        "uploadedAt": "2026-09-25T02:30:00Z",
        "files": [
          { "fileName": "passport-front.jpg", "fileUrl": "https://.../passport-front.jpg", "mimeType": "image/jpeg", "fileSizeBytes": 812345, "sortOrder": 1 },
          { "fileName": "passport-back.jpg", "fileUrl": "https://.../passport-back.jpg", "mimeType": "image/jpeg", "fileSizeBytes": 790112, "sortOrder": 2 }
        ],
        "review": {
          "documentReviewId": 900,
          "result": "REJECTED",
          "reviewComment": "Stamp is unclear on page 2",
          "reviewedBy": { "accountId": 402, "fullName": "<MEMBER_2>" },
          "reviewedAt": "2026-09-26T04:10:00Z"
        }
      }
    ],
    "openRequest": { "documentRequestId": 15, "requestCode": "DREQ-20260926-0003", "requestType": "REUPLOAD", "message": "...", "dueDate": "2026-10-05" }
  }
}
```

`openRequest` là `DocumentRequest` đang `OPEN` của DR (hoặc `null`) để Customer biết cần sửa gì.

### U3. Nộp file (edit-in-place hoặc version mới)

Một endpoint duy nhất, BE tự quyết định hành vi theo **R9 (BR-040)** — FE không cần biết trước là edit-in-place hay version mới.

`POST /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/document/versions` · `multipart/form-data`

Body giống U1 (`files`, `documentNumber`, `issuingAuthority`, `issuedDate`, `expiryDate`) + `uploadNote` (string, optional — ghi chú phản hồi TS).

Áp dụng lại toàn bộ validation ngày hết hạn của U1/R21.

Khi version mới được nộp, `DocumentRequest` đang `OPEN` của DR (nếu có) chuyển `FULFILLED` (`fulfilled_at = now`).

**`200 OK`** (edit-in-place, chưa từng review — `mode = EDIT_IN_PLACE`, giữ `versionNo`) hoặc **`201 Created`** (tạo version mới, đã từng bị reject):

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "New DocumentVersion (v2) submitted successfully. Pending DocumentReview.",
  "value": { "documentVersionId": 3301, "versionNo": 2, "mode": "NEW_VERSION" }
}
```

`mode`: `"EDIT_IN_PLACE"` hoặc `"NEW_VERSION"` — FE dùng để hiện toast phù hợp.

| HTTP | errorCode                  | Message                                                                                     |
| ---- | ---------------------------- | ------------------------------------------------------------------------------------------------ |
| 409  | `DOCUMENT_ALREADY_VERIFIED` | This ComplianceDocument has already been verified and locked (EXC-01)                            |
| 409  | `DOSSIER_LOCKED`            | Cannot submit new DocumentVersions while ComplianceDossier is undergoing official authority review (EXC-02) |
| 400  | `DOCUMENT_EXPIRES_BEFORE_DEPARTURE` | Document expiry date must be on or after the planned transport departure date |
| 400  | `DOCUMENT_VALIDITY_INSUFFICIENT` | Document expiry date does not satisfy the DossierRequirement valid-until date |
| 413  | `FILE_TOO_LARGE` / 400 `INVALID_FILE_TYPE` | Như U1 |

### U4. Sửa metadata only

Dùng khi version hiện tại vẫn rõ, chỉ cần đính chính số liệu (UC-28 ALT-01). Chỉ cho phép khi phiên bản mới nhất **chưa được duyệt** (giống điều kiện edit-in-place ở R9); nếu đã duyệt/từ chối thì dùng U3.

`PATCH /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/document/metadata`

```json
{ "documentNumber": "PP-2026-00981", "issuedDate": "2025-03-01", "expiryDate": "2027-03-01" }
```

Field cho phép: `documentName`, `documentNumber`, `issuingAuthority`, `issuedDate`, `expiryDate`, `note` (mọi field đều tùy chọn, gửi field nào cập nhật field đó).

BE áp dụng cùng validation ngày hết hạn như U1/R21. **`200 OK`** chỉ cập nhật metadata và `updatedAt`; theo R22, thao tác metadata-only không tạo `AuditDossier` event và không tạo `DocumentVersion` mới.

```json
{ "isSuccess": true, "code": 200, "message": "ComplianceDocument metadata updated successfully", "value": { "complianceDocumentId": 1200, "updatedAt": "2026-09-27T03:00:00Z" } }
```

| HTTP | errorCode | Message |
| ---- | --------- | ------- |
| 409  | `DOCUMENT_ALREADY_REVIEWED` | The latest version has already been reviewed; submit a new version via U3 |
| 400  | `DOCUMENT_EXPIRES_BEFORE_DEPARTURE` / `DOCUMENT_VALIDITY_INSUFFICIENT` | Như U1 |
| 409  | `DOSSIER_LOCKED` | Cannot modify documents unless the ComplianceDossier is IN_PREPARATION |

---

