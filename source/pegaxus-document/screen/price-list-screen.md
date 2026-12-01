# Flow 6 — Danh sách Màn hình: Quản lý Bảng giá Định mức (Price List Screen Inventory)

> **Nguồn:** UC-78 (Manage PriceList), UC-79 (Manage PriceListItem), `business/price-list.md`, `screen/price-list-frontend-task-assignment.md`  
> **Source of Truth:** DB v10 (`PriceList`, `PriceListItem`), API Contract `/api/v1/price-lists` (10 endpoints)  
> **Quy tắc đặc thù (Decision — Full Lock):** **Bảng giá đang Active bị đóng băng 100% (Immutable).** Cấm sửa header, cấm thêm, cấm sửa, cấm xóa bất kỳ dòng giá nào. Khi xem bảng active, toàn bộ giao diện ở chế độ Read-only (chỉ có duy nhất hành động `[Clone]`). Mọi thao tác thêm/sửa/xóa chỉ thực hiện trên bảng chưa active (`is_active = false`).

---

## 1. Price List List (Danh sách Bảng giá định mức)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`: Quyền quản lý duy nhất trên hệ thống. Các role khác bị từ chối `403 FORBIDDEN`.

**Data cần có**
| Trường | Mô tả |
|---|---|
| `name` | Tên định danh bảng giá (ví dụ: "Default price list", "Bảng Giá Q1-2027") |
| `currency` | Đơn vị tiền tệ chuẩn (cố định `VND`) |
| `tax_rate` | Thuế suất VAT định mức (% hiển thị: ví dụ `20%` hoặc `37.5%`) |
| `deposit_rate` | Tỷ lệ đặt cọc định mức (% hiển thị: ví dụ `40%`) |
| `item_count` | Số lượng dòng giá định mức hiện có trong bảng |
| `is_active` | Trạng thái hoạt động (Badge: `Active` hoặc `Inactive` — hệ thống luôn có đúng 1 bảng `Active`) |
| `created_at` | Thời điểm tạo bảng giá (UTC có nhãn) |
| `updated_at` | Thời điểm cập nhật bảng giá lần cuối (UTC có nhãn) |

**Bộ lọc / Tìm kiếm**
- **Tìm kiếm theo tên (`search`)**: Ô tìm kiếm theo tên bảng giá (debounce 300ms)
- **Lọc theo trạng thái (`isActive`)**: Dropdown `All` (tất cả), `Active` (`true`), `Inactive` (`false`)
- **Sắp xếp (`sortBy`)**:
  - `createdAt:desc` (Mặc định — Mới nhất trước)
  - `createdAt:asc` (Cũ nhất trước)
  - `updatedAt:desc` / `updatedAt:asc`
  - `name:asc` / `name:desc`
- **Phân trang chuẩn**: `pageIndex` (từ 1), `pageSize` (mặc định 10, tùy chọn 20, 50), `totalItems`, `totalPages`
- **Đồng bộ URL**: Lưu bộ lọc và phân trang trên query string URL (`?search=&isActive=&sortBy=&pageIndex=`) để khi quay lại từ màn hình chi tiết không mất ngữ cảnh lọc.

**Các nút bấm / Action**
- **[+ Create price list]** — Nút chính ở header: Mở hộp thoại `PriceListFormDialog` (chế độ tạo mới) để nhập tên, tiền tệ, VAT và tỷ lệ cọc.
- **[View] / Bấm vào dòng bảng** — Điều hướng trực tiếp sang màn hình Chi tiết Bảng giá (`PriceListDetailPage`).
- **[Clone]** — Nút trên mỗi dòng: Gọi action nhân bản nhanh (`ClonePriceListButton`), tạo bản sao `[Tên cũ] (Copy)` kèm đầy đủ dòng giá và tự động chuyển hướng sang chi tiết bản sao.
- **[Activate]** — Nút trên mỗi dòng:
  - Chỉ hiển thị với bảng đang `Inactive`. (Bảng đang `Active` ẩn nút này).
  - Trạng thái mờ/disabled kèm tooltip *"Add price lines first"* nếu `itemCount = 0`.
  - Bấm vào mở hộp thoại xác nhận kích hoạt (`ActivatePriceListDialog`).

