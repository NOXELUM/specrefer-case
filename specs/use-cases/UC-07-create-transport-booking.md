# UC-07: Tạo yêu cầu vận chuyển mới (Create New Transport Booking)

## Metadata

- **Story**: Là khách hàng, tôi muốn gửi yêu cầu vận chuyển ngựa với hành trình, thời gian, danh sách ngựa và nhu cầu chăm sóc, để tôi có thể đăng ký chuyến đi phù hợp và chủ động chuẩn bị dựa trên kết quả xét duyệt.
- **Context**: 
  - UC-07 là điểm khởi đầu cốt lõi của Flow 1 (Quản lý Tài khoản và Yêu cầu Vận chuyển) và toàn bộ hệ thống Pegaxus.
  - Khách hàng sau khi đăng nhập thành công vào hệ thống có thể khởi tạo yêu cầu dịch vụ vận chuyển ngựa đua trong phạm vi Châu Âu (27 quốc gia thành viên Liên minh Châu Âu và Vương quốc Anh).
  - Yêu cầu được hệ thống tự động cấp mã định danh duy nhất theo định dạng `REQ-YYYYMMDD-XXXX` (BR-016), mặc định chuyển ngay sang trạng thái "Chờ duyệt" (`PENDING`) trong cơ sở dữ liệu (hệ thống không lưu trữ trạng thái `DRAFT` trong CSDL; biểu mẫu khi đang nhập liệu chỉ là trạng thái tạm thời trên giao diện người dùng).
  - Đơn hàng bắt buộc phải có từ 1 đến 9 cá thể ngựa ngay khi tạo để đảm bảo tính hợp lệ cho việc thẩm định sau đó. Nếu khách hàng chưa có sẵn ngựa trong hồ sơ cá nhân hoặc muốn gửi thêm ngựa mới, hệ thống hỗ trợ hộp thoại thêm ngựa nhanh (tích hợp UC-08-a) ngay trên biểu mẫu tạo đơn.
  - Hệ thống ghi nhận bản ghi nhật ký chuyển trạng thái đầu tiên vào lịch sử trạng thái (hành động gửi yêu cầu, từ trạng thái chưa có sang Chờ duyệt) trong cùng một giao dịch cơ sở dữ liệu bất biến (BR-025).
  - Tọa độ địa lý kinh độ và vĩ độ của điểm đón và điểm giao được số hóa chính xác qua bản đồ tương tác Geoapify (BR-018), được kiểm tra hợp lệ song song ở cả phía máy khách (FE) và máy chủ (BE), làm tiền đề cho việc tự động khớp địa điểm danh mục ở Flow 3, tính toán lộ trình và tự động nhận diện đến đích qua Geofence bán kính 500 mét ở Flow 4 (BR-045).
  - Sau khi đơn hàng được tạo thành công, hệ thống phát tín hiệu thông báo thời gian thực qua SignalR Hub tới Quản lý Điều hành Logistics (`LOGISTICS_MANAGER`) để chuẩn bị xem xét phê duyệt (UC-13).
  - Hệ thống vận hành duy nhất trên nền tảng Web responsive (BR-004) với giao diện Tiếng Anh (BR-005).
- **Priority**: Must
- **Status**: Ready for Review

---

## Conditions

### Ràng buộc Nghiệp vụ & Dữ liệu Đầu vào (Business Validation Rules)

1. **Phạm vi Địa lý & Định nghĩa Tuyến đường (BR-005, BR-018)**:
   - Điểm đón và Điểm giao bắt buộc phải thuộc phạm vi địa lý phục vụ của hệ thống: gồm 27 quốc gia thành viên Liên minh Châu Âu (EU) và Vương quốc Anh (United Kingdom).
   - Hệ thống xác định quốc gia xuất phát và quốc gia đích đến dựa trên tọa độ bản đồ:
     - **Vận chuyển Nội địa (Domestic Transport)**: Điểm đón và điểm giao cùng nằm trong một quốc gia (áp dụng cho mọi quốc gia trong phạm vi phục vụ, ví dụ: trong nội bộ nước Pháp, nội bộ nước Đức, nội bộ Vương quốc Anh...).
     - **Vận chuyển Quốc tế / Xuyên biên giới (Cross-Border Transport)**: Điểm đón và điểm giao nằm ở hai quốc gia khác nhau (ví dụ: từ Vương quốc Anh sang Pháp, từ Pháp sang Đức...). Cặp quốc gia này là căn cứ để Chuyên viên Pháp lý (`Transport Specialist` - TS) áp dụng Bộ mẫu Hồ sơ Pháp lý tương ứng ở Flow 2 (UC-18).
   - Địa chỉ điểm đón và điểm giao không được trùng nhau và khoảng cách địa lý tính theo đường chim bay giữa hai cặp tọa độ phải cách nhau tối thiểu 100 mét.

2. **Quy định Thời gian Đăng ký Trước Tối thiểu (Lead Time Policy - BR-017, BR-030, BR-075)**:
   - Khách hàng lựa chọn Ngày và Giờ khởi hành mong muốn.
   - Giao diện người dùng hiển thị song song cả **Giờ địa phương của khách (Local Time)** và **Giờ chuẩn quốc tế (UTC)** để khách hàng tại các múi giờ khác nhau dễ dàng đối chiếu. Phía máy chủ chuẩn hóa tính toán và so sánh theo mốc thời gian UTC:
     - **Vận chuyển Nội địa**: Thời gian khởi hành mong muốn phải cách thời điểm hiện tại tối thiểu **21 ngày** (đáp ứng điều kiện điều phối phương tiện nội bộ).
     - **Vận chuyển Quốc tế**: Thời gian khởi hành mong muốn phải cách thời điểm hiện tại tối thiểu **60 ngày** để đảm bảo đủ thời gian chuẩn bị xét nghiệm máu chẩn đoán thiếu máu truyền nhiễm (EIA / Coggins test), xin chứng nhận kiểm dịch TRACES-NT, cấp sổ hải quan ATA Carnet và đặt lịch hẹn kiểm tra tại Trạm Kiểm soát Biên giới (BCP).
   - Thời gian khởi hành mong muốn tuyệt đối không được ở thời điểm quá khứ.
   - Nếu khách hàng có cung cấp Ngày đến mong muốn, ngày đến không được sớm hơn ngày khởi hành.

