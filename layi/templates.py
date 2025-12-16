from .api.templates import TemplatesClient


class LayiTemplates:
    def __init__(self, client: TemplatesClient):
        self._client = client

    async def list_marketplace(self, *, query: str | None = None, limit: int = 50, cursor: str | None = None):
        return await self._client.list_marketplace(query=query, limit=limit, cursor=cursor)

    async def list_my(self, *, limit: int = 50, cursor: str | None = None):
        return await self._client.list_my(limit=limit, cursor=cursor)

    async def get(self, *, template_id: str):
        return await self._client.get(template_id=template_id)

    async def install(self, *, template_id: str, agent_id: str):
        return await self._client.install(template_id=template_id, agent_id=agent_id)
