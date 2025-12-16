from .api.tools import ToolsClient


class LayiToolRegistry:
    def __init__(self, client: ToolsClient):
        self._client = client

    async def list(self, *, include_disabled: bool = False):
        return await self._client.list(include_disabled=include_disabled)

    async def list_available(self, *, category: str | None = None):
        return await self._client.list_available(category=category)

    async def list_toolkits(self):
        return await self._client.list_toolkits()

    async def list_categories(
        self,
        *,
        category: str | None = None,
        group: str | None = None,
        requires_credentials: bool | None = None,
    ):
        return await self._client.list_categories(
            category=category, group=group, requires_credentials=requires_credentials
        )

    async def get_toolkit_details(self, *, toolkit_id: str):
        return await self._client.get_toolkit_details(toolkit_id=toolkit_id)

    async def integrate_toolkit(self, *, toolkit_id: str, payload: dict):
        return await self._client.integrate_toolkit(toolkit_id=toolkit_id, payload=payload)

    async def get_integration_status(self, *, integration_id: str):
        return await self._client.get_integration_status(integration_id=integration_id)

    async def register_mcp_server(self, *, payload: dict):
        return await self._client.register_mcp_server(payload=payload)

    async def list_credentials(self):
        return await self._client.list_credentials()

    async def add_credential(self, *, payload: dict):
        return await self._client.add_credential(payload=payload)

    async def test_credential(self, *, cred_id: str):
        return await self._client.test_credential(cred_id=cred_id)

    async def get_credential_config(self, *, service_name: str):
        return await self._client.get_credential_config(service_name=service_name)
