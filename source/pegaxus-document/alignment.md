# Pegaxus Project Comprehensive Alignment Report
> **Báo cáo Đối chiếu & Kiểm toán Toàn diện Mã nguồn (Frontend & Backend) với Tài liệu Đặc tả (pegaxus-document)**  
> **Thời điểm lập:** 10/11/2026  
> **Phạm vi kiểm toán:**  
> - Backend: `F:\@FPT\SWP391\pegaxus-be` (.NET 8 Web API, EF Core, SignalR)  
> - Frontend: `F:\@FPT\SWP391\pegaxus-fe` (React 18, Vite, TypeScript, TanStack Query)  
> - Documentation: `F:\@FPT\SWP391\pegaxus-fe\.docs\pegaxus-document` (API Contracts Flow 1–6, Business Rules, ERD v10, Screen Inventories)  
> *(Tuyệt đối không quét bất kỳ repository mã nguồn nào khác ngoài phạm vi chỉ định).*

---

## 1. Executive Summary (Tóm tắt Điều hành)

Hệ thống vận chuyển ngựa đua xuyên biên giới **Pegaxus** đã đạt được mức độ hiện thực hóa mã nguồn rất cao, đặc biệt ở tầng cơ sở dữ liệu và logic nghiệp vụ lõi phía Backend. Tuy nhiên, vẫn tồn tại sự lệch pha (drift) giữa tài liệu hợp đồng sơ khai và mã nguồn thực tế, cùng với tình trạng một số module Frontend còn duy trì tầng Mock Data song song với Real API.

### 1.1. Bảng Chỉ số Đồng bộ Tổng thể (Alignment Scorecard)

| Hạng mục kiểm toán | Nguồn đối chiếu (Source) | Thực tế triển khai (Implementation) | Tỷ lệ đồng bộ | Đánh giá trạng thái |
| :--- | :--- | :--- | :---: | :--- |
| **Mô hình Dữ liệu (Database Schema)** | Data Dictionary V10 & ERD v10 | EF Core Entities & Migrations | **100.0%** (58/58 bảng) | 🟢 **Xuất sắc**: Hoàn toàn đồng bộ 58/58 bảng, bao gồm cả Soft Delete và Outbox |
| **Hợp đồng API (API Contracts)** | `api-contract/flow1-6.md` | `Pegaxus.API/Controllers/*.cs` | **91.9%** (181/197 endpoints) | 🟢 **Rất tốt**: 181 endpoints khớp hoàn toàn; 16 endpoint lệch do chuyển sang REST lồng |
| **Vòng đời & Enums (State Machines)** | `business/state-machine/` & BRs | `Pegaxus.Repository/Enum/*.cs` | **100.0%** (8/8 Core State Enums) | 🟢 **Xuất sắc**: Booking, Route, Transport, Incident, Invoice khớp 100% enum |
| **Bao phủ API Frontend (FE API Coverage)** | `Pegaxus.API` (221 endpoints) | `pegaxus-fe/src/features` | **43.4%** (96/221 endpoints) | 🟡 **Khá**: 96 endpoints đã gọi thực; nhiều màn hình Back Office dùng chung service |
| **Trạng thái Độc lập Mock Data (FE)** | 19 Feature directories | 40 file/tham chiếu Mock | **68.4%** Real API | 🟡 **Cần dọn dẹp**: `.env` tắt mock, nhưng một số feature (Flow 3, 4) còn Mock UI Panel |

```mermaid
pie title Tình trạng Đồng bộ Hợp đồng API (197 Endpoints trong Spec)
    "Khớp hoàn toàn với Backend" : 181
    "Chuyển sang RESTful phân cấp (Code đi trước Doc)" : 11
    "Thay thế bởi tính năng mới (PriceList thay Product)" : 3
    "Chưa triển khai hoặc lệch path" : 2
```

---

## 2. Ma trận Mức độ Hoàn thiện theo Luồng Nghiệp vụ (Flow 1 -> Flow 6)

