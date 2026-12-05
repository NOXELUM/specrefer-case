---
id: UC-22
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-080
      why: "Xóa mềm danh mục hoặc bộ mẫu đã dùng"
    - ref: ENT-ComplianceRequirement
      why: "Mã và phạm vi loại giấy tờ pháp lý"
    - ref: ENT-DossierTemplateItem
      why: "Các mục giấy tờ gắn vào bộ mẫu"
    - ref: ENT-DossierRequirement
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: API-F2-DANH-MUC-COMPLIANCEREQUIREMENT
      why: "C1–C6 quản lý danh mục giấy tờ"
---
# UC-22: Quản lý danh mục loại giấy tờ pháp lý (Manage Regulatory Requirements Catalog)

## Metadata

- **Story**: Là Transport Specialist, tôi muốn thêm mới, cập nhật, tra cứu, tạm ngừng sử dụng hoặc xóa các loại giấy tờ pháp lý trong danh mục theo quy định kiểm dịch và hải quan (như EHC, TRACES-NT, Hộ chiếu ngựa, Sổ ATA Carnet) để hệ thống luôn sở hữu đầy đủ căn cứ pháp lý phục vụ các chuyến vận chuyển.
- **Context**: Danh mục Yêu cầu Pháp lý ( entity `ComplianceRequirement`) là kho dữ liệu quản lý các loại giấy tờ bắt buộc theo luật định (chưa gắn với chuyến đi hay con ngựa cụ thể). Danh mục này làm cơ sở cấu thành nên các Bộ mẫu hồ sơ (entity `DossierTemplate`). Việc sửa đổi các loại giấy tờ đã được sử dụng cần qua bước xác nhận cảnh báo ảnh hưởng. Việc xóa một loại giấy tờ được kiểm tra ràng buộc nghiêm ngặt và chỉ cho phép xóa ẩn khỏi hệ thống nếu chưa từng được liên kết.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Transport Specialist đã đăng nhập vào hệ thống quản trị trên ứng dụng Web.
- Transport Specialist truy cập vào màn hình "Quản lý Danh mục Yêu cầu Pháp lý".

### Trigger

- Transport Specialist thực hiện thao tác Thêm mới, Chỉnh sửa, Tạm ngừng sử dụng, Xóa hoặc Xem chi tiết một loại giấy tờ pháp lý trong danh mục `ComplianceRequirement`.

## Flow

### Main Flow: Thêm mới hoặc Cập nhật loại giấy tờ pháp lý

1. Transport Specialist mở màn hình Danh mục Yêu cầu Pháp lý và chọn "Thêm loại giấy tờ mới" (hoặc chọn một loại giấy tờ `ComplianceRequirement` hiện có và bấm "Chỉnh sửa").
2. Hệ thống hiển thị biểu mẫu khai báo thông tin giấy tờ bao gồm:
   - Mã loại giấy tờ (ví dụ: `CR-EHC-01`, `CR-PASSPORT-01`).
   - Tên loại giấy tờ (ví dụ: "Export Health Certificate (EHC)", "Hộ chiếu ngựa").
   - Quốc gia / Phạm vi áp dụng (ví dụ: Vương Quốc Anh, Pháp, Liên minh Châu Âu).
   - Trạm kiểm dịch / Cửa khẩu áp dụng (nếu có).
   - Nhóm yêu cầu (Kiểm dịch y tế, Hải quan, Vận tải, Sức khỏe ngựa, Định danh ngựa, Khác).
   - Yêu cầu ngày hết hạn và Số ngày hiệu lực tiêu chuẩn (ví dụ: 30 ngày).
   - Căn cứ pháp lý áp dụng.
3. Transport Specialist nhập đầy đủ thông tin và chọn trạng thái "Đang hoạt động".
4. Transport Specialist nhấn nút "Lưu thay đổi".
5. Hệ thống xác thực dữ liệu:
   - Kiểm tra mã loại giấy tờ không trùng lặp với bất kỳ bản ghi `ComplianceRequirement` nào trong hệ thống (kể cả bản ghi đã ngừng hoạt động hoặc đã xóa ẩn).
   - Kiểm tra các trường bắt buộc và số ngày hiệu lực phải hợp lệ.
6. **Trường hợp cập nhật giấy tờ đã được liên kết**: Nếu loại giấy tờ này đã được sử dụng trong các `DossierTemplate` hoặc `ComplianceDossier` thực tế, hệ thống sẽ hiển thị bảng cảnh báo số lượng bộ mẫu và hồ sơ bị ảnh hưởng. Transport Specialist phải tích chọn xác nhận chấp nhận trách nhiệm trước khi hệ thống ghi nhận cập nhật.
7. Hệ thống lưu thông tin, ghi nhận nhật ký hệ thống và hiển thị thông báo thành công: "Thông tin loại giấy tờ pháp lý đã được lưu thành công."

### Alternative Flow

#### ALT-01: Tạm ngừng sử dụng loại giấy tờ (Deactivate)

