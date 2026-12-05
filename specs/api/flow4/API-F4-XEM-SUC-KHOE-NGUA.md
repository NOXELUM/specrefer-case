---
id: API-F4-XEM-SUC-KHOE-NGUA
links:
  required_by:
    - ref: UC-67
      why: "API HH1–HH3: xem sức khỏe ngựa"
---
# API-F4-XEM-SUC-KHOE-NGUA: 5. Xem sức khỏe ngựa (UC-67)
Nguồn: archive/split-sources/api/flow4.md:814-969
Mã endpoint: HH1, HH2, HH3
## 5. Xem sức khỏe ngựa (UC-67)

| #   | API                                  | Method & Endpoint                                            | Role                      |
| --- | ------------------------------------ | ------------------------------------------------------------ | ------------------------- |
| HH1 | Tab 3: Accordion từng ngựa           | `GET /transports/{transportId}/horse-health`                 | LM, RC, TS, DRV, ESC, CUS |
| HH2 | Lịch sử kiểm tra của một ngựa        | `GET /transports/{transportId}/horses/{horseId}/health-logs` | như trên                  |
| HH3 | Chi tiết một lần kiểm tra            | `GET /horse-health-logs/{horseHealthLogId}`                  | như trên                  |

Lỗi dùng chung: lỗi Mục 4 (cho HH1, HH2); `404 HORSE_NOT_FOUND` khi `horseId` không thuộc Transport (HH2); `404 HEALTH_LOG_NOT_FOUND` (HH3, kể cả bản ghi của Transport mà Customer không sở hữu).

### HH1. Tab 3: Accordion từng ngựa

Screen §5. Một dòng mỗi ngựa của Transport (`BookingHorse`), kể cả ngựa chưa có bản ghi.

`GET /api/v1/transports/{transportId}/horse-health`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse health overview retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "transportId": "uuid",
    "transportStatus": "IN_TRANSIT",
    "currentEscort": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai", "role": "ESCORT", "phone": "<PHONE_7>" },
    "horses": [
      {
        "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012", "passportNumber": "826GB123456789" },
        "latestHealthStatus": "OBSERVATION_REQUIRED",
        "latestLog": {
          "horseHealthLogId": "uuid",
          "logType": "REST_STOP_CHECK",
          "healthStatus": "OBSERVATION_REQUIRED",
          "hydrationStatus": "NORMAL",
          "checkedAt": "2026-10-14T06:25:00Z",
          "checkedBy": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai" },
          "locationDescription": "Lille Rest Stop",
          "latestNote": "Ate half of the hay; slightly restless.",
          "veterinarianRequired": false
        },
        "logCount": 4
      },
      {
        "horse": { "horseId": "uuid", "horseName": "Silver Arrow", "microchipNumber": "826123456789013", "passportNumber": "826GB123456790" },
        "latestHealthStatus": null,
        "latestLog": null,
        "logCount": 0
      }
    ]
  }
}
```

- Màu tiêu đề Accordion theo `latestHealthStatus`: `NORMAL` xanh lá, `OBSERVATION_REQUIRED` vàng hổ phách, `AT_RISK` cam, `CRITICAL` đỏ; `null` = xám trung tính "Chưa có dữ liệu kiểm tra. Đang chờ ghi nhận mốc xuất phát." (UC-67 EXC-01). Mỗi màu đi kèm biểu tượng + nhãn chữ (UC-67 NFR).
- `currentEscort`: `escort` của chặng hiện tại; `null` nếu chặng thuê ngoài hoặc chưa có chặng hiện tại. Với `CUS`, `phone` là `null`.
- `latestLog.checkedBy` là "Người cập nhật gần nhất"; `currentEscort` là "Người phụ trách hiện tại" (khác nhau khi đổi ca).
- Vị trí: `locationDescription` là văn bản; `gpsCoordinates` ⏳ B-05 nên **không** có trong `latestLog`.
- `logCount = 0` → FE vô hiệu nút **[Xem lịch sử kiểm tra]**.

### HH2. Lịch sử kiểm tra của một ngựa

Screen §6 (danh sách). Sắp **mới nhất lên đầu**, không đổi được (UC-67 AC-003).

`GET /api/v1/transports/{transportId}/horses/{horseId}/health-logs`

| Query           | Type   | Bắt buộc | Mô tả                                                                                                    |
| --------------- | ------ | -------- | -------------------------------------------------------------------------------------------------------- |
| `logType`       | string | No       | CSV `horse_health_log_type`                                                                              |
| `healthStatus`  | string | No       | CSV `horse_health_status`. "Chỉ xem bất thường" = `OBSERVATION_REQUIRED,AT_RISK,CRITICAL` (UC-67 ALT-01) |
| `pageIndex`, `pageSize` | number | No | Mặc định `0`, `20`                                                                                    |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse health logs retrieved successfully",
  "value": {
    "serverTime": "2026-10-14T08:00:00Z",
    "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012", "passportNumber": "826GB123456789" },
    "items": [
      {
        "horseHealthLogId": "uuid",
        "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012" },
        "checkedAt": "2026-10-14T06:25:00Z",
        "logType": "REST_STOP_CHECK",
        "healthStatus": "OBSERVATION_REQUIRED",
        "hydrationStatus": "NORMAL",
        "checkedBy": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai" },
        "veterinarianRequired": false,
        "hasPhoto": true
      }
    ],
    "pageIndex": 0,
    "pageSize": 20,
    "totalItems": 4,
    "totalPages": 1
  }
}
```

