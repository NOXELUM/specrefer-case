# Thay đổi API cho FE — 2026-10-18

Người viết: Huy (BE). Có 2 nhóm thay đổi, **cả hai đều có breaking change**:

1. Lọc theo `country` xuất phát khi phân công nhân sự / vehicle / provider.
2. 6 endpoint multipart chuyển sang JSON + presigned upload (`publicId`).

Mọi response vẫn dùng envelope cũ (`isSuccess`, `value`, `errorCode`, ...). Tên field là camelCase.

---

## 1. Lọc theo country xuất phát

Quy tắc: khi phân công cho một chặng (route / route plan / segment), FE lấy
`country` của điểm xuất phát (`fromLocation.country`, mã ISO-2 viết hoa như `FR`, `GB`)
và truyền vào query `country` của các danh sách dưới đây.

| Endpoint | Query mới | Ghi chú |
|---|---|---|
| `GET /api/v1/employees/assignable` | `country` | Dùng cho `role=DRIVER` / `ESCORT` (và các role khác nếu cần). |
| `GET /api/v1/vehicles` | `country` | Lọc theo nước xe đang hoạt động. |
| `GET /api/v1/transport-providers` | `country` | Lọc theo nước của provider. |

- `country` không phân biệt hoa/thường, tự trim. Sai định dạng (không phải 2 chữ cái, ví dụ `France`) → **400 `INVALID_COUNTRY`** (riêng vehicles/providers trả 400 `VALIDATION_ERROR` với lỗi tại field `country`).
- Không truyền `country` → hành vi cũ (không lọc).
- **Bản ghi chưa có country (null) bị loại khỏi kết quả khi có lọc.** Cần backfill dữ liệu; FE nên hiển thị thông báo "chưa có nhân sự/phương tiện ở nước này" thay vì coi là lỗi.
- Ví dụ: đang phân công chặng B → C, B ở Pháp: `GET /api/v1/employees/assignable?role=DRIVER&availableFrom=...&availableTo=...&country=FR`.

### Field `country` mới trong response

| Response | Field |
|---|---|
| `EmployeeBrief` (assignable, phase 1, driver/escort của segment trong `GET /transport-plans/{id}/assignments` và assign/replace) | `country` (string \| null) |
| Vehicle (list, detail, create) | `country` (string \| null) |
| Employee detail (`GET /employees/{id}`) | `country` (string \| null) |
| Transport provider | `country` — đã có từ trước |

### Field `country` mới trong request

| Endpoint | Field |
|---|---|
| `POST /api/v1/vehicles`, `PUT /api/v1/vehicles/{id}` | `country` (ISO-2, tuỳ chọn). PUT thay toàn bộ nên **bỏ trống = xoá giá trị cũ**: FE phải gửi lại `country` hiện có. |
| `POST /api/v1/employees`, `PATCH /api/v1/employees/{id}` | `country` (ISO-2, tuỳ chọn). Gửi chuỗi rỗng = xoá. |
| `PATCH /api/v1/accounts/me` | Với **employee**, `country` phải là ISO-2 (lưu viết hoa). Customer vẫn nhập tự do. |
| Transport provider create/update | `country` nay bắt buộc đúng ISO-2 (trước đây text tự do) — sai trả 400. |

FE nên dùng dropdown mã quốc gia thay vì ô nhập tự do cho các field này.

---

## 2. Upload file: chuyển từ multipart sang presigned `publicId`

6 endpoint dưới đây **không còn nhận `multipart/form-data`** (gửi multipart → **415**). Body là JSON,
file được thay bằng `{ "publicId": "..." }`.

### Quy trình upload (dùng `shared/utils/presigned` hiện có)

1. `POST /api/v1/uploads/signature` với `{ entity, contentType, sizeBytes }`.
2. Upload thẳng lên Cloudinary bằng `upload.url` + `upload.params` (FormData) — util đã làm.
3. `POST /api/v1/uploads/confirm` với `{ publicId }` — util đã làm.
4. Gửi `publicId` nhận được vào endpoint nghiệp vụ.

