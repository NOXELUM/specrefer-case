# Kế Hoạch Phân Chia Thuyết Trình Đồ Án (5 Thành Viên)
## Hệ Thống Quản Lý Vận Chuyển Ngựa Đua Xuyên Quốc Gia (Pegaxus Transport)

---

## 📌 Bảng Tóm Tắt Phân Vai Ngắn Gọn

| Thành viên | Phân hệ / Vai trò | 🔴 Nghiệp Vụ Rất Khó (Business Hard) | 🔵 Kỹ Thuật Rất Khó (Tech Hard) | 🟢 Phần Đơn Giản (Simple Flow) | Use Cases Chính |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **Member 1** | **Flow 1**: Khởi tạo Yêu cầu & Quản lý Ngựa | Ràng buộc an toàn sinh học, Lead time 21/60 ngày & Vòng đời Booking DB V9 | Kiểm soát xung đột đa thiết bị (FCFS Locking), Sinh mã phân tán & WebSocket Toast | Đăng nhập Google OAuth 2.0 & Tạo Booking qua Map | UC-01, UC-02, UC-07, UC-08a/b, UC-09, UC-11, UC-12, UC-13 |
| **Member 2** | **Flow 2**: Hồ sơ Pháp lý & Kiểm dịch Cửa khẩu | Ma trận kiểm dịch theo cặp quốc gia (EU/UK) & Quy chuẩn Đa hồ sơ MAIN + EXTRA | Engine quản lý phiên bản tài liệu đa tệp & Cơ chế Edit-in-Place vs Tăng Version | Áp dụng Bộ hồ sơ mẫu & Nộp nhanh bằng chứng BCP/Hải quan | UC-16, UC-17, UC-18, UC-20, UC-21, UC-22, UC-28a/b, UC-29a/b |
| **Member 3** | **Flow 3**: Lộ trình, Đội xe & Điều phối | Luật Phúc lợi Động vật EU 1/2005 (Nghỉ 45p, Trạm 24h) & Phân công Nhân sự 2 Đợt | Thuật toán Lộ trình Hiệu lực (Effective Segments), Divert Junction & Đồng bộ 4 thực thể | Quản trị Đội xe Chuyên dụng (Horse Truck) & Thuê ngoài đối tác | UC-33, UC-36, UC-37, UC-38, UC-41, UC-42, UC-43, UC-44, UC-45, UC-46 |
| **Member 4** | **Flow 4**: Giám sát GPS & Sức khỏe Ngựa | Ngưỡng sinh hiệu ngựa đua (Nhiệt độ/Tim/Thở), Cảnh báo Nguy cấp & Bệnh án bất biến | GPS Streaming 15s (Ephemeral Cache), Geofencing 500m Tự Động & Phân tầng 3 giao diện | Ghi nhật ký thể trạng ngựa định kỳ & Chụp ảnh hiện trường (Multi-photo) | UC-49a/b/c, UC-51, UC-52, UC-53, UC-54 |
| **Member 5** | **Flow 5 & 6**: Sự Cố, Bàn Giao & Thanh Toán | Quy trình Quay đầu RETURN khẩn cấp (LM Duyệt/Hold & Wait) & Quyết toán Hóa đơn FINAL | Tích hợp SePay Webhook IPN (HMAC-SHA256, Idempotency) & Cơ chế SupersededAt chặng | Báo cáo sự cố hiện trường, Đóng sự cố 0 đồng & Xem Báo cáo KPI | UC-55, UC-56, UC-58, UC-60, UC-62, UC-67, UC-68, UC-69, UC-70, UC-73, UC-74 |

---

## 🎯 Chi Tiết Phân Công Kịch Bản Từng Thành Viên

---

### 👤 Thành viên 1: Khởi Tạo Booking, Quản Trị Ngựa Đua & Kiểm Soát Tranh Chấp Đơn Hàng (Flow 1)

* **Vị trí trong luồng:** Mở đầu buổi thuyết trình — Giới thiệu bài toán nghiệp vụ khách hàng đặt chuyến và thiết lập nền móng dữ liệu.
* **Tài liệu tham chiếu:**
  * Đặc tả API: [flow1.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/api-contract/flow1.md)
  * Quy tắc nghiệp vụ: [business-rules.md (BR-001 → BR-038)](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L6-L225)
  * Use Cases: [UC-07-create-transport-booking.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow1/UC-07-create-transport-booking.md), [UC-08-b-manage-booking-horses.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow1/UC-08-b-manage-booking-horses.md), [UC-09-update-transport-booking.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow1/UC-09-update-transport-booking.md), [UC-13-approve-transport-booking.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow1/UC-13-approve-transport-booking.md).

