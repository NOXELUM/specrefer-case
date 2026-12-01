# Memo: Ghi chú Nghiệp vụ & Ràng buộc cho các Flow Tiếp theo

> **Mục đích:** Tài liệu này tổng hợp các lưu ý quan trọng, tác động liên luồng và ràng buộc kiến trúc từ Flow 2 (Quản lý Hồ sơ Pháp lý & Kiểm dịch Thông quan) tới các Flow tiếp theo (Flow 3, Flow 4, Flow 5, Flow 6).

---

## 1. Ràng buộc Kiến trúc & Kỹ thuật Tổng thể (System Constraints)

Các quy định bắt buộc phải tuân thủ trong tất cả Use Case của mọi Flow (dựa trên `overall.md`):

1. **Không sử dụng ứng dụng di động riêng (No Native/Hybrid Mobile App):**
   * Hệ thống là **Responsive Web Application** chạy trên trình duyệt di động (Mobile Browser).
   * Tác nhân di chuyển trên đường (Driver, Escort) thao tác trên giao diện Web di động (Mobile Responsive UI).
2. **Kênh thông báo duy nhất là Email (Email Notification Only):**
   * Tất cả thông báo tự động ra ngoài hoặc thông báo giữa các vai trò được gửi qua **Email** và hiển thị dạng **Cảnh báo/Thông báo trên giao diện Web Dashboard**.
   * Không thiết kế Push Notification di động hay dịch vụ tin nhắn SMS.
3. **Không cho phép Tác nhân bên ngoài truy cập hệ thống:**
   * Bác sĩ thú y cửa khẩu (OV), Cơ quan Hải quan, Đơn vị Kiểm dịch không có tài khoản.
   * Mọi dữ liệu/chứng từ do Driver/Escort chụp nộp từ hiện trường hoặc TS nhập từ back-office.

---

## 2. Lưu ý chi tiết cho từng Flow tiếp theo

### 🚚 Flow 3: Lập Kế hoạch Lộ trình & Điều phối Phương tiện (Fleet & Route Dispatching)

- **Tiêu chí khởi chạy:** Chuyến đi chỉ đủ điều kiện lập lộ trình chính thức khi `ComplianceDossier` (CDos) đạt trạng thái `APPROVED_BY_AUTHORITIES` (từ UC-27).
- **Tích hợp kết quả Kiểm dịch & Hải quan (từ UC-28b & UC-29b):**
  - **Trạng thái `PASSED_WITH_CONDITIONS` (UC-28b):** Khi BCP yêu cầu điều kiện di chuyển (nghỉ 4 tiếng tại trạm tiếp theo, kiểm tra lại sức khỏe), Flow 3 phải tự động nhận diện ghi chú này để Fleet Coordinator tính toán bổ sung điểm dừng nghỉ và điều chỉnh ETA.
  - **Trạng thái Phân luồng Hải quan (`RED_LANE` - UC-29b):** Khi hải quan chọn luồng Đỏ để kiểm tra thực tế, Fleet Coordinator phải nhận cảnh báo để tự động cộng thêm thời gian chờ thông quan (Customs Buffer Time) vào lịch trình.

### 📍 Flow 4: Cập nhật Trạng thái & Nhật ký Lộ trình (Live Tracking & Trip Status Updates)

- **Đồng bộ Mốc di chuyển của Tài xế (`Vehicle Driver`):**
  - Driver sử dụng Responsive Web UI trên di động để cập nhật các mốc di chuyển (Xuất phát, Đến BCP, Đến Cửa khẩu Hải quan, Đã thông quan, Đã giao hàng).
  - Khi Driver nộp bằng chứng kiểm dịch (UC-28a) hoặc bằng chứng thông quan (UC-29a), hệ thống đồng thời ghi nhận mốc thời gian (Timestamp) và vị trí GPS của Driver vào nhật ký hành trình của Flow 4.

### 🚨 Flow 5: Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp (Emergency & Exception Handling)

- **Kích hoạt tự động từ Flow 2:**
  - **Khi `QUARANTINE_FAILED` / `EMERGENCY_HALT` (UC-28b):** Ngựa bị nghi nhiễm bệnh hoặc sai mã Microchip tại cửa khẩu BCP $\rightarrow$ Hệ thống tự động kích hoạt vé sự cố khẩn cấp (Emergency Ticket) ở Flow 5, thông báo cho Logistics Manager và Khách hàng để chuyển ngựa sang khu vực cách ly hoặc quay đầu.
  - **Khi `CUSTOMS_REJECTED` / `CUSTOMS_HELD` (UC-29b):** Hải quan bác bỏ Sổ ATA Carnet hoặc từ chối thông quan $\rightarrow$ Kích hoạt Flow 5 để Logistics Manager nộp tiền bảo lãnh thuế (Customs Deposit) hoặc bổ sung tờ khai hải quan CDS/AIS khẩn cấp.

### 🏁 Flow 6: Bàn giao & Nghiệm thu Chuyến đi (Delivery & Trip Clearance)

- **Hồ sơ nghiệm thu chuyến đi (Post-trip Compliance Audit):**
  - Bộ hồ sơ `ComplianceDossier` (CDos) hoàn chỉnh với đầy đủ bản ghi bất biến: Chứng nhận kiểm dịch BCP (`QUARANTINE_PASSED` - UC-28b) và Chứng nhận thông quan Hải quan (`CUSTOMS_CLEARED` - UC-29b) là điều kiện bắt buộc để Logistics Manager đóng chuyến đi và phát hành biên bản nghiệm thu cho Khách hàng.