3. **Ràng buộc Sức chứa Phương tiện & Số lượng Ngựa (Capacity Constraints - BR-BOOKING-02)**:
   - Mỗi yêu cầu vận chuyển tiêu chuẩn cho một chuyến xe tải chuyên dụng bắt buộc phải có từ **1 đến 9 cá thể ngựa**. Ràng buộc này xuất phát từ sức chứa vật lý và quy chuẩn an toàn chuồng ngăn của xe tải chở ngựa chuyên dụng: một xe tải chỉ bố trí tối đa 9 khoang đơn độc lập để bảo đảm không gian hô hấp, đệm lót rơm vô trùng, vách ngăn cách âm và cách ly an toàn sinh học.
   - Khách hàng không thể gửi đơn hàng với 0 con ngựa.
   - Khách hàng có nhu cầu vận chuyển từ 10 con ngựa trở lên bắt buộc phải tách thành nhiều đơn hàng riêng biệt hoặc liên hệ bộ phận Chăm sóc khách hàng để điều động đoàn xe.
   - Trong cùng một yêu cầu vận chuyển, mỗi con ngựa chỉ được xuất hiện tối đa một lần (không chọn trùng lặp một con ngựa hai lần).
   - Khách hàng chỉ được chọn những con ngựa do chính tài khoản của mình sở hữu và đang ở trạng thái hoạt động (chưa bị xóa mềm).

4. **Kiểm tra Trùng lịch Vận chuyển của Ngựa**:
   - Khi khách hàng chọn một con ngựa vào đơn hàng, hệ thống tự động đối chiếu lịch trình. Con ngựa không được phép nằm trong một chuyến vận chuyển khác có khoảng thời gian trùng lặp đã được phê duyệt (`APPROVED`), đang lập kế hoạch điều phối (`PLANNING`) hoặc đang trên đường vận chuyển (`IN_TRANSIT`).

5. **Tọa độ Bản đồ Cốt lõi & Kiểm chứng Song song FE - BE (BR-018, BR-081)**:
   - Cả 4 trường tọa độ: vĩ độ điểm đón, kinh độ điểm đón, vĩ độ điểm giao, kinh độ điểm giao là trường dữ liệu cốt lõi bắt buộc, được lưu dưới dạng số thập phân có tối đa 10 chữ số, trong đó 4 chữ số sau dấu phẩy.
   - Hệ thống thực hiện kiểm chứng độc lập song song ở cả giao diện máy khách (FE) và máy chủ (BE). Máy chủ không tin tưởng tuyệt đối vào nhãn quốc gia do máy khách gửi lên mà sử dụng trực tiếp tọa độ địa lý để xác thực phạm vi phục vụ và khoảng cách tối thiểu giữa 2 điểm.

6. **Kiểm soát Tương tranh Đa thiết bị (Multi-Device Concurrency & Idempotency - BR-038)**:
   - Trường hợp tài khoản khách hàng cùng lúc gửi hai yêu cầu tạo đơn có cùng thông số hành trình (cùng điểm đón, điểm giao, ngày giờ khởi hành và cùng một tập hợp mã số ngựa) trong khoảng thời gian vài giây do lỗi click đúp hoặc gửi từ hai thiết bị/tab khác nhau, hệ thống áp dụng cơ chế khóa tương tranh và giao dịch nguyên tử theo nguyên tắc Đến trước - Phục vụ trước (First-Come, First-Served - FCFS) để chỉ tạo duy nhất 1 đơn hàng, từ chối yêu cầu trùng lặp đến sau.

### Preconditions

- Khách hàng đã đăng nhập thành công vào hệ thống với vai trò `CUSTOMER` và có phiên làm việc còn hiệu lực (BR-001, BR-003).
- Tài khoản khách hàng ở trạng thái hoạt động bình thường, không bị khóa hay vô hiệu hóa.
- Khách hàng đang ở giao diện Bảng điều khiển Khách hàng (Customer Dashboard) hoặc Trang danh sách yêu cầu vận chuyển.

### Trigger

- Khách hàng nhấp chọn nút **"Create Transport Booking"** hoặc **"+ New Booking"** trên giao diện ứng dụng Web.

---

## Flow

### Main Flow: Khởi tạo yêu cầu vận chuyển mới thành công

1. Khách hàng nhấp chọn nút **"+ New Booking"** trên thanh điều hướng hoặc giao diện quản lý yêu cầu.
2. Hệ thống hiển thị biểu mẫu khởi tạo **"Create Transport Booking"** bao gồm các nhóm trường thông tin:
   - **Nhóm thông tin Tuyến đường & Tọa độ địa lý (Route & Geocoding)**:
     - *Pickup Address*: Ô tìm kiếm địa chỉ điểm đón tích hợp tính năng tự động gợi ý (Geoapify Autocomplete).
     - *Pickup Map Picker*: Bản đồ tương tác hiển thị vị trí ghim điểm đón, tự động xác định kinh độ, vĩ độ với bốn chữ số sau dấu phẩy và nhận diện tên quốc gia xuất phát.
     - *Destination Address*: Ô tìm kiếm địa chỉ điểm giao tích hợp tự động gợi ý (Geoapify Autocomplete).
     - *Destination Map Picker*: Bản đồ tương tác hiển thị vị trí ghim điểm giao, tự động xác định kinh độ, vĩ độ với bốn chữ số sau dấu phẩy và nhận diện tên quốc gia đích đến.
   - **Nhóm thông tin Thời gian lịch trình (Schedule)**:
     - *Expected Departure Date & Time*: Chọn Ngày và Giờ khởi hành mong muốn. Giao diện hiển thị trực quan đồng thời cả Giờ địa phương của khách (Local Time) và Giờ chuẩn quốc tế (UTC).
     - *Expected Arrival Date*: Ngày mong muốn bàn giao tại điểm đến (Không bắt buộc).
   - **Nhóm thông tin Chọn ngựa đua tham gia (Racehorses Selection)**:
     - Danh sách các con ngựa mà khách hàng đang sở hữu để tick chọn (từ 1 đến 9 con).
     - Nút **"+ Add New Horse"** cho phép mở hộp thoại thêm nhanh ngựa mới nếu hồ sơ chưa có ngựa hoặc muốn bổ sung ngựa mới (xem ALT-01).
     - *Special handling notes*: Ô nhập ghi chú chăm sóc cá thể cho từng con ngựa được chọn (tối đa 500 ký tự mỗi con, ví dụ: "Needs extra electrolyte water", "Isolate from stallions").
   - **Nhóm thông tin Yêu cầu đặc biệt & Ghi chú (Special Requirements & Notes)**:
     - *Trip-level Special Requirements*: Các lựa chọn tiện ích khoang xe: Cabin điều hòa nhiệt độ (`Air-conditioned cabin`), khoang chuồng đệm lót chuyên dụng (`Padded stall`), yêu cầu nhân viên hộ tống đi kèm riêng (`Dedicated escort required`).
     - *General Notes*: Ô văn bản tự do cho khách hàng ghi chú thêm các chỉ dẫn hoặc lưu ý chung cho toàn chuyến đi (tối đa 500 từ).
