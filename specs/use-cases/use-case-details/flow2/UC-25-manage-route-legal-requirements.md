---
id: UC-25
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-032
      why: "Kiểm tra hiệu lực và thẩm định chứng từ"
    - ref: BR-079
      why: "Endpoint phân cấp theo hồ sơ và giấy tờ"
    - ref: BR-080
      why: "Xóa mềm danh mục hoặc bộ mẫu đã dùng"
    - ref: ENT-ComplianceRequirement
      why: "Mã và phạm vi loại giấy tờ pháp lý"
    - ref: ENT-ComplianceDossier
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: ENT-DossierRequirement
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: ENT-ComplianceDocument
      why: "Metadata và trạng thái chứng từ đã nộp"
    - ref: API-F2-QUAN-LY-DOSSIERREQUIREMENT-TRONG-CDOS
      why: "D3–D6 thêm, sửa và miễn trừ giấy tờ"
---
# UC-25: Quản lý danh sách giấy tờ của chuyến đi (Manage Dossier Requirements)

## Metadata

- **Story**: Là Transport Specialist, tôi muốn thêm mới các mục giấy tờ phát sinh hoặc loại bỏ các mục giấy tờ tùy chọn không cần thiết trong `ComplianceDossier` của chuyến đi để đảm bảo phù hợp với thực tế vận chuyển.
- **Context**: Khi một `ComplianceDossier` được tạo (ở trạng thái `DRAFT`, `IN_PREPARATION` hoặc `READY_FOR_SUBMISSION`), có thể phát hiện thêm các yêu cầu đặc thù của tuyến đường (như bổ sung mẫu xác nhận kiểm dịch riêng khi xe đi qua trạm kiểm soát trung gian). Transport Specialist có quyền thêm `DossierRequirement` mới, chỉnh sửa thông số yêu cầu chưa có chứng từ (`D4`), miễn trừ yêu cầu không áp dụng (`Waive - D6`), hoặc loại bỏ các mục tùy chọn (`D5`). Thao tác quản lý này thực hiện trực tiếp trên `ComplianceDossier` của chuyến đi (không gắn vào bảng danh mục `Route`); hệ thống nghiêm cấm xóa các giấy tờ bắt buộc theo luật định hoặc giấy tờ mà Customer đã gửi tệp đính kèm lên.
- **Sprint**: 2
- **Priority**: Should
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Chuyến đi đã được khởi tạo `ComplianceDossier` (UC-24).
- `ComplianceDossier` đang ở trạng thái bản nháp (`DRAFT`), đang chuẩn bị (`IN_PREPARATION`), hoặc sẵn sàng nộp (`READY_FOR_SUBMISSION`).
- Transport Specialist đang xem trang quản lý `ComplianceDossier` của đơn vận chuyển.

### Trigger

- Transport Specialist bấm chọn "Thêm mục giấy tờ cho chuyến đi", "Chỉnh sửa mục giấy tờ", "Miễn trừ nộp (Waive)", hoặc "Xóa mục giấy tờ tùy chọn".

## Flow

### Main Flow: Thêm mới một mục giấy tờ vào ComplianceDossier

1. Transport Specialist xem trang Chi tiết `ComplianceDossier` của chuyến đi.
2. Transport Specialist chọn "Thêm mục giấy tờ mới".
3. Hệ thống hiển thị biểu mẫu thêm `DossierRequirement`:
   - Chọn loại giấy tờ từ Danh mục Yêu cầu Pháp lý (`ComplianceRequirement`).
   - Chọn đối tượng áp dụng (Cho toàn bộ chuyến xe hoặc cho một con ngựa cụ thể).
   - Đánh dấu mức độ bắt buộc (Bắt buộc nộp hay Tùy chọn).
   - Thiết lập ngày hạn nộp (nếu có).
   - Nhập nội dung hướng dẫn chi tiết cho Customer.
4. Transport Specialist hoàn tất thông tin và bấm chọn "Thêm vào hồ sơ".
5. Hệ thống kiểm tra điều kiện:
   - `ComplianceDossier` phải đang ở trạng thái bản nháp (`DRAFT`), đang chuẩn bị (`IN_PREPARATION`) hoặc sẵn sàng nộp (`READY_FOR_SUBMISSION`) (nếu hồ sơ đã nộp cơ quan chức năng hoặc đã phê duyệt/đóng sẽ bị chặn).
   - `DossierRequirement` thêm mới không bị trùng lặp với mục giấy tờ đã có sẵn cho cùng con ngựa hoặc cho toàn chuyến.
6. Hệ thống lưu `DossierRequirement` mới vào hồ sơ, cập nhật lại tiến độ hoàn thành và gửi thông báo (Email + Web Notification) cho Customer (nếu hồ sơ đã mở `IN_PREPARATION`/`READY_FOR_SUBMISSION`; khi còn `DRAFT` Customer chưa thấy hồ sơ).
7. Hệ thống hiển thị thông báo thành công: "Mục giấy tờ mới đã được thêm vào hồ sơ thành công."

