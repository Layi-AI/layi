import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional, Union

import httpx


@dataclass
class PublicWebhookSendResponse:
    ok: bool
    thread_id: str
    workflow_id: str
    run_id: Optional[str] = None


def _json_bytes(payload: Any) -> bytes:
    if isinstance(payload, (bytes, bytearray)):
        return bytes(payload)
    if isinstance(payload, str):
        return payload.encode("utf-8")
    return json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")


def sign_public_webhook(*, secret: str, timestamp: Union[int, str], body: bytes) -> str:
    ts = str(timestamp)
    msg = ts.encode("utf-8") + b"." + (body or b"")
    return hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()


def build_public_webhook_headers(
    *,
    secret: str,
    body: bytes,
    timestamp: Optional[int] = None,
    thread_id: Optional[str] = None,
) -> Dict[str, str]:
    ts = int(timestamp or time.time())
    sig = sign_public_webhook(secret=secret, timestamp=ts, body=body)
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "X-Amos-Timestamp": str(ts),
        "X-Amos-Signature": sig,
    }
    if thread_id:
        headers["X-Amos-Thread-Id"] = thread_id
    return headers


class PublicWebhooksClient:
    """Client for `POST /public/webhooks/{handle}`."""

    def __init__(self, base_url: str, timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.client = httpx.AsyncClient(timeout=timeout, base_url=self.base_url)

    async def close(self) -> None:
        await self.client.aclose()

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

    async def send(
        self,
        *,
        handle: str,
        secret: str,
        payload: Any,
        thread_id: Optional[str] = None,
        timestamp: Optional[int] = None,
    ) -> PublicWebhookSendResponse:
        body = _json_bytes(payload)
        headers = build_public_webhook_headers(
            secret=secret, body=body, timestamp=timestamp, thread_id=thread_id
        )
        res = await self.client.post(f"/public/webhooks/{handle}", content=body, headers=headers)
        data = self._handle_response(res)
        return PublicWebhookSendResponse(
            ok=bool(data.get("ok")),
            thread_id=str(data.get("thread_id")),
            workflow_id=str(data.get("workflow_id")),
            run_id=data.get("run_id"),
        )


def create_public_webhooks_client(base_url: str, timeout: float = 30.0) -> PublicWebhooksClient:
    return PublicWebhooksClient(base_url=base_url, timeout=timeout)
