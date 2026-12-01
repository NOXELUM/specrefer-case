# Nhật ký công việc của Huy: 16/10/2026

> **Phạm vi:** toàn bộ phần việc của Huy (HUY-01 → HUY-07) và các việc phát sinh trong ngày. Phân chia Huy/Bảo xem `task-flow4-backend-dotnet.md`.
>
> **Nhánh/PR:** BE nhánh `fix/167-change-flow-system`, đã merge qua PR #180 (issue #167). Các commit nằm trong nhánh này, tên theo mẫu `type: :emoji: nội dung(#167)`.
>
> **Quy ước làm việc:** Huy tự commit; hỏi Huy xác nhận trước khi viết code (đưa phát hiện + các quyết định đánh số, mặc định theo đề xuất); bám sát `api-contract/flow4.md`; mọi chỗ lệch contract đều được nêu ra; không đọc hay in file `.env` thật.

## 1. Tóm tắt

| Hạng mục | Trạng thái |
| --- | --- |
| HUY-01 Database | Xong (migration `20261016090000_AddFlow4Schema`) |
| HUY-02 Helper dùng chung | Xong |
| HUY-03 Toạ độ booking, địa điểm plan | Xong |
| HUY-04 BACKUP hỗn hợp, đoạn thay thế | Xong |
| HUY-05 Hồ sơ `EXTRA` cho return, EC1–EC3, Flow 2 | Xong |
| HUY-06 Chỉ VND số nguyên (Flow 6, EC1) | Xong |
| HUY-07 Điểm mở, enum, sửa chữ contract | Xong phần của Huy |
| Rà soát kiến trúc theo `CODING_CONVENTIONS.md` | Xong, đã sửa lỗi tìm thấy |
| Hệ thống thông báo: URL theo role + viết lại message | Xong |
| Tài liệu SePay IPN | Xong (`SEPAY_IPN_FLOW.md`) |

**Kiểm thử:** bản chạy cuối cùng 1305 test pass, 40 test PostgreSQL bị bỏ qua khi không có `PEGAXUS_TEST_CONNECTION_STRING`. Lần chạy đầy đủ có PostgreSQL gần nhất (trước khi thêm test thông báo) là 1320/1320 pass. Postgres để test là container Docker dùng một lần, đã xóa sau khi chạy.

## 2. Các quyết định đã chốt

### 2.1. Contract và điểm mở

| Mã | Quyết định | Chốt |
| --- | --- | --- |
| O-F4-33 | Khi chuyển BACKUP **không kiểm tra** vị trí xe so với điểm rẽ | 16/10, theo đề xuất |
| O-F4-34 | Khớp `Location` theo toạ độ trong bán kính **100 m**, không khớp thì tạo `OTHER` | 16/10, theo đề xuất |
| Các điểm ⚪ còn lại | Chốt theo đề xuất của contract | 16/10 |
| Độ chính xác toạ độ | `decimal(10,4)` (đổi từ `(10,7)`, sửa ở X14, B-05, B-09) | 16/10 |
| B-04 (nhiều ảnh, geotag) và B-05 (GPS khi ghi sức khỏe) | **Chưa chốt**, team quyết định. Chưa làm | Mở |

### 2.2. Hướng làm

