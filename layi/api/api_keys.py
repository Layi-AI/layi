import httpx
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional, Type, TypeVar, cast


T = TypeVar("T")


@dataclass
class APIKeyCreateRequest:
    title: str
    description: Optional[str] = None
    expires_at: Optional[str] = None  # ISO-8601 timestamp string


@dataclass
class APIKeyResponse:
    key_id: str
    title: str
    description: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    revoked_at: Optional[str] = None
    expires_at: Optional[str] = None


@dataclass
class APIKeyCreateResponse(APIKeyResponse):
    key: str = ""


def _to_dict(obj: Any) -> Dict[str, Any]:
    if hasattr(obj, "__dataclass_fields__"):
        return {k: v for k, v in asdict(obj).items() if v is not None}
    if isinstance(obj, dict):
        return obj
    raise TypeError(f"Unsupported type: {type(obj)}")


def _from_dict(cls: Type[T], data: Dict[str, Any]) -> T:
    if not isinstance(data, dict):
        raise TypeError(f"Expected dict, got {type(data)}")
    if hasattr(cls, "__dataclass_fields__"):
        filtered = {k: v for k, v in data.items() if k in getattr(cls, "__dataclass_fields__")}
        return cls(**filtered)  # type: ignore[arg-type]
    return cast(T, data)


class APIKeysClient:
    """SDK client for Layi API key management."""

    def __init__(
        self,
        base_url: str,
        auth_token: Optional[str] = None,
        custom_headers: Optional[Dict[str, str]] = None,
        timeout: float = 30.0,
    ):
        self.base_url = base_url.rstrip("/")

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if auth_token:
            headers["X-API-Key"] = auth_token
        if custom_headers:
            headers.update(custom_headers)

        self.client = httpx.AsyncClient(headers=headers, timeout=timeout, base_url=self.base_url)

    async def close(self):
        await self.client.aclose()

    def _handle_response(self, response: httpx.Response):
        if response.status_code >= 400:
            try:
                error_detail = response.json().get("detail", f"HTTP {response.status_code}")
            except Exception:
                error_detail = f"HTTP {response.status_code}"
            raise httpx.HTTPStatusError(
                f"API request failed: {error_detail}",
                request=response.request,
                response=response,
            )
        return response.json()

    async def create_api_key(self, request: APIKeyCreateRequest) -> APIKeyCreateResponse:
        res = await self.client.post("/api-keys", json=_to_dict(request))
        data = self._handle_response(res)
        return _from_dict(APIKeyCreateResponse, data)

    async def list_api_keys(self) -> List[APIKeyResponse]:
        res = await self.client.get("/api-keys")
        data = self._handle_response(res)
        if not isinstance(data, list):
            return []
        out: List[APIKeyResponse] = []
        for item in data:
            if isinstance(item, dict):
                parsed = _from_dict(APIKeyResponse, item)
                out.append(parsed)
        return out

    async def revoke_api_key(self, key_id: str) -> Dict[str, Any]:
        res = await self.client.patch(f"/api-keys/{key_id}/revoke")
        return self._handle_response(res)

    async def delete_api_key(self, key_id: str) -> Dict[str, Any]:
        res = await self.client.delete(f"/api-keys/{key_id}")
        return self._handle_response(res)


def create_api_keys_client(
    base_url: str,
    auth_token: Optional[str] = None,
    custom_headers: Optional[Dict[str, str]] = None,
    timeout: float = 30.0,
) -> APIKeysClient:
    return APIKeysClient(
        base_url=base_url,
        auth_token=auth_token,
        custom_headers=custom_headers,
        timeout=timeout,
    )