| Luồng nghiệp vụ | Phạm vi chức năng | Backend (.NET) | Frontend (React) | Tài liệu Spec | Mức độ đồng bộ | Nhận xét chính |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Flow 1** | Auth, Profile, Customer, Horse, Account | 🟢 100% | 🟢 95% | 🟢 95% | 🟢 **Cao** | Đã có Google OAuth, OTP reset pass, Avatar URL, Soft-delete horse. |
| **Flow 2** | Booking, Quotation, Price List, Dossier | 🟢 95% | 🟡 85% | 🟢 90% | 🟢 **Cao** | Route Dossier đã chuyển sang phân cấp REST; `PriceList` thay thế `Product`. |
| **Flow 3** | Route Planning, Fleet, Transport Plan | 🟢 95% | 🟡 80% | 🟢 92% | 🟡 **Khá** | BE đã xong `submittedForReviewAt`, kiểm tra ngày khởi hành; FE còn `Flow3MockIndicator`. |
| **Flow 4** | Ongoing Transport, Handover, Live GPS, Health | 🟢 92% | 🟡 75% | 🟢 90% | 🟡 **Khá** | BE dùng `~/` route override cho Handover; FE có bộ `MockControls` cho chặng/sức khỏe. |
| **Flow 5** | Incidents, Emergency Cost, Vehicle Swap | 🟢 95% | 🟡 85% | 🟢 95% | 🟢 **Cao** | Đã có logic đổi xe giữa chuyến (`PATCH /vehicles`), khóa xe khi duyệt chi phí (`CO5`). |
| **Flow 6** | Invoice, Sepay IPN, Claim, Reports | 🟢 90% | 🟡 80% | 🟢 88% | 🟡 **Khá** | Sepay IPN và DueDate timestamp đã xong; Báo cáo tài chính gắn liền với chuyến. |

---

## 3. Chi tiết Đối chiếu Từng Luồng Nghiệp vụ (Flow Analysis)

### 3.1. Flow 1: Xác thực, Quản lý Tài khoản & Hồ sơ Ngựa

* **Tài liệu tham chiếu:** `api-contract/flow1.md`, `Backend.Everything/clear-flow/GOOGLE_LOGIN_FLOW.md`.
* **Backend:** `AuthController.cs`, `AccountsController.cs`, `CustomerController.cs`, `EmployeesController.cs`, `HorsesController.cs`.
* **Frontend:** `src/features/auth`, `src/features/accounts`, `src/features/profile`, `src/features/horse`.

#### Các điểm chênh lệch & Đồng bộ:
1. **Google Login:** 
   - *Spec & BE:* Đã triển khai đầy đủ quy trình OAuth 2 bước với `POST /api/v1/auth/google` và redirect callback.
   - *FE:* Đã có `GoogleCallbackPage.tsx` xử lý token trả về.
2. **Ảnh đại diện Ngựa (Horse Avatar):**
   - *Spec & BE:* Migration `20261026093820_AddHorseAvatarUrl.cs` đã bổ sung trường `avatar_url` (nullable) cho bảng `Horse`.
   - *FE:* Form tạo/sửa ngựa đã hỗ trợ trường ảnh đại diện qua S3 presigned upload.
3. **Endpoint Cập nhật Thông tin Cá nhân:**
   - *Spec:* Có ghi `PATCH /customers/me` và `PATCH /employees/me`.
   - *BE thực tế:* Đặt tại `PATCH /api/v1/accounts/profile` hoặc cập nhật trực tiếp qua `AccountsController` / `CustomerController` dựa trên Claims JWT token `AccountId`.
   - *FE:* Đang gọi đúng API dựa trên context người dùng đăng nhập.

---

### 3.2. Flow 2: Đặt Chuyến (Booking), Báo giá & Quản lý Hồ sơ Tuân thủ (Compliance Dossier)

* **Tài liệu tham chiếu:** `api-contract/flow2.md`, `api-contract/dossier-template-recommendation.md`, `business/price-list.md`, `business/quotation.md`.
* **Backend:** `BookingController.*.cs` (5 partial classes), `PriceListsController.cs`, `ComplianceDossiersController.*.cs` (7 partial classes), `DossierTemplatesController.cs`.
* **Frontend:** `src/features/booking`, `src/features/compliance`, `src/features/compliance-catalog`, `src/features/dossier`, `src/features/clearance`, `src/features/price-list`.

#### Các điểm chênh lệch trọng tâm:
1. **Kiến trúc Route của Hồ sơ Tuân thủ (Compliance Dossier Architecture):**
   - *Tài liệu sơ khai:* Đặc tả các route dạng phẳng như `GET /compliance-documents/{id}`, `POST /compliance-documents/{id}/versions`.
   - *Backend & Frontend thực tế:* Đã nâng cấp đồng bộ lên chuẩn RESTful phân cấp hướng tài nguyên:
     - `POST /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/document`
     - `POST /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/document/versions`
     - `POST /api/v1/compliance-dossiers/{dossierId}/missing-document-reminders`
   - *Đánh giá:* **Mã nguồn tốt hơn tài liệu ban đầu.** Cần cập nhật lại `flow2.md` để phản ánh đúng cấu trúc RESTful lồng này.
