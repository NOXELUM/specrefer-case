---
id: MAN-01
links:
  required_by:
    - ref: UC-68
      why: "Hướng dẫn phân loại mức độ sự cố"
    - ref: UC-69
      why: "Hướng dẫn phân loại mức độ sự cố"
  related:
    - ref: BR-065
      why: "Hướng dẫn phân loại mức độ sự cố"
---
# MAN-01: INCIDENT REPORTING MANUAL

Racehorse Cross-Border Transport & Quarantine Logistics Management System · EU + UK

## 1. Nguyên tắc báo cáo và phân loại mức độ sự cố

Manual này dành cho tài xế và nhân viên đi kèm ngựa trực tiếp phát hiện sự cố trong quá trình vận chuyển ngựa đua xuyên quốc gia tại EU và UK. Người báo cáo không cần tự chẩn đoán bệnh, xác định nguyên nhân kỹ thuật hoặc dự đoán chính xác hậu quả cuối cùng. Trách nhiệm của họ là nhận biết dấu hiệu bất thường, bảo đảm an toàn trước mắt, báo cáo kịp thời và cung cấp thông tin thực tế để người có chuyên môn đánh giá.

Incident phải được tạo ngay tại thời điểm phát hiện vấn đề, không chờ đến khi xác định được nguyên nhân hoặc hậu quả cuối cùng. Ví dụ, nếu phát hiện ngựa sốt nhẹ, nhân viên cần tạo incident dựa trên tình trạng lúc phát hiện. Nếu sau đó xét nghiệm xác nhận ngựa mắc bệnh truyền nhiễm như Equine Viral Arteritis (EVA) hoặc Equine Infectious Anaemia (EIA), incident phải được cập nhật và leo thang theo mức độ nghiêm trọng mới. Không được trì hoãn báo cáo ban đầu để chờ kết quả xét nghiệm.

Mức độ incident được xác định theo những gì đã quan sát được, nguy cơ có căn cứ tại thời điểm báo cáo và ảnh hưởng đến khả năng tiếp tục vận chuyển an toàn, hợp pháp. Không mặc định mọi dấu hiệu nhẹ đều là LOW, cũng không mặc định một loại bệnh hoặc lỗi kỹ thuật luôn tương ứng với một mức cố định. Người báo cáo cần chọn mức phù hợp nhất với thông tin hiện có; khi chưa chắc chắn, phải mô tả rõ điều đã biết và điều chưa xác minh.

### LOW — Bất thường nhỏ, chưa có nguy cơ đáng kể

Phát hiện ban đầu cho thấy vấn đề có phạm vi hạn chế, không có dấu hiệu nguy hiểm trước mắt đối với ngựa hoặc con người, và chưa ảnh hưởng đáng kể đến tính an toàn của phương tiện hay hành trình.

Ví dụ: phát hiện một chi tiết phụ của xe bị lỏng nhưng không ảnh hưởng vận hành an toàn; ngựa có biểu hiện bồn chồn nhẹ, nhanh chóng ổn định và không có dấu hiệu bất thường khác.

### MEDIUM — Cần kiểm tra, theo dõi hoặc điều chỉnh

Vấn đề cần được kiểm tra, chăm sóc, bảo trì hoặc báo cho người phụ trách để quyết định bước tiếp theo. Chưa có dấu hiệu xác lập nguy cơ nghiêm trọng tức thời, nhưng không nên tự ý bỏ qua hoặc tiếp tục hành trình mà chưa đánh giá khi cần thiết.

Ví dụ: ngựa có nhiệt độ cao hơn bình thường nhưng chưa có dấu hiệu cấp cứu; phương tiện cần dừng tại nơi an toàn để kiểm tra một lỗi kỹ thuật.

### HIGH — Nguy cơ nghiêm trọng, cần hành động khẩn cấp

