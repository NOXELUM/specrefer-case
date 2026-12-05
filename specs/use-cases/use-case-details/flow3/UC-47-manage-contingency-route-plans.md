---
id: UC-47
links:
  depends_on:
    - ref: API-F3-ROUTE-PLAN
      why: "API RP1: tạo lộ trình BACKUP"
    - ref: BR-048
      why: "BACKUP dùng chung hồ sơ MAIN"
    - ref: BR-036
      why: "Điều chỉnh lộ trình và phê duyệt"
    - ref: BR-041
      why: "Trạng thái RoutePlan khi BACKUP được xác nhận"
    - ref: BR-074
      why: "BACKUP phải nộp duyệt trước khi TS thẩm định"
    - ref: API-F3-XAC-NHAN-PHAP-LY-CUA-TS
      why: "API RP7: xác nhận BACKUP cùng PRIMARY hoặc riêng"
  required_by:
    - ref: UC-59
      why: "Nguồn các lộ trình BACKUP đã lập sẵn"
  related:
    - ref: UC-43
      why: "Lộ trình dự phòng lập sau lộ trình chính"
---
# UC-47: Quản lý lộ trình dự phòng (Manage Contingency Route Plans)

## Metadata

- **Story**: Là Điều phối viên Đội xe & Lộ trình (Phạm Hoàng Nam), tôi muốn tạo, xem, cập nhật và quản lý các lộ trình dự phòng (`Contingency Route Plan`) cho tuyến đường chính để chủ động ứng phó khi gặp sự cố giao thông, dịch bệnh hoặc thời tiết xấu trên đường vận chuyển.
- **Context**: UC-47 thuộc Flow 3 (kết nối Flow 3). Lộ trình dự phòng là tùy chọn, được lập cho toàn tuyến hoặc cho các chặng có rủi ro cao (như khu vực đèo núi, đèo biển, hoặc cửa khẩu BCP thường xuyên ùn tắc). Trong quá trình vận chuyển thực tế, nếu tuyến đường chính gặp sự cố (Sub-incident I1-I2 trong quy trình nghiệp vụ), Logistics Manager có thể lập tức kích hoạt Lộ trình dự phòng này mà không cần tốn thời gian thiết lập lại từ đầu.
- **Sprint**: 3
- **Priority**: Should
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `FLEET_ROUTE_COORDINATOR` hoặc `LOGISTICS_MANAGER`.
- Đã có ít nhất một `RoutePlan` được cấu thành toàn bộ bởi các `RoutePlanRoute` có loại `PRIMARY` (tức là lộ trình chính) cho yêu cầu vận chuyển.

### Trigger

- Route Coordinator chọn chức năng "Quản lý Lộ trình Dự phòng" trên giao diện Quản lý Lộ trình.

## Flow

### Main Flow

1. Route Coordinator mở chi tiết `RoutePlan` chính của chuyến vận chuyển (`routeType = PRIMARY`).
2. Coordinator chọn "Tạo Lộ trình Dự phòng" (Create Backup Route).
3. Hệ thống mở giao diện xây dựng tuyến đường dự phòng dạng tuyến lai (hybrid route, R16):
   - Tuyến dự phòng phải có cùng điểm xuất phát (Origin) và điểm đích (Destination) với tuyến chính (nếu không khớp sẽ báo lỗi `422 BACKUP_NOT_ANCHORED`).
   - Điểm rẽ nhánh (`branchLocation` / `branchSequenceNo`): Vị trí chặng bắt đầu tách khỏi lộ trình chính (turnaround/branch point).
   - Tuyến đường thay thế đi qua cửa khẩu/trạm dừng nghỉ dự phòng.
   - Lý do lập dự phòng (dự phòng ùn tắc BCP, bão tuyết, sự cố...).
4. Coordinator thiết lập các `RoutePlanRoute` cho lộ trình dự phòng:
   - Các chặng trước điểm rẽ nhánh giữ nguyên thuộc tính của tuyến chính (`routeType = PRIMARY`).
   - Các chặng thay thế từ điểm rẽ nhánh được đánh dấu `routeType = BACKUP`.
