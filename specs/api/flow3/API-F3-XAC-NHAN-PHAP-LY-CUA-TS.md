---
id: API-F3-XAC-NHAN-PHAP-LY-CUA-TS
links:
  required_by:
    - ref: UC-49
      why: "API RP7: thẩm định pháp lý tuyến mới"
    - ref: UC-57
      why: "API RP7: thẩm định pháp lý thay cho phê duyệt"
    - ref: UC-47
      why: "API RP7: xác nhận BACKUP cùng PRIMARY hoặc riêng"
---
# API-F3-XAC-NHAN-PHAP-LY-CUA-TS: 10. Xác nhận pháp lý của TS (UC-43, UC-49)
Nguồn: archive/split-sources/api/flow3.md:2315-2415
Mã endpoint: RP7, RP8
## 10. Xác nhận pháp lý của TS (UC-43, UC-49)

| #   | API                           | Method & Endpoint                              | Role                |
| --- | ----------------------------- | ---------------------------------------------- | ------------------- |
| RP7 | TS xác nhận / từ chối pháp lý | `POST /route-plans/{routePlanId}/legal-review` | TS (được phân công) |
| RP8 | Đổi xe của Route Plan | `PATCH /route-plans/{routePlanId}/vehicles` | RC |

> Đã **bỏ** bước Manager duyệt/từ chối. Theo UC-43/46 và ERD V7, việc TS xác nhận khả thi chính là `CONFIRMED`, và `CONFIRMED` mở upload cho Customer + phân công đợt 2 . Kết quả thẩm định **không có bảng riêng** (C07): lưu ở audit và `ComplianceDossier`.

**Lỗi dùng chung:**

| HTTP | errorCode                   | Message                                                                                        |
| ---- | --------------------------- | ---------------------------------------------------------------------------------------------- |
| 404  | `ROUTE_PLAN_NOT_FOUND`      | Route Plan not found                                                                           |
| 409  | `INVALID_ROUTE_PLAN_STATUS` | This action cannot be performed while the route plan is in {status} status                     |
| 409  | `ROUTE_PLAN_MODIFIED`       | The route plan was just modified. Please reload the page                                       |
| 409  | `DOSSIER_NOT_INITIALIZED`   | Apply a Dossier Template (create the ComplianceDossier) before confirming the route plan (RP7) |
| 409  | `ROUTE_PLAN_NOT_SUBMITTED`  | The route plan has not been submitted for legal review                                         |

### RP7. TS xác nhận / từ chối tính khả thi pháp lý

UC-43 bước 7 và ALT-01; UC-49 bước 7. Chỉ khi `DRAFT`. Atomic (R14). Áp dụng cho RoutePlan PRIMARY, BACKUP và RETURN (nhánh RETURN ở cuối mục).

**Điều kiện đã gửi review (05/11/2026):** PRIMARY và BACKUP phải đã được gửi thì TS mới thẩm định được (`legalReviewRequested = true`; `legalReviewRequestedAt` là thời điểm gửi; `submittedForReviewAt` vẫn trả cùng giá trị để tương thích). Gửi bằng `action = SUBMIT_FOR_LEGAL_REVIEW` ở RP1/RP4 (cả hai đều báo và gửi email cho TS). Lưu nháp lại (`SAVE_DRAFT` ở RP4) **giữ nguyên** dấu đã gửi. Dấu chỉ bị xóa khi TS trả kết quả ở RP7: `isFeasible = true` (plan chuyển `CONFIRMED`, các BACKUP được tự xác nhận cũng về `legalReviewRequested = false`) hoặc `isFeasible = false` (plan vẫn `DRAFT`, RC sửa rồi gửi lại). Chưa gửi mà gọi RP7 thì `409 ROUTE_PLAN_NOT_SUBMITTED`. Đổi outsourcing (`PUT /route-plans/{routePlanId}/segments/{routePlanRouteId}/outsourcing`) không gửi review và không đổi dấu; response trả đúng giá trị hiện tại. `RETURN` đi theo luồng LM duyệt (EC2): RP1 chỉ `SAVE_DRAFT`, sau khi LM duyệt RC gửi bằng RP4, và RP7 không bắt `legalReviewRequested` cho RETURN. Hai field `legalReviewRequested` (boolean) và `legalReviewRequestedAt` (UTC hoặc `null`) có trong mọi response chứa Route Plan: RP1, RP2, RP3, RP4, RP7, đổi outsourcing, và Route Plan lồng trong Transport Plan và booking đã duyệt. Plan `DRAFT` có từ trước ngày 04/11/2026 được coi là chưa gửi.

`POST /api/v1/route-plans/{routePlanId}/legal-review`

