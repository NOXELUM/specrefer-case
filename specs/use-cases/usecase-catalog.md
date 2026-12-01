# Danh Mục Use Cases — Hệ Thống Quản Lý Vận Chuyển Ngựa Đua Xuyên Quốc Gia
## Cross-Border Racehorse Transport System (`swp391-cross-border-racehorse-transport-system`)

> **Mã đề tài / Phụ trách**: `2 — <MEMBER_1>`  
> **Dự án**: Cross-Border Racehorse Transport System  
> **Nguồn dữ liệu**: Excel `UC List Brainstorm (1).xlsx`  
> **Định dạng**: Đánh số Use Case trên toàn bộ hệ thống (UC-01 đến UC-77, AI-001)  

---

## 👥 Ma Trận 2 Nhóm Tác Nhân Chính (Actors & Responsibilities)

| Tác nhân (Actor) | Tên tiếng Việt | Phạm vi trách nhiệm cốt lõi |
|---|---|---|
| **Guest** | Khách | Truy cập các trang công khai (public pages) bao gồm trang chủ, trang đăng nhập và đăng ký, để xem các thông tin cơ bản về hệ thống và dịch vụ hiện có. |
| **Logged-in User** | Người dùng đã đăng nhập | Truy cập các tính năng và công cụ của hệ thống dựa trên vai trò và quyền hạn được phân bổ để thực hiện quy trình nghiệp vụ, quản lý dữ liệu và các hành động được ủy quyền. |

*(Ghi chú: **Logged-in User** là tác nhân cha của 6 vai trò cụ thể: Customer, Logistics Manager, Transport Specialist, Fleet & Route Coordinator, Driver, và Escort).*

---

## Flow 1 - Quản lý Tài khoản và Yêu cầu Vận chuyển

### Danh sách Use Case