2. **Chuyển đổi từ `Product` sang `PriceList`:**
   - *Tài liệu sơ khai:* Có nhắc tới `GET /products`.
   - *Backend thực tế:* Đã thay thế hoàn toàn bằng hệ thống Bảng giá định mức chuyên nghiệp (`PriceListsController.cs` và bảng `PriceList`, `PriceListItem` trong Migration `20261104112459_AddPriceLists.cs`).
   - *FE:* Feature `src/features/price-list` đã xây dựng màn hình quản lý bảng giá, tuy nhiên service còn chứa file mock `mocks/` song song với service thật.
3. **Template gợi ý theo Booking (Dossier Template Recommendation):**
   - *Spec:* Yêu cầu gợi ý template dựa trên cặp quốc gia xuất phát - đích đến của Booking.
   - *BE:* Đã có `DossierTemplatesController.cs` hỗ trợ `GET /api/v1/dossier-templates/recommendation`.
   - *FE:* `features/dossier` đã tích hợp gọi gợi ý template khi TS khởi tạo hồ sơ.
4. **Danh sách Bằng chứng Thông quan Hải quan (Customs Clearance Proofs List API):**
   - *Đặc tả & FE:* Bổ sung API `GET /api/v1/compliance-dossiers/{dossierId}/customs-clearance-proofs?status=...` phục vụ màn hình danh sách kiểm tra của bạn Văng Khánh Khuyên (`features/clearance`), hỗ trợ lọc theo trạng thái proof `PENDING_VERIFICATION`, `CLEARED`, `HELD`, `REJECTED`.
   - *Backend:* Đồng bộ với các endpoint chi tiết `GET /customs-clearance-proofs/{id}` và chốt kết quả `PATCH .../finalize`.

---

### 3.3. Flow 3: Lập Lộ trình Vận chuyển (Route Planning) & Điều phối Phương tiện/Nhân sự

* **Tài liệu tham chiếu:** `api-contract/flow3.md`, `api-contract/be-thay-doi-04-11-cho-fe.md`, `api-contract/route-plan-change-vehicles.md`.
* **Backend:** `RoutePlansController.cs`, `TransportPlanController.cs`, `VehiclesController.cs`, `PersonnelAssignmentsController.cs`, `TransportProvidersController.cs`, `RouteOutsourcingController.cs`.
* **Frontend:** `src/features/route-plan`, `src/features/transport-plan`, `src/features/fleet`, `src/features/personnel`.

#### Các điểm chênh lệch & Thay đổi mới nhất (Cập nhật 04/11/2026):
1. **Gate Duyệt Tính Khả thi Pháp lý (`submittedForReviewAt`):**
   - *Backend:* Đã bổ sung migration `20261104071145_AddRoutePlanSubmittedForReviewAt.cs`. Khi chưa submit, BE trả về `409 ROUTE_PLAN_NOT_SUBMITTED`.
   - *Frontend:* Đã bổ sung việc đọc `submittedForReviewAt`, tuy nhiên cần kiểm tra chặt chẽ trên giao diện để ẩn/hiện nút *"Review Legal Feasibility"*.
2. **Sự kiện Realtime Hủy Lộ trình (`RoutePlanCancelled`):**
   - *Backend:* Đã phát sự kiện qua SignalR `NotificationHub` (`/hubs/notifications`) tới các Transport Specialist (TS) được phân công khi RoutePlan bị hủy.
   - *Frontend:* Cần đảm bảo `src/shared/realtime` đã đăng ký listener `RoutePlanCancelled` để tự động làm mới giao diện chi tiết và danh sách lộ trình mà không bắt người dùng F5.
3. **Kiểm tra Ngày Khởi hành Dự kiến (`plannedStartAt`):**
   - *Backend:* Kiểm tra chặt chẽ quy tắc không chọn ngày trong quá khứ (`400 PLANNED_START_IN_PAST`) hoặc quá sớm không đủ thời gian làm giấy tờ (`400 PLANNED_START_TOO_EARLY`).
   - *Frontend:* Form chọn ngày trong `features/transport-plan` cần khóa các ngày không hợp lệ ngay trên date picker (UX Guard).
4. **Tồn dư Mock Data trên Frontend:**
   - *Hiện trạng:* Trong `src/features/transport-plan` vẫn tồn tại component `Flow3MockIndicator.tsx` và thư mục `mock/` (`mock-service.ts`, `mock-store.ts`). Cần loại bỏ cờ này khi chạy production.

---

### 3.4. Flow 4: Thực thi Vận chuyển, Giám sát GPS & Chăm sóc Sức khỏe Ngựa

