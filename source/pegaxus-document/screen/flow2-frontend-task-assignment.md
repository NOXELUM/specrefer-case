# Phân công công việc giao diện người dùng — Flow 2

> **Mục tiêu:** Chia Flow 2 và gom theo ba cụm nghiệp vụ: Uyên phụ trách setup/governance, Dương phụ trách document lifecycle, Khuyên phụ trách authority/border clearance **và trình xem tệp + tiện ích presigned link dùng chung**. Các điểm giao trên page CDos được tách thành component có owner rõ ràng để tránh conflict khi merge code.
>
> **Nguồn đối chiếu:** `screen/flow2-screen-inventory.md`, `screen/flow2-screen-data-llm-only`, UC-16 → UC-31, ERD V7 (`dbdiagram/racehorse_transport_physical_erd_final_v7.dbml`) và `api-contract/flow2.md` phiên bản mới nhất. Nếu tên field/endpoint trong screen cũ khác API contract, FE dùng API contract mới nhất.

### Quyết định chung đã chốt cho cả ba người

- `ComplianceDossier.status` chỉ phản ánh bộ hồ sơ trước chuyến; BCP và Hải quan dùng `QuarantineProof.status`/`CustomsClearanceProof.status`, không ghi đè CDos.
- Booking phải `APPROVED` tại lúc khởi tạo CDos. Customer không được tự hủy sau phê duyệt, nhưng có ngoại lệ gọi hotline để nhân sự có thẩm quyền xử lý: `DRAFT` tạm khóa CDos, trở lại `APPROVED` thì mở khóa, `CANCELLED` thì CDos chuyển `CLOSED`.
- `APPROVED` là kết thúc bình thường của hồ sơ; `CLOSED` dùng khi Booking bị hủy qua ngoại lệ hotline **hoặc** khi cơ quan bắt buộc từ chối hẳn (`REJECTED`). Không có enum CDos `CANCELLED`.
- Khi cơ quan không chấp thuận có **hai luồng do TS chọn ở S3**: `REJECTED` = từ chối hẳn, CDos `CLOSED` (không sửa, không nộp lại); `RETURNED` = trả về để sửa, CDos về `IN_PREPARATION` rồi nộp lại (không giới hạn số lần). FE hiển thị nhãn “Yêu cầu bổ sung thông tin” cho `RETURNED`, không gửi `ADDITIONAL_INFO_REQUIRED`.
- File quyết định/biên nhận authority dùng `AuthoritySubmissionEvidenceFile`; proof BCP/Hải quan dùng các endpoint `*-proofs`.
- Metadata giấy tờ hết hạn trước ngày khởi hành hoặc không đủ `validUntil` bị chặn cứng ở FE và BE.
- **TS không được upload/thay file/sửa metadata thay Customer.** Chỉ Customer sở hữu Booking có nút upload/replace/edit metadata; TS/LM chỉ xem, thẩm định và tạo yêu cầu nộp lại.
- Optional DR dùng xóa mềm. Sau khi xóa, loại dòng khỏi list/query cache nhưng không coi là dữ liệu bị xóa vật lý.
- Audit History tạm thời chỉ cho TS/LM; Customer không thấy tab và API trả `403` nếu gọi trực tiếp.
- Flow 2 dùng Email + Web Notification/inbox của Flow 8; không làm native push.
- **Presigned link (quyết định mới):** mọi URL tệp (giấy tờ, ảnh proof, biên nhận/quyết định authority) được hiển thị qua presigned link. **Chỉ một bộ tiện ích và một trình xem tệp dùng chung do Khuyên sở hữu**; Uyên và Dương không tự viết logic lấy/làm mới presigned link hay tự dựng preview riêng (xem mục 4.1).

---

## 1. Cách chia tổng thể

| Thành viên | Feature                                                       | Phạm vi dễ hiểu                                                                                                                             |
| ---------- | ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| **Uyên**   | `compliance-catalog` + dossier governance                     | UC-16, 17, 18, 19, 30, 31: catalog/template, quản lý DR, dashboard và audit                                                                 |
| **Dương**  | `dossier`                                                     | UC-20, 21, 22, 23, 24, 25: Customer view, upload, versioning, review và document request                                                    |
| **Khuyên** | `clearance` + `shared/file-viewer` `shared/utils` (presigned) | UC-26, 27, 28a, 28b, 29a, 29b: authority submission, BCP và customs; **cộng trình xem tệp (preview) và tiện ích presigned link dùng chung** |

Luồng nối giữa ba feature:

```text
Uyên
Catalog, tạo/quản lý cấu trúc CDos và giám sát
        │
        ▼
Dương
Thu thập và thẩm định giấy tờ
        │
        ▼
Khuyên
Nộp cơ quan chức năng, kiểm dịch và hải quan
```

### Phân công theo use case để đưa lên board

| Module              | Use case | Tên use case                                                                             | FE phụ trách | Feature                          |
| ------------------- | -------- | ---------------------------------------------------------------------------------------- | ------------ | -------------------------------- |
| Back Office Legal   | `UC-16`  | Manage Compliance Requirement Catalog                                                    | **Uyên**     | `compliance-catalog`             |
| Back Office Legal   | `UC-17`  | Manage Document Template                                                                 | **Uyên**     | `compliance-catalog`             |
| Back Office Legal   | `UC-18`  | Suggest and Apply Dossier Template to Create Compliance Dossier and Dossier Requirements | **Uyên**     | `compliance-catalog`             |
| Back Office Legal   | `UC-19`  | Manage Dossier Requirements in Compliance Dossier                                        | **Uyên**     | `dossier` requirements component |
| Back Office Legal   | `UC-20`  | Customer Views Compliance Dossier and Dossier Requirements                               | **Dương**    | `dossier`                        |
| Back Office Legal   | `UC-21`  | Upload Compliance Document and Generate Document Version v1                              | **Dương**    | `dossier`                        |
| Back Office Legal   | `UC-22`  | Replace Uploaded Document and Apply Versioning Rules                                     | **Dương**    | `dossier`                        |
| Back Office Legal   | `UC-23`  | Perform Document Review and Verify Document Version                                      | **Dương**    | `dossier`                        |
| Back Office Legal   | `UC-24`  | Reject Document and Create Document Request                                              | **Dương**    | `dossier`                        |
| Back Office Legal   | `UC-25`  | Request Missing Documents                                                                | **Dương**    | `dossier`                        |
| Out of Office Legal | `UC-26`  | Record Compliance Dossier Submission to Authorities                                      | **Khuyên**   | `clearance`                      |
| Out of Office Legal | `UC-27`  | Update Authority Review Result                                                           | **Khuyên**   | `clearance`                      |
| Out of Office Legal | `UC-28a` | Submit BCP Quarantine Inspection Proof                                                   | **Khuyên**   | `clearance`                      |
| Out of Office Legal | `UC-28b` | Verify and Finalize Quarantine Inspection Result                                         | **Khuyên**   | `clearance`                      |
| Out of Office Legal | `UC-29a` | Submit Customs Clearance Proof                                                           | **Khuyên**   | `clearance`                      |
| Out of Office Legal | `UC-29b` | Verify and Finalize Customs Clearance Result                                             | **Khuyên**   | `clearance`                      |
| Out of Office Legal | `UC-30`  | Track Compliance Dossier Progress Dashboard                                              | **Uyên**     | `clearance` monitoring page      |
| Out of Office Legal | `UC-31`  | View Dossier Audit History                                                               | **Uyên**     | `clearance` monitoring tab       |

