---
id: UC-58
links:
  depends_on:
    - ref: API-F3-THAY-DOI-LO-TRINH-KHAN-CAP
      why: "API EC1–EC4: bật BACKUP và RETURN"
    - ref: API-F3-ROUTE-PLAN
      why: "API RP8: đổi xe giữa chuyến"
    - ref: BR-036
      why: "Trường hợp đổi lộ trình bắt buộc LM duyệt"
    - ref: BR-048
      why: "Hồ sơ EXTRA khi quay đầu RETURN"
    - ref: BR-058
      why: "Chi phí phát sinh tính bằng VND số nguyên"
    - ref: BR-066
      why: "Luồng RETURN, Hold & Wait và LM tự kích hoạt"
  related:
    - ref: UC-57
      why: "Phê duyệt chỉ còn khi đang di chuyển"
    - ref: UC-59
      why: "Đề xuất chuyển lộ trình dẫn tới phê duyệt"
---
# UC-58: Phê duyệt thay đổi lộ trình cho một yêu cầu vận chuyển trong lúc vận chuyển (Approve Route Plan Change During Transit)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Trần Anh Tuấn), tôi muốn xem xét và phê duyệt đề xuất thay đổi lộ trình khẩn cấp từ Điều phối viên khi chuyến đi đang diễn ra (do kẹt xe kéo dài, thời tiết xấu hoặc thay đổi cửa khẩu BCP) để điều chỉnh chứng từ kiểm dịch và đảm bảo hành trình di chuyển an toàn cho chiến mã.
- **Context**: UC-58 thuộc Flow 3 (kết nối Flow 4 - Xử lý sự cố). Khi xe đang thực hiện chuyến đi di chuyển trên đường (`IN_TRANSIT`):
  1. Nếu Tài xế chọn đường tránh tạm thời lệch dưới 50 km và trễ dưới 1 giờ: Tài xế chủ động chọn đường không cần phê duyệt (tuân thủ BR-036).
  2. Mọi thay đổi lộ trình phát sinh thêm trạm dừng nghỉ 24 giờ hoặc thay đổi Cửa khẩu BCP (ví dụ: chuyển từ cửa khẩu Calais sang Dunkirk): Bắt buộc phải trình Logistics Manager phê duyệt trên hệ thống để điều chỉnh chứng từ kiểm dịch và cập nhật lại lịch trình cho Khách hàng (tuân thủ BR-036).
- **Sprint**: 3
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `LOGISTICS_MANAGER`.
- Chuyến vận chuyển đang ở trạng thái di chuyển (`IN_TRANSIT`).
- Route Coordinator đã gửi yêu cầu thay đổi lộ trình khẩn cấp (`IN_TRANSIT_ROUTE_CHANGE_REQUESTED`).

### Trigger

- Manager nhận cảnh báo sự cố khẩn cấp (UC-70) và mở giao diện phê duyệt thay đổi lộ trình dọc đường.

## Flow

### Main Flow

1. Manager mở cảnh báo yêu cầu thay đổi lộ trình dọc đường cho chuyến đi đang `IN_TRANSIT`.
2. Manager xem chi tiết đề xuất thay đổi lộ trình do Route Coordinator lập:
   - Lý do thay đổi (bão tuyết đóng đường đèo, sự cố tai nạn kẹt xe, hoặc trạm BCP Calais bị đình công).
   - Tuyến đường cũ vs. Tuyến đường mới đề xuất (tuyến dự phòng hoặc tuyến tránh thủ công).
   - Sự thay đổi về Cửa khẩu BCP, trạm dừng nghỉ 24h bổ sung, và thời gian dự kiến đến mới (New ETA).
   - Chi phí phát sinh ước tính: Tính bằng đơn vị tiền tệ **VND dạng số nguyên (`bigint`)** theo BR-058 (phí đường vòng, phí lưu chuồng thêm ngày, phí đổi vé phà/chuyến bay).
3. Manager xem xét các phương án:
   - **Sử dụng Lộ trình Dự phòng có sẵn**: Nếu lộ trình dự phòng đã chốt trước khởi hành giải quyết được sự cố, Manager phê duyệt kích hoạt ngay.
   - **Lập Tuyến tránh Thủ công mới**: Nếu lộ trình dự phòng không khả thi, Manager xem tuyến tránh thủ công do Coordinator và TS vừa thỏa thuận.
