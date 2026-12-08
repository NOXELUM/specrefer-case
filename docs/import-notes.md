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
Hiện tại (nhánh `fill-ids`): 85 file trước khi tách node; sau khi tách BR/API/ENT là 244 file, xem mục "Sau import: thu phạm vi flow 1–4 và đánh lại ID" bên dưới.

## Quyết định

- **UC-07** (cập nhật 2026-12-01, commit `fix-uc07:`): giữ bản trong
  `use-case/use-case-details/flow1/UC-07-create-transport-booking.md` (105 dòng), đặt tại
  `specs/use-cases/use-case-details/flow1/` như các file flow1 khác; bỏ bản ở gốc nguồn
  `UC-07-create-transport-booking.md` (373 dòng). Lý do: theo xác nhận của chủ tài liệu.
  - Quyết định trước đó (đã thay thế): giữ bản 373 dòng ở `specs/use-cases/`, bỏ bản flow1.
  - Sau khi đánh lại ID (commit `b006f12`): file này là `UC-08-create-transport-booking.md`.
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

## Sau import: thu phạm vi flow 1–4 và đánh lại ID

### Commit của nhóm trên `import-pool` (2026-12-01)

| Commit | Nội dung |
|---|---|
| `f70545c` | Gộp và dọn API flow 1–4. Xóa `api/flow5.md`, `api/flow6.md`, `incident-severity-cancel-vehicle-lock.md`, `route-plan-change-vehicles.md`, `be-thay-doi-04-11-cho-fe.md`, `datetime-utc-convention.md`, `dossier-template-recommendation.md`, `flow5-be-viec-can-sua-flow3-flow4.md`. `specs/api/` còn 4 file. |
| `40d06d9` | Thu phạm vi về flow 1–4. Chuyển 15 UC từ flow5/flow6 vào flow1–4 (hóa đơn → flow1, bảng giá → flow2, sự cố/chi phí khẩn cấp/đổi xe → flow3, báo sự cố/cảnh báo/bàn giao → flow4). Xóa `flow5-tom-tat-use-case.md`, UC-63…66, UC-71…75, UC-77 (flow6) và `flow7/AI-001.md`. |
| `b006f12` | Đánh lại UC liên tục `UC-01`…`UC-72` theo thứ tự flow (flow1 = 01–21, flow2 = 22–41, flow3 = 42–62, flow4 = 63–72), bỏ hậu tố a/b. Sửa tham chiếu trong catalog, API, business-rules, overview, data dictionary. |

### Nhánh `fill-ids` (tạo từ `b006f12`)

- `NOT_USE_UC-50-update-leg-status.md` chuyển ra `archive/` (ngoài `specs/`), vì UC-50 nay là `UC-50-cancel-draft-route-plan`.
- Thêm ID vào H1 của 5 file chưa có ID (giữ tên file vì đang được nhắc/link: `overall.md` trong 5 UC và `memo.md`,
  link `(incident_manual.md)` ở `business-rules.md`):

  | File | ID |
  |---|---|
  | `00-overview/overall.md` | `OV-01` |
  | `00-overview/personas.md` | `OV-02` |
  | `00-overview/entities.md` | `OV-03` |
  | `00-overview/memo.md` | `OV-04` |
  | `business-rules/incident_manual.md` | `MAN-01` |