| Mã UC | Tên Use Case | Mô tả Use Case | Tác nhân (Actor) |
|:---:|---|---|---|
| **UC-01** | Đăng ký tài khoản khách hàng | Cho phép người dùng bên ngoài đăng ký qua Email/Mật khẩu (họ tên, email, mật khẩu, SĐT, địa chỉ, quốc gia EU/UK — xác thực bằng mã OTP 6 số qua Email, hiệu lực 5 phút trên Redis) hoặc qua Google OAuth 2.0 để khởi tạo `Account` + `Customer` (`CUS-XXXX-XXX`). (Lưu ý: Nhân sự nội bộ không tự đăng ký mà do Logistics Manager cấp phát ở UC-05-b). | Guest |
| **UC-02** | Đăng nhập và phân quyền | Cho phép người dùng đăng nhập bằng Email/Mật khẩu hoặc Google OAuth 2.0. Hệ thống kiểm tra trạng thái xác thực email, trạng thái kích hoạt (`ACTIVE` & `is_active = true`), khóa tạm 15 phút nếu sai 5 lần, cấp JWT (`accessToken`/`refreshToken`) và điều hướng tương ứng vai trò (`CUSTOMER`, `LOGISTICS_MANAGER`, `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT`). | Guest, Logged-in User |
| **UC-03** | Quên / Khôi phục mật khẩu | Cho phép Khách hàng hoặc Nhân viên chưa đăng nhập yêu cầu khôi phục mật khẩu qua Email. Hệ thống gửi mã **OTP 6 số** (Redis, TTL 5 phút, tối đa 5 lần nhập sai, cooldown 60s) để đặt lại mật khẩu mới và thu hồi toàn bộ `RefreshToken` cũ. | Guest |
| **UC-04** | Thay đổi mật khẩu | Cho phép người dùng đang trong phiên đăng nhập có mật khẩu cục bộ đổi mật khẩu tài khoản để tăng tính bảo mật (`PUT /accounts/me/password`). Người dùng cần nhập đúng mật khẩu cũ và xác nhận mật khẩu mới. | Logged-in User |
| **UC-05-a** | Cập nhật hồ sơ cá nhân (Update Profile) | Cho phép người dùng (Logged-in User) xem và chỉnh sửa thông tin cá nhân (`fullName`, `phone`, `address`, `country`, `avatar`, và Customer có thêm `dateOfBirth`, `identityNumber`). Nếu đổi Email, hệ thống giữ email cũ dưới dạng `pendingEmail` và xác thực bằng OTP 6 số trước khi lưu chính thức. | Logged-in User |
| **UC-05-b** | Quản lý tài khoản nhân sự nội bộ (Manage Employee Accounts) | Chỉ dành cho **Logistics Manager (`LOGISTICS_MANAGER`)** và chỉ thao tác trên tài khoản **Employee**: xem danh sách, cấp tài khoản mới (`EMP-XXXX-XXX`), cập nhật `role`/`isActive`, và đổi trạng thái `ACTIVE` / `INACTIVE` / `SUSPENDED` (xóa mềm). Các vai trò khác bị từ chối `403 FORBIDDEN`. | Logistics Manager |
| **UC-06** | Đăng xuất hệ thống | Cho phép người dùng chủ động chấm dứt phiên làm việc hiện tại. Hệ thống thu hồi `RefreshToken` phía server, xóa token phía client (`Cache-Control: no-store`) và điều hướng về màn hình Đăng nhập. | Logged-in User |
| **UC-07** | Tạo yêu cầu vận chuyển mới | Cho phép Customer khởi tạo một yêu cầu vận chuyển ngựa trong phạm vi 27 nước EU + UK (`GB`). Customer nhập điểm đi/đến kèm tọa độ `decimal(10,4)`, ngày khởi hành/ngày đến mong muốn (`YYYY-MM-DD`, Lead Time 21 ngày nội địa / 60 ngày quốc tế, không giới hạn ngày tối đa), chọn tối đa 9 ngựa và ghi chú/yêu cầu đặc biệt. Hệ thống tạo mã `REQ-YYYYMMDD-XXXX`, gắn trạng thái `PENDING` và ghi nhận `SUBMIT` vào lịch sử. | Customer |
| **UC-08-a** | Quản lý danh sách ngựa sở hữu (Manage Owned Racehorses) | Cho phép Khách hàng quản lý (thêm mới, xem, chỉnh sửa, xóa mềm) danh sách hồ sơ ngựa đua sở hữu (`PassportNumber`, `MicrochipNumber` bắt buộc và Read-only khi sửa; `sex`: `MALE`, `FEMALE`, `GELDING`; hỗ trợ avatar). Chặn cả sửa lẫn xóa nếu ngựa đang nằm trong Booking `PENDING` hoặc `APPROVED`. | Customer |
| **UC-08-b** | Quản lý ngựa tham gia và yêu cầu đặc biệt (Booking Racehorses & Special Requirements) | Cho phép Khách hàng chọn từ **1 đến 9 con ngựa** từ danh sách đã lưu để thêm/gỡ khỏi Booking `PENDING`, ghi chú chăm sóc riêng cá thể (`BookingHorse.special_handling_notes`) và yêu cầu đặc biệt toàn chuyến (`Booking.special_requirements`). | Customer |
| **UC-09** | Cập nhật thông tin yêu cầu | Cho phép Customer thay đổi thông tin của yêu cầu (điểm đi/đến kèm tọa độ `decimal(10,4)`, ngày khởi hành/đến mong muốn `YYYY-MM-DD`, yêu cầu đặc biệt, ghi chú) khi yêu cầu đang ở trạng thái `PENDING`, có khóa đồng thời `lastUpdatedAt` và giữ nguyên trạng thái `PENDING` (không tạo `DRAFT` hay bản ghi lịch sử chuyển trạng thái). | Customer |
| **UC-10** | Hủy yêu cầu vận chuyển | Cho phép Customer hủy yêu cầu khi đang ở trạng thái `PENDING` (lý do >= 10 ký tự). Đối với đơn hàng đã duyệt (`APPROVED`), Logistics Manager có thể thực hiện hủy chuyến theo đàm phán/hotline (B12 - Cascade Cancellation) khi xe chưa khởi hành (`IN_TRANSIT`); hệ thống tự động đóng/hủy toàn bộ các thực thể liên quan (`Transport`, `TransportPlan`, `RoutePlan`, Dossier `CLOSED`, `DocumentRequest`, `Handover`, Hóa đơn chưa trả) và giải phóng phương tiện (không hoàn tiền đã trả). | Customer, Logistics Manager |
| **UC-11** | Xem danh sách yêu cầu vận chuyển | Cho phép Customer xem danh sách các yêu cầu do chính mình tạo và Logistics Manager xem toàn bộ danh sách trên hệ thống để phân loại, tìm kiếm và xử lý (`TS`/`RC` xem các đơn được giao qua Flow 3 UC-32). | Customer, Logistics Manager |
| **UC-12** | Xem chi tiết yêu cầu vận chuyển | Cho phép Customer (đơn của mình, truy cập chéo trả `404`) và Logistics Manager xem toàn bộ chi tiết yêu cầu (tọa độ `decimal(10,4)`, ngày khởi hành/đến mong muốn, danh sách ngựa, ghi chú đặc biệt, lịch sử duyệt/hủy) và điều hướng sang các tác nghiệp liên luồng (`UC-10` ALT-02, `UC-34`, Flow 2, Flow 4, Flow 6) khi `APPROVED`. | Customer, Logistics Manager |
| **UC-13** | Phê duyệt yêu cầu vận chuyển | Cho phép Logistics Manager kiểm tra tính khả thi (1–9 ngựa) và phê duyệt yêu cầu từ `PENDING` sang `APPROVED`, lưu người duyệt (`assigned_employee_id`), `approved_at` và chỉ tự động khởi tạo bản ghi Chuyến vận chuyển (`Transport`, mã `TR-YYYYMMDD-XXXX`, trạng thái `CREATED`). Kế hoạch tổng quát (`TransportPlan`) do LM chủ động bấm Tạo ở UC-34 (TP1). | Logistics Manager |
| **UC-14** | Từ chối yêu cầu vận chuyển | Cho phép Logistics Manager từ chối tiếp nhận một yêu cầu vận chuyển đang `PENDING`. Bắt buộc nhập lý do từ chối ($\ge 10$ ký tự). Trạng thái chuyển sang `REJECTED`, lưu người xử lý, lý do và thời điểm thực hiện. | Logistics Manager |
| **UC-15** | Xem lịch sử thay đổi trạng thái | Cho phép Customer (đơn của mình, truy cập chéo trả `404`) và Logistics Manager xem dòng thời gian các mốc **chuyển trạng thái** của Booking (`SUBMIT`: `null -> PENDING`, `APPROVE`: `PENDING -> APPROVED`, `REJECT`: `PENDING -> REJECTED`, `CANCEL`: `PENDING/APPROVED -> CANCELLED`) từ `BookingStatusHistory` bất biến. | Customer, Logistics Manager |

---

## Flow 2 - Quản lý Hồ sơ Pháp lý & Kiểm dịch Thông quan

### Danh sách Use Case