Có dấu hiệu rõ ràng về nguy cơ nghiêm trọng đối với sức khỏe hoặc phúc lợi ngựa, an toàn con người, phương tiện hoặc tính hợp pháp của hành trình. Cần dừng hoạt động không an toàn, liên hệ người phụ trách và yêu cầu hỗ trợ chuyên môn ngay. Không cần chờ hậu quả thực tế xảy ra mới chọn HIGH.

Ví dụ: ngựa khó thở; xe mất thông gió trong điều kiện có thể gây nguy hiểm; có căn cứ nghi ngờ bệnh truyền nhiễm thuộc diện cần hành động khẩn cấp theo hướng dẫn thú y hoặc cơ quan có thẩm quyền.

### CRITICAL — Hậu quả thảm khốc hoặc mất mục tiêu vận chuyển

Đã xác nhận hậu quả nghiêm trọng không thể đảo ngược, chẳng hạn ngựa hoặc người tử vong, tổn thương không thể phục hồi, hoặc kế hoạch vận chuyển ban đầu bị hủy hoàn toàn và buộc phải quay về. Theo quy tắc nghiệp vụ của hệ thống, việc chuyển RoutePlan từ PRIMARY/BACKUP sang RETURN cũng được ghi nhận là CRITICAL.

Ví dụ: ngựa tử vong; sự cố buộc hủy hành trình ban đầu và không còn phương án khả thi để hoàn thành mục tiêu vận chuyển đó.

Lưu ý quan trọng: HIGH và CRITICAL phát cảnh báo toàn hệ thống. HIGH có thể được chọn trước khi hậu quả xảy ra nếu nguy cơ nghiêm trọng đã có căn cứ. CRITICAL không có nghĩa là người báo cáo phải chờ đến khi sự cố kết thúc; chỉ sử dụng khi tiêu chí CRITICAL đã được xác lập, bao gồm quy tắc chuyển RoutePlan sang RETURN. Tên incident type không tự quyết định mức độ.

## 2. Hướng dẫn xử lý và phân loại theo incident category

### 2.1. VEHICLE — Sự cố phương tiện

Khi phát hiện bất thường, tài xế cần đánh giá khả năng dừng xe an toàn, tình trạng phương tiện và điều kiện bảo vệ ngựa. Không cố tiếp tục di chuyển nếu xe không bảo đảm an toàn. Nhân viên đi kèm cần quan sát ngựa, kiểm tra các dấu hiệu bất thường mà không tự đặt mình vào nguy hiểm và báo ngay cho người phụ trách.

Nguyên tắc chọn mức: đánh giá mức độ nguy hiểm của phương tiện tại thời điểm phát hiện, không chỉ dựa vào chi phí sửa chữa hoặc mức độ hỏng hóc nhìn thấy được.

