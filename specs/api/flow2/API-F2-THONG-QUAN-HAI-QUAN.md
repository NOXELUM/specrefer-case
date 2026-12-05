---
id: API-F2-THONG-QUAN-HAI-QUAN
links:
  required_by:
    - ref: UC-36
      why: "X1 nộp minh chứng thông quan"
    - ref: UC-37
      why: "X2/X3/X4 thẩm định kết quả thông quan"
---
# API-F2-THONG-QUAN-HAI-QUAN: 13. Thông quan Hải quan (UC-36, UC-37)
Nguồn: archive/split-sources/api/flow2.md:1501-1661
Mã endpoint: X1, X2, X3, X4
## 13. Thông quan Hải quan (UC-36, UC-37)

> ERD V7 lưu toàn bộ bằng chứng và kết quả hải quan trong `CustomsClearanceProof`. Kết quả `CLEARED`, `HELD` hoặc `REJECTED` không ghi đè `ComplianceDossier.status`.

| #      | API                                                                            | Method & Endpoint                                                     | Auth | Role |
| ------- | ------------------------------------------------------------------------------ | --------------------------------------------------------------------- | ---- | ---- |
| **X1** | [Nộp nhanh proof Hải quan](#x1-nộp-nhanh-proof-hải-quan)                      | `POST /compliance-dossiers/{dossierId}/customs-clearance-proofs`     | 🔒   | DRV  |
| **X2** | [Danh sách proof thông quan hải quan](#x2-danh-sách-proof-thông-quan-hải-quan) | `GET /compliance-dossiers/{dossierId}/customs-clearance-proofs`       | 🔒   | TS, LM |
| **X3** | [Chi tiết proof chờ duyệt](#x3-chi-tiết-proof-chờ-duyệt)                     | `GET /customs-clearance-proofs/{proofId}`                             | 🔒   | TS, LM |
| **X4** | [Chốt/Từ chối kết quả](#x4-chốttừ-chối-kết-quả)                              | `PATCH /customs-clearance-proofs/{proofId}/finalize`                  | 🔒   | TS   |

### X1. Nộp nhanh proof Hải quan

Yêu cầu kết quả kiểm dịch mới nhất (Mục 12) = `PASSED`/`PASSED_WITH_CONDITIONS` (R14).

`POST /api/v1/compliance-dossiers/{dossierId}/customs-clearance-proofs` · `multipart/form-data`

| Field              | Type   | Bắt buộc | Mô tả                                                            |
| -------------------- | ------ | -------- | ---------------------------------------------------------------- |
| `customsPortName`  | string | Yes      | Tên cửa khẩu                                                     |
| `locationId`       | number | No       | Địa điểm cửa khẩu nếu đã có trong danh mục `Location`            |
| `mrnNumber`        | string | No       | Mã MRN nếu Driver đã nhận được                                   |
| `customsLane`      | string | No       | `GREEN_LANE` \| `ORANGE_LANE` \| `RED_LANE`                    |
| `isHeld`           | boolean | No      | `true` nếu Hải quan đang giữ để kiểm tra; mặc định `false`       |
| `quickNote`        | string | Conditional | Bắt buộc khi `isHeld = true`; lưu vào `submitted_note` |
| `files`            | file[] | Yes      | Một hoặc nhiều ảnh, ≤ 10MB/file; mỗi file lưu 1 record `ProofAttachment` (`customs_clearance_proof_id` = proof này) |

**`201 Created`** → `value: { customsClearanceProofId }`, message: `"Customs proof submitted successfully. Awaiting TS Verification."` Server đặt status `PENDING_VERIFICATION`, hoặc `HELD` nếu `isHeld = true`; CDos không đổi.

| HTTP | errorCode              | Message                                       |
| ---- | ------------------------ | --------------------------------------------------- |
| 409  | `QUARANTINE_NOT_PASSED` | Customs proof can only be submitted after quarantine has passed |
| 403  | `NOT_ASSIGNED_TO_TRIP` | You are not assigned to this transport (R13) |
| 409  | `DOSSIER_NOT_APPROVED` | Customs proof can only be submitted when the ComplianceDossier is APPROVED |
| 400  | `QUICK_NOTE_REQUIRED` | `quickNote` is required when `isHeld = true` |
| 413  | `FILE_TOO_LARGE` / 400 `INVALID_FILE_TYPE` | Ảnh > 10MB hoặc sai định dạng |

### X2. Danh sách proof thông quan hải quan

`GET /api/v1/compliance-dossiers/{dossierId}/customs-clearance-proofs?status=PENDING_VERIFICATION`

**Headers:**
`Authorization: Bearer <token TS hoặc LM>`

**Request (không có body):**

| Tham số | Vị trí | Bắt buộc | Mô tả |
| :--- | :--- | :--- | :--- |
| `dossierId` | path | Có | UUID của hồ sơ (`ComplianceDossierId`) |
| `status` | query | Không | `PENDING_VERIFICATION`, `CLEARED`, `HELD`, `REJECTED`. Viết hoa hay thường đều được. Bỏ trống thì lấy tất cả. |

**Response `200 OK`:**

```json
{
  "isSuccess": true,
  "message": "Customs clearance proofs retrieved successfully",
  "data": [
    {
      "customsClearanceProofId": "7b2a4c11-9689-4a0e-bc02-390494df1ef4",
      "status": "PENDING_VERIFICATION",
      "customsPortName": "Port of Dover",
      "locationId": "a2b4cd98-1122-3344-5566-778899aabbcc",
      "submittedBy": {
        "employeeId": "9d0e1234-5678-90ab-cdef-1234567890ab",
        "fullName": "Driver Name"
      },
      "submittedAt": "2026-11-10T09:00:00+00:00",
      "isFinalized": false,
      "verifiedAt": null
    }
  ]
}
```

> **Ghi chú nghiệp vụ:**
> - Các trường `locationId` và `verifiedAt` có thể là `null`.
> - Phục vụ giao diện danh sách proof thông quan của Transport Specialist và Logistics Manager.

| HTTP | errorCode | Message |
| :--- | :--- | :--- |
| 401 | `UNAUTHORIZED` | Token is invalid or expired |
| 403 | `FORBIDDEN` | Caller is not a Transport Specialist or Logistics Manager |
| 404 | `DOSSIER_NOT_FOUND` | Compliance dossier not found |

### X3. Chi tiết proof chờ duyệt

`GET /api/v1/customs-clearance-proofs/{proofId}` — trả đầy đủ field, kèm projection `ataCarnet: { complianceDocumentId, expiryDate, status } | null` lấy từ `ComplianceDocument` của DR thuộc CR ATA Carnet (R24) để TS đối chiếu; `null` nếu chuyến không yêu cầu ATA.

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "CustomsClearanceProof retrieved successfully",
  "value": {
    "customsClearanceProofId": 7101,
    "complianceDossierId": 501,
    "status": "PENDING_VERIFICATION",
    "customsPortName": "Calais Customs",
    "locationId": 56,
    "mrnNumber": null,
    "customsLane": null,
    "submittedNote": null,
    "ataCarnetExpiryDate": null,
    "ataCarnet": { "complianceDocumentId": 1300, "expiryDate": "2026-12-31", "status": "APPROVED" },
    "clearanceAt": null,
    "submittedBy": { "employeeId": 21, "fullName": "Lê Văn Driver" },
    "submittedAt": "2026-10-02T10:00:00Z",
    "verifiedBy": null,
    "verifiedAt": null,
    "verificationNote": null,
    "rejectionReason": null,
    "isFinalized": false,
    "finalizedAt": null,
    "files": [ { "fileName": "customs-1.jpg", "fileUrl": "https://.../customs-1.jpg", "mimeType": "image/jpeg", "fileSizeBytes": 498000, "sortOrder": 1 } ]
  }
}
```

### X4. Chốt/Từ chối kết quả

`PATCH /api/v1/customs-clearance-proofs/{proofId}/finalize`

| Field              | Type   | Bắt buộc | Mô tả                                                       |
| -------------------- | ------ | -------- | ---------------------------------------------------------------- |
| `action`           | string | Yes      | `FINALIZE` \| `REJECT_PROOF`                                    |
| `mrnNumber`        | string | Yes nếu `FINALIZE` |                                                        |
| `customsLane`      | string | Yes nếu `FINALIZE` | `GREEN_LANE` \| `ORANGE_LANE` \| `RED_LANE`            |
| `ataCarnetExpiryDate` | date | No    | Lưu `CustomsClearanceProof.ata_carnet_expiry_date`; ngày hết hạn ATA Carnet để đối chiếu ở SCR-F2-022/UC-37 |
| `status`           | string | Yes nếu `FINALIZE` | `CLEARED` \| `HELD` \| `REJECTED`                     |
| `verificationNote` | string | No       | Ghi chú thẩm định; dùng để mô tả lý do giữ xe nếu `HELD`          |
| `rejectionReason`  | string | Yes nếu `status = REJECTED` hoặc `action = REJECT_PROOF` |                                    |

```json
{
  "action": "FINALIZE",
  "mrnNumber": "24GB1234567890ABC1",
  "customsLane": "GREEN_LANE",
  "ataCarnetExpiryDate": "2026-12-31",
  "status": "CLEARED",
  "verificationNote": "Cleared without inspection"
}
```

`FINALIZE` → `isFinalized = true`, ghi `finalizedAt`, `verified_by_employee_id` và `verifiedAt`. `status = REJECTED` (hải quan từ chối chuyến) → kích hoạt Flow 4 nhưng không thay đổi CDos. `status = HELD` → thông báo Fleet Coordinator (Flow 3, ngoài phạm vi).

`REJECT_PROOF` (proof không hợp lệ): đặt `CustomsClearanceProof.status = REJECTED`, lưu `rejectionReason`, **`isFinalized` vẫn `false`**, Driver nộp proof mới qua X1 và **không** kích hoạt Flow 4. Vì DB dùng chung giá trị `REJECTED` cho hai ý nghĩa, Flow 4 chỉ kích hoạt khi `REJECTED` **và** `isFinalized = true`.

**`200 OK`**

```json
{ "isSuccess": true, "code": 200, "message": "Customs proof finalized successfully", "value": { "customsClearanceProofId": 7101, "status": "CLEARED", "isFinalized": true } }
```

| HTTP | errorCode      | Message                                             |
| ---- | ---------------- | --------------------------------------------------------- |
| 409  | `RECORD_LOCKED` | This record has already been finalized and is read-only |
| 400  | `FIELD_REQUIRED_FOR_ACTION` | `mrnNumber`/`customsLane`/`status` (FINALIZE) hoặc `rejectionReason` bị thiếu |

---