| Mã UC | Tên Use Case | Mô tả Use Case | Tác nhân (Actor) |
|:---:|---|---|---|
| **UC-16** | Quản lý danh mục quy định ** | Cho phép quản lý danh mục các quy định pháp lý, kiểm dịch, hải quan và các loại giấy tờ bắt buộc theo từng quốc gia, cửa khẩu hoặc tuyến vận chuyển. Transport Specialist có thể thêm, chỉnh sửa, xem và xóa các danh mục. | Transport Specialist |
| **UC-17** | Quản lý các bộ hồ sơ mẫu | Cho phép Transport Specialist quản lý các bộ hồ sơ mẫu tương ứng với từng trường hợp vận chuyển, trong đó xác định sẵn các loại giấy tờ bắt buộc. Ví dụ, bộ hồ sơ trong nước gồm giấy kiểm dịch và giấy tờ nguồn gốc; bộ hồ sơ xuyên biên giới gồm hộ chiếu ngựa, giấy kiểm dịch, giấy tờ hải quan và giấy tờ nguồn gốc. Transport Specialist có thể tạo, xem, cập nhật, kích hoạt/ngừng sử dụng và xóa các bộ hồ sơ mẫu. | Transport Specialist |
| **UC-18** | Áp dụng bộ hồ sơ mẫu cho chuyến vận chuyển | Cho phép Transport Specialist áp dụng bộ hồ sơ mẫu phù hợp cho chuyến vận chuyển. Hệ thống tự động gợi ý bộ mẫu theo tuyến đường của booking (4 nhóm xếp hạng) và gắn nhãn Recommended. Khi khởi tạo hoặc tùy biến, hệ thống nhận danh sách `items[]` (thay cho manualRequirements) và tự động nhân bản theo từng ngựa. | Transport Specialist |
| **UC-19** | Quản lý bộ hồ sơ pháp lý của tuyến vận chuyển | Cho phép Transport Specialist quản lý các yêu cầu hồ sơ pháp lý áp dụng cho từng tuyến vận chuyển. Hệ thống lưu các yêu cầu giấy tờ đặc thù của tuyến để có thể tự động bổ sung vào hồ sơ khi chuyến vận chuyển sử dụng tuyến đó. TS có thể thêm vào các giấy tờ phát sinh, yêu cầu đặc thù của chuyến, chỉnh sửa hoặc xóa các giấy tờ không nằm trong bộ mẫu bắt buộc | Transport Specialist / System |
| **UC-20** | Xem bộ hồ sơ pháp lý của chuyến vận chuyển | Cho phép người dùng xem tình trạng tổng thể của bộ hồ sơ pháp lý, bao gồm các giấy tờ đã có, còn thiếu, đang chờ kiểm tra, cần bổ sung, đã được xác nhận và tình trạng xét duyệt từ cơ quan chức năng. Quyền xem chi tiết được giới hạn theo từng actor. | Transport Specialist, Logistics Manager, Customer |
| **UC-21** | Tải lên giấy tờ pháp lý / y tế | Cho phép Customer tải lên các giấy tờ được yêu cầu cho từng con ngựa hoặc cho chuyến vận chuyển, ví dụ hộ chiếu ngựa, giấy chứng nhận sức khỏe, chứng nhận tiêm phòng hoặc giấy tờ sở hữu. Customer có thể cung cấp thêm thông tin như số giấy tờ, ngày cấp, ngày hết hạn và cơ quan cấp. | Customer |
| **UC-22** | Cập nhật hoặc thay thế giấy tờ đã tải lên | Cho phép Customer cung cấp phiên bản mới của một giấy tờ khi giấy tờ cũ bị sai, hết hạn, không hợp lệ hoặc được yêu cầu bổ sung lại. Hệ thống giữ lại các phiên bản cũ để đảm bảo khả năng truy vết lịch sử hồ sơ. | Customer |
| **UC-23** | Xác nhận giấy tờ hợp lệ | Cho phép Transport Specialist xác nhận một giấy tờ là hợp lệ sau khi đã kiểm tra đầy đủ và đáp ứng yêu cầu. Sau khi được xác nhận, giấy tờ được tính là hoàn thành trong checklist hồ sơ của chuyến vận chuyển. | Transport Specialist |
| **UC-24** | Yêu cầu chỉnh sửa / cung cấp lại giấy tờ * | Cho phép Transport Specialist yêu cầu Customer cung cấp lại một giấy tờ đã tải lên nhưng không hợp lệ, chẳng hạn như bị hết hạn, thiếu chữ ký, sai thông tin, file không rõ hoặc không đúng đối tượng. Transport Specialist phải ghi rõ lý do để Customer biết cần chỉnh sửa gì. | Transport Specialist |
| **UC-25** | Yêu cầu bổ sung giấy tờ còn thiếu * | Cho phép Transport Specialist xác định các giấy tờ bắt buộc mà Customer chưa cung cấp và gửi yêu cầu bổ sung. Yêu cầu có thể bao gồm danh sách giấy tờ còn thiếu, thời hạn cần bổ sung và nội dung hướng dẫn cho Customer. | Transport Specialist |
| **UC-26** | Ghi nhận nộp bộ hồ sơ tới cơ quan chức năng ** | Cho phép Transport Specialist ghi nhận việc bộ hồ sơ đã được gửi tới cơ quan kiểm dịch, hải quan hoặc cơ quan quản lý có thẩm quyền bên ngoài hệ thống. Có thể lưu ngày nộp, mã tham chiếu hồ sơ, cơ quan tiếp nhận và file xác nhận nộp hồ sơ. | Transport Specialist |
| **UC-27** | Cập nhật kết quả xét duyệt hồ sơ *** | Cho phép Transport Specialist cập nhật trạng thái xét duyệt của hồ sơ từ cơ quan chức năng, ví dụ đã nộp, đang xét duyệt, được phê duyệt hoặc bị từ chối. Nếu bị từ chối, hệ thống lưu lý do và yêu cầu chỉnh sửa để tiếp tục xử lý. | Transport Specialist |
| **UC-28a** | Nộp nhanh bằng chứng kiểm dịch tại trạm | Cho phép Escort hoặc Driver chụp ảnh tờ khai BCP và chọn kết quả sơ bộ ngay tại trạm kiểm dịch trên Mobile App để gửi thông báo thẩm định tức thì về trung tâm. | Horse Escort, Driver |
| **UC-28b** | Phê duyệt & Chốt bản ghi kiểm dịch | Cho phép Transport Specialist kiểm tra kỹ tờ khai BCP, đối chiếu danh sách mã Microchip và chốt bản ghi kiểm dịch bất biến trong ComplianceDossier trên Web App. | Transport Specialist |
| **UC-29a** | Nộp nhanh bằng chứng thông quan hải quan | Cho phép Driver chụp ảnh tờ khai/Sổ ATA Carnet đã đóng mộc và chọn kết quả sơ bộ tại cửa khẩu trên giao diện di động để gửi cảnh báo thẩm định tức thì. | Driver |
| **UC-29b** | Phê duyệt & Chốt bản ghi thông quan | Cho phép Transport Specialist thẩm định chứng từ hải quan, đối chiếu mã MRN và chốt bản ghi thông quan bất biến trong ComplianceDossier trên Web App. | Transport Specialist |
| **UC-30** | Theo dõi tiến độ hoàn thiện hồ sơ | Cho phép Transport Specialist và Logistics Manager theo dõi tổng quan mức độ hoàn thiện hồ sơ của nhiều chuyến vận chuyển, phát hiện các chuyến đang thiếu giấy tờ, có giấy tờ bị từ chối, hồ sơ sắp tới ngày khởi hành hoặc đang chờ cơ quan chức năng xét duyệt. | Transport Specialist, Logistics Manager |
| **UC-31** | Xem lịch sử xử lý hồ sơ | Cho phép xem toàn bộ lịch sử thao tác và thay đổi trạng thái của bộ hồ sơ, bao gồm ai đã tải giấy tờ, ai kiểm tra, thời điểm xác nhận, yêu cầu bổ sung, nộp hồ sơ và cập nhật kết quả xét duyệt. Mục đích là đảm bảo khả năng truy vết và kiểm soát quá trình xử lý hồ sơ. | Transport Specialist, Logistics Manager |

