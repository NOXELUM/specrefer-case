# Danh sách Entity — DB v8

> Nguồn: [`racehorse_transport_physical_erd_final_v8.dbml`](file:///f:/BA-learning/us-generate/agile-story-skills/docs/projects/pegaxus-document/dbdiagram/racehorse_transport_physical_erd_final_v8.dbml)

---

## 1. Entity đối tượng (phản ánh sự vật / sự việc / sự kiện / đối tượng ở đời thực)

| # | Entity | Mô tả |
|---|--------|--------|
| 1 | Account | Tài khoản đăng nhập hệ thống, phân biệt Customer và Employee. |
| 2 | Customer | Khách hàng — chủ sở hữu ngựa, người đặt booking. |
| 3 | Employee | Nhân viên vận hành: Logistics Manager, Transport Specialist, Fleet/Route Coordinator, Driver, Escort. |
| 4 | Horse | Ngựa đua cần vận chuyển, gồm thông tin hộ chiếu, microchip, giống, thể trạng. |
| 5 | Booking | Yêu cầu vận chuyển do Customer đặt, gồm điểm đi/đến (kèm toạ độ Geoapify), ngày mong muốn, trạng thái duyệt. |
| 6 | Transport | Chuyến vận chuyển thực tế được tạo sau khi Booking được duyệt (status = CREATED). |
| 7 | TransportPlan | Kế hoạch vận chuyển tổng thể cho một Transport, do Logistics Manager chủ động lập (TP1) sau khi Booking được duyệt (APPROVED), chuyển sang APPROVED sau khi khách hàng nộp tiền cọc (DEPOSIT); hoàn toàn độc lập với nghiệp vụ Báo giá (Quotation). |
| 8 | RoutePlan | Kế hoạch tuyến đường — tập hợp các Route nối tiếp từ đầu đến cuối (PRIMARY / BACKUP / RETURN). |
| 9 | Location | Địa điểm master (thành phố, cửa khẩu, sân bay, cảng, chuồng, trạm nghỉ…). |
| 10 | Route | Tuyến đường có hướng nối hai Location, có thể tái sử dụng. |
| 11 | Vehicle | Phương tiện chuyên dụng đường bộ thuộc sở hữu công ty (xe tải chở ngựa Horse Truck) — master data tái sử dụng. (Chặng hàng không/đường thủy thuê ngoài bên thứ 3). |
| 12 | TransportProvider | Nhà cung cấp dịch vụ vận chuyển bên ngoài. |
| 13 | HandoverRecord | Biên bản bàn giao ngựa giữa các bên (Customer ↔ Employee, Employee ↔ Employee, Provider ↔ Employee/Customer) tại các chặng. Xác định actual_start_at và actual_end_at (fallback). |
| 14 | HorseHealthLog | Nhật ký kiểm tra sức khỏe ngựa trong chuyến vận chuyển (hỗ trợ nhiều ảnh). |
| 15 | IncidentReport | Báo cáo sự cố phát sinh (xe hỏng, ngựa bệnh…) trong quá trình vận chuyển. |
| 16 | VehicleIncidentDetail | Chi tiết sự cố liên quan đến phương tiện (hỏng, tai nạn, lốp…). |
| 17 | HorseHealthIncidentDetail | Chi tiết sự cố liên quan đến sức khỏe ngựa (chấn thương, sốt, stress…, hỗ trợ nhiều ảnh). |
| 18 | EmergencyCostRequest | Yêu cầu chi phí khẩn cấp phát sinh từ sự cố. |
| 19 | CostApprovalDecision | Quyết định duyệt/từ chối yêu cầu chi phí khẩn cấp. |
| 20 | Invoice | Hóa đơn phát hành cho Customer theo Booking. |
| 21 | InvoiceItem | Dòng chi tiết trên hóa đơn (phí vận chuyển, phí dịch vụ, chi phí khẩn cấp…). |
| 22 | Receipt | Phiếu thu — ghi nhận một lần thanh toán cho Invoice. |
| 23 | FinancialReport | Báo cáo tài chính tổng hợp theo Transport, hệ thống tự sinh. |
| 24 | Claim | Khiếu nại của Customer liên quan đến một lần bàn giao. |
| 25 | ClaimResolution | Kết quả xử lý khiếu nại (bồi thường, hoàn tiền, không bồi thường…). |
| 26 | ComplianceRequirement | Danh mục master các loại yêu cầu pháp lý / giấy tờ cần thiết. |
| 27 | DossierTemplate | Bộ hồ sơ pháp lý mẫu cho một kịch bản vận chuyển. |
| 28 | ComplianceDossier | Bộ hồ sơ pháp lý thực tế của một Transport, do Transport Specialist chuẩn bị. Phân loại type: [MAIN, EXTRA] (BE tự gán). Khi return không chuyển về DRAFT mà tạo dossier mới (EXTRA), khi return hệ thống tổng hợp bộ hồ sơ đồng thời cả hai: MAIN + EXTRA. |
| 29 | DossierRequirement | Yêu cầu pháp lý thực tế trong bộ hồ sơ của chuyến vận chuyển cụ thể. |
| 30 | ComplianceDocument | Giấy tờ thực tế được cung cấp để đáp ứng một DossierRequirement. |
| 31 | DocumentVersion | Một phiên bản nộp của ComplianceDocument (upload mới tạo version mới). |
| 32 | DocumentReview | Kết quả kiểm tra/duyệt một DocumentVersion (Approved / Rejected / Revision Required). |
| 33 | DocumentRequest | Yêu cầu Customer cung cấp, sửa, upload lại hoặc bổ sung giấy tờ. |
| 34 | AuthoritySubmission | Một lần gửi hồ sơ ComplianceDossier tới cơ quan có thẩm quyền. |
| 35 | QuarantineProof | Bằng chứng & kết quả kiểm dịch tại trạm BCP. |
| 36 | CustomsClearanceProof | Bằng chứng & kết quả thông quan hải quan. |
| 37 | Notification | Thông báo hệ thống phát sinh theo Transport (booking, sự cố, thanh toán…). |

---

## 2. Bảng trung gian / bảng hệ thống (phục vụ lưu trữ, liên kết, lịch sử — không phản ánh đối tượng đời thực)

| # | Entity | Mô tả |
|---|--------|--------|
| 1 | RefreshToken | Lưu token hash dùng để cấp lại Access Token cho Account; hỗ trợ rotation. |
| 2 | BookingHorse | Bảng trung gian N-N liên kết Booking với Horse. |
| 3 | BookingStatusHistory | Lịch sử thay đổi trạng thái Booking (submit, approve, reject, cancel). |
| 4 | RoutePlanRoute | Bảng trung gian gán Route vào RoutePlan với thứ tự, driver, thời gian dự kiến/thực tế. |
| 5 | RoutePlanRouteVehicle | Bảng trung gian N-N gán Vehicle vào một chặng RoutePlanRoute. |
| 6 | TransportPlanProvider | Bảng trung gian N-N gán TransportProvider vào TransportPlan. |
| 7 | EmployeeTransportPlan | Bảng trung gian N-N gán Employee vào TransportPlan với vai trò/trách nhiệm. |
| 8 | DossierTemplateItem | Bảng trung gian liên kết DossierTemplate với ComplianceRequirement. |
| 9 | DocumentAttachment | File vật lý đính kèm thuộc một DocumentVersion (ảnh mặt trước, mặt sau…). |
| 10 | AuthoritySubmissionEvidenceFile | File minh chứng phản hồi của cơ quan chức năng cho AuthoritySubmission. |
| 11 | ProofAttachment | File vật lý đính kèm thuộc QuarantineProof hoặc CustomsClearanceProof. |
| 12 | InvoiceStatusHistory | Lịch sử thay đổi trạng thái Invoice (create, issue, payment, overdue, cancel). |
| 13 | AccountNotification | Bảng trung gian gán Notification cho từng Account (trạng thái gửi/đọc). |
| 14 | AuditDossier | Nhật ký append-only ghi lại mọi thao tác trên ComplianceDossier. |
| 15 | CatalogAuditLog | Nhật ký append-only ghi lại thay đổi các bảng catalog (ComplianceRequirement…). |