**Màn hình / Sidebar / Navbar / Event dẫn đến đây**
- Mục **"Price Lists"** trên **Sidebar Admin** (đặt cùng cấp, ngay bên cạnh mục "Invoices", chỉ hiển thị cho `LOGISTICS_MANAGER`).
- Đường dẫn: `/admin/price-lists`.
- Liên kết *"View price lists"* trong `QuotationBanner` từ form Hóa đơn (`InvoiceFormDialog`).

---

## 2. Price List Detail (Chi tiết Bảng giá & Danh sách Dòng định mức)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER` (độc quyền).

**Data cần có**

*Thông tin Header Bảng giá:*
| Trường | Mô tả |
|---|---|
| `name` | Tên bảng giá |
| `currency` | Đơn vị tiền tệ (`VND`) |
| `tax_rate` | Thuế suất VAT (%) |
| `deposit_rate` | Tỷ lệ đặt cọc (%) |
| `is_active` | Trạng thái (`Active` / `Inactive`) |
| `created_at` | Thời điểm tạo (UTC) |
| `updated_at` | Thời điểm cập nhật lần cuối (UTC, dùng làm `lastUpdatedAt` khi sửa header) |
| `created_by_account_id` | Người tạo (nếu null hiển thị "System", có giá trị hiển thị mã định danh tài khoản) |

*Danh sách Dòng giá định mức (PriceListItem):*
| Trường | Mô tả |
|---|---|
| `item_code` | Mã định danh dòng giá (Font monospace: `TRUCK_S`, `FEEDING`, `DISINFECTION`...) |
| `item_name` | Tên hiển thị dòng phí (trở thành mô tả dòng trên hóa đơn) |
| `item_type` | Loại phí (`TRANSPORT_FEE`, `HORSE_SERVICE_FEE`, `HANDLING_FEE`, `COMPLIANCE_FEE`, `EMERGENCY_COST`, `OTHER`) |
| `unit` | Đơn vị tính: `TRIP` (theo chuyến), `HORSE` (theo số ngựa), `HORSE_DAY` (ngựa × ngày) |
| `unit_price` | Đơn giá định mức (Số nguyên VND, hiển thị qua component `MoneyText`) |
| `vehicle_tier` | Phân cấp xe áp dụng: `S`, `M`, `L` hoặc "All tiers" (nếu null) |
| `sort_order` | Thứ tự ưu tiên sắp xếp dòng phí trên hóa đơn |

---

### Phân nhánh hiển thị theo Trạng thái Bảng giá (Full Lock Rule)

#### Trạng thái A: Bảng giá đang Active (`is_active = true` — Chế độ Khóa 100% / Read-only)
*Toàn bộ dữ liệu bảng giá này trở thành Snapshot chuẩn của hệ thống để sinh báo giá và hóa đơn.*

1. **Banner khóa (`PriceListLockedBanner`):**
   - Vị trí: Đặt nổi bật ngay dưới Header card.
   - Nội dung: *"🔒 This price list is active and completely locked. To modify rates, prices or line items, clone it, edit the copy, then activate it."*
   - Tích hợp sẵn nút bấm **`[Clone]`** ngay trên banner.
2. **Thanh tác vụ Header (Action Bar):**
   - **Chỉ hiển thị duy nhất nút:** **`[Clone]`**.
   - **Ẩn hoàn toàn:** Nút `[Edit]` (sửa header), nút `[Activate]`, nút `[+ Add price line]`.
3. **Bảng dòng giá (`PriceListItemsTable`):**
   - Hiển thị danh sách dòng giá ở chế độ **chỉ đọc 100%**.
   - **Ẩn hoàn toàn cột Actions:** Không có nút `[Edit]`, không có nút `[Delete]` trên bất kỳ dòng nào.

#### Trạng thái B: Bảng giá Chưa Active (`is_active = false` — Chế độ Soạn thảo / Draft)
*Bảng giá đang trong quá trình chuẩn bị cấu hình, cho phép chỉnh sửa toàn diện.*

