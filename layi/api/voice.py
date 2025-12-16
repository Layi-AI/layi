from dataclasses import dataclass
from typing import Any, Dict, Optional

import httpx


@dataclass
class LivekitToken:
    identity: str
    access_token: str
    server_url: str


class VoiceClient:
    """Client for voice gateway (`/api/livekit/token`)."""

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

    async def mint_livekit_token(
        self,
        *,
        org_id: str,
        room: Optional[str] = None,
        identity: Optional[str] = None,
        bearer_token: Optional[str] = None,
    ) -> LivekitToken:
        payload: Dict[str, Any] = {"org_id": org_id}
        if room:
            payload["room"] = room
        if identity:
            payload["identity"] = identity

        headers = {"Accept": "application/json"}
        if bearer_token:
            headers["Authorization"] = f"Bearer {bearer_token}"

        res = await self.client.post("/api/livekit/token", json=payload, headers=headers)
        data = self._handle_response(res)
        return LivekitToken(
            identity=str(data.get("identity")),
            access_token=str(data.get("accessToken")),
            server_url=str(data.get("serverUrl")),
        )


def create_voice_client(base_url: str, timeout: float = 30.0) -> VoiceClient:
    return VoiceClient(base_url=base_url, timeout=timeout)
