---
id: API-F2-KHOI-TAO-COMPLIANCEDOSSIER-TU-TEMPLATE
links:
  required_by:
    - ref: UC-24
      why: "D1/D2 khởi tạo hồ sơ từ mẫu"
---
# API-F2-KHOI-TAO-COMPLIANCEDOSSIER-TU-TEMPLATE: 5. Khởi tạo ComplianceDossier từ Template (UC-24)
Nguồn: archive/split-sources/api/flow2.md:523-655
Mã endpoint: D1, D2
## 5. Khởi tạo ComplianceDossier từ Template (UC-24)

| #      | API                                                                  | Method & Endpoint                                    | Auth | Role |
| ------- | ----------------------------------------------------------------------- | -------------------------------------------------------- | ---- | ---- |
| **D1** | [Kiểm tra CDos của Booking](#d1-kiểm-tra-cdos-của-booking)           | `GET /bookings/{bookingId}/compliance-dossier`         | 🔒   | CUS, TS, LM |
| **D2** | [Khởi tạo CDos từ Template / thủ công](#d2-khởi-tạo-cdos-từ-template--thủ-công) | `POST /transports/{transportId}/compliance-dossier`        | 🔒   | TS   |
| **D2I** | [Đồng bộ ngoại lệ Booking nội bộ](#d2i-đồng-bộ-ngoại-lệ-booking-nội-bộ) | `POST /internal/compliance-dossiers/sync-booking-status` | Service auth | Flow 1 |

> **D1 vẫn nhận `bookingId`; chỉ D2 nhận `transportId`.** D1 tra CDos theo Booking cho CUS/TS/LM. D2 Apply Template trên `Transport/TransportPlan` do LM đã lập và phân công TS. Một `Transport` có **tối đa hai** CDos: `MAIN` (D2 tạo) và `EXTRA` (hồ sơ bổ sung cho đoạn đường quay về, do BE tự tạo khi Flow 3 duyệt; xem `flow3.md` EC2/RP7); unique là `(transport_id, dossier_type)`. `TransportPlan.transport_id` trỏ về `Transport`. D2 luôn tạo `MAIN`. TS chỉ gọi D2 cho Transport có `TransportPlan.status = APPROVED` và được phân công đợt 1; sai → `403 FORBIDDEN`, chưa đạt điều kiện → `422 DEPOSIT_REQUIRED`.

### D1. Kiểm tra CDos của Booking

Dùng để FE biết hiển thị nút "Apply DossierTemplate" hay chuyển thẳng sang trang chi tiết CDos.

`GET /api/v1/bookings/{bookingId}/compliance-dossier`

**`200 OK`** (đã có CDos) — trả tóm tắt của CDos `MAIN`: `{ complianceDossierId, dossierCode, dossierType: "MAIN", status, ... }` (giữ các field tổng quan cũ) kèm `complianceDossiers[]` liệt kê mọi CDos của Booking: `[{ complianceDossierId, dossierCode, dossierType: "MAIN" | "EXTRA", status }]`. Customer không thấy CDos `DRAFT` (→ `404 DOSSIER_NOT_FOUND`).

**`404 NOT_FOUND`** (chưa có CDos) — UC-24 precondition / UC-26 EXC-02: `"ComplianceDossier has not been initialized. Waiting for transport booking approval."`

### D2. Khởi tạo CDos từ Template / thủ công

`POST /api/v1/transports/{transportId}/compliance-dossier`

| Field                        | Type    | Bắt buộc | Mô tả                                                                 |
| ------------------------------ | ------- | -------- | ------------------------------------------------------------------------ |
| `dossierTemplateId`          | uuid/number | No   | Bỏ trống = tạo thủ công (UC-24 ALT-01)                                |
| `selectedTemplateItemIds`    | array   | No*      | Danh sách UUID `dossierTemplateItemId` được tick chọn (nếu có `dossierTemplateId`) |
| `items`                      | array   | No*      | Mảng `{ complianceRequirementId, isMandatory, appliesPerHorse, instruction }`. Dùng khi không dùng template hoặc ghi đè/bổ sung yêu cầu (nếu gửi cả hai, `items` thắng). `manualRequirements` (kèm `dueDate`/`horseId`) chưa được BE hỗ trợ |

Từ template:

```json
{
  "dossierTemplateId": 3,
  "selectedTemplateItemIds": [21, 22, 24]
}
```

Tùy biến / Thủ công (gửi `items[]`):

```json
{
  "dossierTemplateId": 3,
  "items": [
    { "complianceRequirementId": 12, "isMandatory": true, "appliesPerHorse": true, "instruction": "Nộp bản scan màu" },
    { "complianceRequirementId": 31, "isMandatory": false, "appliesPerHorse": false, "instruction": null }
  ]
}
```

**Xử lý (theo `screen/flow2-screen-data-llm-only` mục 5.4, nhân bản theo ngựa — R11):**

1. Trong cùng transaction, resolve `transportId → Transport → Booking`, kiểm tra Booking đang `APPROVED` và TransportPlan đang `APPROVED`; sau đó `INSERT ComplianceDossier` (`dossierCode` tự sinh — R20, `status = DRAFT` — R5, `openedAt = now`). Thay đổi Booking hậu khởi tạo chỉ đi qua ngoại lệ hotline R16/D2I.
2. Với mỗi DTI được chọn: nếu `appliesPerHorse = false` → tạo 1 `DossierRequirement` (`horseId = null`); nếu `appliesPerHorse = true` → tạo 1 `DossierRequirement` cho **mỗi con ngựa** trong `BookingHorse` của booking đó (VD 5 ngựa × 5 DTI → 25 DR). Với `manualRequirements`, `horseId` do TS chỉ định (`null` = chung cả chuyến).
3. Copy `isMandatory`, `instruction` từ DTI sang DR; `dueDate` để trống (nếu từ template) hoặc lấy từ `manualRequirements[].dueDate`. `validUntil` do BE tính từ `ComplianceRequirement.validityPeriodDays` (chỉ khi `validityRequired = true`). ERD V7 không có `leadTimeDays`.
4. Trả về CDos vừa tạo + tổng số DR đã sinh.

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "ComplianceDossier initialized successfully. DossierRequirements generated for customer.",
  "value": {
    "complianceDossierId": 501,
    "dossierCode": "CD-20260925-7731",
    "dossierType": "MAIN",
    "status": "DRAFT",
    "generatedRequirementCount": 25
  }
}
```

| HTTP | errorCode                      | Message                                                                     |
| ---- | -------------------------------- | -------------------------------------------------------------------------------- |
| 409  | `BOOKING_NOT_APPROVED`         | ComplianceDossier can only be initialized for APPROVED transport bookings (EXC-01) |
| 409  | `DOSSIER_ALREADY_EXISTS`      | A ComplianceDossier already exists for this booking (EXC-02)             |
| 422  | `DEPOSIT_REQUIRED`            | The deposit must be paid (Transport Plan APPROVED) before a ComplianceDossier can be created |
| 400  | `TEMPLATE_OR_MANUAL_REQUIRED` | Provide either dossierTemplateId + selectedTemplateItemIds, or manualRequirements |
| 400  | `TEMPLATE_ITEM_INVALID` | A selected DossierTemplateItem does not belong to the given DossierTemplate, or the template is not ACTIVE |
| 400  | `REQUIREMENT_INACTIVE` | A referenced ComplianceRequirement is not ACTIVE |

**Chi tiết xử lý của D2**

- Endpoint: `POST /api/v1/transports/{transportId}/compliance-dossier` (xem trước: `POST /api/v1/transports/{transportId}/compliance-dossier/preview`). Id là UUID.
- Từ template: gửi `dossierTemplateId` và **một trong hai**:
  - `selectedTemplateItemIds`: mảng UUID của `DossierTemplateItem` được giữ lại. Id không thuộc template trả `400 TEMPLATE_ITEM_INVALID`. Mảng rỗng, id trùng hoặc id rỗng trả `400`.
  - `items`: mảng `{ complianceRequirementId, isMandatory, appliesPerHorse, instruction }`. Dùng khi cần ghi đè `isMandatory`/`instruction` hoặc thêm yêu cầu ngoài template. **Nếu gửi cả hai thì `items` được dùng, `selectedTemplateItemIds` bị bỏ qua.**
  - Không gửi cả hai: BE tạo **toàn bộ** item của template.
- Không có template: gửi `items`. `manualRequirements` (kèm `horseId`, `dueDate` cho từng ngựa) **chưa được BE hỗ trợ**; chưa có lộ trình đổi tương ứng.
- Response `201` trả thêm `generatedRequirementCount` (tổng số `DossierRequirement` đã sinh, ngựa nhân bản) và `requirements[]` (mỗi phần tử có `dossierRequirementId`, `complianceRequirementId`, `horseId`, `isMandatory`...). Xem trước (`/preview`) cũng trả `generatedRequirementCount`.

### D2I. Đồng bộ ngoại lệ Booking nội bộ

Flow 1 gọi endpoint này **sau khi đã commit** thay đổi Booking do quy trình hotline; FE không gọi trực tiếp. Cách Flow 1 nhận và phê duyệt yêu cầu hotline là trách nhiệm nội bộ của Flow 1.

`POST /api/v1/internal/compliance-dossiers/sync-booking-status`

```json
{
  "bookingId": 88,
  "bookingStatus": "CANCELLED",
  "reason": "Cancellation approved by Logistics Manager after customer hotline request",
  "occurredAt": "2026-09-29T03:20:00Z"
}
```

- `APPROVED`: giữ nguyên status CDos đang hoạt động.
- `CANCELLED`: chuyển CDos (`MAIN` và `EXTRA`) sang `CLOSED`, lưu `closedAt` và lý do, append `DOSSIER_STATUS_CHANGED`; trạng thái này khóa write vĩnh viễn. *(Không sử dụng trạng thái `DRAFT` trên Booking).*
- Không cập nhật từng DR sang một status giả như `DISABLED`; việc vô hiệu hóa được thực thi qua write guard của CDos/Booking để không phá enum DB.
- Tạo `Notification`/`AccountNotification` cho TS liên quan và phát tín hiệu real-time để FE reload CDos rồi hiển thị `SCR-F2-UX-009`.
- Booking chưa có CDos: trả `204 No Content`. Request lặp lại phải idempotent.

| Field | Type | Bắt buộc | Mô tả |
| ----- | ---- | -------- | ----- |
| `bookingId` | number | Yes | |
| `bookingStatus` | string | Yes | `APPROVED` \| `CANCELLED` |
| `reason` | string | No | Bắt buộc khi `CANCELLED` |
| `occurredAt` | timestamp | Yes | Dùng để bỏ qua request cũ hơn trạng thái đã đồng bộ |

**`200 OK`**

```json
{ "isSuccess": true, "code": 200, "message": "Booking status synchronized", "value": { "complianceDossierId": 501, "dossierStatus": "CLOSED", "writeLocked": true } }
```

| HTTP | errorCode | Message |
| ---- | --------- | ------- |
| 400  | `INVALID_BOOKING_STATUS` | Unsupported bookingStatus |
| 401/403 | `FORBIDDEN` | Service authentication failed |

