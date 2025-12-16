from typing import Any, Dict, Optional

from .api.public_chat import PublicChatClient, PublicChatSendMessageResponse, PublicChatSession


class LayiPublicChat:
    def __init__(self, client: PublicChatClient):
        self._client = client

    async def create_session(
        self, *, handle: str, origin: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None
    ) -> PublicChatSession:
        return await self._client.create_session(handle=handle, origin=origin, metadata=metadata)

    async def send_message(
        self,
        *,
        token: str,
        session_id: str,
        message: str,
        thread_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> PublicChatSendMessageResponse:
        return await self._client.send_message(
            token=token,
            session_id=session_id,
            message=message,
            thread_id=thread_id,
            metadata=metadata,
        )

    async def mint_stream_cookie(self, *, token: str, session_id: str, thread_id: str) -> Dict[str, str]:
        return await self._client.mint_stream_cookie(token=token, session_id=session_id, thread_id=thread_id)
