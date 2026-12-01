# ComplianceRequirement Seed Data — DB v7

Tài liệu này mô tả dữ liệu seed cho bảng `ComplianceRequirement` theo DB v7.
Mục đích là cung cấp 10 bản ghi catalog để kiểm thử chức năng quản lý hồ sơ pháp lý của `Transport Specialist (TS)` và `Logistics Manager (LM)`.

## 1. Phạm vi

Seed này chỉ tạo catalog `ComplianceRequirement`.

Chưa tạo các dữ liệu sau:

- `ComplianceDocument`
- `DocumentVersion`
- `DocumentAttachment`
- File PDF/PNG
- `ComplianceDossier` thực tế của một chuyến vận chuyển
- Dữ liệu Customer upload

Quan hệ nghiệp vụ:

```text
ComplianceRequirement
        ↓
DossierTemplateItem
        ↓
DossierTemplate
        ↓
ComplianceDossier của một Transport cụ thể
```

## 2. Bảng và enum sử dụng

Bảng cần seed:

```text
ComplianceRequirement
```

Enum `compliance_requirement_category` hợp lệ:

```text
QUARANTINE
CUSTOMS
TRANSPORT
HORSE_HEALTH
HORSE_IDENTITY
OTHER
```

Enum `compliance_requirement_status` hợp lệ:

```text
ACTIVE
INACTIVE
```

## 3. Field của ComplianceRequirement

| Field | Kiểu DB v7 | Bắt buộc | Quy tắc seed |
|---|---|---:|---|
| `compliance_requirement_id` | `bigint` | Không | Database tự sinh, không truyền khi insert nếu dùng identity/serial |
| `requirement_code` | `varchar(50)` | Có | Unique, dùng làm mã ổn định khi tham chiếu từ template |
| `requirement_name` | `varchar(200)` | Có | Tên hiển thị |
| `description` | `text` | Không | Mô tả nghiệp vụ |
| `country` | `varchar(100)` | Không | Dùng `GB`, `EU`, `IE`, `FR`, hoặc `NULL` |
| `category` | `compliance_requirement_category` | Có | Một trong 6 enum hợp lệ |
| `issuing_authority` | `varchar(200)` | Không | Cơ quan/đơn vị cấp hoặc quản lý |
| `bcp_code` | `varchar(50)` | Không | Mã BCP nếu requirement gắn với BCP; không có thì `NULL` |
| `legal_basis` | `text` | Không | Căn cứ hoặc ghi chú pháp lý |
| `validity_required` | `boolean` | Có | `true` nếu cần theo dõi hiệu lực |
| `validity_period_days` | `int` | Không | Số ngày hiệu lực; `NULL` nếu không áp dụng |
| `status` | `compliance_requirement_status` | Có | Mặc định `ACTIVE` |
| `is_deleted` | `boolean` | Có | Seed là `false` |
| `deleted_at` | `timestamp` | Không | Seed là `NULL` |
| `deleted_by_account_id` | `bigint` | Không | Seed là `NULL` |
| `created_at` | `timestamp` | Có | Timestamp UTC |
| `updated_at` | `timestamp` | Có | Timestamp UTC |

## 4. Quy tắc dữ liệu

1. `requirement_code` không được trùng.
2. Tất cả 10 bản ghi đều có `is_deleted = false`.
3. Một bản ghi `INACTIVE` được giữ lại để kiểm thử filter và chức năng đổi trạng thái của TS.
4. Chỉ các CR `ACTIVE` mới được dùng để tạo template mới.
5. Nếu `validity_required = false` thì `validity_period_days = NULL`.
6. Nếu `validity_required = true` thì `validity_period_days` phải lớn hơn 0.
7. `bcp_code` chỉ là mã catalog; không phải foreign key tới bảng `Location`.
8. Dữ liệu ngày hiệu lực dưới đây là dữ liệu phục vụ kiểm thử, không thay thế việc xác nhận quy định pháp lý thực tế.
9. Không seed `compliance_requirement_id` cố định nếu database đang tự sinh ID.
10. Seed nên có tính idempotent: chạy lại không tạo bản ghi trùng, nên dùng `requirement_code` để kiểm tra tồn tại hoặc PostgreSQL `ON CONFLICT`.

## 5. Danh sách 10 ComplianceRequirement

Timestamp dùng chung cho bộ seed:

```text
created_at = 2026-10-04T00:00:00Z
updated_at = 2026-10-04T00:00:00Z
```

### CR-01 — Equine Passport

```json
{
  "requirementCode": "EQUINE_PASSPORT",
  "requirementName": "Equine Passport",
  "description": "Hộ chiếu định danh ngựa, dùng để đối chiếu tên ngựa, số hộ chiếu và microchip.",
  "country": "EU",
  "category": "HORSE_IDENTITY",
  "issuingAuthority": "Weatherbys / France Galop / Approved Passport Issuing Organisation",
  "bcpCode": null,
  "legalBasis": "Equine identification and passport control requirements.",
  "validityRequired": true,
  "validityPeriodDays": 365,
  "status": "ACTIVE",
  "isDeleted": false,
  "deletedAt": null,
  "deletedByAccountId": null,
  "createdAt": "2026-10-04T00:00:00Z",
  "updatedAt": "2026-10-04T00:00:00Z"
}
```