---

## Flow 3 - Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Danh sách Use Case

| Mã UC | Tên Use Case | Mô tả Use Case | Tác nhân (Actor) |
|:---:|---|---|---|
| **UC-32** | Xem danh sách yêu cầu vận chuyển đã được phê duyệt | Xem các yêu cầu vận chuyển đã được Quản lý Điều hành Logistics phê duyệt và đủ điều kiện để bắt đầu lập kế hoạch lộ trình. Thông tin có thể bao gồm khách hàng, danh sách ngựa, nơi đi, nơi đến, ngày mong muốn khởi hành, yêu cầu đặc biệt và loại vận chuyển trong nước hoặc quốc tế | Fleet & Route Coordinator |
| **UC-33** | Tạo lộ trình | Xây dựng lộ trình di chuyển tối ưu, xác định các điểm dừng nghỉ, trạm kiểm dịch và trạm tiếp nhiên liệu cho một yêu cầu vận chuyển đã được duyệt | Fleet & Route Coordinator |
| **UC-34** | Tạo kế hoạch tổng quát | Logistics Manager chủ động tạo Kế hoạch tổng quát (TransportPlan) cho Booking đã duyệt (APPROVED) qua API TP1 ở trạng thái `DRAFT` (kế thừa điểm đi/đến, thời gian từ Booking, chọn `Location` qua Geoapify). Logistics Manager thiết lập các tham số tổng quát. Tiện ích Báo giá / Xuất hóa đơn (Quotation) hoàn toàn độc lập và không làm thay đổi trạng thái của 4 thực thể. Trạng thái `TransportPlan` chuyển từ `DRAFT` sang `APPROVED` sau khi Khách hàng thanh toán tiền đặt cọc (DEPOSIT). | Logistics Manager |
| **UC-35** | Chỉnh sửa kế hoạch tổng quát | Thay đổi bản kế hoạch tổng quát do Manager lập | Logistics Manager |
| **UC-36** | Phân công nhân sự | Phân công nhân sự phụ trách thực hiện chuyến đi và từng chặng vận chuyển theo 2 đợt (Đợt 1: TS + RC sau khi TransportPlan APPROVED; Đợt 2: Driver + Escort sau khi RoutePlan CONFIRMED). Khi kế hoạch bị CANCELLED, toàn bộ thao tác phân công và đổi nhân sự bị khóa hoàn toàn. | Logistics Manager |
| **UC-37** | Quản lý lộ trình dự phòng | Điều phối viên tạo, xem, cập nhật lộ trình dự phòng (BACKUP) là lộ trình hỗn hợp đầy đủ cùng điểm đầu/cuối với tuyến chính. Chặng rẽ được kích hoạt khi tuyến chính gặp sự cố, hệ thống xác định điểm rẽ và gán `superseded_at` cho các chặng chính chưa đi (X13). | Fleet & Route Coordinator |
| **UC-38** | Xem lộ trình | Xem toàn bộ thông tin của kế hoạch lộ trình, bao gồm tuyến đường, phương tiện, các điểm dừng, lịch trình dự kiến, hãng hàng không nếu có và nhân sự được phân công | Fleet & Route Coordinator, Logistics Manager |
| **UC-39** | Cập nhật lộ trình | Chỉnh sửa thông tin kế hoạch lộ trình khi kế hoạch chưa được phê duyệt. Bao gồm chức năng Đổi xe trước khi khởi hành (RP8 - Pre-departure) khi RoutePlan đã CONFIRMED để thay thế xe bị kẹt hoặc trễ từ chuyến trước mà không cần lập lại lộ trình. | Fleet & Route Coordinator |
| **UC-40** | Hủy  lộ trình đang soạn thảo | Hủy một kế hoạch chưa được phê duyệt khi kế hoạch được tạo nhầm hoặc không còn được sử dụng. Việc hủy không đồng nghĩa với hủy yêu cầu vận chuyển hoặc hủy chuyến đã được phê duyệt | Fleet & Route Coordinator |
| **UC-41** | Quản lý đối tác vận chuyển | Quản lý các đơn vị vận chuyển bên ngoài mà công ty có thể hợp tác, bao gồm hãng hàng không và đơn vị vận tải đường bộ thuê ngoài, cùng thông tin loại dịch vụ mà đối tác cung cấp | Logistics Manager |
| **UC-42** | Lựa chọn dịch vụ vận chuyển thuê ngoài | Lựa chọn đối tác và dịch vụ vận chuyển phù hợp cho chặng không sử dụng phương tiện nội bộ, dựa trên tuyến, lịch trình, sức chứa và khả năng phục vụ vận chuyển ngựa | Logistics Manager |
| **UC-43** | Xem phương tiện chuyên dụng | Quản lý danh mục phương tiện chuyên dụng đường bộ (xe tải chở ngựa Horse Truck) thuộc sở hữu của công ty. Thông tin quản lý bao gồm biển số xe, sức chứa (2-9 ngựa), trang thiết bị kỹ thuật, hạn đăng kiểm/bảo hiểm và trạng thái sẵn sàng | Fleet & Route Coordinator |
| **UC-44** | Thêm phương tiện chuyên dụng | Thêm một xe tải chở ngựa chuyên dụng đường bộ mới vào CSDL master Vehicle của công ty để phục vụ điều phối các chuyến vận chuyển | Fleet & Route Coordinator |
| **UC-45** | Cập nhật thông tin phương tiện | Cập nhật thông tin như sức chứa, biển số, loại phương tiện, ghi chú vận hành hoặc các thông tin kỹ thuật liên quan | Fleet & Route Coordinator |
| **UC-46** | Cập nhật trạng thái phương tiện | Quản lý 7 trạng thái phương tiện: AVAILABLE, ASSIGNED, IN_USE, MAINTENANCE, INACTIVE, SUSPENDED, OUT_OF_SERVICE. Coordinator chỉ được đổi thủ công giữa AVAILABLE, MAINTENANCE, INACTIVE. Trạng thái OUT_OF_SERVICE do hệ thống tự động gán khi LM duyệt chi phí thay xe khẩn cấp. | Fleet & Route Coordinator |
| **UC-47** | Phê duyệt tính khả thi pháp lý của lộ trình (Thay thế phê duyệt lộ trình trước khởi hành) | *(Thay thế bằng Thẩm định Khả thi Pháp lý của TS - RP7)* Chuyên viên Pháp lý (TS) thẩm định tính khả thi pháp lý của RoutePlan; khi khả thi thì RoutePlan tự động chuyển sang `CONFIRMED` và mở quyền phân công Đợt 2 cho LM (BR-041). LM không duyệt RoutePlan trước khởi hành mà chỉ phê duyệt thay đổi lộ trình khẩn cấp dọc đường (UC-48 / EC2). | Transport Specialist |
| **UC-48** | Phê duyệt thay đổi lộ trình cho một yêu cầu vận chuyển trong lúc vận chuyển | Phê duyệt yêu cầu thay đổi lộ trình (BACKUP/RETURN) do RC gửi lên hoặc LM tự kích hoạt khi phát hiện sự cố. Bao gồm quy trình đổi xe giữa chuyến (RP8 - Mid-trip) cho RC sau khi LM duyệt chi phí thay xe REPLACEMENT_VEHICLE. | Logistics Manager |

