---
id: UC-59
links:
  depends_on:
    - ref: API-F3-CHUYEN-LO-TRINH-CHI-PHI-KHAN-CAP-KHI-CO-SU-CO
      why: "API RT1–RT3: ngữ cảnh và quyết định chuyển lộ trình"
    - ref: API-F3-THAY-DOI-LO-TRINH-KHAN-CAP
      why: "API EC1–EC3: kích hoạt BACKUP và RETURN"
    - ref: UC-47
      why: "Nguồn các lộ trình BACKUP đã lập sẵn"
    - ref: BR-033
      why: "Kiểm tra giờ lái khi chuyển tuyến"
    - ref: BR-034
      why: "Trạm nghỉ 24h khi BACKUP quá dài"
    - ref: BR-048
      why: "Sinh hồ sơ EXTRA khi RETURN"
    - ref: BR-052
      why: "Phân công nhân sự và kiểm tra xung đột tài xế"
    - ref: BR-066
      why: "Luồng RETURN, Hold & Wait và LM tự kích hoạt"
  related:
    - ref: UC-58
      why: "Đề xuất chuyển lộ trình dẫn tới phê duyệt"
    - ref: UC-60
      why: "Chi phí phát sinh do đổi lộ trình"
    - ref: UC-68
      why: "Sự cố dẫn tới quyết định đổi lộ trình"
---
# UC-59: Đề xuất chuyển lộ trình khẩn cấp khi xảy ra sự cố (Emergency Rerouting Proposal & Decision)

## Metadata

