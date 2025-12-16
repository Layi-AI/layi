import asyncio
import unittest

from layi.tools import MCPTools


class _Tool:
    def __init__(self, name: str, enabled: bool):
        self.name = name
        self.enabled = enabled


class _Resp:
    def __init__(self, tools):
        self.tools = tools


class _FakeAgentsClient:
    async def get_custom_mcp_tools(self, agent_id: str, mcp_url: str, mcp_type: str = "sse", headers=None):
        self.last = {
            "agent_id": agent_id,
            "mcp_url": mcp_url,
            "mcp_type": mcp_type,
            "headers": headers,
        }
        return _Resp([_Tool("a", True), _Tool("b", False), _Tool("c", True)])


class TestMCPToolsInitViaAgentService(unittest.TestCase):
    def test_initializes_enabled_tools(self):
        async def run():
            fake = _FakeAgentsClient()
            mcp = MCPTools("https://mcp.example", name="X")
            await mcp.initialize_via_agent_service(
                agents_client=fake,
                agent_id="agent_1",
                mcp_type="sse",
            )
            self.assertEqual(mcp.enabled_tools, ["a", "c"])
            self.assertTrue(mcp._initialized)

        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
