# Layi SDK

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)

> [!WARNING]
> **This SDK is currently in early development and is NOT ready for production use.**
> 
> The API is subject to breaking changes, features may be incomplete, and documentation may be outdated. Use at your own risk.

A Python SDK that enables you to create, manage, and interact with Layi agents and threads.

## 📦 Installation

Install directly from the GitHub repository:

```bash
pip install "layi @ git+https://github.com/Layi-AI/layi.git@main"
```

Or using uv:

```bash
uv add "layi @ git+https://github.com/Layi-AI/layi.git@main"
```

## 🔧 Quick Start

```python
import asyncio
from layi import Layi

async def main():
    mcp_tools = Layi.MCPTools(
        "http://localhost:4000/mcp/",  # Point to any HTTP MCP server
        "Layi",
    )
    await mcp_tools.initialize()

    # Initialize the client
    client = Layi(api_key="your-api-key")

    # Create an agent
    agent = await client.Agent.create(
        name="My Assistant",
        system_prompt="You are a helpful AI assistant.",
        mcp_tools=[mcp_tools],
        allowed_tools=["get_wind_direction"],
    )

    # Create a conversation thread
    thread = await client.Thread.create()

    # Run the agent
    run = await agent.run("Hello, how are you?", thread)

    # Stream the response
    stream = await run.get_stream()
    async for chunk in stream:
        print(chunk, end="")

if __name__ == "__main__":
    asyncio.run(main())
```

## 🔑 Environment Setup

Set your API key via `LAYI_API_KEY` or pass `api_key=` when constructing `Layi`.

Optionally set a separate voice gateway base URL via `LAYI_VOICE_API_BASE` (or pass `voice_api_url=`).

## 🌐 Public Channels

### Public webhooks

```python
import asyncio
from layi import Layi

async def main():
    client = Layi(api_key="your-api-key")

    # Your `handle` and shared secret are configured server-side.
    res = await client.PublicWebhooks.send(
        handle="my-handle",
        secret="my-shared-secret",
        payload={"event": "ticket.created", "ticket_id": "123"},
    )
    print(res.thread_id, res.workflow_id)

asyncio.run(main())
```

### Public guest chat

```python
import asyncio
from layi import Layi

async def main():
    client = Layi(api_key="your-api-key")

    session = await client.PublicChat.create_session(handle="my-widget-handle", origin="https://example.com")
    await client.PublicChat.send_message(
        token=session.token,
        session_id=session.session_id,
        thread_id=session.thread_id,
        message="Hi!",
    )

asyncio.run(main())
```

## 💳 Billing (read-only)

```python
import asyncio
from layi import Layi

async def main():
    client = Layi(api_key="your-api-key")
    sub = await client.Billing.subscription()
    bal = await client.Billing.credit_balance()
    print(sub.status, bal)

asyncio.run(main())
```

## 🎙️ Live Voice (token mint)

```python
import asyncio
from layi import Layi

async def main():
    client = Layi(api_key="your-api-key", voice_api_url="https://voice.layi.ai")
    tok = await client.Voice.mint_livekit_token(org_id="org_123")
    print(tok.server_url)

asyncio.run(main())
```

## 🧰 Tools (recommended discovery path)

For custom MCP servers, prefer agent-service discovery (it reflects the agent’s stored enabled tools):

```python
import asyncio
from layi import Layi
from layi.tools import MCPTools

async def main():
    client = Layi(api_key="your-api-key")
    agent = await client.Agent.get("agent_id")

    mcp = MCPTools("https://my-mcp.example", name="My MCP")
    await mcp.initialize_via_agent_service(agents_client=agent._client, agent_id="agent_id")
    print(mcp.enabled_tools)

asyncio.run(main())
```

See `services/sdk/example/tools_smoke.py` for a runnable end-to-end snippet.

## 🧪 Running Examples

```bash
# Install dependencies
uv sync

# Run the main example
PYTHONPATH=$(pwd) uv run example/example.py
```