4. Manager nhấp chọn "Phê duyệt Thay đổi Lộ trình".
5. Hệ thống thực hiện:
   - Cập nhật tuyến đường mới vào `RoutePlan` active của chuyến đi.
   - Phát cảnh báo cho Transport Specialist (TS) để kiểm tra/sinh hồ sơ pháp lý bổ sung (`dossier_type = EXTRA`, BR-048) và cập nhật khai báo chứng từ kiểm dịch khẩn cấp với cửa khẩu BCP mới.
   - Cập nhật thời gian dự kiến đến (New ETA) trên giao diện tracking của Khách hàng (`Customer`) mà không phát cảnh báo hay tiết lộ chi tiết sự cố nội bộ hoảng loạn (Customer bị loại trừ khỏi danh sách nhận thông báo sự cố chuyến).
   - Tự động gửi lộ trình mới xuống ứng dụng di động Responsive Web của Tài xế (`Driver`).
   - Ghi nhận chi phí chênh lệch (số nguyên VND) vào hồ sơ báo cáo sự cố (Incident Report) để làm căn cứ lập hóa đơn phụ thu (`SUPPLEMENTARY`) ở Flow 1 nếu có.
6. Hệ thống hiển thị thông báo phê duyệt thành công và cập nhật sơ đồ tuyến đường di chuyển thời gian thực.

### Alternative Flow

#### ALT-01: Từ chối thay đổi và yêu cầu chọn phương án khác

1. Tại bước 4, Manager thấy tuyến đường mới không đảm bảo sức khỏe cho ngựa, chọn "Từ chối Phương án".
2. Manager nhập chỉ đạo điều chỉnh và yêu cầu Coordinator lập phương án tránh khác.
3. Hệ thống giữ nguyên vị trí an toàn hiện tại của xe và gửi thông báo cho Coordinator.

#### ALT-02: Đổi xe giữa chuyến khi xe gặp sự cố hỏng hóc (RP8 - Mid-trip Vehicle Change)

1. Khi xe đang di chuyển trên đường gặp sự cố hỏng hóc nặng không thể tiếp tục chạy (đã báo qua UC-68) và tổ lái đã gửi yêu cầu chi phí thuê xe thay thế `REPLACEMENT_VEHICLE` (UC-60).
2. Logistics Manager thẩm định và phê duyệt chi phí `REPLACEMENT_VEHICLE` tại UC-61 (và thực hiện đổi xe theo quy trình UC-62).
3. Khi chi phí được duyệt: Xe cũ hỏng tự động chuyển trạng thái `status = OUT_OF_SERVICE`. Hệ thống phát thông báo khẩn cho Route Coordinator.
4. Route Coordinator truy cập trang chi tiết Route Plan `ACTIVE` (hoặc bấm nút "Đổi xe" từ màn hình sự cố UC-59 điều hướng sang kèm `?changeVehicle={incidentReportId}`).
5. RC mở Dialog Đổi xe giữa chuyến (K-03, D-02):
   - Hệ thống tự động xác định các chặng chưa đến của lộ trình.
   - RC chọn chặng cần đổi theo UUID chặng (`routePlanRouteId`).
   - RC chọn xe thay thế từ danh sách xe khả dụng (`status = AVAILABLE`), nhập mã `incidentReportId` và lý do đổi xe.
6. RC nhấn "Xác nhận Đổi xe giữa chuyến".
7. Hệ thống gọi API RP8 (`PATCH /api/v1/route-plans/{routePlanId}/vehicles`):
   - Kiểm tra: Route Plan đang `ACTIVE`, Transport đang `IN_TRANSIT`.
   - Kiểm tra: Sự cố tồn tại và có chi phí `REPLACEMENT_VEHICLE` ở trạng thái `APPROVED` (nếu chưa duyệt $
ightarrow$ `422 REPLACEMENT_COST_NOT_APPROVED`).
   - Kiểm tra: Xe bị thay đúng là xe thuộc sự cố báo hỏng (`422 VEHICLE_NOT_IN_INCIDENT`).
   - Kiểm tra: Xe mới thỏa mãn toàn bộ tiêu chí (tải trọng, trang bị, phương thức, không trùng lịch, giấy tờ còn hạn).
8. Hệ thống thực hiện:
   - Cập nhật xe mới vào chặng được chọn.
   - Tự động thay thế xe cũ bằng xe mới ở tất cả các chặng tương lai chưa đến của cùng kế hoạch còn giữ xe đó (`auto-replacement`).
   - Cập nhật thời điểm `updatedAt`.
9. Hệ thống gửi thông báo cập nhật xe mới cho Tài xế, Hộ tống và Quản lý Logistics.

