from typing import Any, Dict, Optional

import httpx


class TriggersClient:
    """Client for triggers endpoints (`/triggers/*`)."""

    def __init__(self, base_url: str, api_key: str, timeout: float = 60.0):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.client = httpx.AsyncClient(timeout=timeout, base_url=self.base_url)

    async def close(self) -> None:
        await self.client.aclose()

    def _headers(self) -> Dict[str, str]:
        return {"X-API-Key": self.api_key, "Accept": "application/json"}

    def _handle_response(self, response: httpx.Response) -> Dict[str, Any]:
        if response.status_code >= 400:
            try:
                detail = response.json().get("detail", response.text)
            except Exception:
                detail = response.text
            raise httpx.HTTPStatusError(
                f"API request failed: {detail}",
                request=response.request,
                response=response,
            )
        data = response.json()
        return data if isinstance(data, dict) else {"data": data}

    async def list_providers(self) -> Dict[str, Any]:
        res = await self.client.get("/triggers/providers", headers=self._headers())
        return self._handle_response(res)

    async def list(self, *, agent_id: Optional[str] = None) -> Dict[str, Any]:
        params: Dict[str, Any] = {}
        if agent_id:
            params["agent_id"] = agent_id
        res = await self.client.get("/triggers", headers=self._headers(), params=params)
        return self._handle_response(res)

    async def get(self, *, trigger_id: str) -> Dict[str, Any]:
        res = await self.client.get(f"/triggers/{trigger_id}", headers=self._headers())
        return self._handle_response(res)

    async def list_workflows(self, *, trigger_id: str) -> Dict[str, Any]:
        res = await self.client.get(
            f"/triggers/{trigger_id}/workflows", headers=self._headers()
        )
        return self._handle_response(res)


def create_triggers_client(base_url: str, api_key: str, timeout: float = 60.0) -> TriggersClient:
    return TriggersClient(base_url=base_url, api_key=api_key, timeout=timeout)
