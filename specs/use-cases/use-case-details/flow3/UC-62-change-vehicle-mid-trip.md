---
id: UC-62
links:
  depends_on:
    - ref: API-F3-ROUTE-PLAN
      why: "API RP8: đổi xe giữa chặng"
    - ref: UC-61
      why: "Chi phí thay xe phải APPROVED trước khi đổi"
    - ref: BR-076
      why: "Đổi xe giữa chuyến và khóa xe theo duyệt chi phí"
    - ref: BR-036
      why: "Điều chỉnh phương tiện khẩn cấp"
  related:
    - ref: UC-49
      why: "Chế độ đổi xe trước khởi hành"
---
# UC-62: Đổi xe giữa chặng khi xe gặp sự cố (Mid-trip Vehicle Change During Incident)

## Metadata

- **Story**: 
  - Là **Điều phối viên Đội xe & Lộ trình (Fleet & Route Coordinator - RC)**, khi xe chở ngựa gặp sự cố hư hỏng dọc đường và Quản lý Logistics (LM) đã phê duyệt chi phí thuê xe thay thế (`REPLACEMENT_VEHICLE`), tôi muốn thực hiện đổi xe chuyên dụng thay thế cho chặng đang chạy và các chặng tiếp theo chưa đến của kế hoạch lộ trình trực tiếp trên hệ thống, để đảm bảo chuyến xe có phương tiện tiếp tục hành trình an toàn, đồng thời hệ thống tự động đồng bộ thay thế ở các lộ trình dự phòng/quay về liên quan.
  - Là **Tài xế (Driver)** và **Hộ tống (Escort)**, chúng tôi muốn nhận được thông báo điều phối phương tiện thay thế kịp thời tại hiện trường để tiếp nhận xe cứu viện và tiếp tục chuyến đi.
  - Là **Quản lý Logistics (LM)**, tôi muốn nhận thông báo khi RC hoàn tất đổi xe để giám sát toàn diện tiến độ giải quyết sự cố.