3. Khách hàng tìm kiếm địa chỉ hoặc ghim điểm trên bản đồ tương tác cho cả điểm đón và điểm giao. Hệ thống tự động điền kinh độ, vĩ độ và quốc gia tương ứng.
4. Khách hàng chọn Ngày và Giờ khởi hành mong muốn (và chọn ngày đến mong muốn nếu có nhu cầu xác định trước).
5. Khách hàng tick chọn từ 1 đến 9 con ngựa từ danh sách ngựa sở hữu của mình và điền ghi chú chăm sóc riêng cho từng con (nếu có).
6. Khách hàng lựa chọn các yêu cầu tiện ích khoang xe đặc biệt và nhập ghi chú chung cho chuyến đi (nếu có).
7. Khách hàng nhấp chọn nút **"Submit Booking"**.
8. Hệ thống kiểm tra tính hợp lệ của dữ liệu phía máy khách (Client-side validation):
   - Địa chỉ điểm đón và điểm giao không được để trống, phải có đủ 4 giá trị tọa độ hợp lệ, thuộc phạm vi phục vụ (EU hoặc UK) và khoảng cách giữa 2 điểm $\ge 100\text{ mét}$.
   - Ngày giờ khởi hành mong muốn phải đáp ứng đủ thời gian đăng ký trước tối thiểu tính theo giờ UTC: tối thiểu 21 ngày đối với nội địa (cùng quốc gia) hoặc tối thiểu 60 ngày đối với quốc tế (khác quốc gia).
   - Ngày đến mong muốn (nếu có) không được sớm hơn ngày khởi hành.
   - Bắt buộc phải chọn ít nhất 1 con ngựa và không vượt quá 9 con ngựa. Không có con ngựa nào bị chọn trùng lặp.
   - Ghi chú chung không vượt quá 500 từ.
9. Máy khách gửi yêu cầu tạo đơn lên máy chủ hệ thống kèm thông tin xác thực phiên đăng nhập của khách hàng.
10. Hệ thống máy chủ thực hiện xác thực phân quyền và kiểm tra nghiệp vụ độc lập phía server (Server-side validation):
    - Xác định danh tính tài khoản khách hàng hợp lệ và đang hoạt động.
    - Kiểm tra lại tọa độ địa lý độc lập, xác thực khoảng cách $\ge 100\text{m}$ và xác định chính xác tuyến nội địa hay quốc tế từ tọa độ bản đồ.
    - Kiểm tra Lead Time so với thời gian hiện tại theo chuẩn UTC.
    - Kiểm tra quyền sở hữu của khách hàng đối với toàn bộ các con ngựa được chọn.
    - Kiểm tra lịch trình: đảm bảo không có con ngựa nào trong danh sách đang bị trùng lịch với chuyến vận chuyển khác đang hoạt động.
11. Hệ thống thực thi trong một giao dịch cơ sở dữ liệu nguyên tử (Atomic Database Transaction):
    - Tự động sinh mã định danh yêu cầu vận chuyển duy nhất theo quy chuẩn: `REQ-YYYYMMDD-XXXX` và kiểm tra chống trùng lặp.
    - Tạo bản ghi yêu cầu vận chuyển mới với trạng thái ban đầu là `PENDING` (Chờ duyệt).
    - Lưu thông tin địa chỉ, quốc gia, 4 trường tọa độ kinh độ và vĩ độ, mốc thời gian khởi hành/ngày đến, yêu cầu đặc biệt và ghi chú chung. Gắn thông tin người tạo là tài khoản khách hàng đang đăng nhập.
    - Lưu danh sách các con ngựa tham gia cùng ghi chú chăm sóc cá thể, tự động cập nhật tổng số ngựa.
    - Tạo bản ghi lịch sử trạng thái đầu tiên trong bảng nhật ký trạng thái với hành động gửi yêu cầu, từ trạng thái chưa có sang Chờ duyệt, ghi nhận thời điểm tạo theo giờ UTC và người thực hiện là tài khoản khách hàng.
12. Hệ thống phát sự kiện thông báo thời gian thực qua SignalR Hub tới giao diện làm việc của tất cả nhân sự có vai trò Quản lý Điều hành Logistics (`LOGISTICS_MANAGER`) với mức ưu tiên cao: *"New transport booking REQ-YYYYMMDD-XXXX submitted by [Customer Name] requires review."*
13. Hệ thống trả về kết quả thành công và hiển thị thông báo trên màn hình: *"Transport booking REQ-YYYYMMDD-XXXX created successfully as PENDING."*
14. Hệ thống tự động chuyển hướng khách hàng về màn hình Chi tiết yêu cầu vận chuyển (UC-12) để khách hàng theo dõi tiến trình phê duyệt của đơn hàng.

---

### Alternative Flows

#### ALT-01: Thêm nhanh hồ sơ ngựa mới ngay trên biểu mẫu tạo đơn (Quick Add Horse Modal - UC-08-a)
1. Tại bước 5 của Luồng chính, danh sách ngựa cá nhân của khách hàng chưa có ngựa nào (khách mới đăng ký) hoặc khách muốn vận chuyển một con ngựa mới chưa từng khai báo trong hệ thống.
2. Khách hàng nhấp nút **"+ Add New Horse"** ngay cạnh danh sách ngựa.
3. Hệ thống hiển thị hộp thoại Modal "Add New Racehorse" với các trường nhập liệu hồ sơ ngựa:
   - Tên ngựa (bắt buộc).
   - Giới tính (Đực / Cái / Thiến - bắt buộc).
   - Giống ngựa, Ngày sinh, Màu lông, Quốc gia xuất xứ.
   - Cân nặng, Chiều cao.
   - Số hộ chiếu ngựa (15 ký tự theo chuẩn định danh, bắt buộc, không trùng lặp toàn hệ thống).
   - Số vi mạch định danh (15 chữ số theo chuẩn quốc tế, bắt buộc, không trùng lặp toàn hệ thống).
   - Đặc điểm nhận dạng.
