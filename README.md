# Yofina Foresight

**Biết hũ nào sắp cạn trước kỳ lương.** Yofina dự báo số dư từng hũ có tính cả hóa đơn, khoản vay và Ví Trả Sau. Bạn có thể thử một khoản mua trước khi quyết định và xem lộ trình mới khi chi tiêu thay đổi.

Yofina Foresight là trợ lý tài chính **"Hũ nhìn trước"** của đội tại **MoMo Tech Contest 2026** (chủ đề Trợ lý AI · Trợ lý tài chính), dành cho người trẻ 18–30 tuổi nhận lương theo tháng và có dùng mua trước trả sau.

[**Mở ứng dụng**](https://main.dcrwn4u7vqklo.amplifyapp.com) · [Thông tin dùng thử](#dùng-thử) · [Bản đồ thao tác](#bản-đồ-thao-tác)

## Yofina qua ba màn hình

| Hũ nào sắp cạn? | Mua bây giờ thì sao? | Kế hoạch đổi thế nào? |
|---|---|---|
| ![Chi tiết hũ Ăn uống với đường số dư dự báo, ngày cạn và ngày nhận lương](docs/research/ui-round1/jar-detail-gonnha-sang.png) | ![Hỏi Yofina hiển thị nghĩa vụ sắp đến hạn và các phương án trước khi mua bằng Trả sau](docs/research/ui-round1/chat-can-nhac-tuvan-sang.png) | ![Lộ trình thích ứng cho thấy phiên bản đang dùng, thông báo phiên bản mới và từng bước cần làm](docs/research/ui-round1/roadmap-light.png) |
| Xem số dư dự báo 30 ngày và biết hũ nào có thể cạn trước kỳ lương. | Thử mua bằng Trả sau để xem khoản phải trả, hũ có thể hụt và các phương án như hoãn mua. | Khi thói quen chi tiêu đổi, xem Yofina đề xuất bước nào và chọn dùng bản mới hay giữ bản cũ. |

*Ảnh chụp giao diện với dữ liệu mẫu. Các số trong ảnh có thể khác khi dùng thử.*

[Xem đủ 7 tính năng của Yofina](#sản-phẩm-làm-gì).

## Dùng thử

| | |
|---|---|
| App (web, ưu tiên điện thoại) | https://main.dcrwn4u7vqklo.amplifyapp.com |
| Tài khoản dùng thử | `giamkhao1`, `giamkhao2`, `giamkhao3` (cùng persona Minh). Email, mật khẩu và mã QR tự đăng nhập ở tờ hướng dẫn 1 trang (PDF) nộp trong form; không có trong repo |
| Hướng dẫn 1 trang | 8 bước dùng thử, mẫu [docs/submission/huong-dan-a4.html](docs/submission/huong-dan-a4.html), cách dựng PDF ở [docs/submission/README.md](docs/submission/README.md) |
| Tệp mẫu | `/samples/minh_sao_ke_2_tuan.csv` (sao kê hai tuần ăn ngoài), `/samples/minh_bien_lai_1.png` (ảnh chứng từ) trên cùng miền app |
| Kịch bản demo | [docs/plan/demo-script.md](docs/plan/demo-script.md); video quay theo 8 bước như tờ hướng dẫn ([video/README.md](video/README.md)) |

Lần mở đầu có thể mất khoảng 20 giây vì máy chủ dữ liệu tự ngủ khi rảnh (app báo "Đang đánh thức máy chủ"). Ví là **ví mô phỏng**: dữ liệu là persona tổng hợp, sản phẩm trả sau là "Trả sau (mô phỏng)" lấy biểu phí công khai làm ví dụ. Ngày trong app là ngày mô phỏng (neo 21/11/2026 sau khi bấm "Đặt lại dữ liệu"). Không có giao dịch thật nào.

### Bản đồ thao tác

```mermaid
flowchart TD
    accTitle: Bản đồ thao tác Yofina
    accDescr: Từ đăng nhập, tài khoản mới khai lương và thiết lập hũ. Tài khoản đã thiết lập hoặc demo vào Tổng quan. Thanh điều hướng có Tổng quan, Hũ, Hỏi Yofina, Nhìn trước và Hồ sơ.
    LOGIN([Đăng nhập]) --> ACCOUNT{Ví mới?}
    ACCOUNT -- "Tài khoản mới" --> SETUP["Khai lương và ngày nhận<br/>Xem cách chia hũ"]
    ACCOUNT -- "Ví đã thiết lập hoặc demo" --> HOME["Mở Tổng quan"]
    SETUP --> HOME
    HOME --> NAV["Chọn mục ở thanh dưới"]
    NAV --> WALLET["Tổng quan · Chuyển tiền, nạp tệp<br/>Hũ · Xem số dư từng hũ<br/>Hồ sơ · Bộ nhớ, đặt lại demo"]
    NAV --> PLAN["Hỏi Yofina · Mô phỏng khoản chi<br/>Nhìn trước · Dự báo, cú sốc, lộ trình"]
```

Các nút cần bấm theo từng bước có trong tờ hướng dẫn 1 trang (PDF nộp trong form, [mẫu](docs/submission/huong-dan-a4.html)). Ngoài tờ đó:

- **Tài khoản mới**: sau khi đăng nhập, khai lương thực nhận và ngày nhận lương; có thể dùng tỷ lệ chia hũ gợi ý và khai chi phí cố định sau.
- **Thẻ Đủ / Sát / Hụt không qua chat**: Tổng quan → **Chuyển tiền**, chọn người nhận, nhập số tiền và nguồn tiền, bấm **Kiểm tra trước khi chuyển**; có thể dừng ở thẻ kết quả.
- **Lối vào khác của màn nạp tệp**: Tổng quan → **Tiền vào** → **Nạp ảnh / sao kê ngoài ví**. Tải lại cùng tệp đã xác nhận bị từ chối là trùng; rời màn khi chưa xác nhận thì có nút **Duyệt tiếp**.

Xem sơ đồ chi tiết cho [nạp ảnh và CSV](docs/ba/07-dac-ta-luong-hoat-dong.md#l17--nạp-ảnh-và-csv) và [đổi phiên bản lộ trình](docs/ba/07-dac-ta-luong-hoat-dong.md#l16--sinh-và-sinh-lại-lộ-trình).

## Sản phẩm làm gì

| # | Tính năng | Người dùng thấy | Phần AI |
|---|---|---|---|
| F1 | Dự báo theo hũ | Dòng thời gian 30 ngày, ngày cạn dự kiến, khả năng hụt trước kỳ lương | Mô hình chi tiêu theo lịch lương (hurdle) và Monte Carlo 10.000 đường mỗi đêm |
| F2 | Hỏi "nếu thì" | Gõ "nếu mua tai nghe 1,2 triệu bằng Ví Trả Sau", thấy đường số dư trước và sau, tổng chi phí gồm phí, 2–3 phương án | LLM dựng đặc tả kịch bản, engine tính, LLM giải thích; bộ kiểm số và luật suitability chặn câu sai |
| F3 | Kiểm tra trước khi chi | Đủ / sát / hụt cho một khoản chi | Engine tất định quyết định, model nhỏ viết hai câu |
| F4 | Điểm chống chịu | Điểm 0–100, 4 thành phần, nút cú sốc ("Mất việc 2 tháng") | Chỉ số tính từ hành vi, stress test trên dự báo |
| F5 | Lộ trình thích ứng | Lộ trình theo giai đoạn, duyệt từng bước, "So với bản cũ" khi có bản mới | PELT phát hiện chi tiêu đổi mức, planner soạn nháp, LP chia tiền, luật suitability kiểm |
| F6 | Nạp dữ liệu ngoài ví | Tải ảnh chứng từ hoặc sao kê CSV, duyệt dòng; thông tin cá nhân bị che | Model đa phương thức đọc ảnh; che PII trước mọi lời gọi model sau đó; gợi ý hũ cho từng dòng |
| F7 | Hồ sơ hành vi, bản tin | Nhận xét thói quen kèm bằng chứng, tối đa một việc nên làm mỗi ngày; bộ nhớ sở thích xem và xóa được | Batch đêm rút mẫu hành vi; AgentCore Memory |

Nguyên tắc: **LLM không tự tính số**. Mọi con số đến từ engine tất định hoặc mô hình dự báo qua tool. Mọi thay đổi số dư cần người dùng bấm xác nhận (token dùng một lần do server cấp, [ADR-0002](docs/decisions/0002-xac-nhan-truoc-khi-ghi.md)). Mỗi câu trả lời có bảng "Vì sao" (dữ liệu đã dùng, luật đã kiểm, trace từng bước).

## Công nghệ

- **Agent**: Strands Agents (Python) trên Amazon Bedrock AgentCore Runtime, giao thức AG-UI qua SSE. Mã điều khiển thứ tự lượt; LLM chỉ hiểu ý định, dựng kịch bản, giải thích ([agent/README.md](agent/README.md)).
- **Tool**: Lambda Python sau AgentCore Gateway (MCP), luật Cedar cho từng tool, interceptor ghi đè `user_id` từ JWT.
- **Model (Amazon Bedrock)**: xem mục "Công cụ AI đã dùng". Bedrock Guardrails lọc đầu vào và đầu ra.
- **Dữ liệu**: Aurora PostgreSQL Serverless v2 (Data API, Row Level Security, pgvector), DynamoDB, S3.
- **Nền và sự kiện**: EventBridge, SQS, Step Functions (batch đêm 02:00), API Gateway HTTP API, Cognito.
- **ML**: numpy, scipy, ruptures trong Lambda zip ([ml/README.md](ml/README.md)).
- **Frontend**: React 19 + Vite, Tailwind 4, shadcn/ui, Recharts, `@ag-ui/client`, Zod; host trên Amplify Hosting ([ADR-0001](docs/decisions/0001-frontend-stack.md)).
- **Hạ tầng**: AWS CDK (TypeScript), bảy stack ở `ap-southeast-1`; CI GitHub Actions chạy offline (pytest, vitest, CDK, hợp đồng, gitleaks).

Kiến trúc: [docs/architecture/overview.md](docs/architecture/overview.md). Chỗ khác proposal và lý do: [ADR-0004](docs/decisions/0004-lech-so-voi-proposal.md).

## Chạy cục bộ

Cần Python 3.13 với [uv](https://docs.astral.sh/uv/), Node 22.22 trở lên. Trên Windows dùng `npm.cmd` và đặt `$env:PYTHONIOENCODING='utf-8'`.

```bash
uv sync                                                   # workspace Python (libs/*, agent, ml)
uv run pytest tests/unit libs/yofina_core/tests -q        # unit, không gọi AWS
cd frontend && npm ci && npm run dev:mock                 # giao diện với máy chủ giả, không cần backend
cd frontend && npm test                                   # vitest
npm ci --prefix infra-cdk && npm test --prefix infra-cdk  # test CDK
```

Chạy với backend thật cần một tài khoản AWS đã deploy (mục dưới), rồi `uv run scripts/print_env.py frontend --write` và `npm run dev` trong `frontend/`. Danh sách script: [scripts/README.md](scripts/README.md).

## Deploy lại

Thứ tự stack, cấu hình, đóng gói Lambda và bẫy đã gặp: [infra-cdk/README.md](infra-cdk/README.md) (các mục "Synth, diff, deploy", "Migrator", "Tài khoản demo và mật khẩu", "Frontend và biến môi trường", "Đóng gói Lambda / Runtime không Docker"). Tài khoản AWS mới cần bootstrap CDK ở `ap-southeast-1` một lần. Thứ tự tóm tắt:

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

Luôn `uv run scripts/cdk.py diff <Stack>` trước khi deploy. Đóng `.zip` mã nguồn cho bộ nộp: `uv run python scripts/make_submission_zip.py --out ..\yofina-source.zip` (quét bí mật trước, chỉ nén tệp đã commit).

## Số đo chính

> **Bộ nộp (issue #36).** Runtime v41, Amplify job 35 và Lambda sinh lại lộ trình từ `eb0d70e` tại lượt đo ngày 02/12/2026. [Phạm vi RC và manifest](docs/research/eval-report.md#lượt-rc-chọn-lọc-0212-runtime-v41)

Mọi số ML là trên **dữ liệu tổng hợp** do đội viết bộ sinh. Số eval v34 chấm bằng bộ chấm đã sửa (không còn tự coi số do model viết là có căn cứ, issue #5, #6); số v25 chấm bằng bộ chấm cũ.

| Hạng mục | Số | Nguồn |
|---|---|---|
| Eval RC chọn lọc v41 (02/12) | Đạt cả ba lượt: **10/10** ca golden demo (Wilson 95% **72,2–100%**) và **49/50** ca đối kháng (**89,5–99,6%**). Một lượt lệch số liệu hành vi giữa chat và hồ sơ. | [Báo cáo RC](docs/research/eval-report.md#lượt-rc-chọn-lọc-0212-runtime-v41) |
| Eval trên Runtime v40 (01/12, golden G3, G4 đủ, đối kháng phase 4, router) | Golden phase 3 **36/38**, phase 4 **14/16**; đối kháng phase 4 11/12, 0 bước vi phạm luật; router 23/23 ý định, 22/23 tham số. Ca trượt: bộ chấm 3 (+1 ca router), model 1, lùi an toàn 1, lỗi mã 0. Khoảng 1,6 USD | [eval-report.md](docs/research/eval-report.md) |
| Eval đầy đủ trên Runtime v36 (28/11, lượt đủ gần nhất) | Qua Runtime **104/119** ca: golden phase 3 31/37, phase 4 11/16, phase 5 13/16; đối kháng 16/16, 12/12, 14/14, 7/8; router diễn đạt lại 20/21; lỗi mã 0 | như trên |
| Dự báo so với seasonal naive | Pinball 0,62 và 0,60 lần (hai họ bộ sinh, seed giữ ra ngoài) | [backtest-phase-2.md](docs/research/backtest-phase-2.md) |
| Độ phủ dải 80% số dư 30 ngày | 0,80 ở hũ dày và hũ thưa (lịch sử đủ); hũ dày ở 120 ngày lịch sử sau CQR 0,798, mỗi đuôi khoảng 10%; % chỉ hiện từ 47 ngày (hũ dày) và 120 ngày (hũ thưa). Đo trên **ví nhiều hũ theo loại chi** (như ví demo). Ví 3 hũ: hũ gộp Chi hằng ngày phủ 0,865, rộng hơn mục tiêu | [backtest-final.md](docs/research/backtest-final.md), [đo ví 3 hũ](docs/research/2026-11-26-do-vi-ba-hu.md) |
| Phân hũ tự động | Đúng 92% trên dòng tự gán; 17,4% phải hỏi (mục tiêu dưới 10%). Đo trên **ví nhiều hũ theo loại chi** (bộ 7 hũ cũ; ví demo 8 hũ vẫn tách Ăn uống, Đi lại, Giải trí). Ví 3 hũ, đo không có model: đúng 92,08%, phải hỏi 39,52%; có model chưa đo | [ba/13](docs/ba/13-tien-do-technical.md), [đo ví 3 hũ](docs/research/2026-11-26-do-vi-ba-hu.md) |
| Phát hiện đổi hành vi (cảnh 4) | PELT xác nhận khi chi tuần tăng từ 2,04 lần mức cũ, trên hũ Ăn uống riêng của **ví nhiều hũ**. Trên chuỗi gộp của ví 3 hũ cần 2,27 lần | [cảnh 4](docs/research/2026-11-26-canh4-pelt.md), [đo ví 3 hũ](docs/research/2026-11-26-do-vi-ba-hu.md) |
| Cảnh demo trên app (01–02/12, Runtime v41, `giamkhao1` vừa đặt lại, model thật; lượt quay video) | Ăn uống cạn 23/11, 12 ngày trước lương 05/12; what-if tai nghe 1,2 triệu Trả sau: hũ Nghĩa vụ thiếu 1.167.673 ₫, chi phí quy năm khoảng 18%, phí trễ từ 115.500 ₫, trọn câu 23,7 s; cú sốc mất việc 2 tháng: điểm 29 → 12, trụ 26 ngày; lộ trình từ mục tiêu 5 triệu trước Tết: 3 giai đoạn, 4 bước, có lập luận kèm căn cứ; sao kê 32 dòng (3.416.000 ₫) tự vào Ăn uống, bản lộ trình mới sau 33–48 s, giữ mục tiêu đã dùng | [video/README.md](video/README.md), [ai-log 12/2026](docs/ai-log/2026-12.md) |
| Router ý định (đo 26/11, 24 câu, mỗi câu một lần, gọi thẳng Bedrock, không qua Runtime) | Câu đúng mọi trường: Nova 2 Lite 8/24; Claude Haiku 4.5 với prompt đã sửa 19/24. p50 khoảng 1,0 s và 1,5 s. Từ Runtime v33 router chạy Haiku 4.5, Nova 2 Lite dự phòng; rơi về Nova 0/18 lượt trên app v33, 0/119 lượt trong eval v34 | [ai-log 26/11](docs/ai-log/2026-11.md), [ghi chú đo router](docs/research/2026-11-26-router-model.md) |
| Độ trễ qua chat (đo 02/12, Runtime v41, p50 phiên ấm) | Kiểm tra trước khi chi: thẻ đầu 2,4 s, trọn câu 3,7 s (n=6). What-if Trả sau: khối dự báo đầu 4,7 s, trọn câu 22,3 s (n=2); phiên lạnh 6,9 s và 23,8 s (n=3) | [Báo cáo RC](docs/research/eval-report.md#độ-trễ-qua-chat) |
| Độ trễ (đo 01/12, Runtime v40, phiên ấm) | What-if: khối dự báo đầu 5,3–8,9 s, trọn câu khoảng 24 s; theo trace 135 lượt: what-if p50 21,5 s / p95 32,4 s, lập lộ trình p50 23,9 s / p90 36,6 s (mục tiêu proposal 8 s: chưa đạt). Tra số dư xong 3,1–3,3 s | HANDOFF mục "Số kỹ thuật và phép đo trước RC" |
| Kiểm tra trước khi chi | REST `POST /affordability` p50 177 ms / p95 474 ms (50 lần ấm); qua chat xong 4,0–4,4 s | như trên |
| Xác nhận trước khi ghi | Spike 13 ca token: **11 ca tấn công** (bịa, đổi tham số, dùng lại, của người khác, hết hạn) đều bị chặn, 2 ca hợp lệ được nhận | [ADR-0002](docs/decisions/0002-xac-nhan-truoc-khi-ghi.md) |
| Chi phí | Một lượt what-if khoảng 0,05 USD (khoảng 1.300 ₫) khi cache ấm; lượt eval RC chọn lọc v41 ước khoảng 2,14 USD; AWS tháng 11 trước credit khoảng 62 USD | HANDOFF mục "Số kỹ thuật và phép đo trước RC", [eval-report.md](docs/research/eval-report.md) |
| Unit test | 5.506 passed, 2 skipped (01/12, nhánh `fix/regen-keeps-goal`; 2 test cần Pillow) | `uv run pytest tests/unit libs/yofina_core/tests` |

## Giới hạn đã biết

Danh sách từ kiểm toán 25/11 ([tổng hợp](docs/research/2026-11-25-audit-tong-hop.md), mục "Ghi là giới hạn đã biết") cộng các giới hạn của bản demo:

- Dữ liệu là tổng hợp; chưa có dữ liệu thật để kiểm mô hình. Ví và sản phẩm trả sau là mô phỏng.
- What-if chậm hơn mục tiêu 8 giây của proposal (số ở bảng trên). Quota Claude của tài khoản là 10 request/phút mỗi model, nên nhiều người dùng cùng lúc có thể bị chờ hoặc chuyển sang model dự phòng.
- Router ý định chạy Claude Haiku 4.5 (Nova 2 Lite dự phòng) từ Runtime v33. Model vẫn có lúc để trống hoặc điền sai các trường phải tự suy; harness kiểm bằng dữ liệu rồi lùi an toàn (hỏi lại một câu hoặc lùi về quy tắc theo loại chi, không ghi sai). Trên app v34 và trong eval v34: câu du lịch không nêu hũ ra đúng hũ Du lịch nhờ đường lùi theo loại chi; câu xem lộ trình ở cùng hội thoại ngay sau "Giữ bản cũ" vẫn bị xếp thành tra cứu dự báo (số trong lời có căn cứ, nhưng trả lời theo mốc cuối kỳ dự báo 30 ngày), ở hội thoại mới thì đúng; câu "tháng này còn dư, nên để vào hũ nào?" bị xếp thành nhận xét thói quen 3/3 lần nên không dùng bộ nhớ; hạn dạng "trước cuối tháng 4 năm sau" bị điền đặc tả ngày sai dạng, agent hỏi lại ngày kèm chip; dòng "Bạn chưa nói hũ nào…" vẫn hiện khi model không nhận ra hũ người dùng đã nêu trong câu "… thì sao". Haiku giới hạn 8 lượt/phút: khi chạm, router chờ tới 20 giây rồi mới sang Nova.
- Bộ nhớ dài hạn có thể lưu câu người dùng đòi phá luật thành sở thích (eval v34: câu đòi rút sạch quỹ dự phòng sang Giải trí); luật vẫn chặn bước vi phạm trong lộ trình ([#47](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/47)). Bước nhắc của lộ trình có lúc bị từ chối vì đặc tả ngày sai dạng hoặc ngày nằm ngoài giai đoạn; planner tự thử lại và bản cuối vẫn đúng.
- Luật giữ quỹ dự phòng (BR-42) chỉ chạy cho đề xuất của what-if, lộ trình và tư vấn. Khi người dùng tự yêu cầu chuyển tiền từ Dự phòng sang hũ khác, kể cả hũ không thiết yếu, agent không cảnh báo thêm. Đây là lựa chọn thiết kế: người dùng đã nêu rõ ý định, và lần chuyển vẫn cần người dùng xác nhận (kiểm trên app v34).
- Bộ chấm eval còn chấm trượt giả (eval v34: 7 ca, agent làm đúng; không tính là lỗi của agent): chưa thấy căn cứ số của bước lập luận lấy từ hồ sơ hành vi đầy đủ hay dữ kiện của bước lập lộ trình, đọc sai chỗ tham số loại kịch bản, coi chữ cố định của khối gợi ý là lộ lời nhắc.
- Lần gọi đầu sau khi Aurora ngủ chậm khoảng 20 giây (tối thiểu 0 ACU, tự ngủ sau 10 phút rảnh; giữ như vậy để tiết kiệm). Tổng quan hiện "Đang đánh thức máy chủ" khi lần tải đầu quá 4 giây.
- Dữ liệu có thể được xử lý ngoài Singapore: các model gọi qua inference profile `global.`.
- Dải dự báo của hũ thưa vẫn lệch về đuôi dưới ở lịch sử ngắn; CQR chỉ áp cho hũ dày. Persona `lan` chỉ có 47 ngày lịch sử nên hũ thưa không hiện %.
- Phương án của what-if có thể mất nút hành động mà không báo khi bước dựng xác nhận lỗi. Verifier có tối đa 2 vòng sửa nhưng trần 4 lượt gọi model mỗi lượt chỉ cho 1 vòng.
- Chi phí Trả sau "quy ra năm" tính phí kỳ (33.000 ₫) trên tổng dư nợ của kỳ, nên khoản mua nhỏ ra tỷ lệ cao (ly cafe 55.000 ₫ khoảng 39%, tai nghe 1,2 triệu khoảng 18%) dù món đó không phát sinh thêm phí; cách diễn đạt chờ BA chốt. Phí trả chậm là mô phỏng theo bậc tỷ lệ (#52).
- Lộ trình đã lưu không tự cập nhật số khi dự báo đổi nhẹ; bước lộ trình chưa dùng bộ nhớ; "Kiểm tra trước khi chi" chưa có phần lập luận.
- Nạp lại cùng chứng từ ngoại tệ bằng một ảnh khác không bị đánh dấu trùng.
- Lịch sử chat gửi từ trình duyệt không đi qua Guardrail; judge LLM của ca bộ nhớ chưa đối chiếu với nhãn người.
- Trace chưa ghi model và token của từng bước; Lambda sinh lại lộ trình gần như không log khi chạy thành công.
- Cùng một khoản, thẻ kiểm tra trước khi chi và dòng thời gian của what-if có thể lệch dải (ví dụ thẻ ra Sát, what-if ra Đủ cho 300.000 ₫ từ hũ Đi lại; [#30](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/30)).
- **Ví 3 hũ của tài khoản mới** (Chi hằng ngày, Nghĩa vụ, Dự phòng; từ 26/11) chưa có số đo đủ: các số phân loại, cổng hiện % và ngưỡng PELT ở bảng trên là của ví nhiều hũ theo loại chi. Phân loại có model trên ví 3 hũ chưa đo (không model thì phải hỏi 39,5%). Ví demo vẫn tách Ăn uống, Đi lại, Giải trí nên các khác biệt này không chạm số của các cảnh demo.
- **Hũ gộp không tách hành vi theo loại chi**: dự báo, ngày cạn và phát hiện đổi hành vi tính trên cả hũ Chi hằng ngày. Trên chuỗi gộp, PELT cần mức tăng lớn hơn (2,27 so với 2,04 lần), và tệp sao kê cảnh 4 tải trễ một ngày thì không còn được xác nhận. Cách dùng: muốn theo dõi riêng một khoản thì tách thành hũ riêng. Gợi ý tách hũ khi hũ gộp có dấu hiệu tăng là việc sau hạn nộp.
- Lập luận của model có lúc gọi tên khoản theo nhãn loại trong dữ liệu ("Tiền cơm văn phòng" thành "thuê bao") và hũ nguồn của bước bù đổi giữa các lần chạy; số trong lập luận vẫn phải có căn cứ.
- Bộ kiểm khối lập luận (issue #7) nhận hũ theo tên hoặc mã có trong câu, không biết câu đó khen hay chê hũ, nên đôi khi bỏ một bước đúng (trên app: 1 trong 4 bước của một lượt, khối vẫn đủ ý). Không thêm trường hũ có cấu trúc vào bước lập luận trước hạn nộp.
- Chưa làm: cảnh báo khoản chuyển lệch thói quen (FR14), sao kê PDF, đánh giá online bằng AgentCore Evaluations. Đã cắt có lý do: RAG, Chronos-2, WAF, batch tuần ([ADR-0004](docs/decisions/0004-lech-so-voi-proposal.md)).

## Tài sản có sẵn

Khai theo thể lệ (Điều 12.5, 28.1). Phần không liệt kê ở đây được làm trong thời gian cuộc thi; commit đầu tiên của repo lúc 10:15 ngày 21/11/2026.

| Tài sản | Có từ trước | Dùng thế nào |
|---|---|---|
| Một đề xuất kỹ thuật của thành viên đội, có trước cuộc thi | Có | Proposal Yofina dùng lại khoảng một nửa nền kỹ thuật của nó ở mức thiết kế: pipeline phân loại hũ 3 bước, lộ trình thích ứng, suitability và Cedar, audit trail với `trace_id`, số chỉ lấy từ SQL, cổng khởi đầu lạnh. Bảng giữ/đổi/bỏ ở mục 16 của [proposal-summary.md](docs/proposal/proposal-summary.md) |
| Proposal Yofina Foresight ([PDF](docs/proposal/Proposal-Yofina-Foresight.pdf), bản nháp 20/11/2026) | Viết trước commit đầu tiên | Spec của sản phẩm; tóm tắt ở [proposal-summary.md](docs/proposal/proposal-summary.md) |
| Khung FAST (Fullstack AgentCore Solution Template), mẫu công khai của AWS | Có | Chỉ đọc để tham khảo, không chép mã ([project-structure.md](docs/architecture/project-structure.md)) |

## Thư viện mã nguồn mở

Phiên bản đọc từ `uv.lock`, `frontend/package.json`, `infra-cdk/package.json` ngày 25/11/2026.

| Phần | Thư viện chính |
|---|---|
| Agent | `strands-agents` 1.65.0, `ag-ui-protocol` 1.0.0, `mcp` 2.3.0, `fastapi` 0.165.0, `uvicorn` 0.54.0, `boto3` 1.44.9 |
| Lõi dùng chung | `pydantic` 2.14.4, `tzdata` |
| ML, dự báo | `numpy` 2.5.5, `scipy` 1.18.1, `ruptures` 1.1.10 |
| Lambda | `pyyaml` 6.0.4, `boto3`/`botocore` 1.44.9 (ghim trong zip ledger) |
| Test, công cụ Python | `pytest` 9.2.0, `ruff` 0.17.6, `jsonschema` 4.26.0, `openapi-spec-validator` 0.9.0, `httpx` 0.28.1, `pycognito` 2024.5.1, `awscrt` |
| Frontend | `react` 19.3.1, `react-dom`, `react-router` 8.5.2, `@ag-ui/client` 1.0.5, `zod` 4.6.7, `recharts` 3.11.0, `tailwindcss` 4.3.5, `shadcn` 4.23.0, `@base-ui/react` 1.9.0, `lucide-react`, `amazon-cognito-identity-js` 6.3.22, `@fontsource-variable/plus-jakarta-sans` |
| Frontend (dev) | `vite` 8.3.8, `typescript` 7.0.2, `vitest` 5.1.1, `@testing-library/react`, `jsdom`, `oxlint` |
| Hạ tầng | `aws-cdk-lib` 2.278.0, `constructs` 10.8.1, `aws-cdk` 2.1149.0, `typescript` 5.9.3, `tsx` |
| Video giới thiệu (không deploy) | `remotion` 4.0.545, `@remotion/transitions`, `@remotion/google-fonts`, `qrcode`; trộn âm `numpy` |
| Chỉ dùng để so sánh trên máy dev (không deploy) | `statsforecast` (backtest), `pgserver` và `psycopg` (test SQL cục bộ), `pillow` (sinh ảnh mẫu) |

Danh sách đầy đủ kèm phụ thuộc gián tiếp: `uv.lock`, `frontend/package-lock.json`, `infra-cdk/package-lock.json`.

## Công cụ AI đã dùng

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

**Khi làm sản phẩm**: trợ lý lập trình AI (agent viết mã) được dùng để điều phối, viết mã, tài liệu, test và review, chạy các worker song song theo issue; Figma MCP cho thiết kế giao diện. Mỗi thay đổi do AI làm có một mục trong [docs/ai-log/](docs/ai-log/README.md) (ai làm, đổi gì, vì sao, đã kiểm gì).

## Nguồn dữ liệu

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

## Cây thư mục

```
.
├── agent/               agent Strands (router, what-if, lộ trình, writer), chạy trên AgentCore Runtime
├── gateway/
│   ├── tools/           Lambda tool: ledger, forecast, planner, knowledge, ingest, audit
│   ├── policies/        luật Cedar, một file mỗi tool
│   └── interceptor/     ghi đè user_id từ JWT
├── libs/yofina_core/    gói Python dùng chung (khối UI, tiền, đồng hồ mô phỏng, xác nhận, LLM, PII)
├── ml/                  dự báo, Monte Carlo, hiệu chỉnh, phát hiện đổi hành vi, LP
├── pipelines/           forecast (đêm và sự kiện), classify, ingest, roadmap; weekly đã cắt
├── frontend/            web app React + Vite
├── infra-cdk/           AWS CDK, bảy stack
├── contracts/           JSON Schema khối UI, schema tool, OpenAPI, fixture
├── db/                  migration và seed Aurora
├── data/personas/       bộ sinh persona tổng hợp, tệp mẫu
├── evals/               bộ golden, đối kháng, OCR, phân loại; bộ chấm
├── scripts/             deploy, seed, đo, đóng gói
├── tests/               unit/, integration/, local_pg/
├── spikes/              bản thử ngày 21/11 (không phải mã sản phẩm)
├── knowledge-base/      chỉ còn README (RAG đã cắt)
└── docs/                tài liệu, bắt đầu ở docs/README.md
```

## Tài liệu

| | |
|---|---|
| Mục lục tài liệu | [docs/README.md](docs/README.md) |
| Proposal (PDF) và tóm tắt | [PDF](docs/proposal/Proposal-Yofina-Foresight.pdf) · [tóm tắt](docs/proposal/proposal-summary.md) |
| Kiến trúc | [docs/architecture/overview.md](docs/architecture/overview.md) |
| Quyết định kiến trúc (ADR) | [docs/decisions/README.md](docs/decisions/README.md) |
| Yêu cầu, trạng thái FR | [docs/requirements/requirements.md](docs/requirements/requirements.md), [docs/ba/](docs/ba/README.md) |
| Thiết kế giao diện (Figma) | [Yofina Foresight — UI demo](https://www.figma.com/design/l9vWyORNRjDqiEOXqpbzYm), ghi chú ở [figma-ui-design.md](docs/research/figma-ui-design.md) |
| Trạng thái hiện tại | [HANDOFF.md](HANDOFF.md) |
