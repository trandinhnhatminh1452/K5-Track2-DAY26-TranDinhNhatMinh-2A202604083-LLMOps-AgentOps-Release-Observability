# Bằng chứng CP4 cần bổ sung

## 1. GitHub PR có check xanh

Bước push nhánh `cp4-release-v2` tới repo GitHub công khai đang bị automatic approval review chặn, chờ người dùng xác nhận phạm vi dữ liệu. Chưa có PR hoặc kết quả GitHub Actions; không tạo ảnh minh họa thay cho kết quả thực.

Sau khi được phép push và PR chạy thành công, chụp ảnh thấy link/số PR, nhánh v2 và check của workflow `eval-gate` màu xanh. Lưu `submission/evidence/cp4-pr-green.png`.

## 2. Trace cùng ticket T022 ở v1 và v2

Các link trực tiếp có trong `.venv/cp4-trace-links.md` (Git bỏ qua), không cần chạy lại eval.

| Bản | Trace ID | Output priority | Gold |
|---|---|---|---|
| v1 | `6ac8db4eb5d62e90c5ed11acfa414d62` | P2 | P3 |
| v2 | `4baa357a774962f2815034d8c9409bb1` | P3 | P3 |

Mở từng trace, chọn generation `triage`, tab Preview. Chụp rõ trace ID, input `ticket_id=T022`, câu hỏi gửi hàng cuối tuần và output priority. Có thể gửi hai ảnh riêng để ghép dọc giữ nguyên nội dung. File cuối: `submission/evidence/cp4-trace-v1-vs-v2.png`.

T007 chưa được sửa đúng ở v2; không dùng T007 làm minh họa cải thiện hoàn toàn. Báo cáo đã ghi rõ lỗi còn lại.