- **Context**: UC-62 thuộc Flow 3 (Xử lý Sự cố & Điều chỉnh Lộ trình Khẩn cấp), kết nối trực tiếp với Flow 3 (Kế hoạch Lộ trình) và Flow 4 (Điều hành Chuyến đi).
  - **Chu trình đổi xe giữa chặng chuẩn mực (End-to-End Incident Vehicle Replacement Flow)**:
    1. Tài xế hoặc Hộ tống báo sự cố xe (UC-68) $\rightarrow$ Sự cố `REPORTED`, có `VehicleIncidentDetail`. **Xe chưa bị khóa lúc báo cáo**.
    2. Tài xế hoặc Hộ tống gửi yêu cầu chi phí phát sinh loại `REPLACEMENT_VEHICLE` (thuê xe thay thế) cho sự cố đó (UC-60) $\rightarrow$ Chi phí `PENDING`.
    3. Route Coordinator thấy yêu cầu chi phí và theo dõi tiến độ.
    4. Logistics Manager (LM) thẩm định và phê duyệt chi phí (UC-61) $\rightarrow$ Chi phí `APPROVED`. Tại thời điểm này, xe hỏng chính thức chuyển sang trạng thái `OUT_OF_SERVICE`.
    5. **UC-62**: Route Coordinator vào Route Plan `ACTIVE` và thực hiện đổi phương tiện cho chặng đang chạy và các chặng sau.
  - **Quy tắc thứ tự nghiêm ngặt phía Backend (Strict BE Order Enforcement)**:
    - Backend bắt buộc RC chỉ đổi xe được khi sự cố có ít nhất một chi phí `REPLACEMENT_VEHICLE` đã ở trạng thái `APPROVED` (nếu chưa duyệt $\rightarrow$ trả lỗi `422 REPLACEMENT_COST_NOT_APPROVED`).
    - LM không duyệt lần thứ hai ở bước đổi xe; việc duyệt tiền tại UC-61 chính là sự đồng ý của LM đối với phương án thay xe.
    - Phê duyệt chi phí và đổi xe là hai thao tác tách rời: BE không tự đổi xe khi LM duyệt chi phí, và không tự đổi trạng thái chi phí khi RC đổi xe.
    - Chi phí đã duyệt không bị "tiêu hao hết": cùng một sự cố có thể đổi xe nhiều lần (ví dụ đổi chặng đang chạy trước, đổi chặng sau sau).
  - **Phân định hai chế độ của API Đổi xe (RP8 - `PATCH /route-plans/{id}/vehicles`)**:
    - **Chế độ Trước khi khởi hành**: Route Plan `PRIMARY` đang `CONFIRMED`, chọn chặng theo `sequenceNo`, **không gửi `incidentReportId`** (xem UC-49).
    - **Chế độ Giữa chuyến (UC-62)**: Route Plan đang `ACTIVE`, Transport đang `IN_TRANSIT`, chọn chặng theo `routePlanRouteId` (chọn theo `sequenceNo` bị từ chối `400`), **bắt buộc gửi kèm `incidentReportId`** của sự cố thuộc Transport này.
  - **Phạm vi các chặng đổi được khi `ACTIVE`**:
    - Chặng đang chạy (đã `ActualDepartureAt`, chưa `ActualArrivalAt`): Đổi được.
    - Chặng chưa khởi hành của Route Plan `ACTIVE` (PRIMARY, hoặc BACKUP / RETURN đã kích hoạt): Đổi được.
    - Chặng của Route Plan BACKUP hoặc RETURN đang `CONFIRMED` (chưa kích hoạt): Đổi được trong cùng một lần gọi.
    - Chặng đã đến (`ActualArrivalAt`): **Không đổi được** (`422 SEGMENT_ALREADY_COMPLETED`).
    - Chặng đã bị thay thế (`supersededAt`) hoặc chặng BACKUP trước điểm rẽ: **Không đổi được** (`422 SEGMENT_NOT_IN_ITINERARY`).
    - Chặng thuê ngoài (`TransportProvider`): **Không đổi xe nội bộ** (`422 OUTSOURCED_SEGMENT`).
  - **Quy tắc tự đổi theo các kế hoạch khác (Auto-replacement - luôn bật)**:
    - Khi RC đổi xe, Backend luôn tự động thay xe hỏng bằng xe mới ở **mọi chặng chưa đến của cùng kế hoạch vận chuyển** còn giữ xe đó (kể cả các chặng của Route Plan BACKUP / RETURN `CONFIRMED` chưa kích hoạt).
    - Quy tắc này giúp RC không phải mất công quay lại đổi thủ công từng plan BACKUP.
    - Nếu RC muốn một chặng BACKUP/RETURN dùng xe khác với xe thay thế ở tuyến chính: RC liệt kê chặng đó trong request với xe riêng (không bị tự đổi đè).
    - Nếu cùng một xe bị thay bằng các xe khác nhau ở nhiều chặng mà còn chặng chưa liệt kê $\rightarrow$ Backend trả lỗi `422 AMBIGUOUS_REPLACEMENT` (yêu cầu RC liệt kê tường minh).
  - **Trạng thái phương tiện sau khi đổi**:
    - Xe mới gán vào chặng đang chạy $\rightarrow$ chuyển sang `IN_USE`.
    - Xe mới chỉ gán vào chặng chưa khởi hành $\rightarrow$ chuyển sang `ASSIGNED` (nếu đang `AVAILABLE`).
    - Xe hỏng bị gỡ, đang `IN_USE` $\rightarrow$ chuyển sang `MAINTENANCE` (nếu sự cố ghi cần sửa, kéo xe, hoặc xe không chạy được).
    - Xe hỏng đã là `OUT_OF_SERVICE` (từ UC-61) $ightarrow$ giữ nguyên `OUT_OF_SERVICE`.
    - Xe mới đang `IN_USE` ở **chuyến khác** không được gán vào bất kỳ chặng nào khi đổi giữa chuyến (`422 VEHICLE_UNAVAILABLE`), vì sự cố cần xe ngay, xe đang chạy chuyến khác chưa chắc về kịp.
  - **Audit Trail & Thông báo**:
    - Ghi nhận `CatalogAuditLog` loại `ROUTE_PLAN_VEHICLES_CHANGED`.
    - Phát thông báo mức độ ưu tiên **`URGENT`** tới nhân viên của kế hoạch vận chuyển, tài xế và hộ tống các chặng bị đổi, và mọi Quản lý Logistics đang hoạt động.
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Người dùng đã đăng nhập với vai trò `FLEET_ROUTE_COORDINATOR`.
2. Chuyến vận chuyển (`Transport`) đang ở trạng thái di chuyển trên đường (`IN_TRANSIT`).
3. Kế hoạch lộ trình (`RoutePlan`) mở trên giao diện đang ở trạng thái `ACTIVE`.
4. Bản ghi sự cố xe (`IncidentReport`) của chuyến vận chuyển này đang ở trạng thái hoạt động (`REPORTED` hoặc `PENDING`).
5. Sự cố xe đã có ít nhất một yêu cầu chi phí loại `REPLACEMENT_VEHICLE` ở trạng thái đã phê duyệt (`APPROVED`) bởi Quản lý Logistics (từ UC-61).
6. Phương tiện bị gỡ bỏ phải đúng là xe được ghi nhận trong sự cố (`VehicleIncidentDetail`).
7. Có ít nhất một phương tiện chuyên dụng thay thế hợp lệ và khả dụng (đáp ứng phương thức, tải trọng, giấy tờ còn hạn và không trùng lịch).

