---
id: UC-43
links:
  depends_on:
    - ref: API-F3-ROUTE-PLAN
      why: "API RP1: tạo Route Plan"
    - ref: API-F3-LOCATION-ROUTE-MASTER-MAP
      why: "Danh mục Location và Route khi dựng chặng"
    - ref: BR-033
      why: "Giờ lái và trạm nghỉ khi kiểm tra lộ trình"
    - ref: BR-034
      why: "Tổng hành trình quá 24h phải nghỉ tại Control Post"
    - ref: BR-044
      why: "Điều kiện Transport và TransportPlan trước khi lập lộ trình"
    - ref: BR-052
      why: "Mở phân công đợt 2 sau khi CONFIRMED"
  related:
    - ref: UC-49
      why: "Cập nhật lộ trình đã tạo"
    - ref: UC-47
      why: "Lộ trình dự phòng lập sau lộ trình chính"
---
# UC-43: Tạo lộ trình (Create Route Plan)

## Metadata

- **Story**: Là Điều phối viên Đội xe & Lộ trình (Route Coordinator), tôi muốn xây dựng kế hoạch lộ trình di chuyển hoàn chỉnh (`RoutePlan`) cho một chuyến vận chuyển (`Transport`) từ màn hình Chi tiết Kế hoạch Vận chuyển (`Transport Plan Detail`), xác định các chặng di chuyển, trạm dừng nghỉ, trạm kiểm dịch BCP và điểm tiếp nhiên liệu để chuẩn bị cho công tác kiểm tra hồ sơ pháp lý và điều phối phương tiện.
- **Context**: UC-43 thuộc Flow 3. Khi Booking chuyển sang `APPROVED`, hệ thống tự động sinh bản ghi `Transport` (`CREATED`), sau đó Logistics Manager chủ động tạo `TransportPlan` (`DRAFT` -> chuyển `APPROVED` khi Khách thanh toán `DEPOSIT PAID`) và phân công Đợt 1 cho TS + RC (BR-044, BR-052). Dựa trên phân công của LM, TS khởi tạo bộ hồ sơ pháp lý ở trạng thái `DRAFT` (`UC-24`) và Route Coordinator lập lộ trình hoàn chỉnh (`RoutePlan` ở `DRAFT`) từ màn hình Chi tiết Transport Plan (`SCR-F3-005`). Nghiệp vụ Báo giá độc lập không can thiệp hay cản trở việc tạo Route Plan. Khi RC nộp duyệt pháp lý (`submittedForReviewAt`), Chuyên viên Pháp lý (TS) rà soát khả thi theo tuyến đường qua API `RP7`. Nếu phát hiện khu vực/cửa khẩu nào không xin được phép, TS từ chối để RC điều chỉnh. Khi tất cả giấy tờ của tuyến đường được xác nhận "xin được", `RoutePlan` chuyển `CONFIRMED` và `ComplianceDossier` chuyển `IN_PREPARATION` để mở cho Khách hàng nộp hồ sơ và mở phân công Đợt 2 (riêng việc chuyển `Transport` sang `READY` và khởi hành `PICKUP` ở UC-72 vẫn yêu cầu `MAIN` `ComplianceDossier` đạt `APPROVED`).
- **Sprint**: 3
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `FLEET_ROUTE_COORDINATOR` hoặc `LOGISTICS_MANAGER`.
- Yêu cầu vận chuyển (`Booking`) ở trạng thái `APPROVED`, đã có `Transport` (`TR-...`) và `TransportPlan` đã được LM tạo & Khách thanh toán cọc (`APPROVED`).
- Route Coordinator đã được phân công phụ trách.

### Trigger

- Route Coordinator (hoặc LM) nhấn nút "Tạo Lộ trình" (Create Route Plan) hoặc "Chỉnh sửa Lộ trình" từ màn hình Chi tiết Kế hoạch Vận chuyển (`Transport Plan Detail` - `SCR-F3-005`).

## Flow

### Main Flow

1. Route Coordinator xem chi tiết đơn hàng đã đặt cọc (điểm đi, điểm đến, số lượng ngựa, thời gian khởi hành).
2. Coordinator chọn "Tạo Lộ trình Mới".
3. Hệ thống hiển thị bản đồ tuyến đường Châu Âu và danh sách các chặng (`Route`) có sẵn trong CSDL. Coordinator sử dụng công cụ tìm kiếm hoặc danh sách để chọn các chặng phù hợp (Hệ thống **không có tính năng tự động gợi ý** Route).
4. Coordinator thiết lập chuỗi các tuyến chặng nối tiếp từ Điểm khởi hành đến Điểm đích:
   - Thêm các điểm dừng nghỉ (Rest Stops) tối thiểu 45 phút sau mỗi 4 - 4.5 giờ lái xe (tuân thủ BR-033).
   - Thêm Trạm Kiểm soát Thú y / Kiểm dịch Cửa khẩu (`Control Post / BCP`) bắt buộc cho các chuyến xuyên biên giới.
   - Nếu tổng hành trình vượt quá 24 giờ, Coordinator bắt buộc thiết lập điểm hạ tải và nghỉ ngơi 24 giờ liên tục tại Trạm Kiểm soát Thú y Phê duyệt (`Approved Control Post`) (tuân thủ BR-034).
   - Đánh dấu các chặng sử dụng phương tiện nội bộ hoặc chặng sử dụng đối tác vận chuyển bên ngoài (`TransportProvider`). Với chặng dùng bên thứ 3, Coordinator gắn `provider_id` trực tiếp vào chặng đường (`RoutePlanRoute`), không gán mã tài xế/nhân viên đi kèm nội bộ.