1. **Widget kiểm tra độ phủ Tier (`PriceListTierCoverage`):**
   - Hiển thị trạng thái của 3 phân cấp xe: Chip **Tier S** (`✓`), Chip **Tier M** (`✓`), Chip **Tier L** (`✓/✗`).
   - Cảnh báo trực quan nếu thiếu: *"Missing: required to activate"* (nhắc nhở điều kiện kích hoạt theo BR-011).
2. **Thanh tác vụ Header (Action Bar):**
   - **`[Edit]`**: Mở `PriceListFormDialog` (mode="edit") để sửa tên, thuế VAT, tỷ lệ cọc.
   - **`[Clone]`**: Nhân bản bảng giá này.
   - **`[Activate]`**: Mở `ActivatePriceListDialog` để kích hoạt bảng giá (mờ/disabled nếu thiếu tier hoặc `itemCount = 0`).
   - **`[+ Add price line]`**: Mở `PriceListItemFormDialog` (mode="create") để thêm dòng giá mới.
3. **Bảng dòng giá (`PriceListItemsTable`):**
   - Hiển thị đầy đủ cột **Actions** trên từng dòng:
     - **`[Edit]`**: Mở `PriceListItemFormDialog` (mode="edit") để chỉnh sửa thông tin dòng.
     - **`[Delete]`**: Mở `DeletePriceListItemDialog` để xác nhận xóa dòng giá.

---

## 3. Create / Edit Price List Header Dialog (Hộp thoại Tạo / Sửa Header Bảng giá)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`.

**Loại giao diện:** Modal Dialog (`PriceListFormDialog`).

**Các trường nhập liệu:**
| Trường | Bắt buộc | Quy tắc nhập liệu & Validation | Gợi ý hiển thị |
|---|:---:|---|---|
| `name` | ✅ | Tối đa 200 ký tự, tự động cắt khoảng trắng hai đầu | "Enter price list name (e.g., Bảng Giá Q1-2027)" |
| `currency` | ✅ | Đúng 3 chữ cái in hoa. Mặc định `VND` | Gợi ý dưới ô: *"Only VND price lists can be activated."* |
| `tax_rate` | ✅ | Số từ 0 đến 100, tối đa 2 chữ số thập phân (VAT %) | Gợi ý dưới ô: *"Applies to every invoice except credit notes."* |
| `deposit_rate` | ✅ | Số từ 0 đến 100, tối đa 2 chữ số thập phân (Tỷ lệ cọc %) | Gợi ý dưới ô: *"Deposit = this % of the quotation subtotal."* |

**Cơ chế hoạt động:**
- **Chế độ Tạo mới (`mode="create"`):**
  - Mở từ nút `[+ Create price list]` tại Trang danh sách.
  - Sau khi lưu thành công: Đóng dialog, hiển thị toast thành công và **tự động chuyển hướng sang Trang chi tiết** của bảng giá vừa tạo để tiếp tục nhập các dòng giá.
- **Chế độ Chỉnh sửa (`mode="edit"`):**
  - Mở từ nút `[Edit]` tại Trang chi tiết (chỉ khi bảng `is_active = false`).
  - Gửi kèm `lastUpdatedAt` = `updatedAt` của bảng giá (nguyên văn chuỗi micro-giây) để kiểm tra xung đột phiên bản.
  - Sau khi lưu thành công: Đóng dialog, trang chi tiết tự động làm mới dữ liệu.
- **Xử lý lỗi:**
  - `400 VALIDATION_ERROR`: Hiển thị thông báo lỗi chi tiết dưới từng ô nhập liệu.
  - `409 PRICE_LIST_MODIFIED`: Hiển thị cảnh báo dữ liệu đã bị sửa bởi người khác kèm nút tải lại trang.
  - `422 ACTIVE_PRICELIST_LOCKED`: Thông báo bảng giá vừa bị kích hoạt ở phiên khác, tự động đóng form và khóa màn hình.

---

## 4. Create / Edit Price List Item Dialog (Hộp thoại Thêm / Sửa Dòng giá)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`.

**Loại giao diện:** Modal Dialog (`PriceListItemFormDialog`).

> **Lưu ý:** Form này **CHỈ mở cho bảng giá chưa kích hoạt (`is_active = false`)**. Bảng giá active đã khóa 100% không mở dialog này.

