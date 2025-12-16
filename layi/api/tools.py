from typing import Any, Dict, Optional

import httpx


class ToolsClient:
    """Client for tools endpoints (`/tools/*`)."""

    def __init__(self, base_url: str, api_key: str, timeout: float = 30.0):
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

    async def list_available(self, *, category: Optional[str] = None) -> Dict[str, Any]:
        params: Dict[str, Any] = {}
        if category:
            params["category"] = category
        res = await self.client.get(
            "/tools/available", headers=self._headers(), params=params or None
        )
        return self._handle_response(res)

    async def list_categories(
        self,
        *,
        category: Optional[str] = None,
        group: Optional[str] = None,
        requires_credentials: Optional[bool] = None,
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {}
        if category is not None:
            params["category"] = category
        if group is not None:
            params["group"] = group
        if requires_credentials is not None:
            params["requires_credentials"] = str(requires_credentials).lower()
        res = await self.client.get(
            "/tools/categories", headers=self._headers(), params=params or None
        )
        return self._handle_response(res)

    async def list_toolkits(self) -> Dict[str, Any]:
        res = await self.client.get("/tools/toolkits", headers=self._headers())
        return self._handle_response(res)

    async def get_toolkit_details(self, *, toolkit_id: str) -> Dict[str, Any]:
        res = await self.client.get(
            f"/tools/toolkits/{toolkit_id}", headers=self._headers()
        )
        return self._handle_response(res)

    async def integrate_toolkit(self, *, toolkit_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        res = await self.client.post(
            f"/tools/toolkits/{toolkit_id}/integrate", headers=self._headers(), json=payload
        )
        return self._handle_response(res)

    async def get_integration_status(self, *, integration_id: str) -> Dict[str, Any]:
        res = await self.client.get(
            f"/tools/integrations/{integration_id}/status", headers=self._headers()
        )
        return self._handle_response(res)

    async def register_mcp_server(self, *, payload: Dict[str, Any]) -> Dict[str, Any]:
        res = await self.client.post(
            "/tools/mcp/register-server", headers=self._headers(), json=payload
        )
        return self._handle_response(res)

    async def list_credentials(self) -> Dict[str, Any]:
        res = await self.client.get("/tools/credentials", headers=self._headers())
        return self._handle_response(res)

    async def add_credential(self, *, payload: Dict[str, Any]) -> Dict[str, Any]:
        res = await self.client.post(
            "/tools/credentials", headers=self._headers(), json=payload
        )
        return self._handle_response(res)

    async def test_credential(self, *, cred_id: str) -> Dict[str, Any]:
        res = await self.client.post(
            f"/tools/credentials/{cred_id}/test", headers=self._headers()
        )
        return self._handle_response(res)

    async def get_credential_config(self, *, service_name: str) -> Dict[str, Any]:
        res = await self.client.get(
            f"/tools/credentials/{service_name}/config", headers=self._headers()
        )
        return self._handle_response(res)

    async def list(self, *, include_disabled: bool = False) -> Dict[str, Any]:
        params = {"include_disabled": str(include_disabled).lower()}
        res = await self.client.get("/tools", headers=self._headers(), params=params)
        return self._handle_response(res)


def create_tools_client(base_url: str, api_key: str, timeout: float = 30.0) -> ToolsClient:
    return ToolsClient(base_url=base_url, api_key=api_key, timeout=timeout)
