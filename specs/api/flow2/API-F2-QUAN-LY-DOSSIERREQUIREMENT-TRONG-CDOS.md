---
id: API-F2-QUAN-LY-DOSSIERREQUIREMENT-TRONG-CDOS
links:
  required_by:
    - ref: UC-25
      why: "D3–D6 thêm, sửa và miễn trừ giấy tờ"
---
# API-F2-QUAN-LY-DOSSIERREQUIREMENT-TRONG-CDOS: 6. Quản lý DossierRequirement trong CDos (UC-25)
Nguồn: archive/split-sources/api/flow2.md:656-755
Mã endpoint: D3, D4, D5, D6
## 6. Quản lý DossierRequirement trong CDos (UC-25)

| #      | API                                                       | Method & Endpoint                                                       | Auth | Role |
| ------- | -------------------------------------------------------------- | --------------------------------------------------------------------------- | ---- | ---- |
| **D3** | [Thêm DR thủ công](#d3-thêm-dr-thủ-công)                    | `POST /compliance-dossiers/{dossierId}/requirements`                     | 🔒   | TS   |
| **D4** | [Sửa DR](#d4-sửa-dr)                                        | `PUT /compliance-dossiers/{dossierId}/requirements/{drId}`               | 🔒   | TS   |
| **D5** | [Xoá DR (chỉ Optional)](#d5-xoá-dr-chỉ-optional)          | `DELETE /compliance-dossiers/{dossierId}/requirements/{drId}`            | 🔒   | TS   |
| **D6** | [Miễn trừ DR (Waive)](#d6-miễn-trừ-dr-waive)               | `PATCH /compliance-dossiers/{dossierId}/requirements/{drId}/waive`       | 🔒   | TS   |

### D3. Thêm DR thủ công

`POST /api/v1/compliance-dossiers/{dossierId}/requirements`

| Field                     | Type    | Bắt buộc | Mô tả                                         |
| --------------------------- | ------- | -------- | ------------------------------------------------ |
| `complianceRequirementId` | number  | Yes      | Phải đang `ACTIVE`                              |
| `horseId`                 | number  | No       | `null` = áp dụng chung cả chuyến (xem R11) |
| `isMandatory`             | boolean | Yes      |                                                   |
| `dueDate`                 | date    | No       |                                                   |
| `instruction`              | string  | No       |                                                   |

```json
{
  "complianceRequirementId": 12,
  "horseId": 71,
  "isMandatory": true,
  "dueDate": "2026-10-01",
  "instruction": "Nộp bản scan màu"
}
```

**`201 Created`**

```json
{ "isSuccess": true, "code": 201, "message": "DossierRequirement added successfully", "value": { "dossierRequirementId": 8102, "status": "PENDING" } }
```

Hệ thống đồng thời tạo `Notification` báo Customer (R17).

| HTTP | errorCode      | Message                                                                                        |
| ---- | ---------------- | -------------------------------------------------------------------------------------------------- |
| 409  | `DR_DUPLICATE` | This ComplianceRequirement is already required for this dossier/horse combination (kể cả `horseId = null`) |
| 409  | `DOSSIER_LOCKED` | Cannot modify DossierRequirements after dossier submission to official authorities (EXC-02)      |
| 400  | `REQUIREMENT_INACTIVE` | The ComplianceRequirement is not ACTIVE |
| 400  | `HORSE_NOT_IN_BOOKING` | `horseId` does not belong to the booking of this dossier |

### D4. Sửa DR

`PUT /api/v1/compliance-dossiers/{dossierId}/requirements/{drId}` — sửa `isMandatory`, `dueDate`, `instruction`. Chặn nếu DR đã có `ComplianceDocument` (đã tham chiếu — R3-style) hoặc CDos đã khoá (R9/EXC-02).

```json
{ "isMandatory": false, "dueDate": "2026-10-05", "instruction": "Nộp bản scan màu, 2 mặt" }
```

**`200 OK`** → `{ "isSuccess": true, "code": 200, "message": "DossierRequirement updated successfully", "value": { "dossierRequirementId": 8102 } }`

| HTTP | errorCode | Message |
| ---- | --------- | ------- |
| 409  | `DR_HAS_DOCUMENT` | Cannot edit a DossierRequirement that already has a ComplianceDocument |
| 409  | `DOSSIER_LOCKED` | Cannot modify DossierRequirements after dossier submission (EXC-02) |

### D5. Xoá DR (chỉ Optional)

`DELETE /api/v1/compliance-dossiers/{dossierId}/requirements/{drId}`

**`200 OK`** → `{ "isSuccess": true, "code": 200, "message": "DossierRequirement removed successfully", "value": null }`

Soft delete theo R2 (`is_deleted`, `deleted_at`, `deleted_by_account_id` của `DossierRequirement`). Chặn nếu `isMandatory = true`, DR đã có `ComplianceDocument` (R10) hoặc CDos đã khoá. Thành công ghi `DOSSIER_REQUIREMENT_REMOVED` vào `AuditDossier`; các API đọc mặc định không trả DR đã xóa.

| HTTP | errorCode                 | Message                                                                    |
| ---- | --------------------------- | ------------------------------------------------------------------------------- |
| 409  | `MANDATORY_DR_CANNOT_BE_REMOVED` | Mandatory core DossierRequirements cannot be removed (EXC-01)          |
| 409  | `DR_HAS_DOCUMENT` | Cannot remove a DossierRequirement that already has a ComplianceDocument (R10) |
| 409  | `DOSSIER_LOCKED`          | Cannot modify DossierRequirements after dossier submission (EXC-02)              |

### D6. Miễn trừ DR (Waive)

Không nằm trong UC gốc nhưng cột `waived_reason` đã có sẵn trong ERD — bổ sung để TS xử lý trường hợp "yêu cầu này không áp dụng cho ngựa/chuyến này" mà vẫn giữ yêu cầu trong checklist.

`PATCH /api/v1/compliance-dossiers/{dossierId}/requirements/{drId}/waive`

```json
{ "waivedReason": "Horse exempted per veterinary certificate on file from previous trip" }
```

`waivedReason` bắt buộc.

**`200 OK`** → DR chuyển `status = WAIVED`, tính vào % hoàn thành (R4).

```json
{ "isSuccess": true, "code": 200, "message": "DossierRequirement waived successfully", "value": { "dossierRequirementId": 8101, "status": "WAIVED" } }
```

| HTTP | errorCode | Message |
| ---- | --------- | ------- |
| 400  | `WAIVE_REASON_REQUIRED` | Please provide the reason for waiving this DossierRequirement |
| 409  | `DOSSIER_LOCKED` | Cannot modify DossierRequirements after dossier submission (EXC-02) |

---

