# PulseAgent agent clients

CLI, MCP tools, and an installable Agent Skill for creating **source-linked customer briefs from existing PulseAgent CRM records and saved research**. A2A clients can call the same hosted service through its Agent Card.

**Rollout status:** client version 0.2 is available from this repository; the hosted service rollout is still pending. The GitHub release remains a draft until the production service is verified. Installation alone does not yet provide production access.

The service saves a retrievable brief. It does not find new leads, fetch fresh research, change CRM contacts, or send outreach. No matching records returns an empty result with an explicit limitation.

## Install

Requires Python 3.11 or newer. Install from this public repository:

```sh
git clone https://github.com/iPythoning/pulseagent-mcp-server.git
cd pulseagent-mcp-server
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
pulseagent --help
```

For reproducible deployments, check out a reviewed commit or release before installation. The repository is the supported distribution source for this version; these instructions do not assume that version 0.2 is available on PyPI.

## Authorize

In [PulseAgent Enterprise](https://pulseagent.io/app/enterprise#agent-service), create a **service API key**, store the one-time value in your credential manager, and have it inject `PULSEAGENT_API_KEY` into the CLI or MCP process. Revoke the key on that page when access is no longer needed.

Never paste keys into an agent conversation, command argument, committed config, or debug log. Browser login tokens and employee connection keys are different credentials and are not accepted here.

| Environment variable | Purpose |
| --- | --- |
| `PULSEAGENT_API_KEY` | Service key, provided at runtime by your credential manager |
| `PULSEAGENT_API_URL` | Optional API base; defaults to `https://pulseagent.io/app/api` |

Custom endpoints must use HTTPS; HTTP is accepted only on loopback for local testing. Redirects are not followed with credentials. The client does not use ambient proxy environment variables.

## CLI

```sh
pulseagent capabilities
pulseagent brief --query "solar" --country "Nigeria"
pulseagent brief --query "solar" --request-id "<UUID>"
pulseagent task "<task UUID>"
```

`capabilities` verifies authorization and returns current server limits. Omit `--limit` to use the server default. Provide at least a query or country. Success is JSON on stdout; service errors are JSON on stderr with exit status 1 (command syntax errors use status 2).

Retain the returned `request_id`. After a timeout, repeat the exact input with the same request ID to retrieve the same persisted result. Changed input with the same ID returns a conflict. A new request ID creates a new snapshot. `pulseagent cancel "<task UUID>"` requests cancellation; these synchronous briefs are already completed and return `task_not_cancelable`.

Results include task ID, source-linked facts, missing evidence, limitations, matched/returned counts, and usage. Record update time does not mean independent verification time. Inspect the result before relying on saved research.

## MCP

Configure your MCP host to launch the installed `pulseagent-mcp-server` command over stdio. Have your credential manager inject `PULSEAGENT_API_KEY` into that process. A host using JSON server configuration can use the following command block; adapt the surrounding configuration to that host:

```json
{
  "mcpServers": {
    "pulseagent": {
      "command": "/absolute/path/to/.venv/bin/pulseagent-mcp-server"
    }
  }
}
```

| Tool | Purpose |
| --- | --- |
| `get_capabilities` | Verify access and discover current inputs and limits |
| `create_customer_brief` | Persist a brief; requires UUID `request_id` and query or country |
| `get_task` | Retrieve your task by UUID |
| `cancel_task` | Request cancellation; completed tasks cannot be canceled |

Try: “Using my existing PulseAgent records, prepare a brief on solar companies in Nigeria. Include the sources and gaps.” Creation is marked as a non-destructive write because it persists a task; it does not change CRM records. Service errors become MCP tool errors, not successful fallback replies.

## Agent Skill

Install [skills/pulseagent-crm-brief](skills/pulseagent-crm-brief/SKILL.md) into your agent host's supported skill directory. The directory is self-contained; the client must also be installed and authorized. The same Skill is included in the Python wheel at `pulseagent_mcp/skills/pulseagent-crm-brief/SKILL.md`.

The Skill guides criteria selection, idempotent retries, evidence checks, and honest zero-result handling. It uses `--source skill` for invocation attribution; source labels never grant permissions.

## A2A

Discover the hosted service at [the Agent Card](https://pulseagent.io/.well-known/agent-card.json). Use its advertised interface URL, protocol version, security scheme and skills; do not infer streaming or push support. The server supports A2A 1.0 HTTP+JSON for the same `crm_brief` task. Send structured data with `kind`, a UUID `request_id`, and `query` or `country`; consult the [service documentation](https://doc.pulseagent.io/) for the current wire example.

The API key identifies the user and tenant. Clients cannot choose another tenant. CLI/MCP/A2A share task ownership and result semantics. The installable Skill above and the skills listed in an A2A Agent Card are different concepts.

## Migration from 0.1

Version 0.2 replaces the earlier experimental JWT-based tool set. `PULSEAGENT_API_TOKEN` is no longer used. Create a service key and configure `PULSEAGENT_API_KEY` instead. Reinstall and refresh your host's tool list.

The old `list_agents`, `chat_with_agent`, `create_crm_contact`, pipeline and trial tools are not advertised by this release: their routes/credentials did not form a verified external service contract. Existing-contact review now uses `create_customer_brief`; this release has no chat, CRM-write, or trial-management replacement. Use the PulseAgent application for those actions.

## Verify

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

Tests use synthetic data and keys, exercise CLI and official MCP stdio transport against a local fixture, and check errors, retries, and credential handling. They do not prove production access or marketing conversion.

MIT licensed.

## License

MIT with an additional No-Claude restriction. See [LICENSE](LICENSE). Versions published before this change remain available under the MIT License.
