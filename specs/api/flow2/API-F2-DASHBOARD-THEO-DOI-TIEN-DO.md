---
id: API-F2-DASHBOARD-THEO-DOI-TIEN-DO
links:
  required_by:
    - ref: UC-38
      why: "K1/K2 tổng hợp tiến độ hồ sơ"
---
# API-F2-DASHBOARD-THEO-DOI-TIEN-DO: 14. Dashboard theo dõi tiến độ (UC-38)
Nguồn: archive/split-sources/api/flow2.md:1662-1738
Mã endpoint: K1, K2
## 14. Dashboard theo dõi tiến độ (UC-38)

| #      | API                                        | Method & Endpoint                     | Auth | Role |
| ------- | --------------------------------------------- | ---------------------------------------- | ---- | ---- |
| **K1** | [Dashboard CDos](#k1-dashboard-cdos)         | `GET /compliance-dossiers/dashboard`   | 🔒   | TS, LM |
| **K2** | [Export báo cáo](#k2-export-báo-cáo)        | `GET /compliance-dossiers/dashboard/export` | 🔒   | TS, LM |

### K1. Dashboard CDos

`GET /api/v1/compliance-dossiers/dashboard?pageIndex=1&pageSize=20&status=IN_PREPARATION&hasUrgentRisk=true&isInternational=true&sortBy=requestedDepartureDate:asc`

| Query        | Type   | Bắt buộc | Mô tả                                                              |
| -------------- | ------ | -------- | ---------------------------------------------------------------------- |
| `status`     | string | No       | `ComplianceDossierStatus`                                            |
| `hasUrgentRisk` | boolean | No    | `true` = khởi hành ≤ 7 ngày và `progressPercent < 100`; là giá trị BE suy ra, không phải enum |
| `isInternational` | boolean | No | So sánh `originCountry`/`destinationCountry` của Booking; không phải enum `routeType` |
| `sortBy`     | string | No       | `requestedDepartureDate:asc` (mặc định), `requestedDepartureDate:desc`, `progressPercent:asc|desc`, `status:asc|desc` |
| `search`     | string | No       | Tìm theo `bookingCode`/`dossierCode`/`customerName`                  |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Dashboard retrieved successfully",
  "value": {
    "kpi": {
      "totalActive": 42,
      "readyForDeparture": 10,
      "actionRequired": 6,
      "submittedToAuthorities": 15,
      "urgentRisk": 3
    },
    "items": [
      {
        "complianceDossierId": 501,
        "dossierCode": "CD-20260925-7731",
        "dossierType": "MAIN",
        "bookingCode": "REQ-20260925-1002",
        "customerName": "Nguyễn Minh Khang",
        "originCountry": "GB",
        "destinationCountry": "FR",
        "requestedDepartureDate": "2026-10-02",
        "progressPercent": 62.5,
        "status": "IN_PREPARATION",
        "isUrgentRisk": true
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

Mỗi dòng của `items` là **một CDos** (Booking có CDos `EXTRA` sẽ có hai dòng, phân biệt bằng `dossierType`).

Không có kết quả khớp filter: `value.items = []` (EXC-01, FE tự hiện thông báo + nút Reset Filters, không cần errorCode riêng).

### K2. Export báo cáo

`GET /api/v1/compliance-dossiers/dashboard/export?format=xlsx&...` (giữ nguyên toàn bộ query filter của K1)

| Query    | Type   | Bắt buộc | Mô tả              |
| ---------- | ------ | -------- | ---------------------- |
| `format` | string | Yes      | `xlsx` \| `pdf`      |

**`200 OK`** — response là file binary (`Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` hoặc `application/pdf`), không theo envelope JSON chuẩn.

| HTTP | errorCode | Message |
| ---- | --------- | ------- |
| 400  | `INVALID_EXPORT_FORMAT` | format must be xlsx or pdf |

---

