# Danh sách Màn hình Flow 3: Lập Kế hoạch Lộ trình & Điều phối Phương tiện

> **Phạm vi:** Flow 3 (UC-32 → UC-48)
> **Nền tảng:** Responsive Web Application (BR-004). Không có Native/Hybrid Mobile App.
> **Ngôn ngữ giao diện:** Tiếng Anh (BR-005)

---

## DEBT TỪ FLOW 2

> [!IMPORTANT]
> **Tồn đọng & Bổ sung từ Flow 2:**
> 1. **Thêm 1 Màn hình:** `Apply DossierTemplate to Booking` (UC-18 / `SCR-F2-007`) — Hộp thoại Dialog cho phép Transport Specialist (TS) chọn Bộ hồ sơ mẫu (`DossierTemplate`) để áp dụng tự động cho Booking, xem preview các `DossierRequirement` (DTI) và tùy chỉnh trước khi khởi tạo `ComplianceDossier`.
> 2. **Chỉnh sửa & Đồng bộ các Liên kết Điều hướng trên Sidebar Navigation:**
>    - **Dành cho Logistics Manager (LM):**
>      - `Approved Bookings` (`SCR-F3-001`)
>      - `Transport Plans` (`SCR-F3-003` / `SCR-F3-005`)
>      - `Personnel Assignment` (`SCR-F3-015`)
>      - `Transport Providers` (`SCR-F3-020`)
>      - `Vehicle Fleet` (`SCR-F3-023`)
>      - `Route Change Approvals (During Transit)` (`SCR-F3-030`) *(SCR-F3-028 đã bãi bỏ do duyệt trước khởi hành gộp vào TS thẩm định pháp lý RP7)*
>    - **Dành cho Fleet & Route Coordinator (RC):**
>      - `Approved Bookings` (`SCR-F3-001`)
>      - `Route Planning Builder` (`SCR-F3-008`)
>      - `Route Plans List` (`SCR-F3-009`)
>      - `Contingency Routes` (`SCR-F3-013`)
>      - `Specialized Vehicles` (`SCR-F3-023`)
>    - **Dành cho Transport Specialist (TS):**
>      - `Compliance Requirements Catalog` (`SCR-F2-001`)
>      - `Dossier Templates Catalog` (`SCR-F2-004`)
>      - **`Apply Template to Booking` (`SCR-F2-007`)** — *(Bổ sung từ Flow 2)*
>      - `Compliance Dossiers Management` (`SCR-F2-008`)
>      - `Legal Feasibility Feedback` (`SCR-F3-012`)

---


## Phần A: Danh sách Màn hình Tối thiểu (Minimum Required Screens)

Danh sách này chứa **tất cả** các màn hình cần thiết để hoàn thành mọi luồng chính, luồng thay thế và luồng ngoại lệ của tất cả Use Case trong Flow 3.

### Quy ước ký hiệu

| Ký hiệu | Ý nghĩa |
| :--- | :--- |
| `[Page]` | Trang chính (full-page navigation) |
| `[Dialog]` | Hộp thoại (Modal / Popup / Slide-over) |
| `[Tab]` | Tab nội dung bên trong một trang chính |
| `[Section]` | Khu vực / Panel trong trang |
| `[Toast]` | Thông báo nhỏ tạm thời (Success / Error) |

---

### Nhóm 1: Xem & Quản lý Đơn hàng Đã Duyệt (RC, LM)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `SCR-F3-001` | Approved Bookings List | UC-32 | RC, LM | Page | Bảng danh sách các Booking ở trạng thái `APPROVED`. Hiển thị: Mã Booking, Khách hàng, Tuyến đường (Điểm đi - Điểm đến), Loại vận chuyển (Nội địa / Quốc tế), Số lượng ngựa, Ngày khởi hành dự kiến, Trạng thái lập lộ trình (`NOT_STARTED` / `IN_PROGRESS` / `COMPLETED`), Trạng thái đặt cọc (`DEPOSIT_PENDING` / `DEPOSIT_PAID`). Bộ lọc: Loại vận chuyển, Trạng thái đặt cọc (ALT-01), Khoảng thời gian, Tìm kiếm theo Mã Booking / Tên khách hàng. Empty state khi không có booking nào (EXC-01). |
| 2 | `SCR-F3-002` | Approved Booking Detail (Read-only) | UC-32, UC-33, UC-34 | RC, LM | Page | Trang chi tiết đơn hàng đã duyệt (chỉ đọc). Hiển thị: Thông tin khách hàng, danh sách ngựa, điểm đi/đến, thời gian mong muốn, yêu cầu đặc biệt, loại vận chuyển, trạng thái đặt cọc. Các nút hành động: "Tạo Lộ trình" (UC-33), "Tạo Kế hoạch Tổng quát" (UC-34 → SCR-F3-003). |