---

## Flow 4 - Cập nhật Trạng thái & Nhật ký Hành trình

### Danh sách Use Case

| Mã UC | Tên Use Case | Mô tả Use Case | Tác nhân (Actor) |
|:---:|---|---|---|
| **UC-49a** | Xem tiến độ hành trình dành cho Điều phối & Quản lý | Xem tiến độ tổng thể trên giao diện Desktop với đầy đủ 4 tab chuyên sâu (Tổng quan, Track đường đi & Lịch sử chi tiết, Sức khỏe đàn ngựa, Real-time GPS Map). Chặng đang chạy được xác định là Active RoutePlanRoute theo BR-046; kiểm soát các cảnh báo sự cố khẩn cấp và điều phối xe. | Fleet & Route Coordinator, Logistics Manager, Transport Specialist |
| **UC-49b** | Xem tiến độ hành trình hiện trường | Xem nhanh tiến độ hành trình trên giao diện di động (Mobile-first, tối ưu 3 tab tinh gọn, ẩn hoàn toàn bản đồ GPS nặng), nắm thông tin chặng đang chạy (Active RoutePlanRoute), xem người đồng hành, gọi điện nhanh và hỗ trợ xem ngoại tuyến khi mất sóng. | Driver, Escort |
| **UC-49c** | Theo dõi hành trình chuyến vận chuyển dành cho Khách hàng | Khách hàng theo dõi tiến độ chuyến vận chuyển ngựa của mình trên Customer Portal, xem thời gian dự kiến đến nơi (ETA), tiến trình các mốc (Milestone Timeline), bản đồ lộ trình trực quan và trạng thái an toàn phúc lợi của ngựa (ẩn thông tin nội bộ). Tuyệt đối loại trừ Khách hàng khỏi danh sách nhận thông báo sự cố và ẩn hoàn toàn khối cảnh báo sự cố nội bộ. | Customer |
| **UC-50** | [KHÔNG SỬ DỤNG] Cập nhật trạng thái chặng | *(Không sử dụng / Deprecated)* Nghiệp vụ cập nhật trạng thái chặng thủ công và bảng nhật ký LegStatusHistory bị loại bỏ. Tiến độ hành trình được tracking tự động theo luồng tọa độ GPS (chu kỳ 15s) và các mốc Biên bản bàn giao HandoverRecord; chặng đang chạy được xác định là Active RoutePlanRoute theo BR-045, BR-046. | — |
| **UC-51** | Ghi nhật ký sức khỏe ngựa | Ghi nhận tình trạng từng con ngựa trong hành trình, gồm Ổn định, Bỏ ăn, Căng thẳng hoặc Bị ảnh hưởng bởi thay đổi khí hậu, hỗ trợ đính kèm nhiều liên kết ảnh chụp thực tế (BR-049). Hệ thống lưu thời điểm ghi nhận. | Escort |
| **UC-52** | Thêm ghi chú và hình ảnh tình trạng ngựa | Thêm mô tả và nhiều hình ảnh thực tế (Multi-photo URLs theo BR-049) vào nhật ký sức khỏe để làm bằng chứng về tình trạng ngựa tại thời điểm kiểm tra. | Escort |
| **UC-53** | Theo dõi vị trí thực tế | Thu nhận và hiển thị vị trí hiện tại của chuyến đi dựa trên tọa độ GPS chia sẻ từ thiết bị di động (qua giao diện Web Responsive) của Tài xế với chu kỳ 15 giây/lần. Dữ liệu GPS được truyền qua bộ nhớ tạm/WebSocket và không lưu vết (breadcrumbs) vào CSDL quan hệ (BR-046). Khi mất sóng rồi có lại, hệ thống vẽ tiếp cung đường từ điểm kết nối lại. Khi xe vào bán kính điểm đến, GPS tự động tính toán ghi nhận actual_end_at (dự phòng fallback theo HandoverRecord theo BR-045). | Driver, Fleet & Route Coordinator, Logistics Manager, Customer |
| **UC-54** | Xem trạng thái ngựa | Xem trạng thái sức khỏe từng con ngựa trên hành trình, người ghi nhận, thời điểm ghi nhận | Escort, Fleet & Route Coordinator, Logistics Manager, Customer |

