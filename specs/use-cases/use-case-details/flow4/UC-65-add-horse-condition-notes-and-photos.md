---
id: UC-65
links:
  depends_on:
    - ref: API-F4-GHI-NHAT-KY-SUC-KHOE-ANH
      why: "API HL3: bổ sung ảnh vào bản ghi"
    - ref: UC-64
      why: "Ảnh gắn vào bản ghi nhật ký sức khỏe"
    - ref: BR-013
      why: "Định dạng và dung lượng ảnh"
    - ref: BR-035
      why: "Ảnh gắn thẻ thời gian và GPS"
    - ref: BR-049
      why: "Hỗ trợ nhiều ảnh tình trạng ngựa"
---
# UC-65: Thêm ghi chú và hình ảnh tình trạng ngựa (Add Horse Condition Notes and Photos)

## Metadata

- **Story**: Là **Horse Escort**  tôi muốn chụp ảnh thực tế tình trạng ngựa và đính kèm ghi chú mô tả chi tiết vào nhật ký kiểm tra sức khỏe ngay trên điện thoại di động, để lưu lại bằng chứng khách quan có gắn tọa độ GPS và thời gian thực, phục vụ nghiệm thu bàn giao sau chuyến đi.
- **Context**: 
  - Ngựa đua quốc tế là tài sản có giá trị kinh tế rất cao (hàng trăm ngàn đến hàng triệu USD mỗi con). Trong quá trình vận chuyển đường bộ và qua phà/máy bay, nguy cơ ngựa bị căng thẳng (`STRESS`), va đập xây xát (`INJURY`), hoặc mất nước (`DEHYDRATION`) là rất lớn.
  - UC-65 cung cấp công cụ chụp ảnh hiện trường có gắn thẻ thời gian và tọa độ GPS (`Geotagged Photo`) theo quy định nghiệp vụ **BR-035**.
  - Các hình ảnh và ghi chú này được liên kết trực tiếp với bản ghi `HorseHealthLog` (hoặc `HorseHealthIncidentDetail` nếu phát sinh sự cố).
  - Tệp ảnh được tự động nén phía thiết bị di động để đảm bảo dung lượng $\le 10\text{MB}$, phù hợp với đường truyền mạng di động tại các cung đường cao tốc hoặc vùng biên giới.
  - Các bức ảnh này có tính chất bất biến (`Immutable Evidence`), đóng vai trò căn cứ pháp lý quan trọng khi lập Biên bản Bàn giao (UC-72).
- **Sprint**: 3
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391 (Mobile Web Responsive)
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Người dùng đã đăng nhập với vai trò `ESCORT`  trên thiết bị di động.
2. Người dùng đang ở màn hình ghi nhận sức khỏe (UC-64) hoặc màn hình chi tiết lịch sử sức khỏe của cá thể ngựa trong chuyến đi được phân công.
3. Trình duyệt trên thiết bị di động đã được cấp quyền truy cập Camera và Vị trí (Location).

### Trigger

- Người dùng nhấn vào nút **[Chụp ảnh kiểm tra]** hoặc **[Thêm ảnh & ghi chú tình trạng]** từ form ghi nhật ký sức khỏe hoặc từ chi tiết bản ghi sức khỏe ngựa.

---

## Flow

### Main Flow: Chụp ảnh hiện trường và ghi chú tình trạng thực tế của ngựa


1. Tại biểu mẫu kiểm tra sức khỏe của ngựa (UC-64), Escort nhấn vào nút **[Chụp ảnh kiểm tra]** (hoặc nút Camera lớn).
2. Hệ thống gọi API máy ảnh của trình duyệt di động:
   - Cho phép Escort chọn: Chụp ảnh mới trực tiếp từ camera hoặc Chọn tệp từ thư viện ảnh máy.
   - Ưu tiên chụp trực tiếp để đảm bảo tính xác thực thời gian thực.
3. Escort tiến hành chụp ảnh cá thể ngựa:
   - Ảnh chụp toàn cảnh dáng đứng / tư thế trong ô chuồng xe.
   - Ảnh chụp cận cảnh nếu ngựa có vết trầy xước, sưng khớp, hoặc mắt/mũi chảy dịch.
4. Trình duyệt thu nhận tệp ảnh:
   - Hệ thống tự động đọc tọa độ GPS hiện tại (`latitude`, `longitude`) và thời gian chụp (`timestamp`).
   - Tự động kiểm tra dung lượng tệp không vượt quá **10MB**.
5. Giao diện hiển thị bản xem trước của ảnh vừa chụp (Thumbnail Preview):
   - Cho phép Escort xóa hoặc chụp lại nếu ảnh bị rung mờ.
   - Ô nhập văn bản: **Mô tả chi tiết tình trạng** (ví dụ: *"Vết trầy nhẹ 2cm ở cổ chân sau bên trái do cọ vào thành vách chuồng, đã sát trùng bằng Povidine Iodine, không chảy máu thêm"*).
