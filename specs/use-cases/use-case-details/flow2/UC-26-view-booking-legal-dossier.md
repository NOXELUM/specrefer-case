---
id: UC-26
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-024
      why: "Customer chỉ xem hồ sơ Booking của mình"
    - ref: BR-032
      why: "Kiểm tra hiệu lực và thẩm định chứng từ"
    - ref: BR-048
      why: "Vòng đời MAIN và EXTRA của hồ sơ pháp lý"
    - ref: BR-079
      why: "Endpoint phân cấp theo hồ sơ và giấy tờ"
    - ref: ENT-Booking
      why: "Chủ sở hữu và tuyến của yêu cầu vận chuyển"
    - ref: ENT-ComplianceDossier
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: ENT-DossierRequirement
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: ENT-ComplianceDocument
      why: "Metadata và trạng thái chứng từ đã nộp"
    - ref: API-F2-XEM-COMPLIANCEDOSSIER
      why: "D7/D8 xem hồ sơ và danh mục yêu cầu"
---
# UC-26: Xem bộ hồ sơ pháp lý của chuyến vận chuyển (View Legal Dossier)

## Metadata

- **Story**: Là Customer, Transport Specialist, hoặc Logistics Manager, tôi muốn xem tổng quan tiến độ `ComplianceDossier` và danh sách chi tiết các `DossierRequirement` để theo dõi tình trạng chuẩn bị pháp lý cho chuyến vận chuyển.
- **Context**: `ComplianceDossier` của chuyến đi tập hợp toàn bộ các `DossierRequirement` quy định áp dụng chung cho chuyến xe và các mục giấy tờ riêng của từng con ngựa. Customer chỉ xem được hồ sơ thuộc về đơn vận chuyển do mình sở hữu. Transport Specialist và Logistics Manager xem được hồ sơ của toàn bộ các chuyến đi. Tiến độ phần trăm hoàn thành chỉ tính trên các `DossierRequirement` bắt buộc. Trạng thái kiểm dịch `QuarantineProof` và thông quan hải quan `CustomsClearanceProof` cửa khẩu được hiển thị tham chiếu riêng, không làm thay đổi trạng thái tổng thể của `ComplianceDossier` chuẩn bị trước chuyến đi.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng (Customer, Transport Specialist, Logistics Manager) đã đăng nhập vào hệ thống.
- Chuyến đi đã được khởi tạo `ComplianceDossier` (UC-24).

### Trigger

- Người dùng bấm chọn "Xem Hồ sơ Pháp lý" từ đơn vận chuyển.

## Flow

### Main Flow

1. Người dùng truy cập màn hình Chi tiết Đơn vận chuyển và chọn tab "Hồ sơ Pháp lý".
2. Hệ thống kiểm tra quyền truy cập (Customer chỉ xem hồ sơ do mình sở hữu, Transport Specialist và Logistics Manager xem được toàn bộ).
3. Nếu chuyến vận chuyển có cả 2 bộ hồ sơ do phát sinh lộ trình quay đầu khẩn cấp (`RETURN`, BR-048), hệ thống hiển thị thanh chọn loại hồ sơ: **Hồ sơ chính (`MAIN`)** và **Hồ sơ bổ sung (`EXTRA`)**. Mặc định hiển thị hồ sơ `MAIN`. *(Lưu ý: Lộ trình dự phòng `BACKUP` dùng chung hồ sơ `MAIN`, không sinh hồ sơ `EXTRA`; hồ sơ ở trạng thái `DRAFT` bị ẩn với Customer).*
4. Hệ thống hiển thị trang Tổng quan `ComplianceDossier` tương ứng bao gồm:
   - Thông tin loại hồ sơ (`dossier_type`: `MAIN` hoặc `EXTRA`).
   - Trạng thái tổng thể hồ sơ (Bản nháp `DRAFT` — chỉ TS/LM thấy, Đang chuẩn bị `IN_PREPARATION`, Sẵn sàng nộp `READY_FOR_SUBMISSION`, Đã nộp `SUBMITTED`, Chờ các cơ quan còn lại `PENDING`, Đã phê duyệt `APPROVED`, Đã đóng `CLOSED` khi bị cơ quan bắt buộc từ chối hẳn hoặc hủy đơn). Khi hồ sơ ở trạng thái `APPROVED`, giao diện hiển thị huy hiệu "Đã phê duyệt - Đã khóa chỉnh sửa" (BR-048).
   - Thanh tiến độ hoàn thành (tính theo tỷ lệ số mục `DossierRequirement` bắt buộc Đã duyệt hoặc Được miễn nộp chia cho Tổng số mục giấy tờ bắt buộc; các mục tùy chọn không tính vào tiến độ này).
   - Trạng thái tham chiếu kết quả kiểm dịch `QuarantineProof` và thông quan Hải quan `CustomsClearanceProof` gần nhất (nếu xe đã di chuyển đến cửa khẩu).
   - Danh sách các `DossierRequirement` áp dụng chung cho toàn bộ chuyến xe (như Giấy phép vận tải, Sổ ATA Carnet).
   - Danh sách các `DossierRequirement` áp dụng riêng cho từng con ngựa (như Hộ chiếu ngựa, Giấy chứng nhận sức khỏe).
   - Trạng thái từng mục giấy tờ: Chưa nộp, Đã nộp (chờ duyệt), Đã duyệt, Bị từ chối, Yêu cầu nộp lại, Được miễn nộp.