---

### Nhóm 2: Kế hoạch Vận chuyển Tổng quát — TransportPlan & Báo giá (LM)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 3 | `SCR-F3-003` | Create / Initialize Transport Plan Form | UC-34 | LM | Page | Biểu mẫu khởi tạo `TransportPlan`: LM chủ động nhấn [Create Transport Plan] (TP1) cho đơn hàng đã duyệt. Mã TP tự động (`TP-YYYYMMDD-XXXX`), Thời gian xuất phát / đến dự kiến, Ghi chú lập kế hoạch. Ban đầu ở trạng thái `DRAFT`; khi khách hàng thanh toán đặt cọc (`DEPOSIT PAID`), kế hoạch chuyển sang `APPROVED` (BR-044). Chặn tạo trùng (EXC-01). |
| 4 | `SCR-F3-004` | ~Export Quotation / Invoice Dialog~ *(DEPRECATED)* | UC-34 | LM | Dialog | **[ĐÃ BÃI BỎ]**: Bỏ form báo giá độc lập theo thống nhất mới. Giá cước đã chốt từ Booking, hóa đơn đặt cọc xử lý ở Flow 1, hóa đơn cuối xử lý ở Flow 6. |
| 5 | `SCR-F3-005` | Transport Plan Detail (Comprehensive View) | UC-34, UC-35 | LM | Page | Trang chi tiết `TransportPlan` (`TP-YYYYMMDD-XXXX`) gồm các khu vực dữ liệu:<br>- **Khu vực Metadata & Trạng thái:** Metadata thời gian dự kiến, trạng thái (`DRAFT` / `APPROVED` / …), Ghi chú lập kế hoạch. Nút: "Chỉnh sửa Metadata" (SCR-F3-006).<br>- **Điều hướng Lộ trình (Route Plan Access):** Cho phép xem / tạo / chỉnh sửa Route Plan trực tiếp từ Transport Plan Detail: Nút "Xem Lộ trình" (mở SCR-F3-009), "Tạo Lộ trình" (SCR-F3-008 nếu chưa có), "Chỉnh sửa Lộ trình" (SCR-F3-010).<br>- **Tạo Hóa đơn Quyết toán (Flow 6):** Nút "Tạo Hóa đơn Cuối" (POST /transport-plans/{id}/invoices/final) khi chuyến vận chuyển hoàn tất (COMPLETED).<br>- **Khu vực Phân công Nhân sự:** Thông tin phân công từ bảng `EmployeeTransportPlan`. Đợt 1 (TS + RC); Đợt 2 (Driver + Escort). Nút: "Phân công / Chỉnh sửa Nhân sự" (SCR-F3-015). |
| 6 | `SCR-F3-006` | Edit Transport Plan Metadata Form | UC-35 | LM | Dialog | Biểu mẫu chỉnh sửa Metadata (bảng `TransportPlan` DB): Cập nhật thời gian xuất phát / đến dự kiến, ghi chú chỉ đạo, lý do chỉnh sửa. Nút: "Xác nhận Cập nhật" (Main), "Hủy bỏ" (ALT-01). Chặn chỉnh sửa khi `IN_TRANSIT` / `COMPLETED` (EXC-01). |
| 7 | `SCR-F3-007` | ~Edit Estimated Quotation Form~ *(DEPRECATED)* | UC-35 | LM | Dialog | **[ĐÃ BÃI BỎ]**: Bãi bỏ theo điều chỉnh bỏ nghiệp vụ báo giá ước tính độc lập. |

---