1. Tại bước 4, Manager thấy tuyến đường mới không đảm bảo sức khỏe cho ngựa, chọn "Từ chối Phương án".
2. Manager nhập chỉ đạo điều chỉnh và yêu cầu Coordinator lập phương án tránh khác.
3. Hệ thống giữ nguyên vị trí an toàn hiện tại của xe và gửi thông báo cho Coordinator.

### Exception Flow

#### EXC-01: Quy trình xử lý phương án Quay đầu xe khẩn cấp (Emergency RETURN Workflow)

1. **Khởi phát đề xuất RETURN từ Điều phối viên (RC)**:
   - Khi Driver báo cáo sự cố (UC-68 / UC-69) cho RC, RC đánh giá phân tích và nhận định sự cố này đặc biệt đáng lo ngại, tuyến đường dự phòng (`BACKUP`) không thể khắc phục hay xử lý được, bắt buộc phải chuyển sang phương án quay đầu (`RETURN`).
   - RC gửi yêu cầu kích hoạt lộ trình `RETURN` lên Quản lý Logistics (LM) kèm giải trình đánh giá rủi ro.
2. **Quyết định của Quản lý Logistics (LM)**:
   - **Trường hợp A: LM Phê duyệt đề xuất RETURN (`EC2`) & Kích hoạt sau khi đủ hồ sơ `EXTRA` (`EC3`)**:
     - Bước A1 — LM duyệt đề xuất `RETURN` (`EC2`): Kiểm tra `MAIN` `ComplianceDossier.status = APPROVED`. Bộ hồ sơ `MAIN` **tuyệt đối không bị chuyển ngược về `DRAFT`** và giữ nguyên trạng thái `APPROVED` (BR-048). Hệ thống tự động khởi tạo một bản ghi `ComplianceDossier` mới với `dossier_type = EXTRA` ở trạng thái `DRAFT` (kế thừa danh sách `DossierRequirement` từ `MAIN`, chưa sao chép tệp chứng từ); lúc này `RoutePlan` `RETURN` vẫn giữ `DRAFT`.
     - Bước A2 — TS thẩm định pháp lý `RETURN` (`RP7`) & Khách hàng hoàn thiện `EXTRA`: TS xác nhận khả thi cho `RETURN` đưa `RoutePlan` `RETURN` sang `CONFIRMED` và `EXTRA` sang `IN_PREPARATION`; Khách hàng nộp chứng từ cho `EXTRA`, TS thẩm định, miễn trừ mục không cần thiết (`D6`), nộp cơ quan chức năng và cập nhật kết quả tới khi `EXTRA` đạt `APPROVED` (đủ vòng đời Flow 2).
     - Bước A3 — LM kích hoạt chạy `RETURN` (`EC3`): Chỉ khi `RoutePlan` `RETURN` ở `CONFIRMED` **và `ComplianceDossier` `EXTRA` đã đạt `APPROVED`** (chưa đạt sẽ chặn `422 RETURN_DOSSIER_NOT_APPROVED`), LM mới kích hoạt tuyến `RETURN` sang `ACTIVE`, đánh dấu các chặng chính chưa đi thành `SUPERSEDED` (`superseded_at = now()`) và gửi thông báo lộ trình quay về cho Driver và Escort.
     - Khi kiểm tra hồ sơ của chuyến xe quay đầu (`RETURN`), hệ thống tổng hợp song song cả hai: **`MAIN` + `EXTRA`** (mục trùng ưu tiên bản của `EXTRA`).
   - **Trường hợp B: LM Không duyệt RETURN (Chỉ đạo Tạm Chờ - Hold & Wait)**:
     - LM nhận định chưa đến mức phải hủy chuyến quay đầu hoặc cần chờ thêm hỗ trợ hiện trường.
     - LM từ chối đề xuất RETURN và nhập văn bản chỉ đạo chi tiết vào trường **`LM Note`** (ví dụ: *"Yêu cầu tấp xe vào trạm dừng km45 nghỉ ngơi cho ngựa uống nước, đợi đội cứu hộ đối tác đến tiếp cận trong 40 phút, nghiêm cấm tự ý quay đầu"*).
     - Hệ thống gửi thông báo đẩy khẩn cấp tức thời tới Driver và Escort trên hiện trường: **Yêu cầu tạm dừng xe, chờ đợi và nghiêm túc làm theo hướng dẫn trong NOTE do LM ghi** cho đến khi có thông báo cập nhật mới.