**Việc FE cần làm:** thêm `"avatar"` vào `PRESIGNED_UPLOAD_ENTITIES` (`types.ts`) — hiện chỉ có `"attachment"`.

> **Cập nhật 26/10/2026:** mọi upload (avatar, proof/decision của authority, ảnh, giấy tờ) nay có cùng giới hạn **≤ 10 MB**. Các số 2 MB và 5 MB trong bảng và đoạn lưu ý dưới đây là trước khi đồng bộ; chữ ký handover vẫn ≤ 200 KB.

| Mục đích | `entity` | `contentType` | Giới hạn |
|---|---|---|---|
| Avatar | `avatar` | `image/jpeg`, `image/png` | ≤ 2 MB |
| Chữ ký handover | `attachment` | `image/png` | PNG hợp lệ, ≤ 200 KB |
| Proof / decision của authority | `attachment` | `application/pdf`, `image/jpeg`, `image/png` | ≤ **2 MB** |

Lưu ý: `/uploads/signature` cho phép `attachment` tới 5 MB, nhưng proof/decision của authority bị BE
giới hạn **2 MB** (đúng như trước). FE nên chặn > 2 MB ngay từ client để tránh upload xong mới bị từ chối
(`413 FILE_TOO_LARGE`).

Avatar là ảnh **public** (URL dùng thẳng trong `<img>`, không hết hạn). Các file còn lại là **private**:
xem mục "URL đã ký" bên dưới.

### 2.1 `PATCH /api/v1/accounts/me` — avatar

Trước: multipart, field file `avatar`. Nay: JSON.

```json
{
  "fullName": "Nguyen A",
  "phone": "0900000000",
  "country": "FR",
  "avatar": { "publicId": "avatars/<accountId>/<guid>" }
}
```

Chỉ các field có gửi mới được cập nhật. Không gửi `avatar` = giữ avatar cũ.
Lỗi: `INVALID_PUBLIC_ID` (400), `UPLOAD_NOT_FOUND` (404), `FILE_TOO_LARGE` (413), `INVALID_FILE_TYPE` /
`INVALID_FILE` (400), `INVALID_COUNTRY` (400).

### 2.2 `POST /api/v1/compliance-dossiers/{dossierId}/authority-submissions`

Trước: multipart, file `proofFile`. Nay: JSON, trả 201.

```json
{
  "authorityName": "DEFRA",
  "submissionReference": "REF-001",
  "submissionMethod": "ONLINE",
  "submittedAt": "2026-10-18T09:00:00Z",
  "isRequired": true,
  "decisionNote": null,
  "proofFile": { "publicId": "evidence/<accountId>/<guid>" }
}
```

Lỗi: `INVALID_FILE_TYPE` (thiếu `proofFile`), `FILE_TOO_LARGE` (413, > 2 MB), `INVALID_PUBLIC_ID`,
`UPLOAD_NOT_FOUND`, và các lỗi cũ (`DOSSIER_NOT_READY`, `DUPLICATE_SUBMISSION_REFERENCE`, ...).

### 2.3 `PATCH /api/v1/authority-submissions/{submissionId}/decision`

Trước: multipart, file `decisionFile`. Nay: JSON.

```json
{
  "decision": "APPROVED",
  "permitNumber": "PERMIT-1",
  "permitIssuedDate": "2026-10-18",
  "permitExpiryDate": "2027-10-18",
  "decisionNote": null,
  "rejectionReason": null,
  "revisionDueDate": null,
  "decisionFile": { "publicId": "evidence/<accountId>/<guid>" }
}
```

Quy tắc cũ giữ nguyên: `APPROVED` cần `permitNumber`; `REJECTED` cần `rejectionReason`; `RETURNED` cần
`revisionDueDate`. Thiếu file → `DECISION_FILE_REQUIRED`.

### 2.4 `PATCH /api/v1/quarantine-proofs/{proofId}/finalize`

Endpoint này **không có file nào**, chỉ đổi `multipart/form-data` → JSON.

```json
{
  "action": "FINALIZE",
  "officialVetName": "Dr. X",
  "bcpReceiptNo": "R-123",
  "status": "PASSED",
  "conditions": null,
  "microchipChecklist": "[...]",
  "rejectionReason": null
}
```