### Nhóm 3: Lập & Quản lý Lộ trình — RoutePlan (RC)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 8 | `SCR-F3-008` | Create Route Plan (Map & Segments Builder) | UC-33 | RC | Page | Giao diện lập lộ trình đầy đủ: **Bản đồ tuyến đường Châu Âu** (Interactive Map), danh sách các `Route` gợi ý. Coordinator thiết lập chuỗi chặng nối tiếp: thêm điểm dừng nghỉ 45m (BR-033), trạm BCP bắt buộc (xuyên biên giới), trạm nghỉ 24h tại Approved Control Post (BR-034 khi >24h), đánh dấu chặng nội bộ / chặng 3rd Party (gán `provider_id`). Nút: "Lưu Dự thảo Lộ trình" → tạo `RoutePlan` trạng thái `DRAFT`, tự động thông báo TS. Kiểm tra vi phạm BR-033/BR-034 (EXC-01). |
| 9 | `SCR-F3-009` | Route Plan Detail (Map & Timeline View) | UC-38 | RC, LM | Page | Trang xem chi tiết lộ trình gồm 2 vùng: **Bản đồ tuyến đường tương tác** (hiển thị điểm xuất phát, trạm dừng 45m, BCP, hải quan, trạm nghỉ 24h, điểm đích) + **Bảng danh sách chặng Timeline** (thứ tự, điểm đi/đến, quãng đường km, ETA, phương tiện gán, nhân sự/provider, trạng thái chặng `PENDING` / `IN_PROGRESS` / `COMPLETED`). Tab chuyển đổi Tuyến chính / Tuyến dự phòng (ALT trong UC-38). Nút: "Xuất PDF Lộ trình" (ALT-01). Empty state khi chưa tạo RoutePlan (EXC-01). |
| 10 | `SCR-F3-010` | Update Route Plan (Edit Segments) | UC-39 | RC | Page | Màn hình chỉnh sửa chuỗi chặng `RoutePlanRoute`: Thêm/sửa/xóa chặng, trạm dừng, đổi BCP, đổi quốc gia quá cảnh, thay đổi `provider_id`, nhập lý do cập nhật. Nút: "Lưu & Gửi Thẩm định Pháp lý" (chuyển `PENDING_LEGAL_REVIEW`, thông báo TS — Main), "Hủy bỏ" (ALT-01). Chặn sửa khi `IN_TRANSIT` (EXC-01). |
| 11 | `SCR-F3-011` | Cancel Draft Route Plan Confirmation | UC-40 | RC | Dialog | Hộp thoại xác nhận hủy bản thảo lộ trình: Hiển thị thông tin RoutePlan, ô nhập Lý do hủy (bắt buộc). Nút: "Xác nhận Hủy" → chuyển `CANCELLED`, Booking về `NOT_STARTED` (Main), "Quay lại" (ALT-01). Chặn hủy RoutePlan đã `APPROVED` (EXC-01). |
| 12 | `SCR-F3-012` | TS Legal Feasibility Feedback Panel | UC-33 (ALT-01), UC-39 | TS | Section | Panel/Section hiển thị trạng thái thẩm định pháp lý từ TS cho từng quốc gia/cửa khẩu trên lộ trình. TS đánh dấu "Xin được" / "Không xin được" cho từng khu vực. Nếu không xin được: nút "Gửi Phản hồi Lỗi Pháp lý" kèm lý do cụ thể → thông báo cho RC điều chỉnh (ALT-01 UC-33). Nếu tất cả xin được hết: nút "Xác nhận Tính Khả thi Pháp lý" → sẵn sàng trình duyệt Manager. |

---

### Nhóm 4: Quản lý Lộ trình Dự phòng — Contingency (RC, LM)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 13 | `SCR-F3-013` | Contingency Route Plans List | UC-37 | RC, LM | Section | Danh sách các lộ trình dự phòng (`routeType = BACKUP`) liên kết với RoutePlan chính: Tuyến lai neo cùng điểm đầu/cuối, điểm rẽ nhánh (`branchLocation`), lý do lập dự phòng, trạng thái. Nút: "Tạo Lộ trình Dự phòng", "Chỉnh sửa", "Xóa" (ALT-01). |
| 14 | `SCR-F3-014` | Create/Edit Contingency Route Plan | UC-37 | RC | Page | Biểu mẫu tạo/sửa lộ trình dự phòng (`BACKUP`): Xây dựng tuyến lai neo cùng điểm xuất phát/đích với tuyến chính, chọn điểm rẽ nhánh (`branchLocation`), thiết lập chặng thay thế (`routeType = BACKUP`), nhập lý do lập dự phòng. Nút: "Lưu Lộ trình Dự phòng" → thông báo TS kiểm tra hồ sơ giấy tờ dự phòng. Chặn nếu không neo đúng điểm đầu/cuối (EXC-01). |