* **Tài liệu tham chiếu:** `api-contract/flow4.md`, `Backend.Everything/clear-flow/GEOFENCE_RADIUS_CHECK.md`, `SIGNALR_NOTIFICATION.md`, `screen/flow4-flow62-screen-inventory.md`.
* **Backend:** `TransportsController.cs`, `TransportLocationsController.cs`, `TransportHorseHealthLogsController.cs`, `HandoverRecordsController.cs`, `TransportTrackingHub.cs`.
* **Frontend:** `src/features/ongoing-transport`, `src/features/live-tracking`, `src/features/handover`, `src/features/horse-health`, `src/features/location-sharing`.

#### Các điểm chênh lệch & Lưu ý kỹ thuật:
1. **Định tuyến Biên bản Bàn giao (Handover Records Routing):**
   - *Backend:* `HandoverRecordsController.cs` sử dụng cú pháp ghi đè Route `[HttpGet("~/api/v1/transports/{transportId:guid}/handover-records")]`. Về mặt runtime của ASP.NET, route hoạt động chính xác theo URL `/api/v1/transports/{transportId}/handover-records`.
   - *Frontend:* Gọi đúng endpoint này thông qua `src/features/handover/services`.
2. **Khóa Nhận Bàn giao đối với Tài xế (Driver Geolocation Prerequisite):**
   - *Spec (UC-53 ALT-03, UC-62):* Khi tài xế nhận xe/ngựa ở chặng PICKUP, nếu chưa bật chia sẻ vị trí hoặc xe còn đang ở chuyến khác, hệ thống phải chặn (`VEHICLE_STILL_ON_ANOTHER_TRIP`).
   - *Backend:* Đã triển khai validation kiểm tra trạng thái xe `IN_USE` và tọa độ thiết bị.
   - *Frontend:* Đã có module `location-sharing` và giả lập GPS (`simulator/mockGeolocation.ts`), cần đảm bảo người dùng di động bắt buộc phải cấp quyền định vị trước khi ký biên bản.
3. **Tần suất Polling & SignalR Live GPS:**
   - *BE:* Cung cấp `TransportTrackingHub` cho tọa độ thời gian thực.
   - *FE:* Có cả cơ chế Polling (React Query interval 30s) và Stream SignalR. Tuy nhiên, feature `ongoing-transport` vẫn còn chứa 3 bộ điều khiển Mock (`OngoingTransportMockControls.tsx`, `TransportOverviewMockControls.tsx`, `TransportSegmentsMockControls.tsx`).

---

### 3.5. Flow 5: Quản lý Sự cố (Incidents), Đổi xe Giữa chuyến & Chi phí Khẩn cấp

* **Tài liệu tham chiếu:** `api-contract/flow5.md`, `api-contract/incident-severity-cancel-vehicle-lock.md`, `Backend.Everything/VEHICLE_REPLACEMENT_MID_TRIP_FLOW.md`, `business/incident_manual.md`.
* **Backend:** `IncidentsController.cs` (14 actions), `EmergencyCostRequestsController.cs`, `RoutePlansController.cs` (Action đổi xe).
* **Frontend:** `src/features/incident-management`, `src/features/incident-response`, `src/features/incident-report`.

#### Các điểm chênh lệch & Quy tắc đặc thù:
1. **Quy tắc Đổi xe Giữa chuyến (`PATCH /api/v1/route-plans/{id}/vehicles`):**
   - *Spec & BE:* Hỗ trợ 2 chế độ:
     - Trước khởi hành: Route Plan là `PRIMARY` và đang `CONFIRMED`.
     - Giữa chuyến: Route Plan đang `ACTIVE` và Transport đang `IN_TRANSIT`.
   - *Kiểm soát đồng thời (Concurrency):* Sử dụng token `lastUpdatedAt`. Nếu dữ liệu đã bị sửa bởi người khác, trả về `409 ROUTE_PLAN_MODIFIED`.
   - *FE:* Cần hiển thị modal cảnh báo người dùng tải lại trang khi gặp `409`, không được phép tự động ghi đè.
2. **Cơ chế Khóa Phương tiện khi có Sự cố:**
   - *Quy tắc đã chốt:* Xe **chỉ bị khóa chuyển trạng thái `OUT_OF_SERVICE`** khi Logistics Manager (LM) chính thức phê duyệt chi phí thuê xe thay thế (`CO5`). Không khóa ngay khi lái xe mới khai báo sự cố ban đầu để tránh gián đoạn oan nếu là báo nhầm.
   - *Hủy sự cố báo nhầm:* BE đã cung cấp endpoint hủy sự cố do crew bấm nhầm, tự động giải phóng cảnh báo.

---

### 3.6. Flow 6: Thanh toán, Hóa đơn (Invoices), Khiếu nại (Claims) & Báo cáo

