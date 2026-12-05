---
id: UC-35
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-019
      why: "Đối chiếu mã microchip từng con ngựa"
    - ref: ENT-QuarantineProof
      why: "Minh chứng và kết quả kiểm dịch BCP"
    - ref: ENT-Horse
      why: "Mã microchip để đối chiếu kiểm dịch"
    - ref: ENT-Transport
      why: "Trạng thái và phân công chuyến vận chuyển"
    - ref: API-F2-KIEM-DICH-BCP
      why: "Q2/Q3 thẩm định kết quả kiểm dịch"
    - ref: UC-34
      why: "Thẩm định minh chứng đã nộp ở trạm BCP"
---
# UC-35: Phê duyệt và chốt bản ghi kiểm dịch tại trạm (Verify & Finalize Quarantine Inspection Result)

## Metadata

- **Story**: Là Nhân viên Chuyên trách Vận tải (Transport Specialist), tôi muốn thẩm định tệp ảnh bằng chứng kiểm dịch do nhân viên đi cùng xe gửi từ trạm BCP, đối chiếu mã vi mạch (microchip) của từng con ngựa và chốt kết quả kiểm dịch chính thức để ghi nhận điều kiện kiểm dịch cửa khẩu của chuyến đi.
- **Context**: Sau khi nhân viên đi cùng xe nộp hình ảnh tờ khai kiểm dịch BCP (UC-34), bản ghi minh chứng ở trạng thái Chờ thẩm định. Nhân viên Chuyên trách Vận tải kiểm tra hình ảnh mộc đỏ, chữ ký của Bác sĩ thú y cửa khẩu, đối chiếu mã vi mạch của từng con ngựa trên chuyến đi, nhập tên Bác sĩ thú y và số biên nhận BCP trước khi chốt kết quả kiểm dịch chính thức (Đạt, Đạt kèm điều kiện, không Đạt). Kết quả kiểm dịch BCP lưu trữ độc lập, không làm thay đổi trạng thái tổng thể của Hồ sơ Pháp lý chuẩn bị trước chuyến đi. Việc báo cáo sự cố y tế hoặc chi tiết bệnh lý của từng con ngựa được xử lý ở Quy trình xử lý sự cố (UC-68, UC-69, UC-70).
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend/Web: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Đã có bản ghi bằng chứng kiểm dịch ở trạng thái `PENDING_VERIFICATION` hoặc `HOLDBACK` do Escort/Driver nộp từ UC-34.
- Transport Specialist đang trong phiên làm việc trên ứng dụng Web.

### Trigger

- Transport Specialist chọn "Thẩm định & Chốt kết quả kiểm dịch BCP".

## Flow

### Main Flow: Thẩm định & Chốt kết quả Kiểm dịch Đạt

1. Transport Specialist mở màn hình Thẩm định Kiểm dịch BCP của chuyến vận chuyển.
2. Hệ thống hiển thị dữ liệu kiểm dịch chờ thẩm định:
   - Tệp ảnh Tờ khai kiểm dịch BCP do Escort gửi lên.
   - Ghi chú từ hiện trường và tên trạm BCP.
   - Danh sách mã vi mạch (microchip) của tất cả các con ngựa thuộc chuyến đi.
3. Transport Specialist rà soát chứng từ:
   - Kiểm tra tính hợp lệ của mộc đỏ và chữ ký Bác sĩ thú y chính thức tại BCP.
   - Tích đối chiếu 100% danh sách mã vi mạch trên giấy kiểm dịch khớp với thông tin ngựa trên chuyến đi.
   - Kiểm tra các thông số ngày giờ và tên trạm BCP.
4. Transport Specialist điền thông tin xác nhận chính thức: Tên trạm BCP, Tên Bác sĩ thú y cửa khẩu, Số biên nhận BCP.
5. Transport Specialist chọn kết quả "Đạt" và bấm "Chốt kết quả kiểm dịch".
6. Hệ thống tạo bản ghi QuarantineProof bất biến, đánh dấu đã hoàn tất thẩm định và ghi nhật ký hệ thống.
7. Hệ thống cập nhật kết quả kiểm dịch BCP thành "Đạt" và giữ nguyên trạng thái ComplianceDossier tổng thể của chuyến đi.
8. Hệ thống tự động gửi thông báo cho Driver, Escort, Logistics Manager và Bộ phận Điều xe.
9. Hệ thống hiển thị thông báo thành công: "Kết quả kiểm dịch BCP đã được thẩm định và chốt chính thức."

### Alternative Flow

#### ALT-01: Kiểm dịch Đạt kèm điều kiện di chuyển

