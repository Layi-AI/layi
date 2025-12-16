from .api.voice import LivekitToken, VoiceClient


class LayiVoice:
    def __init__(self, client: VoiceClient):
        self._client = client

    async def mint_livekit_token(
        self,
        *,
        org_id: str,
        room: str | None = None,
        identity: str | None = None,
        bearer_token: str | None = None,
    ) -> LivekitToken:
        return await self._client.mint_livekit_token(
            org_id=org_id, room=room, identity=identity, bearer_token=bearer_token
        )
