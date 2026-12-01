# HANDOFF — ảnh chụp trạng thái hiện tại

> **Quy ước**: cuối mỗi phiên **ghi đè** phần trạng thái, giữ file khoảng 100 dòng. Lịch sử (số đo từng lượt, việc đã làm) chỉ ghi vào [docs/ai-log/](docs/ai-log/README.md), không chép thêm mục theo ngày vào đây. Bản dài trước khi cắt (28/11): `git show bf52cae:HANDOFF.md`.

Cập nhật **01/12 trưa**. Runtime **v40** đang phục vụ qua endpoint DEFAULT (READY 11:58 +07), gói `agent-7bd3597852c5.zip`, từ PR #70 `13f38bb`, `main` `0e5cce2`. Amplify **job 33**, migration tới **0059** (seed phí `seed_fee_schedules_6229f51b`), Aurora **min 0**. v40 gồm #52 (phí trả chậm Trả sau bốn bậc), #54 (chi phí quy năm), #30 (dải vàng C-02), #66 B (đệm trước mục tiêu), #45 (mô tả Guardrail). **Không gồm #47.** Quay lui nếu cần: Runtime v39 `agent-13545c29bc79.zip`, Amplify job 32, snapshot `yofina-db-pre-v40-20261201`.

> **Golden v40 (01/12, đủ G3, G4; khoảng 1,6 USD)**: G3 36/38, G4 14/16 (v39 chọn lọc 35/38, 13/14). Đối kháng phase 4 11/12, 0 bước vi phạm. Router 23/23 ý định. Ca trượt: lỗi bộ chấm (`scenario_kind`, numeric_grounding với số từ `get_obligations`/`optimize_allocation`), lùi an toàn `roadmap-buffer-goal`, và `whatif-recurring` mới trượt (planner điền `date_spec` `start_of` kèm `day`, mã không đổi so với v39: dao động model). Chi tiết: [eval-report.md](docs/research/eval-report.md).

## Số mới cho BA (đo trên `giamkhao1` vừa đặt lại, Runtime v40)

