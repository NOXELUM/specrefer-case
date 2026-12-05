---
id: API-F2-LICH-SU-KIEM-TOAN
links:
  required_by:
    - ref: UC-39
      why: "K3 xem dòng thời gian kiểm toán"
---
# API-F2-LICH-SU-KIEM-TOAN: 15. Lịch sử kiểm toán (UC-39)
Nguồn: archive/split-sources/api/flow2.md:1739-1800
Mã endpoint: K3
## 15. Lịch sử kiểm toán (UC-39)

| #      | API                              | Method & Endpoint                                       | Auth | Role |
| ------- | ----------------------------------- | ------------------------------------------------------------ | ---- | ---- |
| **K3** | [Audit Timeline](#k3-audit-timeline) | `GET /compliance-dossiers/{dossierId}/audit-history`         | 🔒   | TS, LM |

ERD V7 đã có bảng `AuditDossier` append-only. Mọi thao tác nghiệp vụ thuộc danh sách action bên dưới phải `INSERT` audit event trong cùng transaction; metadata-only là ngoại lệ theo R22. API không cung cấp thao tác sửa hoặc xóa audit event. Các action chính gồm:

- `DOSSIER_INITIALIZED`, `DOSSIER_STATUS_CHANGED`
- `DOSSIER_REQUIREMENT_ADDED`, `DOSSIER_REQUIREMENT_REMOVED`
- `DOCUMENT_VERSION_SUBMITTED` (metadata-only không tạo event theo R22)
- `DOCUMENT_REVIEW_APPROVED`, `DOCUMENT_REVIEW_REJECTED`, `DOCUMENT_REVIEW_REVISION_REQUIRED`, `DOCUMENT_REQUEST_CREATED`
- `DOSSIER_REQUIREMENT_UPDATED`, `DOSSIER_REQUIREMENT_WAIVED`, `DOSSIER_REQUIREMENT_REMINDED`
- `AUTHORITY_SUBMITTED`, `AUTHORITY_DECISION_UPDATED`
- `QUARANTINE_PROOF_SUBMITTED`, `QUARANTINE_RESULT_FINALIZED`
- `CUSTOMS_PROOF_SUBMITTED`, `CUSTOMS_RESULT_FINALIZED`

`targetEntity`/`targetEntityId` ánh xạ tới `AuditDossier.target_entity`/`target_id`; `actor.accountId` lấy từ `actor_account_id`; `note` lấy từ `summary`; dữ liệu before/after hoặc metadata chi tiết nằm trong `details`.

`GET /api/v1/compliance-dossiers/{dossierId}/audit-history?actionType=DOCUMENT_REVIEW_REJECTED&search=Nguyen&pageIndex=1&pageSize=20`

| Query | Type | Bắt buộc | Mô tả |
| ----- | ---- | -------- | ----- |
| `actionType` | string | No | Một trong các action ở trên |
| `search` | string | No | Tìm theo tên người thao tác hoặc nội dung `note` |
| `from`, `to` | timestamp | No | Lọc theo `occurredAt` |
| `pageIndex`, `pageSize`, `sortBy` | number, number, string | No | `occurredAt:desc` mặc định |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Audit history retrieved successfully",
  "value": {
    "items": [
      {
        "actionType": "DOCUMENT_REVIEW_REJECTED",
        "targetEntity": "DocumentVersion",
        "targetEntityId": 3300,
        "actor": { "accountId": 402, "fullName": "<MEMBER_2>", "role": "TRANSPORT_SPECIALIST" },
        "note": "Stamp is unclear on page 2",
        "occurredAt": "2026-09-26T04:10:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

> Customer tạm thời không được gọi endpoint audit (`403 FORBIDDEN`), kể cả event có `visibility = PUBLIC`. `visibility` vẫn được giữ trong DB để có thể mở quyền sau này mà không đổi mô hình dữ liệu.
>
> **Không có** IP/device trong `AuditDossier` — bỏ khỏi response cho tới khi có nguồn dữ liệu thật (ví dụ log tầng API Gateway/WAF).
>
> **ALT-01 (Version History)** đã có sẵn ở [U2](#u2-chi-tiết-cdoc--lịch-sử-version) — không cần API riêng.

---

