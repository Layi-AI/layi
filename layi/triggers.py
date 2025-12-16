from .api.triggers import TriggersClient


class LayiTriggers:
    def __init__(self, client: TriggersClient):
        self._client = client

    async def list_providers(self):
        return await self._client.list_providers()

    async def list(self, *, agent_id: str | None = None):
        return await self._client.list(agent_id=agent_id)

    async def get(self, *, trigger_id: str):
        return await self._client.get(trigger_id=trigger_id)

    async def list_workflows(self, *, trigger_id: str):
        return await self._client.list_workflows(trigger_id=trigger_id)
