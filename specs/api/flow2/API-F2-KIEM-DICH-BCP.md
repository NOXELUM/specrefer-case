---
id: API-F2-KIEM-DICH-BCP
links:
  required_by:
    - ref: UC-34
      why: "Q1 nộp minh chứng kiểm dịch"
    - ref: UC-35
      why: "Q2/Q3 thẩm định kết quả kiểm dịch"
---
# API-F2-KIEM-DICH-BCP: 12. Kiểm dịch BCP (UC-34, UC-35)
Nguồn: archive/split-sources/api/flow2.md:1339-1500
Mã endpoint: Q1, Q1b, Q2, Q3
## 12. Kiểm dịch BCP (UC-34, UC-35)

> ERD V7 lưu toàn bộ bằng chứng và kết quả kiểm dịch trong `QuarantineProof`. Bảng này liên kết tới CDos để đối chiếu chuyến đi, nhưng mọi kết quả `PASSED`, `PASSED_WITH_CONDITIONS`, `HOLDBACK`, `FAILED` hoặc `REJECTED` chỉ cập nhật `QuarantineProof.status`, không cập nhật `ComplianceDossier.status`.

| #      | API                                                          | Method & Endpoint                                                       | Auth | Role |
| ------- | ---------------------------------------------------------------- | ------------------------------------------------------------------------ | ---- | ---- |
| **Q1** | [Nộp nhanh proof BCP](#q1-nộp-nhanh-proof-bcp)                  | `POST /compliance-dossiers/{dossierId}/quarantine-proofs`             | 🔒   | ESC, DRV |
| **Q1b** | [Danh sách proof của hồ sơ](#q1b-danh-sách-proof-của-hồ-sơ)    | `GET /compliance-dossiers/{dossierId}/quarantine-proofs`              | 🔒   | TS, LM |
| **Q2** | [Chi tiết proof chờ duyệt](#q2-chi-tiết-proof-chờ-duyệt)       | `GET /quarantine-proofs/{proofId}`                                    | 🔒   | TS, LM |
| **Q3** | [Chốt/Từ chối kết quả](#q3-chốttừ-chối-kết-quả)                | `PATCH /quarantine-proofs/{proofId}/finalize`                         | 🔒   | TS   |

### Q1. Nộp nhanh proof BCP

Yêu cầu `ComplianceDossier.status = APPROVED` (R14). BE kiểm tra Escort/Driver được phân công chuyến đi này (R13).

`POST /api/v1/compliance-dossiers/{dossierId}/quarantine-proofs` · `multipart/form-data`

| Field                | Type   | Bắt buộc | Mô tả                                                     |
| ---------------------- | ------ | -------- | -------------------------------------------------------------- |
| `bcpName`            | string | Yes      | Tự gợi ý theo GPS ở FE, gửi lên tên cuối cùng                 |
| `locationId`         | number | No       | Địa điểm BCP nếu đã có trong danh mục `Location`              |
| `inspectionAt`       | datetime | No     | Thời điểm kiểm tra thực tế                                    |
| `isHoldback`         | boolean | No      | `true` nếu BCP đang giữ chuyến/ngựa để kiểm tra lại; mặc định `false` |
| `quickNote`          | string  | Conditional | Bắt buộc khi `isHoldback = true`; lưu vào `submitted_note` |
| `files`              | file[] | Yes      | Một hoặc nhiều ảnh, ≤ 10MB/file; mỗi file lưu 1 record `ProofAttachment` (`quarantine_proof_id` = proof này) |

Kết quả chính thức do TS chốt, vì vậy submitter chỉ gửi `isHoldback`; trường hợp thường luôn tạo `PENDING_VERIFICATION`, không nhận `PASSED` từ client.

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Quarantine proof submitted successfully. Awaiting TS Verification.",
  "value": { "quarantineProofId": 7001 }
}
```

Server đặt `QuarantineProof.status = PENDING_VERIFICATION`; nếu `isHoldback = true` thì đặt `HOLDBACK`. Trong cả hai trường hợp, `ComplianceDossier.status` không đổi.

| HTTP | errorCode              | Message                                     |
| ---- | ------------------------ | ------------------------------------------------ |
| 403  | `NOT_ASSIGNED_TO_TRIP` | You are not assigned to this transport (R13)    |
| 400  | `EVIDENCE_UNCLEAR`     | Upload failed or image unclear. Please retake the photo (EXC-01) |
| 409  | `DOSSIER_NOT_APPROVED` | Quarantine proof can only be submitted when the ComplianceDossier is APPROVED (R14) |
| 400  | `QUICK_NOTE_REQUIRED`  | `quickNote` is required when `isHoldback = true` |
| 413  | `FILE_TOO_LARGE` / 400 `INVALID_FILE_TYPE` | Ảnh > 10MB hoặc sai định dạng |

### Q1b. Danh sách proof của hồ sơ

`GET /api/v1/compliance-dossiers/{dossierId}/quarantine-proofs?status=PENDING_VERIFICATION` — mọi `QuarantineProof` của hồ sơ, mới nộp xếp trước. `status` không bắt buộc, không phân biệt hoa thường: `PENDING_VERIFICATION`, `PASSED`, `PASSED_WITH_CONDITIONS`, `HOLDBACK`, `FAILED`, `REJECTED`. Mỗi dòng chỉ có thông tin tóm tắt; mở Q2 theo `quarantineProofId` để xem ảnh và duyệt (FE: `/quarantine-proofs/{proofId}/verify`).

Thông báo gửi TS khi Q1 thành công mở thẳng trang duyệt `/quarantine-proofs/{proofId}/verify`.

```json
{
  "isSuccess": true,
  "data": [
    {
      "quarantineProofId": "uuid",
      "status": "PENDING_VERIFICATION",
      "bcpName": "BCP Calais",
      "locationId": "uuid",
      "inspectionAt": "2026-11-10T08:00:00Z",
      "submittedBy": { "employeeId": "uuid", "fullName": "Driver Name" },
      "submittedAt": "2026-11-10T08:05:00Z",
      "isFinalized": false,
      "verifiedAt": null
    }
  ]
}
```

| HTTP | errorCode | Khi nào |
| ---- | --------- | ------- |
| 400  | `INVALID_PROOF_STATUS` | `status` không thuộc danh sách trên |
| 403  | — | Không phải TS hoặc LM đang hoạt động |
| 404  | `DOSSIER_NOT_FOUND` | Không có hồ sơ |

### Q2. Chi tiết proof chờ duyệt

`GET /api/v1/quarantine-proofs/{proofId}` — trả đầy đủ field của `QuarantineProof`. Danh sách đối chiếu microchip được đọc/ghi qua `microchipChecklist` (`jsonb`).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "QuarantineProof retrieved successfully",
  "value": {
    "quarantineProofId": 7001,
    "complianceDossierId": 501,
    "status": "PENDING_VERIFICATION",
    "bcpName": "Calais BCP",
    "locationId": 55,
    "inspectionAt": "2026-10-02T08:00:00Z",
    "submittedNote": null,
    "submittedBy": { "employeeId": 20, "fullName": "Trần Văn Escort" },
    "submittedAt": "2026-10-02T08:10:00Z",
    "officialVeterinarianName": null,
    "bcpReceiptNumber": null,
    "conditions": null,
    "microchipChecklist": null,
    "expectedHorses": [ { "horseId": 71, "horseName": "Pegaxus Star", "microchipNumber": "826000000000001" } ],
    "verifiedBy": null,
    "verifiedAt": null,
    "verificationNote": null,
    "rejectionReason": null,
    "isFinalized": false,
    "finalizedAt": null,
    "files": [ { "fileName": "bcp-1.jpg", "fileUrl": "https://.../bcp-1.jpg", "mimeType": "image/jpeg", "fileSizeBytes": 512345, "sortOrder": 1 } ]
  }
}
```

`expectedHorses` là danh sách ngựa của CDos để TS đối chiếu `microchipChecklist`.

### Q3. Chốt/Từ chối kết quả

`PATCH /api/v1/quarantine-proofs/{proofId}/finalize`

| Field                 | Type    | Bắt buộc | Mô tả                                                                     |
| ------------------------ | ------- | -------- | ------------------------------------------------------------------------------ |
| `action`               | string  | Yes      | `FINALIZE` \| `REJECT_PROOF`                                                 |
| `officialVetName`      | string  | Yes nếu `FINALIZE` |                                                                      |
| `bcpReceiptNo`         | string  | No       |                                                                                  |
| `status`               | string  | Yes nếu `FINALIZE` | `PASSED` \| `PASSED_WITH_CONDITIONS` \| `FAILED`                     |
| `conditions`           | string  | Yes nếu `status = PASSED_WITH_CONDITIONS` |                                                    |
| `microchipChecklist`   | array   | Yes nếu `FINALIZE` | `[{ horseId, microchipNumber, isMatched: true }]` — **phải đủ 100% ngựa trong CDos** |
| `rejectionReason`      | string  | Yes nếu `REJECT_PROOF` |                                                                       |

```json
{
  "action": "FINALIZE",
  "officialVetName": "Dr. Jean Dupont",
  "bcpReceiptNo": "BCP-2026-8891",
  "status": "PASSED_WITH_CONDITIONS",
  "conditions": "Re-inspection required at destination within 48h",
  "microchipChecklist": [ { "horseId": 71, "microchipNumber": "826000000000001", "isMatched": true } ]
}
```

**`FINALIZE` thành công:** `isFinalized = true`, ghi `finalizedAt`, `verified_by_employee_id` và `verifiedAt`. `status = FAILED` → kích hoạt Flow 4 nhưng không thay đổi CDos.

**`REJECT_PROOF`:** đặt `QuarantineProof.status = REJECTED`, lưu `rejectionReason`, **`isFinalized` vẫn `false`** (proof không hợp lệ, không phải kết luận kiểm dịch); gửi Notification cho Escort/Driver nộp proof mới qua Q1. `REJECT_PROOF` không kích hoạt Flow 4.

**`200 OK`**

```json
{ "isSuccess": true, "code": 200, "message": "Quarantine proof finalized successfully", "value": { "quarantineProofId": 7001, "status": "PASSED_WITH_CONDITIONS", "isFinalized": true } }
```

| HTTP | errorCode                 | Message                                                                  |
| ---- | --------------------------- | ------------------------------------------------------------------------------ |
| 400  | `MICROCHIP_CHECK_INCOMPLETE` | All horses in this dossier must be checked before finalizing (AC-003)         |
| 409  | `RECORD_LOCKED`            | This record has already been finalized and is read-only (AC-002)               |
| 400  | `FIELD_REQUIRED_FOR_ACTION` | `officialVetName`/`status`/`microchipChecklist` (FINALIZE) hoặc `rejectionReason` (REJECT_PROOF) bị thiếu |

> D7 (Mục 7) trả projection `quarantineStatus: { latestProofId, status, verifiedAt } | null`. Đây chỉ là dữ liệu tổng hợp từ `QuarantineProof`, không phải trạng thái của CDos.

---