| Incident type                 | LOW                                                                                                        | MEDIUM                                                                                                                   | HIGH                                                                                                                     | CRITICAL                                                                                                   |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------- |
| `BREAKDOWN`                   | Phát hiện lỗi nhỏ nhưng xe vẫn hoạt động an toàn; chưa cần dừng khẩn cấp.                                  | Cần dừng ở vị trí an toàn để kiểm tra hoặc sửa chữa; chưa có nguy cơ nghiêm trọng đối với ngựa.                          | Xe mất khả năng vận hành an toàn, mắc kẹt tại vị trí nguy hiểm hoặc có nguy cơ gây hại cho ngựa; cần cứu hộ khẩn cấp.    | Đã xảy ra hậu quả thảm khốc hoặc kế hoạch vận chuyển ban đầu bị hủy không thể khôi phục.                   |
| `ACCIDENT`                    | Va chạm nhẹ, không có dấu hiệu hư hỏng ảnh hưởng đến an toàn, không có dấu hiệu người hoặc ngựa bị thương. | Phương tiện bị hư hỏng cần kiểm tra; chưa có dấu hiệu nguy hiểm tức thời và có thể xử lý an toàn.                        | Tai nạn có người hoặc ngựa bị thương nghiêm trọng, phương tiện mất an toàn hoặc có nguy cơ thứ cấp cần ứng phó khẩn cấp. | Có người hoặc ngựa tử vong, tổn thương không thể đảo ngược hoặc mất hoàn toàn mục tiêu vận chuyển ban đầu. |
| `TIRE_DAMAGE`                 | Phát hiện hư hỏng nhỏ khi xe đang dừng; chưa ảnh hưởng đến an toàn.                                        | Cần thay hoặc sửa lốp trước khi tiếp tục hành trình.                                                                     | Lốp hỏng khi xe đang chạy, xe mất ổn định hoặc đang ở vị trí gây nguy hiểm cho người và ngựa.                            | Sự cố gây hậu quả thảm khốc hoặc dẫn đến hủy hoàn toàn hành trình ban đầu theo tiêu chí CRITICAL.          |
| `ENGINE_FAILURE`              | Phát hiện dấu hiệu lỗi nhỏ, động cơ vẫn hoạt động bình thường và an toàn.                                  | Động cơ cần kiểm tra hoặc sửa chữa; xe có thể được xử lý tại nơi an toàn.                                                | Động cơ ngừng hoạt động ở vị trí nguy hiểm hoặc sự cố làm mất hệ thống thiết yếu để bảo vệ ngựa.                         | Sự cố dẫn đến hậu quả thảm khốc hoặc làm mất hoàn toàn mục tiêu vận chuyển ban đầu.                        |
| `TEMPERATURE_CONTROL_FAILURE` | Phát hiện sai lệch nhỏ, điều kiện trong khoang vẫn phù hợp và hệ thống được khôi phục ngay.                | Hệ thống điều hòa hoặc thông gió không ổn định; cần kiểm tra, khắc phục và bảo đảm điều kiện phù hợp trước khi tiếp tục. | Nhiệt độ hoặc thông gió đang tạo nguy cơ nghiêm trọng cho ngựa; phải thực hiện biện pháp bảo vệ khẩn cấp.                | Ngựa tử vong, chịu tổn thương không thể đảo ngược hoặc hành trình ban đầu bị hủy không thể khôi phục.      |
| `EQUIPMENT_FAILURE`           | Thiết bị phụ trợ bị lỗi nhưng không ảnh hưởng đến an toàn hoặc phúc lợi.                                   | Thiết bị cần sửa chữa hoặc thay thế trước khi tiếp tục; có thể duy trì điều kiện an toàn trong lúc xử lý.                | Thiết bị quan trọng cho cố định ngựa, thông gió hoặc bảo đảm an toàn bị hỏng và tạo ra nguy cơ nghiêm trọng.             | Hậu quả thảm khốc hoặc tổn thất không thể đảo ngược đã được xác lập.                                       |
| `OTHER`                       | Bất thường nhỏ, có thể kiểm soát, chưa ảnh hưởng đáng kể đến an toàn.                                      | Cần kiểm tra hoặc sửa chữa nhưng chưa có nguy cơ nghiêm trọng tức thời.                                                  | Có nguy cơ cấp thiết đối với người, ngựa hoặc khả năng vận hành an toàn.                                                 | Đã có hậu quả thảm khốc hoặc mất mục tiêu vận chuyển theo tiêu chí CRITICAL.                               |

Người báo cáo cần làm gì?

- Dừng xe tại nơi an toàn khi cần thiết; 
- Ghi nhận dấu hiệu lỗi, vị trí xe, thời điểm phát hiện, cảnh báo trên bảng điều khiển và tình trạng khoang ngựa.
- Liên hệ điều phối hoặc người phụ trách phương tiện; không tự sửa chữa các hạng mục nguy hiểm nếu không có chuyên môn.
- Nếu ngựa có dấu hiệu bất thường, tạo hoặc liên kết incident `HORSE_HEALTH`.
.

### 2.2. HORSE_HEALTH — Sự cố sức khỏe ngựa

Người đi kèm ngựa cần quan sát hành vi, dáng đứng, khả năng vận động, hô hấp, tình trạng ăn uống và các dấu hiệu bất thường có thể nhận biết. Chỉ đo nhiệt độ hoặc thực hiện kiểm tra khi được đào tạo, có thiết bị phù hợp và có thể làm an toàn. Không tự chẩn đoán bệnh hoặc tự cho thuốc.

