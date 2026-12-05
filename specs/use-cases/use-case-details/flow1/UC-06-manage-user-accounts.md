---
id: UC-06
links:
  depends_on:
    - ref: BR-002
      why: "Tài khoản Employee do Logistics Manager cấp"
    - ref: BR-003
      why: "Quyền thao tác theo vai trò người dùng"
    - ref: BR-012
      why: "Trường định danh hồ sơ chỉ được đọc"
    - ref: BR-016
      why: "Sinh mã Employee EMP-XXXX-XXX"
    - ref: BR-080
      why: "Xóa mềm tài khoản và hồ sơ ngựa"
    - ref: ENT-Account
      why: "Trạng thái, email và quyền tài khoản"
    - ref: ENT-Employee
      why: "Vai trò và hồ sơ nhân viên"
    - ref: ENT-RefreshToken
      why: "Lưu và thu hồi phiên đăng nhập"
    - ref: API-F1-TAI-KHOAN
      why: "A12 đến A16 quản lý tài khoản Employee"
---
# UC-06: Quản lý tài khoản nhân sự nội bộ (Manage Employee Accounts)

## Metadata

- **Story**: Là Logistics Manager (`LOGISTICS_MANAGER`), tôi muốn xem danh sách, cấp phát tài khoản mới, chỉnh sửa vai trò/trạng thái làm việc và vô hiệu hóa/xóa mềm tài khoản của Nhân viên nội bộ (`EMPLOYEE`) trên ứng dụng Web để kiểm soát nhân sự vận hành và bảo mật quyền truy cập hệ thống.
- **Context**: Chức năng quản trị tài khoản **chỉ dành riêng cho `LOGISTICS_MANAGER`** và **chỉ thao tác trên tài khoản `EMPLOYEE`** (mọi `employee_role`, bao gồm LM, TS, FC, Driver, Escort - BR-002). Toàn bộ tài khoản Khách hàng (`CUSTOMER`) tự đăng ký/cập nhật qua UC-01 và UC-05, không nằm trong phạm vi quản lý của UC-06. Mọi nhân sự nội bộ không phải LM gọi các API này đều bị từ chối `403 FORBIDDEN`.
- **Sprint**: 1
- **Priority**: Must
- **Status**: Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập với vai trò **`LOGISTICS_MANAGER`**.
- Người dùng truy cập trang Quản lý Nhân viên (`Employee Management`) trên hệ thống.

### Trigger

- Logistics Manager thực hiện tạo nhân viên mới, chọn nhân viên từ danh sách để cập nhật vai trò/trạng thái làm việc, hoặc thay đổi trạng thái tài khoản (`ACTIVE`, `INACTIVE`, `SUSPENDED`).

## Flow

### Main Flow: Xem danh sách & Cấp phát tài khoản nhân viên mới (View List & Create Employee Account)

1. Tại màn hình Quản lý Nhân viên, hệ thống gọi `GET /api/v1/employees` để hiển thị danh sách tài khoản `EMPLOYEE` (lọc theo `role`, `accountStatus` `{ACTIVE, INACTIVE}`, `isActive`, tìm kiếm theo tên/email/SĐT/`employeeCode`). Tài khoản đã xóa mềm hoặc `SUSPENDED` không hiển thị trong danh sách.
2. Để cấp tài khoản mới, LM nhấn nút **"Create Employee"** và nhập thông tin bắt buộc (`POST /api/v1/employees`):
   - `role`: một trong 5 vai trò nội bộ `{ LOGISTICS_MANAGER, TRANSPORT_SPECIALIST, FLEET_ROUTE_COORDINATOR, DRIVER, ESCORT }`
   - `email`: Email đăng nhập, duy nhất trên toàn hệ thống (không cần gửi OTP xác thực)
   - `phone`: Số điện thoại (tối đa 30 ký tự)
   - `fullName`: Họ và tên (tối đa 150 ký tự)