### CR-02 — Export Health Certificate GB to EU

```json
{
  "requirementCode": "EHC_GB_TO_EU_8438",
  "requirementName": "Export Health Certificate GB to EU — Form 8438",
  "description": "Chứng thư kiểm dịch thú y xuất khẩu từ GB sang EU.",
  "country": "GB",
  "category": "HORSE_HEALTH",
  "issuingAuthority": "APHA / Official Veterinarian",
  "bcpCode": null,
  "legalBasis": "Export health certification for equidae transported from GB to EU.",
  "validityRequired": true,
  "validityPeriodDays": 10,
  "status": "ACTIVE",
  "isDeleted": false,
  "deletedAt": null,
  "deletedByAccountId": null,
  "createdAt": "2026-10-04T00:00:00Z",
  "updatedAt": "2026-10-04T00:00:00Z"
}
```

### CR-03 — Export Health Certificate EU to GB

```json
{
  "requirementCode": "EHC_EU_TO_GB",
  "requirementName": "Export Health Certificate EU to GB",
  "description": "Chứng thư kiểm dịch thú y xuất khẩu từ EU vào GB.",
  "country": "EU",
  "category": "HORSE_HEALTH",
  "issuingAuthority": "EU Official Veterinarian / TRACES-NT",
  "bcpCode": null,
  "legalBasis": "Export health certification for equidae transported from EU to GB.",
  "validityRequired": true,
  "validityPeriodDays": 10,
  "status": "ACTIVE",
  "isDeleted": false,
  "deletedAt": null,
  "deletedByAccountId": null,
  "createdAt": "2026-10-04T00:00:00Z",
  "updatedAt": "2026-10-04T00:00:00Z"
}
```

### CR-04 — Coggins Test

```json
{
  "requirementCode": "LAB_TEST_EIA_COGGINS",
  "requirementName": "Laboratory Test Report — EIA Coggins Test",
  "description": "Kết quả xét nghiệm Coggins/EIA của ngựa, dùng để chứng minh kết quả âm tính khi tuyến yêu cầu.",
  "country": null,
  "category": "HORSE_HEALTH",
  "issuingAuthority": "Approved Veterinary Laboratory",
  "bcpCode": null,
  "legalBasis": "Equine infectious anaemia testing requirement for applicable routes.",
  "validityRequired": true,
  "validityPeriodDays": 90,
  "status": "ACTIVE",
  "isDeleted": false,
  "deletedAt": null,
  "deletedByAccountId": null,
  "createdAt": "2026-10-04T00:00:00Z",
  "updatedAt": "2026-10-04T00:00:00Z"
}
```

### CR-05 — CHED-A

```json
{
  "requirementCode": "CHED_A_DOCUMENT",
  "requirementName": "CHED-A Animal Entry Document",
  "description": "Tờ khai y tế nhập cảnh động vật trên hệ thống TRACES-NT cho tuyến có kiểm soát BCP.",
  "country": "EU",
  "category": "QUARANTINE",
  "issuingAuthority": "TRACES-NT / EU Border Control Post",
  "bcpCode": "FRCAL1",
  "legalBasis": "Common Health Entry Document for Animals.",
  "validityRequired": true,
  "validityPeriodDays": 1,
  "status": "ACTIVE",
  "isDeleted": false,
  "deletedAt": null,
  "deletedByAccountId": null,
  "createdAt": "2026-10-04T00:00:00Z",
  "updatedAt": "2026-10-04T00:00:00Z"
}
```

### CR-06 — IPAFFS Pre-notification

```json
{
  "requirementCode": "IPAFFS_PRE_NOTIF",
  "requirementName": "IPAFFS Import Pre-notification",
  "description": "Khai báo trước khi đưa ngựa vào GB qua hệ thống IPAFFS.",
  "country": "GB",
  "category": "QUARANTINE",
  "issuingAuthority": "UK Defra IPAFFS",
  "bcpCode": "GBHOL1",
  "legalBasis": "Pre-notification requirement for applicable imports into GB.",
  "validityRequired": true,
  "validityPeriodDays": 1,
  "status": "ACTIVE",
  "isDeleted": false,
  "deletedAt": null,
  "deletedByAccountId": null,
  "createdAt": "2026-10-04T00:00:00Z",
  "updatedAt": "2026-10-04T00:00:00Z"
}
```

### CR-07 — ATA Carnet Export