5. Người dùng có thể bấm vào từng mục giấy tờ để xem tệp bản scan `ComplianceDocument` đã nộp, xem ghi chú hướng dẫn hoặc xem lịch sử phản hồi của Transport Specialist.

### Alternative Flow

#### ALT-01: Lọc danh sách mục giấy tờ theo con ngựa hoặc trạng thái

1. Tại màn hình xem hồ sơ, người dùng chọn bộ lọc theo con ngựa cụ thể hoặc theo trạng thái (như xem riêng các giấy tờ Bị từ chối hoặc Chưa nộp).
2. Hệ thống làm mới danh sách hiển thị đúng theo điều kiện lọc.

### Exception Flow

#### EXC-01: Chặn truy cập hồ sơ của khách hàng khác

1. Customer A cố gắng truy cập đường dẫn xem `ComplianceDossier` của Customer B.
2. Hệ thống kiểm tra quyền sở hữu, từ chối truy cập và thông báo khách hàng không có quyền xem hồ sơ này.

#### EXC-02: Hồ sơ Pháp lý chưa được khởi tạo hoặc chưa mở cho Khách hàng

1. Người dùng xem tab hồ sơ của một đơn vận chuyển khi hồ sơ chưa được khởi tạo (chưa thanh toán cọc / chưa phân công TS ở UC-46 / TS chưa chạy UC-24) hoặc hồ sơ đang ở trạng thái `DRAFT` chưa qua thẩm định pháp lý lộ trình (RP7).
2. Hệ thống hiển thị thông báo: "Hồ sơ Pháp lý chưa được khởi tạo hoặc đang được chuyên viên hoàn thiện cùng lộ trình. Vui lòng chờ thông báo khi lộ trình được xác nhận."

## Acceptance Criteria

#### AC-001: Tính toán tiến độ hồ sơ chính xác

- **Given**: `ComplianceDossier` có 8 `DossierRequirement` bắt buộc và 2 mục tùy chọn.
- **When**: 5 mục bắt buộc Đã duyệt, 1 mục bắt buộc Được miễn nộp.
- **Then**: Thanh tiến độ hiển thị 75% (6/8 mục bắt buộc đạt) và không tính 2 mục tùy chọn vào phần trăm này.

#### AC-002: Cách ly dữ liệu giữa các khách hàng

- **Given**: Customer A đang đăng nhập.
- **When**: Truy cập hồ sơ thuộc chuyến đi của Customer B.
- **Then**: Hệ thống từ chối cho xem và thông báo không đủ thẩm quyền.

#### AC-003: Phân quyền hiển thị các nút thao tác

- **Given**: Customer xem trang `ComplianceDossier`.
- **When**: Kiểm tra giao diện từng `DossierRequirement`.
- **Then**: Customer nhìn thấy nút "Tải lên giấy tờ", không nhìn thấy các nút thẩm định hoặc nút phê duyệt của Transport Specialist.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-024: Quy định cách ly dữ liệu giữa các khách hàng
- BR-032: Xử lý Giấy tờ Pháp lý

## Non-Functional

- Performance: Thời gian tải trang hồ sơ pháp lý dưới 1.5 giây.
- Security: Phân quyền bảo mật nghiêm ngặt từ phía máy chủ.

## Out of Scope

- Tải về toàn bộ tệp tin chứng từ thành một file nén ZIP duy nhất.