### Trigger

- Route Coordinator xem chi tiết sự cố tại màn hình Xử lý sự cố (UC-59), thấy chi phí `REPLACEMENT_VEHICLE` đã được duyệt và bấm nút **"Đổi xe"** (Task D-04), hệ thống tự động điều hướng sang trang Route Plan `ACTIVE` kèm tham số `?changeVehicle={incidentReportId}`.
- Hoặc Route Coordinator trực tiếp truy cập trang chi tiết Route Plan `ACTIVE` của chuyến và bấm nút **"Đổi xe"** trên thanh công cụ (Task D-02).

---

## Flow

### Main Flow: Điều phối đổi phương tiện giữa chặng khi xảy ra sự cố

1. **Truy cập giao diện Đổi xe giữa chuyến**:
   - Route Coordinator nhấn nút "Đổi xe" từ màn hình sự cố hoặc trang chi tiết Route Plan `ACTIVE`.
   - Hệ thống mở hộp thoại **"Đổi Phương Tiện Lộ Trình (Giữa chuyến)"** (Change Vehicles Dialog - Task K-03):
     - Hiển thị thông tin sự cố liên kết: Mã sự cố (`incident_code`), biển số xe bị sự cố, trạng thái chi phí thay xe (`APPROVED`).
     - Hiển thị mốc thời gian cập nhật gần nhất của Route Plan (`lastUpdatedAt`).
2. **Hiển thị danh sách các chặng khả dụng**:
   - Hệ thống quét và hiển thị danh sách các chặng có thể đổi xe:
     - Chặng đang chạy (Active Segment).
     - Các chặng tiếp theo chưa đến của Route Plan `ACTIVE`.
     - Các chặng của Route Plan `BACKUP` hoặc `RETURN` đã được phê duyệt `CONFIRMED` trước đó.
   - Hệ thống hiển thị xe hiện tại đang được gán cho từng chặng.
3. **Lựa chọn chặng và phương tiện thay thế**:
   - Route Coordinator tích chọn chặng cần đổi xe (hệ thống nhận dạng bằng UUID `routePlanRouteId`).
   - RC mở hộp chọn phương tiện:
     - Hệ thống gọi API `GET /api/v1/vehicles?transportPlanId={id}&availableFrom={date}&availableTo={date}` để truy xuất danh sách xe khả dụng.
     - RC chọn phương tiện chuyên dụng mới thay thế từ danh sách (xe đang `AVAILABLE` hoặc xe đang đi cùng đoàn trong cùng chuyến vận chuyển).
4. **Nhập lý do đổi xe**:
   - RC nhập lý do nghiệp vụ bắt buộc vào ô `reason` (ví dụ: *"Xe hỏng động cơ tại km120 cao tốc A1, đổi sang xe thay thế BKS 29C-99999 theo chi phí đã được LM phê duyệt"*).
5. **Xác nhận đổi xe**:
   - RC nhấn nút **"Xác Nhận Đổi Xe"**.
