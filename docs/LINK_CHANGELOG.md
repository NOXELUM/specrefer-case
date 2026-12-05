# Link changelog

## 2026-12-05 — Mode A (một phần) — link giữa các business rule

Phạm vi: 73 BR và `MAN-01`, đã đọc từng file. Chưa đánh link UC, API, ENT, OV.

### depends_on (23; `required_by` sinh tương ứng)

- + BR-001 depends_on BR-005 (why: Danh sách quốc gia hợp lệ khi đăng ký)
- + BR-012 depends_on BR-083 (why: Đổi email phải theo quy trình OTP và pendingEmail)
- + BR-018 depends_on BR-005 (why: Phạm vi quốc gia hợp lệ của điểm đi, điểm đến)
- + BR-020 depends_on BR-078 (why: Hủy sau APPROVED phải hủy lan truyền)
- + BR-022 depends_on BR-025 (why: Phê duyệt phải ghi BookingStatusHistory loại APPROVE)
- + BR-023 depends_on BR-025 (why: Từ chối phải ghi BookingStatusHistory loại REJECT)
- + BR-031 depends_on BR-020 (why: Sửa đơn PENDING cần khóa lạc quan, cảnh báo LM)
- + BR-031 depends_on BR-021 (why: Hủy đơn PENDING phải ghi lịch sử, lý do)
- + BR-031 depends_on BR-078 (why: Hủy đơn APPROVED phải hủy lan truyền)
- + BR-039 depends_on BR-032 (why: Nộp phiên bản phải chặn chứng từ không đạt hạn)
- + BR-039 depends_on BR-040 (why: Điều kiện tăng phiên bản hay ghi đè tại chỗ)
- + BR-040 depends_on BR-032 (why: Sửa, thay tệp phải kiểm tra ngày hết hạn)
- + BR-041 depends_on BR-074 (why: RP7 chỉ duyệt lộ trình đã nộp duyệt)
- + BR-044 depends_on BR-075 (why: Tạo TransportPlan phải kiểm tra ngày khởi hành)
- + BR-045 depends_on BR-081 (why: Địa điểm tọa độ null không tự nhận đến đích)
- + BR-058 depends_on BR-056 (why: Cách sinh dòng khấu trừ cọc trong hóa đơn FINAL)
- + BR-060 depends_on BR-078 (why: Điều kiện hóa đơn bị hủy theo cascade)
- + BR-062 depends_on BR-059 (why: Chuyển PAID phải ghi InvoiceStatusHistory)
- + BR-062 depends_on BR-061 (why: Webhook phải khớp đúng 100% số tiền)
- + BR-064 depends_on BR-067 (why: Điều kiện Driver, Escort tự đóng sự cố)
- + BR-066 depends_on BR-048 (why: Duyệt RETURN phải sinh dossier EXTRA)
- + BR-067 depends_on BR-065 (why: Đóng sự cố HIGH trở lên phải báo khách)
- + BR-079 depends_on BR-040 (why: Điều kiện sửa tại chỗ hay tạo phiên bản mới)

### related (42 cặp, khai ở cả hai file)

