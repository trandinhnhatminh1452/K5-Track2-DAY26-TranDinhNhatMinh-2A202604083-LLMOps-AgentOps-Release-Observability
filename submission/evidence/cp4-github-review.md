# Phạm vi GitHub CP4 đang chờ xác nhận

- Repo đích **công khai**: https://github.com/trandinhnhatminh1452/K5-Track2-DAY26-TranDinhNhatMinh-2A202604083-LLMOps-AgentOps-Release-Observability
- Nhánh: `cp4-release-v2`, PR vào `main`.
- Nội dung xuất lên GitHub: code và test CP1–CP4, `student.yaml`, bundle v1/v2 và scratch, báo cáo cá nhân, report JSON do CLI sinh, registry/audit, log, export trace/score và ảnh bằng chứng.
- Dữ liệu nhận diện trong bài: họ tên Trần Đình Nhật Minh, MSSV `2A202604083`; commit có metadata tác giả Git. Nội dung ticket là dữ liệu mô phỏng của lab.
- `.env`, API key, token GitHub và thư mục `.venv` không nằm trong payload; đã kiểm tra key không xuất hiện trong các file chuẩn bị commit.
- Hành động sau khi được đồng ý: push nhánh, mở PR, theo dõi workflow `eval-gate`, lưu kết quả, chỉ merge khi check thành công và head SHA khớp bản đã kiểm tra. Không force-push hoặc bỏ qua branch protection.

Automatic approval review đã từ chối lần push trước: repo công khai và gói code/báo cáo/trace/ảnh chưa được người dùng xác nhận cụ thể về dữ liệu và đích đến. Chưa push hoặc tạo PR; không dùng đường khác để vượt qua từ chối này.

Đã hoàn tất phần độc lập: 94 test PASS; v2 PASS gate; release PAUSED rồi PROMOTED; production v2; audit và report thật đã được tạo. Ảnh Langfuse và GitHub còn bổ sung theo `cp4-screenshots.md`.