4. Khách hàng điền thông tin con ngựa và nhấn nút "Save Horse".
5. Hệ thống kiểm tra hợp lệ dữ liệu (số passport, số microchip không trùng với các cá thể ngựa đang hoạt động trong hệ thống), lưu bản ghi hồ sơ ngựa mới vào kho dữ liệu của khách hàng.
6. Hộp thoại đóng lại, con ngựa mới vừa tạo tự động xuất hiện trong danh sách và được đánh dấu tick chọn sẵn vào đơn hàng hiện tại.
7. Khách hàng tiếp tục thao tác tạo đơn từ bước 6 của Luồng chính.

#### ALT-02: Hủy bỏ thao tác tạo đơn hàng (Discard Unsubmitted Booking)
1. Trong quá trình điền biểu mẫu, khách hàng thay đổi ý định và nhấp nút **"Cancel"** hoặc nút quay lại trên trình duyệt.
2. Hệ thống hiển thị hộp thoại xác nhận: *"Are you sure you want to discard this booking? All entered information will be lost."*
3. Khách hàng chọn "Discard".
4. Hệ thống hủy bỏ toàn bộ dữ liệu tạm thời trên giao diện, không lưu bất kỳ bản ghi nào vào cơ sở dữ liệu và chuyển hướng khách hàng quay trở lại Bảng điều khiển Khách hàng (Dashboard).

---

### Exception Flows

#### EXC-01: Thời gian khởi hành mong muốn không đáp ứng Lead Time tối thiểu
1. Tại bước 8 hoặc bước 10 của Luồng chính, khách hàng chọn ngày giờ khởi hành không đủ thời gian chuẩn bị theo quy định:
   - Tuyến nội địa: cách thời điểm hiện tại dưới 21 ngày.
   - Tuyến quốc tế: cách thời điểm hiện tại dưới 60 ngày.
2. Hệ thống chặn thao tác gửi đơn và hiển thị thông báo lỗi cụ thể ngay dưới ô chọn ngày giờ khởi hành:
   - *Tuyến nội địa*: *"A domestic booking needs a departure date at least 21 days from now to ensure vehicle preparation."*
   - *Tuyến quốc tế*: *"An international booking needs a departure date at least 60 days from now to ensure equine quarantine, ATA Carnet, and BCP border clearance."*
3. Biểu mẫu giữ nguyên các dữ liệu khác đã nhập; khách hàng điều chỉnh lại ngày giờ khởi hành hợp lệ và tiến hành gửi lại.

#### EXC-02: Địa chỉ điểm đón và điểm giao trùng nhau hoặc quá gần
1. Tại bước 8 hoặc bước 10, hệ thống phát hiện địa chỉ điểm đón và điểm giao giống nhau, hoặc khoảng cách tính toán giữa 2 cặp tọa độ nhỏ hơn 100 mét.
2. Hệ thống hiển thị thông báo lỗi: *"Destination address must be different from pickup address (minimum distance 100 meters)."*
3. Khách hàng điều chỉnh lại địa chỉ hoặc ghim lại vị trí trên bản đồ tương tác và tiếp tục.

#### EXC-03: Ngày đến mong muốn sớm hơn ngày khởi hành
1. Khách hàng chọn ngày đến mong muốn diễn ra trước ngày khởi hành.
2. Hệ thống chặn gửi đơn và hiển thị thông báo lỗi: *"The expected arrival date cannot be earlier than the departure date."*
3. Khách hàng điều chỉnh lại ngày đến phù hợp.

#### EXC-04: Tọa độ bản đồ không hợp lệ hoặc nằm ngoài phạm vi Châu Âu
1. Tọa độ do dịch vụ bản đồ trả về bị thiếu, không hợp lệ, hoặc vị trí ghim nằm ngoài phạm vi 27 quốc gia Liên minh Châu Âu và Vương quốc Anh.
2. Hệ thống hiển thị cảnh báo lỗi: *"Selected location is outside our European service coverage area. Please choose a valid pickup and destination within the EU or United Kingdom."*
3. Khách hàng chọn lại địa điểm nằm trong phạm vi phục vụ hợp lệ.

#### EXC-05: Chưa chọn ngựa (0 con) hoặc chọn vượt quá 9 con ngựa
1. Tại bước 7, khách hàng bấm gửi đơn nhưng:
   - Chưa tick chọn con ngựa nào : Hệ thống báo lỗi ngay dưới danh sách ngựa: *"Please select at least 1 racehorse for the transport booking."*
   - Hoặc tick chọn nhiều hơn 9 con ngựa : Hệ thống báo lỗi: *"A standard specialized horse truck can accommodate a maximum of 9 racehorses. For larger shipments, please split into multiple bookings or contact Customer Support."*
2. Hệ thống giữ nguyên giao diện để khách hàng điều chỉnh lại số lượng ngựa hợp lệ.

#### EXC-06: Ngựa đua bị trùng lịch trình với một chuyến vận chuyển khác
1. Tại bước 10, hệ thống kiểm tra phát hiện có ít nhất một con ngựa trong danh sách đang được phân công vào một chuyến vận chuyển khác có lịch trình trùng lặp (ở trạng thái `APPROVED`, `PLANNING` hoặc `IN_TRANSIT`).
2. Hệ thống từ chối lưu đơn và hiển thị thông báo lỗi chỉ rõ cá thể ngựa bị xung đột: *"Horse [Horse Name] (Microchip: [Microchip Number]) is already scheduled for another active transport during this period. Please select another horse or adjust your schedule."*
3. Khách hàng bỏ chọn con ngựa bị trùng lịch hoặc đổi sang cá thể ngựa khác.