Tất cả UC-16 → UC-31 đã có đúng một FE owner; mỗi thành viên nhận **6 use case**, không có use case nào bị bỏ trống hoặc giao trùng.

### Cấu trúc thư mục đề xuất

```text
src/features/
├── compliance-catalog/       # Uyên
│   ├── components/
│   ├── hooks/
│   ├── pages/
│   ├── constants.ts
│   ├── schemas.ts
│   ├── services.ts
│   ├── types.ts
│   └── index.ts
├── dossier/                  # Dương; Uyên sở hữu DossierRequirementsTab của UC-19
│   ├── components/
│   ├── hooks/
│   ├── pages/
│   ├── constants.ts
│   ├── schemas.ts
│   ├── services.ts
│   ├── types.ts
│   └── index.ts
└── clearance/                # Khuyên; Uyên sở hữu monitoring pages của UC-30/31
    ├── components/
    ├── hooks/
    ├── pages/
    ├── constants.ts
    ├── schemas.ts
    ├── services.ts
    ├── types.ts
    └── index.ts

src/shared/                   # Khuyên sở hữu hai khu vực dưới đây; Uyên/Dương chỉ import
├── components/file-viewer/   # trình xem tệp (preview) dùng chung
└── utils/presigned/          # tiện ích presigned link dùng chung
```

---

## 2. Uyên — Feature `compliance-catalog` + dossier governance

### Phạm vi công việc

Uyên phụ trách các dữ liệu được chuẩn bị trước khi Khách hàng bắt đầu nộp giấy tờ:

1. Danh mục các loại giấy tờ pháp lý.
2. Các bộ hồ sơ mẫu.
3. Áp dụng bộ mẫu để tạo hồ sơ pháp lý thật cho một chuyến đi.
4. Khởi tạo hồ sơ pháp lý thủ công khi không sử dụng bộ mẫu.
5. Quản lý các DossierRequirement thực tế trong CDos.
6. Dashboard theo dõi tiến độ nhiều hồ sơ và xuất báo cáo.
7. Audit History dành cho TS/LM.

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 16: Quản lý danh mục loại giấy tờ pháp lý.
- Trường hợp sử dụng 17: Quản lý bộ hồ sơ mẫu.
- Trường hợp sử dụng 18: Áp dụng bộ hồ sơ mẫu cho chuyến đi.
- Trường hợp sử dụng 19: Quản lý DossierRequirement trong ComplianceDossier.
- Trường hợp sử dụng 30: Theo dõi tiến độ ComplianceDossier trên Dashboard.
- Trường hợp sử dụng 31: Xem lịch sử kiểm toán hồ sơ.

### Màn hình phụ trách

| Mã màn hình  | Màn hình                                | Công việc chính                                                                                                                               |
| ------------ | --------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `SCR-F2-001` | Danh sách loại giấy tờ pháp lý          | Danh sách, tìm kiếm, lọc, tạo, sửa, ngừng sử dụng và xóa                                                                                      |
| `SCR-F2-002` | Tạo hoặc sửa loại giấy tờ pháp lý       | Biểu mẫu mã, tên, quốc gia, phân loại, cơ quan cấp, thời hạn hiệu lực, `bcpCode`/`legalBasis` và trạng thái; mã CR sửa được nhưng phải unique |
| `SCR-F2-003` | Xác nhận sửa, ngừng sử dụng hoặc xóa    | Sửa CR đã tham chiếu phải cảnh báo số template/hồ sơ, xác nhận trách nhiệm; vẫn không cho xóa                                                 |
| `SCR-F2-004` | Danh sách bộ hồ sơ mẫu                  | Danh sách, tìm kiếm, lọc, tạo, sửa, đổi trạng thái và xóa                                                                                     |
| `SCR-F2-005` | Tạo hoặc sửa bộ hồ sơ mẫu               | Quản lý các mục mẫu ngay trong biểu mẫu và sắp xếp thứ tự                                                                                     |
| `SCR-F2-006` | Xác nhận đổi trạng thái hoặc xóa bộ mẫu | Hiển thị ràng buộc khi bộ mẫu đã được dùng                                                                                                    |
| `SCR-F2-007` | Áp dụng bộ mẫu cho chuyến đi            | Gợi ý template theo country điểm đi/đến, xem lý do gợi ý, preview, tùy chỉnh và tạo hồ sơ                                                     |
| `SCR-F2-009` | Thêm hoặc sửa yêu cầu giấy tờ           | Chọn CR, ngựa (hoặc chung cả chuyến), mandatory và due date; DR đã có document thì không sửa được                                             |
| `SCR-F2-010` | Xác nhận xóa yêu cầu giấy tờ            | Soft-delete Optional DR; chặn Mandatory hoặc DR đã có document                                                                                |
| `SCR-F2-023` | Dashboard tiến độ hồ sơ                 | KPI, danh sách, filter rủi ro và export report                                                                                                |
| `SCR-F2-024` | Audit History                           | Timeline append-only cho TS/LM; Customer không được truy cập                                                                                  |

