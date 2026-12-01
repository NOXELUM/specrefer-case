# Phân công công việc giao diện người dùng: Bảng giá (Price List, Flow 6)

> **Đây là màn hình mới** (feature `price-list`) cộng vài chỉnh sửa nhỏ trên màn hóa đơn đã làm.
> **Nguồn:** `business/price-list.md` (tổng hợp, mới nhất 04/11/2026), `use-case/use-case-details/flow6/UC-78-manage-price-list.md`, `UC-79-manage-price-list-item.md`, `api-contract/flow6.md` (IV1, IV2, IV3, R28, R30), `business/quotation.md`, DB V10 (`dbdiagram/racehorse_transport_physical_erd_final_v10.dbml`: `PriceList`, `PriceListItem`, `Invoice.tax_rate`, `InvoiceItem.price_list_item_id`).
> **Khi UC hoặc screen khác `business/price-list.md` thì FE bám `price-list.md`** (nó ghi rõ các chỗ triển khai khác văn bản UC ở mục 1.1).
> **Đối chiếu code FE ngày 05/11/2026** (`NEW_PROJECT/src`): các việc 04/11 (`RoutePlanCancelled`, `submittedForReviewAt`, `plannedStartAt`, thứ tự `dueDate` R30) **đã có trong code, không làm lại**. Xem mục 3.

---

## Mục lục

**Đọc trước**