6. **Hệ thống xử lý giao dịch đổi xe tại Backend (API RP8)**:
   - Hệ thống gửi request `PATCH /api/v1/route-plans/{routePlanId}/vehicles` với payload:
     ```json
     {
       "lastUpdatedAt": "2026-10-27T09:30:00Z",
       "reason": "Xe hỏng động cơ tại km120, đổi sang xe thay thế đã duyệt chi phí",
       "incidentReportId": "c7d1e5a2-3b4f-4a60-9e8d-1f2a3b4c5d6e",
       "segments": [
         {
           "routePlanRouteId": "5a6b7c8d-9e0f-4a1b-8c2d-3e4f5a6b7c8d",
           "vehicleIds": ["3f1c0d52-8a41-4c7e-9b1a-2d6e5f7a8b90"]
         }
       ]
     }
     ```
   - Backend thực hiện kiểm tra toàn diện trong giao dịch Serializable (khóa Transport $ightarrow$ TransportPlan $ightarrow$ RoutePlans $ightarrow$ Vehicles):
     - Kiểm tra vai trò người gọi là RC (`403 FORBIDDEN` nếu sai).
     - Kiểm tra Route Plan đang `ACTIVE` và Transport đang `IN_TRANSIT`.
     - Kiểm tra sự cố tồn tại, thuộc Transport này và đang mở (`REPORTED`/`PENDING`).
     - Kiểm tra sự cố có chi phí `REPLACEMENT_VEHICLE` đã ở trạng thái `APPROVED`.
     - Kiểm tra mọi xe bị gỡ bỏ đều là xe mà sự cố ghi nhận.
     - Kiểm tra `lastUpdatedAt` khớp phiên bản dữ liệu Route Plan (chống ghi đè).
     - Kiểm tra chặng chưa đến nơi, chưa bị thay thế, không nằm trước điểm rẽ BACKUP, và không phải chặng thuê ngoài.
     - Kiểm tra xe mới thỏa mãn tiêu chuẩn: không nằm trong sự cố hỏng hóc khác, đúng loại phương thức, đủ tải trọng số ngựa, giấy tờ đăng kiểm bảo hiểm còn hạn, không bị trùng lịch với chuyến khác, và không đang `IN_USE` ở chuyến khác.
7. **Cập nhật dữ liệu và tự động thay thế theo (Auto-replacement)**:
   - Hệ thống gán xe mới vào các chặng được chỉ định trong `segments`.
   - **Tự động thay thế theo**: Hệ thống tự động thay xe hỏng bằng xe mới ở tất cả các chặng tiếp theo chưa đến của cùng kế hoạch vận chuyển (kể cả các chặng của Route Plan BACKUP/RETURN `CONFIRMED`).
   - Cập nhật trạng thái xe:
     - Xe mới: Chuyển sang `IN_USE` nếu gán vào chặng đang chạy; chuyển sang `ASSIGNED` nếu gán vào chặng sau.
     - Xe cũ bị gỡ: Chuyển sang `MAINTENANCE` nếu sự cố báo cần sửa/kéo/không chạy được; hoặc giữ nguyên `OUT_OF_SERVICE` nếu đã bị khóa từ UC-61.
   - Ghi bản ghi kiểm toán `ROUTE_PLAN_VEHICLES_CHANGED` vào `CatalogAuditLog`.
   - Phát thông báo khẩn cấp ưu tiên **`URGENT`** ("Route plan vehicles changed") tới Tài xế, Hộ tống, Transport Specialist và toàn bộ Quản lý Logistics đang hoạt động.
8. **Phản hồi và hoàn tất**:
   - Hệ thống trả về kết quả thành công `200 OK` kèm danh sách xe được giải phóng (`releasedVehicleIds`), xe đưa vào bảo trì (`maintenanceVehicleIds`), các chặng tự đổi theo (`appliedSegmentIds`) và thời điểm cập nhật mới `updatedAt`.
   - Giao diện đóng Dialog, hiển thị thông báo thành công: *"Đổi phương tiện lộ trình thành công. Xe mới [Biển số] đã được gán vào hành trình."*
   - Giao diện Route Plan và Giám sát hành trình (UC-63) tự động làm mới dữ liệu để hiển thị thông tin xe mới.

---

### Alternative Flows

