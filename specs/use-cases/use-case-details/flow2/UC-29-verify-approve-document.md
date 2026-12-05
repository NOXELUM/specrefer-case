---
id: UC-29
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-032
      why: "Kiểm tra hiệu lực và thẩm định chứng từ"
    - ref: BR-079
      why: "Endpoint phân cấp theo hồ sơ và giấy tờ"
    - ref: ENT-ComplianceDossier
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: ENT-DossierRequirement
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: ENT-ComplianceDocument
      why: "Metadata và trạng thái chứng từ đã nộp"
    - ref: ENT-DocumentVersion
      why: "Tệp và số phiên bản chứng từ"
    - ref: ENT-DocumentReview
      why: "Kết quả thẩm định phiên bản chứng từ"
    - ref: API-F2-THAM-DINH-GIAY-TO
      why: "V1/V4 thẩm định và chốt hồ sơ"
---
# UC-29: Thẩm định và phê duyệt chứng từ (Verify & Approve Document)

## Metadata

- **Story**: Là Transport Specialist, tôi muốn kiểm tra tính pháp lý của tệp `ComplianceDocument` do Customer nộp, thực hiện thẩm định và chuyển trạng thái `DossierRequirement` thành Đã duyệt, đồng thời chủ động chuyển `ComplianceDossier` sang trạng thái Sẵn sàng nộp khi toàn bộ giấy tờ bắt buộc đã đạt.
- **Context**: Transport Specialist mở tệp scan chứng từ do Customer nộp, đối chiếu thông tin số hiệu, ngày cấp, ngày hết hạn và hình ảnh con mộc/chữ ký. Khi chứng từ đạt yêu cầu, Transport Specialist ghi nhận kết quả Phê duyệt Đạt qua entity `DocumentReview`, `DossierRequirement` tương ứng sẽ chuyển sang trạng thái Đã duyệt. Khi 100% các `DossierRequirement` bắt buộc trong hồ sơ đã đạt hoặc được miễn nộp, Transport Specialist bấm chuyển `ComplianceDossier` sang trạng thái Sẵn sàng nộp để chuẩn bị nộp cho cơ quan chức năng. Chứng từ đã phê duyệt Đạt sẽ bị khóa vĩnh viễn để bảo toàn tính pháp lý.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

  - **Quy chuẩn Thẩm định Bất biến (Immutable Review Actions - BR-079)**:
    - Phê duyệt Đạt: `POST /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/versions/{versionId}/approve`.
    - Từ chối Yêu cầu nộp lại: `POST /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/versions/{versionId}/reject`.
    - Bản ghi `DocumentReview` và chứng từ đã duyệt Đạt có tính chất **bất biến (`Immutable / Read-only`)**, không có API thu hồi (`Revoke`).
    - Đánh dấu Sẵn sàng nộp: Khi các yêu cầu bắt buộc đã hoàn tất, TS bấm chuyển trạng thái dossier qua `POST /api/v1/compliance-dossiers/{dossierId}/ready-for-submission`.

### Preconditions

- Transport Specialist đã đăng nhập vào hệ thống quản trị.
- `DossierRequirement` đang có tệp chứng từ `ComplianceDocument` ở trạng thái đã nộp (chờ thẩm định).

### Trigger

- Transport Specialist chọn "Thẩm định chứng từ" khi xem chi tiết một `DossierRequirement`.

## Flow

### Main Flow: Thẩm định Đạt chứng từ và chuyển hồ sơ sang Sẵn sàng nộp

1. Transport Specialist xem màn hình Chi tiết `ComplianceDossier` của chuyến vận chuyển.
2. Transport Specialist mở mục `DossierRequirement` đang ở trạng thái đã nộp (chờ thẩm định).
3. Transport Specialist xem bản scan chứng từ `ComplianceDocument` trên màn hình xem trước, kiểm tra tính hợp lệ của con mộc, chữ ký của Bác sĩ thú y chính thức và đối chiếu thông tin số hiệu, ngày cấp, ngày hết hạn.
4. Transport Specialist chọn "Duyệt Đạt".
5. Hệ thống hiển thị biểu mẫu xác nhận thẩm định:
   - Ghi chú thẩm định (không bắt buộc).
