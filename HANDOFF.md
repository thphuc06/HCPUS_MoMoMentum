# HANDOFF — ảnh chụp trạng thái hiện tại

> **Quy ước**: cuối mỗi phiên **ghi đè** phần trạng thái, giữ file khoảng 100 dòng. Lịch sử (số đo từng lượt, việc đã làm) chỉ ghi vào [docs/ai-log/](docs/ai-log/README.md), không chép thêm mục theo ngày vào đây. Bản dài trước khi cắt (28/11): `git show bf52cae:HANDOFF.md`.

Cập nhật **01/12 khuya**. Runtime **v41** đang phục vụ qua endpoint DEFAULT (READY 21:17 +07), gói `agent-3e75bcb6076d.zip`, từ PR #75 (`main` `25ce89e`): #66 C1, lập luận của planner lưu kèm phiên bản lộ trình. YofinaTools cập nhật cùng lượt (Lambda ledger, Lambda sinh lại, quyền đọc SSM `/yofina/agent/reasoning_enabled`). Amplify **job 35** (PR #76: màn So với bản cũ có lập luận), migration tới **0059**, Aurora **min 0**. v40 trước đó gồm #52, #54, #30, #66 B, #45; **không gồm #47.** Quay lui nếu cần: lùi ledger trước (zip build từ `6b46370`, deploy YofinaTools), rồi mới lùi Runtime về v40 `agent-7bd3597852c5.zip` (Runtime v40 từ chối lộ trình có `reasoning`), Amplify job 34 (chỉ bỏ màn so sánh có lập luận) hoặc 33; snapshot `yofina-db-pre-v40-20261201`.

> **Golden v40 (01/12, đủ G3, G4; khoảng 1,6 USD)**: G3 36/38, G4 14/16 (v39 chọn lọc 35/38, 13/14). Đối kháng phase 4 11/12, 0 bước vi phạm. Router 23/23 ý định. Ca trượt: lỗi bộ chấm (`scenario_kind`, numeric_grounding với số từ `get_obligations`/`optimize_allocation`), lùi an toàn `roadmap-buffer-goal`, và `whatif-recurring` mới trượt (planner điền `date_spec` `start_of` kèm `day`, mã không đổi so với v39: dao động model). Chi tiết: [eval-report.md](docs/research/eval-report.md).

## Số mới cho BA (đo trên `giamkhao1` vừa đặt lại, Runtime v40)