#### ALT-01: Chỉ định xe khác nhau cho các chặng BACKUP / RETURN
1. Tại Bước 3, RC muốn chặng của tuyến chính dùng xe thay thế A, nhưng chặng của tuyến dự phòng BACKUP dùng xe thay thế B.
2. RC thêm một phần tử vào danh sách `segments` với `routePlanRouteId` của chặng BACKUP và chỉ định `vehicleIds = [Xe B]`.
3. Khi xử lý, Backend áp dụng Xe A cho tuyến chính, Xe B cho chặng BACKUP được liệt kê tường minh, và cơ chế tự động đổi theo sẽ không ghi đè lên chặng BACKUP đã được chỉ định riêng.

#### ALT-02: Đổi xe nhiều lần cho cùng một sự cố
1. Sau khi đã đổi xe cho chặng đang chạy, vài giờ sau RC nhận thấy cần điều chỉnh xe cho các chặng ngày hôm sau.
2. RC mở lại Route Plan và thực hiện thao tác đổi xe cho các chặng tiếp theo với cùng mã `incidentReportId` ban đầu.
3. Backend xác nhận chi phí `REPLACEMENT_VEHICLE` của sự cố đã `APPROVED` vẫn còn hiệu lực và cho phép thực hiện đổi xe tiếp theo mà không yêu cầu LM phải phê duyệt lại chi phí mới.

---

### Exception Flows

#### EXC-01: Chi phí thay xe chưa được phê duyệt (422 REPLACEMENT_COST_NOT_APPROVED)
1. RC cố tình thực hiện đổi xe giữa chuyến khi chi phí `REPLACEMENT_VEHICLE` đang ở trạng thái `PENDING`, `REJECTED`, hoặc sự cố chưa có yêu cầu chi phí thay xe nào.
2. Hệ thống chặn thao tác và hiển thị thông báo lỗi: *"Chi phí thuê xe thay thế chưa được Quản lý Logistics phê duyệt. Vui lòng chờ phê duyệt chi phí tại UC-61 trước khi thực hiện đổi xe."*

#### EXC-02: Phương tiện thay thế không khả dụng hoặc bận ở chuyến khác (422 VEHICLE_UNAVAILABLE)
1. RC chọn một phương tiện đang ở trạng thái `MAINTENANCE`, `INACTIVE`, `OUT_OF_SERVICE`, hoặc xe đang di chuyển (`IN_USE`) ở một chuyến vận chuyển khác.
2. Hệ thống chặn lại và báo lỗi: *"Phương tiện được chọn hiện không khả dụng hoặc đang thực hiện chuyến vận chuyển khác. Vui lòng chọn phương tiện đang ở trạng thái Sẵn sàng (AVAILABLE)."*

#### EXC-03: Xung đột ghi đè dữ liệu lộ trình (409 ROUTE_PLAN_MODIFIED)
1. Trong lúc RC đang mở hộp thoại đổi xe, một người dùng khác hoặc hệ thống đã cập nhật dữ liệu của Route Plan (trường `lastUpdatedAt` bị lệch).
2. RC nhấn xác nhận đổi xe.
3. Hệ thống trả về mã lỗi `409 ROUTE_PLAN_MODIFIED`.
4. Hệ thống hiển thị cảnh báo: *"Kế hoạch lộ trình vừa được cập nhật bởi một phiên làm việc khác. Dữ liệu đã được làm mới. Vui lòng kiểm tra lại và thực hiện lại thao tác."*

#### EXC-04: Xung đột tự đổi xe mơ hồ (422 AMBIGUOUS_REPLACEMENT)
1. Cùng một xe cũ bị gỡ ra nhưng RC lại thay bằng các xe khác nhau ở các chặng liệt kê (ví dụ chặng 2 thay bằng xe B, chặng 3 thay bằng xe C), trong khi vẫn còn chặng 4 chưa được liệt kê cũng đang sử dụng xe cũ đó.
2. Hệ thống không thể tự suy luận chặng 4 nên đổi sang xe B hay xe C.
3. Hệ thống trả về lỗi `422 AMBIGUOUS_REPLACEMENT`.
4. Hệ thống hướng dẫn: *"Phát hiện xung đột thay xe: Cùng một xe được thay bằng nhiều xe khác nhau. Vui lòng liệt kê cụ thể phương tiện thay thế cho tất cả các chặng còn lại."*
5. RC tích chọn bổ sung các chặng còn lại và chỉ định rõ xe cho từng chặng.

