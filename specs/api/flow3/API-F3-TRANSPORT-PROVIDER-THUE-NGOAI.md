---
id: API-F3-TRANSPORT-PROVIDER-THUE-NGOAI
links:
  required_by:
    - ref: UC-51
      why: "API PV1–PV6: quản lý đối tác vận chuyển"
    - ref: UC-52
      why: "API OS1: gán hoặc gỡ thuê ngoài cho chặng"
---
# API-F3-TRANSPORT-PROVIDER-THUE-NGOAI: 7. Transport Provider (UC-51) & thuê ngoài (UC-52)
Nguồn: archive/split-sources/api/flow3.md:1028-1319
Mã endpoint: PV1, PV2, PV3, PV4, PV5, PV6, OS1
## 7. Transport Provider (UC-51) & thuê ngoài (UC-52)

| #   | API                           | Method & Endpoint                                                        | Role                                    |
| --- | ----------------------------- | ------------------------------------------------------------------------ | --------------------------------------- |
| PV1 | Danh sách provider            | `GET /transport-providers`                                               | LM; RC (chỉ đọc, để chọn khi lập route) |
| PV2 | Chi tiết provider             | `GET /transport-providers/{providerId}`                                  | LM, RC                                  |
| PV3 | Thêm provider                 | `POST /transport-providers`                                              | LM                                      |
| PV4 | Sửa provider                  | `PUT /transport-providers/{providerId}`                                  | LM                                      |
| PV5 | Đổi trạng thái                | `PATCH /transport-providers/{providerId}/status`                         | LM                                      |
| PV6 | Xóa mềm                       | `DELETE /transport-providers/{providerId}`                               | LM                                      |
| OS1 | Gán / gỡ thuê ngoài cho chặng | `PUT /route-plans/{routePlanId}/segments/{routePlanRouteId}/outsourcing` | LM                                      |

**Lỗi dùng chung (PV):**

| HTTP | errorCode                  | Message                                                                         |
| ---- | -------------------------- | ------------------------------------------------------------------------------- |
| 404  | `PROVIDER_NOT_FOUND`       | Transport Provider not found                                                    |
| 409  | `TAX_CODE_DUPLICATED`      | Transport Provider with this Code / Tax ID already exists. (cho `taxCode`)      |
| 409  | `PROVIDER_MODIFIED`        | The provider was just modified. Please reload the page                          |

> Hệ thống chỉ quản lý **master** của provider; không có API/field cho tài xế hay phương tiện nội bộ của bên thứ 3 (UC-51 AC-002).

### PV1. Danh sách provider

`GET /api/v1/transport-providers?pageIndex=1&pageSize=20&status=ACTIVE&supportedMode=AIR&search=lufthansa&sortBy=providerName:asc`

| Query           | Type   | Bắt buộc | Mô tả                                                                    |
| --------------- | ------ | -------- | ------------------------------------------------------------------------ |
| `status`        | string | No       | `ACTIVE`, `INACTIVE`, `SUSPENDED`. RC chỉ nhận `ACTIVE` (bị ép)          |
| `supportedMode` | string | No       | `ROAD`, `SEA`, `AIR` — provider có chứa mode này                         |
| `search`        | string | No       | `providerCode`, `providerName`, `taxCode`                                |
| `sortBy`        | string | No       | `providerName`, `providerCode`, `createdAt`. Mặc định `providerName:asc` |