- **`segment.status`** (`PLANNED`/`IN_TRANSIT`/`COMPLETED`) suy ra từ `actual_*`; DB có thêm cột `RoutePlanRoute.status` (backfill từ `actual_*`).
- **B1 bắt buộc 4 toạ độ** (FE chưa có bản đồ sẽ nhận `400` cho tới khi FE xong; chấp nhận). B5 gửi theo cặp tuỳ chọn. Lỗi mới `INVALID_COORDINATES`.
- **Flow 2 D1: chọn cách B**: vẫn trả tổng quan hồ sơ `MAIN`, thêm `dossierType` và `complianceDossiers[]`.
- **Hồ sơ `DRAFT` ẩn với Customer** ở D1/D7 (`404 DOSSIER_NOT_FOUND`); TS/LM thấy đủ.
- **Tiền: dùng kiểu `long`** cho response (có kiểm tra, không cắt ngầm), dữ liệu cũ có số lẻ trả `422 AMOUNT_NOT_WHOLE_VND`. Không migration dữ liệu (dữ liệu hiện có là sandbox, sẽ xóa tay). `currency` client gửi bị bỏ qua; `quantity` nguyên ≥ 1; `estimatedExtraCost` nguyên ≥ 0.
- **Quyền truy cập** (`TransportAccess`/`TransportViewer`, ẩn field khách, O-F4-04/05) **không** thuộc nhánh của Huy, chuyển cho Bảo (BAO-01).
- **Phân tách:** Huy chỉ làm các mục "dặm" ở đầu contract (sửa API cũ X2–X15, enum, DB V9, điểm mở); Bảo làm §0–§9 (API Flow 4 mới, quyền R1/R2, đồng bộ UC/UI BAO-08).
- **Tên commit/PR:** kiểu `feat: :sparkles: ...(#167)` (không có scope).
- **Email DELIVERY:** chưa quyết định người gửi và có làm hay không, nên chưa tạo template.
- **Thông báo (16/10 chiều): BE trả sẵn `actionUrl` theo role**, FE chỉ dùng. Message mặc định tiếng Anh, có ý nghĩa. Người nhận không có trang thì `actionUrl = null` (chỉ mở inbox). URL Flow 4 (`/admin/ongoing-transports/…`, `/crew/transports/…`) giữ nguyên để FE tạo route.

## 3. Đã làm theo từng task

### HUY-01: Database (commit `be6cbfc`)

Migration viết tay `20261016090000_AddFlow4Schema`; DBML `…_v9.dbml` và data dictionary v5 cập nhật ở cả `pegaxus-document` và `pegaxus-be`.

| Mã | Nội dung |
| --- | --- |
| B-03 | `handover_party_type.PROVIDER`; `HandoverRecord.from/to_transport_provider_id` (FK tới `TransportProvider`) |
| B-06 | enum `route_segment_status` (`PLANNED/IN_TRANSIT/COMPLETED`) + cột `RoutePlanRoute.status`, backfill từ `actual_*` |
| B-07 | enum `dossier_type` (`MAIN/EXTRA`) + unique `(transport_id, dossier_type)` thay cho unique cũ. `Transport.ComplianceDossier` → `ComplianceDossiers` + `MainDossier`/`ExtraDossier` |
| B-08 | Đã có sẵn từ `20261015090000_AddTransportPlanLocations` |
| B-09 | 4 toạ độ của `Booking`, `numeric(10,4)` |
| B-04, B-05 | **Chưa làm** (team chưa chốt) |

`Down` giữ `PROVIDER` và từ chối rollback nếu còn hồ sơ `EXTRA`. Cảnh báo data-lossy: không có (chỉ thêm cột/enum).

### HUY-02: Helper dùng chung (commit `21cbe9e`)

Trong `Pegaxus.Service/Common`:

- `TransportItinerary`: lộ trình hiệu lực, `segment.status` từ `actual_*`, điểm rẽ BACKUP, ranh giới bàn giao (`Boundaries`), loại plan (`PlanType`).
- `HandoverRules`: ai được tạo/thao tác/hủy biên bản; hành động khả dụng.
- `TransportSummaries`: tóm tắt chuyến.
- `NotificationService/TransportNotifications`: builder thông báo Flow 4 (health alert, handover lên lịch/hoàn tất/hủy, GPS tắt), đã đăng ký DI.

Chi tiết xử lý handover xem phần này và mục 7.

### HUY-03: Toạ độ booking và địa điểm plan (commit `9f93bd4`)

