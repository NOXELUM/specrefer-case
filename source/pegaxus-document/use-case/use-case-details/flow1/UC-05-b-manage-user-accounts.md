# UC-05-b: Quản lý tài khoản người dùng (Manage User Accounts)

## Metadata

- **Story**: Là Logistics Manager (LM) hoặc Quản lý (Manager), tôi muốn quản lý thông tin và trạng thái tài khoản của Nhân viên (Employee) và Khách hàng (Customer) trên ứng dụng Web để đảm bảo thông tin chính xác và kiểm soát quyền truy cập hệ thống.
- **Context**: Chức năng dành riêng cho Logistics Manager (LM) và Employee có quyền quản lý tài khoản. _(Ghi chú: Trong Use Case này, Logistics Manager - LM được xem như Admin của hệ thống)_. Phân quyền cụ thể:
  - **Logistics Manager (LM)**: Có toàn quyền chỉnh sửa thông tin làm việc (working info), thông tin tài khoản (account). Có quyền vô hiệu hóa (disable) và kích hoạt lại (active) tài khoản cho bất kỳ ai (Employee hay Customer).
  - **Employee**: Có quyền chỉnh sửa mọi thông tin của người dùng (Customer, Employee khác), **ngoại trừ** Account Type (Loại tài khoản) và Verified (Trạng thái xác thực). Không được quyền disable / active tài khoản.
- **Sprint**: 1
- **Priority**: Must
- **Status**: Review
- **Creator**: HoangNT20
- **Assignee**:
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người quản trị (LM hoặc Employee được phân quyền) đã đăng nhập thành công.
- Có sẵn các tài khoản Employee và Customer trong hệ thống.
- Người quản trị truy cập trang danh sách Người dùng (Users Management) trên hệ thống.

### Trigger

- Người quản trị chọn một tài khoản từ danh sách và thực hiện cập nhật thông tin hoặc thay đổi trạng thái (disable/active).

## Flow

### Main Flow: Cập nhật thông tin tài khoản (Update Account Info)

1. Tại màn hình Quản lý Người dùng, người quản trị chọn một tài khoản cụ thể (Employee hoặc Customer) và nhấn "Edit".
2. Hệ thống truy vấn thông tin chi tiết của tài khoản đó và hiển thị trên biểu mẫu cập nhật.
3. Tùy thuộc vào Vai trò (Role) của người đang thao tác, hệ thống cấp quyền tương ứng:
   - **Nếu là Logistics Manager (LM)**: Tất cả các trường thông tin bao gồm Working Info (Thông tin làm việc), Account Info (Account Type, Trạng thái Verified, v.v.) đều mở để chỉnh sửa.
   - **Nếu là Employee**: Tất cả các trường thông tin đều mở, **ngoại trừ** Account Type (Loại tài khoản) và Verified status (Trạng thái xác thực) bị khóa (Read-only / Disabled).
4. Người quản trị chỉnh sửa các trường thông tin cần thiết.
5. Người quản trị nhấn "Save Changes".
6. Hệ thống xác thực quyền phía server, đảm bảo Employee không thể vượt quyền cập nhật Account Type hoặc Verified status.
7. Hệ thống cập nhật các thay đổi vào cơ sở dữ liệu.
8. Hệ thống trả về thông báo thành công: "User account updated successfully." và quay về màn hình hoặc làm mới lại chi tiết tài khoản.

### Alternative Flow

#### ALT-01: LM Disable / Active Tài Khoản

1. Tại màn hình Quản lý Người dùng, LM chọn một tài khoản (Employee hoặc Customer).
2. LM nhấn vào nút "Disable" (nếu tài khoản đang Active) hoặc "Active" (nếu tài khoản đang Disable). _(Lưu ý: Employee không nhìn thấy và không có quyền thực hiện nút này)_.
3. Hệ thống hiển thị hộp thoại xác nhận hành động thay đổi trạng thái.
4. LM xác nhận.
5. Hệ thống cập nhật trạng thái hoạt động của tài khoản trong cơ sở dữ liệu. Nếu tài khoản bị Disable, người dùng đó sẽ bị buộc đăng xuất và không thể đăng nhập trong tương lai.
6. Hệ thống hiển thị thông báo "Account status updated successfully."

### Exception Flow

#### EXC-01: Không đủ quyền cập nhật (Unauthorized Action)

1. Nếu một Employee gửi yêu cầu API (bypass giao diện) cố gắng thay đổi Account Type, Verified status, hoặc gọi API Disable/Active tài khoản của người khác.
2. Hệ thống kiểm tra quyền (Authorization) phía server và phát hiện vi phạm phân quyền.
3. Hệ thống từ chối yêu cầu, không lưu dữ liệu và trả về mã lỗi 403 Forbidden cùng thông báo: "You do not have permission to perform this action."

## Acceptance Criteria

#### AC-001: LM cập nhật toàn quyền

- **Given**: LM đang ở giao diện chỉnh sửa tài khoản của một Employee/Customer.
- **When**: LM thay đổi Working Info, Account Type, và trạng thái.
- **Then**: Hệ thống cho phép thao tác và lưu thành công mọi thay đổi vào DB.

#### AC-002: Employee cập nhật giới hạn

- **Given**: Employee (có quyền quản lý) đang ở giao diện chỉnh sửa tài khoản của một Customer.
- **When**: Employee cố gắng thay đổi các trường Account Type hoặc Verified.
- **Then**: Giao diện khóa (disable) hai trường này không cho phép chỉnh sửa. Các trường thông tin cá nhân/liên lạc khác vẫn cập nhật được bình thường.

#### AC-003: Quyền Disable/Active Account

- **Given**: LM và Employee cùng ở màn hình quản lý người dùng.
- **When**: Kiểm tra khả năng Disable/Active tài khoản.
- **Then**: Nút Disable/Active chỉ xuất hiện đối với LM. Employee không thể sử dụng chức năng này.

## References

### TDDs

- TDD-001: Quản trị Tài khoản & Kiến trúc Xác thực Người dùng (User Management & Authentication Architecture)

### Rules

- BR-012: Quy định Bảo vệ Trường Định danh Hồ sơ

## Non-Functional

- Security: Mọi hành động cập nhật thông tin nhạy cảm và phân quyền phải được xác thực ở phía Server để tránh lỗ hổng Insecure Direct Object Reference (IDOR).
