# Changelog

All notable changes to this project will be documented in this file.

## [unreleased]

### <!-- 0 -->🚀 Features

- Provide verified agent clients for saved customer briefs

### <!-- 10 -->📦 Miscellaneous

- Add Buy Me a Coffee placements
- Add Buy Me a Coffee link
- Add Buy Me a Coffee + AutoGlobal sponsor links
- Initial release: PulseAgent MCP server

MCP server exposing 6 tools for interacting with the PulseAgent platform:
- list_agents, chat_with_agent, list_crm_contacts, create_crm_contact,
  get_pipeline_stats, get_trial_status

Compatible with Claude Code, Cursor, and Codex.

Co-Authored-By: Claude Opus 4.6 (1M context) <noreply@anthropic.com>

### <!-- 4 -->📝 Documentation

- AGENTS.md 增补工程原则与安全红线（谨慎兼容版）
- **handoff:** 补入从仓库自身提取的冷启动上下文
- HANDOFF 路径改为绝对路径
- 部署跨 agent 交接协议（AGENTS.md + HANDOFF + ADR + 厂商指针）

### <!-- 7 -->🏗️ Chores

- Gitignore 更新
- Add git-cliff changelog generation

### <!-- 8 -->🔄 CI/CD

- Use portable Python and isolated secret scanning on Debian
- Verify CLI and MCP contracts on the shared runner policy
- 补 PR 门禁（gitleaks + 可安装性检查）