#### EXC-07: Xung đột gửi trùng lặp đồng thời do thao tác đa thiết bị (Concurrency Conflict - BR-038)
1. Khách hàng mở biểu mẫu trên 2 tab hoặc 2 thiết bị khác nhau và nhấn gửi đơn gần như đồng thời, hoặc click chuột liên tiếp nhiều lần (double-click) với cùng một tập hợp thông tin (cùng điểm đón, điểm giao, cùng ngày giờ khởi hành và cùng danh sách mã số ngựa).
2. Giao dịch đầu tiên đến máy chủ được xử lý thành công và tạo đơn hàng.
3. Yêu cầu thứ hai gửi trùng lặp đến sau bị hệ thống phát hiện xung đột khóa dữ liệu, từ chối tạo đơn thứ hai và phản hồi thông báo an toàn: *"A booking with identical parameters has just been created. Please check your bookings list."*

#### EXC-08: Lỗi hệ thống khi sinh mã yêu cầu vận chuyển
1. Do sự cố gián đoạn cơ sở dữ liệu hoặc xung đột thuật toán, hệ thống không thể cấp phát mã định danh duy nhất cho đơn hàng.
2. Hệ thống hủy bỏ giao dịch, ghi nhận log sự cố và hiển thị thông báo lỗi thân thiện: *"A system error occurred while generating your booking code. Please try submitting again."*
3. Khách hàng nhấn Submit lại để hệ thống xử lý phiên tạo đơn mới.

---

## Acceptance Criteria

### AC-001: Khởi tạo yêu cầu vận chuyển quốc tế thành công tuyến Vương quốc Anh đi Pháp
- **Given**: Khách hàng đã đăng nhập vào hệ thống và đang ở biểu mẫu tạo yêu cầu vận chuyển mới.
- **When**: 
  - Khách hàng chọn điểm đón: "Newmarket Stables, Newmarket, Suffolk, United Kingdom" (tọa độ vĩ độ `52.2435`, kinh độ `0.4042`, quốc gia United Kingdom).
  - Khách hàng chọn điểm giao: "Chantilly Racecourse, Chantilly, France" (tọa độ vĩ độ `49.1931`, kinh độ `2.4853`, quốc gia France).
  - Khách hàng chọn ngày giờ khởi hành sau thời điểm hiện tại đúng 65 ngày. Giao diện hiển thị đối chiếu song song cả giờ địa phương của khách và giờ UTC.
  - Khách hàng tick chọn 2 con ngựa đua từ danh sách sở hữu kèm ghi chú chăm sóc riêng.
  - Khách hàng nhập ghi chú chung 50 từ và nhấn "Submit Booking".
- **Then**: 
  - Hệ thống cấp phát mã yêu cầu duy nhất có định dạng `REQ-YYYYMMDD-XXXX`.
  - Lưu bản ghi yêu cầu vận chuyển với trạng thái `PENDING`, lưu 4 trường tọa độ kinh độ và vĩ độ, lưu quốc gia United Kingdom và France, lưu 2 con ngựa và ghi nhận tổng số ngựa là 2.
  - Tạo một bản ghi trong lịch sử trạng thái với hành động gửi yêu cầu, từ trạng thái chưa có sang Chờ duyệt.
  - Hệ thống phát thông báo thời gian thực qua SignalR đến Logistics Manager.
  - Giao diện hiển thị thông báo tạo thành công và tự động chuyển hướng khách hàng sang màn hình Chi tiết yêu cầu vận chuyển (UC-12).

### AC-002: Khởi tạo yêu cầu vận chuyển nội địa Pháp thành công với Lead Time 21 ngày
- **Given**: Khách hàng chọn điểm đón tại "ParisLongchamp Racecourse, Paris, France" và điểm giao tại "Chantilly Racecourse, Chantilly, France" (cùng thuộc quốc gia France).
- **When**: Khách hàng chọn ngày giờ khởi hành cách thời điểm hiện tại đúng 22 ngày, chọn 1 con ngựa và nhấn "Submit Booking".
- **Then**: Hệ thống xác thực tuyến nội địa hợp lệ (đáp ứng đủ $\ge 21\text{ ngày}$), tạo yêu cầu thành công ở trạng thái `PENDING` và hiển thị thông báo thành công.

### AC-003: Chặn chọn thời gian khởi hành vi phạm Lead Time tối thiểu
- **Given**: Khách hàng thiết lập tuyến đường quốc tế từ Vương quốc Anh sang Pháp.
- **When**: Khách hàng chọn thời gian khởi hành cách thời điểm hiện tại 45 ngày (nhỏ hơn 60 ngày) và nhấn "Submit Booking".
- **Then**: Hệ thống chặn gửi đơn, hiển thị thông báo lỗi yêu cầu thời gian đăng ký trước tối thiểu 60 ngày đối với tuyến quốc tế và không có bản ghi đơn hàng nào được tạo trong cơ sở dữ liệu.

### AC-004: Chặn chọn ngày đến sớm hơn ngày khởi hành
- **Given**: Khách hàng chọn ngày khởi hành là ngày $T + 65\text{ ngày}$.
- **When**: Khách hàng chọn ngày đến mong muốn là ngày $T + 63\text{ ngày}$ (sớm hơn ngày khởi hành) và nhấn "Submit Booking".
- **Then**: Hệ thống báo lỗi "The expected arrival date cannot be earlier than the departure date." và ngăn chặn lưu dữ liệu.

### AC-005: Chặn gửi đơn khi chưa chọn ngựa (0 con) hoặc chọn quá 9 con ngựa
- **Given**: Khách hàng đã điền tuyến đường và thời gian hợp lệ.
- **When**: Khách hàng để trống danh sách ngựa (0 con) hoặc chọn 10 con ngựa và nhấn "Submit Booking".
- **Then**: Hệ thống hiển thị thông báo lỗi validation tương ứng: yêu cầu chọn ít nhất 1 con ngựa (với trường hợp 0 con) hoặc cảnh báo giới hạn tối đa 9 con ngựa cho một xe tải chuyên dụng (với trường hợp 10 con).

### AC-006: Chặn chọn con ngựa đang bị trùng lịch trình vận chuyển
- **Given**: Con ngựa "Golden Thunder" đã được xếp vào một chuyến vận chuyển khác có lịch trình khởi hành vào ngày $X$.
- **When**: Khách hàng tạo một đơn hàng mới có thời gian vận chuyển trùng lặp với ngày $X$ và tick chọn con ngựa "Golden Thunder".
- **Then**: Hệ thống chặn lưu và hiển thị thông báo con ngựa "Golden Thunder" đang có lịch trình vận chuyển khác trong khoảng thời gian này.

