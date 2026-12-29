# 交接状态 · HANDOFF（pulseagent-mcp-server）

> 任何 agent 开始工作前**必读**，结束工作前**必更新**。
> 本文件是当前任务状态的唯一权威来源；历史决策看 docs/adr/，历史变更看 git log。

## 2026-12-29 · 合并 `origin/main` (v0.2.0) 并产出 PyPI 即发构建包（Wave 4）

- 合并 `origin/main`（`506c8ee`，含 PR #1/#2 v0.2.0 CLI/MCP/Skill、9/9 unittest、`hatchling` wheel 配置与 MIT+No-Claude 许可）与本地 `6c05c5d`（`glama.json`、`server.json`、`deploy/gate.sh`），无 force push、零丢弃历史提交。
- 将 `server.json` 同步至 `v0.2.0` 与 `PULSEAGENT_API_KEY` 契约并通过 `mcp-publisher validate server.json`。
- 验证：`unittest discover -s tests -v` 9/9 PASS、`bash deploy/gate.sh quick` PASS、`uv build` 产出干净 `pulseagent_mcp_server-0.2.0-py3-none-any.whl` 与 `pulseagent_mcp_server-0.2.0.tar.gz` 并经隔离 venv 安装冒烟通过。
- 阻碍与下一步：`pypi.org/pypi/pulseagent-mcp-server/json` 实测 404（包名未占用），本机无 `PYPI_API_TOKEN` / `~/.pypirc`；待 `@deploy-shipper` 推送 `main` 并由老板录入 PyPI Token 后即可执行 `uv publish` 与 `mcp-publisher publish`。

## 2026-12-29 · 补齐 Glama 与 Official MCP Registry 清单（Wave 3D）

- 新增根目录 `glama.json`（maintainer `iPythoning`）与 `server.json`（遵循 `2025-12-11/server.schema.json`，`io.github.ipythoning/pulseagent-mcp-server` v0.1.0，PyPI stdio + `https://pulseagent.io/api/ax/mcp` streamable-http）。
- 验证：`bash deploy/gate.sh quick` PASS；`server.json` / `glama.json` 通过 schema 规则与零 CN/内网泄露校验；`https://pulseagent.io/api/ax/mcp` 实测 HTTP 200。
- 阻碍与下一步：实测 `https://pypi.org/pypi/pulseagent-mcp-server/json` 当前返回 404（尚未发包至 PyPI），待人工发包并 `git push` 后即可执行 `mcp-publisher publish` 与 Glama 自动索引。

## 2026-10-19 · 发版改走 scl ship → pulse:/srv/git

- 新增 `deploy/gate.sh quick|full`（full = gitleaks + xserver python:3.12 `pip install -e .` + import）；`scionlite.gate` / pulse `gate.cmd` 已配。本仓无部署。

## 当前接管索引（2026-10-15）
- 已批准：外部智能体服务试点；本仓负责 CLI、MCP 与可安装 Skill，服务端 [PulseAgent PR #722](https://github.com/iPythoning/PulseAgent/pull/722)。跨仓总览与后续生产接续以 PulseAgent 原 HANDOFF 为准。
- 已合并：本仓 [PR #1](https://github.com/iPythoning/pulseagent-mcp-server/pull/1)，main `0384b6cac12f9d264a53e5af7191ea4d0b6c2146`；0.2.0 专用服务鉴权、持久客户简报、幂等重试与迁移说明已交付。
- 验证：9/9 unittest（含官方 MCP 2.3.0 stdio/CLI 子进程）；wheel 干净安装、合并 SHA 的公开 Git 安装、内置 Skill、skill-lint 通过；CI run 38793647171 全绿，Debian Python/Gitleaks 临时目录冲突已修复。
- 发布：`v0.2.0` GitHub release 保持 draft，target `0384b6ca`，已上传 wheel，SHA256 `dea2d71663d9421cda8be249030e75bc64b52576da08d06da7d6a9d8624beeb3`；未发布 PyPI。README 明示服务端尚未上线，不能将安装成功当生产业务成功。
- 阻碍：主服务 docs 上传被 GitHub 账户 artifact quota 拦住；其余主 PR 检查通过。125 私有仓 artifacts 全 0，无安全清理目标，待账户 Billing 核实；未绕过门禁。真实账户验收另待用户在已移交的 TaskSpace 16 登录。
- 下一步：主服务按原 HANDOFF 完成 CI/CD 与生产公开入口回验后发布此 draft，并验证公开下载 SHA256。

## 项目速览

- 路径：`~/_projects_by_logic/pulseagent-mcp-server`
- 技术栈：Python
- 远程：`gitserver` = `pulse:/srv/git/pulseagent-mcp-server.git`
- 当前分支：`main`
- 最后活动：2026-07-31

## 仓库速览（自动提取，供冷启动）






> 以下内容由 `agents-enrich-handoff.py` 从**本仓库文件**自动提取，只含事实，不含推测。
> 「当前目标 / 下一步」仍需人工填写——脚本无法知道你这轮要做什么。

### 这是什么

[MCP (Model Context Protocol)](https://modelcontextprotocol.io) server for [PulseAgent](https://pulseagent.io) — the AI digital workforce platform. Lets you manage agents, CRM contacts, sales pipelines, and SDR trials directly from Claude Code, Cursor, or Codex.

（package.json 描述：MCP server for PulseAgent — AI digital workforce platform）

### 目录与文件构成

顶层：`AGENTS.md`、`CHANGELOG.md`、`CLAUDE.md`、`GEMINI.md`、`LICENSE`、`README.md`、`cliff.toml`、`docs/`、`pyproject.toml`、`src/`

主要文件类型：`.md` × 10、`.toml` × 2、`.py` × 2

## 如何验证（基线，动手前先跑一次）

- ⚠️ **本仓库尚无自动化验证命令。** 首个接手的 agent 必须补上，或在此显式写明手工冒烟步骤。

## 当前目标

> ⚠️ **待人工确认**：下次接手的 agent 请与用户确认本轮目标与验收标准后填写，不要凭猜测动手。

## 已完成（最近 10 次提交 · 自动生成于 2026-08-01）

- `fb95a15` chore: add git-cliff changelog generation（2026-07-31）
- `f49bec4` Initial release: PulseAgent MCP server（2026-04-11）

## 进行中 / 未提交改动（自动生成于 2026-08-01）

- ` M .gitignore`

## 已知坑 / 注意事项

（待补充：踩过的坑写这里，比写在对话里有用一万倍）

## 下一步

（待补充）

## 最近交接记录

| 日期 | 操作者 | 摘要 |
|---|---|---|
| 2026-08-01 | agents-handoff.sh | 初始化交接状态（含真实 git 基线）|