### Giao diện lập trình phụ trách

#### Danh mục loại giấy tờ pháp lý

| Hành động                     | Phương thức và đường dẫn                                       |
| ----------------------------- | -------------------------------------------------------------- |
| Lấy danh sách loại giấy tờ    | `GET /api/v1/compliance-requirements`                          |
| Lấy chi tiết một loại giấy tờ | `GET /api/v1/compliance-requirements/{requirementId}`          |
| Tạo loại giấy tờ              | `POST /api/v1/compliance-requirements`                         |
| Sửa loại giấy tờ              | `PUT /api/v1/compliance-requirements/{requirementId}`          |
| Đổi trạng thái hoạt động      | `PATCH /api/v1/compliance-requirements/{requirementId}/status` |
| Xóa loại giấy tờ              | `DELETE /api/v1/compliance-requirements/{requirementId}`       |

#### Bộ hồ sơ mẫu

| Hành động                                | Phương thức và đường dẫn                                                                       |
| ---------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Lấy danh sách bộ mẫu quản trị            | `GET /api/v1/dossier-templates`                                                                |
| Gợi ý bộ mẫu theo tuyến của Booking      | `GET /api/v1/dossier-templates?bookingId={bookingId}&status=ACTIVE&sortBy=recommendation:desc` |
| Lấy chi tiết bộ mẫu và các mục bên trong | `GET /api/v1/dossier-templates/{templateId}`                                                   |
| Tạo bộ mẫu                               | `POST /api/v1/dossier-templates`                                                               |
| Sửa bộ mẫu                               | `PUT /api/v1/dossier-templates/{templateId}`                                                   |
| Đổi trạng thái bộ mẫu                    | `PATCH /api/v1/dossier-templates/{templateId}/status`                                          |
| Xóa bộ mẫu                               | `DELETE /api/v1/dossier-templates/{templateId}`                                                |

#### Khởi tạo hồ sơ pháp lý

| Hành động                                | Phương thức và đường dẫn                               |
| ---------------------------------------- | ------------------------------------------------------ |
| Kiểm tra chuyến đã có hồ sơ pháp lý chưa | `GET /api/v1/bookings/{bookingId}/compliance-dossier`  |
| Tạo hồ sơ từ bộ mẫu hoặc tạo thủ công    | `POST /api/v1/bookings/{bookingId}/compliance-dossier` |

#### Quản lý DossierRequirement

| Hành động               | Phương thức và đường dẫn                                                           |
| ----------------------- | ---------------------------------------------------------------------------------- |
| Thêm yêu cầu giấy tờ    | `POST /api/v1/compliance-dossiers/{dossierId}/requirements`                        |
| Sửa yêu cầu giấy tờ     | `PUT /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}`         |
| Xóa mềm yêu cầu giấy tờ | `DELETE /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}`      |
| Miễn yêu cầu giấy tờ    | `PATCH /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/waive` |

#### Dashboard và Audit

| Hành động              | Phương thức và đường dẫn                                    |
| ---------------------- | ----------------------------------------------------------- |
| Lấy dữ liệu Dashboard  | `GET /api/v1/compliance-dossiers/dashboard`                 |
| Xuất báo cáo Dashboard | `GET /api/v1/compliance-dossiers/dashboard/export`          |
| Lấy Audit History      | `GET /api/v1/compliance-dossiers/{dossierId}/audit-history` |

### File thuộc quyền sở hữu của Uyên

```text
src/features/compliance-catalog/**
src/features/dossier/components/DossierRequirementsTab.tsx
src/features/clearance/pages/DossierDashboardPage.tsx
src/features/clearance/components/AuditHistoryTab.tsx
```

Uyên đồng thời là người duy nhất nối đường dẫn và thanh điều hướng của Flow 2:

```text
src/app/router.tsx
src/app/route-config.ts
```

Dương và Khuyên không sửa trực tiếp hai file này. Hai người chỉ gửi cho Uyên tên trang, đường dẫn và quyền truy cập cần thêm.

### Điều kiện hoàn thành

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công.
- Biểu mẫu chặn dữ liệu không hợp lệ trước khi gửi.
- Không sửa bộ hồ sơ mẫu gốc khi người dùng tùy chỉnh trước lúc tạo hồ sơ thật.
- CR đã được tham chiếu vẫn cho sửa: hiển thị số template/hồ sơ đang liên kết, cảnh báo tác động, chỉ gửi `acknowledgeReferenceImpact = true` sau khi TS xác nhận; không cho xóa và gợi ý chuyển sang `INACTIVE`.
- Khi BE trả `REFERENCE_IMPACT_CONFIRMATION_REQUIRED`, cập nhật số lượng theo response mới nhất và yêu cầu xác nhận lại; không dùng số đếm cũ trên màn hình chi tiết.
- Hiển thị đúng lỗi trùng mã và các lỗi ràng buộc tham chiếu khác.
- Filter CR theo `country`/`category`. Ở `SCR-F2-007`, gọi API với `bookingId`, đưa template `isRecommended` lên đầu và hiển thị `matchedCountries`/`recommendationReason`; vẫn cho TS chọn template khác hoặc tạo thủ công.
- Country matching dựa trên country của các CR thuộc template; không giả định `DossierTemplate` có field country riêng và không xem CR `country = null` là một country match.
- DTI có `appliesPerHorse`; preview phải cho thấy mục nào sinh một DR chung và mục nào nhân bản theo từng ngựa.
- Sau khi tạo hồ sơ thành công, điều hướng sang trang chi tiết hồ sơ do Dương phụ trách.
- `DossierRequirementsTab` export public component để Dương gắn vào `DossierDetailsPage`; Uyên không sửa page shell.
- Dashboard giữ nguyên filter khi export; Audit History chỉ cho TS/LM và không hiển thị IP/device.

---

## 3. Dương — Feature `dossier`

### Phạm vi công việc

Dương phụ trách hồ sơ thật sau khi Uyên đã tạo xong:

1. Hiển thị chi tiết hồ sơ pháp lý cho Customer và Transport Specialist; gắn Requirements tab do Uyên cung cấp.
2. Hiển thị trạng thái và tiến độ các yêu cầu giấy tờ.
3. Khách hàng tải và cập nhật giấy tờ.
4. Hiển thị lịch sử các phiên bản tệp.
5. Chuyên viên Vận tải thẩm định giấy tờ.
6. Yêu cầu Khách hàng nộp lại hoặc bổ sung giấy tờ.
7. Chuyển hồ sơ sang trạng thái sẵn sàng nộp cho cơ quan chức năng.

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 20: Customer xem ComplianceDossier và DossierRequirement.
- Trường hợp sử dụng 21: Tải giấy tờ lần đầu.
- Trường hợp sử dụng 22: Cập nhật hoặc thay thế giấy tờ.
- Trường hợp sử dụng 23: Phê duyệt giấy tờ.
- Trường hợp sử dụng 24: Từ chối và yêu cầu nộp lại.
- Trường hợp sử dụng 25: Nhắc nộp giấy tờ còn thiếu.

### Màn hình phụ trách

| Mã màn hình  | Màn hình                               | Công việc chính                                                                         |
| ------------ | -------------------------------------- | --------------------------------------------------------------------------------------- |
| `SCR-F2-008` | Chi tiết hồ sơ cho Chuyên viên Vận tải | Sở hữu khung trang, tổng quan, tiến độ và các tab                                       |
| `SCR-F2-011` | Chi tiết hồ sơ cho Khách hàng          | Hiển thị progress, giấy tờ cần nộp và trạng thái xử lý                                  |
| `SCR-F2-012` | Tải giấy tờ                            | Tải nhiều tệp và nhập thông tin giấy tờ                                                 |
| `SCR-F2-013` | Lịch sử phiên bản giấy tờ              | Xem các phiên bản, tệp đính kèm và kết quả thẩm định                                    |
| `SCR-F2-014` | Thẩm định giấy tờ                      | Xem tệp (dùng File Viewer của Khuyên), phê duyệt hoặc từ chối; không có thu hồi kết quả |
| `SCR-F2-015` | Yêu cầu nộp lại                        | Nhập loại lỗi, lý do và hạn nộp lại                                                     |
| `SCR-F2-016` | Nhắc nộp giấy tờ còn thiếu             | Chọn yêu cầu cần nhắc, hạn cuối và nội dung nhắc                                        |

### Giao diện lập trình phụ trách

#### Xem hồ sơ pháp lý

| Hành động                     | Phương thức và đường dẫn                                   |
| ----------------------------- | ---------------------------------------------------------- |
| Lấy tổng quan hồ sơ           | `GET /api/v1/compliance-dossiers/{dossierId}`              |
| Lấy danh sách yêu cầu giấy tờ | `GET /api/v1/compliance-dossiers/{dossierId}/requirements` |

#### Tải và cập nhật giấy tờ

| Hành động                                 | Phương thức và đường dẫn                                                              |
| ----------------------------------------- | ------------------------------------------------------------------------------------- |
| Tải giấy tờ lần đầu                       | `POST /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/documents` |
| Lấy chi tiết giấy tờ và lịch sử phiên bản | `GET /api/v1/compliance-documents/{documentId}`                                       |
| Thay tệp hoặc tạo phiên bản mới           | `POST /api/v1/compliance-documents/{documentId}/versions`                             |
| Chỉ sửa thông tin giấy tờ                 | `PATCH /api/v1/compliance-documents/{documentId}`                                     |

#### Thẩm định và nhắc bổ sung

| Hành động                      | Phương thức và đường dẫn                                                      |
| ------------------------------ | ----------------------------------------------------------------------------- |
| Phê duyệt giấy tờ              | `POST /api/v1/compliance-documents/{documentId}/versions/{versionId}/reviews` |
| Từ chối và tạo yêu cầu nộp lại | `POST /api/v1/compliance-documents/{documentId}/versions/{versionId}/reviews` |
| Chuyển hồ sơ sang sẵn sàng nộp | `PATCH /api/v1/compliance-dossiers/{dossierId}/ready-for-submission`          |
| Gửi nhắc nộp giấy tờ           | `POST /api/v1/compliance-dossiers/{dossierId}/requirements/reminders`         |

Phê duyệt và từ chối dùng chung một đường dẫn. Dữ liệu gửi lên khác nhau ở trường `result`. API thu hồi review (V3) đã bị bỏ khỏi contract nên FE không làm nút thu hồi.

### File thuộc quyền sở hữu của Dương

```text
src/features/dossier/**
# Ngoại lệ: DossierRequirementsTab.tsx do Uyên sở hữu cho UC-19
```

Dương là người duy nhất sở hữu trang chi tiết hồ sơ:

```text
src/features/dossier/pages/DossierDetailsPage.tsx
```

Khuyên không sửa trực tiếp `DossierDetailsPage.tsx`. Khuyên xuất thành phần tab riêng, sau đó Dương gắn thành phần đó vào trang chi tiết. Dương **dùng** trình xem tệp và tiện ích presigned của Khuyên (mục 4.1), không tự làm bản riêng.

### Điều kiện hoàn thành

- Nút hành động hiển thị đúng theo vai trò người dùng.
- Khách hàng chỉ xem và thao tác trên hồ sơ thuộc yêu cầu vận chuyển của mình.
- Chỉ Customer sở hữu Booking thấy nút upload/replace/edit metadata (U1/U3/U4); TS/LM không thấy và server trả `403` nếu gọi. TS chỉ xem, thẩm định, tạo yêu cầu nộp lại và nhắc bổ sung.
- Chặn submit khi `expiryDate` sớm hơn ngày khởi hành hoặc không đáp ứng `validUntil`; hiển thị error code từ BE, không có modal override.
- Tải nhiều tệp vẫn tạo đúng một phiên bản giấy tờ.
- Thay tệp trước khi thẩm định giữ nguyên số phiên bản.
- Nộp lại sau khi bị từ chối tạo phiên bản mới.
- Tiến độ hồ sơ cập nhật sau khi phê duyệt, từ chối, miễn hoặc xóa yêu cầu.
- Metadata-only không thêm item vào Audit Timeline và không tạo version mới.
- Khi CDos `CLOSED` (Booking hủy hoặc cơ quan từ chối hẳn) hoặc `writeLocked = true`, ẩn/khóa mọi action ghi; khi cơ quan trả về (`RETURNED`) CDos về `IN_PREPARATION` nên upload/replace mở lại.
- Mọi lần hiển thị/tải tệp trong màn hình của Dương gọi qua component/utils presigned của Khuyên; không tự gắn `fileUrl` thẳng vào `<img>`/`<a>`.