Chỉ trả bản ghi `is_deleted = false`.

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport providers retrieved successfully",
  "value": {
    "items": [
      {
        "transportProviderId": "uuid",
        "providerCode": "PRV-LUFTHANSA-01",
        "providerName": "Lufthansa Cargo",
        "status": "ACTIVE",
        "supportedModes": ["AIR"],
        "taxCode": "DE123456789",
        "contactName": "Operations",
        "phone": "<PHONE_4>",
        "email": "ops@example.com",
        "address": "Frankfurt",
        "country": "DE",
        "note": "IATA carrier",
        "createdAt": "2026-09-20T03:00:00Z",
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

### PV2. Chi tiết provider

`GET /api/v1/transport-providers/{providerId}`

**`200 OK`** — `value` là object [`Provider`](#33-provider) (cùng field như 1 phần tử `items` của PV1).

### PV3. Thêm provider

`POST /api/v1/transport-providers`

**Mã nhà cung cấp do BE sinh.** `providerCode` **không phải field của request**: FE không nhập, không gửi. BE tự sinh khi tạo (ví dụ `PRV-yyyyMMdd-0001`), duy nhất trên bản chưa xóa, trả trong response `201` và các API đọc. FE chỉ hiển thị, không phụ thuộc vào định dạng. Các mã trong ví dụ chỉ để minh họa.

| Field                                                              | Type     | Bắt buộc | Mô tả                                   |
| ------------------------------------------------------------------ | -------- | -------- | --------------------------------------- |
| `providerName`                                                     | string   | Yes      | ≤ 200                                   |
| `supportedModes`                                                   | string[] | Yes      | ≥ 1; `ROAD`, `SEA`, `AIR`               |
| `taxCode`                                                          | string   | Yes      | ≤ 100, duy nhất trên bản chưa xóa       |
| `contactName` / `phone` / `email` / `address` / `country` / `note` | string   | No       | `email` đúng định dạng                  |

```json
{
  "providerName": "Lufthansa Cargo",
  "supportedModes": ["AIR"],
  "taxCode": "DE123456789",
  "contactName": "Operations",
  "phone": "<PHONE_4>",
  "email": "ops@example.com",
  "address": "Frankfurt",
  "country": "DE",
  "note": "IATA carrier"
}
```

**`201 Created`** — mặc định `status = ACTIVE`, `is_deleted = false`.

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Transport provider created successfully",
  "value": {
    "transportProviderId": "uuid",
    "providerCode": "PRV-LUFTHANSA-01",
    "providerName": "Lufthansa Cargo",
    "status": "ACTIVE",
    "supportedModes": ["AIR"],
    "taxCode": "DE123456789",
    "contactName": "Operations",
    "phone": "<PHONE_4>",
    "email": "ops@example.com",
    "address": "Frankfurt",
    "country": "DE",
    "note": "IATA carrier",
    "createdAt": "2026-09-20T03:00:00Z",
    "updatedAt": "2026-09-20T03:00:00Z"
  }
}
```

Lỗi riêng: `409 TAX_CODE_DUPLICATED` (mã nhà cung cấp do BE sinh nên không còn lỗi trùng mã).

### PV4. Sửa provider

`PUT /api/v1/transport-providers/{providerId}` — `providerCode` **bất biến**, request **không có** field này (FE không gửi). Không đổi `status` ở đây (dùng PV5).

| Field                                                              | Type     | Bắt buộc | Mô tả                   |
| ------------------------------------------------------------------ | -------- | -------- | ----------------------- |
| `lastUpdatedAt`                                                    | string   | Yes      |                         |
| `providerName`                                                     | string   | Yes      |                         |
| `supportedModes`                                                   | string[] | Yes      | ≥ 1                     |
| `taxCode`                                                          | string   | Yes      | Kiểm tra unique nếu đổi |
| `contactName` / `phone` / `email` / `address` / `country` / `note` | string   | No       |                         |

```json
{
  "lastUpdatedAt": "2026-09-20T03:00:00Z",
  "providerName": "Lufthansa Cargo AG",
  "supportedModes": ["AIR", "ROAD"],
  "taxCode": "DE123456789",
  "contactName": "Operations Desk",
  "phone": "<PHONE_5>",
  "email": "ops@example.com",
  "address": "Frankfurt Airport",
  "country": "DE",
  "note": "IATA carrier, road feeder added"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport provider updated successfully",
  "value": {
    "transportProviderId": "uuid",
    "updatedAt": "2026-09-25T04:00:00Z"
  }
}
```

### PV5. Đổi trạng thái provider

`PATCH /api/v1/transport-providers/{providerId}/status`

```json
{ "status": "INACTIVE", "reason": "Contract ended" }
```

| Field    | Type   | Bắt buộc                     | Mô tả                             |
| -------- | ------ | ---------------------------- | --------------------------------- |
| `status` | string | Yes                          | `ACTIVE`, `INACTIVE`, `SUSPENDED` |
| `reason` | string | Yes khi `INACTIVE/SUSPENDED` |                                   |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Provider status updated successfully",
  "value": {
    "transportProviderId": "uuid",
    "status": "INACTIVE",
    "updatedAt": "2026-09-26T04:00:00Z"
  }
}
```

Provider `INACTIVE/SUSPENDED` bị ẩn khỏi danh sách chọn mới (PV1 cho RC, OS1) nhưng tham chiếu cũ giữ nguyên.

### PV6. Xóa mềm provider

`DELETE /api/v1/transport-providers/{providerId}` — đặt `is_deleted = true`, `deleted_at`, `deleted_by_account_id`. Không xóa tham chiếu lịch sử (UC-51 ALT-02). Provider đang gán cho chặng của route **chưa `COMPLETED/CANCELLED`** → `409 PROVIDER_IN_USE`.

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport provider deleted successfully",
  "value": null
}
```

| HTTP | errorCode         | Message                                                                        |
| ---- | ----------------- | ------------------------------------------------------------------------------ |
| 409  | `PROVIDER_IN_USE` | The provider is assigned to route segments that are not completed or cancelled |

### OS1. Gán / gỡ thuê ngoài cho chặng

UC-52. Chỉ ghi `transport_provider_id` (và `note`) trên `RoutePlanRoute`. DB V7 không có `service_type`/`provider_reference`: số chuyến bay / AWB / mã booking dịch vụ thuê ngoài ghi vào `note`. Chặng thuê ngoài **không** có Driver/Escort/Vehicle: nếu chặng đang có sẽ bị **gỡ** (response trả `clearedPersonnel`/`clearedVehicles`).

`PUT /api/v1/route-plans/{routePlanId}/segments/{routePlanRouteId}/outsourcing`

Chỉ khi RoutePlan `status = DRAFT`; sau `CONFIRMED` không còn sửa chặng (đổi khi đang chạy: UC-58, mục 12; RoutePlan RETURN đã `CONFIRMED` gán provider qua EC3) → `409 ROUTE_LOCKED`. Không đổi status route.

| Field                 | Type    | Bắt buộc                | Mô tả                                                              |
| --------------------- | ------- | ----------------------- | ------------------------------------------------------------------ |
| `lastUpdatedAt`       | string  | Yes                     | `updatedAt` của RoutePlan                                          |
| `outsourced`          | boolean | Yes                     | `true` = thuê ngoài; `false` = chuyển về nội bộ                    |
| `transportProviderId` | uuid    | Khi `outsourced = true` | Provider `ACTIVE`, `supportedModes` chứa `transportMode` của chặng |
| `note`                | string  | No                      | Số chuyến bay / AWB / mã booking dịch vụ thuê ngoài (UC-52 bước 6) |

```json
{
  "lastUpdatedAt": "2026-10-08T08:00:00Z",
  "outsourced": true,
  "transportProviderId": "uuid",
  "note": "Lufthansa Cargo CDG-LHR"
}
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Outsourcing assigned successfully",
  "value": {
    "routePlanId": "uuid",
    "routePlanStatus": "DRAFT",
    "segment": {
      "routePlanRouteId": "uuid",
      "sequenceNo": 2,
      "isOutsourced": true,
      "vehicles": [],
      "outsourcing": {
        "provider": {
          "transportProviderId": "uuid",
          "providerCode": "PRV-LUFTHANSA-01",
          "providerName": "Lufthansa Cargo",
          "status": "ACTIVE",
          "supportedModes": ["AIR"]
        }
      },
      "driver": null,
      "escort": null,
      "note": "Lufthansa Cargo CDG-LHR"
    },
    "clearedPersonnel": false,
    "clearedVehicles": false,
    "updatedAt": "2026-10-08T09:00:00Z"
  }
}
```

Gỡ về nội bộ: body `{ "lastUpdatedAt": "…", "outsourced": false }` → `isOutsourced: false`, `outsourcing: null`; hệ thống bật lại yêu cầu gán Driver/Escort ở [PS3](#ps3-phân-công-đợt-2-lần-đầu-cả-route).

| HTTP | errorCode                                    | Message                                                               |
| ---- | -------------------------------------------- | --------------------------------------------------------------------- |
| 400  | `PROVIDER_REQUIRED`                          | Please select a valid Transport Provider for this outsourced segment. |
| 404  | `ROUTE_PLAN_NOT_FOUND` / `SEGMENT_NOT_FOUND` | Route Plan / Segment not found                                        |
| 409  | `ROUTE_LOCKED`                               | The route plan can no longer be modified (use emergency change)       |
| 409  | `ROUTE_PLAN_MODIFIED`                        | The route plan was just modified. Please reload the page              |
| 409  | `PROVIDER_INACTIVE`                          | Provider is not ACTIVE                                                |
| 422  | `PROVIDER_MODE_MISMATCH`                     | The provider does not support the transport mode of this segment      |

---

