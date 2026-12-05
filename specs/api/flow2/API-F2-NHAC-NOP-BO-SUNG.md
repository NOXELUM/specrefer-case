---
id: API-F2-NHAC-NOP-BO-SUNG
links:
  required_by:
    - ref: UC-31
      why: "V5 nhắc nộp giấy tờ còn thiếu"
---
# API-F2-NHAC-NOP-BO-SUNG: 10. Nhắc nộp bổ sung (UC-31)
Nguồn: archive/split-sources/api/flow2.md:1185-1219
Mã endpoint: V5
## 10. Nhắc nộp bổ sung (UC-31)

| #      | API                                      | Method & Endpoint                                       | Auth | Role |
| ------- | ------------------------------------------- | ----------------------------------------------------------- | ---- | ---- |
| **V5** | [Gửi nhắc nhở DR còn thiếu](#v5-gửi-nhắc-nhở-dr-còn-thiếu) | `POST /compliance-dossiers/{dossierId}/missing-document-reminders` | 🔒   | TS   |

`POST /api/v1/compliance-dossiers/{dossierId}/missing-document-reminders`

```json
{
  "dossierRequirementIds": [601, 602],
  "dueDate": "2026-10-10",
  "note": "Vui lòng nộp trước ngày khởi hành 2 tuần để kịp xử lý"
}
```

**Xử lý:** chỉ chấp nhận DR đang `status = PENDING` hoặc `REQUESTED` (đã `PROVIDED`/`SATISFIED` thì loại khỏi danh sách); DR được chọn chuyển `PENDING → REQUESTED` (R6); tạo `Notification` gộp (R17).

**`200 OK`**

```json
{ "isSuccess": true, "code": 200, "message": "Missing DossierRequirement reminder sent successfully", "value": { "remindedCount": 2 } }
```

| HTTP | errorCode          | Message                                                          |
| ---- | -------------------- | --------------------------------------------------------------------- |
| 400  | `NO_MISSING_DR`     | All selected DossierRequirements already have uploaded documents (EXC-01) |
| 409  | `DOSSIER_LOCKED`    | Cannot send reminders unless the ComplianceDossier is IN_PREPARATION       |

`dueDate` (tùy chọn ở request; trong DB `MissingDocumentReminder.due_date` là `not null` nên nếu TS bỏ trống, BE tự điền hạn mặc định theo ngày khởi hành dự kiến/hạn yêu cầu) được ghi vào `DossierRequirement.due_date` của các DR được nhắc; `note` (tùy chọn) đưa vào nội dung Notification/Email gửi Customer. DR không còn ở trạng thái `PENDING`/`REQUESTED` bị bỏ qua, `remindedCount` là số DR thực sự được nhắc.

> **UC-31 ALT-01** (cron job tự động nhắc theo lịch 21/60 ngày) là tác vụ nền (scheduler), không phải API do FE gọi — không đưa vào contract này, chỉ note để BE tạo background job riêng dùng lại đúng logic "chuyển `PENDING → REQUESTED`" ở trên.

---

