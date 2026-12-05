---
id: UC-72
links:
  depends_on:
    - ref: API-F4-BIEN-BAN-BAN-GIAO-CHANG
      why: "API HO1–HO7, EP1: biên bản bàn giao"
    - ref: BR-045
      why: "Tác động thời gian thực khi bàn giao hoàn tất"
    - ref: BR-047
      why: "Bàn giao với đối tác vận chuyển PROVIDER"
    - ref: BR-016
      why: "Định dạng mã handover_code"
    - ref: BR-038
      why: "Xung đột cập nhật đồng thời nhiều thiết bị"
    - ref: BR-042
      why: "Quan hệ 1-1 Booking và Transport"
    - ref: BR-082
      why: "Bật vị trí trước khi nhận bàn giao PICKUP"
    - ref: BR-025
      why: "Biên bản đã ký là bất biến"
    - ref: BR-043
      why: "Chặng hàng không, đường thủy qua đối tác"
    - ref: BR-033
      why: "Đổi tài xế tạo mốc bàn giao TRANSFER"
    - ref: BR-035
      why: "Nhật ký hiện trường gắn thời gian"
    - ref: BR-005
      why: "Giới hạn địa lý và ngôn ngữ"
    - ref: BR-004
      why: "Web đáp ứng cho từng vai trò"
  related:
    - ref: UC-63
      why: "Tạo biên bản bàn giao từ màn tiến độ"
---
# UC-72: Xử lý biên bản bàn giao chặng hành trình (Process Route Leg Handover Record)

## Metadata

- **Story**: 
  - Là **Driver** hoặc **Horse Escort**, tôi muốn lập, đối chiếu và ký biên bản bàn giao điện tử (`HandoverRecord`) tại các điểm mốc giao cắt giữa các chặng (`RoutePlanRoute`) — bao gồm tiếp nhận đầu chuyến từ khách hàng (`PICKUP`), bàn giao chuyển giao giữa các tài xế nội bộ (`TRANSFER`), bàn giao kiểm soát tại cửa khẩu (`BORDER_HANDOVER`), chuyển tiếp cho đối tác vận chuyển bên ngoài (`CARRIER_HANDOVER`), và giao ngựa cho khách hàng tại đích đến cuối cùng (`DELIVERY`) — để phân định rõ ràng trách nhiệm pháp lý giữa các bên, xác nhận tình trạng thể chất của ngựa, kiểm đếm hồ sơ giấy tờ và bàn giao nguyên vẹn trang thiết bị đi kèm.
  - Là **Customer** (hoặc người đại diện nhận bàn giao), tôi muốn cùng nhân sự vận chuyển kiểm tra thể trạng ngựa, đối chiếu hồ sơ và trang thiết bị đi kèm, ghi nhận sai lệch (nếu có) và ký xác nhận trên biên bản bàn giao điện tử (e-POD) tại điểm xuất phát (`PICKUP`) và điểm đến cuối cùng (`DELIVERY`), để xác nhận tình trạng ngựa và tài sản khi bàn giao.
  - Là **Logistics Manager** hoặc **Fleet & Route Coordinator**, tôi muốn theo dõi và nghiệm thu các mốc bàn giao theo từng chặng hành trình trong thời gian thực, đảm bảo tính liên tục của chuỗi vận chuyển, quản lý chặt chẽ sự chuyển giao giữa các nhân sự/đối tác phụ trách từng `RoutePlanRoute`, và làm căn cứ đóng chuyến đi cũng như quyết toán hóa đơn cuối cùng (UC-18).