- **Story**: Là Điều phối viên Đội xe & Lộ trình (Fleet & Route Coordinator - RC), khi Tài xế (Driver) báo cáo sự cố khẩn cấp khiến lộ trình chính (`PRIMARY`) không thể tiếp tục, tôi muốn phân tích tình hình sự cố và đề xuất kích hoạt lộ trình dự phòng đã lập sẵn (`BACKUP`); trong trường hợp cả `PRIMARY` và `BACKUP` đều không đáp ứng được, tôi muốn trình Quản lý Logistics (Logistics Manager - LM) xem xét quyết định tạm dừng chờ tuyến `BACKUP` khả dụng trở lại hoặc kích hoạt lộ trình quay đầu khẩn cấp (`RETURN`), nhằm bảo đảm phúc lợi tối đa cho đàn ngựa và an toàn cho chuyến vận chuyển.
- **Context**: UC-59 thuộc Flow 3 (Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp), kết nối trực tiếp với Flow 3 (Lập Lộ trình), Flow 2 (Hồ sơ Pháp lý) và Flow 4 (Điều hành Chuyến đi).
  - **Quy trình phối hợp nghiệp vụ**:
    - **Tài xế (Driver)**: Phát hiện và báo cáo sự cố khẩn cấp tại hiện trường (UC-68 / UC-69).
    - **Điều phối viên (RC)**: Tiếp nhận cảnh báo (UC-70), phân tích vị trí GPS và tình trạng chặng đường, đề xuất phương án chuyển lộ trình khẩn cấp.
    - **Quản lý Logistics (LM)**: Là người duy nhất có thẩm quyền thẩm định và phê duyệt chuyển lộ trình khẩn cấp (UC-58 / UC-59).
  - **Quy tắc Tuyến đường Chuẩn hóa — Không cấu hình thủ công (No Manual Config / No Ad-hoc Reroute)**:
    - Trong vận tải ngựa đua quốc tế, **tuyệt đối không cho phép tự ý vẽ tuyến tránh thủ công dọc đường** vì mọi tuyến đường bắt buộc phải tuân thủ điều kiện nghiêm ngặt về chuồng dừng nghỉ 24h chuẩn EU/UK, trạm kiểm dịch biên giới BCP chỉ định và xe tải chuyên dụng đạt chuẩn.
    - Mọi phương án điều chỉnh bắt buộc phải dựa trên các kế hoạch tuyến chuẩn hóa trong DB v9 (`RoutePlan` loại `PRIMARY`, `BACKUP`, hoặc `RETURN`).
  - **Cơ chế Xử lý Lộ trình Quay đầu khẩn cấp (`RETURN`)**:
    - **Quy trình RC đề xuất RETURN lên LM**:
      - Khi Tài xế (Driver) báo cáo sự cố (UC-68 / UC-69), RC phân tích hiện trường và nhận định sự cố này đáng lo ngại, lộ trình dự phòng `BACKUP` cũng không thể xử lý được (ngựa ốm nặng, xe hỏng hoàn toàn, biên giới phong tỏa), cần phải chuyển sang quay đầu `RETURN`.
      - RC gửi yêu cầu chuyển sang tuyến `RETURN` lên Quản lý Logistics (LM) để phê duyệt.
      - **Nếu LM phê duyệt**: Tuyến `RETURN` được kích hoạt ngay (`RoutePlan.status = ACTIVE`, các chặng chưa đi của tuyến cũ bị đánh dấu `superseded_at = now()`, tự động sinh hồ sơ bổ sung `ComplianceDossier (EXTRA)` theo BR-048). Thông báo lộ trình quay đầu được gửi tới Driver và Escort.
      - **Nếu LM KHÔNG phê duyệt (Reject/Hold)**: LM nhập ghi chú chỉ đạo cụ thể (`decision_note`). Hệ thống tự động gửi thông báo tới Driver và Escort yêu cầu tổ lái **tạm dừng chờ đợi (Hold & Wait) và làm theo hướng dẫn trong NOTE do LM ghi** cho đến khi có cập nhật mới.
    - **Quy trình LM chủ động tự quyết định RETURN (Direct LM Activation)**:
      - Trong trường hợp RC không báo là muốn return (hoặc chỉ gửi báo cáo sự cố thông thường, hoặc RC chưa kịp phản ứng), nhưng **tự bản thân LM khi tiếp nhận thông báo sự cố (UC-70) nhận thấy tính chất nguy cấp cần thiết phải quay đầu xe ngay** để bảo toàn tính mạng đàn ngựa hoặc phương tiện:
      - **LM có toàn quyền chủ động tự kích hoạt phương án `RETURN`** ngay lập tức mà không cần đợi RC gửi đề xuất trước.
  - **Kiến trúc DB v9 & Cơ chế Thay thế Chặng (`RoutePlanRoute.superseded_at`)**:
    - Bảng `RouteChangeRequest` đã bị loại bỏ khỏi DB v9. Việc thay thế chặng đường được kiểm soát trực tiếp qua:
      - Các chặng chưa đi của tuyến cũ (`RoutePlanRoute.status = PLANNED`) được đánh dấu thời điểm bị thay thế: `RoutePlanRoute.superseded_at = now()`.
      - Các chặng mới của tuyến `BACKUP` hoặc `RETURN` được kích hoạt khi LM phê duyệt hoặc kích hoạt trực tiếp.
  - **Quy tắc Hồ sơ Pháp lý khi Quay đầu RETURN (BR-048)**:
    - Khi LM kích hoạt phương án xe quay đầu (`RETURN`), hệ thống **tuyệt đối không rollback bộ hồ sơ pháp lý cũ về DRAFT** (tránh mất các chứng từ kiểm dịch/thông quan đã hoàn tất).
    - Hệ thống tự động khởi tạo thêm một bộ hồ sơ bổ sung loại **`EXTRA`** (`ComplianceDossier.dossier_type = EXTRA`) trỏ cùng chuyến vận chuyển, cho phép Chuyên viên Pháp lý (`Transport Specialist`) nộp bổ sung giấy tờ kiểm dịch chiều về, đồng thời hệ thống tổng hợp thẩm định song song cả 2 bộ: **`MAIN + EXTRA`**.
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Người dùng đã đăng nhập với vai trò `FLEET_ROUTE_COORDINATOR` (đề xuất) hoặc `LOGISTICS_MANAGER` (phê duyệt / chủ động kích hoạt).
2. Chuyến vận chuyển (`Transport`) đang trong hành trình (`IN_TRANSIT`).
3. Đã có sự cố khẩn cấp được báo cáo (`IncidentReport.status = REPORTED` hoặc `PENDING` - hiển thị UI: Đang xử lý) từ Tài xế (UC-68 / UC-69).
4. Phương tiện hoặc đàn ngựa gặp trở ngại không thể tiếp tục di chuyển theo lộ trình chính hiện tại (`PRIMARY`).

