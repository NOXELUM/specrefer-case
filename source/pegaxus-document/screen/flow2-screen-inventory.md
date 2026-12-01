# Danh sách Màn hình Flow 2: Quản lý Hồ sơ Pháp lý & Kiểm dịch Thông quan

> **Phạm vi:** Flow 2 (UC-16 → UC-31, bao gồm UC-28a/b, UC-29a/b)
> **Nền tảng:** Responsive Web Application (BR-004). Không có Native/Hybrid Mobile App.
> **Ngôn ngữ giao diện:** Tiếng Anh (BR-005)

---

## Phần A: Danh sách Màn hình Tối thiểu (Minimum Required Screens)

Danh sách này chứa **tất cả** các màn hình cần thiết để hoàn thành mọi luồng chính, luồng thay thế và luồng ngoại lệ của tất cả Use Case trong Flow 2.

### Quy ước ký hiệu

| Ký hiệu | Ý nghĩa |
| :--- | :--- |
| `[Page]` | Trang chính (full-page navigation) |
| `[Dialog]` | Hộp thoại (Modal / Popup / Slide-over) |
| `[Tab]` | Tab nội dung bên trong một trang chính |
| `[Section]` | Khu vực / Panel trong trang |
| `[Toast]` | Thông báo nhỏ tạm thời (Success / Error) |

---

### Nhóm 1: Quản lý Danh mục Dữ liệu Pháp lý (Back-office TS)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `SCR-F2-001` | ComplianceRequirement Catalog List | UC-16 | TS | Page | Bảng danh sách loại giấy tờ pháp lý (CR). Có các nút: Add New, Edit, Deactivate, Delete. Hỗ trợ tìm kiếm và lọc theo quốc gia/trạng thái. |
| 2 | `SCR-F2-002` | ComplianceRequirement Create/Edit Form | UC-16 | TS | Dialog | Biểu mẫu tạo mới / chỉnh sửa CR: Mã CR, Tên, Quốc gia áp dụng, BCP, Phân loại, Thời hạn hiệu lực, Căn cứ pháp lý, Trạng thái. |
| 3 | `SCR-F2-003` | Deactivate/Delete CR Confirmation | UC-16 (ALT-01, ALT-02, EXC-03) | TS | Dialog | Hộp thoại xác nhận Deactivate / Delete. Hiển thị cảnh báo ràng buộc nếu CR đã được tham chiếu (EXC-03). |
| 4 | `SCR-F2-004` | DossierTemplate List | UC-17 | TS | Page | Bảng danh sách bộ hồ sơ mẫu (DT). Các nút: Create, Edit, Change Status, Delete. Lọc theo trạng thái DRAFT/ACTIVE/INACTIVE. |
| 5 | `SCR-F2-005` | DossierTemplate Create/Edit Form | UC-17 | TS | Page | Biểu mẫu tạo/sửa DT: Mã DT, Tên, Mô tả, Ngày hiệu lực, Trạng thái. Bao gồm bảng inline quản lý DTI (Add Item, Remove Item, Edit sequence_no, is_mandatory, instruction). |
| 6 | `SCR-F2-006` | Change DT Status / Delete DT Confirmation | UC-17 (ALT-01, ALT-02, EXC-04) | TS | Dialog | Hộp thoại xác nhận đổi trạng thái / xóa DT. Cảnh báo ràng buộc nếu DT đã tham chiếu CDos (EXC-04). |

---

### Nhóm 2: Khởi tạo & Quản lý ComplianceDossier của Chuyến đi (TS)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 7 | `SCR-F2-007` | Apply DossierTemplate to Booking | UC-18 | TS | Dialog | Danh sách DT gợi ý. TS chọn template, xem preview các DTI, tùy chỉnh (xóa/thêm DTI) rồi bấm Confirm. Gồm ALT-01 (tạo thủ công không dùng template). |
| 8 | `SCR-F2-008` | ComplianceDossier Detail (TS View) | UC-19, UC-20, UC-26, UC-27 | TS | Page | Trang chi tiết CDos dành cho TS. Hiển thị: Tổng quan trạng thái CDos, Progress Bar, Danh sách DR (chung + theo từng ngựa). Các nút hành động TS: Add DR, Remove DR, Upload, Review, Record Submission, Update Review Result. |
| 9 | `SCR-F2-009` | Add Custom DossierRequirement | UC-19 | TS | Dialog | Hộp thoại thêm DR mới: Chọn CR từ danh mục, đối tượng áp dụng (chuyến/ngựa), Mandatory/Optional, Lead Time, Hướng dẫn. |
| 10 | `SCR-F2-010` | Remove DossierRequirement Confirmation | UC-19 (ALT-01, EXC-01) | TS | Dialog | Xác nhận xóa DR Optional. Chặn xóa nếu DR là Mandatory (EXC-01). |

