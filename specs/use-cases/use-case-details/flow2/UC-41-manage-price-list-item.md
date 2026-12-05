---
id: UC-41
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-073
      why: "Kích hoạt, khóa và định giá bảng giá"
    - ref: ENT-PriceList
      why: "Trạng thái kích hoạt và thuế suất bảng giá"
    - ref: ENT-PriceListItem
      why: "Mã, đơn vị tính và giá từng dòng"
    - ref: ENT-InvoiceItem
      why: "Đơn giá được chụp khi tạo báo giá"
    - ref: UC-40
      why: "Dòng giá thuộc bảng giá đã tạo"
    - ref: API-F2-PRICE-LIST
      why: "API thêm, sửa và xóa dòng giá"
---
# UC-41: Quản lý dòng giá định mức (Manage PriceListItem)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn thêm, chỉnh sửa và xoá các dòng giá (`PriceListItem`) trong một bảng giá định mức, để cấu hình linh hoạt từng loại phí (cước xe, dinh dưỡng, y tế, xử lý, khử trùng...) theo mã item, đơn vị tính và đơn giá — mà không cần thay đổi source code.
- **Context**: UC-41 thuộc Flow 2 (Tài chính & Báo cáo Quản trị). `PriceListItem` là bảng con của `PriceList`, mỗi dòng xác định một hạng mục phí cụ thể với `item_code`, `item_name`, `item_type` (ánh xạ trực tiếp sang `invoice_item_type`), `unit`, `unit_price` và `vehicle_tier` (nullable cho phí tính theo Tier S/M/L). Backend sử dụng các dòng giá này để tự động dựng các dòng phí của hóa đơn Báo giá (`QUOTATION`) khi Booking đã `APPROVED` và LM khởi tạo/lưu hóa đơn ở Flow 2 (IV2/IV3, 1–9 ngựa); các dòng phí báo giá này là cố định và **không được phép chỉnh sửa**. Mọi khoản chi phí hoặc phụ phí phát sinh khác sẽ được lập qua hóa đơn phụ thu (`SUPPLEMENTARY`). Các trường `description`, `quantity`, `unit_price`, `line_amount` trên `InvoiceItem` đóng vai trò **snapshot** tại thời điểm hệ thống sinh hóa đơn — `price_list_item_id` (FK nullable) dùng để truy vết nguồn gốc dòng giá định mức.

  **Danh sách `item_code` chuẩn của hệ thống:**

  | `item_code` | `item_name` | `item_type` | `unit` | `unit_price` | `vehicle_tier` |
  |---|---|---|:---:|:---:|:---:|
  | `TRUCK_S` | Cước xe Tier S | `TRANSPORT_FEE` | TRIP | 1,600 | S |
  | `TRUCK_M` | Cước xe Tier M | `TRANSPORT_FEE` | TRIP | 2,400 | M |
  | `TRUCK_L` | Cước xe Tier L | `TRANSPORT_FEE` | TRIP | 3,400 | L |
  | `HORSE_LOAD` | Phụ phí tải trọng | `TRANSPORT_FEE` | HORSE | 120 | NULL |
  | `FEEDING` | Dinh dưỡng | `HORSE_SERVICE_FEE` | HORSE_DAY | 35 | NULL |
  | `MEDICAL` | Chăm sóc y tế | `HORSE_SERVICE_FEE` | HORSE | 110 | NULL |
  | `HANDLING` | Dắt ngựa | `HANDLING_FEE` | HORSE | 50 | NULL |
  | `DISINFECTION` | Khử trùng xe | `HANDLING_FEE` | TRIP | 150 | NULL |
  | `COMPLIANCE_FILING` | Khai báo TRACES-NT và hải quan | `COMPLIANCE_FEE` | TRIP | 250 | NULL |
  | `CLINICAL_CHECK` | Khám lâm sàng và kiểm tra vi mạch tại BCP | `COMPLIANCE_FEE` | HORSE | 90 | NULL |
  | `INSURANCE` | Bảo hiểm vận tải equine | `OTHER` | HORSE | 80 | NULL |

  Bảng giá khởi tạo ("Default price list", đang active, VAT 20%, cọc 40%) có đúng 11 dòng này; `item_name` là tên tiếng Anh dùng làm mô tả dòng hóa đơn (ví dụ "Base vehicle fare, Tier S"). Thứ tự dòng trên hóa đơn theo `sort_order` (10, 10, 10, 20, … 90). `unit` quyết định số lượng khi sinh hóa đơn: `TRIP` = 1, `HORSE` = số ngựa, `HORSE_DAY` = số ngựa × số ngày hành trình. Dòng có `vehicle_tier` chỉ được dùng khi booking thuộc tier đó.

