"""Main Zernio API client.

Provides the primary client class for interacting with the Zernio API.
The ``Late`` alias is kept for backwards compatibility.
"""

from __future__ import annotations

import os
from functools import cached_property
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import httpx

    from ..v2 import V2Client, V2Options

from ..resources import (
    AccountGroupsResource,
    AccountSettingsResource,
    AccountsResource,
    AdAccountsResource,
    AdAudiencesResource,
    AdCampaignResultsResource,
    AdCampaignsResource,
    AdChangesResource,
    AdCreativesResource,
    AdInsightsResource,
    AdLibraryResource,
    AdRulesResource,
    AdsResource,
    AdTargetingResource,
    AnalyticsResource,
    ApiKeysResource,
    AutomationsResource,
    BlogsResource,
    BrandedCallingResource,
    BroadcastsResource,
    BusinessAgentResource,
    CalendarResource,
    CallsResource,
    ChangelogResource,
    CommentAutomationsResource,
    CommentsResource,
    CommerceResource,
    ConnectedAppsResource,
    ConnectResource,
    ContactsResource,
    ContentRetentionResource,
    ConversionAuditResource,
    ConversionsResource,
    CreatorCampaignsResource,
    CreatorPortalResource,
    CrmResource,
    CustomFieldsResource,
    DiscordResource,
    EmailResource,
    FeedbackResource,
    FilesResource,
    GmbServicesResource,
    GmbVerificationsResource,
    ImessageResource,
    InboxAnalyticsResource,
    InstagramResource,
    InvitesResource,
    LeadGenResource,
    LedgerResource,
    LogsResource,
    MediaResource,
    MentionsResource,
    MessagesResource,
    MessagingAdsResource,
    MetricsResource,
    OauthServerResource,
    PhoneNumbersResource,
    PostsResource,
    ProductCatalogsResource,
    ProductsResource,
    ProfilesResource,
    QueueResource,
    RcsResource,
    ReachAndFrequencyResource,
    RedditResource,
    ReviewsResource,
    SequencesResource,
    SlackResource,
    SmsResource,
    SupportAssistantResource,
    ToolsResource,
    TrackingLinksResource,
    TrackingTagsResource,
    TreasuryResource,
    TwitterEngagementResource,
    UsageResource,
    UsersResource,
    ValidateResource,
    VerifyResource,
    VoiceResource,
    WebhooksResource,
    WhatsappCallingResource,
    WhatsappFlowsResource,
    WhatsappPhoneNumbersResource,
    WhatsappResource,
    WhatsappSandboxResource,
    WhatsappTemplatesResource,
    WorkflowsResource,
    WorkspacesResource,
)
from .track import TrackingClient