(`action` là `FINALIZE` hoặc `REJECT_PROOF`; `status` và ý nghĩa các field giữ nguyên như trước; `microchipChecklist` vẫn là **chuỗi JSON**.)

### 2.5 `PATCH /api/v1/customs-clearance-proofs/{proofId}/finalize`

Cũng không có file, chỉ đổi sang JSON.

```json
{
  "action": "FINALIZE",
  "mrnNumber": "...",
  "customsLane": "GREEN",
  "ataCarnetExpiryDate": "2027-01-01",
  "status": "CLEARED",
  "verificationNote": null,
  "rejectionReason": null
}
```

### 2.6 `POST /api/v1/handover-records/{handoverRecordId}/complete`

Trước: multipart, file `senderSignature`, `receiverSignature`. Nay: JSON.

```json
{
  "lastUpdatedAt": "2026-10-18T09:00:00Z",
  "horseConditionNote": "Healthy",
  "documentHandoverNote": "Passports checked",
  "equipmentHandoverNote": "All equipment checked",
  "discrepancyNote": null,
  "locationName": null,
  "address": null,
  "country": null,
  "fromPartyName": null,
  "fromContactName": null,
  "fromContactPhone": null,
  "toPartyName": null,
  "toContactName": null,
  "toContactPhone": null,
  "senderSignature": { "publicId": "evidence/<accountId>/<guid>" },
  "receiverSignature": { "publicId": "evidence/<accountId>/<guid>" }
}
```

Chữ ký phải là PNG thật (BE kiểm tra lại nội dung), ≤ 200 KB; hai chữ ký phải là hai lần upload riêng.
Lỗi: `SIGNATURE_REQUIRED` (thiếu publicId), `INVALID_IMAGE` (không phải PNG hợp lệ / quá 200 KB),
`HANDOVER_MODIFIED`, `INVALID_HANDOVER_STATUS`, ...

### URL đã ký (private) — response đổi

Các URL file dưới đây nay là **URL ký có hạn 5 phút** (trước đây là URL public cố định):

- `GET /api/v1/compliance-dossiers/{id}/authority-submissions` → `evidenceFiles[].fileUrl`
- Handover detail (`senderSignatureUrl`, `receiverSignatureUrl`) ở mọi endpoint trả handover record.

FE **không cache lâu** các URL này; khi hết hạn thì gọi lại API để lấy URL mới. Dữ liệu cũ (file upload trước
đợt này) vẫn trả URL public như cũ, nên FE không được giả định mọi URL đều có hạn.

### Khác biệt `/uploads/confirm`

`POST /api/v1/uploads/confirm` nay nhận cả `publicId` bắt đầu bằng `avatars/`. Với avatar, `fileUrl` là URL
public và vẫn dùng được trực tiếp.

---

## 3. Checklist FE

- [ ] `types.ts` presigned: thêm `"avatar"` vào `PRESIGNED_UPLOAD_ENTITIES`.
- [ ] Profile: gửi JSON, `avatar: { publicId }` thay cho file; country của employee dùng dropdown ISO-2.
- [ ] Authority submission & decision: upload file trước, gửi `proofFile` / `decisionFile` = `{ publicId }`; chặn > 2 MB.
- [ ] Quarantine / customs finalize: đổi từ `FormData` sang JSON.
- [ ] Handover complete: upload 2 chữ ký PNG, gửi JSON với `senderSignature` / `receiverSignature`.
- [ ] Hiển thị file private bằng URL ký; xử lý hết hạn (gọi lại API).
- [ ] Phân công driver/escort: truyền `country=<fromLocation.country>` vào `employees/assignable`.
- [ ] Chọn vehicle / provider: truyền `country=<fromLocation.country>` vào `vehicles` / `transport-providers`.
- [ ] Form vehicle: thêm field `country`; khi PUT phải gửi lại giá trị hiện có.
- [ ] Form employee (LM): thêm field `country`.
- [ ] Xử lý trạng thái rỗng khi lọc theo country không có kết quả.