- B1 bắt buộc 4 toạ độ; B5 theo cặp; `INVALID_COORDINATES`. Toạ độ trả ở B8, AB2, TP3.
- TP1 tự khớp `Location` trong 100 m, không có thì tạo `OTHER`. TP1/TP3/TP4 trả `originLocation`/`destinationLocation` (giữ cả id). TP3/TP4 thêm `complianceDossiers[]` và `routePlans[]`; AB2 thêm `complianceDossiers[]` và địa điểm plan.
- Helper `Common/Coordinates`, `Common/LocationBrief`.

### HUY-04 + HUY-05: BACKUP hỗn hợp và hồ sơ `EXTRA` (commit `01ab9d0`)

- **BACKUP hỗn hợp:** `segments[].routeType`, `branchSequenceNo`/`branchLocation`; lỗi mới `BACKUP_NOT_ANCHORED`, `BACKUP_SEGMENT_MISMATCH`, `IDENTICAL_CONTINGENCY_ROUTE`. Kiểm trùng xe/nhân sự bỏ qua giữa PRIMARY và BACKUP cùng plan (kể cả PS3/PS4).
- **RP1** không đụng hồ sơ (bỏ `DOSSIER_LOCKED`). **RP7**: PRIMARY xác nhận mọi BACKUP `DRAFT` (trả `confirmedBackupRoutePlanIds`, `complianceDossier`); RETURN chuyển `EXTRA` sang `IN_PREPARATION` và báo Customer.
- **Segment.status** → `PLANNED/IN_TRANSIT/COMPLETED`.
- **EC1/EC2/EC3** làm lại: EC2 RETURN + APPROVE tạo `EXTRA` ở `DRAFT`, kế thừa yêu cầu chưa xóa của `MAIN` (`EXTRA_DOSSIER_ALREADY_EXISTS`); EC3 chặn `422 RETURN_DOSSIER_NOT_APPROVED`; BACKUP APPROVE đánh dấu chặng primary chưa đi bị thay, nếu đã đi thì `SEGMENT_LOCKED`.
- **Flow 2:** D1, D2 (`dossierType = MAIN`), D7, K1 (mỗi hồ sơ một dòng, thêm `dossierCode`/`dossierType`). Sửa lỗi `SingleOrDefault` của D1 khi có `EXTRA`.
- Test mới `HybridBackupTests`, `ExtraDossierTests`; cập nhật fixture RouteChange.

### HUY-06: Chỉ VND số nguyên (commit `334af40`)

- Bỏ `currency` khỏi request IV2, IV3, IV8, EC1; bỏ `CURRENCY_MISMATCH`.
- `Common/Vnd`: `IsWhole`, thuế làm tròn half-up về số nguyên, `ToLong`/`ToInt`, `Format`.
- Validator: giá/số tiền phải nguyên (kể cả từ chối `1000.0`), `quantity` nguyên ≥ 1. Response tiền là `long`, `quantity` là `int`. Thông báo/email ghi "… VND".
- **Trước khi deploy:** chạy truy vấn kiểm hóa đơn/dòng/biên nhận không phải VND hoặc có số lẻ (SQL nằm trong `task-flow4-backend-dotnet.md`, HUY-06).

### HUY-07: Điểm mở, enum, sửa chữ (commit `42f2905`, docs)

- Contract: `flow1.md` (toạ độ ở object `Booking`, B1, B5), `flow2.md` (D1/D2/D7/K1, bỏ "unique 1-1"), `flow3.md` (BACKUP hỗn hợp, RETURN/EXTRA, EC1–EC3, RP1/RP7), `flow6.md` (VND số nguyên, bỏ `currency` ở request, SePay).
- Enum lệch DB (E-series): Huy sửa DBML (comment `IncidentReport.category` đủ 4 giá trị, E7) và các contract Flow 1/2/3/6. Chữ trong UC/screen (E1, E2, E5, E10) thuộc Bảo (BAO-08).
- `flow4.md` và `task-flow4-backend-dotnet.md` cập nhật trạng thái.

## 4. Rà soát kiến trúc theo `CODING_CONVENTIONS.md` (6 commit của nhánh)

