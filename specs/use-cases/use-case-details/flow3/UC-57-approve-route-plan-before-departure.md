---
id: UC-57
links:
  depends_on:
    - ref: API-F3-XAC-NHAN-PHAP-LY-CUA-TS
      why: "API RP7: thẩm định pháp lý thay cho phê duyệt"
    - ref: BR-003
      why: "Quyền duyệt Route Plan"
    - ref: BR-041
      why: "Trạng thái RoutePlan sau khi TS duyệt"
    - ref: BR-074
      why: "Cổng nộp hồ sơ trước khi thẩm định"
  related:
    - ref: UC-58
      why: "Phê duyệt chỉ còn khi đang di chuyển"
---
# UC-57: ~Phê duyệt lộ trình cho một yêu cầu vận chuyển trước khi khởi hành~ (DEPRECATED)

> [!WARNING]
> **USE CASE ĐÃ ĐƯỢC BÃI BỎ / GỘP (DEPRECATED):**
> Theo API Contract Flow 3 (`api-contract/flow3.md`) và thống nhất kỹ thuật toàn đội:
> - Thủ tục duyệt lộ trình trước khởi hành riêng lẻ của Logistics Manager đã bị **bãi bỏ**.
> - Tính khả thi và hiệu lực của tuyến đường được quản lý tập trung thông qua **Thẩm định pháp lý của Chuyên viên Pháp lý (TS)** trên hồ sơ tuân thủ `ComplianceDossier` (RP7: `POST /api/v1/route-plans/{routePlanId}/legal-review`
> - **Cổng Nộp Thẩm định Pháp lý (Submission Gate - BR-074):** Transport Specialist (TS) chỉ có thể thẩm định khi Điều phối viên (RC) đã chính thức bấm nộp duyệt (`submittedForReviewAt IS NOT NULL`). Nếu chưa nộp, hệ thống trả về lỗi `409 Conflict` (`ROUTE_PLAN_NOT_SUBMITTED`). Khi kế hoạch bị từ chối (`isFeasible = false`), trường `note` bắt buộc phải có nội dung giải trình. Kế hoạch `RETURN` không bắt buộc bước submit này do được LM trực tiếp kích hoạt.
> - **Sự kiện Realtime Hủy Kế hoạch:** Khi RoutePlan bị hủy qua `POST /route-plans/{id}/cancel`, hệ thống tự động phát sự kiện SignalR `RoutePlanCancelled` tới TS được phân công trên hub `/hubs/notifications` để tự động làm mới giao diện.).
> - Khi TS duyệt pháp lý ("xin được hết"), hệ thống tự động cập nhật `RoutePlan.status` từ `DRAFT` sang **`CONFIRMED`** (theo BR-041), hồ sơ chuyển sang `IN_PREPARATION` cho phép Khách hàng tải giấy tờ và mở quyền phân công Đợt 2 cho Driver/Escort (UC-46). *(Việc chuyển `Transport = READY` và bàn giao khởi hành `PICKUP` ở UC-72 tiếp tục kiểm tra điều kiện `MAIN` `ComplianceDossier = APPROVED`).*
> - Logistics Manager chỉ phê duyệt lộ trình trong trường hợp **thay đổi lộ trình khẩn cấp khi xe đang di chuyển trên đường** (tại **UC-58**).

## Metadata

- **Status**: DEPRECATED (Superseded by TS Legal Review RP7 and Flow 2)
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `LOGISTICS_MANAGER`.
- `RoutePlan` đang ở trạng thái `PENDING_MANAGER_APPROVAL` (đã qua bước thẩm định pháp lý của TS).
- Khách hàng đã duyệt báo giá (`TransportPlan` trạng thái `APPROVED`).

### Trigger

- Manager bấm chọn "Phê duyệt Lộ trình" (Approve Route Plan) từ trang quản lý kế hoạch chuyến đi.

## Flow

### Main Flow

1. Manager mở trang Chi tiết `RoutePlan` để phê duyệt lộ trình thuộc `TransportPlan` tương ứng.
2. Manager xem xét toàn bộ các yếu tố của lộ trình:
   - Sơ đồ các chặng di chuyển, trạm dừng nghỉ 45m và trạm nghỉ 24h.
   - Kết quả xác nhận tính khả thi pháp lý từ Transport Specialist (TS đã thông qua "xin được hết").
   - Các chặng sử dụng phương tiện nội bộ và các chặng gán Nhà cung cấp bên thứ 3 (`provider_id`).
   - Lộ trình dự phòng đính kèm (nếu có).
