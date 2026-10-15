# 交接状态 · HANDOFF（pulseagent-mcp-server）

> 任何 agent 开始工作前**必读**，结束工作前**必更新**。
> 本文件是当前任务状态的唯一权威来源；历史决策看 docs/adr/，历史变更看 git log。


## 当前接管索引（2026-10-15）
- 已批准：外部智能体服务试点；本仓负责 CLI、MCP 与可安装 Skill，服务端在 PulseAgent 仓的 `feat/external-agent-service`。
- 已实现：0.2.0 专用 pa_live_ 服务鉴权客户端、持久客户简报与查询、幂等重试；旧 JWT/聊天/试用工具迁移见 README。
- 验证：`python -m unittest discover -s tests -v` 9/9 通过；含官方 MCP 2.3.0 stdio 与 CLI 真实子进程；wheel 干净安装和内置 Skill 通过，skill-lint 零警告。
- 发布：PR #1；首轮 CI 在 Debian Python 安装与 Gitleaks 固定临时目录失败（未执行测试），已改便携 uv + 隔离 CLI 扫描，待重跑；未宣称 PyPI 发布或生产业务成功。
- 下一步：合并门禁、公开源码安装、真实服务端联调与生产验收；跨仓总览以 PulseAgent 原 HANDOFF 为准。

## 项目速览

- 路径：`~/_projects_by_logic/01-paibao-pulseagent/pulseagent-mcp-server`
- 技术栈：Python
- 远程：https://github.com/iPythoning/pulseagent-mcp-server.git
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
