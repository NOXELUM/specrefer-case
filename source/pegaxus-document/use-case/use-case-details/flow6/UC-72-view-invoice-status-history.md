# UC-72: Xem lịch sử trạng thái hóa đơn (View Invoice Status History)

## Metadata

- **Story**: Là Logistics Manager hoặc Customer, tôi muốn xem toàn bộ lịch sử thay đổi trạng thái của một hóa đơn trực tiếp từ màn hình Chi tiết Hóa đơn (Invoice Details), để đảm bảo tính minh bạch tài chính, truy vết trách nhiệm và theo dõi tiến trình xử lý các khoản thu chi.
- **Context**: UC-72 thuộc Flow 6. Mọi hành động nghiệp vụ tác động lên hóa đơn (tạo nháp, phát hành, ghi nhận thanh toán, đánh dấu quá hạn, hủy hóa đơn) đều được hệ thống ghi nhận tự động vào bảng `InvoiceStatusHistory`:
  - **Điểm truy cập**: Được xem trực tiếp từ màn hình **Chi tiết Hóa đơn (Invoice Details)** qua tab "Lịch sử trạng thái" (Status History).
  - **Phân quyền truy cập (RBAC)**:
    - `CUSTOMER`: **Chỉ được xem lịch sử hóa đơn thuộc về Booking của chính mình** (truy cập từ màn hình Booking Details của mình theo UC-69; Customer tuyệt đối không thể xem hóa đơn của người khác và không thấy mốc `DRAFT` nội bộ).
    - `LOGISTICS_MANAGER`: **Xem được toàn bộ lịch sử của tất cả hóa đơn** trên toàn hệ thống (kể cả mốc `DRAFT`).
    - Các role nhân viên khác (`TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`): Hoàn toàn không có quyền can thiệp hay xem lịch sử hóa đơn (`403 FORBIDDEN`).
  - Các hoạt động tài chính nội bộ nằm ngoài phạm vi xử lý (Out of Scope).
- **Sprint**: 4
- **Priority**: Should
- **Status**: Ready for Review
- **Creator**: HoangNT20
- **Assignee**:
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `LOGISTICS_MANAGER` hoặc `CUSTOMER`.
- Người dùng đang mở màn hình **Chi tiết Hóa đơn (Invoice Details)** theo đúng phân quyền truy cập tại UC-69:
  - Nếu là `CUSTOMER`: Hóa đơn phải thuộc Booking của chính mình và `status >= ISSUED`.
  - Nếu là `LOGISTICS_MANAGER`: Có quyền mở bất kỳ hóa đơn nào trên hệ thống.
- Các role nhân viên khác bị chặn hoàn toàn.

### Trigger

- Người dùng đang ở màn hình **Chi tiết Hóa đơn (Invoice Details)** và nhấn vào tab **"Lịch sử trạng thái" (Status History)**.

## Flow

### Main Flow

1. Người dùng mở màn hình **Chi tiết Hóa đơn (Invoice Details)**:
   - Logistics Manager: Mở từ menu Invoices trên Sidebar, từ cột Actions của Transport Plans, hoặc từ tab Invoices trong Transport Plan Details (theo UC-69).
   - Customer: Mở từ màn hình Chi tiết Booking (Booking Details) của chính mình (theo UC-69).
2. Người dùng nhấn vào **"Lịch sử Trạng thái" (Status History)** trên màn hình Chi tiết Hóa đơn.
3. Hệ thống áp dụng phân quyền và truy vấn dữ liệu từ bảng `InvoiceStatusHistory`:
   - Nếu là `CUSTOMER`: 
     - Kiểm tra hóa đơn có thuộc sở hữu của Customer hay không (nếu không, chặn ngay).
     - Truy vấn các bản ghi lịch sử của hóa đơn đó, tự động lọc bỏ các mốc nội bộ có `new_status = 'DRAFT'`.
   - Nếu là `LOGISTICS_MANAGER`: 
     - Truy vấn toàn bộ lịch sử trạng thái của hóa đơn trên hệ thống, bao gồm cả mốc khởi tạo `DRAFT`.
   - Sắp xếp danh sách theo thời gian `changed_at` tăng dần (thứ tự thời gian phát sinh).