- **Context**: 
  - **Kiến trúc phân rã tuyến đường & vận hành trong hệ thống:**
    - `Booking`: Đơn đặt dịch vụ vận chuyển của Khách hàng (`Customer`).
    - `Transport`: Chuyến vận chuyển thực tế tương ứng 1-1 với `Booking` (theo BR-042).
    - `TransportPlan`: Kế hoạch vận chuyển tổng thể cho chuyến `Transport`.
    - `Route`: Tuyến đường có hướng nối giữa hai địa điểm (`from_location_id` $\rightarrow$ `to_location_id`), là **đơn vị đường đi cơ sở nhỏ nhất** được định nghĩa sẵn trong danh mục CSDL của công ty và có thể tái sử dụng.
    - `RoutePlan`: Tập hợp các `Route` có thứ tự nối tiếp nhau tạo thành lộ trình di chuyển hoàn chỉnh từ điểm đón đến điểm trả.
    - `RoutePlanRoute`: Việc áp dụng một `Route` cụ thể trong một `RoutePlan`, quy định số thứ tự chặng (`sequence_no`), nhân sự phụ trách (`driver_employee_id`), thời gian dự kiến và thực tế.
  - **Lý do nghiệp vụ phải bàn giao giữa các `RoutePlanRoute`:**
    - Mỗi chặng `RoutePlanRoute` được phụ trách bởi các nhân sự `Employee` khác nhau (đổi tài xế/escort tại các trạm trung chuyển để đảm bảo giới hạn thời gian lái xe an toàn theo BR-033) hoặc bởi các đơn vị vận chuyển bên ngoài `TransportProvider` khác nhau (chặng bay, phà biển theo BR-043).
    - Do đó, tại điểm kết thúc của mỗi `RoutePlanRoute` và chuyển sang `RoutePlanRoute` tiếp theo, hệ thống **bắt buộc phải lập biên bản bàn giao (`HandoverRecord`)** để phân định trách nhiệm pháp lý đối với đàn ngựa giá trị cao, hồ sơ pháp lý và tài sản đi kèm.
  - **Phân loại các hình thức bàn giao (`handover_type`):**
    1. `PICKUP`: Tiếp nhận ngựa từ Khách hàng tại điểm xuất phát. Bên giao là Khách hàng (`from_type = CUSTOMER`, `from_customer_id`), bên nhận là Nhân sự công ty (`to_type = EMPLOYEE`, `to_employee_id`). Chặng: `from_route_plan_route_id = null`, `to_route_plan_route_id` = Chặng 1 (`sequence_no = 1`).
    2. `TRANSFER`: Bàn giao chuyển tiếp nội bộ giữa hai chặng của công ty (đổi xe hoặc đổi tài xế tại trạm dừng). Cả hai bên đều là Nhân sự (`from_type = EMPLOYEE`, `to_type = EMPLOYEE`). Chặng: `from_route_plan_route_id` = Chặng $n$, `to_route_plan_route_id` = Chặng $n+1$ (`to.sequence_no = from.sequence_no + 1`).
    3. `BORDER_HANDOVER`: Bàn giao kiểm soát thú y / hải quan tại khu vực cửa khẩu biên giới (BCP).
    4. `CARRIER_HANDOVER`: Bàn giao chuyển tiếp với đơn vị vận chuyển đối tác bên ngoài (`TransportProvider` đường hàng không/phà biển):
       - Cho phép bàn giao giữa **Đối tác và Nhân viên** (`PROVIDER ↔ EMPLOYEE`): Employee giao ngựa cho Provider hoặc Provider giao ngựa lại cho Employee sau chặng thuê ngoài.
       - Cho phép bàn giao giữa **Đối tác và Khách hàng** (`PROVIDER ↔ CUSTOMER`): Đối tác nhận ngựa trực tiếp từ Khách hàng tại điểm xuất phát hoặc Đối tác giao ngựa trực tiếp cho Khách hàng tại điểm đích.
    5. `DELIVERY`: Giao ngựa cho Khách hàng tại điểm đích cuối cùng. Bên giao là Nhân sự công ty (`from_type = EMPLOYEE`, `from_employee_id`) hoặc Đối tác (`from_type = PROVIDER`), bên nhận là Khách hàng (`to_type = CUSTOMER`, `to_customer_id`). Chặng: `from_route_plan_route_id` = Chặng cuối cùng, `to_route_plan_route_id = null`.
    6. `OTHER`: Bàn giao trong các tình huống đặc biệt khác (chuyển viện thú y khẩn cấp, bàn giao tạm thời).
  - Thu thập chữ ký xác nhận hai bên (`sender_signature_url` và `receiver_signature_url`) tạo thành biên bản bàn giao điện tử có tính chất pháp lý (e-POD - Electronic Proof of Delivery).
  - **Tác động nghiệp vụ sau khi hoàn tất bàn giao (`status = COMPLETED` - BR-045):**
    - Với bàn giao đầu chuyến (`PICKUP`): Hệ thống chính thức ghi nhận **thời gian xuất phát thực tế (`actual_departure_at`)** cho chuyến `Transport`.
    - Với bàn giao trung gian (`TRANSFER`, `BORDER_HANDOVER`, `CARRIER_HANDOVER`): Chốt xong trách nhiệm chặng trước, kích hoạt điều kiện mở quyền thực hiện cho chặng tiếp theo (`to_route_plan_route_id`).
    - Với bàn giao cuối cùng (`DELIVERY` hoặc `CARRIER_HANDOVER` chặng cuối): Cập nhật chuyến `Transport` sang `COMPLETED`, ghi nhận `completed_at`; ghi nhận **thời gian kết thúc thực tế (`actual_arrival_at`)** làm phương án dự phòng (`fallback`) nếu tín hiệu định vị GPS không khả dụng; cập nhật `RoutePlan` sang `COMPLETED`; đủ điều kiện tạo hóa đơn quyết toán cuối cùng `FINAL` (UC-18).
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391 (Responsive Web App: Mobile-first cho Driver/Escort tại hiện trường, Desktop cho Quản lý & Khách hàng)
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Người dùng thao tác đã đăng nhập hệ thống với phân quyền phù hợp:
   - **Bắt buộc người chủ động thực hiện hành động Tạo biên bản bàn giao ([Create Handover Record]) phải là nhân sự nội bộ (`EMPLOYEE`)**:
     - Có thể do nhân sự thuộc **Bên giao (Sender)** tạo: ví dụ Driver/Escort vừa kết thúc chặng trước (`from_route_plan_route_id`) bấm **[Create Handover Record]** để giao ngựa cho người phụ trách chặng sau hoặc giao cho khách hàng tại đích đến (`DELIVERY`).
     - Hoặc có thể do nhân sự thuộc **Bên nhận (Receiver)** tạo: ví dụ Driver/Escort chặng tiếp theo (`to_route_plan_route_id`) bấm **[Create Handover Record]** để tiếp nhận ngựa từ tài xế trước, hoặc Driver đến điểm hẹn đón ngựa (`PICKUP`) bấm **[Create Handover Record]** để tiếp nhận ngựa từ Khách hàng.
     - Hoặc nhân sự quản trị: `LOGISTICS_MANAGER` hoặc `FLEET_ROUTE_COORDINATOR` tạo từ trang quản lý điều hành.
   - **Khách hàng (`CUSTOMER`)**: KHÔNG có nút và không được quyền bấm **[Create Handover Record]**; Khách hàng chỉ phối hợp đối soát thực tế, rà soát thông tin và ký xác nhận điện tử trực tiếp trên thiết bị của Employee tại mốc `PICKUP` và `DELIVERY` (không dùng link xác nhận từ xa).