3. LM nhấn **"Create"**.
4. Hệ thống kiểm tra quyền `LOGISTICS_MANAGER`, kiểm tra Email chưa tồn tại (`409 EMAIL_ALREADY_EXISTS`), sau đó trong một giao dịch nguyên tử:
   - Sinh mã nhân viên duy nhất `employeeCode` định dạng `EMP-XXXX-XXX` (BR-016).
   - Tạo `Account` với `accountType = EMPLOYEE`, `status = ACTIVE`, `email_verified_at = UTC NOW`, mật khẩu khởi tạo mặc định (băm an toàn, không trả trong response hay ghi log).
   - Tạo `Employee` gắn với `Account`, `is_active = true`.
5. Hệ thống trả về `201 Created` (`"Employee account created successfully"`) kèm `employeeCode` mới sinh để LM bàn giao thông tin đăng nhập cho nhân viên (nhân viên sẽ đổi mật khẩu lần đầu tại UC-04).

### Alternative Flow

#### ALT-01: Cập nhật vai trò và trạng thái làm việc (`Update Role & isActive`)

1. LM chọn một nhân viên từ danh sách, xem chi tiết (`GET /api/v1/employees/{employeeId}`; `employeeCode` là Read-only - BR-012) và nhấn **"Edit"**.
2. LM chỉnh sửa một hoặc hai trường công việc (`PATCH /api/v1/employees/{employeeId}`):
   - `role`: đổi vai trò trong 5 `employee_role`
   - `isActive`: `true` / `false` (`Employee.is_active`)
   *(Ghi chú: Thông tin cá nhân như `fullName`, `phone`, `email`, `address` do chính nhân viên tự cập nhật tại UC-05).*
3. **Kiểm tra ràng buộc chuyến đang vận hành (Trip Assignment Check)**: Nếu đổi `role` hoặc đặt `isActive = false`, hệ thống kiểm tra xem nhân viên có đang được phân công trong các `TransportPlan` / `RoutePlan` chưa hoàn thành ở Flow 3 hay không. Nếu có, hệ thống cảnh báo LM hoặc yêu cầu điều phối viên/LM phân công nhân sự thay thế (`UC-46`) trước khi vô hiệu hóa.
4. Khi đặt `isActive = false`, hệ thống đồng thời thu hồi các `RefreshToken` đang hoạt động của nhân viên đó.
5. Hệ thống lưu thay đổi và hiển thị thông báo *"Employment information updated successfully."*

#### ALT-02: Đổi trạng thái tài khoản (`ACTIVE` / `INACTIVE`) hoặc Xóa mềm (`SUSPENDED`)

1. Tại danh sách/chi tiết nhân viên, LM chọn thao tác đổi trạng thái (`PATCH /api/v1/employees/{employeeId}/status`):
   - **Disable (`ACTIVE` $\rightarrow$ `INACTIVE`)**: Vô hiệu hóa tạm thời; tài khoản vẫn giữ trong danh sách `A12` và có thể kích hoạt lại; toàn bộ `RefreshToken` bị thu hồi và nhân viên không thể đăng nhập.
   - **Activate (`INACTIVE` $\rightarrow$ `ACTIVE`)**: Kích hoạt lại tài khoản để nhân viên đăng nhập bình thường.
   - **Delete (`ACTIVE` / `INACTIVE` $\rightarrow$ `SUSPENDED`)**: Xóa mềm vĩnh viễn; hệ thống hiển thị hộp thoại xác nhận cảnh báo không thể khôi phục.
2. **Kiểm tra ràng buộc chuyến đang vận hành**: Nếu chuyển sang `INACTIVE` hoặc `SUSPENDED`, hệ thống kiểm tra phân công hiện tại ở Flow 3 (cảnh báo/chặn nếu nhân viên đang phụ trách chuyến `IN_TRANSIT` hoặc chặng đang mở mà chưa bàn giao người thay thế).
3. Khi LM xác nhận `SUSPENDED`, hệ thống đặt `Account.status = SUSPENDED`, `Account.is_deleted = true`, `Employee.is_deleted = true`, ghi `deleted_at`, `deleted_by_account_id` (BR-080), thu hồi mọi `RefreshToken` và loại tài khoản khỏi danh sách nhân viên.
4. Hệ thống hiển thị thông báo *"Account status updated successfully."*