### AC-007: Thêm nhanh hồ sơ ngựa mới qua dialog thành công ngay trên form tạo đơn
- **Given**: Khách hàng đang ở biểu mẫu tạo đơn và danh sách ngựa cá nhân chưa có con ngựa cần chuyển.
- **When**: Khách hàng nhấn "+ Add New Horse", nhập đầy đủ thông tin tên ngựa, giống, số passport và số vi mạch microchip hợp lệ trong modal, sau đó nhấn "Save Horse".
- **Then**: Hồ sơ ngựa mới được lưu thành công, modal đóng lại, con ngựa mới lập tức xuất hiện trong danh sách và được tick chọn sẵn vào đơn hàng hiện tại.

### AC-008: Chặn gửi trùng lặp đồng thời từ nhiều thiết bị (Concurrency Idempotency)
- **Given**: Khách hàng đăng nhập trên 2 thiết bị và nhấn Submit đồng thời cho cùng một đơn hàng có cùng tuyến đường, ngày giờ và tập hợp ngựa.
- **When**: Hai yêu cầu gửi đến máy chủ trong cùng một khoảng thời gian vài giây.
- **Then**: Chỉ có 1 đơn hàng duy nhất được tạo thành công trong cơ sở dữ liệu. Yêu cầu thứ hai nhận được thông báo phản hồi an toàn về việc đơn hàng tương tự vừa được tạo.

---

## References

### Tài liệu Kiến trúc & Đặc tả Kỹ thuật
- **TDD-002**: Kiến trúc Quản lý Yêu cầu Vận chuyển & Quy trình Phê duyệt (Transport Booking Management Architecture).
- **TDD-003**: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện (Fleet & Route Management Architecture).
- **API Contract Flow 1**: Đặc tả API B1 (`POST /api/v1/bookings`) và cấu trúc đối tượng Booking.

### Quy tắc Nghiệp vụ Liên quan (Business Rules)
- **BR-001**: Đăng ký & Đăng nhập Khách hàng qua Google OAuth và định danh khách hàng.
- **BR-003**: Phân quyền truy cập theo vai trò (RBAC: vai trò Khách hàng - `CUSTOMER`).
- **BR-004**: Quy định nền tảng truy cập (Duy nhất ứng dụng Responsive Web App).
- **BR-005**: Quy định giới hạn địa lý (27 quốc gia EU và Vương quốc Anh) và ngôn ngữ hệ thống (Tiếng Anh chuẩn).
- **BR-016**: Quy chuẩn cấp phát mã định danh `REQ-YYYYMMDD-XXXX` và danh mục 4 trạng thái chuẩn của đơn hàng (`PENDING, APPROVED, REJECTED, CANCELLED` - Tuyệt đối không có trạng thái `DRAFT` trong cơ sở dữ liệu).
- **BR-017 & BR-030**: Quy định thời gian khởi hành mong muốn tối thiểu (Lead Time Policy: tối thiểu 21 ngày cho nội địa và tối thiểu 60 ngày cho quốc tế).
- **BR-018**: Quy định địa điểm khởi hành, điểm đến và lưu trữ tọa độ kinh vĩ độ bản đồ Geoapify (số thập phân có tối đa 10 chữ số, trong đó 4 chữ số sau dấu phẩy).
- **BR-019**: Quy chuẩn định danh cá thể ngựa đua (Mã Passport 15 ký tự và mã vi mạch Microchip 15 chữ số duy nhất).
- **BR-020**: Quy định bảo toàn trạng thái `PENDING` khi quản lý đơn hàng chờ duyệt.
- **BR-022**: Điều kiện tiên quyết để phê duyệt đơn hàng (Đơn hàng bắt buộc phải có từ 1 con ngựa trở lên mới đủ điều kiện duyệt ở UC-13).
- **BR-024**: Quy định cách ly và bảo vệ dữ liệu (Khách hàng chỉ tạo và xem đơn hàng của chính mình).
- **BR-025**: Quy định tính bất biến của nhật ký lịch sử trạng thái đơn hàng (với hành động gửi yêu cầu).
- **BR-038**: Quy định xử lý xung đột đồng thời và kiểm soát giao dịch khi gửi yêu cầu (Multi-Device Concurrency & FCFS).
- **BR-042**: Quy định quan hệ thực thể 1-1 giữa Booking và Transport (khi được duyệt ở Flow 1 UC-13).
- **BR-044**: Tách biệt hoàn toàn nghiệp vụ Báo giá ra khỏi tiến trình đặt chỗ (Báo giá được quản lý độc lập ở Flow 6).
- **BR-045**: Tiền đề cho cơ chế tự động nhận diện đến đích bằng Geofence bán kính 500 mét dựa trên tọa độ điểm giao.
- **BR-081**: Kiểm chứng tính hợp lệ của tọa độ địa lý.
- **BR-BOOKING-02**: Giới hạn sức chứa tối đa từ 1 đến 9 cá thể ngựa cho một xe tải chở ngựa chuyên dụng tiêu chuẩn.

### Liên kết Phụ thuộc Hệ thống (Dependencies)
- **Dịch vụ Bản đồ & Định vị**: Geoapify Maps Geocoding & Autocomplete API.
- **Dịch vụ Thời gian thực**: SignalR Notification Hub (`/hubs/notifications`) phát sự kiện cho Quản lý Điều hành Logistics.
- **Mô-đun liên kết trong Flow 1**:
  - UC-08-a: Quản lý danh sách ngựa sở hữu của khách hàng (My Horses).
  - UC-08-b: Quản lý ngựa tham gia và yêu cầu đặc biệt của chuyến vận chuyển.
  - UC-09: Cập nhật thông tin yêu cầu vận chuyển khi đang ở trạng thái Chờ duyệt (`PENDING`).
  - UC-10: Hủy yêu cầu vận chuyển (Cancel Booking).
  - UC-12: Xem chi tiết yêu cầu vận chuyển (View Booking Details).
  - UC-13: Phê duyệt yêu cầu vận chuyển (Approve Booking - yêu cầu $\ge 1$ ngựa).
  - UC-15: Xem nhật ký lịch sử thay đổi trạng thái đơn hàng.