---

### Nhóm 5: Phân công Nhân sự — Personnel Assignment (LM)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 15 | `SCR-F3-015` | Personnel Assignment Dashboard | UC-36 | LM | Page | Trang phân công nhân sự tổng quan: Hiển thị 2 giai đoạn rõ ràng. **Giai đoạn 1** (Post-Booking Approval): Chọn Transport Specialist + Route Coordinator từ danh sách nhân sự rảnh rỗi. **Giai đoạn 2** (Post-Route & Dossier Approval): Danh sách chặng vận chuyển, mỗi chặng hiển thị loại (Nội bộ / Thuê ngoài). Chặng nội bộ: chọn Driver + Escort. Chặng thuê ngoài: hiển thị `provider_id` đã gán (ẩn ô Driver/Escort). Giao diện Đợt 2 bị khóa (disabled) nếu RoutePlan / CDos chưa `APPROVED` (EXC-01). |
| 16 | `SCR-F3-016` | Phase 1 Assignment Form | UC-36 (Đợt 1), UC-34 | LM | Dialog | Biểu mẫu phân công Đợt 1 (lưu bảng DB Phân công riêng): Dropdown chọn Transport Specialist (`EMP-XXXX-XXX`) + Dropdown chọn Route Coordinator (`EMP-XXXX-XXX`). Nút: "Xác nhận Phân công Giai đoạn 1" → lưu `EmployeeTransportPlan`, gửi thông báo cho TS và RC. |
| 17 | `SCR-F3-017` | Phase 2 Assignment Form (per Route Segment) | UC-36 (Đợt 2) | LM | Dialog | Biểu mẫu phân công Đợt 2 theo từng chặng: **Chặng nội bộ** — chọn Vehicle Driver (theo bằng cấp, lịch làm việc, sức chứa xe) + Escort. **Chặng thuê ngoài** — ẩn Driver/Escort, hiển thị thông tin `provider_id`. Nút: "Xác nhận & Giao nhiệm vụ" → kiểm tra trùng lịch Driver (EXC-02), cập nhật `FULLY_ASSIGNED`, thông báo cho Driver/Escort/Provider. |
| 18 | `SCR-F3-018` | Change/Replace Personnel Form | UC-36 (ALT-01) | LM | Dialog | Biểu mẫu thay đổi/điều động nhân sự: Hiển thị nhân sự hiện tại, chọn nhân sự thay thế, ô nhập lý do điều động. Nút: "Xác nhận Điều động" → cập nhật phân công, thông báo nhân sự mới. |
| 19 | `SCR-F3-019` | Driver Schedule Conflict Alert | UC-36 (EXC-02) | LM | Dialog | Hộp thoại cảnh báo trùng lịch tài xế: Hiển thị thông tin xung đột (Driver `EMP-XXXX-XXX` đang phụ trách Transport `TP-YYYYMMDD-XXXX` trong khoảng thời gian trùng). Nút: "Chọn Tài xế Khác" quay lại danh sách. |

---

### Nhóm 6: Quản lý Đối tác Vận chuyển Bên thứ 3 — TransportProvider (LM)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 20 | `SCR-F3-020` | Transport Providers List | UC-41 | LM | Page | Bảng danh mục đối tác vận chuyển bên thứ 3: Mã nhà cung cấp (`PRV-EUR-XXX`), Tên đối tác, Loại dịch vụ (Hàng không / Đường bộ / Đường thủy), Phạm vi phục vụ, Thông tin liên hệ, Trạng thái (`ACTIVE` / `INACTIVE` / `SUSPENDED`). Bộ lọc: Loại dịch vụ (ALT-01), Trạng thái. Nút: "Thêm Đối tác Mới", "Chỉnh sửa", "Đổi Trạng thái". |
| 21 | `SCR-F3-021` | Transport Provider Create/Edit Form | UC-41 | LM | Dialog | Biểu mẫu thêm mới / chỉnh sửa đối tác: Tên, Mã số thuế, Loại hình dịch vụ, Giấy phép vận chuyển động vật sống IATA/EU, Phạm vi phục vụ, Email, Hotline, Đại diện kinh doanh, Trạng thái. Kiểm tra trùng tên/mã thuế (EXC-01). |
| 22 | `SCR-F3-022` | Select Outsource Provider for Route Segment | UC-42 | LM | Dialog | Hộp thoại chọn dịch vụ thuê ngoài cho chặng cụ thể: Đánh dấu "Thuê ngoài 3rd Party" (hoặc đổi về "Nội bộ" — ALT-01), danh sách `TransportProvider` phù hợp loại hình chặng (Đường thủy outsource, Đường bộ outsource, Hàng không outsource), nhập số hiệu chuyến bay / Mã tham chiếu booking / AWB. Nút: "Xác nhận Liên kết Đối tác" → lưu `provider_id` vào `RoutePlanRoute`, ẩn `driver_id` + `escort_id`, cập nhật chi phí. Chặn nếu chưa chọn provider (EXC-01). |

