"""PulseAgent MCP Server.

Exposes PulseAgent platform capabilities as MCP tools for Claude Code, Cursor, and Codex.
"""

import os
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "PulseAgent",
    description="Interact with PulseAgent — AI digital workforce platform. Manage agents, CRM contacts, pipelines, and SDR trials.",
)

API_URL = os.environ.get("PULSEAGENT_API_URL", "https://pulseagent.io/app/api")
API_TOKEN = os.environ.get("PULSEAGENT_API_TOKEN", "")


def _headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }


async def _get(path: str, params: dict[str, Any] | None = None) -> dict:
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.get(f"{API_URL}{path}", headers=_headers(), params=params)
        r.raise_for_status()
        return r.json()


async def _post(path: str, json: dict[str, Any] | None = None) -> dict:
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(f"{API_URL}{path}", headers=_headers(), json=json)
        r.raise_for_status()
        return r.json()


# ── Tool 1: List Agents ──


@mcp.tool()
async def list_agents() -> list[dict]:
    """List all AI digital workers (agents) for the current tenant.

    Returns a list of agents with their id, name, type, status, model, and description.
    """
    agents = await _get("/agents")
    return [
        {
            "id": a["id"],
            "name": a["name"],
            "type": a.get("agent_type", ""),
            "status": a.get("status", ""),
            "model": a.get("primary_model_name", ""),
            "description": a.get("description", ""),
        }
        for a in agents
    ]


# ── Tool 2: Chat with Agent ──


@mcp.tool()
async def chat_with_agent(agent_id: str, message: str) -> dict:
    """Send a message to an agent and get a response.

    Creates a new chat session and sends the message. Returns the agent's reply.

    Args:
        agent_id: UUID of the agent to chat with. Use list_agents to find agent IDs.
        message: The message to send to the agent.
    """
    # 1. Create a new session
    session = await _post(f"/api/agents/{agent_id}/sessions", json={"title": message[:50]})
    session_id = session["id"]

    # 2. Send message via WebSocket is the primary path, but we can use the
    #    gateway send-message for a synchronous HTTP round-trip.
    #    Alternatively, post to the openclaw bridge for a complete response.
    #    We use a direct POST to the internal chat endpoint.
    async with httpx.AsyncClient(timeout=120) as client:
        # Use the websocket-compatible HTTP fallback: post message and poll for response
        # The most reliable HTTP path is the OpenClaw bridge (OpenAI-compatible)
        r = await client.post(
            f"{API_URL}/v1/chat/completions",
            headers=_headers(),
            json={
                "model": f"pulseagent:{agent_id}",
                "messages": [{"role": "user", "content": message}],
                "stream": False,
            },
        )
        if r.status_code == 200:
            data = r.json()
            choices = data.get("choices", [])
            reply = choices[0]["message"]["content"] if choices else "(no response)"
            return {
                "session_id": session_id,
                "agent_id": agent_id,
                "reply": reply,
                "usage": data.get("usage"),
            }

        # Fallback: return session info so user can chat via UI
        return {
            "session_id": session_id,
            "agent_id": agent_id,
            "reply": "(Agent created a session but HTTP chat is not available. Use the PulseAgent UI to continue.)",
            "chat_url": f"https://pulseagent.io/app/agents/{agent_id}/chat?session={session_id}",
        }


# ── Tool 3: List CRM Contacts ──


@mcp.tool()
async def list_crm_contacts(
    search: str = "",
    country: str = "",
    source: str = "",
    page: int = 1,
    size: int = 20,
) -> dict:
    """List CRM contacts with optional filters.

    Args:
        search: Search by name, company, or email.
        country: Filter by country.
        source: Filter by lead source (e.g. 'linkedin', 'website', 'referral').
        page: Page number (default 1).
        size: Page size (default 20, max 100).
    """
    params: dict[str, Any] = {"page": page, "size": min(size, 100)}
    if search:
        params["search"] = search
    if country:
        params["country"] = country
    if source:
        params["source"] = source

    data = await _get("/crm/contacts", params=params)
    return {
        "total": data.get("total", 0),
        "page": data.get("page", page),
        "contacts": [
            {
                "id": c["id"],
                "name": c.get("name", ""),
                "company": c.get("company", ""),
                "email": c.get("email", ""),
                "phone": c.get("phone", ""),
                "country": c.get("country", ""),
                "industry": c.get("industry", ""),
                "source": c.get("source", ""),
                "tags": c.get("tags", []),
                "deals": c.get("deals", []),
                "created_at": c.get("created_at", ""),
            }
            for c in data.get("items", [])
        ],
    }


# ── Tool 4: Create CRM Contact ──


@mcp.tool()
async def create_crm_contact(
    name: str,
    email: str = "",
    company: str = "",
    phone: str = "",
    country: str = "",
    industry: str = "",
    source: str = "",
    tags: list[str] | None = None,
) -> dict:
    """Create a new CRM contact.

    Args:
        name: Contact's full name (required).
        email: Email address.
        company: Company name.
        phone: Phone number.
        country: Country code or name.
        industry: Industry sector.
        source: Lead source (e.g. 'linkedin', 'website', 'cold_email', 'referral').
        tags: List of tags for categorization.
    """
    body: dict[str, Any] = {"name": name}
    if email:
        body["email"] = email
    if company:
        body["company"] = company
    if phone:
        body["phone"] = phone
    if country:
        body["country"] = country
    if industry:
        body["industry"] = industry
    if source:
        body["source"] = source
    if tags:
        body["tags"] = tags

    return await _post("/crm/contacts", json=body)


# ── Tool 5: Get Pipeline Stats ──


@mcp.tool()
async def get_pipeline_stats() -> dict:
    """Get CRM pipeline statistics.

    Returns total contacts, total deals, and a breakdown by pipeline stage
    with count and value for each stage.
    """
    data = await _get("/crm/stats")
    return {
        "total_contacts": data.get("contacts", 0),
        "total_deals": data.get("deals", 0),
        "pipeline": data.get("pipeline", {}),
    }


# ── Tool 6: Get Trial Status ──


@mcp.tool()
async def get_trial_status() -> dict:
    """Check SDR (Sales Development Representative) trial status.

    Returns the current state of the WhatsApp SDR trial for your tenant,
    including status, endpoint, expiration, and days remaining.
    """
    data = await _get("/fly/trial/status")
    return {
        "status": data.get("status", "unknown"),
        "app_name": data.get("app_name"),
        "endpoint": data.get("endpoint"),
        "expires_at": data.get("expires_at"),
        "days_remaining": data.get("days_remaining"),
        "machine_state": data.get("machine_state"),
    }


def main():
    mcp.run()


if __name__ == "__main__":
    main()
