---
id: UC-49
links:
  depends_on:
    - ref: API-F3-ROUTE-PLAN
      why: "API RP4, RP8: sửa lộ trình, đổi xe"
    - ref: API-F3-XAC-NHAN-PHAP-LY-CUA-TS
      why: "API RP7: thẩm định pháp lý tuyến mới"
    - ref: BR-033
      why: "Giới hạn giờ lái khi sửa lộ trình"
    - ref: BR-034
      why: "Nghỉ ngơi khi tổng hành trình quá 24h"
    - ref: BR-036
      why: "Điều chỉnh lộ trình và phê duyệt"
    - ref: BR-074
      why: "Cổng nộp hồ sơ trước khi TS thẩm định"
  related:
    - ref: UC-43
      why: "Cập nhật lộ trình đã tạo"
    - ref: UC-62
      why: "Chế độ đổi xe trước khởi hành"
---
# UC-49: Cập nhật lộ trình (Update Route Plan)

## Metadata

- **Story**: Là Điều phối viên Đội xe & Lộ trình (Phạm Hoàng Nam), tôi muốn chỉnh sửa thông tin Kế hoạch Lộ trình (`RoutePlan`) khi kế hoạch chưa được phê duyệt, khi bị Logistics Manager/Transport Specialist yêu cầu điều chỉnh, hoặc khi chủ động phát hiện thay đổi cần thiết trước khởi hành để đảm bảo tuyến đường hoàn toàn khả thi và hợp pháp.
- **Context**: UC-49 thuộc Flow 3. Quá trình lập và cập nhật lộ trình diễn ra tương tác giữa Route Coordinator và Transport Specialist (TS). Nếu TS báo cáo một khu vực/cửa khẩu không xin được giấy tờ pháp lý, Coordinator sẽ vào UC-49 để thay đổi lộ trình (chuyển sang tuyến đường khác). Sau khi cập nhật, hệ thống tự động gửi thông báo để TS duyệt lại giấy tờ pháp lý của tuyến mới và trình Logistics Manager phê duyệt lại.
- **Sprint**: 3
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `FLEET_ROUTE_COORDINATOR`.
- `RoutePlan` chưa ở trạng thái locked/hoàn thành hoặc đang trong luồng điều chỉnh trước khởi hành.

### Trigger

- Route Coordinator bấm nút "Cập nhật Lộ trình" (Update Route Plan) từ màn hình chi tiết Lộ trình.

## Flow

### Main Flow

1. Coordinator mở `RoutePlan` cần điều chỉnh.
2. Coordinator chọn "Cập nhật Lộ trình".
3. Hệ thống mở màn hình chỉnh sửa chuỗi các chặng di chuyển (`RoutePlanRoute`).
4. Coordinator thực hiện điều chỉnh theo đúng phạm vi cho phép:
   - **Chỉnh sửa Route**: Thêm, sửa, hoặc xóa các chặng đường, tuyến đường di chuyển.
   - **Chỉnh sửa Location**: Thay đổi các điểm mốc, điểm khởi hành, điểm đến, trạm dừng nghỉ hoặc cửa khẩu BCP.
   - **Chỉnh sửa Nhà cung cấp**: Thay đổi hoặc chọn lại Nhà cung cấp vận chuyển bên thứ 3 (`provider_id`) cho chặng tương ứng.
   - Nhập lý do cập nhật lộ trình.
5. Coordinator nhấn "Lưu & Gửi Thẩm định Pháp lý".
6. Hệ thống thực hiện:
   - Cập nhật thông tin các chặng trong `RoutePlan`.
   - Giữ trạng thái `RoutePlan` là `DRAFT`.
   - Gửi thông báo cho Transport Specialist (TS) để kiểm tra giấy tờ cho tuyến đường mới.
7. TS tiến hành rà soát giấy tờ pháp lý cho các mốc địa lý mới của tuyến đường:
   - Nếu tất cả giấy tờ của tuyến mới đều xin được ("xin được hết"), TS thông qua thẩm định pháp lý (RP7: `POST /api/v1/route-plans/{routePlanId}/legal-review`).
   - Lộ trình hoàn tất rà soát mà không cần thủ tục phê duyệt lộ trình riêng biệt của LM trước khởi hành (thủ tục duyệt lộ trình trước khởi hành đã được gộp vào thẩm định pháp lý của TS; LM chỉ phê duyệt đổi lộ trình phát sinh khi đang di chuyển tại UC-58).

### Alternative Flow

#### ALT-01: Hủy bỏ các thay đổi đang chỉnh sửa

1. Tại bước 5, Coordinator bấm "Hủy bỏ".
2. Hệ thống hủy tất cả thay đổi chưa lưu, khôi phục lại dữ liệu `RoutePlan` gần nhất.

#### ALT-02: Đổi xe trước khi khởi hành trên Route Plan đã xác nhận (RP8 - Pre-departure Vehicle Change)

1. Tuyến đường `RoutePlan` đã ở trạng thái `CONFIRMED` (và là tuyến chính `PRIMARY`), nhưng trước giờ khởi hành xảy ra tình huống:
   - Phương tiện đã phân công bị trễ từ chuyến trước chưa về kịp (gặp mã lỗi `422 VEHICLE_STILL_ON_ANOTHER_TRIP` tại biên bản giao nhận `PICKUP` - UC-72).
   - Hoặc phương tiện gặp lỗi kỹ thuật đột xuất trong bãi xe cần đổi xe khác.