2. Chuyến vận chuyển (`Transport`) đang ở trạng thái `IN_TRANSIT` (hoặc `READY` đối với mốc `PICKUP` đầu chuyến — đòi hỏi `RoutePlan PRIMARY` đã `CONFIRMED`, đã phân công đủ Driver/Escort Đợt 2, **và hồ sơ pháp lý chính `MAIN` `ComplianceDossier` đã đạt trạng thái `APPROVED`**).
3. Chặng trước đó (`from_route_plan_route_id`) đã hoàn thành di chuyển và phương tiện đã đến điểm bàn giao (`actual_arrival_at` đã được ghi nhận), trừ mốc `PICKUP` đầu chuyến có `from_route_plan_route_id = null`.
4. Bản ghi `HandoverRecord` tương ứng với mốc chuyển tiếp (`sequence_no`) được khởi tạo qua hành động **[Create Handover Record]** (hoặc mở bản ghi đã được sinh sẵn ở trạng thái `PLANNED` để bắt đầu xử lý).
5. Cả bên giao (Sender) và bên nhận (Receiver) đều có mặt tại địa điểm bàn giao (`location_name`, `address`).

### Trigger

- **Đối với Employee (Driver / Escort - Mobile Web)**: 
  - Thao tác nhấn nút **[Create Handover Record]** (hoặc **[Tiến hành bàn giao]**) có thể được thực hiện bởi **Bên giao** hoặc **Bên nhận**, miễn là người thực hiện là `EMPLOYEE`:
    - *Bên giao thực hiện*: Driver chặng trước bấm **[Create Handover Record]** để bàn giao ngựa cho người kế tiếp.
    - *Bên nhận thực hiện*: Driver chặng tiếp theo (hoặc Driver đến điểm đón `PICKUP`) chủ động bấm **[Create Handover Record]** để tiếp nhận bàn giao.
  - Từ màn hình tiến độ hành trình (UC-63), người dùng nhấn nút **[Create Handover Record]** tại thẻ chặng tương ứng.
- **Đối với Logistics Manager (Desktop)**: Từ màn hình chi tiết kế hoạch vận chuyển (Transport Plan Details) hoặc chi tiết chuyến đi, mở tab **"Handover Records"** và nhấn nút **[Create Handover Record]** (hoặc chọn một biên bản `PLANNED` để xử lý).

---

## Flow

### Main Flow: Xử lý biên bản bàn giao chặng hành trình (Process Leg Handover Record)

1. **Khởi tạo / Mở biên bản bàn giao chặng**:
   - Nhân sự phụ trách (`EMPLOYEE` thuộc bên giao hoặc bên nhận) nhấn nút **[Create Handover Record]** (Tạo biên bản bàn giao) trên giao diện Web di động tại điểm mốc tương ứng.
   - Hệ thống hiển thị form khởi tạo / mở bản ghi `HandoverRecord`:
     - `handover_code`: Mã biên bản duy nhất (ví dụ: `HO-20261013-0042`).
     - `sequence_no`: Thứ tự lần bàn giao trong chuyến đi (1, 2, 3...).
     - `handover_type`: Loại bàn giao (`PICKUP`, `TRANSFER`, `BORDER_HANDOVER`, `CARRIER_HANDOVER`, hoặc `DELIVERY`).
     - `from_route_plan_route_id`: Chặng vừa kết thúc (nếu là `PICKUP` thì `null`).
     - `to_route_plan_route_id`: Chặng tiếp theo sau bàn giao (nếu là `DELIVERY` thì `null`).
     - `location_name`, `address`, `country`: Địa điểm bàn giao.
   - Trạng thái `HandoverRecord.status` chuyển từ `PLANNED` sang `IN_PROGRESS`.