Nguyên tắc chọn mức: dựa vào dấu hiệu quan sát được và mức độ cần can thiệp. Không chờ chẩn đoán xác nhận nếu ngựa đang có dấu hiệu cấp cứu.

| Incident type       | LOW                                                                                                                                      | MEDIUM                                                                                                      | HIGH                                                                                                                                                                       | CRITICAL                                                                                                                                      |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `INJURY`            | Trầy xước nhẹ, ngựa vẫn vận động bình thường và không có dấu hiệu đau đáng kể.                                                           | Có vết thương cần đánh giá hoặc chăm sóc, nhưng chưa có dấu hiệu nguy hiểm tức thời.                        | Chảy máu đáng kể, không chịu lực, nghi ngờ gãy xương hoặc chấn thương nặng; cần hỗ trợ thú y khẩn cấp.                                                                     | Ngựa tử vong hoặc tổn thương không thể đảo ngược đã được xác nhận.                                                                            |
| `DEHYDRATION`       | Có dấu hiệu nhẹ cần theo dõi, ngựa vẫn tỉnh táo và không có dấu hiệu suy yếu đáng lo ngại.                                               | Nghi ngờ mất nước cần đánh giá và xử lý theo hướng dẫn chuyên môn.                                          | Ngựa suy yếu rõ rệt, mất thăng bằng hoặc có dấu hiệu tuần hoàn bất thường; cần hỗ trợ thú y khẩn cấp.                                                                      | Mất nước dẫn đến tử vong hoặc tổn thương không thể đảo ngược.                                                                                 |
| `RESPIRATORY_ISSUE` | Ho nhẹ thoáng qua, không khó thở và không có dấu hiệu bất thường nghiêm trọng khác.                                                      | Ho kéo dài hoặc có dấu hiệu hô hấp bất thường cần được đánh giá thú y.                                      | Khó thở, thở gắng sức, suy hô hấp hoặc dấu hiệu cấp tính đe dọa tính mạng.                                                                                                 | Tử vong hoặc tổn thương không thể đảo ngược do vấn đề hô hấp.                                                                                 |
| `FEVER`             | Nhiệt độ tăng nhẹ được ghi nhận nhưng ngựa vẫn ổn định, không có dấu hiệu cảnh báo khác; cần báo cáo và theo dõi theo hướng dẫn.         | Sốt được xác nhận hoặc nghi ngờ rõ ràng, cần đánh giá thú y và xem xét tính phù hợp để tiếp tục vận chuyển. | Sốt kèm suy yếu nghiêm trọng, khó thở hoặc có căn cứ nghi ngờ bệnh truyền nhiễm cần hành động khẩn cấp; thực hiện biện pháp phòng lây truyền theo hướng dẫn có thẩm quyền. | Hậu quả thảm khốc hoặc không thể đảo ngược đã được xác nhận; hoặc việc chuyển RoutePlan sang RETURN kích hoạt CRITICAL theo quy tắc hệ thống. |
| `STRESS`            | Bồn chồn nhẹ, phản ứng ngắn hạn và nhanh chóng ổn định.                                                                                  | Căng thẳng kéo dài, cần điều chỉnh môi trường hoặc lịch trình và theo dõi sát.                              | Hoảng loạn, tự gây thương tích hoặc có hành vi nguy hiểm gây nguy cơ nghiêm trọng cho ngựa và người.                                                                       | Stress gây tử vong hoặc tổn thương không thể đảo ngược.                                                                                       |
| `COLIC`             | Chỉ chọn LOW khi dấu hiệu rất nhẹ, ngựa ổn định và có hướng dẫn theo dõi phù hợp; không tự kết luận là colic nhẹ nếu chưa được đánh giá. | Có dấu hiệu nghi ngờ đau bụng cần liên hệ người phụ trách và bác sĩ thú y để được hướng dẫn.                | Đau bụng dữ dội, lăn lộn liên tục, đổ mồ hôi bất thường hoặc dấu hiệu cấp tính cần đánh giá thú y ngay.                                                                    | Ngựa tử vong hoặc hậu quả không thể đảo ngược đã được xác nhận.                                                                               |
| `FATIGUE`           | Mệt nhẹ sau vận chuyển, vẫn đứng và di chuyển bình thường, cải thiện sau nghỉ phù hợp.                                                   | Mệt kéo dài hoặc giảm hoạt động rõ rệt, cần đánh giá và điều chỉnh kế hoạch.                                | Kiệt sức, không thể đứng vững hoặc có dấu hiệu suy sụp; cần hỗ trợ thú y khẩn cấp.                                                                                         | Tử vong hoặc tổn thương không thể đảo ngược do kiệt sức.                                                                                      |
| `OTHER`             | Dấu hiệu nhẹ, ngựa ổn định và không có dấu hiệu nguy hiểm.                                                                               | Có dấu hiệu bất thường cần đánh giá chuyên môn nhưng chưa có nguy cơ nghiêm trọng tức thời.                 | Có dấu hiệu cấp tính hoặc nguy cơ nghiêm trọng cần can thiệp khẩn cấp.                                                                                                     | Đã xác nhận hậu quả thảm khốc hoặc không thể đảo ngược.                                                                                       |