- **Sprint**: 5
- **Priority**: Must
- **Status**: In Review (backend đã triển khai, chưa merge)
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập với vai trò `LOGISTICS_MANAGER`.
- `PriceList` cha phải tồn tại và được xác định bởi `price_list_id`.
- Manager đang xem màn hình chi tiết bảng giá (`PriceList Detail`).

### Trigger

- Manager mở màn hình chi tiết của một `PriceList`:
  - Đối với `PriceList` chưa kích hoạt (`is_active = false`): Manager có thể nhấn **"Thêm dòng giá"** (Add Item) để tạo `PriceListItem` mới, **"Chỉnh sửa"** (Edit) hoặc **"Xoá"** (Delete) trên một dòng giá hiện có.
  - Đối với `PriceList` đang kích hoạt (`is_active = true`): Hệ thống đóng băng toàn bộ dòng giá (chỉ đọc), Manager chỉ có thể nhấn **"Nhân bản"** (Clone) để tạo bản sao rồi chỉnh sửa trên bản sao.

## Flow

### Main Flow — Thêm dòng giá mới

1. Trong màn hình chi tiết `PriceList`, Manager nhấn **"Thêm dòng giá"**. Hệ thống hiển thị form inline hoặc modal với các trường:
   - `item_code` (bắt buộc, varchar 50, unique trong cùng `PriceList`): Mã định danh dòng giá, ví dụ `TRUCK_M`.
   - `item_name` (bắt buộc, varchar 200): Tên hiển thị dòng giá, ví dụ "Cước xe Tier M".
   - `item_type` (bắt buộc, enum `invoice_item_type`): Loại phí — `TRANSPORT_FEE`, `HORSE_SERVICE_FEE`, `HANDLING_FEE`, `COMPLIANCE_FEE`, `EMERGENCY_COST`, `OTHER`.
   - `unit` (bắt buộc, varchar 50): Đơn vị tính, chỉ nhận `TRIP`, `HORSE` hoặc `HORSE_DAY`.
   - `unit_price` (bắt buộc, decimal 18,2 > 0): Đơn giá, là số nguyên VND, tối đa 10,000,000,000.
   - `vehicle_tier` (nullable, varchar 10): Phân cấp xe `S`, `M`, `L` — chỉ điền khi dòng giá phụ thuộc Tier.
   - `sort_order` (tùy chọn, int 0–1,000,000): Thứ tự dòng phí trên hóa đơn; bỏ trống thì xếp cuối danh sách (cách dòng cuối 10).
2. Manager điền thông tin và nhấn **"Lưu"** (Save).
3. Hệ thống thực hiện validation server-side:
   - `item_code` không được trùng trong cùng `price_list_id`.
   - `item_code` chỉ chứa ký tự `[A-Z0-9_]`, tối đa 50 ký tự.
   - `unit_price` phải lớn hơn 0, là số nguyên VND và không vượt 10,000,000,000.
   - `unit` phải là `TRIP`, `HORSE` hoặc `HORSE_DAY`.
   - `PriceList` cha không được đang active (BR-015).
   - `item_type` phải là giá trị hợp lệ trong enum `invoice_item_type`.
   - `vehicle_tier` nếu có giá trị thì phải là `S`, `M` hoặc `L`.
