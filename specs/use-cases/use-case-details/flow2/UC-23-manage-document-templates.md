---
id: UC-23
links:
  required_by:
    - ref: UC-24
      why: "Áp dụng bộ mẫu đã tạo và kích hoạt"
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-080
      why: "Xóa mềm danh mục hoặc bộ mẫu đã dùng"
    - ref: ENT-DossierTemplate
      why: "Trạng thái và tiêu chí bộ mẫu hồ sơ"
    - ref: ENT-DossierTemplateItem
      why: "Các mục giấy tờ gắn vào bộ mẫu"
    - ref: ENT-ComplianceRequirement
      why: "Mã và phạm vi loại giấy tờ pháp lý"
    - ref: API-F2-DOSSIERTEMPLATE
      why: "T1–T6 quản lý bộ mẫu hồ sơ"
---
# UC-23: Quản lý bộ hồ sơ mẫu (Manage Dossier Templates)

## Metadata

- **Story**: Là Transport Specialist, tôi muốn tạo mới, xem, cập nhật, chuyển đổi trạng thái (Bản nháp / Đang hoạt động / Ngừng hoạt động) và xóa các `DossierTemplate` để chuẩn hóa kho mẫu giấy tờ gợi ý cho từng tuyến đường vận chuyển.
- **Context**: Bộ mẫu hồ sơ (entity `DossierTemplate`) đính kèm danh sách các mục giấy tờ quy định (entity `DossierTemplateItem`, lấy từ `ComplianceRequirement` ở UC-22). Mỗi mục trong bộ mẫu chứa thứ tự hiển thị, cờ bắt buộc, cờ quy định áp dụng riêng theo từng con ngựa hay chung cả chuyến, và hướng dẫn chuẩn bị. Nếu một `DossierTemplate` đã từng được sử dụng để khởi tạo `ComplianceDossier` cho chuyến đi thực tế, hệ thống sẽ chặn cứng thao tác Chỉnh sửa nội dung và Xóa, chỉ cho phép chuyển sang trạng thái Ngừng hoạt động để bảo vệ toàn vẹn lịch sử.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Transport Specialist đã đăng nhập hệ thống thành công.
- Đã có sẵn các loại giấy tờ pháp lý `ComplianceRequirement` trong danh mục ở trạng thái Đang hoạt động (UC-22).
- Transport Specialist truy cập trang quản lý "Bộ mẫu hồ sơ".

### Trigger

- Transport Specialist chọn thực hiện thao tác Thêm mới, Chỉnh sửa, Đổi trạng thái, Xóa hoặc Xem chi tiết một `DossierTemplate`.

## Flow

### Main Flow: Tạo mới hoặc Cập nhật bộ mẫu hồ sơ

1. Transport Specialist mở màn hình Quản lý Bộ mẫu hồ sơ và chọn "Tạo bộ mẫu mới" (hoặc chọn một `DossierTemplate` hiện có và bấm "Chỉnh sửa").
2. Hệ thống hiển thị biểu mẫu thiết lập `DossierTemplate` bao gồm:
   - Mã bộ mẫu (ví dụ: `DT-UK-EU-01` - duy nhất toàn hệ thống).
   - Tên bộ mẫu (ví dụ: "Bộ hồ sơ mẫu vận chuyển tuyến Anh - Pháp").
   - Mô tả chi tiết mục đích sử dụng.
   - Ngày bắt đầu hiệu lực và Ngày hết hiệu lực.
   - Trạng thái thiết lập (Bản nháp hoặc Đang hoạt động).
   - Danh sách các mục giấy tờ mẫu (`DossierTemplateItem`):
     - Chọn loại giấy tờ từ Danh mục Yêu cầu Pháp lý (`ComplianceRequirement`).
     - Thứ tự sắp xếp hiển thị.
     - Đánh dấu giấy tờ bắt buộc hay tùy chọn.
     - Đánh dấu quy định áp dụng riêng cho từng con ngựa hay áp dụng chung cho cả chuyến xe.
     - Hướng dẫn chuẩn bị giấy tờ cho khách hàng.
3. **Trường hợp chỉnh sửa**: Hệ thống kiểm tra xem `DossierTemplate` này đã từng được sử dụng để khởi tạo `ComplianceDossier` cho chuyến đi thực tế nào chưa:
   - **Nếu đã được sử dụng**: Hệ thống chặn chỉnh sửa và thông báo bộ mẫu đang được dùng, hướng dẫn nhân viên chuyển trạng thái sang Ngừng hoạt động (chuyển sang EXC-04).
   - **Nếu chưa được sử dụng**: Hệ thống cho phép chỉnh sửa toàn bộ thông tin và danh sách giấy tờ mẫu.
4. Transport Specialist nhập thông tin, hoàn thiện danh sách các mục giấy tờ và nhấn "Lưu bộ mẫu".
5. Hệ thống kiểm tra dữ liệu:
   - Mã bộ mẫu không trùng lặp trên hệ thống.
   - Bộ mẫu phải chứa ít nhất 1 mục giấy tờ quy định (`DossierTemplateItem`).
   - Trong cùng một bộ mẫu, không được chọn trùng loại giấy tờ `ComplianceRequirement` hoặc đặt trùng thứ tự hiển thị.