---

### Nhóm 7: Quản lý Phương tiện Chuyên dụng — Vehicle Fleet (RC, LM)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 23 | `SCR-F3-023` | Specialized Vehicles List | UC-43 | RC, LM | Page | Bảng danh sách phương tiện chuyên dụng (Đội xe đường bộ công ty sở hữu): `vehicle_code`, `vehicle_name`, `transport_mode` (mặc định ROAD), `license_plate`, `vehicle_type` (Xe tải chở ngựa Horse Truck), `manufacturer`, `model`, `capacity_horses` (2-9), `status` (AVAILABLE/ASSIGNED/IN_TRANSIT/MAINTENANCE/SUSPENDED/OUT_OF_SERVICE), thông tin đăng kiểm + bảo hiểm, `special_equipment`. Bộ lọc: `status`, `vehicle_type`, `capacity_horses`, tìm kiếm theo `vehicle_code`/`license_plate`/`vehicle_name`, lọc theo khoảng thời gian khả dụng (ALT-01). Cảnh báo đỏ hết hạn đăng kiểm/bảo hiểm (EXC-01). Empty state (EXC-02). Nút: "Thêm Phương tiện Mới" (UC-44). |
| 24 | `SCR-F3-024` | Vehicle Detail | UC-43, UC-45, UC-46 | RC, LM | Page | Trang chi tiết phương tiện: Toàn bộ thông tin kỹ thuật + đăng kiểm + bảo hiểm + trang thiết bị. Lịch trình các chuyến đi đã phân công. Nhãn cảnh báo hết hạn (EXC-01 UC-43). Nút: "Chỉnh sửa Thông tin" (UC-45), "Cập nhật Trạng thái" (UC-46). |
| 25 | `SCR-F3-025` | Add Vehicle Form | UC-44 | RC, LM | Dialog | Biểu mẫu thêm phương tiện mới (Xe tải chuyên dụng đường bộ): `vehicle_code` (bắt buộc, unique), `vehicle_name`, `license_plate` (bắt buộc, unique), `vehicle_type` (Xe tải chở ngựa Horse Truck), `manufacturer`, `model`, `capacity_horses` (2-9, BR-BOOKING-02), số đăng kiểm + ngày hết hạn, số bảo hiểm + ngày hết hạn, `special_equipment`. (Lưu ý: `transport_mode` tự động gán mặc định `ROAD` do công ty chỉ sở hữu đội xe đường bộ). Trạng thái tự động `AVAILABLE`, `is_deleted = false`. Kiểm tra trùng mã/biển số (EXC-01), sức chứa ngoài phạm vi (EXC-02), hạn quá khứ (EXC-03). Nút: "Lưu Phương tiện", "Hủy bỏ" (ALT-01). |
| 26 | `SCR-F3-026` | Edit Vehicle Information Form | UC-45 | RC, LM | Dialog | Biểu mẫu chỉnh sửa thông tin phương tiện: Trường Read-only (`vehicle_id`, `vehicle_code`, `transport_mode`, `status`). Trường Editable: `vehicle_name`, `license_plate`, `vehicle_type`, `manufacturer`, `model`, `capacity_horses` (2-9), đăng kiểm, bảo hiểm, `special_equipment`. Kiểm tra: trùng `license_plate` (EXC-02), sức chứa ngoài phạm vi (EXC-01), hạn quá khứ (EXC-03). Nút: "Lưu Thay đổi", "Hủy bỏ" (ALT-01). |
| 27 | `SCR-F3-027` | Update Vehicle Status Form | UC-46 | RC, LM | Dialog | Hộp thoại đổi trạng thái phương tiện: Dropdown chỉ hiển thị 4 trạng thái thủ công (`AVAILABLE`, `MAINTENANCE`, `SUSPENDED`, `OUT_OF_SERVICE`). Ô nhập ghi chú / lý do thay đổi (bắt buộc). Chặn đổi khi xe đang `IN_TRANSIT` (EXC-01). Nút: "Xác nhận Trạng thái". |

