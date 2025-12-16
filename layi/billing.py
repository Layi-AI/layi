from .api.billing import BillingCheckStatus, BillingClient, BillingSubscription


class LayiBilling:
    def __init__(self, client: BillingClient):
        self._client = client

    async def subscription(self) -> BillingSubscription:
        return await self._client.subscription()

    async def check_status(self) -> BillingCheckStatus:
        return await self._client.check_status()

    async def usage_logs(self, *, limit: int = 100, cursor: str | None = None):
        return await self._client.usage_logs(limit=limit, cursor=cursor)

    async def credit_balance(self):
        return await self._client.credit_balance()

    async def credit_history(self, *, limit: int = 100, cursor: str | None = None):
        return await self._client.credit_history(limit=limit, cursor=cursor)