- **Cảnh 2**: what-if thiếu **1.167.673 ₫** (thẻ kiểm tra trước khi chi: 1.167.112 ₫, lệch 561 ₫ giữa hai engine). Chi phí quy năm **18%/năm**, phí kỳ 33.000 ₫. Phí trễ trên 2.200.000 ₫: 115.500 / 231.000 / 346.500 / 462.000 ₫. Phương án chuyển bù 440.000 ₫ từ Dự phòng sang Giải trí.
- **Cảnh 3** (ví sạch): điểm **29 → 12**, trụ **26 ngày** (Dự phòng 13), thiếu 11.122.762 ₫. Làm sau cảnh 4 thì số khác (28 → 11, 21 ngày).
- **Cảnh 4** (#66 B): bản đề xuất v3 "2 giai đoạn, 4 bước, kịp hạn", bước làm ngay **362.000 ₫ từ Giải trí** sang Ăn uống (không dùng Dự phòng), Du lịch kịp **01/04/2027**. **BA phải đổi lời dẫn cảnh 4** (lời cũ nói bù từ Dự phòng). Lý do bước đã lưu chưa nêu thứ tự ưu tiên nguồn; chủ dự án xem "Vì sao" trên thẻ app.

## Ghi chú mở

- **#47 ngoài v40**: cổng planner thật không đạt (`buffer_to_jars` sau lọc rỗng; log tìm `input.sketch` nên thiếu giá trị thô). Giảm thiểu: **xóa bộ nhớ tài khoản giám khảo mỗi sáng** tới chung kết.
- **Mô tả Guardrail có chuỗi `?`** (`infra-cdk/lib/guardrail.ts`, #45): cố ý khớp bản CloudFormation đang lưu để không thay `GuardrailVersion`. Sau 03/12 tìm gốc lỗi mã hóa (bản template lưu có `?` ở mọi ký tự tiếng Việt: Gateway target, Memory, biến ledger).
- Chat "Lộ trình đề xuất mới bù Ăn uống bằng tiền từ đâu, vì sao chọn nguồn đó?" bị router xếp ngoài phạm vi; "Xem lộ trình đề xuất mới" hiện bản đang dùng chứ không phải bản đề xuất. Router không đổi ở v40, chưa mở issue.
- Video demo: MP4 v4 ở Drive, mã ở [video/](video/README.md). Cảnh 4 đổi nguồn bù nên phải render lại lần cuối; QR tự đăng nhập `giamkhao2` dùng mật khẩu hiện tại (đổi theo #35 thì tạo lại `video/login.local.json` theo [video/README.md](video/README.md) rồi render).

## Hạn

Freeze 01/12 (đã xong v40) · RC và eval cuối 02/12 (#34, #35) · **nộp trước 18:00 ngày 03/12** (#36, #37, #38) · chung kết 11/12.

## Việc kế tiếp

1. **Chủ dự án, trên trình duyệt**: đi lại 6 cảnh trên `giamkhao1` (màu thẻ, phí trễ, chi phí quy năm, "Vì sao" của bản đề xuất cảnh 4); kiểm tay chuỗi U1–U6 của #68 rồi đóng #68.
2. **BA**: sửa lời dẫn cảnh 4 theo #66 B và số cảnh 2, 3 ở trên ([demo-script](docs/plan/demo-script.md)); #71 kiểm số trên slide.
3. **#66 còn mở**: "Vì sao" chưa nêu thứ tự ưu tiên nguồn qua API. **#30 còn mở**: chưa có ví thật rơi vào vàng.
4. **RC 02/12**: #34 (eval cuối đầy đủ), #35 (đổi mật khẩu demo, trần SSM, preflight; **không** bật Aurora 0,5 ACU). Bỏ CORS localhost: truyền `-c extraCorsOrigins=` cho **cả** YofinaTools và YofinaIngest (#45).
5. **Nộp 03/12**: #36 (bộ nộp, video render lần cuối, link vào README), #37 (slide), #33 (số kinh doanh).
6. Còn mở: #53, #55, #65 (chờ quyết), #31; soát để đóng #2–#7, #9, #11, #13–#15, #19, #21, #23, #39. Dọn `spikes/` và PNG cũ chờ chủ dự án duyệt.
7. Sau 11/12: xóa snapshot `yofina-db-pre-v40-20261201` và `yofina-db-pre-0057-20261126`.

## Chính sách eval (chủ dự án chốt 28/11)

- **Sau mỗi đợt sửa đã deploy**: chạy golden phase 3 và 4 cùng bộ diễn đạt lại router; thực đo khoảng 1,0–1,3 USD (v37, v39), không phải 0,5–0,8 USD như ước lúc đầu. Bộ chạy có trần tiền và dừng khi lùi: `evals/results/v39-prep/budgeted_eval.py` trên máy chủ dự án (gitignored). Đợt v35 không được eval, nên 4 ca router lùi tới v36 mới lộ.
- **Đang sửa một ca**: `evals/run.py … --only <id>`, mỗi ca chạy một lần. Sửa router thì chạy `evals/paraphrase/run_router.py` trên máy (vài cent).
- **Eval đầy đủ** (khoảng 1,6–2 USD) chỉ chạy ở bản RC (#34).
- Mỗi lượt có thư mục `evals/results/<YYYYMMDD-HHMM>_v<NN>_<sha7>/` kèm `manifest.json`, và thêm một dòng vào [eval-report.md](docs/research/eval-report.md). Cách chạy ở [evals/README.md](evals/README.md).

## Đang chạy trên AWS (`ap-southeast-1`)

- Bảy stack Yofina `*_COMPLETE`; danh sách ở [docs/aws-resources.md](docs/aws-resources.md). App: `https://main.dcrwn4u7vqklo.amplifyapp.com`.
- Router Claude Haiku 4.5 (Nova 2 Lite dự phòng), planner Sonnet 4.6. Memory `yofina_memory` có hai strategy override (`preferences_vi`, `facts_vi`), hợp nhất bằng Haiku 4.5.
- Sáu tài khoản demo (`minh`, `lan`, `khoa`, `giamkhao1`–`3`); mật khẩu trong secret `yofina-demo-accounts`. **Mật khẩu đã lộ trong lịch sử chat 23/11: đổi trước buổi chấm (#35).** Chỉ `minh` thuộc nhóm `ops`. Lần đặt lại cuối: 01/12 trưa sau eval v40 (`minh`, `giamkhao1`–`3`, bộ nhớ cả bốn trống).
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