```json
{
  "requirementCode": "ATA_CARNET_EXPORT",
  "requirementName": "ATA Carnet — Export Voucher",
  "description": "Sổ ATA Carnet phục vụ thủ tục tạm xuất ngựa và tài sản liên quan.",
  "country": "GB",
  "category": "CUSTOMS",
  "issuingAuthority": "Chamber of Commerce / Customs Authority",
  "bcpCode": null,
  "legalBasis": "Temporary admission and re-export customs procedure.",
  "validityRequired": true,
  "validityPeriodDays": 365,
  "status": "ACTIVE",
  "isDeleted": false,
  "deletedAt": null,
  "deletedByAccountId": null,
  "createdAt": "2026-10-04T00:00:00Z",
  "updatedAt": "2026-10-04T00:00:00Z"
}
```

### CR-08 — ATA Carnet Import

```json
{
  "requirementCode": "ATA_CARNET_IMPORT",
  "requirementName": "ATA Carnet — Import Voucher",
  "description": "Phần chứng từ ATA Carnet phục vụ thủ tục tạm nhập tại nước đến.",
  "country": "EU",
  "category": "CUSTOMS",
  "issuingAuthority": "Chamber of Commerce / Customs Authority",
  "bcpCode": null,
  "legalBasis": "Temporary admission customs procedure at destination country.",
  "validityRequired": true,
  "validityPeriodDays": 365,
  "status": "ACTIVE",
  "isDeleted": false,
  "deletedAt": null,
  "deletedByAccountId": null,
  "createdAt": "2026-10-04T00:00:00Z",
  "updatedAt": "2026-10-04T00:00:00Z"
}
```

### CR-09 — Journey Log

```json
{
  "requirementCode": "JOURNEY_LOG_EC1_2005",
  "requirementName": "EU Animal Transport Journey Log",
  "description": "Nhật ký hành trình ghi nhận kế hoạch, thời gian di chuyển, thời gian nghỉ và các bất thường.",
  "country": "EU",
  "category": "TRANSPORT",
  "issuingAuthority": "Transport Operator / Competent Authority",
  "bcpCode": null,
  "legalBasis": "Animal welfare and journey log requirements for transported equidae.",
  "validityRequired": false,
  "validityPeriodDays": null,
  "status": "ACTIVE",
  "isDeleted": false,
  "deletedAt": null,
  "deletedByAccountId": null,
  "createdAt": "2026-10-04T00:00:00Z",
  "updatedAt": "2026-10-04T00:00:00Z"
}
```

### CR-10 — Driver Competence Certificate

```json
{
  "requirementCode": "DRIVER_COMPETENCE_CERT",
  "requirementName": "Driver Competence Certificate",
  "description": "Chứng chỉ năng lực của tài xế vận chuyển động vật sống.",
  "country": null,
  "category": "TRANSPORT",
  "issuingAuthority": "Competent Transport Authority / Approved Training Body",
  "bcpCode": null,
  "legalBasis": "Driver competence requirement for transport of live animals.",
  "validityRequired": true,
  "validityPeriodDays": 365,
  "status": "INACTIVE",
  "isDeleted": false,
  "deletedAt": null,
  "deletedByAccountId": null,
  "createdAt": "2026-10-04T00:00:00Z",
  "updatedAt": "2026-10-04T00:00:00Z"
}
```

`CR-10` cố ý để `INACTIVE` để kiểm thử:

- Filter danh sách theo `status`.
- TS đổi `INACTIVE` thành `ACTIVE`.
- LM xem được trạng thái nhưng không được chỉnh sửa nếu áp dụng đúng permission matrix.

## 6. Kiểm tra sau khi seed

Sau khi chạy seed, cần xác nhận:

```text
Tổng số ComplianceRequirement = 10
ACTIVE = 9
INACTIVE = 1
is_deleted = false = 10
requirement_code unique = 10
```

Nên kiểm thử các API/chức năng sau:

1. TS xem danh sách toàn bộ CR.
2. LM xem danh sách CR.
3. Lọc theo `status = ACTIVE`.
4. Lọc theo `category = CUSTOMS`.
5. Lọc theo `country = GB`.
6. Tìm kiếm theo `requirementCode` hoặc `requirementName`.
7. TS xem chi tiết một CR.
8. TS sửa CR chưa được tham chiếu.
9. TS đổi trạng thái `ACTIVE/INACTIVE`.
10. Kiểm tra unique constraint khi tạo trùng `requirement_code`.

## 7. Lưu ý khi tạo DossierTemplate

Sau khi seed CR thành công, có thể tạo `DossierTemplateItem` tham chiếu các CR bằng `requirement_code` hoặc ID được database sinh ra.

Ví dụ template tuyến GB → FR có thể dùng:

```text
EQUINE_PASSPORT
EHC_GB_TO_EU_8438
LAB_TEST_EIA_COGGINS
CHED_A_DOCUMENT
ATA_CARNET_EXPORT
ATA_CARNET_IMPORT
JOURNEY_LOG_EC1_2005
```

Việc tạo template không tạo `ComplianceDocument` và cũng không yêu cầu PDF/PNG. File PDF/PNG chỉ xuất hiện khi Customer nộp giấy tờ cho một `DossierRequirement` thực tế.