| Field             | Type     | Bắt buộc                 | Mô tả                                                     |
| ----------------- | -------- | ------------------------ | --------------------------------------------------------- |
| `lastUpdatedAt`   | string   | Yes                      |                                                           |
| `isFeasible`      | boolean  | Yes                      | `true` = "xin được hết"                                   |
| `note`            | string   | Khi `isFeasible = false` | Lý do cụ thể (quốc gia/cửa khẩu không xin được giấy phép) |
| `blockedSegments` | number[] | No                       | `sequenceNo` các chặng có vấn đề                          |

```json
{
  "lastUpdatedAt": "2026-10-08T12:00:00Z",
  "isFeasible": true,
  "note": "All required permits are obtainable"
}
```

```json
{
  "lastUpdatedAt": "2026-10-08T12:00:00Z",
  "isFeasible": false,
  "note": "Calais BCP cannot be permitted due to local disease restriction",
  "blockedSegments": [1]
}
```

**`isFeasible = true`** — trong cùng transaction, theo loại RoutePlan: **PRIMARY:** `ComplianceDossier` `MAIN` `DRAFT → IN_PREPARATION` (**CDos phải tồn tại ở `DRAFT`**, chưa có → `409 DOSSIER_NOT_INITIALIZED`: TS cần Apply Template trước), RoutePlan `DRAFT → CONFIRMED`, **mọi RoutePlan `BACKUP` đang `DRAFT` của cùng TransportPlan cũng `DRAFT → CONFIRMED`** (không đụng CDos, không thẩm định riêng), mở upload cho Customer, mở phân công đợt 2 (PS3), gán xe `ASSIGNED` (R10), ghi `AuditDossier`, notify Customer ("Lộ trình di chuyển đã được xác nhận. Vui lòng tải lên các giấy tờ pháp lý theo yêu cầu."), RC và LM. **BACKUP** (gọi trực tiếp, khi BACKUP được lập sau lúc PRIMARY đã `CONFIRMED`): chỉ `DRAFT → CONFIRMED`, không đổi CDos, không mở upload, không mở phân công đợt 2. Response thêm `complianceDossier` (`{ complianceDossierId, dossierCode, dossierType, status }`; `null` với BACKUP) và `confirmedBackupRoutePlanIds` (mảng, luôn `[]` với BACKUP và RETURN).

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Route plan confirmed successfully",
  "value": {
    "routePlanId": "uuid",
    "status": "CONFIRMED",
    "legalReview": {
      "isFeasible": true,
      "note": "All required permits are obtainable",
      "blockedSegments": [],
      "reviewedBy": {
        "employeeId": "uuid",
        "employeeCode": "EMP-2026-021",
        "fullName": "Nguyen Van A",
        "role": "TRANSPORT_SPECIALIST"
      },
      "reviewedAt": "2026-10-09T08:00:00Z"
    },
    "complianceDossier": {
      "complianceDossierId": "uuid",
      "dossierCode": "CD-20261005-7731",
      "dossierType": "MAIN",
      "status": "IN_PREPARATION"
    },
    "confirmedBackupRoutePlanIds": ["uuid"],
    "customerUploadEnabled": true,
    "personnelAssignmentPhase2Enabled": true,
    "updatedAt": "2026-10-09T08:00:00Z"
  }
}
```

**`isFeasible = false`** — route **giữ `DRAFT`**, ghi `AuditDossier`, notify RC kèm `note` để chỉnh lộ trình (RP4). Response `status: "DRAFT"`, `legalReview.isFeasible: false`, `customerUploadEnabled: false`, `personnelAssignmentPhase2Enabled: false`.

| HTTP | errorCode          | Message                                      |
| ---- | ------------------ | -------------------------------------------- |
| 400  | `VALIDATION_ERROR` | `note` là bắt buộc khi `isFeasible = false`  |
| 403  | `FORBIDDEN`        | Chỉ TS được phân công vào Transport Plan này |
| 409  | `RETURN_NOT_APPROVED` | RoutePlan RETURN chưa được LM duyệt (chưa có hồ sơ `EXTRA`, EC2) |

**Nhánh RETURN (R17, mục 12.2 bước 4).** Chỉ khi LM đã duyệt ở EC2 (có hồ sơ `EXTRA` ở `DRAFT`), nếu không → `409 RETURN_NOT_APPROVED`. `isFeasible = true`: cùng transaction `EXTRA` `DRAFT → IN_PREPARATION` (**dừng ở đây**, không tự chạy tiếp: `EXTRA` đi đủ vòng đời), RoutePlan `DRAFT → CONFIRMED`. **Mở** upload cho Customer cho hồ sơ `EXTRA` (`customerUploadEnabled: true`) và thông báo Customer; **không** mở phân công đợt 2 (`personnelAssignmentPhase2Enabled: false`, Driver/Escort giữ nguyên). Thông báo LM (để gán xe/provider; kích hoạt bằng EC3 khi `EXTRA` đã `APPROVED`) và RC. `isFeasible = false` như trên: route giữ `DRAFT`, notify RC.

---