Người báo cáo cần làm gì?

- Quan sát và ghi lại dấu hiệu cụ thể, thời điểm xuất hiện, số ngựa bị ảnh hưởng và tình trạng thay đổi theo thời gian.
- Liên hệ người phụ trách và bác sĩ thú y khi có dấu hiệu bất thường cần đánh giá; không tự quyết định ngựa đủ sức tiếp tục hành trình.
- Khi nghi ngờ bệnh truyền nhiễm, hạn chế tiếp xúc không cần thiết, tránh đưa ngựa tiếp xúc với động vật khác và thực hiện hướng dẫn cách ly, vệ sinh, khử nhiễm hoặc thông báo của bác sĩ thú y và cơ quan có thẩm quyền. Không tự ý di chuyển ngựa đến một địa điểm khác nếu việc đó có thể vi phạm yêu cầu kiểm soát dịch bệnh.
- Nếu xuất hiện khó thở, ngã quỵ, chảy máu nghiêm trọng hoặc dấu hiệu đe dọa tính mạng, chọn HIGH ngay và yêu cầu hỗ trợ khẩn cấp; không chờ kết quả xét nghiệm.
- Khi có kết quả xét nghiệm hoặc đánh giá mới, cập nhật incident hiện tại, ghi rõ bằng chứng mới và nâng mức nếu cần.

Ví dụ về sốt và bệnh truyền nhiễm: Nhân viên phát hiện ngựa sốt nhẹ, chưa có dấu hiệu cấp cứu. Incident ban đầu có thể là MEDIUM. Sau đó, bác sĩ thú y thông báo kết quả xác nhận EVA hoặc EIA. Người phụ trách phải đánh giá lại mức theo nguy cơ dịch bệnh, yêu cầu kiểm soát và ảnh hưởng đến hành trình. Nếu tình huống đã tạo ra nguy cơ nghiêm trọng cần ứng phó khẩn cấp, nâng lên HIGH; nếu hành trình phải chuyển sang RETURN theo quy tắc nghiệp vụ, mức trở thành CRITICAL. Không cần đợi ngựa biểu hiện bệnh nặng hơn mới hành động.

EVA và EIA có yêu cầu kiểm soát khác nhau tùy quy định áp dụng tại EU, Great Britain và Northern Ireland. Nhân viên cần làm theo hướng dẫn của bác sĩ thú y và cơ quan có thẩm quyền; không tự xác định rằng một kết quả xét nghiệm đồng nghĩa với việc phải quay về nếu chưa có quyết định hoặc căn cứ nghiệp vụ tương ứng.