2. **Xác thực và hiển thị các bên tham gia bàn giao (Parties)**:
   - Hệ thống căn cứ vào `handover_type` để thiết lập đúng cấu trúc các bên:
     - **Trường hợp `PICKUP` (Đón đầu chuyến)**:
       - Bên giao: `from_type = CUSTOMER`, `from_customer_id` trỏ vào Customer của Booking; `from_employee_id = null`.
       - Bên nhận: `to_type = EMPLOYEE`, `to_employee_id` là Driver/Escort chặng 1; `to_customer_id = null`.
     - **Trường hợp `TRANSFER` (Trung chuyển giữa 2 chặng nội bộ)**:
       - Bên giao: `from_type = EMPLOYEE`, `from_employee_id` là Driver chặng vừa xong; `from_customer_id = null`.
       - Bên nhận: `to_type = EMPLOYEE`, `to_employee_id` là Driver nhận chặng tiếp theo; `to_customer_id = null`.
       - Hệ thống kiểm tra: `from_route_plan_route_id` và `to_route_plan_route_id` phải cùng thuộc một `RoutePlan`, và `to.sequence_no = from.sequence_no + 1`.
     - **Trường hợp `BORDER_HANDOVER` (Kiểm soát tại cửa khẩu biên giới)**:
       - Cả hai bên đều là Nhân sự nội bộ (`from_type = EMPLOYEE`, `to_type = EMPLOYEE`) — Driver chặng trước bàn giao cho Driver phụ trách chặng sau qua biên giới (O-F4-22).
     - **Trường hợp `CARRIER_HANDOVER` (Chuyển giao đối tác vận chuyển bên ngoài)**:
       - Bàn giao giữa Nhân sự công ty và Đối tác (`EMPLOYEE ↔ PROVIDER` theo BR-047): bên giao là Employee (`from_type = EMPLOYEE`, `from_employee_id`) và bên nhận là Provider (`to_type = PROVIDER`, `to_transport_provider_id`), hoặc ngược lại khi nhận lại ngựa từ Provider (`from_type = PROVIDER`, `from_transport_provider_id`).
       - Hoặc đối tác nhận/giao trực tiếp với khách hàng (`PROVIDER ↔ CUSTOMER`): `from_type = PROVIDER`, `from_transport_provider_id` và `to_type = CUSTOMER`, `to_customer_id` (hoặc ngược lại).
     - **Trường hợp `DELIVERY` (Giao hàng cuối chuyến)**:
       - Bên giao: `from_type = EMPLOYEE`, `from_employee_id` là Driver chặng cuối (hoặc `from_type = PROVIDER`, `from_transport_provider_id`); `from_customer_id = null`.
       - Bên nhận: `to_type = CUSTOMER`, `to_customer_id` trỏ vào Customer; `to_employee_id = null`.
   - Giao diện hiển thị thông tin liên hệ snapshot hai bên:
     - Bên giao: `from_party_name`, `from_contact_name`, `from_contact_phone`.
     - Bên nhận: `to_party_name`, `to_contact_name`, `to_contact_phone`.
   - Cho phép người thao tác hiệu chỉnh lại tên và số điện thoại người đại diện giao/nhận thực tế tại hiện trường.
3. **Kiểm tra và ghi nhận tình trạng thực tế của ngựa**:
   - Hai bên cùng kiểm tra thể trạng từng cá thể ngựa trong đàn:
     - Đối chiếu với nhật ký sức khỏe gần nhất (`HorseHealthLog` loại `ROUTINE_CHECK`, `REST_STOP_CHECK`, hoặc `POST_TRIP_CHECK` do Escort ghi tại UC-64).
     - Đối chiếu với ảnh chụp hiện trường tại chặng trước (UC-65).
   - Người thao tác nhập đánh giá vào trường **Ghi chú tình trạng ngựa (`horse_condition_note`)**:
     - Ví dụ: *"Ngựa thể trạng tốt, nhịp thở đều, mắt sáng, không phát hiện vết xước hay dấu hiệu chấn thương sau chặng di chuyển."*
4. **Kiểm đếm và ghi nhận bàn giao hồ sơ giấy tờ pháp lý**:
   - Hai bên kiểm đếm bộ chứng từ giấy tờ pháp lý kèm theo ngựa (Hộ chiếu ngựa Horse Passport, Giấy kiểm dịch y tế Health Certificate, Sổ ATA Carnet, Giấy chứng nhận xuất nhập cảnh...):
   - Người thao tác nhập danh mục chứng từ vào trường **Ghi chú giấy tờ bàn giao (`document_handover_note`)**:
     - Ví dụ: *"Đã bàn giao đầy đủ 01 Hộ chiếu ngựa gốc số 826ABC123456789 và 01 Bản chứng nhận kiểm dịch EU BCP."*