#### 1. 🔴 Nghiệp Vụ Rất Khó (Business Hard)
* **Ràng buộc an toàn sinh học ngựa đua & Lead time đặc thù ([BR-017](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L114-L120), [BR-019](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L130-L144), [BR-BOOKING-02](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L207-L210)):**
  * Thời hạn đặt trước tối thiểu: Vận chuyển quốc nội phải đặt trước ít nhất **21 ngày** (3 tuần); vận chuyển quốc tế xuyên biên giới bắt buộc trước ít nhất **60 ngày** (2 tháng) để kịp xét nghiệm huyết thanh Coggins test, làm sổ ATA Carnet và gửi thông báo kiểm dịch BCP.
  * Chuẩn hóa định danh động vật: Mã vi mạch Microchip 15 chữ số (ISO 3166 numeric country code + 12 số định danh cá thể); mã Horse Passport 15 ký tự duy nhất toàn cầu.
  * Ràng buộc xếp chuồng xe chuyên dụng: Tải trọng từ 2 đến 9 cá thể; tuyệt đối không xếp chung chuồng hoặc cạnh nhau giữa ngựa đực giống (*Stallions*) và ngựa cái (*Mares*) nếu không có vách ngăn cách ly âm kiên cố hoặc cách tối thiểu 1 ô chuồng trống.
* **Vòng đời 4 trạng thái chuẩn hóa & Cơ chế In-Place Update của Booking ([BR-016](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L87-L113), [BR-020](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L145-L160)):**
  * CSDL V9 loại bỏ trạng thái `DRAFT` (tránh rác dữ liệu); khi khách hàng gửi đơn bản ghi được ghi trực tiếp với `status = PENDING`.
  * Cơ chế In-Place Update: Khi đơn đang `PENDING`, khách hàng chỉnh sửa thông tin/danh sách ngựa thì hệ thống cập nhật đè trực tiếp bảng `Booking`, giữ nguyên `PENDING` và cập nhật `updated_at`, không ghi rác vào bảng lịch sử chuyển trạng thái.
  * Khi đơn đã `APPROVED`, khóa hoàn toàn quyền sửa trực tiếp trên UI; muốn thay đổi phải qua quy trình thương lượng thủ công để quản lý thực hiện Unlock Booking.

#### 2. 🔵 Kỹ Thuật Rất Khó (Tech Hard)
* **Xử lý xung đột đồng thời đa thiết bị & Concurrency Locking ([BR-038](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L217-L224)):**
  * Xử lý trường hợp 1 tài khoản đăng nhập trên nhiều thiết bị và gửi request đồng thời (vừa bấm sửa vừa bấm hủy).
  * Ứng dụng Serializable Database Transaction kết hợp Row-Level Locking với nguyên tắc *First-Come, First-Served (FCFS)*: Request đến trước được commit thành công, request đến sau bị từ chối với lỗi `409 Conflict`.
* **Thuật toán sinh mã bảo mật phân tán ([BR-016](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L94-L107)):**
  * Sử dụng `RandomNumberGenerator` sinh ngẫu nhiên định dạng tiền tố `REQ-YYYYMMDD-XXXX` kết hợp vòng lặp Retry Loop 20 lần kiểm tra tính duy nhất trong CSDL.
* **Thông báo thời gian thực hai chiều (WebSocket Live Toast):**
  * Khi Logistics Manager (LM) đang mở chi tiết booking, nếu Customer bấm lưu sửa đổi từ thiết bị khác, hệ thống tự động đẩy thông báo WebSocket/SSE thời gian thực cập nhật dữ liệu trực tiếp trên màn hình của LM mà không cần reload trang.