4. Hệ thống lưu bản ghi `PriceListItem` mới liên kết với `price_list_id`, ghi `CatalogAuditLog` và trả về `price_list_item_id`.
5. Hệ thống hiển thị dòng giá mới trong danh sách `PriceListItem` với thông báo thành công.

---

### Alternative Flow

#### ALT-01: Chỉnh sửa dòng giá của bảng giá chưa kích hoạt

1. Tại màn hình chi tiết `PriceList` có `is_active = false`, Manager nhấn **"Chỉnh sửa"** trên một `PriceListItem`. Hệ thống mở form với dữ liệu hiện tại.
2. Manager điều chỉnh `item_name`, `unit_price`, `vehicle_tier`, `item_type`, `unit`, `sort_order` rồi nhấn **"Lưu"**. Trường `item_code` ở dạng chỉ đọc và không thể thay đổi.
3. Hệ thống validate, so `lastUpdatedAt` với `updated_at` của dòng giá (lệch thì `409 PRICE_LIST_ITEM_MODIFIED`), cập nhật bản ghi `PriceListItem`, ghi nhận `updated_at = now()` và ghi `CatalogAuditLog`.

  > [!NOTE]
  > Bảng giá đang `is_active = true` bị khóa toàn bộ 100% (cả header và các dòng giá): không cho phép thêm, sửa hay xoá dòng giá (gọi API sửa trả `422 ACTIVE_PRICELIST_LOCKED`). Muốn thay đổi đơn giá, Manager bắt buộc phải nhân bản bảng giá (ALT-03), chỉnh sửa trên bản sao rồi kích hoạt. Việc thay đổi trên bản sao và kích hoạt sau đó **không ảnh hưởng** đến các `InvoiceItem` đã được snapshot trước đó.

#### ALT-02: Xoá dòng giá

1. Manager nhấn **"Xoá"** trên một `PriceListItem`. Hệ thống hiển thị hộp xác nhận: "Xoá dòng giá `[item_code]`? Thao tác này không thể hoàn tác."
2. Manager xác nhận. Hệ thống kiểm tra: dòng giá không được xoá nếu `PriceList` cha đang `is_active = true` (bảng giá đang hoạt động).
3. Nếu hợp lệ, hệ thống xoá bản ghi `PriceListItem` và ghi `CatalogAuditLog`. Các `InvoiceItem` đã snapshot (có `price_list_item_id` trỏ về dòng này) giữ nguyên dữ liệu, chỉ `price_list_item_id` trở thành dangling reference (được chấp nhận vì snapshot đã hoàn thành).
4. Hệ thống hiển thị thông báo: "Đã xoá dòng giá thành công."

#### ALT-03: Nhân bản bảng giá (Clone PriceList)

1. Từ danh sách `PriceList`, Manager nhấn **"Nhân bản"** (Clone) trên một bảng giá bất kỳ.
2. Hệ thống tạo một `PriceList` mới với `name = "[Tên cũ] (Copy)"` (cắt bớt tên cũ nếu vượt 200 ký tự), `is_active = false`, giữ `currency`, `tax_rate`, `deposit_rate` và **sao chép toàn bộ** `PriceListItem` sang bảng giá mới (với `price_list_item_id` mới), rồi ghi `CatalogAuditLog` (`CLONE`).
3. Manager chỉnh sửa đơn giá của bản sao rồi kích hoạt — luồng giá mới thay thế luồng giá cũ mà không cần nhập lại từ đầu.

---

### Exception Flow

#### EXC-01: Trùng `item_code` trong cùng bảng giá

