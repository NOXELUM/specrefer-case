---
id: UC-28
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-032
      why: "Kiểm tra hiệu lực và thẩm định chứng từ"
    - ref: BR-039
      why: "Nhiều tệp chung một phiên bản chứng từ"
    - ref: BR-040
      why: "Quyết định ghi đè hoặc tăng phiên bản chứng từ"
    - ref: BR-079
      why: "Endpoint phân cấp theo hồ sơ và giấy tờ"
    - ref: ENT-ComplianceDocument
      why: "Metadata và trạng thái chứng từ đã nộp"
    - ref: ENT-DocumentVersion
      why: "Tệp và số phiên bản chứng từ"
    - ref: ENT-DocumentAttachment
      why: "Nhiều tệp thuộc một phiên bản chứng từ"
    - ref: ENT-DocumentReview
      why: "Kết quả thẩm định phiên bản chứng từ"
    - ref: ENT-DocumentRequest
      why: "Yêu cầu sửa hoặc nộp lại chứng từ"
    - ref: ENT-DossierRequirement
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: API-F2-NOP-CAP-NHAT-COMPLIANCEDOCUMENT
      why: "U3/U4 thay thế tệp và sửa metadata"
---
# UC-28: Cập nhật và thay thế chứng từ đã nộp (Update & Replace Uploaded Documents)

## Metadata

- **Story**: Là Customer, tôi muốn thay thế tệp chứng từ hoặc sửa lại các thông tin của chứng từ đã nộp (khi tệp mờ, thông tin sai, hoặc nhận được yêu cầu nộp lại từ nhân viên thẩm định) để hoàn thiện hồ sơ.
- **Context**: Khi Customer cần sửa đổi một `ComplianceDocument` đã nộp, hệ thống sẽ tự động xử lý linh hoạt: Nếu chứng từ vừa nộp chưa được Transport Specialist thẩm định, hệ thống cho phép chỉnh sửa/ghi đè trực tiếp trên `DocumentVersion` hiện tại mà không tạo phiên bản mới. Nếu chứng từ đã qua thẩm định và bị từ chối, hệ thống sẽ tự động tạo một phiên bản `DocumentVersion` mới (Phiên bản 2, Phiên bản 3...) đồng thời lưu trữ lại toàn bộ các phiên bản cũ và lịch sử thẩm định để đảm bảo tính minh bạch. Chứng từ đã được duyệt Đạt sẽ bị khóa, không được tự ý chỉnh sửa.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Customer đã nộp chứng từ trước đó và đang sở hữu đơn vận chuyển.
- `ComplianceDossier` đang ở trạng thái đang chuẩn bị.
- Chứng từ chưa được thẩm định Đạt.

### Trigger

- Customer chọn "Cập nhật chứng từ" hoặc "Nộp phiên bản mới".

## Flow

### Main Flow: Nộp tệp chứng từ mới

1. Customer xem mục chứng từ cần cập nhật (ví dụ: chứng từ đang ở trạng thái Bị từ chối do nhân viên thẩm định báo tệp bị mờ).
2. Customer chọn "Cập nhật chứng từ".
3. Hệ thống hiển thị biểu mẫu nộp chứng từ bao gồm:
   - Nút chọn tệp chứng từ mới từ thiết bị.
   - Các trường thông tin (Số hiệu, Ngày cấp, Ngày hết hạn).
   - Ô nhập ghi chú gửi cho nhân viên thẩm định (ví dụ: "Đã tải lại bản scan rõ nét hơn").
4. Customer chọn tệp mới, điều chỉnh thông tin và chọn "Lưu thay đổi".
5. Hệ thống xác thực dữ liệu tệp tin và ngày hết hạn.
6. Hệ thống tự động xác định cơ chế xử lý:
   - **Nếu phiên bản trước chưa từng được thẩm định**: Hệ thống ghi đè tệp tin và thông tin mới vào chính `DocumentVersion` hiện tại mà không tăng số phiên bản.
   - **Nếu phiên bản trước đã qua thẩm định và bị từ chối**: Hệ thống tạo một `DocumentVersion` mới với số hiệu tăng dần (ví dụ: Phiên bản 2), đồng thời lưu giữ bản scan cũ trong lịch sử.
