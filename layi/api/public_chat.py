import json
from dataclasses import dataclass
from typing import Any, Dict, Optional

import httpx


@dataclass
class PublicChatSession:
    ok: bool
    session_id: str
    thread_id: str
    token: str
    expires_in_seconds: int


@dataclass
class PublicChatSendMessageResponse:
    ok: bool
    thread_id: str
    run_id: Optional[str] = None


class PublicChatClient:
    """Client for public guest chat (`/public/chat/*`)."""

    def __init__(self, base_url: str, timeout: float = 60.0):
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

    async def create_session(
        self,
        *,
        handle: str,
        origin: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> PublicChatSession:
        payload: Dict[str, Any] = {"handle": handle}
        if origin:
            payload["origin"] = origin
        if metadata is not None:
            payload["metadata"] = metadata

        res = await self.client.post("/public/chat/sessions", json=payload)
        data = self._handle_response(res)
        return PublicChatSession(
            ok=bool(data.get("ok")),
            session_id=str(data.get("session_id")),
            thread_id=str(data.get("thread_id")),
            token=str(data.get("token")),
            expires_in_seconds=int(data.get("expires_in_seconds") or 0),
        )

    async def send_message(
        self,
        *,
        token: str,
        session_id: str,
        message: str,
        thread_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> PublicChatSendMessageResponse:
        payload: Dict[str, Any] = {"session_id": session_id, "message": message}
        if thread_id:
            payload["thread_id"] = thread_id
        if metadata is not None:
            payload["metadata"] = metadata

        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
        res = await self.client.post("/public/chat/messages", json=payload, headers=headers)
        data = self._handle_response(res)
        return PublicChatSendMessageResponse(
            ok=bool(data.get("ok")),
            thread_id=str(data.get("thread_id")),
            run_id=data.get("run_id"),
        )

    async def mint_stream_cookie(
        self,
        *,
        token: str,
        session_id: str,
        thread_id: str,
    ) -> Dict[str, str]:
        payload = {"session_id": session_id, "thread_id": thread_id}
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
        res = await self.client.post("/public/chat/streams/mint", json=payload, headers=headers)
        self._handle_response(res)
        out: Dict[str, str] = {}
        for cookie in res.cookies.jar:
            if cookie.value is not None:
                out[cookie.name] = cookie.value
        return out


def create_public_chat_client(base_url: str, timeout: float = 60.0) -> PublicChatClient:
    return PublicChatClient(base_url=base_url, timeout=timeout)
