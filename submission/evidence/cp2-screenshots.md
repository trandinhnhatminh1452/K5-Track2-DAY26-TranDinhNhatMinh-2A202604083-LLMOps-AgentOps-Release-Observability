# Ảnh bằng chứng CP2 cần bổ sung

Code, baseline và dữ liệu Langfuse đã được kiểm tra; chưa có ảnh chụp giao diện CP2. Giữ nguyên trace ID trong ảnh; không chụp API key hoặc email.

## 1. Danh sách lọc theo version

Trong project Langfuse, mở danh sách observations/traces, thêm bộ lọc `version = v1-417e8368`. Có thể thêm session `eval-main-532448b6` để lấy đúng lần baseline. Chụp rõ bộ lọc version và các dòng kết quả, lưu `submission/evidence/cp2-langfuse-filter-v1.png`.

Baseline có 20 trace, model `logix-mini`, MSSV `2A202604083`. Đây là trace từ mock LLM của CP2, khác các trace Gemini CP1.

## 2. Ticket T007 — Priority P1 bị trả thành P2

- Trace ID: `5b0a87d17b9b8fafc811af7e2b299523`.
- Input: ghế văn phòng bị nứt, không dùng được; giá 11.500.000 đồng.
- Output: `category=hang_hong`, `priority=P2`, `escalate=true`.
- Gold trong `data/tickets.jsonl`: `priority=P1`.
- Chụp input và output, kèm version trong Metadata nếu cần ghép hai ảnh; lưu `submission/evidence/cp2-trace-priority-t007.png`.

## 3. Ticket T022 — Câu hỏi thông tin P3 bị trả thành P2

- Trace ID: `0d692ba61d36a559a7563c12fdbe29bc`.
- Input: "Cho tôi hỏi LogiX có nhận gửi hàng đi Hà Nội vào cuối tuần không?"
- Output: `category=khac`, `priority=P2`, `escalate=false`.
- Gold trong `data/tickets.jsonl`: `priority=P3`.
- Chụp input và output, kèm version trong Metadata nếu cần ghép hai ảnh; lưu `submission/evidence/cp2-trace-priority-t022.png`.

Các link trực tiếp đã được tạo cục bộ trong `.venv/cp2-trace-links.md` (thư mục được Git bỏ qua). Báo cáo và export không công khai project ID; người chấm dùng ảnh chụp và trace ID để đối chiếu.