---

## 4. Khuyên — Feature `clearance`

### Phạm vi công việc

Khuyên tiếp nhận hồ sơ sau khi Dương đã thu thập và thẩm định đủ giấy tờ:

1. Ghi nhận việc nộp hồ sơ cho cơ quan chức năng.
2. Cập nhật kết quả phê duyệt của cơ quan chức năng.
3. Nộp và xác minh kết quả kiểm dịch.
4. Nộp và xác minh kết quả hải quan.
5. **Trình xem tệp (preview) và tiện ích presigned link dùng chung cho cả Flow 2** (mục 4.1).

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 26: Ghi nhận nộp hồ sơ cho cơ quan chức năng.
- Trường hợp sử dụng 27: Cập nhật kết quả xét duyệt.
- Trường hợp sử dụng 28a: Nộp nhanh bằng chứng kiểm dịch.
- Trường hợp sử dụng 28b: Xác minh và chốt kết quả kiểm dịch.
- Trường hợp sử dụng 29a: Nộp nhanh bằng chứng hải quan.
- Trường hợp sử dụng 29b: Xác minh và chốt kết quả hải quan.

### Màn hình phụ trách

| Mã màn hình  | Màn hình                   | Công việc chính                                                                              |
| ------------ | -------------------------- | -------------------------------------------------------------------------------------------- |
| `SCR-F2-017` | Ghi nhận nộp hồ sơ         | Cơ quan tiếp nhận, mã tham chiếu, thời gian, biên nhận và ghi chú                            |
| `SCR-F2-018` | Cập nhật kết quả xét duyệt | Gửi `APPROVED`, `REJECTED` hoặc `RETURNED`; upload decision evidence và nhập permit metadata |
| `SCR-F2-019` | Nộp bằng chứng kiểm dịch   | Người đi cùng xe hoặc Tài xế chụp ảnh và gửi kết quả sơ bộ                                   |
| `SCR-F2-020` | Xác minh kết quả kiểm dịch | Chuyên viên Vận tải kiểm tra ảnh, con dấu và mã vi mạch                                      |
| `SCR-F2-021` | Nộp bằng chứng hải quan    | Tài xế chụp chứng từ hải quan và gửi kết quả sơ bộ                                           |
| `SCR-F2-022` | Xác minh kết quả hải quan  | Chuyên viên Vận tải nhập mã tham chiếu, phân luồng và kết quả chính thức                     |
| `SCR-F2-025` | Trình xem tệp (dùng chung) | Xem PDF/ảnh, phóng to, xoay, chuyển trang; kèm tiện ích presigned link — xem mục 4.1         |

### Giao diện lập trình phụ trách

#### Nộp hồ sơ cho cơ quan chức năng

| Hành động                  | Phương thức và đường dẫn                                             |
| -------------------------- | -------------------------------------------------------------------- |
| Ghi nhận một lần nộp hồ sơ | `POST /api/v1/compliance-dossiers/{dossierId}/authority-submissions` |
| Lấy danh sách các lần nộp  | `GET /api/v1/compliance-dossiers/{dossierId}/authority-submissions`  |
| Cập nhật kết quả xét duyệt | `PATCH /api/v1/authority-submissions/{submissionId}/decision`        |

#### Kiểm dịch tại Trạm Kiểm soát Biên giới

| Hành động                              | Phương thức và đường dẫn                                         |
| -------------------------------------- | ---------------------------------------------------------------- |
| Nộp bằng chứng kiểm dịch               | `POST /api/v1/compliance-dossiers/{dossierId}/quarantine-proofs` |
| Lấy chi tiết bằng chứng kiểm dịch      | `GET /api/v1/quarantine-proofs/{proofId}`                        |
| Chốt hoặc từ chối bằng chứng kiểm dịch | `PATCH /api/v1/quarantine-proofs/{proofId}/finalize`             |

#### Thông quan hải quan

| Hành động                                  | Phương thức và đường dẫn                                                |
| ------------------------------------------ | ----------------------------------------------------------------------- |
| Nộp bằng chứng hải quan                    | `POST /api/v1/compliance-dossiers/{dossierId}/customs-clearance-proofs` |
| Lấy danh sách bằng chứng thông quan hải quan | `GET /api/v1/compliance-dossiers/{dossierId}/customs-clearance-proofs` |
| Lấy chi tiết bằng chứng hải quan           | `GET /api/v1/customs-clearance-proofs/{proofId}`                        |
| Chốt hoặc từ chối bằng chứng hải quan      | `PATCH /api/v1/customs-clearance-proofs/{proofId}/finalize`             |

### File thuộc quyền sở hữu của Khuyên

```text
src/features/clearance/**
# Ngoại lệ: DossierDashboardPage.tsx và AuditHistoryTab.tsx do Uyên sở hữu cho UC-30/31
src/shared/components/file-viewer/**
src/shared/utils/presigned/**
```

Khuyên tạo thành phần sau để Dương gắn vào trang chi tiết hồ sơ:

```text
src/features/clearance/components/AuthorityInspectionTab.tsx
```

Khuyên không sửa trực tiếp:

```text
src/features/dossier/pages/DossierDetailsPage.tsx
```

### Điều kiện hoàn thành