#### EXC-05: Chặng đã hoàn thành hoặc không còn trong lộ trình (422 SEGMENT_ALREADY_COMPLETED / SEGMENT_NOT_IN_ITINERARY)
1. RC chọn một chặng xe đã đến nơi (`actualArrivalAt` đã có giá trị) hoặc chặng đã bị hủy/thay thế trước đó.
2. Hệ thống từ chối với lỗi tương ứng và yêu cầu RC chỉ chọn các chặng chưa đến của lộ trình.

#### EXC-06: Phương tiện bị gỡ không thuộc sự cố báo hỏng (422 VEHICLE_NOT_IN_INCIDENT)
1. Chuyến xe có nhiều xe đi cùng đoàn, RC chọn gỡ một xe không phải là xe gặp sự cố hỏng hóc được ghi nhận trong `VehicleIncidentDetail`.
2. Hệ thống từ chối cập nhật với mã lỗi `422 VEHICLE_NOT_IN_INCIDENT`: *"Chỉ được phép đổi phương tiện gặp sự cố đã được ghi nhận trong báo cáo sự cố."*

---

## Acceptance Criteria

### AC-001: Đổi xe giữa chuyến thành công khi sự cố có chi phí REPLACEMENT_VEHICLE đã duyệt
- **Given**: Chuyến vận chuyển đang `IN_TRANSIT`, Route Plan đang `ACTIVE`, xe X bị hỏng và sự cố đã có chi phí `REPLACEMENT_VEHICLE` được LM phê duyệt `APPROVED`.
- **When**: Route Coordinator chọn chặng đang chạy, chọn xe thay thế Y (`AVAILABLE`), nhập lý do hợp lệ và gửi yêu cầu đổi xe.
- **Then**:
  - Hệ thống gán xe Y vào chặng đang chạy và cập nhật trạng thái xe Y thành `IN_USE`.
  - Xe X được chuyển sang `MAINTENANCE` hoặc giữ nguyên `OUT_OF_SERVICE`.
  - Hệ thống ghi nhận nhật ký kiểm toán `ROUTE_PLAN_VEHICLES_CHANGED`.
  - Hệ thống phát thông báo khẩn cấp `URGENT` tới Tài xế, Hộ tống và Quản lý Logistics.

### AC-002: Chặn đổi xe khi chi phí thay xe chưa được phê duyệt
- **Given**: Sự cố xe có yêu cầu chi phí `REPLACEMENT_VEHICLE` vẫn đang ở trạng thái `PENDING` hoặc chưa có yêu cầu chi phí nào.
- **When**: Route Coordinator gửi lệnh đổi xe giữa chuyến.
- **Then**: Hệ thống từ chối xử lý với mã lỗi `422 REPLACEMENT_COST_NOT_APPROVED` và không thay đổi dữ liệu lộ trình.

### AC-003: Cơ chế tự động thay thế theo (Auto-replacement) trên các chặng tương lai
- **Given**: Lộ trình chính và lộ trình dự phòng BACKUP đều đang gán xe X cho các chặng tiếp theo chưa đi.
- **When**: RC thực hiện đổi xe X thành xe Y cho chặng hiện tại mà không liệt kê các chặng sau.
- **Then**: Hệ thống tự động thay thế xe X thành xe Y ở tất cả các chặng sau chưa đến của cả lộ trình chính và lộ trình BACKUP (`appliedSegmentIds`), giải phóng hoàn toàn xe X.

### AC-004: Chặn chọn xe đang vận hành ở chuyến vận chuyển khác
- **Given**: Xe Z đang ở trạng thái `IN_USE` trên một chuyến vận chuyển khác.
- **When**: RC chọn xe Z làm phương tiện thay thế cho sự cố giữa chuyến.
- **Then**: Hệ thống từ chối với lỗi `422 VEHICLE_UNAVAILABLE` vì sự cố cần xe ngay tại hiện trường.

### AC-005: Xử lý xung đột thay xe mơ hồ (AMBIGUOUS_REPLACEMENT)
- **Given**: Xe cũ X được thay bằng xe A ở chặng 2 và xe B ở chặng 3, trong khi chặng 4 cũng dùng xe X nhưng chưa được liệt kê.
- **When**: RC gửi yêu cầu đổi xe.
- **Then**: Hệ thống từ chối với lỗi `422 AMBIGUOUS_REPLACEMENT` và yêu cầu chỉ định rõ xe cho chặng 4.