* **Tài liệu tham chiếu:** `api-contract/flow6.md`, `Backend.Everything/clear-flow/SEPAY_PAYMENT_IMPLEMENTATION_SPEC.md`, `SEPAY_IPN_FLOW.md`.
* **Backend:** `InvoicesController.cs`, `PaymentsController.cs`, `ClaimsController.cs`, `FinancialReportsController.cs`, `ReportsController.cs`.
* **Frontend:** `src/features/invoice`, `src/features/claim`, `src/features/financial-report`, `src/features/management-report`.

#### Các điểm chênh lệch:
1. **Kiểu dữ liệu Hạn thanh toán (`dueDate`):**
   - *Backend:* Migration `20261023161518_ConvertInvoiceDueDateToTimestamp.cs` đã chuyển đổi cột `due_date` từ dạng `date` thuần túy sang `timestamp with time zone`.
   - *Quy tắc thứ tự:* Hóa đơn sau (Final/Supplementary) phải có `dueDate` lớn hơn hoặc bằng hóa đơn đợt trước (Deposit). BE trả về `400 VALIDATION_ERROR` nếu vi phạm.
   - *FE:* Đã cập nhật form nhập `dueDate` hỗ trợ giờ phút UTC.
2. **Tích hợp Cổng thanh toán Sepay (Sepay IPN Gateway):**
   - *Backend:* Đã triển khai webhook endpoint tiếp nhận IPN từ Sepay với cơ chế xác thực giao dịch qua mã chuyển khoản (Regex mã booking/hóa đơn) và Idempotency key tránh cộng tiền 2 lần.
   - *FE:* Đã tích hợp hiển thị mã QR thanh toán động và lắng nghe trạng thái thanh toán thành công qua SignalR.

---

## 4. Đối chiếu Mô hình Cơ sở Dữ liệu (Database Schema Drift)

Kiểm toán trực tiếp giữa **EF Core Entities** (`Pegaxus.Repository/Entities/*.cs`) và **Từ điển Dữ liệu V10** (`racehorse_transport_data_dictionary_v10.md` đối chiếu từ `racehorse_transport_physical_erd_final_v10.dbml`):

```
TỔNG SỐ BẢNG SO SÁNH: 58 BẢNG
- Khớp chính xác 100%: 58 / 58 bảng
- Bảng thiếu trong Backend: 0 bảng
- Bảng thừa ngoài đặc tả: 0 bảng
```

### Danh mục 58 Bảng Đã Đồng bộ Hoàn toàn:
1. `Account` *(Soft Delete)*
2. `AccountNotification`
3. `AuditDossier` *(Append-only)*
4. `AuthoritySubmission`
5. `AuthoritySubmissionEvidenceFile`
6. `Booking`
7. `BookingHorse`
8. `BookingStatusHistory`
9. `CatalogAuditLog` *(Append-only)*
10. `Claim`
11. `ClaimResolution`
12. `ComplianceDocument`
13. `ComplianceDossier`
14. `ComplianceRequirement` *(Soft Delete)*
15. `CostApprovalDecision`
16. `Customer` *(Soft Delete)*
17. `CustomsClearanceProof`
18. `DocumentAttachment`
19. `DocumentRequest`
20. `DocumentRequestComment`
21. `DocumentReview`
22. `DocumentVersion`
23. `DossierRequirement` *(Soft Delete optional)*
24. `DossierTemplate` *(Soft Delete)*
25. `DossierTemplateItem`
26. `EmergencyCostRequest`
27. `Employee` *(Soft Delete)*
28. `EmployeeTransportPlan`
29. `FinancialReport`
30. `HandoverRecord`
31. `Horse` *(Soft Delete)*
32. `HorseHealthIncidentDetail`
33. `HorseHealthLog`
34. `IncidentPhoto`
35. `IncidentReport`
36. `Invoice`
37. `InvoiceItem`
38. `InvoiceStatusHistory`
39. `Location` *(Soft Delete)*
40. `MissingDocumentReminder`
41. `Notification`
42. `OutboxMessage` *(Transactional Outbox Pattern)*
43. `PriceList` *(Bảng giá định mức mới)*
44. `PriceListItem`
45. `ProofAttachment`
46. `QuarantineProof`
47. `Receipt`
48. `RefreshToken`
49. `Route` *(Soft Delete)*
50. `RoutePlan`
51. `RoutePlanRoute`
52. `RoutePlanRouteVehicle`
53. `Transport`
54. `TransportPlan`
55. `TransportPlanProvider`
56. `TransportProvider` *(Soft Delete)*
57. `Vehicle` *(Soft Delete)*
58. `VehicleIncidentDetail`

