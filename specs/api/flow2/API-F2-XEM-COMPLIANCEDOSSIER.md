---
id: API-F2-XEM-COMPLIANCEDOSSIER
links:
  required_by:
    - ref: UC-26
      why: "D7/D8 xem hồ sơ và danh mục yêu cầu"
---
# API-F2-XEM-COMPLIANCEDOSSIER: 7. Xem ComplianceDossier (UC-26)
Nguồn: archive/split-sources/api/flow2.md:756-907
Mã endpoint: D7, D8
## 7. Xem ComplianceDossier (UC-26)

| #      | API                                              | Method & Endpoint                                          | Auth | Role |
| ------- | --------------------------------------------------- | -------------------------------------------------------------- | ---- | ---- |
| **D7** | [Tổng quan CDos (Tab Overview)](#d7-tổng-quan-cdos) | `GET /compliance-dossiers/{dossierId}`                       | 🔒   | CUS, TS, LM |
| **D8** | [Danh sách DR (Tab DossierRequirements)](#d8-danh-sách-dr) | `GET /compliance-dossiers/{dossierId}/requirements`          | 🔒   | CUS, TS, LM |

### D7. Tổng quan CDos

`GET /api/v1/compliance-dossiers/{dossierId}`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "ComplianceDossier retrieved successfully",
  "value": {
    "complianceDossierId": 501,
    "dossierCode": "CD-20260925-7731",
    "dossierType": "MAIN",

    "bookingId": 88,
    "bookingCode": "REQ-20260925-1002",

    "status": "IN_PREPARATION",

    "openedAt": "2026-09-25T02:00:00Z",
    "readyForSubmissionAt": null,
    "approvedAt": null,
    "rejectedAt": null,
    "closedAt": null,
    "rejectionReason": null,
    "note": null,

    "writeLocked": false,
    "writeLockReason": null,

    "progressPercent": 62.5,
    "mandatoryTotal": 8,
    "mandatorySatisfiedOrWaived": 5,

    "bookingSummary": {
      "bookingStatus": "APPROVED",
      "originCountry": "GB",
      "destinationCountry": "FR",
      "requestedDepartureDate": "2026-10-02",
      "customerName": "Nguyễn Minh Khang",
      "horseCount": 2,

      "horses": [
        {
          "horseId": 71,
          "horseName": "Pegaxus Star"
        },
        {
          "horseId": 72,
          "horseName": "Silver Arrow"
        }
      ]
    },

    "requirementSummary": {
      "total": 8,
      "pending": 2,
      "requested": 0,
      "provided": 1,
      "satisfied": 4,
      "rejected": 0,
      "waived": 1
    },

    "quarantineStatus": null,
    "customsClearanceStatus": null
  }
}
```

`quarantineStatus`/`customsClearanceStatus` là projection từ proof mới nhất, dạng `{ latestProofId, status, verifiedAt } | null` (R15) — không phải trạng thái của CDos.

`writeLocked`/`writeLockReason` là projection do BE tính từ CDos hiện tại, không phải cột mới của `ComplianceDossier`:

- CDos `CLOSED` do Booking đã `CANCELLED` → `writeLocked = true`, `writeLockReason = DOSSIER_CLOSED`.
- CDos vẫn đang hoạt động với Booking `APPROVED` → không khóa theo Booking.

Lỗi: `403 FORBIDDEN` nếu Customer xem CDos không thuộc booking của mình (R12, EXC-01).

### D8. Danh sách DR

`GET /api/v1/compliance-dossiers/{dossierId}/requirements?status=REJECTED&horseId=71&pageIndex=1&pageSize=20&sortBy=dueDate:asc`

Chỉ trả DR chưa bị soft-delete; không expose `includeDeleted` cho FE Flow 2.

| Query      | Type   | Bắt buộc | Mô tả                                                 |
| ---------- | ------ | -------- | -------------------------------------------------------- |
| `status`  | string | No       | Lọc theo `DossierRequirementStatus` (ALT-01)              |
| `horseId` | number | No       | Có giá trị: chỉ trả DR của ngựa đó; bỏ trống: trả DR chung và DR theo ngựa |
| `pageIndex` | number | No     | Trang bắt đầu từ `1`, mặc định `1`                         |
| `pageSize` | number | No      | Mặc định `20`, tối đa `100`                                |
| `sortBy` | string | No        | `createdAt:asc` (mặc định), `dueDate:asc\|desc`, `status:asc\|desc` |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "DossierRequirements retrieved successfully",
  "value": {
    "items": [
      {
        "dossierRequirementId": 8101,
        "complianceRequirementId": 31,
        "requirementName": "Horse Passport",
        "horseId": 71,
        "horseName": "Pegaxus Star",
        "status": "REJECTED",
        "isMandatory": true,
        "dueDate": "2026-10-01",
        "validUntil": "2027-10-01",
        "satisfiedAt": null,
        "waivedReason": null,
        "note": "Passport image is unclear",
        "document": {
          "complianceDocumentId": 9201,
          "documentCode": "DOC-20260928-0001",
          "status": "REJECTED",
          "latestVersionNo": 1
        }
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

Nếu DR chưa có giấy tờ được nộp thì `document = null`. Nếu không có DR khớp bộ lọc thì trả `200 OK` với `items = []`, không trả `404`.

| HTTP | errorCode | Message |
| ---- | --------- | ------- |
| 400 | `INVALID_REQUIREMENT_STATUS` | Invalid DossierRequirement status filter |
| 403 | `FORBIDDEN` | You do not have access to this ComplianceDossier |
| 404 | `DOSSIER_NOT_FOUND` | ComplianceDossier not found |

> **Phân quyền hiển thị nút hành động** (UC-26 AC-003, xử lý ở FE dựa theo `role` trong token, server vẫn enforce ở API ghi tương ứng): Customer thấy "Upload" (Mục 8); TS thấy "Add/Remove DR" (Mục 6), "Review" (Mục 9).

---