---

### Nhóm 8: Phê duyệt Lộ trình — Route Approval (LM)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 28 | `SCR-F3-028` | ~Approve Route Plan Before Departure~ *(DEPRECATED)* | UC-47 | LM | Page | **[ĐÃ BÃI BỎ]**: Phê duyệt lộ trình trước khởi hành của LM đã được gộp vào Thẩm định Pháp lý của TS (RP7 / Flow 2); LM chỉ phê duyệt thay đổi lộ trình dọc đường (UC-48 / SCR-F3-030). |
| 29 | `SCR-F3-029` | ~Approve/Reject Route Plan Confirmation~ *(DEPRECATED)* | UC-47 | LM | Dialog | **[ĐÃ BÃI BỎ]**: Bãi bỏ đồng bộ cùng SCR-F3-028. |
| 30 | `SCR-F3-030` | Approve Route Change During Transit | UC-48 | LM | Page | Trang phê duyệt thay đổi lộ trình khẩn cấp khi `IN_TRANSIT`: Hiển thị lý do thay đổi (bão tuyết, kẹt xe, BCP đình công), so sánh tuyến cũ vs tuyến mới (bao gồm thay đổi BCP, trạm nghỉ 24h bổ sung, New ETA), chi phí phát sinh ước tính. Phương án: Kích hoạt lộ trình dự phòng có sẵn HOẶC duyệt tuyến tránh thủ công mới. Nút: "Phê duyệt Thay đổi Lộ trình" → cập nhật RoutePlan, thông báo TS + Customer + Driver, "Từ chối Phương án" → yêu cầu RC lập phương án khác (ALT-01). |
| 31 | `SCR-F3-031` | Emergency Return Confirmation | UC-48 (EXC-01) | LM | Dialog | Hộp thoại xác nhận quay đầu khẩn cấp: Khi không tìm được tuyến thay thế nào khả thi, Manager duyệt phương án quay đầu về trạm xuất phát an toàn. Nút: "Xác nhận Quay đầu" → kích hoạt hủy chặng tiếp theo, quyết toán tài chính khẩn cấp. |

---

### Nhóm 9: Thành phần Dùng chung (Shared Components)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 32 | `SCR-F3-032` | Route Map Viewer (Interactive Map Component) | UC-33, UC-38, UC-39, UC-47, UC-48 | RC, LM | Section | Component bản đồ tuyến đường tương tác (OpenStreetMap / Mapbox): Hiển thị sơ đồ di chuyển, icon phân loại các điểm mốc (Điểm xuất phát, Trạm dừng 45m, BCP, Hải quan, Trạm nghỉ 24h, Điểm đích), mã màu trạng thái chặng. Hỗ trợ zoom/pan, click vào điểm mốc xem chi tiết. Dùng chung cho tạo, xem, sửa và phê duyệt lộ trình. |
| 33 | `SCR-F3-033` | Route PDF Export | UC-38 (ALT-01) | RC, LM | Dialog | Hộp thoại xuất báo cáo lộ trình PDF: Tổng hợp bản đồ và lịch trình chặng, chọn nội dung (tuyến chính / tuyến dự phòng / cả hai), nút "Tải về PDF". |
| 34 | `SCR-F3-034` | Generic Confirmation Dialog | Tất cả UC | Tất cả | Dialog | Hộp thoại xác nhận chung: "Are you sure...?" với nút Confirm / Cancel. Dùng cho Save, Delete, Deactivate, Cancel Draft, Finalize actions. |
| 35 | `SCR-F3-035` | Error / Constraint Violation Alert | Tất cả EXC flows | Tất cả | Dialog / Toast | Thông báo lỗi nghiệp vụ: Vi phạm BR-033/BR-034 (thời gian lái/nghỉ), trùng mã xe/biển số, trùng lịch tài xế, sức chứa ngoài phạm vi, hạn đăng kiểm/bảo hiểm quá khứ, RoutePlan đã APPROVED không thể hủy, Transport đang IN_TRANSIT không thể sửa chuẩn, chưa chọn provider cho chặng thuê ngoài, v.v. |
| 36 | `SCR-F3-036` | Success Notification Toast | Tất cả UC | Tất cả | Toast | Thông báo thành công tạm thời (auto-dismiss sau 3-5s): "Route Plan saved", "Transport Plan created", "Vehicle added", "Personnel assigned", "Status updated", "Approval confirmed", v.v. |

