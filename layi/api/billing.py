from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import httpx


@dataclass
class BillingSubscription:
    ok: bool
    status: str
    plan: Optional[str] = None
    data: Optional[Dict[str, Any]] = None


@dataclass
class BillingCheckStatus:
    ok: bool
    status: str
    data: Optional[Dict[str, Any]] = None


class BillingClient:
    """Read-only billing and usage endpoints (`/billing/*`)."""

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

    async def subscription(self) -> BillingSubscription:
        res = await self.client.get("/billing/subscription", headers=self._headers())
        data = self._handle_response(res)
        return BillingSubscription(
            ok=bool(data.get("ok")),
            status=str(data.get("status")),
            plan=data.get("plan"),
            data=data,
        )

    async def check_status(self) -> BillingCheckStatus:
        res = await self.client.get("/billing/check-status", headers=self._headers())
        data = self._handle_response(res)
        return BillingCheckStatus(
            ok=bool(data.get("ok")),
            status=str(data.get("status")),
            data=data,
        )

    async def usage_logs(self, *, limit: int = 100, cursor: Optional[str] = None) -> Dict[str, Any]:
        params: Dict[str, Any] = {"limit": limit}
        if cursor:
            params["cursor"] = cursor
        res = await self.client.get(
            "/billing/usage-logs", headers=self._headers(), params=params
        )
        return self._handle_response(res)

    async def credit_balance(self) -> Dict[str, Any]:
        res = await self.client.get("/billing/credit-balance", headers=self._headers())
        return self._handle_response(res)

    async def credit_history(self, *, limit: int = 100, cursor: Optional[str] = None) -> Dict[str, Any]:
        params: Dict[str, Any] = {"limit": limit}
        if cursor:
            params["cursor"] = cursor
        res = await self.client.get(
            "/billing/credit-history", headers=self._headers(), params=params
        )
        return self._handle_response(res)


def create_billing_client(base_url: str, api_key: str, timeout: float = 30.0) -> BillingClient:
    return BillingClient(base_url=base_url, api_key=api_key, timeout=timeout)