4. Hệ thống hiển thị dòng thời gian (timeline trực quan), mỗi mốc bao gồm các thông tin:
   - `type`: Loại hành động nghiệp vụ gây ra thay đổi:
     - `CREATE`: Khởi tạo hóa đơn (DRAFT).
     - `ISSUE`: Phát hành hóa đơn gửi Khách hàng (chuyển sang ISSUED).
     - `RECORD_PAYMENT`: Ghi nhận thanh toán toàn phần từ Khách hàng (chuyển sang PAID).
     - `MARK_OVERDUE`: Đánh dấu hóa đơn quá hạn thanh toán (chuyển sang OVERDUE).
     - `CANCEL`: Hủy hóa đơn (chuyển sang CANCELLED).
   - `previous_status`: Trạng thái trước (null nếu là mốc khởi tạo ban đầu).
   - `new_status`: Trạng thái mới đạt được (`DRAFT`, `ISSUED`, `PAID`, `OVERDUE`, `CANCELLED`).
   - `changed_by`: Tên người thực hiện (tên Manager) hoặc "Hệ thống" (System) nếu do tác vụ tự động thực hiện (ví dụ `MARK_OVERDUE`).
   - `reason`: Lý do chi tiết (bắt buộc hiển thị nếu `type = CANCEL`).
   - `changed_at`: Thời điểm thay đổi (ngày giờ chính xác).
5. Người dùng xem thông tin và đối soát toàn bộ tiến trình xử lý hóa đơn.

---

### Exception Flows

#### EXC-01: Customer cố tình truy cập lịch sử hóa đơn của người khác
1. Customer cố tình gọi API lấy lịch sử trạng thái của hóa đơn thuộc Booking của khách hàng khác, hoặc hóa đơn không tồn tại.
2. Hệ thống trả về mã lỗi `404 INVOICE_NOT_FOUND` hoặc `403 FORBIDDEN`.

#### EXC-02: Vai trò nhân viên khác cố truy cập
1. Tài xế, hộ tống, điều phối xe hoặc chuyên viên hồ sơ cố tình gọi API lấy lịch sử trạng thái hóa đơn.
2. Hệ thống chặn và trả về lỗi `403 FORBIDDEN`.

#### EXC-03: Dữ liệu lịch sử rỗng do sự cố
1. Hóa đơn tồn tại nhưng không tìm thấy bản ghi lịch sử tương ứng do lỗi dữ liệu.
2. Hệ thống hiển thị thông báo: "Không tìm thấy dữ liệu lịch sử trạng thái."

---

## Acceptance Criteria

### AC-001: Customer chỉ xem được lịch sử hóa đơn của chính mình từ Invoice Details
- **Given**: Customer A đăng nhập và mở màn hình Chi tiết Hóa đơn thuộc Booking của mình.
- **When**: Nhấn vào tab "Lịch sử trạng thái".
- **Then**: Hệ thống hiển thị các mốc lịch sử từ thời điểm phát hành (`ISSUE`) trở đi. Customer không thấy mốc `DRAFT` và tuyệt đối không thể truy cập lịch sử hóa đơn của Customer khác.

### AC-002: Logistics Manager xem được toàn bộ lịch sử của mọi hóa đơn
- **Given**: Logistics Manager đăng nhập và mở bất kỳ hóa đơn nào trên hệ thống.
- **When**: Nhấn vào tab "Lịch sử trạng thái".
- **Then**: Hệ thống hiển thị đầy đủ 100% các mốc lịch sử kể cả mốc khởi tạo `DRAFT`, kèm thông tin tài khoản thao tác (`changed_by`).