---

## Flow 5 - Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp

### Danh sách Use Case

| Mã UC | Tên Use Case | Mô tả Use Case | Tác nhân (Actor) |
|:---:|---|---|---|
| **UC-55** | Báo cáo sự cố phương tiện/giao thông | Tài xế hoặc Escort báo cáo sự cố xe hoặc giao thông; trạng thái sự cố (DB v9: REPORTED -> PENDING -> RESOLVED/CANCELLED; UI: Đang xử lý / In Progress) do hệ thống tự chuyển sang PENDING, LM đóng hoặc hủy. Mọi mức độ (kể cả LOW, MEDIUM) đều gửi notification tới LM, RC và TS được phân công. Customer chỉ nhận notification đã làm sạch khi sự cố từ HIGH trở lên, bấm vào xem được chi tiết (ẩn chi phí, nút hành động, số điện thoại). Tài xế hoặc Escort có thể đánh dấu RESOLVED tại chỗ nếu tự xử lý xong tức thời không phát sinh chi phí hoặc tự hủy báo nhầm khi REPORTED chưa có chi phí; mức độ nghiêm trọng có thể nâng (LM, RC, DRV, ESC) hoặc hạ (chỉ LM). Xe chỉ bị khóa sang OUT_OF_SERVICE khi LM duyệt chi phí thay xe. | Driver, Escort |
| **UC-56** | Báo cáo sự cố sức khỏe ngựa khẩn cấp | Escort hoặc Tài xế báo cáo sự cố sức khỏe ngựa (các chỉ số sinh hiệu khám ban đầu được lưu bất biến); trạng thái sự cố (DB v9: REPORTED -> PENDING -> RESOLVED/CANCELLED; UI: Đang xử lý / In Progress) do hệ thống tự chuyển sang PENDING, LM đóng hoặc hủy. Mọi mức độ (kể cả LOW, MEDIUM) đều gửi notification tới LM, RC và TS được phân công. Customer chỉ nhận notification đã làm sạch khi sự cố từ HIGH trở lên, bấm vào xem được chi tiết (ẩn chi phí, nút hành động, số điện thoại). Escort hoặc Tài xế có thể đánh dấu RESOLVED tại chỗ nếu xử lý xong không phát sinh chi phí hoặc tự hủy báo nhầm khi REPORTED chưa có chi phí; mức độ nghiêm trọng có thể nâng (LM, RC, DRV, ESC) hoặc hạ (chỉ LM). | Escort, Driver |
| **UC-57** | Nhận thông báo cảnh báo khẩn cấp | Nhận cảnh báo sự cố thời gian thực qua Web/Push Notification cho các vai trò vận hành nội bộ ở mọi mức độ (kể cả LOW). Customer chỉ nhận thông báo đã làm sạch khi sự cố từ HIGH trở lên và bấm vào xem được chi tiết (ẩn chi phí, nút hành động, số điện thoại); không nhận thông báo kỹ thuật nội bộ. TS được phân công cũng nhận cảnh báo. Driver và Escort nhận thông báo chỉ đạo Hold & Wait kèm NOTE do LM ghi khi đề xuất RETURN không được duyệt. | Logistics Manager, Fleet & Route Coordinator, Transport Specialist, Driver, Escort |
| **UC-58** | Quyết định lộ trình thủ công khi xảy ra sự cố | Điều phối viên đề xuất kích hoạt tuyến BACKUP hoặc tuyến RETURN khi có sự cố. Khi sự cố xe cần thay xe và LM đã duyệt chi phí REPLACEMENT_VEHICLE, RC có nút Đổi xe điều hướng sang Route Plan ACTIVE kèm incidentReportId để đổi xe (RP8). | Fleet & Route Coordinator, Logistics Manager |
| **UC-59** | Đề xuất chi phí phát sinh khẩn cấp | Tạo yêu cầu chi phí phát sinh do thay đổi lộ trình khẩn cấp, đổi xe hoặc điều động bác sĩ thú y. Nếu chi phí chưa vượt quá budget ứng đối trong quy định công ty thì chỉ cần ghi nhận để hậu kiểm, không cần đề xuất duyệt | Fleet & Route Coordinator, Driver, Escort |
| **UC-60** | Xác nhận đóng sự cố & quyết toán chi phí khẩn cấp | Logistics Manager xác nhận kiểm soát toàn bộ chi phí khẩn cấp và đóng sự cố (status = RESOLVED). Ngoài ra, Driver và Escort có quyền đánh dấu sự cố là RESOLVED trực tiếp tại hiện trường nếu có phương án xử lý tức thời không gây phát sinh thêm chi phí (emergency_settlement_required = false) mà không cần chờ cấp trên phê duyệt. | Logistics Manager, Driver, Escort |
| **UC-61-a** | Phê duyệt chi phí phát sinh khẩn cấp | Phê duyệt hoặc từ chối các đề xuất chi phí phát sinh khẩn cấp (kéo xe, sửa xe, viện phí thú y, đổi tuyến, hoặc thuê xe thay thế). Khi duyệt chi phí thay xe (REPLACEMENT_VEHICLE), hệ thống tự động khóa xe cũ sang OUT_OF_SERVICE và kích hoạt điều kiện cho RC đổi xe tại UC-61-b. | Logistics Manager |
| **UC-61-b** | Đổi xe giữa chặng khi xảy ra sự cố | Khi xe gặp sự cố hỏng hóc và LM đã duyệt chi phí REPLACEMENT_VEHICLE, Route Coordinator thực hiện đổi phương tiện thay thế cho chặng đang chạy và các chặng sau trên Route Plan ACTIVE qua API RP8. Hệ thống tự động thay thế ở các chặng tương lai của cùng kế hoạch (kể cả BACKUP/RETURN). | Fleet & Route Coordinator |

