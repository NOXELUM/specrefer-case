# OV-01: Hệ thống Quản lý Vận chuyển Ngựa đua Xuyên Quốc gia (Cross-Border Racehorse Transport System)

## 1. Người tác động & Phân công (Actors & Assignments)

### 1. Guest (Khách)
* **Truy cập công khai:** Truy cập các trang công khai (public pages) bao gồm trang chủ, trang đăng nhập và đăng ký, để xem các thông tin cơ bản về hệ thống và dịch vụ hiện có.

### 2. Logged-in User (Người dùng đã đăng nhập)
* **Truy cập hệ thống:** Truy cập các tính năng và công cụ của hệ thống dựa trên vai trò và quyền hạn được phân bổ để thực hiện quy trình nghiệp vụ, quản lý dữ liệu và các hành động được ủy quyền. Người dùng đã đăng nhập bao gồm 6 vai trò cụ thể dưới đây:

#### 2.1 Logistics Manager (Quản lý Điều hành Logistics)
* **Phê duyệt đơn hàng:** Tiếp nhận và phê duyệt các đơn hàng vận chuyển ngựa đua trong nước và quốc tế.
* **Lập kế hoạch tổng thể:** Lập kế hoạch tổng thể cho chuyến vận chuyển (chọn phương tiện, hãng hàng không, tuyến đường, điểm trung chuyển).
* **Phân công nhiệm vụ:** Phân công nhiệm vụ cho Chuyên viên thủ tục, Điều phối viên và Tài xế/Nhân viên đi kèm.
* **Xử lý sự cố khẩn cấp:** Xử lý và phê duyệt các phương án thay đổi lộ trình hoặc chi phí phát sinh trong trường hợp khẩn cấp.
* **Theo dõi tài chính chuyến đi:** Xem hóa đơn, thanh toán và chi phí khẩn cấp của từng chuyến.

#### 2.2 Transport Specialist (Chuyên viên Thủ tục & Kiểm dịch)
* **Quản lý quy định:** Quản lý danh mục quy định y tế, kiểm dịch và hải quan của từng quốc gia/cửa khẩu.
* **Hồ sơ số hóa:** Khởi tạo và lưu trữ bộ hồ sơ vận chuyển số hóa cho từng con ngựa (*Giấy chứng nhận tiêm phòng, Hộ chiếu ngựa, Giấy phép xuất nhập cảnh*).
* **Theo dõi phê duyệt:** Theo dõi tiến độ phê duyệt hồ sơ từ các cơ quan chức năng (*Bộ Nông nghiệp, Hải quan, Đơn vị kiểm dịch*).
* **Hướng dẫn khách hàng:** Gửi thông báo và hướng dẫn khách hàng bổ sung các giấy tờ pháp lý còn thiếu trước ngày khởi hành.

#### 2.3 Fleet & Route Coordinator (Điều phối viên Đội xe & Lộ trình)
* **Quản lý phương tiện:** Quản lý danh sách phương tiện chuyên dụng (*Xe tải chở ngựa, Khoang máy bay, Thùng vận chuyển - Stalls*).
* **Xây dựng lộ trình:** Xây dựng lộ trình di chuyển tối ưu, xác định các điểm dừng nghỉ, trạm kiểm dịch và trạm tiếp nhiên liệu.
* **Cập nhật tiến độ:** Cập nhật thủ công hoặc theo dõi trạng thái tiến độ chuyến đi theo từng chặng (*Khởi hành, Đến điểm dừng, Đã thông quan, Đã giao*).
* **Điều chỉnh & Cảnh báo:** Điều chỉnh lịch trình và gửi cảnh báo khi phát sinh sự cố giao thông, thời tiết xấu hoặc tắc nghẽn cửa khẩu.

#### 2.4 Driver (`DRIVER` - Tài xế)
* **Lịch trình & Tiến độ:** Xem lịch trình chặng hành trình trên trình duyệt di động (`UC-63`), bật chia sẻ tọa độ GPS thời gian thực (`UC-66`) và thực hiện biên bản bàn giao chặng (`UC-72`).
* **Bằng chứng cửa khẩu & Sự cố:** Nộp bằng chứng kiểm dịch/hải quan tại hiện trường (`UC-34`/`UC-36`) và gửi báo cáo sự cố khẩn cấp (`UC-68`) về trung tâm điều hành.