6. Escort có thể chụp thêm ảnh thứ 2, thứ 3 nếu cần phản ánh nhiều góc độ (tối đa 5 ảnh cho mỗi lần kiểm tra).
7. Escort nhấn **[Lưu ảnh & Ghi chú]**.
8. Hệ thống tải ảnh và metadata lên máy chủ lưu trữ đám mây an toàn, cập nhật liên kết tệp `photo_url` vào bản ghi `HorseHealthLog`.
9. Dữ liệu ảnh và ghi chú lập tức sẵn sàng hiển thị trên Tab 3 Track sức khỏe của màn hình theo dõi hành trình (UC-63, UC-67).

---

### Alternative Flows

#### ALT-01: Bổ sung thêm ảnh vào bản ghi kiểm tra sức khỏe đã lưu trước đó
1. Escort đã lưu bản ghi sức khỏe ở trạm dừng nhưng sau 15 phút phát hiện thêm vết xước khi dẫn ngựa đi dạo dãn cơ.
2. Escort mở màn hình xem lịch sử sức khỏe của con ngựa đó (UC-67 History List) -> Chọn bản ghi vừa tạo.
3. Nhấn nút **[Bổ sung ảnh / Ghi chú hiện trường]**.
4. Thực hiện chụp và tải ảnh bổ sung. Hệ thống lưu ảnh mới kèm timestamp bổ sung vào nhật ký của bản ghi đó.

---

### Exception Flows

#### EXC-01: Dung lượng ảnh vượt quá giới hạn hoặc lỗi định dạng
1. Escort tải lên tệp ảnh lạ hoặc dung lượng nén không đạt yêu cầu.
2. Hệ thống cảnh báo: *"Chỉ chấp nhận định dạng ảnh JPG, JPEG, PNG với dung lượng tối đa 10MB. Vui lòng thử lại."*


---

## Acceptance Criteria

### AC-001: Kích hoạt camera trực tiếp từ giao diện di động
- **Given**: Escort đang trên màn hình kiểm tra sức khỏe ngựa.
- **When**: Nhấn nút [Chụp ảnh kiểm tra].
- **Then**: Hệ thống mở trực tiếp máy ảnh thiết bị di động

### AC-002: Tự động gắn Geotag GPS và thời gian vào ảnh
- **Given**: Escort chụp ảnh thành công một con ngựa.
- **When**: Hệ thống chuẩn bị tải ảnh lên.
- **Then**: Metadata của ảnh được đính kèm chính xác tọa độ GPS (vĩ độ, kinh độ) và mốc thời gian UTC/Local tại thời điểm chụp theo đúng BR-035.


### AC-003: Ghi chú tình trạng rõ ràng và phân loại ảnh
- **Given**: Escort nhập ghi chú vết thương.
- **When**: Bản ghi được lưu.
- **Then**: Dữ liệu hiển thị trực quan trong lịch sử kiểm tra sức khỏe của ngựa (UC-67), cho phép phóng to xem ảnh kích thước lớn khi click vào.

---

## References

### TDDs
- TDD-004: Kiến trúc Giám sát Hành trình & Nhật ký Vận chuyển Thực tế
- TDD-005: Ứng dụng di động tối ưu thao tác cho Driver & Escort

### Rules
- **BR-013**: Quy chuẩn định dạng và dung lượng tệp ảnh tải lên ($\le 10\text{MB}$, JPG/PNG).
- **BR-035**: Bắt buộc chụp ảnh hiện trường có gắn thẻ thời gian và tọa độ GPS định kỳ sau mỗi 4 - 6 giờ.

### Dependencies
- **UC-64**: Ghi nhật ký sức khỏe ngựa (nghiệp vụ cha chứa ảnh).
- **UC-67**: Xem trạng thái ngựa (nơi hiển thị ảnh và ghi chú cho Quản lý và Khách hàng).
- **UC-72**: Bàn giao ngựa (đối chiếu ảnh tình trạng lúc xuất phát và điểm đến).

---

## Non-Functional

- **Image Quality**: Đảm bảo thuật toán nén giữ nguyên tỷ lệ khung hình và độ tương phản của vết thương.
- **Security**: Ảnh tải lên được lưu trên Cloud Storage với đường dẫn mã hóa có chữ ký an toàn (Signed URL).
- **Audit Trail**: Không cho phép chỉnh sửa hoặc xóa ảnh đã lưu sau khi bản ghi sức khỏe đã qua 30 phút, đảm bảo tính minh bạch.
