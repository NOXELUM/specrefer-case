# OV-04: Memo: Ghi chú Nghiệp vụ & Ràng buộc cho các Flow Tiếp theo

> **Mục đích:** Tài liệu này tổng hợp các ràng buộc liên luồng giữa Flow 2 (hồ sơ pháp lý), Flow 3 (lộ trình và chi phí khẩn cấp), Flow 4 (theo dõi, sự cố và bàn giao) và Flow 1 (hóa đơn, thanh toán).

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

- **Tiêu chí khởi chạy:** Chuyến đi chỉ đủ điều kiện lập lộ trình chính thức khi `ComplianceDossier` (CDos) đạt trạng thái `APPROVED_BY_AUTHORITIES` (từ UC-33).
- **Tích hợp kết quả Kiểm dịch & Hải quan (từ UC-35 & UC-37):**
  - **Trạng thái `PASSED_WITH_CONDITIONS` (UC-35):** Khi BCP yêu cầu điều kiện di chuyển (nghỉ 4 tiếng tại trạm tiếp theo, kiểm tra lại sức khỏe), Flow 3 phải tự động nhận diện ghi chú này để Fleet Coordinator tính toán bổ sung điểm dừng nghỉ và điều chỉnh ETA.
  - **Trạng thái Phân luồng Hải quan (`RED_LANE` - UC-37):** Khi hải quan chọn luồng Đỏ để kiểm tra thực tế, Fleet Coordinator phải nhận cảnh báo để tự động cộng thêm thời gian chờ thông quan (Customs Buffer Time) vào lịch trình.

### 📍 Flow 4: Cập nhật Trạng thái & Nhật ký Lộ trình (Live Tracking & Trip Status Updates)

- **Đồng bộ theo dõi & bàn giao của Tài xế (`Driver`):**
  - Driver sử dụng Responsive Web UI trên di động để xem chặng (`UC-63`), bật chia sẻ GPS (`UC-66`), thực hiện biên bản bàn giao (`UC-72`) và nộp bằng chứng kiểm dịch (`UC-34`) / thông quan (`UC-36`). *(Lưu ý: Use case cũ `NOT_USE_UC-50` cập nhật mốc thủ công đã bị loại bỏ và thay bằng GPS 500m geofence + `HandoverRecord`)*.

### 🚨 Xử lý sự cố trong Flow 3 và Flow 4 (Emergency & Exception Handling)

- **Kích hoạt tự động từ Flow 2:**
  - **Khi `QUARANTINE_FAILED` / `EMERGENCY_HALT` (UC-35):** Ngựa bị nghi nhiễm bệnh hoặc sai mã Microchip tại cửa khẩu BCP $\rightarrow$ kích hoạt xử lý sự cố tại Flow 4 (UC-69/UC-70), đồng thời xem xét tuyến RETURN tại Flow 3 (UC-59).
  - **Khi `CUSTOMS_REJECTED` / `CUSTOMS_HELD` (UC-37):** Hải quan bác bỏ chứng từ hoặc từ chối thông quan $\rightarrow$ Logistics Manager phối hợp với TS xử lý hồ sơ bổ sung và RC đánh giá lộ trình dự phòng tại Flow 3.

### 🏁 Bàn giao và nghiệm thu trong Flow 4 (Delivery & Trip Clearance)

- **Hồ sơ nghiệm thu chuyến đi (Post-trip Compliance Audit):**
  - Bộ hồ sơ `ComplianceDossier` (CDos) hoàn chỉnh với đầy đủ bản ghi bất biến: Chứng nhận kiểm dịch BCP (`QUARANTINE_PASSED` - UC-35) và Chứng nhận thông quan Hải quan (`CUSTOMS_CLEARED` - UC-37) là điều kiện bắt buộc để Logistics Manager đóng chuyến đi và phát hành biên bản nghiệm thu cho Khách hàng.
