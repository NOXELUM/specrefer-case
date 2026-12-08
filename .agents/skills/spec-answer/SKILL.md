---
name: spec-answer
description: Kiểm và chốt đáp án cho bộ câu hỏi đặc tả bằng cách trả lời độc lập kèm trích dẫn, đối chiếu với đáp án dự kiến, rồi chấm bài của người hoặc agent. Dùng khi được yêu cầu tạo đáp án, làm đáp án, kiểm đáp án, đối chiếu hoặc chấm câu trả lời cho bộ đề trong eval/quiz/, kể cả khi không nhắc tên skill. Việc tạo task và câu hỏi thuộc skill spec-question.
---

# spec-answer: kiểm, chốt đáp án và chấm

Đáp án sai thì mọi điều kiện đều bị chấm sai theo. Cách phát hiện là trả lời lại từ đầu mà **không biết đáp án dự kiến**,
rồi so hai bên. Chỗ lệch cho thấy đáp án sai, câu hỏi mơ hồ, hoặc đặc tả tự mâu thuẫn.

Công cụ này cho người bảo trì, không đưa cho đối tượng được đo.

## Pha 1: trả lời độc lập

Chỉ làm được trong phiên chưa thấy đáp án. Nếu phiên này đã soạn câu hỏi hoặc đã đọc `de-nhap.json` / `dap-an.json`
của task đó, thì dừng và nói với người dùng cần mở phiên mới.

1. Chỉ đọc `eval/quiz/<task>/cau-hoi.txt`. Không mở file nào khác trong `eval/` hay `docs/` cho tới hết pha này.
2. Đọc đặc tả từ bản không có link: `d=$(mktemp -d); git archive cond-1-free | tar -x -C "$d"`
3. Trả lời từng câu theo mẫu trong đề, thêm `evidence`: đoạn **chép nguyên văn** chứng minh đáp án.
   Không tìm thấy thì ghi `KHONG_TIM_THAY`. Thấy hai file nói khác nhau thì ghi vào `note`.
4. Lưu `eval/quiz/<task>/tra-loi-doc-lap.json`:

```json
[
  {"id": "T01-Q1",
   "answer": {"creates_extra": false, "dossier_type": "MAIN"},
   "evidence": [{"file": "specs/business-rules/BR-048.md", "quote": "không sinh hồ sơ EXTRA"}],
   "note": ""}
]
```

## Pha 2: đối chiếu và chốt

```bash
Q=.agents/skills/spec-question/scripts/quiz.py
python3 $Q compare eval/quiz/T01/de-nhap.json eval/quiz/T01/tra-loi-doc-lap.json
```

Với từng ô lệch và từng `note`, mở đặc tả để phân xử, không mặc định bên nào đúng:

| Nguyên nhân | Xử lý |
|---|---|
| Đáp án dự kiến sai | Sửa `answer` và `quote` |
| Cùng nghĩa, khác cách viết | Thêm vào `accept` |
| Câu hỏi hiểu được hai kiểu | Viết lại câu, xuất lại đề, làm lại pha 1 cho câu đó trong phiên mới |
| Đặc tả tự mâu thuẫn | Bỏ câu hoặc thay câu, ghi vào `conflicts` |

Trình cho người dùng bảng các chỗ lệch và cách xử lý đề xuất. **Người dùng duyệt rồi mới** lưu `eval/quiz/<task>/dap-an.json`
(cùng cấu trúc `de-nhap.json`) và chạy `python3 $Q check eval/quiz/T01/dap-an.json`.

Hai bên khớp nhau chưa chắc là đúng: cùng một mô hình dễ mắc cùng một lỗi. Người vẫn cần đọc lại trích dẫn.

## Chấm bài

Chỉ chấm bằng `dap-an.json` đã chốt:

```bash
python3 $Q grade eval/quiz/T01/dap-an.json tra-loi.json
```

Điểm ô: `value` và `bool` đúng 1, sai 0; `set` = số phần tử đúng / số phần tử của hợp hai tập. Điểm câu là trung bình các ô.
`files_used` do đối tượng tự khai, chỉ để tham khảo; số liệu đọc file lấy từ log chạy.

Phát hiện đáp án cần sửa sau khi đã chấm thì sửa rồi **chấm lại mọi bài** bằng cùng một đáp án.
