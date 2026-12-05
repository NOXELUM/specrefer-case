---
id: API-F2-DOSSIERTEMPLATE
links:
  required_by:
    - ref: UC-23
      why: "T1–T6 quản lý bộ mẫu hồ sơ"
    - ref: UC-24
      why: "T1 gợi ý bộ mẫu theo tuyến Booking"
---
# API-F2-DOSSIERTEMPLATE: 4. DossierTemplate (UC-23)
Nguồn: archive/split-sources/api/flow2.md:317-522
Mã endpoint: T1, T2, T3, T4, T5, T6
## 4. DossierTemplate (UC-23)

| #      | API                                                | Method & Endpoint                       | Auth | Role |
| ------- | ----------------------------------------------------- | ------------------------------------------ | ---- | ---- |
| **T1** | [Danh sách DT](#t1-danh-sách-dt)                    | `GET /dossier-templates`                 | 🔒   | TS, LM |
| **T2** | [Chi tiết DT (kèm DTI)](#t2-chi-tiết-dt-kèm-dti)   | `GET /dossier-templates/{templateId}`    | 🔒   | TS, LM |
| **T3** | [Tạo DT](#t3-tạo-dt)                                | `POST /dossier-templates`                | 🔒   | TS   |
| **T4** | [Sửa DT (kèm DTI)](#t4-sửa-dt-kèm-dti)             | `PUT /dossier-templates/{templateId}`    | 🔒   | TS   |
| **T5** | [Đổi trạng thái DT](#t5-đổi-trạng-thái-dt)         | `PATCH /dossier-templates/{templateId}/status` | 🔒   | TS   |
| **T6** | [Xoá DT](#t6-xoá-dt)                                | `DELETE /dossier-templates/{templateId}` | 🔒   | TS   |

> DTI (`DossierTemplateItem`) được quản lý **inline** trong body của T3/T4 (mảng `items`), không có API riêng — đúng thiết kế "bảng inline" ở `screen/flow2-screen-data-llm-only` mục 4.2.

### T1. Danh sách DT

Danh sách quản trị thông thường:

`GET /api/v1/dossier-templates?pageIndex=1&pageSize=20&status=ACTIVE&country=GB&search=UK-EU`

Danh sách gợi ý cho `SCR-F2-007`/UC-24:

`GET /api/v1/dossier-templates?pageIndex=1&pageSize=20&bookingId=e1ce73bd-d58a-432f-95c4-20e1a23cf245&sortBy=recommendation:desc`

- `bookingId` là query có điều kiện dùng khi Apply Template. BE resolve Booking/Transport/Route để lấy `originCountry` và `destinationCountry`; FE không tự gửi hai country rời để tránh lệch dữ liệu Booking.
- BE join `DossierTemplateItem → ComplianceRequirement`, chỉ xét template `ACTIVE`, chưa hết hiệu lực và chưa soft-delete.
- Xếp hạng: khớp CR country với **cả hai** đầu tuyến → khớp **một** đầu tuyến → template chỉ gồm CR dùng chung → các template active còn lại.
- `ComplianceRequirement.country = null` nghĩa là dùng chung, vẫn hiển thị trong preview nhưng không được tính là một country match.
- `country` vẫn là filter một quốc gia cho màn hình quản trị UC-23; `bookingId` mới là chế độ recommendation của UC-24. Không thêm country trùng lặp vào `DossierTemplate`.

**Quy tắc chế độ gợi ý:**

- Khi có `bookingId`, chỉ TS được gọi (vai trò khác trả `403`). Booking phải `APPROVED` (`404 BOOKING_NOT_FOUND`, `409 BOOKING_NOT_APPROVED`). Chỉ trả các template **áp dụng được**: `ACTIVE`, còn hiệu lực, chưa xóa, có ít nhất 1 item và mọi yêu cầu trong template đều `ACTIVE`. `status` bị bỏ qua ở chế độ này. `sortBy=recommendation:desc` mà thiếu `bookingId` trả `400`.
- BE đổi tên nước của booking sang mã ISO (27 nước EU và `GB`; booking cũng có thể lưu sẵn mã). Mỗi đầu tuyến có "nhãn": mã nước, thêm `EU` nếu là nước thành viên EU. Một yêu cầu có `country` thì áp dụng cho đầu tuyến nào có nhãn đó. Ví dụ Pháp có nhãn `FR` và `EU`; Anh chỉ có `GB`.
- Nhóm xếp hạng (nhóm nhỏ xếp trước; cùng nhóm thì khớp nhiều nước hơn, rồi `updatedAt` mới hơn, rồi `templateCode`):
  1. Mọi yêu cầu có nước đều nằm trên tuyến, và khớp **cả hai** đầu tuyến.
  2. Mọi yêu cầu có nước đều nằm trên tuyến, và khớp **một** đầu tuyến.
  3. Template chỉ gồm yêu cầu dùng chung (`country = null`).
  4. Còn lại: template có yêu cầu của nước **không nằm trên tuyến** (ví dụ item `GB` cho chuyến Pháp sang Đức), hoặc không khớp nước nào.
- `isRecommended = true` chỉ cho template xếp hạng 1 và chỉ khi thuộc nhóm 1 hoặc 2. `recommendationRank` là thứ hạng toàn bộ kết quả, trước khi phân trang. `matchedCountries` là các nhãn nước của yêu cầu khớp tuyến (ví dụ `["EU","GB"]`).
- Chưa phân biệt chiều đi: template "EU sang GB" và chuyến "GB sang EU" khớp như nhau, vì `DossierTemplate` không có trường nước (xem ghi chú ở trên).
- Không có `bookingId` thì response giữ nguyên, không có bốn trường gợi ý.

**`200 OK`** — mỗi item: `dossierTemplateId`, `templateCode`, `templateName`, `versionNo`, `status`, `effectiveFrom`, `effectiveTo`, `itemCount`, `updatedAt`. Khi có `bookingId`, trả thêm `isRecommended`, `recommendationRank`, `matchedCountries`, `recommendationReason`:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "DossierTemplates retrieved successfully",
  "value": {
    "items": [
      {
        "dossierTemplateId": "7b0e3a52-1f04-4d6c-9a2e-5c8d1e4f6a10",
        "templateCode": "DT-UK-EU-01",
        "templateName": "UK-to-EU Cross-Border Racehorse Master Template",
        "versionNo": 2,
        "status": "ACTIVE",
        "effectiveFrom": "2026-01-01",
        "effectiveTo": null,
        "itemCount": 9,
        "updatedAt": "2026-09-20T03:00:00Z",
        "isRecommended": true,
        "recommendationRank": 1,
        "matchedCountries": ["GB", "FR"],
        "recommendationReason": "Requirements in this template match both GB and FR on the booking route"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

Query bổ sung của T1: `status` (`DRAFT` \| `ACTIVE` \| `INACTIVE`), `country`, `search` (theo `templateCode`/`templateName`), `bookingId`, `sortBy` (`updatedAt:desc` mặc định, `templateName:asc\|desc`, `recommendation:desc` — chỉ hợp lệ khi có `bookingId`).

### T2. Chi tiết DT (kèm DTI)

`GET /api/v1/dossier-templates/{templateId}`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "DossierTemplate retrieved successfully",
  "value": {
    "dossierTemplateId": 3,
    "templateCode": "DT-UK-EU-01",
    "templateName": "UK-to-EU Cross-Border Racehorse Master Template",
    "description": "...",
    "versionNo": 2,
    "status": "ACTIVE",
    "effectiveFrom": "2026-01-01",
    "effectiveTo": null,
    "isReferenced": true,
    "referenceCount": { "complianceDossierCount": 5 },
    "items": [
      {
        "dossierTemplateItemId": 21,
        "complianceRequirementId": 12,
        "requirementName": "Export Health Certificate (EHC)",
        "sequenceNo": 1,
        "isMandatory": true,
        "appliesPerHorse": true,
        "instruction": "Nộp bản scan màu, còn hiệu lực tại ngày khởi hành"
      }
    ]
  }
}
```

> `appliesPerHorse` (boolean, cột `DossierTemplateItem.applies_per_horse` đã có ở ERD V7): khi Apply Template (Mục 5), `true` → BE nhân DR cho từng ngựa của Booking; `false` → 1 DR chung cả chuyến.

### T3. Tạo DT

`POST /api/v1/dossier-templates`

| Field                  | Type   | Bắt buộc | Mô tả                                       |
| ----------------------- | ------ | -------- | --------------------------------------------- |
| `templateCode`         | string | Yes      | Unique                                        |
| `templateName`         | string | Yes      |                                                |
| `description`          | string | No       |                                                |
| `status`               | string | No       | `DRAFT` \| `ACTIVE`, mặc định `DRAFT`      |
| `effectiveFrom`        | date   | No       |                                                |
| `effectiveTo`          | date   | No       |                                                |
| `items`                | array  | Yes      | Tối thiểu 1 phần tử                          |
| `items[].complianceRequirementId` | number | Yes | Phải đang `ACTIVE`                        |
| `items[].sequenceNo`   | number | Yes      | Duy nhất trong template                      |
| `items[].isMandatory`  | boolean| Yes      |                                                |
| `items[].appliesPerHorse` | boolean | No   | Mặc định `false` (xem T2)                    |
| `items[].instruction`  | string | No       |                                                |

**`201 Created`** → `value: { dossierTemplateId, templateCode }`

| HTTP | errorCode                 | Message                                                                                          |
| ---- | --------------------------- | ---------------------------------------------------------------------------------------------------- |
| 400  | `TEMPLATE_NEEDS_ONE_ITEM` | A DossierTemplate must contain at least 1 DossierTemplateItem                                     |
| 400  | `DTI_DUPLICATE`           | Duplicate ComplianceRequirement or Sequence Number detected in the same template                  |
| 409  | `DUPLICATE_TEMPLATE_CODE`| Template code already exists                                                                       |

### T4. Sửa DT (kèm DTI)

`PUT /api/v1/dossier-templates/{templateId}` — body giống T3, `items` gửi lại **toàn bộ danh sách** (BE tính diff: thêm mới/xoá/update `sequenceNo`), `versionNo` server tự tăng.

```json
{
  "templateName": "UK-to-EU Cross-Border Racehorse Master Template",
  "description": "...",
  "status": "ACTIVE",
  "effectiveFrom": "2026-01-01",
  "effectiveTo": null,
  "items": [
    { "complianceRequirementId": 12, "sequenceNo": 1, "isMandatory": true, "appliesPerHorse": true, "instruction": "Nộp bản scan màu" },
    { "complianceRequirementId": 31, "sequenceNo": 2, "isMandatory": false, "appliesPerHorse": false, "instruction": null }
  ]
}
```

`templateCode` sửa được như các field khác; nếu đổi thì vẫn phải unique (`409 DUPLICATE_TEMPLATE_CODE`).

**`200 OK`** → `value: { "dossierTemplateId": 3, "templateCode": "DT-UK-EU-01", "versionNo": 3 }`, message `"DossierTemplate updated successfully"`.

Chặn sửa nếu `isReferenced = true` (R3):

| HTTP | errorCode | Message |
| ---- | --------- | ------- |
| 409  | `TEMPLATE_IN_USE` | This DossierTemplate is already used by N ComplianceDossier(s) and cannot be edited (`value.referenceCount.complianceDossierCount`) |
| 400  | `TEMPLATE_NEEDS_ONE_ITEM` / `DTI_DUPLICATE` | Như T3 |

### T5. Đổi trạng thái DT

`PATCH /api/v1/dossier-templates/{templateId}/status`

```json
{ "status": "ACTIVE" }
```

Chuyển sang `ACTIVE` yêu cầu: đã có ≥ 1 DTI, `effectiveFrom`/`effectiveTo` hợp lệ (UC-23 ALT-01 bước 3).

**`200 OK`**

```json
{ "isSuccess": true, "code": 200, "message": "DossierTemplate status updated successfully", "value": { "dossierTemplateId": 3, "status": "ACTIVE" } }
```

| HTTP | errorCode                | Message                                                              |
| ---- | -------------------------- | ------------------------------------------------------------------------ |
| 400  | `TEMPLATE_NOT_ACTIVATABLE`| Template must have at least 1 item and valid effective dates to activate |

### T6. Xoá DT

Soft delete (R2), chặn nếu `isReferenced = true` (UC-23 EXC-04): `409 TEMPLATE_IN_USE` kèm số lượng `ComplianceDossier` tham chiếu (`value.referenceCount.complianceDossierCount`).

`DELETE /api/v1/dossier-templates/{templateId}`

**`200 OK`**

```json
{ "isSuccess": true, "code": 200, "message": "DossierTemplate deleted successfully", "value": null }
```

---

