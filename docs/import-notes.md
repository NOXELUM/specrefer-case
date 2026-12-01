# Ghi chú import case specs (Pegaxus)

## Nguồn

- Thư mục nguồn: `pegaxus-document` (bản cục bộ của nhóm, chỉ đọc).
- Commit nguồn: `d2a8c28da728cbc52ae2da75748f0d16736b5f1c`, ngày `2026-11-11T15:25:47+07:00`.
- File được chép từ **working tree** của nguồn tại ngày import (2026-12-01), không phải từ HEAD:
  - 169 file khác HEAD **chỉ ở ký tự xuống dòng** (CRLF/LF); `git diff --ignore-cr-at-eol` rỗng.
  - `UC-07-create-transport-booking.md` ở gốc nguồn **chưa được commit** (untracked).
- Bản lưu trữ đầy đủ, chưa anonymize: nhánh `source-full`, thư mục `source/pegaxus-document/`
  (232 file; bỏ `.git`, `.vscode`, `.gitignore`). Không merge nhánh đó.
- Nội dung file trong `specs/` được chép nguyên byte; thay đổi duy nhất sau đó là commit `anon:`
  (và `tools/anonymize.py` chạy trên UC-07 flow1 trong commit `fix-uc07:`).

## Ánh xạ

| Nguồn | Đích | Số file |
|---|---|---|
| `overview/*` | `specs/00-overview/` | 4 |
| `business/business-rules.md`, `business/incident_manual.md` | `specs/business-rules/` | 2 |
| `use-case/usecase-catalog.md`, `usecase-catalog-english.md` | `specs/use-cases/` | 2 |
| `use-case/use-case-details/flow1..7/` (đủ 85 file, gồm UC-07 flow1) | `specs/use-cases/use-case-details/` | 85 |
| `api-contract/*.md` | `specs/api/` | 12 |
| `dbdiagram/racehorse_transport_physical_erd_final_v10.dbml` | `specs/entities/` | 1 |
| `dbdiagram/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md` | `specs/entities/dictionaryDB-Pegaxus/` | 1 |
| — | `specs/requirements/` | 0 (nguồn không có tài liệu requirement riêng) |

Tổng: 107 file (118 lúc import, bỏ 11 file business-rules ngày 2026-12-01).

## Quyết định

- **UC-07** (cập nhật 2026-12-01, commit `fix-uc07:`): giữ bản trong
  `use-case/use-case-details/flow1/UC-07-create-transport-booking.md` (105 dòng), đặt tại
  `specs/use-cases/use-case-details/flow1/` như các file flow1 khác; bỏ bản ở gốc nguồn
  `UC-07-create-transport-booking.md` (373 dòng). Lý do: theo xác nhận của chủ tài liệu.
  - Quyết định trước đó (đã thay thế): giữ bản 373 dòng ở `specs/use-cases/`, bỏ bản flow1.
- **UC-50**: giữ `use-case-details/flow4/NOT_USE_UC-50-update-leg-status.md`, nguyên tên và đường dẫn,
  vì 6 file khác trong import còn nhắc tới UC-50: `usecase-catalog.md`, `usecase-catalog-english.md`,
  `UC-49-view-transport-progress.md`, `UC-53-track-realtime-location.md`, `api/flow4.md`,
  `business-rules/Role_Permission_Matrix_And_RACI.md`.
  Sau commit `spec-fix:` (2026-12-01) các tham chiếu UC-50 trong use case và catalog đã xóa; file vẫn giữ.
  Nhánh `fill-ids`: chuyển file ra `archive/NOT_USE_UC-50-update-leg-status.md` (ngoài `specs/`), vì sau khi đánh lại
  ID, UC-50 là `UC-50-cancel-draft-route-plan`.
- **business-rules** (2026-12-01): theo quyết định của nhóm, `specs/business-rules/` chỉ giữ
  `business-rules.md` và `incident_manual.md`; bỏ 11 file còn lại (liệt kê ở bảng dưới).
  Áp lại sau khi kéo commit nhóm `2ca9799`, `6c88e0d` (các commit này có sửa `BOOKING_CANCELLATION_CASCADE.md`,
  `Role_Permission_Matrix_And_RACI.md`, `quotation.md`; bản sửa còn trong lịch sử git).
  Hệ quả: hết định nghĩa BR trùng trong `price-list.md`.
  Các file còn lại vẫn nhắc tên file đã bỏ (chữ thường, không phải link):
  `BOOKING_CANCELLATION_CASCADE.md` (api/flow1.md, UC-10), `quotation.md` (api/flow6.md, UC-78, data dictionary v10),
  `price-list.md` (api/flow6.md), `Role_Permission_Matrix_And_RACI.md` (api/flow5.md, api/flow6.md),
  `VEHICLE_REPLACEMENT_MID_TRIP_FLOW.md` (UC-61-b, api/incident-severity-cancel-vehicle-lock.md,
  api/route-plan-change-vehicles.md).

## File đã bỏ và lý do

### Bỏ sau import (11, 2026-12-01) — theo quyết định của nhóm, chỉ giữ `business-rules.md` và `incident_manual.md`

