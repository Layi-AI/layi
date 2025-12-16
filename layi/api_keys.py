from .api.api_keys import APIKeyCreateRequest
from .api.api_keys import APIKeyCreateResponse, APIKeyResponse
from .api.api_keys import APIKeysClient


class LayiAPIKeys:
    def __init__(self, client: APIKeysClient):
        self._client = client

    async def create(self, title: str, description: str | None = None, expires_at: str | None = None) -> APIKeyCreateResponse:
        return await self._client.create_api_key(
            APIKeyCreateRequest(title=title, description=description, expires_at=expires_at)
        )

    async def list(self) -> list[APIKeyResponse]:
        return await self._client.list_api_keys()

    async def revoke(self, key_id: str):
        return await self._client.revoke_api_key(key_id)

    async def delete(self, key_id: str):
        return await self._client.delete_api_key(key_id)