6. Transport Specialist chọn "Xác nhận Phê duyệt".
7. Hệ thống tạo bản ghi `DocumentReview` với kết quả Phê duyệt Đạt, lưu thông tin người thẩm định và thời điểm duyệt.
8. Hệ thống chuyển trạng thái của `DossierRequirement` tương ứng sang Đã duyệt.
9. Transport Specialist kiểm tra danh sách giấy tờ trong hồ sơ. Nếu tất cả các `DossierRequirement` bắt buộc đã đạt hoặc được miễn nộp (tiến độ đạt 100%), Transport Specialist bấm nút "Chuyển sang Sẵn sàng nộp".
10. Hệ thống xác thực 100% mục giấy tờ bắt buộc đã đạt, cập nhật trạng thái `ComplianceDossier` thành Sẵn sàng nộp và hiển thị thông báo thành công: "Thẩm định chứng từ Đạt thành công. Hồ sơ đã được chuyển sang trạng thái Sẵn sàng nộp."

### Exception Flow

#### EXC-01: Ngày hết hạn chứng từ không còn hợp lệ

1. Transport Specialist phê duyệt một chứng từ có ngày hết hạn đã trôi qua hoặc không đáp ứng ngày khởi hành.
2. Hệ thống chặn lưu kết quả và báo lỗi: "Ngày hết hạn của chứng từ không hợp lệ. Vui lòng yêu cầu khách hàng cập nhật lại ngày hết hạn trước khi duyệt."

#### EXC-02: Chưa hoàn thành 100% mục giấy tờ bắt buộc khi chuyển Sẵn sàng nộp

1. Transport Specialist chọn "Chuyển sang Sẵn sàng nộp" khi vẫn còn ít nhất 1 `DossierRequirement` bắt buộc chưa đạt hoặc chưa được miễn nộp.
2. Hệ thống chặn chuyển trạng thái và thông báo: "Tất cả các mục giấy tờ bắt buộc phải đạt hoặc được miễn nộp trước khi chuyển hồ sơ sang trạng thái Sẵn sàng nộp."

#### EXC-03: Người dùng không đủ thẩm quyền

1. Customer hoặc Driver thực hiện thao tác duyệt chứng từ.
2. Hệ thống từ chối và thông báo người dùng không có thẩm quyền thẩm định.

## Acceptance Criteria

#### AC-001: Thẩm định chứng từ Đạt thành công

- **Given**: Transport Specialist đang xem `ComplianceDocument` hợp lệ của `DossierRequirement`.
- **When**: Transport Specialist chọn Duyệt Đạt và xác nhận.
- **Then**: Hệ thống lưu lịch sử `DocumentReview`, chuyển `DossierRequirement` sang Đã duyệt và khóa chứng từ không cho chỉnh sửa.

#### AC-002: Nhân viên chủ động chuyển hồ sơ sang Sẵn sàng nộp khi đủ 100%

- **Given**: `ComplianceDossier` có 5/5 `DossierRequirement` bắt buộc đã đạt.
- **When**: Transport Specialist bấm nút "Chuyển sang Sẵn sàng nộp".
- **Then**: Hệ thống xác thực đủ điều kiện và chuyển trạng thái `ComplianceDossier` sang Sẵn sàng nộp.

#### AC-003: Chặn chuyển Sẵn sàng nộp khi còn mục bắt buộc thiếu

- **Given**: `ComplianceDossier` vẫn còn 1 `DossierRequirement` bắt buộc chưa duyệt.
- **When**: Transport Specialist bấm "Chuyển sang Sẵn sàng nộp".
- **Then**: Hệ thống ngăn chặn và thông báo lý do chưa hoàn thành 100% giấy tờ bắt buộc.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-032: Xử lý Giấy tờ Pháp lý

## Non-Functional

- Performance: Thời gian xử lý thẩm định chứng từ dưới 1 giây.
- Integrity: Ghi nhận lịch sử thẩm định minh bạch, không cho phép thay đổi kết quả chứng từ đã duyệt Đạt.

## Out of Scope

- Tự động đóng dấu mộc điện tử của hệ thống lên tệp PDF.
- Tự động gửi hồ sơ lên cổng thông tin của cơ quan chức năng bên ngoài.