- Giao diện trên điện thoại hoàn thành thao tác nộp bằng chứng trong tối đa ba bước.
- Chỉ Tài xế hoặc Người đi cùng xe được phân công mới được gửi bằng chứng.
- Không cho chốt kết quả kiểm dịch khi chưa đối chiếu đủ toàn bộ ngựa.
- Bản ghi kiểm dịch hoặc hải quan đã chốt chuyển sang chỉ đọc.
- BCP form gửi `bcpName`, `locationId`, `inspectionAt`, `isHoldback`, `quickNote`, `files`; Customs form gửi `customsPortName`, `locationId`, `mrnNumber`, `customsLane`, `isHeld`, `quickNote`, `files`.
- Form finalize Customs có `ataCarnetExpiryDate` (cột đã có ở ERD V7); X3 (Chi tiết proof) hiển thị thêm `ataCarnet` (hạn ATA trên giấy tờ) để TS đối chiếu.
- Kết quả finalize dùng đúng enum DB: Quarantine `PASSED`/`PASSED_WITH_CONDITIONS`/`FAILED`; Customs `CLEARED`/`HELD`/`REJECTED`.
- Không thay đổi badge `ComplianceDossier.status` khi proof BCP/Hải quan đổi trạng thái; hiển thị ba status độc lập.
- Authority decision (S3) do **TS chọn**: `REJECTED` = từ chối hẳn, CDos `CLOSED`; `RETURNED` = sửa và nộp lại, CDos về `IN_PREPARATION`; không giới hạn số lần nộp lại. Không gửi alias `ADDITIONAL_INFO_REQUIRED`; CDos chỉ thành `APPROVED` khi API xác nhận đủ mọi submission bắt buộc.
- `submissionReference` không được đang gắn với CDos khác (`DUPLICATE_SUBMISSION_REFERENCE`) nhưng cùng một CDos được dùng lại mã khi nộp lại; FE hiển thị lỗi từ BE, không tự kiểm tra trùng.
- `REJECT_PROOF` (proof không hợp lệ) khác với finalize có kết quả `FAILED`/`REJECTED`: proof bị `REJECT_PROOF` vẫn `isFinalized = false` và người gửi nộp lại; chỉ bản ghi `isFinalized = true` mới chuyển chỉ đọc.

### 4.1. Trình xem tệp (preview) và tiện ích presigned link dùng chung

> **Lý do:** team vừa quyết định dùng presigned link cho mọi tệp. Để không có ba cách gọi/làm mới link và ba trình xem khác nhau, **Khuyên làm một lần**, Uyên và Dương chỉ import.

**Màn hình:** `SCR-F2-025` Trình xem tệp — xem tài liệu (PDF) hoặc hình ảnh, phóng to, xoay, chuyển trang, tải xuống. Trước đây thuộc Dương, nay chuyển cho Khuyên.

**File thuộc quyền sở hữu của Khuyên (thêm):**

```text
src/shared/components/file-viewer/**      # FileViewer, FilePreviewButton/Modal, thumbnail, so sánh 2 tệp
src/shared/utils/presigned/**             # lấy, cache, làm mới và kiểm tra hết hạn presigned link
```

**Public API đề xuất (chốt ở Giai đoạn 1, không đổi tên sau khi Uyên/Dương đã dùng):**

| Export                                     | Việc làm                                                                                               |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------ |
| `getPresignedUrl(file)`                    | Trả URL còn hiệu lực cho một tệp; dùng cache theo khóa tệp và tự lấy link mới khi sắp/đã hết hạn       |
| `usePresignedUrl(file)`                    | Hook bao `getPresignedUrl`, có trạng thái đang tải/lỗi và tự làm mới trước khi hết hạn                 |
| `downloadFile(file)`                       | Tải tệp qua presigned link (đặt đúng tên tệp)                                                          |
| `<FileViewer files={...} initialIndex? />` | Trình xem đa tệp (dùng cho version nhiều file, ảnh proof BCP/Hải quan, biên nhận/quyết định authority) |
| `<FilePreviewButton file={...} />`         | Nút mở nhanh trình xem trong modal                                                                     |
| `<FileCompare left={...} right={...} />`   | So sánh hai tệp cạnh nhau cho `SCR-F2-UX-005` (Dương dùng cho UC-22/24)                                |

Kiểu dữ liệu tệp chung mà utils nhận (khớp `files[]` trong `api-contract/flow2.md`):

```ts
type FlowFile = {
  fileName: string;
  fileUrl: string; // URL gốc hoặc key mà BE trả; utils quyết định cách chuyển thành presigned
  mimeType?: string;
  fileSizeBytes?: number;
  sortOrder?: number;
};
```

**Điều kiện hoàn thành:**

- Một nơi duy nhất xử lý presigned link (lấy, cache, làm mới, lỗi hết hạn); Uyên/Dương không tự gọi lại.
- Xử lý link hết hạn giữa chừng: tự lấy link mới một lần rồi thử lại, nếu vẫn lỗi thì hiển thị lỗi nghiệp vụ.
- Hỗ trợ PDF, JPG/JPEG/PNG; phóng to, xoay, chuyển trang; dùng được trên điện thoại (ảnh proof hiện trường).
- Không lưu presigned link vào state dài hạn hay localStorage; chỉ cache trong bộ nhớ theo thời hạn.
- Hiển thị được danh sách nhiều tệp của một `DocumentVersion` theo `sortOrder`.
- Có tài liệu ngắn (README trong thư mục) và ví dụ dùng cho Uyên/Dương.

> **Điểm còn mở:** `api-contract/flow2.md` hiện chỉ có `fileUrl` trong response, **chưa có endpoint hay quy ước presigned** (cách BE cấp link: `fileUrl` đã là presigned, hay endpoint riêng lấy link, thời hạn link). Khuyên chốt với backend trước khi viết utils; nếu cần endpoint riêng thì bổ sung vào `api-contract` rồi mới hoàn thiện `getPresignedUrl`.

---

## 5. Quy tắc tránh xung đột khi gộp mã

| File hoặc khu vực                                      | Người sở hữu duy nhất | Quy tắc                                                                                              |
| ------------------------------------------------------ | --------------------- | ---------------------------------------------------------------------------------------------------- |
| `src/app/router.tsx`                                   | Uyên                  | Dương và Khuyên không sửa trực tiếp                                                                  |
| `src/app/route-config.ts`                              | Uyên                  | Tất cả đường dẫn Flow 2 được tích hợp tập trung                                                      |
| `src/features/compliance-catalog/**`                   | Uyên                  | Hai người còn lại không chỉnh sửa                                                                    |
| `src/features/dossier/**`                              | Dương                 | Ngoại lệ: `DossierRequirementsTab.tsx` của UC-19 do Uyên sở hữu                                      |
| `src/features/clearance/**`                            | Khuyên                | Ngoại lệ: Dashboard/Audit files của UC-30/31 do Uyên sở hữu                                          |
| `DossierDetailsPage.tsx`                               | Dương                 | Khuyên chỉ xuất thành phần tab để Dương gắn vào                                                      |
| `AuthorityInspectionTab.tsx`                           | Khuyên                | Dương chỉ sử dụng, không sửa nội dung bên trong                                                      |
| `DossierRequirementsTab.tsx`                           | Uyên                  | Dương chỉ gắn component vào page shell; không sửa logic quản lý DR                                   |
| `DossierDashboardPage.tsx` / `AuditHistoryTab.tsx`     | Uyên                  | Khuyên cung cấp clearance status components qua public exports                                       |
| `src/shared/components/file-viewer/**` (trình xem tệp) | Khuyên                | Uyên và Dương chỉ import public export, không sửa                                                    |
| `src/shared/utils/presigned/**`                        | Khuyên                | Chỉ Khuyên viết logic lấy/làm mới presigned link; Uyên/Dương gọi `getPresignedUrl`/`usePresignedUrl` |
| Thanh điều hướng bên trái                              | Uyên                  | Chỉ tích hợp sau khi đường dẫn của ba feature đã thống nhất                                          |