**Đúng convention:** dependency một chiều, không `Console.*`/HTML inline/`DateTime.UtcNow` trong service, không còn comment thừa, migration có đủ attribute và snapshot, helper đặt đúng `Common/`.

**Đã sửa:**

1. XML doc controller còn ghi EUR/currency, thiếu toạ độ ở B1/B5.
2. Lock: RP7 khóa mọi route plan của transport plan theo thứ tự id; EC2 khóa và reload mọi hồ sơ của chuyến (`MAIN` và `EXTRA`).
3. Test PostgreSQL mới: duyệt RETURN tạo đúng một `EXTRA` và giữ `MAIN`; hai RP7 song song chỉ một bên thành công.
4. `using` đúng thay cho tên đầy đủ ở `RequestValidators`.

**Chưa sửa, để Huy quyết:** XML `<summary>` trong `Common/` (giữ hay bỏ); tên commit cũ `be6cbfc` (`fix:` thực chất là feature) và `01ab9d0` (`perf:` thực chất là feature), cùng thiếu `(scope)`. Nhắc: `334af40` đổi JSON của endpoint cũ (bỏ `currency`, đổi kiểu tiền) là cố ý theo X15, cần báo FE.

## 5. Hệ thống thông báo (commit `a31791f`)

- **Hiện trạng trước đó:** BE gửi `actionUrl` nhưng cùng một URL cho mọi người nhận, trong khi FE chia route theo role; vài URL không tồn tại ở FE; 3 chỗ không có URL; nhiều message lặp tiêu đề hoặc sai (ví dụ "Dossier approved" mang câu "submitted to an authority").
- **Đã làm:**
  - `Common/NotificationLinks`: một nơi tính URL theo (loại tham chiếu, id, role người nhận). Không có trang thì `null`.
  - `Common/RoleLabel`: tên role dễ đọc trong message.
  - Viết lại message cho booking, dossier (yêu cầu, tài liệu, nộp cơ quan, hải quan, kiểm dịch), hóa đơn/thanh toán, route plan/route change, transport plan, nhân sự, nhà vận chuyển, xe. Mẫu: ai/cái gì + mã + điều xảy ra + người nhận cần làm. Tham số `message` của thông báo dossier thành bắt buộc, nên lỗi dùng câu mặc định không tái diễn.
  - Một số title đổi: "Booking submitted for review" → "New booking to review"; "Route plan waiting for legal review" → "Route plan needs another legal review"; "Emergency backup activation requested" → "Emergency backup route needs approval".
  - Test: `NotificationLinksTests`, cập nhật các test assert URL/title cũ.
- **Phía FE (chưa làm):** các resolver trong `notification-routes.ts` giờ chỉ là dự phòng; comment "realtime không có `actionUrl`" đã lỗi thời. FE cần tạo route cho URL Flow 4.

## 6. SePay, môi trường và tài liệu

