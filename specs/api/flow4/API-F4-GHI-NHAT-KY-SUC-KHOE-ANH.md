---
id: API-F4-GHI-NHAT-KY-SUC-KHOE-ANH
links:
  depends_on:
    - ref: BR-049
      why: "Danh sách nhiều ảnh ngựa"
  required_by:
    - ref: UC-64
      why: "API HL1, HL2: ghi nhật ký sức khỏe"
    - ref: UC-65
      why: "API HL3: bổ sung ảnh vào bản ghi"
---
# API-F4-GHI-NHAT-KY-SUC-KHOE-ANH: 6. Ghi nhật ký sức khỏe & ảnh (UC-64, UC-65)
Nguồn: archive/split-sources/api/flow4.md:970-1122
Mã endpoint: HL1, HL2, HL3
## 6. Ghi nhật ký sức khỏe & ảnh (UC-64, UC-65)

| #   | API                                         | Method & Endpoint                                                           | Role |
| --- | ------------------------------------------- | --------------------------------------------------------------------------- | ---- |
| HL1 | Ghi nhật ký sức khỏe một ngựa (kèm ảnh)     | `POST /transports/{transportId}/horse-health-logs`                          | ESC  |
| HL2 | Đánh dấu tất cả bình thường (Mark All Normal) | `POST /transports/{transportId}/horse-health-logs/mark-all-normal`        | ESC  |
| HL3 | ⏳ Bổ sung ảnh vào bản ghi đã lưu            | `POST /transports/{transportId}/horse-health-logs/{horseHealthLogId}/photos` | ESC  |

**Lỗi dùng chung (HL1, HL2, HL3):**

| HTTP | errorCode                    | Message                                                                                                       | Dùng ở        |
| ---- | ---------------------------- | ------------------------------------------------------------------------------------------------------------- | ------------- |
| 404  | `TRANSPORT_NOT_FOUND`        | Transport not found                                                                                           | HL1–HL3       |
| 403  | `FORBIDDEN`                  | Only the assigned escort can record horse health logs                                                         | HL1–HL3       |
| 409  | `INVALID_TRANSPORT_STATUS`   | Horse health logs can only be recorded while the transport is READY or IN_TRANSIT                             | HL1–HL3       |
| 422  | `HORSE_NOT_IN_TRANSPORT`     | The horse does not belong to this transport                                                                   | HL1           |
| 422  | `VITAL_SIGNS_OUT_OF_RANGE`   | Vital signs are outside the biological range. Please check the entered values again.                          | HL1           |
| 400  | `INVALID_IMAGE`              | Only JPG, JPEG, PNG images up to 10MB are accepted. Please try again.                                          | HL1–HL3       |

### HL1. Ghi nhật ký sức khỏe một ngựa

UC-64 Main Flow bước 5–8 và UC-65 Main Flow bước 7–8 (ảnh đi cùng bản ghi, không có bước lưu ảnh riêng). Một transaction (R13): lưu `HorseHealthLog` (`employee_id` = Escort gọi), lưu ảnh vào `photo_url`, ghi `Notification` nếu R5.

`POST /api/v1/transports/{transportId}/horse-health-logs` · `Content-Type: multipart/form-data`

| Field                  | Type     | Bắt buộc | Mô tả                                                                                                                         |
| ---------------------- | -------- | -------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `horseId`              | uuid     | Yes      | Phải thuộc Booking của Transport                                                                                              |
| `logType`              | string   | Yes      | `horse_health_log_type`                                                                                                       |
| `healthStatus`         | string   | Yes      | `horse_health_status`                                                                                                         |
| `hydrationStatus`      | string   | Yes      | `hydration_status`                                                                                                            |
| `checkedAt`            | string   | No       | Mặc định `now()`; FE gửi thời điểm bấm lưu để chống trùng khi gửi lại                                                        |
| `temperatureCelsius`   | number   | No       | 1 chữ số thập phân, khoảng [30.0, 43.0]                                                                                       |
| `heartRateBpm`         | integer  | No       | Khoảng [10, 200]                                                                                                              |
| `respiratoryRateBpm`   | integer  | No       | Khoảng [2, 100]                                                                                                               |
| `behaviorNote`, `feedingNote`, `hydrationNote`, `symptomNote`, `injuryNote` | string | No | ≤ 2000 ký tự mỗi trường                                                                                  |
| `treatmentProvided`, `medicationGiven` | string | No   | ≤ 2000 ký tự                                                                                                                  |
| `veterinarianRequired` | boolean  | No       | Mặc định `false`                                                                                                              |
| `veterinarianNote`     | string   | Khi `veterinarianRequired = true` | ≤ 2000 ký tự. Gửi khi `veterinarianRequired = false` → `400`                                                  |
| `locationDescription`  | string   | No       | ≤ 500 ký tự. B-05: FE ghi tên địa điểm (có thể kèm tọa độ dạng chữ); BE không parse                                           |
| `generalNote`          | string   | No       | ≤ 2000 ký tự — "Mô tả chi tiết tình trạng" của ảnh (UC-65 bước 5)                                                             |
| `files`                | file[]   | No       | JPG/JPEG/PNG ≤ 10 MB mỗi ảnh. **Hiện BE chỉ nhận ảnh đầu tiên** (B-04); dạng đích là 1–5 ảnh ⏳                                   |
| `photoCaptions`, `photoLatitudes`, `photoLongitudes`, `photoCapturedAts` | string[] | No | ⏳ B-04: lặp form field theo thứ tự cùng `files` (phần tử thứ i thuộc ảnh thứ i). BE bỏ qua tới khi có bảng ảnh                  |
| `latitude`, `longitude` | number  | No       | ⏳ B-05: tọa độ GPS lúc kiểm tra (WGS84). BE bỏ qua tới khi có cột                                                              |