### Quy tắc import giữa các feature

- `dossier` được phép sử dụng `AuthorityInspectionTab` từ `clearance`.
- Mọi feature (`compliance-catalog`, `dossier`, `clearance`) hiển thị/tải tệp chỉ qua `shared/components/file-viewer` và `shared/utils/presigned`; cấm tự gắn `fileUrl` thẳng vào `<img>`, `<a>`, `<iframe>` và cấm tự viết bản preview/presign riêng.
- `clearance` chỉ điều hướng tới trang hồ sơ bằng đường dẫn; không import trang hoặc hook nội bộ của `dossier`.
- `compliance-catalog` sau khi khởi tạo thành công chỉ điều hướng tới trang hồ sơ; không import thành phần nội bộ của `dossier`.
- `DossierRequirementsTab` do Uyên sở hữu chỉ dùng public page context/DTO của `dossier`, không import hook nội bộ do Dương quản lý.
- Không tạo một file `types.ts` hoặc `services.ts` chung cho toàn bộ Flow 2.
- Thành phần chỉ được chuyển vào `src/shared` khi có từ hai feature cùng sử dụng và đã chỉ định một người sở hữu.

---

## 6. Thành phần dùng chung

Ba màn hình dùng chung sau không tạo thành feature riêng:

| Mã màn hình  | Thành phần               | Cách xử lý                                                                |
| ------------ | ------------------------ | ------------------------------------------------------------------------- |
| `SCR-F2-026` | Hộp thoại xác nhận chung | Dùng lại thành phần xác nhận hiện có trong `src/shared/components/common` |
| `SCR-F2-027` | Thông báo lỗi nghiệp vụ  | Dùng lại thành phần lỗi hoặc thông báo nổi hiện có                        |
| `SCR-F2-028` | Thông báo thành công     | Dùng lại hệ thống thông báo thành công hiện có                            |

Nếu cần thay đổi thành phần dùng chung, cả nhóm phải chọn một người thực hiện thay vì ba người cùng sửa.

---

## 7. Thứ tự triển khai

### Giai đoạn 1 — Thống nhất điểm nối

1. Chốt tên ba feature và đường dẫn trang.
2. Chốt các mã định danh truyền giữa trang: `bookingId`, `dossierId`, `documentId`, `quarantineProofId`, `customsClearanceProofId`.
3. Dương tạo trước khung `DossierDetailsPage` và vị trí gắn tab của Khuyên.
4. Khuyên tạo trước tệp xuất `AuthorityInspectionTab` để Dương có thể tích hợp mà không phải chờ giao diện hoàn chỉnh.
   4b. **Khuyên làm sớm nhất** khung `shared/utils/presigned` (chốt cách lấy link với backend) và `FileViewer` bản dùng được (mock link cũng được) để Uyên/Dương dùng ngay; đóng băng tên export trước khi hai người còn lại gắn vào.
5. Dương chốt page context cho `DossierRequirementsTab`; Khuyên chốt clearance status exports/read DTO để Uyên triển khai UC-30/31 mà không sửa service nội bộ.

### Giai đoạn 2 — Phát triển song song

- Uyên làm trong `compliance-catalog` và đúng ba file/component đã chỉ định cho UC-19/30/31.
- Dương chỉ làm trong `dossier`; dùng `FileViewer`/presigned utils của Khuyên.
- Khuyên làm trong `clearance`, `shared/components/file-viewer` và `shared/utils/presigned`.
- Chỉ Uyên sửa bộ định tuyến trung tâm.

### Giai đoạn 3 — Tích hợp

1. Dương gắn `AuthorityInspectionTab` vào trang chi tiết hồ sơ.
2. Uyên thêm toàn bộ đường dẫn và mục điều hướng.
3. Kiểm tra điều hướng từ yêu cầu vận chuyển sang áp dụng bộ mẫu.
4. Kiểm tra điều hướng từ áp dụng bộ mẫu sang chi tiết hồ sơ.
5. Kiểm tra điều hướng từ bảng điều khiển sang chi tiết hồ sơ.
6. Kiểm tra điều hướng từ lịch sử kiểm toán sang lịch sử phiên bản giấy tờ.
7. Kiểm tra quyền truy cập của từng vai trò.

---

## 8. Tổng hợp khối lượng

| Thành viên | Trường hợp sử dụng | Màn hình tối thiểu | Đường dẫn giao diện lập trình | Trách nhiệm bổ sung                                                              |
| ---------- | -----------------: | -----------------: | ----------------------------: | -------------------------------------------------------------------------------- |
| Uyên       |                  6 |                 11 |                            21 | Catalog/template, quản lý DR, Dashboard/Audit, router/navigation                 |
| Dương      |                  6 |                  7 |                             9 | Customer/TS dossier view, document lifecycle (dùng File Viewer của Khuyên)       |
| Khuyên     |                  6 |                  7 |    10 (+ presigned, chờ chốt) | Authority submission, BCP, Customs, **File Viewer + presigned utils dùng chung** |

Mỗi người có đúng **6 use case**. Số màn hình/API không bằng tuyệt đối vì độ phức tạp khác nhau: Dương chịu workflow document/version/review, Khuyên chịu form hiện trường, finalize bất biến và phần dùng chung (File Viewer, presigned), Uyên chịu nhiều màn hình đọc cùng router/navigation.