#### 3. 🟢 Phần Đơn Giản để Hoàn Thành Flow (Simple Flow)
* **Đăng nhập Google OAuth 2.0 & Tạo Booking qua Map Picker ([UC-01](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow1/UC-01-register-customer-account.md), [UC-02](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow1/UC-02-login-and-authorization.md), [UC-07](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow1/UC-07-create-transport-booking.md), [UC-11](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow1/UC-11-view-transport-bookings-list.md), [UC-12](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow1/UC-12-view-transport-booking-details.md)):**
  * Đăng nhập một chạm với Google OAuth 2.0 (No Identity Barrier theo [BR-001](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L8-L14)).
  * Chọn địa điểm đi/đến bằng Geoapify Map Picker trích xuất tọa độ `origin_latitude/longitude`, chọn ngựa từ danh sách đã lưu và xem bảng danh sách đơn hàng.

---

### 👤 Thành viên 2: Quản Trị Pháp Lý, Kiểm Dịch & Cơ Chế Versioning Hồ Sơ Hải Quan (Flow 2)

* **Vị trí trong luồng:** Nối tiếp sau khi Booking được duyệt (`APPROVED`) — Đảm bảo đàn ngựa có đầy đủ giấy tờ hợp pháp để xuất nhập cảnh qua các cửa khẩu quốc tế.
* **Tài liệu tham chiếu:**
  * Đặc tả API: [flow2.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/api-contract/flow2.md)
  * Quy tắc nghiệp vụ: [business-rules.md (BR-032 → BR-048)](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L228-L277)
  * Ma trận chứng từ: [Country_Pair_Document_Matrix_DB_Ready.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/Country_Pair_Document_Matrix_DB_Ready.md)
  * Use Cases: [UC-21-upload-legal-medical-documents.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-21-upload-legal-medical-documents.md), [UC-22-update-replace-uploaded-documents.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-22-update-replace-uploaded-documents.md), [UC-28b-verify-record-quarantine-inspection-result.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-28b-verify-record-quarantine-inspection-result.md), [UC-29b-verify-record-customs-clearance-result.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-29b-verify-record-customs-clearance-result.md).

#### 1. 🔴 Nghiệp Vụ Rất Khó (Business Hard)
* **Ma trận kiểm dịch quốc tế & Chốt chứng từ bất biến ([UC-28b](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-28b-verify-record-quarantine-inspection-result.md), [UC-29b](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-29b-verify-record-customs-clearance-result.md), [Country_Pair_Document_Matrix_DB_Ready.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/Country_Pair_Document_Matrix_DB_Ready.md)):**
  * Ma trận đối chiếu theo cặp quốc gia (EU ↔ UK): Yêu cầu giấy tờ xuất cảnh khắt khe (Sổ tạm nhập tái xuất ATA Carnet, tờ khai BCP Border Control Post, xét nghiệm Coggins test âm tính trong 30 ngày, tiêm phòng Equine Influenza).
  * Quy trình chốt bản ghi kiểm dịch và hải quan: Chuyên viên Pháp lý đối chiếu danh sách mã Microchip thực tế và mã Movement Reference Number (MRN) hải quan; khi đã chốt bản ghi thì nội dung trở thành **Bất biến (`Immutable`)** để chống sửa đổi gian lận thương mại.
* **Quy chuẩn Đa hồ sơ và Cấm Rollback DRAFT khi quay đầu xe ([BR-048](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L265-L276)):**
  * Khi chuyến đi phát sinh sự cố cần quay đầu (`RETURN`), hồ sơ `ComplianceDossier` chính (`MAIN`) **tuyệt đối không được chuyển ngược về `DRAFT`** để tránh hủy hoại các chứng từ thông quan ban đầu đã được cấp phép.
  * CSDL sử dụng ràng buộc khóa phức hợp `UNIQUE(transport_id, dossier_type)`; khi quay đầu, hệ thống tự động sinh hồ sơ bổ sung loại `EXTRA`. Chuyến xe quay về chỉ hợp lệ khi cả 2 bộ hồ sơ `MAIN` (chứng minh nguồn gốc xuất phát) và `EXTRA` (phê duyệt chiều về) đều đạt trạng thái `APPROVED`.