Các field ⏳ (`photo*`, `latitude`, `longitude`): FE vẫn gửi, BE bỏ qua tới khi B-04/B-05 xong.

Ví dụ (các form field, minh họa dạng JSON):

```json
{
  "horseId": "uuid",
  "logType": "REST_STOP_CHECK",
  "healthStatus": "OBSERVATION_REQUIRED",
  "hydrationStatus": "NORMAL",
  "checkedAt": "2026-10-14T06:25:00Z",
  "temperatureCelsius": 38.2,
  "heartRateBpm": 38,
  "respiratoryRateBpm": 14,
  "behaviorNote": "Slightly restless, paws the floor.",
  "feedingNote": "Ate half of the hay.",
  "hydrationNote": "Drank about 6 litres.",
  "injuryNote": "Minor 2 cm scratch on the left hind fetlock.",
  "veterinarianRequired": false,
  "locationDescription": "Lille Rest Stop",
  "generalNote": "Scratch caused by rubbing against the stall partition."
}
```

**`201 Created`** — `value` là [`HealthLog`](#38-healthlog-chi-tiết--hh3-trả-về-của-hl1) cộng `effects`:

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Horse health log for Pegasus Thunder saved successfully",
  "value": {
    "horseHealthLogId": "uuid",
    "transportId": "uuid",
    "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012", "passportNumber": "826GB123456789" },
    "healthStatus": "OBSERVATION_REQUIRED",
    "hydrationStatus": "NORMAL",
    "logType": "REST_STOP_CHECK",
    "checkedAt": "2026-10-14T06:25:00Z",
    "…": "các field còn lại như HealthLog (mục 3.8)",
    "effects": { "emergencyNotified": false, "canReportIncident": false }
  }
}
```

`effects.emergencyNotified = true` khi R5 kích hoạt thông báo `URGENT`. `effects.canReportIncident = true` khi `healthStatus = CRITICAL`: FE hiện nút đỏ **[Chuyển sang Báo cáo Sự Cố Y Tế Khẩn Cấp]** (UC-64 ALT-02, Flow 4 UC-69). Gửi lại cùng bản ghi trả `200 OK` với bản ghi cũ và `effects` đều `false`.

### HL2. Đánh dấu tất cả bình thường

UC-64 ALT-01, screen §9 **[Đánh dấu tất cả bình thường]**. Tạo **một bản ghi cho mỗi ngựa** của Transport, `healthStatus = NORMAL`, `hydrationStatus = NORMAL`, không có sinh hiệu, trong **một** transaction. Một ảnh toàn cảnh (nếu có) được lưu vào `photo_url` của mọi bản ghi.

`POST /api/v1/transports/{transportId}/horse-health-logs/mark-all-normal` · `Content-Type: multipart/form-data`

| Field                 | Type    | Bắt buộc | Mô tả                                              |
| --------------------- | ------- | -------- | -------------------------------------------------- |
| `logType`             | string  | Yes      | `horse_health_log_type`                            |
| `checkedAt`           | string  | No       | Như HL1                                            |
| `locationDescription` | string  | No       | ≤ 500 ký tự                                        |
| `generalNote`         | string  | No       | ≤ 2000 ký tự                                       |
| `files`               | file    | No       | 1 ảnh toàn cảnh (BE chỉ nhận ảnh đầu tiên, B-04)    |
| `latitude`, `longitude` | number | No       | ⏳ B-05, BE bỏ qua tới khi có cột                    |

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Health logs for all 4 horses saved successfully",
  "value": {
    "transportId": "uuid",
    "logType": "ROUTINE_CHECK",
    "createdCount": 4,
    "logs": [
      {
        "horseHealthLogId": "uuid",
        "horse": { "horseId": "uuid", "horseName": "Pegasus Thunder", "microchipNumber": "826123456789012" },
        "checkedAt": "2026-10-14T09:00:00Z",
        "logType": "ROUTINE_CHECK",
        "healthStatus": "NORMAL",
        "hydrationStatus": "NORMAL",
        "checkedBy": { "employeeId": "uuid", "employeeCode": "EMP-2026-090", "fullName": "Le Thi Mai" },
        "veterinarianRequired": false,
        "hasPhoto": true
      }
    ]
  }
}
```

Lỗi riêng: `422 NO_HORSES_IN_TRANSPORT` khi Booking không có ngựa. Không có thông báo `URGENT` (mọi bản ghi `NORMAL`).

### HL3. ⏳ Bổ sung ảnh vào bản ghi đã lưu

UC-65 ALT-01. **Chưa xài được: chờ B-04** (BR-049 đã cho phép nhiều URL ảnh nhưng DB V8 chỉ có một `photo_url`, nên chưa thêm được ảnh vào bản ghi). FE vẫn làm nút **[Bổ sung ảnh / Ghi chú hiện trường]** bằng mock tới khi DB xong. Dạng đích:

`POST /api/v1/transports/{transportId}/horse-health-logs/{horseHealthLogId}/photos` · `multipart/form-data`

| Field       | Type    | Bắt buộc | Mô tả                                                                    |
| ----------- | ------- | -------- | ------------------------------------------------------------------------ |
| `files`     | file[]  | Yes      | 1–5 ảnh; tổng ảnh của bản ghi ≤ 5                                        |
| `caption`   | string  | No       | Mô tả ảnh                                                                |
| `latitude`, `longitude`, `capturedAt` | number, number, string | No | Geotag của ảnh |

Chỉ chính Escort đã tạo bản ghi được gọi. Không sửa/xóa ảnh đã có. Response: `value.photos[]` đầy đủ.

---