### Trigger

Điều phối viên nhấn nút **"Đề Xuất Chuyển Lộ Trình Khẩn Cấp"** (Propose Emergency Reroute) từ màn hình cảnh báo sự cố (UC-70) hoặc từ màn hình Giám sát tiến độ hành trình (UC-63), hoặc Quản lý Logistics chủ động truy cập xử lý trực tiếp.

---

## Flow

### Main Flow: Đề xuất kích hoạt lộ trình BACKUP và phê duyệt chuyển tuyến

1. **Tiếp nhận sự cố & Đánh giá hiện trường**:
   - RC mở giao diện Xử lý Lộ trình Khẩn cấp của chuyến vận chuyển.
   - Hệ thống hiển thị bản đồ số: Vị trí GPS thời gian thực của xe chở ngựa (UC-66), chặng đang chạy (`status = IN_TRANSIT`), các chặng còn lại chưa đi (`status = PLANNED`), và chi tiết sự cố do Tài xế báo cáo (xe hỏng, sạt lở đèo, ngựa ốm).
2. **Lựa chọn Lộ trình Dự phòng có sẵn (`BACKUP RoutePlan`)**:
   - RC chọn phương án kích hoạt lộ trình dự phòng:
     - Hệ thống tải danh sách các kế hoạch lộ trình dự phòng (`RoutePlan` loại `BACKUP`) đã được lập sẵn và phê duyệt từ Flow 3 (UC-47).
     - RC chọn tuyến `BACKUP` phù hợp với vị trí xe hiện tại, xác định điểm rẽ tiếp nối (*Divert Junction Point*).
3. **Kiểm tra tuân thủ điều kiện vận hành**:
   - Hệ thống tự động kiểm tra giờ lái liên tục của tài xế theo BR-033 (tối đa 24h liên tục, mốc nghỉ tối thiểu 45 phút).
   - Kiểm tra tổng hành trình tuyến `BACKUP`: Nếu kéo dài > 24 giờ, hệ thống bắt buộc kiểm tra sự hiện diện của trạm dừng nghỉ 24h có chuồng đệm rơm theo BR-034.
4. **RC gửi Đề xuất Chuyển Lộ trình tới Quản lý Logistics (LM)**:
   - RC nhập lý do chuyển tuyến (`reroute_reason`), dự kiến chênh lệch thời gian đến nơi (ETA delay), và chi phí phát sinh nếu có (liên kết đề xuất chi phí tại UC-60).
   - RC nhấn **"Trình Duyệt Chuyển Tuyến Khẩn Cấp"** (Submit Emergency Route Proposal).
   - Hệ thống chuyển `RoutePlan` dự phòng sang trạng thái `PENDING_MANAGER_APPROVAL`.
   - Hệ thống tạo `Notification` loại `ROUTE` với `priority = URGENT` gửi tức thời tới `LOGISTICS_MANAGER`.
5. **Logistics Manager (LM) thẩm định và phê duyệt (UC-58)**:
   - LM mở thông báo khẩn cấp, xem xét bản đồ đối chiếu giữa tuyến `PRIMARY` cũ và tuyến `BACKUP` đề xuất.
   - LM nhấn nút **"Phê Duyệt Chuyển Lộ Trình"** (Approve Emergency Route Change).
6. **Hệ thống kích hoạt lộ trình mới trong một Transaction nguyên tử**:
   - Cập nhật các chặng chưa đi của tuyến cũ: `RoutePlanRoute.superseded_at = now()` (chấm dứt hiệu lực theo chuẩn DB v9 mà không đổi enum); `RoutePlan` cũ **giữ nguyên `status = ACTIVE`** (Flow 3 EC2, EC2).
   - Cập nhật trạng thái `RoutePlan` mới sang `ACTIVE`.
   - Cập nhật trạng thái các chặng của tuyến mới sang `PLANNED` (chặng đầu tiên chuẩn bị chạy).
   - Gửi cảnh báo lộ trình mới thời gian thực đến ứng dụng di động của Tài xế (Driver) và Nhân viên áp tải (Escort).

---

### Alternative Flows