#### 2. 🔵 Kỹ Thuật Rất Khó (Tech Hard)
* **Engine Quản lý Phiên bản Tài liệu Đa tệp & Cơ chế Phân nhánh Version ([BR-039](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L233-L250), [BR-040](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L251-L264)):**
  * Cơ chế nộp đa tệp: Cho phép đính kèm nhiều ảnh chụp trang rời/tệp PDF rời (dung lượng $\le 10\text{MB}$ mỗi tệp) gom nhóm thành các attachment parts của duy nhất **1 bản ghi `DocumentVersion`**.
  * Pipeline kiểm duyệt tệp tin: Kiểm tra header MIME type phía server (chống file độc hại giả mạo đuôi ảnh), quét an toàn virus và upload lên Cloud Storage.
  * Máy trạng thái tăng version thông minh:
    * Khi chuyên viên pháp lý **chưa thẩm định**: Khách hàng nộp lại/sửa đổi tệp thì áp dụng cơ chế **Edit-in-Place** (cập nhật đè lên chính version `v1` hiện tại, không tăng số hiệu version rác).
    * Khi chuyên viên **đã từ chối (`REJECTED`)** hoặc yêu cầu bổ sung: Thao tác nộp mới kích hoạt tăng số hiệu version (`v1` $\rightarrow$ `v2`), lưu trữ toàn bộ lịch sử tệp cũ trong kho lưu trữ kiểm toán bất biến (`Immutable Audit Trail`).

#### 3. 🟢 Phần Đơn Giản để Hoàn Thành Flow (Simple Flow)
* **Quản trị Mẫu Hồ sơ & Nộp Bằng Chứng Nhanh tại Cửa Khẩu ([UC-16](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-16-manage-regulatory-catalog.md), [UC-17](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-17-manage-document-templates.md), [UC-18](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-18-apply-document-template-to-booking.md), [UC-20](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-20-view-booking-legal-dossier.md), [UC-28a](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-28a-submit-bcp-quarantine-inspection-proof.md), [UC-29a](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow2/UC-29a-submit-customs-clearance-proof.md)):**
  * Quản lý danh mục giấy tờ pháp lý mẫu theo tuyến đường (nội địa vs quốc tế).
  * Tự động gán checklist giấy tờ vào chuyến xe; Tài xế hoặc Escort tại hiện trường dùng Mobile Web chụp ảnh nhanh tờ khai BCP đóng dấu gửi về cho chuyên viên kiểm tra.

---

### 👤 Thành viên 3: Hoạch Định Lộ Trình, Quản Trị Đội Xe & Phân Công Nhân Sự 2 Đợt (Flow 3)

* **Vị trí trong luồng:** Chuyển dịch từ kế hoạch sang điều phối nguồn lực — Xây dựng lộ trình đạt chuẩn phúc lợi động vật và phân bổ nhân sự phương tiện.
* **Tài liệu tham chiếu:**
  * Đặc tả API: [flow3.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/api-contract/flow3.md)
  * Quy tắc nghiệp vụ: [business-rules.md (BR-033, BR-034, BR-041, BR-052)](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L279-L316)
  * Use Cases: [UC-33-create-route-plan.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-33-create-route-plan.md), [UC-36-assign-personnel.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-36-assign-personnel.md), [UC-37-manage-contingency-route-plans.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-37-manage-contingency-route-plans.md).

#### 1. 🔴 Nghiệp Vụ Rất Khó (Business Hard)
* **Quy chuẩn Luật Phúc lợi Động vật EU 1/2005 ([BR-033](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L321-L324), [BR-034](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L325-L328)):**
  * Ràng buộc giờ chạy nghiêm ngặt: Thời gian xe chạy liên tục không vượt quá 8 giờ. Sau mỗi 4 đến 4.5 giờ lái bắt buộc phải có mốc dừng nghỉ tối thiểu 45 phút để kiểm tra thông gió, cho uống nước và kiểm tra dây buộc an toàn (không hạ tải ngựa).
  * Điều kiện hành trình dài: Nếu tổng hành trình vượt quá 24 giờ, hệ thống bắt buộc phải thiết lập điểm dừng tại Trạm Kiểm soát Thú y Phê duyệt (*Approved Control Post*); toàn bộ ngựa phải được hạ tải vào chuồng đơn có đệm rơm và nghỉ ngơi trọn vẹn tối thiểu 24 giờ liên tục trước khi lên xe chạy chặng tiếp theo.