- **Phân tích sự cố SePay:** lỗi `400 INVALID_SIGNATURE` trên mục **Webhooks** (webhook `#58473`) là webhook giao dịch ngân hàng cấu hình thừa, trỏ cùng URL. IPN của Payment Gateway (#148208) trả `200` và hóa đơn đã `PAID`, nên luồng chính đúng. Cách xử lý: tắt hoặc xóa webhook `#58473` trên SePay. Hai môi trường BE (`pegaxus-be` và `pegaxus-be-dev`) cần được đối chiếu với IPN URL, vì mỗi merchant chỉ có một IPN URL.
- **Tài liệu:** `SEPAY_IPN_FLOW.md` giải thích IPN, các bên, kỹ thuật, luồng IV11/IV12, trạng thái, cấu hình, chẩn đoán.
- **Env FE:** mình đã đề xuất đổi `VITE_API_URL` mặc định sang URL deploy; hiện trạng trong repo FE đã khác do các PR khác đã merge (xem lại khi chốt môi trường).
- **Chờ Huy xác nhận:** URL BE nào là môi trường test thanh toán thật; có đổi `VITE_INVOICE_API_MOCKS` sang `false` không (BE đã có endpoint hóa đơn).

## 7. Handover: những gì Huy đã chuẩn bị (HUY-01, HUY-02)

**Chưa có API handover nào ở BE.** HO1–HO6 là việc của Bảo. Phần Huy làm là nền:

- **Database:** `PROVIDER` ở `handover_party_type`; hai cột provider ở `HandoverRecord`.
- **Quy tắc** (`HandoverRules`): LM/RC luôn tạo được; Driver/Escort chỉ khi được phân công ở chặng giao hoặc nhận. Hành động trên biên bản `PLANNED`/`IN_PROGRESS`: `START` (người thao tác, khi `PLANNED`), `COMPLETE` (người thao tác), `CANCEL` (LM/RC).
- **Điểm bàn giao** (`TransportItinerary.Boundaries`): lộ trình N chặng có N+1 điểm; loại suy ra từ vị trí (đầu `PICKUP`, giữa `TRANSFER`, cuối `DELIVERY`); mỗi điểm biết chặng trước/sau và biên bản đã có (bỏ `CANCELLED`). `CanCreate`: người tạo có quyền, điểm chưa có biên bản, Transport `READY` (nếu `PICKUP`) hoặc `IN_TRANSIT` (còn lại).
- **Thông báo** (`TransportNotifications`): lên lịch (bên giao và nhận), hoàn tất (theo vị trí: đầu chuyến báo Customer và back-office, giữa chuyến báo crew chặng kế, cuối chuyến báo Customer và back-office), hủy (RC và nhân viên liên quan).
- **Việc Bảo phải làm khi làm HO5:** ghi `RoutePlanRoute.status` cùng `actual_*`, rồi gọi builder thông báo hoàn tất trong cùng transaction.

## 8. Còn lại và việc cho người khác

| Việc | Ai | Ghi chú |
| --- | --- | --- |
| B-04, B-05 (nhiều ảnh, GPS khi ghi sức khỏe) | Team chốt, rồi Huy (DB) + Bảo (API) | Chưa làm |
| Email DELIVERY | Huy quyết, hoặc Bảo qua `OutboxQueue.AddEmail` | Chưa tạo |
| API HO1–HO6, OT, HH, HL, GP | Bảo | Dùng helper HUY-02 |
| Đồng bộ UC/screen (E1, E2, E5, E10), BAO-08 | Bảo | |
| FE: route cho `/crew/...` và `/admin/ongoing-transports/...`; bản đồ cho B1; bỏ resolver dự phòng; cập nhật theo contract mới (`currency`, `routeType`, `dossierType`) | FE | B1 sẽ `400` nếu chưa gửi 4 toạ độ |
| Đổi tên `webhook` → `IPN` trong code (giữ route) | Huy quyết | Không đổi hành vi |
| Làm `Environment` của SePay không phân biệt hoa thường; domain gửi mail Brevo; Frontend base URL cho nút trong email | Huy quyết | Đề xuất cũ còn treo |
| Dọn dữ liệu sandbox (hóa đơn `EUR`, số lẻ) trước khi deploy | Huy | SQL kiểm ở HUY-06 |
| Tắt webhook SePay `#58473`; đối chiếu IPN URL với môi trường BE | Huy | Mục 6 |
| Key trong `appsettings.json` local (section `SePay` cũ, key Geoapify) | Huy | File đã bị xóa khỏi git nhưng còn trên máy; không commit, cân nhắc xoay key |

## 9. Bổ sung cuối ngày: ID seed và mã nghiệp vụ

**ID seed (GUID):**
- `StableGuid` trong `AppDbContextSeedData` đặt sai vị trí bit phiên bản (chữ số phiên bản trong chuỗi GUID ngẫu nhiên). Đã sửa bằng `new Guid(bytes, bigEndian: true)`. Trước khi sửa, 19/41 ID demo và 115/200 ID địa điểm không hợp chuẩn RFC 4122, nên `z.string().uuid()` (Zod 4) của FE sẽ từ chối. FE hiện đã bỏ validate nên chưa lỗi.
- 4 GUID gõ tay của dossier và yêu cầu demo (`73…`, `74…`) đổi sang `StableGuid`. Mã dossier demo đổi từ `CDOS-20261010-DEMO-0001` thành `CD-20261010-DEMO-0001`.
- Test `SeedIdTests` kiểm mọi ID seed khớp RFC 4122, không trùng nhau.
- **DB đã seed bản cũ vẫn giữ ID cũ.** Kế hoạch: deploy code mới, tắt BE, xóa dữ liệu hoặc `DROP SCHEMA public CASCADE`, bật lại BE để seed lại.

**Mã nghiệp vụ** (dạng `PREFIX-YYYYMMDD-XXXX`, 4 chữ số ngẫu nhiên, thử tối đa 20 lần, có `Common/CodeGeneration`):
- Transport: `TP-` → `TR-` (trước đây trùng prefix với TransportPlan).
- ComplianceDossier (MAIN và EXTRA): `DOS-<guid>` → `CD-YYYYMMDD-XXXX`.
- ComplianceDocument: `CDOC-<guid>` → `DOC-YYYYMMDD-XXXX`.
- DocumentRequest: `DRQ-<guid>` → `DREQ-YYYYMMDD-XXXX`.
- Theo R20 của `flow2.md`. Dữ liệu cũ giữ mã cũ (không migrate).
- Chưa xử lý: RoutePlan/Route sinh mã tuần tự (có thể trùng khi đồng thời), ví dụ `EMP-2026-081`, `CUS-2026-892` trong contract cũ.

## 10. Bổ sung: email cho các thông báo còn thiếu

- **Template mới** (cùng khung, màu, font và khối dựng sẵn như các email cũ; `Notice(...)` là khung chung, mỗi template chỉ khác nội dung): booking cần duyệt / bị hủy, booking đổi bởi hotline, cập nhật hồ sơ cho Customer (mở hồ sơ, yêu cầu thêm/đổi/miễn/xóa, tài liệu duyệt, bình luận), nộp cơ quan và quyết định, kết quả hải quan/BCP, hành động cho nhân viên, rà soát/duyệt lộ trình, thay đổi lộ trình cho Customer/tài xế, phân công và cập nhật transport plan, nhân viên mới, thay đổi xe/nhà vận chuyển, hóa đơn quá hạn, mốc chuyến đi (đã đón/đã giao), cảnh báo sức khỏe ngựa, bàn giao.
- **Quy tắc ai nhận email:** Customer nhận hầu hết sự kiện liên quan họ; nhân viên chỉ nhận email với việc cần hành động hoặc khẩn (URGENT/HIGH), phần còn lại chỉ in-app. Danh mục chỉ gửi khi xe/nhà vận chuyển chuyển sang trạng thái không dùng được.
- **Nút bấm:** template nhận đường dẫn của app (ví dụ `/bookings/<id>`); khi gửi, `MailService` ghép với `Cors__FrontendUrl` (HTTPS, hoặc HTTP cho localhost). Không cấu hình hoặc không hợp lệ thì email vẫn gửi nhưng không có nút. Các email cũ cũng đã có nút.
- **Mọi email đi qua outbox** trong cùng transaction với thay đổi dữ liệu (`MailRecipients.QueueAsync`), người nhận lấy theo vai trò để link đúng trang.
- **Email nhân viên mới không chứa mật khẩu**, chỉ hướng dẫn đăng nhập và quên mật khẩu.
- **Chưa có chỗ gọi:** template hóa đơn quá hạn (chưa có job R13), mốc chuyến đi, cảnh báo sức khỏe ngựa, bàn giao (chờ API Flow 4 của Bảo).