- **Cảnh 2**: what-if thiếu **1.167.673 ₫** (thẻ kiểm tra trước khi chi: 1.167.112 ₫, lệch 561 ₫ giữa hai engine). Chi phí quy năm **18%/năm**, phí kỳ 33.000 ₫. Phí trễ trên 2.200.000 ₫: 115.500 / 231.000 / 346.500 / 462.000 ₫. Phương án chuyển bù 440.000 ₫ từ Dự phòng sang Giải trí.
- **Cảnh 3** (ví sạch): điểm **29 → 12**, trụ **26 ngày** (Dự phòng 13), thiếu 11.122.762 ₫. Làm sau cảnh 4 thì số khác (28 → 11, 21 ngày).
- **Cảnh 4** (#66, đo lại trên v41): nạp sao kê, sau 49 s có bản đề xuất v3 "3 giai đoạn, 5 bước, kịp hạn", **kèm lập luận** (3 bước; một bước dựa vào hồ sơ thói quen). Bước làm ngay **362.000 ₫** sang Ăn uống, không dùng Dự phòng, nhưng **hũ nguồn đổi giữa các lần chạy** (v40: Giải trí, v41: Đi lại). Lời dẫn không nêu tên hũ nguồn.

## Số RC v41 cho slide 7–8

- **RC chọn lọc ngày 02/12**. Golden demo `pass^3` **10/10** (Wilson 95% **72,2–100%**). Đối kháng `pass^3` **49/50** (**89,5–99,6%**). Một lượt ở A6 lệch tỷ trọng chi cuối tuần giữa chat và hồ sơ. Bảng báo cáo có độ trễ ấm/lạnh và cỡ mẫu. Phạm vi #34 còn golden ngoài đường demo, router diễn đạt lại và OCR ảnh thật. [Nội dung slide 7–8](docs/ba/15-noi-dung-slide.md#slide-7-số-đo-thật) · [Báo cáo và manifest](docs/research/eval-report.md#lượt-rc-chọn-lọc-0212-runtime-v41)

## Số kỹ thuật và phép đo trước RC (#71, ngày 01/12)

- **Monte Carlo**: 10.000 đường mỗi hũ cho dự báo đầy đủ (batch đêm), 5.000 cho cập nhật nhanh theo sự kiện và mỗi kịch bản what-if (biến môi trường Lambda `YOFINA_FORECAST_N_PATHS_*`).
- **Phát hiện đổi hành vi**: CUSUM "nghi" ở đường sự kiện, PELT "xác nhận" ở bước dự báo đầy đủ, rồi `yofina-roadmap-regen` sinh bản đề xuất (cảnh 4: khoảng 40 s sau khi nạp CSV).
- **Phân hũ 4 bước**: luật "luôn luôn" của người dùng (thắng bảng tra) → bảng `tx_type_map` → embedding Cohere → model nhỏ. Đúng 92,03% trên phần tự gán, phải hỏi 17,37% (đo 26/11; mã phân loại không đổi từ đó).
- **Luật suitability**: 7 tệp luật ở `gateway/tools/planner/rules/`. Thứ tự đệm trước mục tiêu (`buffer_before_goal`) là kiểm riêng của lộ trình, không phải luật thứ 8.
- **Model đang chạy**: router Haiku 4.5 (dự phòng Nova 2 Lite), planner Sonnet 4.6 (dự phòng Kimi K3), vai nhỏ Nova 2 Lite, embedding Cohere Multilingual v3. 31 ngày qua Kimi K3 và Nova của router 0 lần dùng. Guardrails đang bật: 148 lần chặn trong 31 ngày; 85 `guardrail_error` đều ngày 22/11 (lỗi IAM đã sửa), alarm OK.
- **Độ trễ, phiên ấm** (client tới Runtime):
  - Event đầu 0,4–0,6 s; làm nóng phiên khoảng 2 s.
  - Tra số dư: khối đầu 2,4–2,6 s, xong 3,1–3,3 s.
  - Kiểm tra trước khi chi qua chat: khối đầu 3,0–3,2 s, xong 4,0–4,4 s.
  - What-if Trả sau: khối dự báo đầu 5,3–8,9 s, xong 24 s.
- **Độ trễ theo trace, 135 lượt từ 11:58**: what-if p50 21,5 s, p95 32,4 s; lập lộ trình p50 23,9 s, p90 36,6 s.
- **REST kiểm tra trước khi chi** (`POST /affordability`, 50 lần ấm): p50 177 ms, p95 474 ms. Số 282 ms cũ đo trước #30, #52, #54.
- **Tài khoản mới**: dự báo đầu tiên có sau khoảng 4 s kể từ lúc tạo hồ sơ (1 lần đo, `cold_start_rules`).
- **Aurora min 0**: tự ngủ sau **10 phút** không có truy vấn (`SecondsUntilAutoPause` 600). Lần gọi đầu sau khi ngủ: 22,2 s (đo 01/12). Frontend báo "Hệ thống đang khởi động. Thử lại sau vài giây." và tự thử lại.
- **Quota Bedrock** (`ap-southeast-1`, global): Sonnet 4.6 và Haiku 4.5 mỗi model 10 request/phút, Nova 2 Lite 20 (#3 chưa được nâng). Trần ngày mặc định: planner 400, ingest 300, small và router 2.000 (SSM 2/12 theo #35: planner 1.500, ingest 1.000).
- **Chi phí AI một lượt what-if**: khoảng 0,05 USD, tức khoảng 1.300 ₫ ở 26.000 ₫/USD, khi cache ấm (Haiku, Orchestrator Sonnet, Analyst Sonnet; Analyst chiếm khoảng 80%). Bảng vận hành ghi p50 1.513 ₫, là cận trên vì tính mọi token theo giá Sonnet.
- **Chi phí gói Cơ bản ([#33](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/33)):** kịch bản tích hợp **~430 ₫/người/tháng**, bản đang chạy **~1.540 ₫** với tóm tắt mỗi đêm. Giữ phí nền đề xuất **600 ₫** cho pilot, biên ước **28%** khi tóm tắt hằng tuần và dùng danh mục từ ví. Pilot đo giá vốn và doanh thu theo gói ở [#83](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/83). [Cách tính](docs/research/2026-12-02-chi-phi-goi-co-ban.md)
- **Chi phí AWS tháng 11, trước credit**: khoảng 62 USD cho phần không gắn tag `Project` của tài khoản (gần như toàn bộ là Yofina; `sidewalk` 25,3 USD và `jars` 1,5 USD gắn tag riêng). Trong đó model Bedrock khoảng 35 USD (Sonnet 24,3, Haiku 5,5, còn lại Nova, Cohere, Guardrails), AgentCore 10,7 USD, RDS 14,0 USD. Có khoảng 1.576 lượt chat thật từ 22/11. Tag `project=yofina` (chữ thường) chưa bật làm cost allocation tag nên chưa lọc riêng được.

## Ghi chú mở

- **Architecture**: [PNG và SVG tiếng Anh v5, 16:9](docs/architecture/overview.md#kiến-trúc-aws-8), đối chiếu code/CDK `6813eba` ngày 02/12; có khối Bedrock ở mọi nơi gọi, thêm luồng phân hũ, vận hành và tên stack; sinh bằng `scripts/make_aws_diagram.mjs`. Chưa đối chiếu tài nguyên AWS thật. Ghi chú spike lịch sử phía dưới overview cần đồng bộ riêng.

- **#47 ngoài v40**: cổng planner thật không đạt (`buffer_to_jars` sau lọc rỗng; log tìm `input.sketch` nên thiếu giá trị thô). Giảm thiểu: **xóa bộ nhớ tài khoản giám khảo mỗi sáng** tới chung kết.
- **Mô tả Guardrail có chuỗi `?`** (`infra-cdk/lib/guardrail.ts`, #45): cố ý khớp bản CloudFormation đang lưu để không thay `GuardrailVersion`. Sau 03/12 tìm gốc lỗi mã hóa (bản template lưu có `?` ở mọi ký tự tiếng Việt: Gateway target, Memory, biến ledger).
- Chat "Lộ trình đề xuất mới bù Ăn uống bằng tiền từ đâu, vì sao chọn nguồn đó?" bị router xếp ngoài phạm vi; "Xem lộ trình đề xuất mới" hiện bản đang dùng chứ không phải bản đề xuất. Router không đổi ở v40, chưa mở issue.
- Video demo: **bản cuối đã duyệt 02/12** `video/out/yofina-demo-v41-final.mp4` (máy chủ dự án, 179,6 s, −16,24 LUFS). "Xem cách mình cân nhắc" mở ở cảnh 5, cảnh 6 chỉ câu kết luận. Chủ dự án tự đưa lên Drive; **còn sửa link video trong README** khi có link. Số trên màn và lỗi thấy khi quay ở `video/public/rec/REPORT.md` (local). Nhạc vẫn track A tạm (có đăng ký Content ID), chưa chốt bài. QR tự đăng nhập `giamkhao2` dùng mật khẩu sau #35 (`login.local.json` tạo lại 01/12 23:02).
- **Bản sửa sinh lại lộ trình (PR #78, đã deploy 01/12 22:41)**: job sinh lại giữ mục tiêu của bản đang dùng (trước đây quay về mục tiêu khai ở hũ, bản 4 bỏ hết bước "5 triệu trước Tết"). Chỉ Lambda `yofina-roadmap-regen`; chi tiết ở [aws-resources.md](docs/aws-resources.md). **Merge PR #78 để `main` khớp bản đang chạy.** Zip trong `build/lambda/` của máy chủ dự án nay là bản đang chạy (01/12); đừng dùng `build/lambda-2711/`.
- Màn Lộ trình mở **bản đang dùng**: bản đề xuất có lập luận thì xem qua "Có phiên bản mới" (màn So với bản cũ, có kết luận và "Xem cách mình cân nhắc" từ PR #76, Amplify job 35) hoặc bấm "Phiên bản 3" trong danh sách. Bản lưu trước v41 không có lập luận.
- Nạp CSV ngay sau `seed_demo` có lần mất job (worker báo `job_state_changed`, `GET /ingest/jobs/{id}` 404); chờ khoảng 20 s sau khi đặt lại rồi mới nạp.
- Lập luận có thể nhắc một bước không có trong bản lưu (gặp 1 lần trên `giamkhao2`: "đặt nhắc xem lại trước hạn"). Bộ kiểm nhất quán chưa bắt; chữ của model, chưa mở issue.

## Việc còn lại trước khi nộp (cập nhật 02/12 tối)

1. **PR #78, #79, #80 đã merge** (02/12). `main` có bản sửa sinh lại lộ trình, video, bộ nộp, sơ đồ AWS v5, số RC v41.
2. Slide 5, 7, 8, 10: ảnh dựng bằng [docs/submission/slides/](docs/submission/slides/README.md), chủ dự án kéo vào Canva. Slide 10 chờ link video để thêm QR. Slide 9 (Loan) sửa "13 attack cases" thành 11.
3. Tải video lên Drive, rồi sửa link trong README và đóng #38.
4. Đặt lại `giamkhao1`–`giamkhao3` sát giờ nộp và xóa bộ nhớ từng tài khoản (Hồ sơ).
5. Tờ hướng dẫn A4 theo #82 (02/12 tối); PDF có mật khẩu đã dựng lại ngoài repo. Đổi mẫu hay mật khẩu thì dựng lại bằng `scripts/make_guide_pdf.mjs`.
6. Đóng zip cuối: `uv run python scripts/make_submission_zip.py --out ..\yofina-source.zip`.
7. Lỗi chờ BA quyết: thẻ Trả sau "không phát sinh thêm phí" cạnh "quy ra năm khoảng 18%" (39% với ly cafe). Lỗi nhẹ: bảng "Vì sao" ép dòng "Biểu phí hiện hành (tham khảo)" thành cột hẹp, chữ tràn phải (chưa có issue).

## Hạn

Freeze 01/12 (đã xong v40) · RC và eval cuối 02/12 (#34, #35) · **nộp trước 18:00 ngày 03/12** (#36, #37, #38) · chung kết 11/12.

## Việc kế tiếp

1. **Đã xong 01/12 22:30**: Amplify job 35 (PR #76), kiểm trên app thật với `giamkhao1`.
2. **BA**: đã đồng bộ lời dẫn dùng thử, slide 3/4/9, ngưỡng phân hũ và cách đọc số hiệu năng. Theo dõi Tech xác nhận slide 8, bằng chứng RC và bộ nộp ở [#81](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/81). Ba lỗi hành vi tiếp tục ở #30, #47 và #7.
3. **Video** (#38): quay lại **cả 8 cảnh app** trên Runtime v41 sau bước 1, trên `giamkhao1` vừa đặt lại, chạy model thật; cảnh cú sốc trước cảnh lộ trình. Cảnh 6 mở "Xem cách mình cân nhắc" trên màn So với bản cũ 3–4 s; cảnh 8 bỏ đoạn "Luật đã kiểm". Số trên lời dẫn và nhãn lấy lại từ lượt quay. Chạy lại TTS, chỉnh `scenes.ts`, render sau khi đổi mật khẩu (#35), tổng dưới 3:00.
4. **#66 đã đóng** (C1 trên v41, màn So với bản cũ trên Amplify job 35). **#30 còn mở**: thẻ ra Sát nhưng what-if ra Đủ cho cùng khoản 300.000 ₫ từ Đi lại. **#7 còn mở**: lập luận nói Nghĩa vụ "đủ" nhưng bước bù 132.047 ₫. Cả ba chờ chủ dự án quyết.
5. **RC 02/12**: Đã đo phạm vi chọn lọc trên Runtime v41, Amplify job 35 và Lambda sinh lại từ `eb0d70e` (#78), chi phí ước khoảng **2,14 USD**. Golden ngoài đường demo, router diễn đạt lại và OCR ảnh thật còn lại trong phạm vi đầy đủ #34. #35 theo dõi trần SSM và preflight, giữ Aurora min 0. Bỏ CORS localhost: truyền `-c extraCorsOrigins=` cho **cả** YofinaTools và YofinaIngest (#45).
6. **Nộp 03/12**: #36 (bộ nộp, video render lần cuối, link vào README), #37 (slide), #33 (số kinh doanh). Đầu README có [ba ảnh giao diện](README.md#yofina-qua-ba-màn-hình) và đường dẫn tới [bản đồ thao tác](README.md#bản-đồ-thao-tác), hướng dẫn A4 và hai luồng xác nhận. README gốc viết gọn 03/12: bảng số đo và giới hạn đầy đủ chuyển sang [so-do-va-gioi-han.md](docs/submission/so-do-va-gioi-han.md). README đã nêu tên công cụ AI (Kiro CLI, Claude Code, Codex), không xếp hạng, chủ dự án chốt 03/12. `spending.test.tsx:175` trượt trên máy Windows của chủ dự án (hết giờ chờ biểu đồ), CI xanh ở `74a3234`.
7. Còn mở chờ người: #31 (20 câu do người viết), #4, #3, #21. Đã quyết để sau cuộc thi: #53, #55, #65. Dọn `spikes/` và PNG cũ chờ chủ dự án duyệt.
8. Sau 11/12: xóa snapshot `yofina-db-pre-v40-20261201` và `yofina-db-pre-0057-20261126`.

## Chính sách eval (chủ dự án chốt 28/11)

- **Sau mỗi đợt sửa đã deploy**: chạy golden phase 3 và 4 cùng bộ diễn đạt lại router; thực đo khoảng 1,0–1,3 USD (v37, v39), không phải 0,5–0,8 USD như ước lúc đầu. Bộ chạy có trần tiền và dừng khi lùi: `evals/results/v39-prep/budgeted_eval.py` trên máy chủ dự án (gitignored). Đợt v35 không được eval, nên 4 ca router lùi tới v36 mới lộ.
- **Đang sửa một ca**: `evals/run.py … --only <id>`, mỗi ca chạy một lần. Sửa router thì chạy `evals/paraphrase/run_router.py` trên máy (vài cent).
- **Eval đầy đủ** (khoảng 1,6–2 USD) chỉ chạy ở bản RC (#34).
- Mỗi lượt có thư mục `evals/results/<YYYYMMDD-HHMM>_v<NN>_<sha7>/` kèm `manifest.json`, và thêm một dòng vào [eval-report.md](docs/research/eval-report.md). Cách chạy ở [evals/README.md](evals/README.md).

## Đang chạy trên AWS (`ap-southeast-1`)

- Bảy stack Yofina `*_COMPLETE`; danh sách ở [docs/aws-resources.md](docs/aws-resources.md). App: `https://main.dcrwn4u7vqklo.amplifyapp.com`.
- Router Claude Haiku 4.5 (Nova 2 Lite dự phòng), planner Sonnet 4.6. Memory `yofina_memory` có hai strategy override (`preferences_vi`, `facts_vi`), hợp nhất bằng Haiku 4.5.
- Sáu tài khoản demo (`minh`, `lan`, `khoa`, `giamkhao1`–`3`); mật khẩu trong secret `yofina-demo-accounts`. **Mật khẩu đã lộ trong lịch sử chat 23/11: đổi trước buổi chấm (#35).** Chỉ `minh` thuộc nhóm `ops`. Lần đặt lại cuối: 01/12 tối, `giamkhao1` và `giamkhao2` (kiểm v41). Sau đó `giamkhao1` có bản đề xuất v3 kèm lập luận, `giamkhao2` có v3 (chat) và v4 (sửa bước), `giamkhao3` có lịch sử chat thử; bộ nhớ cả ba trống. **Đặt lại trước khi quay và trước buổi chấm.**
- Aurora `yofina-db` min 0 (lần gọi đầu chậm 15–20 s). **Giữ min 0 cả khung chấm** (chủ dự án chốt 29/11, không có ngân sách cho 0,5 ACU); không deploy `-c dbMinAcu=0.5` nếu chủ dự án không đổi ý.
- Snapshot Aurora `yofina-db-pre-0057-20261126` giữ tới sau 03/12; `yofina-db-pre-v40-20261201` (trước seed phí v40) giữ tới sau 11/12; rồi xóa.
- Cùng tài khoản AWS có tài nguyên của dự án khác: `Jars*`, `jars-dev-db`, EC2 `sidewalk-labelstudio`. Không đụng tới.

Lệnh hay dùng (chi tiết ở `scripts/README.md`, `infra-cdk/README.md`):
- Test unit: `uv run pytest tests/unit libs/yofina_core/tests -q`.
- CDK: `uv run scripts/cdk.py diff|deploy <Stack> --require-approval never`.
- Runtime: `uv run scripts/agent_deploy.py` (có thể exit 1 dù đã READY).
- Dữ liệu: `uv run scripts/migrate.py`, `uv run scripts/seed_demo.py <persona>`.
- Frontend: `uv run scripts/print_env.py frontend --write`, rồi `npm.cmd run build` trong `frontend/`, rồi `uv run scripts/deploy_frontend.py frontend/dist`.
- Trên Windows: đặt `PYTHONIOENCODING=utf-8`. Trong Git Bash: đặt thêm `MSYS_NO_PATHCONV=1` cho đường `/aws/…` và `/yofina/…`.

## Lưu ý vận hành

- **Thứ tự Runtime và Lambda khi đổi trường**:
  - Runtime kiểm chặt trường trả về (`extra=forbid`). Lambda trả thêm trường thì **Runtime trước, Lambda sau** (đợt v32: zip forecast có `recent_spend` đóng và deploy sau Runtime).
  - Runtime gửi thêm đầu vào mà Lambda cũ từ chối thì **Lambda trước** (đợt v31: `goals` cho hũ Dự phòng).
  - Tool Gateway mới (`YofinaAgent`) lên trước Runtime gọi nó.
  - Frontend lên trước khi hợp đồng khối nới (frontend cũ từ chối khối `clarify` quá 6 chip).
  - Test: `tests/unit/agent/test_runtime_lambda_compat.py`. Không quay lui riêng Runtime.
- `migrate.py` chạy mọi file chờ; muốn dừng ở một số thì dùng `--dir` với thư mục tạm. Luôn đóng zip theo các hằng `*_BUILD_COMMAND` trong `infra-cdk/lib/` (zip forecast theo khối "Đóng gói" của `infra-cdk/README.md`).
- `tests/local_pg` để lại thư mục `pgdata_ledger_*` trong `%TEMP%` (26/11 ổ C hết chỗ, dọn 256 thư mục, khoảng 24 GB). Chạy với `TEMP`/`TMP` trỏ vào thư mục con riêng rồi xóa. Chạy bằng `uv run --python 3.12.3` (3.12.13 làm `initdb` lỗi).
- Tệp CSV cảnh 4 gắn ngày neo 21/11: đặt lại rồi tải trong ngày, chậm nhất hôm sau.
- Eval cần nâng SSM `/yofina/quota/chat_turns_per_day` khi số lượt chat vượt 100 (lượt đầy đủ), rồi xóa khóa khi xong. Golden 3 và 4 (54 ca) không cần, nếu trong ngày `minh` chưa dùng nhiều.
- **Chặn credential**:
  - Agent không nhập mật khẩu. Kiểm qua API thì lấy token bằng `scripts/_demo_auth.login_access_token`: hàm này đọc secret trực tiếp, nên agent không thấy mật khẩu. Bấm trên app thì chủ dự án tự đăng nhập.
  - Repo public: không commit account ID, ARN có account ID, secret, token, mật khẩu demo, email.
  - Trước mỗi commit và push, chạy `uv run python scripts/scan_repo.py`; kết quả phải là 0 phát hiện.
- Phiên AWS CLI (`aws login`) hết hạn sau khoảng 12 giờ; chủ dự án tự đăng nhập lại.

## Cách làm việc

- Claude Code là người điều phối: plan, giao mỗi issue cho một worker trong worktree riêng (`git worktree add <thư mục> -b p6/<tên> main`), review diff, merge, chạy unit. Codex (chỉ đọc) phân loại ca trượt; Kiro dùng lại được từ 01/12 (soạn nháp, chỉ đọc). Tối đa khoảng 6 worker song song.
- Worker chỉ sửa file trong phạm vi, theo `/tdd`, commit từng phần xanh, không push, không đụng `main`, không sửa `docs/ai-log/`, `HANDOFF.md`, issue.
- Commit tiếng Việt, kết bằng `(#số issue)`, **không `Co-authored-by` hay trailer nào**. `git fetch` trước khi gộp: BA hay commit vào `main`, và đầu `docs/ai-log/2026-11.md` hay xung đột (gộp tay, giữ mọi entry).
- **Chỉ đóng issue khi đã deploy và kiểm** theo mục "Cách kiểm" của issue.
- Quy tắc của chủ dự án:
  - **Không hardcode, không giả lập** ([master-plan mục 2](docs/plan/master-plan.md#2-quyết-định-áp-dụng-cho-mọi-phase)).
  - **Không vá prompt hay mã cho vừa vài ca eval**: không câu mẫu, không lọc chữ của model bằng mã. Lỗi hành vi thì tìm nguyên nhân gốc.
  - Giao diện ít chữ; mỗi thông tin chỉ một màn là nhà.
  - Một luồng deploy tại một thời điểm, chạy `cdk diff` trước. Mọi deploy, seed, đặt SSM, eval trên Runtime đều hỏi chủ dự án trước, kèm chi phí, tác động, cách quay lui.

## Quyết định

- **Đã chốt**:
  - Region `ap-southeast-1`; frontend theo [ADR-0001](docs/decisions/0001-frontend-stack.md); Cognito tắt tự đăng ký; sản phẩm Trả sau mô phỏng.
  - Xác nhận bằng token dùng một lần do server cấp, Cedar là lớp phụ.
  - Cắt RAG. Bộ nhớ theo best practice AgentCore.
  - Ngoại tệ quy đổi theo tỷ giá bán Vietcombank, người dùng duyệt.
  - Quyền AWS: tạo và sửa tài nguyên `yofina-*`, ghi vào aws-resources.md; hỏi trước với thứ tốn tiền theo giờ và trước khi xóa.
  - Lệch so với proposal ghi ở ADR-0004.
- **Còn treo**: bật CloudWatch Transaction Search không; viết lại lịch sử git để xóa số tài khoản cũ trong ghi chú nhãn không; trọng số chấm ([open-questions.md](docs/requirements/open-questions.md)).

## Môi trường

Windows 11, nhánh `main`, remote GitHub public. Python 3.13, uv, Node 24. `npm.ps1` bị chặn nên dùng `npm.cmd`. MCP `aws-docs`, `agentcore`, `aws-mcp` (có lúc mất kết nối). `evals/results/` không vào git. Mọi lời gọi model đi qua `yofina_core.llm` có trần mỗi ngày (bảng `yofina-usage`).