**Các trường nhập liệu:**
| Trường | Bắt buộc | Chế độ Thêm mới | Chế độ Chỉnh sửa | Quy tắc & Giới hạn |
|---|:---:|:---:|:---:|---|
| `item_code` | ✅ | Cho phép nhập | **Chỉ đọc (Read-only)** | `^[A-Z0-9_]{1,50}$`, tự động viết hoa khi gõ, không cho sửa sau khi tạo |
| `item_name` | ✅ | Cho phép nhập | Cho phép sửa | Tối đa 200 ký tự (trở thành mô tả dòng trên hóa đơn) |
| `item_type` | ✅ | Dropdown chọn | Dropdown sửa | `TRANSPORT_FEE`, `HORSE_SERVICE_FEE`, `HANDLING_FEE`, `COMPLIANCE_FEE`, `EMERGENCY_COST`, `OTHER` |
| `unit` | ✅ | Dropdown chọn | Dropdown sửa | `TRIP` (theo chuyến = 1), `HORSE` (= số ngựa), `HORSE_DAY` (= số ngựa × số ngày) |
| `unit_price` | ✅ | Cho phép nhập | Cho phép sửa | Số nguyên VND > 0, tối đa 10,000,000,000 |
| `vehicle_tier`| ❌ | Dropdown chọn | Dropdown sửa | `S`, `M`, `L`, hoặc để trống/All tiers (gửi `null`) |
| `sort_order`  | ❌ | Cho phép nhập | Cho phép sửa | Số nguyên 0 đến 1,000,000 (bỏ trống: tạo mới xếp cuối +10, sửa giữ nguyên) |

**Cơ chế hoạt động:**
- Mở từ nút `[+ Add price line]` (Tạo mới) hoặc nút `[Edit]` trên từng dòng của `PriceListItemsTable`.
- Chế độ sửa gửi kèm `lastUpdatedAt` = `updatedAt` của dòng giá (nguyên văn micro-giây).
- Sau khi lưu thành công: Đóng dialog, hiển thị toast thành công, tự động làm mới trang chi tiết.
- **Xử lý lỗi:**
  - `409 DUPLICATE_ITEM_CODE`: Hiển thị lỗi trùng mã ngay dưới ô `item_code`.
  - `409 PRICE_LIST_ITEM_MODIFIED`: Cảnh báo dòng giá đã bị người khác sửa, yêu cầu tải lại.
  - `422 ACTIVE_PRICELIST_LOCKED`: Thông báo bảng giá vừa bị kích hoạt ở phiên khác, chặn lưu.

---

## 5. Activate Price List Confirmation Dialog (Hộp thoại Xác nhận Kích hoạt Bảng giá)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`.

**Loại giao diện:** Modal Dialog (`ActivatePriceListDialog`).

**Ngữ cảnh kích hoạt:**
- Nút `[Activate]` tại Trang danh sách hoặc Trang chi tiết của bảng giá `Inactive`.

**Nội dung hiển thị:**
- Tiêu đề: **"Activate Price List"**
- Tên bảng giá: Hiển thị tên bảng giá in đậm.
- Thông điệp cảnh báo nghiệp vụ:
  > *"Activate **{name}**? The currently active price list will be deactivated automatically. Invoices created or recalculated from now on will use this list's prices, VAT ({tax_rate}%) and deposit rate ({deposit_rate}%). Invoices already issued keep their snapshot numbers."*
- **Các nút bấm:**
  - `[Cancel]` — Hủy bỏ, đóng hộp thoại.
  - `[Confirm & Activate]` — Xác nhận kích hoạt (Atomic Transaction).

**Xử lý phản hồi & Lỗi trực tiếp trong Dialog:**
- Thành công: Toast *"Price list activated. The previous list was deactivated."*, đóng dialog, làm mới dữ liệu (bảng này chuyển sang `Active`, bảng cũ chuyển sang `Inactive`).
- Các lỗi nghiệp vụ chặn kích hoạt:
  - `422 PRICE_LIST_EMPTY`: *"Cannot activate an empty price list. Please add price lines first."*
  - `422 PRICE_LIST_TIER_MISSING`: *"Cannot activate price list: Missing required vehicle tier lines ({missing_tier}). Tier S, M, and L must all be covered."*
  - `422 PRICE_LIST_CURRENCY_UNSUPPORTED`: *"Only price lists with currency VND can be activated."*
  - `404 PRICE_LIST_NOT_FOUND`: Bảng giá không còn tồn tại.

