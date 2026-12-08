---
name: spec-quiz
description: Sinh bộ câu hỏi kiểm tra và đáp án chấm được bằng máy từ bộ đặc tả trong specs/ (6 câu mỗi task, 2 dễ, 2 trung bình, 2 khó), xuất file câu hỏi không kèm đáp án và chấm câu trả lời của người hoặc agent. Dùng khi được yêu cầu tạo câu hỏi, đề kiểm tra, đáp án, quiz, bộ đánh giá đọc hiểu đặc tả, hoặc chấm câu trả lời cho một task/use case, kể cả khi không nhắc tên skill.
---

# spec-quiz: câu hỏi kiểm tra đọc đặc tả

Mục tiêu là đo xem người đọc đã nắm đúng tài liệu chưa, và **hai người chấm (hoặc script) phải ra cùng một điểm**.
Vì vậy câu trả lời được chia thành các ô có giá trị cụ thể, không chấm theo câu chữ.

Đây là công cụ cho người bảo trì thí nghiệm. Đối tượng được kiểm tra không được thấy skill này, file đáp án hay thư mục `eval/`.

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
4. Viết `eval/quiz/<task>/dap-an.json` theo mẫu dưới.
5. Kiểm và xuất đề, sửa tới khi 0 lỗi:
   ```bash
   python3 .agents/skills/spec-quiz/scripts/quiz.py check eval/quiz/T01/dap-an.json
   python3 .agents/skills/spec-quiz/scripts/quiz.py export eval/quiz/T01/dap-an.json > eval/quiz/T01/cau-hoi.txt
   ```
6. Báo người dùng: số câu, các mâu thuẫn tìm thấy, câu nào chưa chắc. Bộ đề là đề xuất, người duyệt mới là bản dùng.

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

## Mẫu dap-an.json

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

## Chấm

Đưa `cau-hoi.txt` cho đối tượng được kiểm tra, mỗi lần một phiên mới. Lưu phần trả lời (mảng JSON) vào một file rồi chạy:

```bash
python3 .agents/skills/spec-quiz/scripts/quiz.py grade eval/quiz/T01/dap-an.json tra-loi.json
```

Điểm ô: `value` và `bool` đúng 1, sai 0; `set` = số phần tử đúng / số phần tử của hợp hai tập.
Điểm câu là trung bình các ô. `files_used` do đối tượng tự khai, chỉ để tham khảo; số liệu đọc file lấy từ log chạy.

Ô bị chấm sai thì xem lại trước khi kết luận: đáp án đúng nhưng viết khác thì bổ sung `accept` và **chấm lại mọi bài** bằng cùng đáp án.