#### ALT-01: RC đề xuất chuyển sang RETURN — LM duyệt kích hoạt hoặc từ chối kèm NOTE yêu cầu tổ lái đợi
1. **RC phân tích tình huống**:
   - Driver báo cáo sự cố (UC-68 / UC-69).
   - RC kiểm tra hiện trường và nhận định sự cố này đáng lo ngại, lộ trình dự phòng `BACKUP` cũng không thể giải quyết được (ví dụ: bão tuyết phong tỏa toàn tuyến, cửa khẩu đóng vô thời hạn, ngựa suy kiệt cần cấp cứu ở chuồng gốc, xe hư hỏng nặng).
   - RC chọn phương án quay đầu `RETURN` (sử dụng kế hoạch `RoutePlan` loại `RETURN` có sẵn từ Flow 3) và nhấn **"Trình Duyệt Kích Hoạt RETURN"**.
2. **Hệ thống gửi đề xuất tới LM**:
   - Chuyển `RoutePlan` loại `RETURN` sang trạng thái `PENDING_MANAGER_APPROVAL`.
   - Gửi `Notification` cảnh báo `priority = URGENT` tới `Logistics Manager`.
3. **Logistics Manager thẩm định**:
   - **Kịch bản A — LM Phê duyệt (`APPROVED`)**:
     1. LM nhấn nút **"Phê Duyệt Kích Hoạt RETURN"**.
     2. Hệ thống thực hiện kích hoạt:
        - Cập nhật các chặng chưa đi của tuyến cũ: `RoutePlanRoute.superseded_at = now()`, `RoutePlan` cũ **giữ nguyên `status = ACTIVE`** (Flow 3 EC2, EC2).
        - Tuyến `RETURN` chuyển sang `RoutePlan.status = ACTIVE`.
        - Xử lý hồ sơ pháp lý theo BR-048: Giữ nguyên `ComplianceDossier (MAIN)`, tự động khởi tạo bộ bổ sung `ComplianceDossier (EXTRA)` trỏ cùng `transport_id`.
        - Gửi thông báo khẩn cho `Transport Specialist` chuẩn bị thủ tục kiểm dịch chiều về.
        - Gửi thông báo chỉ đạo quay đầu và chỉ dẫn lộ trình mới tới ứng dụng di động của Tài xế và Escort.
   - **Kịch bản B — LM KHÔNG Phê duyệt (`REJECTED_BY_MANAGER` / Chỉ đạo Chờ đợi)**:
     1. LM đánh giá tình hình chưa cần thiết phải quay đầu hoặc cần theo dõi thêm tại hiện trường.
     2. LM nhấn nút **"Không Duyệt RETURN & Chỉ Đạo Chờ Đợi"** (Reject & Hold).
     3. Hệ thống bắt buộc LM nhập ghi chú chỉ đạo nghiệp vụ cụ thể vào ô **`route_note`** (hiển thị trên UI là `LM Note / decision_note`, tối thiểu 10 ký tự, ví dụ: *Chưa duyệt RETURN. Tài xế đưa xe vào trạm dịch vụ an toàn gần nhất tại KM65, bật hệ thống quạt thông gió khoang xe. Escort kiểm tra thân nhiệt/nhịp tim ngựa định kỳ 30 phút một lần và đợi kỹ thuật viên gara tiếp cận hiện trường lúc 16:00*).
     4. Hệ thống cập nhật đề xuất sang trạng thái `RoutePlan.status = REJECTED_BY_MANAGER` và lưu văn bản chỉ đạo vào `RoutePlan.route_note`.
     5. Hệ thống gửi thông báo trực tiếp tới thiết bị di động của **Driver** và **Escort** (nhúng nội dung `route_note` vào `Notification.message`):
        - Tiêu đề: `[CHỈ ĐẠO CẤP TRÊN] Tạm dừng chờ đợi và thực hiện theo hướng dẫn`.
        - Nội dung: Hiển thị đầy đủ **NOTE do LM ghi**, yêu cầu tổ lái tạm thời giữ an toàn, chờ đợi và tuân thủ nghiêm ngặt chỉ dẫn của LM cho đến khi có cập nhật mới.
     6. Hệ thống cũng thông báo cho RC. Tổ lái bấm "Đã Nhận Chỉ Đạo" chỉ để đánh dấu thông báo đã đọc (không có API riêng). `REJECTED_BY_MANAGER` là trạng thái cuối: RC muốn đề xuất lại thì tạo RoutePlan RETURN mới.