---

### Nhóm 3: Nộp & Quản lý Giấy tờ (Customer)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 11 | `SCR-F2-011` | ComplianceDossier Detail (Customer View) | UC-20 | Customer | Page | Trang xem CDos cho Customer: Progress Bar, danh sách DR với trạng thái (MISSING/UPLOADED/VERIFIED/REJECTED). Nút Upload visible, nút Review ẩn. Bộ lọc theo trạng thái/ngựa (ALT-01). |
| 12 | `SCR-F2-012` | Upload ComplianceDocument Form | UC-21, UC-22 | Customer | Dialog | Biểu mẫu nộp giấy tờ: File Selector (multi-file theo BR-039), Số hiệu, Ngày cấp, Ngày hết hạn, Cơ quan cấp. Xử lý cả tạo mới v1 (UC-21) lẫn nộp v2/v3 (UC-22) hoặc Edit-in-place (UC-22 ALT-01, BR-040). |
| 13 | `SCR-F2-013` | DocumentVersion History Viewer | UC-22, UC-31 | Customer, TS | Section | Panel/Drawer xem lịch sử các phiên bản DocumentVersion (v1, v2...) kèm kết quả DocumentReview và ghi chú. Cho phép xem tệp đính kèm cũ. |

---

### Nhóm 4: Thẩm định & Yêu cầu Giấy tờ (TS)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 14 | `SCR-F2-014` | Document Review Panel | UC-23, UC-24 | TS | Dialog / Page | Giao diện thẩm định: Trình xem tài liệu (Document Viewer) hiển thị tất cả trang/ảnh của DocumentVersion. Metadata giấy tờ. Nút Verify (UC-23) / Reject & Create DocumentRequest (UC-24). |
| 15 | `SCR-F2-015` | Create DocumentRequest (Reject with Reason) | UC-24 | TS | Dialog | Biểu mẫu ghi lý do từ chối chi tiết và hướng dẫn nộp lại cho Customer khi TS chọn Reject. |
| 16 | `SCR-F2-016` | Request Missing Documents (Reminder) | UC-25 | TS | Dialog | Hộp thoại gửi nhắc nhở nộp bổ sung: Danh sách DR còn MISSING, Thời hạn chót, Nội dung thông báo gửi Customer. |

---

### Nhóm 5: Nộp Hồ sơ & Cập nhật Kết quả Cơ quan Chức năng (TS)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 17 | `SCR-F2-017` | Record Authority Submission | UC-26 | TS | Dialog | Biểu mẫu ghi nhận nộp CDos: Cơ quan tiếp nhận, Ngày nộp, Mã tham chiếu (CHED-A / MRN), Tệp biên nhận, Ghi chú. |
| 18 | `SCR-F2-018` | Update Authority Review Result | UC-27 | TS | Dialog | Cập nhật kết quả xét duyệt: APPROVED / REJECTED / ADDITIONAL_INFO_REQUIRED. Mã phép, Ngày cấp/hết hạn, Tệp văn bản phê duyệt, Ghi chú. |

---

### Nhóm 6: Kiểm dịch BCP (Escort/Driver + TS)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 19 | `SCR-F2-019` | Submit BCP Quarantine Proof (Mobile Responsive) | UC-28a | Escort, Driver | Page | Giao diện di động tối giản: Chọn trạm BCP, đánh dấu Holdback nếu đang bị giữ lại, chụp ảnh BCP Clearance Sheet, ghi chú nhanh, nút Submit Proof. Kết quả chính thức do TS chốt ở SCR-F2-020. |
| 20 | `SCR-F2-020` | Verify & Finalize Quarantine Result | UC-28b | TS | Dialog | Giao diện thẩm định kiểm dịch: Hiển thị ảnh BCP do Escort gửi, danh sách Microchip đối chiếu (checkbox tick từng con), Tên OV, Số biên nhận, Kết quả chính thức (PASSED / PASSED_WITH_CONDITIONS / FAILED). Nút Finalize Record hoặc Reject Proof. |

---

### Nhóm 7: Thông quan Hải quan (Driver + TS)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 21 | `SCR-F2-021` | Submit Customs Clearance Proof (Mobile Responsive) | UC-29a | Driver | Page | Giao diện di động tối giản: Chọn cửa khẩu Hải quan (GPS auto-suggest), mã MRN nếu có, phân luồng, đánh dấu Held nếu đang bị giữ, chụp ảnh chứng từ, nút Submit Proof. Kết quả chính thức do TS chốt ở SCR-F2-022. |
| 22 | `SCR-F2-022` | Verify & Finalize Customs Clearance Result | UC-29b | TS | Dialog | Giao diện thẩm định hải quan: Hiển thị ảnh chứng từ do Driver gửi, Mã MRN chính thức, Phân luồng (GREEN/ORANGE/RED), Thời hạn Sổ Carnet, Kết quả chính thức. Nút Finalize Record hoặc Reject Proof. |