- + BR-001 related BR-008 (why: Điều kiện tài khoản được đăng nhập)
- + BR-001 related BR-010 (why: Giới hạn gửi lại OTP đăng ký)
- + BR-001 related BR-016 (why: Định dạng và thuật toán sinh mã khách hàng)
- + BR-002 related BR-016 (why: Định dạng và thuật toán sinh mã nhân viên)
- + BR-006 related BR-007 (why: Cùng xử lý đăng nhập sai)
- + BR-009 related BR-010 (why: Cooldown gửi lại OTP khôi phục mật khẩu)
- + BR-010 related BR-083 (why: Cooldown OTP khi đổi email)
- + BR-014 related BR-015 (why: Cùng xử lý phiên sau đăng xuất)
- + BR-016 related BR-031 (why: Trạng thái Booking khi sửa, hủy)
- + BR-017 related BR-030 (why: Cùng quy định lead time tạo yêu cầu)
- + BR-018 related BR-081 (why: Tọa độ decimal(10,4) và địa điểm tọa độ null)
- + BR-020 related BR-021 (why: Sửa và hủy đơn theo trạng thái)
- + BR-020 related BR-038 (why: Xử lý sửa đơn đồng thời)
- + BR-021 related BR-025 (why: Bản ghi lịch sử khi hủy đơn)
- + BR-022 related BR-044 (why: Tạo Transport và TransportPlan sau phê duyệt)
- + BR-022 related BR-052 (why: Phân công nhân sự sau phê duyệt, đặt cọc)
- + BR-022 related BR-BOOKING-02 (why: Giới hạn 1 đến 9 ngựa mỗi booking)
- + BR-033 related BR-034 (why: Giới hạn giờ lái và nghỉ ngựa)
- + BR-033 related BR-035 (why: Ghi nhật ký sức khỏe tại điểm dừng nghỉ)
- + BR-034 related BR-036 (why: Đổi lộ trình thêm trạm nghỉ 24 giờ)
- + BR-041 related BR-048 (why: RP7 và vòng đời ComplianceDossier)
- + BR-041 related BR-052 (why: RoutePlan CONFIRMED mở phân công đợt 2)
- + BR-042 related BR-078 (why: Hủy Booking lan truyền tới thực thể con)
- + BR-043 related BR-047 (why: Chặng thuê ngoài dùng TransportProvider)
- + BR-044 related BR-052 (why: TransportPlan APPROVED mở phân công đợt 1)
- + BR-045 related BR-046 (why: Chu kỳ GPS dùng để nhận đến đích)
- + BR-050 related BR-051 (why: Ghi sinh hiệu và cảnh báo ngựa nguy cấp)
- + BR-053 related BR-059 (why: Quyền xem, sửa hóa đơn theo trạng thái)
- + BR-054 related BR-055 (why: Điều kiện tạo hóa đơn FINAL)
- + BR-054 related BR-063 (why: Hiệu ứng sau thanh toán theo loại hóa đơn)
- + BR-054 related BR-073 (why: Tạo QUOTATION lấy giá từ bảng giá)
- + BR-056 related BR-063 (why: Cọc đã trả được cấn trừ vào FINAL)
- + BR-058 related BR-073 (why: Thuế VAT trên hóa đơn và bảng giá)
- + BR-059 related BR-060 (why: Trạng thái hóa đơn khi Booking bị hủy)
- + BR-059 related BR-077 (why: Hạn thanh toán và trạng thái hóa đơn)
- + BR-060 related BR-077 (why: Khóa hủy hóa đơn khi chuyến bị hủy)
- + BR-062 related BR-063 (why: Hiệu ứng sau khi webhook chuyển PAID)
- + BR-064 related BR-065 (why: Thông báo khi sự cố đổi trạng thái)
- + BR-064 related BR-076 (why: Hủy sự cố báo nhầm và khóa xe)
- + BR-065 related MAN-01 (why: Hướng dẫn phân loại mức độ sự cố)
- + BR-066 related BR-074 (why: RETURN không cần bước nộp duyệt pháp lý)
- + BR-076 related BR-082 (why: Đổi xe khi xe còn ở chuyến khác)

### Cần người duyệt xem trước

- BR-001 → BR-005 (depends_on): BR-001 đã ghi "EU + GB"; danh sách mã nước mới nằm ở BR-005.
- BR-018 → BR-005 (depends_on): BR-018 ghi "khu vực Châu Âu", BR-005 là 27 EU + GB.
- BR-022 → BR-025, BR-023 → BR-025 (depends_on): suy từ hành vi, BR-022/023 không nhắc BR-025.
- BR-044 → BR-075 (depends_on): suy từ hành vi (tạo TransportPlan và kiểm ngày khởi hành).
- BR-067 → BR-065 (depends_on): suy từ hành vi; BR-067 chỉ nêu báo LM và RC.
- BR-039 → BR-032 (depends_on): BR-039 nhắc BR-032 ở bước thẩm định, không phải ở bước nộp.

### Chỗ mâu thuẫn, chưa khớp hoặc trùng thấy khi đọc (không sửa)

- BR-064 ghi chỉ LM được hủy sự cố; BR-076 ghi tổ lái báo nhầm thì "nhân sự có quyền" được hủy.
- BR-058 ghi VAT cố định 20%; BR-073 ghi lưu tỷ lệ VAT theo bảng giá vào `Invoice.tax_rate`.
- BR-067 ghi tự đóng sự cố gửi thông báo tới LM và RC; BR-065 ghi đóng sự cố HIGH trở lên phải báo cả Khách hàng.
- BR-017 và BR-030 cùng quy định lead time (trùng nội dung).

### Không làm

- Không link BR-003, BR-004, BR-011, BR-013, BR-019, BR-024, BR-049, BR-080 (không thấy quan hệ đủ rõ với BR khác).
- Không sửa thân bài của bất kỳ spec nào.

### Human revisions

(điền sau khi duyệt: giữ / sửa / bỏ, theo từng link)