5. **Kiểm đếm và ghi nhận bàn giao trang thiết bị đi kèm**:
   - Hai bên kiểm tra các trang thiết bị phụ kiện của ngựa (chăn chuyên dụng, bảo hộ cổ chân, dây buộc, máng ăn du lịch...):
   - Người thao tác nhập danh mục vật dụng vào trường **Ghi chú thiết bị bàn giao (`equipment_handover_note`)**:
     - Ví dụ: *"Bàn giao 01 bộ đai bảo vệ móng và 01 áo chăn trùm giữ nhiệt nguyên vẹn."*
6. **Xác nhận sai lệch / bất thường (Discrepancy Check)**:
   - Hai bên kiểm tra xem có phát sinh sai lệch nào không. Nếu không có bất thường, trường **Ghi nhận sai lệch (`discrepancy_note`)** được để trống (`null`).
7. **Thu thập chữ ký điện tử xác nhận (e-POD Signature)**:
   - Hệ thống hiển thị khung ký điện tử (Signature Canvas) trên màn hình cảm ứng:
     - **Chữ ký bên giao (Sender Signature)**: Người đại diện bên giao ký trực tiếp. Hệ thống lưu ảnh chữ ký và sinh URL `sender_signature_url`.
     - **Chữ ký bên nhận (Receiver Signature)**: Người đại diện bên nhận ký trực tiếp. Hệ thống lưu ảnh chữ ký và sinh URL `receiver_signature_url`.
8. **Xác nhận hoàn tất biên bản bàn giao chặng**:
   - Người dùng nhấn nút **[Hoàn tất bàn giao]** (Complete Handover).
   - Hệ thống kích hoạt Database Transaction cập nhật dữ liệu:
     - `HandoverRecord`:
       - `status` = `COMPLETED`.
       - `actual_handover_at` = Thời điểm hiện tại (UTC).
       - `completed_at` = Thời điểm hiện tại (UTC).
       - `updated_at` = Thời điểm hiện tại (UTC).
9. **Kích hoạt hiệu ứng liên kết theo loại bàn giao (`handover_type`)**:
   - **Nếu là `PICKUP`**: Chuyến `Transport` chính thức chuyển sang trạng thái `IN_TRANSIT`; chặng 1 (`RoutePlanRoute` sequence 1) được kích hoạt để bắt đầu lăn bánh.
   - **Nếu là `TRANSFER` / `BORDER_HANDOVER` / `CARRIER_HANDOVER`**: 
     - Chặng trước `from_route_plan_route_id` được đóng hoàn toàn.
     - Quyền lái xe và trách nhiệm được chuyển giao cho Driver của chặng tiếp theo `to_route_plan_route_id`. Chặng tiếp theo được phép kích hoạt bắt đầu di chuyển.
     - Hệ thống gửi thông báo cho Driver và Escort của chặng tiếp theo; Driver được nhắc mở chuyến và bật chia sẻ vị trí. Từ lúc này GPS (UC-66) chỉ nhận vị trí của Driver chặng tiếp theo, vị trí từ điện thoại Driver chặng trước bị bỏ qua nên Driver chặng trước không cần tắt chia sẻ.
   - **Nếu là `DELIVERY` (Bàn giao kết thúc chuyến)**:
     - Cập nhật `Transport`: `status = COMPLETED`, `completed_at` = Thời điểm hiện tại. Nếu `actual_arrival_at` chưa được hệ thống GPS tự động ghi nhận khi vào geofence 500m đích (do mất sóng hoặc lỗi định vị), hệ thống lấy mốc hoàn tất biên bản này làm thời điểm đến thực tế (`actual_arrival_at` fallback theo BR-045).
     - Cập nhật `RoutePlan`: `status = COMPLETED`.
      - Gửi thông báo hoàn tất tự động qua Email cho Khách hàng (HO5).
     - Mở điều kiện tiên quyết cho phép Logistics Manager lập hóa đơn quyết toán cuối cùng (`FINAL` Invoice - UC-18).

---

### Alternative Flows

#### ALT-01: Ghi nhận sai lệch hoặc khiếm khuyết tại mốc bàn giao chặng (Discrepancy Handling)
1. Tại bước 3, 4 hoặc 5 của Main Flow, bên nhận phát hiện có bất thường (ngựa có vết trầy xước mới, thiếu 1 phụ kiện hoặc tài liệu bị rách).
2. Người thao tác mô tả chi tiết vào trường **Ghi nhận sai lệch (`discrepancy_note`)**:
   - Ví dụ: *"Phát hiện vết xước nhẹ 2cm ở chân sau bên trái phát sinh trong chặng 2; tài xế chặng 2 và tài xế chặng 3 cùng xác nhận hiện trạng."*
3. Cả hai bên đọc rõ nội dung ghi nhận trước khi cùng ký tên ở bước 7.
4. Biên bản bàn giao vẫn hoàn tất bình thường (`status = COMPLETED`). Thông tin `discrepancy_note` được lưu vết bất biến để phân định trách nhiệm chặng nào gây ra sự cố nếu có khiếu nại sau này.