---

### Nhóm 8: Giám sát & Kiểm toán (TS, LM)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 23 | `SCR-F2-023` | ComplianceDossier Tracking Dashboard | UC-30 | TS, LM | Page | Dashboard tổng quan: KPI Cards (Total Active, Ready, Action Required, Urgent Risk), Bảng danh sách CDos (Mã Booking, Khách hàng, Tuyến, Ngày khởi hành, Progress %, Trạng thái). Bộ lọc theo trạng thái/rủi ro/tuyến. Nút Export Report (ALT-01). |
| 24 | `SCR-F2-024` | Audit History Timeline | UC-31 | TS, LM | Tab | Tab "Audit History" trong trang CDos Detail: Timeline dạng dòng thời gian (mới nhất trên cùng). Mỗi bản ghi: Timestamp, Action Type, Actor, Target Entity, Notes, IP. Bộ lọc theo loại hành động/người thực hiện. Link xem Version History (ALT-01). |

---

### Nhóm 9: Thành phần Dùng chung (Shared Components)

| # | Mã màn hình | Tên màn hình | Use Case | Actor | Loại | Mô tả |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 25 | `SCR-F2-025` | Document File Viewer | UC-20, UC-23, UC-24, UC-28b, UC-29b | TS, Customer | Dialog | Trình xem tệp tin (PDF/Image Viewer) cho phép xem trước DocumentVersion, BCP Clearance Sheet, Sổ ATA Carnet mà không cần tải về. Hỗ trợ zoom, xoay, chuyển trang. |
| 26 | `SCR-F2-026` | Generic Confirmation Dialog | Tất cả UC | Tất cả | Dialog | Hộp thoại xác nhận chung: "Are you sure...?" với nút Confirm / Cancel. Dùng cho Delete, Deactivate, Finalize, Submit actions. |
| 27 | `SCR-F2-027` | Error / Constraint Violation Alert | Tất cả EXC flows | Tất cả | Dialog / Toast | Thông báo lỗi nghiệp vụ: Trùng mã, Vi phạm ràng buộc tham chiếu, Thiếu quyền (403), Dung lượng file vượt quá, Sai định dạng tệp, v.v. |
| 28 | `SCR-F2-028` | Success Notification Toast | Tất cả UC | Tất cả | Toast | Thông báo thành công tạm thời (auto-dismiss sau 3-5s): "Saved successfully", "Submitted successfully", "Record finalized", v.v. |

---

**Tổng cộng Phần A: 28 màn hình tối thiểu**

---

## Phần B: Danh sách Màn hình UX-Oriented (Bổ sung & Tách nhằm Nâng cao Trải nghiệm)

Các màn hình dưới đây **không bắt buộc** để hoàn thành nghiệp vụ, nhưng **nâng cao đáng kể trải nghiệm người dùng (UX)**, giảm tải nhận thức và tăng hiệu suất thao tác.

### Bổ sung mới (Screens không có trong danh sách tối thiểu)