2. Route Coordinator mở trang chi tiết Route Plan `CONFIRMED` và nhấn nút **"Đổi xe"** (Change Vehicles - Task D-01, K-01).
3. Hệ thống mở hộp thoại "Đổi phương tiện trước khởi hành":
   - Hiển thị danh sách các chặng của lộ trình theo số thứ tự (`sequenceNo`).
   - RC chọn một hoặc nhiều chặng cần đổi xe.
   - RC chọn xe thay thế từ danh sách phương tiện đang sẵn sàng (`status = AVAILABLE`), nhập lý do đổi xe (bắt buộc). Không gửi `incidentReportId` (chỉ dùng khi sự cố giữa chuyến).
4. RC nhấn "Xác nhận Đổi xe".
5. Hệ thống gọi API RP8 (`PATCH /api/v1/route-plans/{routePlanId}/vehicles`), kiểm tra tính hợp lệ:
   - Xe mới thuộc sở hữu công ty, đúng phương thức vận tải (`transport_mode`), đủ sức chứa (`capacity_horses`), đăng kiểm và bảo hiểm còn hạn, không bị trùng lịch với chuyến khác (`409 VEHICLE_SCHEDULE_CONFLICT`).
6. Hệ thống thực hiện cập nhật:
   - Thay thế danh sách xe của chặng được chỉ định.
   - **Tự động thay thế ở các chặng tương lai (`auto-replacement`)**: BE tự động thay xe cũ bằng xe mới ở mọi chặng tiếp theo chưa đi của cùng kế hoạch vận chuyển còn giữ xe đó.
   - Giải phóng xe cũ trở lại trạng thái `AVAILABLE`.
   - Giữ nguyên trạng thái `CONFIRMED` của Route Plan mà không cần tạo lại lộ trình từ đầu hay xin duyệt lại từ đầu.
7. Hệ thống gửi thông báo cho Driver, Escort và Logistics Manager về việc cập nhật xe mới.

1. Tại bước 5, Coordinator bấm "Hủy bỏ".
2. Hệ thống hủy tất cả thay đổi chưa lưu, khôi phục lại dữ liệu `RoutePlan` gần nhất.

### Exception Flow

#### EXC-01: Chuyến đi đã khởi hành (In-Transit Route Edit Restrictions)

1. Coordinator cố gắng dùng UC-49 để sửa lộ trình chuẩn khi xe đã khởi hành chạy trên đường.
2. Hệ thống chặn và thông báo: "Transport is currently in transit. Please use Emergency Route Change (UC-58) for in-transit modifications."

## Acceptance Criteria

### AC-001: Cập nhật Lộ trình theo phản hồi của TS thành công

- **Given**: TS yêu cầu đổi cửa khẩu BCP do cửa khẩu cũ không xin được giấy phép kiểm dịch.
- **When**: Coordinator sửa lộ trình đổi sang cửa khẩu BCP mới và nhấn "Lưu & Gửi Thẩm định Pháp lý".
- **Then**: Hệ thống lưu các chặng mới (vẫn ở trạng thái `DRAFT`) và gửi thông báo tới TS.

### AC-002: Chốt lộ trình sau khi TS xác nhận "xin được hết"
- **Given**: Lộ trình mới đã được TS thẩm định và xác nhận đủ điều kiện pháp lý.
- **When**: TS thực hiện duyệt thông qua thẩm định pháp lý (RP7).
- **Then**: Hồ sơ tuân thủ chuyển trạng thái sang `IN_PREPARATION`, xác nhận lộ trình mới hợp lệ mà không cần bước phê duyệt lộ trình riêng biệt của LM.

### AC-003: Đổi xe trước khởi hành thành công qua API RP8
- **Given**: Route Plan đang ở trạng thái `CONFIRMED`, xe X được gán vào chặng 1 và chặng 2 nhưng xe X bị trễ từ chuyến khác.
- **When**: Route Coordinator chọn chặng 1, chọn xe thay thế Y (`AVAILABLE`), nhập lý do và gửi yêu cầu đổi xe.
- **Then**: Hệ thống gán xe Y vào chặng 1, tự động thay thế xe X thành xe Y ở chặng 2 (`auto-replacement`), giải phóng xe X về `AVAILABLE`, và cập nhật thành công mà không làm gián đoạn kế hoạch lộ trình.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-033: Giới hạn thời gian lái và nghỉ ngơi
- BR-034: Giới hạn tổng hành trình nghỉ 24h
- BR-036: Điều chỉnh lộ trình và phê duyệt
- Quy tắc Nghiệp vụ: Đổi Route Plan khi không xin được giấy tờ pháp lý tại khu vực đó, chỉ chốt khi "xin được hết".

### Dependencies

- Services: Route Management Service, Legal Dossier Service

## Non-Functional

- Concurrency: Xử lý giao dịch khóa lạc quan (Optimistic Locking) ngăn hai người cùng sửa một Route Plan.

## Out of Scope

- Phê duyệt thay đổi lộ trình khẩn cấp khi đang di chuyển (thuộc UC-58).
