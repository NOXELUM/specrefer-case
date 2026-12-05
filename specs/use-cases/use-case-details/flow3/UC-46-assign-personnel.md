---
id: UC-46
links:
  depends_on:
    - ref: API-F3-PHAN-CONG-NHAN-SU
      why: "API PS1–PS6: phân công hai đợt"
    - ref: UC-44
      why: "TransportPlan APPROVED là điều kiện phân công đợt 1"
    - ref: BR-052
      why: "Quy trình phân công hai đợt"
    - ref: BR-002
      why: "Mã nhân viên EMP"
    - ref: BR-041
      why: "RoutePlan CONFIRMED mở phân công đợt 2"
---
# UC-46: Phân công nhân sự (Assign Personnel)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Trần Anh Tuấn), tôi muốn phân công nhân sự phụ trách thực hiện chuyến đi theo 2 giai đoạn chuẩn mực (Giai đoạn 1: TS & Coordinator; Giai đoạn 2: Driver & Escort sau khi chốt lộ trình & hồ sơ), đồng thời xử lý gán ProviderID đối với các chặng thuê bên thứ 3 để đảm bảo quy trình vận hành và pháp lý diễn ra chính xác.
- **Context**: UC-46 thuộc Flow 3. Quy trình phân công nhân sự tuân thủ nghiêm ngặt mô hình 2 đợt:
  1. **Đợt 1 (Sau khi Khách hàng Duyệt Báo giá / Thanh toán cọc `DEPOSIT PAID`)**: Kế tiếp quá trình tạo Transport Plan (UC-44), khi `TransportPlan` đạt `APPROVED`, Manager phân công Chuyên viên Pháp lý (`Transport Specialist` - TS) và Điều phối viên Lộ trình (`Fleet & Route Coordinator` - RC) để khởi tạo `ComplianceDossier` (`DRAFT` ở UC-24) và xây dựng lộ trình (`UC-43`). TS và RC lúc này sẽ có quyền truy cập xem các thông tin của Booking và Transport Plan.
  2. **Đợt 2 (Sau khi `RoutePlan` đạt `CONFIRMED`)**: Sau khi Lộ trình được TS thẩm định khả thi pháp lý qua `RP7` (`RoutePlan` chuyển `CONFIRMED` và `ComplianceDossier` chuyển `IN_PREPARATION` mở cho Khách hàng nộp giấy tờ), Manager được phép phân công Tài xế (`Driver` - `DRIVER`) và Nhân viên đi kèm chăm sóc ngựa (`Escort`) cho chuyến đi. *(Lưu ý: Phân công Đợt 2 mở ngay khi `RoutePlan = CONFIRMED`, còn việc chuyển `Transport = READY` và bàn giao khởi hành `PICKUP` ở UC-72 sẽ kiểm tra thêm điều kiện `MAIN` `ComplianceDossier = APPROVED`).*
  3. **Quy tắc Thuê ngoài Bên thứ 3 (3rd Party Provider Mapping)**: Nếu chặng vận chuyển sử dụng bên thứ 3 (hãng hàng không, đơn vị xe tải thuê ngoài), hệ thống **không quản lý chi tiết đơn hàng/tài xế bên thứ 3**, cặp `driver_id` + `escort_id` được thay thế bằng `provider_id`. Hệ thống gắn `provider_id` và tuyến đường (`Route`) trực tiếp với nhau.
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
- `TransportPlan` đã được tạo và Khách hàng đã duyệt báo giá (trạng thái `APPROVED`), và **không ở trạng thái `CANCELLED`**.
- Đối với Phân công Đợt 2: `RoutePlan` ở trạng thái `CONFIRMED` (khi Transport Specialist chấp nhận RoutePlan khả thi và chuyển `ComplianceDossier` từ `DRAFT` sang `IN_PREPARATION`).

### Trigger

- Manager nhấn chọn "Phân công Nhân sự" (Assign Personnel) từ trang Quản lý Kế hoạch Vận chuyển.