- Tách node bằng `tools/split_nodes.py` (phạm vi: `docs/scope-ids.txt`, toàn bộ BR, nhóm API, ENT):
  - File gốc chuyển nguyên văn sang `archive/split-sources/` (ngoài `specs/`): `business-rules.md`, `api/flow1–4.md`,
    data dictionary v10. File `.dbml` giữ ở `specs/entities/`, không tách.
  - BR: mỗi heading `### BR-…:` một file `business-rules/BR-xxx.md` (73, gồm `BR-BOOKING-02`).
  - API: mỗi nhóm `##` có endpoint một file `api/flow<N>/API-F<N>-<NHÓM>.md` (33), dòng `Mã endpoint:` liệt kê 175 mã.
  - ENT: mỗi bảng `` # n. `Bảng` `` của data dictionary một file `entities/ENT-<Bảng>.md` (58).
  - Mỗi file mới: dòng `# ID: tiêu đề`, dòng `Nguồn: <file gốc>:<dòng>`, (API) dòng `Mã endpoint:`, rồi thân chép nguyên văn
    từng byte. Kiểm chứng ghép lại = file gốc từng byte: OK cho cả 6 file. Ánh xạ: [split-map.md](split-map.md).
  - Phần không thuộc lát cắt **không có trong `specs/`**, chỉ còn ở file gốc trong `archive/split-sources/`: lời mở đầu và heading
    nhóm `##` của business-rules, Phụ lục mã định danh; các nhóm API không có endpoint (Mục lục, Quy ước chung, Quy tắc nghiệp vụ,
    Object dùng chung, Field BE tính, Thông báo BE ghi, Mapping UC → API, Lưu OTP); phần Quy ước đầu data dictionary. Chờ nhóm bàn.
  - `RP8` có trong 2 nhóm: heading ở `API-F3-ROUTE-PLAN`, dòng bảng ở `API-F3-XAC-NHAN-PHAP-LY-CUA-TS`.
- `tools/check_links.py`: mỗi file `.md` trong `specs/` là một node, ID ở đầu H1; tên file bắt đầu bằng ID
  (trừ `00-overview/*` và `incident_manual.md`, giữ tên cũ). Không quét 2 file catalog UC và file `.dbml`.
  - Link (front matter `links:`, tùy chọn) chỉ trỏ tới ID node; mã endpoint không làm đích link (báo lỗi, gợi ý nhóm chứa mã),
    ghi mã vào `why`.
  - `depended_by` phải khớp tuyệt đối với `depends_on` cả hai chiều (viết tay, không tự sinh) — chờ nhóm chốt.
  - Endpoint nhắc trong văn bản nhưng không có mã (uploads, notifications, `compliance-dossier/preview`) link tới nhóm API chứa nó.
  - Kết quả trên `fill-ids`: 241 tài liệu (UC 72, OV 4, MAN 1, BR 73, API 33, ENT 58), 175 mã endpoint, 0 lỗi.
    Danh sách đầy đủ: [docs/inventory.md](inventory.md).
- `spec-fix:` BR-033 = 24 giờ (quyết định của chủ tài liệu) áp thêm cho các file chuyển vào flow 3–4 sau đợt spec-fix đầu: `UC-72` dòng 268, `UC-59` dòng 68 và 207, `API-F3-CHUYEN-LO-TRINH-CHI-PHI-KHAN-CAP-KHI-CO-SU-CO` dòng 144 (ví dụ JSON) và 169. Hai dòng API này nay khác bản gốc trong `archive/split-sources/api/flow3.md` (archive là bản chụp lúc tách).
- Còn nhắc nhưng không có định nghĩa: `BR-PL-01`…`BR-PL-04` (UC-40), `BR-PL-05` (UC-41); định nghĩa cũ nằm trong `price-list.md` đã bỏ.

### Ánh xạ UC cũ → mới

ID cũ là ID lúc import (trước `b006f12`); cột Flow là thư mục trước khi đánh lại.