#### ALT-02: Logistics Manager chủ động tự quyết định RETURN khi nhận thông báo sự cố (Direct LM Decision)
1. Khi có sự cố khẩn cấp phát sinh (UC-68 / UC-69), hệ thống gửi cảnh báo (UC-70) tới trung tâm điều hành.
2. Điều phối viên (RC) chưa gửi đề xuất return (hoặc chỉ gửi báo cáo sự cố thông thường, hoặc tình huống quá nguy cấp ngoài giờ làm việc của RC).
3. **Logistics Manager (LM)** khi nhận được thông báo sự cố, tự bản thân nhận thấy tính chất nguy cấp đe dọa sinh mạng đàn ngựa hoặc an toàn phương tiện, cần phải quay đầu khẩn cấp ngay:
4. LM mở màn hình Điều phối Lộ trình Khẩn cấp (UC-59), trực tiếp chọn kế hoạch lộ trình `RETURN` đã lập sẵn.
5. LM nhấn nút **"Chủ Động Phê Duyệt & Kích Hoạt RETURN"** (Direct Manager Activation).
6. Hệ thống bỏ qua bước trình duyệt của RC, kích hoạt ngay lộ trình `RETURN` trong một Transaction nguyên tử:
   - Các chặng chưa đi của tuyến cũ chuyển `RoutePlanRoute.superseded_at = now()`, `RoutePlan` cũ **giữ nguyên `status = ACTIVE`** (Flow 3 EC2, EC2).
   - Tuyến `RETURN` chuyển `RoutePlan.status = ACTIVE`.
   - Sinh tự động bộ hồ sơ kiểm dịch bổ sung `ComplianceDossier (EXTRA)` theo BR-048.
   - Gửi thông báo khẩn cấp cho `Transport Specialist`, Tài xế và Escort triển khai ngay lộ trình quay đầu.

#### ALT-03: Kích hoạt lộ trình BACKUP trong tình huống khẩn cấp ngoài giờ
1. Trong ca trực ban đêm hoặc khi RC không có mặt, `Logistics Manager` trực tiếp mở màn hình UC-59.
2. LM trực tiếp chọn phương án `BACKUP` và nhấn **"Phê Duyệt & Kích Hoạt Ngay"** (Approve & Activate).
3. Hệ thống bỏ qua bước chờ duyệt, kích hoạt ngay lộ trình mới và gửi thông báo tới toàn bộ tổ lái.

---

#### ALT-03: Điều hướng Đổi xe khẩn cấp từ Màn hình Sự cố (Nút "Đổi xe" cho RC - Task D-04)

1. Khi sự cố thuộc loại phương tiện (`category = VEHICLE` hoặc `BOTH`), xe không thể tiếp tục chạy và chi phí thuê xe thay thế `REPLACEMENT_VEHICLE` đã được Quản lý Logistics phê duyệt (`APPROVED`) tại UC-61 (và chuyển sang thực thi đổi xe tại UC-62).
2. Tại màn hình chi tiết sự cố, hệ thống hiển thị nút **"Đổi xe"** (Change Vehicle) dành riêng cho Route Coordinator.
3. Khi RC nhấn nút "Đổi xe":
   - Hệ thống tự động tra cứu ID của Route Plan đang `ACTIVE` của chuyến vận chuyển (`TransportPlanId`).
   - Hệ thống điều hướng RC trực tiếp sang màn hình chi tiết Route Plan `ACTIVE` kèm query parameter `?changeVehicle={incidentReportId}`.
4. Màn hình Route Plan tự động kích hoạt Dialog Đổi xe giữa chuyến (Task D-02, K-03) để RC chọn xe thay thế và gọi API RP8 hoàn tất việc đổi xe.

### Exception Flows