## Flow

### Main Flow

#### Luồng Phân công Đợt 1 (Post-Quote Approval):

1. Manager mở trang Phân công Nhân sự cho Transport Plan đã được Khách hàng duyệt báo giá.
2. Hệ thống hiển thị giao diện chọn nhân sự Giai đoạn 1:
   - Chọn Transport Specialist (`EMP-XXXX-XXX`) từ danh sách chuyên viên pháp lý rảnh rỗi.
   - Chọn Fleet & Route Coordinator (`EMP-XXXX-XXX`) từ danh sách điều phối viên.
3. Manager nhấn "Xác nhận Phân công Giai đoạn 1".
4. Hệ thống lưu bản ghi `EmployeeTransportPlan` đợt 1 và gửi thông báo công việc cho TS và Coordinator (lúc này TS và RC sẽ thấy danh sách việc trong UC-42).

#### Luồng Phân công Đợt 2 (Post-Route Confirmation & Dossier Preparation):

5. Khi `RoutePlan` chuyển sang trạng thái `CONFIRMED` (do TS đồng ý khả thi pháp lý và chuyển dossier sang `IN_PREPARATION`), Manager mở lại trang Phân công Nhân sự để thực hiện phân công Đợt 2.
6. Hệ thống hiển thị giao diện phân công Giai đoạn 2 cho các chặng vận chuyển:
   - **Đối với Chặng Nội bộ (Internal Fleet Route)**: Manager chọn Driver (`driver_id`) và Escort (`escort_id`) phù hợp dựa trên bằng cấp, lịch làm việc và sức chứa xe.
   - **Đối với Chặng Thuê ngoài Bên thứ 3 (3rd Party Provider Route)**: Hệ thống ẩn ô chọn `driver_id` và `escort_id` cá nhân; Manager chọn Nhà cung cấp (`provider_id` - `TransportProvider`). Hệ thống tiến hành gắn `provider_id` trực tiếp vào chặng `RoutePlanRoute`.
7. Manager nhấp chọn "Xác nhận & Giao nhiệm vụ Chuyến đi".
8. Hệ thống kiểm tra điều kiện (kiểm tra tài xế không bị trùng lịch chuyến khác, đúng bằng lái xe chở động vật sống).
9. Hệ thống lưu phân công, cập nhật trạng thái phân công chuyến đi thành `FULLY_ASSIGNED`, và gửi thông báo nhiệm vụ kèm lịch trình đến ứng dụng Responsive Web di động của Driver và Escort (hoặc gửi xác nhận cho Provider bên thứ 3).

### Alternative Flow

#### ALT-01: Thay đổi / Điều động nhân sự bổ sung

1. Trước khi chuyến đi khởi hành, một Tài xế bị ốm hoặc bận đột xuất.
2. Manager truy cập màn hình UC-46, chọn "Thay đổi Nhân sự".
3. Manager chọn Tài xế thay thế phù hợp, nhập lý do điều động.
4. Hệ thống cập nhật bản ghi phân công và gửi thông báo điều động cho Tài xế mới.

### Exception Flow

#### EXC-01: Kế hoạch vận chuyển hoặc lộ trình đã bị hủy (CANCELLED Lock - Task U-12)

1. `TransportPlan` hoặc `RoutePlan` đã bị chuyển sang trạng thái `CANCELLED` (do Logistics Manager hủy Booking đã duyệt qua quy trình B12 Cascade Cancellation).
2. Quản lý Logistics mở giao diện phân công nhân sự.
3. Hệ thống hiển thị huy hiệu `CANCELLED` nổi bật, vô hiệu hóa toàn bộ nút phân công Đợt 1, Đợt 2 và nút thay đổi nhân sự.
4. Hệ thống thông báo: *"Kế hoạch vận chuyển này đã bị hủy. Toàn bộ hoạt động phân công nhân sự bị khóa. Dữ liệu phân công trước đó được lưu trữ làm lịch sử truy vết."*

