# Ma Trận Phân Quyền & Ma Trận Trách Nhiệm RACI Toàn Hệ Thống (RBAC & RACI Matrix)
## Cross-Border Racehorse Transport System — Specification v2.0

> **Mã tài liệu**: `SPEC-RBAC-RACI`  
> **Áp dụng cho**: 6 Nhóm tác nhân (`Customer`, `Logistics Manager`, `Transport Specialist`, `Fleet & Route Coordinator`, `Driver`, `Escort`).  
> **Mục tiêu**: Phân định ranh giới thẩm quyền, quyền hạn trên giao diện (UI) và API endpoint, ngăn chặn xung đột vai trò hoặc rò rỉ dữ liệu tài sản giá trị cao.

---

## 📑 Mục Lục

1. [Phần 1: Định Nghĩa 6 Vai Trò Người Dùng (Role Definitions)](#phần-1-định-nghĩa-6-vai-trò-người-dùng-role-definitions)
2. [Phần 2: Ma Trận Phân Quyền Thao Tác (CRUD Permission Matrix)](#phần-2-ma-trận-phân-quyền-thao-tác-crud-permission-matrix)
3. [Phần 3: Ma Trận Trách Nhiệm RACI Theo 6 Luồng Nghiệp Vụ](#phần-3-ma-trận-trách-nhiệm-raci-theo-6-luồng-nghiệp-vụ)
4. [Phần 4: Chính Sách Bảo Mật Dữ Liệu & Khả Năng Hiển Thị (Data Visibility Policy)](#phần-4-chính-sách-bảo-mật-dữ-liệu--khả-năng-hiển-thị-data-visibility-policy)

---

## Phần 1: Định Nghĩa 6 Vai Trò Người Dùng (Role Definitions)

| Vai trò (Role) | Mã hệ thống | Phân loại | Mục tiêu cốt lõi |
|---|---|---|---|
| **Khách Hàng (Chủ ngựa / CLB)** | `ROLE_CUSTOMER` | Tác nhân Bên ngoài (External) | Đặt chuyến, tải lên hồ sơ ngựa, theo dõi hành trình thời gian thực, nghiệm thu và đánh giá dịch vụ. |
| **Quản Lý Logistics** | `ROLE_LOGISTICS_MANAGER` | Nội bộ Quản lý (Internal Operations) | Tiếp nhận & thẩm định đơn hàng, phân công nhân sự, quản trị chi phí, phê duyệt ngoại lệ và báo cáo KPI. |
| **Chuyên Viên Kiểm Dịch** | `ROLE_TRANSPORT_SPECIALIST` | Nội bộ Chuyên môn (Internal Compliance) | Quản lý quy định thú y các nước, kiểm tra hồ sơ ngựa, xin cấp EHC, khai báo TRACES-NT/CHED-A và làm việc với hải quan. |
| **Điều Phối Viên Đội Xe** | `ROLE_FLEET_COORDINATOR` | Nội bộ Kỹ thuật (Internal Fleet) | Quản lý xe tải/thùng bay, thiết kế tuyến đường tối ưu, đặt trạm dừng nghỉ 24h, điều phối tài xế và tái lập lộ trình khi có biến động. |
| **Tài Xế Vận Chuyển** | `ROLE_DRIVER` | Nội bộ Hiện trường (Field Operations) | Vận hành phương tiện, cập nhật mốc hành trình, báo cáo sự cố xe/giao thông và thực hiện bàn giao e-POD. |
| **Nhân Viên Đi Kèm** | `ROLE_ESCORT` | Nội bộ Hiện trường (Field Operations) | Chăm sóc sức khỏe, ghi nhận nhật ký trạng thái ngựa, và báo cáo sự cố y tế khẩn cấp trong suốt chuyến đi. |

---

## Phần 2: Ma Trận Phân Quyền Thao Tác (CRUD Permission Matrix)

> **Thông tin Thao tác**: 
> - **C (Create)**: Tạo mới
> - **R (Read)**: Xem / Đọc
> - **U (Update)**: Chỉnh sửa / Cập nhật
> - **D (Delete)**: Xóa
> - **-**: Không có quyền
>
> **Phạm vi quyền (Scope Modifiers)**:
> - **.A (All)**: Tất cả bản ghi trên toàn hệ thống.
> - **.O (Own)**: Chỉ bản ghi do chính tài khoản tạo ra, sở hữu hoặc thuộc về cá nhân.
> - **.P (Partly)**: Thao tác một phần (chỉ khi đơn ở trạng thái PENDING, thuộc tính bị giới hạn hoặc trong phạm vi nhiệm vụ được phân công).
>
> **Quy tắc gộp ký hiệu**:
> - Thao tác có cùng Scope Modifier được viết gộp: CRUD.O, CRUD.A, CRU.O, RU.O, CR.O, UD.P.
> - Thao tác khác Scope Modifier được viết tách nhau bằng dấu phẩy: CR.O, UD.P hoặc R.A, U.P.
>
> **Danh sách 7 Actor**:
> - **GUE**: Guest (Khách vãng lai chưa đăng nhập)
> - **CUS**: Customer (Khách hàng - Chủ sở hữu / CLB đua ngựa)
> - **LM**: Logistics Manager (Quản lý Điều hành Logistics)
> - **TS**: Transport Specialist (Chuyên viên Pháp lý & Kiểm dịch)
> - **FC**: Fleet & Route Coordinator (Điều phối viên Đội xe & Lộ trình)
> - **DRV**: Driver (`DRIVER` - Tài xế vận chuyển)
> - **ESC**: Escort (Nhân viên đi kèm & Chăm sóc ngựa)

### 📊 BẢNG PHÂN QUYỀN FLOW 1 (ACCOUNT & BOOKING MANAGEMENT)

| Entity / Object | GUE | CUS | LM | TS | FC | DRV | ESC |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Account** | C.O | RU.O | RU.O, CRUD.E | RU.O | RU.O | RU.O | RU.O |
| **Customer** | - | RU.O | R.A | R.A | R.A | R.P | R.P |
| **Employee** | - | - | CRUD.A | R.O, R.P | R.O, R.P | R.O, R.P | R.O, R.P |
| **Horse** | - | CRUD.O | R.A | R.A | R.A | R.P | R.P |
| **Booking** | - | CR.O, UD.P | R.A, U.P | R.P | R.P | R.P | R.P |
| **BookingStatusHistory** | - | R.O | R.A | R.P | R.P | R.P | R.P |
| **Transport** | - | R.O | CRUD.A | R.A | R.A | R.P | R.P |

#### 💡 Ghi chú giải thích chi tiết nghiệp vụ Flow 1

- **Account (Tài khoản)**:
  - **GUE**: Có quyền `C.O` khi tự đăng ký tài khoản Customer qua Email/Password + OTP hoặc Google OAuth (UC-01).
  - **CUS, LM, TS, FC, DRV, ESC**: Có quyền `RU.O` để đăng nhập (UC-02), thay đổi mật khẩu (UC-04), cập nhật hồ sơ cá nhân (UC-05-a) và đăng xuất (UC-06) cho chính phiên làm việc của mình.
  - **LM (`CRUD.E`)**: Chỉ `LOGISTICS_MANAGER` có toàn quyền tạo mới, xem, sửa vai trò/isActive và khóa/xóa mềm tài khoản **Employee** (`UC-05-b`); không quản lý/sửa tài khoản Customer (`CRUD.A` trên `Employee`).
- **Customer (Hồ sơ Khách hàng)**:
  - **CUS**: Có quyền `RU.O` để xem và cập nhật thông tin hồ sơ cá nhân của chính mình (UC-05-a).
  - **LM, TS, FC**: Có quyền `R.A` để tra cứu thông tin khách hàng phục vụ kiểm duyệt và làm thủ tục.
  - **DRV, ESC**: Có quyền `R.P` để xem thông tin liên hệ của khách hàng thuộc chuyến vận chuyển mà mình được giao nhiệm vụ.
- **Horse (Thông tin Ngựa đua)**:
  - **CUS**: Có quyền `CRUD.O` để khai báo, chỉnh sửa, xem hoặc xóa mềm thông tin ngựa đua thuộc quyền sở hữu của mình (chặn sửa/xóa khi ngựa đang thuộc Booking `PENDING` hoặc `APPROVED`, UC-08-a).
  - **LM, TS, FC**: Có quyền `R.A` xem danh sách ngựa đua để thẩm định và làm hồ sơ kiểm dịch/lộ trình.
  - **DRV, ESC**: Có quyền `R.P` xem thông tin chi tiết các con ngựa trên chuyến đi được phân công.
- **Booking (Yêu cầu Vận chuyển)**:
  - **CUS**: `CR.O`: Tạo yêu cầu mới (UC-07) và xem danh sách/chi tiết yêu cầu của riêng mình (UC-11, UC-12). `UD.P`: Cập nhật thông tin/danh sách ngựa (UC-08-b, UC-09 — giữ nguyên `PENDING`) hoặc hủy yêu cầu (UC-10), chỉ thực hiện được khi đơn ở trạng thái `PENDING`.
  - **LM**: `R.A`: Xem toàn bộ danh sách và chi tiết yêu cầu (UC-11, UC-12). `U.P`: Phê duyệt (UC-13), Từ chối (UC-14) khi đơn `PENDING`, hoặc Hủy đàm phán `APPROVED` trước khi xe chạy (`UC-10` ALT-02, B12).
  - **TS, FC (`R.P`)**: Xem thông tin các Booking `APPROVED` được giao nhiệm vụ thông qua Flow 3 (`UC-32`, API `AB1`/`AB2`) sau khi `TransportPlan` đã đặt cọc và phân công Đợt 1; không gọi API Flow 1 `UC-11`/`UC-12`.
- **BookingStatusHistory (Nhật ký Trạng thái Yêu cầu)**:
  - Là dữ liệu bất biến (Read-only Audit Trail) chỉ ghi nhận các mốc chuyển trạng thái `{ SUBMIT, APPROVE, REJECT, CANCEL }` (`BR-025`). Ở Flow 1 (`UC-15`), chỉ `CUSTOMER` (đơn của mình) và `LOGISTICS_MANAGER` (tất cả) truy cập trực tiếp.
- **Transport (Chuyến vận chuyển thực tế)**:
  - Tự động được khởi tạo ở trạng thái `CREATED` (`TR-YYYYMMDD-XXXX`) ngay khi LM phê duyệt Booking (`APPROVED`) ở UC-13 (`BR-044`). Kế hoạch vận chuyển tổng quát (`TransportPlan`) do LM chủ động bấm Tạo ở `UC-34`. LM nắm quyền quản lý toàn bộ (`CRUD.A`), trong khi Khách hàng và các vai trò vận hành khác chỉ có quyền xem theo phạm vi sở hữu/nhiệm vụ.

### 🛂 BẢNG PHÂN QUYỀN FLOW 2: QUẢN LÝ HỒ SƠ PHÁP LÝ & KIỂM DỊCH THÔNG QUAN

| Entity / Object | GUE | CUS | LM | TS | FC | DRV | ESC |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **ComplianceRequirement** | - | - | R.A | CRUD.A | - | - | - |
| **DossierTemplate** | - | - | R.A | CRUD.A | - | - | - |
| **ComplianceDossier** | - | R.O | R.A | CRU.A | - | - | - |
| **DossierRequirement** | - | R.O | R.A | CRUD.A | - | - | - |
| **ComplianceDocument** | - | CRU.O | R.A | R.A | - | - | - |
| **DocumentReview** | - | R.O | R.A | CR.A | - | - | - |
| **DocumentRequest** | - | R.O | R.A | CRU.A | - | - | - |
| **AuthoritySubmission** | - | R.O | R.A | CRU.A | - | - | - |
| **QuarantineProof** | - | R.O | R.A | RU.A | - | CR.P | CR.P |
| **CustomsClearanceProof** | - | R.O | R.A | RU.A | - | CR.P | - |

#### 💡 Ghi chú giải thích nghiệp vụ Flow 2:

- **ComplianceRequirement & DossierTemplate (Danh mục quy định & Bộ hồ sơ mẫu)**:
  - TS có toàn quyền `CRUD.A` để tạo, cập nhật, xem và xóa mềm các quy định pháp lý, kiểm dịch hải quan và bộ mẫu giấy tờ (UC-16, UC-17). LM có quyền xem `R.A` để giám sát.
- **ComplianceDossier & DossierRequirement (Hồ sơ chuyến đi & Yêu cầu giấy tờ)**:
  - TS thực hiện `CRU.A` trên `ComplianceDossier` (khởi tạo ở UC-18, chuyển sẵn sàng nộp ở UC-23, theo dõi tiến độ/lịch sử ở UC-30, UC-31) và `CRUD.A` trên `DossierRequirement` (thêm/sửa/miễn trừ/xóa mềm mục tùy chọn ở UC-19). `ComplianceDossier` tuyệt đối không được chuyển ngược trạng thái về `DRAFT`. Lộ trình dự phòng `BACKUP` dùng chung hồ sơ `MAIN`; chỉ khi chuyến đi phát sinh sự cố quay đầu (`RETURN`), hệ thống tự động sinh thêm hồ sơ bổ sung loại `EXTRA` (BR-048) để xét duyệt song song `MAIN + EXTRA`.
  - CUS có quyền `R.O` để xem checklist tình trạng hồ sơ chuyến vận chuyển của mình (UC-20; ẩn hồ sơ `DRAFT`).
- **ComplianceDocument (Giấy tờ do khách hàng cung cấp)**:
  - CUS là vai trò **duy nhất** được `CRU.O` để tải lên (UC-21 - hỗ trợ đính kèm nhiều tệp/ảnh rời trong 1 DocumentVersion theo BR-039) hoặc cập nhật/thay thế giấy tờ mới khi file bị sai/hết hạn (UC-22 - cập nhật đè tại chỗ khi chưa duyệt theo BR-040) cho các chuyến đi của mình.
  - TS **không được nộp/sửa giấy tờ thay Customer** (chỉ có quyền đọc `R.A` để thẩm định và tạo `DocumentReview` / `DocumentRequest`).
- **DocumentReview & DocumentRequest (Kiểm duyệt & Yêu cầu bổ sung)**:
  - TS ghi nhận đánh giá bất biến (`CR.A` - UC-23, không có thu hồi/sửa xóa) hoặc phát yêu cầu chỉnh sửa/bổ sung giấy tờ (`CRU.A` - UC-24, UC-25).
  - CUS xem kết quả kiểm duyệt (`R.O`) và xem yêu cầu bổ sung (`R.O`; trạng thái `DocumentRequest` tự động chuyển `FULFILLED` khi CUS tải lên phiên bản mới qua UC-22).
- **AuthoritySubmission, QuarantineProof & CustomsClearanceProof (Cơ quan chức năng, Kiểm dịch BCP & Hải quan)**:
  - TS có quyền `CRU.A` ghi nhận nộp hồ sơ tới Hải quan/Kiểm dịch và cập nhật kết quả xét duyệt (UC-26, UC-27). CUS và LM xem kết quả ở mức `R.O` và `R.A`.
  - DRV và ESC nộp nhanh bằng chứng kiểm dịch tại BCP (`CR.P` trên `QuarantineProof`, UC-28a); DRV nộp nhanh bằng chứng thông quan hải quan (`CR.P` trên `CustomsClearanceProof`, UC-29a) cho chuyến được phân công. TS thẩm định, xác minh và chốt bất biến (`RU.A`, UC-28b, UC-29b). LM có quyền xem `R.A`.

### 🚚 BẢNG PHÂN QUYỀN FLOW 3: LẬP KẾ HOẠCH LỘ TRÌNH & ĐIỀU PHỐI PHƯƠNG TIỆN

| Entity / Object | GUE | CUS | LM | TS | FC | DRV | ESC |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **TransportPlan** | - | - | CRUD.A | R.A | CRU.A | R.P | R.P |
| **RoutePlan** | - | R.P | CRU.A | R.A | CRUD.A | R.P | R.P |
| **Location** | - | R.A | CRU.A | R.A | CRUD.A | R.A | R.A |
| **Route** | - | R.P | CRU.A | R.A | CRUD.A | R.A | R.A |
| **Vehicle** | - | - | R.A | - | CRUD.A | R.P | - |
| **TransportProvider** | - | - | CRU.A | R.A | CRU.A | - | - |

#### 💡 Ghi chú giải thích nghiệp vụ Flow 3:

- **TransportPlan (Kế hoạch vận chuyển tổng thể)**:
  - Tự động được hệ thống khởi tạo ở trạng thái `DRAFT` ngay khi `Booking` chuyển sang `APPROVED` (BR-044). LM nắm quyền `CRUD.A` cao nhất để rà soát, cấu hình các tham số và phê duyệt phương án tổng thể. Tiện ích Báo giá / Xuất hóa đơn (`Quotation / Export Invoice`) hoàn toàn độc lập và tuyệt đối không làm thay đổi trạng thái của bất kỳ thực thể nào trong 4 thực thể: `Booking`, `Transport`, `TransportPlan`, `RoutePlan`.
  - FC có quyền `CRU.A` để xây dựng và đề xuất phương án lập kế hoạch. TS xem `R.A` để đối chiếu hồ sơ.
  - DRV & ESC có quyền `R.P` xem kế hoạch của chuyến đi mà mình được phân công.
- **RoutePlan (Kế hoạch tuyến đường chi tiết)**:
  - FC giữ quyền `CRUD.A` vì là đơn vị chuyên trách thiết lập chuỗi tuyến đường, trạm dừng nghỉ, tiếp nhiên liệu và điều chỉnh lộ trình khi có biến cố.
  - LM có quyền `CRU.A` để phê duyệt/điều chỉnh. CUS, DRV, ESC có quyền `R.P` để xem lộ trình chi tiết thuộc chuyến đi liên quan.
- **Location & Route (Danh mục Địa điểm & Chặng đường Master Data)**:
  - FC có quyền `CRUD.A` quản lý danh mục địa điểm (sân bay, cửa khẩu, trạm kiểm dịch, trạm dừng) và các chặng nối giữa 2 địa điểm.
  - Các vai trò vận hành khác có quyền xem (`R.A` / `R.P`) để phục vụ tra cứu và xem bản đồ lộ trình.
- **Vehicle (Phương tiện vận chuyển chuyên dụng)**:
  - FC quản lý toàn bộ `CRUD.A` danh sách xe tải chở ngựa chuyên dụng đường bộ (`Horse Truck`), thùng stalls, và tình trạng bảo dưỡng/sẵn sàng (BR-043).
  - DRV được xem `R.P` thông tin phương tiện mà mình được giao điều khiển.
- **TransportProvider (Nhà cung cấp dịch vụ vận tải)**:
  - LM và FC có quyền `CRU.A` để quản lý thông tin các đơn vị đối tác vận chuyển (hãng hàng không, đơn vị xe tải vệ tinh, phà biển) và gán vào kế hoạch vận chuyển.

### 📍 BẢNG PHÂN QUYỀN FLOW 4: CẬP NHẬT TRẠNG THÁI & NHẬT KÝ HÀNH TRÌNH

| Entity / Object | GUE | CUS | LM | TS | FC | DRV | ESC |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Transport (Tiến độ & Tracking)** | - | R.O | CRUD.A | R.A | R.A, U.P | RU.P | R.P |
| **HorseHealthLog** | - | R.O | R.A | R.A | R.A | R.P | CRU.O, R.P |

#### 💡 Ghi chú nghiệp vụ Flow 4:

- **Transport (Trạng thái chuyến đi & Vị trí Realtime)**:
  - Chặng đang chạy được hệ thống xác định theo thời gian thực là **Active `RoutePlanRoute`** (BR-046). DRV được `RU.P` để xem chặng vận chuyển mình phụ trách trên giao diện Mobile tinh gọn và chia sẻ tọa độ GPS realtime định kỳ 15 giây/lần từ trình duyệt di động (UC-53). 
  - Nghiệp vụ cập nhật trạng thái chặng thủ công (UC-50) bị loại bỏ; hệ thống không sử dụng bảng nhật ký `LegStatusHistory`. Toàn bộ tiến độ chặng được hệ thống tracking tự động dựa trên luồng tọa độ GPS và các mốc Biên bản bàn giao `HandoverRecord` theo BR-045, BR-046.
  - Dữ liệu GPS được xử lý qua bộ nhớ đệm/WebSocket và **không lưu vết** vào CSDL (No GPS Persistence theo BR-046). Khi mất sóng rồi có lại, hệ thống vẽ tiếp cung đường từ điểm kết nối lại. Mốc kết thúc thực tế (`actual_end_at`) được GPS tự động ghi nhận khi xe vào bán kính điểm đến (với phương án dự phòng fallback theo mốc hoàn thành `HandoverRecord` cuối cùng theo BR-045).
  - CUS, LM, FC có quyền xem vị trí và tiến độ thời gian thực trên bản đồ (`R.O` / `R.A`). FC có quyền `U.P` để can thiệp/điều chỉnh kế hoạch khi có biến cố.
- **HorseHealthLog (Nhật ký sức khỏe & trạng thái ngựa)**:
  - ESC có quyền `CRU.O`, `R.P` để tạo mới, xem và cập nhật nhật ký kiểm tra định kỳ/đột xuất (nhiệt độ, nhịp tim, khẩu phần ăn, mức độ stress, đính kèm nhiều đường dẫn ảnh thực tế `Multi-photo URLs` theo BR-049 - UC-51, UC-52) cho các con ngựa mình trực tiếp phụ trách.
  - CUS được `R.O` để theo dõi tình trạng sức khỏe ngựa của mình trên hành trình (UC-54). LM, TS, FC có quyền `R.A` xem toàn bộ nhật ký sức khỏe.

### 🚨 BẢNG PHÂN QUYỀN FLOW 5: XỬ LÝ SỰ CỐ, CHI PHÍ KHẨN CẤP & TÀI CHÍNH

| Entity / Object | GUE | CUS | LM | TS | FC | DRV | ESC |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **IncidentReport** | - | R.P | RU.A | R.A | RU.A | CRU.O | CRU.O |
| **VehicleIncidentDetail** | - | - | RU.A | - | RU.A | CRU.O | CRU.O |
| **HorseHealthIncidentDetail** | - | R.P | RU.A | RU.A | RU.A | CRU.O | CRU.O |
| **EmergencyCostRequest** | - | - | R.A, U.P | R.A | CR.O | CR.O | CR.O |
| **CostApprovalDecision** | - | - | CRU.A | - | R.O | R.O | R.O |
| **Invoice** | - | R.O | CRUD.A | - | - | - | - |
| **InvoiceItem** | - | R.O | CRUD.A | - | - | - | - |
| **Receipt** | - | CR.O | RU.A | - | - | - | - |
| **InvoiceStatusHistory** | - | R.O | R.A | - | - | - | - |
| **FinancialReport** | - | R.O | CR.A | - | - | - | - |

#### 💡 Ghi chú nghiệp vụ Flow 5:

- **IncidentReport & Details (Báo cáo & Chi tiết sự cố)**:
  - DRV và ESC đều được `CRU.O` tạo và cập nhật sự cố xe/giao thông (UC-55, kèm nhiều ảnh hiện trường theo BR-049) lẫn sự cố sức khỏe ngựa (UC-56). FC không tạo sự cố. DRV/ESC xem được mọi sự cố của chuyến mình được phân công, kể cả sự cố do người khác báo (ghi bằng `CRU.O` cho phần mình tạo).
  - DRV/ESC tự đánh dấu đã xử lý (`RESOLVED`) khi chưa có chi phí (UC-60 ALT-02) và được tăng, không giảm, mức độ nghiêm trọng (`severity`). Chỉ LM đóng (có chi phí) hoặc hủy sự cố.
  - LM, FC có quyền `RU.A` để xem tổng quan, điều phối xử lý khẩn cấp; TS chỉ đọc sự cố (`R.A`) và chi phí khẩn cấp (`R.A`), riêng sự cố sức khỏe ngựa TS có `RU.A`. CUS `R.P`: nhận thông báo và xem chi tiết (chỉ đọc, ẩn chi phí / nút hành động / SĐT) của sự cố HIGH/CRITICAL thuộc Booking của mình.
- **EmergencyCostRequest & CostApprovalDecision (Chi phí khẩn cấp & Duyệt chi)**:
  - DRV, ESC, FC có quyền `CR.O` gửi yêu cầu đề xuất chi phí phát sinh ngoài dự kiến (sửa xe, kéo xe, mua thuốc thú y khẩn cấp, thuê chuồng cấp cứu).
  - LM giữ quyền `CRU.A` ra quyết định phê duyệt/từ chối mức chi và lý do duyệt. Người đề xuất (DRV, ESC, FC) xem kết quả ở mức `R.O`.
- **Invoice, Receipt & FinancialReport (Tài chính & Thanh toán)**:
  - LM có toàn quyền `CRUD.A` tạo hóa đơn, tính toán khoản mục (bao gồm cả chi phí khẩn cấp được quy đổi vào hóa đơn) và tạo báo cáo tài chính tổng hợp chuyến đi (FinancialReport). Tiện ích báo giá / xuất hóa đơn độc lập, không thay đổi trạng thái của Booking, Transport, TransportPlan, RoutePlan (BR-044).
  - CUS có quyền `R.O` xem hóa đơn, báo cáo tài chính chuyến đi của mình và `CR.O` thực hiện thanh toán/tải lên chứng từ xác nhận thanh toán (Receipt). LM xác nhận thanh toán `RU.A`.

### 📝 BẢNG PHÂN QUYỀN FLOW 6: BÀN GIAO, KHUYẾN NẠI & NGHIỆM THU CHUYẾN ĐI

| Entity / Object | GUE | CUS | LM | TS | FC | DRV | ESC | PRV |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **HandoverRecord** | - | R.O, U.P | CRU.A | R.A | CRU.A | CRU.P | CRU.P | CRU.P |
| **Claim** | - | CR.O, U.P | RU.A | R.A | - | - | - | - |
| **ClaimResolution** | - | R.O | CRU.A | R.A | - | - | - | - |

#### 💡 Ghi chú nghiệp vụ Flow 6:

- **HandoverRecord (Biên bản bàn giao)**:
  - Mở rộng hỗ trợ 4 mô hình bàn giao linh hoạt: `Customer ↔ Employee`, `Employee ↔ Employee`, `TransportProvider ↔ Employee`, `TransportProvider ↔ Customer` (BR-047).
  - DRV, ESC và Đại diện đối tác vận tải ngoài (`PRV` - `TransportProvider`) có quyền `CRU.P` lập và ký số biên bản bàn giao thực tế tại điểm đón, điểm trả hoặc các trạm trung chuyển/cửa khẩu (ký nhận thể trạng ngựa, giấy tờ đính kèm, trang thiết bị).
  - Biên bản bàn giao hoàn thành trước đó là căn cứ xác định mốc thời gian bắt đầu thực tế (`actual_start_at`) của chuyến đi/chặng tiếp theo, và là phương án dự phòng (`fallback`) ghi nhận thời gian kết thúc thực tế (`actual_end_at`) nếu mất tín hiệu GPS (BR-045).
  - FC & LM có quyền `CRU.A` lên kế hoạch các mốc bàn giao (PLANNED) và duyệt hoàn tất nghiệm thu bàn giao (COMPLETED).
  - CUS có quyền `R.O` xem biên bản bàn giao, và `U.P` ký nhận xác nhận tình trạng ngựa khi nhận bàn giao thực tế (UC-62).
- **Claim & ClaimResolution (Khiếu nại & Kết quả giải quyết)**:
  - CUS được `CR.O` khởi tạo hồ sơ khiếu nại (kèm bằng chứng, yêu cầu bồi thường) dựa trên biên bản bàn giao khi phát sinh hư hỏng/sự cố (trong vòng 24h theo BR-037), và `U.P` bổ sung thông tin khi khiếu nại chưa đóng.
  - LM có quyền `RU.A` xem, tiếp nhận khiếu nại và `CRU.A` tạo kết quả giải quyết/thỏa thuận bồi thường (ClaimResolution) sau khi hai bên thương lượng. CUS có quyền `R.O` xem phương án xử lý cuối cùng.

---

## Phần 3: Ma Trận Trách Nhiệm RACI Theo 6 Luồng Nghiệp Vụ (Use Case RACI Matrix)

> **Quy ước chuẩn mã RACI**:
> - **R (Responsible)**: Tác nhân trực tiếp thực hiện tác vụ, nhập liệu, xử lý trên giao diện hoặc gửi request.
> - **A (Accountable)**: Tác nhân chịu trách nhiệm cuối cùng phê duyệt, sở hữu kết quả hoặc kiểm soát toàn bộ vòng đời tác vụ.
> - **C (Consulted)**: Tác nhân được tham vấn chuyên môn, đóng góp ý kiến hoặc cung cấp dữ liệu phối hợp hai chiều.
> - **I (Informed)**: Tác nhân được hệ thống gửi thông báo kết quả, cập nhật tiến độ hoặc tra cứu thông tin một chiều.
> - **-**: Không tham gia vào Use Case.
>
> **Các cột tác nhân**:
> - **CUS**: Khách hàng (Chủ ngựa / CLB)
> - **LM**: Quản lý Điều hành Logistics
> - **TS**: Chuyên viên Pháp lý & Kiểm dịch
> - **FC**: Điều phối viên Đội xe & Lộ trình
> - **DRV**: Tài xế Vận chuyển
> - **ESC**: Nhân viên Đi kèm Chăm sóc Ngựa
> - **Khác**: GUE (Khách vãng lai) / SYS (Hệ thống tự động) / PRV (Đối tác vận tải thuê ngoài)

### 3.1 Flow 1: Quản lý Tài khoản và Yêu cầu Vận chuyển

| Mã UC | Tên Use Case | CUS | LM | TS | FC | DRV | ESC | Khác |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **UC-01** | Đăng ký tài khoản khách hàng | - | I | - | - | - | - | GUE: R, SYS: A |
| **UC-02** | Đăng nhập và phân quyền | R | R | R | R | R | R | GUE: R, SYS: A |
| **UC-03** | Quên / Khôi phục mật khẩu | R | R | R | R | R | R | GUE: R, SYS: A |
| **UC-04** | Thay đổi mật khẩu | R/A | R/A | R/A | R/A | R/A | R/A | SYS: C |
| **UC-05-a** | Cập nhật hồ sơ cá nhân | R/A | R/A | R/A | R/A | R/A | R/A | SYS: I |
| **UC-05-b** | Quản lý tài khoản nhân sự nội bộ | - | A/R | - | - | - | - | SYS: I (Chỉ LM; chỉ thao tác trên Employee) |
| **UC-06** | Đăng xuất hệ thống | R | R | R | R | R | R | SYS: A |
| **UC-07** | Tạo yêu cầu vận chuyển mới | R/A | I | I | I | - | - | SYS: I |
| **UC-08-a** | Quản lý danh sách ngựa sở hữu | R/A | I | I | - | - | - | SYS: - |
| **UC-08-b** | Quản lý ngựa tham gia và yêu cầu đặc biệt | R/A | I | C | C | - | - | SYS: - |
| **UC-09** | Cập nhật thông tin yêu cầu | R/A | I | I | I | - | - | SYS: I |
| **UC-10** | Hủy yêu cầu vận chuyển | R/A (PENDING) | A/R (APPROVED - ALT-02) | I | I | I | I | SYS: R (Cascade BR-078) |
| **UC-11** | Xem danh sách yêu cầu vận chuyển | R (Own) | R (All) | - | - | - | - | TS/FC xem qua Flow 3 UC-32 |
| **UC-12** | Xem chi tiết yêu cầu vận chuyển | R (Own) | R (All) | - | - | - | - | TS/FC xem qua Flow 3 UC-32 |
| **UC-13** | Phê duyệt yêu cầu vận chuyển | I | A/R | I | I | - | - | SYS: R (Chỉ tự động tạo `Transport CREATED` - BR-044) |
| **UC-14** | Từ chối yêu cầu vận chuyển | I | A/R | I | I | - | - | SYS: I |
| **UC-15** | Xem lịch sử thay đổi trạng thái | R (Own) | R (All) | I | I | - | - | SYS: - |

---

### 3.2 Flow 2: Quản lý Hồ sơ Pháp lý & Kiểm dịch Thông quan

| Mã UC | Tên Use Case | CUS | LM | TS | FC | DRV | ESC | Khác |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **UC-16** | Quản lý danh mục quy định | - | I | A/R | - | - | - | SYS: - |
| **UC-17** | Quản lý các bộ hồ sơ mẫu | - | I | A/R | - | - | - | SYS: - |
| **UC-18** | Áp dụng bộ hồ sơ mẫu cho chuyến vận chuyển | I | I | A/R | I | - | - | SYS: - |
| **UC-19** | Quản lý danh sách giấy tờ của hồ sơ chuyến đi | I | I | A/R | - | - | - | SYS: - |
| **UC-20** | Xem bộ hồ sơ pháp lý của chuyến vận chuyển | R (Own) | R | A/R | I | - | - | SYS: - |
| **UC-21** | Tải lên giấy tờ pháp lý / y tế | R/A | I | C (Reviewer) | - | - | - | SYS: - |
| **UC-22** | Cập nhật hoặc thay thế giấy tờ đã tải lên | R/A | I | C | - | - | - | SYS: - |
| **UC-23** | Xác nhận giấy tờ hợp lệ | I | I | A/R | - | - | - | SYS: - |
| **UC-24** | Yêu cầu chỉnh sửa / cung cấp lại giấy tờ | R (Nộp lại) | I | A/R | - | - | - | SYS: - |
| **UC-25** | Yêu cầu bổ sung giấy tờ còn thiếu | R (Bổ sung) | I | A/R | - | - | - | SYS: - |
| **UC-26** | Ghi nhận nộp bộ hồ sơ tới cơ quan chức năng | I | I | A/R | I | - | - | SYS: - |
| **UC-27** | Cập nhật kết quả xét duyệt hồ sơ | I | I | A/R | I | - | - | SYS: - |
| **UC-28a** | Nộp nhanh bằng chứng kiểm dịch tại trạm | - | I | C | - | R | R | SYS: - |
| **UC-28b** | Phê duyệt & Chốt bản ghi kiểm dịch | - | I | A/R | I | I | I | SYS: - (Customer xem tham chiếu qua Flow 2/Flow 5) |
| **UC-29a** | Nộp nhanh bằng chứng thông quan hải quan | - | I | C | - | R | - | SYS: - |
| **UC-29b** | Phê duyệt & Chốt bản ghi thông quan | - | I | A/R | I | I | - | SYS: - (Customer xem tham chiếu qua Flow 2/Flow 5) |
| **UC-30** | Theo dõi tiến độ hoàn thiện hồ sơ | - | R | A/R | - | - | - | SYS: - (Chỉ TS, LM) |
| **UC-31** | Xem lịch sử xử lý hồ sơ | - | R | A/R | - | - | - | SYS: - (Chỉ TS, LM; Customer bị chặn 403) |

---

### 3.3 Flow 3: Lập Kế hoạch Lộ trình & Điều phối Phương tiện

| Mã UC | Tên Use Case | CUS | LM | TS | FC | DRV | ESC | Khác |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **UC-32** | Xem danh sách yêu cầu vận chuyển đã được phê duyệt | - | R | R | A/R | - | - | SYS: - |
| **UC-33** | Tạo lộ trình | - | C/I | C | A/R | - | - | SYS: - |
| **UC-34** | Tạo kế hoạch tổng quát | I | A/R | C | C | - | - | SYS: - (LM bấm Tạo `DRAFT` TP1, `APPROVED` khi cọc PAID - BR-044) |
| **UC-35** | Chỉnh sửa kế hoạch tổng quát | - | A/R | C | C | - | - | SYS: - |
| **UC-36** | Phân công nhân sự | - | A/R | I | C | I | I | SYS: - |
| **UC-37** | Quản lý lộ trình dự phòng | - | C/I | C | A/R | - | - | SYS: - |
| **UC-38** | Xem lộ trình | R (Own) | R | R | A/R | R (Phụ trách) | R (Phụ trách) | SYS: - |
| **UC-39** | Cập nhật lộ trình | - | C | C | A/R | - | - | SYS: - |
| **UC-40** | Hủy lộ trình đang soạn thảo | - | I | - | A/R | - | - | SYS: - |
| **UC-41** | Quản lý đối tác vận chuyển | - | A/R | C | C/R | - | - | PRV: I |
| **UC-42** | Lựa chọn dịch vụ vận chuyển thuê ngoài | - | A/R | C | C/R | - | - | PRV: I |
| **UC-43** | Xem phương tiện chuyên dụng | - | R | - | A/R | R (Được gán) | - | SYS: - |
| **UC-44** | Thêm phương tiện chuyên dụng | - | I | - | A/R | - | - | SYS: - |
| **UC-45** | Cập nhật thông tin phương tiện | - | I | - | A/R | - | - | SYS: - |
| **UC-46** | Cập nhật trạng thái phương tiện | - | I | - | A/R | C | - | SYS: - |
| **UC-47** | Phê duyệt lộ trình trước khi khởi hành | I | A/R | C | R (Trình duyệt) | I | I | SYS: - |
| **UC-48** | Phê duyệt thay đổi lộ trình trong lúc vận chuyển | I | A/R | C (Xử lý EXTRA) | R (Đề xuất) | I | I | SYS: R (Tự động tạo hồ sơ EXTRA khi Return - BR-048) |

---

### 3.4 Flow 4: Cập nhật Trạng thái & Nhật ký Hành trình

| Mã UC | Tên Use Case | CUS | LM | TS | FC | DRV | ESC | Khác |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **UC-49a** | Xem tiến độ hành trình dành cho Điều phối & Quản lý | - | R | R | A/R | - | - | Chặng đang chạy là Active RoutePlanRoute (BR-046) |
| **UC-49b** | Xem tiến độ hành trình hiện trường | - | - | - | I | A/R | A/R | Mobile-first 3 tab tinh gọn, xem Active RoutePlanRoute |
| **UC-49c** | Theo dõi hành trình chuyến vận chuyển dành cho Khách hàng | A/R (Own) | I | - | - | - | - | Customer Portal ẩn dữ liệu chi phí nội bộ |
| **UC-50** | [KHÔNG SỬ DỤNG] Cập nhật trạng thái chặng | - | - | - | - | - | - | *(Deprecated - Tracking tự động qua GPS và HandoverRecord theo BR-045, BR-046)* |
| **UC-51** | Ghi nhật ký sức khỏe ngựa | I | I | I | I | I | A/R | Đính kèm nhiều link ảnh Multi-photo URLs (BR-049) |
| **UC-52** | Thêm ghi chú và hình ảnh tình trạng ngựa | I | I | I | I | I | A/R | Multi-photo URLs (BR-049) |
| **UC-53** | Theo dõi vị trí thực tế | R (View) | R | R | R | R (Bật GPS Mobile) | - | SYS: A (WebSocket GPS 15s, no DB persistence - BR-046, tính actual_end_at theo BR-045) |
| **UC-54** | Xem trạng thái ngựa | R (Own) | R | R | R | R | A/R | SYS: - |

---

### 3.5 Flow 5: Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp

| Mã UC | Tên Use Case | CUS | LM | TS | FC | DRV | ESC | Khác |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **UC-55** | Báo cáo sự cố phương tiện/giao thông | I | I/A | I | C | A/R | A/R | Cập nhật status (REPORTED $\rightarrow$ IN_PROGRESS $\rightarrow$ RESOLVED/CANCELLED). Driver tự đánh dấu RESOLVED tại chỗ nếu không phát sinh chi phí. mọi mức noti LM, RC, TS được phân công. Xóa Customer khỏi noti. |
| **UC-56** | Báo cáo sự cố sức khỏe ngựa khẩn cấp | I | I/A | C | I | A/R | A/R | Cập nhật status (REPORTED $\rightarrow$ IN_PROGRESS $\rightarrow$ RESOLVED/CANCELLED), sinh hiệu ban đầu bất biến. Escort tự đánh dấu RESOLVED tại chỗ nếu không phát sinh chi phí. mọi mức noti LM, RC, TS được phân công. Xóa Customer khỏi noti. |
| **UC-57** | Nhận thông báo cảnh báo khẩn cấp | I | A/R | I | A/R | I | I | Xóa hoàn toàn Customer khỏi noti incident. Phân cấp: mọi mức noti LM, RC, TS được phân công. Driver & Escort nhận noti Hold & Wait kèm LM Note khi RETURN bị từ chối. |
| **UC-58** | Quyết định lộ trình thủ công khi xảy ra sự cố | - | A | C | A/R | I | I | RC đề xuất RETURN lên LM khi BACKUP không xử lý được. LM duyệt kích hoạt RETURN (sinh hồ sơ EXTRA - BR-048); LM không duyệt thì Driver/Escort nhận thông báo Hold & Wait làm theo NOTE do LM ghi. LM có quyền tự kích hoạt RETURN khi nhận cảnh báo. |
| **UC-59** | Đề xuất chi phí phát sinh khẩn cấp | - | A (Phê duyệt) | - | R | R | R | SYS: - |
| **UC-60** | Xác nhận hoàn tất chi phí & đóng sự cố khẩn cấp | I | A/R | - | I | R | R | LM xác nhận quyết toán đóng sự cố. Driver & Escort có quyền tự đánh dấu đóng sự cố (status = RESOLVED) tại chỗ nếu xử lý tức thời không phát sinh chi phí mà không cần chờ cấp trên duyệt. |
| **UC-61** | Phê duyệt chi phí phát sinh khẩn cấp | - | A/R | - | I | I | I | SYS: - |

---

### 3.6 Flow 6: Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị

| Mã UC | Tên Use Case | CUS | LM | TS | FC | DRV | ESC | Khác |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **UC-62** | Xử lý biên bản bàn giao chặng hành trình | A/R (Khi bàn giao) | I/A | I | I | A/R | A/R | PRV: A/R (Khi có chặng thuê ngoài - BR-047); Xác định actual_start_at / actual_end_at fallback (BR-045) |
| **UC-63** | Gửi khiếu nại/claim khi nhận hàng | A/R | I | - | - | C | C | Thực hiện trong vòng 24h kể từ ký bàn giao (BR-037) |
| **UC-64** | Xử lý khiếu nại/claim | I | A/R | C | C | C | C | SYS: - |
| **UC-65** | Gửi thông báo hoàn tất tự động | I | I | I | I | I | I | SYS: A/R |
| **UC-66** | Quản lý tổng hợp thu chi thực tế | - | A/R | - | - | - | - | SYS: R (Tự động tổng hợp dữ liệu chi phí) |
| **UC-67** | Lập hóa đơn thanh toán | I | A/R | - | - | - | - | Tiện ích độc lập không làm đổi state Booking, Transport, TransportPlan, RoutePlan (BR-044) |
| **UC-68** | Phát hành hóa đơn cho khách hàng | I (Nhận hóa đơn) | A/R | - | - | - | - | SYS: I |
| **UC-69** | Xem danh sách / chi tiết hóa đơn | R (Own) | A/R (All) | - | - | - | - | Khách hàng chỉ xem hóa đơn của chính mình (BR-024) |
| **UC-70** | Ghi nhận thanh toán | R (Tải biên nhận) | A/R (Xác nhận) | - | - | - | - | SYS: I |
| **UC-71** | Điều chỉnh / hủy hóa đơn | I | A/R | - | - | - | - | Bắt buộc nhập lý do hủy/điều chỉnh |
| **UC-72** | Xem lịch sử trạng thái hóa đơn | R (Own) | A/R (All) | - | - | - | - | Audit trail bất biến tài chính |
| **UC-73** | Xem báo cáo tỷ lệ đúng giờ | - | A/R | I | I | - | - | Phục vụ đánh giá SLA vận hành |
| **UC-74** | Xem báo cáo tần suất sự cố | - | A/R | I | I | - | - | Đánh giá an toàn và bảo dưỡng |
| **UC-75** | Xem báo cáo so sánh thời gian vận chuyển | - | A/R | I | I | - | - | Tối ưu hóa kế hoạch cung đường |
| **UC-77** | Xem lịch sử vận chuyển | - | A/R | R | R | - | - | Xuất dữ liệu phục vụ pháp lý và tranh chấp bảo hiểm |

---

## Phần 4: Chính Sách Bảo Mật Dữ Liệu & Khả Năng Hiển Thị (Data Visibility Policy)

### 4.1 Chính sách Cách ly Dữ liệu Khách hàng (Multi-Tenant Customer Data Isolation)
- **Quy tắc tuyệt đối (Strict Isolation)**: Khách hàng (`CUSTOMER`) chỉ được phép truy xuất, xem và tương tác với các bản ghi thuộc quyền sở hữu của chính mình (`created_by = Current Customer ID`).
- **Phạm vi áp dụng**: Áp dụng triệt để đối với danh sách ngựa đua (`Horse`), yêu cầu đặt chuyến (`Booking`), hồ sơ kiểm dịch (`ComplianceDocument`), hóa đơn thanh toán (`Invoice`), biên bản bàn giao (`HandoverRecord`) và phiếu khiếu nại (`Claim`).
- **Ràng buộc hai tầng**: Cơ chế bảo vệ được thực thi đồng thời ở cả tầng Frontend (không hiển thị link, bộ lọc hoặc ID của khách hàng khác) và tầng Backend API (trả HTTP `404 Not Found` cho `Booking` / `Horse` theo BR-024 và Flow 1 R14 để chống dò ID, hoặc HTTP `403 Forbidden` tùy phạm vi thực thể).

### 4.2 Chính sách Phân định Thẩm quyền Tác nghiệp Nội bộ (Separation of Operational Duties)
- **Logistics Manager (LM)**: Nắm toàn quyền giám sát hệ thống (`Full Visibility`), phê duyệt đơn hàng, phân công nhân sự, quản trị chi phí phát sinh và phát hành hóa đơn.
- **Transport Specialist (TS)**: Chuyên trách nghiệp vụ hồ sơ pháp lý, danh mục kiểm dịch và làm việc với cơ quan cửa khẩu/BCP. TS không có quyền can thiệp vào phân công tài xế hoặc biểu phí hóa đơn.
- **Fleet & Route Coordinator (FC)**: Chuyên trách thiết kế lộ trình, quản lý danh mục phương tiện xe tải chở ngựa chuyên dụng (`Horse Truck`) và đối tác vận tải (`TransportProvider`). FC không có quyền chỉnh sửa hồ sơ kiểm dịch hoặc phê duyệt chi phí vượt ngân sách.

### 4.3 Chính sách Giới hạn Hiển thị cho Nhân sự Hiện trường (Field Crew Least-Privilege Access)
- **Tài xế (`Driver`) & Người đi kèm (`Escort`)**:
  - Giao diện thiết kế theo triết lý **Mobile-first tối giản**, loại bỏ hoàn toàn các chức năng quản trị hoặc dữ liệu tài chính nhạy cảm.
  - Chỉ được xem thông tin chuyến đi, chặng vận chuyển (Active `RoutePlanRoute`) và danh sách cá thể ngựa thuộc phạm vi nhiệm vụ được phân công (`Assigned Scope Only`).
  - Được quyền truy cập thông tin liên hệ khẩn cấp của Khách hàng để thực hiện thủ tục đón/trả và ký biên bản bàn giao (`HandoverRecord`). Tuyệt đối không được xem doanh thu, báo giá hay thông tin thương mại của đơn hàng.

### 4.4 Chính sách Luồng Tọa độ GPS & Dữ liệu Định vị Thời gian thực (BR-045, BR-046)
- **Không lưu vết GPS vào cơ sở dữ liệu (No GPS Persistence)**: Hệ thống không lưu vệt tọa độ GPS (breadcrumbs/waypoints) vào CSDL quan hệ. Tọa độ được thiết bị di động của Tài xế truyền định kỳ 15 giây/lần qua bộ nhớ đệm / WebSocket phục vụ hiển thị realtime trên bản đồ giám sát.
- **Quyền xem vị trí realtime**: Được mở cho Logistics Manager, Coordinator, Specialist và Khách hàng sở hữu chuyến đi.
- **Xử lý mất sóng**: Bản đồ vẽ cung đường tiếp nối từ điểm có lại tín hiệu, không nội suy giả lập đoạn mất sóng. Thời gian kết thúc thực tế (`actual_end_at`) được GPS tự động ghi nhận khi phương tiện tiến vào bán kính điểm đến (với phương án dự phòng fallback theo biên bản bàn giao hoàn thành).

### 4.5 Chính sách Bảo mật Tài chính & Độc lập Báo giá (BR-044)
- **Báo giá độc lập (Quotation Decoupling)**: Tiện ích báo giá và xuất hóa đơn là công cụ độc lập, tuyệt đối không làm thay đổi trạng thái của 4 thực thể vận hành cốt lõi: `Booking`, `Transport`, `TransportPlan`, `RoutePlan`.
- **Bảo mật biểu phí nội bộ**: Khách hàng chỉ nhìn thấy hóa đơn và các dòng phí phát hành dành riêng cho mình. Mọi thông tin về chi phí nội bộ (chi phí nhiên liệu, khấu hao xe, thù lao nhân sự, giá thỏa thuận với nhà xe phụ) đều được ẩn hoàn toàn đối với Khách hàng và nhân sự hiện trường.

### 4.6 Chính sách Bảo toàn Tính Bất biến của Nhật ký Kiểm toán (Immutable Audit Logs)
- Các bảng lịch sử hệ thống bao gồm `BookingStatusHistory`, `InvoiceStatusHistory`, các bản ghi kiểm duyệt hồ sơ `DocumentReview` và biên bản bàn giao `HandoverRecord` khi đã đóng là **dữ liệu bất biến (`Read-only / Immutable`)**.
- Tuyệt đối không cung cấp API hoặc giao diện cho phép cập nhật (`Update`) hoặc xóa bỏ (`Delete`) các bản ghi lịch sử này nhằm bảo đảm giá trị pháp lý khi phát sinh tranh chấp hoặc kiểm toán quốc tế.