---

## Flow 6 - Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị

### Danh sách Use Case

| Mã UC | Tên Use Case | Mô tả Use Case | Tác nhân (Actor) |
|:---:|---|---|---|
| **UC-62** | Xử lý biên bản bàn giao chặng hành trình | Ghi nhận biên bản bàn giao, chữ ký hai bên, tình trạng ngựa, giấy tờ và thiết bị tại các mốc tiếp nhận (Pickup), chuyển giao chặng (Transfer/Border/Carrier) và giao hàng cuối cùng (Delivery). Hỗ trợ 4 mô hình bàn giao (BR-047). Xử lý lỗi xe còn bận chuyến khác (VEHICLE_STILL_ON_ANOTHER_TRIP) tại mốc PICKUP yêu cầu RC đổi xe qua RP8 trước khi hoàn tất. | Driver, Escort, Customer, Transport Provider |
| **UC-63** | Gửi khiếu nại/claim khi nhận hàng | Khách hàng gửi khiếu nại hoặc yêu cầu bồi thường nếu phát hiện ngựa bị tổn thương, stress nặng hoặc sai lệch so với cam kết khi nhận bàn giao | Customer |
| **UC-64** | Xử lý khiếu nại/claim | Tiếp nhận, xác minh và phản hồi/giải quyết khiếu nại hoặc yêu cầu bồi thường từ khách hàng | Logistics Manager |
| **UC-65** | Gửi thông báo hoàn tất tự động | Tự động gửi Email và thông báo trên hệ thống Web (Web Notification) thông báo hành trình hoàn tất và ngựa đến nơi an toàn cho khách hàng và nội bộ | System |
| **UC-66** | Quản lý tổng hợp thu chi thực tế | Hệ thống tổng hợp các khoản chi phí của một Booking đã hoàn tất: cước vận chuyển theo tuyến, phí theo số lượng ngựa, phí hồ sơ pháp lý/kiểm dịch, và các chi phí phát sinh khẩn cấp đã được phê duyệt. Kết quả là danh sách các dòng phí đề xuất để lập hóa đơn. | System, Logistics Manager |
| **UC-67** | Lập hóa đơn thanh toán | Logistics Manager trực tiếp kê khai và lập hóa đơn gửi Khách hàng với nhiều loại (Báo giá, Đặt cọc, Quyết toán cuối cùng, Phụ thu, Ghi có/Bồi thường khiếu nại). Tự động khấu trừ tiền cọc vào hóa đơn quyết toán; kiểm tra hóa đơn quyết toán đã thanh toán trước khi lập hóa đơn bồi thường khiếu nại. | Logistics Manager |
| **UC-68** | Phát hành hóa đơn cho khách hàng | Chuyển hóa đơn từ "Nháp" sang "Đã phát hành", khóa nội dung hóa đơn và gửi thông báo tới Customer. Hệ thống ghi nhận người phát hành và thời điểm phát hành. | Logistics Manager |
| **UC-69** | Xem danh sách / chi tiết hóa đơn | Cho phép xem hóa đơn kèm từng dòng phí, tổng tiền cần thanh toán, và hạn thanh toán. Customer chỉ xem được hóa đơn thuộc Booking do mình tạo; Logistics Manager xem toàn bộ. | Customer, Logistics Manager |
| **UC-70** | Ghi nhận thanh toán | Cho phép Logistics Manager ghi nhận thanh toán của khách hàng (số tiền, phương thức, thời điểm, mã giao dịch đối chiếu). Hệ thống cập nhật và tự động chuyển trạng thái hóa đơn sang "Đã thanh toán", đồng thời sinh biên nhận tương ứng gửi cho Customer. | Logistics Manager |
| **UC-71** | Điều chỉnh / hủy hóa đơn | Cho phép hủy hóa đơn lập sai khi chưa phát sinh thanh toán, hoặc điều chỉnh khi có sai lệch. Bắt buộc nhập lý do. Hệ thống lưu vết người thao tác và thời điểm. | Logistics Manager |
| **UC-72** | Xem lịch sử trạng thái hóa đơn | Xem toàn bộ tiến trình trạng thái của hóa đơn kèm người thực hiện và thời điểm, đảm bảo khả năng truy vết tài chính. | Customer, Logistics Manager |
| **UC-73** | Xem báo cáo tỷ lệ đúng giờ | Xem báo cáo thống kê tỷ lệ chuyến đi hoàn thành đúng thời hạn cam kết (On-Time Delivery) | Logistics Manager |
| **UC-74** | Xem báo cáo tần suất sự cố & khiếu nại | Xem thống kê số lượng, phân loại sự cố, chi phí khắc phục và tỷ lệ chuyến phát sinh khiếu nại (% Claim Rate) | Logistics Manager |
| **UC-75** | Xem báo cáo so sánh thời gian vận chuyển | Xem thống kê so sánh tỷ lệ giữa số giờ thực tế với số giờ ước tính, và trung bình số ngày đến muộn (hỗ trợ số âm) theo tuyến đường | Logistics Manager |
| **UC-77** | Xem lịch sử vận chuyển | Để đảm bảo an toàn cho các con ngựa tham gia các cuộc đua, cũng như tuân thủ các quy định pháp luật, chức năng này cho phép lưu trữ và xuất khẩu toàn bộ thông tin liên quan: thời điểm, người vận chuyển, tuyến đường vận chuyển, tình trạng sức khỏe của ngựa vào thời điểm đó, cũng như các giấy tờ liên quan. (Lý do: Để đảm bảo trách nhiệm bồi thường và tính minh bạch về mặt pháp lý trong trường hợp xảy ra sự cố khi vận chuyển những con ngựa có giá trị cao ra nước ngoài.) | Logistics Manager |
| **UC-78** | Quản lý Bảng giá định mức | Quản lý danh mục Bảng giá định mức (PriceList) áp dụng cho hệ thống: tạo mới bản nháp, nhân bản từ bảng giá đang hoạt động (clone), chỉnh sửa thông tin, và kích hoạt bảng giá duy nhất (activate). Khi bảng giá đang ở trạng thái hoạt động (is_active = true), hệ thống khóa bất biến ngăn chặn mọi thao tác chỉnh sửa (PRICE_LIST_LOCKED). | Logistics Manager, Administrator |
| **UC-79** | Quản lý Dòng chi phí định mức | Quản lý chi tiết các dòng định mức chi phí (PriceListItem) trong một Bảng giá bản nháp: cước cơ bản theo km, cước theo từng đầu ngựa, phụ phí qua phà/đường hầm, chi phí thủ tục hải quan/kiểm dịch. Ràng buộc đơn giá unit_price >= 0. Tự động snapshot đơn giá và tỷ lệ thuế VAT vào hóa đơn báo giá khi Booking được duyệt. | Logistics Manager, Administrator |

---


## Flow 7 - Trợ lý AI & Gợi ý Giáo án (Gemini Assistant)

### Danh sách Use Case

| Mã UC | Tên Use Case | Mô tả Use Case | Tác nhân (Actor) |
|:---:|---|---|---|
| **AI-001** | Trợ lý AI và Gợi ý Giáo án | Tích hợp trợ lý Gemini Assistant cho hội viên, HLV và lễ tân để tra cứu lịch, lớp, sân, hội viên, điểm danh, yêu cầu hỗ trợ và công việc còn thiếu; chuẩn bị tối đa 3 thẻ hành động cho người dùng xác nhận trước khi thực hiện nghiệp vụ; và hỗ trợ HLV tạo bản nháp giáo án từ dữ liệu khóa học, tiến độ, sức khỏe, điểm danh và đánh giá học viên mà không tự động ghi dữ liệu vào hệ thống. | Member, Coach, Receptionist |

---
