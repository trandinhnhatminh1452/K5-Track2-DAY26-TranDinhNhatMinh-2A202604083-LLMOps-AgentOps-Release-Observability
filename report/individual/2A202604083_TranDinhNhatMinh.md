# Báo cáo cá nhân · Day26 Release gate — TranDinhNhatMinh-2A202604083

Báo cáo đang được bổ sung theo từng checkpoint; CP1–CP3 đã có code, kết quả chạy và bằng chứng. CP4–CP5 và các mục chưa có dữ liệu được để trống.

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Trần Đình Nhật Minh
- MSSV (trùng `student.yaml`): 2A202604083
- Email:
- Link repository:
- Dataset version (in ra khi chạy `eval`): `ds-683fa21762` (20 ticket theo MSSV)
- Hệ điều hành / Python: Windows / Python 3.11.18 (`.venv`)

## 2. CP1 — Trace agent ADK

Đã hoàn thành TODO 2–7 và chạy đủ bốn ví dụ với Gemini thật. Lần chạy thành công bắt đầu lúc **16:20:23 ngày 12/12/2026 (GMT+7)**, model `gemini-3.1-flash-lite`, exit code 0.

| Ví dụ | Trace ID | Bằng chứng đã xác minh trên Langfuse |
|---|---|---|
| 1 — Tool call | `75448fad824a8cbb7fce043732985568` | Span `say_hello` kiểu TOOL, nằm trong agent `hello_agent`. |
| 2 — Named trace | `da44eba1529f0a225c068a428b21ef0b` | Tên `hello-agent-request`, tags `google-adk`, `cookbook`, metadata `example=named-trace`. |
| 3 — Pipeline | `44a37b8f4674bac4a8f1455732d7cd78` | Trace `research-pipeline`, span riêng cho `researcher` và `writer`; có token usage. |
| 4 — Feedback | `fb99c8025078405955c66a7d2f015f67` | Span `adk-request`; score `user-feedback=1`, kiểu NUMERIC, comment `The answer was helpful.` gắn vào đúng trace. |

Link mở trong project Langfuse của tôi:

- [Example 1](https://cloud.langfuse.com/project/[REDACTED]/traces/75448fad824a8cbb7fce043732985568)
- [Example 2](https://cloud.langfuse.com/project/[REDACTED]/traces/da44eba1529f0a225c068a428b21ef0b)
- [Example 3](https://cloud.langfuse.com/project/[REDACTED]/traces/44a37b8f4674bac4a8f1455732d7cd78)
- [Example 4](https://cloud.langfuse.com/project/[REDACTED]/traces/fb99c8025078405955c66a7d2f015f67)

Các trace thuộc project riêng; bằng chứng để người chấm xem là bốn ảnh bên dưới, không cần quyền truy cập project. Ảnh do học viên chụp ngày 12/12/2026; Example 2 và Example 3 ghép dọc hai screenshot, giữ nguyên kích thước và nội dung từng ảnh. Nguồn ảnh và SHA-256 được ghi trong [manifest ảnh](../../submission/evidence/cp1-screenshot-manifest.json).

**Example 1 — Tool call:** cây span có `say_hello`; output tool chứa lời chào `Hello Langfuse`.

![CP1 Example 1 — tool say_hello](../../submission/evidence/cp1-trace-example1.png)

**Example 2 — Tên, tags và metadata:** ảnh trên hiện hai tags `google-adk`, `cookbook` và `example=named-trace`; ảnh dưới hiện `attributes.langfuse.trace.name=hello-agent-request`.

![CP1 Example 2 — tên trace, tags và metadata, ghép hai screenshot](../../submission/evidence/cp1-trace-named.png)

**Example 3 — Pipeline:** cây span có `researcher` và `writer`; hai LLM call dùng lần lượt 78 và 163 token. Ảnh dưới cho thấy system instruction của writer nhận nội dung researcher tìm được.

![CP1 Example 3 — researcher, writer và token usage, ghép hai screenshot](../../submission/evidence/cp1-trace-pipeline.png)

**Example 4 — Score:** span `adk-request`, score `user-feedback=1.00` và comment `The answer was helpful.` cùng xuất hiện trong ảnh; kiểu NUMERIC được xác nhận thêm bằng export score.

![CP1 Example 4 — score user-feedback](../../submission/evidence/cp1-trace-score.png)

**Truyền dữ liệu giữa hai agent:** `researcher.output_key="research_notes"` lưu kết quả vào session state; instruction của `writer` chứa `{research_notes}`. Dữ liệu export xác nhận system instruction gửi cho writer chứa nguyên nội dung hai gạch đầu dòng của researcher. Researcher dùng **20 input + 58 output = 78 token**; writer dùng **125 input + 38 output = 163 token**. Tổng hai LLM call của pipeline: **241 token**.

**Vì sao Example 2 dùng `run_async()`:** `propagate_attributes(...)` đặt thuộc tính vào OpenTelemetry context của luồng thực thi hiện tại. `runner.run()` chạy agent qua worker thread nên context này không tự đi vào các span ADK. `run_async()` giữ việc chạy trong async context được bao bởi `propagate_attributes`, giúp các span nhận tên, tags và metadata. Trong trace `da44eba1529f0a225c068a428b21ef0b`, root span và các span con đều có `hello-agent-request`, hai tags yêu cầu; metadata root có `example=named-trace`. Example 1 dùng `run()` vẫn có trace/tool span, nhưng không được đặt các thuộc tính tùy chỉnh này. Tham khảo [hướng dẫn Langfuse của Google ADK](https://adk.dev/integrations/langfuse/).

Bằng chứng máy đọc được (tải trực tiếp từ Langfuse; đã kiểm tra không chứa API key):

- [Log thực thi](../../submission/evidence/cp1-run.log)
- [Export observations](../../submission/evidence/cp1-observations.json)
- [Export score](../../submission/evidence/cp1-scores.json)
- [Kết quả 10 kiểm tra bằng chứng](../../submission/evidence/cp1-verification.json)

## 3. CP2 — Release unit và baseline

**Release unit và digest**

- Bundle: `release/bundles/v1.yaml`, model `logix-mini`.
- Digest: **`sha256:417e8368e80dc27a`**; nhãn `production` đang trỏ tới registry version **v1**.
- Đã commit code digest, test, `student.yaml`, registry và bằng chứng baseline CP2 trong commit cục bộ **`c74845f`** (`Implement bundle digests and record traced v1 baseline`). Chưa push GitHub; ba ảnh CP2 đã được bổ sung bên dưới.
- Langfuse Prompt Management: prompt `logix-ops-triage`, version **1**, label `production`, config digest trùng registry và report.
- Trường nằm trong digest: `model`, `params`, `prompt`, `tools`, kể cả các giá trị lồng trong `params` và tool schema. Đây là những trường quyết định hành vi khi chạy.
- Các trường mô tả như `name`, `description`, `commit_message`, version hoặc owner ở cấp cao nhất không nằm trong digest. Đổi ghi chú không tạo một release unit khác. Riêng description bên trong `tools` vẫn thuộc trường pinned `tools`.
- Cách tính: chỉ lấy trường pinned có mặt trong bundle; serialize JSON với `sort_keys=True`, `ensure_ascii=False`, `separators=(",", ":")`; mã hóa UTF-8, băm SHA-256, lấy 16 ký tự hex đầu và thêm tiền tố `sha256:`. Sắp xếp key áp dụng cả dict lồng nhau; không đổi thứ tự list hoặc tự thêm giá trị mặc định.
- Kiểm tra: `python -m pytest -q -k digest` đạt **11 test** (3 công khai và 8 test bổ sung), gồm thứ tự key lồng nhau, thay từng trường pinned, bỏ qua metadata, trường tùy chọn vắng mặt và không làm đổi input.

**Baseline có trace**

Chạy `python src/run.py init`, sau đó `python src/run.py eval --label production`, không dùng `--no-trace` cho lần baseline. Lần eval tạo report lúc **17:04:37 ngày 12/12/2026 (GMT+7)**, run/session ID `eval-main-532448b6`, version trên Langfuse **`v1-417e8368`**, dataset `ds-683fa21762`.

| Metric | Kết quả v1 |
|---|---:|
| Số ticket / đã chấm | 20 / 20 |
| Judge coverage | 100% |
| Score (trung bình ba field) | 80% |
| Category accuracy | 85% (17/20) |
| Priority accuracy | **70% (14/20)** |
| Escalate accuracy | 85% (17/20) |
| JSON hợp lệ | 100% |
| Tool error rate | 0% |
| p95 latency | 1082,3 ms |
| Cost / item | 0,000064 USD |

Latency và cost trong bảng là số liệu **mô phỏng của mock LLM**, không phải chi phí Gemini hay thời gian gửi trace. Thời gian span OTel trên giao diện có thể khác latency mô phỏng.

**Field yếu nhất và trace minh họa**

`priority` sai **6/20 ticket**, trong khi category và escalate mỗi field sai 3/20. Hai trace dưới đây cùng có category và escalate đúng, giúp tách riêng lỗi phân loại mức ưu tiên:

| Ticket | Tình huống | Priority đúng (gold) | Output v1 | Trace ID |
|---|---|---|---|---|
| T007 | Ghế văn phòng bị nứt, không dùng được; khách đã trả 11.500.000 đồng. | P1 | **P2** | `5b0a87d17b9b8fafc811af7e2b299523` |
| T022 | Khách hỏi có nhận gửi hàng đi Hà Nội vào cuối tuần không. | P3 | **P2** | `0d692ba61d36a559a7563c12fdbe29bc` |

Đã đọc lại generation trên Langfuse và so sánh output với report; cả 20 trace có version `v1-417e8368`, đúng MSSV/session. Langfuse có đủ 40 score (`json_valid` và `field_accuracy` cho mỗi ticket), giá trị khớp report. Hai ticket minh họa đều có `field_accuracy=2/3`.

Prompt v1 mới liệt kê "priority là P1, P2 hoặc P3", chưa có quy tắc riêng cho từng mức hoặc ví dụ phân loại. Kết quả baseline cho thấy cần tập trung bổ sung hướng dẫn priority trong candidate CP4; chưa sửa v1 sau đăng ký.

**Thử thay đổi bundle đã đăng ký**

Đã tạm đổi `temperature: 0.2` thành `0.3` rồi gọi `eval --label production --no-trace`. CLI thoát với code **1**, báo digest hiện tại `sha256:f749318531a3be89` khác digest đã đăng ký `sha256:417e8368e80dc27a`; không chạy evaluation và không sinh report mới. Đây là phép thử cơ chế bảo vệ, không dùng làm baseline.

File v1 được hoàn tác trong `finally`; SHA-256 toàn bộ file trước và sau đều là `cbfc496e729f3bc2348d0447082ee1160e0f8c350b34c1415c93325c1e340994`. `git diff` xác nhận v1 không bị thay đổi.

Version cần bất biến để v1 luôn biểu diễn đúng cấu hình đã tạo ra baseline và trace, và rollback có thể khôi phục chính xác cấu hình đó. Nhãn `production` là con trỏ có thể chuyển sang version khác; đổi nội dung thì tạo bundle/version mới.

**Bằng chứng CP2**

- [Registry do CLI sinh](../../release/registry.json)
- [Report baseline do CLI sinh](../../submission/reports/eval-v1-417e8368.json)
- [Log init, eval và status](../../submission/evidence/cp2-run.log)
- [Log thử bất biến và hoàn tác v1](../../submission/evidence/cp2-immutability.log)
- [Export observations Langfuse](../../submission/evidence/cp2-langfuse-observations.json)
- [Export scores Langfuse](../../submission/evidence/cp2-langfuse-scores.json)
- [Phân tích toàn bộ sáu lỗi priority](../../submission/evidence/cp2-analysis.json)
- [Kết quả kiểm chứng](../../submission/evidence/cp2-verification.json)

**Ảnh bằng chứng CP2**

Ba screenshot do học viên cung cấp đã được lưu nguyên file, không cắt hoặc chỉnh nội dung. Nguồn ảnh và SHA-256 có trong [manifest ảnh CP2](../../submission/evidence/cp2-screenshot-manifest.json).

Danh sách Langfuse được lọc theo version `v1-417e8368` và session `eval-main-532448b6`, hiện tổng cộng **20** kết quả:

![CP2 — lọc version v1 và session baseline, tổng 20 trace](../../submission/evidence/cp2-langfuse-filter-v1.png)

Trace T007 có input ghế văn phòng bị nứt, giá 11.500.000 đồng, và output `priority=P2`; gold của ticket này là P1:

![CP2 — T007 priority P1 bị trả thành P2](../../submission/evidence/cp2-trace-priority-t007.png)

Trace T022 có input hỏi về gửi hàng cuối tuần và output `priority=P2`; gold của ticket này là P3:

![CP2 — T022 priority P3 bị trả thành P2](../../submission/evidence/cp2-trace-priority-t022.png)

## 4. CP3 — Eval gate

**Cài gate và kiểm tra điều kiện biên**

Đã hoàn thành `decide()` trong `src/lab/gate.py`, dùng policy có sẵn `gate-v1`. Gate kiểm tra bằng chứng cho cả baseline và candidate trước khi xét chất lượng: đủ bảy metric bắt buộc, không có giá trị None, ít nhất 15 mẫu, judge coverage ít nhất 90%; p95 latency và cost/item của baseline phải dương để tính tỉ lệ. Thiếu bất kỳ điều kiện nào trả `INCONCLUSIVE`, không tạo quality check và không được coi là PASS.

Khi đủ bằng chứng, gate luôn tính đủ năm check theo thứ tự `json_valid_rate`, `tool_error_rate`, `score_drop`, `p95_latency_ratio`, `cost_ratio`. Bằng ngưỡng là đạt; các check dùng sai số `EPS=1e-9` của helper có sẵn. Mọi check hỏng có một dòng giải thích; ít nhất một check hỏng trả FAIL, không có check hỏng trả PASS.

`python -m pytest -q -k gate` đạt **49 test**: 3 test công khai và 46 test bổ sung. Các trường hợp bổ sung gồm từng metric bị thiếu/None ở cả hai phía, thiếu mẫu/coverage, mẫu số không dương, bằng đúng ngưỡng, thiếu bằng chứng ưu tiên hơn FAIL, đủ năm check dù nhiều lỗi, điểm vẫn cao nhưng giảm quá baseline, và không làm đổi input.

**Thử nghiệm 1 — INCONCLUSIVE do chỉ có 10 mẫu**

```text
python src/run.py eval --bundle release/bundles/v1.yaml --limit 10 --out submission/reports/cp3-v1-limit10.json
python src/run.py gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/cp3-v1-limit10.json --out submission/reports/cp3-gate-inconclusive.json
```

Lần eval lúc **18:48:49 ngày 12/12/2026 (GMT+7)** chạy có trace, session `eval-main-797e1058`, version `v1-417e8368`. Report riêng dùng `--out` để không ghi đè baseline 20 ticket của CP2.

Candidate có `n=10`, judge coverage 100%, score 70%. Baseline có `n=20`, score 80%. Gate trả **INCONCLUSIVE**, exit code **2**, lý do `candidate.n: 10 < min_samples 15`; danh sách quality checks rỗng. Hai report dùng cùng v1 nhưng kích thước mẫu khác nhau; chưa được dùng chênh lệch điểm này để kết luận v1 bị regression.

**Thử nghiệm 2 — Bundle tăng temperature bị FAIL**

Tạo bản sao v1 ở `scratch/v1-temp.yaml`, chỉ đổi trường quyết định hành vi `params.temperature` từ **0,2 lên 0,9**. Tên/description/commit message ghi rõ đây là thử nghiệm; prompt, model `logix-mini`, max_tokens và tool schema giữ nguyên. Digest candidate là **`sha256:a20cae0b039ee835`**, version trace `cand-a20cae0b`. Bundle không đặt trong `release/bundles/` để CI không nhầm là candidate phát hành.

```text
python src/run.py eval --bundle scratch/v1-temp.yaml --out submission/reports/cp3-v1-temp09.json
python src/run.py gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/cp3-v1-temp09.json --out submission/reports/cp3-gate-scratch.json
```

Lần eval lúc **18:48:53 ngày 12/12/2026 (GMT+7)** chạy có trace, session `eval-main-ac6ea82b`, đủ 20 mẫu và judge coverage 100%. Gate trả **FAIL**, exit code **1**.

| Metric | Baseline v1 | Temperature 0,9 |
|---|---:|---:|
| Số mẫu / coverage | 20 / 100% | 20 / 100% |
| Score | 80% | **65%** |
| Category accuracy | 85% | 80% |
| Priority accuracy | 70% | **45%** |
| Escalate accuracy | 85% | 70% |
| JSON hợp lệ | 100% | 100% |
| Tool error rate | 0% | 0% |
| p95 latency mô phỏng | 1082,3 ms | 1082,3 ms |
| Cost/item mô phỏng | 0,000064 USD | 0,000064 USD |

| Quality check | Giá trị candidate / so sánh | Ngưỡng | Kết quả |
|---|---:|---:|---|
| json_valid_rate | 1,00 | ≥ 0,95 | PASS |
| tool_error_rate | 0,00 | ≤ 0,05 | PASS |
| score_drop | **0,80 − 0,65 = 0,15** | ≤ 0,02 | **FAIL** |
| p95_latency_ratio | 1,00 | ≤ 1,30 | PASS |
| cost_ratio | 1,00 | ≤ 2,00 | PASS |

Đây là mức giảm **15 điểm phần trăm**, lớn hơn mức cho phép 2 điểm phần trăm. Dù JSON, tool, latency và cost đều đạt, bundle vẫn giảm chất lượng phân loại, đặc biệt priority từ 70% xuống 45%. Vì vậy gate phải so score với baseline; kiểm tra JSON hợp lệ hoặc chỉ nhìn một ngưỡng chất lượng chung không thể thay thế kiểm tra regression.

**INCONCLUSIVE khác FAIL:** thử nghiệm 10 mẫu chưa có đủ bằng chứng để chấp thuận hoặc kết luận chất lượng theo policy; cần bổ sung mẫu hoặc chờ judge. Thử nghiệm temperature có đủ 20 mẫu và coverage 100%, nên có đủ bằng chứng kết luận score giảm quá ngưỡng. Cả hai kết quả đều không cho phép promote tự động.

**Đối chiếu và bằng chứng:** đã đọc lại **30 trace và 60 score** của hai lần eval từ Langfuse; trace ID, version, output và score đều khớp report. Chạy lại mock LLM trong bộ nhớ cho baseline và hai thử nghiệm cho đúng metric đã lưu. Production vẫn là v1; registry, policy, v1 và report baseline CP2 giữ nguyên.

- [Report 10 mẫu](../../submission/reports/cp3-v1-limit10.json)
- [Report bundle temperature 0,9](../../submission/reports/cp3-v1-temp09.json)
- [Kết quả gate INCONCLUSIVE](../../submission/reports/cp3-gate-inconclusive.json)
- [Kết quả gate FAIL](../../submission/reports/cp3-gate-scratch.json)
- [Log gate INCONCLUSIVE — lệnh, lý do và exit code](../../submission/evidence/cp3-gate-inconclusive.txt)
- [Log gate với bundle scratch — đủ năm check](../../submission/evidence/cp3-gate-scratch.txt)
- [Log eval 10 mẫu](../../submission/evidence/cp3-eval-limit10.log)
- [Log eval scratch](../../submission/evidence/cp3-eval-scratch.log)
- [Export trace và score từ Langfuse](../../submission/evidence/cp3-langfuse-export.json)
- [Kết quả kiểm chứng và replay](../../submission/evidence/cp3-verification.json)
- [Bundle thử nghiệm để người chấm chạy lại](../../scratch/v1-temp.yaml)

## 5. CP4 — Candidate và phát hành

- Bạn sửa gì trong `v2.yaml`, nhắm vào điểm yếu nào ở CP2:
- Metric v1 → v2 (bảng):

| Metric | v1 | v2 |
|---|---|---|
| score | | |
| category / priority / escalate | | |
| p95 latency | | |
| cost / item | | |

- Đánh đổi cost/latency so với giới hạn trong policy:
- Release `paused` (judge-timeout) và `promoted`: release id, đường dẫn evidence:
- Link PR có check `eval-gate` xanh:
- So sánh trace v1 và v2 trên cùng một ticket (trace id):

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (giờ, sự kiện, release id): hotfix → gate chặn → override → phát hiện regression → rollback:
- **Thay đổi trong hotfix** (`diff` với v2):
- **Nguyên nhân gốc** và chuỗi bằng chứng: trường bị đổi → biểu hiện trong trace (≥ 2 trace id) → check gate hỏng (giá trị so với ngưỡng):
- **Nếu policy chỉ có ngưỡng tuyệt đối**, lỗi này có bị bắt không? (dẫn số):
- **Override:** reason, ticket. Override nên được kiểm soát thế nào:
- **Rollback:** lệnh, thời gian thực hiện, vì sao nhanh hơn rollback code:
- **Phòng ngừa:** bạn sẽ đổi gì trong policy/quy trình:
- Link PR có check `eval-gate` đỏ:

## 7. Bonus (bỏ trống nếu không làm)

- B1 — Canary: test bạn tự viết kiểm tra điều gì; vì sao hash ổn định theo session_id vẫn chưa đủ:
- B2 — Drift: PSI, mức cảnh báo, metric production trên dữ liệu cao điểm thay đổi thế nào, ngưỡng cảnh báo đề xuất:

## 8. Khó khăn và cách xử lý

- CP1: lần chạy 16:19:18 ngày 12/12/2026 (GMT+7) với `gemini-3.5-flash` gặp `503 UNAVAILABLE`: model đang quá tải. Đã kiểm tra danh sách model bằng API của Google, thử `gemini-3.1-flash-lite` thành công và cập nhật `GEMINI_MODEL` trong `.env`. Hai lượt chạy và stack trace lỗi đã che key nằm trong `submission/evidence/cp1-run.log`.

## 9. Tự đánh giá

- Điểm tự chấm theo `RUBRIC.md` (C1–C6, bonus):
- Điều bạn học được nhiều nhất:

## 10. Tài liệu tham khảo

- Tài liệu đã dùng: `CHECKPOINTS.md`, `RULES.md`; [Langfuse Google ADK integration](https://langfuse.com/integrations/frameworks/google-adk); [ADK workflow routes](https://adk.dev/graphs/routes/).
- Công cụ AI đã dùng, dùng cho phần nào: Codex hỗ trợ hoàn thành TODO 2–7 của CP1, xử lý lỗi 503 bằng model nhẹ hơn, chạy ví dụ, kiểm tra trace/score qua API và tổng hợp bằng chứng. Với CP2, Codex hỗ trợ cài digest, viết test bổ sung, chạy baseline có trace, thử và hoàn tác thay đổi v1, đối chiếu dữ liệu Langfuse và phân tích lỗi priority. Với CP3, Codex hỗ trợ cài eval gate, viết test điều kiện biên, tạo bundle thử nghiệm, chạy hai lần gate và đối chiếu trace/score. Cần tự đọc, hiểu và kiểm tra nội dung trước khi nộp.
