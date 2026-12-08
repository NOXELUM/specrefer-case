---
name: spec-question
description: Tạo task kiểm tra và bộ câu hỏi (6 câu mỗi task, 2 dễ, 2 trung bình, 2 khó) kèm đáp án dự kiến từ bộ đặc tả trong specs/, xuất file đề không có đáp án. Dùng khi được yêu cầu tạo task, câu hỏi, đề kiểm tra, quiz hoặc bộ đánh giá đọc hiểu đặc tả cho một task hay use case, kể cả khi không nhắc tên skill. Việc kiểm và chốt đáp án, chấm bài thuộc skill spec-answer.
---

# spec-question: tạo task và câu hỏi

Mục tiêu là đo xem người đọc đã nắm đúng tài liệu chưa, và **hai người chấm (hoặc script) phải ra cùng một điểm**.
Vì vậy câu trả lời được chia thành các ô có giá trị cụ thể, không chấm theo câu chữ.

Đây là công cụ cho người bảo trì thí nghiệm. Đối tượng được kiểm tra không được thấy skill này, file đáp án hay thư mục `eval/`.

Đáp án viết ở bước này mới là **dự kiến**. Nó chỉ thành đáp án chính thức sau khi skill `spec-answer` kiểm độc lập.

## Đầu vào cần có

- Mã và mô tả task (ví dụ `T01`, "quản lý lộ trình dự phòng").
- Danh sách artifact bắt buộc. Chưa có thì tự lập, và ghi rõ là bản nháp cần người duyệt.

Thiếu cả hai thì hỏi.

## Quy trình

1. Đọc đặc tả từ bản không có link, để câu hỏi không nghiêng về điều kiện có link:
   `d=$(mktemp -d); git archive cond-1-free | tar -x -C "$d"`
2. Đọc trọn từng artifact bắt buộc. Chỉ hỏi điều tài liệu nói rõ.
3. Với mỗi điều định hỏi, tìm xem file khác có nói khác không (`grep` mã lỗi, tên trạng thái).
   Có mâu thuẫn thì **không hỏi**, ghi vào mục `conflicts` cho nhóm chốt.
4. Viết `eval/quiz/<task>/de-nhap.json` theo mẫu dưới.
5. Kiểm và xuất đề, sửa tới khi 0 lỗi:
   ```bash
   Q=.agents/skills/spec-question/scripts/quiz.py
   python3 $Q check eval/quiz/T01/de-nhap.json
   python3 $Q export eval/quiz/T01/de-nhap.json > eval/quiz/T01/cau-hoi.txt
   ```
6. Báo người dùng: số câu, các mâu thuẫn tìm thấy, câu nào chưa chắc.
   Nhắc rằng bước tiếp theo là kiểm đáp án bằng `spec-answer` **trong một phiên mới**; phiên này đã biết đáp án nên không tự kiểm được.

## Cơ cấu 6 câu

| Mức (`level`) | Số câu | Nguồn |
|---|---|---|
| `de` | 2 | Mỗi câu đúng một file BR |
| `tb` | 2 | Mỗi câu đúng một file UC hoặc API |
| `kho` | 2 | `kind: "state"` (máy trạng thái của entity bị thay đổi) hoặc `kind: "error_alt"` (luồng lỗi, luồng thay thế) |

Câu khó nên cần ghép từ hai file trở lên. Hai câu không hỏi cùng một ý.

## Viết câu hỏi và ô trả lời

- Câu hỏi nêu tình huống, nói rõ cần gì ở mỗi ô; không nhắc tên file nguồn và không chứa đáp án.
- Mỗi ô hỏi một điều. Ba kiểu `type`:
  - `value`: một giá trị (mã lỗi, tên trạng thái, con số). Cách viết khác cũng đúng thì liệt kê trong `accept`.
  - `bool`: có/không.
  - `set`: danh sách, không tính thứ tự.
- Tránh "trình bày", "giải thích", "hệ thống phản hồi thế nào". Thay bằng "trả mã HTTP", "tên trạng thái".
- `hint` mô tả dạng đáp án (ví dụ "mã HTTP", "tên trạng thái"), không gợi giá trị.
- Mỗi câu có `sources` với `quote` **chép nguyên văn** từ file, đủ để chứng minh đáp án. Script đối chiếu từng quote.

## Mẫu de-nhap.json

```json
{
  "task": "T02",
  "description": "Yêu cầu khách nộp lại chứng từ",
  "spec_ref": "cond-1-free",
  "conflicts": [],
  "questions": [
    {
      "id": "T02-Q1",
      "level": "de",
      "question": "Khách nộp lại giấy tờ: được dùng những định dạng tệp nào, mỗi tệp tối đa bao nhiêu MB?",
      "fields": {
        "formats": {"type": "set", "hint": "phần mở rộng", "answer": ["pdf", "jpg", "jpeg", "png"]},
        "max_mb": {"type": "value", "hint": "số", "answer": "10"}
      },
      "sources": [{"file": "specs/business-rules/BR-039.md", "quote": "Định dạng tệp tin chấp nhận"}]
    }
  ]
}
```
