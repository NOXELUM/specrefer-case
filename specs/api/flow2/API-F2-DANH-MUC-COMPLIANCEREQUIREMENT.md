---
id: API-F2-DANH-MUC-COMPLIANCEREQUIREMENT
links:
  required_by:
    - ref: UC-22
      why: "C1–C6 quản lý danh mục giấy tờ"
---
# API-F2-DANH-MUC-COMPLIANCEREQUIREMENT: 3. Danh mục ComplianceRequirement (UC-22)
Nguồn: archive/split-sources/api/flow2.md:108-316
Mã endpoint: C1, C2, C3, C4, C5, C6
## 3. Danh mục ComplianceRequirement (UC-22)

| #      | API                                                     | Method & Endpoint                                | Auth | Role |
| ------- | -------------------------------------------------------- | -------------------------------------------------- | ---- | ---- |
| **C1** | [Danh sách CR](#c1-danh-sách-cr)                        | `GET /compliance-requirements`                    | 🔒   | TS, LM |
| **C2** | [Chi tiết CR](#c2-chi-tiết-cr)                          | `GET /compliance-requirements/{crId}`             | 🔒   | TS, LM |
| **C3** | [Tạo CR](#c3-tạo-cr)                                    | `POST /compliance-requirements`                   | 🔒   | TS   |
| **C4** | [Sửa CR](#c4-sửa-cr)                                    | `PUT /compliance-requirements/{crId}`             | 🔒   | TS   |
| **C5** | [Đổi trạng thái Active/Inactive](#c5-đổi-trạng-thái-cr) | `PATCH /compliance-requirements/{crId}/status`    | 🔒   | TS   |
| **C6** | [Xoá CR](#c6-xoá-cr)                                    | `DELETE /compliance-requirements/{crId}`          | 🔒   | TS   |

### C1. Danh sách CR

`GET /api/v1/compliance-requirements?pageIndex=1&pageSize=20&status=ACTIVE&country=GB&category=QUARANTINE&search=EHC&sortBy=updatedAt:desc`

| Query      | Type   | Bắt buộc | Mô tả                                   |
| ---------- | ------ | -------- | ----------------------------------------- |
| `status`  | string | No       | `ACTIVE` \| `INACTIVE`                  |
| `country` | string | No       | Lọc theo `ComplianceRequirement.country` |
| `category` | string | No      | Lọc theo `ComplianceRequirementCategory`  |
| `search`  | string | No       | Tìm theo `requirementCode`/`requirementName` |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "ComplianceRequirements retrieved successfully",
  "value": {
    "items": [
      {
        "complianceRequirementId": 12,
        "requirementCode": "CR-EHC-01",
        "requirementName": "Export Health Certificate (EHC)",
        "country": "GB",
        "category": "HORSE_HEALTH",
        "validityRequired": true,
        "validityPeriodDays": 30,
        "status": "ACTIVE",
        "updatedAt": "2026-09-20T03:00:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### C2. Chi tiết CR

`GET /api/v1/compliance-requirements/{crId}`

**`200 OK`** — trả đầy đủ field bảng `ComplianceRequirement` (xem C3) kèm `isReferenced: boolean` và `referenceCount: { dossierTemplateItemCount, dossierRequirementCount, linkedDossierCount }`. FE dùng các số lượng này để hiển thị cảnh báo trước khi Edit và khoá Delete; **không khoá Edit**. Server vẫn phải đếm lại khi nhận PUT vì số tham chiếu có thể đã thay đổi (R3).

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "ComplianceRequirement retrieved successfully",
  "value": {
    "complianceRequirementId": 12,
    "requirementCode": "CR-EHC-01",
    "requirementName": "Export Health Certificate (EHC)",
    "description": null,
    "country": "GB",
    "category": "HORSE_HEALTH",
    "issuingAuthority": "APHA",
    "bcpCode": null,
    "legalBasis": null,
    "validityRequired": true,
    "validityPeriodDays": 30,
    "status": "ACTIVE",
    "createdAt": "2026-09-01T03:00:00Z",
    "updatedAt": "2026-09-20T03:00:00Z",
    "isReferenced": true,
    "referenceCount": { "dossierTemplateItemCount": 4, "dossierRequirementCount": 128, "linkedDossierCount": 100 }
  }
}
```

### C3. Tạo CR

`POST /api/v1/compliance-requirements`

| Field               | Type    | Bắt buộc | Mô tả                                                      |
| -------------------- | ------- | -------- | ------------------------------------------------------------ |
| `requirementCode`   | string  | Yes      | Do TS tự đặt, unique, tối đa 50 ký tự                       |
| `requirementName`   | string  | Yes      | Tối đa 200 ký tự                                            |
| `description`       | string  | No       | Mô tả tự do                                                  |
| `country`           | string  | No       | Quốc gia áp dụng; lưu `ComplianceRequirement.country`       |
| `category`          | string  | Yes      | `QUARANTINE` \| `CUSTOMS` \| `TRANSPORT` \| `HORSE_HEALTH` \| `HORSE_IDENTITY` \| `OTHER` |
| `issuingAuthority`  | string  | No       |                                                                |
| `validityRequired`  | boolean | Yes      | Có yêu cầu ngày hết hạn hay không                            |
| `validityPeriodDays` | number | Conditional | Bắt buộc và > 0 khi `validityRequired = true`             |
| `bcpCode`           | string  | No       | Lưu `ComplianceRequirement.bcp_code` (tối đa 50 ký tự)       |
| `legalBasis`        | string  | No       | Lưu `ComplianceRequirement.legal_basis`                      |
| `status`            | string  | No       | Mặc định `ACTIVE`                                            |

```json
{
  "requirementCode": "CR-CHEDA-01",
  "requirementName": "Common Health Entry Document (CHED-A)",
  "description": "Common Health Entry Document for animals entering the EU",
  "legalBasis": "Regulation (EU) 2016/429 (AHL)",
  "country": "EU",
  "category": "QUARANTINE",
  "issuingAuthority": "TRACES-NT",
  "validityRequired": true,
  "validityPeriodDays": 10,
  "status": "ACTIVE"
}
```

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "ComplianceRequirement entry saved successfully",
  "value": { "complianceRequirementId": 45, "requirementCode": "CR-CHEDA-01" }
}
```

| HTTP | errorCode                    | Message                                                                              |
| ---- | ------------------------------ | --------------------------------------------------------------------------------------- |
| 409  | `DUPLICATE_REQUIREMENT_CODE` | A ComplianceRequirement with this code already exists (`requirement_code` is unique across all records, including INACTIVE and soft-deleted ones) |

### C4. Sửa CR

`PUT /api/v1/compliance-requirements/{crId}` — Body giống C3 và thêm field xác nhận có điều kiện:

`requirementCode` sửa được (TS); nếu đổi thì vẫn phải unique (`409 DUPLICATE_REQUIREMENT_CODE`). Các field bắt buộc ở C3 vẫn bắt buộc.

```json
{
  "requirementName": "Export Health Certificate — updated",
  "country": "GB",
  "category": "HORSE_HEALTH",
  "validityRequired": true,
  "validityPeriodDays": 30,
  "status": "ACTIVE",
  "acknowledgeReferenceImpact": true
}
```

- CR chưa được tham chiếu: không bắt buộc `acknowledgeReferenceImpact`.
- CR đã được tham chiếu: bắt buộc `acknowledgeReferenceImpact = true`. BE đếm lại số tham chiếu trong transaction, cập nhật CR và lưu audit actor + snapshot before/after vào `CatalogAuditLog` (`before_data`, `after_data`, `reference_count_snapshot`).
- Nếu thiếu xác nhận, trả `409 REFERENCE_IMPACT_CONFIRMATION_REQUIRED` cùng số liệu mới nhất để FE mở lại hộp thoại cảnh báo:

```json
{
  "isSuccess": false,
  "code": 409,
  "message": "This ComplianceRequirement is linked to 100 dossiers. Editing it may affect active records. Confirm that you accept responsibility for this change.",
  "errorCode": "REFERENCE_IMPACT_CONFIRMATION_REQUIRED",
  "value": {
    "referenceCount": {
      "dossierTemplateItemCount": 4,
      "dossierRequirementCount": 128,
      "linkedDossierCount": 100
    }
  }
}
```

**`200 OK`** (khi cập nhật thành công)

```json
{ "isSuccess": true, "code": 200, "message": "ComplianceRequirement updated successfully", "value": { "complianceRequirementId": 12, "updatedAt": "2026-09-30T03:00:00Z" } }
```

### C5. Đổi trạng thái CR

Deactivate: hiển thị cảnh báo "sẽ ẩn khỏi DossierTemplate setup mới, không ảnh hưởng DT/CDos đã tồn tại" (UC-22 ALT-01) — hiển thị phía FE, không cần field riêng.

`PATCH /api/v1/compliance-requirements/{crId}/status`

```json
{ "status": "INACTIVE" }
```

**`200 OK`**

```json
{ "isSuccess": true, "code": 200, "message": "ComplianceRequirement deactivated successfully", "value": null }
```

### C6. Xoá CR

Soft delete (R2). Chặn nếu đã tham chiếu (R3, UC-22 EXC-03); quyền sửa có cảnh báo không làm thay đổi quy tắc chặn xóa này.

`DELETE /api/v1/compliance-requirements/{crId}`

**`200 OK`**

```json
{ "isSuccess": true, "code": 200, "message": "ComplianceRequirement deleted successfully", "value": null }
```

| HTTP | errorCode           | Message                                                                                             |
| ---- | --------------------- | ------------------------------------------------------------------------------------------------------ |
| 409  | `REQUIREMENT_IN_USE` | Cannot delete: N DossierTemplateItem(s) and M DossierRequirement(s) still referencing it. Please deactivate instead |

---