Giá trị `logType`/`healthStatus` ngoài enum DB → `400 VALIDATION_ERROR`.

### HH3. Chi tiết một lần kiểm tra

Screen §6 (Row Detail — modal/drawer, chỉ đọc). `value` là [`HealthLog`](#38-healthlog-chi-tiết--hh3-trả-về-của-hl1).

`GET /api/v1/horse-health-logs/{horseHealthLogId}`

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Horse health log retrieved successfully",
  "value": {
    "horseHealthLogId": "uuid",
    "transportId": "uuid",
    "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012", "passportNumber": "826GB123456789" },
    "checkedAt": "2026-10-14T06:25:00Z",
    "logType": "REST_STOP_CHECK",
    "healthStatus": "OBSERVATION_REQUIRED",
    "hydrationStatus": "NORMAL",
    "checkedBy": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai" },
    "temperatureCelsius": 38.2,
    "heartRateBpm": 38,
    "respiratoryRateBpm": 14,
    "behaviorNote": "Slightly restless, paws the floor.",
    "symptomNote": null,
    "injuryNote": "Minor 2 cm scratch on the left hind fetlock.",
    "feedingNote": "Ate half of the hay.",
    "hydrationNote": "Drank about 6 litres.",
    "treatmentProvided": "Cleaned with povidone-iodine.",
    "medicationGiven": null,
    "veterinarianRequired": false,
    "veterinarianNote": null,
    "locationDescription": "Lille Rest Stop",
    "gpsCoordinates": null,
    "photos": [
      { "photoUrl": "https://storage.example.com/health/abc.jpg", "latitude": null, "longitude": null, "capturedAt": null, "caption": null }
    ],
    "generalNote": "Scratch caused by rubbing against the stall partition.",
    "hasPhoto": true,
    "createdAt": "2026-10-14T06:25:10Z",
    "updatedAt": "2026-10-14T06:25:10Z"
  }
}
```

FE hiển thị ảnh bằng Lightbox toàn màn hình (UC-67 bước 5). Sinh hiệu bình thường để FE đánh dấu: nhiệt độ 37.5–38.5 °C, nhịp tim 28–44 bpm, nhịp thở 8–16 bpm (UC-64); đây là mốc **hiển thị**, không phải ngưỡng chặn. `CUS`: `veterinarianNote` là `null`.

---