#### ALT-02: Bàn giao chuyển tiếp với đơn vị vận chuyển bên ngoài (CARRIER_HANDOVER)
1. Tại chặng vận chuyển qua phà biển hoặc chuyến bay hàng không, xe chở ngựa bàn giao cho đối tác (`TransportProvider`).
2. Bản ghi `HandoverRecord` có `handover_type = CARRIER_HANDOVER`:
   - Bên giao: Tài xế của công ty (`from_type = EMPLOYEE`, `from_employee_id`).
   - Bên nhận: Đơn vị vận chuyển đối tác (`to_type = PROVIDER`, `to_provider_id` trỏ vào `TransportProvider`, `to_party_name` lưu tên hãng vận chuyển, `to_contact_name` tên nhân viên tiếp nhận theo BR-047).
3. Sau khi đối tác vận chuyển xong, tại điểm tiếp nhận đầu bên kia, tài xế tiếp theo của công ty lập một bản ghi `HandoverRecord` tiếp theo (`CARRIER_HANDOVER`) để nhận lại ngựa từ Provider (`from_type = PROVIDER`, `from_provider_id`, `to_type = EMPLOYEE`, `to_employee_id`).

#### ALT-03: Hủy mốc bàn giao do điều chỉnh lộ trình hoặc sự cố (Cancel Handover)
1. Do xe gặp sự cố hỏng hóc hoặc tắc đường phải chuyển hướng lộ trình khẩn cấp (Flow 4), mốc bàn giao tại trạm dừng ban đầu không còn diễn ra.
2. Logistics Manager chọn thao tác **[Hủy mốc bàn giao]** (Cancel Handover).
3. Hệ thống yêu cầu nhập bắt buộc nội dung vào trường **Lý do hủy (`cancellation_reason`)** với độ dài tối thiểu 10 ký tự.
4. Hệ thống cập nhật:
   - `HandoverRecord.status` = `CANCELLED`.
   - `HandoverRecord.cancelled_at` = Thời điểm hiện tại.
   - `HandoverRecord.cancellation_reason` = Lý do đã nhập.
5. Fleet & Route Coordinator lập mốc bàn giao mới tương ứng với lộ trình thay thế (RoutePlan backup).

---

### Exception Flows

#### EXC-01: Thiếu chữ ký của một trong hai bên khi xác nhận
1. Tại bước 8 của Main Flow, người dùng nhấn [Hoàn tất bàn giao] nhưng trường `sender_signature_url` hoặc `receiver_signature_url` còn trống.
2. Hệ thống từ chối cập nhật và hiển thị cảnh báo:
   - *"Bắt buộc phải có đầy đủ chữ ký điện tử của cả Bên giao và Bên nhận để hoàn tất biên bản bàn giao chặng."*
3. Người dùng được điều hướng đến vùng chữ ký còn thiếu để hoàn tất.

#### EXC-02: Sai lệch logic cặp chặng và nhân sự phụ trách (Validation Constraint Error)
1. Hệ thống phát hiện dữ liệu chặng không thỏa mãn quy tắc nghiệp vụ:
   - `to_route_plan_route_id.sequence_no` $\ne$ `from_route_plan_route_id.sequence_no + 1`.
   - Hoặc với bàn giao nội bộ `TRANSFER`: Tài xế bên giao không khớp với `driver_employee_id` của chặng `from`, hoặc tài xế bên nhận không khớp với `driver_employee_id` của chặng `to`.
2. Hệ thống chặn lưu và thông báo lỗi:
   - *"Lỗi phân công chặng: Thứ tự chặng hoặc tài xế phụ trách không khớp với kế hoạch lộ trình đã phê duyệt. Vui lòng kiểm tra lại phân công nhân sự."*

#### EXC-03: Xe của chuyến còn đang thực hiện chuyến khác chưa về kịp (422 VEHICLE_STILL_ON_ANOTHER_TRIP - Task U-06)
1. Tại mốc bàn giao đón đầu chuyến (`PICKUP`), khi Driver bấm tạo biên bản hoặc hoàn tất bàn giao:
2. Hệ thống kiểm tra và phát hiện phương tiện chuyên dụng được phân công cho chuyến này vẫn còn chặng chưa hoàn thành ở một chuyến vận chuyển khác (chưa kết thúc hành trình trước).
3. Hệ thống chặn thao tác và trả về mã lỗi `422 VEHICLE_STILL_ON_ANOTHER_TRIP`.
4. Hệ thống hiển thị cảnh báo: *"Phương tiện được phân công cho chuyến đi này vẫn đang thực hiện chuyến khác và chưa hoàn tất. Vui lòng liên hệ Điều phối viên (Route Coordinator) để đổi xe khả dụng khác trước khi hoàn tất bàn giao PICKUP."*
5. Hướng xử lý: Route Coordinator sử dụng chức năng Đổi xe trước khi khởi hành (RP8 - `PATCH /api/v1/route-plans/{id}/vehicles`) để chuyển sang xe khác đang ở trạng thái `AVAILABLE`. Sau khi đổi xe thành công, Driver thực hiện tải lại dữ liệu và hoàn tất biên bản bàn giao.