---

**Tổng cộng Phần A: 36 màn hình tối thiểu**

---

## Phần B: Danh sách Màn hình UX-Oriented (Bổ sung & Tách nhằm Nâng cao Trải nghiệm)

Các màn hình dưới đây **không bắt buộc** để hoàn thành nghiệp vụ, nhưng **nâng cao đáng kể trải nghiệm người dùng (UX)**, giảm tải nhận thức và tăng hiệu suất thao tác.

### Bổ sung mới (Screens không có trong danh sách tối thiểu)

| # | Mã màn hình | Tên màn hình | Nguồn gốc | Actor | Loại | Lý do UX |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 37 | `SCR-F3-UX-001` | Route Planning Wizard (Step-by-step) | UC-33 | RC | Page | **Giảm tải nhận thức:** Thay vì form lập lộ trình một trang duy nhất, tách thành Wizard 4 bước: (1) Chọn điểm đi/đến, (2) Xây dựng chặng & trạm dừng, (3) Đánh dấu chặng nội bộ / thuê ngoài, (4) Review & Lưu dự thảo. Thanh tiến trình và nút Back/Next giúp RC tập trung từng bước. |
| 38 | `SCR-F3-UX-002` | Personnel Availability Calendar View | UC-36 | LM | Section | **Trực quan hóa lịch trình:** Dạng lịch (Gantt/Calendar) hiển thị lịch làm việc của Driver và Escort. Mỗi ô thời gian hiển thị chuyến đi đang gán, giúp Manager nhìn nhanh ai đang rảnh mà không phải đọc danh sách. Tự động highlight xung đột khi chọn nhân sự. |
| 39 | `SCR-F3-UX-003` | Vehicle Fleet Dashboard (Overview KPIs) | UC-43, UC-46 | RC, LM | Page | **Tổng quan nhanh nguồn lực:** KPI Cards (Tổng xe, Sẵn sàng, Đang di chuyển, Bảo trì, Hết hạn đăng kiểm/bảo hiểm). Biểu đồ tròn phân bổ trạng thái xe. Bảng cảnh báo xe sắp hết hạn trong 30 ngày. Giúp RC và LM đánh giá nhanh tình trạng đội xe. |
| 40 | `SCR-F3-UX-004` | Side-by-Side Route Comparison (Old vs New) | UC-39, UC-48 | RC, LM | Section | **So sánh trực quan:** Khi cập nhật lộ trình (UC-39) hoặc phê duyệt thay đổi dọc đường (UC-48), hiển thị 2 bản đồ song song: Tuyến cũ (trái) và Tuyến mới (phải). Highlight các điểm khác biệt (BCP thay đổi, trạm dừng bổ sung, ETA chênh lệch) bằng màu nổi. |
| 41 | `SCR-F3-UX-005` | Route Compliance Status Indicator | UC-33, UC-39, UC-47 | RC, LM, TS | Section | **Trạng thái pháp lý trực quan:** Badge/Indicator trên mỗi chặng hoặc quốc gia trên bản đồ hiển thị trạng thái giấy tờ pháp lý (✅ Xin được / ❌ Không xin được / ⏳ Chờ thẩm định). Giúp tất cả actors nhanh chóng biết chặng nào đang vướng pháp lý. |
| 42 | `SCR-F3-UX-006` | Vehicle Expiry Alert Banner | UC-43 (EXC-01) | RC, LM | Section | **Cảnh báo nổi bật:** Banner đỏ/cam cố định ở đầu trang Danh sách Phương tiện hiển thị số xe hết hạn đăng kiểm hoặc bảo hiểm, kèm nút "View Expired" lọc nhanh. |
| 43 | `SCR-F3-UX-007` | Provider Service Capability Card | UC-42 | LM | Section | **Chi tiết đối tác nhanh:** Popup card hiển thị năng lực dịch vụ, sức chứa, giấy phép IATA/EU, đánh giá nội bộ và lịch sử hợp tác khi Manager hover/click vào tên Provider trong danh sách chọn. Giúp ra quyết định chọn đối tác nhanh hơn. |
| 44 | `SCR-F3-UX-008` | Booking-to-Departure Progress Tracker | UC-32, UC-34, UC-33, UC-47, UC-36 | RC, LM | Section | **Thanh tiến trình toàn bộ quy trình Flow 3:** Hiển thị dạng Stepper/Progress Bar các cột mốc chính: Booking Approved → Transport Plan Created → Deposit Paid → Route Plan Created → TS Legal Review → Manager Approved → Personnel Phase 2 Assigned → Ready for Departure. Giúp actors nắm tổng quan vị trí hiện tại của chuyến đi trong pipeline. |
| 45 | `SCR-F3-UX-009` | Cost Breakdown Summary Panel | UC-34, UC-35, UC-42, UC-48 | LM | Section | **Minh bạch tài chính:** Panel hiển thị chi tiết phân tách chi phí: Cước nội bộ, Phí thuê ngoài 3rd party, Phí kiểm dịch/pháp lý, Nhân công, Chăm sóc ngựa, Dự phòng, Chi phí phát sinh (từ UC-48). So sánh Báo giá ước tính vs Chi phí thực tế cập nhật. |
| 46 | `SCR-F3-UX-010` | Notification Inbox for Route & Fleet Events | UC-33, UC-36, UC-37, UC-47, UC-48 | Tất cả | Section | **Trung tâm thông báo chuyên biệt Flow 3:** Panel dropdown từ biểu tượng chuông hiển thị: TS phản hồi lỗi pháp lý, RoutePlan chờ duyệt, Driver mới được phân công, Cảnh báo thay đổi lộ trình khẩn cấp, Xe hết hạn đăng kiểm. Nhấp vào thông báo điều hướng thẳng tới màn hình tương ứng. |

