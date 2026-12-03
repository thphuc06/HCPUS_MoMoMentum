# Cấu trúc thư mục dự án

Scaffold ngày 2026-11-21; phần cây thư mục cập nhật 03/12/2026. Khung FAST của AWS **chỉ dùng để tham khảo**, không kéo về (xem mục cuối).

## Cây thư mục

Cây thư mục hiện hành nằm ở [README gốc](../../README.md#cây-thư-mục), chỉ giữ một bản để khỏi lệch. Ngoài cây đó:

| Ở gốc repo | Là gì |
|---|---|
| `CLAUDE.md` | Chỉ mục cho AI agent |
| `HANDOFF.md` | Ảnh chụp trạng thái hiện tại, ghi đè cuối mỗi phiên |
| `pyproject.toml`, `uv.lock` | Workspace uv (thành viên: `libs/*`, `agent`, `ml`) |
| `package.json` | Chỉ công cụ hợp đồng (zod); không phải project frontend |
| `.github/` | CI GitHub Actions, chạy offline |

`pipelines/event/` và `pipelines/nightly/` chỉ có README; mã của hai nhịp ở `pipelines/forecast/`. `pipelines/weekly/` trống (đã cắt, [ADR-0004](../decisions/0004-lech-so-voi-proposal.md)).

## FAST chỉ để tham khảo

**Quyết định của chủ dự án (2026-11-21)**: không kéo hay copy FAST vào repo, và không dùng frontend của nó. Code tự viết theo tài liệu chính thức của từng dịch vụ/thư viện (thói quen số 2 trong [CLAUDE.md](../../CLAUDE.md)); FAST là một ví dụ để xem cách AWS nối Runtime, Gateway, Identity, Memory và Cognito bằng CDK khi cần. Điều này khác với proposal §8 và §14 ("khởi đầu từ khung FAST").

Hệ quả cho tên thư mục: `agent/` thay cho `patterns/yofina-agent/` (tên `patterns/` chỉ có nghĩa khi dùng FAST). `infra-cdk/`, `gateway/tools/`, `gateway/policies/` giữ nguyên vì tự chúng đã rõ nghĩa.

Phần dưới là ghi chú về layout của FAST, giữ lại để biết tìm gì ở đâu khi tham khảo.

**Đã kiểm chứng (2026-11-21)**: đọc trang repo chính thức [awslabs/fullstack-solution-template-for-agentcore](https://github.com/awslabs/fullstack-solution-template-for-agentcore) (README và danh sách thư mục `main`, `gateway/`, `patterns/`). Layout của FAST ở root:

- Thư mục: `frontend/`, `infra-cdk/`, `infra-terraform/`, `patterns/`, `gateway/`, `tools/`, `scripts/`, `test-scripts/`, `tests/` (có `unit/`, `integration/`), `docs/`, `docker/`, `vibe-context/`, `.mkdocs/`, `.github/` (và `.amazonq`, `.kiro`).
- File root: `README.md`, `pyproject.toml`, `Makefile`, `ruff.toml`, `requirements-dev.txt`, `.gitignore`, `CHANGELOG.md`, `VERSION`, `LICENSE` (Apache-2.0)…
- `patterns/` chứa: `agui-strands-agent`, `agui-langgraph-agent`, `strands-single-agent`, `langgraph-single-agent`, `claude-agent-sdk-single-agent`, `claude-agent-sdk-multi-agent`, `utils`.
- `gateway/` chứa `policies/` (ví dụ `policy.cedar`) và `tools/` (ví dụ `sample_tool/`); `infra-cdk/` chứa `bin/`, `lib/`, `lambdas/` và `config.yaml`; `frontend/` là React + TypeScript + Vite (Tailwind, shadcn/ui).
- FAST tự mô tả là **proof-of-value**, không phải giải pháp production.

**Chưa kiểm chứng**: nội dung bên trong các pattern AG-UI (chưa mở), cách dựng một tool trong `gateway/tools/` (README FAST trỏ sang `docs/GATEWAY.md`, chưa đọc), và bài AWS ML Blog về AG-UI/FAST (nội dung tải về bị cắt, chưa đọc được phần nói về FAST). Layout FAST có thể đã đổi so với lúc tra cứu.

### Tham khảo phần nào của FAST cho phần nào của repo

| Phần của repo này | Xem trong FAST |
|---|---|
| `infra-cdk/` | `infra-cdk/` (cách dựng Runtime, Gateway, Identity, Memory, Cognito bằng CDK) |
| `agent/` | `patterns/agui-strands-agent/` (Strands + AG-UI) |
| `gateway/tools/<nhóm>/` | `gateway/tools/sample_tool/` (Lambda làm target của Gateway) |
| `gateway/policies/` | `gateway/policies/` (ví dụ luật Cedar) |
| `frontend/` | Không copy frontend của FAST (React + Vite). Stack chọn theo tiêu chí "đẹp nhất", chưa chốt — xem [open-questions](../requirements/open-questions.md) |

## Quy ước

- Mỗi thư mục code cấp cao có README ngắn: chứa gì, ứng với mục/tính năng nào của proposal.
- Thư mục rỗng giữ lại bằng `.gitkeep` nếu cần (hiện README đã làm việc đó ở thư mục cấp cao).
- Thêm thư mục cấp cao mới → cập nhật cây trên, [README.md](../../README.md) và [CLAUDE.md](../../CLAUDE.md).