## Acceptance Criteria

### AC-001: Khởi tạo và thiết lập chính xác các loại bàn giao (handover_type)
- **Given**: Chuyến vận chuyển `Transport` đang thực hiện theo kế hoạch lộ trình `RoutePlan`.
- **When**: Người dùng nhấn chọn thao tác **[Create Handover Record]** tại một điểm mốc giao cắt chặng.
- **Then**:
  - Người thực hiện hành động **[Create Handover Record]** bắt buộc phải là nhân sự nội bộ (`EMPLOYEE` - có thể thuộc Bên giao hoặc Bên nhận của mốc đó, hoặc Điều phối viên/Quản lý). Khách hàng (`CUSTOMER`) không có nút này và không được cấp quyền khởi tạo/tạo biên bản bàn giao.
  - `handover_type` được xác định chính xác theo đúng ngữ cảnh: `PICKUP` (đầu chuyến), `TRANSFER` (chuyển giao giữa 2 chặng nội bộ), `BORDER_HANDOVER` (cửa khẩu), `CARRIER_HANDOVER` (đối tác thuê ngoài), hoặc `DELIVERY` (trả hàng cuối cùng).
  - Thứ tự mốc `sequence_no` tăng dần tương ứng với hành trình.
  - Mã biên bản `handover_code` tuân thủ đúng định dạng `HO-YYYYMMDD-XXXX` theo BR-016.

### AC-002: Ràng buộc tính nhất quán của Parties và RoutePlanRoute
- **Given**: Một bản ghi `HandoverRecord` được tạo hoặc cập nhật.
- **When**: Hệ thống kiểm tra dữ liệu các bên và chặng:
- **Then**:
  - Nếu `from_type = CUSTOMER` $\Rightarrow$ `from_customer_id` có giá trị và `from_employee_id = null, from_transport_provider_id = null`.
  - Nếu `from_type = EMPLOYEE` $\Rightarrow$ `from_employee_id` có giá trị và `from_customer_id = null, from_transport_provider_id = null`.
  - Nếu `from_type = PROVIDER` $\Rightarrow$ `from_transport_provider_id` có giá trị và `from_employee_id = null, from_customer_id = null` (BR-047).
  - Nếu `to_type = CUSTOMER` $\Rightarrow$ `to_customer_id` có giá trị và `to_employee_id = null, to_transport_provider_id = null`.
  - Nếu `to_type = EMPLOYEE` $\Rightarrow$ `to_employee_id` có giá trị và `to_customer_id = null, to_transport_provider_id = null`.
  - Nếu `to_type = PROVIDER` $\Rightarrow$ `to_transport_provider_id` có giá trị và `to_employee_id = null, to_customer_id = null` (BR-047).
  - Khi cả `from_route_plan_route_id` và `to_route_plan_route_id` đều có giá trị: Cả hai phải cùng thuộc `RoutePlan` của chuyến và `to.sequence_no = from.sequence_no + 1`.
  - Với bàn giao `TRANSFER`: `from_employee_id` phải khớp Driver của chặng `from`, và `to_employee_id` phải khớp Driver của chặng `to`.

### AC-003: Bắt buộc đầy đủ hai chữ ký điện tử (e-POD Sender & Receiver)
- **Given**: Hai bên thực hiện bàn giao tại hiện trường.
- **When**: Nhấn nút [Hoàn tất bàn giao].
- **Then**:
  - Cả `sender_signature_url` và `receiver_signature_url` phải chứa URL chữ ký hợp lệ.
  - Nếu thiếu bất kỳ chữ ký nào, hệ thống từ chối cập nhật trạng thái `COMPLETED`.

### AC-004: Ghi nhận đầy đủ thông tin kiểm đếm và sai lệch
- **Given**: Quá trình kiểm đếm thể trạng, tài liệu và thiết bị diễn ra.
- **When**: Người dùng nhập dữ liệu vào các trường văn bản.
- **Then**: Dữ liệu được lưu trữ chuẩn xác vào các trường `horse_condition_note`, `document_handover_note`, `equipment_handover_note`, và `discrepancy_note` (nếu có sai lệch).

### AC-005: Xử lý hiệu ứng hoàn tất theo loại bàn giao
- **Given**: Bản ghi `HandoverRecord` chuyển trạng thái sang `COMPLETED`.
- **When**:
  - Nếu là `TRANSFER` / `CARRIER_HANDOVER`: Chặng tiếp theo `to_route_plan_route_id` được mở điều kiện bắt đầu di chuyển.
  - Nếu là `DELIVERY`: `Transport.status` chuyển sang `COMPLETED`, `Transport.actual_arrival_at` và `completed_at` được cập nhật, `RoutePlan.status` chuyển sang `COMPLETED`, đồng thời gửi thông báo hoàn tất cho Khách hàng.