| # | Mã màn hình | Tên màn hình | Nguồn gốc | Actor | Loại | Lý do UX |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 29 | `SCR-F2-UX-001` | Quick Action Sidebar (CDos Detail) | UC-19, 23, 24, 25, 26, 27 | TS | Section | **Giảm số lần click:** Panel bên phải trang CDos Detail hiển thị danh sách DR cần hành động gấp (MISSING, REJECTED, UPLOADED chờ duyệt). TS nhấp trực tiếp để mở Review Panel mà không cần cuộn tìm. |
| 30 | `SCR-F2-UX-002` | Drag & Drop Multi-file Upload Zone | UC-21, UC-22 | Customer | Section | **Cải thiện trải nghiệm tải file:** Thay vì File Selector truyền thống, cho phép Customer kéo thả nhiều tệp/ảnh trang rời vào vùng upload trực quan. Hiển thị thumbnail preview và thanh tiến trình upload. |
| 31 | `SCR-F2-UX-003` | DR Checklist Progress per Horse | UC-20 | Customer, TS | Section | **Trực quan hóa:** Tách riêng checklist DR theo từng con ngựa dạng Card/Accordion. Mỗi con ngựa hiển thị tên + ảnh + mini progress bar, giúp Customer nhanh chóng biết con ngựa nào còn thiếu giấy tờ. |
| 32 | `SCR-F2-UX-004` | Notification Inbox / Bell Icon Panel | UC-24, UC-25, UC-28a, UC-29a | Tất cả | Section | **Trung tâm thông báo:** Panel dropdown từ biểu tượng chuông. Hiển thị danh sách thông báo mới (DR bị từ chối, nhắc nhở nộp bổ sung, BCP Proof chờ duyệt). Nhấp vào thông báo sẽ điều hướng thẳng tới màn hình tương ứng. |
| 33 | `SCR-F2-UX-005` | Side-by-Side Document Comparison | UC-22, UC-24 | TS | Dialog | **So sánh phiên bản:** Khi TS thẩm định DocumentVersion v2, cho phép mở song song v1 bên trái và v2 bên phải để so sánh trực tiếp sự khác biệt giữa bản cũ và bản mới. |
| 34 | `SCR-F2-UX-006` | Microchip Verification Checklist | UC-28b | TS | Section | **Tách riêng từ SCR-F2-020:** Danh sách mã Microchip dạng checklist có checkbox. TS tick từng mã đã đối chiếu khớp với giấy BCP. Hệ thống chỉ cho phép Finalize khi tick đủ 100%. |
| 35 | `SCR-F2-UX-007` | Urgent Risk CDos Alert Banner | UC-30 | TS, LM | Section | **Cảnh báo nổi bật:** Banner đỏ cố định ở đầu Dashboard hiển thị số CDos rủi ro cao (sắp khởi hành trong 7 ngày nhưng chưa hoàn thành), kèm nút "View Urgent" để lọc nhanh. |
| 36 | `SCR-F2-UX-008` | Export Report Format Selector | UC-30 (ALT-01) | TS, LM | Dialog | **Tách riêng xuất báo cáo:** Hộp thoại chọn định dạng (.xlsx / .pdf), phạm vi dữ liệu (tất cả / theo bộ lọc hiện tại), và xác nhận tải về. |
| 37 | `SCR-F2-UX-009` | Real-time Booking Status Change Alert | UC-18 (EXC-03), BR-020 | TS | Dialog | **Cảnh báo xung đột real-time:** Overlay hiển thị khi TS đang thao tác CDos mà Booking bất ngờ bị chuyển trạng thái (CANCELLED / DRAFT do Customer thương lượng). Nút "Acknowledge & Close" buộc TS xác nhận đã đọc cảnh báo. |
| 38 | `SCR-F2-UX-010` | Mobile Trip Status Hub (Escort/Driver) | UC-28a, UC-29a | Escort, Driver | Page | **Trang hub di động chuyên dụng:** Trang chủ giao diện di động cho Escort/Driver hiển thị chuyến đi hiện tại, danh sách điểm dừng (BCP, Customs, Rest Stop) dạng Timeline dọc. Mỗi điểm dừng có nút hành động nhanh (Submit BCP Proof, Submit Customs Proof). |

### Tách nhỏ từ màn hình tối thiểu (Splitting for UX)

| # | Màn hình gốc | Tách thành | Lý do tách |
| :--- | :--- | :--- | :--- |
| 39 | `SCR-F2-008` (CDos Detail TS View) | Tách thành 3 Tab riêng: **Tab Overview** (trạng thái chung + Progress Bar), **Tab DossierRequirements** (bảng danh sách DR), **Tab Authority & Inspection** (Submission, Review Result, BCP, Customs) | Trang CDos Detail chứa quá nhiều thông tin từ 8 UC khác nhau. Tách tab giúp giảm tải nhận thức (Cognitive Load), TS chỉ tập trung vào 1 nhiệm vụ tại 1 thời điểm. |
| 40 | `SCR-F2-014` (Document Review Panel) | Tách thành 2 bước: **Bước 1 - Document Viewer** (xem tệp full-screen), **Bước 2 - Review Decision Form** (chọn Verify/Reject, nhập ghi chú) | Giúp TS tập trung soi giấy tờ trước (bước 1) rồi mới ra quyết định (bước 2), tránh vội vã bấm nút khi chưa đọc hết tài liệu. |

---

**Tổng cộng Phần B: 12 màn hình UX bổ sung/tách**

---

## Tổng hợp

| Phần | Số lượng | Mục đích |
| :--- | :--- | :--- |
| **A - Màn hình Tối thiểu** | 28 | Đủ để hoàn thành 100% nghiệp vụ Flow 2 (Main, Alt, Exc flows) |
| **B - Màn hình UX-Oriented** | 12 | Nâng cao trải nghiệm, giảm tải nhận thức, tăng hiệu suất thao tác |
| **Tổng cộng** | **40** | Bao phủ toàn bộ UC-16 → UC-31 (bao gồm UC-28a/b, UC-29a/b) |
