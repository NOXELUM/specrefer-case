---
id: UC-38
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-032
      why: "Kiểm tra hiệu lực và thẩm định chứng từ"
    - ref: ENT-ComplianceDossier
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: ENT-DossierRequirement
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: ENT-Transport
      why: "Trạng thái và phân công chuyến vận chuyển"
    - ref: API-F2-DASHBOARD-THEO-DOI-TIEN-DO
      why: "K1/K2 tổng hợp tiến độ hồ sơ"
---
# UC-38: Theo dõi tiến độ hoàn thiện ComplianceDossier (Track ComplianceDossier Progress Dashboard)

## Metadata

- **Story**: Là Transport Specialist hoặc Logistics Manager, tôi muốn xem giao diện tổng quan (Dashboard) theo dõi tiến độ hoàn thiện của nhiều `ComplianceDossier` cùng lúc trên ứng dụng Web để phát hiện sớm các chuyến đi đang thiếu giấy tờ, có yêu cầu sửa đổi bị từ chối hoặc có rủi ro cao trước ngày khởi hành.
- **Context**: Màn hình quản lý tiến độ tập trung giúp Transport Specialist và Logistics Manager giám sát danh mục gồm nhiều `ComplianceDossier` của các chuyến đi diễn ra song song. Dashboard hỗ trợ lọc theo tiến độ các `DossierRequirement`, theo dõi các `ComplianceDossier` có rủi ro cao (khởi hành trong vòng 7 ngày nhưng chưa hoàn thành 100% mục bắt buộc) và xuất báo cáo.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Transport Specialist hoặc Logistics Manager đã đăng nhập thành công vào hệ thống.
- Các `ComplianceDossier` của các chuyến đi đã được khởi tạo trong hệ thống.

### Trigger

- Người dùng nhấp chọn menu "Theo dõi tiến độ hồ sơ" (ComplianceDossier Tracking Dashboard) trên ứng dụng Web.

## Flow

### Main Flow

1. Transport Specialist / Logistics Manager truy cập màn hình Dashboard quản lý `ComplianceDossier`.
2. Hệ thống tổng hợp dữ liệu từ tất cả `ComplianceDossier` đang hoạt động và hiển thị các thẻ chỉ số KPI chính:
   - Tổng số `ComplianceDossier` đang hoạt động.
   - Số `ComplianceDossier` đã hoàn tất 100% mục bắt buộc (ở trạng thái Sẵn sàng nộp hoặc Đã được phê duyệt).
   - Số `ComplianceDossier` đang cần xử lý (đang chuẩn bị hoặc có giấy tờ bị từ chối).
   - Số `ComplianceDossier` đã nộp cơ quan chức năng (ở trạng thái Đã nộp hoặc Chờ xử lý).
   - Số `ComplianceDossier` rủi ro cao: Có ngày khởi hành dự kiến trong vòng 7 ngày tới nhưng tiến độ hoàn thành các `DossierRequirement` bắt buộc chưa đạt 100%.
3. Hệ thống hiển thị bảng danh sách các `ComplianceDossier` gồm các thông tin: Mã Transport / TransportPlan, Mã `ComplianceDossier`, Tên `Customer`, Quốc gia đi/đến, Ngày khởi hành dự kiến, Tiến độ hoàn thành (%) tính trên các `DossierRequirement` bắt buộc, Trạng thái `ComplianceDossier`, và Cảnh báo rủi ro (nếu thuộc nhóm rủi ro cao).
4. Transport Specialist / Logistics Manager có thể tìm kiếm (theo mã TransportPlan, mã `ComplianceDossier`, tên `Customer`) và áp dụng các bộ lọc:
   - Lọc theo Trạng thái `ComplianceDossier` (Nháp `DRAFT`, Đang chuẩn bị `IN_PREPARATION`, Sẵn sàng nộp `READY_FOR_SUBMISSION`, Đã nộp `SUBMITTED`, Chờ các cơ quan còn lại `PENDING`, Đã phê duyệt `APPROVED`, Đã đóng `CLOSED` — bao gồm trường hợp cơ quan từ chối hẳn).
   - Lọc theo Mức độ rủi ro (Rủi ro cao khẩn cấp hoặc Bình thường).
   - Lọc theo Loại tuyến đường (Quốc nội hoặc Xuyên biên giới).
5. Người dùng có thể nhấp chọn một `ComplianceDossier` trong danh sách để xem chi tiết danh sách các `DossierRequirement` và xử lý nghiệp vụ.

### Alternative Flow

#### ALT-01: Xuất báo cáo tiến độ ComplianceDossier (Export Report)

1. Transport Specialist / Logistics Manager nhấp chọn chức năng "Xuất báo cáo" (Export Progress Report).
2. Người dùng chọn định dạng xuất tệp (Excel `.xlsx` hoặc `.pdf`).
3. Hệ thống kết xuất tệp báo cáo tổng hợp danh sách các `ComplianceDossier` theo đúng các điều kiện lọc đang áp dụng và tải tệp về máy tính.

### Exception Flow

#### EXC-01: Không có ComplianceDossier nào phù hợp bộ lọc

1. Người dùng áp dụng điều kiện lọc quá hẹp hoặc không có hồ sơ nào thỏa mãn.
2. Hệ thống trả về danh sách rỗng và hiển thị thông báo: "Không tìm thấy ComplianceDossier nào phù hợp với điều kiện lọc", kèm nút "Đặt lại bộ lọc" (Reset Filters).

## Acceptance Criteria

#### AC-001: Hiển thị đầy đủ chỉ số KPI và danh sách ComplianceDossier

- **Given**: Transport Specialist / Logistics Manager truy cập màn hình Dashboard.
- **When**: Trang hoàn tất việc tải dữ liệu.
- **Then**: Hệ thống hiển thị đầy đủ 5 thẻ KPI và bảng danh sách `ComplianceDossier` kèm phần trăm tiến độ hoàn thành tính theo các `DossierRequirement` bắt buộc.

#### AC-002: Nhận diện chính xác ComplianceDossier rủi ro cao

- **Given**: Có chuyến đi khởi hành trong vòng 7 ngày tới nhưng tiến độ `DossierRequirement` bắt buộc chưa đạt 100%.
- **When**: Người dùng chọn lọc theo mức độ "Rủi ro cao".
- **Then**: Hệ thống liệt kê chính xác các `ComplianceDossier` này và hiển thị nhãn cảnh báo đỏ rõ ràng.

#### AC-003: Phân quyền truy cập Dashboard

- **Given**: Người dùng vai trò Customer hoặc Driver truy cập chức năng Dashboard quản lý hồ sơ chung.
- **When**: Gửi yêu cầu lấy dữ liệu Dashboard.
- **Then**: Hệ thống từ chối truy cập và phản hồi lỗi 403 Forbidden.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-032: Xử lý Giấy tờ Pháp lý

## Non-Functional

- Performance: Thời gian tải và truy vấn dữ liệu Dashboard trong vòng 2 giây.
- Usability: Giao diện hiển thị rõ ràng các mức mã màu tiến độ (Đỏ - Vàng - Xanh).

## Out of Scope

- Dự đoán thời gian thẩm định của cơ quan nhà nước bằng thuật toán AI.