- **Mô-đun liên kết xuyên suốt các Flow**:
  - Flow 2 (UC-18): Áp dụng mẫu hồ sơ pháp lý và kiểm dịch dựa trên quốc gia xuất phát và quốc gia đích đến.
  - Flow 3 (UC-33, UC-34): Kế thừa tọa độ Geoapify để khớp địa điểm danh mục và lập Kế hoạch Lộ trình.
  - Flow 4 (UC-53, BR-045): Tọa độ điểm giao làm tâm tính toán bán kính Geofence 500 mét tự động ghi nhận đến đích.
  - Flow 6 (UC-67, UC-78): Số lượng ngựa (1–9 con) làm căn cứ lựa chọn dòng xe S/M/L phục vụ tính toán hóa đơn Báo giá.

---

## Non-Functional Requirements

- **Bảo mật & Phân quyền (Security & RBAC)**: 
  - Xác thực nghiêm ngặt vai trò `CUSTOMER` qua JWT Access Token.
  - Chống lỗ hổng IDOR: Thông tin người tạo đơn được trích xuất trực tiếp từ định danh phiên làm việc của máy chủ, chặn mọi hành vi can thiệp hoặc giả mạo thông tin chủ sở hữu đơn hàng.
  - Kiểm tra quyền sở hữu đối với từng con ngựa được chọn vào đơn hàng.
- **Toàn vẹn Dữ liệu & Kiểm soát Tương tranh (Data Integrity & Concurrency)**:
  - Toàn bộ thao tác tạo Booking, gán liên kết ngựa và ghi nhật ký lịch sử trạng thái phải được thực thi trong cùng một giao dịch cơ sở dữ liệu nguyên tử (ACID).
  - Khóa tương tranh loại trừ race condition khi người dùng gửi nhiều yêu cầu tạo đơn đồng thời từ nhiều thiết bị (BR-038).
  - Tọa độ địa lý được lưu dưới dạng số thập phân có tối đa 10 chữ số, trong đó 4 chữ số sau dấu phẩy.
- **Hiệu năng Hệ thống (Performance)**:
  - Thời gian xử lý và phản hồi của thao tác tạo đơn dưới 800ms trong điều kiện kết nối mạng tiêu chuẩn.
  - Thời gian trả về gợi ý tìm kiếm địa chỉ Geoapify Autocomplete dưới 300ms.
- **Khả năng Sử dụng & Tương thích (Usability & Compatibility)**:
  - Giao diện Web responsive vận hành mượt mà trên mọi kích thước màn hình (Máy tính để bàn, Máy tính bảng, Điện thoại di động) (BR-004).
  - Hiển thị trực quan bản đồ tương tác với hai điểm ghim phân biệt rõ ràng (Màu xanh cho điểm đón, Màu đỏ cho điểm giao).
  - Toàn bộ nhãn hiển thị, thông báo và chỉ dẫn trên giao diện sử dụng Tiếng Anh chuẩn (BR-005).

---

## Out of Scope

- Tự động phân công phương tiện vận chuyển và tài xế (do Điều phối viên và Quản lý Logistics thực hiện ở Flow 3).
- Lập kế hoạch lộ trình và phân bổ các trạm dừng nghỉ chi tiết dọc đường (do Điều phối viên thực hiện ở UC-33).
- Tự động phê duyệt đơn hàng (đơn hàng bắt buộc phải trải qua quy trình xem xét điều kiện vận tải và phê duyệt thủ công bởi Quản lý Logistics tại UC-13).
- Lập và phát hành hóa đơn Báo giá (hệ thống tự động khởi tạo Báo giá từ bảng giá định mức sau khi đơn hàng được phê duyệt ở Flow 6).

---

## Phụ lục Nghiệp vụ: Đề xuất Ca Kiểm thử Biên & Luồng Ngoại lệ Kỹ thuật

### 1. Bảng Ca Kiểm thử Biên (Boundary Value Test Cases)

| Mã test | Tên ca kiểm thử biên | Dữ liệu đầu vào kiểm thử | Kết quả mong đợi |
| :---: | :--- | :--- | :--- |
| **BND-01** | **Biên Lead Time Nội địa (Hợp lệ)** | Khởi hành đúng $21\text{ ngày } 00\text{ giờ } 00\text{ phút}$ kể từ thời điểm hiện tại theo giờ UTC. | Hệ thống **chấp nhận**, tạo đơn hàng hợp lệ ở trạng thái `PENDING`. |
| **BND-02** | **Biên Lead Time Nội địa (Vi phạm)** | Khởi hành lúc $20\text{ ngày } 23\text{ giờ } 59\text{ phút}$ kể từ thời điểm hiện tại UTC (thiếu 1 phút). | Hệ thống **chặn**, báo lỗi yêu cầu đăng ký trước tối thiểu 21 ngày cho tuyến nội địa. |
| **BND-03** | **Biên Lead Time Quốc tế (Hợp lệ)** | Khởi hành đúng $60\text{ ngày } 00\text{ giờ } 00\text{ phút}$ kể từ thời điểm hiện tại theo giờ UTC. | Hệ thống **chấp nhận**, tạo đơn hàng hợp lệ ở trạng thái `PENDING`. |
| **BND-04** | **Biên Lead Time Quốc tế (Vi phạm)** | Khởi hành lúc $59\text{ ngày } 23\text{ giờ } 59\text{ phút}$ kể từ thời điểm hiện tại UTC (thiếu 1 phút). | Hệ thống **chặn**, báo lỗi yêu cầu đăng ký trước tối thiểu 60 ngày cho tuyến quốc tế. |
| **BND-05** | **Biên khoảng cách tối thiểu (Hợp lệ)** | Khoảng cách đường chim bay giữa tọa độ điểm đón và điểm giao đúng $100\text{ mét}$. | Hệ thống **chấp nhận**, cho phép gửi đơn. |
| **BND-06** | **Biên khoảng cách tối thiểu (Vi phạm)** | Khoảng cách đường chim bay giữa tọa độ điểm đón và điểm giao là $99\text{ mét}$. | Hệ thống **chặn**, báo lỗi điểm đón và điểm giao quá gần nhau ($< 100\text{m}$). |
| **BND-07** | **Biên ngày đến mong muốn** | Ngày đến mong muốn trùng đúng ngày khởi hành mong muốn (ngày đến bằng ngày khởi hành). | Hệ thống **chấp nhận** (phù hợp với các chuyến di chuyển cự ly ngắn trong ngày). |
| **BND-08** | **Biên số lượng ngựa tối thiểu (Hợp lệ)** | Khách hàng tick chọn đúng **1 con ngựa**. | Hệ thống **chấp nhận**, tạo đơn hàng và ghi nhận tổng số ngựa là 1. |
| **BND-09** | **Biên số lượng ngựa tối đa (Hợp lệ)** | Khách hàng tick chọn đúng **9 con ngựa** (vừa khít sức chứa 1 xe tải chuyên dụng). | Hệ thống **chấp nhận**, tạo đơn hàng và ghi nhận tổng số ngựa là 9. |
| **BND-10** | **Biên số lượng ngựa vượt ngưỡng (Vi phạm)** | Khách hàng tick chọn **10 con ngựa**. | Hệ thống **chặn**, cảnh báo vượt quá giới hạn sức chứa 1 xe tải chuyên dụng (tối đa 9 con). |
| **BND-11** | **Biên độ dài ghi chú chung** | Ghi chú chung đúng 500 từ so với 501 từ. | Đúng 500 từ: hệ thống chấp nhận; 501 từ: hệ thống chặn và báo lỗi vượt quá giới hạn độ dài. |