#### 2.5 Escort (Nhân viên đi kèm)
* **Nhật ký trạng thái ngựa:** Ghi nhận nhật ký trạng thái của ngựa trong suốt chuyến đi (*Sức khỏe ổn định, Bỏ ăn, Căng thẳng, Khí hậu thay đổi*) bằng văn bản và hình ảnh.
* **Báo cáo sự cố y tế:** Gửi báo cáo sự cố khẩn cấp liên quan đến sức khỏe của ngựa về trung tâm điều hành.

#### 2.6 Customer (Khách hàng - CLB / Chủ ngựa)
* **Yêu cầu dịch vụ:** Tạo yêu cầu đặt dịch vụ vận chuyển ngựa đua (*Địa điểm đi/đến, Thời gian, Số lượng ngựa, Yêu cầu đặc biệt*).
* **Cung cấp hồ sơ:** Tải lên các giấy tờ lý lịch và hồ sơ y tế của ngựa theo yêu cầu của đơn vị vận chuyển.
* **Theo dõi chuyến đi:** Theo dõi tiến độ vị trí chuyến đi và trạng thái cập nhật theo từng chặng thời gian thực.
* **Nhận thông báo bàn giao:** Nhận thông báo khi ngựa hoàn tất thông quan hoặc đã tới địa điểm bàn giao an toàn.

---

## 2. Các Quy trình / Quy luồng Nghiệp vụ (Business Workflows)

* **Flow 1:** Tạo, phê duyệt yêu cầu vận chuyển; hóa đơn và thanh toán.
* **Flow 2:** Quản lý hồ sơ pháp lý, kiểm dịch, thông quan và bảng giá định mức.
* **Flow 3:** Lập kế hoạch lộ trình, điều phối phương tiện, xử lý thay đổi lộ trình và chi phí khẩn cấp.
* **Flow 4:** Theo dõi chuyến đi, nhật ký, báo cáo sự cố và bàn giao chặng.

---

## 3. Các Yêu cầu Loại trừ (Out of Scope / Exclusive)

* **Không tích hợp thiết bị IoT:** Hệ thống không kết nối với các cảm biến IoT gắn trên xe hay trên ngựa. Việc định vị vị trí chuyến đi chỉ được thực hiện thông qua GPS trên điện thoại của Tài xế.
* **Giới hạn phạm vi địa lý:** Hoạt động vận chuyển chỉ được giới hạn trong phạm vi các nước khu vực Châu Âu.
* **Ngôn ngữ hệ thống:** Hệ thống chỉ hỗ trợ một ngôn ngữ duy nhất là Tiếng Anh.
* **Không áp dụng Trí tuệ Nhân tạo (AI):** Hệ thống không bao gồm bất kỳ tính năng AI nào.
* **Phương thức liên lạc hạn chế:** Hệ thống không kết nối với Dịch vụ SMS (SMS Service) hay hỗ trợ gọi điện thoại. Các thông báo của hệ thống được gửi qua Email và Thông báo Web (Web Notification / SignalR Inbox); không có Native Mobile Push Notification.
* **Không phát triển Mobile App:** Hệ thống chỉ phát triển duy nhất dưới dạng Ứng dụng Web đáp ứng (Responsive Web Application), hoạt động trên trình duyệt của máy tính, điện thoại và máy tính bảng. Hệ thống không phát triển ứng dụng di động riêng (Native / Hybrid Mobile App).
* **Không cho phép các tác nhân bên ngoài truy cập trực tiếp:** Bác sĩ thú y bên ngoài (External Veterinarians), Cơ quan Hải quan (Customs Authorities), Đơn vị Kiểm dịch và Cơ quan Pháp lý nhà nước không có tài khoản và không truy cập trực tiếp vào hệ thống. Khách hàng (`Customer`) trực tiếp tải lên các giấy tờ lý lịch/y tế của ngựa theo yêu cầu (`UC-27`/`UC-28`); mọi thao tác thẩm định giấy tờ, nộp hồ sơ lên cổng cơ quan chức năng và ghi nhận/chốt kết quả kiểm dịch, thông quan đều do nhân sự nội bộ của hệ thống (`Transport Specialist`, `Logistics Manager`, `Driver`, `Escort`) thực hiện.

