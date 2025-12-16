import os

from .api import agents, threads
from .api.api_keys import create_api_keys_client
from .api.billing import create_billing_client
from .api.knowledge_base import create_knowledge_base_client
from .api.public_chat import create_public_chat_client
from .api.public_webhooks import create_public_webhooks_client
from .api.templates import create_templates_client
from .api.tools import create_tools_client
from .api.triggers import create_triggers_client
from .api.voice import create_voice_client
from .agent import LayiAgent
from .api_keys import LayiAPIKeys
from .billing import LayiBilling
from .knowledge_base import LayiKnowledgeBase
from .public_chat import LayiPublicChat
from .public_webhooks import LayiPublicWebhooks
from .templates import LayiTemplates
from .thread import LayiThread
from .tool_registry import LayiToolRegistry
from .tools import AgentPressTools, MCPTools
from .triggers import LayiTriggers
from .voice import LayiVoice


class Layi:
    def __init__(
        self,
        api_key: str | None = None,
        api_url: str | None = None,
        voice_api_url: str | None = None,
    ):
        api_key = api_key or os.getenv("LAYI_API_KEY")
        api_url = api_url or os.getenv("LAYI_API_BASE") or "https://agent.layi.ai"
        voice_api_url = voice_api_url or os.getenv("LAYI_VOICE_API_BASE") or api_url

        if not api_key:
            raise ValueError("Missing api_key (pass api_key or set LAYI_API_KEY)")

        self._agents_client = agents.create_agents_client(api_url, api_key)
        self._threads_client = threads.create_threads_client(api_url, api_key)
        self._api_keys_client = create_api_keys_client(api_url, api_key)

        self._billing_client = create_billing_client(api_url, api_key)
        self._public_chat_client = create_public_chat_client(api_url)
        self._public_webhooks_client = create_public_webhooks_client(api_url)
        self._tools_client = create_tools_client(api_url, api_key)
        self._knowledge_base_client = create_knowledge_base_client(api_url, api_key)
        self._templates_client = create_templates_client(api_url, api_key)
        self._triggers_client = create_triggers_client(api_url, api_key)

        self.Agent = LayiAgent(self._agents_client)
        self.Thread = LayiThread(self._threads_client)
        self.APIKeys = LayiAPIKeys(self._api_keys_client)

        # Public channels
        self.PublicChat = LayiPublicChat(self._public_chat_client)
        self.PublicWebhooks = LayiPublicWebhooks(self._public_webhooks_client)

        # Org automation surfaces
        self.ToolRegistry = LayiToolRegistry(self._tools_client)
        self.KnowledgeBase = LayiKnowledgeBase(self._knowledge_base_client)
        self.Templates = LayiTemplates(self._templates_client)
        self.Triggers = LayiTriggers(self._triggers_client)

        # Read-only billing/usage
        self.Billing = LayiBilling(self._billing_client)

        # Live voice (voice gateway)
        self.Voice = LayiVoice(create_voice_client(voice_api_url))