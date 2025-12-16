from typing import Any, Optional

from .api.public_webhooks import (
    PublicWebhookSendResponse,
    PublicWebhooksClient,
    build_public_webhook_headers,
    sign_public_webhook,
)


class LayiPublicWebhooks:
    def __init__(self, client: PublicWebhooksClient):
        self._client = client

    # Expose helpers for callers that need to interop elsewhere.
    sign = staticmethod(sign_public_webhook)
    build_headers = staticmethod(build_public_webhook_headers)

    async def send(
        self,
        *,
        handle: str,
        secret: str,
        payload: Any,
        thread_id: Optional[str] = None,
        timestamp: Optional[int] = None,
    ) -> PublicWebhookSendResponse:
        return await self._client.send(
            handle=handle,
            secret=secret,
            payload=payload,
            thread_id=thread_id,
            timestamp=timestamp,
        )