### AC-006: Hủy mốc bàn giao có lý do bắt buộc
- **Given**: Một mốc bàn giao không diễn ra do thay đổi tuyến đường.
- **When**: Người quản lý thực hiện hủy mốc bàn giao.
- **Then**:
  - Bắt buộc phải nhập `cancellation_reason` tối thiểu 10 ký tự.
  - `HandoverRecord.status` chuyển thành `CANCELLED` và lưu mốc `cancelled_at`.

---

### AC-007: Chặn hoàn tất PICKUP khi xe đang bận chuyến khác và hướng dẫn đổi xe
- **Given**: Tài xế thực hiện bàn giao `PICKUP` đầu chuyến, nhưng xe được gán vẫn đang chạy trên một chuyến vận chuyển khác chưa hoàn tất.
- **When**: Nhấn [Hoàn tất bàn giao].
- **Then**: Hệ thống từ chối cập nhật với mã lỗi `422 VEHICLE_STILL_ON_ANOTHER_TRIP`, giữ nguyên trạng thái biên bản và hướng dẫn liên hệ Điều phối viên đổi xe qua RP8.

## References

### TDDs

- **TDD-004**: Kiến trúc Giám sát Hành trình & Nhật ký Vận chuyển Thực tế (Xử lý các mốc giao cắt giữa các chặng `RoutePlanRoute`).
- **TDD-005**: Ứng dụng Web di động tối ưu thao tác cho Driver & Escort (Chữ ký e-POD cảm ứng và ghi chép nhanh ngoài hiện trường).

### Rules

- **BR-004**: Quy định nền tảng Web đáp ứng (Responsive Web App - Mobile Web cho Driver/Escort, Desktop cho Quản lý & Khách hàng).
- **BR-005**: Giới hạn địa lý Châu Âu (27 nước EU + UK) và hiển thị ngôn ngữ Tiếng Anh.
- **BR-016**: Quy chuẩn sinh mã định danh duy nhất (`handover_code`: `HO-YYYYMMDD-XXXX`).
- **BR-025**: Nhật ký kiểm toán bất biến (Immutable Audit Trail) đối với các biên bản giao nhận đã ký.
- **BR-033**: Giới hạn thời gian lái xe an toàn tối đa 24 giờ và đổi tài xế tại trạm dừng (cơ sở phát sinh các mốc bàn giao `TRANSFER`).
- **BR-035**: Ghi chép nhật ký hiện trường có gắn mốc thời gian thực.
- **BR-038**: Kiểm soát xung đột cập nhật đồng thời nhiều thiết bị qua Database Transaction.
- **BR-042**: Quan hệ duy nhất giữa Booking, Transport và TransportPlan.
- **BR-043**: Quy định chuyển tiếp phương tiện đối tác (`TransportProvider`) cho các chặng hàng không và đường thủy.

### Dependencies

- **UC-43**: Lập kế hoạch tuyến đường (Route Plan) — nguồn sinh ra danh sách các chặng `RoutePlanRoute` và các mốc bàn giao tương ứng.
- **UC-52**: Lựa chọn đơn vị vận chuyển thuê ngoài (TransportProvider) — liên kết với loại bàn giao `CARRIER_HANDOVER`.
- **UC-63**: Xem tiến độ hành trình (Nơi hiển thị và kích hoạt các mốc bàn giao theo từng chặng).
- **UC-64 & UC-65**: Nhật ký sức khỏe ngựa & Ảnh chụp hiện trường (Căn cứ đối chiếu thể trạng ngựa tại mỗi mốc bàn giao).
- **UC-18**: Lập hóa đơn thanh toán (Yêu cầu `Transport` ở trạng thái `COMPLETED` sau khi mốc `DELIVERY` hoàn tất).

---

## Non-Functional

- **Usability**: 
  - Khung ký điện tử (Signature Canvas) hỗ trợ thao tác bằng ngón tay trên màn hình điện thoại cảm ứng với kích thước tối thiểu $300\text{px} \times 150\text{px}$, có nút [Xóa chữ ký để ký lại] nếu ký chưa chuẩn.
  - Phân định màu sắc trực quan giữa bên giao và bên nhận để tránh nhầm lẫn người ký.
- **Performance**: 
  - Dung lượng file ảnh chữ ký nén $\le 200\text{KB}$, thời gian hoàn tất gửi biên bản dưới 2 giây qua mạng di động 4G.
- **Data Integrity & Legal Compliance**: 
  - Biên bản sau khi đạt `COMPLETED` sẽ trở thành bản ghi chỉ đọc (`Read-only`), bảo đảm tính toàn vẹn pháp lý trong trường hợp tranh chấp hoặc khiếu nại bảo hiểm.
- **Resilience**: 
  - Tự động lưu cache trên trình duyệt di động phòng khi xe dừng ở khu vực sóng yếu, tự động đồng bộ khi có mạng.