5. Coordinator nhấn "Lưu Dự thảo Lộ trình".
6. Hệ thống tạo bản ghi `RoutePlan` ở trạng thái `DRAFT` và tự động gửi thông báo cho Chuyên viên Pháp lý (`Transport Specialist` - TS) để rà soát điều kiện pháp lý/giấy tờ theo tuyến đường.
7. Transport Specialist kiểm tra tính khả thi pháp lý của từng quốc gia/cửa khẩu trên lộ trình vừa tạo:
   - Khi TS chấp nhận RoutePlan khả thi và thực hiện chuyển trạng thái `ComplianceDossier` từ `DRAFT` sang `IN_PREPARATION`, hệ thống hiểu rằng TS chấp nhận RoutePlan này có thể xin giấy phép được, và tự động chuyển `RoutePlan.status` từ `DRAFT` sang `CONFIRMED`.
   - Kết quả thẩm định từ TS không lưu bảng riêng mà được BE xử lý tra cứu/audit trực tiếp từ `ComplianceDossier`.
8. Trạng thái `CONFIRMED` xác nhận lộ trình khả thi về mặt pháp lý, đồng thời kích hoạt cho phép Manager thực hiện Phân công Nhân sự Đợt 2 (Driver & Escort) và mở quyền nộp hồ sơ pháp lý cho Khách hàng. *(Lưu ý: Xe chỉ chuyển `Transport = READY` và khởi hành `PICKUP` sau khi `MAIN` `ComplianceDossier` đạt `APPROVED` ở UC-33).*

### Alternative Flow

#### ALT-01: Điểm tuyến đường bị chặn/không xin được giấy tờ pháp lý (Legal Route Re-routing)

1. Tại bước 7, Transport Specialist phát hiện một quốc gia/cửa khẩu BCP trên lộ trình dự thảo không thể xin được giấy phép (do dịch bệnh địa phương, cấm quá cảnh, hoặc hải quan từ chối cấp phép).
2. TS gửi thông báo phản hồi lỗi pháp lý cho Route Coordinator kèm lý do cụ thể.
3. Route Coordinator mở lại `RoutePlan` dự thảo, thực hiện điều chỉnh tuyến đường đi vòng qua khu vực/cửa khẩu hợp pháp khác (lập kế hoạch lộ trình thay thế).
4. Coordinator nhấn "Gửi lại để TS Thẩm định".
5. TS kiểm tra lại tuyến đường mới, xác nhận các giấy tờ pháp lý của tuyến mới khả thi ("xin được hết"), tiến hành thông qua lộ trình (chuyển dossier sang `IN_PREPARATION` -> `RoutePlan` tự động chuyển sang `CONFIRMED`).

### Exception Flow

#### EXC-01: Vi phạm quy định thời gian lái xe và nghỉ ngơi (BR-033 / BR-034)

1. Coordinator thiết lập chặng xe chạy liên tục không có trạm nghỉ ngơi 24h cho ngựa.
2. Hệ thống kiểm tra phía server, phát hiện vi phạm và chặn lưu `RoutePlan`.
3. Hệ thống báo lỗi: "Violation of mandatory rest rules (BR-033/BR-034). Maximum continuous driving time is 24 hours and mandatory 24h rest for trips over 24 hours."

## Acceptance Criteria

### AC-001: Tạo Lộ trình hợp lệ thành công

- **Given**: Booking quốc tế đã đặt cọc từ Pháp đi Đức.
- **When**: Coordinator tạo lộ trình có đầy đủ điểm dừng nghỉ 45 phút sau 4 giờ và trạm BCP hợp lệ, gửi cho TS kiểm tra.
- **Then**: Hệ thống lưu `RoutePlan` ở trạng thái `DRAFT`, sau khi TS duyệt chuyển dossier sang `IN_PREPARATION` thì `RoutePlan` tự động chuyển sang `CONFIRMED`.

### AC-002: Xử lý phản hồi từ TS khi tuyến đường không xin được giấy tờ

- **Given**: TS từ chối chặng qua cửa khẩu BCP A do không xin được giấy phép kiểm dịch.
- **When**: Coordinator nhận thông báo và điều chỉnh lộ trình chuyển sang cửa khẩu BCP B.
- **Then**: Hệ thống cập nhật `RoutePlan`, xóa chặng cũ, lưu chặng mới và gửi TS kiểm tra lại.

### AC-003: Gán mã ProviderID cho chặng thuê ngoài bên thứ 3

- **Given**: Lộ trình có 1 chặng bay do Hãng hàng không Lufthansa thực hiện.
- **When**: Coordinator chọn chặng này là dịch vụ bên thứ 3 và chọn Provider Lufthansa (`provider_id`).
- **Then**: Hệ thống lưu `provider_id` vào `RoutePlanRoute`, ẩn yêu cầu nhập `driver_id` và `escort_id` nội bộ cho chặng đó.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules


- BR-034: Giới hạn tổng hành trình và nghỉ ngơi ngựa (>24h bắt buộc hạ tải nghỉ 24h tại Approved Control Post)
- Quy tắc nghiệp vụ bổ sung: Chốt Route Plan & Giấy tờ sau khi cọc và sau khi TS xác nhận xin đủ giấy tờ.
- Quy tắc thuê ngoài: Gán `provider_id` thay cho `driver_id` + `escort_id` đối với dịch vụ bên thứ 3.

### Dependencies

- Services: Route Service, Location Master Service, Dossier Requirement Sync

## Non-Functional

- Accuracy: Tính toán thời gian di chuyển (ETA) và tổng quãng đường chính xác.
- Usability: Tích hợp bản đồ trực quan hiển thị các điểm dừng nghỉ và BCP.

## Out of Scope

- Quản lý chi tiết nội bộ đơn hàng/tài xế của nhà cung cấp bên thứ 3.