### AC-003: Mốc CANCEL hiển thị đầy đủ lý do hủy
- **Given**: Hóa đơn đã bị Manager hủy với lý do cụ thể.
- **When**: Người dùng xem tab lịch sử.
- **Then**: Mốc `CANCEL` hiển thị rõ trường `reason` bằng đúng lý do hủy đã nhập.

### AC-004: Mốc MARK_OVERDUE ghi nhận người thực hiện là System
- **Given**: Hệ thống tự động quét và đánh dấu hóa đơn sang `OVERDUE`.
- **When**: Người dùng xem tab lịch sử.
- **Then**: Mốc `MARK_OVERDUE` hiển thị `changed_by = "System"` (vì `changed_by_account_id = null`).

### AC-005: Chặn các role nội bộ khác
- **Given**: Nhân viên với vai trò `DRIVER`, `ESCORT`, `FLEET_ROUTE_COORDINATOR` hoặc `TRANSPORT_SPECIALIST`.
- **When**: Cố gọi API lấy lịch sử trạng thái hóa đơn.
- **Then**: Hệ thống trả về lỗi `403 FORBIDDEN`.

---

## References

### Data Structures & Enums

```dbml
Enum invoice_history_type {
  CREATE
  ISSUE
  RECORD_PAYMENT
  MARK_OVERDUE
  CANCEL
}

Enum invoice_item_type {
  TRANSPORT_FEE
  HORSE_SERVICE_FEE
  HANDLING_FEE
  COMPLIANCE_FEE
  EMERGENCY_COST
  OTHER
}

Enum invoice_status {
  DRAFT
  ISSUED
  PAID
  OVERDUE
  CANCELLED
}

Table InvoiceStatusHistory {
  Note: 'InvoiceStatusHistory: Lịch sử thay đổi trạng thái Invoice. type cho biết hành động nghiệp vụ gây ra thay đổi; changed_by_account_id có thể null nếu hệ thống tự động thực hiện, ví dụ MARK_OVERDUE.'

  invoice_status_history_id uuid [pk]

  invoice_id uuid [not null]

  type invoice_history_type [not null]

  previous_status invoice_status
  new_status invoice_status [not null]

  changed_by_account_id uuid

  reason text

  changed_at timestamp [not null]

  created_at timestamp [not null]

  indexes {
    invoice_id
    type
    changed_by_account_id
    new_status
    changed_at
  }
}
```

### TDDs
- TDD-006: Kiến trúc Bàn giao, Tài chính & Báo cáo Quản trị

### Rules
- **BR-001 (RBAC)**: Chỉ `LOGISTICS_MANAGER` (xem tất cả) và `CUSTOMER` (chỉ xem hóa đơn của chính mình) mới có quyền truy cập lịch sử hóa đơn.
- **BR-002 (Access Point)**: Lịch sử trạng thái được xem trực tiếp từ màn hình Chi tiết Hóa đơn (`Invoice Details`).
- **BR-003 (Immutability)**: Bảng `InvoiceStatusHistory` là bất biến (append-only), nghiêm cấm sửa hoặc xóa dữ liệu lịch sử.
- Mọi thao tác đổi trạng thái hóa đơn đều bắt buộc sinh một bản ghi lịch sử trong cùng transaction nguyên tử.

### Dependencies
- **Services**: Invoice Service
- **UC-67 -> UC-71**: Các Use Case trong Flow 6 sinh ra bản ghi `InvoiceStatusHistory`.

---

## Non-Functional
- **Performance**: Tải timeline lịch sử trong `<= 200ms`.
- **Data Integrity**: Dữ liệu lịch sử chỉ được phép ghi (INSERT), không bao giờ được cập nhật hoặc xóa.

---

## Out of Scope
- Xuất lịch sử ra tệp tin ngoài (PDF/Excel).
- Lịch sử thay đổi từng dòng chi phí nhỏ lẻ (`InvoiceItem`).