1. Manager nhập `item_code = TRUCK_M` khi trong `PriceList` hiện tại đã có một `PriceListItem` với `item_code = TRUCK_M`.
2. Hệ thống từ chối lưu và hiển thị lỗi: `409 DUPLICATE_ITEM_CODE` — "Mã dòng giá `TRUCK_M` đã tồn tại trong bảng giá này. Vui lòng dùng mã khác hoặc chỉnh sửa dòng giá hiện có."

#### EXC-02: Đơn giá không hợp lệ

1. Manager nhập `unit_price = 0` hoặc giá trị âm.
2. Hệ thống từ chối lưu và hiển thị lỗi: "Đơn giá phải lớn hơn 0."

#### EXC-03: Thêm, sửa hoặc xoá dòng giá trong bảng giá đang kích hoạt

1. Manager cố thêm, chỉnh sửa hoặc xoá một `PriceListItem` thuộc `PriceList` có `is_active = true`.
2. Hệ thống từ chối và hiển thị lỗi: `422 ACTIVE_PRICELIST_LOCKED` — "Không thể thay đổi dòng giá của bảng giá đang hoạt động. Vui lòng nhân bản bảng giá để chỉnh sửa rồi kích hoạt bản sao."

#### EXC-04: `vehicle_tier` không hợp lệ

1. Manager nhập `vehicle_tier = XL` (không phải S/M/L).
2. Hệ thống từ chối và hiển thị lỗi: "Phân cấp xe (vehicle_tier) chỉ chấp nhận giá trị S, M, hoặc L."

---

## Acceptance Criteria

#### AC-001: Thêm dòng giá mới thành công

- **Given**: Manager mở chi tiết `PriceList` có `is_active = false` và nhấn "Thêm dòng giá".
- **When**: Manager điền `item_code = FEEDING`, `item_name = Dinh dưỡng`, `item_type = HORSE_SERVICE_FEE`, `unit = HORSE_DAY`, `unit_price = 35`, `vehicle_tier = NULL` và nhấn "Lưu".
- **Then**: Bản ghi `PriceListItem` được tạo với đúng các giá trị trên, liên kết với `price_list_id` tương ứng. Dòng giá xuất hiện trong danh sách.

#### AC-002: Snapshot không bị ảnh hưởng khi thay đổi đơn giá

- **Given**: `InvoiceItem` đã được tạo với `price_list_item_id = X`, `unit_price = 35` (snapshot tại thời điểm lập hóa đơn).
- **When**: Manager chỉnh sửa `PriceListItem X` (thuộc bảng giá chưa active) và cập nhật `unit_price = 40`.
- **Then**: `InvoiceItem` hiện có giữ nguyên `unit_price = 35` và `line_amount` không đổi. Chỉ các `InvoiceItem` được tạo mới sau thời điểm này mới áp dụng `unit_price = 40`.

#### AC-003: Chặn trùng `item_code` trong cùng bảng giá

- **Given**: `PriceList` đã có `PriceListItem` với `item_code = TRUCK_S`.
- **When**: Manager thêm dòng giá mới với `item_code = TRUCK_S` trong cùng bảng giá.
- **Then**: Hệ thống trả về `409 DUPLICATE_ITEM_CODE`. Không có bản ghi mới được tạo.

#### AC-004: Chặn sửa hoặc xoá dòng giá của bảng giá đang kích hoạt

- **Given**: `PriceList` đang `is_active = true`.
- **When**: Manager cố chỉnh sửa hoặc xoá một `PriceListItem` thuộc bảng giá này.
- **Then**: Hệ thống trả về `422 ACTIVE_PRICELIST_LOCKED`. `PriceListItem` không bị thay đổi hoặc xoá.

#### AC-006: Giới hạn tần suất

- **Given**: Một Logistics Manager đã gửi 60 request trong một phút tới API dòng giá.
- **When**: Gửi request thứ 61 trong cùng phút.
- **Then**: Hệ thống trả `429 TOO_MANY_REQUESTS` kèm header `Retry-After`. Người dùng khác không bị ảnh hưởng.

#### AC-005: Nhân bản bảng giá — copy đầy đủ dòng giá