6. Hệ thống lưu `DossierTemplate`, cập nhật số phiên bản và thông báo lưu thành công: "Bộ mẫu hồ sơ đã được lưu thành công."

### Alternative Flow

#### ALT-01: Chuyển đổi trạng thái bộ mẫu hồ sơ

1. Tại danh sách bộ mẫu, Transport Specialist chọn một `DossierTemplate` và nhấp chọn "Đổi trạng thái".
2. Transport Specialist lựa chọn trạng thái mới (Bản nháp, Đang hoạt động, Ngừng hoạt động).
3. Nếu chuyển sang trạng thái Đang hoạt động, hệ thống kiểm tra bộ mẫu phải có ít nhất 1 mục giấy tờ hợp lệ và ngày hiệu lực phù hợp.
4. Hệ thống cập nhật trạng thái mới và thông báo thay đổi thành công.

#### ALT-02: Xóa bộ mẫu hồ sơ

1. Transport Specialist chọn một `DossierTemplate` và chọn "Xóa".
2. Hệ thống kiểm tra ràng buộc sử dụng:
   - **Nếu bộ mẫu đã từng được sử dụng**: Hệ thống từ chối xóa và hiển thị thông báo lỗi (Chuyển sang EXC-04).
   - **Nếu chưa từng được sử dụng**: Hệ thống hiển thị hộp thoại xác nhận xóa.
3. Transport Specialist chọn "Xác nhận xóa".
4. Hệ thống ẩn `DossierTemplate` khỏi danh sách hiển thị và thông báo xóa thành công.

### Exception Flow

#### EXC-01: Trùng lặp mã bộ mẫu

1. Tại bước kiểm tra dữ liệu, hệ thống phát hiện mã bộ mẫu đã tồn tại trên hệ thống.
2. Hệ thống từ chối lưu và báo lỗi: "Mã bộ mẫu này đã tồn tại. Vui lòng nhập mã bộ mẫu khác."

#### EXC-02: Trùng lặp loại giấy tờ hoặc thứ tự hiển thị trong bộ mẫu

1. Transport Specialist cố gắng thêm 2 dòng giấy tờ cùng một loại hoặc trùng thứ tự hiển thị trong một `DossierTemplate`.
2. Hệ thống chặn lưu và thông báo: "Mỗi loại giấy tờ và thứ tự hiển thị phải là duy nhất trong cùng một bộ mẫu hồ sơ."

#### EXC-03: Thiếu quyền thao tác

1. Người dùng không phải Transport Specialist thực hiện thao tác.
2. Hệ thống từ chối truy cập và thông báo thiếu thẩm quyền.

#### EXC-04: Chặn sửa hoặc xóa bộ mẫu đã được sử dụng

1. Hệ thống phát hiện `DossierTemplate` đã được dùng để khởi tạo `ComplianceDossier` cho ít nhất một chuyến đi thực tế.
2. Hệ thống chặn sửa/xóa và thông báo: "Bộ mẫu hồ sơ này đã được sử dụng cho các chuyến đi thực tế nên không thể sửa hoặc xóa. Vui lòng chuyển trạng thái sang Ngừng hoạt động nếu không muốn tiếp tục sử dụng."

## Acceptance Criteria

#### AC-001: Tạo mới bộ mẫu hồ sơ thành công

- **Given**: Transport Specialist khai báo mã bộ mẫu `DT-UK-EU-01`, chọn các `ComplianceRequirement` hợp lệ.
- **When**: Transport Specialist chọn trạng thái Đang hoạt động và bấm Lưu.
- **Then**: Hệ thống lưu thành công `DossierTemplate` mới cùng danh sách `DossierTemplateItem` đính kèm.

#### AC-002: Chuyển đổi trạng thái bộ mẫu hồ sơ

- **Given**: `DossierTemplate` đang ở trạng thái Bản nháp.
- **When**: Transport Specialist chuyển trạng thái sang Đang hoạt động.
- **Then**: Bộ mẫu chuyển sang Đang hoạt động và sẵn sàng để áp dụng cho các chuyến đi.

#### AC-003: Xóa bộ mẫu chưa từng được sử dụng thành công

- **Given**: `DossierTemplate` chưa từng được áp dụng cho chuyến đi nào.
- **When**: Transport Specialist nhấn Xóa và xác nhận.
- **Then**: Hệ thống ẩn bộ mẫu khỏi danh sách và báo xóa thành công.

#### AC-004: Chặn sửa/xóa bộ mẫu đã được sử dụng

- **Given**: `DossierTemplate` mã `DT-UK-EU-01` đã được dùng để tạo `ComplianceDossier` cho một chuyến đi thực tế.
- **When**: Transport Specialist bấm Chỉnh sửa hoặc Xóa.
- **Then**: Hệ thống chặn thao tác, thông báo lý do và hướng dẫn chuyển trạng thái sang Ngừng hoạt động.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-032: Xử lý Giấy tờ Pháp lý

## Non-Functional

- Performance: Thời gian tải và xử lý lưu bộ mẫu hồ sơ dưới 2 giây.
- Data Integrity: Đảm bảo kiểm tra chặt chẽ ràng buộc dữ liệu trước khi cho phép sửa hoặc xóa.

## Out of Scope

- Tự động thay đổi hoặc cập nhật các `ComplianceDossier` đã tạo từ bộ mẫu này trong quá khứ.


