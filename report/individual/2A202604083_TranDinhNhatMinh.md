# Báo cáo cá nhân · Day26 Release gate — TranDinhNhatMinh-2A202604083

Báo cáo đang được bổ sung theo từng checkpoint; CP1–CP3 đã có code, kết quả chạy và bằng chứng. CP4 đã hoàn thành code, phát hành v2 và có PR #1 với check xanh; đã có ảnh Langfuse T022 v1/v2. CP5 đã chạy xong (BLOCKED → override → rollback); đã làm cả hai bonus B1 (canary) và B2 (drift).

> Mọi nhận định phải dẫn bằng chứng của chính bạn: trace id, version/digest, metric trong report, dòng audit. Không đưa key hay dữ liệu cá nhân thật vào báo cáo.

## 1. Thông tin

- Họ tên: Trần Đình Nhật Minh
- MSSV (trùng `student.yaml`): 2A202604083
- Email:trandinhnhatminh1112@gmail.com
- Link repository:https://github.com/trandinhnhatminh1452/K5-Track2-DAY26-TranDinhNhatMinh-2A202604083-LLMOps-AgentOps-Release-Observability.git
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

**Candidate khắc phục điểm yếu priority của CP2**

Bundle mới [v2.yaml](../../release/bundles/v2.yaml) giữ model `logix-mini`, temperature 0,2, max_tokens 256 và schema `lookup_order(order_id)` của v1. Prompt bổ sung:

- P1: sự cố khẩn cấp, khách VIP hoặc hàng hỏng giá trị cao cần ưu tiên xử lý.
- P2: sự cố vận hành thông thường chưa có dấu hiệu khẩn cấp.
- P3: câu hỏi thông tin, lịch giao nhận hoặc hướng dẫn dịch vụ.
- Điều kiện escalate và hai ví dụ phân biệt hàng hỏng giá trị cao với câu hỏi gửi hàng cuối tuần.

Commit message của bundle nêu rõ thay đổi. Digest v2 là **`sha256:73c54c42ca2def77`**. `python src/run.py ci --candidate release/bundles/v2.yaml` đã PASS khi production còn là v1. Toàn bộ `python -m pytest -q` đạt **94 test**, gồm test công khai và test bổ sung cho digest, gate, release. Release tests kiểm tra đầy đủ audit, blocked/paused không dời production, override hợp lệ và không hợp lệ, và tái sử dụng version khi cùng digest.

**Metric của lần promote đầy đủ 20 ticket**

| Metric | v1 | v2 |
|---|---:|---:|
| n / judge coverage | 20 / 100% | 20 / 100% |
| score | 80% | **93,3333%** |
| category accuracy | 85% | 90% |
| priority accuracy | 70% | **95%** |
| escalate accuracy | 85% | 95% |
| JSON hợp lệ | 100% | 100% |
| Tool error rate | 0% | 0% |
| p95 latency mô phỏng | 1082,3 ms | 1169,7 ms |
| Cost/item mô phỏng | 0,000064 USD | 0,000095 USD |

Priority tăng **25 điểm phần trăm**, từ 14/20 lên 19/20. Score tăng khoảng 13,33 điểm phần trăm. P95 tăng **87,4 ms (8,08%)**, ratio **1,08075** nhỏ hơn giới hạn **1,3**. Cost/item tăng **0,000031 USD (48,4375%)**, ratio **1,484375** nhỏ hơn giới hạn **2,0**. Prompt dài hơn làm tăng input token; chi phí và latency này là số liệu mock, không phải phí Gemini thực tế.

**Audit của hai lần release**

| Thời gian audit (GMT+7, 12/12/2026) | Release ID | Gate | Hành động | Production sau xử lý |
|---|---|---|---|---|
| 18:57:01 | `rel-c4701b5ff4` | INCONCLUSIVE | **paused** | v1 |
| 18:57:07 | `rel-5a000cc2f1` | PASS | **promoted** | v2 |

```text
python src/run.py release --candidate release/bundles/v2.yaml --judge-timeout 0.3
python src/run.py release --candidate release/bundles/v2.yaml
```

