from typing import Any, Dict, Optional

import httpx


class TemplatesClient:
    """Client for template endpoints (`/templates/*`)."""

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

    async def list_marketplace(
        self, *, query: Optional[str] = None, limit: int = 50, cursor: Optional[str] = None
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {"limit": limit}
        if query:
            params["query"] = query
        if cursor:
            params["cursor"] = cursor
        res = await self.client.get(
            "/templates/marketplace", headers=self._headers(), params=params
        )
        return self._handle_response(res)

    async def list_my(self, *, limit: int = 50, cursor: Optional[str] = None) -> Dict[str, Any]:
        params: Dict[str, Any] = {"limit": limit}
        if cursor:
            params["cursor"] = cursor
        res = await self.client.get("/templates/my", headers=self._headers(), params=params)
        return self._handle_response(res)

    async def get(self, *, template_id: str) -> Dict[str, Any]:
        res = await self.client.get(f"/templates/{template_id}", headers=self._headers())
        return self._handle_response(res)

    async def install(self, *, template_id: str, agent_id: str) -> Dict[str, Any]:
        payload = {"agent_id": agent_id}
        res = await self.client.post(
            f"/templates/{template_id}/install", headers=self._headers(), json=payload
        )
        return self._handle_response(res)


def create_templates_client(base_url: str, api_key: str, timeout: float = 60.0) -> TemplatesClient:
    return TemplatesClient(base_url=base_url, api_key=api_key, timeout=timeout)