3. Manager nhấp chọn "Phê duyệt Lộ trình" (Approve Route Plan).
4. Hệ thống hiển thị hộp thoại xác nhận phê duyệt kèm ô nhập ghi chú chỉ đạo.
5. Manager nhấn "Confirm Approval".
6. Hệ thống thực hiện trong một giao dịch:
   - Cập nhật trạng thái `RoutePlan` thành `ACTIVE`.
   - Ghi nhận mốc thời gian `approved_at` và ID Manager phê duyệt `approved_by`.
   - Chốt danh mục hồ sơ pháp lý `ComplianceDossier`, mở tính năng Tải lên giấy tờ cho Khách hàng (`Customer`).
   - Tự động phát thông báo cho Khách hàng: "Lộ trình di chuyển đã được phê duyệt. Vui lòng tải lên các giấy tờ pháp lý theo yêu cầu."
   - Mở màn hình cho phép Manager tiến hành Phân công Nhân sự Giai đoạn 2 (gán Driver và Escort cho chuyến đi - UC-46).
7. Hệ thống hiển thị nhãn `ACTIVE` màu xanh lá trên sơ đồ lộ trình.

### Alternative Flow

#### ALT-01: Từ chối Lộ trình và yêu cầu Điều phối viên chỉnh sửa

1. Tại bước 3, Manager phát hiện lịch trình chưa tối ưu hoặc trạm nghỉ chưa hợp lý, chọn "Từ chối & Yêu cầu Sửa" (Reject & Request Revision).
2. Manager nhập lý do từ chối (bắt buộc tối thiểu 10 ký tự).
3. Hệ thống chuyển trạng thái `RoutePlan` về lại `DRAFT` và gửi thông báo về cho Route Coordinator để điều chỉnh (UC-49).

### Exception Flow

#### EXC-01: Lộ trình chưa được Transport Specialist thẩm định pháp lý

1. Coordinator cố gắng trình Manager phê duyệt khi TS chưa xác nhận khả thi pháp lý.
2. Hệ thống chặn phê duyệt và báo lỗi: "Route Plan must be verified for legal feasibility by Transport Specialist before Manager approval."

## Acceptance Criteria

### AC-001: Phê duyệt Lộ trình thành công và kích hoạt luồng tiếp theo

- **Given**: Route Plan đã được TS thẩm định pháp lý đạt ("xin được hết").
- **When**: Manager nhấn "Confirm Approval".
- **Then**: Route Plan chuyển sang `ACTIVE`, chốt bộ giấy tờ pháp lý mở cho Customer upload, và kích hoạt màn hình phân công Driver/Escort Đợt 2 cho Manager.

### AC-002: Từ chối Lộ trình yêu cầu chỉnh sửa

- **Given**: Route Plan trình duyệt bị sai trạm nghỉ.
- **When**: Manager chọn Từ chối, nhập lý do và bấm xác nhận.
- **Then**: Route Plan chuyển trạng thái về `DRAFT`, gửi thông báo cho Coordinator và chặn phân công tài xế.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-003: Phân quyền RBAC (Chỉ `LOGISTICS_MANAGER` có quyền duyệt Route Plan)
- Quy tắc Nghiệp vụ: Chốt Route Plan & Giấy tờ sau cọc và sau khi TS xác nhận xin được hết giấy tờ.
- Quy tắc Phân công 2 Đợt: Sau khi duyệt Lộ trình tiếp ok $\rightarrow$ Manager phân công Driver và Escort.

### Dependencies

- Services: Route Management Service, Legal Dossier Service, Notification Engine

## Non-Functional

- Data Integrity: Đảm bảo giao dịch chuyển trạng thái Route Plan và kích hoạt mở dossier diễn ra nguyên tử (Atomic Transaction).

## Out of Scope

- Phê duyệt thay đổi lộ trình phát sinh sự cố trong khi di chuyển (thuộc UC-58).