Lần đầu vẫn có 20 ticket nhưng mới chấm 14, coverage **70%** cho cả baseline và candidate, thấp hơn 90%; gate không xét chất lượng và không dời nhãn. Candidate đã được đăng ký v2. Lần thứ hai chấm đủ 20/20, cùng digest nên tái sử dụng version v2; đủ năm check PASS thì mới dời nhãn production. Registry cục bộ và Langfuse Prompt Management cùng trỏ tới v2. Mỗi lần xử lý ghi đúng một dòng audit, liên kết tới report baseline/candidate/gate tương ứng.

Đã đọc lại **80 trace và 148 score** của bốn lượt eval (hai baseline và hai candidate), xác nhận ID, version, output và score khớp report. Lần thiếu judge không có `field_accuracy` cho các ticket chưa được chấm; không tạo điểm giả.

**So sánh cùng một ticket và giới hạn còn lại**

Ticket **T022** hỏi gửi hàng đi Hà Nội cuối tuần, gold P3. Trong cùng lần release đầy đủ:

- v1 trace **`6ac8db4eb5d62e90c5ed11acfa414d62`**: `priority=P2`, sai; `field_accuracy=2/3`.
- v2 trace **`4baa357a774962f2815034d8c9409bb1`**: `priority=P3`, đúng; cả ba field đúng, `field_accuracy=1`.

V2 sửa 5/6 lỗi priority của baseline. Ticket **T007 vẫn sai P2 thay vì gold P1**, tương ứng v1 trace `4a37294efb4ccc12a0ae66b67adc72de` và v2 trace `6c54fd1e6da7bb95778b33098886b032`. Vì vậy không kết luận v2 đúng 100%; không sửa bundle đã đăng ký để che lỗi còn lại.

**PR, CI và ảnh bằng chứng**

Nhánh `cp4-release-v2` được push lên repo cá nhân và mở PR #1 vào `main` của chính repo này: https://github.com/trandinhnhatminh1452/K5-Track2-DAY26-TranDinhNhatMinh-2A202604083-LLMOps-AgentOps-Release-Observability/pull/1. Repo là fork nên phải bấm bật Actions trước; sau đó workflow `eval-gate` chạy trên commit `fb13522` và **hoàn thành thành công** (chạy `pytest -q` rồi `run.py ci --candidate release/bundles/v2.yaml`). Ảnh check xanh: [cp4-pr-green.jpg](../../submission/evidence/cp4-pr-green.jpg).