- [1. Ai làm gì](#ai-lam-gi): bảng tóm tắt 3 người, số task, thư mục.
- [2. Tra cứu theo API](#theo-api): 10 endpoint, task nào gọi.
- [3. Điều cần biết trước khi code](#can-biet): nghiệp vụ, quy tắc khóa, lệch UC, việc đã làm.

**Việc của từng người**

- [4. Khuyên (K-01 → K-02)](#khuyen): trang danh sách (kèm route và menu), xóa dòng giá.
  - [K-01](#k-01) Trang danh sách bảng giá (kèm route, menu sidebar, service và hook của danh sách)
  - [K-02](#k-02) Xóa dòng giá (kèm service và hook xóa)
- [5. Uyên (U-01 → U-04)](#uyen): kiểu dữ liệu bảng giá và dòng giá, trang chi tiết (ráp các phần của người khác), form thêm và sửa dòng, bảng dòng giá.
  - [U-01](#u-01) Kiểu, hằng, service và hook của chi tiết bảng giá, mock
  - [U-02](#u-02) Trang chi tiết bảng giá (khung, header, banner khóa, ráp bảng dòng giá và các hộp thoại)
  - [U-03](#u-03) Form thêm và sửa dòng giá (kèm service và hook thêm, sửa)
  - [U-04](#u-04) Bảng dòng giá (DataTable, chỉ hiển thị, không gọi API)
- [6. Dương (D-01 → D-04)](#duong): form header, kích hoạt và nhân bản (kèm service và hook), chỉnh màn hóa đơn, kiểm thử liền mạch.
  - [D-01](#d-01) Form tạo và sửa bảng giá
  - [D-02](#d-02) Kích hoạt và nhân bản
  - [D-03](#d-03) Màn hóa đơn: lỗi mới, VAT theo bảng giá
  - [D-04](#d-04) Kiểm thử liền mạch bảng giá → hóa đơn

**Giao diện đề xuất và triển khai**

- [7. Giao diện đề xuất](#giao-dien): 3 khung ASCII.
- [8. Thứ tự triển khai](#thu-tu): 3 giai đoạn, điểm nối giữa ba người.
- [9. Điểm còn mở](#diem-mo): chỗ cần BE hoặc BA chốt.

---

<a id="ai-lam-gi"></a>

## 1. Ai làm gì

**Tên feature: `price-list`**, thư mục `src/features/price-list/` (kebab-case như `invoice`, `claim`). Cả ba người cùng làm trong thư mục này, **mỗi người file riêng**. Riêng phần chỉnh màn hóa đơn của Dương nằm ở `src/features/invoice/` có sẵn.

| Người      | Task            | Thư mục / file chính                                                                                                                                                                                                                                  | Trọng tâm                                                                                                   |
| ---------- | --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| **Khuyên** | 2 (K-01 → K-02) | `features/price-list/`: `list.schemas.ts`, `services/list.ts`, `services/item-delete.ts`, `hooks/` (danh sách, xóa dòng), `routes.tsx`, trang danh sách, hộp xóa dòng; `app/router.tsx`, `app/route-config.ts`, `AdminSidebar.tsx`                    | Trang danh sách (lọc, tìm kiếm, phân trang) kèm route và menu, xóa dòng giá                                 |
| **Uyên**   | 4 (U-01 → U-04) | `types.ts`, `schemas.ts`, `constants.ts`, `services/detail.ts`, `services/item.ts`, `hooks/` (chi tiết, thêm và sửa dòng), `pages/PriceListDetailPage.tsx` kèm route của nó, components chi tiết, form dòng giá, `components/PriceListItemsTable.tsx` | Kiểu dữ liệu bảng giá và dòng giá, trang chi tiết (ráp các hộp thoại), bảng dòng giá, form thêm và sửa dòng |
| **Dương**  | 4 (D-01 → D-04) | `header.constants.ts`, `header.schemas.ts`, `services/header.ts`, `hooks/usePriceListHeaderMutations.ts`, components form header, kích hoạt, nhân bản; `features/invoice/` (sửa nhỏ)                                                                  | Tạo và sửa header, kích hoạt, nhân bản, chỉnh màn hóa đơn cho khớp bảng giá, kiểm thử liền mạch             |

**Nguyên tắc chia (giống Phần 2 của `flow6-frontend-task-assignment.md`):**

1. **Ai làm trang nào thì tự thêm route của trang đó, không có trang rỗng.** Khuyên thêm route `/admin/price-lists`, `ROLE_ROUTES.priceLists`, tiêu đề header và mục menu sidebar; Uyên thêm route `/admin/price-lists/:priceListId`, hàm `priceListDetail(id)` và tiêu đề header. Hai người cùng thêm dòng vào `routes.tsx`, `route-config.ts` nên khi gộp mã có thể xung đột vài dòng, người gộp xử lý.
2. **Ai làm màn nào thì tự viết lớp dữ liệu cho endpoint của màn đó** (schema zod, service, hook, mock). Không viết hộ nhau, không gọi thẳng thư viện HTTP (dùng client HTTP chung của app như các feature khác). Endpoint nào thuộc ai: xem [mục 2](#theo-api).
3. **Không có file dùng chung nào, nên không ai phải chờ ai để bắt đầu.**
   - **Kiểu và schema:** mỗi người tự khai báo schema cho phần response mình dùng (zod bỏ qua field thừa). Ví dụ Dương chỉ cần header của bảng giá, không cần `items[]`, nên tự viết `PriceListHeader` trong `header.schemas.ts`, không import kiểu của Uyên.
   - **Query key:** quy ước chung, **không cần file**: mọi query key bắt đầu bằng `"price-lists"` (danh sách: `["price-lists", "list", params]`, chi tiết: `["price-lists", "detail", id]`), và **mọi mutation sau khi thành công đều `invalidateQueries({ queryKey: ["price-lists"] })`** (làm mới cả danh sách lẫn chi tiết, đơn giản, thừa một request vẫn chấp nhận được). Mọi query đặt `refetchOnWindowFocus: false`.
   - **Xử lý lỗi cũng tự viết, không dùng chung:** mỗi người tự viết lớp lỗi và hàm lấy thông báo cho phần của mình (mẫu `claim/errors.ts`: lớp mang `errorCode`, `backendMessage`, `errors[]`), chỉ cần những mã lỗi mà màn của mình gặp (bảng ở [3.5](#ma-loi)). **Cứ để trùng, không cần thống nhất tên hay chờ nhau**: khi gộp mã, phần trùng (lớp lỗi, schema header, hằng) được gom về một mục service.
   - Hằng chỉ một người dùng thì để trong file của người đó (hằng dòng giá ở `constants.ts` của Uyên, hằng form header ở `header.constants.ts` của Dương).
4. **Service chia thành các file theo chủ** trong `services/` (`list.ts`, `item-delete.ts`, `detail.ts`, `item.ts`, `header.ts`), hook cũng vậy; **không tạo `index.ts` tổng** để ba người không sửa chung một file. Import theo đường dẫn file. (Các feature cũ dùng một `services.ts`; ở đây tách để tránh xung đột khi gộp mã.)
5. **Mỗi người sở hữu các component của mình** (danh sách ở mục 4, 5, 6). Dùng component của người khác chỉ qua tên export đã đóng băng ở [mục 8](#thu-tu). **Chỗ nào gắn vào phần của người khác thì ghi ở cả hai phía**: trong task của bên cung cấp (dòng "Điểm nối") và trong task của bên gắn, kèm bảng tổng hợp ở [mục 8](#diem-noi). Muốn đổi props thì báo người kia trước.
6. **Dương sửa `features/invoice/`** (phần chỉnh màn hóa đơn, task D-03). Uyên và Khuyên không sửa gì ở đó.
7. Hiển thị tiền dùng lại `MoneyText` có sẵn ở `features/invoice/components` (chỉ import, không sửa). Hiển thị giờ dùng `shared/utils/datetime.ts` (UTC có nhãn, theo `api-contract/datetime-utc-convention.md`).

Cây thư mục:

```text
src/features/price-list/
  types.ts  schemas.ts  constants.ts                                        # Uyên (U-01)
  routes.tsx                                                                # Khuyên (K-01) và Uyên (U-02), mỗi người thêm route trang của mình
  list.schemas.ts  services/list.ts  hooks/usePriceLists.ts  mocks/summaries.ts          # Khuyên (K-01)
  services/item-delete.ts  hooks/useDeletePriceListItem.ts                               # Khuyên (K-02)
  services/detail.ts  hooks/usePriceListDetail.ts  mocks/details.ts                      # Uyên (U-01)
  services/item.ts  hooks/usePriceListItemMutations.ts                                   # Uyên (U-03)
  header.constants.ts  header.schemas.ts  services/header.ts
             hooks/usePriceListHeaderMutations.ts                                        # Dương (D-01, D-02)
  pages/PriceListListPage.tsx                                               # Khuyên
  pages/PriceListDetailPage.tsx                                             # Uyên
  components/PriceListTable.tsx  PriceListFilters.tsx  PriceListStatusBadge.tsx          # Khuyên (K-01)
  components/DeletePriceListItemDialog.tsx                                               # Khuyên (K-02)
  components/PriceListItemsTable.tsx                                                     # Uyên (U-04)
  components/PriceListHeaderCard.tsx  PriceListLockedBanner.tsx
             PriceListTierCoverage.tsx  PriceListItemFormDialog.tsx                      # Uyên
  components/PriceListFormDialog.tsx  ActivatePriceListDialog.tsx  ClonePriceListButton.tsx   # Dương
```

---

<a id="theo-api"></a>

## 2. Tra cứu theo API

Base path `/api/v1/price-lists`, chỉ `LOGISTICS_MANAGER`. **Mỗi endpoint do người làm màn dùng nó tự viết service và hook** (cột Task).

| #   | Method & Path                             | Việc                          | Màn dùng                                               | Task (service + hook · màn)       |
| --- | ----------------------------------------- | ----------------------------- | ------------------------------------------------------ | --------------------------------- |
| 1   | `GET /price-lists`                        | Danh sách (lọc, tìm, sắp xếp) | Trang danh sách                                        | K-01                              |
| 2   | `GET /price-lists/{id}`                   | Chi tiết kèm `items[]`        | Trang chi tiết                                         | U-01 (service, hook) · U-02 (màn) |
| 3   | `POST /price-lists`                       | Tạo (không active, rỗng)      | Form header                                            | D-01                              |
| 4   | `PUT /price-lists/{id}`                   | Sửa header (bảng chưa active) | Form header                                            | D-01                              |
| 5   | `POST /price-lists/{id}/activate`         | Kích hoạt                     | Dialog kích hoạt (danh sách, chi tiết)                 | D-02                              |
| 6   | `POST /price-lists/{id}/clone`            | Nhân bản                      | Nút nhân bản (danh sách, chi tiết)                     | D-02                              |
| 7   | `GET /price-lists/{id}/items`             | Danh sách dòng giá            | **Không gọi, không viết service**: dùng `items[]` của #2 | không ai                           |
| 8   | `POST /price-lists/{id}/items`            | Thêm dòng                     | Form dòng giá                                          | U-03                              |
| 9   | `PUT /price-lists/{id}/items/{itemId}`    | Sửa dòng                      | Form dòng giá                                          | U-03                              |
| 10  | `DELETE /price-lists/{id}/items/{itemId}` | Xóa dòng                      | Hộp xác nhận xóa                                       | K-02                              |

API hóa đơn **không đổi route, JSON** nhưng giá trị đổi theo bảng active: `GET /bookings/{id}/invoices/suggestion` (IV1), `POST /bookings/{id}/invoices` (IV2), `PUT /invoices/{id}` (IV3), `GET /invoices/{id}` (IV6). Việc FE nằm ở [D-03](#d-03).

---

<a id="can-biet"></a>

## 3. Điều cần biết trước khi code

### 3.1. Nghiệp vụ trong 10 dòng

1. Một `PriceList` (tên, tiền tệ, VAT %, tỷ lệ cọc %, cờ `isActive`) có nhiều `PriceListItem` (dòng giá). Bảng khởi tạo "Default price list" có 11 dòng (VND, VAT 20%, cọc 40%, active).
2. **Luôn đúng một bảng active.** Hóa đơn `QUOTATION`, `DEPOSIT`, `FINAL` lấy dòng phí, VAT và % cọc từ bảng active. Hóa đơn đã lưu giữ nguyên (snapshot).
3. Luồng: **Tạo** (rỗng, chưa active) → **thêm dòng** → **Kích hoạt** → bảng cũ tự tắt.
4. Điều kiện kích hoạt: có ít nhất 1 dòng, đủ dòng cho cả **tier S, M, L**, và `currency = VND`.
5. **Bảng active bị khóa 100%**: không sửa header, không thêm, không sửa, không xóa dòng giá (toàn bộ chỉ đọc). Thay đổi: **Nhân bản → sửa bản sao → Kích hoạt**.
6. Không có nút "vô hiệu hóa". Muốn tắt bảng active thì kích hoạt bảng khác.
7. `unit` chỉ nhận `TRIP` (số lượng 1), `HORSE` (= số ngựa), `HORSE_DAY` (= số ngựa × số ngày). `vehicleTier` S: 1–3 ngựa, M: 4–6, L: 7–9; để trống = áp dụng mọi tier.
8. `itemCode` unique trong một bảng, **không đổi được** sau khi tạo.
9. Mỗi thay đổi BE ghi `CatalogAuditLog` nhưng **chưa có API đọc** → không làm màn lịch sử.
10. Rate limit: 30 request/phút/người cho API bảng giá, 60 request/phút/người cho API dòng giá. Vượt thì `429 TOO_MANY_REQUESTS` kèm header `Retry-After`.

### 3.2. Quy ước kỹ thuật

| Mã   | Điều cần biết                                                                                                                                                                                                                                                     | FE xử lý                                                                                                                 |
| ---- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| A-01 | **`lastUpdatedAt` so ở độ chính xác micro giây.** `Date` của JS chỉ giữ mili giây; nếu FE parse `updatedAt` thành `Date` rồi gửi lại thì mất phần micro và BE luôn trả `409 *_MODIFIED`.                                                                          | Giữ `updatedAt` là **chuỗi nguyên văn** BE trả (zod `z.string()`, không `transform` sang `Date`). Gửi lại đúng chuỗi đó. |
| A-02 | Hai version độc lập: `PriceList.updatedAt` cho `PUT /price-lists/{id}`; `PriceListItem.updatedAt` cho `PUT .../items/{itemId}`. Chưa rõ thêm, sửa dòng có đổi `PriceList.updatedAt` hay không.                                                                    | Sau mọi thao tác dòng giá, **tải lại chi tiết** (invalidate), không tự vá cache.                                         |
| A-03 | Envelope mọi response: `{ isSuccess, code, errorCode?, message, errors?, value, traceId, timestamp }`. JSON camelCase. `errors[]` là `{ field, message }`.                                                                                                        | Xử lý lỗi theo `errorCode`, không rẽ nhánh theo HTTP status (như mọi flow trước).                                        |
| A-04 | Tiền là số nguyên VND. `taxRate`, `depositRate` là phần trăm có thể lẻ (`20`, `37.5`); BE trả dạng `20.00`.                                                                                                                                                       | Zod dùng `z.number()` (không `.int()`) cho hai tỷ lệ; `unitPrice` là số nguyên.                                          |
| A-05 | `itemType` chỉ nhận chuỗi `TRANSPORT_FEE`, `HORSE_SERVICE_FEE`, `HANDLING_FEE`, `COMPLIANCE_FEE`, `EMERGENCY_COST`, `OTHER` (không nhận số). `unit`: `TRIP`, `HORSE`, `HORSE_DAY`. `vehicleTier`: `S`, `M`, `L` hoặc `null`.                                      | Khai báo một lần trong `constants.ts` (U-01), mọi form dùng chung.                                                       |
| A-06 | `itemCode` chỉ `A-Z`, `0-9`, `_`, 1–50 ký tự, **không chấp nhận chữ thường**.                                                                                                                                                                                     | Ô nhập tự viết hoa khi gõ; zod kiểm `^[A-Z0-9_]{1,50}$`.                                                                 |
| A-07 | UC dùng tên cột DB (`tax_rate`, `item_code`…); contract dùng camelCase.                                                                                                                                                                                           | FE dùng camelCase của contract.                                                                                          |
| A-08 | Văn bản UC viết `item_name` tiếng Việt; dữ liệu khởi tạo là tiếng Anh ("Base vehicle fare, Tier S"). `itemName` thành mô tả của dòng hóa đơn.                                                                                                                     | FE hiển thị nguyên giá trị BE trả. Giao diện dùng tiếng Anh như các màn hiện có.                                         |
| A-09 | Hiển thị giờ (`createdAt`, `updatedAt`) theo quy ước UTC của BE.                                                                                                                                                                                                  | Dùng `shared/utils/datetime.ts`, có nhãn UTC.                                                                            |
| A-10 | FE **không tự kiểm** quy tắc nghiệp vụ nặng (đủ tier, VND, khóa bảng active, trùng mã). Chỉ validate dạng dữ liệu rồi hiển thị `errorCode`, `message`, `errors[]` của BE. Được phép **gợi ý** UX (nút Kích hoạt mờ khi `itemCount = 0`, chip tier), BE vẫn quyết. | Như cột trái.                                                                                                            |

### 3.3. Lệch giữa UC và triển khai (đã chốt trong `price-list.md` mục 1.1)

| UC ghi                                                        | Triển khai (FE làm theo)                                                                                                                                                                                       |
| ------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `item_code` chuẩn có 8 mã                                     | 11 mã (thêm `COMPLIANCE_FILING`, `CLINICAL_CHECK`, `INSURANCE`).                                                                                                                                               |
| Không nhắc `sort_order`                                       | Có `sortOrder` (0–1.000.000) giữ thứ tự dòng phí trên hóa đơn. Bỏ trống khi thêm thì BE xếp cuối (cách dòng cuối 10).                                                                                          |
| "Kích hoạt / vô hiệu hóa"                                     | **Chỉ có kích hoạt.** Không làm nút vô hiệu hóa.                                                                                                                                                               |
| Kích hoạt chỉ cần có ít nhất một dòng                         | Cần thêm đủ tier S, M, L và `currency = VND`.                                                                                                                                                                  |
| `unit` là chuỗi tự do                                         | Chỉ `TRIP`, `HORSE`, `HORSE_DAY` (dropdown, không cho gõ tự do).                                                                                                                                               |
| QUOTATION tự sinh khi duyệt booking, read-only (UC-67, UC-78) | Form hóa đơn hiện tại **giữ nguyên**: chọn loại `QUOTATION` thì gọi IV1 gợi ý dòng phí từ bảng active (chỉ đọc), rồi `POST` không gửi `items`. Chỉ khác là nguồn giá nay là bảng active thay vì cấu hình cứng. |

### 3.4. Đã làm, không làm lại (đối chiếu code FE 05/11/2026)

Bốn việc trong `api-contract/be-thay-doi-04-11-cho-fe.md` đã có trong code: sự kiện `RoutePlanCancelled` (`shared/realtime/hub.ts`, `RealtimeProvider.tsx`), `submittedForReviewAt` (`route-plan`, `route-view`), kiểm `plannedStartAt` (`transport-plan/schedule-validation.ts`, `services.ts`), thứ tự `dueDate` của hóa đơn (`dueDateOrderBounds` trong `invoice/utils.ts`, dùng ở `InvoiceFormDialog.tsx`). Sáu lỗi FE ở mục 3 của file đó là việc riêng, không thuộc đợt này.

Màn hóa đơn cũng đã **đọc `pricing.taxRatePercent` và `pricing.depositRatePercent` từ IV1** (`InvoicePricing` trong `invoice/types.ts`), nên phần lớn đã khớp bảng giá. Việc còn lại ở [D-03](#d-03) là nhỏ.

### 3.5. Mã lỗi BE trả về và gợi ý thông báo

**Không có file lỗi dùng chung.** Mỗi người tự viết xử lý lỗi cho phần của mình theo mẫu `claim/errors.ts` (lớp lỗi mang `errorCode`, `backendMessage`, `errors[]`, kèm hàm lấy thông báo) và chỉ cần những mã mà màn của mình có thể gặp. Bảng này chỉ là tham chiếu chung. Với `429` đọc header `Retry-After` nếu client HTTP cho phép, không thì dùng thông báo chung.

<a id="ma-loi"></a>

| HTTP | `errorCode`                       | Khi nào                                                 | Gợi ý thông báo (tiếng Anh)                                                |
| ---- | --------------------------------- | ------------------------------------------------------- | -------------------------------------------------------------------------- |
| 400  | `VALIDATION_ERROR`                | Sai dữ liệu, kèm `errors[]` theo field                  | Hiện dưới từng ô theo `errors[].field`                                     |
| 401  | `UNAUTHORIZED`                    | Hết phiên                                               | Xử lý chung của app                                                        |
| 403  | `FORBIDDEN`                       | Không phải LM                                           | Xử lý chung (trang forbidden)                                              |
| 404  | `PRICE_LIST_NOT_FOUND`            | Bảng không tồn tại                                      | "This price list no longer exists."                                        |
| 404  | `PRICE_LIST_ITEM_NOT_FOUND`       | Dòng không tồn tại trong bảng đó                        | "This price line no longer exists."                                        |
| 409  | `PRICE_LIST_MODIFIED`             | `lastUpdatedAt` của bảng cũ                             | "This price list was changed by someone else. Reload and try again."       |
| 409  | `PRICE_LIST_ITEM_MODIFIED`        | `lastUpdatedAt` của dòng cũ                             | "This price line was changed by someone else. Reload and try again."       |
| 409  | `DUPLICATE_ITEM_CODE`             | Trùng `itemCode` trong cùng bảng                        | "This item code already exists in this price list."                        |
| 422  | `ACTIVE_PRICELIST_LOCKED`         | Sửa, thêm, xóa ngoài phần được phép trên bảng active    | "The active price list is locked. Clone it, edit the copy, then activate." |
| 422  | `PRICE_LIST_EMPTY`                | Kích hoạt bảng không có dòng                            | "Add at least one price line before activating."                           |
| 422  | `PRICE_LIST_TIER_MISSING`         | Kích hoạt thiếu tier, hoặc sửa bảng active làm mất tier | Ưu tiên `message` của BE (nêu tier thiếu)                                  |
| 422  | `PRICE_LIST_CURRENCY_UNSUPPORTED` | Kích hoạt bảng không phải VND                           | "Only VND price lists can be activated."                                   |
| 429  | `TOO_MANY_REQUESTS`               | Vượt giới hạn tần suất                                  | "Too many requests. Try again in a few seconds."                           |

Thứ tự lấy thông báo: bảng trên trước, rồi `backendMessage`, rồi câu mặc định. Riêng `PRICE_LIST_TIER_MISSING` ưu tiên `backendMessage` vì nó nêu tier cụ thể.

---

<a id="khuyen"></a>

## 4. Khuyên (K-01 → K-02)

<a id="k-01"></a>

### K-01 · Trang danh sách bảng giá

- **API:** `GET /price-lists`. UC-78 bước 1.
- **File:** `pages/PriceListListPage.tsx`, `components/PriceListTable.tsx`, `PriceListFilters.tsx`, `PriceListStatusBadge.tsx` (badge `Active` hoặc `Inactive`, chỉ dùng ở danh sách).
- **Lớp dữ liệu (tự viết):** `list.schemas.ts` (`PriceListSummary`: `priceListId`, `name`, `currency`, `taxRate`, `depositRate`, `isActive`, `itemCount`, `createdAt`, `updatedAt`; tham số `search`, `isActive`, `sortBy`, `pageIndex`, `pageSize`; danh sách giá trị `sortBy` hợp lệ), `services/list.ts` (`getPriceLists`), `hooks/usePriceLists.ts` (`usePriceLists(params)`), `mocks/summaries.ts` (vài bảng mẫu, có một bảng active). `updatedAt` giữ chuỗi nguyên văn (A-01).
- **Route, tiêu đề, menu (tự thêm, không dùng trang rỗng):** `features/price-list/routes.tsx` thêm `/admin/price-lists` (theo mẫu `claim/routes.tsx`, bọc `ProtectedRoute` với `LOGISTICS_MANAGER_READ.anyRole` và `AdminLayout`, trang tải lười `lazy`), `app/router.tsx` thêm `...priceListRoutes`; `app/route-config.ts` thêm `ROLE_ROUTES.priceLists = "/admin/price-lists"` và tiêu đề header `PRICE LISTS` cạnh các dòng của `invoices`; `shared/components/AdminSidebar.tsx` thêm mục **"Price Lists"** (icon ví dụ `Tags` hoặc `ReceiptText` của lucide) cho Logistics Manager. **Đã chốt (05/11): đặt cùng cấp, ngay cạnh "Invoices"** ([O-03](#diem-mo)); UC ghi "Settings → Price Lists" nhưng sidebar hiện là danh sách phẳng. Phân quyền: chỉ LM thấy menu; role khác vào thẳng URL thì ra trang forbidden của app (BE cũng trả `403`).
- **Điểm nối về route (báo Uyên và Dương):** Khuyên khai báo `ROLE_ROUTES.priceLists`; Uyên dùng cho link "← Price Lists" ở trang chi tiết, Dương dùng cho link ở `QuotationBanner` (D-03 việc 6). Ngược lại, Khuyên điều hướng sang chi tiết bằng `priceListDetail(id)` do **Uyên** khai báo ở U-02; nếu chưa có thì tạm nối chuỗi `/admin/price-lists/${id}` rồi thay khi gộp mã.
- **Việc:**
  1. Bảng cột: **Name**, **Currency**, **VAT** (`taxRate`, hiển thị "20%" hoặc "37.5%"), **Deposit** (`depositRate`), **Items** (`itemCount`), **Status** (badge `Active` hoặc `Inactive`), **Created (UTC)**, **Updated (UTC)**.
  2. Bộ lọc: ô tìm theo tên (`search`, debounce khoảng 300 ms), chọn trạng thái (`All`, `Active`, `Inactive` → `isActive` bỏ trống, `true`, `false`), chọn sắp xếp (`createdAt:desc` mặc định, `createdAt:asc`, `updatedAt:desc|asc`, `name:asc|desc`), phân trang (`pageIndex` từ 1, `pageSize` mặc định 10, trong khoảng 1–100).
  3. Nút **Create price list** ở đầu trang → mở `PriceListFormDialog` của Dương ([D-01](#d-01)); tạo xong chuyển sang `priceListDetail(newId)`.
  4. Hành động mỗi dòng: **View** (→ chi tiết), **Clone** (dùng `ClonePriceListButton` của Dương), **Activate** (chỉ hiện khi `isActive = false`, mở `ActivatePriceListDialog` của Dương). Bấm vào dòng cũng mở chi tiết.
  5. Dòng đang active nổi bật bằng badge; nút Activate mờ khi `itemCount = 0` với chú thích "Add price lines first" (chỉ là gợi ý, BE vẫn kiểm).
  6. Trạng thái rỗng, đang tải, lỗi theo mẫu các trang danh sách hiện có (`LoadingState`, thành phần lỗi chung).
  7. Lưu bộ lọc trên URL (`?search=&isActive=&sortBy=&pageIndex=`) để quay lại từ chi tiết không mất bộ lọc, như các trang danh sách khác của FE.
- **Điểm nối, Khuyên gắn 3 thứ của Dương vào trang này** (props chi tiết ở [mục 8](#diem-noi)):
  - Nút **Create price list** → `PriceListFormDialog` (`mode="create"`). `onSaved(priceList)` → chuyển sang `priceListDetail(priceList.priceListId)`.
  - Mỗi dòng → `ClonePriceListButton`. `onCloned(newPriceList)` → chuyển sang chi tiết bản sao.
  - Mỗi dòng chưa active → `ActivatePriceListDialog`. `onActivated` → đóng hộp, không cần làm gì thêm (danh sách tự làm mới).
  - Dialog đưa `PriceListSummary` của Khuyên vào prop `priceList`: các field phải đủ `priceListId`, `name`, `currency`, `taxRate`, `depositRate`, `isActive`, `updatedAt` (chuỗi nguyên văn).
  - Chờ Dương xong thì dựng nút giữ chỗ với đúng tên export.

<a id="k-02"></a>

### K-02 · Xóa dòng giá

- **API:** `DELETE /price-lists/{id}/items/{itemId}`. UC-79 ALT-02.
- **File:** `components/DeletePriceListItemDialog.tsx`, `services/item-delete.ts` (`deletePriceListItem`), `hooks/useDeletePriceListItem.ts`. Hook thành công thì invalidate prefix `["price-lists"]` (quy ước ở mục 1). Lỗi API xử lý bằng lớp lỗi tự viết trong file của mình (bảng mã lỗi ở [3.5](#ma-loi)).
- **Props đã đóng băng:** `priceListId`, `item` (`priceListItemId`, `itemCode`), `open`, `onOpenChange`, `onDeleted()`.
- **Việc:**
  1. Hộp xác nhận: "Delete price line `TRUCK_S`? This cannot be undone." Có ghi chú "Invoices already created from this line keep their data."
  2. Hộp thoại không tự kiểm trạng thái bảng giá: bảng dòng giá ([U-04](#u-04), của Uyên) đã **ẩn nút Delete khi bảng active**.
  3. Lỗi: `ACTIVE_PRICELIST_LOCKED` (bảng vừa được kích hoạt ở tab khác) → thông báo rồi gọi `onDeleted()`; `PRICE_LIST_ITEM_NOT_FOUND` → coi như đã xóa, cũng gọi `onDeleted()`.
  4. Thành công: toast "Price line deleted", gọi `onDeleted()`. Danh sách và chi tiết tự làm mới nhờ invalidate prefix.
- **Điểm nối (báo Uyên):** **Uyên** mở hộp thoại này từ `onDelete(item)` của bảng dòng giá ([U-04](#u-04)) trên trang chi tiết ([U-02](#u-02)), truyền `priceListId` và `item`. Khuyên giữ đúng props đã đóng băng ở trên; muốn đổi thì báo Uyên.

---

<a id="uyen"></a>

## 5. Uyên (U-01 → U-04)

<a id="u-01"></a>

### U-01 · Kiểu, hằng, service và hook của chi tiết bảng giá

- **API:** `GET /price-lists/{priceListId}` (#2).
- **File:** `types.ts`, `schemas.ts`, `constants.ts`, `services/detail.ts`, `hooks/usePriceListDetail.ts`, `mocks/details.ts`. Chỉ Uyên dùng các file này (Dương và Khuyên tự khai báo schema riêng). Lỗi API xử lý bằng lớp lỗi tự viết trong file của mình (mẫu `claim/errors.ts`, bảng mã lỗi ở [3.5](#ma-loi)); query key theo quy ước `["price-lists", "detail", id]`.
- **Việc:**
  1. **`constants.ts`:** các mảng `PRICE_LIST_ITEM_TYPES`, `PRICE_LIST_UNITS`, `PRICE_LIST_TIERS` kèm nhãn hiển thị (ví dụ `TRIP` = "Per trip", `HORSE` = "Per horse", `HORSE_DAY` = "Per horse per day", tier `S` = "S (1–3 horses)", `M` = "M (4–6 horses)", `L` = "L (7–9 horses)"); `PRICE_LIST_ITEM_LIMITS` (`itemCode` regex `^[A-Z0-9_]{1,50}$`; `itemName` ≤ 200; `unitPrice` 1 đến 10.000.000.000, số nguyên; `sortOrder` 0 đến 1.000.000). Hằng của form header (tên, tỷ lệ, tiền tệ) **không nằm ở đây**, Dương tự để ở `header.constants.ts`.
  2. **`types.ts` và `schemas.ts`:** `PriceListItem` (`priceListItemId`, `priceListId`, `itemCode`, `itemName`, `itemType`, `unit`, `unitPrice`, `vehicleTier` nullable, `sortOrder`, `createdAt`, `updatedAt`); `PriceListDetail` (`priceListId`, `name`, `currency`, `taxRate`, `depositRate`, `isActive`, `createdAt`, `updatedAt`, `createdByAccountId`, `updatedByAccountId` nullable, `items[]`); kiểu request thêm và sửa dòng giá. **`updatedAt` giữ chuỗi nguyên văn (A-01).** Zod: hai tỷ lệ dùng `z.number()` (không `.int()`), `unitPrice` là số nguyên (A-04).
  3. **`services/detail.ts` và `hooks/usePriceListDetail.ts`:** `getPriceList(id)` và `usePriceList(id)`.
  4. **`mocks/details.ts`:** bảng mặc định 11 dòng (xem `price-list.md` mục 5.4) và một bảng chưa active, để Dương và Khuyên dựng giao diện khi API chưa sẵn sàng.

<a id="u-02"></a>

### U-02 · Trang chi tiết bảng giá (khung, header, banner khóa)

- **API:** `GET /price-lists/{priceListId}`. UC-78 và UC-79 (màn "PriceList Detail").
- **File:** `pages/PriceListDetailPage.tsx`, `components/PriceListHeaderCard.tsx`, `PriceListLockedBanner.tsx`, `PriceListTierCoverage.tsx`.
- **Route, tiêu đề (tự thêm, không dùng trang rỗng):** `routes.tsx` thêm `/admin/price-lists/:priceListId` (bọc giống trang danh sách, `lazy`); `app/route-config.ts` thêm hàm `priceListDetail(priceListId)` (cùng kiểu `invoiceDetail`) và tiêu đề header `PRICE LIST DETAILS`. **Không thêm mục sidebar** cho trang chi tiết. Uyên khai báo `priceListDetail(id)` để Khuyên dùng khi điều hướng; link "← Price Lists" dùng `ROLE_ROUTES.priceLists` của Khuyên (chưa có thì tạm nối chuỗi `/admin/price-lists`).
- **Việc:**
  1. **Header card:** `name`, `currency`, VAT, Deposit, badge trạng thái `Active` hoặc `Inactive` (tự dựng bằng `Badge` có sẵn, không import của Khuyên), `createdAt`, `updatedAt` (UTC có nhãn). `createdByAccountId` là `null` với bảng khởi tạo → hiện "System"; có giá trị thì **không hiện UUID thô** (chưa có API tra tên).
  2. **Thanh hành động** (nằm trên header card):
     - Bảng **chưa active**: **Edit** (mở `PriceListFormDialog` mode `edit` của Dương), **Activate** (mở `ActivatePriceListDialog`), **Clone**, **Add price line** ([U-03](#u-03)).
     - Bảng **đang active**: chỉ **Clone**. Ẩn Edit header, Activate, Add price line, và ẩn toàn bộ Edit/Delete trên từng dòng giá. Hiện `PriceListLockedBanner`.
  3. **`PriceListLockedBanner`** (khi `isActive`): "This price list is active and completely locked. To modify rates, prices or line items, clone it, edit the copy, then activate it." Có nút Clone.
  4. **`PriceListTierCoverage`**: ba chip S, M, L cho biết bảng có dòng thuộc tier đó chưa (tính từ `items[]`). Chip thiếu hiện cảnh báo "Missing: required to activate". **Chỉ là gợi ý UX**, BE mới quyết (A-10). Chỉ hiện với bảng chưa active.
  5. Xử lý `404 PRICE_LIST_NOT_FOUND`: trang "không tìm thấy" kèm nút về danh sách.
  6. Truyền `updatedAt` hiện tại của bảng cho `PriceListFormDialog` làm `lastUpdatedAt` (nguyên văn, A-01).
  7. **Bảng dòng giá:** dùng `PriceListItemsTable` của chính Uyên ([U-04](#u-04)), truyền `items` của chi tiết, `currency`, `isActive`.
- **Điểm nối, Uyên ráp vào trang này các thứ của Khuyên và Dương** (props chi tiết ở [mục 8](#diem-noi)). Trong lúc chờ Dương, dựng nút giữ chỗ với đúng tên export:
  - **Edit** → `PriceListFormDialog` (`mode="edit"`, `priceList` lấy từ `PriceListDetail` của Uyên, `updatedAt` **nguyên văn**). `onSaved` → đóng hộp, trang tự làm mới.
  - **Activate** → `ActivatePriceListDialog`. `onActivated` → đóng hộp, ở lại trang (banner khóa tự hiện khi dữ liệu mới về).
  - **Clone** → `ClonePriceListButton`. `onCloned(newPriceList)` → chuyển sang `priceListDetail(newPriceList.priceListId)`.
  - **Bảng dòng giá** → `PriceListItemsTable` của chính Uyên ([U-04](#u-04)): `onEdit(item)` → mở `PriceListItemFormDialog` của chính Uyên ([U-03](#u-03)); `onAdd` và nút **Add price line** → cũng mở form đó ở chế độ thêm; `onDelete(item)` → mở `DeletePriceListItemDialog` của Khuyên ([K-02](#k-02)) với `priceListId` và `item`. Bảng đã tự ẩn Delete khi bảng giá active.

<a id="u-03"></a>

### U-03 · Form thêm và sửa dòng giá

- **API:** `POST /price-lists/{id}/items`, `PUT /price-lists/{id}/items/{itemId}`. UC-79 luồng chính và ALT-01.
- **File:** `components/PriceListItemFormDialog.tsx` (modal), `services/item.ts`, `hooks/usePriceListItemMutations.ts`.
- **Lớp dữ liệu (tự viết):** `services/item.ts` (`createPriceListItem`, `updatePriceListItem`; không viết service cho #7 vì `items[]` của #2 đã đủ), `hooks/usePriceListItemMutations.ts` (`useCreatePriceListItem`, `useUpdatePriceListItem`; thành công thì invalidate prefix `["price-lists"]`). Request dùng đúng tên field của contract; gửi `vehicleTier: null` khi để trống, `sortOrder: null` khi bỏ trống.
- **Các ô và quy tắc:**

  | Ô             | Bắt buộc  | Quy tắc                                                                    | Ghi chú                                              |
  | ------------- | --------- | -------------------------------------------------------------------------- | ---------------------------------------------------- |
  | `itemCode`    | Có (thêm) | `^[A-Z0-9_]{1,50}$`, tự viết hoa khi gõ                                    | **Chỉ có khi thêm**; khi sửa hiện chỉ đọc, không gửi |
  | `itemName`    | Có        | Tối đa 200 ký tự (cắt khoảng trắng hai đầu)                                | Thành mô tả dòng hóa đơn                             |
  | `itemType`    | Có        | Một trong 6 giá trị (dropdown)                                             |                                                      |
  | `unit`        | Có        | `TRIP`, `HORSE`, `HORSE_DAY` (dropdown, kèm giải thích cách tính số lượng) |                                                      |
  | `unitPrice`   | Có        | Số nguyên, lớn hơn 0, tối đa 10.000.000.000                                | Không nhận số thập phân                              |
  | `vehicleTier` | Không     | `S`, `M`, `L` hoặc "All tiers" (gửi `null`)                                |                                                      |
  | `sortOrder`   | Không     | Số nguyên 0 đến 1.000.000; bỏ trống = gửi `null`                           | Thêm: BE xếp cuối. Sửa: bỏ trống = giữ nguyên        |

- **Không áp dụng cho bảng đang active:** Vì bảng active bị khóa hoàn toàn 100%, nút Edit dòng giá đã bị ẩn ở trang chi tiết. Form này chỉ phục vụ thêm/sửa dòng cho **bảng chưa active**; bỏ toàn bộ logic chế độ hạn chế (Restricted Mode).
- **Sửa:** gửi `lastUpdatedAt` = `updatedAt` của **dòng** (A-02), nguyên văn.
- **Lỗi cần hiện đúng chỗ:**
  - `VALIDATION_ERROR` → từng ô theo `errors[].field`.
  - `DUPLICATE_ITEM_CODE` → dưới ô `itemCode`.
  - `PRICE_LIST_ITEM_MODIFIED` → hộp thoại "đã bị đổi, tải lại" (nút tải lại; **không tự ghi đè**).
  - `PRICE_LIST_TIER_MISSING` (đổi `vehicleTier` làm bảng active mất tier) → hiện `message` của BE trong form, không đóng form.
  - `ACTIVE_PRICELIST_LOCKED` → banner trong form (xảy ra khi bảng vừa được kích hoạt ở tab khác).
- **Sau khi lưu thành công:** đóng form, toast thành công, tải lại chi tiết (A-02).

<a id="u-04"></a>

### U-04 · Bảng dòng giá (DataTable)

- **File:** `components/PriceListItemsTable.tsx`, `components/PriceListItemsToolbar.tsx`, `hooks/usePriceListItemsTable.ts`. **Chỉ hiển thị, không gọi API**: dữ liệu `items[]` do trang chi tiết ([U-02](#u-02)) truyền vào. Là phần của Uyên, dùng chung `constants.ts` và kiểu của U-01.
- **Mẫu:** dùng `DataTable` dùng chung (`shared/components/ui/data-table.tsx`) và dựng giống bảng **Transport requests** (`features/booking/components/BookingTable.tsx` và `BookingFilters.tsx`): cột chọn dòng, tiêu đề sắp xếp được, nút **View** ẩn hiện cột (`DataTableViewOptions`), menu ⋮ ở mỗi dòng, thanh công cụ phía trên, cùng kiểu tiêu đề, dòng so le và hiệu ứng rê chuột. Logic (lọc, sắp xếp, chọn dòng) tách vào `usePriceListItemsTable`, giao diện nằm ở component.
- **Props đã đóng băng:** `items` (mỗi phần tử có `priceListItemId`, `itemCode`, `itemName`, `itemType`, `unit`, `unitPrice`, `vehicleTier` nullable, `sortOrder`, `updatedAt`), `currency`, `isActive`, `onEdit(item)`, `onDelete(item)`, `onAdd?()`.
- **Việc:**
  1. Mặc định hiển thị `items` theo đúng thứ tự được truyền vào (BE đã xếp `sortOrder`, rồi `itemCode`); chỉ đổi thứ tự khi người dùng bấm tiêu đề cột. Lọc và sắp xếp chạy ở FE vì chi tiết đã có đủ dòng, **không phân trang**.
  2. Cột: **Code** (`itemCode`, font đơn cách, bấm để sửa), **Name**, **Type** (nhãn của `itemType`), **Unit** (nhãn của `unit`), **Unit price** (số nguyên, căn phải, ghi rõ `currency` ở tiêu đề), **Tier** (`S`, `M`, `L` hoặc "All tiers" khi `null`), **Order** (`sortOrder`), **Updated at** (UTC), **Actions**.
  3. Thanh công cụ: ô tìm theo mã hoặc tên, lọc **Tier**, lọc **Type**, nút **View**, nút **Add price line** (gọi `onAdd`; **chỉ hiện khi `isActive = false`** và có truyền `onAdd`).
  4. Hành động mỗi dòng (menu ⋮):
     - **Edit**: bấm gọi `onEdit(item)`; **chỉ hiện khi `isActive = false`** (ẩn hẳn khi active).
     - _(Khi `isActive = true`, toàn bộ bảng dòng giá là chỉ đọc, không hiển thị cột thao tác Edit/Delete)_.
     - **Delete**: bấm gọi `onDelete(item)`; **chỉ hiện khi `isActive = false`** (ẩn hẳn khi active, không chỉ mờ).
  5. Trạng thái rỗng: khi `items = []` hiện "No price lines yet. Add the first line."; khi bộ lọc không khớp dòng nào hiện "No price lines match the current filters."
  6. Mobile và màn hẹp: cuộn ngang trong khung bảng, không vỡ layout.
- **Điểm nối (nội bộ Uyên):** bảng không biết gì về hộp thoại. Ở trang chi tiết ([U-02](#u-02)): `onEdit` → `PriceListItemFormDialog` của Uyên ([U-03](#u-03)), `onDelete` → `DeletePriceListItemDialog` của Khuyên ([K-02](#k-02)), `onAdd` → form ở chế độ thêm.

---

<a id="duong"></a>

## 6. Dương (D-01 → D-04)

<a id="d-01"></a>

### D-01 · Form tạo và sửa bảng giá (header)

- **API:** `POST /price-lists`, `PUT /price-lists/{id}`. UC-78 luồng chính và ALT-01.
- **File:** `components/PriceListFormDialog.tsx` (modal, dùng ở trang danh sách của Khuyên và trang chi tiết của Uyên), cùng các file dữ liệu bên dưới.
- **Lớp dữ liệu (tự viết):** `header.constants.ts` (tên ≤ 200; tỷ lệ 0–100, tối đa 2 số lẻ; tiền tệ đúng 3 chữ cái, mặc định `VND`), `header.schemas.ts` (schema form và request tạo, sửa header), `services/header.ts` (`createPriceList`, `updatePriceList`), `hooks/usePriceListHeaderMutations.ts` (`useCreatePriceList`, `useUpdatePriceList`). Response của tạo và sửa chứa cả `items[]`, nhưng Dương chỉ khai báo `PriceListHeader` (`priceListId`, `name`, `currency`, `taxRate`, `depositRate`, `isActive`, `updatedAt` nguyên văn) trong `header.schemas.ts`, không import kiểu của Uyên. Lỗi API xử lý bằng lớp lỗi tự viết trong file của mình (mẫu `claim/errors.ts`, bảng mã lỗi ở [3.5](#ma-loi)); thành công thì invalidate prefix `["price-lists"]`.
- **Props đã đóng băng:** `mode: "create" | "edit"`, `open`, `onOpenChange`, `priceList?` (khi `edit`: `priceListId`, `name`, `currency`, `taxRate`, `depositRate`, `updatedAt`), `onSaved(priceList)`.
- **Các ô và quy tắc:**

  | Ô             | Bắt buộc | Quy tắc                                            |
  | ------------- | -------- | -------------------------------------------------- |
  | `name`        | Có       | Tối đa 200 ký tự (cắt khoảng trắng hai đầu)        |
  | `currency`    | Có       | Đúng 3 chữ cái (BE lưu viết hoa); mặc định `VND`   |
  | `taxRate`     | Có       | 0 đến 100, tối đa 2 chữ số thập phân (VAT %)       |
  | `depositRate` | Có       | 0 đến 100, tối đa 2 chữ số thập phân (tỷ lệ cọc %) |

- **Việc:**
  1. Hiện gợi ý dưới ô tiền tệ: "Only VND price lists can be activated." (BE cho lưu tiền tệ khác nhưng chặn lúc kích hoạt).
  2. Hiện gợi ý dưới `depositRate`: "Deposit = this % of the quotation subtotal."; dưới `taxRate`: "Applies to every invoice except credit notes."
  3. Mode `edit`: gửi `lastUpdatedAt` = `updatedAt` của bảng (nguyên văn, A-01). Gửi lại dữ liệu y như cũ thì BE không đổi gì và không ghi audit: FE đóng form bình thường.
  4. Form **giữ nguyên dữ liệu đã nhập** khi có lỗi (UC-78 EXC-01).
  5. Lỗi: `VALIDATION_ERROR` (theo `errors[].field`: `name`, `currency`, `taxRate`, `depositRate`), `PRICE_LIST_MODIFIED` (hộp thoại tải lại), `ACTIVE_PRICELIST_LOCKED` (bảng vừa được kích hoạt ở tab khác: thông báo và đóng form).
  6. `create` thành công: gọi `onSaved(newPriceList)`; nơi gọi chuyển sang trang chi tiết để thêm dòng.
- **Điểm nối (báo Khuyên và Uyên):** Khuyên gắn mode `create` vào nút "Create price list" của trang danh sách ([K-01](#k-01)); Uyên gắn mode `edit` vào nút Edit của trang chi tiết ([U-02](#u-02)). Dương **chỉ lo bên trong dialog** (form, gọi API, hiện lỗi), **không tự điều hướng**: chuyển trang là việc của nơi gọi qua `onSaved`. Prop `priceList` nhận bất kỳ object nào có đủ `priceListId`, `name`, `currency`, `taxRate`, `depositRate`, `updatedAt` (chuỗi), nên dùng được cho cả kiểu của Khuyên lẫn Uyên.

<a id="d-02"></a>

### D-02 · Kích hoạt và nhân bản

- **API:** `POST /price-lists/{id}/activate`, `POST /price-lists/{id}/clone`. UC-78 ALT-02, UC-79 ALT-03.
- **File:** `components/ActivatePriceListDialog.tsx`, `components/ClonePriceListButton.tsx`.
- **Lớp dữ liệu (tự viết, cùng file với D-01):** `activatePriceList`, `clonePriceList` trong `services/header.ts`; `useActivatePriceList`, `useClonePriceList` (cùng invalidate prefix `["price-lists"]`, vì kích hoạt làm bảng cũ cũng đổi trạng thái) trong `hooks/usePriceListHeaderMutations.ts`.
- **`ActivatePriceListDialog` (props đã đóng băng):** `priceList` (`priceListId`, `name`, `isActive`), `open`, `onOpenChange`, `onActivated(priceList)`.
  1. Nội dung xác nhận: "Activate "{name}"? The currently active price list will be deactivated. Invoices created or saved from now on use this list's prices, VAT and deposit rate. Invoices already saved keep their numbers."
  2. Thành công: toast "Price list activated. The previous list was deactivated." Gọi `onActivated`.
  3. Lỗi giữ nguyên hộp thoại và hiện ngay trong hộp: `PRICE_LIST_EMPTY`, `PRICE_LIST_TIER_MISSING` (hiện `message` BE nêu tier thiếu), `PRICE_LIST_CURRENCY_UNSUPPORTED`, `PRICE_LIST_NOT_FOUND`.
  4. Bảng đã active thì BE trả `200` không đổi gì (idempotent); FE vẫn **ẩn** nút Activate với bảng active nên không gặp.
- **`ClonePriceListButton` (props đã đóng băng):** `priceList` (`priceListId`, `name`), `onCloned(newPriceList)`, `variant?`.
  1. Bấm → gọi clone ngay (không cần hộp xác nhận vì không phá dữ liệu); đang gọi thì nút mờ và quay.
  2. Thành công: toast "Copy created. Edit it, then activate." rồi gọi `onCloned`; nơi gọi chuyển sang chi tiết bản sao (tên `"[tên] (Copy)"`, chưa active, có toàn bộ dòng).
  3. Dùng ở cả trang danh sách (K-01) và trang chi tiết (U-02), ở mọi trạng thái bảng.
- **Điểm nối (báo Khuyên và Uyên):** Khuyên gắn `ActivatePriceListDialog` và `ClonePriceListButton` vào từng dòng của danh sách ([K-01](#k-01)); Uyên gắn cả hai vào thanh hành động của trang chi tiết ([U-02](#u-02)). Dương **không tự điều hướng và không tự ẩn nút**: nơi gọi tự chuyển trang qua `onCloned`, và tự ẩn Activate với bảng đang active. Sau khi kích hoạt hoặc nhân bản, mọi danh sách và trang chi tiết đang mở tự làm mới nhờ quy ước invalidate prefix `["price-lists"]` (mục 1), nơi gọi không cần gọi lại API.

<a id="d-03"></a>

### D-03 · Màn hóa đơn: lỗi mới, VAT theo bảng giá

- **File:** `features/invoice/constants.ts`, `components/InvoiceFormDialog.tsx`, `utils.ts`, `components/BillingSummaryCard.tsx` (chỉ đọc và sửa nhỏ).
- **Bối cảnh:** form hóa đơn **vẫn dùng IV1** để gợi ý dòng phí khi chọn loại `QUOTATION`, `DEPOSIT`, `FINAL` và đã lấy `taxRatePercent` từ `pricing` (`InvoiceFormDialog.tsx:337-342`). Đợt này chỉ cần bổ sung:
  1. **Mã lỗi mới trong `INVOICE_ERROR_MESSAGES`** (`constants.ts:228`):
     - `NO_ACTIVE_PRICE_LIST` (422): "There are price lists but none is active. Activate one in Price Lists, then try again." Mã này có thể xuất hiện ở **IV1** (nhánh `precheckError`, `InvoiceFormDialog.tsx:304`), IV2 và IV3. Kiểm cả ba nơi đều hiện được thông báo, và nút lưu bị khóa khi IV1 lỗi.
     - `PRICE_LIST_UNIT_UNSUPPORTED` (422, dữ liệu hỏng): "A line in the active price list has an unsupported unit. Fix the price list, then try again."
  2. **Sửa câu `INVOICE_SOURCE_CHANGED`** (`constants.ts:246`): thêm "or the active price list" vào danh sách nguyên nhân (nay đổi bảng giá hoặc tỷ lệ cọc cũng làm lệch draft). Hộp thoại phát hành đã có nhánh `needsEdit` cho mã này, giữ nguyên.
  3. **Rà chỗ ước tính VAT:** `INVOICE_TAX_RATE_PERCENT = 20` (`constants.ts:60`) và tham số mặc định của `estimateSummary` (`utils.ts:147`) chỉ được là **dự phòng**. Xác nhận mọi nơi gọi đều truyền `taxRatePercent` lấy từ `pricing` hoặc `invoice.summary` khi có. Sửa chú thích còn ghi "20% tax" (`utils.ts:140`, `BillingSummaryCard.tsx:20`) thành "VAT from the active price list".
  4. **Lệch cần biết với `SUPPLEMENTARY`:** IV1 trả `pricing = null` cho `SUPPLEMENTARY` và `CREDIT_NOTE`, nên khi **tạo mới** hóa đơn phụ thu, số ước tính rơi về 20% trong khi BE áp VAT của bảng active (BR-PL-01, chỉ `CREDIT_NOTE` là 0%). Sau khi lưu, `summary` BE trả là số đúng. Việc FE: giữ nhãn "Estimate" rõ ràng trên khối ước tính của `SUPPLEMENTARY`. **Không hỏi BE** (đã chốt, xem [O-02](#diem-mo)).
  5. **Làm mới gợi ý:** kiểm hook IV1 trong `hooks/useInvoiceCompose.ts` (`useInvoiceSuggestion`) không giữ dữ liệu cũ quá lâu: sau khi LM kích hoạt bảng khác rồi mở lại form hóa đơn thì phải thấy dòng phí mới (đặt `staleTime` ngắn hoặc `refetchOnMount: "always"`). Không import hook của `price-list`.
  6. _(Tùy chọn, thấp)_ Thêm liên kết "View price lists" trong `QuotationBanner` dẫn tới `ROLE_ROUTES.priceLists` (Khuyên khai báo ở K-01). Chỉ là `<Link>`.
- **Không làm:** đổi luồng tạo QUOTATION (xem [O-01](#diem-mo)). Hộp chọn tiền tệ của form (`EUR` hoặc `VND`) không thuộc đợt này; bảng giá chỉ kích hoạt được khi VND.

<a id="d-04"></a>

### D-04 · Kiểm thử liền mạch bảng giá → hóa đơn

Làm sau khi các task còn lại xong (K-01, K-02, U-01 → U-04, D-01, D-02) trên môi trường có BE thật. Ghi kết quả vào PR.

| #   | Kịch bản                                                                | Kết quả mong đợi                                                                               |
| --- | ----------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| 1   | Mở "Price Lists" bằng tài khoản LM                                      | Thấy "Default price list" (VND, VAT 20%, cọc 40%, 11 dòng, Active)                             |
| 2   | Vào "Price Lists" bằng tài khoản không phải LM                          | Không thấy menu; vào thẳng URL ra trang forbidden                                              |
| 3   | Nhân bản bảng mặc định                                                  | Có bản sao "Default price list (Copy)", chưa active, đủ 11 dòng                                |
| 4   | Sửa bản sao: VAT 10, cọc 30; sửa dòng `TRUCK_S` thành 2000              | Lưu được; bảng gốc không đổi                                                                   |
| 5   | Thêm dòng trùng `TRUCK_S`                                               | Lỗi `DUPLICATE_ITEM_CODE` dưới ô mã                                                            |
| 6   | Xóa hết dòng tier L của bản sao, kích hoạt                              | Lỗi `PRICE_LIST_TIER_MISSING` nêu tier L; bảng chưa active                                     |
| 7   | Thêm lại dòng L, kích hoạt                                              | Thành công; bản sao Active, bảng gốc Inactive                                                  |
| 8   | Trên bảng đang active: thử Edit header, Add, Delete, Edit dòng giá      | Nút bị ẩn; bảng dòng giá chỉ đọc hoàn toàn; banner khóa hiện; chỉ có nút Clone                 |
| 9   | Tạo hóa đơn `QUOTATION` cho booking 1 ngựa, 2 ngày (form tự gợi ý dòng) | Cước xe 2.000; **subtotal 2.920**, VAT 10% = **292** (ví dụ AC-006 của UC-78)                  |
| 10  | Tạo hóa đơn `DEPOSIT` sau khi `QUOTATION` đã phát hành                  | Dòng cọc = 30% subtotal báo giá = **876**                                                      |
| 11  | Mở lại hóa đơn `QUOTATION` đã lập trước khi đổi bảng giá                | Giữ nguyên số cũ (VAT 20%, giá cũ)                                                             |
| 12  | Đổi bảng active khi một draft `DEPOSIT` cũ đang mở, rồi bấm phát hành   | Nếu số tính lại khác draft thì `INVOICE_SOURCE_CHANGED`, hộp thoại dẫn tới mở draft và lưu lại |
| 13  | Gõ liên tục ô tìm kiếm danh sách                                        | Có debounce, không chạm `429`; nếu chạm thì hiện thông báo thân thiện                          |

---

<a id="giao-dien"></a>

## 7. Giao diện đề xuất

### 7.1. Danh sách bảng giá (K-01)

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ Price Lists                                          [ + Create price list ] │
│ [ Search by name…        ] [ Status: All ▾ ] [ Sort: Newest first ▾ ]        │
├──────────────────────────────────────────────────────────────────────────────┤
│ Name                 Cur  VAT   Deposit  Items  Status    Created (UTC)  …   │
│ Default price list   VND  20%   40%      11     ● Active  2026-11-04     View │
│                                                                      Clone   │
│ Bảng Giá Q1-2027     VND  10%   30%      11     Inactive  2026-11-05     View │
│                                                          Clone  Activate     │
├──────────────────────────────────────────────────────────────────────────────┤
│                              ‹ 1 2 3 ›                                       │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 7.2. Chi tiết: bảng đang active (khóa) và bảng chưa active (U-02, U-04)

```text
ACTIVE (khóa)
┌──────────────────────────────────────────────────────────────────────────────┐
│ ← Price Lists                                                                │
│ Default price list   ● Active                                  [ Clone ]     │
│ VND · VAT 20% · Deposit 40% · Created by System · Updated 2026-11-04 (UTC)   │
│ ┌──────────────────────────────────────────────────────────────────────────┐ │
│ │ 🔒 This price list is active and completely locked. To modify rates,     │ │
│ │ prices or line items, clone it, edit the copy, then activate it.[ Clone ]│ │
│ └──────────────────────────────────────────────────────────────────────────┘ │
│ Code        Name                          Type           Unit       Price  Tier  Order │
│ TRUCK_S     Base vehicle fare, Tier S     TRANSPORT_FEE  Per trip   1,600  S     10    │
│ HORSE_LOAD  Load and compartment surch.   TRANSPORT_FEE  Per horse   120   All   20    │
└──────────────────────────────────────────────────────────────────────────────┘

CHƯA ACTIVE
┌──────────────────────────────────────────────────────────────────────────────┐
│ Bảng Giá Q1-2027   Inactive            [ Edit ] [ Clone ] [ Activate ]       │
│ VND · VAT 10% · Deposit 30%                                                  │
│ Tier coverage:  S ✓   M ✓   L ✗ Missing: required to activate               │
│                                                         [ + Add price line ] │
│ TRUCK_S  …                                                  Edit  Delete     │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 7.3. Form dòng giá (U-03) — Chỉ dùng cho bảng chưa active

> Bảng đang active đã bị khóa 100% (không có nút Edit trên từng dòng), do đó form dòng giá chỉ mở khi thêm/sửa dòng trên **bảng chưa active**. Tất cả các ô (`itemCode` khi thêm, `itemName`, `itemType`, `unit`, `unitPrice`, `vehicleTier`, `sortOrder`) đều có thể nhập/chọn bình thường, không còn chế độ hạn chế (Restricted Mode).

---

<a id="thu-tu"></a>

## 8. Thứ tự triển khai

### Giai đoạn 1: Thống nhất điểm nối (ít giờ), cả ba bắt đầu ngay, không ai chờ ai

1. **Cả ba cùng làm từ đầu**, mỗi người trên phần của mình (Khuyên: K-01, K-02; Uyên: U-01 → U-04; Dương: D-01 → D-03). Những chỗ cần của người khác (các dialog, bảng dòng giá, tên route) thì code theo **tên export đã thống nhất** ở bảng dưới, chưa cần file thật.
2. **Tên route và hàm điều hướng thống nhất sẵn:** Khuyên khai báo `ROLE_ROUTES.priceLists`, Uyên khai báo `priceListDetail(id)`. Ai cần dùng trước khi file có trên nhánh chung thì tạm nối chuỗi đường dẫn, thay khi gộp mã.
3. Vị trí menu đã chốt: "Price Lists" cạnh "Invoices" ([O-03](#diem-mo)).
4. Uyên và Dương đọc [mục 3](#can-biet) (đặc biệt A-01, A-10) trước khi code.

**Tên export đóng băng (import theo đường dẫn file, không có `index.ts` tổng):**

| Export                                                           | File                  | Của    | Dùng bởi                   |
| ---------------------------------------------------------------- | --------------------- | ------ | -------------------------- |
| `PriceListFormDialog` (props ở D-01)                             | `components/`         | Dương  | Khuyên (K-01), Uyên (U-02) |
| `ActivatePriceListDialog`, `ClonePriceListButton` (props ở D-02) | `components/`         | Dương  | Khuyên (K-01), Uyên (U-02) |
| `DeletePriceListItemDialog` (props ở K-02)                       | `components/`         | Khuyên | Uyên (U-02)                |
| `ROLE_ROUTES.priceLists`                                         | `app/route-config.ts` | Khuyên | Uyên, Dương                |
| `priceListDetail(id)`                                            | `app/route-config.ts` | Uyên   | Khuyên                     |

Hook, service, kiểu và hằng của mỗi người **không** nằm trong bảng này vì chỉ chính người đó dùng.

<a id="diem-noi"></a>

### Điểm nối: ai gắn cái gì của ai vào đâu

Mỗi dòng dưới đây cũng đã ghi ở dòng "Điểm nối" trong task của cả hai người. **Bên cung cấp** giữ đúng props, **bên gắn** lo điều hướng và ẩn hiện nút.

| #   | Cái được gắn (của ai)                             | Gắn vào đâu                                              | Ai gắn      | Props, việc sau khi xong                                                                            |
| --- | ------------------------------------------------- | -------------------------------------------------------- | ----------- | --------------------------------------------------------------------------------------------------- |
| 1   | `PriceListFormDialog` mode `create` (Dương, D-01) | Nút Create ở danh sách (K-01)                            | Khuyên      | `open`, `onOpenChange`, `onSaved(priceList)` → chuyển sang `priceListDetail(priceList.priceListId)` |
| 2   | `PriceListFormDialog` mode `edit` (Dương, D-01)   | Nút Edit ở chi tiết (U-02), chỉ khi bảng chưa active     | Uyên        | thêm `priceList` có `updatedAt` nguyên văn; `onSaved` → đóng hộp                                    |
| 3   | `ClonePriceListButton` (Dương, D-02)              | Mỗi dòng ở danh sách (K-01)                              | Khuyên      | `priceList{priceListId,name}`, `onCloned(newPriceList)` → chuyển sang chi tiết bản sao              |
| 4   | `ActivatePriceListDialog` (Dương, D-02)           | Dòng chưa active ở danh sách (K-01)                      | Khuyên      | `priceList{priceListId,name,isActive}`, `open`, `onOpenChange`, `onActivated` → đóng hộp            |
| 5   | `ClonePriceListButton` (Dương, D-02)              | Thanh hành động ở chi tiết (U-02), mọi trạng thái        | Uyên        | như dòng 3                                                                                          |
| 6   | `ActivatePriceListDialog` (Dương, D-02)           | Nút Activate ở chi tiết (U-02), chỉ khi bảng chưa active | Uyên        | như dòng 4; ở lại trang                                                                             |
| 7   | `DeletePriceListItemDialog` (Khuyên, K-02)        | Mở từ `onDelete(item)` của bảng dòng giá (U-04) ở U-02   | Uyên        | `priceListId`, `item{priceListItemId,itemCode}`, `open`, `onOpenChange`, `onDeleted`                |
| 8   | `ROLE_ROUTES.priceLists` (Khuyên, K-01)           | Link "← Price Lists" ở U-02, `QuotationBanner` ở D-03    | Uyên, Dương | tạm nối chuỗi `/admin/price-lists` nếu chưa có                                                      |
| 9   | `priceListDetail(id)` (Uyên, U-02)                | Điều hướng từ K-01 sau khi tạo, nhân bản, bấm dòng       | Khuyên      | tạm nối chuỗi `/admin/price-lists/${id}` nếu chưa có                                                |

Nếu bên cung cấp chưa xong, bên gắn dựng **nút giữ chỗ với đúng tên export** rồi thay bằng bản thật khi gộp mã. Phần lớn chỗ ráp dồn về **trang chi tiết của Uyên (U-02)**, nên Uyên là người ráp nhiều nhất ở giai đoạn 3.

### Giai đoạn 2: Phát triển song song

- **Khuyên:** K-01 (trang danh sách), K-02 (xóa dòng).
- **Uyên:** U-02, U-03, U-04 (dựng bằng mock của mình và tên export của Khuyên, Dương).
- **Dương:** D-01, D-02 trước (Khuyên và Uyên sẽ gắn vào màn của họ), rồi D-03 (độc lập, làm lúc nào cũng được).

### Giai đoạn 3: Tích hợp và kiểm thử

1. Khuyên gắn thật `PriceListFormDialog`, `ActivatePriceListDialog`, `ClonePriceListButton` của Dương vào danh sách. Uyên ráp vào trang chi tiết: `PriceListFormDialog`, `ActivatePriceListDialog`, `ClonePriceListButton` của Dương, `DeletePriceListItemDialog` của Khuyên; bỏ mock sang API thật.
2. **Dương làm D-04** (13 kịch bản ở trên) trên môi trường BE thật, báo lỗi về người sở hữu phần đó.
3. Kiểm phân quyền (kịch bản 2) và trạng thái `429`.

**Quy tắc gộp mã:** mỗi người tự thêm route (và menu, với Khuyên) cho trang của mình nên `routes.tsx`, `route-config.ts` có thể xung đột vài dòng, người gộp xử lý. Nếu cần đổi tên export đã đóng băng, báo người kia trước.

---

<a id="diem-mo"></a>

## 9. Điểm còn mở

| ID   | Nội dung                                                                                                                                                                                                            | Ai chốt | FE xử lý tạm                                                                                                 |
| ---- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------- | ------------------------------------------------------------------------------------------------------------ |
| O-01 | UC-67 và UC-78 viết "QUOTATION tự sinh khi duyệt booking, read-only". BE **chưa làm**. Hiện LM vẫn tạo QUOTATION bằng form (IV1 gợi ý dòng phí, IV2 tạo, draft sửa được và được tính lại theo bảng active khi lưu). | BA, BE  | Giữ nguyên luồng form hiện tại. Nếu BE làm sau, form QUOTATION chuyển thành chỉ đọc và bỏ nút tạo thủ công.  |
| O-02 | ✅ **Đã chốt, không hỏi BE.** IV1 trả `pricing = null` cho `SUPPLEMENTARY` nên khi tạo mới, số ước tính rơi về 20%. Số BE trả sau khi lưu (`summary`) là số đúng, nên chấp nhận.                                    | Đã chốt | Giữ nhãn "Estimate" trên khối ước tính; sau khi lưu hiển thị `summary` của BE.                               |
| O-03 | ✅ **Đã chốt.** Vị trí menu: UC ghi "Settings → Price Lists", nhưng sidebar FE là danh sách phẳng.                                                                                                                  | Đã chốt | Mục "Price Lists" cùng cấp, ngay cạnh "Invoices", đường dẫn `/admin/price-lists`.                            |
| O-04 | Lịch sử thay đổi bảng giá đã được BE ghi nhưng **chưa có API đọc**.                                                                                                                                                 | BE      | Không làm màn lịch sử.                                                                                       |
| O-05 | BE chưa chạy test trên PostgreSQL thật (migration, chỉ mục duy nhất một bảng active, transaction khi kích hoạt).                                                                                                    | BE      | D-04 chạy khi BE đã deploy; bảng mặc định có sau lần khởi động API đầu.                                      |
| O-06 | ✅ **Đã sửa 05/11.** `api-contract/flow6.md` mục R28 từng ghi "bảng giá cấu hình `Quotation`"; nay ghi giá lấy từ bảng giá active trong DB. Hành vi của IV1, IV2, IV3 không đổi, chỉ sửa câu chữ.                   | Đã chốt | FE bám `price-list.md` và R28 mới.                                                                           |
| O-07 | Bản nháp `DEPOSIT`, `FINAL` tạo trước khi đổi bảng active giữ số cũ cho đến khi mở và lưu lại; lúc phát hành có thể `409 INVOICE_SOURCE_CHANGED`.                                                                   | BA      | FE đã có nhánh xử lý (hộp thoại phát hành dẫn tới mở draft). Cân nhắc nhắc LM khi kích hoạt (có trong D-02). |