1. Trước khi chuyến đi khởi hành, một Tài xế bị ốm hoặc bận đột xuất.
2. Manager truy cập màn hình UC-46, chọn "Thay đổi Nhân sự".
3. Manager chọn Tài xế thay thế phù hợp, nhập lý do điều động.
4. Hệ thống cập nhật bản ghi phân công và gửi thông báo điều động cho Tài xế mới.

### Exception Flow

#### EXC-01: Phân công Driver/Escort khi RoutePlan chưa ở trạng thái CONFIRMED (Chưa đạt Đợt 2)

1. Manager cố gắng chọn gán Driver/Escort khi `RoutePlan` chưa ở trạng thái `CONFIRMED`.
2. Hệ thống chặn thao tác và báo lỗi: "Cannot assign Driver and Escort until Route Plan is Confirmed by Legal & Operations."

#### EXC-02: Tài xế bị trùng lịch chuyến đi khác

1. Manager chọn một Tài xế đang phụ trách chuyến đi khác trùng khoảng thời gian.
2. Hệ thống phát hiện xung đột lịch làm việc và thông báo: "Driver EMP-XXXX-XXX is already assigned to Transport TP-YYYYMMDD-XXXX during this time slot."

## Acceptance Criteria

### AC-001: Phân công đúng 2 giai đoạn nghiệp vụ

- **Given**: Booking vừa duyệt, chưa có Lộ trình `CONFIRMED`.
- **When**: Manager mở màn hình phân công.
- **Then**: Hệ thống chỉ cho phép gán TS và Coordinator (Đợt 1), khóa giao diện chọn Driver và Escort cho đến khi Route Plan đạt `CONFIRMED` qua thẩm định pháp lý RP7 (Đợt 2).

### AC-002: Xử lý đúng chặng thuê ngoài 3rd Party Provider

- **Given**: Chặng vận chuyển đường hàng không thuê ngoài.
- **When**: Manager phân công chặng này.
- **Then**: Hệ thống không yêu cầu nhập `driver_id` và `escort_id`, gắn `provider_id` trực tiếp vào chặng `RoutePlanRoute` và lưu thành công.

### AC-003: Chặn phân công trùng lịch tài xế

- **Given**: Driver A đã được gán cho chuyến đi từ 10/10 đến 12/10.
- **When**: Manager chọn Driver A cho chuyến đi khác ngày 11/10.
- **Then**: Hệ thống báo lỗi trùng lịch và từ chối lưu.

### AC-004: Khóa toàn bộ thao tác phân công khi kế hoạch bị CANCELLED
- **Given**: `TransportPlan` đang ở trạng thái `CANCELLED` do đơn hàng bị hủy.
- **When**: Quản lý truy cập giao diện phân công nhân sự.
- **Then**: Hệ thống khóa toàn bộ các nút thao tác phân công và đổi người, chỉ cho phép xem lịch sử phân công ở chế độ chỉ đọc.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-002: Mã nhân viên `EMP-XXXX-XXX`
- Quy tắc 2 Đợt phân công: Đợt 1 (TS + Coordinator) sau khi `TransportPlan` `APPROVED`; Đợt 2 (Driver + Escort) sau khi `RoutePlan` `CONFIRMED` (`RP7`); khởi hành `PICKUP` sau khi `MAIN` `ComplianceDossier` `APPROVED`.
- Quy tắc 3rd Party Provider: `escort_id` + `driver_id` $\rightarrow$ `provider_id`, không quản lý chi tiết tài xế bên thứ 3.

### Dependencies

- Services: Employee Service, Transport Provider Service, Calendar/Schedule Conflict Checker

## Non-Functional

- Integrity: Kiểm tra ràng buộc duy nhất và xung đột lịch làm việc thời gian thực.
- Security: Phân quyền RBAC cho `LOGISTICS_MANAGER`.

## Out of Scope

- Quản lý ca làm việc chi tiết nội bộ của nhân viên bên thứ 3.