![CP4 — PR #1 check eval-gate xanh](../../submission/evidence/cp4-pr-green.jpg)

**So sánh cùng ticket T022 trên Langfuse.** Hai ảnh cùng mở generation `triage`, tab Preview, input `ticket_id=T022` ("Cho tôi hỏi LogiX có nhận gửi hàng đi Hà Nội vào cuối tuần không?"), gold `priority=P3`. Ảnh chụp lúc release PROMOTED (18:57 GMT+7, `rel-5a000cc2f1`):

- v1 (tag `baseline`), trace `6ac8db4eb5d62e90c5ed11acfa414d62`: output **`priority=P2`** (sai), `field_accuracy=0,67`.

![CP4 — T022 trên v1: priority P2, sai](../../submission/evidence/cp4-trace-t022-v1.png)

- v2 (tag `candidate`), trace `4baa357a774962f2815034d8c9409bb1`: output **`priority=P3`** (đúng), `field_accuracy=1,00`.

![CP4 — T022 trên v2: priority P3, đúng](../../submission/evidence/cp4-trace-t022-v2.png)

Ảnh không hiển thị trường version, chỉ có tag `baseline`/`candidate` theo vai trò trong lần chạy gate; v1/v2 được xác định bằng trace id đối chiếu với `rel-5a000cc2f1-baseline.json` và `rel-5a000cc2f1-candidate.json`.

**Các file bằng chứng đã có**

- [Audit log do CLI sinh](../../release/audit_log.jsonl)
- [Registry hiện tại](../../release/registry.json)
- [Log PAUSED](../../submission/evidence/cp4-release-paused.log)
- [Log PROMOTED](../../submission/evidence/cp4-release-promoted.log)
- [Baseline của lần PAUSED](../../submission/reports/rel-c4701b5ff4-baseline.json), [candidate](../../submission/reports/rel-c4701b5ff4-candidate.json), [gate](../../submission/reports/rel-c4701b5ff4-gate.json)
- [Baseline của lần PROMOTED](../../submission/reports/rel-5a000cc2f1-baseline.json), [candidate](../../submission/reports/rel-5a000cc2f1-candidate.json), [gate](../../submission/reports/rel-5a000cc2f1-gate.json)
- [Export Langfuse](../../submission/evidence/cp4-langfuse-export.json)
- [Kiểm chứng release và so sánh metric/trace](../../submission/evidence/cp4-verification.json)

## 6. CP5 — Báo cáo sự cố hotfix

Tóm tắt: hotfix `v3-hotfix` (digest `sha256:a593ea775d5c2048`) đổi `temperature` từ 0,2 lên 1,0 mà commit message chỉ nói "câu trả lời tự nhiên hơn". Gate chặn vì `score_drop` 0,0667 > 0,02. Sau khi bị ép override, production chạy v3 khoảng 9 giây trong lab rồi rollback về v2.

**Timeline** (GMT+7, 12/12/2026; giờ lấy từ audit/log)

| Giờ | Sự kiện | Release id / bằng chứng |
|---|---|---|
| 19:2x | `make-fault` sinh `v3-hotfix.yaml` từ production v2; commit `e6ea345`, mở PR #2 | `eval-gate` đỏ, ảnh [cp5-pr-red.jpg](../../submission/evidence/cp5-pr-red.jpg) |
| 19:21:51 | `release --candidate v3-hotfix.yaml` → **BLOCKED**, production vẫn v2 | `rel-d2c3d0954a` |
| 19:22:10 | Sales ép: override `emergency-promotion-v1`, ticket INC-2604 → **OVERRIDE-PROMOTED**, production = v3 | `rel-34395da4a4` |
| 19:22:14 | `eval --label production` quan sát v3: score 86,7% | report `eval-v3-hotfix-a593ea77.json` |
| 19:22:19 | `rollback --to-version 2` → **rolled-back**, production = v2 | `rel-1832b34e51` |

![CP5 — PR #2 check eval-gate đỏ](../../submission/evidence/cp5-pr-red.jpg)

**Thay đổi trong hotfix (`diff` với v2).** Đã parse cả hai YAML: ngoài `description` và `commit_message` (không nằm trong digest), trường quyết định hành vi duy nhất khác là **`params.temperature`: 0,2 → 1,0**. Prompt và `tools` giống v2 (khác nhau chỉ ở định dạng/xuống dòng YAML). Model vẫn `logix-mini`. Commit message của đồng nghiệp không nhắc tới việc đổi temperature.

**Nguyên nhân gốc và chuỗi bằng chứng.** Temperature 1,0 làm output kém ổn định, ngược với mục tiêu "bớt máy móc". Report gate `rel-d2c3d0954a` (baseline = v2, candidate = v3, cùng 20 ticket, coverage 100%):

| Metric | v2 (baseline) | v3-hotfix |
|---|---:|---:|
| score | 93,3% | **86,7%** |
| category | 90% | 85% |
| priority | 95% | 90% |
| escalate | 95% | **85%** |

Bốn ticket đúng ở v2 nhưng sai ở v3 (trace trong report, candidate `candidate-91c30524`):

| Ticket | Biểu hiện ở v3 | Trace v2 | Trace v3 |
|---|---|---|---|
| T006 | `escalate` false → true, sai (gold false); ticket hoàn tiền 2.900.000 đồng | `bb2177a5b010380c68d2455f633f7bb7` | `a1df53d06ce552eadaa28ebb66c1e848` |
| T046 | `escalate` true → false, sai (gold true); khách VIP, giao trễ 7 ngày | `d1bba3b7addc81d1c082810354631f8c` | `4acd3e2c23e64e2f6460022f57d003d9` |
| T023 | `category` sai: `sai_dia_chi` → `hang_hong` | `77d5dcc1561e1dfa43cad26cbde85e79` | `483f93d2a8142d59d3893598d886feb2` |
| T050 | `priority` sai: P3 → P2 (câu hỏi gửi hàng cuối tuần) | `6a6fe33c25cf9f489b318a4280ce7b72` | `548f68228af49d73f69b7c2695717af2` |

Ảnh Langfuse của hai trace v3 (candidate `candidate-91c30524`, lần chạy 19:21:48 GMT+7 của release BLOCKED `rel-d2c3d0954a`; tag `candidate`):

- T006, trace `a1df53d06ce552eadaa28ebb66c1e848`: `escalate=true` trong khi gold là `false` (`field_accuracy=0,67`; v2 trả đúng `false`).

![CP5 — v3 T006: escalate true, sai](../../submission/evidence/cp5-trace-v3-t006.png)

- T046, trace `4acd3e2c23e64e2f6460022f57d003d9`: ticket khách VIP, giao trễ 7 ngày, `escalate=false` trong khi gold là `true` (`field_accuracy=0,67`; v2 trả đúng `true`). Cây span có thêm tool `lookup_order`.

![CP5 — v3 T046: escalate false, sai](../../submission/evidence/cp5-trace-v3-t046.png)

Check hỏng duy nhất: `score_drop` = 0,933333 − 0,866667 = **0,0667 > 0,02**. Các check còn lại đạt: json_valid 1,0 ≥ 0,95; tool_error 0,0 ≤ 0,05; p95 ratio 0,9947 ≤ 1,3; cost ratio 0,9895 ≤ 2,0. Trace trên Langfuse khi quan sát production sau override (run `eval-main-63b42591`, v3): T006 `d1a72e9102dbcd0274476e5fc12f1b3c`, T023 `3bd4397f74fcc6359a85ee1f83662491`, T046 `634467320e584ff6e1b52d1accbf2c48`, T050 `0dfe027786947febc10d93ec43cd7382`, tái hiện đúng các lỗi trên. Các trace id của lần quan sát production lấy từ report do CLI sinh; ảnh Langfuse ở trên là của hai trace trong lần chạy gate.

**Nếu policy chỉ có ngưỡng tuyệt đối.** Policy hiện chỉ có hai ngưỡng tuyệt đối là `json_valid_rate_min` 0,95 và `tool_error_rate_max` 0,05. v3 có JSON hợp lệ 100% và tool error 0% nên **cả hai đều đạt, lỗi sẽ không bị bắt**; latency và cost của v3 cũng còn thấp hơn v2. Chỉ `score_drop` so với baseline (v2) mới phát hiện được mất 6,7 điểm.

**Override.** Lệnh dùng đường có tên `emergency-promotion-v1`, reason "Sales yeu cau len ngay toi nay; gate FAIL score_drop 0.0667, chap nhan rui ro tam thoi, se rollback neu regression", ticket **INC-2604** (do tôi tự đặt). Cách kiểm soát đề xuất: chỉ cho dùng các đường override có tên trong policy; bắt buộc reason + ticket; mọi override ghi audit; thêm người duyệt khác với người yêu cầu (hiện CLI chưa có); override có hạn (vd 24h) và tự rollback nếu `eval` production sau đó vẫn FAIL; thông báo cho owner và đọc lại số liệu production ngay sau khi override.

**Rollback.** Lệnh: `python src/run.py rollback --to-version 2 --reason "<lý do>" --ticket INC-2604`. Thực thi mất khoảng **1,56 giây** (đo bằng `date`, trong [cp5-rollback.log](../../submission/evidence/cp5-rollback.log)). Cần có v2 đã đăng ký với digest bất biến, reason và ticket. Nhanh hơn rollback code vì chỉ chuyển con trỏ nhãn `production` về version đã được kiểm chứng; không phải revert/build/deploy lại, và bundle v2 vẫn nguyên đúng digest `sha256:73c54c42ca2def77`. Con số này là của lab (production là nhãn trong registry), không phải thời gian deploy thật.

**Phòng ngừa.** (1) Giữ `score_drop` so với baseline và thêm ngưỡng riêng cho `escalate`/field quan trọng, vì mức score tổng chỉ giảm 6,7 điểm nhưng escalate giảm 10 điểm. (2) Yêu cầu commit message mô tả mọi thay đổi tham số; CI in diff các trường pinned (`params`, `prompt`, `tools`) trong PR. (3) Giới hạn `temperature` tối đa trong policy cho bundle phân loại. (4) Override cần hai người và có hạn. (5) Chạy lại eval trên production ngay sau mọi promote/override.

**Link PR có check `eval-gate` đỏ:** https://github.com/trandinhnhatminh1452/K5-Track2-DAY26-TranDinhNhatMinh-2A202604083-LLMOps-AgentOps-Release-Observability/pull/2 (không merge).

**Bằng chứng CP5:** [log BLOCKED](../../submission/evidence/cp5-release-blocked.log), [log override](../../submission/evidence/cp5-release-override.log), [eval production sau override](../../submission/evidence/cp5-eval-production-after-override.log), [log rollback](../../submission/evidence/cp5-rollback.log), [status](../../submission/evidence/cp5-status.log), [audit](../../release/audit_log.jsonl), [bundle v3-hotfix](../../release/bundles/v3-hotfix.yaml), report `submission/reports/rel-d2c3d0954a-*.json` và `rel-34395da4a4-*.json`.

## 7. Bonus

**B1 — Canary sticky theo session** (`src/lab/canary.py`, `tests/test_my_canary.py`)

- `assign`: nếu session đã có assignment thì trả lại cohort cũ; nếu là session mới thì gán `canary` khi chưa abort và `bucket(session_id) < canary_percent`, ngược lại `stable`, rồi lưu lại. `abort` đặt `aborted=True`, đưa `canary_percent` về 0 và trả danh sách session đang ở `canary` theo thứ tự tăng dần để drain.
- Test tự viết (4 test cho canary, `pytest -q tests/test_my_canary.py` đạt 6 test cùng với 2 test PSI):
  1. Tăng 5% → 25% → 100% rồi giảm về 0%: session `stable` ở 5% (bucket trong 5–25) và session `canary` ở 5% (bucket dưới 5) đều giữ nguyên cohort.
  2. Ticket đóng (`end_session`) rồi mở lại cùng id là session mới, nên theo tỉ lệ hiện tại.
  3. `abort` trả đúng danh sách canary đã sắp xếp, session cũ vẫn giữ cohort khi drain, session mới sau abort luôn `stable` kể cả khi gọi `set_percent(100)`.
  4. `set_percent(101)` ném `ValueError`.
- Kiểm tra test có tác dụng: tôi tạm sửa `assign` để bốc thăm lại mỗi lượt (`if True:` thay cho `if session_id not in self.assignments:`); khi đó 2 test (số 1 và số 3) **fail**, sau đó hoàn tác về bản đúng và toàn bộ 100 test pass.
- **Vì sao hash ổn định theo session_id vẫn chưa đủ:** hash chỉ cho `bucket` cố định, nhưng quyết định `bucket < canary_percent` dùng tỉ lệ hiện tại. Session có bucket 10 là `stable` khi canary 5%, nhưng nếu lượt sau đánh giá lại khi tỉ lệ đã lên 25% thì thành `canary`, tức bundle đổi giữa hội thoại. Tương tự, khi giảm tỉ lệ hoặc abort, session canary đang mở sẽ bị đẩy về stable giữa chừng. Phải lưu cohort ngay lần gán đầu tiên và chỉ áp tỉ lệ mới cho session mới.

**B2 — Drift đầu vào** (`src/lab/drift.py`)

- `psi` tính tổng `(a_k − e_k) · ln(a_k / e_k)` trên hợp các key, mỗi tỉ lệ lấy `max(giá trị, eps)` với `eps=1e-4`, category thiếu coi là 0. Test: `psi(e, e) = 0`, PSI đối xứng khi hoán đổi hai phân phối, category mới xuất hiện cho PSI lớn hơn 0,2, và các mức `stable`/`watch`/`drift`.
- `python src/run.py drift` ([log](../../submission/evidence/b2-drift.log)): **PSI = 0,5244 → drift**. Phân phối category của 20 ticket tôi so với dữ liệu mùa cao điểm:

| Category | Của tôi | Cao điểm | Đóng góp PSI |
|---|---:|---:|---:|
| giao_tre | 30,0% | 57,5% | 0,179 |
| hang_hong | 25,0% | 5,0% | 0,322 |
| sai_dia_chi | 20,0% | 17,5% | 0,003 |
| hoan_tien | 10,0% | 10,0% | 0 |
| khac | 15,0% | 10,0% | 0,020 |

- `python src/run.py eval --label production --dataset peak --out submission/reports/eval-v2-peak.json` ([log](../../submission/evidence/b2-eval-peak.log), dataset `ds-aa7f4e3d90`, cùng bundle v2 `sha256:73c54c42ca2def77`). So với lần eval 20 ticket của tôi (release `rel-5a000cc2f1`):

| Metric (v2, bundle không đổi) | Dữ liệu của tôi | Dữ liệu cao điểm |
|---|---:|---:|
| score | 93,3% | **85,0%** |
| category | 90% | **75%** |
| priority | 95% | 90% |
| escalate | 95% | 90% |
| JSON hợp lệ | 100% | 95% |

- **Drift có làm metric production đổi dù bundle không đổi:** có. Score giảm 8,3 điểm phần trăm, chủ yếu do category giảm 15 điểm. Nếu dùng gate hiện tại (`score_drop ≤ 0,02`) để so với baseline thì mức giảm này sẽ báo FAIL, nhưng lỗi không nằm ở bundle mà ở đầu vào; hai tập ticket khác nhau và mỗi tập chỉ 20 mẫu nên chênh lệch có thể cũng chứa nhiễu lấy mẫu. Vì vậy chỉ coi đây là dấu hiệu, không phải kết luận.
- **Ngưỡng cảnh báo đề xuất:** giữ quy ước `PSI < 0,1` ổn định, `0,1–0,2` theo dõi, `> 0,2` drift. Để tránh báo động giả: (1) chỉ tính PSI khi cửa sổ có đủ mẫu (ví dụ ≥ 200 ticket) vì với 20 mẫu PSI rất nhiễu; (2) chỉ báo động khi vượt ngưỡng ở ≥ 3 cửa sổ liên tiếp, mức `watch` chỉ ghi nhận; (3) chỉ gọi người trực khi PSI > 0,2 **và** metric chất lượng giảm (ví dụ score hoặc category accuracy giảm quá ngưỡng so với baseline cùng điều kiện), còn PSI cao nhưng metric ổn thì chỉ tạo ticket theo dõi; (4) với mùa cao điểm đã biết trước, thay baseline phân phối bằng baseline mùa cao điểm của năm trước.

## 8. Khó khăn và cách xử lý

- CP1: lần chạy 16:19:18 ngày 12/12/2026 (GMT+7) với `gemini-3.5-flash` gặp `503 UNAVAILABLE`: model đang quá tải. Đã kiểm tra danh sách model bằng API của Google, thử `gemini-3.1-flash-lite` thành công và cập nhật `GEMINI_MODEL` trong `.env`. Hai lượt chạy và stack trace lỗi đã che key nằm trong `submission/evidence/cp1-run.log`.
- CP4/CP5, GitHub Actions không chạy trên repo fork: PR #1 mở xong nhưng tab Checks báo "no checks". Nguyên nhân là fork tắt workflow mặc định. Tôi bật Actions ở tab Actions rồi đẩy thêm commit `fb13522` để kích hoạt; `eval-gate` chạy thành công trên commit đó.
- CP4, trang tạo PR mặc định trỏ vào repo gốc của lớp (VinUni-AI20k) thay vì repo cá nhân. Tôi đổi base sang `main` của repo cá nhân trước khi tạo PR để không gửi gì vào repo của người khác.
- CP4, lần push đầu bị bộ duyệt tự động từ chối vì repo công khai và chứa họ tên, MSSV, trace. Tôi xác nhận phạm vi dữ liệu (không có `.env`, không có key; nội dung ticket là dữ liệu mô phỏng) rồi mới push.
- CP5, PR #2 đỏ không được merge nhưng đề bài lại chấm theo `main` và cần `v3-hotfix.yaml` ở đó. Tôi giữ PR #2 ở trạng thái chưa merge để ảnh check đỏ còn nguyên, và đưa bằng chứng lên `main` bằng cách đẩy nhánh trực tiếp.
- Windows: in tiếng Việt ra console bị `UnicodeEncodeError` (bảng mã cp1258), nên khi chạy script ghi log tôi đặt `PYTHONUTF8=1` và `PYTHONIOENCODING=utf-8`.

## 9. Tự đánh giá

- Điểm tự chấm theo `RUBRIC.md` (ước lượng; test ẩn và việc chạy lại report do coach chấm nên tôi không biết trước kết quả):

| Tiêu chí | Tự chấm | Cơ sở và rủi ro |
|---|---:|---|
| C1 — Trace ADK | 10/10 | Đủ 4 ảnh trace đúng yêu cầu; giải thích `run_async` dẫn trace `da44eba1…ef0b`. |
| C2 — Release unit, baseline | 15/15 | 11 test digest pass; baseline v1 có trace; field yếu nhất là `priority` (14/20), có 2 trace T007/T022; đã thử sửa v1 và hoàn tác. |
| C3 — Eval gate | 23/25 | 49 test gate pass cục bộ (3 công khai, 46 tự viết); có lần INCONCLUSIVE (n=10) và FAIL (temperature 0,9). Trừ 2 điểm dự phòng vì chưa biết test ẩn ở các trường hợp biên. |
| C4 — Candidate, phát hành | 20/20 | v2 PASS gate; priority 70% → 95%; audit `paused` rồi `promoted`; PR #1 check xanh; ảnh T022 v1/v2. Còn lỗi T007 chưa sửa, đã ghi rõ. |
| C5 — Sự cố hotfix | 20/20 | BLOCKED, PR #2 đỏ, override có reason + ticket INC-2604, rollback về v2, trả lời câu ngưỡng tuyệt đối bằng số, nguyên nhân gốc dẫn diff + check hỏng + 4 trace. Lần `eval --label production` sau override có log và trace id. |
| C6 — Báo cáo và nộp bài | 8/10 | Đủ file theo SUBMISSION, trace dẫn kèm ảnh và trace id. Trừ 2 điểm vì trace chỉ có ảnh chụp, chưa bật chia sẻ công khai. |
| **Tổng điểm chính** | **96/100** | |
| Bonus B1, B2 | 10/10 | `canary.py` và `drift.py` đã cài; 6 test của tôi pass (và test B1 fail khi `assign` bốc thăm lại); có log `drift` và report `eval --dataset peak`. Điểm này phụ thuộc test ẩn nên chỉ là ước lượng. |

- Điều học được nhiều nhất: gate phải so với baseline, không chỉ so với ngưỡng tuyệt đối. Hotfix của đồng nghiệp đổi `temperature` 0,2 → 1,0 nhưng vẫn có JSON hợp lệ 100%, tool error 0%, latency và cost còn giảm nhẹ, nên mọi ngưỡng tuyệt đối đều đạt; chỉ `score_drop` 0,0667 (93,3% → 86,7%) mới chặn được. Tôi cũng rút ra ba điều khác: (1) INCONCLUSIVE là "chưa đủ bằng chứng" nên không được coi là PASS, như lần `--judge-timeout 0.3` chỉ chấm 14/20 ticket (coverage 70%); (2) digest bất biến làm rollback chỉ còn là chuyển nhãn `production` về v2 (khoảng 1,56 giây trong lab) thay vì build và deploy lại code; (3) override tuy cần thiết khi bị ép nhưng phải có tên, lý do, ticket, dấu vết audit và bước quan sát production ngay sau đó, vì chính lần override của tôi đã đưa regression lên production trước khi rollback. Một bài học nhỏ khác là chỉ nhìn metric tổng có thể che lỗi: v2 đạt 93,3% nhưng T007 vẫn sai priority, nên phải đọc trace từng ticket.

## 10. Tài liệu tham khảo

- Tài liệu đã dùng: `CHECKPOINTS.md`, `RULES.md`; [Langfuse Google ADK integration](https://langfuse.com/integrations/frameworks/google-adk); [ADK workflow routes](https://adk.dev/graphs/routes/).
- Công cụ AI đã dùng, dùng cho phần nào: Codex hỗ trợ hoàn thành TODO 2–7 của CP1, xử lý lỗi 503 bằng model nhẹ hơn, chạy ví dụ, kiểm tra trace/score qua API và tổng hợp bằng chứng. Với CP2, Codex hỗ trợ cài digest, viết test bổ sung, chạy baseline có trace, thử và hoàn tác thay đổi v1, đối chiếu dữ liệu Langfuse và phân tích lỗi priority. Với CP3, Codex hỗ trợ cài eval gate, viết test điều kiện biên, tạo bundle thử nghiệm, chạy hai lần gate và đối chiếu trace/score. Với bonus B1/B2, Claude Code hỗ trợ cài `assign`, `abort`, `psi`, viết test và chạy `drift`, `eval --dataset peak`. Với CP5, Claude Code hỗ trợ chạy make-fault, release/override/rollback, tạo PR, so sánh trace và viết báo cáo sự cố. Với CP4, Codex hỗ trợ cài quyết định release/audit, test, thiết kế prompt v2 và chạy phát hành có trace; dùng mẫu mô tả PR từ skill `mattpocock-skills:pr`. 