| File (nguồn → đích đã xóa) |
|---|
| `business/Country_Pair_Document_Matrix_DB_Ready.md` |
| `business/CR_Seed_Data_Specification_DB_V7.md` |
| `business/E2E_EdgeCaseSystem.md` |
| `business/E2E_TestResults.md` |
| `business/EU_UK_Racehorse_Transport_Documents_Specification.md` |
| `business/price-list.md` |
| `business/process-llm-only.md` |
| `business/quotation.md` |
| `business/Role_Permission_Matrix_And_RACI.md` |
| `Backend.Everything/BOOKING_CANCELLATION_CASCADE.md` |
| `Backend.Everything/VEHICLE_REPLACEMENT_MID_TRIP_FLOW.md` |

### Bỏ lúc import (116)

| File | Lý do |
|---|---|
| `UC-07-create-transport-booking.md` (gốc nguồn, 373 dòng, chưa commit ở nguồn) | Theo xác nhận của chủ tài liệu: giữ bản UC-07 trong flow1 |
| `business/estimate.md` | Trùng nội dung với `estimate.md` (ước lượng công việc, không phải spec) |
| `estimate.md` | Ước lượng công việc, không phải spec |
| `business/process-human-only.docx` | File nhị phân |
| `business/state-machine/*.png` (12 file: authority-submission, booking-status, claim, compliance-document, dossier-requirement, emergency-receipt, handover, incident, route-plan, segment, transport-plan, transport-status) | Ảnh; thư mục không có md |
| `api-contract/1792946129070_…_0ef9cca3d257f2f9e268669837e6714c.jpg` | Ảnh |
| `api-contract/validation-limits.json` | Không phải md |
| `dbdiagram/racehorse_transport_physical_erd_final_v2.dbml` … `_v9.dbml` (8 file) | Chỉ giữ v10 |
| `dbdiagram/racehorse_transport_physical_erd_final_v2.dbdiagram` | File cấu hình view rỗng, không phải v10 |
| `dbdiagram/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v5.md` | Chỉ giữ v10 |
| `dbdiagram/Conceptual/Pegaxus_Conceptual_ERD_v2.drawio` | ERD conceptual v2, không phải v10 |
| `dbdiagram/Conceptual/Pegaxus_Conceptual_ERD_v2.xml` | Trùng nội dung với file `.drawio` |
| `screen/` (17 file: `flow2-frontend-task-assignment.md`, `flow2-screen-data-llm-only`, `flow2-screen-inventory.md`, `flow3-frontend-task-assignment.md`, `flow3-screen-inventory.md`, `flow4-flow62-screen-inventory.md`, `flow4-frontend-task-assignment.md`, `flow4-screen-inventory.md` (rỗng), `flow5-frontend-task-assignment.md`, `flow5-screen-inventory.md`, `flow6-frontend-task-assignment.md`, `flow6-screen-inventory.md`, `PLAYWRIGHT-DEMO.md`, `PLAYWRIGHT.md`, `price-list-frontend-task-assignment.md`, `price-list-screen.md`, `update-2026-10-27-frontend-task-assignment.md`) | Màn hình / task FE, ngoài phạm vi thí nghiệm |
| `data/` (6 file: `README.md`, `compliance_requirements_master_json.md`, `locations.json`, `locations-camelcase.json`, `locations-300-backup.json`, `locations-camelcase-300-backup.json`) | Dữ liệu seed, không phải spec |
| `Backend.Everything/clear-flow/` (10 file: `BACKGROUND_JOBS.md`, `COST_ESTIMATION_PROPOSAL.md`, `E2E_FLOW_GUIDE.md`, `EMAIL_SYSTEM.md`, `GEOFENCE_RADIUS_CHECK.md`, `GOOGLE_LOGIN_FLOW.md`, `SEPAY_IPN_FLOW.md`, `SEPAY_PAYMENT_IMPLEMENTATION_SPEC.md`, `SEPAY_PAYMENT_INTEGRATION.md`, `SIGNALR_NOTIFICATION.md`) | Chi tiết triển khai BE |
| `Backend.Everything/fix-bug/` (4 file: `FE_API_CHANGES_2026-10-18.md`, `flow5-be-viec-can-sua-flow3-flow4.md`, `HUY_WORK_LOG_2026-10-16.md`, `VALIDATION_UX_AUDIT.md`) | Nhật ký sửa lỗi BE |
| `Backend.Everything/tasks/` (2 file: `task-flow3-backend-dotnet.md`, `task-flow4-backend-dotnet.md`) | Phân task BE |
| `handover.md` | Biên bản bàn giao validation, không lấy theo quyết định |
| `BE-handover.md` | Biên bản bàn giao BE |
| `fe-fix-transport-audit-schema.md` | Hướng dẫn sửa lỗi FE |
| `alignment.md` | Báo cáo kiểm toán FE/BE so với tài liệu |
| `202610161705handover.md`, `20261061705handover.md` | Rà soát enum DB v8→v9; hai file trùng nhau |
| `caythumuc.txt` | Cây thư mục, không phải spec |
| `present.md` | Tài liệu thuyết trình |
| `demo-checklist-horse-left-behind.md` | Checklist demo |
| `swp391-pegaxus-deprecated/` (29 file) | Tài liệu cũ, đã deprecated |
| `template/` (4 file: `template-SystemTest.md`, `template-TDD.md`, `template-UnitTest.md`, `template-US.md`) | Khuôn mẫu |
| `report/Copy of Template0_AI Usage Report.xlsx` | Báo cáo, file nhị phân |
| `README.md`, `LICENSE` | File meta của repo nguồn (có trong `source-full`) |
| `.gitignore`, `.vscode/settings.json` | Cấu hình repo/editor của nguồn |
