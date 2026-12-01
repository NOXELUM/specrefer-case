# Biên Bản Bàn Giao Kỹ Thuật Cho Backend (BE-handover.md)

> **Mã tài liệu:** `BE-handover.md`  
> **Thời điểm cập nhật:** 18/10/2026 — 10:45 (Giờ hệ thống)  
> **Dự án:** Cross-Border Racehorse Transport System (`swp391-cross-border-racehorse-transport-system`)  
> **Đối tượng tiếp nhận:** Nhóm phát triển Backend (.NET Core / ASP.NET)  
> **Căn cứ tài liệu & Hệ thống đối chiếu:**
> - **Backend Staging Swagger trực tiếp:** [`https://pegaxus-be-dev.onrender.com/swagger/index.html`](https://pegaxus-be-dev.onrender.com/swagger/index.html) *(134 endpoints thực tế)*
> - **Mã nguồn Frontend thực tế:** Kho mã nguồn `F:\@FPT\SWP391\pegaxus-fe` *(Đã kết nối API Hóa đơn & Phân công nhân sự Đợt 2; đang phát triển Biên bản bàn giao & GPS tracking)*
> - **Use Case Details hiện hành:** Thư mục [`use-case/use-case-details/`](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/) *(Chỉ các Use Case đã có đặc tả chi tiết)*
> - **API Contracts:** Các tệp [`api-contract/`](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/api-contract/) (`flow1.md`, `flow2.md`, `flow3.md`, `flow4.md`, `flow6.md`)
> - **Database Physical ERD V8:** [`dbdiagram/racehorse_transport_physical_erd_final_v8.dbml`](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/dbdiagram/racehorse_transport_physical_erd_final_v8.dbml)
> - **Biên bản kiểm toán trước:** [`handover.md`](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/handover.md), [`202610161705handover.md`](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/202610161705handover.md)

---

## 1. Nguyên Tắc Phân Định Phạm Vi Nghiệp Vụ (Scoping Rules)

Theo chỉ đạo dự án, **chỉ bàn giao các yêu cầu kỹ thuật thuộc các Use Case ĐÃ CÓ tài liệu đặc tả chi tiết ([`use-case-details`](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/use-case/use-case-details/))**. Các use case chưa có bản mô tả chi tiết được xếp vào giai đoạn sau và **loại trừ hoàn toàn** khỏi tài liệu này:

### 1.1. Ma trận phân loại Use Case In-Scope & Out-of-Scope

| Phân hệ (Flow) | Danh sách Use Case ĐƯỢC BÀN GIAO (In-Scope — Đã có UC Detail) | Danh sách Use Case LOẠI TRỪ (Out-of-Scope — Chưa có UC Detail) |
| :--- | :--- | :--- |
| **Flow 1: Tài khoản & Yêu cầu** | **UC-01 → UC-15** (Toàn bộ 15 Use Cases đầy đủ) | *Không có* |
| **Flow 2: Hồ sơ Pháp lý & Tuân thủ** | **UC-16 → UC-31** (Bao gồm UC-28a/b, UC-29a/b) | *Không có* |
| **Flow 3: Lập Kế hoạch & Điều phối** | **UC-32 → UC-48** (Toàn bộ 17 Use Cases đầy đủ) | *Không có* |
| **Flow 4: Giám sát Hành trình & Sức khỏe** | **UC-49, UC-51, UC-52, UC-53, UC-54**<br>*(Lưu ý: UC-50 đã bị loại bỏ/Deprecated theo BR-045/BR-046)* | *Không có* |
| **Flow 5: Xử lý Sự cố & Khẩn cấp** | **UC-55 → UC-61-b** (Đầy đủ 8 Use Cases: UC-55, 56, 57, 58, 59, 60, UC-61-a, UC-61-b) | *Không có* |
| **Flow 6: Bàn giao, Khiếu nại, Tài chính** | **UC-62** (Biên bản bàn giao chặng)<br>**UC-67 → UC-72** (Lập, phát hành, thanh toán, hủy hóa đơn) | **LOẠI TRỪ:**<br>• Khiếu nại bồi thường: **UC-63, UC-64**<br>• Tổng hợp thu chi & Thông báo: **UC-65, UC-66**<br>• Báo cáo quản trị: **UC-73 → UC-77** |

---

## 2. Tình Trạng Tích Hợp Thực Tế Giữa FE và BE Hiện Tại

Qua rà soát trực tiếp mã nguồn Frontend `pegaxus-fe` và Backend Swagger (`pegaxus-be-dev`), ghi nhận hiện trạng tích hợp như sau:

1. **Hóa đơn & Thanh toán (Flow 6: UC-67 → UC-72):**
   - **Tình trạng:** **ĐÃ NỐI API THẬT**. Cờ môi trường `VITE_INVOICE_API_MOCKS=false`.
   - Phía BE đã triển khai đầy đủ 12 endpoints (IV1 → IV12) trên Swagger, sử dụng số nguyên VND và cổng SePay.
   - Frontend đã nối trực tiếp vào `/api/v1/invoices`, `/bookings/{id}/invoices`, `/invoices/{id}/receipts`, `/invoices/{id}/online-payments`.
2. **Phân công nhân sự Đợt 2 (Flow 3: UC-36 / PS3, PS4, PS6):**
   - **Tình trạng:** **ĐÃ NỐI API THẬT**. Cờ môi trường `VITE_PERSONNEL_API_MOCKS=false`.
   - Phía BE triển khai tại `/api/v1/employees/assignable` (PS6), `/api/v1/route-plans/{id}/personnel` (PS3) và `/api/v1/route-plans/{id}/segments/{segId}/personnel` (PS4).
   - Frontend đã kết nối trực tiếp vào các endpoint này của BE.
3. **Biên bản bàn giao (Flow 6: UC-62 / HO1 → HO6) & GPS Tracking (Flow 4: UC-53 / GP1 → GP3):**
   - **Tình trạng:** **ĐANG TRONG QUÁ TRÌNH PHÁT TRIỂN TÍCH CỰC (In Progress)**.
   - Phía BE đã có sẵn các API nền tảng trên Swagger:
     - Giám sát: `GET /transports/ongoing`, `GET /transports/{id}/overview`, `GET /transports/{id}/segments`, `GET /transports/{id}/tracking`, `POST /transports/{id}/locations`.
     - Bàn giao: `GET /transports/{id}/handover-records`, `GET /handover-records/{id}`, `POST /handover-records/{id}/start`, `POST /handover-records/{id}/complete`, `POST /handover-records/{id}/cancel`.
   - Frontend đang triển khai các màn hình hiển thị, form ký số và tích hợp Geolocation trình duyệt để hoàn tất hai module này.

---

## 3. Các Yêu Cầu Thay Đổi CSDL (Database Schema & Enum) Cho Backend

Để hỗ trợ đầy đủ các Use Case trong phạm vi mà không gây xung đột hoặc bế tắc dữ liệu, Backend cần thực hiện Migration CSDL V8 như sau:

### 3.1. Bổ sung bảng `ComplianceDossier` (Hỗ trợ luồng quay đầu RETURN — UC-48, BR-048)
* **Vấn đề:** Hiện tại bảng `ComplianceDossier` có ràng buộc `transport_id uuid [not null, unique]`. Khi xe quay đầu khẩn cấp (`RETURN`), hệ thống phải tạo thêm hồ sơ bổ sung loại `EXTRA` song song với hồ sơ `MAIN` cũ. Ràng buộc `transport_id UNIQUE` đơn lẻ sẽ gây lỗi văng Exception trùng khóa ngoại.
* **Yêu cầu BE:**
  1. Tạo `Enum dossier_type { MAIN, EXTRA }`.
  2. Bổ sung cột `dossier_type dossier_type NOT NULL DEFAULT 'MAIN'`.
  3. Đổi ràng buộc từ `transport_id UNIQUE` sang Composite Unique: **`UNIQUE(transport_id, dossier_type)`**.

### 3.2. Cập nhật bảng `Booking` & `BookingStatusHistory`
* **Vấn đề 1:** Bổ sung giá trị **`COMPLETED`** vào `Enum booking_status` để đánh dấu đóng Booking khi chuyến vận chuyển hoàn tất thành công (`Transport.status = COMPLETED`).
* **Quy tắc sửa Booking (In-Place Update):** Tuân thủ BR-016 và CSDL DB V9/V10: Khi khách hàng sửa nội dung booking (B5) hoặc thêm/sửa/xóa ngựa (B2, B3, B4) lúc đơn đang `PENDING`, hệ thống cập nhật đè trực tiếp bảng `Booking`, giữ nguyên `status = PENDING` và cập nhật mốc `updated_at`. **KHÔNG bổ sung `UPDATE` vào `Enum booking_history_type` và KHÔNG ghi bản ghi chuyển trạng thái vào `BookingStatusHistory`** để tránh rác dữ liệu audit trail.

### 3.3. Bổ sung bảng `RoutePlanRoute` (Trạng thái chặng hành trình — UC-49, B-06)
* **Vấn đề:** Hiện tại bảng `RoutePlanRoute` chưa có cột trạng thái chặng. BE và FE phải tự đoán từ mốc `actual_departure_at` và `actual_arrival_at`.
* **Yêu cầu BE:** Bổ sung cột `status Enum route_segment_status { PLANNED, IN_TRANSIT, COMPLETED } DEFAULT 'PLANNED'`.

### 3.4. Dọn dẹp các Enum không sử dụng (Unreachable Enums) trong DB V8
1. **`route_plan_status`**: Loại bỏ 4 giá trị thừa `PENDING_LEGAL_REVIEW`, `PENDING_MANAGER_APPROVAL`, `REJECTED_BY_MANAGER`, `APPROVED`. Giữ lại đúng 5 giá trị chuẩn: **`DRAFT, CONFIRMED, ACTIVE, COMPLETED, CANCELLED`** (BR-041).
2. **`transport_plan_status`**: Loại bỏ `PENDING` (chỉ dùng `DRAFT` và `APPROVED`).
3. **`vehicle_status`**: Loại bỏ `SUSPENDED`. **BẮT BUỘC GIỮ LẠI `OUT_OF_SERVICE`** để phục vụ quy trình khóa phương tiện hỏng khi Logistics Manager duyệt chi phí thuê xe thay thế trong UC-61-a và đổi xe giữa chặng trong UC-61-b. Danh sách enum chuẩn: **`AVAILABLE, ASSIGNED, IN_USE, MAINTENANCE, OUT_OF_SERVICE, INACTIVE`** (khớp với DB V10 và UC-61-b).
4. **`booking_assignment_status`**: Xóa hoàn toàn enum mồ côi này khỏi database.
5. **`compliance_document_status`**: Loại bỏ `PENDING` (chỉ dùng `PROVIDED, APPROVED, REJECTED, EXPIRED`).

---

## 4. Các Điểm Điều Chỉnh Kỹ Thuật Nghiệp Vụ Backend Cần Hoàn Thiện

### 4.1. Flow 1: Chuẩn hóa luồng Sửa Booking (UC-09, B5 vs DRAFT)
* **Vấn đề:** Hiện tại BE có endpoint `PATCH /api/v1/bookings/{bookingId}/status` nhận `{ status }`, và logic BE bắt buộc: Booking muốn sửa phải đổi `PENDING → DRAFT` mới cho sửa, sau đó đổi lại `PENDING`. Nếu khách hàng đóng tab trình duyệt giữa chừng, đơn sẽ bị kẹt vĩnh viễn ở `DRAFT`.
* **Yêu cầu BE:** Tuân thủ đúng Quy tắc **R9** trong [`api-contract/flow1.md`](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/api-contract/flow1.md): Cho phép gọi `PATCH /api/v1/bookings/{id}` sửa trực tiếp thông tin khi đơn đang ở trạng thái `PENDING`. Loại bỏ yêu cầu đổi trạng thái sang `DRAFT` trung gian.

### 4.2. Flow 2: Endpoint D1 hỗ trợ Đa hồ sơ (`MAIN` và `EXTRA`) (UC-20)
* **Vấn đề:** Endpoint `GET /api/v1/bookings/{bookingId}/compliance-dossier` hiện trả về 1 object đơn lẻ.
* **Yêu cầu BE:** Cập nhật payload trả về cấu trúc danh sách mảng `items[]` chứa cả hồ sơ ban đầu (`MAIN`) và hồ sơ bổ sung (`EXTRA` sinh ra khi quay đầu xe):
  ```json
  {
    "isSuccess": true,
    "code": 200,
    "value": {
      "items": [
        { "complianceDossierId": "uuid-1", "dossierCode": "CD-01", "dossierType": "MAIN", "status": "APPROVED" },
        { "complianceDossierId": "uuid-2", "dossierCode": "CD-02", "dossierType": "EXTRA", "status": "IN_PREPARATION" }
      ]
    }
  }
  ```

### 4.3. Flow 3: Quy tắc Tuyến lai BACKUP và Quay đầu RETURN (UC-37, UC-48)
* **Lộ trình BACKUP (RP1, RP4, R16):**
  - Tuyến `BACKUP` là lộ trình đầy đủ có cùng điểm đầu và điểm cuối với tuyến chính `PRIMARY`. Nếu không trùng, trả lỗi **`422 BACKUP_NOT_ANCHORED`**.
  - Các chặng trước điểm rẽ mang `routeType = PRIMARY`, các chặng đi vòng mang `routeType = BACKUP`. Bỏ hoàn toàn trường `replacesSequenceNo`.
* **Luồng quay đầu RETURN (EC2, EC3, R17):**
  - Khi LM duyệt phương án quay đầu (EC2 `APPROVE`), BE tự động tạo hồ sơ `ComplianceDossier` loại **`EXTRA`** ở trạng thái `DRAFT`. Giữ nguyên hồ sơ `MAIN` ở trạng thái `APPROVED`.
  - Khi TS duyệt RP7 xác nhận khả thi, hồ sơ `EXTRA` chuyển sang `IN_PREPARATION` cho khách nộp giấy tờ.
  - Khi kích hoạt RETURN (EC3), kiểm tra hồ sơ `EXTRA` bắt buộc đã được duyệt (`APPROVED`). Nếu chưa duyệt, trả lỗi **`422 RETURN_DOSSIER_NOT_APPROVED`**.

### 4.4. Flow 4 & Flow 6: Bổ sung API tạo mốc bàn giao phát sinh (HO3 / UC-62)
* **Vấn đề:** Hiện tại trên Swagger chỉ có `GET` danh sách mốc hệ thống tự sinh và các API xử lý mốc (`start`, `complete`, `cancel`), thiếu API tạo mốc bàn giao đột xuất.
* **Yêu cầu BE:** Bổ sung endpoint **HO3** — `POST /api/v1/transports/{transportId}/handover-records` để hỗ trợ tạo biên bản bàn giao phát sinh khi có sự cố dọc đường (đổi xe giữa chặng `TRANSFER` hoặc kiểm tra đột xuất tại cửa khẩu `BORDER_HANDOVER`).

### 4.5. Flow 4: Geofence Tự Động & Realtime SignalR Hub (UC-53)
* **Xử lý tọa độ GPS (GP2):** Khi nhận tọa độ từ Driver qua `POST /api/v1/transports/{id}/locations`, BE lưu vào bộ nhớ đệm (Redis/RAM), không lưu vết vào DB quan hệ (BR-046).
* **Geofence bán kính 500m:** Khi tọa độ xe tiến vào bán kính 500m của điểm đến chặng, BE tự động tính toán và cập nhật `actual_arrival_at` cho chặng đó.
* **SignalR Hub:** Duy trì Hub phát tọa độ xe realtime tới web client theo `transportId`.

---

## 5. Bảng Tổng Hợp Trạng Thái Bàn Giao & Mức Độ Ưu Tiên Cho Backend

| Nhóm chức năng | Use Case liên quan | Trạng thái hiện tại | Hành động kỹ thuật cần thực hiện của BE | Mức độ ưu tiên |
| :--- | :--- | :--- | :--- | :---: |
| **CSDL V8: Đa hồ sơ** | UC-48, BR-048 | Khóa `transport_id UNIQUE` đơn | Đổi sang Composite Unique `(transport_id, dossier_type)` và thêm `Enum dossier_type` | **P0 (Khẩn cấp)** |
| **CSDL V8: Enums & History** | UC-09, UC-15, UC-61-b | Enum thừa, giữ OUT_OF_SERVICE | Dọn dẹp enum thừa, giữ OUT_OF_SERVICE trong vehicle_status, tuân thủ In-Place Update (không thêm UPDATE) | **P0 (Khẩn cấp)** |
| **Hồ sơ D1 danh sách** | UC-20 | Đang trả 1 object | Sửa response D1 trả về mảng `items[]` (`MAIN` và `EXTRA`) | **P1 (Cao)** |
| **Quy tắc BACKUP & RETURN**| UC-37, UC-48 | Cần bổ sung rule | Chặn `BACKUP_NOT_ANCHORED`, sinh hồ sơ `EXTRA` khi duyệt RETURN (EC2) và chặn EC3 nếu chưa duyệt | **P1 (Cao)** |
| **Sửa Booking trực tiếp** | UC-09, R9 | Bắt buộc qua `DRAFT` | Bỏ ép trạng thái `DRAFT`, cho phép sửa trực tiếp khi đang `PENDING` qua `PATCH /bookings/{id}` | **P1 (Cao)** |
| **Tạo mốc bàn giao phát sinh**| UC-62 | Thiếu HO3 trên Swagger | Thêm `POST /api/v1/transports/{id}/handover-records` (HO3) | **P2 (Trung bình)** |
| **GPS Geofence 500m & Hub** | UC-53 | API GP2 đã có trên Swagger | Hoàn thiện logic tự động chốt `actual_arrival_at` trong bán kính 500m và kiểm tra SignalR Hub | **P2 (Trung bình)** |

---
*Tài liệu được cập nhật ngày 18/10/2026 sau khi kiểm toán chéo giữa Swagger Staging thực tế và Mã nguồn Frontend.*