1. Bác sĩ thú y BCP đồng ý thông quan nhưng kèm điều kiện ràng buộc (ví dụ: Yêu cầu nghỉ ngơi 4 tiếng hoặc tái kiểm tra tại điểm đến).
2. Transport Specialist chọn kết quả "Đạt kèm điều kiện", nhập chi tiết nội dung điều kiện và bấm "Chốt kết quả kiểm dịch".
3. Hệ thống lưu bản ghi kết quả kiểm dịch QuarantineProof, giữ nguyên trạng thái ComplianceDossier và gửi thông báo cảnh báo cho Driver, Escort và Bộ phận Điều xe.

#### ALT-02: Từ chối tệp ảnh bằng chứng do mờ/lỗi

1. Transport Specialist phát hiện ảnh chụp bằng chứng bị mờ, rách trang hoặc không thấy rõ con mộc BCP.
2. Transport Specialist chọn "Từ chối tệp ảnh" và nhập lý do (ví dụ: "Ảnh bị mờ con mộc của Bác sĩ thú y").
3. Hệ thống cập nhật trạng thái tệp ảnh thành "Từ chối" (chưa chốt kết quả kiểm dịch chính thức) và gửi thông báo yêu cầu Escort chụp nộp lại ảnh mới (kích hoạt lại UC-34). Thao tác này không kích hoạt quy trình xử lý sự cố.

### Exception Flow

#### EXC-01: Kết quả kiểm dịch BCP không Đạt

1. Giấy tờ BCP thể hiện kết quả kiểm dịch không Đạt (do phát hiện nghi ngờ dịch bệnh hoặc vi phạm quy định thú y). *(Lưu ý: nếu ảnh chụp tờ khai từ chối chưa rõ hoặc thiếu, TS chọn từ chối tệp ảnh `REJECT_PROOF` theo ALT-02 để tổ lái chụp bổ sung qua UC-34 trước khi chốt kết quả chính thức).*
2. Transport Specialist chọn kết quả "Không Đạt" (`FAILED`), nhập lý do từ chối chính thức (`rejectionReason` / `verificationNote`), đối chiếu đủ 100% mã vi mạch ngựa và chọn Chốt kết quả (`FINALIZE`).
3. Hệ thống cập nhật kết quả kiểm dịch BCP thành `FAILED`, chốt bản ghi `QuarantineProof` bất biến (`isFinalized = true`) và giữ nguyên trạng thái `ComplianceDossier` của chuyến đi.
4. Hệ thống phát cảnh báo mức độ khẩn cấp (`URGENT` Notification - Email + Web Notification) tới **Logistics Manager** (R18) để kích hoạt Quy trình xử lý sự cố (Flow 4) và xử lý phương án cho xe/ngựa (thông báo tới Customer tuân thủ quy tắc bảo mật/làm sạch của Flow 4 BR-065, không gửi cảnh báo kỹ thuật trực tiếp từ Flow 2).

## Acceptance Criteria

#### AC-001: Chốt bản ghi kiểm dịch Đạt thành công

- **Given**: Chuyến đi có ảnh tờ khai BCP hợp lệ.
- **When**: Nhân viên đối chiếu khớp 100% mã vi mạch các con ngựa, chọn Đạt và bấm Chốt kết quả.
- **Then**: Hệ thống lưu bản ghi kiểm dịch bất biến ở trạng thái Đạt, không làm thay đổi trạng thái Hồ sơ Pháp lý tổng thể và gửi thông báo cho tài xế.

#### AC-002: Yêu cầu đối chiếu 100% mã vi mạch ngựa

- **Given**: Chuyến đi vận chuyển 3 con ngựa.
- **When**: Nhân viên thực hiện thẩm định kiểm dịch BCP.
- **Then**: Hệ thống bắt buộc nhân viên tích xác nhận cả 3 mã vi mạch khớp với chứng từ BCP trước khi cho phép chốt kết quả.

#### AC-003: Phân biệt từ chối tệp ảnh mờ và kết quả kiểm dịch không Đạt

- **Given**: Tệp ảnh nộp bị mờ không rõ chữ.
- **When**: Nhân viên chọn Từ chối tệp ảnh.
- **Then**: Hệ thống giữ bản ghi chưa chốt chính thức, gửi yêu cầu chụp lại cho nhân viên đi cùng xe và không kích hoạt quy trình xử lý sự cố.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch

### Rules

- BR-019: Quy định định danh và mã microchip ngựa
- BR-034: Quy định thông quan tại trạm biên giới
- BR-035: Quy trình xử lý kiểm dịch cửa khẩu

## Non-Functional

- Performance: Lưu bản ghi kiểm dịch bất biến dưới 1.5 giây.
- Integrity: Bản ghi sau khi chốt sẽ bị khóa (chỉ xem), bảo đảm tính minh bạch khi thanh tra.

## Out of Scope

- Báo cáo chi tiết sự cố y tế hoặc triệu chứng bệnh lý cụ thể của từng con ngựa (thuộc Quy trình xử lý sự cố ở UC-68, UC-69, UC-70).