* **Quy trình Phân công Nhân sự Hai Đợt bắt buộc ([BR-052](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L399-L408), [BR-041](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L281-L294)):**
  * **Đợt 1 (Sau khi TransportPlan APPROVED):** Quản lý phân công Chuyên viên Pháp lý (TS) và Điều phối viên (RC).
  * **Đợt 2 (Sau khi RoutePlan CONFIRMED):** Chỉ khi Chuyên viên Pháp lý hoàn tất thẩm định tính khả thi pháp lý (RP7 / UC-47) thì `RoutePlan` mới chuyển sang `CONFIRMED`. Hệ thống **chặn tuyệt đối** hành vi gán Driver và Escort khi lộ trình còn ở trạng thái `DRAFT`.
  * Tự động kiểm tra xung đột trùng lịch của tài xế trên toàn hệ thống trong khung thời gian vận hành.

#### 2. 🔵 Kỹ Thuật Rất Khó (Tech Hard)
* **Thuật toán Tuyến đường Hiệu lực & Cấu trúc Lộ trình Dự phòng ([UC-33](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-33-create-route-plan.md), [UC-37](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-37-manage-contingency-route-plans.md), [task-flow4-backend-dotnet.md:L84-96](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/task-flow4-backend-dotnet.md#L84-L96)):**
  * Tích hợp Geoapify Routing API để tính toán đường đi, trích xuất polyline, khoảng cách và thời gian dự kiến giữa các trạm dừng.
  * Cấu trúc quan hệ thực thể 1-N phức hợp: Một `TransportPlan` quản lý đồng thời một lộ trình chính (`type = PRIMARY`) và nhiều lộ trình dự phòng (`type = BACKUP`).
  * Xây dựng hàm helper dùng chung `TransportItinerary.GetEffectiveSegments`: Tính toán danh sách chặng hiệu lực bằng cách kết hợp chặng chính chưa bị hủy và chặng dự phòng bắt đầu từ điểm rẽ (*Divert Junction Point*), làm nền tảng cho GPS tracking ở Flow 4 không bị tính sai lộ trình.
  * Tách biệt hoàn toàn máy trạng thái Báo giá (Quotation Decoupling theo [BR-044](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L310-L316)), đảm bảo việc xuất báo giá độc lập không làm thay đổi trạng thái của 4 thực thể cốt lõi (`Booking`, `Transport`, `TransportPlan`, `RoutePlan`).

#### 3. 🟢 Phần Đơn Giản để Hoàn Thành Flow (Simple Flow)
* **Quản trị Danh mục Phương tiện Chuyên dụng & Nhà vận chuyển Thuê ngoài ([UC-38](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-38-view-route-plan.md), [UC-41](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-41-manage-transport-providers.md), [UC-42](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-42-select-outsource-transport-services.md), [UC-43](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-43-view-specialized-vehicles.md), [UC-44](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-44-add-specialized-vehicle.md), [UC-45](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-45-update-vehicle-information.md), [UC-46](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow3/UC-46-update-vehicle-status.md)):**
  * CRUD danh mục xe tải chở ngựa chuyên dụng (Horse Truck) thuộc đội xe nội bộ theo [BR-043](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L303-L309); cập nhật trạng thái xe thủ công (`AVAILABLE`, `MAINTENANCE`, `INACTIVE`).
  * Xem thông tin kế hoạch lộ trình trực quan và chọn đối tác thuê ngoài (`TransportProvider`) cho các chặng phà biển/máy bay.

---

### 👤 Thành viên 4: Giám Sát Hành Trình, Định Vị GPS Thời Gian Thực & Đo Lường Sinh Hiệu Ngựa (Flow 4)

* **Vị trí trong luồng:** Giai đoạn vận hành thực tế trên đường — Kiểm soát tọa độ phương tiện và sức khỏe động vật sống liên tục.
* **Tài liệu tham chiếu:**
  * Đặc tả API: [flow4.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/api-contract/flow4.md)
  * Bàn giao kỹ thuật BE: [task-flow4-backend-dotnet.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/task-flow4-backend-dotnet.md)
  * Quy tắc nghiệp vụ: [business-rules.md (BR-045, BR-046, BR-049, BR-050, BR-051)](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L338-L398)
  * Use Cases: [UC-49-view-transport-progress.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow4/UC-49-view-transport-progress.md), [UC-51-record-horse-health-log.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow4/UC-51-record-horse-health-log.md), [UC-53-track-realtime-location.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow4/UC-53-track-realtime-location.md), [UC-54-view-horse-health-status.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow4/UC-54-view-horse-health-status.md).

#### 1. 🔴 Nghiệp Vụ Rất Khó (Business Hard)
* **Quy chuẩn Ngưỡng Sinh hiệu Ngựa & Cảnh báo Nguy cấp Khẩn cấp ([BR-050](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L384-L391), [BR-051](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L392-L398)):**
  * Kiểm soát ngưỡng sinh học chuẩn của ngựa đua: Thân nhiệt bình thường 37.5°C – 38.5°C; Nhịp tim 28 – 44 bpm; Nhịp thở 8 – 16 bpm. Khi nhập ngoài ngưỡng, hệ thống hiển thị cảnh báo lâm sàng.
  * Kích hoạt quy trình khẩn cấp: Khi Escort ghi nhận `horse_health_status = CRITICAL` hoặc `veterinarian_required = true` (dấu hiệu bệnh Colic - tắc ruột xoắn dạ dày gây chết ngựa nhanh chóng), hệ thống ngay lập tức bắn cảnh báo ưu tiên cao nhất (`URGENT`) về trung tâm điều hành.
  * Tính chất **Bất biến (`Immutable`)** của hồ sơ y tế: Ngăn chặn tuyệt đối việc chỉnh sửa các chỉ số sinh hiệu và chẩn đoán ban đầu để phục vụ làm bằng chứng pháp lý khi xảy ra tranh chấp bồi thường bảo hiểm.

#### 2. 🔵 Kỹ Thuật Rất Khó (Tech Hard)
* **Kiến trúc GPS Streaming Real-time, Ephemeral Cache & Geofence 500m Tự Động ([BR-045](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L338-L344), [BR-046](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L345-L359), [UC-53](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow4/UC-53-track-realtime-location.md)):**
  * Chu kỳ ping định vị GPS 15 giây/lần từ Geolocation API của trình duyệt di động tài xế.
  * **Chính sách không lưu trữ GPS vào CSDL quan hệ SQL (No Persistence / Ephemeral Cache):** Tọa độ được lưu tạm thời trên bộ nhớ đệm (In-memory / Redis cache) để tránh gây phình và nghẽn I/O database.
  * Thuật toán nhận diện đến đích tự động qua **Geofencing bán kính 500m**: Khi tọa độ xe nằm trong bán kính 500m của điểm đến liên tiếp trong 2 chu kỳ ping (30 giây), hệ thống tự động ghi nhận sự kiện đến đích và chốt mốc thời gian `actual_end_at` (cơ chế fallback theo e-POD nếu mất GPS).
  * Truyền phát dữ liệu Real-time qua WebSocket / SignalR: Tự động vẽ nối cung đường từ điểm bắt đầu có sóng trở lại khi phương tiện đi qua vùng mất kết nối mạng.
  * Phân tầng giao diện theo vai trò ([UC-49a/b/c](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow4/UC-49-view-transport-progress.md)): Desktop đầy đủ 4 tabs chuyên sâu cho Manager; Mobile 3 tabs tinh gọn ẩn bản đồ nặng cho tổ lái; Customer Portal hiển thị Milestone Timeline và ẩn hoàn toàn các sự cố nội bộ.

#### 3. 🟢 Phần Đơn Giản để Hoàn Thành Flow (Simple Flow)
* **Nhật ký Thể trạng Ngựa & Chụp Ảnh Hiện Trường ([UC-51](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow4/UC-51-record-horse-health-log.md), [UC-52](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow4/UC-52-add-horse-condition-notes-and-photos.md), [UC-54](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow4/UC-54-view-horse-health-status.md)):**
  * Ghi nhật ký sức khỏe định kỳ tại các trạm dừng (tình trạng ăn uống, biểu hiện căng thẳng stress do rung lắc xe).
  * Tải lên danh sách nhiều hình ảnh thực tế (Multi-Photo URLs theo [BR-049](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L380-L383)) ghi lại thể trạng và vết trầy xước của ngựa tại thời điểm kiểm tra.

---

### 👤 Thành viên 5: Xử Lý Sự Cố Khẩn Cấp, Đổi Lộ Trình (RETURN), Bàn Giao (e-POD) & Quyết Toán Hóa Đơn SePay (Flow 5 & Flow 6)

* **Vị trí trong luồng:** Chốt chặn cuối cùng — Giải quyết khủng hoảng sự cố, chuyển giao ngựa an toàn và quyết toán tài chính tự động.
* **Tài liệu tham chiếu:**
  * Đặc tả API: [flow5.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow5/UC-58-manual-route-decision-incident.md), [flow6.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/api-contract/flow6.md)
  * Tài liệu SePay IPN: [SEPAY_IPN_FLOW.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/SEPAY_IPN_FLOW.md)
  * Edge cases hệ thống: [E2E_EdgeCaseSystem.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/E2E_EdgeCaseSystem.md)
  * Quy tắc nghiệp vụ: [business-rules.md (BR-047, BR-053 → BR-067)](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L413-L567)
  * Use Cases: [UC-58-manual-route-decision-incident.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow5/UC-58-manual-route-decision-incident.md), [UC-62-process-final-handover-record.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow6/UC-62-process-final-handover-record.md), [UC-67-create-invoice.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow6/UC-67-create-invoice.md), [UC-70-record-payment.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow6/UC-70-record-payment.md).

#### 1. 🔴 Nghiệp Vụ Rất Khó (Business Hard)
* **Quy trình Điều phối Lộ trình Quay đầu khẩn cấp RETURN ([BR-066](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L550-L560), [UC-58](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow5/UC-58-manual-route-decision-incident.md)):**
  * Xử lý khủng hoảng khi tuyến chính và tuyến BACKUP đều bất khả thi (xe hỏng hoàn toàn, bão tuyết đóng cửa khẩu, ngựa ốm nặng).
  * Luồng đề xuất & phê duyệt: RC đề xuất lên LM duyệt; nếu LM duyệt -> kích hoạt RETURN, sinh hồ sơ `EXTRA` (BR-048), hủy tuyến cũ; nếu LM từ chối -> tổ lái nhận chỉ thị **"Hold & Wait"** kèm `decision_note` của LM bắt buộc dừng chờ tại chỗ.
  * Thẩm quyền đặc biệt: LM có toàn quyền chủ động tự kích hoạt RETURN ngay lập tức khi phát hiện tình huống nguy cấp mà không cần chờ RC đề xuất.
  * Cơ chế bảo mật thông tin sự cố ([BR-065](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L538-L549)): Loại trừ hoàn toàn Customer khỏi mọi thông báo và giao diện sự cố nội bộ.
* **Nghiệp vụ Bàn giao Đa bên & Hóa đơn Quyết toán Phức hợp ([BR-047](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L360-L370), [BR-054 → BR-058](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L427-L471), [UC-62](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow6/UC-62-process-final-handover-record.md), [UC-67](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow6/UC-67-create-invoice.md)):**
  * Biên bản bàn giao 4 mô hình: Customer ↔ Employee, Employee ↔ Employee, TransportProvider ↔ Employee, TransportProvider ↔ Customer.
  * Quy tắc Hóa đơn FINAL duy nhất: Mỗi booking chỉ có tối đa 1 hóa đơn FINAL active; tự động cấn trừ tiền cọc `DEPOSIT` vào hóa đơn `FINAL` bằng dòng âm tiền; khóa nội dung bất biến khi đã phát hành (`ISSUED`); thuế VAT cố định 20% và chuẩn hóa số nguyên VND (không dùng cents).

#### 2. 🔵 Kỹ Thuật Rất Khó (Tech Hard)
* **Tích hợp Cổng Thanh toán SePay qua Webhook IPN Bất đồng bộ ([SEPAY_IPN_FLOW.md](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/SEPAY_IPN_FLOW.md), [BR-062](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L498-L511), [UC-70](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow6/UC-70-record-payment.md)):**
  * Ký form khởi tạo checkout từ trình duyệt bằng chữ ký điện tử **HMAC-SHA256 Base64** với `SecretKey`.
  * Xác thực Webhook IPN an toàn bằng hàm `CryptographicOperations.FixedTimeEquals` so sánh SHA-256 hash của secret key trong header `X-Secret-Key` nhằm chống triệt để tấn công Timing Attack.
  * Cơ chế Idempotency & Serializable Locking: Chống xử lý trùng tiền (Double-spending/Replay attack) khi cổng thanh toán retry gửi webhook nhiều lần.
  * Sử dụng Transactional Outbox Pattern để lưu email/thông báo trong cùng một Database Transaction với việc chuyển trạng thái hóa đơn sang `PAID`.
* **Cơ chế Chấm dứt Chặng Atomic (`superseded_at`) ([E2E_EdgeCaseSystem.md:L20-37](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/E2E_EdgeCaseSystem.md#L20-L37)):**
  * Kỹ thuật đánh dấu thời điểm bị thay thế `RoutePlanRoute.superseded_at = now()` cho các chặng chưa đi trong cùng 1 transaction nguyên tử thay vì xóa cứng dữ liệu, vừa kích hoạt lộ trình mới vừa bảo toàn toàn bộ lịch sử phục vụ kiểm toán.

#### 3. 🟢 Phần Đơn Giản để Hoàn Thành Flow (Simple Flow)
* **Báo cáo Sự Cố, Đóng Sự Cố Hiện Trường & Báo Cáo Quản Trị ([UC-55](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow5/UC-55-report-vehicle-traffic-incident.md), [UC-56](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow5/UC-56-report-horse-health-incident.md), [UC-60](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow5/UC-60-record-emergency-cost-utilization.md), [UC-68](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow6/UC-68-issue-invoice.md), [UC-69](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow6/UC-69-view-invoice.md), [UC-73](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow6/UC-73-view-on-time-delivery-report.md), [UC-74](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow6/UC-74-view-incident-frequency-report.md), [UC-77](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/flow6/UC-77-view-transport-history-audit.md)):**
  * Form tài xế gửi báo cáo sự cố xe/ngựa; quyền tự đánh dấu đã xử lý sự cố 0 đồng tại hiện trường theo [BR-067](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/business/business-rules.md#L561-L566).
  * Phát hành và xem hóa đơn; xem bảng báo cáo thống kê tỷ lệ đúng giờ (On-Time Delivery Rate) và tần suất phát sinh sự cố của toàn đội xe.

---

## 💡 Kịch Bản Chuyển Giao Lời Thuyết Trình (Handover Cues)

1. **Member 1 $\rightarrow$ Member 2:**
   > *"Sau khi Booking `REQ-20261021-0042` được Logistics Manager phê duyệt và hệ thống tự động sinh bản ghi chuyến vận chuyển `Transport`, thách thức lớn nhất là làm sao đưa đàn ngựa qua các cửa khẩu biên giới với hàng chục chứng từ pháp lý quốc tế. Xin mời bạn [Member 2] trình bày giải pháp Hồ sơ pháp lý & Kiểm dịch."*

2. **Member 2 $\rightarrow$ Member 3:**
   > *"Khi bộ hồ sơ pháp lý `ComplianceDossier` đã được thẩm định và xác nhận các điều kiện cửa khẩu BCP, chuyến đi cần một kế hoạch lộ trình chi tiết và đội xe chuyên dụng. Xin mời bạn [Member 3] trình bày về Hoạch định Lộ trình và Phân công nhân sự 2 đợt theo Luật Phúc lợi Động vật EU."*

3. **Member 3 $\rightarrow$ Member 4:**
   > *"Khi lộ trình đã đạt trạng thái `CONFIRMED` và tài xế cùng chuyên viên áp tải đã sẵn sàng, phương tiện chính thức lăn bánh ra khỏi chuồng. Làm sao để giám sát vị trí xe từng giây và phát hiện kịp thời các biến chứng sức khỏe của ngựa? Xin mời bạn [Member 4] trình bày về Giám sát GPS thời gian thực và Quản lý sinh hiệu ngựa."*

4. **Member 4 $\rightarrow$ Member 5:**
   > *"Dù giám sát chặt chẽ, trên hành trình xuyên quốc gia luôn có thể xảy ra các sự cố bất khả kháng như bão tuyết đóng cửa khẩu hoặc ngựa bị đau bụng cấp tính. Hệ thống Pegaxus xử lý tình huống khẩn cấp này, tổ chức quay đầu xe an toàn, ký biên bản bàn giao điện tử và quyết toán tài chính ra sao? Xin mời bạn [Member 5] trình bày phần chốt lại của hệ thống."*