1. Transport Specialist chọn loại giấy tờ `ComplianceRequirement` không còn áp dụng do quy định pháp luật thay đổi.
2. Transport Specialist nhấn chọn "Tạm ngừng sử dụng".
3. Hệ thống hiển thị cảnh báo: "Tạm ngừng sử dụng loại giấy tờ này sẽ ẩn thông tin khỏi việc cài đặt các Bộ mẫu hồ sơ mới. Các bộ mẫu hiện tại và hồ sơ chuyến đi đang hoạt động sẽ không bị ảnh hưởng."
4. Transport Specialist chọn "Xác nhận tạm ngừng".
5. Hệ thống chuyển trạng thái giấy tờ sang "Ngừng hoạt động" và thông báo cập nhật thành công.

#### ALT-02: Xóa loại giấy tờ khỏi danh mục

1. Transport Specialist chọn loại giấy tờ `ComplianceRequirement` chưa từng sử dụng và nhấn nút "Xóa".
2. Hệ thống kiểm tra ràng buộc liên kết:
   - **Nếu loại giấy tờ đã từng được tham chiếu** trong ít nhất một `DossierTemplate` hoặc `ComplianceDossier`: Hệ thống từ chối xóa và yêu cầu chuyển sang Tạm ngừng sử dụng (chuyển sang EXC-03).
   - **Nếu chưa từng được tham chiếu**: Hệ thống hiển thị hộp thoại xác nhận xóa.
3. Transport Specialist chọn "Xác nhận xóa".
4. Hệ thống thực hiện xóa ẩn bản ghi khỏi danh sách hiển thị và thông báo xóa thành công.

### Exception Flow

#### EXC-01: Trùng lặp mã loại giấy tờ

1. Tại bước kiểm tra dữ liệu, hệ thống phát hiện mã loại giấy tờ đã tồn tại trong cơ sở dữ liệu.
2. Hệ thống chặn lưu và hiển thị thông báo: "Mã loại giấy tờ này đã tồn tại trên hệ thống. Vui lòng nhập mã khác hoặc chỉnh sửa bản ghi hiện có."

#### EXC-02: Thiếu quyền thao tác

1. Người dùng không có vai trò Transport Specialist thực hiện tạo/sửa/xóa.
2. Hệ thống từ chối truy cập và thông báo người dùng không có đủ thẩm quyền.

#### EXC-03: Chặn xóa loại giấy tờ đã được sử dụng

1. Tại bước kiểm tra xóa, hệ thống phát hiện loại giấy tờ đã liên kết với `DossierTemplate` hoặc `ComplianceDossier`.
2. Hệ thống chặn thao tác và thông báo: "Không thể xóa loại giấy tờ này do đã được liên kết với các Bộ mẫu hồ sơ hoặc Hồ sơ chuyến đi hiện có. Vui lòng chuyển sang trạng thái Tạm ngừng sử dụng."

## Acceptance Criteria

#### AC-001: Thêm mới loại giấy tờ pháp lý thành công

- **Given**: Transport Specialist đang ở biểu mẫu thêm mới giấy tờ.
- **When**: Nhập đầy đủ thông tin mã, tên, quốc gia áp dụng, thời hạn hiệu lực và chọn lưu.
- **Then**: Hệ thống lưu thành công `ComplianceRequirement` mới ở trạng thái Đang hoạt động.

#### AC-002: Kiểm tra trùng lặp mã loại giấy tờ toàn hệ thống

- **Given**: Hệ thống đã có `ComplianceRequirement` mang mã `CR-EHC-01`.
- **When**: Transport Specialist cố gắng nhập mã `CR-EHC-01` cho một giấy tờ mới.
- **Then**: Hệ thống ngăn chặn và hiển thị thông báo lỗi trùng lặp mã.

#### AC-003: Xóa loại giấy tờ chưa từng sử dụng

- **Given**: Loại giấy tờ `ComplianceRequirement` chưa từng gắn với `DossierTemplate` hay `ComplianceDossier` nào.
- **When**: Transport Specialist bấm xóa và xác nhận.
- **Then**: Hệ thống ẩn giấy tờ khỏi danh sách và báo xóa thành công.

#### AC-004: Chặn xóa và hỗ trợ xác nhận khi sửa giấy tờ đã liên kết

- **Given**: Loại giấy tờ `ComplianceRequirement` đã được liên kết trong `DossierTemplate` hoặc `ComplianceDossier`.
- **When**: Transport Specialist bấm xóa thì bị chặn và gợi ý tạm ngừng sử dụng; khi sửa thông tin thì phải xác nhận hiểu rõ mức độ ảnh hưởng trước khi lưu.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-032: Xử lý Giấy tờ Pháp lý

## Non-Functional

- Performance: Phản hồi thao tác danh mục dưới 1.5 giây.
- Integrity: Đảm bảo toàn vẹn dữ liệu, không làm mất dấu vết kiểm toán của các hồ sơ chuyến đi đã tạo.

## Out of Scope

- Tự động cập nhật văn bản pháp luật từ các cổng thông tin chính phủ bên ngoài.