7. Hệ thống chuyển trạng thái mục giấy tờ `DossierRequirement` về trạng thái đã nộp (`PROVIDED` - chờ thẩm định), tự động hoàn tất `DocumentRequest` đang `OPEN` (`FULFILLED`) nếu có, và gửi thông báo (Email + Web Notification) cho Transport Specialist.
8. Hệ thống hiển thị thông báo thành công: "Chứng từ đã được cập nhật thành công. Đang chờ nhân viên chuyên trách thẩm định."

### Alternative Flow

#### ALT-01: Chỉ đính chính thông tin mà không thay đổi tệp tin

1. Tệp scan đã nộp ở `DocumentVersion` hiện tại vẫn rõ ràng, Customer chỉ muốn sửa lại số hiệu hoặc ngày cấp bị nhập sai.
2. Customer chọn "Chỉ sửa thông tin", nhập các trường thông tin cần sửa và bấm "Lưu".
3. Hệ thống kiểm tra phiên bản hiện tại chưa được thẩm định, thực hiện cập nhật thông tin chứng từ mà không tạo ra `DocumentVersion` tệp mới.

### Exception Flow

#### EXC-01: Chứng từ đã được phê duyệt Đạt

1. Customer cố gắng chỉnh sửa một `ComplianceDocument` đã được Transport Specialist thẩm định Đạt.
2. Hệ thống khóa chức năng chỉnh sửa và thông báo: "Chứng từ này đã được thẩm định Đạt và đã được khóa. Khách hàng không thể tự chỉnh sửa."

#### EXC-02: Hồ sơ đã nộp cho cơ quan chức năng

1. Customer cố gắng cập nhật tệp mới khi `ComplianceDossier` đã ở trạng thái đã nộp cho cơ quan chức năng.
2. Hệ thống chặn thao tác và thông báo: "Không thể thay đổi chứng từ khi hồ sơ đang trong quá trình xét duyệt của cơ quan chức năng."

#### EXC-03: Ngày hết hạn cập nhật không hợp lệ

1. Customer sửa Ngày hết hạn thành một ngày sớm hơn ngày khởi hành dự kiến.
2. Hệ thống chặn lưu và yêu cầu nhập ngày hết hạn hợp lệ.

## Acceptance Criteria

#### AC-001: Nộp tệp mới tự động tạo Phiên bản 2 sau khi bị từ chối

- **Given**: Chứng từ ở `DocumentVersion` v1 đã qua thẩm định và bị từ chối.
- **When**: Customer tải tệp scan mới hợp lệ và chọn Lưu.
- **Then**: Hệ thống tạo `DocumentVersion` v2, giữ lại Phiên bản 1 trong lịch sử, đổi trạng thái mục giấy tờ thành đã nộp (chờ thẩm định).

#### AC-002: Tự động ghi đè khi chưa từng được thẩm định

- **Given**: Chứng từ mới nộp `DocumentVersion` v1, đang chờ kiểm tra và chưa từng được nhân viên thẩm định.
- **When**: Customer chọn tải tệp mới để thay thế tệp vừa nộp.
- **Then**: Hệ thống ghi đè lên `DocumentVersion` v1 mà không sinh ra Phiên bản 2.

#### AC-003: Chặn chỉnh sửa chứng từ đã Đạt

- **Given**: Mục giấy tờ có `ComplianceDocument` đã được thẩm định Đạt.
- **When**: Customer mở giao diện quản lý chứng từ.
- **Then**: Hệ thống khóa nút chỉnh sửa/tải lại tệp.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-025: Quy định nhật ký lịch sử phiên bản
- BR-032: Xử lý Giấy tờ Pháp lý
- BR-040: Quy định tăng số hiệu phiên bản chứng từ

## Non-Functional

- Performance: Thao tác cập nhật chứng từ hoàn tất dưới 2 giây.
- Data Integrity: Lưu giữ minh bạch toàn bộ các phiên bản chứng từ cũ đã qua thẩm định.

## Out of Scope

- So sánh sự khác biệt chi tiết trên hình ảnh giữa 2 tệp chứng từ cũ và mới.