class Zernio(TrackingClient):
    """
    Zernio API client for scheduling social media posts.

    Example:
        >>> from late import Zernio, Platform
        >>>
        >>> # Initialize client (reads ZERNIO_API_KEY or LATE_API_KEY from env)
        >>> client = Zernio()
        >>>
        >>> # Or pass the key explicitly
        >>> client = Zernio(api_key="your_api_key")
        >>>
        >>> # List profiles
        >>> profiles = client.profiles.list()
        >>>
        >>> # Create a post
        >>> post = client.posts.create(
        ...     content="Hello world!",
        ...     platforms=[{"platform": Platform.TWITTER, "accountId": "..."}],
        ...     scheduled_for="2024-12-25T10:00:00Z",
        ... )
        >>>
        >>> # Inbox: list comments, conversations, reviews
        >>> comments = client.comments.list_inbox_comments()
        >>> conversations = client.inbox.list_inbox_conversations()
        >>> reviews = client.reviews.list_inbox_reviews()
        >>>
        >>> # Send a conversion to every ad platform of the profile
        >>> event_id = client.track("Purchase", value=49.9, currency="EUR",
        ...                         user={"email": "ana@example.com"})
        >>>
        >>> # Async usage
        >>> async with Zernio(api_key="...") as client:
        ...     posts = await client.posts.alist()
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str | None = None,
        timeout: float = 30.0,
        max_retries: int = 3,
        publish_timeout: float = 300.0,
        transport: httpx.BaseTransport | None = None,
        async_transport: httpx.AsyncBaseTransport | None = None,
        async_client: httpx.AsyncClient | None = None,
        user_agent: str | None = None,
        v2: V2Options | None = None,
    ) -> None:
        """
        Initialize the Zernio client.

        Args:
            api_key: Zernio API key. If not provided, reads from ZERNIO_API_KEY
                     or LATE_API_KEY environment variable (in that order).
            base_url: Base URL (default: https://zernio.com/api)
            timeout: Request timeout in seconds
            max_retries: Maximum retries for failed requests
            publish_timeout: Timeout in seconds for writes that do their work inside the
                             request and can outlast `timeout`, such as publishNow
                             creates and ad creates and updates (default: 300)
            transport: Sync httpx transport shared across requests and clients,
                       so connections and TLS sessions are reused. The caller
                       owns it and closes it (default: a new connection per request)
            async_transport: Async httpx transport shared across async requests
                             and clients (v1 and v2), so connections and TLS
                             sessions are reused without sharing cookies or
                             default headers across tenants. The caller owns it
                             and closes it. Mutually exclusive with
                             `async_client`.
            async_client: Pre-configured `httpx.AsyncClient` shared across async
                          requests (v1 and v2). The caller owns it and closes
                          it. Mutually exclusive with `async_transport`. Prefer
                          `async_transport` when sharing across multiple API
                          keys/tenants, as `httpx.AsyncClient` shares a cookie
                          jar and default headers across requests.
            user_agent: Product token of the integration built on the SDK, sent
                        ahead of the SDK's own in the User-Agent header
            v2: Options for `client.v2` (`base_url`, `timeout`, `max_retries`,
                `deadline`, `on_attempt`, `async_transport`, `async_client`).

        Raises:
            ValueError: If no API key is provided and neither ZERNIO_API_KEY
                        nor LATE_API_KEY environment variable is set, or if both
                        `async_client` and `async_transport` are passed.
        """
        # Resolve API key: explicit arg > ZERNIO_API_KEY env > LATE_API_KEY env
        resolved_key = api_key or os.environ.get("ZERNIO_API_KEY") or os.environ.get("LATE_API_KEY")
        if not resolved_key:
            raise ValueError(
                "API key is required. Pass api_key= or set the ZERNIO_API_KEY "
                "(or LATE_API_KEY) environment variable."
            )

        super().__init__(
            resolved_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
            publish_timeout=publish_timeout,
            transport=transport,
            async_transport=async_transport,
            async_client=async_client,
            user_agent=user_agent,
        )
        if v2 is not None:
            v2_async_client = v2.get("async_client", async_client)
            v2_async_transport = v2.get("async_transport", async_transport)
            if v2_async_client is not None and v2_async_transport is not None:
                raise ValueError(
                    "Pass either async_client or async_transport, not both."
                )
        self._user_agent = user_agent
        self._v2_options = v2

        # --- auto-registered resources (do not edit) ---
        self.account_groups = AccountGroupsResource(self)
        self.account_settings = AccountSettingsResource(self)
        self.accounts = AccountsResource(self)
        self.ad_accounts = AdAccountsResource(self)
        self.ad_audiences = AdAudiencesResource(self)
        self.ad_campaign_results = AdCampaignResultsResource(self)
        self.ad_campaigns = AdCampaignsResource(self)
        self.ad_changes = AdChangesResource(self)
        self.ad_creatives = AdCreativesResource(self)
        self.ad_insights = AdInsightsResource(self)
        self.ad_library = AdLibraryResource(self)
        self.ad_rules = AdRulesResource(self)
        self.ad_targeting = AdTargetingResource(self)
        self.ads = AdsResource(self)
        self.analytics = AnalyticsResource(self)
        self.api_keys = ApiKeysResource(self)
        self.automations = AutomationsResource(self)
        self.blogs = BlogsResource(self)
        self.branded_calling = BrandedCallingResource(self)
        self.broadcasts = BroadcastsResource(self)
        self.business_agent = BusinessAgentResource(self)
        self.calendar = CalendarResource(self)
        self.calls = CallsResource(self)
        self.changelog = ChangelogResource(self)
        self.comment_automations = CommentAutomationsResource(self)
        self.comments = CommentsResource(self)
        self.commerce = CommerceResource(self)
        self.connect = ConnectResource(self)
        self.connected_apps = ConnectedAppsResource(self)
        self.contacts = ContactsResource(self)
        self.content_retention = ContentRetentionResource(self)
        self.conversion_audit = ConversionAuditResource(self)
        self.conversions = ConversionsResource(self)
        self.creator_campaigns = CreatorCampaignsResource(self)
        self.creator_portal = CreatorPortalResource(self)
        self.crm = CrmResource(self)
        self.custom_fields = CustomFieldsResource(self)
        self.discord = DiscordResource(self)
        self.email = EmailResource(self)
        self.feedback = FeedbackResource(self)
        self.files = FilesResource(self)
        self.gmb_services = GmbServicesResource(self)
        self.gmb_verifications = GmbVerificationsResource(self)
        self.imessage = ImessageResource(self)
        self.inbox_analytics = InboxAnalyticsResource(self)
        self.instagram = InstagramResource(self)
        self.invites = InvitesResource(self)
        self.lead_gen = LeadGenResource(self)
        self.ledger = LedgerResource(self)
        self.logs = LogsResource(self)
        self.media = MediaResource(self)
        self.mentions = MentionsResource(self)
        self.messages = MessagesResource(self)
        self.messaging_ads = MessagingAdsResource(self)
        self.metrics = MetricsResource(self)
        self.oauth_server = OauthServerResource(self)
        self.phone_numbers = PhoneNumbersResource(self)
        self.posts = PostsResource(self)
        self.product_catalogs = ProductCatalogsResource(self)
        self.products = ProductsResource(self)
        self.profiles = ProfilesResource(self)
        self.queue = QueueResource(self)
        self.rcs = RcsResource(self)
        self.reach_and_frequency = ReachAndFrequencyResource(self)
        self.reddit = RedditResource(self)
        self.reviews = ReviewsResource(self)
        self.sequences = SequencesResource(self)
        self.slack = SlackResource(self)
        self.sms = SmsResource(self)
        self.support_assistant = SupportAssistantResource(self)
        self.tools = ToolsResource(self)
        self.tracking_links = TrackingLinksResource(self)
        self.tracking_tags = TrackingTagsResource(self)
        self.treasury = TreasuryResource(self)
        self.twitter_engagement = TwitterEngagementResource(self)
        self.usage = UsageResource(self)
        self.users = UsersResource(self)
        self.validate = ValidateResource(self)
        self.verify = VerifyResource(self)
        self.voice = VoiceResource(self)
        self.webhooks = WebhooksResource(self)
        self.whatsapp = WhatsappResource(self)
        self.whatsapp_calling = WhatsappCallingResource(self)
        self.whatsapp_flows = WhatsappFlowsResource(self)
        self.whatsapp_phone_numbers = WhatsappPhoneNumbersResource(self)
        self.whatsapp_sandbox = WhatsappSandboxResource(self)
        self.whatsapp_templates = WhatsappTemplatesResource(self)
        self.workflows = WorkflowsResource(self)
        self.workspaces = WorkspacesResource(self)
        # --- end auto-registered resources ---

    @cached_property
    def v2(self) -> V2Client:
        from ..v2.client import create_v2_client

        return create_v2_client(
            api_key=lambda: self.api_key,
            user_agent=self._user_agent,
            transport=self._transport,
            async_transport=self._async_transport,
            async_client=self._async_client_override,
            options=self._v2_options,
        )

    async def __aenter__(self) -> Zernio:
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:  # type: ignore[no-untyped-def]
        """Async context manager exit."""
        pass


# Backwards-compatible alias so ``from late import Late`` keeps working
Late = Zernio