3. **Thẩm quyền Tự khởi phát/kích hoạt RETURN trực tiếp của LM (Direct LM Return Activation)**:
   - Trong trường hợp RC chưa hoặc không gửi đề xuất RETURN, nhưng khi LM nhận được thông báo sự cố khẩn cấp (UC-70), tự bản thân LM nhận thấy sự cố quá nghiêm trọng (ví dụ: ngựa nguy kịch hoặc xe hư hỏng nặng bất khả kháng) cần phải quay đầu ngay để bảo vệ an toàn cho đàn ngựa.
   - LM có thể chủ động khởi phát quy trình `RETURN` ngay (lập/duyệt đề xuất `RETURN` sinh `EXTRA` ở `EC2`, và sau khi `EXTRA` hoàn tất vòng đời đạt `APPROVED` qua TS/Customer thì kích hoạt `EC3` chạy ngay theo quy trình trên).

## Acceptance Criteria

### AC-001: Phê duyệt đổi cửa khẩu BCP đúng quy định BR-036

- **Given**: Chuyến đi gặp kẹt xe tại Calais, Coordinator đề xuất đổi sang BCP Dunkirk phát sinh thêm trạm nghỉ 24h.
- **When**: Manager kiểm tra và nhấn "Phê duyệt Thay đổi Lộ trình".
- **Then**: Hệ thống cập nhật lộ trình mới, gửi thông báo cho TS điều chỉnh chứng từ kiểm dịch BCP, gửi route mới cho Driver và cập nhật ETA cho Customer.

### AC-002: Miễn phê duyệt cho lệch dưới 50km và trễ dưới 1h

- **Given**: Driver chọn đường tránh kẹt xe lệch 15 km và trễ 20 phút.
- **When**: Driver chọn đường tránh trên app di động.
- **Then**: Hệ thống tự động ghi nhận đường tránh mà không cần tạo ticket yêu cầu Manager phê duyệt ở UC-58 (tuân thủ BR-036).

### AC-003: Xử lý đề xuất RETURN và cơ chế Hold & Wait kèm LM Note
- **Given**: RC gửi đề xuất kích hoạt lộ trình RETURN do sự cố nghiêm trọng không dùng được BACKUP.
- **When**:
  - Nếu LM phê duyệt đề xuất (`EC2`): Hệ thống tự động sinh `ComplianceDossier` loại `EXTRA` (`DRAFT`, giữ `MAIN` ở `APPROVED`); sau khi TS duyệt `RP7` (`EXTRA` sang `IN_PREPARATION`) và `EXTRA` đạt `APPROVED`, LM kích hoạt tuyến `RETURN` (`EC3`) và đánh dấu các chặng cũ chưa đi (`superseded_at`).
  - Nếu LM không phê duyệt: Hệ thống gửi thông báo khẩn yêu cầu Driver và Escort tạm dừng chờ đợi (`Hold & Wait`) và nghiêm túc làm theo hướng dẫn chi tiết trong `LM Note`.
- **Then**: Khi tự bản thân LM nhận thấy cần quay đầu khi nhận cảnh báo sự cố, LM có thể trực tiếp tự kích hoạt RETURN mà không cần chờ RC đề xuất.

### AC-004: Đổi xe giữa chuyến thành công sau khi duyệt chi phí thay xe
- **Given**: Xe chuyên dụng bị hỏng động cơ trên đường, sự cố đã được LM duyệt chi phí `REPLACEMENT_VEHICLE`, và xe hỏng đã chuyển `OUT_OF_SERVICE`.
- **When**: Route Coordinator gửi lệnh đổi xe qua API RP8 kèm `incidentReportId` và xe thay thế mới.
- **Then**: Hệ thống gán xe mới vào chặng hiện tại và các chặng sau chưa đến (`auto-replacement`), đảm bảo chuyến xe có phương tiện tiếp tục hành trình an toàn.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-036: Điều chỉnh lộ trình và phê duyệt (lệch <50km & trễ <1h tự chọn; thêm trạm nghỉ 24h hoặc đổi BCP bắt buộc Manager duyệt)
- Quy trình Sub-incident I1-I8 (xử lý sự cố dọc đường)

### Dependencies

- Services: Emergency Incident Service, Driver Mobile Sync, Legal Dossier Update

## Non-Functional

- Real-time Alerting: Phát thông báo khẩn cấp tức thời qua Email và Web Dashboard trong vòng 3 giây.
- Resilience: Đảm bảo thông tin lộ trình mới được đồng bộ đến điện thoại tài xế ngay cả khi kết nối mạng chập chờn.

## Out of Scope

- Quyết định xử lý y tế trực tiếp cho ngựa bị sốt (thuộc Flow 4 / UC-69).