| ID mới | ID cũ | Flow | File hiện tại |
|---|---|---|---|
| UC-01 | UC-01 | flow1 | `UC-01-register-customer-account.md` |
| UC-02 | UC-02 | flow1 | `UC-02-login-and-authorization.md` |
| UC-03 | UC-03 | flow1 | `UC-03-forgot-reset-password.md` |
| UC-04 | UC-04 | flow1 | `UC-04-change-password.md` |
| UC-05 | UC-05-a | flow1 | `UC-05-update-profile.md` |
| UC-06 | UC-05-b | flow1 | `UC-06-manage-user-accounts.md` |
| UC-07 | UC-06 | flow1 | `UC-07-logout.md` |
| UC-08 | UC-07 | flow1 | `UC-08-create-transport-booking.md` |
| UC-09 | UC-08-a | flow1 | `UC-09-manage-owned-horses.md` |
| UC-10 | UC-08-b | flow1 | `UC-10-manage-booking-horses.md` |
| UC-11 | UC-09 | flow1 | `UC-11-update-transport-booking.md` |
| UC-12 | UC-10 | flow1 | `UC-12-cancel-transport-booking.md` |
| UC-13 | UC-11 | flow1 | `UC-13-view-transport-bookings-list.md` |
| UC-14 | UC-12 | flow1 | `UC-14-view-transport-booking-details.md` |
| UC-15 | UC-13 | flow1 | `UC-15-approve-transport-booking.md` |
| UC-16 | UC-14 | flow1 | `UC-16-reject-transport-booking.md` |
| UC-17 | UC-15 | flow1 | `UC-17-view-booking-status-history.md` |
| UC-18 | UC-67 | flow1 (trước đó flow6) | `UC-18-create-invoice.md` |
| UC-19 | UC-68 | flow1 (trước đó flow6) | `UC-19-issue-invoice.md` |
| UC-20 | UC-69 | flow1 (trước đó flow6) | `UC-20-view-invoice.md` |
| UC-21 | UC-70 | flow1 (trước đó flow6) | `UC-21-record-payment.md` |
| UC-22 | UC-16 | flow2 | `UC-22-manage-regulatory-catalog.md` |
| UC-23 | UC-17 | flow2 | `UC-23-manage-document-templates.md` |
| UC-24 | UC-18 | flow2 | `UC-24-apply-document-template-to-booking.md` |
| UC-25 | UC-19 | flow2 | `UC-25-manage-route-legal-requirements.md` |
| UC-26 | UC-20 | flow2 | `UC-26-view-booking-legal-dossier.md` |
| UC-27 | UC-21 | flow2 | `UC-27-upload-legal-medical-documents.md` |
| UC-28 | UC-22 | flow2 | `UC-28-update-replace-uploaded-documents.md` |
| UC-29 | UC-23 | flow2 | `UC-29-verify-approve-document.md` |
| UC-30 | UC-24 | flow2 | `UC-30-request-document-revision.md` |
| UC-31 | UC-25 | flow2 | `UC-31-request-missing-documents.md` |
| UC-32 | UC-26 | flow2 | `UC-32-record-dossier-submission-to-authorities.md` |
| UC-33 | UC-27 | flow2 | `UC-33-update-authority-review-result.md` |
| UC-34 | UC-28a | flow2 | `UC-34-submit-bcp-quarantine-inspection-proof.md` |
| UC-35 | UC-28b | flow2 | `UC-35-verify-record-quarantine-inspection-result.md` |
| UC-36 | UC-29a | flow2 | `UC-36-submit-customs-clearance-proof.md` |
| UC-37 | UC-29b | flow2 | `UC-37-verify-record-customs-clearance-result.md` |
| UC-38 | UC-30 | flow2 | `UC-38-track-dossier-completion-progress.md` |
| UC-39 | UC-31 | flow2 | `UC-39-view-dossier-audit-history.md` |
| UC-40 | UC-78 | flow2 (trước đó flow6) | `UC-40-manage-price-list.md` |
| UC-41 | UC-79 | flow2 (trước đó flow6) | `UC-41-manage-price-list-item.md` |
| UC-42 | UC-32 | flow3 | `UC-42-view-approved-transport-bookings.md` |
| UC-43 | UC-33 | flow3 | `UC-43-create-route-plan.md` |
| UC-44 | UC-34 | flow3 | `UC-44-create-overall-transport-plan.md` |
| UC-45 | UC-35 | flow3 | `UC-45-edit-overall-transport-plan.md` |
| UC-46 | UC-36 | flow3 | `UC-46-assign-personnel.md` |
| UC-47 | UC-37 | flow3 | `UC-47-manage-contingency-route-plans.md` |
| UC-48 | UC-38 | flow3 | `UC-48-view-route-plan.md` |
| UC-49 | UC-39 | flow3 | `UC-49-update-route-plan.md` |
| UC-50 | UC-40 | flow3 | `UC-50-cancel-draft-route-plan.md` |
| UC-51 | UC-41 | flow3 | `UC-51-manage-transport-providers.md` |
| UC-52 | UC-42 | flow3 | `UC-52-select-outsource-transport-services.md` |
| UC-53 | UC-43 | flow3 | `UC-53-view-specialized-vehicles.md` |
| UC-54 | UC-44 | flow3 | `UC-54-add-specialized-vehicle.md` |
| UC-55 | UC-45 | flow3 | `UC-55-update-vehicle-information.md` |
| UC-56 | UC-46 | flow3 | `UC-56-update-vehicle-status.md` |
| UC-57 | UC-47 | flow3 | `UC-57-approve-route-plan-before-departure.md` |
| UC-58 | UC-48 | flow3 | `UC-58-approve-route-plan-change-during-transit.md` |
| UC-59 | UC-58 | flow3 (trước đó flow5) | `UC-59-manual-route-decision-incident.md` |
| UC-60 | UC-59 | flow3 (trước đó flow5) | `UC-60-submit-emergency-cost-request.md` |
| UC-61 | UC-61-a | flow3 (trước đó flow5) | `UC-61-approve-emergency-cost.md` |
| UC-62 | UC-61-b | flow3 (trước đó flow5) | `UC-62-change-vehicle-mid-trip.md` |
| UC-63 | UC-49 | flow4 | `UC-63-view-transport-progress.md` |
| UC-64 | UC-51 | flow4 | `UC-64-record-horse-health-log.md` |
| UC-65 | UC-52 | flow4 | `UC-65-add-horse-condition-notes-and-photos.md` |
| UC-66 | UC-53 | flow4 | `UC-66-track-realtime-location.md` |
| UC-67 | UC-54 | flow4 | `UC-67-view-horse-health-status.md` |
| UC-68 | UC-55 | flow4 (trước đó flow5) | `UC-68-report-vehicle-traffic-incident.md` |
| UC-69 | UC-56 | flow4 (trước đó flow5) | `UC-69-report-horse-health-incident.md` |
| UC-70 | UC-57 | flow4 (trước đó flow5) | `UC-70-receive-emergency-alerts.md` |
| UC-71 | UC-60 | flow4 (trước đó flow5) | `UC-71-record-emergency-cost-utilization.md` |
| UC-72 | UC-62 | flow4 (trước đó flow6) | `UC-72-process-final-handover-record.md` |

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

## Nhánh links-br

- Tách từ `fill-ids` (fd3b7f0). Xóa `specs/use-cases/usecase-catalog.md` và `usecase-catalog-english.md` (còn trong lịch sử git).
- Thêm front matter link cho BR và `MAN-01`; chi tiết và điểm cần duyệt: [LINK_CHANGELOG.md](LINK_CHANGELOG.md).

## Sửa chỗ lệch đặc tả (flow 3, 2026-12-08)

- `UC-47` EXC-01: tách hai mã lỗi theo `API-F3-ROUTE-PLAN` (`BACKUP_NOT_ANCHORED`, `IDENTICAL_CONTINGENCY_ROUTE`).
- `UC-47` AC-001: chỉ thông báo TS khi `SUBMIT_FOR_LEGAL_REVIEW`, theo RP1.
- `API-F3-ROUTE-PLAN`: trạng thái chặng trong ví dụ RP1 `PENDING` → `PLANNED`, theo `ENT-RoutePlanRoute` và BR-046.