### Tách nhỏ từ màn hình tối thiểu (Splitting for UX)

| # | Màn hình gốc | Tách thành | Lý do tách |
| :--- | :--- | :--- | :--- |
| 47 | `SCR-F3-009` (Route Plan Detail) | Tách thành 3 Tab riêng: **Tab Map View** (bản đồ tuyến đường tương tác), **Tab Segment List** (bảng danh sách chặng chi tiết + timeline), **Tab Contingency** (danh sách và bản đồ tuyến dự phòng) | Trang Route Plan Detail chứa đồng thời bản đồ, bảng chặng và lộ trình dự phòng. Tách tab giúp giảm tải nhận thức, RC/LM tập trung vào 1 khía cạnh tại 1 thời điểm. |
| 48 | `SCR-F3-015` (Personnel Assignment Dashboard) | Tách thành 2 Tab riêng: **Tab Phase 1** (Phân công TS + RC) và **Tab Phase 2** (Phân công Driver + Escort theo từng chặng). Tab Phase 2 disabled khi chưa đủ điều kiện | Dashboard phân công chứa quá nhiều thông tin cho cả 2 giai đoạn. Tách tab giúp Manager xử lý từng đợt rõ ràng, không bị nhầm lẫn giữa Đợt 1 và Đợt 2. |
| 49 | `SCR-F3-028` (Approve Route Plan Before Departure) | Tách thành 2 bước: **Bước 1 - Route Review** (xem toàn bộ lộ trình, bản đồ, kết quả TS, lộ trình dự phòng) full-screen, **Bước 2 - Approval Decision** (chọn Approve/Reject, nhập ghi chú/lý do) | Giúp Manager tập trung kiểm tra kỹ lưỡng lộ trình trước (bước 1) rồi mới ra quyết định phê duyệt/từ chối (bước 2), tránh vội vã bấm nút khi chưa xem hết thông tin. |

---

## Tổng hợp

| Phần | Số lượng | Mục đích |
| :--- | :--- | :--- |
| **A - Màn hình Tối thiểu** | 36 | Đủ để hoàn thành 100% nghiệp vụ Flow 3 (Main, Alt, Exc flows) |
| **B - Màn hình UX-Oriented** | 13 | Nâng cao trải nghiệm, giảm tải nhận thức, tăng hiệu suất thao tác |
| **Tổng cộng** | **49** | Bao phủ toàn bộ UC-32 → UC-48 |