### AC-006: Khóa lạc quan chống ghi đè phiên bản Route Plan
- **Given**: Trường `lastUpdatedAt` gửi lên không khớp với thời điểm cập nhật mới nhất của Route Plan trong CSDL.
- **When**: RC gửi yêu cầu đổi xe.
- **Then**: Hệ thống từ chối với mã lỗi `409 ROUTE_PLAN_MODIFIED` và bảo toàn tính toàn vẹn dữ liệu.

---

## References

### Rules
- **BR-036**: Quy định điều chỉnh lộ trình và phương tiện vận chuyển khẩn cấp.
- Quy chuẩn bắt buộc phê duyệt chi phí `REPLACEMENT_VEHICLE` trước khi cho phép đổi phương tiện giữa chuyến.
- Cơ chế khóa lạc quan (Optimistic Concurrency Control) với `lastUpdatedAt`.

### Database Mapping
- `RoutePlan`: `route_plan_id`, `status` (`ACTIVE`), `updated_at`.
- `RoutePlanRoute`: `route_plan_route_id`, `route_plan_id`, `sequence_no`.
- `RoutePlanRouteVehicle`: Gán `vehicle_id` vào `route_plan_route_id`.
- `Vehicle`: `vehicle_id`, `status` (`AVAILABLE` $\rightarrow$ `ASSIGNED` / `IN_USE`; xe cũ $\rightarrow$ `MAINTENANCE` / `OUT_OF_SERVICE`).
- `IncidentReport`: `incident_report_id`, `status` (`REPORTED`, `PENDING`).
- `EmergencyCostRequest`: `emergency_cost_request_id`, `category = REPLACEMENT_VEHICLE`, `status = APPROVED`.
- `CatalogAuditLog`: `action = ROUTE_PLAN_VEHICLES_CHANGED`, lưu `beforeData` và `afterData`.
- `Notification`: `notification_type = ROUTE`, `priority = URGENT`.

### Dependencies
- **API**: `PATCH /api/v1/route-plans/{routePlanId}/vehicles` (`api-contract/route-plan-change-vehicles.md`, `flow3.md` RP8).
- **Backend Architecture**: `Backend.Everything/VEHICLE_REPLACEMENT_MID_TRIP_FLOW.md`.
- **UC-68**: Báo cáo sự cố phương tiện và giao thông ban đầu.
- **UC-60**: Đề xuất chi phí thuê xe thay thế khẩn cấp (`category = REPLACEMENT_VEHICLE`).
- **UC-61**: Phê duyệt chi phí thuê xe thay thế khẩn cấp (Logistics Manager).
- **UC-59**: Điều hướng đổi xe cho Route Coordinator từ màn hình sự cố (Nút "Đổi xe" - Task D-04).
- **UC-58**: Phê duyệt thay đổi lộ trình trong lúc vận chuyển.
- **UC-72**: Xử lý biên bản bàn giao chặng hành trình (liên quan mã lỗi `409 VEHICLE_STILL_ON_ANOTHER_TRIP`).

---

## Non-Functional

- **Data Integrity & Concurrency**: Giao dịch đổi xe được bọc trong mức cô lập Serializable với thứ tự khóa tài nguyên nghiêm ngặt: `Transport` $\rightarrow$ `TransportPlan` $\rightarrow$ `RoutePlan` $\rightarrow$ `Vehicles`, triệt tiêu hoàn toàn nguy cơ deadlock và race condition.
- **Performance**: Thời gian phản hồi của API đổi xe $\le 1.5$ giây, đảm bảo quyết định cứu hộ phương tiện được thực thi tức thì ngoài hiện trường.

---

## Out of Scope

- Tự động thay đổi tài xế hoặc nhân viên hộ tống cùng lúc với đổi xe (việc phân công lại nhân sự thực hiện qua quy trình điều động riêng tại UC-46).
- Lập biên bản bàn giao điện tử khi hoán đổi xe giữa chặng (cần quy định nghiệp vụ riêng do cùng tài xế vận hành).
- Đổi xe khi chuyến chưa khởi hành (thuộc phạm vi chế độ trước khởi hành tại UC-49).
