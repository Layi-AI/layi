from .api.knowledge_base import KnowledgeBaseClient


class LayiKnowledgeBase:
    def __init__(self, client: KnowledgeBaseClient):
        self._client = client

    async def list_entries(self, *, agent_id: str | None = None):
        return await self._client.list_entries(agent_id=agent_id)

    async def get_entry(self, *, entry_id: str):
        return await self._client.get_entry(entry_id=entry_id)
