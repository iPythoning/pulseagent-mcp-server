# 交接状态 · HANDOFF（pulseagent-mcp-server）

> 任何 agent 开始工作前**必读**，结束工作前**必更新**。
> 本文件是当前任务状态的唯一权威来源；历史决策看 docs/adr/，历史变更看 git log。

## 2026-12-29 · 补齐 Glama 与 Official MCP Registry 清单（Wave 3D）

- 新增根目录 `glama.json`（maintainer `iPythoning`）与 `server.json`（遵循 `2025-12-11/server.schema.json`，`io.github.ipythoning/pulseagent-mcp-server` v0.1.0，PyPI stdio + `https://pulseagent.io/api/ax/mcp` streamable-http）。
- 验证：`bash deploy/gate.sh quick` PASS；`server.json` / `glama.json` 通过 schema 规则与零 CN/内网泄露校验；`https://pulseagent.io/api/ax/mcp` 实测 HTTP 200。
- 阻碍与下一步：实测 `https://pypi.org/pypi/pulseagent-mcp-server/json` 当前返回 404（尚未发包至 PyPI），待人工发包并 `git push` 后即可执行 `mcp-publisher publish` 与 Glama 自动索引。

## 2026-10-19 · 发版改走 scl ship → pulse:/srv/git（GitHub 永久弃用）

- 删 `.github/workflows/pr-check.yml`，改为 `deploy/gate.sh quick|full`（full = gitleaks + xserver python:3.12 `pip install -e .` + import）；`scionlite.gate` / pulse `gate.cmd` 已配。本仓无部署。
- 下一步：补真正的测试后加进 gate full。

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