Ước lượng tương đối theo độ phức tạp FE (không phải story point chính thức): **Uyên 17 — Dương 16 — Khuyên 18**. Uyên có nhiều màn hình hơn nhưng phần lớn là CRUD/read-only; Dương có workflow document/version/review nặng nhưng không còn phải làm trình xem tệp; Khuyên có form hiện trường mobile upload, nhiều role, immutable finalize và nhận thêm File Viewer + presigned utils (khối lượng ~2 điểm).

---

## 9. Đối chiếu use case và các task FE không có thẻ UC riêng

### Kết quả coverage

- **Không thiếu use case:** UC-16 → UC-31 đều đã có đúng một người FE phụ trách.
- Uyên: UC-16, 17, 18, 19, 30, 31.
- Dương: UC-20, 21, 22, 23, 24, 25.
- Khuyên: UC-26, 27, 28a, 28b, 29a, 29b.
- Các mục dưới đây không phải use case mới; đây là component/UX hoặc task tích hợp cần tạo thẻ kỹ thuật riêng nếu board chỉ đang có thẻ UC.

### Owner cho các hạng mục UX bổ sung

| Hạng mục                                              | UC liên quan              | Owner chính | Ghi chú phối hợp                                                                             |
| ----------------------------------------------------- | ------------------------- | ----------- | -------------------------------------------------------------------------------------------- |
| `SCR-F2-UX-001` Quick Action Sidebar                  | UC-19, 23, 24, 25, 26, 27 | **Dương**   | Uyên cung cấp DR actions; Khuyên cung cấp authority state qua public components              |
| `SCR-F2-UX-002` Drag & Drop Multi-file Upload         | UC-21, 22                 | **Dương**   | Dùng chung validation file/expiry trong feature `dossier`                                    |
| `SCR-F2-UX-003` DR Checklist Progress per Horse       | UC-20                     | **Dương**   | Dùng `horseId`; progress chỉ tính mandatory DR                                               |
| `SCR-F2-UX-004` Notification Inbox/Bell               | UC-24, 25, 28a, 29a       | **Flow 8**  | Ngoài feature Flow 2; Uyên chỉ nối route/navigation nếu component Flow 8 đã có               |
| `SCR-F2-UX-005` Side-by-Side Document Comparison      | UC-22, 24                 | **Dương**   | Dùng `<FileCompare>` do Khuyên cung cấp trong File Viewer                                    |
| `SCR-F2-UX-006` Microchip Verification Checklist      | UC-28b                    | **Khuyên**  | Chặn Finalize khi chưa tick đủ 100% Horse                                                    |
| `SCR-F2-UX-007` Urgent Risk CDos Alert Banner         | UC-30                     | **Uyên**    | Dùng cùng filter của Dashboard                                                               |
| `SCR-F2-UX-008` Export Report Format Selector         | UC-30 ALT-01              | **Uyên**    | Giữ nguyên filter hiện tại khi export                                                        |
| `SCR-F2-UX-009` Real-time Booking Status Change Alert | UC-18 EXC-03              | **Uyên**    | Nhận tín hiệu từ API/Flow 8, reload CDos và khóa action theo `writeLocked`/`writeLockReason` |
| `SCR-F2-UX-010` Mobile Trip Status Hub                | UC-28a, 29a               | **Khuyên**  | Responsive Web cho Escort/Driver, không phải native app                                      |

### Thẻ kỹ thuật bổ sung nên có trên board

| Thẻ kỹ thuật                                                                                     | Owner                          | Lý do không gắn riêng vào một UC                                          |
| ------------------------------------------------------------------------------------------------ | ------------------------------ | ------------------------------------------------------------------------- |
| Tích hợp router và sidebar Flow 2                                                                | **Uyên**                       | Dùng chung UC-16→31                                                       |
| Khung `DossierDetailsPage` và điểm gắn tab clearance                                             | **Dương**                      | Điểm tích hợp giữa UC-19→25 và UC-26→29b                                  |
| `DossierRequirementsTab` contract                                                                | **Uyên**                       | Component UC-19 được Dương gắn vào page shell                             |
| `AuthorityInspectionTab` contract                                                                | **Khuyên**                     | Component dùng trong trang do Dương sở hữu                                |
| Shared File Viewer + presigned utils (`shared/components/file-viewer`, `shared/utils/presigned`) | **Khuyên**                     | Uyên/Dương dùng qua public export cho UC-20, 21, 22, 23, 24, 28b, 29b, 27 |
| Confirmation/Error/Success components (`SCR-F2-026`→`028`)                                       | **Owner của UC gọi component** | Tái sử dụng shared UI, không phải nghiệp vụ độc lập                       |
| Notification Inbox                                                                               | **Flow 8**                     | Flow 2 chỉ phát notification event và deep-link                           |

## 10. Điểm còn mở và cách FE cô lập thay đổi

ERD V7 đã bổ sung actor, soft-delete DR, permit fields, `isRequired`, `submitted_note`, `ata_carnet_expiry_date`, `CatalogAuditLog`; luồng cơ quan không chấp thuận đã chốt thành hai luồng `REJECTED`/`RETURNED`. Điểm còn mở của Flow 2:

1. **Presigned link:** `api-contract/flow2.md` chưa mô tả cách BE cấp link (`fileUrl` đã là presigned hay có endpoint riêng, thời hạn link). Khuyên chốt với backend; FE chỉ phụ thuộc vào `getPresignedUrl`/`usePresignedUrl` nên khi BE đổi cách cấp link chỉ sửa trong `shared/utils/presigned`.
2. **G32 (chờ backend):** unique của `DossierRequirement` không chặn trùng khi `horseId = null` và DR optional đã xóa mềm còn chiếm chỗ. FE vẫn xử lý lỗi `DR_DUPLICATE` từ BE, không tự suy đoán.
3. Nộp lại sau `RETURNED` hiện không giới hạn số lần; nếu team thêm giới hạn thì FE đọc lỗi từ BE, không hardcode số lần.

Tất cả trang phải gọi máy chủ qua `services.ts` của feature, không gọi trực tiếp thư viện HTTP. Enum và DTO dùng đúng tên trong `api-contract/flow2.md`; đặc biệt không giữ alias `*-records` hoặc `ADDITIONAL_INFO_REQUIRED` trong code mới.
