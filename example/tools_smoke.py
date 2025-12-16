import asyncio
import os

from layi import Layi
from layi.tools import MCPTools


async def main():
    api_key = os.environ.get("LAYI_API_KEY")
    if not api_key:
        raise RuntimeError("Set LAYI_API_KEY")

    api_base = os.environ.get("LAYI_API_BASE", "https://agent.layi.ai")
    client = Layi(api_key=api_key, api_url=api_base)

    # 1) Platform tool registry listing (via agent-service -> tools-gateway)
    available = await client.ToolRegistry.list_available()
    print("available tools keys:", list(available.keys()))

    # 2) Custom MCP tools discovery for a specific agent (recommended path)
    # Requires an existing agent id and an MCP server URL.
    agent_id = os.environ.get("LAYI_AGENT_ID")
    mcp_url = os.environ.get("LAYI_MCP_URL")
    if agent_id and mcp_url:
        agent = await client.Agent.get(agent_id)
        mcp = MCPTools(mcp_url, name="Custom MCP")
        await mcp.initialize_via_agent_service(
            agents_client=agent._client,
            agent_id=agent_id,
            mcp_type=os.environ.get("LAYI_MCP_TYPE", "sse"),
        )
        print("enabled tools:", mcp.enabled_tools)

        # Example update: enable only the currently enabled set (no-op)
        await agent.update_custom_mcp_tools(
            mcp_url=mcp_url,
            mcp_type=os.environ.get("LAYI_MCP_TYPE", "sse"),
            enabled_tools=mcp.enabled_tools,
        )
        print("updated custom MCP tools")


if __name__ == "__main__":
    asyncio.run(main())