---

## 6. Delete Price List Item Confirmation Dialog (Hộp thoại Xác nhận Xóa Dòng giá)

**Người được quyền truy cập**
- `LOGISTICS_MANAGER`.

**Loại giao diện:** Modal Dialog (`DeletePriceListItemDialog`).

**Ngữ cảnh kích hoạt:**
- Nút `[Delete]` tại từng dòng của bảng dòng giá trên Trang chi tiết (chỉ xuất hiện khi bảng `is_active = false`).

**Nội dung hiển thị:**
- Tiêu đề: **"Delete Price Line"**
- Thông điệp xác nhận:
  > *"Delete price line **{item_code}** ({item_name})? This action cannot be undone. Invoices already created from this price line retain their snapshot data."*
- **Các nút bấm:**
  - `[Cancel]` — Hủy bỏ.
  - `[Confirm Delete]` — Xác nhận xóa (hiển thị trạng thái đang xử lý).

**Xử lý phản hồi:**
- Thành công: Toast *"Price line deleted successfully."*, đóng dialog, làm mới danh sách dòng giá.
- Lỗi:
  - `422 ACTIVE_PRICELIST_LOCKED`: *"Cannot delete a price line from an active price list."*
  - `404 PRICE_LIST_ITEM_NOT_FOUND`: Coi như đã xóa, làm mới lại danh sách.

---

## 7. Action Nút Nhân bản (`ClonePriceListButton`)

**Vị trí:**
- Xuất hiện tại mỗi dòng ở Trang danh sách bảng giá.
- Xuất hiện trên thanh Action Bar và ngay trên `PriceListLockedBanner` ở Trang chi tiết (cho cả bảng active lẫn inactive).

**Cơ chế hoạt động:**
- Không mở modal xác nhận rườm rà (hành động sao chép an toàn, không phá hủy dữ liệu).
- Khi người dùng bấm `[Clone]`: Nút hiển thị spinner loading.
- Backend tạo bản sao với tên `"{Tên cũ} (Copy)"`, giữ nguyên thuế, cọc, tiền tệ và sao chép toàn bộ dòng giá sang bảng mới với `is_active = false`.
- Thành công: Hiển thị toast *"Copy created. Edit it, then activate."* và **tự động điều hướng sang Trang chi tiết của bản sao vừa tạo** để người dùng thực hiện chỉnh sửa.

---

## 8. Danh mục Badges, Banner và Thành phần UI Đặc thù

| Tên Component | Loại | Vị trí sử dụng | Mô tả & Quy tắc hiển thị |
|---|---|---|---|
| `PriceListStatusBadge` | Badge | Trang danh sách, Header card chi tiết | Hiển thị 2 trạng thái: <br>- `Active`: Màu xanh lục kèm biểu tượng chấm tròn.<br>- `Inactive`: Màu xám trung tính. |
| `PriceListLockedBanner` | Alert Banner | Trang chi tiết khi `is_active = true` | Khung cảnh báo màu vàng/xanh kèm biểu tượng ổ khóa 🔒. Nhắc nhở bảng giá đã bị đóng băng 100%, kèm nút `[Clone]` nhanh. |
| `PriceListTierCoverage` | Status Chips | Trang chi tiết khi `is_active = false` | Hiển thị 3 chip trạng thái cho Tier S, M, L. Chip xanh nếu đã có dòng phí thuộc tier đó; chip cảnh báo đỏ/vàng nếu thiếu tier kèm ghi chú *"Missing: required to activate"*. |
| `MoneyText` | Text Component | Bảng dòng giá, thông tin tài chính | Hiển thị đơn giá số nguyên VND kèm dấu phân cách hàng nghìn (ví dụ: `1,600 VND`), dùng chung với module hóa đơn. |
| `ClonePriceListButton` | Button Component| Danh sách, Chi tiết, Locked Banner | Nút kích hoạt action nhân bản với hiệu ứng loading và tự động chuyển trang. |