### Alternative Flow

#### ALT-01: Loại bỏ một mục giấy tờ tùy chọn (D5)

1. Transport Specialist chọn một `DossierRequirement` tùy chọn (không bắt buộc) không thực sự cần thiết cho chuyến đi.
2. Transport Specialist chọn "Xóa mục giấy tờ".
3. Hệ thống kiểm tra điều kiện xóa:
   - `DossierRequirement` phải thuộc loại Tùy chọn.
   - `DossierRequirement` **chưa từng có tệp tin nào được nộp lên** bởi Customer.
4. Transport Specialist chọn "Xác nhận xóa".
5. Hệ thống ẩn (soft-delete) `DossierRequirement` khỏi hồ sơ và tính toán lại tỷ lệ hoàn thành hồ sơ.

#### ALT-02: Chỉnh sửa thông tin mục giấy tờ (D4)

1. Transport Specialist chọn một `DossierRequirement` hiện có chưa được Customer nộp `ComplianceDocument` và bấm "Chỉnh sửa".
2. Transport Specialist cập nhật mức độ bắt buộc (`isMandatory`), ngày hạn nộp (`dueDate`) hoặc hướng dẫn (`instruction`) và bấm "Lưu".
3. Hệ thống kiểm tra `DossierRequirement` chưa có chứng từ đính kèm (`DR_HAS_DOCUMENT` nếu đã nộp) và lưu thay đổi, tính toán lại tiến độ nếu có thay đổi cờ bắt buộc.

#### ALT-03: Miễn trừ yêu cầu giấy tờ không áp dụng (Waive - D6)

1. Với các yêu cầu có sẵn trên hồ sơ (bao gồm yêu cầu kế thừa từ `MAIN` sang `EXTRA` khi quay đầu hoặc yêu cầu được miễn theo quy định thú y), Transport Specialist chọn "Miễn trừ nộp (Waive)".
2. Transport Specialist nhập bắt buộc Lý do miễn trừ (`waivedReason`) và xác nhận.
3. Hệ thống chuyển trạng thái `DossierRequirement` sang Được miễn nộp (`WAIVED`), lưu `waivedReason` và tính mục này vào tỷ lệ hoàn thành hồ sơ.

### Exception Flow

#### EXC-01: Chặn xóa mục giấy tờ bắt buộc hoặc mục giấy tờ đã có tệp tin đính kèm

1. Transport Specialist cố gắng xóa một `DossierRequirement` bắt buộc theo luật định, hoặc một `DossierRequirement` mà Customer đã nộp tệp đính kèm lên.
2. Hệ thống từ chối thao tác và thông báo: "Không thể xóa mục giấy tờ bắt buộc hoặc mục giấy tờ đã có chứng từ tải lên. Bạn chỉ có thể loại bỏ các mục giấy tờ tùy chọn chưa có chứng từ đính kèm."

#### EXC-02: Hồ sơ đã nộp cho cơ quan chức năng hoặc đã hoàn tất

1. Transport Specialist cố gắng thêm/xóa `DossierRequirement` khi `ComplianceDossier` đã ở trạng thái đã nộp cơ quan chức năng hoặc đã phê duyệt.
2. Hệ thống chặn thao tác và thông báo: "Hồ sơ đã được gửi cơ quan chức năng hoặc đã hoàn tất nên không thể thay đổi danh sách giấy tờ."

## Acceptance Criteria

#### AC-001: Thêm thành công mục giấy tờ mới vào hồ sơ

- **Given**: `ComplianceDossier` đang ở trạng thái đang chuẩn bị.
- **When**: Transport Specialist chọn thêm một `ComplianceRequirement` bổ sung cho 1 con ngựa cụ thể.
- **Then**: Hệ thống thêm `DossierRequirement` vào hồ sơ và gửi thông báo nhắc nộp cho Customer.

#### AC-002: Bảo vệ các mục giấy tờ bắt buộc và đã nộp tệp tin

- **Given**: `DossierRequirement` thuộc loại bắt buộc, hoặc một mục tùy chọn đã được nộp bản scan.
- **When**: Transport Specialist bấm nút xóa.
- **Then**: Hệ thống chặn thao tác và thông báo lý do không được xóa.

#### AC-003: Phân quyền thao tác

- **Given**: Customer xem `ComplianceDossier` của chuyến đi.
- **When**: Customer thử thực hiện các thao tác thêm hoặc xóa `DossierRequirement`.
- **Then**: Hệ thống từ chối thao tác do người dùng không đủ quyền quản lý.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-032: Xử lý Giấy tờ Pháp lý

## Non-Functional

- Performance: Thao tác thêm/xóa `DossierRequirement` phản hồi dưới 1.5 giây.
- Audit Trail: Ghi nhật ký chi tiết người thực hiện thao tác thay đổi danh sách giấy tờ.

## Out of Scope

- Tự động thay đổi danh sách giấy tờ khi xe bị chệch lộ trình trên đường (được xử lý tại Flow 3).