### Exception Flow

#### EXC-01: Không phải Logistics Manager cố tình truy cập/thao tác

1. Người dùng có vai trò khác (`TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`, `CUSTOMER`) gọi API quản lý nhân viên.
2. Hệ thống chặn quyền tại API Backend và trả về mã lỗi `403 FORBIDDEN`.

#### EXC-02: Nhân viên không tồn tại, đã xóa mềm hoặc Email trùng

1. LM tạo nhân viên với Email đã tồn tại (`409 EMAIL_ALREADY_EXISTS`), hoặc truy cập nhân viên đã `SUSPENDED` / không tồn tại (`404 EMPLOYEE_NOT_FOUND`).
2. Hệ thống từ chối thao tác và hiển thị thông báo lỗi tương ứng.

## Acceptance Criteria

#### AC-001: Chỉ Logistics Manager mới được cấp, sửa và khóa tài khoản Employee

- **Given**: Người dùng đăng nhập bằng vai trò `LOGISTICS_MANAGER` và một người dùng khác có vai trò `TRANSPORT_SPECIALIST` (hoặc `DRIVER`).
- **When**: Cả hai truy cập/gọi API tạo nhân viên (`POST /api/v1/employees`), sửa `role`/`isActive` (`PATCH /api/v1/employees/{id}`) hoặc đổi status (`PATCH /api/v1/employees/{id}/status`).
- **Then**: `LOGISTICS_MANAGER` thao tác thành công; tài khoản không phải LM nhận `403 FORBIDDEN`. Không tồn tại quyền quản lý/chỉnh sửa tài khoản `CUSTOMER` trong màn hình này.

#### AC-002: Tạo nhân viên mới sinh mã `EMP-XXXX-XXX` và `employeeCode` bất biến

- **Given**: LM điền đúng `role`, `email`, `phone`, `fullName` chưa trùng trên hệ thống.
- **When**: Nhấn "Create".
- **Then**: Hệ thống trả `201 Created` kèm `employeeCode` (`EMP-XXXX-XXX`), `status = ACTIVE`, `isActive = true`. Ở màn hình Edit, `employeeCode` hiển thị ở trạng thái Read-only không thể chỉnh sửa.

#### AC-003: Xóa mềm sang `SUSPENDED` thu hồi phiên và không thể kích hoạt lại

- **Given**: LM xác nhận xóa mềm một tài khoản Employee từ `ACTIVE`/`INACTIVE` sang `SUSPENDED`.
- **When**: Hệ thống hoàn tất cập nhật.
- **Then**: `Account.is_deleted = true`, `Employee.is_deleted = true`, toàn bộ `RefreshToken` bị thu hồi, tài khoản biến mất khỏi danh sách A12 và các truy vấn sau đó trả `404 EMPLOYEE_NOT_FOUND`.

## References

### TDDs

- TDD-001: Quản trị Tài khoản & Kiến trúc Xác thực Người dùng (User Management & Authentication Architecture)

### Rules

- BR-002: Cấp phát Tài khoản Nhân sự Nội bộ & Mã Nhân viên (`EMP-XXXX-XXX`)
- BR-003: Phân quyền Truy cập theo Vai trò (RBAC)
- BR-012: Quy định Bảo vệ Trường Định danh Hồ sơ (`employeeCode` Read-only)
- BR-016: Quy định Mã Định danh (`EMP-XXXX-XXX`)
- BR-080: Quy định Xóa Mềm Thống Nhất (Soft Delete `Account`, `Employee`)

## Non-Functional

- Security: Phân quyền nghiêm ngặt chỉ `LOGISTICS_MANAGER` được phép truy cập (`R15` Flow 1); thu hồi `RefreshToken` tức thì khi `isActive = false` hoặc đổi status sang `INACTIVE`/`SUSPENDED`. Không ghi log hay trả mật khẩu mặc định qua API.