### 2. Luồng Xử lý Ngoại lệ Kỹ thuật Dự phòng (Geoapify & SignalR)

#### EXC-09: Dịch vụ bản đồ Geoapify gặp sự cố hoặc gián đoạn kết nối
- **Bối cảnh**: Dịch vụ Geoapify bị quá tải, hết hạn mức quota hoặc kết nối mạng từ trình duyệt của khách hàng không thể tải bản đồ tương tác.
- **Hành vi hệ thống**:
  1. Khi ô tìm kiếm địa chỉ không tải được gợi ý sau 5 giây, giao diện hiển thị thông báo hướng dẫn: *"Map geocoding service is temporarily unresponsive. You can enter the full address manually."*
  2. Hệ thống cho phép khách hàng nhập địa chỉ bằng văn bản thuần túy và đánh dấu địa điểm đang chờ xác định tọa độ.
  3. Đơn hàng vẫn được gửi và lưu trữ an toàn ở trạng thái `PENDING`. Hệ thống kích hoạt tác vụ chạy nền (Background geocoding job) để tự động truy vấn bổ sung tọa độ khi dịch vụ phục hồi, hoặc gửi cảnh báo cho Điều phối viên bổ sung tọa độ thủ công trước khi phê duyệt.

#### EXC-10: Kênh truyền thông báo thời gian thực SignalR gặp sự cố
- **Bối cảnh**: Sau khi cơ sở dữ liệu đã lưu trữ thành công đơn hàng, kết nối WebSocket tới SignalR hub bị gián đoạn hoặc máy chủ thông báo tạm thời không phản hồi.
- **Hành vi hệ thống**:
  1. **Nguyên tắc bảo toàn giao dịch**: Sự cố phát tín hiệu SignalR tuyệt đối **không làm hủy bỏ (rollback) giao dịch tạo đơn hàng** của khách hàng (vì dữ liệu đơn hàng đã được bảo đảm toàn vẹn trong CSDL).
  2. Hệ thống ghi log cảnh báo lỗi gửi thời gian thực.
  3. Đơn hàng mới vẫn hiển thị bình thường trong danh sách yêu cầu của Quản lý Logistics (UC-11) thông qua cơ chế truy vấn dữ liệu định kỳ, đồng thời hệ thống tự động ghi nhận thông báo vào Hộp thư thông báo lưu trữ (Notification Inbox) và gửi Email thông báo tới Quản lý Logistics để đảm bảo không bị bỏ sót đơn.

---

## Open Questions & Design Decisions (Ghi chú Quyết định Thiết kế Nghiệp vụ)

Phần này ghi lại các quyết định thiết kế đã được làm rõ và thống nhất nhằm phục vụ công tác rà soát nghiệp vụ và lưu trữ hồ sơ phân tích:

1. **Quyết định về số lượng ngựa tối thiểu (0 ngựa vs 1 ngựa)**:
   - *Vấn đề*: Bản thảo cũ cho phép tạo đơn với 0 con ngựa ("Save & Add Horses Later") nhưng UC-13 lại yêu cầu $\ge 1$ ngựa mới được duyệt, gây nhiễu cho thông báo gửi tới Quản lý Logistics.
   - *Quyết định thống nhất*: Bắt buộc đơn hàng phải có từ 1 đến 9 con ngựa ngay khi tạo. Khách hàng chưa có ngựa có thể tạo nhanh qua modal tích hợp UC-08-a ngay trên form. Điều này đảm bảo mọi đơn hàng ở trạng thái `PENDING` đều hợp lệ và sẵn sàng để thẩm định.
2. **Quyết định về căn cứ giới hạn 9 con ngựa**:
   - *Vấn đề*: Có ý kiến cho rằng giới hạn 9 con ngựa dựa trên bảng báo giá Tier S/M/L của Flow 6, điều này vi phạm nguyên tắc BR-044 (Báo giá độc lập).
   - *Quyết định thống nhất*: Giới hạn 9 con ngựa là quy tắc an toàn vật lý và kiểm dịch động vật của xe tải chở ngựa chuyên dụng (Horse Truck Capacity - BR-BOOKING-02). Một xe chỉ có 9 khoang đơn độc lập để bảo đảm an toàn sinh học. Báo giá Flow 6 chỉ kế thừa lại quy chuẩn này.
3. **Quyết định về phạm vi tuyến nội địa**:
   - *Vấn đề*: Bản thảo cũ ghi tuyến nội địa chỉ hỗ trợ Vương quốc Anh (UK).
   - *Quyết định thống nhất*: Định nghĩa tuyến nội địa áp dụng bình đẳng cho mọi quốc gia trong phạm vi phục vụ (điểm đón và điểm giao cùng nằm trong 1 nước, ví dụ Pháp $\rightarrow$ Pháp, Đức $\rightarrow$ Đức, Anh $\rightarrow$ Anh) với Lead Time tối thiểu 21 ngày; tuyến quốc tế là khác quốc gia với Lead Time tối thiểu 60 ngày.
4. **Quyết định về phương thức vận chuyển (Transport Type)**:
   - *Quyết định thống nhất*: Bỏ lựa chọn phương thức vận chuyển khỏi biểu mẫu của khách hàng. Khách hàng chỉ yêu cầu điểm đi, điểm đến và thời gian; việc lựa chọn phương tiện đường bộ, phà biển hay hầm ngầm thuộc thẩm quyền điều phối kỹ thuật của Điều phối viên (RC) tại Flow 3.