### 2.3. ROUTE_CHANGE — Thay đổi lộ trình

Với category này, tài xế hoặc nhân viên đi kèm cần báo cáo thay đổi liên quan đến tuyến đường và kế hoạch vận chuyển, không tự ý quyết định chuyển loại RoutePlan. Điều phối viên hoặc người có thẩm quyền chịu trách nhiệm đánh giá và phê duyệt thay đổi theo quy trình nội bộ và yêu cầu pháp lý.

### A. Thay đổi tuyến đường mặc định — LOW

Chọn LOW mặc định khi chỉ thay đổi tuyến đường mặc định, còn `RoutePlan.type` giữ nguyên. Ví dụ: điều hướng tránh tắc nghẽn, công trình hoặc đường bị đóng; tuyến mới vẫn đáp ứng điều kiện an toàn, giấy tờ, điểm dừng và các yêu cầu áp dụng.

Người báo cáo cần nêu tuyến đường cũ, tuyến dự kiến thay thế, nguyên nhân, vị trí hiện tại và ảnh hưởng ước tính đến thời gian hành trình. Nếu có nguy cơ nghiêm trọng hoặc hậu quả lớn, phải đánh giá lại mức thay vì giữ LOW theo mặc định.

### B. Chuyển PRIMARY → BACKUP — MEDIUM

Đây là thay đổi loại RoutePlan, không chỉ thay đổi tuyến đường mặc định. Theo quy tắc hệ thống, mức mặc định là MEDIUM vì phương án chính không còn được sử dụng và cần điều phối lại hành trình.

Người báo cáo cần nêu lý do không thể hoặc không nên tiếp tục tuyến chính, vị trí hiện tại, tình trạng ngựa và phương tiện, cùng các rủi ro đã biết. Không tự ý chuyển sang tuyến dự phòng nếu chưa được phê duyệt theo quy trình.

### C. Chuyển PRIMARY/BACKUP → RETURN — CRITICAL

Theo quy tắc nghiệp vụ, việc chuyển từ PRIMARY hoặc BACKUP sang RETURN mặc định là CRITICAL. Đây là thay đổi kế hoạch ở cấp độ mục tiêu vận chuyển, không phải một điều chỉnh đường đi thông thường.

Người báo cáo cần nêu lý do quay về, sự cố dẫn đến quyết định, tình trạng ngựa, người và phương tiện, các phương án đã được đánh giá, cùng người hoặc cơ quan có thẩm quyền đưa ra quyết định. Phải tuân thủ hướng dẫn thú y, kiểm soát dịch bệnh, giấy phép và yêu cầu biên giới áp dụng cho hành trình quay về.

Lưu ý: Không phải mọi lần quay đầu xe hoặc đi đường vòng đều là RETURN. `RETURN` ở đây là loại RoutePlan được sử dụng khi kế hoạch vận chuyển được chuyển sang phương án quay về. Việc thay đổi tuyến mặc định không được tự động thay đổi `RoutePlan.type`.

## 3. Quy trình báo cáo tại hiện trường

Người tạo incident không phải người chịu trách nhiệm xác định toàn bộ hậu quả cuối cùng. Vai trò của tài xế và nhân viên đi kèm là phát hiện, báo cáo, thực hiện các biện pháp an toàn trong phạm vi được đào tạo và cập nhật khi có thông tin mới.

Bước 1 — Nhận biết và bảo đảm an toàn

Khi phát hiện vấn đề, đánh giá xem có nguy hiểm tức thời đối với người, ngựa hoặc phương tiện hay không. Dừng xe ở nơi an toàn khi cần thiết, không tiếp tục hoạt động nguy hiểm và gọi hỗ trợ khẩn cấp nếu tình huống yêu cầu. Không trì hoãn việc xử lý nguy hiểm để hoàn thành biểu mẫu.

Bước 2 — Tạo incident ngay khi phát hiện

