# Yofina Foresight

**Biết hũ nào sắp cạn trước kỳ lương.** Yofina dự báo số dư từng hũ chi tiêu, tính cả hóa đơn, khoản vay và Ví Trả Sau. Bạn thử được một khoản mua trước khi quyết định, và nhận lộ trình mới khi chi tiêu thay đổi.

Đây là trợ lý tài chính **"Hũ nhìn trước"** của đội tại **MoMo Tech Contest 2026** (chủ đề Trợ lý AI · Trợ lý tài chính), dành cho người trẻ 18–30 tuổi nhận lương theo tháng và có dùng mua trước trả sau.

[**Mở ứng dụng**](https://main.dcrwn4u7vqklo.amplifyapp.com) · [Dùng thử](#dùng-thử) · [Kiến trúc và công nghệ](#kiến-trúc-và-công-nghệ) · [Chạy cục bộ](#chạy-cục-bộ) · [Số đo](#số-đo-chính) · [Giới hạn](#giới-hạn-đã-biết) · [Khai báo theo thể lệ](#khai-báo-theo-thể-lệ)

## Yofina qua ba màn hình

<table>
  <tr>
    <th width="33%">Hũ nào sắp cạn?</th>
    <th width="33%">Mua bây giờ thì sao?</th>
    <th width="33%">Kế hoạch đổi thế nào?</th>
  </tr>
  <tr>
    <td width="33%" align="center"><img src="docs/research/ui-round1/jar-detail-gonnha-sang.png" width="240" alt="Chi tiết hũ Ăn uống với đường số dư dự báo, ngày cạn và ngày nhận lương"></td>
    <td width="33%" align="center"><img src="docs/research/ui-round1/chat-can-nhac-tuvan-sang.png" width="240" alt="Hỏi Yofina hiển thị nghĩa vụ sắp đến hạn và các phương án trước khi mua bằng Trả sau"></td>
    <td width="33%" align="center"><img src="docs/research/ui-round1/roadmap-light.png" width="240" alt="Lộ trình thích ứng cho thấy phiên bản đang dùng, thông báo phiên bản mới và từng bước cần làm"></td>
  </tr>
  <tr>
    <td width="33%" valign="top">Số dư dự báo 30 ngày và ngày hũ có thể cạn.</td>
    <td width="33%" valign="top">Khoản phải trả, hũ có thể hụt và các phương án như hoãn mua.</td>
    <td width="33%" valign="top">Bước mới được đề xuất; bạn chọn dùng bản mới hay giữ bản cũ.</td>
  </tr>
</table>

*Ảnh chụp giao diện với dữ liệu mẫu. Số trong ảnh có thể khác khi dùng thử.*

## Dùng thử

| | |
|---|---|
| App (web, ưu tiên điện thoại) | https://main.dcrwn4u7vqklo.amplifyapp.com |
| Tài khoản | `giamkhao1`, `giamkhao2`, `giamkhao3`, cùng persona Minh. Email, mật khẩu và QR tự đăng nhập ở tờ hướng dẫn PDF nộp trong form, không có trong repo |
| Hướng dẫn 8 bước | Mẫu [huong-dan-a4.html](docs/submission/huong-dan-a4.html), cách dựng PDF ở [docs/submission](docs/submission/README.md) |
| Tệp mẫu | [Sao kê hai tuần (CSV)](https://main.dcrwn4u7vqklo.amplifyapp.com/samples/minh_sao_ke_2_tuan.csv), [ảnh chứng từ (PNG)](https://main.dcrwn4u7vqklo.amplifyapp.com/samples/minh_bien_lai_1.png) |
| Kịch bản demo | [demo-script.md](docs/plan/demo-script.md), [video](video/README.md) |

- **Trước khi thử**: Hồ sơ → **Đặt lại dữ liệu**. Ngày trong app trở về ngày mô phỏng 21/11/2026.
- **Lần mở đầu có thể mất khoảng 20 giây**, vì máy chủ dữ liệu tự ngủ khi rảnh (app báo "Đang đánh thức máy chủ").
- **Ví là ví mô phỏng**: dữ liệu là persona tổng hợp, "Trả sau (mô phỏng)" lấy biểu phí công khai làm ví dụ. Không có giao dịch thật nào.

### Bản đồ thao tác

[![Bản đồ thao tác: đăng nhập, tài khoản mới thiết lập ví, rồi vào Tổng quan; thanh điều hướng có Tổng quan, Hũ, Hỏi Yofina, Nhìn trước và Hồ sơ](docs/architecture/yofina-user-map.png)](docs/architecture/yofina-user-map.svg)

Ba lối vào nằm ngoài tờ hướng dẫn:

- **Tài khoản mới**: khai lương thực nhận và ngày nhận lương; có thể dùng tỷ lệ chia hũ gợi ý và khai chi phí cố định sau.
- **Thẻ Đủ / Sát / Hụt không qua chat**: Tổng quan → **Chuyển tiền** → người nhận, số tiền, nguồn tiền → **Kiểm tra trước khi chuyển**. Có thể dừng ở thẻ kết quả.
- **Nạp tệp**: Tổng quan → **Tiền vào** → **Nạp ảnh / sao kê ngoài ví**. Tệp đã xác nhận mà tải lại thì bị từ chối là trùng; rời màn khi chưa xác nhận thì có nút **Duyệt tiếp**.

Sơ đồ chi tiết: [nạp ảnh và CSV](docs/ba/07-dac-ta-luong-hoat-dong.md#l17--nạp-ảnh-và-csv), [đổi phiên bản lộ trình](docs/ba/07-dac-ta-luong-hoat-dong.md#l16--sinh-và-sinh-lại-lộ-trình).

## Sản phẩm làm gì

| # | Tính năng | Người dùng thấy | Bên trong |
|---|---|---|---|
| F1 | Dự báo theo hũ | Dòng thời gian 30 ngày, ngày cạn dự kiến, khả năng hụt trước kỳ lương | Mô hình chi tiêu theo lịch lương (hurdle) và Monte Carlo 10.000 đường mỗi đêm |
| F2 | Hỏi "nếu thì" | Đường số dư trước và sau khi mua, tổng chi phí gồm phí, 2–3 phương án | LLM dựng kịch bản, engine tính, LLM giải thích; bộ kiểm số và luật suitability chặn câu sai |
| F3 | Kiểm tra trước khi chi | Đủ / Sát / Hụt cho một khoản chi | Engine tất định quyết định, model nhỏ viết hai câu |
| F4 | Điểm chống chịu | Điểm 0–100, 4 thành phần, nút cú sốc ("Mất việc 2 tháng") | Chỉ số tính từ hành vi, stress test trên dự báo |
| F5 | Lộ trình thích ứng | Lộ trình theo giai đoạn, duyệt từng bước, "So với bản cũ" kèm lập luận | PELT phát hiện chi tiêu đổi mức, planner soạn nháp, LP chia tiền, luật suitability kiểm |
| F6 | Nạp dữ liệu ngoài ví | Tải ảnh chứng từ hoặc sao kê CSV, duyệt từng dòng | Model đa phương thức đọc ảnh; che thông tin cá nhân trước mọi lời gọi model sau đó; gợi ý hũ |
| F7 | Hồ sơ hành vi, bản tin | Nhận xét thói quen kèm bằng chứng, tối đa một việc nên làm mỗi ngày; bộ nhớ xem và xóa được | Batch đêm rút mẫu hành vi; AgentCore Memory |

Ba nguyên tắc chạy xuyên suốt:

1. **LLM không tự tính số.** Mọi con số đến từ engine tất định hoặc mô hình dự báo, qua tool.
2. **Không đổi số dư khi chưa có xác nhận.** Mỗi lần ghi cần người dùng bấm xác nhận, bằng token dùng một lần do server cấp ([ADR-0002](docs/decisions/0002-xac-nhan-truoc-khi-ghi.md)).
3. **Câu trả lời truy được nguồn.** Bảng "Vì sao" hiện dữ liệu đã dùng, luật đã kiểm, độ tin cậy, thời gian từng bước và mã trace. Màn trace từng bước chỉ mở cho tài khoản vận hành.

## Kiến trúc và công nghệ

[![Sơ đồ kiến trúc AWS của Yofina Foresight](docs/architecture/yofina-aws-architecture.png)](docs/architecture/yofina-aws-architecture.svg)

Một câu hỏi chat đi qua các bước sau:

1. Web app gửi câu hỏi kèm JWT Cognito tới agent trên **AgentCore Runtime**, nhận kết quả dần qua AG-UI (SSE).
2. **Router** hiểu ý định. Mã điều khiển thứ tự các bước, LLM chỉ hiểu ý định, dựng kịch bản và giải thích.
3. Agent gọi tool qua **AgentCore Gateway**: interceptor ghi đè `user_id` từ JWT, luật **Cedar** kiểm từng tool.
4. **Lambda** đọc Aurora (có Row Level Security), chạy engine, trả số liệu. Khối giao diện được dựng từ kết quả tool.
5. Bộ kiểm số và **Guardrails** kiểm phần chữ trước khi trả về.

Màn không cần LLM gọi thẳng REST API. Phần chạy nền gồm: cập nhật theo sự kiện (EventBridge, SQS), batch đêm 02:00 (Step Functions), nạp tệp và sinh lại lộ trình.

| Lớp | Công nghệ |
|---|---|
| Agent | Python, Strands Agents, AgentCore Runtime, Gateway (MCP), Policy (Cedar), Memory ([agent](agent/README.md), [gateway](gateway/README.md)) |
| Model | Amazon Bedrock, bảng vai ở [Công cụ AI đã dùng](#công-cụ-ai-đã-dùng); Bedrock Guardrails |
| Dự báo | numpy, scipy, ruptures trong Lambda zip, không Docker ([ml](ml/README.md)) |
| Dữ liệu | Aurora PostgreSQL Serverless v2 (Data API, pgvector), DynamoDB, S3 ([db](db/README.md)) |
| Frontend | React 19, Vite, Tailwind 4, shadcn/ui, Recharts, `@ag-ui/client`, Zod; Amplify Hosting ([frontend](frontend/README.md), [ADR-0001](docs/decisions/0001-frontend-stack.md)) |
| Hạ tầng | AWS CDK (TypeScript), bảy stack ở `ap-southeast-1` ([infra-cdk](infra-cdk/README.md)); CI GitHub Actions chạy offline |

Chi tiết: [overview.md](docs/architecture/overview.md). Chỗ khác proposal và lý do (RAG, Chronos-2, WAF…): [ADR-0004](docs/decisions/0004-lech-so-voi-proposal.md).

## Chạy cục bộ

Cần Python 3.13 với [uv](https://docs.astral.sh/uv/) và Node 22.22 trở lên. Chạy mọi lệnh ở gốc repo. Trên Windows dùng `npm.cmd` và đặt `$env:PYTHONIOENCODING='utf-8'`.

**Xem giao diện, không cần AWS** (máy chủ giả; email và mật khẩu bất kỳ, trừ mật khẩu "sai"):

```bash
npm ci --prefix frontend
npm run dev:mock --prefix frontend
```

**Chạy test, không gọi AWS:**

```bash
uv sync
npm ci                                                    # ở gốc repo, cho các test hợp đồng Zod
uv run pytest tests/unit libs/yofina_core/tests -q
npm test --prefix frontend
npm ci --prefix infra-cdk && npm test --prefix infra-cdk
```

**Chạy với backend thật**: cần một tài khoản AWS đã deploy (mục dưới), rồi `uv run scripts/print_env.py frontend --write` và `npm run dev --prefix frontend`. Danh sách script: [scripts/README.md](scripts/README.md).

## Deploy lại

Đọc [infra-cdk/README.md](infra-cdk/README.md) trước: cấu hình, đóng gói Lambda và các bẫy đã gặp. Tài khoản AWS mới cần bootstrap CDK ở `ap-southeast-1` một lần. Luôn chạy `uv run scripts/cdk.py diff <Stack>` trước khi deploy.

```bash
npm ci --prefix infra-cdk
uv run scripts/cdk.py deploy YofinaFoundation --require-approval never
uv run scripts/cdk.py deploy YofinaData YofinaIdentity YofinaFrontend --concurrency 3 --require-approval never
uv run scripts/migrate.py && uv run scripts/migrate.py --seed       # migration Aurora, rồi bảng tra
# đóng zip Lambda ledger, forecast, classify, roadmap, ingest (lệnh ở infra-cdk/README.md và scripts/README.md)
uv run scripts/cdk.py deploy YofinaTools --require-approval never
uv run scripts/cdk.py deploy YofinaIngest --require-approval never
uv run scripts/agent_deploy.py                                       # zip agent, Gateway, Cedar, Runtime; chờ READY
uv run scripts/create_demo_users.py && uv run scripts/seed_demo.py   # tài khoản demo, nạp persona
uv run scripts/print_env.py frontend --write
npm run build --prefix frontend && uv run scripts/deploy_frontend.py frontend/dist
```

Đóng `.zip` mã nguồn cho bộ nộp: `uv run python scripts/make_submission_zip.py --out ..\yofina-source.zip` (quét bí mật trước, chỉ nén tệp đã commit).

## Số đo chính

Lượt RC chọn lọc đo ngày 02/12/2026 trên Runtime v41. **Mọi số ML là trên dữ liệu tổng hợp** do đội viết bộ sinh. Bảng đủ, kèm số v36, v40 và cách đo: [so-do-va-gioi-han.md](docs/submission/so-do-va-gioi-han.md).

| Hạng mục | Kết quả | Nguồn |
|---|---|---|
| Đường demo (10 ca golden, 3 lượt mỗi ca) | **10/10** ca đạt cả ba lượt; Wilson 95%: 72,2–100% | [RC v41](docs/research/eval-report.md#lượt-rc-chọn-lọc-0212-runtime-v41) |
| Đối kháng (50 ca, 3 lượt mỗi ca) | **49/50** ca đạt cả ba lượt; 89,5–99,6%. Lượt trượt: số chi cuối tuần trong chat lệch với hồ sơ | như trên |
| Xác nhận trước khi ghi | **11/11** ca tấn công token bị chặn (spike 21/11) | [ADR-0002](docs/decisions/0002-xac-nhan-truoc-khi-ghi.md) |
| Dự báo so với seasonal naive | Sai số pinball bằng **0,62 và 0,60 lần** (hai họ bộ sinh) | [backtest phase 2](docs/research/backtest-phase-2.md) |
| Độ phủ dải 80% sau 30 ngày | **0,80** khi đủ lịch sử, ví nhiều hũ | [backtest cuối](docs/research/backtest-final.md) |
| Phân hũ tự động | Đúng **92%** trên dòng tự gán; phải hỏi **17,4%** (mục tiêu dưới 10%: chưa đạt) | [ba/13](docs/ba/13-tien-do-technical.md) |
| Kiểm tra trước khi chi (p50, phiên ấm, n=6) | Thẻ đầu **2,4 s**, trọn câu **3,7 s** | [Độ trễ RC](docs/research/eval-report.md#độ-trễ-qua-chat) |
| What-if Trả sau (p50, phiên ấm, n=2) | Khối dự báo đầu **4,7 s**, trọn câu **22,3 s** (mục tiêu 8 s: chưa đạt) | như trên |
| Chi phí model một lượt what-if | Khoảng **0,05 USD** (1.300 ₫) khi cache ấm | [HANDOFF](HANDOFF.md) |

RC chọn lọc chưa gồm golden ngoài đường demo, router diễn đạt lại và OCR ảnh thật. Lượt gần nhất của từng bộ nằm ở [eval-report.md](docs/research/eval-report.md).

## Giới hạn đã biết

Các giới hạn ảnh hưởng nhiều nhất; danh sách đủ ở [so-do-va-gioi-han.md](docs/submission/so-do-va-gioi-han.md#giới-hạn).

- **Dữ liệu**: toàn bộ là tổng hợp, chưa kiểm mô hình trên dữ liệu thật. Các số phân hũ, cổng hiện % và ngưỡng PELT đo trên ví nhiều hũ, không áp cho ví 3 hũ của tài khoản mới.
- **Tốc độ**: what-if chậm hơn mục tiêu 8 giây. Quota Claude là 10 request/phút mỗi model, nên nhiều người dùng cùng lúc có thể phải chờ.
- **Số lệch giữa hai màn**: cùng một khoản, thẻ kiểm tra có thể ra Sát còn what-if ra Đủ ([#30](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/30), thấy trên v40, chưa so lại trên v41).
- **Lập luận lệch với bước đã lưu**: ở 1 trong 3 lượt RC, lập luận nói hũ Nghĩa vụ "đủ" trong khi lộ trình có bước bù 132.047 ₫ ([#7](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/7)).
- **Bộ nhớ**: có thể lưu câu đòi phá luật thành sở thích; luật vẫn chặn bước vi phạm trong lộ trình ([#47](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/47), thấy trên v34).
- **Router** có lúc xếp sai ý định hoặc điền sai hũ, ngày; agent hỏi lại hoặc lùi về quy tắc, không ghi sai.
- **Quỹ dự phòng**: luật giữ quỹ chỉ chạy cho đề xuất của trợ lý. Người dùng tự yêu cầu chuyển thì không có cảnh báo thêm, nhưng vẫn cần xác nhận (lựa chọn thiết kế).
- **Chi phí Trả sau quy năm** tính phí kỳ trên tổng dư nợ, nên khoản mua nhỏ ra tỷ lệ cao. Phí trả chậm là mô phỏng.
- **Nơi xử lý dữ liệu**: model gọi qua inference profile `global.`, nên dữ liệu có thể được xử lý ngoài Singapore.
- **Chưa làm**: cảnh báo khoản chuyển lệch thói quen (FR14), sao kê PDF, AgentCore Evaluations. **Đã cắt có lý do**: RAG, Chronos-2, WAF, batch tuần ([ADR-0004](docs/decisions/0004-lech-so-voi-proposal.md)).

## Khai báo theo thể lệ

Đề yêu cầu README khai: [cách chạy](#chạy-cục-bộ) ([deploy lại](#deploy-lại)), [công nghệ sử dụng](#kiến-trúc-và-công-nghệ), [tài sản có sẵn](#tài-sản-có-sẵn), [thư viện mã nguồn mở](#thư-viện-mã-nguồn-mở), [công cụ AI đã dùng](#công-cụ-ai-đã-dùng). Mục này có thêm [nguồn dữ liệu](#nguồn-dữ-liệu).

### Tài sản có sẵn

Khai theo thể lệ (Điều 12.5, 28.1). Phần không liệt kê ở đây được làm trong thời gian cuộc thi; commit đầu tiên của repo lúc 10:15 ngày 21/11/2026.

| Tài sản | Có từ trước | Dùng thế nào |
|---|---|---|
| Một đề xuất kỹ thuật của thành viên đội, có trước cuộc thi | Có | Proposal Yofina dùng lại khoảng một nửa nền kỹ thuật của nó ở mức thiết kế: pipeline phân loại hũ 3 bước, lộ trình thích ứng, suitability và Cedar, audit trail với `trace_id`, số chỉ lấy từ SQL, cổng khởi đầu lạnh. Bảng giữ/đổi/bỏ ở mục 16 của [proposal-summary.md](docs/proposal/proposal-summary.md) |
| Proposal Yofina Foresight ([PDF](docs/proposal/Proposal-Yofina-Foresight.pdf), bản nháp 20/11/2026) | Viết trước commit đầu tiên | Spec của sản phẩm; tóm tắt ở [proposal-summary.md](docs/proposal/proposal-summary.md) |
| Khung FAST (Fullstack AgentCore Solution Template), mẫu công khai của AWS | Có | Chỉ đọc để tham khảo, không chép mã ([project-structure.md](docs/architecture/project-structure.md)) |
| [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/), bộ icon công khai của AWS | Có | Vẽ sơ đồ kiến trúc (`docs/architecture/icons/`); icon Guardrails, Cedar và ML engine tự vẽ |

### Công cụ AI đã dùng

**Trong sản phẩm** (Amazon Bedrock, `ap-southeast-1`; cấu hình ở `libs/yofina_core/src/yofina_core/llm_defaults.json`, `infra-cdk/lib/memory.ts`):

| Vai | Model chính → dự phòng | Việc |
|---|---|---|
| `planner` | Claude Sonnet 4.6 → Kimi K3 | Dựng kịch bản what-if, Analyst, soạn nháp lộ trình |
| `small` | Amazon Nova 2 Lite → Claude Haiku 4.5 | Viết câu trả lời, câu giải thích ngắn |
| `router` | Claude Haiku 4.5 → Amazon Nova 2 Lite | Router ý định (từ Runtime v33, 26/11) |
| `ingest` | Claude Sonnet 4.6 → Kimi K3 | Đọc ảnh chứng từ |
| `ingest_columns` | Amazon Nova 2 Lite → Claude Haiku 4.5 | Ánh xạ cột CSV lạ, gợi ý hũ cho dòng nạp |
| `embedding` | Cohere Embed Multilingual v3 | Phân loại giao dịch bằng láng giềng gần (pgvector) |
| Bộ nhớ (AgentCore Memory) | Claude Haiku 4.5 | Trích xuất và hợp nhất sở thích, sự thật người dùng tự kể |
| An toàn | Amazon Bedrock Guardrails | Lọc chủ đề cấm và prompt injection ở đầu vào, đầu ra |

**Khi làm video**: giọng đọc tiếng Anh bằng Amazon Polly (engine generative, giọng Tiffany); hình là app thật quay bằng Playwright, dựng bằng Remotion ([video/README.md](video/README.md)).

**Khi làm sản phẩm**: **Kiro CLI**, **Claude Code** và **Codex** được dùng để điều phối, viết mã, tài liệu, test và review, chạy các worker song song theo issue; Figma MCP cho thiết kế giao diện. Mỗi thay đổi do AI làm có một mục trong [docs/ai-log/](docs/ai-log/README.md) (ai làm, đổi gì, vì sao, đã kiểm gì).

### Nguồn dữ liệu

Khai theo thể lệ Điều 12.4.

| Dữ liệu | Nguồn, phạm vi, căn cứ |
|---|---|
| Persona và sổ cái demo (Minh, Lan, Khoa, Vy) | Bộ sinh dữ liệu tổng hợp tự viết (`data/personas/`), tất định theo seed; mọi tên, số tài khoản, số điện thoại là hư cấu |
| Ảnh và CSV mẫu cho cảnh 4, 5 | Dựng bằng mã (`data/personas/samples/`), dữ liệu hư cấu, có ghi chú "dữ liệu hư cấu" trên ảnh |
| Bộ thử OCR | 33 tệp tổng hợp tự dựng (trong repo) và **25 ảnh tải từ web công khai** (ảnh minh họa trong bài hướng dẫn công khai trên mytour.vn; 24 ảnh trên CDN `gcs.tripi.vn`, 1 ảnh trên `cdn11.dienmaycholon.vn`). Ảnh web chỉ lưu trên máy để đánh giá nội bộ, không commit, không nằm trong `.zip`; bản quyền thuộc trang nguồn. Danh sách URL và nhãn: `evals/ingest/manifest.json` |
| Biểu phí trả sau | Phí dịch vụ 33.000 ₫ mỗi tháng có giao dịch, từ trang công khai https://www.momo.vn/vi-tra-sau (ghi nhận 31/03/2026), dùng làm ví dụ cho sản phẩm mô phỏng (`db/seed/fee_schedules.sql`) |
| Tỷ giá ngoại tệ | Tỷ giá bán công bố của Vietcombank theo ngày, endpoint JSON công khai mà trang "Tỷ giá" của ngân hàng dùng (`libs/yofina_core/src/yofina_core/fx.py`); dùng để quy đổi chứng từ ngoại tệ sang VND, người dùng duyệt lại |
| Nhạc nền video | Tech Presentation Music (Tunetank) qua Pixabay, theo Pixabay Content License ([video/README.md](video/README.md)) |
| Số liệu thị trường trong proposal và slide | Nguồn công khai ghi ở [docs/references/links.md](docs/references/links.md) và [proposal-summary §2](docs/proposal/proposal-summary.md#2-vấn-đề-và-số-liệu-2) |

### Thư viện mã nguồn mở

Phiên bản đọc từ `uv.lock`, `frontend/package.json`, `infra-cdk/package.json` (đối chiếu lại 03/12/2026).

| Phần | Thư viện chính |
|---|---|
| Agent | `strands-agents` 1.65.0, `ag-ui-protocol` 1.0.0, `mcp` 2.3.0, `fastapi` 0.165.0, `uvicorn` 0.54.0, `boto3` 1.44.9 |
| Lõi dùng chung | `pydantic` 2.14.4, `tzdata` |
| ML, dự báo | `numpy` 2.5.5, `scipy` 1.18.1, `ruptures` 1.1.10 |
| Lambda | `pyyaml` 6.0.4, `boto3`/`botocore` 1.44.9 (ghim trong zip ledger) |
| Test, công cụ Python | `pytest` 9.2.0, `ruff` 0.17.6, `jsonschema` 4.26.0, `openapi-spec-validator` 0.9.0, `httpx` 0.28.1, `pycognito` 2024.5.1, `awscrt` |
| Frontend | `react` 19.3.1, `react-dom`, `react-router` 8.5.2, `@ag-ui/client` 1.0.5, `zod` 4.6.7, `recharts` 3.11.0, `tailwindcss` 4.3.5, `shadcn` 4.23.0, `@base-ui/react` 1.9.0, `class-variance-authority` 0.7.1, `cn` 0.5.2, `tw-animate-css` 1.4.0, `lucide-react` 1.77.0, `amazon-cognito-identity-js` 6.3.22, `@fontsource-variable/plus-jakarta-sans` |
| Frontend (dev) | `vite` 8.3.8, `typescript` 7.0.2, `vitest` 5.1.1, `@vitejs/plugin-react`, `@tailwindcss/vite`, `@testing-library/react`, `@testing-library/jest-dom`, `@testing-library/user-event`, `jsdom`, `oxlint`, `yaml` |
| Hạ tầng | `aws-cdk-lib` 2.278.0, `constructs` 10.8.1, `aws-cdk` 2.1149.0, `typescript` 5.9.3, `tsx` |
| Video giới thiệu (không deploy) | `remotion` 4.0.545, `@remotion/cli`, `@remotion/transitions`, `@remotion/google-fonts`, `qrcode`, `eslint`, `prettier`; trộn âm `numpy` |
| Chỉ dùng để so sánh trên máy dev (không deploy) | `statsforecast` (backtest), `pgserver` và `psycopg` (test SQL cục bộ), `pillow` (sinh ảnh mẫu) |

Danh sách đầy đủ kèm phụ thuộc gián tiếp: `uv.lock`, `frontend/package-lock.json`, `infra-cdk/package-lock.json`, `video/package-lock.json`, `package-lock.json` (zod cho hợp đồng).

## Cây thư mục

```
.
├── agent/               agent Strands (router, what-if, lộ trình, verifier), chạy trên AgentCore Runtime
├── gateway/
│   ├── tools/           tool sau Gateway: ledger, forecast, planner, knowledge, ingest, audit
│   ├── policies/        luật Cedar, một file mỗi tool
│   └── interceptor/     ghi đè user_id từ JWT
├── libs/yofina_core/    gói Python dùng chung (khối UI, tiền, đồng hồ mô phỏng, xác nhận, LLM, PII)
├── ml/                  dự báo, Monte Carlo, hiệu chỉnh, phát hiện đổi hành vi, LP
├── pipelines/           forecast (batch đêm và sự kiện), classify, ingest, roadmap
├── frontend/            web app React + Vite
├── infra-cdk/           AWS CDK, bảy stack
├── contracts/           JSON Schema khối UI, schema tool, OpenAPI, fixture
├── db/                  migration và seed Aurora
├── data/personas/       bộ sinh persona tổng hợp, tệp mẫu
├── evals/               bộ golden, đối kháng, diễn đạt lại, OCR, phân loại; bộ chấm
├── scripts/             deploy, seed, đo, đóng gói
├── tests/               unit/, integration/, local_pg/
├── video/               video demo (Remotion), lời dẫn và giọng đọc
├── docs/                tài liệu, bắt đầu ở docs/README.md
├── spikes/              bản thử ngày 21/11 (không phải mã sản phẩm)
└── knowledge-base/      chỉ còn README (RAG đã cắt)
```

## Tài liệu

| Muốn biết | Đọc |
|---|---|
| Mục lục toàn bộ tài liệu | [docs/README.md](docs/README.md) |
| Đề xuất ban đầu | [PDF](docs/proposal/Proposal-Yofina-Foresight.pdf) · [tóm tắt](docs/proposal/proposal-summary.md) |
| Vì sao chọn cách này | [ADR](docs/decisions/README.md) |
| Yêu cầu và trạng thái từng FR | [requirements.md](docs/requirements/requirements.md), [bộ tài liệu BA](docs/ba/README.md) |
| Thiết kế giao diện | [Figma](https://www.figma.com/design/l9vWyORNRjDqiEOXqpbzYm), [ghi chú](docs/research/figma-ui-design.md) |
| Bộ nộp, phiên bản đang chạy | [docs/submission](docs/submission/README.md) |
| Trạng thái hiện tại của dự án | [HANDOFF.md](HANDOFF.md) |