#### EXC-01: Không có phương tiện thay thế khi xe hiện tại chết máy
1. Xe hiện tại hỏng hóc nghiêm trọng không thể lăn bánh (`vehicle_operable = false`).
2. Điều phối viên tìm kiếm phương tiện thay thế nhưng không có xe nội bộ khả dụng trong bán kính 100km.
3. Hệ thống cảnh báo đỏ: *"Không có phương tiện nội bộ sẵn sàng."*
4. Điều phối viên kích hoạt điều động dịch vụ vận tải thuê ngoài khẩn cấp (`TransportProvider` theo UC-52) hoặc đưa ngựa vào chuồng lưu giữ khẩn cấp (`EMERGENCY_STABLE`).

#### EXC-02: Phương án RETURN yêu cầu tái thông quan qua biên giới
1. Phương tiện đã qua cửa khẩu quốc tế nhưng buộc phải quay đầu về nước xuất xứ.
2. Hệ thống cảnh báo: *"Phương án RETURN yêu cầu kiểm dịch tái nhập khẩu qua biên giới. Hồ sơ EXTRA đã được tạo tự động, yêu cầu chuyên viên pháp lý xác nhận thủ tục trước khi xe tới cửa khẩu."*

---

## Acceptance Criteria

### AC-001: Kích hoạt lộ trình BACKUP và đánh dấu superseded_at thành công
- **Given**: Chuyến xe gặp sự cố sạt lở đường tại chặng 2 của lộ trình `PRIMARY`.
- **When**: Điều phối viên (RC) chọn lộ trình `BACKUP` có sẵn, gửi trình duyệt và được Logistics Manager (LM) phê duyệt.
- **Then**:
  - Toàn bộ chặng `PLANNED` của lộ trình `PRIMARY` cũ được cập nhật `RoutePlanRoute.superseded_at = now()`, `RoutePlan` cũ **giữ nguyên `status = ACTIVE`** (Flow 3 EC2, EC2).
  - Lộ trình `BACKUP` chuyển sang `status = ACTIVE`.
  - Thông báo lộ trình mới được gửi tới Tài xế và Escort.

### AC-002: Xử lý đề xuất RETURN từ RC — Kịch bản LM phê duyệt
- **Given**: RC nhận định sự cố xe hỏng nặng và tuyến `BACKUP` không thể xử lý được, gửi đề xuất kích hoạt tuyến `RETURN`.
- **When**: Logistics Manager nhấn "Phê Duyệt Kích Hoạt RETURN".
- **Then**:
  - Hệ thống kích hoạt tuyến `RETURN` (`RoutePlan.status = ACTIVE`).
  - Toàn bộ chặng chưa đi của tuyến cũ được đánh dấu `RoutePlanRoute.superseded_at = now()`, `RoutePlan` cũ **giữ nguyên `status = ACTIVE`** (Flow 3 EC2, EC2).
  - Giữ nguyên hồ sơ `MAIN` và tự động sinh bản ghi `ComplianceDossier` loại `EXTRA` theo BR-048 (`dossier_type = 'EXTRA'`).
  - Thông báo lộ trình quay đầu được gửi tới Driver, Escort và Specialist.

### AC-003: Xử lý đề xuất RETURN từ RC — Kịch bản LM không duyệt (Reject & Hold)
- **Given**: RC gửi đề xuất kích hoạt tuyến `RETURN` lên Quản lý Logistics.
- **When**: LM đánh giá chưa cần quay đầu, nhấn "Không Duyệt RETURN & Chỉ Đạo Chờ Đợi" kèm nội dung NOTE chỉ đạo.
- **Then**:
  - Đề xuất `RETURN` chuyển sang trạng thái `RoutePlan.status = REJECTED_BY_MANAGER` và lưu nội dung chỉ đạo vào `RoutePlan.route_note`.
  - Hệ thống gửi thông báo tức thời tới Driver và Escort với yêu cầu tạm dừng chờ đợi (Hold & Wait) và hiển thị nguyên văn NOTE chỉ đạo của LM để tổ lái thực hiện theo cho đến khi có cập nhật mới.
  - Thông báo gửi tổ lái có `priority = URGENT`; RC cũng được báo và có thể tạo RETURN mới.