- **Given**: `PriceList A` có 8 `PriceListItem`.
- **When**: Manager thực hiện Clone `PriceList A`.
- **Then**: Hệ thống tạo `PriceList B` mới với `is_active = false` và 8 `PriceListItem` tương ứng (mỗi item có `price_list_item_id` mới). `PriceList A` không bị thay đổi.

---

## References

### TDDs

- TDD-006: Kiến trúc Bàn giao, Tài chính & Báo cáo Quản trị

### Rules

- **BR-013 (ItemCode Uniqueness)**: `item_code` phải unique trong phạm vi một `PriceList`. Được phép trùng `item_code` trên các `PriceList` khác nhau.
- **BR-014 (Snapshot Immutability)**: Thay đổi `PriceListItem.unit_price` không retroactively ảnh hưởng đến các `InvoiceItem` đã snapshot.
- **BR-015 (Active PriceList Lock)**: Bảng giá đang `is_active = true` bị đóng băng hoàn toàn 100% (Immutable). Không được thêm, sửa hoặc xoá `PriceListItem` trên bảng giá active. Mọi thay đổi về đơn giá hoặc cấu hình dòng giá bắt buộc phải nhân bản (Clone) sang bảng giá mới, chỉnh sửa trên bản sao rồi kích hoạt.
- **BR-016 (vehicle_tier Constraint)**: `vehicle_tier` nếu không null phải thuộc tập `{S, M, L}`, ánh xạ tương ứng với phân cấp xe Tier S (1–3 ngựa), Tier M (4–6 ngựa), Tier L (7–9 ngựa). Việc chọn tier theo số ngựa vẫn nằm trong code.
- **BR-PL-05 (Unit Semantics)**: `unit` chỉ nhận `TRIP` (số lượng 1), `HORSE` (số lượng = số ngựa) hoặc `HORSE_DAY` (số lượng = số ngựa × số ngày hành trình).
- **BR-001 (RBAC)**: Chỉ `LOGISTICS_MANAGER` được phép thêm, sửa, xoá `PriceListItem`.

### Dependencies

- **UC-40**: Quản lý bảng giá `PriceList` (bước tạo header trước khi thêm dòng giá).
- **Quotation Generation Engine (Backend Automated Service)**: Tự động truy vấn `PriceListItem` của bảng giá đang hoạt động để sinh các dòng `InvoiceItem` khi LM tạo/lưu hóa đơn `QUOTATION` ở Flow 2 (IV2/IV3 cho Booking `APPROVED` 1–9 ngựa, không cho phép sửa dòng).
- **UC-18**: Lập hóa đơn thanh toán (`DEPOSIT`, `FINAL`, `SUPPLEMENTARY`, `CREDIT_NOTE` — các khoản phát sinh ngoài báo giá được kê khai qua `SUPPLEMENTARY`).
- **Services**: PriceList Service, PriceListItem Service.

---

## Non-Functional

- **Performance**: Tạo/cập nhật/xoá `PriceListItem` hoàn thành trong `<= 300ms`.
- **Security**: Toàn bộ endpoint quản lý `PriceListItem` yêu cầu JWT hợp lệ với claim role `LOGISTICS_MANAGER`. Không cho phép thao tác qua public endpoint.
- **Rate Limiting**: Tối đa 60 request/phút/user cho API quản lý dòng giá (cửa sổ cố định 1 phút, vượt thì `429 TOO_MANY_REQUESTS`).

---

## Out of Scope

- Nhập dòng giá hàng loạt bằng CSV/Excel.
- Dòng giá theo từng khách hàng hoặc theo hành trình cụ thể.
- Màn hình/API xem lịch sử thay đổi đơn giá từng dòng. Thay đổi đã được ghi vào `CatalogAuditLog` (`entity_type = PriceListItem`) nhưng chưa có API đọc.
- Phê duyệt đa cấp khi thêm/sửa dòng giá.