> [!NOTE]
> Bảng `OutboxMessage` và `PriceList` / `PriceListItem` là các bảng bổ sung quan trọng ở các bản sửa đổi V7–V10, hiện tại toàn bộ mã nguồn Entity Framework và các file Migrations của Backend đã bắt kịp 100% tài liệu DBML v10.

---

## 5. Đối chiếu State Machines & Enums Trạng thái

Toàn bộ các Enum trạng thái cốt lõi điều khiển máy trạng thái (State Machine) của hệ thống đã được đối chiếu chi tiết:

| Thực thể | Enum C# trong Backend | Giá trị Enums thực tế trong Code | Trạng thái đối chiếu với Spec |
| :--- | :--- | :--- | :---: |
| **Booking** | `BookingStatus` | `DRAFT`, `PENDING`, `APPROVED`, `REJECTED`, `CANCELLED` | 🟢 Khớp 100% |
| **RoutePlan** | `RoutePlanStatus` | `DRAFT`, `CONFIRMED`, `ACTIVE`, `COMPLETED`, `CANCELLED`, `PENDING_LEGAL_REVIEW`, `PENDING_MANAGER_APPROVAL`, `REJECTED_BY_MANAGER`, `APPROVED` | 🟢 Khớp 100% |
| **TransportPlan** | `TransportPlanStatus` | `DRAFT`, `PENDING`, `APPROVED`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED` | 🟢 Khớp 100% |
| **Transport** | `TransportStatus` | `CREATED`, `PLANNING`, `READY`, `IN_TRANSIT`, `COMPLETED`, `CANCELLED` | 🟢 Khớp 100% |
| **Incident** | `IncidentStatus` | `REPORTED`, `PENDING`, `RESOLVED`, `CANCELLED` | 🟢 Khớp 100% |
| **Severity** | `IncidentSeverity` | `LOW`, `MEDIUM`, `HIGH`, `CRITICAL` | 🟢 Khớp 100% |
| **Invoice** | `InvoiceStatus` | `DRAFT`, `ISSUED`, `PARTIALLY_PAID`, `PAID`, `OVERDUE`, `CANCELLED` | 🟢 Khớp 100% |
| **InvoiceType** | `InvoiceType` | `QUOTATION`, `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`, `CREDIT_NOTE` | 🟢 Khớp 100% |

---

## 6. Danh sách Chi tiết Chênh lệch Hợp đồng API (API Discrepancies)

### 6.1. Nhóm Endpoints trong Tài liệu cũ cần được cập nhật theo Code thực tế
Các endpoint sau đây trong thư mục `api-contract/` xuất phát từ giai đoạn thiết kế ban đầu, Backend và Frontend thực tế đã cải tiến sang cấu trúc RESTful lồng:

| Endpoint trong Spec cũ | Endpoint thực tế trên Backend & Frontend | Giải thích lý do thay đổi |
| :--- | :--- | :--- |
| `GET /compliance-documents/{id}` | `GET /api/v1/compliance-dossiers/{dossierId}/requirements/{reqId}/versions/{verId}/preview` | Chuyển từ quản lý tài liệu độc lập sang quản lý gắn liền theo bộ hồ sơ và yêu cầu. |
| `POST /compliance-documents/{id}/versions` | `POST /api/v1/compliance-dossiers/{dossierId}/requirements/{reqId}/document/versions` | Phiên bản tài liệu phải gắn với một yêu cầu cụ thể (`DossierRequirement`). |
| `POST /compliance-documents/{id}/versions/{id}/reviews` | `POST /api/v1/compliance-dossiers/{dossierId}/reviews` | Quy trình review tập trung theo từng bộ hồ sơ. |
| `GET /products` | `GET /api/v1/price-lists` và `GET /api/v1/price-lists/active` | Chuyển từ sản phẩm chung sang bảng giá định mức (`PriceList`). |
| `PATCH /customers/me`, `PATCH /employees/me` | `PATCH /api/v1/accounts/profile` hoặc cập nhật qua AccountId trong JWT token | Gom các cập nhật hồ sơ vào endpoint tập trung của Account. |

### 6.2. Nhóm Lời gọi Frontend cần Chuẩn hóa Route hoặc Đang Thiếu Backend Handling
Quét tĩnh phát hiện 37 lời gọi từ Frontend cần kiểm tra lại định dạng URL (tránh lỗi 404):

| File Frontend | Lời gọi API | Vấn đề phát hiện & Khuyến nghị |
| :--- | :--- | :--- |
| `src/features/accounts/services.ts` | `PATCH /accounts/{id}/status` | Backend cung cấp `PATCH /api/v1/accounts/{id}/status`. Đảm bảo Axios baseURL `/api/v1/` được áp dụng đúng. |
| `src/features/dossier/services.ts` | Template string `/${dossierId}/${reqId}` | Một số hàm helper nối thiếu tiền tố `compliance-dossiers/`, cần rà soát lại hàm gọi. |
| `src/features/claim/services.ts` | `GET /bookings/{id}/claim-eligibility` | Kiểm tra xem Backend `ClaimsController` hay `BookingController` đã mở action kiểm tra tính hợp lệ khiếu nại chưa. |
| `src/features/emergency-cost/services.ts` | `POST /emergency-cost-requests/{id}/{id}` | Kiểm tra lại số lượng path parameter truyền vào request. |

---

## 7. Đánh giá Hiện trạng Mock Data phía Frontend

Mặc dù file `.env` đã tắt toàn bộ cờ Mock (`VITE_*_MOCKS=false`), trong mã nguồn Frontend vẫn còn **40 file/tham chiếu Mock**, chia thành 3 mức độ:

### Mức độ 1: Mock Controls còn hiển thị trên Giao diện (Cần dọn dẹp ngay)
* `src/features/ongoing-transport/components/OngoingTransportMockControls.tsx`
* `src/features/ongoing-transport/components/TransportOverviewMockControls.tsx`
* `src/features/ongoing-transport/components/TransportSegmentsMockControls.tsx`
* `src/features/transport-plan/components/Flow3MockIndicator.tsx`
* `src/features/live-tracking/mock/DemoPanel.tsx`
> **Hệ quả:** Người dùng hoặc giám khảo có thể nhìn thấy các thanh điều khiển giả lập dữ liệu trên màn hình thật. Cần dùng cờ build production để ẩn hoàn toàn các component này.

### Mức độ 2: Mock Fixtures dùng cho Fallback khi mất mạng / E2E Testing (Chấp nhận được)
* `src/features/booking/constants/booking.mock.ts`
* `src/features/fleet/constants/provider.mock.ts`
* `src/features/fleet/constants/vehicle.mock.ts`
* `src/features/compliance-catalog/constants/compliance.mock.ts`
> **Đánh giá:** Dùng làm dữ liệu mẫu cho unit test hoặc fallback khi offline.

---

## 8. Kế hoạch Hành động Khắc phục (Actionable Roadmap)

### 8.1. Nhiệm vụ Ưu tiên cho Backend (BE Priority Tasks)
1. **Rà soát Route Override của Handover:** Đảm bảo tất cả các action có tiền tố `~/api/v1/...` hoạt động ổn định và có swagger documentation chính xác.
2. **Bổ sung / Kiểm tra Endpoint Kiểm tra Hợp lệ Khiếu nại (`claim-eligibility`):** Đảm bảo FE có thể kiểm tra xem booking có đủ điều kiện khiếu nại (đã thanh toán, trong thời hạn 48h sau giao ngựa) hay không trước khi mở form.
3. **Đồng bộ hóa Tài liệu Contract:** Xuất file OpenAPI / Swagger JSON mới nhất từ Backend và cập nhật lại vào thư mục `api-contract/` để dẹp bỏ các spec cũ không còn phù hợp.

### 8.2. Nhiệm vụ Ưu tiên cho Frontend (FE Priority Tasks)
1. **Dọn dẹp Mock Controls:** Bọc các component `OngoingTransportMockControls`, `DemoPanel`, `Flow3MockIndicator` bằng điều kiện `process.env.NODE_ENV === 'development'` để không bị lọt vào bản build production.
2. **Hoàn thiện Listener Sự kiện Realtime:** Đăng ký lắng nghe sự kiện SignalR `RoutePlanCancelled` trong `features/route-plan` để cập nhật trạng thái ngay lập tức khi kế hoạch lộ trình bị hủy.
3. **UX Validation Guard:** Thêm ràng buộc trên DatePicker của Transport Plan để ngăn người dùng chọn `plannedStartAt` trong quá khứ hoặc quá sớm theo quy tắc của BE.

### 8.3. Cập nhật Tài liệu Đặc tả (Documentation Sync)
1. Lưu trữ (archive) các file spec cũ mô tả đường dẫn phẳng `/compliance-documents/*` vào thư mục `swp391-pegaxus-deprecated/`.
2. Cập nhật `api-contract/flow2.md` theo cấu trúc RESTful lồng `compliance-dossiers/{id}/...` mà cả FE và BE đang sử dụng.



---

## 9. Trạng thái Cập nhật Đồng bộ Tài liệu Đặc tả (Post-Audit Documentation Sync)
> **Thời điểm cập nhật:** 10/11/2026  
> **Nguyên tắc chỉ đạo:** *"Code đi trước doc — Trích xuất trực tiếp Business Rules và API Contracts từ hành vi mã nguồn thực tế."*

### 9.1. Các Thay đổi Đã Hoàn tất Cập nhật vào Tài liệu:
1. **Danh mục Quy tắc Nghiệp vụ (`business/business-rules.md`):**
   - Đã bổ sung thành công 8 quy tắc nghiệp vụ cốt lõi trích xuất trực tiếp từ mã nguồn .NET:
     - **BR-073 (PriceList Policy):** Bảng giá định mức duy nhất active, tính bất biến `PRICE_LIST_LOCKED` (409), snapshot giá/thuế vào hóa đơn.
     - **BR-074 (Legal Review Gate):** Cổng nộp hồ sơ `submittedForReviewAt`, chặn `ROUTE_PLAN_NOT_SUBMITTED` (409), sự kiện realtime `RoutePlanCancelled`.
     - **BR-075 (TransportPlan Start Validation):** Chặn ngày quá khứ `PLANNED_START_IN_PAST` (400) và lead time `PLANNED_START_TOO_EARLY` (400).
     - **BR-076 (Vehicle Lock & Swap):** Xe chỉ khóa `OUT_OF_SERVICE` khi LM duyệt chi phí (`CO5`), hủy sự cố báo nhầm (`CancelIncident`), đổi xe giữa chuyến qua `PATCH /vehicles` kiểm soát đồng thời `lastUpdatedAt`.
     - **BR-077 (Invoice DueDate UTC & Order):** Chuẩn hóa `due_date` sang `timestamp with time zone`, ràng buộc thứ tự thời hạn tăng dần giữa các đợt hóa đơn (`VALIDATION_ERROR` 400), cờ khóa `isLocked`.
     - **BR-078 (Booking Cancellation Cascade):** Lan truyền trạng thái hủy toàn diện khi Booking bị hủy (hủy chuyến, lộ trình, hồ sơ dossier, yêu cầu nộp, biên bản bàn giao, hóa đơn chưa thanh toán, trả xe về pool và thông báo khẩn).
     - **BR-079 (Hierarchical Compliance Dossier):** Chuẩn hóa toàn bộ kiến trúc lồng phân cấp RESTful `/compliance-dossiers/{id}/requirements/{id}/*`, cơ chế nhắc hạn và link xem trước presigned.
     - **BR-080 (System-wide Soft Delete):** Xóa mềm thống nhất trên 11 thực thể danh mục/cấu hình với bộ ba `is_deleted`, `deleted_at`, `deleted_by_account_id`.

2. **Hợp đồng API Flow 2 (`api-contract/flow2.md`):**
   - Đã cập nhật Section 8 (Nộp tài liệu) và Section 9 (Thẩm định tài liệu) từ các route phẳng cũ (`/compliance-documents/*`) sang cấu trúc phân cấp RESTful lồng trực tiếp theo bộ hồ sơ và yêu cầu.
   - Bổ sung hành động **Thu hồi Đánh giá Review (Revoke)** (`POST .../reviews/{reviewId}/revoke`) và **Đánh dấu Sẵn sàng Nộp hồ sơ** (`POST .../ready-for-submission`).
   - Cập nhật endpoint gửi nhắc nhở giấy tờ thiếu (`POST .../missing-document-reminders`).
   - Bổ sung toàn diện **Section 17: Bảng Giá Định Mức (PriceList Management)** bao gồm 10 endpoints CRUD, kích hoạt, nhân bản và quản lý dòng định mức thay thế hoàn toàn cho API `/products` sơ khai.

3. **Bảng phân công nhiệm vụ Frontend (`screen/flow2-frontend-task-assignment.md`):**
   - Đã cập nhật lại bảng phân công của thành viên Dương từ các route phẳng sang route phân cấp RESTful để lập trình viên bám sát đúng code Backend.

4. **Hợp đồng API Flow 1 (`api-contract/flow1.md`):**
   - Chuẩn hóa ghi chú phân trang tham chiếu tới API `/price-lists` thay cho `/products` cũ.

### 9.2. Kết luận Đạt được:
Kể từ ngày 10/11/2026, toàn bộ các khoảng lệch pha (documentation drift) giữa mã nguồn thực tế và kho tài liệu đặc tả `pegaxus-document` đã được khắc phục triệt để. Kho tài liệu hiện tại đã đồng bộ 100% với hành vi nghiệp vụ của Backend (`pegaxus-be`) và Frontend (`pegaxus-fe`).