5. Coordinator nhấn "Lưu Lộ trình Dự phòng".
6. Hệ thống kiểm tra tính hợp lệ (điểm neo đầu/cuối, tính liên tục của tọa độ) và lưu `RoutePlan` mới vào CSDL ở trạng thái `DRAFT` (gắn các segment `BACKUP`).
7. Theo quy tắc BR-048, lộ trình dự phòng `BACKUP` **dùng chung hồ sơ `MAIN`** của chuyến đi và **không làm thay đổi trạng thái `ComplianceDossier`**, không yêu cầu TS thẩm định lại hồ sơ; các `BACKUP` đang `DRAFT` sẽ tự động được chuyển `CONFIRMED` cùng lúc khi `RoutePlan` chính (`PRIMARY`) đạt `CONFIRMED` ở `RP7` (nếu `BACKUP` được lập sau khi `PRIMARY` đã `CONFIRMED`, TS xác nhận qua `RP7` cho riêng `BACKUP` mà không đụng `ComplianceDossier`).

### Alternative Flow

#### ALT-01: Cập nhật hoặc Xóa Lộ trình Dự phòng

1. Coordinator chọn một Lộ trình Dự phòng (`BACKUP`) đã tạo trong danh sách.
2. Coordinator thực hiện thay đổi các điểm mốc chặng đường hoặc nhấn "Xóa Lộ trình Dự phòng".
3. Hệ thống cập nhật hoặc đánh dấu xóa bản ghi dự phòng tương ứng.

### Exception Flow

#### EXC-01: Lộ trình dự phòng trùng hệt lộ trình chính hoặc không neo đúng điểm đầu/cuối
1. Coordinator thiết lập tuyến dự phòng với các chặng đường và điểm dừng hoàn toàn trùng khớp với tuyến chính, hoặc có điểm xuất phát/đích không khớp tuyến chính.
2. Hệ thống cảnh báo: "Lộ trình dự phòng phải neo đúng điểm xuất phát/đích của tuyến chính (BACKUP_NOT_ANCHORED) và phải có ít nhất một chặng thay thế khác biệt."

## Acceptance Criteria

### AC-001: Tạo Lộ trình Dự phòng (BACKUP) thành công
- **Given**: Tuyến chính xuất phát từ Paris đến London qua cửa khẩu Calais (Pháp).
- **When**: Coordinator tạo lộ trình dự phòng chọn cửa khẩu Dunkirk làm tuyến thay thế từ điểm rẽ nhánh (branch location) và nhấn Lưu.
- **Then**: Hệ thống lưu thành công `RoutePlan` dự phòng có cùng điểm xuất phát (Paris) và điểm đích (London), các chặng thay thế có `routeType = BACKUP`. Hệ thống gửi thông báo cho TS rà soát hồ sơ pháp lý dự phòng.

### AC-002: Lộ trình dự phòng dùng chung hồ sơ chính (MAIN) và đồng bộ trạng thái
- **Given**: Lộ trình dự phòng `BACKUP` được tạo thành công ở trạng thái `DRAFT`.
- **When**: TS xác nhận tính khả thi pháp lý cho `RoutePlan` chính (`PRIMARY`) qua `RP7` (hoặc gọi `RP7` cho `BACKUP` nếu lập sau).
- **Then**: Các `BACKUP` chuyển sang `CONFIRMED` cùng `PRIMARY`, dùng chung `ComplianceDossier` `MAIN` và không tạo hồ sơ `EXTRA` hay đưa `ComplianceDossier` quay lại `DRAFT`.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- Quy trình nghiệp vụ: S6a (lập RoutePlan chính + dự phòng), S7 (lập Dossier phần chung + riêng chính + riêng dự phòng)
- BR-036: Điều chỉnh lộ trình và phê duyệt

### Dependencies

- Services: Route Service, Legal Dossier Service

## Non-Functional

- Reusability: Các tuyến đường dự phòng được lưu vào Master Route để tái sử dụng cho các chuyến đi sau.

## Out of Scope

- Kích hoạt tự động lộ trình dự phòng khi đang di chuyển (do Manager thực hiện ở Flow 3 khi có sự cố).
