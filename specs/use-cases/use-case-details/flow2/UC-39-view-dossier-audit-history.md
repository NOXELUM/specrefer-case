---
id: UC-39
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: ENT-AuditDossier
      why: "Bản ghi kiểm toán hồ sơ pháp lý"
    - ref: ENT-ComplianceDossier
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: ENT-DocumentVersion
      why: "Tệp và số phiên bản chứng từ"
    - ref: ENT-DocumentReview
      why: "Kết quả thẩm định phiên bản chứng từ"
    - ref: ENT-DocumentRequest
      why: "Yêu cầu sửa hoặc nộp lại chứng từ"
    - ref: ENT-AuthoritySubmission
      why: "Lần nộp và kết quả cơ quan chức năng"
    - ref: API-F2-LICH-SU-KIEM-TOAN
      why: "K3 xem dòng thời gian kiểm toán"
---
# UC-39: Xem lịch sử kiểm toán hồ sơ (View ComplianceDossier Audit History)

## Metadata

- **Story**: Là Transport Specialist hoặc Logistics Manager, tôi muốn xem toàn bộ nhật ký lịch sử các thao tác và sự kiện của `ComplianceDossier` (bao gồm `DossierRequirement`, `ComplianceDocument`, `DocumentVersion`, `DocumentReview`, `DocumentRequest`, `AuthoritySubmission`, `QuarantineProof`, và `CustomsClearanceProof`) trên ứng dụng Web để phục vụ mục đích đối soát minh bạch và kiểm toán.
- **Context**: Mọi thao tác tác động lên `ComplianceDossier` — từ lúc khởi tạo, nộp `DocumentVersion`, thực hiện `DocumentReview`, tạo `DocumentRequest`, đến ghi nhận nộp cơ quan chức năng và kết quả BCP / Hải quan — đều được tự động ghi lại trong bảng nhật ký `AuditDossier` (bản ghi chỉ bổ sung thêm, không hỗ trợ sửa hoặc xóa). Chức năng này hiển thị dòng thời gian xử lý hồ sơ.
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
- `ComplianceDossier` của chuyến đi đã khởi tạo và có các hoạt động xử lý được lưu trữ.

### Trigger

- Người dùng nhấp chọn tab "Lịch sử kiểm toán" (Audit History) trên giao diện chi tiết `ComplianceDossier`.

## Flow

### Main Flow

1. Transport Specialist / Logistics Manager truy cập giao diện chi tiết `ComplianceDossier` của chuyến đi.
2. Người dùng nhấp chọn tab "Lịch sử kiểm toán" (Audit History).
3. Hệ thống truy vấn dữ liệu từ entity `AuditDossier` và hiển thị dòng thời gian kiểm toán theo thứ tự thời gian giảm dần (thao tác mới nhất hiển thị ở trên cùng).
4. Mỗi bản ghi sự kiện trong dòng thời gian hiển thị đầy đủ các thông tin:
   - Dấu mốc thời gian diễn ra sự kiện.
   - Loại hành động (như khởi tạo hồ sơ, thay đổi trạng thái hồ sơ, nộp phiên bản giấy tờ mới, phê duyệt/từ chối giấy tờ, tạo yêu cầu bổ sung, nộp hồ sơ lên cơ quan chức năng, chốt kết quả kiểm dịch / hải quan...).
   - Người thực hiện (Tên đầy đủ và Vai trò người dùng).
   - Đối tượng tác động (entity liên quan như `ComplianceDossier`, `DossierRequirement`, `ComplianceDocument`, `DocumentVersion`...).
   - Ghi chú chi tiết / Nội dung trao đổi đính kèm (nếu có).
5. Transport Specialist / Logistics Manager có thể tìm kiếm (theo tên người thực hiện hoặc nội dung ghi chú) hoặc lọc lịch sử theo Loại hành động và khoảng thời gian.

### Alternative Flow

#### ALT-01: Xem đối chiếu lịch sử các phiên bản giấy tờ (DocumentVersion History)

1. Tại chi tiết một giấy tờ pháp lý (`ComplianceDocument`), Transport Specialist hoặc Logistics Manager nhấp chọn "Xem lịch sử phiên bản" (sử dụng API `U2` của UC-28).
2. Hệ thống truy vấn chi tiết `ComplianceDocument` và hiển thị danh sách các phiên bản `DocumentVersion` (v1, v2...) kèm thông tin các tệp đính kèm và kết quả thẩm định `DocumentReview` của từng phiên bản, song song với các sự kiện được ghi nhận trong `AuditDossier`.

### Exception Flow

#### EXC-01: Nhật ký kiểm toán là bất biến

1. Người dùng cố gắng tìm nút chỉnh sửa hoặc xóa các bản ghi lịch sử kiểm toán.
2. Giao diện và API hệ thống hoàn toàn không cung cấp chức năng chỉnh sửa hay xóa. Tất cả bản ghi trong entity `AuditDossier` chỉ được ghi bổ sung thêm để đảm bảo tính toàn vẹn và bất biến của dữ liệu kiểm toán.

## Acceptance Criteria

#### AC-001: Hiển thị dòng thời gian kiểm toán đầy đủ và chính xác

- **Given**: `ComplianceDossier` đã trải qua nhiều bước xử lý nghiệp vụ.
- **When**: Transport Specialist hoặc Logistics Manager nhấp xem tab Audit History.
- **Then**: Hệ thống phản hồi dữ liệu trong vòng 1 giây, hiển thị chính xác toàn bộ danh sách các sự kiện dòng thời gian tương ứng từ entity `AuditDossier`.

#### AC-002: Bảo toàn tính bất biến của nhật ký kiểm toán

- **Given**: Entity `AuditDossier` trong hệ thống.
- **When**: Kiểm tra các giao diện và API truy cập.
- **Then**: Hệ thống tuyệt đối không cung cấp các thao tác cập nhật hay xóa bản ghi kiểm toán trong entity `AuditDossier`.

#### AC-003: Phân quyền truy cập lịch sử kiểm toán

- **Given**: Người dùng vai trò Customer truy cập tab Audit History của `ComplianceDossier`.
- **When**: Hệ thống kiểm tra quyền truy cập.
- **Then**: Hệ thống từ chối truy cập và phản hồi lỗi phân quyền (403 Forbidden).

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-025: Quy định Nhật ký Lịch sử Trạng thái & Tính Bất biến (Immutable Audit Log)
- BR-032: Xử lý Giấy tờ Pháp lý

## Non-Functional

- Performance: Tải lịch sử dòng thời gian kiểm toán trong vòng 1 giây.
- Security: Dữ liệu kiểm toán được bảo vệ tuyệt đối chống chỉnh sửa hoặc xóa.

## Out of Scope

- Ghi nhận nhật ký kiểm toán lên mạng lưới Blockchain.