### AC-004: Logistics Manager chủ động tự quyết định RETURN khi nhận thông báo sự cố
- **Given**: Sự cố ngựa bị Colic cấp tính nguy kịch được báo cáo từ hiện trường. RC chưa kịp gửi đề xuất return.
- **When**: LM tiếp nhận thông báo sự cố (UC-70), tự nhận thấy tính chất nguy cấp và trực tiếp nhấn "Chủ Động Phê Duyệt & Kích Hoạt RETURN".
- **Then**:
  - Hệ thống bỏ qua bước chờ RC đề xuất, kích hoạt ngay lộ trình `RETURN` (`RoutePlan.status = ACTIVE`).
  - Toàn bộ chặng chưa đi của tuyến cũ chuyển `RoutePlanRoute.superseded_at = now()`, `RoutePlan` cũ **giữ nguyên `status = ACTIVE`** (Flow 3 EC2, EC2).
  - Tự động tạo hồ sơ kiểm dịch bổ sung `ComplianceDossier (EXTRA)` và phát cảnh báo điều phối quay đầu tới toàn bộ tổ lái.

### AC-005: Phân định thẩm quyền phê duyệt
- **Given**: Điều phối viên (RC) hoặc Tài xế (Driver) cố tình gọi API kích hoạt trực tiếp lộ trình `ACTIVE` mà không qua phê duyệt của LM.
- **When**: Hệ thống kiểm tra vai trò người thực hiện.
- **Then**: Trả về lỗi `403 FORBIDDEN`. Chỉ duy nhất `LOGISTICS_MANAGER` có quyền phê duyệt kích hoạt chuyển lộ trình khẩn cấp.

---

### AC-004: Điều hướng đổi xe cho Route Coordinator từ màn hình sự cố
- **Given**: Sự cố xe đã có chi phí `REPLACEMENT_VEHICLE` được LM phê duyệt `APPROVED`.
- **When**: Route Coordinator nhấn nút "Đổi xe" trên giao diện chi tiết sự cố.
- **Then**: Hệ thống điều hướng RC tới trang Route Plan `ACTIVE` của chuyến kèm tham số `incidentReportId` để tiến hành đổi phương tiện theo quy trình UC-62 (API RP8).

## References

### Rules
- **BR-033, BR-034**: Giới hạn thời gian lái xe liên tục tối đa 24h, dừng nghỉ 45p, nghỉ 24h nếu tổng hành trình > 24h.
- **BR-048**: Quy định không rollback hồ sơ cũ khi RETURN, tự động tạo hồ sơ bổ sung loại EXTRA.
- **BR-052**: Phân công nhân sự và kiểm tra xung đột tài xế.

### Database Mapping (DB v9 SSOT)
- `RoutePlan`: `route_plan_id`, `transport_plan_id`, `primary_route_plan_id`, `route_plan_code`, `status` (`route_plan_status: DRAFT, CONFIRMED, ACTIVE, COMPLETED, CANCELLED, PENDING_LEGAL_REVIEW, PENDING_MANAGER_APPROVAL, REJECTED_BY_MANAGER, APPROVED`), `total_distance_km`, `estimated_duration_minutes`, `route_note`.
- `RoutePlanRoute`: `route_plan_route_id`, `route_plan_id`, `route_id`, `sequence_no`, `route_type` (`route_type: PRIMARY, BACKUP, RETURN`), `status` (`route_segment_status: PLANNED, IN_TRANSIT, COMPLETED`), `driver_employee_id`, `escort_employee_id`, `superseded_at`.
- `ComplianceDossier`: `compliance_dossier_id`, `transport_id`, `dossier_type` (`dossier_type: MAIN, EXTRA`), `status`.
- `Notification`: `notification_id`, `transport_id`, `notification_type` (`INCIDENT, ROUTE, ...`), `priority` (`LOW, NORMAL, HIGH, URGENT`), `title`, `message`.

### Dependencies
- **UC-47**: Quản lý lộ trình dự phòng (nguồn cung cấp các plan BACKUP).
- **UC-58**: Phê duyệt thay đổi lộ trình trong lúc vận chuyển (thẩm quyền của LM).
- **UC-68, UC-69**: Sự cố hiện trường kích hoạt nhu cầu đổi lộ trình.
- **UC-60**: Đề xuất chi phí phát sinh nếu chuyển tuyến làm tăng chi phí.