Chọn category và incident type phù hợp, ghi thời điểm và vị trí phát hiện, mô tả điều quan sát được, các đối tượng bị ảnh hưởng và biện pháp đã thực hiện. Chọn mức độ dựa trên tình trạng hiện tại và nguy cơ có căn cứ. Không chờ chẩn đoán, kết quả xét nghiệm hoặc kết luận cuối cùng mới tạo báo cáo.

Bước 3 — Thông báo người phụ trách

Liên hệ điều phối viên, quản lý vận chuyển, bác sĩ thú y hoặc dịch vụ cứu hộ phù hợp với tình huống. HIGH và CRITICAL phát cảnh báo toàn hệ thống nhưng không thay thế việc gọi trực tiếp cho người có trách nhiệm hoặc dịch vụ khẩn cấp.

Bước 4 — Cập nhật khi có thông tin mới

Nếu tình trạng ngựa xấu đi, kết quả xét nghiệm thay đổi đánh giá nguy cơ, lỗi phương tiện trở nên nghiêm trọng hơn hoặc kế hoạch phải đổi sang BACKUP/RETURN, cập nhật incident hiện có và nâng mức theo quy tắc. Không tạo incident trùng lặp cho cùng một sự cố chỉ vì mức độ đã thay đổi.

### 3.1. Quy tắc leo thang mức độ

| Chuyển mức      | Khi nào thực hiện?                                                                                                   |
| --------------- | -------------------------------------------------------------------------------------------------------------------- |
| LOW → MEDIUM    | Vấn đề cần kiểm tra, theo dõi, sửa chữa hoặc điều chỉnh kế hoạch vượt quá xử lý thông thường.                        |
| MEDIUM → HIGH   | Có dấu hiệu nguy cơ nghiêm trọng, cần can thiệp khẩn cấp hoặc có thông tin mới làm thay đổi đáng kể đánh giá rủi ro. |
| HIGH → CRITICAL | Hậu quả thảm khốc hoặc không thể đảo ngược đã được xác lập, hoặc kế hoạch chuyển sang RETURN theo quy tắc nghiệp vụ. |

Có thể bỏ qua mức trung gian nếu thông tin ban đầu đã đáp ứng tiêu chí của mức cao hơn. Ví dụ, khi phát hiện ngựa khó thở nghiêm trọng, báo cáo ngay HIGH; không cần tạo LOW hoặc MEDIUM trước đó.

Mức incident chỉ được giữ nguyên hoặc tăng lên, không được giảm xuống. Nếu incident ban đầu là MEDIUM và tình trạng được cải thiện, vẫn giữ MEDIUM trong lịch sử incident. Nếu phát hiện thông tin mới làm rõ rằng tình hình ban đầu nghiêm trọng hơn, cập nhật mức và ghi rõ căn cứ. Nếu kết luận ban đầu sai, bổ sung ghi chú hiệu chỉnh có dấu vết kiểm toán; không hạ mức đã ghi nhận.

## 4. Nguyên tắc ưu tiên và lưu ý vận hành

Nguyên tắc ưu tiên: Không cần chờ hậu quả xảy ra mới báo cáo. Khi chưa rõ nguyên nhân, hãy báo cáo dấu hiệu đã quan sát được và lựa chọn mức phù hợp với nguy cơ có căn cứ. Khi có thêm bằng chứng, cập nhật incident và leo thang nếu cần. Phúc lợi ngựa, an toàn con người và các yêu cầu thú y, kiểm dịch, vận chuyển động vật xuyên biên giới luôn được ưu tiên hơn việc duy trì lịch trình.

Manual này là hướng dẫn vận hành nội bộ, không thay thế quy định pháp luật hoặc chỉ dẫn của bác sĩ thú y và cơ quan có thẩm quyền. Đối với vận chuyển giữa EU, Great Britain và Northern Ireland, người phụ trách phải xác minh quy định áp dụng cho đúng tuyến và thời điểm vận chuyển; đặc biệt khi nghi ngờ bệnh truyền nhiễm, không tự ý tiếp tục, chuyển tuyến hoặc quay về trái với hướng dẫn kiểm soát dịch bệnh.
