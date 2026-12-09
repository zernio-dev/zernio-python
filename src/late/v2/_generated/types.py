from __future__ import annotations

from typing import Literal, TypeAlias

from typing_extensions import Required, TypedDict

from ..json_value import JsonValue


class YouTubeVideoEdit(TypedDict, total=False):
    content: str
    platformOptions: YouTubePostEditOptions


class YouTubePostEditOptions(TypedDict, total=False):
    title: str
    visibility: Literal["public", "private", "unlisted"]
    tags: list[str]
    categoryId: str
    playlistId: str
    thumbnailUrl: str
    madeForKids: bool
    containsSyntheticMedia: bool
    defaultLanguage: str
    defaultAudioLanguage: str


class ParkAccountsRequest(TypedDict, total=False):
    accountIds: Required[list[str]]


class CustomEndpointTest(TypedDict, total=False):
    delivered: Required[bool]
    statusCode: Required[float | None]
    error: str


class ErrorErrorIssuesItem(TypedDict, total=False):
    path: Required[str]
    code: Required[str]
    message: Required[str]


class ErrorErrorDetailsOption1(TypedDict, total=False):
    scope: Required[str]
    limit: Required[float]
    window: str
    retryAfterSeconds: Required[float]


class ErrorErrorDetailsOption2(TypedDict, total=False):
    existingPostId: str
    accountId: str
    platform: str


class ErrorErrorDetailsOption3(TypedDict, total=False):
    existingProfileId: str


class ErrorErrorDetailsOption4(TypedDict, total=False):
    privateReplyOutcome: Literal["not_sent", "unknown"]
    privateReplyConsumed: bool
    platformError: dict[str, JsonValue]


class ErrorErrorDetailsOption5(TypedDict, total=False):
    missingScopes: list[str]
    authUrl: str
    requiredPermissions: list[str]
    parentAccountId: str
    grantedAreas: list[str]
    missingArea: str


class ErrorErrorDetailsOption6ProblemsItem(TypedDict, total=False):
    path: Required[str]
    code: Required[
        Literal["invalid_value", "not_supported", "not_replayable", "too_many_ads"]
    ]
    message: Required[str]


class ErrorErrorDetailsOption6(TypedDict, total=False):
    problems: Required[list[ErrorErrorDetailsOption6ProblemsItem]]


class ErrorErrorDetailsOption7(TypedDict, total=False):
    version: Required[str]


class ErrorErrorDetailsOption8(TypedDict, total=False):
    reason: Required[
        Literal[
            "no_widget_areas",
            "scripts_stripped",
            "insufficient_permissions",
            "wordpress_com_plan",
            "widgets_api_unavailable",
            "jetpack_site",
        ]
    ]


class ErrorErrorDetailsOption9CreatedObjectsItem(TypedDict, total=False):
    type: Required[Literal["campaign", "adset", "creative", "ad", "video", "image"]]
    id: Required[str]
    cleanup: Required[Literal["deleted", "left_behind", "kept"]]


class ErrorErrorDetailsOption9UnconfirmedWrite(TypedDict, total=False):
    type: Required[Literal["campaign", "adset", "creative", "ad", "video", "image"]]
    parentId: Required[str]


class ErrorErrorDetailsOption9(TypedDict, total=False):
    stage: Literal[
        "media", "campaign", "adset", "creative", "ad", "activation", "other"
    ]
    adAccountId: str
    createdObjects: list[ErrorErrorDetailsOption9CreatedObjectsItem]
    unconfirmedWrite: ErrorErrorDetailsOption9UnconfirmedWrite


class ErrorErrorDetailsOption10Fix(TypedDict, total=False):
    label: Required[str]
    url: Required[str]


class ErrorErrorDetailsOption10HeldLoginOption1(TypedDict, total=False):
    kind: Required[Literal["facebook_user"]]
    facebookUserId: Required[str]


class ErrorErrorDetailsOption10HeldLoginOption2(TypedDict, total=False):
    kind: Required[Literal["system_user"]]
    businessId: Required[str | None]


class ErrorErrorDetailsOption10(TypedDict, total=False):
    hint: str
    fix: ErrorErrorDetailsOption10Fix
    heldLogin: (
        ErrorErrorDetailsOption10HeldLoginOption1
        | ErrorErrorDetailsOption10HeldLoginOption2
    )
    check: str
    accountStatus: float
    disableReason: float
    connect: str


class ErrorErrorDetailsOption11LeftBehindItem(TypedDict, total=False):
    type: Required[str]
    id: Required[str]


class ErrorErrorDetailsOption11BusinessesItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str]


class ErrorErrorDetailsOption11CandidatesItem(TypedDict, total=False):
    pageId: Required[str]
    name: Required[str]
    accountId: Required[str]


class ErrorErrorDetailsOption11UsesItem(TypedDict, total=False):
    kind: Required[Literal["campaign", "ad_group", "audience", "combined_list"]]
    id: Required[str]
    name: Required[str]
    mode: Required[Literal["include", "exclude"]]
    campaign: ErrorErrorDetailsOption11BusinessesItem


class ErrorErrorDetailsOption11(TypedDict, total=False):
    creationStatus: Literal["unknown"]
    expectedIdentityKeys: list[str]
    suggestedCategories: list[str]
    declaredAds: float
    listedAds: float
    listingTruncated: bool
    totalNumber: float
    distinctRows: float
    missingRows: float
    listedSmartPlusAds: float
    billingSetupId: str
    adId: str
    budgetScope: Literal["account", "user"]
    quotaExhausted: Literal[True]
    quotaScope: str
    resetsAt: str
    leftBehind: list[ErrorErrorDetailsOption11LeftBehindItem]
    outcomeUnknown: bool
    current: dict[str, JsonValue]
    businesses: list[ErrorErrorDetailsOption11BusinessesItem]
    candidates: list[ErrorErrorDetailsOption11CandidatesItem]
    uses: list[ErrorErrorDetailsOption11UsesItem]
    useCount: float


class ErrorErrorDetailsOption12EnrollmentsItem(TypedDict, total=False):
    id: Required[str]
    legalName: Required[str]
    status: Required[str]


class ErrorErrorDetailsOption12FailedItem(TypedDict, total=False):
    id: Required[str]
    code: Required[str]
    message: Required[str]


class ErrorErrorDetailsOption12MentionsItem(TypedDict, total=False):
    input: Required[str]
    code: Required[str]
    message: Required[str]
    name: str


class ErrorErrorDetailsOption12FilesItem(TypedDict, total=False):
    url: Required[str]
    reason: Required[
        Literal[
            "empty", "too_small", "blank", "truncated", "no_video_track", "not_an_image"
        ]
    ]


class ErrorErrorDetailsOption12ErrorsItem(TypedDict, total=False):
    code: Required[str]
    message: Required[str]
    fields: list[str]


class ErrorErrorDetailsOption12InstallationsItemError(TypedDict, total=False):
    code: Required[str]
    message: Required[str]
    param: str
    details: dict[str, JsonValue]


class ErrorErrorDetailsOption12InstallationsItem(TypedDict, total=False):
    target: Required[float]
    status: Required[Literal["failed"]]
    error: Required[ErrorErrorDetailsOption12InstallationsItemError]


class ErrorErrorDetailsOption12(TypedDict, total=False):
    accountId: str
    platform: str
    username: str
    disconnectReason: str | None
    disconnectionType: Literal["intentional", "unintentional"] | None
    unhealthySince: str | None
    reason: str | None
    requiredGroup: str
    selectedAdAccountIds: list[str]
    metaCode: float
    metaSubcode: float
    fbtraceId: str
    enrollmentId: str
    enrollments: list[ErrorErrorDetailsOption12EnrollmentsItem]
    fundingUrl: str
    requiredCents: float
    planName: str
    current: float
    requiredScope: str
    rateLimitedUntil: str
    failed: list[ErrorErrorDetailsOption12FailedItem]
    supportedPlatforms: list[str]
    ips: list[str]
    reconnect: str
    existingAutomationId: str
    ownerAppId: str
    authorUrn: str
    mentions: list[ErrorErrorDetailsOption12MentionsItem]
    files: list[ErrorErrorDetailsOption12FilesItem]
    appId: str
    accountCount: float
    siteId: str
    phase: Literal["template_lookup"]
    status: str
    languages: list[str]
    retryAfterSeconds: float
    limit: str
    scope: str | None
    existingId: str | None
    errors: list[ErrorErrorDetailsOption12ErrorsItem]
    installations: list[ErrorErrorDetailsOption12InstallationsItem]


class ErrorErrorDetailsOption13Suggestion(TypedDict, total=False):
    host: str
    port: float
    security: Literal["tls", "starttls"]


class ErrorErrorDetailsOption13Stages(TypedDict, total=False):
    imapConnect: Required[Literal["ok", "failed", "skipped"]]
    imapAuth: Required[Literal["ok", "failed", "skipped"]]
    smtpConnect: Required[Literal["ok", "failed", "skipped"]]
    smtpAuth: Required[Literal["ok", "failed", "skipped"]]


class ErrorErrorDetailsOption13(TypedDict, total=False):
    title: str
    body: str
    helpUrl: str | None
    suggestion: ErrorErrorDetailsOption13Suggestion
    suggestedHost: str
    guidance: dict[str, JsonValue] | None
    stages: ErrorErrorDetailsOption13Stages
    discovery: dict[str, JsonValue]
    reconnectUrl: str
    reconnectPath: str
    adminConsentUrl: str
    draft: dict[str, JsonValue]
    limitBytes: float
    cap: dict[str, JsonValue]
    source: Literal["provider", "zernio"]


class ErrorErrorDetailsOption14AddressSuggestionsItem(TypedDict, total=False):
    field: Required[str]
    label: Required[str]
    value: Required[str]
    source: Literal["regional_street"]


class ErrorErrorDetailsOption14(TypedDict, total=False):
    switchUrl: str
    switch: dict[str, JsonValue]
    pricing: dict[str, JsonValue] | None
    totalCents: float
    bonusCents: float
    retryAt: str
    declineReason: str
    retrySameCard: bool
    claimUrl: str
    undeliverableUntil: str
    areaCode: str
    areaName: str
    estimatedWeeks: str
    billedWhenActive: bool
    addressSuggestions: list[ErrorErrorDetailsOption14AddressSuggestionsItem]


class ErrorError(TypedDict, total=False):
    code: Required[str]
    type: Required[str]
    message: Required[str]
    param: Required[str | None]
    issues: Required[list[ErrorErrorIssuesItem]]
    accepted: list[str]
    details: (
        ErrorErrorDetailsOption1
        | ErrorErrorDetailsOption2
        | ErrorErrorDetailsOption3
        | ErrorErrorDetailsOption4
        | ErrorErrorDetailsOption5
        | ErrorErrorDetailsOption6
        | ErrorErrorDetailsOption7
        | ErrorErrorDetailsOption8
        | ErrorErrorDetailsOption9
        | ErrorErrorDetailsOption10
        | ErrorErrorDetailsOption11
        | ErrorErrorDetailsOption12
        | ErrorErrorDetailsOption13
        | ErrorErrorDetailsOption14
    )
    requestId: Required[str | None]
    retryable: Required[bool]
    docUrl: Required[str]


class Error(TypedDict, total=False):
    error: Required[ErrorError]


class MailDiscovery(TypedDict, total=False):
    email: Required[str]
    route: Required[Literal["imap", "google_oauth", "microsoft_oauth", "unsupported"]]
    confidence: Required[Literal["high", "medium", "low"]]
    imap: Required[JsonValue]
    smtp: Required[JsonValue]
    auth: Required[JsonValue]
    preflight: Required[list[JsonValue]]
    reason: str | None
    suggestedEmail: Required[str | None]


class ImapConnectionAccountOption1(TypedDict, total=False):
    _id: Required[str]


class ImapConnection(TypedDict, total=False):
    dryRun: Required[bool]
    created: Required[bool]
    reconnected: Required[bool]
    account: Required[ImapConnectionAccountOption1 | None]
    stages: Required[list[JsonValue]]
    folders: Required[JsonValue]
    settings: Required[JsonValue]


class EmailSendAsIdentitySignatureOption1(TypedDict, total=False):
    source: Required[Literal["zernio", "gmail"]]
    id: Required[str | None]
    html: Required[str]
    text: Required[str | None]


class EmailSendAsIdentity(TypedDict, total=False):
    email: Required[str]
    name: Required[str | None]
    type: Required[Literal["primary", "alias", "shared"]]
    verificationStatus: Required[Literal["accepted", "pending", "unverified"]]
    isDefault: Required[bool]
    source: Required[Literal["provider", "declared"]]
    replyTo: Required[str | None]
    signature: Required[EmailSendAsIdentitySignatureOption1 | None]


class EmailSharedMailbox(TypedDict, total=False):
    accountId: Required[str]
    address: Required[str]
    displayName: Required[str | None]
    parentAccountId: Required[str]
    isActive: Required[bool]
    addedAt: Required[str]


class EmailSignature(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    html: Required[str]
    text: Required[str | None]
    accountId: Required[str | None]
    defaultFor: Required[list[str]]
    createdAt: Required[str]
    updatedAt: Required[str]


class EmailDraftFromOption1(TypedDict, total=False):
    email: Required[str]
    name: str | None


class EmailDraftAttachmentsItem(TypedDict, total=False):
    id: Required[str]
    filename: Required[str]
    contentType: Required[str]
    size: Required[float]
    isInline: Required[bool]
    contentId: str | None


class EmailDraftCleanRemoved(TypedDict, total=False):
    quoted: Required[bool]
    forwardHeader: Required[bool]
    boilerplate: Required[bool]


EmailDraftCleanForwardedOption1 = TypedDict(
    "EmailDraftCleanForwardedOption1",
    {
        "from": "Required[str | None]",
        "to": "Required[str | None]",
        "date": "Required[str | None]",
        "subject": "Required[str | None]",
    },
    total=False,
)


class EmailDraftClean(TypedDict, total=False):
    text: Required[str]
    status: Required[Literal["stripped", "unchanged", "fallback"]]
    removed: Required[EmailDraftCleanRemoved]
    signature: Required[str | None]
    forwarded: Required[EmailDraftCleanForwardedOption1 | None]


EmailDraft = TypedDict(
    "EmailDraft",
    {
        "id": "Required[str]",
        "threadId": "Required[str]",
        "accountId": "Required[str]",
        "provider": 'Required[Literal["google", "microsoft", "imap"]]',
        "folders": "Required[list[str]]",
        "from": "Required[EmailDraftFromOption1 | None]",
        "sender": "Required[EmailDraftFromOption1 | None]",
        "to": "Required[list[EmailDraftFromOption1]]",
        "cc": "Required[list[EmailDraftFromOption1]]",
        "bcc": "Required[list[EmailDraftFromOption1]]",
        "replyTo": "Required[list[EmailDraftFromOption1]]",
        "subject": "Required[str]",
        "snippet": "Required[str]",
        "text": "Required[str | None]",
        "html": "Required[str | None]",
        "attachments": "Required[list[EmailDraftAttachmentsItem]]",
        "headers": "dict[str, str]",
        "raw": "str",
        "date": "Required[str]",
        "unread": "Required[bool]",
        "starred": "Required[bool]",
        "labels": "Required[list[str]]",
        "metadata": "dict[str, str]",
        "scheduleId": "str | None",
        "trackingId": "Required[str | None]",
        "draftId": "str | None",
        "forwardedFrom": "str | None",
        "clean": "EmailDraftClean",
        "object": 'Required[Literal["draft"]]',
        "kind": 'Required[Literal["new", "reply", "forward"]]',
        "version": "Required[str]",
        "messageId": "Required[str]",
        "inReplyTo": "Required[str | None]",
        "forwardOf": "Required[str | None]",
    },
    total=False,
)

EmailMessage = TypedDict(
    "EmailMessage",
    {
        "id": "Required[str]",
        "threadId": "Required[str]",
        "accountId": "Required[str]",
        "provider": 'Required[Literal["google", "microsoft", "imap"]]',
        "folders": "Required[list[str]]",
        "from": "Required[EmailDraftFromOption1 | None]",
        "sender": "Required[EmailDraftFromOption1 | None]",
        "to": "Required[list[EmailDraftFromOption1]]",
        "cc": "Required[list[EmailDraftFromOption1]]",
        "bcc": "Required[list[EmailDraftFromOption1]]",
        "replyTo": "Required[list[EmailDraftFromOption1]]",
        "subject": "Required[str]",
        "snippet": "Required[str]",
        "text": "Required[str | None]",
        "html": "Required[str | None]",
        "attachments": "Required[list[EmailDraftAttachmentsItem]]",
        "headers": "dict[str, str]",
        "raw": "str",
        "date": "Required[str]",
        "unread": "Required[bool]",
        "starred": "Required[bool]",
        "labels": "Required[list[str]]",
        "metadata": "dict[str, str]",
        "scheduleId": "str | None",
        "trackingId": "str | None",
        "draftId": "str | None",
        "forwardedFrom": "str | None",
        "clean": "EmailDraftClean",
    },
    total=False,
)


class ScheduledEmail(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    status: Required[Literal["scheduled", "sending", "sent", "failed", "cancelled"]]
    scheduledFor: Required[str]
    holdAsDraft: Required[bool]
    draftId: Required[str | None]
    to: Required[list[EmailDraftFromOption1]]
    subject: Required[str | None]
    contentNotRetained: Literal[True]
    replyToMessageId: Required[str | None]
    metadata: Required[dict[str, str] | None]
    sentAt: Required[str | None]
    sentMessageId: Required[str | None]
    sentThreadId: Required[str | None]
    error: Required[str | None]
    createdAt: Required[str]


class EmailThread(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    provider: Required[Literal["google", "microsoft", "imap"]]
    subject: Required[str]
    snippet: Required[str]
    participants: Required[list[EmailDraftFromOption1]]
    messageIds: Required[list[str]]
    draftIds: Required[list[str]]
    folders: Required[list[str]]
    labels: Required[list[str]]
    hasAttachments: Required[bool]
    hasDrafts: Required[bool]
    unread: Required[bool]
    starred: Required[bool]
    earliestMessageAt: Required[str | None]
    latestMessageReceivedAt: Required[str | None]
    latestMessageSentAt: Required[str | None]


class EmailThreadWithMessages(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    provider: Required[Literal["google", "microsoft", "imap"]]
    subject: Required[str]
    snippet: Required[str]
    participants: Required[list[EmailDraftFromOption1]]
    messageIds: Required[list[str]]
    draftIds: Required[list[str]]
    folders: Required[list[str]]
    labels: Required[list[str]]
    hasAttachments: Required[bool]
    hasDrafts: Required[bool]
    unread: Required[bool]
    starred: Required[bool]
    earliestMessageAt: Required[str | None]
    latestMessageReceivedAt: Required[str | None]
    latestMessageSentAt: Required[str | None]
    messages: Required[list[EmailMessage]]


class EmailLabelColorOption1(TypedDict, total=False):
    backgroundColor: Required[str]
    textColor: Required[str]


class EmailLabel(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    provider: Required[Literal["google", "microsoft", "imap"]]
    name: Required[str]
    type: Required[Literal["system", "user"]]
    color: Required[EmailLabelColorOption1 | None]


class EmailFolder(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    provider: Required[Literal["google", "microsoft", "imap"]]
    name: Required[str]
    wellKnown: Literal["inbox", "sent", "drafts", "trash", "spam", "archive"]
    unreadCount: float
    totalCount: float


class AddressBookPerson(TypedDict, total=False):
    name: Required[str]
    email: Required[str | None]
    emails: Required[list[str]]
    phones: Required[list[str]]
    company: Required[str | None]
    jobTitle: Required[str | None]
    photoUrl: Required[str | None]
    source: Required[Literal["contacts", "other", "directory"]]


class AddressBookGroup(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    type: Required[Literal["group", "folder", "category"]]
    system: Required[bool]
    memberCount: Required[float | None]


class ConnectionSettingsWelcomeScreenThemeOption1(TypedDict, total=False):
    heading: str
    trustLine: str
    consentLine: str
    statusLine: str
    buttonLabel: str
    successHeading: str
    successBody: str
    errorHeading: str
    errorBody: str
    primaryColor: str
    accentColor: str
    pageColor: str
    cardColor: str
    textColor: str
    cornerRadius: int
    font: Literal["sans", "serif", "mono"]
    bannerStyle: Literal["waves", "solid", "plain"]
    trustLineIcon: Literal[
        "shield", "lock", "link", "check", "user", "sparkles", "none"
    ]
    consentLineIcon: Literal[
        "shield", "lock", "link", "check", "user", "sparkles", "none"
    ]
    hide: list[
        Literal[
            "heading",
            "trustLine",
            "consentLine",
            "statusLine",
            "successBody",
            "errorBody",
        ]
    ]
    termsUrl: str
    privacyUrl: str


class ConnectionSettingsWelcomeScreen(TypedDict, total=False):
    showByDefault: Required[bool]
    brandName: Required[str | None]
    logoUrl: Required[str | None]
    theme: Required[ConnectionSettingsWelcomeScreenThemeOption1 | None]


class ConnectionSettings(TypedDict, total=False):
    welcomeScreen: Required[ConnectionSettingsWelcomeScreen]


class OAuthAppWebhookOption1(TypedDict, total=False):
    status: Required[Literal["subscribed", "failed"] | None]
    error: Required[str | None]
    callbackUrl: Required[str]
    verifyToken: Required[str]
    object: Required[Literal["page", "instagram", "whatsapp_business_account"]]
    registeredWith: Required[Literal["oauth-app", "meta-app"]]
    fields: Required[list[str]]


class OAuthAppSlackEventsOption1(TypedDict, total=False):
    requestUrl: Required[str]
    botEvents: Required[list[str]]


class OAuthApp(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    label: Required[str]
    clientId: Required[str]
    metaAppId: Required[str | None]
    hasSlackSigningSecret: Required[bool]
    scopeAreas: Required[
        list[
            Literal[
                "posting",
                "analytics",
                "comments",
                "messaging",
                "comments_read",
                "messaging_read",
                "ads",
                "ads_read",
                "email",
                "shared_mailboxes",
                "calendar",
                "files",
                "contacts",
                "directory",
            ]
        ]
    ]
    status: Required[Literal["unchecked", "ok", "invalid"]]
    lastCheckedAt: Required[str | None]
    lastError: Required[str | None]
    accountCount: Required[int]
    redirectUri: Required[str]
    callbackOnConnectDomain: Required[bool]
    webhook: Required[OAuthAppWebhookOption1 | None]
    sharedWebhookUrl: Required[str | None]
    slackEvents: Required[OAuthAppSlackEventsOption1 | None]
    createdAt: Required[str]


class ConnectInvite(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    profileId: Required[str]
    accountId: Required[str | None]
    loginMethod: Required[str | None]
    status: Required[Literal["pending", "used", "expired"]]
    inviteUrl: Required[str]
    expiresAt: Required[str]
    usedAt: Required[str | None]
    createdAt: Required[str]


class ConnectionDomainRecordsItem(TypedDict, total=False):
    type: Required[Literal["CNAME", "TXT"]]
    name: Required[str]
    host: Required[str]
    value: Required[str]


class ConnectionDomain(TypedDict, total=False):
    id: Required[str]
    hostname: Required[str]
    zone: Required[str]
    status: Required[Literal["pending", "active", "failed"]]
    connectEnabled: Required[bool]
    ownershipVerified: Required[bool]
    records: Required[list[ConnectionDomainRecordsItem]]
    activatedAt: Required[str | None]
    createdAt: Required[str]


class DeletedResource(TypedDict, total=False):
    id: Required[str]
    deleted: Required[Literal[True]]


class OrganizationConnectionSetupOption1DnsRecord(TypedDict, total=False):
    type: Required[Literal["TXT"]]
    host: Required[str]
    value: Required[str]


class OrganizationConnectionSetupOption1(TypedDict, total=False):
    type: Required[Literal["google_domain_wide_delegation"]]
    dnsRecord: Required[OrganizationConnectionSetupOption1DnsRecord]
    adminConsoleUrl: Required[str]
    clientId: Required[str | None]
    scopes: Required[list[str]]
    directoryScope: Required[str]


class OrganizationConnectionSetupOption2(TypedDict, total=False):
    type: Required[Literal["microsoft_admin_consent"]]
    adminConsentUrl: Required[str | None]
    applicationPermissions: Required[list[str]]


class OrganizationConnection(TypedDict, total=False):
    id: Required[str]
    provider: Required[Literal["google", "microsoft"]]
    status: Required[Literal["pending", "active", "revoked"]]
    profileId: Required[str]
    areas: Required[list[Literal["email", "calendar", "files", "contacts"]]]
    domain: Required[str | None]
    tenantId: Required[str | None]
    adminEmail: Required[str | None]
    allowedEmails: Required[list[str] | None]
    lastError: Required[str | None]
    verifiedAt: Required[str | None]
    createdAt: Required[str]
    setup: Required[
        OrganizationConnectionSetupOption1 | OrganizationConnectionSetupOption2
    ]


class OrganizationUser(TypedDict, total=False):
    id: Required[str]
    email: Required[str]
    name: Required[str | None]
    allowed: Required[bool]
    accountId: Required[str | None]


class ConnectionOptionsOption1Item(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    kind: Required[
        Literal[
            "location",
            "member",
            "organization",
            "page",
            "profile",
            "board",
            "channel",
            "phone_number",
            "property",
            "site",
        ]
    ]
    detail: Required[str | None]


class ConnectionErrorOption1(TypedDict, total=False):
    code: Required[str]
    message: Required[str]


class Connection(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    profileId: Required[str]
    status: Required[
        Literal[
            "awaiting_authorization",
            "awaiting_selection",
            "connected",
            "failed",
            "expired",
        ]
    ]
    accountIds: Required[list[str]]
    options: Required[list[ConnectionOptionsOption1Item] | None]
    error: Required[ConnectionErrorOption1 | None]
    createdAt: Required[str]
    expiresAt: Required[str]
    authUrl: str


class WhatsAppSdkConfig(TypedDict, total=False):
    appId: Required[str]
    configId: Required[str]


class WeChatIpAllowlist(TypedDict, total=False):
    ips: Required[list[str]]


class Account(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    profileId: Required[str]
    platformUserId: Required[str]
    username: Required[str]
    displayName: Required[str | None]
    profilePicture: Required[str | None]
    profileUrl: Required[str | None]
    status: Required[Literal["connected", "disconnected", "parked"]]
    parkedAt: Required[str | None]
    platformStatus: Required[Literal["active", "restricted"]]
    parentAccountId: Required[str | None]
    createdAt: Required[str]
    updatedAt: Required[str]
    metadata: dict[str, JsonValue]
    adsStatus: Literal["connected", "not_connected", "not_available"]
    inboundActivity: AccountInboundActivity | None
    capabilities: dict[str, JsonValue] | None


class AccountInboundActivity(TypedDict, total=False):
    firstMessageAt: Required[str | None]
    lastMessageAt: Required[str | None]
    firstCommentAt: Required[str | None]
    lastCommentAt: Required[str | None]


class AccountHealthMessagingRestrictionOption1(TypedDict, total=False):
    code: Required[float | None]
    subcode: Required[float | None]
    message: Required[str | None]
    firstSeenAt: Required[str]
    lastSeenAt: Required[str]
    pausedUntil: Required[str | None]


class AccountHealthPublishingRestrictionOption1(TypedDict, total=False):
    reason: Required[
        Literal["restricted", "suspended", "verification_required", "auth_expired"]
    ]
    message: Required[str]
    since: Required[str]
    lastFailedAt: Required[str]
    blocksPublishNow: Required[bool]


class AccountHealthAnalyticsSyncOption1(TypedDict, total=False):
    status: Required[Literal["ok", "failing", "stalled", "never_synced"]]
    lastSyncedAt: Required[str | None]


class AccountHealth(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    username: Required[str]
    displayName: Required[str | None]
    profileId: Required[str]
    ownerUserId: Required[str]
    status: Required[Literal["healthy", "warning", "error"]]
    needsReconnect: Required[bool]
    canPost: Required[bool]
    canFetchAnalytics: Required[bool]
    analyticsSupported: Required[bool]
    scopeAreas: Required[
        dict[str, Literal["granted", "missing", "not_requested"]] | None
    ]
    tokenValid: Required[bool]
    tokenExpiresAt: Required[str | None]
    issues: Required[list[str]]
    messagingRestriction: Required[AccountHealthMessagingRestrictionOption1 | None]
    publishingRestriction: Required[AccountHealthPublishingRestrictionOption1 | None]
    analyticsSync: Required[AccountHealthAnalyticsSyncOption1 | None]
    analyticsOff: Required[ConnectionErrorOption1 | None]
    inboundActivity: Required[AccountInboundActivity | None]
    coexistenceHistorySync: Required[CoexistenceHistorySync | None]
    disconnectReason: Required[str | None]
    disconnectionType: Required[Literal["intentional", "unintentional"] | None]
    unhealthySince: Required[str | None]


class CoexistenceHistorySync(TypedDict, total=False):
    status: Required[
        Literal["requested", "imported", "declined", "already_synced", "refused"]
    ]
    requestId: Required[str | None]
    refusedAt: Required[str | None]


class AccountHealthSummary(TypedDict, total=False):
    total: Required[int]
    healthy: Required[int]
    warning: Required[int]
    error: Required[int]
    needsReconnect: Required[int]
    precision: Required[Literal["exact", "atLeast"]]


class AccountGroup(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    accountIds: Required[list[str]]
    createdBy: Required[str]
    createdAt: Required[str]
    updatedAt: Required[str]


class AccountDisconnectJobProgress(TypedDict, total=False):
    done: Required[float]
    total: Required[float]


class AccountDisconnectJobResultOption1(TypedDict, total=False):
    accountId: Required[str]
    disconnected: Required[bool]
    gracePeriodEndsAt: Required[str | None]
    scheduledPostsPreserved: Required[float]
    deletedExternalPosts: Required[float]
    deletedAccountStats: Required[float]
    purged: bool


class AccountDisconnectJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["account_disconnect"]]
    result: Required[AccountDisconnectJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class AccountHealthCheckTokenStatus(TypedDict, total=False):
    valid: Required[bool]
    expiresAt: Required[str | None]
    expiresIn: Required[str | None]
    needsRefresh: Required[bool]


class AccountHealthCheckPermissionsPostingItem(TypedDict, total=False):
    scope: Required[str]
    granted: Required[bool]
    required: Required[bool]


class AccountHealthCheckPermissions(TypedDict, total=False):
    posting: Required[list[AccountHealthCheckPermissionsPostingItem]]
    analytics: Required[list[AccountHealthCheckPermissionsPostingItem]]
    optional: Required[list[AccountHealthCheckPermissionsPostingItem]]
    canPost: Required[bool]
    canFetchAnalytics: Required[bool]
    analyticsSupported: Required[bool]
    missingRequired: Required[list[str]]
    scopeAreas: Required[
        dict[str, Literal["granted", "missing", "not_requested"]] | None
    ]


class AccountHealthCheckPlatformConnectionOption1MetaErrorOption1(
    TypedDict, total=False
):
    code: Required[float]
    subcode: Required[float]
    message: Required[str]


class AccountHealthCheckPlatformConnectionOption1MessagingBlockersOption1Item(
    TypedDict, total=False
):
    entityType: Required[str | None]
    canSendMessage: Required[str]
    code: Required[float | None]
    description: Required[str]
    possibleSolution: Required[str | None]


class AccountHealthCheckPlatformConnectionOption1(TypedDict, total=False):
    status: Required[Literal["connected", "disconnected", "unknown"]]
    checkedAt: Required[str]
    phoneStatus: Required[str | None]
    metaError: Required[
        AccountHealthCheckPlatformConnectionOption1MetaErrorOption1 | None
    ]
    inboundWebhookSubscribed: Required[bool | None]
    movedToAnotherProvider: Required[bool]
    canSendMessage: Required[str | None]
    messagingBlockers: Required[
        list[AccountHealthCheckPlatformConnectionOption1MessagingBlockersOption1Item]
        | None
    ]


class AccountHealthCheckLineWebhookOption1(TypedDict, total=False):
    active: Required[bool | None]
    destination: Required[
        Literal["zernio", "another_zernio_account", "other", "missing"] | None
    ]
    checkedAt: Required[str]


class AccountHealthCheckSendCapOption1(TypedDict, total=False):
    limit: Required[float]
    baseLimit: Required[float]
    doubled: Required[bool]
    doublesAt: Required[str | None]
    used: Required[float]
    resetsAt: Required[str]


class AccountHealthCheckImapHealthOption1ImapLastErrorOption1(TypedDict, total=False):
    code: Required[str]
    message: Required[str]
    at: Required[str]


class AccountHealthCheckImapHealthOption1Imap(TypedDict, total=False):
    status: Required[Literal["active", "degraded", "reconnect_required", "unknown"]]
    lastSuccessAt: Required[str | None]
    lastError: Required[AccountHealthCheckImapHealthOption1ImapLastErrorOption1 | None]


class AccountHealthCheckImapHealthOption1(TypedDict, total=False):
    imap: Required[AccountHealthCheckImapHealthOption1Imap]
    smtp: Required[AccountHealthCheckImapHealthOption1Imap]
    lastSyncAt: Required[str | None]


class AccountHealthCheckMailboxOption1(TypedDict, total=False):
    status: Required[Literal["unavailable"]]
    reason: Required[Literal["no_mailbox", "gmail_not_enabled"]]
    message: Required[str]
    detectedAt: Required[str]


class AccountHealthCheck(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    integrationLane: Required[Literal["business", "developer"] | None]
    username: Required[str]
    displayName: Required[str | None]
    ownerUserId: Required[str]
    status: Required[Literal["healthy", "warning", "error"]]
    tokenStatus: Required[AccountHealthCheckTokenStatus]
    permissions: Required[AccountHealthCheckPermissions]
    issues: Required[list[str]]
    recommendations: Required[list[str]]
    platformConnection: Required[AccountHealthCheckPlatformConnectionOption1 | None]
    lineWebhook: Required[AccountHealthCheckLineWebhookOption1 | None]
    sendCap: Required[AccountHealthCheckSendCapOption1 | None]
    push: Required[Literal["active", "pending", "failed", "not_applicable"] | None]
    imapHealth: Required[AccountHealthCheckImapHealthOption1 | None]
    sentItemsSync: Required[Literal["push", "poll"] | None]
    mailbox: Required[AccountHealthCheckMailboxOption1 | None]
    messagingRestriction: Required[AccountHealthMessagingRestrictionOption1 | None]
    publishingRestriction: Required[AccountHealthPublishingRestrictionOption1 | None]
    analyticsSync: Required[AccountHealthAnalyticsSyncOption1 | None]
    analyticsOff: Required[ConnectionErrorOption1 | None]
    inboundActivity: Required[AccountInboundActivity | None]
    coexistenceHistorySync: Required[CoexistenceHistorySync | None]
    disconnectReason: Required[str | None]
    disconnectionType: Required[Literal["intentional", "unintentional"] | None]
    unhealthySince: Required[str | None]


class AccountPost(TypedDict, total=False):
    id: Required[str]
    cid: str | None
    message: Required[str]
    createdTime: Required[str]
    picture: str | None
    permalink: str | None
    mediaType: str | None
    commentCount: float | None
    likeCount: float | None
    reactionCount: float | None
    shareCount: float | None
    platform: Required[str]
    title: str | None
    description: str | None
    link: str | None
    boardId: str | None
    boardOwnerUsername: str | None
    isOwner: bool | None


class ExternalPost(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    platformPostId: Required[str]
    platformPostUrl: Required[str | None]
    content: Required[str | None]
    contentNotRetained: Literal[True]
    publishedAt: Required[str]
    mediaType: Required[str | None]
    thumbnailUrl: Required[str | None]
    mediaItems: Required[list[ExternalPostMediaItem]]
    mediaProductType: Required[str | None]
    isAiGenerated: Required[bool | None]
    isSharedToFeed: Required[bool | None]
    mediaAudioType: Required[str | None]


class ExternalPostMediaItem(TypedDict, total=False):
    type: Required[str]
    url: Required[str | None]
    thumbnail: Required[str | None]
    altText: Required[str | None]
    mediaStatus: Required[str | None]
    unavailableReason: Required[str | None]


class ListTotal(TypedDict, total=False):
    count: Required[int]
    precision: Required[Literal["exact", "atLeast"]]


class PostReactionFrom(TypedDict, total=False):
    urn: Required[str]
    name: str | None
    headline: str | None
    username: str | None
    profilePicture: str | None
    profileUrl: str | None


PostReaction = TypedDict(
    "PostReaction",
    {
        "reactionType": "Required[str]",
        "reactionLabel": "str | None",
        "reactedAt": "str | None",
        "from": "Required[PostReactionFrom]",
    },
    total=False,
)


class ExternalPostsSyncJobResultOption1Synced(TypedDict, total=False):
    postsFound: Required[float]
    postsSynced: Required[float]
    skipped: Required[bool]


class ExternalPostsSyncJobResultOption1PostOption1(TypedDict, total=False):
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]


class ExternalPostsSyncJobResultOption1(TypedDict, total=False):
    synced: Required[ExternalPostsSyncJobResultOption1Synced]
    found: Required[bool | None]
    post: Required[ExternalPostsSyncJobResultOption1PostOption1 | None]


class ExternalPostsSyncJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["external_posts_sync"]]
    result: Required[ExternalPostsSyncJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class YouTubeVideoEditJobResultOption1(TypedDict, total=False):
    accountId: Required[str]
    videoId: Required[str]
    updatedFields: Required[list[str]]


class YouTubeVideoEditJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["youtube_video_edit"]]
    result: Required[YouTubeVideoEditJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class VideoTranscriptCuesItem(TypedDict, total=False):
    start: Required[float]
    end: Required[float]
    text: Required[str]


class VideoTranscriptAvailableTracksItem(TypedDict, total=False):
    trackId: Required[str]
    language: Required[str]
    trackKind: Required[str]
    name: Required[str]


class VideoTranscript(TypedDict, total=False):
    videoId: Required[str]
    language: Required[str]
    trackId: Required[str]
    trackKind: Required[str]
    source: Required[Literal["cache", "youtube"]]
    fetchedAt: Required[str]
    text: Required[str]
    cues: list[VideoTranscriptCuesItem]
    srt: str
    availableTracks: Required[list[VideoTranscriptAvailableTracksItem]]


class ParkAccountsResultResultsItem(TypedDict, total=False):
    accountId: Required[str]
    result: Required[Literal["parked", "skipped"]]
    reason: Literal[
        "not_found",
        "already_parked",
        "owner_not_eligible",
        "connected_under_30d",
        "reparked_too_soon",
        "would_leave_under_100",
        "parking_unavailable",
    ]


class ParkAccountsResult(TypedDict, total=False):
    results: Required[list[ParkAccountsResultResultsItem]]


class UnparkAccountsResultResultsItem(TypedDict, total=False):
    accountId: Required[str]
    result: Required[Literal["unparked", "skipped"]]
    reason: Literal["not_found", "not_parked"]


class UnparkAccountsResult(TypedDict, total=False):
    results: Required[list[UnparkAccountsResultResultsItem]]


class AccountProfileMoveJobResultOption1(TypedDict, total=False):
    accountId: Required[str]
    fromProfileId: Required[str]
    profileId: Required[str]


class AccountProfileMoveJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["account_profile_move"]]
    result: Required[AccountProfileMoveJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class AccountRelationship(TypedDict, total=False):
    userId: Required[str]
    accountId: Required[str]
    isFollower: Required[bool | None]
    isFollowedByAccount: Required[bool | None]
    followerCount: Required[float | None]
    isVerified: Required[bool | None]
    username: Required[str | None]
    name: Required[str | None]
    unavailableReason: Required[str | None]


class AccountSettingsOption1Settings(TypedDict, total=False):
    stripeAccountId: Required[str]
    livemode: Required[bool]
    forwardSales: Required[bool]


class AccountSettingsOption1(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["stripe"]]
    settings: Required[AccountSettingsOption1Settings]


class AccountSettingsOption2Settings(TypedDict, total=False):
    orgId: Required[str]
    orgName: Required[str | None]
    environment: Required[Literal["production", "sandbox"]]
    instanceUrl: Required[str]
    installedBy: Required[str | None]
    syncContacts: Required[bool]
    logMessages: Required[bool]
    createAs: Required[Literal["lead", "contact"]]
    logDeliveryStatus: Required[bool]
    syncIssue: Required[AccountHealthCheckImapHealthOption1ImapLastErrorOption1 | None]
    useOpportunitiesInResults: Required[bool]
    reportOpportunitiesToAds: Required[bool]


class AccountSettingsOption2(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["salesforce"]]
    settings: Required[AccountSettingsOption2Settings]


class AccountSettingsOption3SettingsSyncIssueOption1(TypedDict, total=False):
    code: Required[str]
    message: Required[str]
    at: Required[str]
    properties: Required[list[str]]


class AccountSettingsOption3SettingsQualifiedLeadsOption1(TypedDict, total=False):
    enabled: Required[bool]
    property: Required[str]
    values: Required[list[str]]


class AccountSettingsOption3Settings(TypedDict, total=False):
    hubId: Required[str]
    hubDomain: Required[str | None]
    scopes: Required[list[str]]
    syncContacts: Required[bool]
    logMessages: Required[bool]
    logDeliveryStatus: Required[bool]
    contactDefaults: Required[dict[str, str]]
    syncIssue: Required[AccountSettingsOption3SettingsSyncIssueOption1 | None]
    reportDeals: Required[bool]
    useDealsAsResults: Required[bool]
    qualifiedLeads: Required[AccountSettingsOption3SettingsQualifiedLeadsOption1 | None]


class AccountSettingsOption3(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["hubspot"]]
    settings: Required[AccountSettingsOption3Settings]


class AccountSettingsOption4Settings(TypedDict, total=False):
    locationId: Required[str]
    companyId: Required[str | None]
    locationName: Required[str | None]
    installedBy: Required[str | None]
    relayConversions: Required[bool]
    writeBackAttribution: Required[bool]
    reportToAds: Required[bool]
    syncContacts: Required[bool]
    logMessages: Required[bool]
    logDeliveryStatus: Required[bool]
    syncAdLeads: Required[bool]
    mirrorConversations: Required[bool]


class AccountSettingsOption4(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["gohighlevel"]]
    settings: Required[AccountSettingsOption4Settings]


class AccountSettingsOption5Settings(TypedDict, total=False):
    username: Required[str | None]
    displayName: Required[str | None]
    profilePicture: Required[str | None]
    channelId: Required[str | None]
    channelName: Required[str | None]
    channelType: Required[str | None]
    teamId: Required[str | None]
    teamName: Required[str | None]
    defaultUsername: Required[str | None]
    defaultIconUrl: Required[str | None]


class AccountSettingsOption5(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["slack"]]
    settings: Required[AccountSettingsOption5Settings]


class AccountSettingsOption6Settings(TypedDict, total=False):
    username: Required[str | None]
    displayName: Required[str | None]
    profilePicture: Required[str | None]
    channelId: Required[str | None]
    channelName: Required[str | None]
    channelType: Required[str | None]
    guildId: Required[str | None]
    webhookUsername: Required[str | None]
    webhookAvatarUrl: Required[str | None]


class AccountSettingsOption6(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["discord"]]
    settings: Required[AccountSettingsOption6Settings]


class AccountSettingsOption7Settings(TypedDict, total=False):
    defaultLangs: Required[list[str] | None]


class AccountSettingsOption7(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["bluesky"]]
    settings: Required[AccountSettingsOption7Settings]


class AccountSettingsOption8Settings(TypedDict, total=False):
    url: Required[str]
    token: Required[str]
    encodingAESKey: Required[str]
    encryptionMode: Required[Literal["safe"]]


class AccountSettingsOption8(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["wechat"]]
    settings: Required[AccountSettingsOption8Settings]


class AccountSettingsOption9Settings(TypedDict, total=False):
    forwardOrders: Required[bool]


class AccountSettingsOption9(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["shopify"]]
    settings: Required[AccountSettingsOption9Settings]


class AccountSettingsOption10(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["wordpress"]]
    settings: Required[AccountSettingsOption9Settings]


class AccountSettingsOption11Settings(TypedDict, total=False):
    forwardSales: Required[bool]
    forwardSalesSince: Required[str | None]


class AccountSettingsOption11(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["paddle"]]
    settings: Required[AccountSettingsOption11Settings]


class AccountSettingsOption12(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["whopads"]]
    settings: Required[AccountSettingsOption11Settings]


class AccountSettingsOption13(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["chargebee"]]
    settings: Required[AccountSettingsOption11Settings]


class WebhookSubscriptionOption1(TypedDict, total=False):
    platform: Required[Literal["facebook"]]
    pageId: Required[str]
    appSubscribed: Required[bool]
    leadgen: Required[bool]
    subscribedFields: Required[list[str]]
    warning: str


class WebhookSubscriptionOption2(TypedDict, total=False):
    platform: Required[Literal["instagram"]]
    instagramUserId: Required[str]
    subscriptionId: Required[str | None]
    missingFields: Required[list[str]]
    appSubscribed: Required[bool]
    subscribedFields: Required[list[str]]


class WebhookSubscriptionRepairOption1(TypedDict, total=False):
    platform: Required[Literal["facebook"]]
    pageId: Required[str]
    appSubscribed: Required[bool]
    leadgen: Required[bool]
    subscribedFields: Required[list[str]]
    warning: str
    resubscribed: Required[Literal[True]]


class WebhookSubscriptionRepairOption2(TypedDict, total=False):
    platform: Required[Literal["instagram"]]
    instagramUserId: Required[str]
    subscriptionId: Required[str | None]
    missingFields: Required[list[str]]
    resubscribed: Required[Literal[True]]
    previousSubscriptionId: str | None
    recreated: bool


class BusinessAgentStatusManualStepsItem(TypedDict, total=False):
    step: Required[str]
    url: Required[str]
    description: Required[str]


class BusinessAgentStatus(TypedDict, total=False):
    eligible: Required[bool | None]
    termsAccepted: Required[bool]
    onboarded: Required[bool]
    enabled: Required[bool]
    agentId: Required[str | None]
    settings: Required[BusinessAgentSettings | None]
    manualSteps: Required[list[BusinessAgentStatusManualStepsItem]]
    unverifiedSteps: Required[list[BusinessAgentStatusManualStepsItem]]


class BusinessAgentSettings(TypedDict, total=False):
    agent_id: Required[str]
    channel: Required[str]


class BusinessAgentSettingsList(TypedDict, total=False):
    settings: Required[list[BusinessAgentSettings]]


class BusinessAgentBudgetsBudgetsItem(TypedDict, total=False):
    unit_type: Required[str]
    time_window: Required[str]
    max_budget: Required[float]


class BusinessAgentBudgets(TypedDict, total=False):
    budgets: Required[list[BusinessAgentBudgetsBudgetsItem]]


class HubSpotContactProperties(TypedDict, total=False):
    accountId: Required[str]
    properties: Required[list[HubSpotContactProperty]]


class HubSpotContactPropertyOptionsItem(TypedDict, total=False):
    label: Required[str]
    value: Required[str]


class HubSpotContactProperty(TypedDict, total=False):
    name: Required[str]
    label: Required[str]
    type: Required[str]
    options: Required[list[HubSpotContactPropertyOptionsItem]]


class MessagingProfileMenuOption1Item(TypedDict, total=False):
    locale: Required[str]
    composerInputDisabled: bool
    buttons: Required[list[dict[str, JsonValue]]]


class MessagingProfileGetStartedOption1(TypedDict, total=False):
    payload: Required[str]


class MessagingProfileGreetingOption1Item(TypedDict, total=False):
    locale: Required[str]
    text: Required[str]


class MessagingProfileIceBreakersOption1ItemQuestionsItem(TypedDict, total=False):
    question: Required[str]
    payload: Required[str]


class MessagingProfileIceBreakersOption1Item(TypedDict, total=False):
    locale: Required[str]
    questions: Required[list[MessagingProfileIceBreakersOption1ItemQuestionsItem]]


class MessagingProfileCommandsOption1Item(TypedDict, total=False):
    command: Required[str]
    description: Required[str]


class MessagingProfile(TypedDict, total=False):
    platform: Required[Literal["facebook", "instagram", "telegram"]]
    menu: list[MessagingProfileMenuOption1Item] | None
    getStarted: MessagingProfileGetStartedOption1 | None
    greeting: list[MessagingProfileGreetingOption1Item] | None
    iceBreakers: list[MessagingProfileIceBreakersOption1Item] | None
    commands: list[MessagingProfileCommandsOption1Item] | None


class AccountStory(TypedDict, total=False):
    id: Required[str]
    mediaType: str | None
    mediaProductType: str | None
    mediaUrl: str | None
    permalink: str | None
    thumbnailUrl: str | None
    timestamp: str | None
    username: str | None
    expired: bool
    metrics: dict[str, JsonValue] | None


class AccountCapabilitiesPostingTextOption1(TypedDict, total=False):
    maxLength: Required[int]
    counting: Required[Literal["characters", "x_weighted", "graphemes"]]
    maxBytes: Required[int | None]


class AccountCapabilitiesPostingMedia(TypedDict, total=False):
    maxItems: Required[int | None]
    maxItemsWithVideo: Required[int | None]


class AccountCapabilitiesPostingPostTypesItemSelectedByOption1(TypedDict, total=False):
    field: Required[str]
    value: Required[str]


class AccountCapabilitiesPostingPostTypesItem(TypedDict, total=False):
    type: Required[str]
    selectedBy: Required[
        AccountCapabilitiesPostingPostTypesItemSelectedByOption1 | None
    ]


class AccountCapabilitiesPostingFirstComment(TypedDict, total=False):
    available: Required[bool]
    unavailableReason: Required[
        Literal[
            "not_on_platform",
            "account_type",
            "missing_scope",
            "needs_reconnection",
            "billing_opt_in",
            "beta",
            "platform_disabled",
        ]
        | None
    ]
    maxLength: Required[int | None]


class AccountCapabilitiesPostingThreadItems(TypedDict, total=False):
    available: Required[bool]
    unavailableReason: Required[
        Literal[
            "not_on_platform",
            "account_type",
            "missing_scope",
            "needs_reconnection",
            "billing_opt_in",
            "beta",
            "platform_disabled",
        ]
        | None
    ]


class AccountCapabilitiesPostingPolls(TypedDict, total=False):
    available: Required[bool]
    unavailableReason: Required[
        Literal[
            "not_on_platform",
            "account_type",
            "missing_scope",
            "needs_reconnection",
            "billing_opt_in",
            "beta",
            "platform_disabled",
        ]
        | None
    ]
    maxOptions: Required[int | None]
    optionMaxLength: Required[int | None]


class AccountCapabilitiesPostingSchedulingOption1(TypedDict, total=False):
    failsAfterSeconds: Required[int]
    dailyCap: Required[int]


class AccountCapabilitiesPosting(TypedDict, total=False):
    available: Required[bool]
    unavailableReason: Required[
        Literal[
            "not_on_platform",
            "account_type",
            "missing_scope",
            "needs_reconnection",
            "billing_opt_in",
            "beta",
            "platform_disabled",
        ]
        | None
    ]
    text: Required[AccountCapabilitiesPostingTextOption1 | None]
    media: Required[AccountCapabilitiesPostingMedia]
    postTypes: Required[list[AccountCapabilitiesPostingPostTypesItem]]
    firstComment: Required[AccountCapabilitiesPostingFirstComment]
    threadItems: Required[AccountCapabilitiesPostingThreadItems]
    polls: Required[AccountCapabilitiesPostingPolls]
    thumbnails: Required[AccountCapabilitiesPostingThreadItems]
    scheduling: Required[AccountCapabilitiesPostingSchedulingOption1 | None]


class AccountCapabilitiesInboxComments(TypedDict, total=False):
    available: Required[bool]
    unavailableReason: Required[
        Literal[
            "not_on_platform",
            "account_type",
            "missing_scope",
            "needs_reconnection",
            "billing_opt_in",
            "beta",
            "platform_disabled",
        ]
        | None
    ]
    actions: Required[
        list[
            Literal[
                "reply",
                "delete",
                "hide",
                "pin",
                "like",
                "private_reply",
                "edit",
                "moderate",
            ]
        ]
    ]


class AccountCapabilitiesInboxReviews(TypedDict, total=False):
    available: Required[bool]
    unavailableReason: Required[
        Literal[
            "not_on_platform",
            "account_type",
            "missing_scope",
            "needs_reconnection",
            "billing_opt_in",
            "beta",
            "platform_disabled",
        ]
        | None
    ]
    actions: Required[list[Literal["reply", "delete_reply"]]]


class AccountCapabilitiesInbox(TypedDict, total=False):
    messages: Required[AccountCapabilitiesPostingThreadItems]
    comments: Required[AccountCapabilitiesInboxComments]
    reviews: Required[AccountCapabilitiesInboxReviews]
    mentions: Required[AccountCapabilitiesPostingThreadItems]


class AccountCapabilitiesMessagingProfile(TypedDict, total=False):
    available: Required[bool]
    unavailableReason: Required[
        Literal[
            "not_on_platform",
            "account_type",
            "missing_scope",
            "needs_reconnection",
            "billing_opt_in",
            "beta",
            "platform_disabled",
        ]
        | None
    ]
    fields: Required[list[str]]


class AccountCapabilitiesAnalytics(TypedDict, total=False):
    available: Required[bool]
    unavailableReason: Required[
        Literal[
            "not_on_platform",
            "account_type",
            "missing_scope",
            "needs_reconnection",
            "billing_opt_in",
            "beta",
            "platform_disabled",
        ]
        | None
    ]
    metrics: Required[list[str]]


class AccountCapabilitiesAds(TypedDict, total=False):
    available: Required[bool]
    unavailableReason: Required[
        Literal[
            "not_on_platform",
            "account_type",
            "missing_scope",
            "needs_reconnection",
            "billing_opt_in",
            "beta",
            "platform_disabled",
        ]
        | None
    ]
    adsPlatform: Required[str | None]


class AccountCapabilitiesMissingItem(TypedDict, total=False):
    capability: Required[str]
    reason: Required[
        Literal[
            "not_on_platform",
            "account_type",
            "missing_scope",
            "needs_reconnection",
            "billing_opt_in",
            "beta",
            "platform_disabled",
        ]
    ]
    scopes: Required[list[str]]


class AccountCapabilities(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[str]
    accountType: Required[Literal["personal", "organization", "page"] | None]
    usable: Required[bool]
    unusableReason: Required[
        Literal[
            "disabled",
            "needs_reconnection",
            "notification_only",
            "restricted_by_platform",
        ]
        | None
    ]
    posting: Required[AccountCapabilitiesPosting]
    inbox: Required[AccountCapabilitiesInbox]
    messagingProfile: Required[AccountCapabilitiesMessagingProfile]
    analytics: Required[AccountCapabilitiesAnalytics]
    ads: Required[AccountCapabilitiesAds]
    missing: Required[list[AccountCapabilitiesMissingItem]]
    catalogVersion: Required[str]


class PublishingLimitsOption1(TypedDict, total=False):
    platform: Required[Literal["instagram"]]
    canPostMore: Required[bool]
    quotaUsage: Required[float]
    quotaTotal: Required[float]
    quotaDurationSeconds: Required[float]


class PublishingLimitsOption2Creator(TypedDict, total=False):
    nickname: Required[str]
    avatarUrl: str | None
    isVerified: Required[bool]


class PublishingLimitsOption2PrivacyLevelsItem(TypedDict, total=False):
    value: Required[str]
    label: Required[str]


class PublishingLimitsOption2PostingLimits(TypedDict, total=False):
    maxVideoDurationSec: Required[float]
    interactionSettings: Required[dict[str, JsonValue]]


class PublishingLimitsOption2(TypedDict, total=False):
    platform: Required[Literal["tiktok"]]
    canPostMore: Required[bool]
    creator: Required[PublishingLimitsOption2Creator]
    privacyLevels: Required[list[PublishingLimitsOption2PrivacyLevelsItem]]
    postingLimits: Required[PublishingLimitsOption2PostingLimits]
    commercialContentTypes: list[JsonValue] | None


class ProfileLookupOption1Profile(TypedDict, total=False):
    id: Required[str]
    username: Required[str]


class ProfileLookupOption1MediaItem(TypedDict, total=False):
    id: Required[str]


class ProfileLookupOption1(TypedDict, total=False):
    platform: Required[Literal["instagram"]]
    profile: Required[ProfileLookupOption1Profile]
    media: Required[list[ProfileLookupOption1MediaItem]]


class ProfileLookupOption2(TypedDict, total=False):
    platform: Required[Literal["linkedin"]]
    urn: Required[str]
    type: Required[Literal["person", "organization"]]
    displayName: Required[str]
    mentionFormat: Required[str]
    vanityName: str
    personMentionNotice: str
    warning: str


class SoundOption1(TypedDict, total=False):
    platform: Required[Literal["instagram"]]
    audioId: Required[str]
    title: str | None


class SoundOption2(TypedDict, total=False):
    platform: Required[Literal["tiktok"]]
    id: Required[str]
    commercialMusicId: Required[str]
    name: Required[str]


class Place(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    address: Required[str]


class AccountMention(TypedDict, total=False):
    id: Required[str]
    platform: Required[Literal["facebook", "instagram"]]
    type: Required[Literal["tagged", "visitor"]]


class SlackWorkspaceMembersDataItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    username: Required[str | None]
    picture: Required[str | None]


class SlackWorkspaceMembers(TypedDict, total=False):
    data: Required[list[SlackWorkspaceMembersDataItem]]


class DestinationLocationValidation(TypedDict, total=False):
    valid: Required[Literal[True]]
    location: Required[dict[str, JsonValue]]


class DestinationPageInstagramAccountOption1(TypedDict, total=False):
    id: Required[str]
    username: Required[str | None]


class DestinationPage(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    isDefault: Required[bool]
    kind: Required[Literal["page"]]
    username: Required[str | None]
    category: Required[str | None]
    followers: Required[float | None]
    instagramAccount: Required[DestinationPageInstagramAccountOption1 | None]


class DestinationLocation(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    isDefault: Required[bool]
    kind: Required[Literal["location"]]
    googleAccountId: Required[str]
    googleAccountName: Required[str | None]
    address: Required[str | None]
    category: Required[str | None]
    websiteUrl: Required[str | None]
    storeCode: Required[str | None]


class DestinationBoard(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    isDefault: Required[bool]
    kind: Required[Literal["board"]]
    description: Required[str | None]
    privacy: Required[str | None]
    url: Required[str | None]
    imageCoverUrl: Required[str | None]


class DestinationOrganization(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    isDefault: Required[bool]
    kind: Required[Literal["organization"]]
    urn: Required[str | None]
    vanityName: Required[str | None]
    logoUrl: Required[str | None]


class DestinationMember(TypedDict, total=False):
    id: Required[Literal["personal"]]
    name: Required[str]
    isDefault: Required[bool]
    kind: Required[Literal["member"]]


class DestinationPlaylist(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    isDefault: Required[bool]
    kind: Required[Literal["playlist"]]
    description: Required[str]
    privacy: Required[str]
    itemCount: Required[float]
    thumbnailUrl: Required[str | None]


class DestinationChannel(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    isDefault: Required[bool]
    kind: Required[Literal["channel"]]
    type: Required[float]


class DefaultDestination(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]


class BusinessAgentConnectorLogs(TypedDict, total=False):
    data: Required[list[JsonValue]]
    stats: JsonValue


class BusinessAgentConnectorToolRun(TypedDict, total=False):
    output: str
    status: str


class BusinessAgentEventAccepted(TypedDict, total=False):
    status: Required[str]
    agent_event_id: str


class BusinessAgentEvalCases(TypedDict, total=False):
    data: Required[list[dict[str, JsonValue]]]


class BusinessAgentEvalRunStarted(TypedDict, total=False):
    job_id: Required[str]
    status: Required[str]


class BusinessAgentEvalSummaries(TypedDict, total=False):
    data: Required[list[JsonValue]]


class FacebookPageInfo(TypedDict, total=False):
    about: Required[str | None]
    description: Required[str | None]
    website: Required[str | None]
    phone: Required[str | None]
    emails: Required[list[str]]
    hours: Required[dict[str, str]]


class InstagramCollaborator(TypedDict, total=False):
    id: Required[str]
    username: Required[str | None]
    inviteStatus: Required[str | None]


class InstagramHashtagResearch(TypedDict, total=False):
    hashtag: Required[ErrorErrorDetailsOption11BusinessesItem]
    topMedia: Required[list[InstagramHashtagMedia]]
    recentMedia: Required[list[InstagramHashtagMedia]]
    recentlySearchedCount: Required[int | None]
    weeklySearchLimit: Required[int]


class InstagramHashtagMedia(TypedDict, total=False):
    id: Required[str]
    caption: Required[str | None]
    mediaType: Required[str | None]
    mediaProductType: Required[str | None]
    mediaUrl: Required[str | None]
    thumbnailUrl: Required[str | None]
    permalink: Required[str | None]
    timestamp: Required[str | None]
    likeCount: Required[float | None]
    commentsCount: Required[float | None]


class FacebookAlbum(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    description: Required[str | None]
    count: Required[float | None]
    createdTime: Required[str | None]


class PickerSession(TypedDict, total=False):
    id: Required[str]
    url: Required[str]
    expiresAt: Required[str]


class File(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    provider: Required[Literal["google", "microsoft"]]
    name: Required[str]
    kind: Required[Literal["file", "folder"]]
    mimeType: Required[str | None]
    size: Required[float | None]
    parentId: Required[str | None]
    webUrl: Required[str | None]
    downloadable: Required[bool]
    exportMimeType: str | None
    createdAt: Required[str | None]
    modifiedAt: Required[str | None]
    trashed: Required[bool]


class TrashedFile(TypedDict, total=False):
    id: Required[str]
    trashed: Required[Literal[True]]


class FileShareLink(TypedDict, total=False):
    url: Required[str]
    scope: Required[Literal["anyone_with_link"]]


class Calendar(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    provider: Required[Literal["google", "microsoft"]]
    name: Required[str]
    primary: Required[bool]
    timezone: Required[str | None]
    color: Required[str | None]
    readOnly: Required[bool]


class CalendarFreeBusyBusyOption1Item(TypedDict, total=False):
    start: Required[str]
    end: Required[str]


class CalendarFreeBusyCalendarsItem(TypedDict, total=False):
    id: Required[str]
    busy: Required[list[CalendarFreeBusyBusyOption1Item]]
    error: ConnectionErrorOption1


class CalendarFreeBusyPeopleItem(TypedDict, total=False):
    email: Required[str]
    busy: Required[list[CalendarFreeBusyBusyOption1Item]]
    error: ConnectionErrorOption1


CalendarFreeBusy = TypedDict(
    "CalendarFreeBusy",
    {
        "accountId": "Required[str]",
        "from": "Required[str]",
        "to": "Required[str]",
        "busy": "Required[list[CalendarFreeBusyBusyOption1Item] | None]",
        "calendars": "Required[list[CalendarFreeBusyCalendarsItem]]",
        "people": "Required[list[CalendarFreeBusyPeopleItem]]",
        "error": "ConnectionErrorOption1",
    },
    total=False,
)

CalendarAvailabilityTimeSlotsItem = TypedDict(
    "CalendarAvailabilityTimeSlotsItem",
    {
        "from": "Required[str]",
        "to": "Required[str]",
        "accountIds": "Required[list[str]]",
    },
    total=False,
)


class CalendarAvailability(TypedDict, total=False):
    timeSlots: Required[list[CalendarAvailabilityTimeSlotsItem]]


class CalendarEventParticipantsItem(TypedDict, total=False):
    email: Required[str]
    name: str | None
    status: Required[Literal["accepted", "declined", "tentative", "pending"]]
    comment: str | None
    optional: Required[bool]
    resource: Required[bool]
    self: Required[bool]
    organizer: Required[bool]


class CalendarEventRemindersOverridesItem(TypedDict, total=False):
    method: Required[Literal["popup", "email"]]
    minutes: Required[float]


class CalendarEventReminders(TypedDict, total=False):
    useDefault: Required[bool]
    overrides: Required[list[CalendarEventRemindersOverridesItem]]


class CalendarEventConferencingOption1(TypedDict, total=False):
    provider: Required[Literal["google_meet", "teams", "other"]]
    url: Required[str]


class CalendarEvent(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    provider: Required[Literal["google", "microsoft"]]
    calendarId: Required[str]
    title: Required[str]
    description: Required[str | None]
    location: Required[str | None]
    start: Required[str]
    end: Required[str]
    allDay: Required[bool]
    timezone: Required[str | None]
    participants: Required[list[CalendarEventParticipantsItem]]
    organizer: Required[EmailDraftFromOption1 | None]
    recurrence: Required[list[str] | None]
    reminders: Required[CalendarEventReminders]
    conferencing: Required[CalendarEventConferencingOption1 | None]
    busy: Required[bool]
    visibility: Required[Literal["default", "public", "private"]]
    status: Required[Literal["confirmed", "tentative", "cancelled"]]
    icalUid: Required[str | None]
    masterEventId: Required[str | None]
    type: Required[Literal["single", "series", "occurrence", "exception"]]
    originalStart: Required[str | None]
    htmlLink: Required[str | None]
    readOnly: Required[bool]
    metadata: dict[str, str]
    createdAt: Required[str | None]
    updatedAt: Required[str | None]


class GoogleBusinessLocationDetails(TypedDict, total=False):
    locationId: Required[str]
    fetchedAt: Required[str]
    details: Required[dict[str, JsonValue]]


class GoogleBusinessMediaItem(TypedDict, total=False):
    id: Required[str]
    format: Required[str | None]
    category: Required[str | None]
    url: Required[str | None]
    thumbnailUrl: Required[str | None]
    description: Required[str | None]
    createdAt: Required[str | None]


class GoogleBusinessServicesServiceItemsItemStructuredServiceItem(
    TypedDict, total=False
):
    serviceTypeId: Required[str]
    description: str


class GoogleBusinessServicesServiceItemsItemFreeFormServiceItemLabel(
    TypedDict, total=False
):
    displayName: Required[str]
    description: str
    languageCode: str


class GoogleBusinessServicesServiceItemsItemFreeFormServiceItem(TypedDict, total=False):
    category: Required[str]
    label: Required[GoogleBusinessServicesServiceItemsItemFreeFormServiceItemLabel]


class GoogleBusinessServicesServiceItemsItemPrice(TypedDict, total=False):
    currencyCode: str
    units: str
    nanos: int


class GoogleBusinessServicesServiceItemsItem(TypedDict, total=False):
    structuredServiceItem: GoogleBusinessServicesServiceItemsItemStructuredServiceItem
    freeFormServiceItem: GoogleBusinessServicesServiceItemsItemFreeFormServiceItem
    price: GoogleBusinessServicesServiceItemsItemPrice


class GoogleBusinessServices(TypedDict, total=False):
    locationId: Required[str]
    serviceItems: Required[list[GoogleBusinessServicesServiceItemsItem]]


class GoogleBusinessAttributes(TypedDict, total=False):
    locationId: Required[str]
    attributes: Required[list[GoogleBusinessAttribute]]


class GoogleBusinessAttribute(TypedDict, total=False):
    name: Required[str]


class GoogleBusinessFoodMenus(TypedDict, total=False):
    locationId: Required[str]
    menus: Required[list[GoogleBusinessFoodMenu]]


class GoogleBusinessPlaceAction(TypedDict, total=False):
    id: Required[str]
    placeActionType: Required[str | None]
    uri: Required[str | None]
    providerType: Required[str | None]
    isEditable: Required[bool | None]
    isPreferred: Required[bool | None]
    createdAt: Required[str | None]
    updatedAt: Required[str | None]


class GoogleBusinessVerifications(TypedDict, total=False):
    locationId: Required[str]
    voiceOfMerchantState: Required[GoogleBusinessVoiceOfMerchantState]
    verifications: Required[list[GoogleBusinessVerification]]


class GoogleBusinessVerification(TypedDict, total=False):
    id: Required[str]
    method: Required[str | None]
    state: Required[str | None]
    createdAt: Required[str | None]
    announcement: Required[str | None]


class GoogleBusinessVerificationOptions(TypedDict, total=False):
    locationId: Required[str]
    options: Required[list[GoogleBusinessVerificationOption]]


class GoogleBusinessAttributeMetadata(TypedDict, total=False):
    id: Required[str]
    valueType: Required[str | None]
    displayName: Required[str | None]
    groupDisplayName: Required[str | None]
    repeatable: Required[bool]
    deprecated: Required[bool]
    values: Required[list[dict[str, JsonValue]]]


class GoogleBusinessCategory(TypedDict, total=False):
    id: Required[str]
    displayName: Required[str | None]


class AdAccountAdRequestCitiesItem(TypedDict, total=False):
    key: Required[str]
    radius: float
    distance_unit: Literal["mile", "kilometer"]


class AdAccountAdRequestRegionsItem(TypedDict, total=False):
    key: Required[str]


class AdAccountAdRequestZipsItem(TypedDict, total=False):
    key: Required[str]
    name: str


class AdAccountAdRequestCustomLocationsItem(TypedDict, total=False):
    latitude: Required[float]
    longitude: Required[float]
    radius: Required[float]
    distanceUnit: Required[Literal["mile", "kilometer"]]
    name: str
    address: str


class AdAccountAdRequestExcludedLocations(TypedDict, total=False):
    countries: list[str]
    countryGroups: list[
        Literal[
            "africa",
            "asia",
            "europe",
            "north_america",
            "south_america",
            "oceania",
            "central_america",
            "caribbean",
            "eea",
            "euro_area",
            "nafta",
            "mercosur",
            "afta",
            "apec",
            "gcc",
            "cisfta",
            "emerging_markets",
            "itunes_app_store",
            "android_free_store",
            "android_paid_store",
        ]
    ]
    regions: list[AdAccountAdRequestRegionsItem]
    cities: list[AdAccountAdRequestCitiesItem]
    zips: list[AdAccountAdRequestRegionsItem]
    places: list[AdAccountAdRequestRegionsItem]
    neighborhoods: list[AdAccountAdRequestRegionsItem]
    customLocations: list[AdAccountAdRequestCustomLocationsItem]


class AdAccountAdRequestBehaviorsItem(TypedDict, total=False):
    id: Required[str]
    name: str


class AdAccountAdRequestTargetingCitiesItem(TypedDict, total=False):
    key: Required[str]
    name: str
    radius: float
    distanceUnit: Literal["mile", "kilometer"]


class AdAccountAdRequestTargetingExcludedLocations(TypedDict, total=False):
    countries: list[str]
    countryGroups: list[
        Literal[
            "africa",
            "asia",
            "europe",
            "north_america",
            "south_america",
            "oceania",
            "central_america",
            "caribbean",
            "eea",
            "euro_area",
            "nafta",
            "mercosur",
            "afta",
            "apec",
            "gcc",
            "cisfta",
            "emerging_markets",
            "itunes_app_store",
            "android_free_store",
            "android_paid_store",
        ]
    ]
    regions: list[AdAccountAdRequestZipsItem]
    cities: list[AdAccountAdRequestTargetingCitiesItem]
    zips: list[AdAccountAdRequestZipsItem]
    places: list[AdAccountAdRequestZipsItem]
    neighborhoods: list[AdAccountAdRequestZipsItem]
    customLocations: list[AdAccountAdRequestCustomLocationsItem]


class AdAccountAdRequestTargetingPlacements(TypedDict, total=False):
    publisherPlatforms: list[
        Literal[
            "facebook",
            "instagram",
            "threads",
            "messenger",
            "audience_network",
            "whatsapp",
        ]
    ]
    facebookPositions: list[
        Literal[
            "feed",
            "right_hand_column",
            "marketplace",
            "story",
            "search",
            "instream_video",
            "facebook_reels",
            "facebook_reels_overlay",
            "profile_feed",
            "notification",
        ]
    ]
    instagramPositions: list[
        Literal[
            "stream",
            "story",
            "explore",
            "explore_home",
            "reels",
            "profile_feed",
            "ig_search",
            "profile_reels",
        ]
    ]
    messengerPositions: list[Literal["messenger_home", "sponsored_messages", "story"]]
    audienceNetworkPositions: list[Literal["classic", "rewarded_video"]]
    threadsPositions: list[Literal["threads_stream"]]
    whatsappPositions: list[Literal["status"]]
    devicePlatforms: list[Literal["mobile", "desktop"]]


class AdAccountAdRequestTargeting(TypedDict, total=False):
    countries: list[str]
    countryGroups: list[
        Literal[
            "africa",
            "asia",
            "europe",
            "north_america",
            "south_america",
            "oceania",
            "central_america",
            "caribbean",
            "eea",
            "euro_area",
            "nafta",
            "mercosur",
            "afta",
            "apec",
            "gcc",
            "cisfta",
            "emerging_markets",
            "itunes_app_store",
            "android_free_store",
            "android_paid_store",
        ]
    ]
    regions: list[AdAccountAdRequestZipsItem]
    cities: list[AdAccountAdRequestTargetingCitiesItem]
    zips: list[AdAccountAdRequestZipsItem]
    metros: list[AdAccountAdRequestZipsItem]
    customLocations: list[AdAccountAdRequestCustomLocationsItem]
    places: list[AdAccountAdRequestZipsItem]
    neighborhoods: list[AdAccountAdRequestZipsItem]
    excludedLocations: AdAccountAdRequestTargetingExcludedLocations
    ageMin: int
    ageMax: int
    gender: Literal["all", "male", "female"]
    incomeTier: Literal["top_5", "top_10", "top_10_25", "top_25_50"]
    languages: list[str]
    userOs: list[str]
    userDevice: list[str]
    interests: list[AdAccountAdRequestBehaviorsItem]
    behaviors: list[AdAccountAdRequestBehaviorsItem]
    workPositions: list[AdAccountAdRequestBehaviorsItem]
    workEmployers: list[AdAccountAdRequestBehaviorsItem]
    workIndustries: list[AdAccountAdRequestBehaviorsItem]
    industries: list[str]
    companySizes: list[str]
    seniorities: list[str]
    jobFunctions: list[str]
    jobTitles: list[str]
    skills: list[str]
    audienceInclude: list[str]
    audienceExclude: list[str]
    devices: list[Literal["MOBILE", "DESKTOP", "TABLET", "CONNECTED_TV"]]
    placements: AdAccountAdRequestTargetingPlacements
    communities: list[str]
    excludedCommunities: list[str]
    conversationKeywords: list[str]
    excludedConversationKeywords: list[str]


class AdAccountAdRequestTrackingUrlTagsItem(TypedDict, total=False):
    key: Required[str]
    value: Required[str]


class AdAccountAdRequestTracking(TypedDict, total=False):
    pixelId: str
    urlTags: list[AdAccountAdRequestTrackingUrlTagsItem]
    zernioTag: bool


class AdAccountAdRequestSmartTargeting(TypedDict, total=False):
    audience: bool
    interestsBehaviors: bool


class AdAccountAdRequestImages(TypedDict, total=False):
    landscape: Literal[""] | str
    square: Literal[""] | str
    logo: Literal[""] | str


class AdAccountAdRequestVideo(TypedDict, total=False):
    url: Literal[""] | str
    id: str
    thumbnailUrl: Literal[""] | str


class AdAccountAdRequestCatalogIntroCardsItem(TypedDict, total=False):
    imageUrl: Required[str]
    linkUrl: str
    headline: Required[str]
    description: str
    callToAction: str


class AdAccountAdRequestMessageExtensionsItem(TypedDict, total=False):
    type: Required[Literal["whatsapp"]]


class AdAccountAdRequestDynamicCreative(TypedDict, total=False):
    imageUrls: list[str]
    videoUrls: list[str]
    bodies: list[str]
    titles: list[str]
    descriptions: list[str]
    linkUrls: list[str]
    callToActionTypes: list[str]
    adFormat: Literal["SINGLE_IMAGE", "CAROUSEL_IMAGE", "SINGLE_VIDEO"]


class AdAccountAdRequestPlacementAssetsRulesItem(TypedDict, total=False):
    imageUrl: Literal[""] | str
    videoUrl: Literal[""] | str
    videoId: str
    thumbnailUrl: Literal[""] | str
    headline: str
    body: str
    description: str
    placements: Required[AdAccountAdRequestTargetingPlacements]


class AdAccountAdRequestPlacementAssets(TypedDict, total=False):
    defaultImageUrl: Literal[""] | str
    defaultVideoUrl: Literal[""] | str
    defaultVideoId: str
    defaultThumbnailUrl: Literal[""] | str
    rules: Required[list[AdAccountAdRequestPlacementAssetsRulesItem]]


class AdAccountAdRequestTranslationsItem(TypedDict, total=False):
    locale: Required[str]
    headline: str
    body: str
    description: str
    linkUrl: str
    imageUrl: Literal[""] | str
    videoUrl: Literal[""] | str
    thumbnailUrl: Literal[""] | str


class AdAccountAdRequestCarouselCardsItemVideo(TypedDict, total=False):
    url: str
    id: str
    thumbnailUrl: str


class AdAccountAdRequestCarouselCardsItem(TypedDict, total=False):
    imageUrl: str
    video: AdAccountAdRequestCarouselCardsItemVideo
    linkUrl: str
    headline: str
    description: str
    callToAction: str


class AdAccountAdRequestAssetGroupImages(TypedDict, total=False):
    landscape: Required[list[str]]
    square: Required[list[str]]
    logo: Required[list[str]]


class AdAccountAdRequestAssetGroup(TypedDict, total=False):
    name: str
    finalUrl: Required[str]
    headlines: Required[list[str]]
    longHeadline: Required[str]
    descriptions: Required[list[str]]
    businessName: Required[str]
    images: Required[AdAccountAdRequestAssetGroupImages]
    youtubeVideoId: str


class AdAccountAdRequestMerchantCenter(TypedDict, total=False):
    merchantId: Required[str]
    feedLabel: str
    listingType: Literal["vehicles"]


class AdAccountAdRequestDemandGenImages(TypedDict, total=False):
    landscape: list[str]
    square: list[str]
    portrait: list[str]
    logo: Required[list[str]]


class AdAccountAdRequestDemandGenCarouselCardsItemImages(TypedDict, total=False):
    landscape: str
    square: str
    portrait: str


class AdAccountAdRequestDemandGenCarouselCardsItem(TypedDict, total=False):
    headline: Required[str]
    finalUrl: str
    callToAction: str
    images: Required[AdAccountAdRequestDemandGenCarouselCardsItemImages]


class AdAccountAdRequestDemandGenAudienceAgeRangesItem(TypedDict, total=False):
    min: Required[
        Literal[18]
        | Literal[25]
        | Literal[35]
        | Literal[45]
        | Literal[55]
        | Literal[65]
    ]
    max: Literal[24] | Literal[34] | Literal[44] | Literal[54] | Literal[64]


class AdAccountAdRequestDemandGenAudience(TypedDict, total=False):
    userLists: list[str]
    userInterests: list[str]
    customAudiences: list[str]
    ageRanges: list[AdAccountAdRequestDemandGenAudienceAgeRangesItem]
    genders: list[Literal["male", "female", "undetermined"]]


class AdAccountAdRequestDemandGen(TypedDict, total=False):
    adGroupName: str
    finalUrl: Required[str]
    businessName: Required[str]
    headlines: Required[list[str]]
    longHeadlines: list[str]
    descriptions: Required[list[str]]
    callToAction: str
    images: Required[AdAccountAdRequestDemandGenImages]
    youtubeVideoIds: list[str]
    carouselCards: list[AdAccountAdRequestDemandGenCarouselCardsItem]
    channels: list[
        Literal[
            "youtube_in_stream",
            "youtube_in_feed",
            "youtube_shorts",
            "discover",
            "gmail",
            "display",
        ]
    ]
    audience: AdAccountAdRequestDemandGenAudience
    audienceId: str


class AdAccountAdRequestKeywordsItemOption2(TypedDict, total=False):
    text: Required[str]
    matchType: str


class AdAccountAdRequestAdditionalHeadlinesItemOption2(TypedDict, total=False):
    text: Required[str]
    pinnedField: Literal["HEADLINE_1", "HEADLINE_2", "HEADLINE_3"]


class AdAccountAdRequestAdditionalDescriptionsItemOption2(TypedDict, total=False):
    text: Required[str]
    pinnedField: Literal["DESCRIPTION_1", "DESCRIPTION_2"]


class AdAccountAdRequestSitelinksItem(TypedDict, total=False):
    text: Required[str]
    linkUrl: Required[str]
    description1: str
    description2: str


class AdAccountAdRequestStructuredSnippetsItem(TypedDict, total=False):
    header: Required[
        Literal[
            "Amenities",
            "Brands",
            "Courses",
            "Degree programs",
            "Destinations",
            "Featured hotels",
            "Insurance coverage",
            "Models",
            "Neighborhoods",
            "Service catalog",
            "Shows",
            "Styles",
            "Types",
        ]
    ]
    values: Required[list[str]]


class AdAccountAdRequestCallAssetsItemAdScheduleItem(TypedDict, total=False):
    dayOfWeek: Required[
        Literal[
            "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"
        ]
    ]
    startHour: Required[int]
    startMinute: Literal[0] | Literal[15] | Literal[30] | Literal[45]
    endHour: Required[int]
    endMinute: Literal[0] | Literal[15] | Literal[30] | Literal[45]


class AdAccountAdRequestCallAssetsItem(TypedDict, total=False):
    countryCode: Required[str]
    phoneNumber: Required[str]
    conversionReportingState: Literal[
        "USE_ACCOUNT_LEVEL_CALL_CONVERSION_ACTION",
        "USE_RESOURCE_LEVEL_CALL_CONVERSION_ACTION",
        "DISABLED",
    ]
    conversionAction: str
    adSchedule: list[AdAccountAdRequestCallAssetsItemAdScheduleItem]


class AdAccountAdRequestAttributionSpecItem(TypedDict, total=False):
    eventType: Required[Literal["CLICK_THROUGH", "VIEW_THROUGH", "ENGAGED_VIDEO_VIEW"]]
    windowDays: Required[Literal[1] | Literal[7] | Literal[28]]


class AdAccountAdRequestTargetImpressionShare(TypedDict, total=False):
    location: Required[
        Literal["ANYWHERE_ON_PAGE", "TOP_OF_PAGE", "ABSOLUTE_TOP_OF_PAGE"]
    ]
    percent: Required[float]
    maxCpc: Required[float]


class AdAccountAdRequestManualCpc(TypedDict, total=False):
    maxCpc: Required[float]


class AdAccountAdRequestNetworkSettings(TypedDict, total=False):
    searchPartners: bool
    displayNetwork: bool


class AdAccountAdRequestBrandIdentity(TypedDict, total=False):
    displayName: Required[str]
    imageUrl: Required[str]


class AdAccountAdRequestPromotedObject(TypedDict, total=False):
    pixelId: str
    customEventType: str
    customEventStr: str
    pageId: str
    applicationId: str
    objectStoreUrl: str
    customConversionId: str
    productCatalogId: str
    productSetId: str
    offlineConversionDataSetId: str
    whatsappPhoneNumber: str


class AdAccountAdRequestCreativesItem(TypedDict, total=False):
    name: str | None
    creativeFeatures: dict[str, Literal["OPT_IN", "OPT_OUT"]]
    promotion: JsonValue
    headline: str
    body: str
    description: str
    callToAction: str
    linkUrl: str
    imageUrl: Literal[""] | str
    video: AdAccountAdRequestVideo


class AdAccountAdRequest(TypedDict, total=False):
    countries: list[str]
    countryGroups: list[
        Literal[
            "africa",
            "asia",
            "europe",
            "north_america",
            "south_america",
            "oceania",
            "central_america",
            "caribbean",
            "eea",
            "euro_area",
            "nafta",
            "mercosur",
            "afta",
            "apec",
            "gcc",
            "cisfta",
            "emerging_markets",
            "itunes_app_store",
            "android_free_store",
            "android_paid_store",
        ]
    ]
    cities: list[AdAccountAdRequestCitiesItem]
    regions: list[AdAccountAdRequestRegionsItem]
    zips: list[AdAccountAdRequestZipsItem]
    metros: list[AdAccountAdRequestZipsItem]
    customLocations: list[AdAccountAdRequestCustomLocationsItem]
    places: list[AdAccountAdRequestRegionsItem]
    neighborhoods: list[AdAccountAdRequestRegionsItem]
    excludedLocations: AdAccountAdRequestExcludedLocations
    behaviors: list[AdAccountAdRequestBehaviorsItem]
    workPositions: list[AdAccountAdRequestBehaviorsItem]
    workEmployers: list[AdAccountAdRequestBehaviorsItem]
    workIndustries: list[AdAccountAdRequestBehaviorsItem]
    incomeTier: Literal["top_5", "top_10", "top_10_25", "top_25_50"]
    languages: list[str]
    userOs: list[str]
    userDevice: list[str]
    savedTargetingId: str
    targeting: AdAccountAdRequestTargeting
    rawTargeting: dict[str, JsonValue]
    audienceInclude: list[str]
    audienceExclude: list[str]
    gender: Literal["all", "male", "female"]
    metaSavedAudienceId: str
    name: str
    campaignName: str
    adSetName: str
    adName: str
    tracking: AdAccountAdRequestTracking
    goal: str
    optimizationGoal: str
    billingEvent: str
    smartTargeting: AdAccountAdRequestSmartTargeting
    budgetAmount: float
    budgetType: Literal["daily", "lifetime"]
    budgetLevel: Literal["adset", "campaign"]
    currency: str
    headline: str
    longHeadline: str
    body: str
    description: str
    bodies: list[str]
    headlines: list[str]
    descriptions: list[str]
    callToAction: str
    linkUrl: str
    callToActionLink: str
    imageUrl: Literal[""] | str
    images: AdAccountAdRequestImages
    video: AdAccountAdRequestVideo
    businessName: str
    boardId: str
    organizationId: str
    placements: AdAccountAdRequestTargetingPlacements
    specialAdCategories: list[
        Literal[
            "HOUSING",
            "EMPLOYMENT",
            "CREDIT",
            "ISSUES_ELECTIONS_POLITICS",
            "FINANCIAL_PRODUCTS_SERVICES",
            "ONLINE_GAMBLING_AND_GAMING",
        ]
    ]
    specialAdCategoryCountry: list[str]
    regionalRegulatedCategories: list[str]
    regionalRegulationIdentities: dict[str, str | float]
    creativeFeatures: dict[str, Literal["OPT_IN", "OPT_OUT"]]
    catalogFormat: Literal[
        "single_image",
        "carousel_images_multi_items",
        "carousel_images_single_item",
        "carousel_slideshows",
    ]
    catalogIntroCards: list[AdAccountAdRequestCatalogIntroCardsItem]
    promotion: JsonValue
    multiAdvertiser: Literal["OPT_IN", "OPT_OUT"]
    messageExtensions: list[AdAccountAdRequestMessageExtensionsItem]
    aiDisclosure: Literal["OPT_IN", "OPT_OUT"]
    websiteOnly: bool
    allowComments: bool
    retryOnServerError: bool
    buyingType: Literal["AUCTION", "RESERVED"]
    rfPredictionId: str
    ageMin: int
    ageMax: int
    industries: list[str]
    companySizes: list[str]
    seniorities: list[str]
    jobFunctions: list[str]
    jobTitles: list[str]
    skills: list[str]
    interests: list[JsonValue]
    endDate: str
    startDate: str
    pageId: str
    instagramAccountId: str
    dynamicCreative: AdAccountAdRequestDynamicCreative
    placementAssets: AdAccountAdRequestPlacementAssets
    defaultLocale: str
    translations: list[AdAccountAdRequestTranslationsItem]
    carouselCards: list[AdAccountAdRequestCarouselCardsItem]
    optimizeCardOrder: bool
    audienceId: str
    devices: list[Literal["MOBILE", "DESKTOP", "TABLET", "CONNECTED_TV"]]
    campaignType: Literal["display", "search", "pmax", "demand_gen"]
    locationTargetingType: Literal["presence", "presence_or_interest"]
    assetGroup: AdAccountAdRequestAssetGroup
    merchantCenter: AdAccountAdRequestMerchantCenter
    demandGen: AdAccountAdRequestDemandGen
    keywords: list[str | AdAccountAdRequestKeywordsItemOption2]
    negativeKeywords: list[str | AdAccountAdRequestKeywordsItemOption2]
    campaignNegativeKeywords: list[str | AdAccountAdRequestKeywordsItemOption2]
    additionalHeadlines: list[str | AdAccountAdRequestAdditionalHeadlinesItemOption2]
    additionalDescriptions: list[
        str | AdAccountAdRequestAdditionalDescriptionsItemOption2
    ]
    sitelinks: list[AdAccountAdRequestSitelinksItem]
    callouts: list[str]
    structuredSnippets: list[AdAccountAdRequestStructuredSnippetsItem]
    callAssets: list[AdAccountAdRequestCallAssetsItem]
    advantageAudience: Literal[0] | Literal[1] | bool
    attributionSpec: list[AdAccountAdRequestAttributionSpecItem]
    adSetId: str
    phoneNumber: str
    existingCreativeId: str
    existingCampaignId: str
    status: Literal["ACTIVE", "PAUSED"]
    campaignStatus: Literal["ACTIVE", "PAUSED"]
    adSetStatus: Literal["ACTIVE", "PAUSED"]
    adStatus: Literal["ACTIVE", "PAUSED"]
    bidStrategy: Literal[
        "LOWEST_COST_WITHOUT_CAP",
        "LOWEST_COST_WITH_BID_CAP",
        "COST_CAP",
        "LOWEST_COST_WITH_MIN_ROAS",
    ]
    bidAmount: float
    roasAverageFloor: float
    portfolioBidStrategyId: str
    targetImpressionShare: AdAccountAdRequestTargetImpressionShare
    manualCpc: AdAccountAdRequestManualCpc
    networkSettings: AdAccountAdRequestNetworkSettings
    valueRuleSetId: str
    valueRulesApplied: bool
    platformSpecificData: dict[str, JsonValue]
    dsaBeneficiary: str
    dsaPayor: str
    brandIdentity: AdAccountAdRequestBrandIdentity
    identityType: Literal["TT_USER", "CUSTOMIZED_USER", "BC_AUTH_TT"]
    identityId: str
    smartPlus: bool
    promotedObject: AdAccountAdRequestPromotedObject
    isSkadnetworkAttribution: bool
    campaignAttribution: Literal["AEM", "SKADNETWORK"]
    leadGenFormId: str
    creatives: list[AdAccountAdRequestCreativesItem]


class LeadFormRequestOption1QuestionsItemOptionsItem(TypedDict, total=False):
    key: str
    value: Required[str]


class LeadFormRequestOption1QuestionsItem(TypedDict, total=False):
    key: str
    label: str
    type: Required[str]
    options: list[LeadFormRequestOption1QuestionsItemOptionsItem]
    inline_context: str


class LeadFormRequestOption1ContextCard(TypedDict, total=False):
    title: str
    content: list[str]
    style: Literal["LIST_STYLE", "PARAGRAPH_STYLE"]
    buttonText: str
    coverPhoto: str


class LeadFormRequestOption1CustomDisclaimerCheckboxesItem(TypedDict, total=False):
    key: Required[str]
    text: Required[str]
    isRequired: bool
    isCheckedByDefault: bool


class LeadFormRequestOption1CustomDisclaimer(TypedDict, total=False):
    title: Required[str]
    body: Required[str]
    checkboxes: Required[list[LeadFormRequestOption1CustomDisclaimerCheckboxesItem]]


class LeadFormRequestOption1(TypedDict, total=False):
    platform: Required[Literal["meta"]]
    name: Required[str]
    privacyPolicyUrl: Required[str]
    pageId: str
    questions: Required[list[LeadFormRequestOption1QuestionsItem]]
    privacyPolicyLinkText: str
    followUpActionUrl: str
    locale: str
    thankYouTitle: str
    thankYouBody: str
    thankYouButtonText: str
    thankYouButtonType: str
    thankYouWebsiteUrl: str
    thankYouEnableMessenger: bool
    businessPhoneNumber: str
    countryCode: str
    isOptimizedForQuality: bool
    isPhoneSmsVerifyEnabled: bool
    shouldEnforceWorkEmail: bool
    blockDisplayForNonTargetedViewer: bool
    questionPageCustomHeadline: str
    contextCard: LeadFormRequestOption1ContextCard
    customDisclaimer: LeadFormRequestOption1CustomDisclaimer


class LeadFormRequestOption2QuestionsItemOption1(TypedDict, total=False):
    kind: Required[Literal["text"]]
    name: Required[str]
    question: Required[str]
    required: bool
    responseEditable: bool
    maxResponseLength: int


class LeadFormRequestOption2QuestionsItemOption2ChoicesItem(TypedDict, total=False):
    id: Required[int]
    text: Required[str]


class LeadFormRequestOption2QuestionsItemOption2(TypedDict, total=False):
    kind: Required[Literal["multipleChoice"]]
    name: Required[str]
    question: Required[str]
    required: bool
    responseEditable: bool
    choices: Required[list[LeadFormRequestOption2QuestionsItemOption2ChoicesItem]]


class LeadFormRequestOption2ConsentsItem(TypedDict, total=False):
    description: Required[str]
    required: bool


class LeadFormRequestOption2Locale(TypedDict, total=False):
    country: Required[str]
    language: Required[str]


class LeadFormRequestOption2(TypedDict, total=False):
    platform: Required[Literal["linkedin"]]
    name: Required[str]
    privacyPolicyUrl: Required[str]
    adAccountId: Required[str]
    headline: Required[str]
    description: Required[str]
    questions: Required[
        list[
            LeadFormRequestOption2QuestionsItemOption1
            | LeadFormRequestOption2QuestionsItemOption2
        ]
    ]
    consents: list[LeadFormRequestOption2ConsentsItem]
    locale: LeadFormRequestOption2Locale
    state: Literal["DRAFT", "PUBLISHED"]


class CreativeRequestCarouselCardsItem(TypedDict, total=False):
    imageUrl: Required[str]
    linkUrl: Required[str]
    headline: str
    description: str
    callToAction: str


class CreativeRequest(TypedDict, total=False):
    headline: Required[str]
    body: Required[str]
    description: str
    callToAction: str
    linkUrl: Required[str]
    callToActionLink: str
    imageUrl: str
    imageHash: str
    carouselCards: list[CreativeRequestCarouselCardsItem]
    optimizeCardOrder: bool
    urlTags: str
    creativeFeatures: dict[str, Literal["OPT_IN", "OPT_OUT"]]
    promotion: JsonValue
    multiAdvertiser: Literal["OPT_IN", "OPT_OUT"]
    aiDisclosure: Literal["OPT_IN", "OPT_OUT"]
    instagramAccountId: str


class AdAccountBoostRequestBudget(TypedDict, total=False):
    amount: Required[float]
    type: Required[Literal["daily", "lifetime"]]


class AdAccountBoostRequestSchedule(TypedDict, total=False):
    startDate: str
    endDate: str


class AdAccountBoostRequestTargetingLocations(TypedDict, total=False):
    countries: list[str]
    regions: list[AdAccountAdRequestZipsItem]


class AdAccountBoostRequestTargetingExcludedLocations(TypedDict, total=False):
    countries: list[str]


class AdAccountBoostRequestTargeting(TypedDict, total=False):
    ageMin: int
    ageMax: int
    advantage_audience: Literal[0] | Literal[1] | bool
    countries: list[str]
    languages: list[str]
    regions: list[AdAccountAdRequestZipsItem]
    locations: AdAccountBoostRequestTargetingLocations
    excludedLocations: AdAccountBoostRequestTargetingExcludedLocations
    skills: list[str]
    placements: AdAccountAdRequestTargetingPlacements


class AdAccountBoostRequestTracking(TypedDict, total=False):
    pixelId: str
    urlTags: list[AdAccountAdRequestTrackingUrlTagsItem]


class AdAccountBoostRequestSparkPostsItem(TypedDict, total=False):
    platformPostId: Required[str]
    sparkAuthCode: Required[str]


class AdAccountBoostRequestPromoCodesItem(TypedDict, total=False):
    discountType: Required[Literal["PERCENTAGE", "CASH"]]
    discountValue: Required[float]
    discountCurrency: str
    promoCode: str
    minimumPurchaseType: Literal["QUANTITY", "SUBTOTAL"]
    minimumPurchaseValue: float
    minimumPurchaseCurrency: str


class AdAccountBoostRequest(TypedDict, total=False):
    postId: str
    platformPostId: str
    name: Required[str]
    campaignName: str
    adSetName: str
    goal: Required[str]
    budgetAmount: float
    budgetType: Literal["daily", "lifetime"]
    budget: AdAccountBoostRequestBudget
    lifetimeBudgetCap: float
    adSetId: str
    existingCampaignId: str
    identityId: str
    identityType: Literal["TT_USER", "CUSTOMIZED_USER", "BC_AUTH_TT"]
    currency: str
    bidStrategy: Literal[
        "LOWEST_COST_WITHOUT_CAP",
        "LOWEST_COST_WITH_BID_CAP",
        "COST_CAP",
        "LOWEST_COST_WITH_MIN_ROAS",
    ]
    bidAmount: float
    roasAverageFloor: float
    platformSpecificData: dict[str, JsonValue]
    startDate: str
    endDate: str
    schedule: AdAccountBoostRequestSchedule
    targeting: AdAccountBoostRequestTargeting
    rawTargeting: dict[str, JsonValue]
    metaSavedAudienceId: str
    tracking: AdAccountBoostRequestTracking
    specialAdCategories: list[str]
    specialAdCategoryCountry: list[str]
    regionalRegulatedCategories: list[str]
    regionalRegulationIdentities: dict[str, str | float]
    linkUrl: str
    callToAction: str
    creativeFeatures: dict[str, Literal["OPT_IN", "OPT_OUT"]]
    instagramAccountId: str
    destinationType: Literal[
        "INSTAGRAM_PROFILE",
        "WEBSITE",
        "ON_AD",
        "MESSENGER",
        "WHATSAPP",
        "INSTAGRAM_DIRECT",
    ]
    leadGenFormId: str
    whatsappPhoneNumber: str
    workflowId: str
    sparkAuthCode: str
    smartPlus: bool
    sparkPosts: list[AdAccountBoostRequestSparkPostsItem]
    promoCodes: list[AdAccountBoostRequestPromoCodesItem]
    promotedObject: AdAccountAdRequestPromotedObject
    dsaBeneficiary: str
    dsaPayor: str
    optimizationGoal: str
    metaObjective: Literal["OUTCOME_ENGAGEMENT"]
    smartTargeting: AdAccountAdRequestSmartTargeting
    budgetLevel: Literal["adset", "campaign"]
    attributionSpec: list[AdAccountAdRequestAttributionSpecItem]
    bodies: list[str]
    rehostOnInstagramVideoRejection: bool
    retryOnServerError: bool
    thoughtLeaderPostUrn: str
    partnershipPostUrl: str
    status: Literal["ACTIVE", "PAUSED"]
    campaignStatus: Literal["ACTIVE", "PAUSED"]
    adSetStatus: Literal["ACTIVE", "PAUSED"]
    adStatus: Literal["ACTIVE", "PAUSED"]


class AdAccountMessagingAdRequestWelcomeMessageQuickRepliesItem(TypedDict, total=False):
    title: Required[str]
    payload: Required[str]


class AdAccountMessagingAdRequestWelcomeMessage(TypedDict, total=False):
    text: Required[str]
    prefillText: str
    quickReplies: list[AdAccountMessagingAdRequestWelcomeMessageQuickRepliesItem]


class AdAccountMessagingAdRequestCreativesItem(TypedDict, total=False):
    creativeFeatures: dict[str, Literal["OPT_IN", "OPT_OUT"]]
    headline: str
    body: str
    description: str
    imageUrl: str
    video: AdAccountAdRequestCarouselCardsItemVideo
    welcomeMessage: AdAccountMessagingAdRequestWelcomeMessage
    platformPostId: str
    existingPostId: str
    objectStoryId: str
    carouselCards: list[AdAccountAdRequestCarouselCardsItem]
    optimizeCardOrder: bool


class AdAccountMessagingAdRequest(TypedDict, total=False):
    destinations: Required[list[Literal["messenger", "whatsapp", "instagram", "call"]]]
    optimizationGoal: Literal["CONVERSATIONS", "LEAD_GENERATION"]
    phoneNumber: str
    linkUrl: str
    tracking: AdAccountAdRequestTracking
    name: Required[str]
    campaignName: str
    adSetName: str
    creativeFeatures: dict[str, Literal["OPT_IN", "OPT_OUT"]]
    headline: str
    body: str
    description: str
    imageUrl: str
    video: AdAccountAdRequestCarouselCardsItemVideo
    welcomeMessage: AdAccountMessagingAdRequestWelcomeMessage
    platformPostId: str
    existingPostId: str
    objectStoryId: str
    carouselCards: list[AdAccountAdRequestCarouselCardsItem]
    optimizeCardOrder: bool
    aiDisclosure: Literal["OPT_IN", "OPT_OUT"]
    whatsappPhoneNumber: str
    pageId: str
    creatives: list[AdAccountMessagingAdRequestCreativesItem]
    placementAssets: AdAccountAdRequestPlacementAssets
    retryOnServerError: bool
    workflowId: str
    adSetId: str
    budgetAmount: float
    budgetType: Literal["daily", "lifetime"]
    currency: str
    budgetLevel: Literal["adset", "campaign"]
    startDate: str
    endDate: str
    existingCampaignId: str
    countries: list[str]
    countryGroups: list[
        Literal[
            "africa",
            "asia",
            "europe",
            "north_america",
            "south_america",
            "oceania",
            "central_america",
            "caribbean",
            "eea",
            "euro_area",
            "nafta",
            "mercosur",
            "afta",
            "apec",
            "gcc",
            "cisfta",
            "emerging_markets",
            "itunes_app_store",
            "android_free_store",
            "android_paid_store",
        ]
    ]
    cities: list[AdAccountAdRequestCitiesItem]
    regions: list[AdAccountAdRequestRegionsItem]
    zips: list[AdAccountAdRequestZipsItem]
    metros: list[AdAccountAdRequestZipsItem]
    customLocations: list[AdAccountAdRequestCustomLocationsItem]
    places: list[AdAccountAdRequestRegionsItem]
    neighborhoods: list[AdAccountAdRequestRegionsItem]
    excludedLocations: AdAccountAdRequestExcludedLocations
    behaviors: list[AdAccountAdRequestBehaviorsItem]
    workPositions: list[AdAccountAdRequestBehaviorsItem]
    workEmployers: list[AdAccountAdRequestBehaviorsItem]
    workIndustries: list[AdAccountAdRequestBehaviorsItem]
    incomeTier: Literal["top_5", "top_10", "top_10_25", "top_25_50"]
    languages: list[str]
    userOs: list[str]
    userDevice: list[str]
    savedTargetingId: str
    targeting: AdAccountAdRequestTargeting
    rawTargeting: dict[str, JsonValue]
    audienceInclude: list[str]
    audienceExclude: list[str]
    gender: Literal["all", "male", "female"]
    metaSavedAudienceId: str
    ageMin: int
    ageMax: int
    interests: list[AdAccountAdRequestBehaviorsItem]
    audienceId: str
    placements: AdAccountAdRequestTargetingPlacements
    advantageAudience: Literal[0] | Literal[1] | bool
    objective: Literal["OUTCOME_ENGAGEMENT", "OUTCOME_SALES", "OUTCOME_LEADS"]
    specialAdCategories: list[
        Literal[
            "HOUSING",
            "EMPLOYMENT",
            "CREDIT",
            "ISSUES_ELECTIONS_POLITICS",
            "FINANCIAL_PRODUCTS_SERVICES",
            "ONLINE_GAMBLING_AND_GAMING",
        ]
    ]
    specialAdCategoryCountry: list[str]
    status: Literal["ACTIVE", "PAUSED"]
    campaignStatus: Literal["ACTIVE", "PAUSED"]
    adSetStatus: Literal["ACTIVE", "PAUSED"]
    adStatus: Literal["ACTIVE", "PAUSED"]
    bidStrategy: Literal[
        "LOWEST_COST_WITHOUT_CAP",
        "LOWEST_COST_WITH_BID_CAP",
        "COST_CAP",
        "LOWEST_COST_WITH_MIN_ROAS",
    ]
    bidAmount: float
    roasAverageFloor: float
    dsaBeneficiary: str
    dsaPayor: str
    regionalRegulatedCategories: list[str]
    regionalRegulationIdentities: dict[str, str | float]


class AdAccountCampaignRequest(TypedDict, total=False):
    name: Required[str]
    goal: Required[
        Literal[
            "engagement",
            "traffic",
            "awareness",
            "video_views",
            "lead_generation",
            "lead_conversion",
            "job_applicants",
            "conversions",
            "app_promotion",
            "catalog_sales",
            "page_likes",
            "page_visits",
        ]
    ]
    promotedObject: AdAccountAdRequestPromotedObject
    isSkadnetworkAttribution: bool
    buyingType: Literal["AUCTION", "RESERVED"]
    specialAdCategories: list[
        Literal[
            "HOUSING",
            "EMPLOYMENT",
            "CREDIT",
            "ISSUES_ELECTIONS_POLITICS",
            "FINANCIAL_PRODUCTS_SERVICES",
            "ONLINE_GAMBLING_AND_GAMING",
        ]
    ]
    budgetAmount: float
    budgetType: Literal["daily", "lifetime"]
    startDate: str
    endDate: str
    locationTargetingType: Literal["presence", "presence_or_interest"]
    countries: list[str]
    regions: list[AdAccountAdRequestRegionsItem]
    metros: list[AdAccountAdRequestZipsItem]
    platformSpecificData: dict[str, JsonValue]
    bidStrategy: Literal[
        "LOWEST_COST_WITHOUT_CAP",
        "LOWEST_COST_WITH_BID_CAP",
        "COST_CAP",
        "LOWEST_COST_WITH_MIN_ROAS",
    ]
    bidAmount: float
    roasAverageFloor: float
    portfolioBidStrategyId: str
    targetImpressionShare: AdAccountAdRequestTargetImpressionShare
    manualCpc: AdAccountAdRequestManualCpc
    networkSettings: AdAccountAdRequestNetworkSettings
    status: Literal["ACTIVE", "PAUSED"]


class AdAudienceRequestOption1(TypedDict, total=False):
    name: Required[str]
    description: str
    type: Required[Literal["customer_list"]]
    dataSource: Literal["first_party", "partner_provided", "both"]
    retentionDays: JsonValue


class AdAudienceRequestOption2CompaniesItem(TypedDict, total=False):
    name: str
    domain: str
    website: str
    linkedinPageUrl: str


class AdAudienceRequestOption2(TypedDict, total=False):
    name: Required[str]
    description: str
    type: Required[Literal["company_list"]]
    companies: Required[list[AdAudienceRequestOption2CompaniesItem]]


class AdAudienceRequestOption3(TypedDict, total=False):
    name: Required[str]
    description: str
    type: Required[Literal["engagement"]]
    sourceType: Required[
        Literal[
            "VIDEO_ADS",
            "LEAD_GEN_FORMS",
            "ORGANIZATION_PAGES",
            "EVENT_PAGES",
            "SINGLE_IMAGE_ADS",
        ]
    ]
    trigger: Required[str]
    lookbackDays: Required[
        Literal[30] | Literal[60] | Literal[90] | Literal[180] | Literal[365]
    ]
    engagementSources: Required[list[str]]


class AdAudienceRequestOption4(TypedDict, total=False):
    name: Required[str]
    description: str
    type: Required[Literal["meta_engagement"]]
    engagementSource: Required[Literal["page", "instagram", "video"]]
    sourceId: Required[str]
    event: str
    retentionDays: Required[int]
    rule: JsonValue


class AdAudienceRequestOption5(TypedDict, total=False):
    name: Required[str]
    description: str
    type: Required[Literal["website"]]
    pixelId: str
    retentionDays: Required[int]
    event: str
    urlContains: str
    rule: dict[str, JsonValue]


class AdAudienceRequestOption6MatchRulesItem(TypedDict, total=False):
    matchType: Required[Literal["EXACT", "STARTS_WITH", "CONTAINS", "ENDS_WITH"]]
    matchValue: Required[str]


class AdAudienceRequestOption6(TypedDict, total=False):
    name: Required[str]
    description: str
    type: Required[Literal["website_retargeting"]]
    matchRules: Required[list[AdAudienceRequestOption6MatchRulesItem]]


class AdAudienceRequestOption7(TypedDict, total=False):
    name: Required[str]
    description: str
    type: Required[Literal["lookalike"]]
    sourceAudienceId: Required[str]
    country: Required[str]
    ratio: float
    size: Literal["narrow", "balanced", "broad"]


class AdAudienceRequestOption8(TypedDict, total=False):
    name: Required[str]
    description: str
    type: Required[Literal["tiktok_engagement"]]
    source: Required[Literal["ads", "organic_video", "live_video", "business_account"]]
    sourceIds: list[str]
    event: Required[str]
    retentionDays: Required[
        Literal[7]
        | Literal[14]
        | Literal[30]
        | Literal[60]
        | Literal[90]
        | Literal[180]
    ]
    identityId: str
    identityType: Literal["TT_USER", "BC_AUTH_TT"]
    identityAuthorizedBcId: str


class AdAudienceRequestOption9(TypedDict, total=False):
    name: Required[str]
    description: str
    type: Required[Literal["pinterest_engagement"]]
    engagerType: Literal[1] | Literal[2]
    engagementType: Literal["click", "save", "closeup", "comment", "like"]
    engagementDomains: list[str]
    campaignIds: list[str]
    adIds: list[str]
    pinIds: list[str]


class AdChangeStagedWebhookDataObjectOption2(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["ad_change"]]


class AdChangeStagedWebhookData(TypedDict, total=False):
    object: Required[AdChangeSummary | AdChangeStagedWebhookDataObjectOption2]
    legId: str


class AdChangeStagedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["ad_change.staged"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[AdChangeStagedWebhookData]
    dataTruncated: Literal[True]


class AdChangeSummaryTargetOption1(TypedDict, total=False):
    type: Required[
        Literal[
            "campaign",
            "ad_set",
            "ad",
            "ad_video",
            "audience",
            "destination",
            "conversion_action",
            "conversion_goals",
            "custom_goal",
            "keyword",
            "creative",
            "high_demand_period",
            "lead_form",
        ]
    ]
    id: Required[str | None]
    name: Required[str | None]


class AdChangeSummaryJobOption1(TypedDict, total=False):
    id: Required[str]


class AdChangeSummaryErrorOption1(TypedDict, total=False):
    code: Required[str]
    message: Required[str]


class AdChangeSummary(TypedDict, total=False):
    id: Required[str]
    object: Required[Literal["ad_change"]]
    operation: Required[str]
    status: Required[Literal["staged", "confirming", "confirmed", "failed", "expired"]]
    adAccountId: Required[str | None]
    accountId: Required[str | None]
    profileId: Required[str | None]
    platform: Required[str]
    target: Required[AdChangeSummaryTargetOption1 | None]
    creates: Required[bool]
    job: Required[AdChangeSummaryJobOption1 | None]
    result: Required[JsonValue]
    error: Required[AdChangeSummaryErrorOption1 | None]
    createdBy: Required[str]
    confirmedBy: Required[str | None]
    createdAt: Required[str]
    expiresAt: Required[str]
    claimedAt: Required[str | None]
    finishedAt: Required[str | None]


class AdChangeConfirmedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["ad_change.confirmed"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[AdChangeStagedWebhookData]
    dataTruncated: Literal[True]


class AdChangeFailedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["ad_change.failed"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[AdChangeStagedWebhookData]
    dataTruncated: Literal[True]


class ManagedBusiness(TypedDict, total=False):
    id: Required[str]
    status: Required[
        Literal["awaiting_email_verification", "pending", "approved", "rejected"]
    ]
    review: Required[Literal["automatic", "person"] | None]
    profileId: Required[str | None]
    entityType: Required[Literal["business", "individual"]]
    verifiesWithGoogle: Required[bool]
    legalName: Required[str]
    website: Required[str]
    industry: Required[str]
    vatId: Required[str]
    country: Required[str]
    currency: Required[str]
    contactName: Required[str]
    contactEmail: Required[str]
    contactEmailVerified: Required[bool]
    contactEmailVerificationSentAt: Required[str | None]
    contactEmailVerificationExpiresAt: Required[str | None]
    contactPhone: Required[str | None]
    registeredAddress: Required[str | None]
    registrationDocumentUploaded: Required[bool]
    representativeIdUploaded: Required[bool]
    feeBps: Required[int]
    feeAcceptedAt: Required[str]
    decisionReason: Required[str | None]
    decidedAt: Required[str | None]
    createdAt: Required[str]


class ManagedRegistryPrefillWebsiteOption1(TypedDict, total=False):
    verdict: Required[
        Literal[
            "ok", "platform_admin", "password_protected", "coming_soon", "unreachable"
        ]
    ]
    platform: Required[str | None]
    suggestedWebsite: Required[str | None]
    industry: Required[Literal["ecommerce"] | None]


class ManagedRegistryPrefill(TypedDict, total=False):
    legalName: Required[str | None]
    registeredAddress: Required[str | None]
    source: Required[Literal["vies", "companies_house"] | None]
    website: ManagedRegistryPrefillWebsiteOption1 | None


class ManagedDocumentUpload(TypedDict, total=False):
    uploadUrl: Required[str]
    documentKey: Required[str]
    contentType: Required[Literal["application/pdf", "image/jpeg", "image/png"]]
    maxBytes: Required[int]
    expiresIn: Required[int]


class ManagedOwnerRequest(TypedDict, total=False):
    asked: Required[int]


class OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option1(
    TypedDict, total=False
):
    type: Required[Literal["reconnect_facebook"]]
    accountId: Required[str]
    connect: Required[str]


class OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option2(
    TypedDict, total=False
):
    type: Required[Literal["approve_in_business_settings"]]
    url: Required[str]


class OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option3(
    TypedDict, total=False
):
    type: Required[Literal["add_page_to_business_portfolio"]]
    url: Required[str]


class OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option4(
    TypedDict, total=False
):
    type: Required[Literal["create_business_portfolio"]]
    request: Required[str]
    consent: Required[str]
    fallbackUrl: Required[str]


class OpenedManagedAdAccountOption1AccountPageConnection(TypedDict, total=False):
    status: Required[Literal["none", "pending", "approved", "failed"]]
    pageId: Required[str | None]
    instagramAccountId: Required[str | None]
    waitingFor: Required[
        Literal["facebook_permission", "business_settings_approval", "page_portfolio"]
        | None
    ]
    nextAction: Required[
        OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option1
        | OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option2
        | OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option3
        | OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option4
        | None
    ]
    failureReason: Required[str | None]
    approvedAt: Required[str | None]
    checkedAt: Required[str | None]
    pickedAutomatically: Required[bool]


class OpenedManagedAdAccountOption1Account(TypedDict, total=False):
    id: Required[str]
    enrollmentId: Required[str | None]
    accountId: Required[str | None]
    platform: Required[Literal["metaads", "googleads"]]
    adAccountId: Required[str | None]
    name: Required[str]
    status: Required[
        Literal[
            "requested",
            "provisioning",
            "active",
            "paused_budget",
            "paused_policy",
            "paused_customer",
            "suspended",
            "settling",
            "closed",
            "failed",
        ]
    ]
    currency: Required[str]
    timeZone: Required[str]
    feeBps: Required[int]
    createdAt: Required[str]
    pageConnection: Required[OpenedManagedAdAccountOption1AccountPageConnection]


class OpenedManagedAdAccountOption1ConversionsOption1DestinationsItem(
    TypedDict, total=False
):
    destinationId: Required[str]
    eventNames: Required[list[str] | None]


class OpenedManagedAdAccountOption1ConversionsOption1MissedEventsItem(
    TypedDict, total=False
):
    eventName: Required[str]
    reason: Required[str]


class OpenedManagedAdAccountOption1ConversionsOption1(TypedDict, total=False):
    state: Required[Literal["connected"]]
    automatic: Required[bool]
    destinations: Required[
        list[OpenedManagedAdAccountOption1ConversionsOption1DestinationsItem]
    ]
    missedEvents: list[OpenedManagedAdAccountOption1ConversionsOption1MissedEventsItem]


class OpenedManagedAdAccountOption1ConversionsOption2(TypedDict, total=False):
    state: Required[Literal["needs_tag"]]


class OpenedManagedAdAccountOption1ConversionsOption3(TypedDict, total=False):
    state: Required[Literal["not_connected"]]
    reason: Required[str]


class OpenedManagedAdAccountOption1(TypedDict, total=False):
    state: Required[Literal["open"]]
    account: Required[OpenedManagedAdAccountOption1Account]
    managedByZernio: Required[bool]
    conversions: (
        OpenedManagedAdAccountOption1ConversionsOption1
        | OpenedManagedAdAccountOption1ConversionsOption2
        | OpenedManagedAdAccountOption1ConversionsOption3
    )


class OpenedManagedAdAccountOption2Enrollment(TypedDict, total=False):
    id: Required[str | None]
    status: Required[str | None]
    apply: Required[str]


class OpenedManagedAdAccountOption2(TypedDict, total=False):
    state: Required[Literal["requested"]]
    account: Required[OpenedManagedAdAccountOption1Account]
    waitingFor: Required[Literal["enrollment", "capacity", "provisioning"]]
    takingLonger: Required[bool]
    message: Required[str]
    enrollment: Required[OpenedManagedAdAccountOption2Enrollment]
    managedByZernio: Required[bool]


class ManagedAdAccountResource(TypedDict, total=False):
    id: Required[str]
    enrollmentId: Required[str | None]
    accountId: Required[str | None]
    profileId: Required[str | None]
    platform: Required[Literal["metaads", "googleads"]]
    name: Required[str]
    platformAdAccountId: Required[str | None]
    status: Required[str]
    createdAt: Required[str]
    state: Required[
        Literal[
            "requested", "open", "failed", "paused", "suspended", "settling", "closed"
        ]
    ]
    waitingFor: Required[Literal["enrollment", "capacity", "provisioning"] | None]
    reason: Required[str | None]
    message: Required[str | None]
    takingLonger: Required[bool]
    platformStatus: Required[str | None]
    settlesAt: Required[str | None]
    closesUnusedAt: Required[str | None]
    canKeep: Required[bool]
    canPause: Required[bool]
    canResume: Required[bool]


class ManagedAdBudgetNegativeBreakdown(TypedDict, total=False):
    adSpendCents: Required[int]
    otherUsageCents: Required[int]


class ManagedAdBudgetEnrollmentOption1(TypedDict, total=False):
    status: Required[
        Literal["awaiting_email_verification", "pending", "approved", "rejected"]
    ]
    reason: Required[str | None]
    legalName: Required[str]
    feeAcceptedAt: Required[str]
    review: Required[Literal["automatic", "person"] | None]
    refundedCents: int | None


class ManagedAdBudgetAccountsItemPauseOption1(TypedDict, total=False):
    reason: Required[
        Literal[
            "budget",
            "monthly_limit",
            "charge_failed",
            "policy",
            "paused_by_you",
            "paused_by_api",
            "suspended",
            "verification_deadline",
            "verification_failed",
        ]
    ]
    message: Required[str]


class ManagedAdBudgetAccountsItemConversionsOption1Option1(TypedDict, total=False):
    state: Required[Literal["connected"]]
    automatic: Required[bool]
    destinations: Required[
        list[OpenedManagedAdAccountOption1ConversionsOption1DestinationsItem]
    ]


class ManagedAdBudgetAccountsItemDailyBudgetLimitOption1(TypedDict, total=False):
    appliedCents: Required[int]
    requestedCents: Required[int]


class ManagedAdBudgetAccountsItem(TypedDict, total=False):
    id: Required[str]
    enrollmentId: Required[str | None]
    accountId: Required[str | None]
    profileId: Required[str | None]
    platform: Required[Literal["metaads", "googleads"]]
    name: Required[str]
    platformAdAccountId: Required[str | None]
    status: Required[str]
    pause: Required[ManagedAdBudgetAccountsItemPauseOption1 | None]
    monthlyCapCents: Required[int | None]
    spendMonthCents: Required[int]
    resumedAt: Required[str | None]
    createdAt: Required[str]
    conversions: Required[
        ManagedAdBudgetAccountsItemConversionsOption1Option1
        | OpenedManagedAdAccountOption1ConversionsOption2
        | OpenedManagedAdAccountOption1ConversionsOption3
        | None
    ]
    dailyBudgetLimit: Required[
        ManagedAdBudgetAccountsItemDailyBudgetLimitOption1 | None
    ]
    transition: Required[Literal["switching_on", "switching_off"] | None]
    state: Required[
        Literal[
            "requested", "open", "failed", "paused", "suspended", "settling", "closed"
        ]
    ]
    waitingFor: Required[Literal["enrollment", "capacity", "provisioning"] | None]
    reason: Required[str | None]
    message: Required[str | None]
    takingLonger: Required[bool]
    platformStatus: Required[str | None]
    settlesAt: Required[str | None]
    closesUnusedAt: Required[str | None]
    canKeep: Required[bool]
    canPause: Required[bool]
    canResume: Required[bool]


class ManagedAdBudget(TypedDict, total=False):
    state: Required[
        Literal[
            "not_enrolled", "in_review", "rejected", "active", "low", "empty", "paused"
        ]
    ]
    currency: Required[str]
    balanceCents: Required[int]
    owedCents: Required[int]
    owedExplanation: Required[str | None]
    totalBalanceCents: int
    creditCents: int
    internalBilling: bool
    adsEverSpent: bool
    negativeBreakdown: ManagedAdBudgetNegativeBreakdown
    feeBps: Required[int]
    spendTodayCents: Required[int]
    feeTodayCents: Required[int]
    spendMonthCents: Required[int]
    feeMonthCents: Required[int]
    runwayDays: Required[int | None]
    paceCentsPerDay: float
    lowBalance: Required[Literal["low", "critical"] | None]
    runsAboveCents: Required[int | None]
    resumesAboveCents: Required[int | None]
    fullSpeedAboveCents: Required[int | None]
    firstAdRunsAboveCents: int | None
    liveDailyBudgetCents: Required[int]
    enrollment: Required[ManagedAdBudgetEnrollmentOption1 | None]
    accounts: Required[list[ManagedAdBudgetAccountsItem]]


class ManagedAdSpendStatementAccountsItemDaysItem(TypedDict, total=False):
    day: Required[str]
    spendCents: Required[int]
    feeCents: Required[int]
    final: Required[bool]
    heldSpendCents: int


class ManagedAdSpendStatementAccountsItem(TypedDict, total=False):
    managedAdAccountId: Required[str]
    enrollmentId: Required[str | None]
    spendCents: Required[int]
    feeCents: Required[int]
    days: Required[list[ManagedAdSpendStatementAccountsItemDaysItem]]


class ManagedAdSpendStatementBusinessesItem(TypedDict, total=False):
    enrollmentId: Required[str | None]
    legalName: Required[str | None]
    spendCents: Required[int]
    feeCents: Required[int]
    managedAdAccountIds: Required[list[str]]


ManagedAdSpendStatement = TypedDict(
    "ManagedAdSpendStatement",
    {
        "currency": 'Required[Literal["usd", "eur"]]',
        "from": "Required[str]",
        "to": "Required[str]",
        "feeBps": "Required[int]",
        "spendCents": "Required[int]",
        "feeCents": "Required[int]",
        "accounts": "Required[list[ManagedAdSpendStatementAccountsItem]]",
        "businesses": "Required[list[ManagedAdSpendStatementBusinessesItem]]",
        "owedCurrency": 'Literal["usd"]',
        "owedCents": "int",
        "owedExplanation": "str | None",
    },
    total=False,
)


class AdChangeTargetOption1(TypedDict, total=False):
    type: Required[
        Literal[
            "campaign",
            "ad_set",
            "ad",
            "ad_video",
            "audience",
            "destination",
            "conversion_action",
            "conversion_goals",
            "custom_goal",
            "keyword",
            "creative",
            "high_demand_period",
            "lead_form",
        ]
    ]
    id: Required[str | None]
    name: Required[str | None]


class AdChangeJobOption1(TypedDict, total=False):
    id: Required[str]


class AdChangeInput(TypedDict, total=False):
    params: Required[dict[str, str]]
    query: Required[dict[str, str | list[str]]]
    body: JsonValue


class AdChangePreviewOption1(TypedDict, total=False):
    before: Required[dict[str, JsonValue]]
    after: Required[dict[str, JsonValue]]


class AdChangeDiffOption1Item(TypedDict, total=False):
    field: Required[str]
    before: Required[JsonValue]
    after: Required[JsonValue]
    beforeAvailable: Required[bool]
    added: list[JsonValue]
    removed: list[JsonValue]


class AdChange(TypedDict, total=False):
    id: Required[str]
    object: Required[Literal["ad_change"]]
    operation: Required[str]
    status: Required[Literal["staged", "confirming", "confirmed", "failed", "expired"]]
    adAccountId: Required[str | None]
    accountId: Required[str | None]
    profileId: Required[str | None]
    platform: Required[str]
    target: Required[AdChangeTargetOption1 | None]
    creates: Required[bool]
    job: Required[AdChangeJobOption1 | None]
    result: Required[JsonValue]
    error: Required[ConnectionErrorOption1 | None]
    createdBy: Required[str]
    confirmedBy: Required[str | None]
    createdAt: Required[str]
    expiresAt: Required[str]
    claimedAt: Required[str | None]
    finishedAt: Required[str | None]
    input: Required[AdChangeInput]
    preview: Required[AdChangePreviewOption1 | None]
    diff: Required[list[AdChangeDiffOption1Item] | None]


class AdCreateJobResultOption1AdsItem(TypedDict, total=False):
    adId: Required[str]
    platformAdId: Required[str | None]


class AdCreateJobResultOption1ManagedReview(TypedDict, total=False):
    status: Required[Literal["pending", "approved", "rejected", "paused"]]
    reason: Required[str | None]


class AdCreateJobResultOption1(TypedDict, total=False):
    ads: Required[list[AdCreateJobResultOption1AdsItem]]
    campaignId: Required[str | None]
    platformCampaignId: Required[str | None]
    adSetId: Required[str | None]
    platformAdSetId: Required[str | None]
    managedReview: AdCreateJobResultOption1ManagedReview


class AdCreateJobErrorsItemDetails(TypedDict, total=False):
    stage: Required[
        Literal["media", "campaign", "adset", "creative", "ad", "activation", "other"]
    ]
    createdObjects: Required[list[ErrorErrorDetailsOption9CreatedObjectsItem]]


class AdCreateJobErrorsItem(TypedDict, total=False):
    code: Required[str]
    message: Required[str]
    details: AdCreateJobErrorsItemDetails


class AdCreateJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["ad_create"]]
    result: Required[AdCreateJobResultOption1 | None]
    errors: Required[list[AdCreateJobErrorsItem]]


class CampaignResultsUploadJobResult(TypedDict, total=False):
    uploadId: Required[str]
    rowsReceived: Required[float]
    rowsMatched: Required[float]
    rowsUnmatched: Required[float]
    unmatched: Required[list[JsonValue]]


class CampaignResultsUploadJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["campaign_results_upload"]]
    result: Required[CampaignResultsUploadJobResult]
    errors: Required[list[ConnectionErrorOption1]]


class AdsResultsSettingsProfit(TypedDict, total=False):
    marginPercent: Required[float | None]
    costPerOrder: Required[float | None]


class AdsResultsSettings(TypedDict, total=False):
    resultEvents: Required[list[str]]
    profit: Required[AdsResultsSettingsProfit]
    tagNewAds: Required[bool]


class CampaignResultMetric(TypedDict, total=False):
    key: Required[str]
    label: Required[str]
    kind: Required[Literal["count", "money", "percent", "ratio"]]
    currency: Required[str | None]
    formula: Required[str | None]
    builtIn: Required[bool]


class AdVideoUploadJobResultOption1(TypedDict, total=False):
    platformVideoId: Required[str]
    thumbnailUrl: Required[str | None]


class AdVideoUploadJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["ad_video_upload"]]
    result: Required[AdVideoUploadJobResultOption1 | None]
    errors: Required[list[AdCreateJobErrorsItem]]


class ManagedAdReviewPendingChangeOption1(TypedDict, total=False):
    status: Required[Literal["pending", "rejected"]]
    reason: Required[str | None]
    submittedAt: Required[str]


class ManagedAdReview(TypedDict, total=False):
    adId: Required[str]
    name: Required[str | None]
    platform: Required[str]
    managedAdAccountId: Required[str]
    status: Required[Literal["pending", "approved", "rejected", "paused"]]
    reason: Required[str | None]
    stage: Required[
        Literal["checking", "staff_review", "passed", "not_passed", "paused"]
    ]
    message: Required[str]
    expectedBy: Required[str | None]
    requestedStatus: Required[Literal["active", "paused"] | None]
    createdAt: Required[str]
    decidedAt: Required[str | None]
    pendingChange: Required[ManagedAdReviewPendingChangeOption1 | None]


class ManagedAdsCapabilitiesUnavailableCountriesItem(TypedDict, total=False):
    code: Required[str]
    name: Required[str]


class ManagedAdsCapabilitiesReservedBuying(TypedDict, total=False):
    available: Required[bool]
    message: Required[str]


class ManagedAdsCapabilities(TypedDict, total=False):
    unavailableSpecialAdCategories: Required[list[str]]
    unavailableSpecialAdCategoriesMessage: Required[str]
    unavailableCountries: Required[list[ManagedAdsCapabilitiesUnavailableCountriesItem]]
    unavailableCountryGroups: Required[list[str]]
    unavailableCountriesMessage: Required[str]
    unavailableCampaignTypes: Required[list[str]]
    unavailableCampaignTypesMessage: Required[str]
    unavailableMerchantCenter: Required[bool]
    reservedBuying: Required[ManagedAdsCapabilitiesReservedBuying]
    checkedChanges: Required[list[str]]


class ManagedAdAccountPageCandidatesItem(TypedDict, total=False):
    pageId: Required[str]
    name: Required[str | None]
    accountId: Required[str]


class ManagedAdAccountPage(TypedDict, total=False):
    pageConnection: Required[OpenedManagedAdAccountOption1AccountPageConnection]
    candidates: Required[list[ManagedAdAccountPageCandidatesItem]]
    suggestedPageId: Required[str | None]


class ManagedMerchantCenterMerchantCenterOption1Verification(TypedDict, total=False):
    metaTag: Required[str | None]
    dnsTxt: Required[str | None]


class ManagedMerchantCenterMerchantCenterOption1(TypedDict, total=False):
    merchantId: Required[str]
    websiteUrl: Required[str]
    status: Required[Literal["verify_website", "linking", "ready"]]
    verification: Required[ManagedMerchantCenterMerchantCenterOption1Verification]
    feedUrl: Required[str]
    lastError: Required[str | None]


class ManagedMerchantCenter(TypedDict, total=False):
    merchantCenter: Required[ManagedMerchantCenterMerchantCenterOption1 | None]


class ManagedAppAuthorization(TypedDict, total=False):
    ready: Required[bool]
    appId: Required[str]
    adAccountId: Required[str]
    settingsUrl: Required[str]
    steps: Required[list[str]]


class ManagedAdAccount(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str | None]
    platform: Required[Literal["metaads", "googleads"]]
    platformAdAccountId: Required[str | None]
    status: Required[
        Literal[
            "requested",
            "provisioning",
            "active",
            "paused_budget",
            "paused_policy",
            "paused_customer",
            "suspended",
            "settling",
            "closed",
            "failed",
        ]
    ]
    monthlyCapCents: Required[int | None]
    state: Required[
        Literal[
            "requested", "open", "failed", "paused", "suspended", "settling", "closed"
        ]
    ]
    waitingFor: Required[Literal["enrollment", "capacity", "provisioning"] | None]
    reason: Required[str | None]
    message: Required[str | None]
    takingLonger: Required[bool]
    platformStatus: Required[str | None]
    settlesAt: Required[str | None]
    closesUnusedAt: Required[str | None]
    canKeep: Required[bool]
    canPause: Required[bool]
    canResume: Required[bool]


class LiveCampaign(TypedDict, total=False):
    platformCampaignId: Required[str]
    campaignName: Required[str | None]
    platformCampaignStatus: Required[str | None]
    configuredStatus: Required[str | None]
    status: Required[str]
    budget: Required[AdAccountBoostRequestBudget | None]
    dailyBudget: Required[float | None]
    lifetimeBudget: Required[float | None]
    budgetRemaining: Required[float | None]
    bidStrategy: Required[str | None]
    budgetMode: str | None
    spendCap: Required[float | None]
    schedule: AdAccountBoostRequestSchedule | None


class LiveAdSet(TypedDict, total=False):
    platformAdSetId: Required[str]
    adSetName: Required[str | None]
    platformCampaignId: Required[str | None]
    platformAdSetStatus: Required[str | None]
    configuredStatus: Required[str | None]
    status: Required[str]
    budget: Required[AdAccountBoostRequestBudget | None]
    dailyBudget: Required[float | None]
    lifetimeBudget: Required[float | None]
    budgetRemaining: Required[float | None]
    bidStrategy: Required[str | None]
    budgetMode: str | None
    bidAmount: Required[float | None]
    optimizationGoal: Required[str | None]
    billingEvent: Required[str | None]
    promotedObject: Required[JsonValue]
    targeting: Required[JsonValue]
    schedule: Required[AdAccountBoostRequestSchedule | None]
    adSchedule: JsonValue


class AdPresetWelcomeMessage(TypedDict, total=False):
    text: Required[str]
    prefillText: Required[str]


class AdPreset(TypedDict, total=False):
    preset: Required[Literal["click_to_whatsapp"]]
    destination: Required[Literal["whatsapp"]]
    optimizationGoal: Required[Literal["CONVERSATIONS"]]
    whatsappPhoneNumber: Required[str]
    linkedBy: Required[Literal["page", "business"]]
    welcomeMessage: Required[AdPresetWelcomeMessage]


class GoogleAdsRecommendationImpactOption1Base(TypedDict, total=False):
    impressions: Required[float]
    clicks: Required[float]
    cost: Required[float]
    conversions: Required[float]
    conversionsValue: Required[float]
    videoViews: Required[float]


class GoogleAdsRecommendationImpactOption1(TypedDict, total=False):
    base: Required[GoogleAdsRecommendationImpactOption1Base]
    potential: Required[GoogleAdsRecommendationImpactOption1Base]


class GoogleAdsRecommendation(TypedDict, total=False):
    resourceName: Required[str]
    id: Required[str]
    type: Required[str]
    dismissed: Required[bool]
    campaignId: Required[str | None]
    campaignIds: Required[list[str]]
    adGroupId: Required[str | None]
    campaignBudgetId: Required[str | None]
    impact: Required[GoogleAdsRecommendationImpactOption1 | None]
    details: Required[dict[str, JsonValue] | None]


class GoogleAdsRecommendationResult(TypedDict, total=False):
    resourceName: Required[str]
    status: Required[Literal["applied", "dismissed", "failed"]]
    error: str


class GoogleAdsBidStrategyTargetImpressionShareOption1(TypedDict, total=False):
    location: Required[str]
    percent: Required[float]
    maxCpc: float


class GoogleAdsBidStrategy(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    type: Required[str]
    status: Required[str]
    campaignCount: Required[float]
    clicks: Required[float]
    cost: Required[float]
    costPerConversion: Required[float]
    impressions: Required[float]
    averageCpc: Required[float]
    conversions: Required[float]
    targetCpa: Required[float | None]
    targetRoas: Required[float | None]
    targetImpressionShare: Required[
        GoogleAdsBidStrategyTargetImpressionShareOption1 | None
    ]


class GoogleAdsSharedBudget(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    amount: Required[float | None]
    type: Required[Literal["daily", "lifetime"] | None]
    deliveryMethod: Required[str | None]
    status: Required[str | None]
    campaignCount: Required[float]


class AdAccountFinanceFundingSourceOption1(TypedDict, total=False):
    displayString: Required[str | None]
    type: Required[float | None]


class AdAccountFinance(TypedDict, total=False):
    currency: Required[str]
    balance: Required[float]
    amountSpent: Required[float]
    spendCap: Required[float | None]
    fundingSource: Required[AdAccountFinanceFundingSourceOption1 | None]
    syncedAt: Required[str]


class AdKeywordQuality(TypedDict, total=False):
    score: Required[float | None]
    expectedCtr: Required[Literal["BELOW_AVERAGE", "AVERAGE", "ABOVE_AVERAGE"] | None]
    adRelevance: Required[Literal["BELOW_AVERAGE", "AVERAGE", "ABOVE_AVERAGE"] | None]
    landingPageExperience: Required[
        Literal["BELOW_AVERAGE", "AVERAGE", "ABOVE_AVERAGE"] | None
    ]


class AdKeywordMetricsOption1(TypedDict, total=False):
    windowDays: Required[float]
    clicks: Required[float]
    impressions: Required[float]
    cost: Required[float]
    conversions: Required[float]
    firstPageCpc: Required[float | None]
    firstPositionCpc: Required[float | None]


class AdKeyword(TypedDict, total=False):
    id: Required[str]
    platformCriterionId: Required[str]
    resourceName: Required[str]
    accountId: Required[str]
    platform: Required[str]
    adAccountId: Required[str | None]
    platformAdAccountId: Required[str]
    platformCampaignId: Required[str]
    campaignName: Required[str | None]
    campaignStatus: Required[str | None]
    platformAdSetId: Required[str]
    adSetName: Required[str | None]
    adSetStatus: Required[str | None]
    keyword: Required[str]
    matchType: Required[str]
    status: Required[str]
    negative: Required[bool]
    cpcBid: Required[float | None]
    quality: Required[AdKeywordQuality]
    syncedAt: Required[str | None]
    metrics: Required[AdKeywordMetricsOption1 | None]


class AdSearchTerm(TypedDict, total=False):
    searchTerm: Required[str | None]
    status: Required[str | None]
    matchType: Required[str | None]
    matchSource: Required[str | None]
    platformCampaignId: Required[str | None]
    campaignName: Required[str | None]
    platformAdSetId: Required[str | None]
    adSetName: Required[str | None]
    impressions: Required[float]
    clicks: Required[float]
    costMicros: Required[float]
    conversions: Required[float]
    conversionsValue: Required[float]


class GoogleAccountExtensionAssetOption1AdScheduleItem(TypedDict, total=False):
    dayOfWeek: Required[str]
    startHour: Required[float]
    startMinute: Required[float]
    endHour: Required[float]
    endMinute: Required[float]


class GoogleAccountExtensionAssetOption1(TypedDict, total=False):
    assetId: Required[str]
    status: Required[str]
    assetResourceName: Required[str]
    customerAssetResourceName: Required[str]
    countryCode: Required[str]
    phoneNumber: Required[str]
    conversionReportingState: Required[str]
    conversionAction: Required[str]
    adSchedule: Required[list[GoogleAccountExtensionAssetOption1AdScheduleItem]]


class GoogleAccountExtensionAssetOption2(TypedDict, total=False):
    assetId: Required[str]
    status: Required[str]
    assetResourceName: Required[str]
    customerAssetResourceName: Required[str]
    text: Required[str]
    linkUrl: Required[str]
    description1: Required[str]
    description2: Required[str]


class GoogleAccountExtensionAssetOption3(TypedDict, total=False):
    assetId: Required[str]
    status: Required[str]
    assetResourceName: Required[str]
    customerAssetResourceName: Required[str]
    header: Required[str]
    values: Required[list[str]]


class GoogleAccountExtensionAssetOption4(TypedDict, total=False):
    assetId: Required[str]
    status: Required[str]
    text: Required[str]


class GoogleAccountExtensionAssetAddedOption1(TypedDict, total=False):
    assetId: Required[str]
    countryCode: Required[str]
    phoneNumber: Required[str]
    conversionReportingState: str
    conversionAction: str
    adSchedule: list[GoogleAccountExtensionAssetOption1AdScheduleItem]


class GoogleAccountExtensionAssetAddedOption2(TypedDict, total=False):
    assetId: Required[str]
    text: Required[str]
    linkUrl: Required[str]
    description1: str
    description2: str


class GoogleAccountExtensionAssetAddedOption3(TypedDict, total=False):
    assetId: Required[str]
    header: Required[str]
    values: Required[list[str]]


class GoogleAccountExtensionAssetAddedOption4(TypedDict, total=False):
    assetId: Required[str]
    text: Required[str]


class AdLabelOption1(TypedDict, total=False):
    id: Required[str]
    resourceName: Required[str]
    name: Required[str]
    status: Required[str]
    backgroundColor: Required[str | None]
    description: Required[str | None]


class AdLabelOption2(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    createdTime: Required[str | None]
    updatedTime: Required[str | None]


class GoogleNegativeKeywordList(TypedDict, total=False):
    id: Required[str]
    resourceName: Required[str]
    name: Required[str]
    memberCount: Required[float]
    referenceCount: Required[float]


class GoogleNegativeKeywordListDetailKeywordsItem(TypedDict, total=False):
    criterionId: Required[str]
    text: Required[str]
    matchType: Required[Literal["exact", "phrase", "broad"]]


class GoogleNegativeKeywordListDetail(TypedDict, total=False):
    id: Required[str]
    resourceName: Required[str]
    name: Required[str]
    memberCount: Required[float]
    referenceCount: Required[float]
    keywords: Required[list[GoogleNegativeKeywordListDetailKeywordsItem]]


class NegativeKeywordsChange(TypedDict, total=False):
    created: Required[float]
    removed: Required[float]


class NegativeKeywordsWriteJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["negative_keywords_write"]]
    result: Required[NegativeKeywordsChange | None]
    errors: Required[list[ConnectionErrorOption1]]


class GoogleUserAccessInvitation(TypedDict, total=False):
    invitationId: Required[str]
    emailAddress: Required[str]
    accessRole: Required[
        Literal["ADMIN", "STANDARD", "READ_ONLY", "EMAIL_ONLY", "UNKNOWN"]
    ]
    status: Required[Literal["PENDING", "DECLINED", "EXPIRED", "UNKNOWN"]]
    createdAt: Required[str | None]


class GoogleUserAccessInvitationSent(TypedDict, total=False):
    emailAddress: Required[str]
    accessRole: Required[Literal["ADMIN", "STANDARD", "READ_ONLY", "EMAIL_ONLY"]]
    validateOnly: Required[bool]
    status: Required[Literal["PENDING", "PENDING_APPROVAL"]]
    invitationId: Required[str | None]
    multiPartyAuthReviewId: Required[str | None]


class GoogleUserInvitationApproval(TypedDict, total=False):
    multiPartyAuthReviewId: Required[str]
    emailAddress: Required[str | None]
    accessRole: Required[
        Literal["ADMIN", "STANDARD", "READ_ONLY", "EMAIL_ONLY", "UNKNOWN"]
    ]
    requestUserEmail: Required[str | None]
    createdAt: Required[str | None]


class GoogleManagerLink(TypedDict, total=False):
    managerCustomerId: Required[str]
    clientCustomerId: Required[str]
    managerLinkId: Required[str | None]
    status: Required[Literal["PENDING", "ACTIVE", "REFUSED", "CANCELED", "INACTIVE"]]
    validateOnly: Required[bool]


class AdBoostJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["ad_boost"]]
    result: Required[AdCreateJobResultOption1 | None]
    errors: Required[list[AdCreateJobErrorsItem]]


class AdMessagingJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["ad_messaging"]]
    result: Required[AdCreateJobResultOption1 | None]
    errors: Required[list[AdCreateJobErrorsItem]]


class CampaignListItemMetrics(TypedDict, total=False):
    spend: Required[float]
    impressions: Required[float]
    reach: Required[float]
    clicks: Required[float]
    engagement: Required[float]
    ctr: Required[float]
    cpc: Required[float]
    cpm: Required[float]
    conversions: Required[float]
    allConversions: Required[float]
    costPerConversion: Required[float]
    actions: Required[dict[str, float]]
    actionValues: Required[dict[str, float]]
    purchaseValue: Required[float]
    roas: Required[float]
    costPerAction: Required[dict[str, float]]
    outboundClicks: Required[float]
    outboundClicksCtr: Required[float]
    inlineLinkClicks: Required[float]
    inlineLinkClickCtr: Required[float]
    uniqueClicks: Required[float]
    uniqueCtr: Required[float]
    funnel: Required[dict[str, float]]
    engagementBreakdown: Required[dict[str, float]]
    videoPlayActions: Required[float]
    video30SecWatchedActions: Required[float]
    videoThruplayWatchedActions: Required[float]
    videoP25WatchedActions: Required[float]
    videoP50WatchedActions: Required[float]
    videoP75WatchedActions: Required[float]
    videoP95WatchedActions: Required[float]
    videoP100WatchedActions: Required[float]
    videoAvgTimeWatchedActions: Required[float]
    video2SecWatchedActions: Required[float]
    video6SecWatchedActions: Required[float]
    video6SecFocusedViews: Required[float]
    costPerThruplay: Required[float]


class CampaignListItemDailyItem(TypedDict, total=False):
    spend: Required[float]
    impressions: Required[float]
    reach: Required[float]
    clicks: Required[float]
    engagement: Required[float]
    ctr: Required[float]
    cpc: Required[float]
    cpm: Required[float]
    conversions: Required[float]
    allConversions: Required[float]
    costPerConversion: Required[float]
    actions: Required[dict[str, float]]
    actionValues: Required[dict[str, float]]
    purchaseValue: Required[float]
    roas: Required[float]
    costPerAction: Required[dict[str, float]]
    outboundClicks: Required[float]
    outboundClicksCtr: float
    inlineLinkClicks: Required[float]
    inlineLinkClickCtr: float
    uniqueClicks: Required[float]
    uniqueCtr: float
    funnel: Required[dict[str, float]]
    engagementBreakdown: Required[dict[str, float]]
    videoPlayActions: Required[float]
    video30SecWatchedActions: Required[float]
    videoThruplayWatchedActions: Required[float]
    videoP25WatchedActions: Required[float]
    videoP50WatchedActions: Required[float]
    videoP75WatchedActions: Required[float]
    videoP95WatchedActions: Required[float]
    videoP100WatchedActions: Required[float]
    videoAvgTimeWatchedActions: float
    video2SecWatchedActions: Required[float]
    video6SecWatchedActions: Required[float]
    video6SecFocusedViews: Required[float]
    costPerThruplay: Required[float]
    date: Required[str]
    qualityRanking: str
    engagementRateRanking: str
    conversionRateRanking: str


class CampaignListItemAdSetsItemAdsItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    platform: Required[str]
    status: Required[str]
    platformAdId: str | None
    thumbnailUrl: Required[str | None]
    creativeType: Required[str | None]
    platformCreativeType: str
    creative: dict[str, JsonValue]
    metrics: Required[CampaignListItemMetrics]
    previousMetrics: CampaignListItemMetrics
    daily: list[CampaignListItemDailyItem]


class CampaignListItemAdSetsItem(TypedDict, total=False):
    id: Required[str | None]
    platformAdSetId: Required[str]
    adSetName: Required[str]
    status: Required[str]
    adCount: Required[float]
    metrics: Required[CampaignListItemMetrics]
    previousMetrics: CampaignListItemMetrics
    daily: list[CampaignListItemDailyItem]
    ads: list[CampaignListItemAdSetsItemAdsItem]


class CampaignListItem(TypedDict, total=False):
    id: Required[str]
    platformCampaignId: Required[str]
    platform: Required[str]
    campaignName: Required[str]
    status: Required[str]
    adCount: Required[float]
    adSetCount: Required[float]
    currency: str | None
    specialAdCategories: list[str]
    metrics: CampaignListItemMetrics
    previousMetrics: CampaignListItemMetrics
    daily: list[CampaignListItemDailyItem]
    adSets: list[CampaignListItemAdSetsItem]


class CreatedAdAccountCampaign(TypedDict, total=False):
    campaignId: Required[str | None]
    platformAdAccountId: Required[str]
    platformCampaignId: Required[str]
    objective: str
    status: Required[str]


class PlatformQueryPageMeta(TypedDict, total=False):
    source: Required[str]
    platform: Required[str]


class PlatformQueryPagePagination(TypedDict, total=False):
    nextCursor: Required[str | None]
    hasMore: Required[bool]


class PlatformQueryPage(TypedDict, total=False):
    data: Required[list[JsonValue]]
    meta: Required[PlatformQueryPageMeta]
    pagination: Required[PlatformQueryPagePagination]


class AdsSyncJobResultOption1(TypedDict, total=False):
    synced: Required[float]
    skipped: Required[float]
    errors: Required[float]
    metaRefreshQueued: Required[float]


class AdsSyncJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["ads_sync"]]
    result: Required[AdsSyncJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class AdCopyJobResultOption1(TypedDict, total=False):
    copiedAdId: Required[str]
    discovery: Required[Literal["triggered", "skipped", "failed"]]


class AdCopyJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["ad_duplicate"]]
    result: Required[AdCopyJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class AdSetCopyJobResultOption1(TypedDict, total=False):
    copiedAdSetId: Required[str]
    copiedAdIds: Required[list[str]]
    adIdMap: Required[dict[str, str]]
    discovery: Required[Literal["triggered", "skipped", "failed"]]


class AdSetCopyJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["ad_set_duplicate"]]
    result: Required[AdSetCopyJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class CampaignStatusChangeJobResultOption1Totals(TypedDict, total=False):
    updated: Required[float]
    skipped: Required[float]
    failed: Required[float]


class CampaignStatusChangeJobResultOption1ResultsItem(TypedDict, total=False):
    platformCampaignId: Required[str]
    platform: Required[str]
    updated: Required[float]
    skipped: Required[float]
    platformCampaignStatus: str | None
    errorCode: str
    retryAfterSeconds: float


class CampaignStatusChangeJobResultOption1(TypedDict, total=False):
    totals: Required[CampaignStatusChangeJobResultOption1Totals]
    results: Required[list[CampaignStatusChangeJobResultOption1ResultsItem]]


class CampaignStatusChangeJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["campaign_bulk_status"]]
    result: Required[CampaignStatusChangeJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class CampaignCopyJobResultOption1(TypedDict, total=False):
    copiedCampaignId: Required[str]
    adSetIdMap: Required[dict[str, str]]
    adIdMap: Required[dict[str, str]]
    discovery: Required[Literal["triggered", "skipped", "failed"]]


class CampaignCopyJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["campaign_duplicate"]]
    result: Required[CampaignCopyJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class AdAudienceListItem(TypedDict, total=False):
    id: Required[str | None]
    platformAudienceId: Required[str | None]
    name: Required[str]
    description: Required[str | None]
    type: Required[str]
    platform: Required[str]
    size: Required[float | None]
    summary: Required[str | None]
    status: Required[str | None]
    deliveryStatus: Required[JsonValue]
    createdAt: Required[str | None]


class AdAudience(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    platform: Required[str]
    type: Required[str]
    name: Required[str]
    description: Required[str | None]
    platformAdAccountId: Required[str | None]
    platformAudienceId: Required[str | None]
    status: Required[str]
    size: Required[float]
    retentionDays: Required[float | None]
    source: Required[str | None]
    lookalikeSpec: Required[dict[str, JsonValue] | None]
    createdAt: Required[str]
    updatedAt: Required[str]


class MetaSavedAudience(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    description: Required[str | None]
    approximateCountLowerBound: Required[float | None]
    approximateCountUpperBound: Required[float | None]
    runStatus: Required[str | None]
    sentenceLines: Required[list[JsonValue]]
    targeting: Required[dict[str, JsonValue] | None]
    createdAt: Required[str | None]
    updatedAt: Required[str | None]


class TargetingPreset(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    accountId: Required[str]
    platform: Required[str]
    name: Required[str]
    description: Required[str | None]
    spec: Required[dict[str, JsonValue] | None]
    createdAt: Required[str]
    updatedAt: Required[str]


class CampaignBudgetOption1(TypedDict, total=False):
    amount: float
    type: Literal["daily", "lifetime"]


class Campaign(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    platform: Required[str]
    platformCampaignId: Required[str]
    platformAdAccountId: Required[str]
    platformAdAccountName: Required[str | None]
    accountId: Required[str | None]
    status: Required[str | None]
    platformStatus: Required[str | None]
    deliveryStatus: Required[str | None]
    deliveryStatusReasons: Required[list[str]]
    objective: Required[str | None]
    buyingType: Required[str | None]
    specialAdCategories: Required[list[str]]
    bidStrategy: Required[str | None]
    bidAmount: Required[float | None]
    roasAverageFloor: Required[float | None]
    budget: Required[CampaignBudgetOption1 | None]
    budgetScheduleEnabled: Required[bool]
    schedule: Required[AdAccountBoostRequestSchedule | None]
    currency: Required[str | None]
    channelType: Required[str | None]
    smartPlus: Required[bool | None]
    origin: Required[Literal["zernio", "external"]]
    platformCreatedAt: Required[str | None]
    createdAt: Required[str]
    updatedAt: Required[str]
    syncedAt: Required[str | None]


class CampaignTargetingDevicesItem(TypedDict, total=False):
    device: Required[str]
    included: Required[bool]
    bidModifier: Required[float | None]


class CampaignTargetingLocationsItem(TypedDict, total=False):
    geoTargetId: Required[str]
    negative: Required[bool]
    name: Required[str | None]
    canonicalName: Required[str | None]
    type: Required[str | None]
    countryCode: Required[str | None]


class CampaignTargetingLanguagesItem(TypedDict, total=False):
    code: Required[str]
    id: Required[str]
    name: Required[str]


class CampaignTargeting(TypedDict, total=False):
    campaignId: Required[str]
    devices: Required[list[CampaignTargetingDevicesItem]]
    locations: Required[list[CampaignTargetingLocationsItem]]
    excludedLocations: Required[list[CampaignTargetingLocationsItem]]
    excludedLocationsEditable: Required[bool]
    languages: Required[list[CampaignTargetingLanguagesItem]]
    locationTargetingType: Required[Literal["presence", "presence_or_interest"] | None]
    audienceInclude: Required[list[str]]
    audienceExclude: Required[list[str]]
    audienceMode: Required[Literal["observation", "targeting"] | None]
    audienceModeEditable: Required[bool]
    cachedAt: Required[str | None]
    stale: Required[bool]


class CampaignAdScheduleScheduleItem(TypedDict, total=False):
    dayOfWeek: Required[str]
    startHour: Required[float]
    startMinute: Required[float]
    endHour: Required[float]
    endMinute: Required[float]
    bidModifier: Required[float | None]
    criterionId: Required[str]
    resourceName: Required[str]


class CampaignAdSchedulePerformanceByDayOfWeekItem(TypedDict, total=False):
    dayOfWeek: Required[str]
    impressions: Required[float]
    clicks: Required[float]
    cost: Required[float]
    conversions: Required[float]


class CampaignAdSchedulePerformanceByHourItem(TypedDict, total=False):
    hour: Required[float]
    impressions: Required[float]
    clicks: Required[float]
    cost: Required[float]
    conversions: Required[float]


class CampaignAdSchedulePerformance(TypedDict, total=False):
    windowDays: Required[float | None]
    byDayOfWeek: Required[list[CampaignAdSchedulePerformanceByDayOfWeekItem]]
    byHour: Required[list[CampaignAdSchedulePerformanceByHourItem]]


class CampaignAdSchedule(TypedDict, total=False):
    campaignId: Required[str]
    schedule: Required[list[CampaignAdScheduleScheduleItem]]
    servesAroundTheClock: Required[bool]
    cachedAt: Required[str | None]
    stale: Required[bool]
    performance: CampaignAdSchedulePerformance


class CampaignAdScheduleWritten(TypedDict, total=False):
    campaignId: Required[str]
    schedule: Required[list[CampaignAdScheduleScheduleItem]]
    servesAroundTheClock: Required[bool]


class CampaignBiddingBidSpecOption1(TypedDict, total=False):
    bidStrategy: str
    bidAmount: float
    roasAverageFloor: float
    portfolioBidStrategyId: str
    targetImpressionShare: dict[str, JsonValue]
    manualCpc: dict[str, JsonValue]


class CampaignBidding(TypedDict, total=False):
    campaignId: Required[str]
    channel: Required[str]
    biddingStrategyType: Required[str]
    bidSpec: Required[CampaignBiddingBidSpecOption1 | None]
    portfolio: Required[ErrorErrorDetailsOption11BusinessesItem | None]
    cachedAt: Required[str | None]
    stale: Required[bool]


class CampaignConversionGoalsGoalsItem(TypedDict, total=False):
    category: Required[str]
    origin: Required[str]
    biddable: Required[bool]
    resourceName: Required[str]


class CampaignConversionGoals(TypedDict, total=False):
    campaignId: Required[str]
    customerId: Required[str]
    goalConfigLevel: Required[str]
    customConversionGoalId: Required[str | None]
    goals: Required[list[CampaignConversionGoalsGoalsItem]]
    cachedAt: Required[str | None]
    stale: Required[bool]


class CampaignConversionGoalsWritten(TypedDict, total=False):
    campaignId: Required[str]
    customerId: Required[str]
    goalConfigLevel: Required[str]
    customConversionGoalId: Required[str | None]
    goals: Required[list[CampaignConversionGoalsGoalsItem]]


class CampaignAssetsSitelinksItem(TypedDict, total=False):
    assetResourceName: Required[str]
    campaignAssetResourceName: Required[str]
    text: Required[str]
    linkUrl: Required[str]
    description1: Required[str]
    description2: Required[str]


class CampaignAssetsCalloutsItem(TypedDict, total=False):
    assetResourceName: Required[str]
    campaignAssetResourceName: Required[str]
    calloutText: Required[str]


class CampaignAssetsStructuredSnippetsItem(TypedDict, total=False):
    assetResourceName: Required[str]
    campaignAssetResourceName: Required[str]
    header: Required[str]
    values: Required[list[str]]


class CampaignAssetsCallAssetsItem(TypedDict, total=False):
    assetResourceName: Required[str]
    campaignAssetResourceName: Required[str]
    countryCode: Required[str]
    phoneNumber: Required[str]
    conversionReportingState: Required[str]
    conversionAction: Required[str]
    adSchedule: Required[list[GoogleAccountExtensionAssetOption1AdScheduleItem]]


class CampaignAssetsImagesItem(TypedDict, total=False):
    assetResourceName: Required[str]
    campaignAssetResourceName: Required[str]
    imageUrl: Required[str]
    width: Required[float]
    height: Required[float]


class CampaignAssetsBusinessNamesItem(TypedDict, total=False):
    assetResourceName: Required[str]
    campaignAssetResourceName: Required[str]
    text: Required[str]
    primaryStatus: Required[str | None]
    primaryStatusReasons: Required[list[str]]
    approvalStatus: Required[str | None]
    reviewStatus: Required[str | None]


class CampaignAssetsBusinessLogosItem(TypedDict, total=False):
    assetResourceName: Required[str]
    campaignAssetResourceName: Required[str]
    imageUrl: Required[str]
    width: Required[float]
    height: Required[float]
    primaryStatus: Required[str | None]
    primaryStatusReasons: Required[list[str]]
    approvalStatus: Required[str | None]
    reviewStatus: Required[str | None]


class CampaignAssetsOtherAssetsItem(TypedDict, total=False):
    assetResourceName: Required[str]
    campaignAssetResourceName: Required[str]
    assetId: Required[str]
    fieldType: Required[str]
    assetType: Required[str | None]
    name: Required[str | None]
    text: Required[str | None]
    imageUrl: Required[str | None]


class CampaignAssets(TypedDict, total=False):
    campaignId: Required[str]
    sitelinks: Required[list[CampaignAssetsSitelinksItem]]
    callouts: Required[list[CampaignAssetsCalloutsItem]]
    structuredSnippets: Required[list[CampaignAssetsStructuredSnippetsItem]]
    callAssets: Required[list[CampaignAssetsCallAssetsItem]]
    images: Required[list[CampaignAssetsImagesItem]]
    businessNames: Required[list[CampaignAssetsBusinessNamesItem]]
    businessLogos: Required[list[CampaignAssetsBusinessLogosItem]]
    otherAssets: Required[list[CampaignAssetsOtherAssetsItem]]
    cachedAt: Required[str | None]
    stale: Required[bool]


class CampaignAssetsAttached(TypedDict, total=False):
    campaignId: Required[str]
    sitelinkAssetResourceNames: Required[list[str]]
    calloutAssetResourceNames: Required[list[str]]
    structuredSnippetAssetResourceNames: Required[list[str]]
    callAssetResourceNames: Required[list[str]]
    imageAssetResourceNames: Required[list[str]]
    businessNameAssetResourceName: str
    businessLogoAssetResourceName: str
    warnings: list[str]


class CampaignNegativeKeywordsChange(TypedDict, total=False):
    created: Required[float]
    removed: Required[float]
    keywords: Required[list[GoogleNegativeKeywordListDetailKeywordsItem]]


class AdSetLearningOption1(TypedDict, total=False):
    status: str
    lastSigEditAt: str
    checkedAt: str


class AdSetAttributionSpecItem(TypedDict, total=False):
    eventType: Required[str]
    windowDays: Required[float]


class AdSet(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    platform: Required[str]
    platformAdSetId: Required[str]
    platformCampaignId: Required[str | None]
    platformAdAccountId: Required[str]
    accountId: Required[str | None]
    status: Required[str | None]
    platformStatus: Required[str | None]
    optimizationGoal: Required[str | None]
    billingEvent: Required[str | None]
    bidStrategy: Required[str | None]
    bidAmount: Required[float | None]
    budget: Required[CampaignBudgetOption1 | None]
    schedule: Required[AdAccountBoostRequestSchedule | None]
    targeting: Required[JsonValue]
    learning: Required[AdSetLearningOption1 | None]
    destinationType: Required[str | None]
    attributionSpec: Required[list[AdSetAttributionSpecItem]]
    currency: Required[str | None]
    origin: Required[Literal["zernio", "external"]]
    platformCreatedAt: Required[str | None]
    createdAt: Required[str]
    updatedAt: Required[str]
    syncedAt: Required[str | None]


class AdSetTargetingCreativesItem(TypedDict, total=False):
    platformAdId: Required[str]
    status: Required[str | None]
    creative: Required[dict[str, JsonValue] | None]


class AdSetTargeting(TypedDict, total=False):
    adSetId: Required[str]
    targeting: Required[dict[str, JsonValue]]
    startDate: Required[str | None]
    endDate: Required[str | None]
    unmappedTargeting: dict[str, JsonValue] | None
    creatives: list[AdSetTargetingCreativesItem]


class AdSetValidationResultsItem(TypedDict, total=False):
    node: Required[Literal["adSet", "ad"]]
    status: Required[Literal["validated"]]


class AdSetValidation(TypedDict, total=False):
    validateOnly: Required[Literal[True]]
    results: Required[list[AdSetValidationResultsItem]]
    message: Required[str]


class AdSetAudiencesAudienceOption1(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    usedElsewhere: Required[int]


class AdSetAudiences(TypedDict, total=False):
    adSetId: Required[str]
    adGroupId: Required[str]
    campaignId: Required[str]
    channelType: Required[str]
    storage: Required[Literal["audience", "user_list_criteria"]]
    audienceInclude: Required[list[str]]
    audienceExclude: Required[list[str]]
    audience: Required[AdSetAudiencesAudienceOption1 | None]
    cachedAt: Required[str | None]
    stale: Required[bool]


class AdIssuesInfoOption1Item(TypedDict, total=False):
    level: str
    error_code: float
    error_type: str
    error_message: str
    error_summary: str


class AdPostOption1(TypedDict, total=False):
    id: Required[str]
    content: Required[str | None]
    mediaItems: Required[list[JsonValue]]


class AdMetrics(TypedDict, total=False):
    spend: Required[float]
    impressions: Required[float]
    reach: Required[float]
    clicks: Required[float]
    engagement: Required[float]
    ctr: Required[float]
    cpc: Required[float]
    cpm: Required[float]
    conversions: Required[float]
    allConversions: Required[float]
    costPerConversion: Required[float]
    actions: Required[dict[str, float]]
    actionValues: Required[dict[str, float]]
    purchaseValue: Required[float]
    roas: Required[float]
    costPerAction: Required[dict[str, float]]
    outboundClicks: Required[float]
    outboundClicksCtr: Required[float]
    inlineLinkClicks: Required[float]
    inlineLinkClickCtr: Required[float]
    uniqueClicks: Required[float]
    uniqueCtr: Required[float]
    funnel: Required[dict[str, float]]
    engagementBreakdown: Required[dict[str, float]]
    videoPlayActions: Required[float]
    video30SecWatchedActions: Required[float]
    videoThruplayWatchedActions: Required[float]
    videoP25WatchedActions: Required[float]
    videoP50WatchedActions: Required[float]
    videoP75WatchedActions: Required[float]
    videoP95WatchedActions: Required[float]
    videoP100WatchedActions: Required[float]
    videoAvgTimeWatchedActions: Required[float]
    video2SecWatchedActions: Required[float]
    video6SecWatchedActions: Required[float]
    video6SecFocusedViews: Required[float]
    costPerThruplay: Required[float]
    lastSyncedAt: Required[str | None]


class Ad(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    platform: Required[str]
    status: Required[str]
    platformStatus: Required[str | None]
    servingStatuses: Required[list[str]]
    configuredStatus: Required[str | None]
    reviewStatus: Required[str | None]
    issuesInfo: Required[list[AdIssuesInfoOption1Item] | None]
    rejectionReason: Required[str | None]
    goal: Required[str | None]
    adType: Required[str | None]
    platformAdId: Required[str | None]
    platformAdSetId: Required[str | None]
    adSetName: Required[str | None]
    platformCampaignId: Required[str | None]
    campaignName: Required[str | None]
    platformAdAccountId: Required[str]
    platformAdAccountName: Required[str | None]
    accountId: Required[str]
    profileId: Required[str | None]
    postId: Required[str | None]
    isExternal: Required[bool]
    currency: Required[str | None]
    creativeType: Required[str | None]
    platformCreativeType: Required[str | None]
    thumbnailUrl: Required[str | None]
    platformCreatedAt: Required[str | None]
    createdAt: Required[str]
    updatedAt: Required[str]
    syncedAt: Required[str | None]
    post: AdPostOption1 | None
    metrics: AdMetrics
    details: dict[str, JsonValue]


class AdReviewCheck(TypedDict, total=False):
    adId: Required[str]
    platform: Required[str]
    platformAdId: Required[str | None]
    review: Required[dict[str, JsonValue]]


class AdAlertEntity(TypedDict, total=False):
    level: Required[Literal["ad_account", "campaign", "ad_set", "ad"]]
    id: Required[str]
    name: Required[str | None]


class AdAlert(TypedDict, total=False):
    id: Required[str]
    kind: Required[
        Literal[
            "ad_rejected",
            "delivery_issue",
            "payment",
            "budget_limited",
            "spend_no_results",
            "connection_lost",
            "sync_failing",
        ]
    ]
    severity: Required[Literal["error", "warning", "info"]]
    title: Required[str]
    message: Required[str]
    platform: Required[str]
    platformAdAccountId: Required[str]
    entity: Required[AdAlertEntity]
    adId: str
    accountId: str
    currency: str | None
    detectedAt: Required[str]
    fix: ErrorErrorDetailsOption10Fix
    dismissed: Required[bool]


class AdChangeSummaryOutput(TypedDict, total=False):
    id: Required[str]
    object: Required[Literal["ad_change"]]
    operation: Required[str]
    status: Required[Literal["staged", "confirming", "confirmed", "failed", "expired"]]
    adAccountId: Required[str | None]
    accountId: Required[str | None]
    profileId: Required[str | None]
    platform: Required[str]
    target: Required[AdChangeTargetOption1 | None]
    creates: Required[bool]
    job: Required[AdChangeJobOption1 | None]
    result: Required[JsonValue]
    error: Required[ConnectionErrorOption1 | None]
    createdBy: Required[str]
    confirmedBy: Required[str | None]
    createdAt: Required[str]
    expiresAt: Required[str]
    claimedAt: Required[str | None]
    finishedAt: Required[str | None]


class MetricEntityIncludesItem(TypedDict, total=False):
    name: Required[str]
    description: Required[str]
    platforms: Required[list[str] | None]
    maxRangeDays: Required[int | None]


class MetricEntityGroupByItem(TypedDict, total=False):
    name: Required[str]
    description: Required[str]
    maxCardinality: Required[int]


class MetricEntityAttributionsItem(TypedDict, total=False):
    name: Required[str]
    description: Required[str]
    maxRangeDays: Required[int]


class MetricEntity(TypedDict, total=False):
    entity: Required[
        Literal[
            "posts",
            "accounts",
            "inbox",
            "insights",
            "ads",
            "campaigns",
            "ad-sets",
            "ad-accounts",
            "tracking",
        ]
    ]
    path: Required[str]
    requiredScope: Required[list[str]]
    maxScopeIds: Required[dict[str, int]]
    maxRangeDays: Required[int]
    defaultRangeDays: Required[int | None]
    granularities: Required[list[Literal["total", "day", "week", "month"]]]
    sorts: Required[list[str]]
    maxSortedRows: Required[int | None]
    includes: Required[list[MetricEntityIncludesItem]]
    groupBy: Required[list[MetricEntityGroupByItem]]
    attributions: Required[list[MetricEntityAttributionsItem]]
    origins: Required[list[str]]
    metrics: Required[list[MetricDefinition]]


class MetricDefinition(TypedDict, total=False):
    name: Required[str]
    description: Required[str]
    unit: Required[
        Literal[
            "count",
            "milliseconds",
            "percent",
            "seconds",
            "minutes",
            "ratio",
            "money",
            "position",
            "score",
        ]
    ]
    additive: Required[bool]
    source: Required[Literal["stored", "live"]]
    platforms: Required[list[str]]
    freshness: Required[str]
    granularities: Required[list[Literal["total", "day", "week", "month"]]]


class PostMetricRowSyncErrorOption1(TypedDict, total=False):
    code: Required[str | None]
    message: Required[str]


class PostMetricRow(TypedDict, total=False):
    date: str
    postId: Required[str | None]
    externalPostId: Required[str | None]
    accountId: Required[str]
    profileId: Required[str | None]
    platform: Required[str]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    publishedAt: Required[str | None]
    lastSyncedAt: Required[str | None]
    syncStatus: Required[Literal["synced", "pending", "unavailable"]]
    syncError: Required[PostMetricRowSyncErrorOption1 | None]
    isOwner: Required[bool | None]
    isAd: Required[bool | None]
    metrics: Required[dict[str, float | None]]
    breakdowns: dict[str, PostMetricBreakdown | None]
    post: PostMetricContent | None
    authenticity: PostMetricAuthenticity | None
    samples: list[PostMetricSample]


class PostMetricContent(TypedDict, total=False):
    content: Required[str | None]
    contentNotRetained: bool
    thumbnailUrl: Required[str | None]
    mediaType: Required[str | None]
    mediaItems: Required[list[PostMetricMediaItem]]
    videoDurationSeconds: Required[float | None]
    mediaProductType: str
    isAiGenerated: bool
    isSharedToFeed: bool
    mediaAudioType: str


class PostMetricMediaItem(TypedDict, total=False):
    type: Required[str]
    url: Required[str | None]
    thumbnail: Required[str | None]
    altText: str
    mediaStatus: Literal["unavailable"]
    unavailableReason: Literal["platform_withheld"]


class PostMetricAuthenticityReasonsItem(TypedDict, total=False):
    code: Required[str]
    weight: Required[float]


class PostMetricAuthenticity(TypedDict, total=False):
    score: Required[int]
    confidence: Required[float]
    reasons: Required[list[PostMetricAuthenticityReasonsItem]]
    version: Required[str]
    computedAt: Required[str]
    sampleCount: Required[int]


class PostMetricSample(TypedDict, total=False):
    syncedAt: Required[str]
    views: Required[float]
    likes: Required[float]
    comments: Required[float]
    shares: Required[float | None]
    saves: Required[float | None]
    watchSeconds: Required[float | None]
    completionRate: Required[float | None]


class PostMetricGroup(TypedDict, total=False):
    postId: Required[str | None]
    externalPostId: Required[str | None]
    platforms: Required[list[str]]
    accountIds: Required[list[str]]
    publications: Required[int]
    metrics: Required[dict[str, float | None]]


class PostMetricSlot(TypedDict, total=False):
    dayOfWeek: Required[int]
    hour: Required[int]
    postCount: Required[int]
    metrics: Required[dict[str, float | None]]


class PostMetricAge(TypedDict, total=False):
    postAge: Required[str]
    postCount: Required[int]
    metrics: Required[dict[str, float | None]]


class PostMetricFormat(TypedDict, total=False):
    format: Required[Literal["image", "video", "carousel", "text"]]
    postCount: Required[int]
    metrics: Required[dict[str, float | None]]


class PostMetricChange(TypedDict, total=False):
    accountId: Required[str]
    profileId: Required[str]
    platform: Required[str]
    platformPostId: Required[str]
    publishedAt: Required[str]
    syncedAt: Required[str]
    deleted: Required[bool]
    metrics: Required[dict[str, float | None]]
    breakdowns: dict[str, PostMetricBreakdown | None]


class AnalyticsOffAccount(TypedDict, total=False):
    accountId: Required[str]
    code: Required[str]
    message: Required[str]


class AccountMetricRow(TypedDict, total=False):
    date: Required[str]
    accountId: Required[str | None]
    platform: Required[str | None]
    profileId: Required[str | None]
    username: Required[str | None]
    metrics: Required[dict[str, float | None]]


class InsightMetricRow(TypedDict, total=False):
    date: Required[str | None]
    breakdown: Required[str | None]
    dimension: Required[str | None]
    dimensionId: Required[str | None]
    dimensions: dict[str, str]
    metrics: Required[dict[str, float | None]]


class InboxMetricRowAccountOption1(TypedDict, total=False):
    username: Required[str | None]
    displayName: Required[str | None]


class InboxMetricRowConversationOption1(TypedDict, total=False):
    platformConversationId: Required[str]
    participantName: Required[str | None]
    participantUsername: Required[str | None]
    participantPicture: Required[str | None]
    lastMessage: Required[str | None]


class InboxMetricRow(TypedDict, total=False):
    date: Required[str]
    accountId: str
    platform: str
    source: str | None
    dayOfWeek: int
    hour: int
    responseTimeBucket: ResponseTimeBucket
    account: InboxMetricRowAccountOption1 | None
    conversationId: str
    firstMessageAt: str | None
    lastMessageAt: str | None
    conversation: InboxMetricRowConversationOption1 | None
    metrics: Required[dict[str, float | None]]


class ResponseTimeBucket(TypedDict, total=False):
    label: Required[str]
    lowerSeconds: Required[int]
    upperSeconds: Required[int | None]


class GoogleAnalyticsMetadata(TypedDict, total=False):
    accountId: Required[str]
    propertyId: Required[str]
    dimensions: Required[list[dict[str, JsonValue]]]
    metrics: Required[list[dict[str, JsonValue]]]


class SearchConsoleSitemapsDataItemContentsItem(TypedDict, total=False):
    type: str
    submitted: str
    indexed: str


class SearchConsoleSitemapsDataItem(TypedDict, total=False):
    path: Required[str]
    lastSubmitted: str
    lastDownloaded: str
    isPending: bool
    isSitemapsIndex: bool
    type: str
    warnings: str
    errors: str
    contents: list[SearchConsoleSitemapsDataItemContentsItem]


class SearchConsoleSitemapsMeta(TypedDict, total=False):
    accountId: Required[str]
    siteUrl: Required[str]


class SearchConsoleSitemaps(TypedDict, total=False):
    data: Required[list[SearchConsoleSitemapsDataItem]]
    meta: Required[SearchConsoleSitemapsMeta]


class SearchConsoleUrlInspectionData(TypedDict, total=False):
    inspectionUrl: Required[str]
    result: Required[dict[str, JsonValue]]


class SearchConsoleUrlInspection(TypedDict, total=False):
    data: Required[SearchConsoleUrlInspectionData]
    meta: Required[SearchConsoleSitemapsMeta]


class MetricReportJobResultOption1(TypedDict, total=False):
    source: Required[Literal["meta-ads"]]
    accountId: Required[str]
    adAccountId: Required[str]
    reportRunId: Required[str]
    dateStart: Required[str | None]
    dateStop: Required[str | None]


class MetricReportJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["metric_report"]]
    result: Required[MetricReportJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class AutomationRunCompletedWebhookDataObjectOption2(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["automation_run"]]


class AutomationRunCompletedWebhookData(TypedDict, total=False):
    object: Required[AutomationRun | AutomationRunCompletedWebhookDataObjectOption2]
    legId: str


class AutomationRunCompletedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["automation.run.completed"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[AutomationRunCompletedWebhookData]
    dataTruncated: Literal[True]


class AutomationRunSubjectOption1(TypedDict, total=False):
    type: Required[str]
    id: Required[str]
    name: Required[str | None]
    handle: Required[str | None]


class AutomationRunSteps(TypedDict, total=False):
    done: Required[float]
    currentNodeId: Required[str | None]


class AutomationRunCommentPlatformErrorOption1(TypedDict, total=False):
    code: float
    subcode: float


class AutomationRunComment(TypedDict, total=False):
    commentId: Required[str]
    commenterId: Required[str]
    commentText: Required[str | None]
    source: Required[str | None]
    outcome: Required[Literal["pending", "sent", "failed", "skipped", "gated"]]
    error: Required[str | None]
    platformError: Required[AutomationRunCommentPlatformErrorOption1 | None]
    privateReplyConsumed: Required[bool | None]
    commentReplyStatus: Required[str | None]
    commentReplyError: Required[str | None]
    publicReplyPostedAt: Required[str | None]
    audienceOutcome: Required[str | None]
    gateButtonStatus: Required[str | None]
    commenterIsFollower: Required[bool | None]
    commenterFollowerCount: Required[float | None]
    gateResolvedAt: Required[str | None]
    likeSkipped: Required[str | None]
    hideSkipped: Required[str | None]
    mediaError: Required[str | None]
    nextDueAt: Required[str | None]
    clickedAt: Required[str | None]
    clickCount: Required[float]


class AutomationRun(TypedDict, total=False):
    id: Required[str]
    automationId: Required[str]
    kind: Required[
        Literal["ad_rule", "event", "scheduled", "sequence", "comment", "workflow"]
    ]
    status: Required[Literal["live", "paused", "completed", "exited", "failed"]]
    subject: Required[AutomationRunSubjectOption1 | None]
    startedAt: Required[str]
    endedAt: Required[str | None]
    exitReason: Required[str | None]
    error: Required[str | None]
    steps: Required[AutomationRunSteps]
    comment: AutomationRunComment


class AutomationRunExitedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["automation.run.exited"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[AutomationRunCompletedWebhookData]
    dataTruncated: Literal[True]


class AutomationRunFailedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["automation.run.failed"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[AutomationRunCompletedWebhookData]
    dataTruncated: Literal[True]


class AutomationRunClickedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["automation.run.clicked"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[AutomationRunCompletedWebhookData]
    dataTruncated: Literal[True]


class AutomationTemplateSummaryPublisher(TypedDict, total=False):
    type: Required[Literal["team", "zernio"]]


class AutomationTemplateSummary(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    description: Required[str]
    publisher: Required[AutomationTemplateSummaryPublisher]
    visibility: Required[str]
    version: Required[float]
    automationCount: Required[float]
    installs: Required[float]


class AutomationTemplate(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    description: Required[str]
    publisher: Required[AutomationTemplateSummaryPublisher]
    version: Required[float]
    inputs: Required[list[JsonValue]]
    automations: Required[list[JsonValue]]


class AutomationActionUndo(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["applied", "skipped", "unknown"]]
    reason: Required[str | None]


class AutomationControlsAdAccountsItem(TypedDict, total=False):
    adAccountId: Required[str | None]
    connectionId: Required[str | None]
    platform: Required[str]
    platformAdAccountId: Required[str]
    paused: Required[bool]
    pausedAt: Required[str | None]
    dailyRaiseLimit: Required[float | None]


class AutomationControls(TypedDict, total=False):
    paused: Required[bool]
    pausedAt: Required[str | None]
    adAccounts: Required[list[AutomationControlsAdAccountsItem]]


class AutomationAlert(TypedDict, total=False):
    id: Required[str]
    automationId: Required[str]
    subjectId: Required[str]
    state: Required[Literal["pending", "open", "resolved"]]
    severity: Required[str]
    consecutiveMatches: Required[float]
    openedAt: Required[str | None]
    lastMatchedAt: Required[str]
    lastEvaluatedAt: Required[str]
    resolvedAt: Required[str | None]
    resolvedReason: Required[str | None]


class AutomationCatalog(TypedDict, total=False):
    schema: Required[JsonValue]
    triggers: Required[list[JsonValue]]


class AutomationKeywordMissesSamplesItem(TypedDict, total=False):
    commentText: str | None
    commenterName: str | None
    excludedBy: str
    at: str


class AutomationKeywordMisses(TypedDict, total=False):
    total: Required[float]
    retentionDays: Required[float]
    samples: Required[list[AutomationKeywordMissesSamplesItem]]


class Automation(TypedDict, total=False):
    id: Required[str]
    kind: Required[
        Literal["ad_rule", "event", "scheduled", "sequence", "comment", "workflow"]
    ]
    name: Required[str]
    status: Required[str]
    version: Required[str]
    createdAt: Required[str]
    updatedAt: Required[str]
    keywordMisses: AutomationKeywordMisses
    warnings: list[str]


class AutomationApproval(TypedDict, total=False):
    id: Required[str]
    automationId: Required[str]
    status: Required[Literal["pending", "approved", "rejected", "expired", "cancelled"]]
    canDecide: Required[bool]
    expiresAt: Required[str]
    createdAt: Required[str]
    changes: Required[list[JsonValue]]


class AutomationApprovalJobResultOption1Changes(TypedDict, total=False):
    applied: Required[float]
    failed: Required[float]
    skipped: Required[float]


class AutomationApprovalJobResultOption1(TypedDict, total=False):
    approvalId: Required[str]
    status: Required[str]
    changes: Required[AutomationApprovalJobResultOption1Changes]


class AutomationApprovalJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["automation_approval"]]
    result: Required[AutomationApprovalJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class AutomationDryRunDecision(TypedDict, total=False):
    wouldRun: Required[bool]
    reason: str
    matched: Required[list[JsonValue]]
    plannedSteps: Required[list[JsonValue]]
    nextRunAt: str | None


class AutomationDryRunSample(TypedDict, total=False):
    event: dict[str, JsonValue]
    subjectId: str
    description: Required[str]


class AutomationRunDetailSubjectOption1(TypedDict, total=False):
    type: Required[str]
    id: Required[str]
    name: Required[str | None]
    handle: Required[str | None]


class AutomationRunDetailSteps(TypedDict, total=False):
    done: Required[float]
    currentNodeId: Required[str | None]


class AutomationRunDetailCommentPlatformErrorOption1(TypedDict, total=False):
    code: float
    subcode: float


class AutomationRunDetailComment(TypedDict, total=False):
    commentId: Required[str]
    commenterId: Required[str]
    commentText: Required[str | None]
    source: Required[str | None]
    outcome: Required[Literal["pending", "sent", "failed", "skipped", "gated"]]
    error: Required[str | None]
    platformError: Required[AutomationRunDetailCommentPlatformErrorOption1 | None]
    privateReplyConsumed: Required[bool | None]
    commentReplyStatus: Required[str | None]
    commentReplyError: Required[str | None]
    publicReplyPostedAt: Required[str | None]
    audienceOutcome: Required[str | None]
    gateButtonStatus: Required[str | None]
    commenterIsFollower: Required[bool | None]
    commenterFollowerCount: Required[float | None]
    gateResolvedAt: Required[str | None]
    likeSkipped: Required[str | None]
    hideSkipped: Required[str | None]
    mediaError: Required[str | None]
    nextDueAt: Required[str | None]
    clickedAt: Required[str | None]
    clickCount: Required[float]


class AutomationRunDetailTraceOption1Item(TypedDict, total=False):
    type: Required[str]
    nodeId: Required[str | None]
    subjectId: Required[str | None]
    status: Required[str | None]
    at: Required[str | None]
    note: Required[str | None]


class AutomationRunDetail(TypedDict, total=False):
    id: Required[str]
    automationId: Required[str]
    kind: Required[
        Literal["ad_rule", "event", "scheduled", "sequence", "comment", "workflow"]
    ]
    status: Required[Literal["live", "paused", "completed", "exited", "failed"]]
    subject: Required[AutomationRunDetailSubjectOption1 | None]
    startedAt: Required[str]
    endedAt: Required[str | None]
    exitReason: Required[str | None]
    error: Required[str | None]
    steps: Required[AutomationRunDetailSteps]
    comment: AutomationRunDetailComment
    trace: Required[list[AutomationRunDetailTraceOption1Item] | None]


class AutomationRunEvent(TypedDict, total=False):
    action: Required[str]
    status: str
    nodeId: str
    nodeType: str
    sourceHandle: str
    durationMs: float
    errorMessage: str
    platform: str
    meta: JsonValue
    at: str


class SequenceEnrollmentJobResultOption1FailedItem(TypedDict, total=False):
    index: Required[float]
    reason: Required[
        Literal[
            "no_subscribed_channel", "already_enrolled", "unsubscribed", "enroll_failed"
        ]
    ]


class SequenceEnrollmentJobResultOption1(TypedDict, total=False):
    enrolled: Required[float]
    failed: Required[list[SequenceEnrollmentJobResultOption1FailedItem]]


class SequenceEnrollmentJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["sequence_enrollment"]]
    result: Required[SequenceEnrollmentJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class AutomationVersion(TypedDict, total=False):
    version: Required[float]
    name: Required[str]
    description: str | None
    createdBy: str | None
    createdByEmail: str | None
    restoredFromVersion: float | None
    createdAt: Required[str]


class AutomationVersionDetail(TypedDict, total=False):
    version: Required[float]
    name: Required[str]
    description: str | None
    createdBy: str | None
    createdByEmail: str | None
    restoredFromVersion: float | None
    createdAt: Required[str]
    entryNodeId: str | None
    nodes: Required[list[JsonValue]]
    edges: Required[list[JsonValue]]
    platform: Required[str]
    accountId: Required[str]
    profileId: Required[str]


class AutomationRunOutput(TypedDict, total=False):
    id: Required[str]
    automationId: Required[str]
    kind: Required[
        Literal["ad_rule", "event", "scheduled", "sequence", "comment", "workflow"]
    ]
    status: Required[Literal["live", "paused", "completed", "exited", "failed"]]
    subject: Required[AutomationRunDetailSubjectOption1 | None]
    startedAt: Required[str]
    endedAt: Required[str | None]
    exitReason: Required[str | None]
    error: Required[str | None]
    steps: Required[AutomationRunDetailSteps]
    comment: AutomationRunDetailComment


class Blog(TypedDict, total=False):
    id: Required[str]
    platform: Required[Literal["shopify", "wordpress", "wix", "webflow"]]
    title: Required[str]
    handle: Required[str]
    accountId: Required[str]
    platformBlogId: Required[str]


class BlogArticleImageOption1(TypedDict, total=False):
    url: Required[str]
    altText: Required[str | None]


class BlogArticle(TypedDict, total=False):
    id: Required[str]
    blogId: Required[str]
    platform: Required[Literal["shopify", "wordpress", "wix", "webflow"]]
    title: Required[str]
    bodyHtml: Required[str | None]
    handle: Required[str]
    url: str | None
    tags: Required[list[str]]
    author: Required[str | None]
    excerpt: Required[str | None]
    image: Required[BlogArticleImageOption1 | None]
    isPublished: Required[bool]
    publishedAt: Required[str | None]
    createdAt: Required[str | None]
    updatedAt: Required[str | None]
    status: Literal["publish", "future", "draft", "pending", "private"]
    publishDate: str | None


class DeletedBlogArticle(TypedDict, total=False):
    deleted: Required[Literal[True]]
    articleId: Required[str]


class OperationSummary(TypedDict, total=False):
    operationId: Required[str]
    method: Required[str]
    path: Required[str]
    summary: Required[str]
    tag: Required[str]
    costClass: Required[str]
    pagination: Required[str]
    idempotency: Required[str]


class DiscordMemberUser(TypedDict, total=False):
    id: Required[str]
    username: str
    global_name: str | None
    avatar: str | None


class DiscordMember(TypedDict, total=False):
    user: DiscordMemberUser
    nick: str | None
    roles: Required[list[str]]
    joined_at: str | None
    premium_since: str | None


class DiscordMemberRole(TypedDict, total=False):
    userId: Required[str]
    roleId: Required[str]
    assigned: Required[bool]


class DiscordRole(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    color: Required[float]
    position: Required[float]
    permissions: Required[str]
    managed: Required[bool]
    mentionable: Required[bool]
    hoist: Required[bool]


class DiscordScheduledEvent(TypedDict, total=False):
    id: Required[str]
    guild_id: Required[str]
    name: Required[str]
    description: str | None
    scheduled_start_time: Required[str]
    scheduled_end_time: str | None
    status: Required[float]
    entity_type: Required[float]
    channel_id: str | None
    user_count: float


class DiscordMessage(TypedDict, total=False):
    id: Required[str]
    channel_id: Required[str]
    content: Required[str]
    author: DiscordMemberUser
    timestamp: Required[str]


class DiscordPin(TypedDict, total=False):
    channelId: Required[str]
    messageId: Required[str]
    pinned: Required[bool]


class DiscordThread(TypedDict, total=False):
    id: Required[str]
    name: Required[str]


class DiscordDirectMessage(TypedDict, total=False):
    messageId: Required[str]
    channelId: Required[str]
    url: Required[str]
    timestamp: Required[str | None]
    userId: Required[str]


class XTweetAuthor(TypedDict, total=False):
    id: Required[str]
    username: str
    displayName: str
    avatar: str
    verifiedType: str


class XTweet(TypedDict, total=False):
    id: Required[str]
    text: Required[str]
    created: str
    conversationId: str
    inReplyToTweetId: Required[str | None]
    lang: str
    author: Required[XTweetAuthor]
    likeCount: Required[float]
    replyCount: Required[float]
    retweetCount: Required[float]
    quoteCount: Required[float]


class XRetweet(TypedDict, total=False):
    tweetId: Required[str]
    retweeted: Required[bool]


class XBookmark(TypedDict, total=False):
    tweetId: Required[str]
    bookmarked: Required[bool]


class XFollow(TypedDict, total=False):
    userId: Required[str]
    following: Required[bool]
    pendingFollow: Required[bool]


class WhatsAppTemplate(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    status: Required[str]
    category: str
    language: Required[str]
    parameterFormat: str
    components: list[JsonValue]
    messageSendTtlSeconds: float
    rejectedReason: str
    qualityScore: JsonValue


class WhatsAppLibraryTemplate(TypedDict, total=False):
    name: Required[str]
    language: Required[str]
    availableLanguages: Required[list[str]]


class WhatsAppFlowsEncryptionKey(TypedDict, total=False):
    publicKey: Required[str | None]
    signatureStatus: Required[Literal["VALID", "MISMATCH"] | None]
    registered: Required[bool]


class WhatsAppFlow(TypedDict, total=False):
    id: Required[str]
    name: str
    status: str
    categories: list[str]
    validationErrors: list[JsonValue]
    version: Required[int]
    lineageId: Required[str]
    jsonVersion: str
    dataApiVersion: str
    endpointUri: str
    previewUrl: str
    previewExpiresAt: str


class WhatsAppFlowAsset(TypedDict, total=False):
    name: str
    assetType: str
    downloadUrl: str


class WhatsAppFlowPreview(TypedDict, total=False):
    previewUrl: Required[str | None]
    expiresAt: Required[str | None]


class WhatsAppFlowVersion(TypedDict, total=False):
    flowId: Required[str]
    version: Required[int]
    parentFlowId: Required[str | None]
    name: Required[str | None]
    status: Required[str | None]
    missing: bool


class WhatsAppBusinessProfileDisplayName(TypedDict, total=False):
    name: Required[str]
    status: Required[str]
    phoneNumber: Required[str]
    pendingName: Required[str | None]
    pendingStatus: Required[str]
    rejectionReason: Required[str | None]


class WhatsAppBusinessProfileUsername(TypedDict, total=False):
    username: Required[str | None]
    status: Required[str]


class WhatsAppBusinessProfile(TypedDict, total=False):
    about: str
    address: str
    description: str
    email: str
    profilePictureUrl: str
    websites: list[str]
    vertical: str
    displayName: WhatsAppBusinessProfileDisplayName
    username: WhatsAppBusinessProfileUsername


WhatsAppFlowResponse = TypedDict(
    "WhatsAppFlowResponse",
    {
        "id": "Required[str]",
        "receivedAt": "Required[str]",
        "flowId": "Required[str | None]",
        "from": "Required[str | None]",
        "senderName": "Required[str | None]",
        "conversationId": "Required[str | None]",
        "flowToken": "Required[str | None]",
        "data": "Required[dict[str, JsonValue] | None]",
        "raw": "Required[str | None]",
        "contentNotRetained": "bool",
    },
    total=False,
)


class SharedWhatsAppSandboxOption1Template(TypedDict, total=False):
    name: Required[str]
    language: Required[str]


class SharedWhatsAppSandboxOption1(TypedDict, total=False):
    phoneNumber: Required[str]
    accountId: Required[str | None]
    template: Required[SharedWhatsAppSandboxOption1Template]


class RcsBrand(TypedDict, total=False):
    id: Required[str]
    displayName: Required[str]
    legalName: Required[str]
    legalEntityType: Required[str]
    organizationType: Required[str]
    websiteUrl: Required[str]
    taxId: Required[str]
    stockSymbol: str | None
    address: Required[dict[str, JsonValue]]
    contact: Required[dict[str, JsonValue]]
    status: Required[Literal["draft", "vetting", "verified", "rejected"]]
    createdAt: Required[str]


class RcsAgent(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    accountId: Required[str | None]
    country: Required[str]
    status: Required[str]
    displayName: Required[str]
    useCase: Required[str]
    profile: Required[dict[str, JsonValue]]
    brand: Required[RcsBrand | None]
    launchRequest: Required[dict[str, JsonValue] | None]
    carrierApprovals: Required[list[dict[str, JsonValue]]]
    testDevices: Required[list[RcsTestDevice]]
    smsFallbackFrom: Required[str | None]
    reviewNote: Required[str | None]
    declineReason: Required[str | None]
    requestedAt: Required[str | None]
    submittedAt: Required[str | None]
    liveAt: Required[str | None]
    createdAt: Required[str]


class RcsTestDevice(TypedDict, total=False):
    testDeviceId: Required[str]
    phoneNumber: Required[str]


class RcsCapability(TypedDict, total=False):
    phoneNumber: Required[str]
    rcsCapable: Required[bool]
    features: list[str]


class SmsCarrierOptOut(TypedDict, total=False):
    contact: Required[str]
    keyword: Required[str | None]
    optedOutAt: Required[str | None]


class SmsSenderId(TypedDict, total=False):
    id: Required[str]
    senderId: Required[str]
    isActive: Required[bool]
    createdAt: Required[str | None]


class SmsSenderIdBudgetPendingRequestOption1(TypedDict, total=False):
    requestedCap: Required[float]
    level: Required[float]
    requestedAt: Required[str | None]


class SmsSenderIdBudget(TypedDict, total=False):
    cap: Required[float]
    usedToday: Required[float]
    level: Required[float]
    pendingRequest: Required[SmsSenderIdBudgetPendingRequestOption1 | None]


class SmsNumberLookup(TypedDict, total=False):
    phoneNumber: Required[str]
    carrierName: Required[str | None]
    lineType: Required[Literal["mobile", "landline", "voip", "toll-free", "unknown"]]
    smsReachable: Required[bool]


class SmsRegistrationThroughput(TypedDict, total=False):
    label: Required[str]
    smsPerMinute: Required[float]
    smsPerDay: Required[float]


class SmsRegistration(TypedDict, total=False):
    id: Required[str]
    registrationType: Required[
        Literal["standard_10dlc", "sole_prop_10dlc", "toll_free"]
    ]
    displayName: Required[str | None]
    status: Required[
        Literal[
            "requested",
            "changes_requested",
            "pending",
            "approved",
            "rejected",
            "deactivated",
        ]
    ]
    brandStatus: Required[str | None]
    campaignStatus: Required[str | None]
    declineReason: Required[str | None]
    tfActionRequiredAt: Required[str | None]
    usecase: Required[str | None]
    createdAt: Required[str | None]
    adminReviewNote: Required[str | None]
    reviewRequest: Required[SmsRegistrationReviewRequest | None]
    lastResponseAt: Required[str | None]
    previouslyRejected: Required[bool]
    lastRejectedAt: Required[str | None]
    rejectedBeforeSubmission: Required[bool]
    otpExpired: Required[bool]
    brandId: Required[str | None]
    campaignId: Required[str | None]
    phoneNumbers: Required[list[str]]
    awaitingOtp: Required[bool]
    trustScore: Required[float | None]
    throughput: Required[SmsRegistrationThroughput]
    brand: Required[dict[str, JsonValue] | None]
    entityType: Required[str | None]


class SmsRegistrationReviewRequestPointsItem(TypedDict, total=False):
    id: Required[str]
    title: Required[str]
    detail: Required[str]
    answer: Required[Literal["text", "link", "file", "link_or_file"]]


class SmsRegistrationReviewRequest(TypedDict, total=False):
    id: str
    intro: str
    points: Required[list[SmsRegistrationReviewRequestPointsItem]]


class SmsRegistrationSubmission(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["requested", "pending"]]
    awaitingOtp: Required[bool]


class SmsRegistrationCheckComposed(TypedDict, total=False):
    brand: Required[dict[str, JsonValue]]
    campaign: Required[dict[str, JsonValue]]


class SmsRegistrationCheckAdvisoriesItem(TypedDict, total=False):
    field: str
    concern: Required[str]
    severity: Literal["block", "warn"]
    code: str


class SmsRegistrationCheck(TypedDict, total=False):
    composed: Required[SmsRegistrationCheckComposed]
    advisories: Required[list[SmsRegistrationCheckAdvisoriesItem]]
    verdict: Required[Literal["pass", "warn", "fail", "unreviewed"]]
    aiUnavailable: Required[bool]


class SmsRegistrationLink(TypedDict, total=False):
    url: Required[str]
    expiresAt: Required[str]


class SmsRegistrationDetailCampaignContent(TypedDict, total=False):
    messageFlow: str
    sample1: str
    sample2: str


class SmsRegistrationDetail(TypedDict, total=False):
    id: Required[str]
    registrationType: Required[
        Literal["standard_10dlc", "sole_prop_10dlc", "toll_free"]
    ]
    status: Required[
        Literal[
            "requested",
            "changes_requested",
            "pending",
            "approved",
            "rejected",
            "deactivated",
        ]
    ]
    brandStatus: Required[str | None]
    campaignStatus: Required[str | None]
    declineReason: Required[str | None]
    phoneNumbers: Required[list[str]]
    awaitingOtp: Required[bool]
    campaignContent: SmsRegistrationDetailCampaignContent
    adminReviewNote: Required[str | None]
    reviewRequest: Required[SmsRegistrationReviewRequest | None]
    wizardValues: dict[str, JsonValue] | None
    pendingBrand: dict[str, JsonValue] | None
    pendingCampaign: dict[str, JsonValue] | None
    messagingBrandName: str | None


class ImessageSender(TypedDict, total=False):
    id: Required[str]
    kind: Required[Literal["phone", "email"]]
    region: Required[str | None]
    handle: Required[str | None]
    optInLink: Required[str | None]
    status: Required[
        Literal[
            "ordering",
            "awaiting_payment",
            "activating",
            "active",
            "suspended",
            "canceled",
            "failed",
        ]
    ]
    priceCents: Required[float | None]
    provider: Required[str]
    profileId: Required[str | None]
    displayName: Required[str | None]
    failureReason: Required[str | None]
    accountId: Required[str | None]
    senderVerified: Required[bool]
    callForwardingAvailable: Required[bool]
    callForwardingNumber: Required[str | None]
    createdAt: Required[str | None]


class ImessageSenderDetailHealthOption1(TypedDict, total=False):
    imessage: str
    whatsapp: str


class ImessageSenderDetail(TypedDict, total=False):
    id: Required[str]
    kind: Required[Literal["phone", "email"]]
    region: Required[str | None]
    handle: Required[str | None]
    optInLink: Required[str | None]
    status: Required[
        Literal[
            "ordering",
            "awaiting_payment",
            "activating",
            "active",
            "suspended",
            "canceled",
            "failed",
        ]
    ]
    priceCents: Required[float | None]
    provider: Required[str]
    profileId: Required[str | None]
    displayName: Required[str | None]
    failureReason: Required[str | None]
    accountId: Required[str | None]
    senderVerified: Required[bool]
    callForwardingAvailable: Required[bool]
    callForwardingNumber: Required[str | None]
    createdAt: Required[str | None]
    health: Required[ImessageSenderDetailHealthOption1 | None]
    imessageLink: Required[str | None]


class ImessageOptInLink(TypedDict, total=False):
    id: Required[str]
    imessage: Required[str]
    sms: str
    whatsapp: str
    url: Required[str]


class ImessageAvailableNumber(TypedDict, total=False):
    id: Required[str]
    phone: Required[str]
    region: Required[str]
    location: str


class ImessageNumberReservation(TypedDict, total=False):
    numberId: Required[str]
    expiresInSeconds: Required[float]


class ImessageSandbox(TypedDict, total=False):
    accountId: Required[str]
    handle: Required[str]
    contactLimit: Required[float]


class ImessageSandboxContact(TypedDict, total=False):
    id: Required[str]
    handle: Required[str]
    status: Required[str]
    joinText: Required[str]
    joinLink: Required[str]
    activatedAt: Required[str | None]
    lastInboundAt: Required[str | None]
    createdAt: Required[str | None]


class ImessageAudienceContactOptInOption1(TypedDict, total=False):
    at: Required[str]
    parameters: Required[dict[str, JsonValue]]


class ImessageAudienceContact(TypedDict, total=False):
    conversationId: Required[str]
    accountId: Required[str]
    contact: Required[str]
    name: Required[str | None]
    subscribed: Required[bool]
    lastMessage: Required[str | None]
    lastMessageAt: Required[str | None]
    firstSeenAt: Required[str | None]
    optIn: Required[ImessageAudienceContactOptInOption1 | None]


class CommentedPost(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    accountUsername: Required[str]
    platform: Required[str]
    content: Required[str]
    createdTime: Required[str]
    permalink: Required[str | None]
    picture: Required[str | None]
    commentCount: Required[float]
    likeCount: Required[float]
    cid: str
    isAd: bool
    adId: str
    placement: Literal["facebook", "instagram"]


class CommentFrom(TypedDict, total=False):
    id: str | None
    name: str | None
    username: str | None
    picture: str | None
    isOwner: bool


Comment = TypedDict(
    "Comment",
    {
        "id": "Required[str]",
        "platformCommentId": "str",
        "message": "Required[str]",
        "createdTime": "Required[str]",
        "from": "Required[CommentFrom]",
        "likeCount": "Required[float]",
        "replyCount": "Required[float]",
        "platform": "Required[str]",
        "url": "str | None",
        "replies": "Required[list[JsonValue]]",
        "isHidden": "Required[bool]",
        "canReply": "Required[bool]",
        "canDelete": "Required[bool]",
        "canHide": "Required[bool]",
        "canLike": "Required[bool]",
        "isLiked": "Required[bool]",
        "parentId": "str | None",
    },
    total=False,
)


class CreatedComment(TypedDict, total=False):
    id: Required[str]
    platformCommentId: Required[str]
    platform: Required[str]
    isReply: Required[bool]
    cid: str


class SentPrivateReply(TypedDict, total=False):
    messageId: Required[str]
    platform: Required[str]


class ChangedComment(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    hidden: bool
    liked: bool
    likeUri: str
    alreadyReacted: bool
    reactionType: str
    pinned: bool
    moderationStatus: str


class PostLike(TypedDict, total=False):
    postId: Required[str]
    platform: Required[str]
    liked: Required[bool]
    likeUri: str
    alreadyReacted: bool
    reactionType: str


class StoredMention(TypedDict, total=False):
    id: Required[str]
    platform: Required[Literal["linkedin", "instagram", "facebook"]]
    type: Required[Literal["caption", "post", "comment"] | None]
    mediaId: Required[str | None]
    postId: Required[str | None]
    commentId: Required[str | None]
    accountId: Required[str]
    accountUsername: Required[str]
    content: Required[str | None]
    contentNotRetained: Literal[True]
    permalink: Required[str | None]
    authorUrn: Required[str | None]
    authorName: Required[str | None]
    authorUsername: Required[str | None]
    authorPicture: Required[str | None]
    organizationalEntity: Required[str]
    publishedAt: Required[str]
    createdAt: Required[str]


class MentionsSyncJobResultOption1(TypedDict, total=False):
    accountId: Required[str | None]
    profileId: Required[str | None]


class MentionsSyncJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["mentions_sync"]]
    result: Required[MentionsSyncJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class ReviewReviewer(TypedDict, total=False):
    name: Required[str | None]
    profileImage: Required[str | None]
    isAnonymous: Required[bool | None]


class ReviewReplyOption1(TypedDict, total=False):
    text: Required[str | None]
    updatedAt: Required[str]


class Review(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    accountId: Required[str]
    platform: Required[Literal["googlebusiness", "facebook"]]
    locationId: Required[str]
    rating: Required[int | None]
    recommendation: Required[Literal["positive", "negative"] | None]
    text: Required[str | None]
    createdAt: Required[str]
    updatedAt: Required[str | None]
    reviewer: Required[ReviewReviewer]
    hasReply: Required[bool]
    reply: Required[ReviewReplyOption1 | None]
    replies: Required[list[ReviewThreadComment]]
    photos: Required[list[str]]
    syncedAt: Required[str | None]


class ReviewThreadCommentAuthor(TypedDict, total=False):
    id: Required[str | None]
    name: Required[str | None]


class ReviewThreadComment(TypedDict, total=False):
    id: Required[str]
    text: Required[str | None]
    createdAt: Required[str | None]
    parentId: Required[str | None]
    fromPage: Required[bool]
    author: Required[ReviewThreadCommentAuthor]


ReviewSummaryRatingCounts = TypedDict(
    "ReviewSummaryRatingCounts",
    {
        "1": "Required[int]",
        "2": "Required[int]",
        "3": "Required[int]",
        "4": "Required[int]",
        "5": "Required[int]",
    },
    total=False,
)


class ReviewSummaryRecommendations(TypedDict, total=False):
    positive: Required[int]
    negative: Required[int]


class ReviewSummary(TypedDict, total=False):
    totalReviews: Required[int]
    averageRating: Required[float | None]
    ratingCounts: Required[ReviewSummaryRatingCounts]
    withReply: Required[int]
    recommendations: Required[ReviewSummaryRecommendations]
    precision: Required[Literal["exact", "atLeast"]]


class StoreMenuItemInput(TypedDict, total=False):
    title: Required[str]
    type: Required[
        Literal[
            "frontpage",
            "collection",
            "collections",
            "product",
            "catalog",
            "page",
            "blog",
            "article",
            "search",
            "shop_policy",
            "http",
            "metaobject",
            "customer_account_page",
        ]
    ]
    url: str
    resourceId: str
    items: list[StoreMenuItemInput]


class Store(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["shopify", "woocommerce"]]
    name: Required[str]
    domain: Required[str]
    url: Required[str | None]
    currency: Required[str]
    country: Required[str | None]
    timezone: Required[str | None]
    capabilities: Required[
        list[
            Literal[
                "products.read",
                "products.create",
                "products.update",
                "products.status",
                "products.price",
                "products.variants",
                "products.images",
                "products.images_remove",
                "collections.read",
                "collections.write",
                "collections.metafields",
                "metafields.read",
                "metafields.write",
                "pages.read",
                "pages.write",
                "inventory.read",
                "inventory.write",
                "channels.read",
                "channels.write",
                "discounts.read",
                "discounts.write",
                "discounts.codes",
                "navigation.read",
                "navigation.write",
                "metaobjects.read",
                "metaobjects.write",
                "markets.read",
                "markets.write",
                "marketing.write",
                "orders.read",
                "orders.update",
                "orders.refund",
                "orders.cancel",
                "customers.read",
                "orders.edit",
                "draft_orders.read",
                "draft_orders.write",
            ]
        ]
    ]
    missingCapabilities: Required[
        list[
            Literal[
                "products.read",
                "products.create",
                "products.update",
                "products.status",
                "products.price",
                "products.variants",
                "products.images",
                "products.images_remove",
                "collections.read",
                "collections.write",
                "collections.metafields",
                "metafields.read",
                "metafields.write",
                "pages.read",
                "pages.write",
                "inventory.read",
                "inventory.write",
                "channels.read",
                "channels.write",
                "discounts.read",
                "discounts.write",
                "discounts.codes",
                "navigation.read",
                "navigation.write",
                "metaobjects.read",
                "metaobjects.write",
                "markets.read",
                "markets.write",
                "marketing.write",
                "orders.read",
                "orders.update",
                "orders.refund",
                "orders.cancel",
                "customers.read",
                "orders.edit",
                "draft_orders.read",
                "draft_orders.write",
            ]
        ]
    ]
    grantPermissionsUrl: Required[str | None]


class StoreLocationAddress(TypedDict, total=False):
    line1: Required[str | None]
    line2: Required[str | None]
    city: Required[str | None]
    region: Required[str | None]
    postalCode: Required[str | None]
    countryCode: Required[str | None]
    phone: Required[str | None]


class StoreLocation(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    isActive: Required[bool]
    fulfillsOnlineOrders: Required[bool]
    address: Required[StoreLocationAddress]


class ProductFeaturedImageOption1(TypedDict, total=False):
    id: Required[str | None]
    url: Required[str]
    altText: Required[str | None]


class ProductOptionsItem(TypedDict, total=False):
    name: Required[str]
    values: Required[list[str]]


class ProductVariantsItemOptionsItem(TypedDict, total=False):
    name: Required[str]
    value: Required[str]


class ProductVariantsItem(TypedDict, total=False):
    id: Required[str]
    title: Required[str]
    sku: Required[str | None]
    barcode: Required[str | None]
    price: Required[StoreMoney]
    compareAtPrice: Required[StoreMoney | None]
    inventoryQuantity: Required[float | None]
    availableForSale: Required[bool | None]
    options: Required[list[ProductVariantsItemOptionsItem]]


class ProductSeo(TypedDict, total=False):
    title: Required[str | None]
    description: Required[str | None]


class Product(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    platform: Required[Literal["shopify", "woocommerce"]]
    title: Required[str]
    descriptionHtml: Required[str | None]
    handle: Required[str | None]
    vendor: Required[str | None]
    productType: Required[str | None]
    tags: Required[list[str]]
    status: Required[
        Literal[
            "active",
            "draft",
            "pending_review",
            "rejected",
            "inactive",
            "archived",
            "deleted",
        ]
    ]
    platformStatus: Required[str]
    featuredImage: Required[ProductFeaturedImageOption1 | None]
    images: Required[list[ProductFeaturedImageOption1]]
    options: Required[list[ProductOptionsItem]]
    variants: Required[list[ProductVariantsItem]]
    totalInventory: Required[float | None]
    url: Required[str | None]
    seo: Required[ProductSeo]
    createdAt: Required[str | None]
    updatedAt: Required[str | None]
    publishedAt: Required[str | None]
    platformData: Required[dict[str, JsonValue] | None]


class StoreMoney(TypedDict, total=False):
    amount: Required[str]
    currency: Required[str]


class ProductStateChangeJobResultOption1FailedItem(TypedDict, total=False):
    productId: Required[str]
    reason: Required[Literal["not_found", "platform_error"]]


class ProductStateChangeJobResultOption1(TypedDict, total=False):
    succeeded: Required[list[str]]
    failed: Required[list[ProductStateChangeJobResultOption1FailedItem]]


class ProductStateChangeJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    result: Required[ProductStateChangeJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]
    type: Required[Literal["product_state_change"]]


class ProductTagsChangeJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    result: Required[ProductStateChangeJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]
    type: Required[Literal["product_tags_change"]]


class InventoryItemLevelsItem(TypedDict, total=False):
    locationId: Required[str]
    available: Required[float | None]
    onHand: Required[float | None]
    committed: Required[float | None]
    incoming: Required[float | None]


class InventoryItem(TypedDict, total=False):
    productId: Required[str]
    variantId: Required[str]
    sku: Required[str | None]
    tracked: Required[bool]
    levels: Required[list[InventoryItemLevelsItem]]


class ProductMetafield(TypedDict, total=False):
    namespace: Required[str]
    key: Required[str]
    type: Required[str]
    value: Required[str]


class Collection(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    platform: Required[Literal["shopify", "woocommerce"]]
    title: Required[str]
    handle: Required[str | None]
    descriptionHtml: Required[str | None]
    image: Required[ProductFeaturedImageOption1 | None]
    sortOrder: Required[
        Literal[
            "manual",
            "best_selling",
            "alpha_asc",
            "alpha_desc",
            "price_asc",
            "price_desc",
            "created",
            "created_desc",
            "most_relevant",
        ]
    ]
    productCount: Required[float | None]
    seo: Required[ProductSeo]
    updatedAt: Required[str | None]
    platformData: Required[dict[str, JsonValue] | None]


class CollectionProductsChangeJobResultOption1(TypedDict, total=False):
    collectionId: Required[str]
    added: Required[float]
    removed: Required[float]
    pending: Required[bool]


class CollectionProductsChangeJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["collection_products_change"]]
    result: Required[CollectionProductsChangeJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class StorePage(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    platform: Required[Literal["shopify", "woocommerce"]]
    title: Required[str]
    handle: Required[str]
    bodyHtml: Required[str]
    isPublished: Required[bool]
    publishedAt: Required[str | None]
    createdAt: Required[str | None]
    updatedAt: Required[str | None]


class StoreDiscountValueOption1Option1(TypedDict, total=False):
    type: Required[Literal["percentage"]]
    percentage: Required[float]


class StoreDiscountValueOption1Option2(TypedDict, total=False):
    type: Required[Literal["fixed_amount"]]
    amount: Required[StoreMoney]
    appliesOnEachItem: Required[bool]


class StoreDiscountAppliesToOption1Option1(TypedDict, total=False):
    type: Required[Literal["all"]]


class StoreDiscountAppliesToOption1Option2(TypedDict, total=False):
    type: Required[Literal["products"]]
    productIds: Required[list[str]]
    variantIds: Required[list[str]]


class StoreDiscountAppliesToOption1Option3(TypedDict, total=False):
    type: Required[Literal["collections"]]
    collectionIds: Required[list[str]]


class StoreDiscountMinimumOption1Option1(TypedDict, total=False):
    type: Required[Literal["subtotal"]]
    amount: Required[StoreMoney]


class StoreDiscountMinimumOption1Option2(TypedDict, total=False):
    type: Required[Literal["quantity"]]
    quantity: Required[float]


class StoreDiscount(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    platform: Required[Literal["shopify", "woocommerce"]]
    title: Required[str]
    method: Required[Literal["code", "automatic"]]
    type: Required[
        Literal["percentage", "fixed_amount", "free_shipping", "buy_x_get_y", "app"]
    ]
    codes: Required[list[str]]
    codeCount: Required[float | None]
    value: Required[
        StoreDiscountValueOption1Option1 | StoreDiscountValueOption1Option2 | None
    ]
    appliesTo: Required[
        StoreDiscountAppliesToOption1Option1
        | StoreDiscountAppliesToOption1Option2
        | StoreDiscountAppliesToOption1Option3
        | None
    ]
    minimum: Required[
        StoreDiscountMinimumOption1Option1 | StoreDiscountMinimumOption1Option2 | None
    ]
    usageLimit: Required[float | None]
    oncePerCustomer: Required[bool]
    limitedToCustomers: Required[bool]
    usageCount: Required[float]
    startsAt: Required[str]
    endsAt: Required[str | None]
    status: Required[Literal["active", "scheduled", "expired"]]
    platformStatus: Required[str]
    summary: Required[str]
    platformData: Required[dict[str, JsonValue] | None]


class StoreMenu(TypedDict, total=False):
    id: Required[str]
    handle: Required[str]
    title: Required[str]
    items: Required[list[StoreMenuItem]]


class StoreMenuItem(TypedDict, total=False):
    id: Required[str | None]
    title: Required[str]
    type: Required[
        Literal[
            "frontpage",
            "collection",
            "collections",
            "product",
            "catalog",
            "page",
            "blog",
            "article",
            "search",
            "shop_policy",
            "http",
            "metaobject",
            "customer_account_page",
        ]
    ]
    url: Required[str | None]
    resourceId: Required[str | None]
    items: Required[list[StoreMenuItem]]


class StoreRedirect(TypedDict, total=False):
    id: Required[str]
    path: Required[str]
    target: Required[str]


class StoreMetaobjectDefinitionFieldsItem(TypedDict, total=False):
    key: Required[str]
    name: Required[str]
    type: Required[str]
    required: Required[bool]


class StoreMetaobjectDefinition(TypedDict, total=False):
    id: Required[str]
    type: Required[str]
    name: Required[str]
    fields: Required[list[StoreMetaobjectDefinitionFieldsItem]]


class StoreMetaobjectFieldsItem(TypedDict, total=False):
    key: Required[str]
    type: Required[str]
    value: Required[str | None]


class StoreMetaobject(TypedDict, total=False):
    id: Required[str]
    type: Required[str]
    handle: Required[str]
    displayName: Required[str]
    fields: Required[list[StoreMetaobjectFieldsItem]]


class StoreMarket(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    handle: Required[str]
    status: Required[Literal["active", "draft"]]
    type: Required[str]


class StorePriceList(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    currency: Required[str]


class StoreMarketingActivity(TypedDict, total=False):
    id: Required[str]
    remoteId: Required[str]


class CatalogSync(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    catalogPlatform: Required[Literal["meta"]]
    catalogAccountId: Required[str]
    catalogId: Required[str]
    runStatus: Required[Literal["pending", "running", "succeeded", "failed"]]
    lastRunStartedAt: Required[str | None]
    lastRunFinishedAt: Required[str | None]
    lastError: Required[str | None]
    itemsSent: Required[float]
    itemsSkipped: Required[float]
    itemsDeleted: Required[float]
    createdAt: Required[str]


class CatalogSyncRunJobResult(TypedDict, total=False):
    catalogSyncId: Required[str]
    itemsSent: Required[float]
    itemsSkipped: Required[float]
    itemsDeleted: Required[float]


class CatalogSyncRunJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["catalog_sync_run"]]
    result: Required[CatalogSyncRunJobResult]
    errors: Required[list[ConnectionErrorOption1]]


class StoreOrderCustomerOption1(TypedDict, total=False):
    id: Required[str | None]
    email: Required[str | None]
    phone: Required[str | None]
    firstName: Required[str | None]
    lastName: Required[str | None]


class StoreOrderAttributionFirstVisitOption1UtmOption1(TypedDict, total=False):
    source: Required[str | None]
    medium: Required[str | None]
    campaign: Required[str | None]
    term: Required[str | None]
    content: Required[str | None]


class StoreOrderAttributionFirstVisitOption1(TypedDict, total=False):
    occurredAt: Required[str | None]
    landingUrl: Required[str | None]
    referrerUrl: Required[str | None]
    source: Required[str | None]
    sourceType: Required[str | None]
    utm: Required[StoreOrderAttributionFirstVisitOption1UtmOption1 | None]


class StoreOrderAttribution(TypedDict, total=False):
    ready: Required[bool]
    firstVisit: Required[StoreOrderAttributionFirstVisitOption1 | None]
    lastVisit: Required[StoreOrderAttributionFirstVisitOption1 | None]
    customAttributes: Required[list[AdAccountAdRequestTrackingUrlTagsItem]]


class StoreOrderLineItemsItemTaxLinesItem(TypedDict, total=False):
    title: Required[str]
    ratePercent: Required[float | None]
    amount: Required[StoreMoney]


class StoreOrderLineItemsItem(TypedDict, total=False):
    id: Required[str]
    productId: Required[str | None]
    variantId: Required[str | None]
    sku: Required[str | None]
    title: Required[str]
    variantTitle: Required[str | None]
    quantity: Required[float]
    unitPrice: Required[StoreMoney]
    subtotal: Required[StoreMoney]
    discountTotal: Required[StoreMoney]
    total: Required[StoreMoney]
    taxLines: Required[list[StoreOrderLineItemsItemTaxLinesItem]]


class StoreOrderShippingLinesItem(TypedDict, total=False):
    id: Required[str]
    title: Required[str]
    amount: Required[StoreMoney]
    discountTotal: Required[StoreMoney]
    taxLines: Required[list[StoreOrderLineItemsItemTaxLinesItem]]


class StoreOrderRefundsItemLineItemsItem(TypedDict, total=False):
    lineItemId: Required[str]
    quantity: Required[float]
    amount: Required[StoreMoney]


class StoreOrderRefundsItem(TypedDict, total=False):
    id: Required[str]
    createdAt: Required[str | None]
    note: Required[str | None]
    amount: Required[StoreMoney]
    lineItems: Required[list[StoreOrderRefundsItemLineItemsItem]]


class StoreOrderFulfillmentsItem(TypedDict, total=False):
    id: Required[str]
    carrierName: Required[str | None]
    trackingNumber: Required[str | None]
    trackingUrl: Required[str | None]
    deliveryStatus: Required[
        Literal[
            "pending",
            "in_transit",
            "delayed",
            "out_for_delivery",
            "ready_for_pickup",
            "attempted_delivery",
            "delivered",
            "failed",
            "cancelled",
        ]
        | None
    ]
    platformDeliveryStatus: Required[str | None]
    estimatedDeliveryAt: Required[str | None]
    inTransitAt: Required[str | None]
    deliveredAt: Required[str | None]


class StoreOrder(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    platform: Required[Literal["shopify", "woocommerce"]]
    number: Required[str]
    status: Required[
        Literal[
            "pending_payment",
            "on_hold",
            "awaiting_fulfillment",
            "partially_fulfilled",
            "in_transit",
            "delivered",
            "completed",
            "cancelled",
        ]
    ]
    platformStatus: Required[str]
    paymentStatus: Required[
        Literal[
            "pending",
            "authorized",
            "partially_paid",
            "paid",
            "partially_refunded",
            "refunded",
            "voided",
            "failed",
        ]
        | None
    ]
    platformPaymentStatus: Required[str | None]
    currency: Required[str]
    taxesIncluded: Required[bool]
    createdAt: Required[str]
    updatedAt: Required[str]
    paidAt: Required[str | None]
    cancelledAt: Required[str | None]
    cancelReason: Required[str | None]
    subtotal: Required[StoreMoney]
    discountTotal: Required[StoreMoney]
    shippingTotal: Required[StoreMoney]
    taxTotal: Required[StoreMoney]
    total: Required[StoreMoney]
    refundedTotal: Required[StoreMoney]
    discountCodes: Required[list[str]]
    paymentMethods: Required[list[str]]
    customer: Required[StoreOrderCustomerOption1 | None]
    billingAddress: Required[StoreAddress | None]
    shippingAddress: Required[StoreAddress | None]
    buyerNote: Required[str | None]
    attribution: Required[StoreOrderAttribution]
    lineItems: Required[list[StoreOrderLineItemsItem]]
    shippingLines: Required[list[StoreOrderShippingLinesItem]]
    feeLines: Required[list[StoreOrderShippingLinesItem]]
    taxLines: Required[list[StoreOrderLineItemsItemTaxLinesItem]]
    refunds: Required[list[StoreOrderRefundsItem]]
    fulfillments: Required[list[StoreOrderFulfillmentsItem]]
    platformData: Required[dict[str, JsonValue] | None]


class StoreAddress(TypedDict, total=False):
    firstName: Required[str | None]
    lastName: Required[str | None]
    company: Required[str | None]
    phone: Required[str | None]
    line1: Required[str | None]
    line2: Required[str | None]
    city: Required[str | None]
    region: Required[str | None]
    postalCode: Required[str | None]
    countryCode: Required[str | None]


class StoreRefundPreviewLineItemsItem(TypedDict, total=False):
    lineItemId: Required[str]
    quantity: Required[float]
    restock: Required[Literal["none", "restock"]]
    amount: Required[StoreMoney]


class StoreRefundPreviewTransactionsItem(TypedDict, total=False):
    gateway: Required[str | None]
    amount: Required[StoreMoney]


class StoreRefundPreview(TypedDict, total=False):
    amount: Required[StoreMoney]
    maximumRefundable: Required[StoreMoney]
    subtotal: Required[StoreMoney]
    tax: Required[StoreMoney]
    shipping: Required[StoreMoney]
    lineItems: Required[list[StoreRefundPreviewLineItemsItem]]
    transactions: Required[list[StoreRefundPreviewTransactionsItem]]


class StoreOrderEditPreviewLineItemsItem(TypedDict, total=False):
    lineItemId: Required[str | None]
    variantId: Required[str | None]
    title: Required[str]
    quantity: Required[float]
    unitPrice: Required[StoreMoney]


class StoreOrderEditPreview(TypedDict, total=False):
    subtotal: Required[StoreMoney]
    total: Required[StoreMoney]
    outstanding: Required[StoreMoney]
    lineItems: Required[list[StoreOrderEditPreviewLineItemsItem]]


class OrderEditJobResultOption1(TypedDict, total=False):
    orderId: Required[str]
    added: Required[float]
    quantitiesChanged: Required[float]
    subtotal: Required[StoreMoney]
    total: Required[StoreMoney]
    outstanding: Required[StoreMoney]


class OrderEditJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["order_edit"]]
    result: Required[OrderEditJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class OrderCancelJobResultOption1(TypedDict, total=False):
    orderId: Required[str]
    cancelled: Required[bool]


class OrderCancelJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["order_cancel"]]
    result: Required[OrderCancelJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class StoreCustomer(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    platform: Required[Literal["shopify", "woocommerce"]]
    firstName: Required[str | None]
    lastName: Required[str | None]
    email: Required[str | None]
    phone: Required[str | None]
    ordersCount: Required[float]
    totalSpent: Required[StoreMoney]
    tags: Required[list[str]]
    note: Required[str | None]
    createdAt: Required[str]
    updatedAt: Required[str]
    defaultAddress: Required[StoreAddress | None]


class StoreDraftOrderLineItemsItem(TypedDict, total=False):
    id: Required[str]
    productId: Required[str | None]
    variantId: Required[str | None]
    title: Required[str]
    variantTitle: Required[str | None]
    sku: Required[str | None]
    quantity: Required[float]
    unitPrice: Required[StoreMoney]
    total: Required[StoreMoney]


class StoreDraftOrder(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    platform: Required[Literal["shopify", "woocommerce"]]
    name: Required[str]
    status: Required[Literal["open", "invoice_sent", "completed"]]
    invoiceUrl: Required[str | None]
    invoiceSentAt: Required[str | None]
    email: Required[str | None]
    customerId: Required[str | None]
    note: Required[str | None]
    tags: Required[list[str]]
    currency: Required[str]
    subtotal: Required[StoreMoney]
    discountTotal: Required[StoreMoney]
    shippingTotal: Required[StoreMoney]
    taxTotal: Required[StoreMoney]
    total: Required[StoreMoney]
    lineItems: Required[list[StoreDraftOrderLineItemsItem]]
    shippingAddress: Required[StoreAddress | None]
    orderId: Required[str | None]
    createdAt: Required[str]
    updatedAt: Required[str]
    completedAt: Required[str | None]


class ListedContactChannelOption1(TypedDict, total=False):
    platform: Required[str]
    platformIdentifier: Required[str]
    displayIdentifier: Required[str | None]


class ListedContact(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    name: Required[str | None]
    email: Required[str | None]
    company: Required[str | None]
    avatarUrl: Required[str | None]
    tags: Required[list[str]]
    isSubscribed: Required[bool]
    isBlocked: Required[bool]
    lastMessageSentAt: Required[str | None]
    lastMessageReceivedAt: Required[str | None]
    messagesSentCount: Required[int]
    messagesReceivedCount: Required[int]
    customFields: Required[dict[str, JsonValue]]
    notes: Required[str | None]
    createdAt: Required[str]
    updatedAt: Required[str]
    channel: Required[ListedContactChannelOption1 | None]


class CreatedContactChannelOption1(TypedDict, total=False):
    platform: Required[str]
    platformIdentifier: Required[str]
    displayIdentifier: Required[str | None]
    id: Required[str]


class CreatedContact(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    name: Required[str | None]
    email: Required[str | None]
    company: Required[str | None]
    avatarUrl: Required[str | None]
    tags: Required[list[str]]
    isSubscribed: Required[bool]
    isBlocked: Required[bool]
    lastMessageSentAt: Required[str | None]
    lastMessageReceivedAt: Required[str | None]
    messagesSentCount: Required[int]
    messagesReceivedCount: Required[int]
    customFields: Required[dict[str, JsonValue]]
    notes: Required[str | None]
    createdAt: Required[str]
    updatedAt: Required[str]
    channel: Required[CreatedContactChannelOption1 | None]


class ContactField(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    name: Required[str]
    slug: Required[str]
    type: Required[Literal["text", "number", "date", "boolean", "select"]]
    options: Required[list[str]]
    createdAt: Required[str]


class CustomFieldDeleteJobResultOption1(TypedDict, total=False):
    fieldId: Required[str]
    contactsCleared: Required[float]


class CustomFieldDeleteJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["custom_field_delete"]]
    result: Required[CustomFieldDeleteJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class ContactImportJobResultOption1FailedItem(TypedDict, total=False):
    index: Required[float]
    reason: Required[
        Literal["missing_platform_identifier", "invalid_phone_number", "import_failed"]
    ]


class ContactImportJobResultOption1(TypedDict, total=False):
    total: Required[float]
    created: Required[float]
    skipped: Required[float]
    failed: Required[list[ContactImportJobResultOption1FailedItem]]


class ContactImportJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["contact_import"]]
    result: Required[ContactImportJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class ContactOptOut(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["sms", "imessage"]]
    contact: Required[str]
    optedOutAt: Required[str | None]
    source: Required[str | None]


class ContactWithChannels(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    name: Required[str | None]
    email: Required[str | None]
    company: Required[str | None]
    avatarUrl: Required[str | None]
    tags: Required[list[str]]
    isSubscribed: Required[bool]
    isBlocked: Required[bool]
    lastMessageSentAt: Required[str | None]
    lastMessageReceivedAt: Required[str | None]
    messagesSentCount: Required[int]
    messagesReceivedCount: Required[int]
    customFields: Required[dict[str, JsonValue]]
    notes: Required[str | None]
    createdAt: Required[str]
    updatedAt: Required[str]
    channels: Required[list[ContactChannel]]


class ContactChannel(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    platform: Required[str]
    platformIdentifier: Required[str]
    displayIdentifier: Required[str | None]
    isSubscribed: Required[bool | None]
    conversationId: Required[str | None]
    metadata: Required[dict[str, JsonValue] | None]
    createdAt: Required[str]


class Contact(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    name: Required[str | None]
    email: Required[str | None]
    company: Required[str | None]
    avatarUrl: Required[str | None]
    tags: Required[list[str]]
    isSubscribed: Required[bool]
    isBlocked: Required[bool]
    lastMessageSentAt: Required[str | None]
    lastMessageReceivedAt: Required[str | None]
    messagesSentCount: Required[int]
    messagesReceivedCount: Required[int]
    customFields: Required[dict[str, JsonValue]]
    notes: Required[str | None]
    createdAt: Required[str]
    updatedAt: Required[str]


class Broadcast(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    accountId: Required[str]
    platform: Required[str]
    name: Required[str]
    description: Required[str | None]
    message: Required[dict[str, JsonValue] | None]
    template: Required[dict[str, JsonValue] | None]
    segmentFilters: Required[dict[str, JsonValue] | None]
    status: Required[
        Literal["draft", "scheduled", "sending", "completed", "failed", "cancelled"]
    ]
    scheduledAt: Required[str | None]
    startedAt: Required[str | None]
    completedAt: Required[str | None]
    recipientCount: Required[int]
    sentCount: Required[int]
    deliveredCount: Required[int]
    readCount: Required[int]
    failedCount: Required[int]
    skippedCount: Required[int]
    createdAt: Required[str]
    updatedAt: Required[str]


class CreatedBroadcastRecipientsOption1(TypedDict, total=False):
    added: Required[float]
    skipped: Required[float]


class CreatedBroadcast(TypedDict, total=False):
    broadcast: Required[Broadcast]
    recipients: Required[CreatedBroadcastRecipientsOption1 | None]
    job: Required[BroadcastSendJob | None]


class BroadcastSendJobResult(TypedDict, total=False):
    broadcastId: Required[str]
    recipientCount: Required[float]
    sent: Required[float]
    delivered: Required[float]
    read: Required[float]
    failed: Required[float]
    skipped: Required[float]


class BroadcastSendJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["broadcast_send"]]
    result: Required[BroadcastSendJobResult]
    errors: Required[list[ConnectionErrorOption1]]


class BroadcastRecipient(TypedDict, total=False):
    id: Required[str]
    contactId: Required[str]
    channelId: Required[str]
    platformIdentifier: Required[str]
    contactName: Required[str | None]
    status: Required[
        Literal["pending", "sent", "delivered", "read", "failed", "skipped"]
    ]
    messageId: Required[str | None]
    error: Required[str | None]
    errorCode: Required[int | None]
    errorExplanation: Required[str | None]
    errorTraceId: Required[str | None]
    skipReason: Required[str | None]
    sentAt: Required[str | None]
    deliveredAt: Required[str | None]
    readAt: Required[str | None]


class BroadcastRecipientImportJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["broadcast_recipient_import"]]
    result: Required[CreatedBroadcastRecipientsOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


Call = TypedDict(
    "Call",
    {
        "id": "Required[str]",
        "accountId": "Required[str]",
        "channel": 'Required[Literal["pstn", "whatsapp"]]',
        "direction": 'Required[Literal["inbound", "outbound"]]',
        "status": 'Required[Literal["ringing", "answered", "ended", "failed"]]',
        "from": "Required[str | None]",
        "to": "Required[str | None]",
        "contactId": "str | None",
        "contactName": "str | None",
        "contentNotRetained": "Literal[True]",
    },
    total=False,
)

DialedCall = TypedDict(
    "DialedCall",
    {
        "id": "Required[str]",
        "status": 'Required[Literal["dialing"]]',
        "direction": 'Required[Literal["outbound"]]',
        "from": "Required[str]",
        "to": "Required[str]",
        "forwardTo": "Required[str]",
        "greeting": "Required[str | None]",
        "recordingEnabled": "Required[bool]",
        "transcriptionEnabled": "Required[bool]",
        "transcriptionLanguage": "Required[str]",
    },
    total=False,
)


class CallEstimateBillingIncrementSeconds(TypedDict, total=False):
    first: Required[float]
    next: Required[float]


class CallEstimateRatesMobileOption1NetworksItem(TypedDict, total=False):
    name: Required[str]
    perMinuteUsd: Required[float]
    aboveRateCap: bool


class CallEstimateRatesMobileOption1(TypedDict, total=False):
    origination: Required[str]
    perMinuteUsd: Required[float]
    minPerMinuteUsd: Required[float]
    maxPerMinuteUsd: Required[float]
    networks: Required[list[CallEstimateRatesMobileOption1NetworksItem]]


class CallEstimateRates(TypedDict, total=False):
    mobile: Required[CallEstimateRatesMobileOption1 | None]
    landline: Required[CallEstimateRatesMobileOption1 | None]


class CallEstimateTrunk(TypedDict, total=False):
    id: Required[str | None]
    limitsSource: Required[Literal["trunk", "default"]]
    maxDestinationRateUsd: Required[float | None]
    destinationWhitelisted: Required[bool]
    rateCheck: Required[Literal["under", "partial", "over"]]
    outboundEnabled: Required[bool | None]
    wouldBlock: Required[bool]
    blockReasons: Required[
        list[
            Literal["destination_not_whitelisted", "rate_above_cap", "outbound_paused"]
        ]
    ]


class CallEstimateBreakdown(TypedDict, total=False):
    telnyxCostUSD: Required[float]
    carrierCostUSD: Required[float]
    callControlCostUSD: Required[float]
    recordingCostUSD: Required[float]
    transcriptionCostUSD: Required[float]
    brandedCallUSD: Required[float]
    billableCostUSD: Required[float]
    totalCostUSD: Required[float]


class CallEstimate(TypedDict, total=False):
    via: Required[Literal["trunk", "voice"]]
    destinationCountry: Required[str]
    lineType: Required[str]
    callerId: Required[str | None]
    callerCountry: Required[str | None]
    minutes: Required[float]
    perMinuteUsd: Required[float]
    billingIncrementSeconds: Required[CallEstimateBillingIncrementSeconds]
    rates: Required[CallEstimateRates]
    trunk: CallEstimateTrunk
    breakdown: Required[CallEstimateBreakdown]


class BrowserCallSession(TypedDict, total=False):
    token: Required[str]
    credentialId: Required[str]
    expiresAt: Required[str]
    sdk: Required[Literal["@telnyx/webrtc"]]


BrowserDialedCall = TypedDict(
    "BrowserDialedCall",
    {
        "id": "Required[str]",
        "status": 'Required[Literal["dialing"]]',
        "direction": 'Required[Literal["outbound"]]',
        "from": "Required[str]",
        "to": "Required[str]",
        "recordingEnabled": "Required[bool]",
    },
    total=False,
)


class InboundBrowserSessionOption1(TypedDict, total=False):
    enabled: Required[Literal[False]]


class InboundBrowserSessionOption2(TypedDict, total=False):
    enabled: Required[Literal[True]]
    token: Required[str]
    sdk: Required[Literal["@telnyx/webrtc"]]


class CallPermissionsPermission(TypedDict, total=False):
    status: Required[Literal["temporary", "no_permission", "permanent"]]
    expirationTime: Required[float | None]


class CallPermissionsActionsItemLimitsItem(TypedDict, total=False):
    timePeriod: Required[str]
    maxAllowed: Required[float]
    currentUsage: Required[float]
    limitExpirationTime: Required[float | None]


class CallPermissionsActionsItem(TypedDict, total=False):
    actionName: Required[Literal["send_call_permission_request", "start_call"]]
    canPerformAction: Required[bool]
    limits: Required[list[CallPermissionsActionsItemLimitsItem]]


class CallPermissions(TypedDict, total=False):
    permission: Required[CallPermissionsPermission]
    actions: Required[list[CallPermissionsActionsItem]]


class CallPermissionRequest(TypedDict, total=False):
    messageId: Required[str]


class PlacedWhatsAppCall(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["dialing"]]
    direction: Required[Literal["outbound"]]
    to: Required[str]
    forwardTo: Required[str | None]
    recordingEnabled: Required[bool]


class WhatsAppCallEstimateBreakdown(TypedDict, total=False):
    metaCostUSD: Required[float]
    telnyxCostUSD: Required[float]
    recordingCostUSD: Required[float]
    billableCostUSD: Required[float]
    totalCostUSD: Required[float]


class WhatsAppCallEstimateRates(TypedDict, total=False):
    metaUsdPerMinute: Required[float]
    telnyxUsdPerMinute: Required[float]
    recordingUsdPerMinute: Required[float]


class WhatsAppCallEstimate(TypedDict, total=False):
    destinationCountry: Required[str | None]
    minutes: Required[int]
    perMinuteUsd: Required[float | None]
    breakdown: Required[WhatsAppCallEstimateBreakdown]
    rates: Required[WhatsAppCallEstimateRates]


class ProfileCallLimitsProfileOutboundCallsPerHour(TypedDict, total=False):
    limit: Required[float | None]
    used: Required[float]
    remaining: Required[float | None]
    window: Required[Literal["concurrent", "rolling_hour", "rolling_24h"]]


class ProfileCallLimitsProfile(TypedDict, total=False):
    outboundCallsPerHour: Required[ProfileCallLimitsProfileOutboundCallsPerHour]
    dailyCallSpendUsd: Required[ProfileCallLimitsProfileOutboundCallsPerHour]
    forwardedMinutesPerDay: Required[ProfileCallLimitsProfileOutboundCallsPerHour]


class ProfileCallLimitsTeam(TypedDict, total=False):
    concurrentCalls: Required[ProfileCallLimitsProfileOutboundCallsPerHour]
    dailyCallSpendUsd: Required[ProfileCallLimitsProfileOutboundCallsPerHour]
    dailyForwardSpendUsd: Required[ProfileCallLimitsProfileOutboundCallsPerHour]
    forwardedMinutesPerHour: Required[ProfileCallLimitsProfileOutboundCallsPerHour]


class ProfileCallLimits(TypedDict, total=False):
    profileId: Required[str]
    profile: Required[ProfileCallLimitsProfile]
    team: Required[ProfileCallLimitsTeam]


class CrmContact(TypedDict, total=False):
    id: Required[str]
    objectType: Required[Literal["contact", "lead"]]
    firstName: Required[str | None]
    lastName: Required[str | None]
    email: Required[str | None]
    phone: Required[str | None]
    company: Required[str | None]
    ownerId: Required[str | None]
    createdAt: Required[str | None]
    updatedAt: Required[str | None]
    url: Required[str]
    properties: Required[dict[str, str | float | bool | None]]
    raw: dict[str, JsonValue]


class CrmActivity(TypedDict, total=False):
    id: Required[str]
    objectType: Required[Literal["note", "communication", "task"]]
    contactId: Required[str]
    channel: Required[
        Literal[
            "whatsapp",
            "sms",
            "email",
            "call",
            "meeting",
            "instagram",
            "messenger",
            "telegram",
            "other",
        ]
    ]
    direction: Required[Literal["inbound", "outbound"] | None]
    subject: Required[str | None]
    body: Required[str]
    occurredAt: Required[str]
    url: Required[str]


class CrmDeal(TypedDict, total=False):
    id: Required[str]
    objectType: Required[Literal["deal", "opportunity"]]
    name: Required[str | None]
    stage: Required[str | None]
    amount: Required[float | None]
    currency: Required[str | None]
    closeDate: Required[str | None]
    ownerId: Required[str | None]
    contactIds: Required[list[str]]
    createdAt: Required[str | None]
    updatedAt: Required[str | None]
    url: Required[str]
    properties: Required[dict[str, str | float | bool | None]]
    raw: dict[str, JsonValue]


class CrmOwner(TypedDict, total=False):
    id: Required[str]
    firstName: Required[str | None]
    lastName: Required[str | None]
    name: Required[str | None]
    email: Required[str | None]
    active: Required[bool]
    raw: dict[str, JsonValue]


class RcsContentOption1(TypedDict, total=False):
    type: Required[Literal["text"]]
    text: Required[str]
    suggestions: list[RcsSuggestion]


class RcsContentOption2(TypedDict, total=False):
    type: Required[Literal["media"]]
    media: Required[RcsMedia]
    suggestions: list[RcsSuggestion]


class RcsContentOption3(TypedDict, total=False):
    type: Required[Literal["card"]]
    card: Required[RcsCard]
    orientation: Literal["VERTICAL", "HORIZONTAL"]
    thumbnailAlignment: Literal["LEFT", "RIGHT"]
    suggestions: list[RcsSuggestion]


class RcsContentOption4(TypedDict, total=False):
    type: Required[Literal["carousel"]]
    cards: Required[list[RcsCard]]
    cardWidth: Literal["SMALL", "MEDIUM"]
    suggestions: list[RcsSuggestion]


class RcsSuggestionOption1(TypedDict, total=False):
    type: Required[Literal["reply"]]
    text: Required[str]
    postbackData: str


class RcsSuggestionOption2(TypedDict, total=False):
    type: Required[Literal["dial"]]
    text: Required[str]
    phoneNumber: Required[str]
    postbackData: str


class RcsSuggestionOption3(TypedDict, total=False):
    type: Required[Literal["openUrl"]]
    text: Required[str]
    url: Required[str]
    application: Literal["BROWSER", "WEBVIEW"]
    webviewViewMode: Literal["FULL", "HALF", "TALL"]
    postbackData: str


class RcsSuggestionOption4(TypedDict, total=False):
    type: Required[Literal["viewLocation"]]
    text: Required[str]
    latitude: float
    longitude: float
    query: str
    label: str
    postbackData: str


class RcsSuggestionOption5(TypedDict, total=False):
    type: Required[Literal["shareLocation"]]
    text: Required[str]
    postbackData: str


class RcsSuggestionOption6(TypedDict, total=False):
    type: Required[Literal["calendarEvent"]]
    text: Required[str]
    startTime: Required[str]
    endTime: Required[str]
    title: Required[str]
    description: str
    postbackData: str


class RcsMedia(TypedDict, total=False):
    url: Required[str]
    thumbnailUrl: str
    height: Literal["SHORT", "MEDIUM", "TALL"]


class RcsCard(TypedDict, total=False):
    title: str
    description: str
    media: RcsMedia
    suggestions: list[RcsSuggestion]


class Conversation(TypedDict, total=False):
    id: Required[str | None]
    platformConversationId: Required[str]
    accountId: Required[str]
    accountUsername: Required[str]
    platform: Required[str]
    participantId: str
    participantName: Required[str | None]
    participantPicture: Required[str | None]
    lastMessage: Required[str | None]
    contentNotRetained: Literal[True]
    updatedTime: Required[str]
    status: Required[Literal["active", "archived"]]
    pageId: Required[str | None]
    url: str | None
    unreadCount: float
    adAttribution: JsonValue


class ConversationParticipantMatch(TypedDict, total=False):
    id: Required[str]
    platformConversationId: Required[str]
    accountId: Required[str]
    platform: Required[str]
    participantId: Required[str | None]
    participantName: Required[str | None]
    participantUsername: Required[str | None]
    participantPicture: Required[str | None]
    status: Required[str]
    lastMessage: Required[str | None]
    contentNotRetained: Literal[True]
    lastMessageAt: Required[str | None]
    emailSubject: Required[str | None]


class ConversationDetailParticipantsItem(TypedDict, total=False):
    id: str
    name: str
    username: str


class ConversationDetail(TypedDict, total=False):
    id: Required[str]
    platformConversationId: Required[str]
    accountId: Required[str]
    accountUsername: Required[str]
    pageId: Required[str | None]
    platform: Required[str]
    status: Required[Literal["active", "archived"]]
    participantId: str
    participantName: str | None
    participantUsername: Required[str | None]
    participantPicture: Required[str | None]
    participants: Required[list[ConversationDetailParticipantsItem]]
    lastMessage: str | None
    contentNotRetained: Literal[True]
    lastMessageAt: str | None
    updatedTime: str | None
    instagramProfile: JsonValue
    metadata: dict[str, JsonValue]
    adAttribution: Required[JsonValue]


class UpdatedConversation(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["active", "archived"]]
    updatedAt: Required[str]


class DeletedConversation(TypedDict, total=False):
    id: Required[str]
    deleted: Required[Literal[True]]
    deletedMessages: Required[int]


class MessengerContact(TypedDict, total=False):
    locale: Required[str | None]
    timezone: Required[float | None]
    gender: Required[str | None]


class TypingIndicator(TypedDict, total=False):
    conversationId: Required[str]
    sent: Required[bool]


class ThreadControlChangeControl(TypedDict, total=False):
    owner: Required[Literal["app", "ai_agent", "other"]]
    ownerAppId: str


class ThreadControlChange(TypedDict, total=False):
    conversationId: Required[str]
    control: Required[ThreadControlChangeControl]


class UpdatedMessage(TypedDict, total=False):
    id: Required[str]
    conversationId: Required[str]


class MessageReaction(TypedDict, total=False):
    messageId: Required[str]
    emoji: Required[str]


class DeletedMessageReaction(TypedDict, total=False):
    messageId: Required[str]
    deleted: Required[Literal[True]]


class MessageAttachment(TypedDict, total=False):
    url: Required[str]
    refreshed: Required[bool]


class ConversationLabelChange(TypedDict, total=False):
    conversationId: Required[str]
    labelId: Required[str]
    applied: Required[bool]


class MessageSearchHit(TypedDict, total=False):
    id: Required[str]
    conversationId: Required[str]
    accountId: Required[str]
    platform: Required[str]
    direction: Required[Literal["incoming", "outgoing"]]
    message: Required[str | None]
    senderName: Required[str | None]
    createdAt: Required[str]


class SentMessageAttachmentsItem(TypedDict, total=False):
    type: Required[str]
    url: Required[str]


class SentMessage(TypedDict, total=False):
    conversationId: Required[str]
    platformConversationId: str
    messageId: str
    messageIds: list[str]
    attachments: list[SentMessageAttachmentsItem]
    partialFailure: JsonValue
    warnings: list[JsonValue]


class CreatorCampaignPayTerms(TypedDict, total=False):
    state: Required[Literal["open", "increase_only", "locked"]]
    reason: Required[Literal["closed", "started", "earned", "joined"] | None]


class CreatorCampaign(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    name: Required[str]
    brandName: Required[str]
    status: Required[Literal["draft", "active", "paused", "closed"]]
    type: Required[str]
    currency: Required[str]
    platforms: Required[list[str]]
    economics: Required[dict[str, JsonValue]]
    hasOpenInvite: Required[bool]
    consumedCents: Required[float]
    createdAt: Required[str]
    participantCount: float
    inactiveParticipantCount: float
    pendingParticipantCount: float
    submissionCounts: dict[str, float]
    draftCounts: dict[str, float]
    sampleCounts: dict[str, float]
    payableCents: float
    payTerms: CreatorCampaignPayTerms


class CreatorCampaignInviteLink(TypedDict, total=False):
    inviteUrl: Required[str]


class CreatorCampaignAdjustment(TypedDict, total=False):
    id: Required[str]
    kind: Required[Literal["adjustment"]]
    participantId: Required[str]
    amountCents: Required[float]
    cause: Required[str]
    actor: Required[str]
    createdAt: Required[str]


class CreatorCampaignParticipantCreator(TypedDict, total=False):
    id: Required[str]
    displayName: Required[str]
    avatarUrl: Required[str | None]
    email: Required[str | None]


class CreatorCampaignParticipantAccountsItem(TypedDict, total=False):
    accountId: Required[str]
    verifiedAt: Required[str | None]
    platform: Required[str | None]
    username: Required[str | None]


class CreatorCampaignParticipantBalances(TypedDict, total=False):
    accruing: Required[float]
    owed: Required[float]
    payable: Required[float]
    settling: Required[float]
    settled: Required[float]


class CreatorCampaignParticipantPayout(TypedDict, total=False):
    status: Required[Literal["not_started", "onboarding", "ready", "restricted"]]
    country: Required[str | None]


class CreatorCampaignParticipant(TypedDict, total=False):
    id: Required[str]
    campaignId: Required[str]
    creator: Required[CreatorCampaignParticipantCreator]
    status: Required[
        Literal["invited", "pending", "active", "suspended", "removed", "denied"]
    ]
    joinedAt: Required[str | None]
    accounts: Required[list[CreatorCampaignParticipantAccountsItem]]
    balances: Required[CreatorCampaignParticipantBalances]
    flags: Required[list[JsonValue]]
    submissionCounts: Required[dict[str, float]]
    payout: Required[CreatorCampaignParticipantPayout]


class CreatorCampaignInvitedParticipant(TypedDict, total=False):
    id: Required[str]
    campaignId: Required[str]
    creator: Required[CreatorCampaignParticipantCreator]
    status: Required[
        Literal["invited", "pending", "active", "suspended", "removed", "denied"]
    ]
    joinedAt: Required[str | None]
    accounts: Required[list[CreatorCampaignParticipantAccountsItem]]
    balances: Required[CreatorCampaignParticipantBalances]
    flags: Required[list[JsonValue]]
    submissionCounts: Required[dict[str, float]]
    payout: Required[CreatorCampaignParticipantPayout]
    inviteUrl: Required[str]


class CreatorCampaignParticipantMoveSubmissions(TypedDict, total=False):
    moved: Required[float]
    rejected: Required[float]


class CreatorCampaignParticipantMove(TypedDict, total=False):
    participant: Required[CreatorCampaignParticipant]
    submissions: Required[CreatorCampaignParticipantMoveSubmissions]


class CreatorCampaignSettlement(TypedDict, total=False):
    entryId: Required[str]
    participantId: Required[str]
    amountCents: Required[float]
    externalReference: Required[str | None]
    payableCents: Required[float]
    settledAt: Required[str]


class CreatorCampaignSubmissionCreator(TypedDict, total=False):
    id: Required[str]
    displayName: Required[str]
    avatarUrl: Required[str | None]


class CreatorCampaignSubmissionSamplesItem(TypedDict, total=False):
    syncedAt: Required[str]
    views: Required[float]


class CreatorCampaignSubmission(TypedDict, total=False):
    id: Required[str]
    campaignId: Required[str]
    participantId: Required[str]
    accountId: Required[str]
    platform: Required[str]
    platformPostId: Required[str]
    status: Required[str]
    submittedAt: Required[str]
    hasSparkCode: Required[bool]
    creator: Required[CreatorCampaignSubmissionCreator]
    earnedCents: Required[float]
    releasedCents: Required[float]
    paidOutCents: Required[float]
    samples: list[CreatorCampaignSubmissionSamplesItem]


class CreatorCampaignDraftVersionsItem(TypedDict, total=False):
    id: Required[str]
    campaignId: Required[str]
    participantId: Required[str]
    creator: Required[CreatorCampaignSubmissionCreator]
    chainId: Required[str]
    version: Required[float]
    revisionOf: Required[str | None]
    mediaUrl: Required[str]
    mediaType: Required[str]
    caption: Required[str]
    status: Required[Literal["submitted", "approved", "revision_requested", "rejected"]]
    reviewNote: Required[str | None]
    submittedAt: Required[str]
    submissionId: Required[str | None]


class CreatorCampaignDraft(TypedDict, total=False):
    id: Required[str]
    campaignId: Required[str]
    participantId: Required[str]
    creator: Required[CreatorCampaignSubmissionCreator]
    chainId: Required[str]
    version: Required[float]
    revisionOf: Required[str | None]
    mediaUrl: Required[str]
    mediaType: Required[str]
    caption: Required[str]
    status: Required[Literal["submitted", "approved", "revision_requested", "rejected"]]
    reviewNote: Required[str | None]
    submittedAt: Required[str]
    submissionId: Required[str | None]
    versions: list[CreatorCampaignDraftVersionsItem]


class CreatorCampaignSample(TypedDict, total=False):
    id: Required[str]
    campaignId: Required[str]
    participantId: Required[str]
    creator: Required[CreatorCampaignSubmissionCreator]
    productId: Required[str]
    variantId: Required[str | None]
    productTitle: Required[str]
    status: Required[Literal["pending", "approved", "shipped", "declined"]]


class CreatorCampaignOrder(TypedDict, total=False):
    id: Required[str]
    platformOrderId: Required[str]
    orderNumber: Required[str]
    status: Required[Literal["pending", "matched", "unmatched"]]
    participantId: Required[str | None]
    creatorName: Required[str | None]
    creatorAvatarUrl: Required[str | None]
    matchedBy: Required[str | None]
    discountCode: Required[str | None]
    currency: Required[str]
    salesCents: Required[float]
    refundedCents: Required[float]
    commissionCents: Required[float]
    orderCreatedAt: Required[str]
    approvedAt: Required[str | None]


class CreatorCampaignReferralCode(TypedDict, total=False):
    participantId: Required[str]
    creatorName: Required[str]
    creatorAvatarUrl: Required[str | None]
    code: Required[str | None]
    codeStatus: Required[str | None]
    codeFailureReason: Required[str | None]
    trackingUrl: Required[str | None]


class CreatorCampaignMetricsTotalsSpend(TypedDict, total=False):
    budgetCents: Required[float]
    consumedCents: Required[float]
    settledCents: Required[float]


class CreatorCampaignMetricsTotalsViews(TypedDict, total=False):
    eligible: Required[float]
    total: Required[float]
    paid: Required[float]


CreatorCampaignMetricsTotalsAuthenticityItem = TypedDict(
    "CreatorCampaignMetricsTotalsAuthenticityItem",
    {
        "from": "Required[float]",
        "to": "Required[float]",
        "count": "Required[float]",
    },
    total=False,
)


class CreatorCampaignMetricsTotalsAds(TypedDict, total=False):
    spendCents: Required[float]
    impressions: Required[float]
    clicks: Required[float]
    purchases: Required[float]
    purchaseValueCents: Required[float]
    roas: Required[float | None]
    cpaCents: Required[float | None]
    ctr: Required[float | None]
    ads: Required[float]
    posts: Required[float]


class CreatorCampaignMetricsTotalsOrders(TypedDict, total=False):
    orders: Required[float]
    salesCents: Required[float]
    commissionCents: Required[float]


class CreatorCampaignMetricsTotals(TypedDict, total=False):
    currency: Required[str]
    spend: Required[CreatorCampaignMetricsTotalsSpend]
    views: Required[CreatorCampaignMetricsTotalsViews]
    engagements: Required[float]
    submissions: Required[dict[str, float]]
    authenticity: Required[list[CreatorCampaignMetricsTotalsAuthenticityItem]]
    ads: CreatorCampaignMetricsTotalsAds
    orders: CreatorCampaignMetricsTotalsOrders


class CreatorCampaignMetricsParticipantCreator(TypedDict, total=False):
    id: Required[str]
    displayName: Required[str]


class CreatorCampaignMetricsParticipantAds(TypedDict, total=False):
    spendCents: Required[float]
    impressions: Required[float]
    clicks: Required[float]
    purchases: Required[float]
    purchaseValueCents: Required[float]
    roas: Required[float | None]
    cpaCents: Required[float | None]
    ctr: Required[float | None]
    ads: Required[float]
    posts: Required[float]
    rank: Required[float | None]


class CreatorCampaignMetricsParticipant(TypedDict, total=False):
    participantId: Required[str]
    creator: Required[CreatorCampaignMetricsParticipantCreator]
    earnedCents: Required[float]
    payableCents: Required[float]
    settlingCents: Required[float]
    settledCents: Required[float]
    ads: CreatorCampaignMetricsParticipantAds
    orders: CreatorCampaignMetricsTotalsOrders


class CreatorCampaignMetricsPostAds(TypedDict, total=False):
    spendCents: Required[float]
    impressions: Required[float]
    clicks: Required[float]
    purchases: Required[float]
    purchaseValueCents: Required[float]
    roas: Required[float | None]
    cpaCents: Required[float | None]
    ctr: Required[float | None]
    ads: Required[float]


class CreatorCampaignMetricsPost(TypedDict, total=False):
    submissionId: Required[str]
    participantId: Required[str]
    creator: Required[CreatorCampaignSubmissionCreator]
    platform: Required[str]
    platformPostId: Required[str]
    status: Required[str]
    submittedAt: Required[str]
    viewsEligible: Required[float | None]
    viewsLatest: Required[float | None]
    engagementsLatest: Required[float | None]
    earnedCents: Required[float]
    releasedCents: Required[float]
    ads: CreatorCampaignMetricsPostAds


class CreatorAdsLaunchJobResultOption1ResultsItem(TypedDict, total=False):
    submissionId: Required[str]
    outcome: Required[Literal["launched", "already_launched", "in_progress", "failed"]]
    identity: Required[Literal["brand", "creator"]]
    adId: Required[str | None]
    error: Required[str | None]


class CreatorAdsLaunchJobResultOption1(TypedDict, total=False):
    launched: Required[float]
    alreadyLaunched: Required[float]
    inProgress: Required[float]
    failed: Required[float]
    results: Required[list[CreatorAdsLaunchJobResultOption1ResultsItem]]


class CreatorAdsLaunchJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["creator_ads_launch"]]
    result: Required[CreatorAdsLaunchJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class LedgerEntryDebit(TypedDict, total=False):
    scopeType: Required[str]
    scopeId: Required[str]
    bucket: Required[str]


class LedgerEntry(TypedDict, total=False):
    id: Required[str]
    kind: Required[
        Literal[
            "accrual",
            "approval",
            "hold_release",
            "adjustment",
            "settling",
            "settlement",
            "reversal",
            "topup",
            "transfer",
            "fee",
            "usage",
            "grant",
            "ad_spend",
            "ad_fee",
            "ad_spend_adjust",
        ]
    ]
    amountCents: Required[float]
    holdUntil: Required[str | None]
    releasedByEntryId: Required[str | None]
    reversesEntryId: Required[str | None]
    referenceType: Required[str | None]
    referenceId: Required[str | None]
    cause: Required[str]
    externalReference: Required[str | None]
    actor: Required[str]
    createdAt: Required[str]
    debit: Required[LedgerEntryDebit]
    credit: Required[LedgerEntryDebit]


class LedgerScopeBalances(TypedDict, total=False):
    scopeType: Required[str]
    scopeId: Required[str]
    currency: Required[str]
    balances: Required[dict[str, float]]


class CreatorPayable(TypedDict, total=False):
    participantId: Required[str]
    creator: Required[CreatorCampaignMetricsParticipantCreator]
    payableCents: Required[float]


class PayoutBatchItemsItemCreator(TypedDict, total=False):
    displayName: Required[str]


class PayoutBatchItemsItemTransferOption1(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["pending", "paid", "failed", "reversed"]]
    failureReason: Required[str | None]


class PayoutBatchItemsItem(TypedDict, total=False):
    id: Required[str]
    participantId: Required[str]
    creator: Required[PayoutBatchItemsItemCreator]
    amountCents: Required[float]
    feeCents: Required[float]
    totalCents: Required[float]
    status: Required[Literal["pending", "paid", "failed", "skipped", "refunded"]]
    failureReason: Required[str | None]
    transferId: Required[str | None]
    refundedCents: Required[float | None]
    transfer: Required[PayoutBatchItemsItemTransferOption1 | None]


class PayoutBatch(TypedDict, total=False):
    id: Required[str]
    campaignId: Required[str | None]
    status: Required[str]
    method: Required[Literal["card"]]
    amountCents: Required[float]
    feeCents: Required[float]
    totalCents: Required[float]
    items: Required[list[PayoutBatchItemsItem]]
    paidAt: Required[str | None]
    releasesAt: Required[str | None]
    finishedAt: Required[str | None]
    createdAt: Required[str]


class CardPayment(TypedDict, total=False):
    status: Required[Literal["succeeded", "processing", "requires_action"]]
    clientSecret: Required[str | None]


class PayoutBatchPreview(TypedDict, total=False):
    payoutCount: Required[float]
    amountCents: Required[float]
    feeCents: Required[float]
    taxCents: Required[float]
    totalCents: Required[float]
    taxLabel: Required[str | None]
    reverseCharge: Required[bool]


class BalancePendingReleasesItem(TypedDict, total=False):
    topupId: Required[str]
    amountCents: Required[float]
    availableAt: Required[str]


class BalanceRecentCreditRechargesItem(TypedDict, total=False):
    id: Required[str]
    amountCents: Required[float]
    createdAt: Required[str]


class Balance(TypedDict, total=False):
    availableCents: Required[float]
    balanceBilling: Literal[True]
    promoCents: float
    bonusCents: float
    spendableCents: float
    pendingCents: Required[float]
    pendingReleases: Required[list[BalancePendingReleasesItem]]
    pendingTopupCents: Required[float]
    currency: Required[Literal["usd"]]
    recentTopups: Required[list[BalanceTopUp]]
    recentCreditRecharges: list[BalanceRecentCreditRechargesItem]


class BalanceTopUpPayoutBatchOption1(TypedDict, total=False):
    id: Required[str]
    campaignId: Required[str | None]


class BalanceTopUp(TypedDict, total=False):
    id: Required[str]
    method: Required[Literal["card", "bank_transfer"]]
    purpose: Required[str]
    payoutBatch: Required[BalanceTopUpPayoutBatchOption1 | None]
    feeCoveredByZernio: Required[bool]
    amountCents: Required[float]
    feeCents: Required[float | None]
    taxCents: Required[float]
    chargedCents: Required[float]
    stripeFeeCents: Required[float | None]
    netCents: Required[float | None]
    status: Required[str]
    createdAt: Required[str]
    succeededAt: Required[str | None]
    hasInvoice: Required[bool]
    bonusCents: Required[float | None]


class BalanceTopUpPayment(TypedDict, total=False):
    topupId: Required[str]
    status: Required[Literal["succeeded", "processing", "requires_action"]]
    clientSecret: Required[str | None]
    amountCents: Required[float]
    feeCents: Required[float]
    taxCents: Required[float]
    chargedCents: Required[float]
    totalCents: Required[float]


class BalanceHostedTopUp(TypedDict, total=False):
    topupId: Required[str]
    status: Required[Literal["credited", "paid", "processing", "requires_action"]]
    pageUrl: Required[str | None]


class BalanceTopUpPreview(TypedDict, total=False):
    amountCents: Required[float]
    taxCents: Required[float]
    totalCents: Required[float]
    taxLabel: Required[str | None]
    reverseCharge: Required[bool]
    country: Required[str | None]


class BalanceTopUpInvoice(TypedDict, total=False):
    url: Required[str]
    format: Required[Literal["pdf", "page"]]
    pdfUrl: Required[str | None]
    pageUrl: Required[str | None]
    amountCents: Required[float]
    taxCents: Required[float]
    chargedCents: Required[float]


class BalanceTopUpReceipt(TypedDict, total=False):
    url: Required[str]
    format: Required[Literal["pdf", "page"]]
    invoiceUrl: Required[str | None]
    receiptUrl: Required[str | None]
    amountCents: Required[float]
    feeCents: Required[float | None]
    taxCents: Required[float]
    chargedCents: Required[float]


class BalanceAutoRecharge(TypedDict, total=False):
    enabled: Required[bool]
    belowCents: Required[float]
    toCents: Required[float]
    monthlyLimitCents: Required[float | None]
    alertBelowCents: Required[float | None]
    disabledReason: Required[str | None]
    disabledCause: Required[str | None]
    retryCount: Required[float]
    nextRetryAt: Required[str | None]
    monthRechargedCents: Required[float]


class CreatorPortalLinkRecovery(TypedDict, total=False):
    status: Required[Literal["accepted"]]
    message: Required[str]


class CreatorPortalCampaign(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    brandName: Required[str]
    status: Required[str]


class CreatorPortalParticipant(TypedDict, total=False):
    displayName: Required[str]
    status: Required[str]
    joinedAt: Required[str | None]


class CreatorPortalAccountsItem(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    username: Required[str]
    counts: Required[bool]


class CreatorPortalSubmissionsItem(TypedDict, total=False):
    id: Required[str]
    status: Required[str]


class CreatorPortalPayouts(TypedDict, total=False):
    status: Required[str]


class CreatorPortal(TypedDict, total=False):
    kind: Required[Literal["invite", "participant"]]
    campaign: Required[CreatorPortalCampaign]
    participant: CreatorPortalParticipant
    accounts: list[CreatorPortalAccountsItem]
    submissions: list[CreatorPortalSubmissionsItem]
    payouts: CreatorPortalPayouts


class CreatorPortalJoin(TypedDict, total=False):
    participantToken: Required[str]


class CreatorPortalConnection(TypedDict, total=False):
    authUrl: Required[str]


class CreatorPortalSubmission(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    postId: Required[str]
    url: Required[str | None]
    status: Required[str]
    submittedAt: Required[str]
    earnedCents: Required[float]
    hasSparkCode: Required[bool]


class CreatorPortalSparkCode(TypedDict, total=False):
    id: Required[str]
    hasSparkCode: Required[bool]


class CreatorPortalDraftUpload(TypedDict, total=False):
    uploadUrl: Required[str]
    publicUrl: Required[str]
    expiresIn: Required[float]


class CreatorPortalDraft(TypedDict, total=False):
    id: Required[str]
    chainId: Required[str]
    version: Required[float]
    status: Required[str]
    mediaUrl: Required[str]
    mediaType: Required[Literal["video", "image"]]
    submittedAt: Required[str]


class CreatorPortalSample(TypedDict, total=False):
    id: Required[str]
    productId: Required[str]
    status: Required[str]
    requestedAt: Required[str]


class CreatorPortalPayoutEntry(TypedDict, total=False):
    id: Required[str]
    kind: Required[str]
    amountCents: Required[float]
    fromBucket: Required[str | None]
    toBucket: Required[str | None]
    holdUntil: Required[str | None]
    createdAt: Required[str]


class CreatorPortalPayoutOnboarding(TypedDict, total=False):
    url: Required[str]
    clientSecret: Required[str]


class CreatorPortalPayoutLogin(TypedDict, total=False):
    url: Required[str]


class Webhook(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    url: Required[str]
    events: Required[list[str]]
    isActive: Required[bool]
    hasSecret: Required[bool]
    payloadVersion: Required[float]
    customHeaderNames: Required[list[str]]
    disabledResourceGroups: Required[list[str]]
    profileIds: Required[list[str]]
    accountIds: Required[list[str]]
    lastFiredAt: Required[str | None]
    failureCount: Required[float]
    disabledAt: Required[str | None]
    disabledReason: Required[str | None]


class CreatedWebhook(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    url: Required[str]
    events: Required[list[str]]
    isActive: Required[bool]
    hasSecret: Required[bool]
    payloadVersion: Required[float]
    customHeaderNames: Required[list[str]]
    disabledResourceGroups: Required[list[str]]
    profileIds: Required[list[str]]
    accountIds: Required[list[str]]
    lastFiredAt: Required[str | None]
    failureCount: Required[float]
    disabledAt: Required[str | None]
    disabledReason: Required[str | None]
    secret: Required[str]


class WebhookCredentials(TypedDict, total=False):
    secret: Required[str | None]
    customHeaders: Required[dict[str, str]]


class WebhookTest(TypedDict, total=False):
    webhookId: Required[str]
    event: Required[str]
    delivered: Required[bool]


class TeamWebhookDelivery(TypedDict, total=False):
    id: Required[str]
    eventId: Required[str]
    event: Required[str]
    status: Required[str]
    statusCode: Required[float | None]
    url: Required[str]
    errorMessage: Required[str | None]
    attemptNumber: Required[float]
    responseTimeMs: Required[float | None]
    createdAt: Required[str]
    payload: JsonValue
    responseBody: str | None
    webhookId: Required[str]
    webhookName: Required[str | None]


class WebhookDeliveryStats(TypedDict, total=False):
    webhookId: Required[str]
    deliveries: Required[float]
    failed: Required[float]
    lastDeliveredAt: Required[str | None]


class WebhookDeliveryBucket(TypedDict, total=False):
    startsAt: Required[str]
    deliveries: Required[float]
    failed: Required[float]


class WebhookDeliveryBreakdown(TypedDict, total=False):
    byStatus: Required[dict[str, float]]
    byEvent: Required[dict[str, float]]
    latencyAvgMs: Required[float]
    latencyP95Ms: Required[float]


class LogBucket(TypedDict, total=False):
    startsAt: Required[str]
    logs: Required[float]
    failed: Required[float]


class LogBreakdownTopRoutesItem(TypedDict, total=False):
    route: Required[str]
    logs: Required[float]


class LogBreakdownTopAccountsItem(TypedDict, total=False):
    accountId: Required[str]
    label: Required[str | None]
    logs: Required[float]


class LogBreakdownTopErrorsItem(TypedDict, total=False):
    errorMessage: Required[str]
    logs: Required[float]


class LogBreakdownTopApiKeysItem(TypedDict, total=False):
    apiKeyId: Required[str]
    label: Required[str | None]
    logs: Required[float]


class LogBreakdown(TypedDict, total=False):
    byStatus: Required[dict[str, float]]
    byType: Required[dict[str, float]]
    byPlatform: Required[dict[str, float]]
    byStatusCode: Required[dict[str, float]]
    topRoutes: Required[list[LogBreakdownTopRoutesItem]]
    distinctRoutes: Required[float]
    topAccounts: Required[list[LogBreakdownTopAccountsItem]]
    distinctAccounts: Required[float]
    topErrors: Required[list[LogBreakdownTopErrorsItem]]
    distinctErrors: Required[float]
    topApiKeys: Required[list[LogBreakdownTopApiKeysItem]]
    distinctApiKeys: Required[float]


class VerifiedKeyKeyOption1(TypedDict, total=False):
    id: Required[str]
    permission: Required[Literal["read-write", "read"]]
    scope: Required[Literal["full", "profiles"]]
    profileIds: Required[list[str]]
    disabledResourceGroups: Required[list[str]]


class VerifiedKeyOauthTokenOption1(TypedDict, total=False):
    clientId: Required[str]
    scopes: Required[list[str]]


class VerifiedKeyUser(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    email: Required[str | None]


class VerifiedKeyTeam(TypedDict, total=False):
    ownerId: Required[str]
    plan: Required[str | None]


class VerifiedKeyLimits(TypedDict, total=False):
    requestsPerMinute: Required[int]
    remaining: Required[int | None]
    resetAt: Required[str | None]


class VerifiedKey(TypedDict, total=False):
    apiKeyId: Required[str | None]
    key: Required[VerifiedKeyKeyOption1 | None]
    oauthToken: Required[VerifiedKeyOauthTokenOption1 | None]
    user: Required[VerifiedKeyUser]
    team: Required[VerifiedKeyTeam]
    workspace: Required[ErrorErrorDetailsOption11BusinessesItem | None]
    limits: Required[VerifiedKeyLimits]


class TeamMember(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    email: str
    image: Required[str | None]
    role: Required[
        Literal["owner", "admin", "billing_admin", "member", "viewer", "approver"]
    ]
    isOwner: Required[bool]
    profileAccess: Required[Literal["all", "restricted"]]
    profileIds: Required[list[str]]
    disabledResourceGroups: Required[list[str]]
    createdAt: Required[str | None]
    lastLoginAt: Required[str | None]


class RemovedTeamMemberRemovedUser(TypedDict, total=False):
    id: Required[str]
    name: str | None
    email: str | None


class RemovedTeamMember(TypedDict, total=False):
    message: Required[str]
    removedUser: Required[RemovedTeamMemberRemovedUser]


class TeamMemberRemovalJobResultOption1(TypedDict, total=False):
    userId: Required[str]
    profiles: Required[float]
    socialAccounts: Required[float]
    posts: Required[float]


class TeamMemberRemovalJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["team_member_removal"]]
    result: Required[TeamMemberRemovalJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class LinkInvitation(TypedDict, total=False):
    id: Required[str]
    token: Required[str]
    role: Required[str]
    scope: Required[Literal["all", "profiles"]]
    invitedProfileIds: Required[list[str]]
    disabledResourceGroups: Required[list[str]]
    inviteeEmail: str
    expiresAt: Required[str]
    createdAt: Required[str]
    inviteUrl: Required[str]
    emailSent: Required[Literal[False]]


class EmailedInvitationsResultsItem(TypedDict, total=False):
    email: Required[str]
    status: Required[Literal["sent", "created_no_email", "duplicate", "failed"]]
    tokenId: str
    inviteUrl: str
    error: str


class EmailedInvitationsSummary(TypedDict, total=False):
    requested: Required[float]
    sent: Required[float]
    createdWithoutEmail: Required[float]
    duplicates: Required[float]
    failed: Required[float]


class EmailedInvitations(TypedDict, total=False):
    results: Required[list[EmailedInvitationsResultsItem]]
    summary: Required[EmailedInvitationsSummary]


class ResentInvitation(TypedDict, total=False):
    id: Required[str]
    expiresAt: Required[str]
    inviteUrl: Required[str]
    inviteeEmail: str
    emailResent: Required[bool]


class TeamAuditEntryActorOption1(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    image: Required[str | None]


class TeamAuditEntry(TypedDict, total=False):
    id: Required[str]
    action: Required[str]
    actor: Required[TeamAuditEntryActorOption1 | None]
    target: Required[TeamAuditEntryActorOption1 | None]
    payload: Required[dict[str, JsonValue]]
    createdAt: Required[str]


class ApiKey(TypedDict, total=False):
    id: Required[str]
    userId: Required[str]
    workspaceId: Required[str | None]
    name: Required[str]
    keyPreview: Required[str | None]
    isActive: Required[bool]
    scope: Required[Literal["full", "profiles"] | None]
    profileIds: Required[list[str]]
    permission: Required[Literal["read-write", "read"] | None]
    disabledResourceGroups: Required[list[str]]
    lastUsedAt: Required[str | None]
    expiresAt: Required[str | None]
    createdAt: Required[str | None]


class CreatedApiKey(TypedDict, total=False):
    id: Required[str]
    userId: Required[str]
    workspaceId: Required[str | None]
    name: Required[str]
    keyPreview: Required[str | None]
    isActive: Required[bool]
    scope: Required[Literal["full", "profiles"] | None]
    profileIds: Required[list[str]]
    permission: Required[Literal["read-write", "read"] | None]
    disabledResourceGroups: Required[list[str]]
    lastUsedAt: Required[str | None]
    expiresAt: Required[str | None]
    createdAt: Required[str | None]
    key: Required[str]


class UsageLimits(TypedDict, total=False):
    uploadsPerPeriod: Required[int | None]
    profiles: Required[int | None]


class UsageCurrentPeriod(TypedDict, total=False):
    messages: Required[int]
    automationRuns: Required[int]
    websiteEvents: Required[int]
    xSpend: Required[Money]


class Usage(TypedDict, total=False):
    planName: Required[str]
    usageBased: Required[bool]
    limits: Required[UsageLimits]
    connectedAccounts: Required[int]
    liveAds: Required[int]
    currentPeriod: Required[UsageCurrentPeriod]
    xSpendLimit: Required[Money | None]


class Money(TypedDict, total=False):
    amountMinor: Required[float]
    currency: Required[str]


class CallUsageTotals(TypedDict, total=False):
    calls: Required[int]
    answered: Required[int]
    minutes: Required[float]
    billableCost: Required[Money]
    metaCost: Required[Money]
    brandedCalls: Required[int]
    brandedCallCost: Required[Money]


class CallUsageGroupsItem(TypedDict, total=False):
    calls: Required[int]
    answered: Required[int]
    minutes: Required[float]
    billableCost: Required[Money]
    metaCost: Required[Money]
    brandedCalls: Required[int]
    brandedCallCost: Required[Money]
    key: Required[str]


class CallUsage(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]
    profileId: Required[str | None]
    groupBy: Required[Literal["day", "number", "channel", "profile"] | None]
    totals: Required[CallUsageTotals]
    groups: Required[list[CallUsageGroupsItem]]


class MessageUsageTotals(TypedDict, total=False):
    sent: Required[int]
    received: Required[int]
    total: Required[int]


class MessageUsageGroupsItem(TypedDict, total=False):
    sent: Required[int]
    received: Required[int]
    total: Required[int]
    key: Required[str]


class MessageUsage(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]
    profileId: Required[str | None]
    groupBy: Required[Literal["day", "number", "profile"] | None]
    totals: Required[MessageUsageTotals]
    groups: Required[list[MessageUsageGroupsItem]]


class BillingPlan(TypedDict, total=False):
    name: Required[str]
    usageBased: Required[bool]
    paid: Required[bool]


class BillingPeriod(TypedDict, total=False):
    start: Required[str | None]
    end: Required[str | None]
    anchorDay: Required[int]


class BillingBalanceOption1(TypedDict, total=False):
    accruedThisPeriod: Required[Money]
    creditsRemaining: Required[Money]


class BillingCaps(TypedDict, total=False):
    xSpendUsed: Required[Money]
    xSpendLimit: Required[Money | None]


class BillingStatus(TypedDict, total=False):
    hasAccess: Required[bool]
    suspended: Required[bool]
    suspendedAt: Required[str | None]
    suspensionReason: Required[str | None]
    openInvoiceUrl: Required[str | None]
    declineReason: Required[str | None]
    autoUpgradeEnabled: Required[bool]


class BillingPlanLimitsOption1(TypedDict, total=False):
    uploads: Required[int]
    profiles: Required[int]


class Billing(TypedDict, total=False):
    billingSystem: Required[Literal["metronome", "stripe", "shopify"]]
    plan: Required[BillingPlan]
    shopifyShopDomain: Required[str | None]
    period: Required[BillingPeriod]
    balance: Required[BillingBalanceOption1 | None]
    caps: Required[BillingCaps]
    status: Required[BillingStatus]
    planLimits: Required[BillingPlanLimitsOption1 | None]


class XPricingTiersItem(TypedDict, total=False):
    tier: Required[str]
    pricePerCallUsd: Required[float]
    operationCount: Required[float]


class XPricingOperationsItemTriggeredByItem(TypedDict, total=False):
    method: Required[str]
    metering: Required[str]


class XPricingOperationsItem(TypedDict, total=False):
    operation: Required[str]
    eventType: Required[str]
    displayName: Required[str]
    pricePerCallUsd: Required[float]
    pricePerCallCents: Required[float]
    tier: Required[str]
    triggeredBy: Required[list[XPricingOperationsItemTriggeredByItem]]


class XPricing(TypedDict, total=False):
    currency: Required[Literal["USD"]]
    markup: Required[Literal["0%"]]
    source: Required[str]
    lastVerified: Required[str]
    tiers: Required[list[XPricingTiersItem]]
    operations: Required[list[XPricingOperationsItem]]


class BillingInvoiceCardOption1(TypedDict, total=False):
    brand: Required[str]
    last4: Required[str | None]


class BillingInvoice(TypedDict, total=False):
    id: Required[str]
    number: Required[str | None]
    kind: Required[
        Literal["bill", "usage", "topup", "auto_recharge", "payout", "other"]
    ]
    label: Required[str]
    status: Required[Literal["paid", "open", "uncollectible"]]
    failed: Required[bool]
    amountCents: Required[float]
    accountsCents: Required[float | None]
    createdAt: Required[str]
    topupId: Required[str | None]
    bonusCents: Required[float | None]
    card: Required[BillingInvoiceCardOption1 | None]
    pdfUrl: Required[str | None]
    pageUrl: Required[str | None]
    hasReceipt: Required[bool]


class BillingInvoiceReceipt(TypedDict, total=False):
    url: Required[str]
    format: Required[Literal["pdf", "page"]]
    invoiceUrl: Required[str | None]
    receiptUrl: Required[str | None]
    amountCents: Required[float]
    taxCents: Required[float]
    chargedCents: Required[float]


class Feedback(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["received"]]
    duplicate: Required[bool]


class ConnectedApp(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    logoUri: Required[str | None]
    redirectHost: Required[str | None]
    scopes: Required[list[str]]
    authorizedAt: Required[str | None]
    lastUsedAt: Required[str | None]
    tokenCount: Required[float]
    workspaces: list[ErrorErrorDetailsOption11BusinessesItem]


class RevokedConnectedApp(TypedDict, total=False):
    id: Required[str]
    deleted: Required[Literal[True]]
    revokedTokens: Required[float]
    invalidatedCodes: Required[float]


class SupportRunDiagnosisOption1(TypedDict, total=False):
    category: Required[
        Literal[
            "account_connection",
            "content_rejected",
            "rate_limited",
            "platform_issue",
            "zernio_issue",
            "billing",
            "configuration",
            "how_to",
            "other",
        ]
    ]
    cause: Required[str | None]
    fixSteps: Required[list[str]]
    docsLinks: Required[list[str]]
    whoMustAct: Required[
        Literal["integrator", "end_user", "zernio", "platform", "none"]
    ]


class SupportRunUsage(TypedDict, total=False):
    inputTokens: Required[float]
    outputTokens: Required[float]
    cacheReadTokens: Required[float]
    cacheWriteTokens: Required[float]


class SupportRunSupportTicketOption1(TypedDict, total=False):
    openedAt: Required[str]


class SupportRun(TypedDict, total=False):
    threadId: Required[str]
    status: Required[Literal["queued", "running", "completed", "needs_human", "failed"]]
    stopReason: Required[
        Literal[
            "answered",
            "human_review",
            "cost_cap",
            "deadline",
            "max_iterations",
            "error",
            "expired",
        ]
        | None
    ]
    question: Required[str | None]
    answer: Required[str | None]
    diagnosis: Required[SupportRunDiagnosisOption1 | None]
    usage: Required[SupportRunUsage]
    costUsd: Required[float]
    maxCostUsd: Required[float]
    createdAt: Required[str]
    startedAt: Required[str | None]
    finishedAt: Required[str | None]
    supportTicket: Required[SupportRunSupportTicketOption1 | None]
    pollAfterSeconds: float
    id: Required[str]


class StartedSupportRunJobResultOption1(TypedDict, total=False):
    runId: Required[str]
    threadId: Required[str]


class StartedSupportRunJobRun(TypedDict, total=False):
    id: Required[str]
    threadId: Required[str]


class StartedSupportRunJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["support_run"]]
    result: Required[StartedSupportRunJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]
    run: Required[StartedSupportRunJobRun]


class CreatedVerification(TypedDict, total=False):
    id: Required[str]
    status: Required[
        Literal[
            "pending",
            "approved",
            "expired",
            "max_attempts_reached",
            "canceled",
            "delivery_failed",
        ]
    ]
    channel: Required[Literal["sms", "whatsapp"]]
    to: Required[str]
    expiresAt: Required[str]
    attempts: Required[float]
    maxAttempts: Required[float]
    sendCount: Required[float]
    lastSentAt: Required[str | None]
    deliveryStatus: Required[Literal["delivered", "read", "failed"] | None]
    deliveryErrorCode: Required[float | None]
    createdAt: Required[str]
    resend: Required[bool]


class Verification(TypedDict, total=False):
    id: Required[str]
    status: Required[
        Literal[
            "pending",
            "approved",
            "expired",
            "max_attempts_reached",
            "canceled",
            "delivery_failed",
        ]
    ]
    channel: Required[Literal["sms", "whatsapp"]]
    to: Required[str]
    expiresAt: Required[str]
    attempts: Required[float]
    maxAttempts: Required[float]
    sendCount: Required[float]
    lastSentAt: Required[str | None]
    deliveryStatus: Required[Literal["delivered", "read", "failed"] | None]
    deliveryErrorCode: Required[float | None]
    createdAt: Required[str]


class VerificationCheck(TypedDict, total=False):
    id: Required[str]
    status: Required[
        Literal[
            "pending",
            "approved",
            "expired",
            "max_attempts_reached",
            "canceled",
            "delivery_failed",
        ]
    ]
    channel: Required[Literal["sms", "whatsapp"]]
    to: Required[str]
    expiresAt: Required[str]
    attempts: Required[float]
    maxAttempts: Required[float]
    sendCount: Required[float]
    lastSentAt: Required[str | None]
    deliveryStatus: Required[Literal["delivered", "read", "failed"] | None]
    deliveryErrorCode: Required[float | None]
    createdAt: Required[str]
    valid: Required[bool]


class WorkspaceBilling(TypedDict, total=False):
    setUp: Required[bool]
    setupUrl: Required[str | None]


class Workspace(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    personal: Required[bool]
    role: Required[
        Literal["owner", "admin", "billing_admin", "member", "viewer", "approver"]
    ]
    createdAt: Required[str]
    deletionScheduledAt: Required[str | None]
    billing: WorkspaceBilling


class MediaItem(TypedDict, total=False):
    type: Literal["image", "video", "gif", "document"]
    url: Required[str]
    filename: str
    size: float
    mimeType: str
    width: float
    height: float
    title: str
    altText: str
    duration: float
    thumbnail: str


class TiktokDestination(TypedDict, total=False):
    platform: Required[Literal["tiktok"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: TikTokPlatformOptions


class TikTokPlatformOptionsMusicSoundInfo(TypedDict, total=False):
    musicSoundId: Required[str]
    musicSoundVolume: int
    musicSoundStart: int
    musicSoundEnd: int


class TikTokPlatformOptions(TypedDict, total=False):
    draft: bool
    privacyLevel: str
    allowComment: bool
    allowDuet: bool
    allowStitch: bool
    commercialContentType: Literal["none", "brand_organic", "brand_content"]
    brandPartnerPromote: bool
    isBrandOrganicPost: bool
    contentPreviewConfirmed: bool
    expressConsentGiven: bool
    videoCoverTimestampMs: int
    thumbnailUrl: str
    photoCoverIndex: int
    autoAddMusic: bool
    musicSoundInfo: TikTokPlatformOptionsMusicSoundInfo
    videoOriginalSoundVolume: int
    videoMadeWithAi: bool
    locationId: str
    locationName: str
    isAdsOnly: bool
    description: str


class InstagramDestination(TypedDict, total=False):
    platform: Required[Literal["instagram"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: InstagramPlatformOptions


class InstagramPlatformOptionsTrialParams(TypedDict, total=False):
    graduationStrategy: Literal["MANUAL", "SS_PERFORMANCE"]


class InstagramPlatformOptionsUserTagsItem(TypedDict, total=False):
    username: Required[str]
    x: float
    y: float
    mediaIndex: int


class InstagramPlatformOptionsProductTagsItem(TypedDict, total=False):
    productId: Required[str]
    x: float
    y: float
    mediaIndex: int


class InstagramPlatformOptionsAudioConfiguration(TypedDict, total=False):
    audioId: Required[str]
    audioVolume: int
    videoVolume: int


class InstagramPlatformOptions(TypedDict, total=False):
    contentType: Literal["story"]
    shareToFeed: bool
    collaborators: list[str]
    firstComment: str
    trialParams: InstagramPlatformOptionsTrialParams
    userTags: list[InstagramPlatformOptionsUserTagsItem]
    productTags: list[InstagramPlatformOptionsProductTagsItem]
    audioName: str
    audioConfiguration: InstagramPlatformOptionsAudioConfiguration
    muteAudio: bool
    thumbOffset: int
    thumbnailUrl: str
    isAiGenerated: bool
    isPaidPartnership: bool
    brandedContentSponsors: list[str]
    commentsEnabled: bool
    locationId: str


class FacebookDestination(TypedDict, total=False):
    platform: Required[Literal["facebook"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: FacebookPlatformOptions


class FacebookPlatformOptionsCarouselCardsItem(TypedDict, total=False):
    link: Required[str]
    name: str
    description: str


class FacebookPlatformOptions(TypedDict, total=False):
    contentType: Literal["story", "reel"]
    title: str
    firstComment: str
    isAiGenerated: bool
    pageId: str
    albumId: str
    geoRestriction: GeoRestriction
    collaborators: list[str]
    draft: bool
    carouselCards: list[FacebookPlatformOptionsCarouselCardsItem]
    carouselLink: str
    textFormatPresetId: str


class GeoRestriction(TypedDict, total=False):
    countries: Required[list[str]]


class YoutubeDestination(TypedDict, total=False):
    platform: Required[Literal["youtube"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: YouTubePlatformOptions


class YouTubePlatformOptions(TypedDict, total=False):
    title: str
    visibility: Literal["public", "private", "unlisted"]
    madeForKids: bool
    firstComment: str
    containsSyntheticMedia: bool
    notifySubscribers: bool
    categoryId: str
    playlistId: str
    tags: list[str]
    thumbnailUrl: str
    defaultLanguage: str
    defaultAudioLanguage: str


class LinkedinDestination(TypedDict, total=False):
    platform: Required[Literal["linkedin"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: LinkedInPlatformOptions


class LinkedInPlatformOptionsAudienceInterfaceLocalesItem(TypedDict, total=False):
    language: Required[str]
    country: Required[str]


class LinkedInPlatformOptionsAudience(TypedDict, total=False):
    countries: list[str]
    geoLocations: list[str]
    interfaceLocales: list[LinkedInPlatformOptionsAudienceInterfaceLocalesItem]
    industries: list[str]
    jobFunctions: list[str]
    seniorities: list[str]
    staffCountRanges: list[
        Literal[
            "SIZE_1",
            "SIZE_2_TO_10",
            "SIZE_11_TO_50",
            "SIZE_51_TO_200",
            "SIZE_201_TO_500",
            "SIZE_501_TO_1000",
            "SIZE_1001_TO_5000",
            "SIZE_5001_TO_10000",
            "SIZE_10001_OR_MORE",
        ]
    ]
    degrees: list[str]
    fieldsOfStudy: list[str]
    organizations: list[str]


class LinkedInPlatformOptionsPoll(TypedDict, total=False):
    question: Required[str]
    options: Required[list[str]]
    duration: Literal["ONE_DAY", "THREE_DAYS", "SEVEN_DAYS", "FOURTEEN_DAYS"]


class LinkedInPlatformOptions(TypedDict, total=False):
    documentTitle: str
    organizationUrn: str
    firstComment: str
    disableLinkPreview: bool
    audience: LinkedInPlatformOptionsAudience
    reshareUrl: str
    geoRestriction: GeoRestriction
    poll: LinkedInPlatformOptionsPoll


class TwitterDestination(TypedDict, total=False):
    platform: Required[Literal["twitter"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: TwitterPlatformOptions


class TwitterPlatformOptionsArticleContentStateBlocksItemDataCashtagsItem(
    TypedDict, total=False
):
    from_index: Required[int]
    to_index: Required[int]
    text: Required[str]


class TwitterPlatformOptionsArticleContentStateBlocksItemData(TypedDict, total=False):
    cashtags: list[TwitterPlatformOptionsArticleContentStateBlocksItemDataCashtagsItem]
    hashtags: list[TwitterPlatformOptionsArticleContentStateBlocksItemDataCashtagsItem]
    mentions: list[TwitterPlatformOptionsArticleContentStateBlocksItemDataCashtagsItem]
    urls: list[TwitterPlatformOptionsArticleContentStateBlocksItemDataCashtagsItem]


class TwitterPlatformOptionsArticleContentStateBlocksItemInlineStyleRangesItem(
    TypedDict, total=False
):
    offset: Required[int]
    length: Required[int]
    style: Required[Literal["bold", "italic", "strikethrough"]]


class TwitterPlatformOptionsArticleContentStateBlocksItemEntityRangesItem(
    TypedDict, total=False
):
    key: Required[int]
    offset: Required[int]
    length: Required[int]


class TwitterPlatformOptionsArticleContentStateBlocksItem(TypedDict, total=False):
    type: Required[
        Literal[
            "unstyled",
            "header-one",
            "header-two",
            "header-three",
            "unordered-list-item",
            "ordered-list-item",
            "blockquote",
            "atomic",
        ]
    ]
    text: Required[str]
    key: str
    data: TwitterPlatformOptionsArticleContentStateBlocksItemData
    inline_style_ranges: list[
        TwitterPlatformOptionsArticleContentStateBlocksItemInlineStyleRangesItem
    ]
    entity_ranges: list[
        TwitterPlatformOptionsArticleContentStateBlocksItemEntityRangesItem
    ]


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption1Data(
    TypedDict, total=False
):
    post_id: Required[str]


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption1(
    TypedDict, total=False
):
    type: Required[Literal["post"]]
    mutability: Required[Literal["immutable", "mutable", "segmented"]]
    data: Required[
        TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption1Data
    ]


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data(
    TypedDict, total=False
):
    url: Required[str]


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2(
    TypedDict, total=False
):
    type: Required[Literal["link"]]
    mutability: Required[Literal["immutable", "mutable", "segmented"]]
    data: Required[
        TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
    ]


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption3Data(
    TypedDict, total=False
):
    url: Required[str]
    caption: str
    altText: str


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption3(
    TypedDict, total=False
):
    type: Required[Literal["image"]]
    mutability: Required[Literal["immutable", "mutable", "segmented"]]
    data: Required[
        TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption3Data
    ]


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption4Data(
    TypedDict, total=False
):
    entity_key: Required[str]


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption4(
    TypedDict, total=False
):
    type: Required[Literal["emoji"]]
    mutability: Required[Literal["immutable", "mutable", "segmented"]]
    data: Required[
        TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption4Data
    ]


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption5Data(
    TypedDict, total=False
):
    markdown: Required[str]


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption5(
    TypedDict, total=False
):
    type: Required[Literal["markdown"]]
    mutability: Required[Literal["immutable", "mutable", "segmented"]]
    data: Required[
        TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption5Data
    ]


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption6(
    TypedDict, total=False
):
    type: Required[Literal["divider"]]
    mutability: Required[Literal["immutable", "mutable", "segmented"]]
    data: Required[dict[str, JsonValue]]


class TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption7(
    TypedDict, total=False
):
    type: Required[Literal["latex"]]
    mutability: Required[Literal["immutable", "mutable", "segmented"]]
    data: Required[dict[str, JsonValue]]


class TwitterPlatformOptionsArticleContentStateEntitiesItem(TypedDict, total=False):
    key: Required[str]
    value: Required[
        TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption1
        | TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2
        | TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption3
        | TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption4
        | TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption5
        | TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption6
        | TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption7
    ]


class TwitterPlatformOptionsArticleContentState(TypedDict, total=False):
    blocks: Required[list[TwitterPlatformOptionsArticleContentStateBlocksItem]]
    entities: Required[list[TwitterPlatformOptionsArticleContentStateEntitiesItem]]


class TwitterPlatformOptionsArticleCover(TypedDict, total=False):
    url: Required[str]
    altText: str


class TwitterPlatformOptionsArticle(TypedDict, total=False):
    title: Required[str]
    content_state: Required[TwitterPlatformOptionsArticleContentState]
    mode: Literal["publish", "draft"]
    cover: TwitterPlatformOptionsArticleCover


class TwitterPlatformOptionsThreadItemsItem(TypedDict, total=False):
    content: str
    mediaItems: list[MediaItem]


class TwitterPlatformOptionsPoll(TypedDict, total=False):
    options: Required[list[str]]
    durationMinutes: Required[int]


class TwitterPlatformOptionsSensitiveMedia(TypedDict, total=False):
    adultContent: bool
    graphicViolence: bool
    other: bool


class TwitterPlatformOptions(TypedDict, total=False):
    article: TwitterPlatformOptionsArticle
    replyToTweetId: str
    quoteTweetId: str
    replySettings: Literal["following", "mentionedUsers", "subscribers", "verified"]
    threadItems: list[TwitterPlatformOptionsThreadItemsItem]
    poll: TwitterPlatformOptionsPoll
    longVideo: bool
    geoRestriction: GeoRestriction
    paidPartnership: bool
    madeWithAi: bool
    sensitiveMedia: TwitterPlatformOptionsSensitiveMedia
    mediaTaggedUsers: list[str]


class ThreadsDestination(TypedDict, total=False):
    platform: Required[Literal["threads"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: ThreadsPlatformOptions


class ThreadsPlatformOptions(TypedDict, total=False):
    topicTag: str
    firstComment: str
    isAiGenerated: bool
    threadItems: list[TwitterPlatformOptionsThreadItemsItem]


class PinterestDestination(TypedDict, total=False):
    platform: Required[Literal["pinterest"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: PinterestPlatformOptions


class PinterestPlatformOptions(TypedDict, total=False):
    title: str
    boardId: str
    boardSectionId: str
    link: str
    thumbnailUrl: str
    coverImageKeyFrameTime: int
    isAiGenerated: bool


class BlueskyDestination(TypedDict, total=False):
    platform: Required[Literal["bluesky"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: BlueskyPlatformOptions


class BlueskyPlatformOptions(TypedDict, total=False):
    langs: list[str]
    threadItems: list[TwitterPlatformOptionsThreadItemsItem]


class GooglebusinessDestination(TypedDict, total=False):
    platform: Required[Literal["googlebusiness"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: GoogleBusinessPlatformOptions


class GoogleBusinessPlatformOptionsCallToAction(TypedDict, total=False):
    type: Required[Literal["LEARN_MORE", "BOOK", "ORDER", "SHOP", "SIGN_UP", "CALL"]]
    url: str


class GoogleBusinessPlatformOptionsEventScheduleStartDateOption2(
    TypedDict, total=False
):
    year: Required[int]
    month: Required[int]
    day: Required[int]


class GoogleBusinessPlatformOptionsEventScheduleStartTimeOption2(
    TypedDict, total=False
):
    hours: Required[int]
    minutes: int
    seconds: int
    nanos: int


class GoogleBusinessPlatformOptionsEventSchedule(TypedDict, total=False):
    startDate: Required[
        str | GoogleBusinessPlatformOptionsEventScheduleStartDateOption2
    ]
    startTime: str | GoogleBusinessPlatformOptionsEventScheduleStartTimeOption2
    endDate: Required[str | GoogleBusinessPlatformOptionsEventScheduleStartDateOption2]
    endTime: str | GoogleBusinessPlatformOptionsEventScheduleStartTimeOption2


class GoogleBusinessPlatformOptionsEvent(TypedDict, total=False):
    title: Required[str]
    schedule: Required[GoogleBusinessPlatformOptionsEventSchedule]


class GoogleBusinessPlatformOptionsOffer(TypedDict, total=False):
    redeemOnlineUrl: str
    termsConditions: str
    couponCode: str


class GoogleBusinessPlatformOptions(TypedDict, total=False):
    locationId: str
    languageCode: str
    topicType: Literal["STANDARD", "EVENT", "OFFER", "ALERT"]
    callToAction: GoogleBusinessPlatformOptionsCallToAction
    event: GoogleBusinessPlatformOptionsEvent
    offer: GoogleBusinessPlatformOptionsOffer


class TelegramDestination(TypedDict, total=False):
    platform: Required[Literal["telegram"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: TelegramPlatformOptions


class TelegramPlatformOptions(TypedDict, total=False):
    parseMode: Literal["HTML", "Markdown", "MarkdownV2"]
    disableWebPagePreview: bool
    disableNotification: bool
    protectContent: bool
    messageThreadId: int


class SnapchatDestination(TypedDict, total=False):
    platform: Required[Literal["snapchat"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: SnapchatPlatformOptions


class SnapchatPlatformOptions(TypedDict, total=False):
    contentType: Literal["story", "saved_story", "spotlight"]


class WhatsappDestination(TypedDict, total=False):
    platform: Required[Literal["whatsapp"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: WhatsAppPlatformOptions


class DiscordDestination(TypedDict, total=False):
    platform: Required[Literal["discord"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: DiscordPlatformOptions


class DiscordPlatformOptionsEmbedsItemFooter(TypedDict, total=False):
    text: Required[str]
    iconUrl: str


class DiscordPlatformOptionsEmbedsItemAuthor(TypedDict, total=False):
    name: Required[str]
    url: str
    iconUrl: str


class DiscordPlatformOptionsEmbedsItemFieldsItem(TypedDict, total=False):
    name: Required[str]
    value: Required[str]
    inline: bool


class DiscordPlatformOptionsEmbedsItem(TypedDict, total=False):
    title: str
    description: str
    url: str
    timestamp: str
    color: int
    image: TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
    thumbnail: TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
    footer: DiscordPlatformOptionsEmbedsItemFooter
    author: DiscordPlatformOptionsEmbedsItemAuthor
    fields: list[DiscordPlatformOptionsEmbedsItemFieldsItem]


class DiscordPlatformOptionsPollQuestion(TypedDict, total=False):
    text: Required[str]


class DiscordPlatformOptionsPollAnswersItemPollMediaEmoji(TypedDict, total=False):
    id: str
    name: str


class DiscordPlatformOptionsPollAnswersItemPollMedia(TypedDict, total=False):
    text: str
    emoji: DiscordPlatformOptionsPollAnswersItemPollMediaEmoji


class DiscordPlatformOptionsPollAnswersItem(TypedDict, total=False):
    pollMedia: Required[DiscordPlatformOptionsPollAnswersItemPollMedia]


class DiscordPlatformOptionsPoll(TypedDict, total=False):
    question: Required[DiscordPlatformOptionsPollQuestion]
    answers: Required[list[DiscordPlatformOptionsPollAnswersItem]]
    duration: int
    allowMultiselect: bool
    layoutType: int


class DiscordPlatformOptionsThreadFromMessage(TypedDict, total=False):
    name: Required[str]
    autoArchiveDuration: Literal[60] | Literal[1440] | Literal[4320] | Literal[10080]
    rateLimitPerUser: int


class DiscordPlatformOptions(TypedDict, total=False):
    embeds: list[DiscordPlatformOptionsEmbedsItem]
    poll: DiscordPlatformOptionsPoll
    crosspost: bool
    forumThreadName: str
    forumAppliedTags: list[str]
    threadFromMessage: DiscordPlatformOptionsThreadFromMessage
    tts: bool
    webhookUsername: str
    webhookAvatarUrl: str


class SlackDestination(TypedDict, total=False):
    platform: Required[Literal["slack"]]
    accountId: Required[str]
    customContent: str
    customMedia: list[MediaItem]
    scheduledFor: DestinationScheduledFor
    platformOptions: SlackPlatformOptions


class SlackPlatformOptions(TypedDict, total=False):
    threadTs: str
    unfurlLinks: bool
    unfurlMedia: bool
    username: str
    iconUrl: str


class TwitterPostEdit(TypedDict, total=False):
    platform: Required[Literal["twitter"]]
    accountId: str
    content: Required[str]


class DiscordPostEdit(TypedDict, total=False):
    platform: Required[Literal["discord"]]
    accountId: str
    content: Required[str]


class RedditPostEdit(TypedDict, total=False):
    platform: Required[Literal["reddit"]]
    accountId: str
    content: Required[str]


class LinkedinPostEdit(TypedDict, total=False):
    platform: Required[Literal["linkedin"]]
    accountId: str
    content: Required[str]


class TelegramPostEdit(TypedDict, total=False):
    platform: Required[Literal["telegram"]]
    accountId: str
    content: Required[str]


class PinterestPostEdit(TypedDict, total=False):
    platform: Required[Literal["pinterest"]]
    accountId: str
    content: Required[str]


class GooglebusinessPostEdit(TypedDict, total=False):
    platform: Required[Literal["googlebusiness"]]
    accountId: str
    content: Required[str]


class SlackPostEdit(TypedDict, total=False):
    platform: Required[Literal["slack"]]
    accountId: str
    content: Required[str]


class YoutubePostEdit(TypedDict, total=False):
    platform: Required[Literal["youtube"]]
    accountId: str
    content: str
    platformOptions: YouTubePostEditOptions


class FacebookPostEdit(TypedDict, total=False):
    platform: Required[Literal["facebook"]]
    accountId: str
    content: str
    platformOptions: FacebookPostEditOptions


class FacebookPostEditOptions(TypedDict, total=False):
    thumbnailUrl: Required[str]


class PostRecyclingUpdate(TypedDict, total=False):
    enabled: bool
    gap: int
    gapFreq: Literal["week", "month"]
    startDate: str
    expireCount: int | None
    expireDate: str | None
    contentVariations: list[str]


class PostImportJobRequest(TypedDict, total=False):
    type: Required[Literal["import"]]
    csv: Required[str]


class PostDeleteJobRequest(TypedDict, total=False):
    type: Required[Literal["delete"]]
    postIds: list[str]
    filters: PostDeleteFilters


class PostDeleteFilters(TypedDict, total=False):
    status: Literal[
        "draft",
        "pending_approval",
        "scheduled",
        "publishing",
        "published",
        "partial",
        "failed",
        "cancelled",
    ]
    profileId: str
    accountId: str
    fromDate: str
    toDate: str


class QueueReshuffleJobRequest(TypedDict, total=False):
    type: Required[Literal["queue_reshuffle"]]
    profileId: Required[str]
    queueId: Required[str]


class PostScheduledWebhookDataObjectOption2(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["post"]]


class PostScheduledWebhookData(TypedDict, total=False):
    object: Required[Post | PostScheduledWebhookDataObjectOption2]
    legId: str


class PostScheduledWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["post.scheduled"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[PostScheduledWebhookData]
    dataTruncated: Literal[True]


class PostPublishedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["post.published"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[PostScheduledWebhookData]
    dataTruncated: Literal[True]


class PostFailedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["post.failed"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[PostScheduledWebhookData]
    dataTruncated: Literal[True]


class PostPartialWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["post.partial"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[PostScheduledWebhookData]
    dataTruncated: Literal[True]


class PostCancelledWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["post.cancelled"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[PostScheduledWebhookData]
    dataTruncated: Literal[True]


class PostPlatformPublishedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["post.platform.published"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[PostScheduledWebhookData]
    dataTruncated: Literal[True]


class PostPlatformFailedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["post.platform.failed"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[PostScheduledWebhookData]
    dataTruncated: Literal[True]


class PostPlatformDeletedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["post.platform.deleted"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[PostScheduledWebhookData]
    dataTruncated: Literal[True]


class PostTiktokUrlResolvedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["post.tiktok.url_resolved"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[PostScheduledWebhookData]
    dataTruncated: Literal[True]


class JobSucceededWebhookDataObjectOption2(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["job"]]


class JobSucceededWebhookData(TypedDict, total=False):
    object: Required[FinishedJob | JobSucceededWebhookDataObjectOption2]
    legId: str


class JobSucceededWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["job.succeeded"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[JobSucceededWebhookData]
    dataTruncated: Literal[True]


class FinishedJobOption1Progress(TypedDict, total=False):
    done: Required[float]
    total: Required[float]


class FinishedJobOption1ResultOption1Synced(TypedDict, total=False):
    postsFound: Required[float]
    postsSynced: Required[float]
    skipped: Required[bool]


class FinishedJobOption1ResultOption1PostOption1(TypedDict, total=False):
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]


class FinishedJobOption1ResultOption1(TypedDict, total=False):
    synced: Required[FinishedJobOption1ResultOption1Synced]
    found: Required[bool | None]
    post: Required[FinishedJobOption1ResultOption1PostOption1 | None]


class FinishedJobOption1(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["external_posts_sync"]]
    result: Required[FinishedJobOption1ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption2ResultOption1(TypedDict, total=False):
    target: Required[
        Literal[
            "instagram",
            "instagram_story",
            "facebook",
            "facebook_reel",
            "facebook_story",
            "threads",
            "tiktok",
            "linkedin",
            "twitter",
            "bluesky",
            "pinterest",
            "reddit",
            "snapchat",
            "telegram",
            "googlebusiness",
            "youtube_thumbnail",
        ]
    ]
    url: Required[str]
    changed: Required[bool]
    mediaType: Required[Literal["image", "video"]]
    originalSize: Required[float | None]
    outputSize: Required[float | None]


class FinishedJobOption2(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["media_preparation"]]
    result: Required[FinishedJobOption2ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption3ResultOption1(TypedDict, total=False):
    added: Required[float]
    skipped: Required[float]


class FinishedJobOption3(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["broadcast_recipient_import"]]
    result: Required[FinishedJobOption3ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption4ResultOption1FailedItem(TypedDict, total=False):
    index: Required[float]
    reason: Required[
        Literal["missing_platform_identifier", "invalid_phone_number", "import_failed"]
    ]


class FinishedJobOption4ResultOption1(TypedDict, total=False):
    total: Required[float]
    created: Required[float]
    skipped: Required[float]
    failed: Required[list[FinishedJobOption4ResultOption1FailedItem]]


class FinishedJobOption4(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["contact_import"]]
    result: Required[FinishedJobOption4ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption5ResultOption1(TypedDict, total=False):
    fieldId: Required[str]
    contactsCleared: Required[float]


class FinishedJobOption5(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["custom_field_delete"]]
    result: Required[FinishedJobOption5ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption6ResultOption1FailedItem(TypedDict, total=False):
    index: Required[float]
    reason: Required[
        Literal[
            "no_subscribed_channel", "already_enrolled", "unsubscribed", "enroll_failed"
        ]
    ]


class FinishedJobOption6ResultOption1(TypedDict, total=False):
    enrolled: Required[float]
    failed: Required[list[FinishedJobOption6ResultOption1FailedItem]]


class FinishedJobOption6(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["sequence_enrollment"]]
    result: Required[FinishedJobOption6ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption7ResultOption1(TypedDict, total=False):
    accountId: Required[str]
    disconnected: Required[bool]
    gracePeriodEndsAt: Required[str | None]
    scheduledPostsPreserved: Required[float]
    deletedExternalPosts: Required[float]
    deletedAccountStats: Required[float]
    purged: bool


class FinishedJobOption7(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["account_disconnect"]]
    result: Required[FinishedJobOption7ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption8ResultOption1(TypedDict, total=False):
    accountId: Required[str]
    fromProfileId: Required[str]
    profileId: Required[str]


class FinishedJobOption8(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["account_profile_move"]]
    result: Required[FinishedJobOption8ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption9ResultOption1(TypedDict, total=False):
    profileId: Required[str]
    deleted: Required[Literal[True]]


class FinishedJobOption9(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["profile_delete"]]
    result: Required[FinishedJobOption9ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption10ResultOption1(TypedDict, total=False):
    postId: Required[str]
    platform: Required[str]
    accountId: Required[str]
    platformPostId: Required[str]
    url: Required[str | None]
    updatedFields: Required[list[str]]


class FinishedJobOption10(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["post_edit"]]
    result: Required[FinishedJobOption10ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption11ResultOption1(TypedDict, total=False):
    postId: Required[str]
    platform: Required[str]
    accountId: Required[str]
    platformPostId: Required[str]


class FinishedJobOption11(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["post_unpublish"]]
    result: Required[FinishedJobOption11ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption12ResultOption1(TypedDict, total=False):
    queueId: Required[str]
    deleted: Required[bool]
    postsUnqueued: Required[float]


class FinishedJobOption12(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["queue_delete"]]
    result: Required[FinishedJobOption12ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption13ResultOption1(TypedDict, total=False):
    profileId: Required[str]
    queuesDeleted: Required[float]
    postsUnqueued: Required[float]


class FinishedJobOption13(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["queue_delete_all"]]
    result: Required[FinishedJobOption13ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption14ResultOption1(TypedDict, total=False):
    copiedAdId: Required[str]
    discovery: Required[Literal["triggered", "skipped", "failed"]]


class FinishedJobOption14(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["ad_duplicate"]]
    result: Required[FinishedJobOption14ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption15ResultOption1(TypedDict, total=False):
    copiedAdSetId: Required[str]
    copiedAdIds: Required[list[str]]
    adIdMap: Required[dict[str, str]]
    discovery: Required[Literal["triggered", "skipped", "failed"]]


class FinishedJobOption15(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["ad_set_duplicate"]]
    result: Required[FinishedJobOption15ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption16ResultOption1(TypedDict, total=False):
    copiedCampaignId: Required[str]
    adSetIdMap: Required[dict[str, str]]
    adIdMap: Required[dict[str, str]]
    discovery: Required[Literal["triggered", "skipped", "failed"]]


class FinishedJobOption16(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["campaign_duplicate"]]
    result: Required[FinishedJobOption16ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption17ResultOption1Totals(TypedDict, total=False):
    updated: Required[float]
    skipped: Required[float]
    failed: Required[float]


class FinishedJobOption17ResultOption1ResultsItem(TypedDict, total=False):
    platformCampaignId: Required[str]
    platform: Required[str]
    updated: Required[float]
    skipped: Required[float]
    platformCampaignStatus: str | None
    errorCode: str
    retryAfterSeconds: float


class FinishedJobOption17ResultOption1(TypedDict, total=False):
    totals: Required[FinishedJobOption17ResultOption1Totals]
    results: Required[list[FinishedJobOption17ResultOption1ResultsItem]]


class FinishedJobOption17(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["campaign_bulk_status"]]
    result: Required[FinishedJobOption17ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption18ResultOption1(TypedDict, total=False):
    synced: Required[float]
    skipped: Required[float]
    errors: Required[float]
    metaRefreshQueued: Required[float]


class FinishedJobOption18(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["ads_sync"]]
    result: Required[FinishedJobOption18ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption19ResultOption1CreatedItem(TypedDict, total=False):
    row: Required[float]
    postId: Required[str | None]


class FinishedJobOption19ResultOption1FailedItem(TypedDict, total=False):
    row: Required[float]
    errors: Required[list[str]]


class FinishedJobOption19ResultOption1(TypedDict, total=False):
    total: Required[float]
    created: Required[list[FinishedJobOption19ResultOption1CreatedItem]]
    failed: Required[list[FinishedJobOption19ResultOption1FailedItem]]


class FinishedJobOption19(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["post_bulk_upload"]]
    result: Required[FinishedJobOption19ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption20ResultOption1(TypedDict, total=False):
    deletedCount: Required[float]
    hiddenCount: Required[float]
    complete: Required[bool]


class FinishedJobOption20(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["post_bulk_delete"]]
    result: Required[FinishedJobOption20ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption21ResultOption1(TypedDict, total=False):
    queueId: Required[str]
    reshuffledCount: Required[float]
    skippedDailyLimit: Required[float]


class FinishedJobOption21(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["queue_reshuffle"]]
    result: Required[FinishedJobOption21ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption22ResultOption1(TypedDict, total=False):
    accountId: Required[str]
    videoId: Required[str]
    updatedFields: Required[list[str]]


class FinishedJobOption22(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["youtube_video_edit"]]
    result: Required[FinishedJobOption22ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption23ResultOption1FailedItem(TypedDict, total=False):
    productId: Required[str]
    reason: Required[Literal["not_found", "platform_error"]]


class FinishedJobOption23ResultOption1(TypedDict, total=False):
    succeeded: Required[list[str]]
    failed: Required[list[FinishedJobOption23ResultOption1FailedItem]]


class FinishedJobOption23(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    result: Required[FinishedJobOption23ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    type: Required[Literal["product_state_change"]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption24(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    result: Required[FinishedJobOption23ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    type: Required[Literal["product_tags_change"]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption25ResultOption1(TypedDict, total=False):
    collectionId: Required[str]
    added: Required[float]
    removed: Required[float]
    pending: Required[bool]


class FinishedJobOption25(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["collection_products_change"]]
    result: Required[FinishedJobOption25ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption26ResultOption1Subtotal(TypedDict, total=False):
    amount: Required[str]
    currency: Required[str]


class FinishedJobOption26ResultOption1(TypedDict, total=False):
    orderId: Required[str]
    added: Required[float]
    quantitiesChanged: Required[float]
    subtotal: Required[FinishedJobOption26ResultOption1Subtotal]
    total: Required[FinishedJobOption26ResultOption1Subtotal]
    outstanding: Required[FinishedJobOption26ResultOption1Subtotal]


class FinishedJobOption26(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["order_edit"]]
    result: Required[FinishedJobOption26ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption27ResultOption1(TypedDict, total=False):
    orderId: Required[str]
    cancelled: Required[bool]


class FinishedJobOption27(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["order_cancel"]]
    result: Required[FinishedJobOption27ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption28ResultOption1(TypedDict, total=False):
    source: Required[Literal["meta-ads"]]
    accountId: Required[str]
    adAccountId: Required[str]
    reportRunId: Required[str]
    dateStart: Required[str | None]
    dateStop: Required[str | None]


class FinishedJobOption28(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["metric_report"]]
    result: Required[FinishedJobOption28ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption29ResultOption1AdsItem(TypedDict, total=False):
    adId: Required[str]
    platformAdId: Required[str | None]


class FinishedJobOption29ResultOption1ManagedReview(TypedDict, total=False):
    status: Required[Literal["pending", "approved", "rejected", "paused"]]
    reason: Required[str | None]


class FinishedJobOption29ResultOption1(TypedDict, total=False):
    ads: Required[list[FinishedJobOption29ResultOption1AdsItem]]
    campaignId: Required[str | None]
    platformCampaignId: Required[str | None]
    adSetId: Required[str | None]
    platformAdSetId: Required[str | None]
    managedReview: FinishedJobOption29ResultOption1ManagedReview


class FinishedJobOption29ErrorsItemDetailsCreatedObjectsItem(TypedDict, total=False):
    type: Required[Literal["campaign", "adset", "creative", "ad", "video", "image"]]
    id: Required[str]
    cleanup: Required[Literal["deleted", "left_behind", "kept"]]


class FinishedJobOption29ErrorsItemDetails(TypedDict, total=False):
    stage: Required[
        Literal["media", "campaign", "adset", "creative", "ad", "activation", "other"]
    ]
    createdObjects: Required[
        list[FinishedJobOption29ErrorsItemDetailsCreatedObjectsItem]
    ]


class FinishedJobOption29ErrorsItem(TypedDict, total=False):
    code: Required[str]
    message: Required[str]
    details: FinishedJobOption29ErrorsItemDetails


class FinishedJobOption29(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["ad_create"]]
    result: Required[FinishedJobOption29ResultOption1 | None]
    errors: Required[list[FinishedJobOption29ErrorsItem]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption30(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["ad_boost"]]
    result: Required[FinishedJobOption29ResultOption1 | None]
    errors: Required[list[FinishedJobOption29ErrorsItem]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption31(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["ad_messaging"]]
    result: Required[FinishedJobOption29ResultOption1 | None]
    errors: Required[list[FinishedJobOption29ErrorsItem]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption32ResultOption1(TypedDict, total=False):
    platformVideoId: Required[str]
    thumbnailUrl: Required[str | None]


class FinishedJobOption32(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["ad_video_upload"]]
    result: Required[FinishedJobOption32ResultOption1 | None]
    errors: Required[list[FinishedJobOption29ErrorsItem]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption33ResultOption1ResultsItem(TypedDict, total=False):
    submissionId: Required[str]
    outcome: Required[Literal["launched", "already_launched", "in_progress", "failed"]]
    identity: Required[Literal["brand", "creator"]]
    adId: Required[str | None]
    error: Required[str | None]


class FinishedJobOption33ResultOption1(TypedDict, total=False):
    launched: Required[float]
    alreadyLaunched: Required[float]
    inProgress: Required[float]
    failed: Required[float]
    results: Required[list[FinishedJobOption33ResultOption1ResultsItem]]


class FinishedJobOption33(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["creator_ads_launch"]]
    result: Required[FinishedJobOption33ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption34ResultOption1(TypedDict, total=False):
    userId: Required[str]
    profiles: Required[float]
    socialAccounts: Required[float]
    posts: Required[float]


class FinishedJobOption34(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["team_member_removal"]]
    result: Required[FinishedJobOption34ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption35ResultOption1(TypedDict, total=False):
    runId: Required[str]
    threadId: Required[str]


class FinishedJobOption35(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["support_run"]]
    result: Required[FinishedJobOption35ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption36ResultOption1ReportPlatformsItem(TypedDict, total=False):
    key: Required[str]
    name: Required[str]
    browserPixel: Required[bool]
    serverSide: Required[bool]
    status: Required[Literal["good", "warn", "missing", "not-firing", "configured"]]
    note: Required[str]


class FinishedJobOption36ResultOption1Report(TypedDict, total=False):
    url: Required[str]
    domain: Required[str]
    score: Required[float]
    grade: Required[Literal["A", "B", "C", "D", "F"]]
    platforms: Required[list[FinishedJobOption36ResultOption1ReportPlatformsItem]]
    browserOnly: Required[bool]
    consentManager: Required[str | None]
    activePlatformCount: Required[float]
    visibility: Required[Literal["full", "limited", "none"]]
    siteSignals: Required[list[str]]
    summary: Required[str]


class FinishedJobOption36ResultOption1NetworksItem(TypedDict, total=False):
    key: Required[str]
    name: Required[str]
    setup: Required[
        Literal[
            "verified",
            "likely",
            "possible",
            "not-visible",
            "not-firing",
            "configured",
            "missing",
        ]
    ]
    leakPct: Required[float | None]
    loadedBy: Required[Literal["zernio-tag"] | None]


class FinishedJobOption36ResultOption1TopFixesItem(TypedDict, total=False):
    title: Required[str]
    why: Required[str]
    points: Required[float | None]
    compliance: Required[bool]


class FinishedJobOption36ResultOption1PublicReportOption1(TypedDict, total=False):
    url: Required[str]
    scannedAt: Required[str]


class FinishedJobOption36ResultOption1(TypedDict, total=False):
    host: Required[str]
    report: Required[FinishedJobOption36ResultOption1Report]
    networks: Required[list[FinishedJobOption36ResultOption1NetworksItem]]
    topFixes: Required[list[FinishedJobOption36ResultOption1TopFixesItem]]
    fixPrompt: Required[str]
    publicReport: Required[FinishedJobOption36ResultOption1PublicReportOption1 | None]


class FinishedJobOption36(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["conversion_audit_scan"]]
    result: Required[FinishedJobOption36ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption37ResultOption1Changes(TypedDict, total=False):
    applied: Required[float]
    failed: Required[float]
    skipped: Required[float]


class FinishedJobOption37ResultOption1(TypedDict, total=False):
    approvalId: Required[str]
    status: Required[str]
    changes: Required[FinishedJobOption37ResultOption1Changes]


class FinishedJobOption37(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["automation_approval"]]
    result: Required[FinishedJobOption37ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption38ResultOption1(TypedDict, total=False):
    accountId: Required[str | None]
    profileId: Required[str | None]


class FinishedJobOption38(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["mentions_sync"]]
    result: Required[FinishedJobOption38ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption39ResultOption1FailuresItem(TypedDict, total=False):
    eventIndex: Required[int]
    eventId: Required[str]
    message: Required[str]
    code: str | float
    field: str
    scope: str
    transient: bool


class FinishedJobOption39ResultOption1QueuedItem(TypedDict, total=False):
    eventIndex: Required[int]
    eventId: Required[str]
    message: Required[str]
    code: str | float


class FinishedJobOption39ResultOption1DropsItem(TypedDict, total=False):
    eventIndex: Required[int]
    eventId: Required[str]
    reason: Required[
        Literal[
            "consent_denied", "consent_missing", "click_expired", "braid_one_per_click"
        ]
    ]


class FinishedJobOption39ResultOption1(TypedDict, total=False):
    platform: Required[str]
    eventsReceived: Required[int]
    eventsFailed: Required[int]
    failures: Required[list[FinishedJobOption39ResultOption1FailuresItem]]
    eventsQueued: int
    queued: list[FinishedJobOption39ResultOption1QueuedItem]
    eventsDropped: Required[int]
    drops: Required[list[FinishedJobOption39ResultOption1DropsItem]]
    traceId: str
    platformMessages: list[str]
    retryable: bool
    warnings: list[AdChangeSummaryErrorOption1]
    testCode: Required[str | None]


class FinishedJobOption39(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["conversions_send"]]
    result: Required[FinishedJobOption39ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption40ResultOption1(TypedDict, total=False):
    created: Required[float]
    removed: Required[float]


class FinishedJobOption40(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["negative_keywords_write"]]
    result: Required[FinishedJobOption40ResultOption1 | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class FinishedJobOption41(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["succeeded", "failed"]]
    progress: Required[FinishedJobOption1Progress]
    type: Required[Literal["post_bulk_validation"]]
    result: Required[PostJobValidation | None]
    errors: Required[list[AdChangeSummaryErrorOption1]]
    resultTruncated: Required[bool]
    resultSummary: Required[dict[str, float | bool] | None]


class PostJobValidationResultsItem(TypedDict, total=False):
    rowIndex: Required[float]
    ok: Required[bool]
    errors: list[str]


class PostJobValidation(TypedDict, total=False):
    total: Required[float]
    valid: Required[float]
    invalid: Required[float]
    results: Required[list[PostJobValidationResultsItem]]
    warnings: Required[list[str]]


class JobFailedWebhook(TypedDict, total=False):
    id: Required[str]
    type: Required[Literal["job.failed"]]
    apiVersion: Required[Literal[2]]
    createdAt: Required[str]
    data: Required[JobSucceededWebhookData]
    dataTruncated: Literal[True]


class Post(TypedDict, total=False):
    id: Required[str]
    status: Required[str]
    title: Required[str | None]
    content: Required[str | None]
    profileId: Required[str | None]
    externalId: Required[str | None]
    scheduledFor: Required[str]
    timezone: Required[str | None]
    visibility: Required[Literal["public", "private", "unlisted"] | None]
    tags: Required[list[str]]
    hashtags: Required[list[str]]
    mentions: Required[list[str]]
    mediaItems: Required[list[PostMediaItem]]
    platforms: Required[
        list[
            TiktokPostLeg
            | InstagramPostLeg
            | FacebookPostLeg
            | YoutubePostLeg
            | LinkedinPostLeg
            | TwitterPostLeg
            | ThreadsPostLeg
            | PinterestPostLeg
            | RedditPostLeg
            | BlueskyPostLeg
            | GooglebusinessPostLeg
            | TelegramPostLeg
            | SnapchatPostLeg
            | WhatsappPostLeg
            | DiscordPostLeg
            | SlackPostLeg
        ]
    ]
    createdAt: Required[str]
    updatedAt: Required[str]
    metadata: dict[str, JsonValue]


class PostMediaItem(TypedDict, total=False):
    id: Required[str | None]
    type: Required[str | None]
    url: Required[str | None]
    filename: Required[str | None]
    mimeType: Required[str | None]
    size: Required[float | None]
    width: Required[float | None]
    height: Required[float | None]
    duration: Required[float | None]
    altText: Required[str | None]
    thumbnail: Required[str | None]


class TiktokPostLegErrorOption1(TypedDict, total=False):
    message: Required[str]
    category: Required[str | None]
    source: Required[str | None]


class TiktokPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["tiktok"]]
    platformOptions: TikTokPlatformOptions


class InstagramPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["instagram"]]
    platformOptions: InstagramPlatformOptions


class FacebookPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["facebook"]]
    platformOptions: FacebookPlatformOptions


class YoutubePostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["youtube"]]
    platformOptions: YouTubePlatformOptions


class LinkedinPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["linkedin"]]
    platformOptions: LinkedInPlatformOptions


class TwitterPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["twitter"]]
    platformOptions: TwitterPlatformOptions


class ThreadsPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["threads"]]
    platformOptions: ThreadsPlatformOptions


class PinterestPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["pinterest"]]
    platformOptions: PinterestPlatformOptions


class RedditPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["reddit"]]
    platformOptions: RedditPlatformOptions


class RedditPlatformOptions(TypedDict, total=False):
    subreddit: str
    title: str
    url: str
    forceSelf: bool
    flairId: str
    flairText: str
    nsfw: bool
    spoiler: bool
    sendReplies: bool
    nativeVideo: bool
    videoGif: bool
    thumbnailUrl: str


class BlueskyPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["bluesky"]]
    platformOptions: BlueskyPlatformOptions


class GooglebusinessPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["googlebusiness"]]
    platformOptions: GoogleBusinessPlatformOptions


class TelegramPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["telegram"]]
    platformOptions: TelegramPlatformOptions


class SnapchatPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["snapchat"]]
    platformOptions: SnapchatPlatformOptions


class WhatsappPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["whatsapp"]]
    platformOptions: WhatsAppPlatformOptions


class DiscordPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["discord"]]
    platformOptions: DiscordPlatformOptions


class SlackPostLeg(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    profileId: Required[str | None]
    status: Required[str]
    scheduledFor: Required[str | None]
    publishedAt: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    customContent: Required[str | None]
    error: Required[TiktokPostLegErrorOption1 | None]
    platform: Required[Literal["slack"]]
    platformOptions: SlackPlatformOptions


class PostValidationIssuesItem(TypedDict, total=False):
    severity: Required[Literal["error", "warning"]]
    platform: Required[str]
    code: Required[str | None]
    message: Required[str]


class PostValidationDestinationsItemCharactersOption1(TypedDict, total=False):
    count: Required[float]
    limit: Required[float]


class PostValidationDestinationsItem(TypedDict, total=False):
    platform: Required[str]
    accountId: Required[str]
    characters: Required[PostValidationDestinationsItemCharactersOption1 | None]


class PostValidation(TypedDict, total=False):
    valid: Required[bool]
    issues: Required[list[PostValidationIssuesItem]]
    destinations: Required[list[PostValidationDestinationsItem]]


class PostEditJobResultOption1(TypedDict, total=False):
    postId: Required[str]
    platform: Required[str]
    accountId: Required[str]
    platformPostId: Required[str]
    url: Required[str | None]
    updatedFields: Required[list[str]]


class PostEditJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["post_edit"]]
    result: Required[PostEditJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class PostPin(TypedDict, total=False):
    postId: Required[str]
    platform: Required[Literal["facebook"]]
    accountId: Required[str]
    platformPostId: Required[str]
    pinned: Required[bool]


class PostCommentSettings(TypedDict, total=False):
    postId: Required[str]
    platform: Required[Literal["instagram"]]
    accountId: Required[str]
    platformPostId: Required[str]
    commentsEnabled: Required[bool]


class PublishJobResultOption1(TypedDict, total=False):
    postId: Required[str]


class PublishJobErrorsItem(TypedDict, total=False):
    legId: Required[str]
    platform: Required[str]
    message: Required[str]


class PublishJobHeldUntilItem(TypedDict, total=False):
    legId: Required[str]
    platform: Required[str]
    until: Required[str]


class PublishJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["post_publish"]]
    result: Required[PublishJobResultOption1 | None]
    errors: Required[list[PublishJobErrorsItem]]
    heldUntil: Required[list[PublishJobHeldUntilItem]]


class PostUnpublishJobResultOption1(TypedDict, total=False):
    postId: Required[str]
    platform: Required[str]
    accountId: Required[str]
    platformPostId: Required[str]


class PostUnpublishJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["post_unpublish"]]
    result: Required[PostUnpublishJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class MediaPreparationJobResultOption1(TypedDict, total=False):
    target: Required[
        Literal[
            "instagram",
            "instagram_story",
            "facebook",
            "facebook_reel",
            "facebook_story",
            "threads",
            "tiktok",
            "linkedin",
            "twitter",
            "bluesky",
            "pinterest",
            "reddit",
            "snapchat",
            "telegram",
            "googlebusiness",
            "youtube_thumbnail",
        ]
    ]
    url: Required[str]
    changed: Required[bool]
    mediaType: Required[Literal["image", "video"]]
    originalSize: Required[float | None]
    outputSize: Required[float | None]


class MediaPreparationJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["media_preparation"]]
    result: Required[MediaPreparationJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class ProfileDeleteJobResultOption1(TypedDict, total=False):
    profileId: Required[str]
    deleted: Required[Literal[True]]


class ProfileDeleteJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["profile_delete"]]
    result: Required[ProfileDeleteJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class QueueDeleteJobResultOption1(TypedDict, total=False):
    queueId: Required[str]
    deleted: Required[bool]
    postsUnqueued: Required[float]


class QueueDeleteJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["queue_delete"]]
    result: Required[QueueDeleteJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class QueueDeleteAllJobResultOption1(TypedDict, total=False):
    profileId: Required[str]
    queuesDeleted: Required[float]
    postsUnqueued: Required[float]


class QueueDeleteAllJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["queue_delete_all"]]
    result: Required[QueueDeleteAllJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class PostBulkUploadJobResultOption1CreatedItem(TypedDict, total=False):
    row: Required[float]
    postId: Required[str | None]


class PostBulkUploadJobResultOption1FailedItem(TypedDict, total=False):
    row: Required[float]
    errors: Required[list[str]]


class PostBulkUploadJobResultOption1(TypedDict, total=False):
    total: Required[float]
    created: Required[list[PostBulkUploadJobResultOption1CreatedItem]]
    failed: Required[list[PostBulkUploadJobResultOption1FailedItem]]


class PostBulkUploadJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["post_bulk_upload"]]
    result: Required[PostBulkUploadJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class PostBulkDeleteJobResultOption1(TypedDict, total=False):
    deletedCount: Required[float]
    hiddenCount: Required[float]
    complete: Required[bool]


class PostBulkDeleteJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["post_bulk_delete"]]
    result: Required[PostBulkDeleteJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class QueueReshuffleJobResultOption1(TypedDict, total=False):
    queueId: Required[str]
    reshuffledCount: Required[float]
    skippedDailyLimit: Required[float]


class QueueReshuffleJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["queue_reshuffle"]]
    result: Required[QueueReshuffleJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class SupportRunJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["support_run"]]
    result: Required[StartedSupportRunJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class ConversionAuditScanJobResultOption1NetworksItem(TypedDict, total=False):
    key: Required[str]
    name: Required[str]
    setup: Required[
        Literal[
            "verified",
            "likely",
            "possible",
            "not-visible",
            "not-firing",
            "configured",
            "missing",
        ]
    ]
    leakPct: Required[float | None]
    loadedBy: Required[Literal["zernio-tag"] | None]


class ConversionAuditScanJobResultOption1TopFixesItem(TypedDict, total=False):
    title: Required[str]
    why: Required[str]
    points: Required[float | None]
    compliance: Required[bool]


class ConversionAuditScanJobResultOption1PublicReportOption1(TypedDict, total=False):
    url: Required[str]
    scannedAt: Required[str]


class ConversionAuditScanJobResultOption1(TypedDict, total=False):
    host: Required[str]
    report: Required[FinishedJobOption36ResultOption1Report]
    networks: Required[list[ConversionAuditScanJobResultOption1NetworksItem]]
    topFixes: Required[list[ConversionAuditScanJobResultOption1TopFixesItem]]
    fixPrompt: Required[str]
    publicReport: Required[
        ConversionAuditScanJobResultOption1PublicReportOption1 | None
    ]


class ConversionAuditScanJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["conversion_audit_scan"]]
    result: Required[ConversionAuditScanJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class ConversionsSendJobResultOption1FailuresItem(TypedDict, total=False):
    eventIndex: Required[int]
    eventId: Required[str]
    message: Required[str]
    code: str | float
    field: str
    scope: str
    transient: bool


class ConversionsSendJobResultOption1QueuedItem(TypedDict, total=False):
    eventIndex: Required[int]
    eventId: Required[str]
    message: Required[str]
    code: str | float


class ConversionsSendJobResultOption1DropsItem(TypedDict, total=False):
    eventIndex: Required[int]
    eventId: Required[str]
    reason: Required[
        Literal[
            "consent_denied", "consent_missing", "click_expired", "braid_one_per_click"
        ]
    ]


class ConversionsSendJobResultOption1(TypedDict, total=False):
    platform: Required[str]
    eventsReceived: Required[int]
    eventsFailed: Required[int]
    failures: Required[list[ConversionsSendJobResultOption1FailuresItem]]
    eventsQueued: int
    queued: list[ConversionsSendJobResultOption1QueuedItem]
    eventsDropped: Required[int]
    drops: Required[list[ConversionsSendJobResultOption1DropsItem]]
    traceId: str
    platformMessages: list[str]
    retryable: bool
    warnings: list[ConnectionErrorOption1]
    testCode: Required[str | None]


class ConversionsSendJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["conversions_send"]]
    result: Required[ConversionsSendJobResultOption1 | None]
    errors: Required[list[ConnectionErrorOption1]]


class PostBulkValidationJob(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["queued", "running", "succeeded", "failed"]]
    progress: Required[AccountDisconnectJobProgress]
    type: Required[Literal["post_bulk_validation"]]
    result: Required[PostJobValidationOutput | None]
    errors: Required[list[ConnectionErrorOption1]]


class MediaValidationOption1PlatformLimitsOption1Value(TypedDict, total=False):
    maxBytes: Required[float]
    withinLimit: Required[bool]


class MediaValidationOption1(TypedDict, total=False):
    valid: Required[Literal[True]]
    contentType: Required[str | None]
    size: Required[float | None]
    type: Required[Literal["image", "video", "document"]]
    format: Required[str]
    width: Required[float | None]
    height: Required[float | None]
    inspection: Required[Literal["decoded", "header"]]
    platformLimits: Required[
        dict[str, MediaValidationOption1PlatformLimitsOption1Value] | None
    ]


class MediaValidationOption2(TypedDict, total=False):
    valid: Required[Literal[False]]
    code: Required[
        Literal["MEDIA_URL_NOT_ALLOWED", "MEDIA_URL_UNREACHABLE", "MEDIA_UNDECODABLE"]
    ]
    message: Required[str]


class MediaUpload(TypedDict, total=False):
    id: Required[str]
    uploadUrl: Required[str]
    url: Required[str]
    expiresIn: Required[float]


class CompletedMediaUpload(TypedDict, total=False):
    id: Required[str]
    url: Required[str]
    status: Required[Literal["completed"]]


class MediaUploadLinkFilesItem(TypedDict, total=False):
    type: Required[Literal["image", "video", "document"]]
    url: Required[str]
    filename: Required[str]
    size: Required[float]
    mimeType: Required[str]


class MediaUploadLink(TypedDict, total=False):
    id: Required[str]
    uploadUrl: Required[str]
    status: Required[Literal["pending", "completed", "expired"]]
    files: Required[list[MediaUploadLinkFilesItem]]
    expiresAt: Required[str]
    createdAt: Required[str]
    completedAt: Required[str | None]


class ListedProfile(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    description: Required[str | None]
    color: Required[str | None]
    timezone: Required[str | None]
    externalId: Required[str | None]
    isDefault: Required[bool]
    contentRetention: Required[Literal["standard", "none"]]
    maxOutboundCallsPerHour: Required[int | None]
    maxDailyCallSpendUsd: Required[float | None]
    maxForwardedMinutesPerDay: Required[int | None]
    createdAt: Required[str]
    updatedAt: Required[str]
    isOverLimit: bool
    accountUsernames: list[str]
    accountCount: int


class Profile(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    description: Required[str | None]
    color: Required[str | None]
    timezone: Required[str | None]
    externalId: Required[str | None]
    isDefault: Required[bool]
    contentRetention: Required[Literal["standard", "none"]]
    maxOutboundCallsPerHour: Required[int | None]
    maxDailyCallSpendUsd: Required[float | None]
    maxForwardedMinutesPerDay: Required[int | None]
    createdAt: Required[str]
    updatedAt: Required[str]


class QueueSlotsItem(TypedDict, total=False):
    dayOfWeek: Required[float]
    time: Required[str]


class Queue(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    name: Required[str]
    description: Required[str | None]
    timezone: Required[str]
    slots: Required[list[QueueSlotsItem]]
    active: Required[bool]
    isDefault: Required[bool]
    createdAt: Required[str]
    updatedAt: Required[str]


class QueueSlotPreview(TypedDict, total=False):
    queueId: Required[str]
    timezone: Required[str]
    slots: Required[list[str]]


class NextQueueSlot(TypedDict, total=False):
    queueId: Required[str]
    timezone: Required[str]
    slot: Required[str]


class PostJobValidationOutputResultsItem(TypedDict, total=False):
    rowIndex: Required[float]
    ok: Required[bool]
    errors: list[str]


class PostJobValidationOutput(TypedDict, total=False):
    total: Required[float]
    valid: Required[float]
    invalid: Required[float]
    results: Required[list[PostJobValidationOutputResultsItem]]
    warnings: Required[list[str]]


class AgenticOrder(TypedDict, total=False):
    id: Required[str]
    checkoutId: str
    value: Required[float]
    currency: Required[str]
    createdAt: str
    email: str
    phone: str
    firstName: str
    lastName: str
    attribution: dict[str, str]


class ForwardingRuleValueOverride(TypedDict, total=False):
    mode: Required[Literal["original", "fixed", "percent"]]
    amount: Required[float | None]


class ForwardingRuleValueConditionOption1(TypedDict, total=False):
    operator: Required[Literal["gt", "lt", "eq"]]
    amount: Required[float]


class ForwardingRuleEventValuesOption1Value(TypedDict, total=False):
    mode: Required[str]
    amount: float
    currency: str


class ForwardingRule(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    accountId: Required[str]
    destinationId: Required[str]
    eventNames: Required[list[str] | None]
    sources: Required[list[str] | None]
    eventNameMap: Required[dict[str, str] | None]
    valueOverride: Required[ForwardingRuleValueOverride]
    valueCondition: Required[ForwardingRuleValueConditionOption1 | None]
    eventValues: Required[dict[str, ForwardingRuleEventValuesOption1Value] | None]
    agentPolicy: Required[Literal["send", "rename", "only", "exclude"]]
    agentEventName: Required[str | None]
    createdAt: Required[str]
    apiSecretVerified: bool
    trackingTagProblem: str


class TrackingSiteInstall(TypedDict, total=False):
    method: Required[
        Literal["shopify", "wordpress", "wix", "webflow", "googletagmanager", "snippet"]
    ]
    storeAccountId: Required[str | None]
    tagManagerContainer: Required[str | None]
    snippet: Required[str]


class TrackingSiteCustomHostnameOption1DnsRecord(TypedDict, total=False):
    type: Required[Literal["CNAME"]]
    name: Required[str]
    target: Required[str]


class TrackingSiteCustomHostnameOption1(TypedDict, total=False):
    hostname: Required[str]
    status: Required[Literal["pending", "active", "failed"]]
    dnsRecord: Required[TrackingSiteCustomHostnameOption1DnsRecord]


class TrackingSiteProxyOption1GoogleTagsItem(TypedDict, total=False):
    id: Required[str]
    src: Required[str]


class TrackingSiteProxyOption1(TypedDict, total=False):
    path: Required[str]
    secret: Required[str | None]
    status: Required[Literal["verified", "unsigned", "unreachable", "unchecked"]]
    checkedAt: Required[str | None]
    googleTags: Required[list[TrackingSiteProxyOption1GoogleTagsItem]]


TrackingSiteCustomEventsItem = TypedDict(
    "TrackingSiteCustomEventsItem",
    {
        "name": "Required[str]",
        "as": "Required[str]",
        "conversion": "Required[bool]",
    },
    total=False,
)


class TrackingSitePixelsItem(TypedDict, total=False):
    platform: Required[
        Literal[
            "meta",
            "google",
            "tiktok",
            "linkedin",
            "pinterest",
            "snapchat",
            "reddit",
            "x",
            "microsoft",
        ]
    ]
    id: Required[str]


class TrackingSiteChecksItem(TypedDict, total=False):
    key: Required[str]
    status: Required[Literal["pending", "passed", "failed"]]
    detail: Required[str | None]
    checkedAt: Required[str]


class TrackingSiteSetup(TypedDict, total=False):
    status: Required[Literal["pending", "ready", "failed"]]


class TrackingSite(TypedDict, total=False):
    id: Required[str]
    profileId: Required[str]
    name: Required[str]
    status: Required[Literal["active", "paused", "removing"]]
    install: Required[TrackingSiteInstall]
    storeOrders: Required[bool]
    siteKey: Required[str]
    domains: Required[list[str]]
    customHostname: Required[TrackingSiteCustomHostnameOption1 | None]
    proxy: Required[TrackingSiteProxyOption1 | None]
    consentMode: Required[Literal["eu_opt_in", "opt_in", "opt_out"]]
    destinationsMode: Required[Literal["auto", "manual"]]
    conversionValue: Required[Literal["revenue", "profit"]]
    customEvents: Required[list[TrackingSiteCustomEventsItem]]
    googleTagIds: Required[list[str]]
    captureLeads: Required[bool]
    captureWidgets: Required[bool]
    pixels: Required[list[TrackingSitePixelsItem]]
    consentModeBridge: Required[bool]
    linksOnly: Required[bool]
    checks: Required[list[TrackingSiteChecksItem]]
    setup: Required[TrackingSiteSetup]
    createdAt: Required[str]
    updatedAt: Required[str]


class TrackingSiteDnsSetupOption1(TypedDict, total=False):
    supported: Required[Literal[True]]
    applyUrl: Required[str]
    providerName: Required[str]


class TrackingSiteDnsSetupOption2(TypedDict, total=False):
    supported: Required[Literal[False]]


class TrackingSiteHit(TypedDict, total=False):
    id: Required[str]
    receivedAt: Required[str]
    eventName: Required[str]
    pagePath: Required[str]
    pixels: Required[list[str]]
    adStorage: Required[bool]
    bot: Required[bool]
    unmapped: Required[bool]


class TrackingSiteCheckOption1(TypedDict, total=False):
    kind: Required[Literal["proxy"]]
    site: Required[TrackingSite]


class TrackingSiteCheckOption2(TypedDict, total=False):
    kind: Required[Literal["hostname"]]
    site: Required[TrackingSite]


class TrackingSiteCheckOption3(TypedDict, total=False):
    kind: Required[Literal["tag"]]
    tag: Required[TrackingSiteTagCheck]


class TrackingSiteTagCheckFailureOption1(TypedDict, total=False):
    reason: Required[Literal["status", "timeout", "off-site-redirect", "unreachable"]]
    status: Required[float | None]
    redirectHost: Required[str | None]


class TrackingSiteTagCheckPublishedContainersItem(TypedDict, total=False):
    id: Required[str]
    holdsTag: Required[bool | None]


class TrackingSiteTagCheck(TypedDict, total=False):
    result: Required[
        Literal["tag", "tag-manager", "store-pixel", "missing", "unreachable"]
    ]
    url: Required[str]
    form: Required[Literal["script", "own-path", "own-subdomain", "app"] | None]
    failure: Required[TrackingSiteTagCheckFailureOption1 | None]
    tagManagerIds: Required[list[str]]
    publishedContainers: Required[list[TrackingSiteTagCheckPublishedContainersItem]]
    platform: Required[str | None]


class TrackingSiteSeenEvent(TypedDict, total=False):
    name: Required[str]
    hits: Required[float]
    lastSeenAt: Required[str]


class TrackingSiteAdClicks(TypedDict, total=False):
    platform: Required[str]
    landings: Required[float]


class TrackingAdAccountDestinationsItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    type: str
    status: Literal["active", "inactive"]


class TrackingAdAccountRulesItemEventValuesOption1ValueOption1(TypedDict, total=False):
    mode: Required[Literal["original"]]


class TrackingAdAccountRulesItemEventValuesOption1ValueOption2(TypedDict, total=False):
    mode: Required[Literal["fixed"]]
    amount: Required[float]
    currency: Required[str]


class TrackingAdAccountRulesItemEventValuesOption1ValueOption3(TypedDict, total=False):
    mode: Required[Literal["percent"]]
    amount: Required[float]


class TrackingAdAccountRulesItem(TypedDict, total=False):
    id: Required[str]
    destinationId: Required[str]
    eventNames: Required[list[str] | None]
    sources: Required[list[str] | None]
    siteIds: Required[list[str] | None]
    eventValues: Required[
        dict[
            str,
            TrackingAdAccountRulesItemEventValuesOption1ValueOption1
            | TrackingAdAccountRulesItemEventValuesOption1ValueOption2
            | TrackingAdAccountRulesItemEventValuesOption1ValueOption3,
        ]
        | None
    ]
    eventNameMap: Required[dict[str, str] | None]
    valueCondition: Required[ForwardingRuleValueConditionOption1 | None]
    valueOverride: Required[ForwardingRuleValueOverride]


class TrackingAdAccount(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[str]
    adAccountId: Required[str | None]
    name: Required[str | None]
    destinations: Required[list[TrackingAdAccountDestinationsItem]]
    canCreate: Required[bool]
    picked: Required[bool]
    error: str
    deliveryProblem: str
    rules: Required[list[TrackingAdAccountRulesItem]]


class TrackingAdAccountLink(TypedDict, total=False):
    ruleId: Required[str]
    destination: Required[TrackingAdAccountDestinationsItem]
    trackingTagProblem: str


class TagManagerContainer(TypedDict, total=False):
    path: Required[str]
    accountName: Required[str]
    name: Required[str]
    publicId: Required[str]


class TrackingLinkDestinationsItem(TypedDict, total=False):
    url: Required[str]
    weight: Required[float]


class TrackingLinkCampaignOption1(TypedDict, total=False):
    platform: str
    campaignId: str
    utmCampaign: str


class TrackingLink(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    code: Required[str]
    siteId: Required[str]
    profileId: Required[str]
    status: Required[Literal["active", "paused"]]
    destinations: Required[list[TrackingLinkDestinationsItem]]
    campaign: Required[TrackingLinkCampaignOption1 | None]
    url: Required[str]
    postbackUrl: Required[str]
    createdAt: Required[str]
    updatedAt: Required[str]


class TrackingLinkStatsRevenueItem(TypedDict, total=False):
    currency: Required[str]
    amount: Required[float]
    conversions: Required[float]


class TrackingLinkStatsDestinationsItem(TypedDict, total=False):
    url: Required[str]
    weight: Required[float]
    clicks: Required[float]


class TrackingLinkStats(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]
    clicks: Required[float]
    conversions: Required[float]
    conversionRate: Required[float | None]
    revenue: Required[list[TrackingLinkStatsRevenueItem]]
    destinations: Required[list[TrackingLinkStatsDestinationsItem]]
    formerDestinationClicks: Required[float]


class EventsOverviewToday(TypedDict, total=False):
    conversions: Required[float]
    value: Required[float]
    currency: Required[str | None]
    accepted: Required[float]
    sent: Required[float]
    matched: Required[float]
    counted: Required[float]


class EventsOverviewPlatformsItemDroppedToday(TypedDict, total=False):
    consentDenied: Required[float]
    consentMissing: Required[float]
    clickExpired: Required[float]
    braidOnePerClick: Required[float]
    invalid: Required[float]


class EventsOverviewPlatformsItemWarningsItem(TypedDict, total=False):
    code: Required[
        Literal["consent_missing", "ad_account_not_selected", "invalid", "refused"]
    ]
    events: Required[int]
    message: Required[str]
    fixUrl: Required[str | None]


class EventsOverviewPlatformsItem(TypedDict, total=False):
    profileId: Required[str]
    accountId: Required[str]
    platform: Required[str]
    accountName: Required[str]
    destinationName: Required[str]
    destinationId: Required[str]
    sentToday: Required[float]
    failedToday: Required[float]
    droppedToday: Required[EventsOverviewPlatformsItemDroppedToday]
    lastSentAt: Required[str | None]
    lastEventName: Required[str | None]
    lastError: Required[str | None]
    fixUrl: Required[str | None]
    warnings: Required[list[EventsOverviewPlatformsItemWarningsItem]]


class EventsOverviewSourcesItem(TypedDict, total=False):
    source: Required[str]
    label: Required[str]
    state: Required[Literal["on", "available", "connect"]]
    eventsToday: Required[float]
    lastSeenAt: Required[str | None]


class EventsOverviewWebsiteOption1StepsItem(TypedDict, total=False):
    name: Required[str]
    label: Required[str]
    count: Required[float]


class EventsOverviewWebsiteOption1(TypedDict, total=False):
    steps: Required[list[EventsOverviewWebsiteOption1StepsItem]]
    recovered: Required[float]
    conversions: Required[float]
    consented: Required[float]
    visits: Required[float]
    bots: Required[float]
    serverPlatforms: Required[list[str]]


class EventsOverviewSitesItemTotalsValue(TypedDict, total=False):
    visits: Required[float]
    bots: Required[float]
    held: Required[float]
    consented: Required[float]
    purchases: Required[float]
    recovered: Required[float]
    leads: Required[float]
    checkouts: Required[float]


class EventsOverviewSitesItem(TypedDict, total=False):
    siteId: Required[str]
    profileId: Required[str]
    hitsToday: Required[float]
    lastActiveOn: Required[str | None]
    eventNamesLastWeek: Required[list[str]]
    totals: Required[dict[str, EventsOverviewSitesItemTotalsValue]]
    sendsNowhere: Required[bool]


class EventsOverviewEventNamesItem(TypedDict, total=False):
    eventName: Required[str]
    serverSources: Required[list[str]]
    fromWebsite: Required[bool]
    websiteToday: Required[float]
    serverToday: Required[float]


class EventsOverview(TypedDict, total=False):
    today: Required[EventsOverviewToday]
    platforms: Required[list[EventsOverviewPlatformsItem]]
    sources: Required[list[EventsOverviewSourcesItem]]
    website: Required[EventsOverviewWebsiteOption1 | None]
    sites: Required[list[EventsOverviewSitesItem]]
    eventNames: Required[list[EventsOverviewEventNamesItem]]


class EventsDailyTotals(TypedDict, total=False):
    conversions: Required[float]
    value: Required[float]
    currency: Required[str | None]
    accepted: Required[float]
    sent: Required[float]
    matched: Required[float]
    counted: Required[float]
    valueSent: Required[float]
    fromAds: Required[float]


class EventsDailyDaysItem(TypedDict, total=False):
    day: Required[str]
    conversions: Required[float]
    value: Required[float]
    valueSent: Required[float]
    fromAds: Required[float]
    matched: Required[float]
    sent: Required[float]
    accepted: Required[float]
    byEvent: Required[dict[str, float]]


class EventsDailyPlatformsItemDaysItem(TypedDict, total=False):
    day: Required[str]
    sent: Required[float]
    accepted: Required[float]


class EventsDailyPlatformsItem(TypedDict, total=False):
    platform: Required[str]
    sent: Required[float]
    accepted: Required[float]
    days: Required[list[EventsDailyPlatformsItemDaysItem]]


class EventsDailyPixelMissedOption1ItemDaysItem(TypedDict, total=False):
    day: Required[str]
    conversions: Required[float]
    missed: Required[float]


class EventsDailyPixelMissedOption1Item(TypedDict, total=False):
    platform: Required[str]
    conversions: Required[float]
    missed: Required[float]
    days: Required[list[EventsDailyPixelMissedOption1ItemDaysItem]]


class EventsDailyBreakdownEventsItem(TypedDict, total=False):
    eventName: Required[str]
    conversions: Required[float]


class EventsDailyBreakdownSourcesItem(TypedDict, total=False):
    source: Required[str]
    conversions: Required[float]


class EventsDailyBreakdownCampaignsItem(TypedDict, total=False):
    platform: Required[str | None]
    campaignId: Required[str | None]
    name: Required[str | None]
    reason: Required[Literal["not_from_an_ad", "campaign_not_found"] | None]
    conversions: Required[float]
    value: Required[float]


class EventsDailyBreakdownAssistantsItemCreditValue(TypedDict, total=False):
    conversions: Required[float]
    value: Required[float]


class EventsDailyBreakdownAssistantsItem(TypedDict, total=False):
    assistant: Required[str]
    conversions: Required[float]
    credit: Required[dict[str, EventsDailyBreakdownAssistantsItemCreditValue]]


class EventsDailyBreakdownAgentsItem(TypedDict, total=False):
    involvement: Required[Literal["executed", "referred"]]
    name: Required[str]
    protocol: Required[str]
    conversions: Required[float]
    value: Required[float]


class EventsDailyBreakdown(TypedDict, total=False):
    events: Required[list[EventsDailyBreakdownEventsItem]]
    sources: Required[list[EventsDailyBreakdownSourcesItem]]
    campaigns: Required[list[EventsDailyBreakdownCampaignsItem]]
    assistants: Required[list[EventsDailyBreakdownAssistantsItem]]
    agents: Required[list[EventsDailyBreakdownAgentsItem]]


class EventsDailyPrevious(TypedDict, total=False):
    totals: Required[EventsDailyTotals]
    days: Required[list[EventsDailyDaysItem]]
    pixelMissed: Required[list[EventsDailyPixelMissedOption1Item] | None]


class EventsDailyDuplicatesRemovedOption1(TypedDict, total=False):
    repeatsNotSent: Required[float]
    pixelCopiesMerged: Required[float]


class EventsDaily(TypedDict, total=False):
    period: Required[Literal["today", "7d", "30d", "90d"]]
    totals: Required[EventsDailyTotals]
    days: Required[list[EventsDailyDaysItem]]
    eventNames: Required[list[str]]
    platforms: Required[list[EventsDailyPlatformsItem]]
    pixelMissed: Required[list[EventsDailyPixelMissedOption1Item] | None]
    breakdown: Required[EventsDailyBreakdown]
    previous: Required[EventsDailyPrevious]
    duplicatesRemoved: Required[EventsDailyDuplicatesRemovedOption1 | None]


class ConversionAuditMonitorScoreHistoryItem(TypedDict, total=False):
    at: Required[str]
    score: Required[float]


class ConversionAuditMonitor(TypedDict, total=False):
    id: Required[str]
    host: Required[str]
    reportUrl: Required[str]
    score: Required[float | None]
    grade: Required[str | None]
    scoreHistory: Required[list[ConversionAuditMonitorScoreHistoryItem]]
    createdAt: Required[str]
    lastCheckedAt: Required[str | None]
    nextCheckAt: Required[str]
    lastAlertedAt: Required[str | None]


class TrackingTagAuditDatasetOption1(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    lastFiredAt: Required[str | None]
    automaticMatching: Required[bool]
    automaticMatchingKeys: Required[list[str]]
    firstPartyCookies: Required[bool | None]


class TrackingTagAuditDatasetsItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    lastFiredAt: Required[str | None]


TrackingTagAuditWindow = TypedDict(
    "TrackingTagAuditWindow",
    {
        "from": "Required[str]",
        "to": "Required[str]",
    },
    total=False,
)


class TrackingTagAuditEventsItemDailyItem(TypedDict, total=False):
    date: Required[str]
    count: Required[float]


class TrackingTagAuditEventsItemMatchKeysItem(TypedDict, total=False):
    key: Required[str]
    coveragePct: Required[float]


class TrackingTagAuditEventsItemDiagnosticsItem(TypedDict, total=False):
    title: Required[str]
    description: Required[str]
    solution: Required[str]
    affectedPct: Required[float]
    affectedEvents: Required[float]
    totalEvents: Required[float]


class TrackingTagAuditEventsItemDedupItem(TypedDict, total=False):
    key: Required[str]
    browserWithKeyPct: Required[float]
    serverWithKeyPct: Required[float]
    browserDedupedPct: Required[float]


class TrackingTagAuditEventsItem(TypedDict, total=False):
    name: Required[str]
    last7Days: Required[float]
    last24Hours: Required[float]
    lastSeenHour: Required[str | None]
    daily: Required[list[TrackingTagAuditEventsItemDailyItem]]
    serverSharePct: Required[float | None]
    matchQuality: Required[float | None]
    matchKeys: Required[list[TrackingTagAuditEventsItemMatchKeysItem]]
    diagnostics: Required[list[TrackingTagAuditEventsItemDiagnosticsItem]]
    dedup: Required[list[TrackingTagAuditEventsItemDedupItem]]


class TrackingTagAuditFindingsItemFix(TypedDict, total=False):
    by: Required[Literal["zernio", "you", "meta"]]
    label: Required[str]
    steps: Required[list[str]]
    url: str


class TrackingTagAuditFindingsItem(TypedDict, total=False):
    id: Required[str]
    severity: Required[Literal["high", "medium", "low"]]
    title: Required[str]
    detail: Required[str]
    eventName: str
    fix: Required[TrackingTagAuditFindingsItemFix]


class TrackingTagAuditUnavailableItem(TypedDict, total=False):
    id: Required[str]
    reason: Required[str]


class TrackingTagAudit(TypedDict, total=False):
    accountId: Required[str]
    adAccountId: Required[str]
    dataset: Required[TrackingTagAuditDatasetOption1 | None]
    datasets: Required[list[TrackingTagAuditDatasetsItem]]
    window: Required[TrackingTagAuditWindow]
    events: Required[list[TrackingTagAuditEventsItem]]
    findings: Required[list[TrackingTagAuditFindingsItem]]
    unavailable: Required[list[TrackingTagAuditUnavailableItem]]
    checkedAt: Required[str]


class DiscoverImapSettingsBody(TypedDict, total=False):
    email: Required[str]


class ConnectImapMailboxBodyImap(TypedDict, total=False):
    host: str
    port: int
    security: Literal["tls", "starttls"]
    username: str
    password: str


class ConnectImapMailboxBodyIdentitiesItem(TypedDict, total=False):
    email: Required[str]
    name: str


class ConnectImapMailboxBody(TypedDict, total=False):
    profileId: Required[str]
    email: Required[str]
    name: str
    password: str
    imap: ConnectImapMailboxBodyImap
    smtp: ConnectImapMailboxBodyImap
    identities: list[ConnectImapMailboxBodyIdentitiesItem]
    dryRun: bool
    allowSelfSignedCertificate: bool
    reconnectAccountId: str
    googleAppPassword: bool


class ListEmailSendAsQuery(TypedDict, total=False):
    accountId: Required[str]


class ListEmailSendAsResponse(TypedDict, total=False):
    data: Required[list[EmailSendAsIdentity]]
    listedBy: Required[Literal["provider", "partial"]]
    providerSignatures: Required[bool]


class DeclareEmailSendAsBody(TypedDict, total=False):
    accountId: Required[str]
    email: Required[str]
    name: str


class RemoveEmailSendAsResponse(TypedDict, total=False):
    email: Required[str]
    deleted: Required[Literal[True]]


class ListEmailSharedMailboxesResponse(TypedDict, total=False):
    data: Required[list[EmailSharedMailbox]]


class AddEmailSharedMailboxBody(TypedDict, total=False):
    accountId: Required[str]
    address: Required[str]
    displayName: str


class ListEmailSignaturesQuery(TypedDict, total=False):
    accountId: str


class ListEmailSignaturesResponse(TypedDict, total=False):
    data: Required[list[EmailSignature]]


class CreateEmailSignatureBody(TypedDict, total=False):
    accountId: str
    name: Required[str]
    html: Required[str]
    text: str
    defaultFor: list[str]


class ImportEmailSignaturesBody(TypedDict, total=False):
    accountId: Required[str]


class UpdateEmailSignatureBody(TypedDict, total=False):
    name: str
    html: str
    text: str | None
    defaultFor: list[str]


class ListEmailDraftsQuery(TypedDict, total=False):
    accountId: Required[str]
    limit: int
    cursor: str


class ListEmailDraftsResponse(TypedDict, total=False):
    data: Required[list[EmailDraft]]
    pagination: Required[PlatformQueryPagePagination]


class CreateEmailDraftBodyAttachmentsItem(TypedDict, total=False):
    filename: Required[str]
    contentType: Required[str]
    url: str
    base64: str
    contentId: str


CreateEmailDraftBody = TypedDict(
    "CreateEmailDraftBody",
    {
        "accountId": "Required[str]",
        "cc": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "bcc": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "replyTo": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "fromName": "str",
        "from": "str",
        "appendSignature": "bool",
        "signatureId": "str",
        "text": "str",
        "html": "str",
        "attachments": "list[CreateEmailDraftBodyAttachmentsItem]",
        "headers": "dict[str, str]",
        "metadata": "dict[str, str]",
        "trackOpens": "bool",
        "trackLinks": "bool",
        "trackReplies": "bool",
        "to": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "subject": "str",
        "inReplyTo": "str",
        "replyAll": "bool",
        "forwardOf": "str",
        "includeAttachments": "bool",
        "excludeAttachmentIds": "list[str]",
    },
    total=False,
)


class UpdateEmailDraftBody(TypedDict, total=False):
    accountId: Required[str]
    to: list[ConnectImapMailboxBodyIdentitiesItem]
    cc: list[ConnectImapMailboxBodyIdentitiesItem]
    bcc: list[ConnectImapMailboxBodyIdentitiesItem]
    replyTo: list[ConnectImapMailboxBodyIdentitiesItem]
    subject: str
    text: str
    html: str
    attachments: list[CreateEmailDraftBodyAttachmentsItem]
    signatureId: str | None


ListEmailMessagesQuery = TypedDict(
    "ListEmailMessagesQuery",
    {
        "accountId": "Required[str]",
        "limit": "int",
        "cursor": "str",
        "folder": "str",
        "unread": "bool",
        "starred": "bool",
        "hasAttachment": "bool",
        "subject": "str",
        "from": "str",
        "to": "str",
        "cc": "str",
        "bcc": "str",
        "anyEmail": "str",
        "after": "str",
        "before": "str",
        "searchQueryNative": "str",
        "sortOrder": 'Literal["asc", "desc"]',
    },
    total=False,
)


class ListEmailMessagesResponse(TypedDict, total=False):
    data: Required[list[EmailMessage]]
    pagination: Required[PlatformQueryPagePagination]
    filteredClientSide: Required[list[str]]


SendEmailMessageBody = TypedDict(
    "SendEmailMessageBody",
    {
        "accountId": "Required[str]",
        "to": "Required[list[ConnectImapMailboxBodyIdentitiesItem]]",
        "subject": "Required[str]",
        "replyToMessageId": "str",
        "cc": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "bcc": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "replyTo": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "fromName": "str",
        "from": "str",
        "appendSignature": "bool",
        "signatureId": "str",
        "text": "str",
        "html": "str",
        "attachments": "list[CreateEmailDraftBodyAttachmentsItem]",
        "headers": "dict[str, str]",
        "metadata": "dict[str, str]",
        "trackOpens": "bool",
        "trackLinks": "bool",
        "trackReplies": "bool",
    },
    total=False,
)

ReplyToEmailMessageBody = TypedDict(
    "ReplyToEmailMessageBody",
    {
        "accountId": "Required[str]",
        "to": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "subject": "str",
        "mode": 'Literal["reply", "replyAll"]',
        "cc": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "bcc": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "replyTo": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "fromName": "str",
        "from": "str",
        "appendSignature": "bool",
        "signatureId": "str",
        "text": "str",
        "html": "str",
        "attachments": "list[CreateEmailDraftBodyAttachmentsItem]",
        "headers": "dict[str, str]",
        "metadata": "dict[str, str]",
        "trackOpens": "bool",
        "trackLinks": "bool",
        "trackReplies": "bool",
    },
    total=False,
)

ForwardEmailMessageBody = TypedDict(
    "ForwardEmailMessageBody",
    {
        "accountId": "Required[str]",
        "to": "Required[list[ConnectImapMailboxBodyIdentitiesItem]]",
        "subject": "str",
        "includeAttachments": "bool",
        "excludeAttachmentIds": "list[str]",
        "cc": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "bcc": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "replyTo": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "fromName": "str",
        "from": "str",
        "appendSignature": "bool",
        "signatureId": "str",
        "text": "str",
        "html": "str",
        "attachments": "list[CreateEmailDraftBodyAttachmentsItem]",
        "headers": "dict[str, str]",
        "metadata": "dict[str, str]",
        "trackOpens": "bool",
        "trackLinks": "bool",
        "trackReplies": "bool",
    },
    total=False,
)


class ListScheduledEmailMessagesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    accountId: Required[str]
    status: Literal["scheduled", "sending", "sent", "failed", "cancelled"]


class ListScheduledEmailMessagesResponse(TypedDict, total=False):
    data: Required[list[ScheduledEmail]]
    pagination: Required[PlatformQueryPagePagination]


ScheduleEmailMessageBody = TypedDict(
    "ScheduleEmailMessageBody",
    {
        "accountId": "Required[str]",
        "to": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "subject": "str",
        "replyToMessageId": "str",
        "cc": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "bcc": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "replyTo": "list[ConnectImapMailboxBodyIdentitiesItem]",
        "fromName": "str",
        "from": "str",
        "appendSignature": "bool",
        "signatureId": "str",
        "text": "str",
        "html": "str",
        "attachments": "list[CreateEmailDraftBodyAttachmentsItem]",
        "headers": "dict[str, str]",
        "metadata": "dict[str, str]",
        "trackOpens": "bool",
        "trackLinks": "bool",
        "trackReplies": "bool",
        "mode": 'Literal["reply", "replyAll"]',
        "scheduledFor": "Required[str]",
        "holdAsDraft": "bool",
        "draftId": "str",
    },
    total=False,
)


class GetEmailMessageQuery(TypedDict, total=False):
    accountId: Required[str]
    includeHeaders: bool
    raw: bool
    clean: bool


class UpdateEmailMessageBody(TypedDict, total=False):
    accountId: Required[str]
    unread: bool
    starred: bool
    folder: str
    addLabels: list[str]
    removeLabels: list[str]


class GetEmailThreadQuery(TypedDict, total=False):
    accountId: Required[str]
    clean: bool


class ListEmailLabelsResponse(TypedDict, total=False):
    data: Required[list[EmailLabel]]


class CreateEmailLabelBody(TypedDict, total=False):
    accountId: Required[str]
    name: Required[str]
    color: EmailLabelColorOption1


class ListEmailThreadsResponse(TypedDict, total=False):
    data: Required[list[EmailThread]]
    pagination: Required[PlatformQueryPagePagination]
    filteredClientSide: Required[list[str]]


class ListEmailFoldersResponse(TypedDict, total=False):
    data: Required[list[EmailFolder]]
    stale: Required[bool]
    asOf: Required[str | None]


class SearchAddressBookPeopleQuery(TypedDict, total=False):
    accountId: Required[str]
    q: Required[str]
    limit: int


class SearchAddressBookPeopleResponseSourcesItem(TypedDict, total=False):
    source: Required[Literal["contacts", "other", "directory"]]
    searched: Required[bool]
    error: str


class SearchAddressBookPeopleResponse(TypedDict, total=False):
    data: Required[list[AddressBookPerson]]
    sources: Required[list[SearchAddressBookPeopleResponseSourcesItem]]


class ListAddressBookGroupsResponse(TypedDict, total=False):
    data: Required[list[AddressBookGroup]]


class UpdateConnectionSettingsBodyWelcomeScreenTheme(TypedDict, total=False):
    heading: str
    trustLine: str
    consentLine: str
    statusLine: str
    buttonLabel: str
    successHeading: str
    successBody: str
    errorHeading: str
    errorBody: str
    primaryColor: str
    accentColor: str
    pageColor: str
    cardColor: str
    textColor: str
    cornerRadius: int
    font: Literal["sans", "serif", "mono"]
    bannerStyle: Literal["waves", "solid", "plain", "halftone"]
    trustLineIcon: Literal[
        "shield", "lock", "link", "check", "user", "sparkles", "none"
    ]
    consentLineIcon: Literal[
        "shield", "lock", "link", "check", "user", "sparkles", "none"
    ]
    hide: list[
        Literal[
            "heading",
            "trustLine",
            "consentLine",
            "statusLine",
            "successBody",
            "errorBody",
        ]
    ]
    termsUrl: str
    privacyUrl: str


class UpdateConnectionSettingsBodyWelcomeScreen(TypedDict, total=False):
    showByDefault: Required[bool]
    brandName: str
    logoUrl: str
    theme: UpdateConnectionSettingsBodyWelcomeScreenTheme


class UpdateConnectionSettingsBody(TypedDict, total=False):
    welcomeScreen: Required[UpdateConnectionSettingsBodyWelcomeScreen]


class ListOAuthAppsQuery(TypedDict, total=False):
    limit: int
    cursor: str


class ListOAuthAppsResponseMetaPlatformsItemScopeAreasItem(TypedDict, total=False):
    area: Required[str]
    scopes: Required[list[str]]


class ListOAuthAppsResponseMetaPlatformsItem(TypedDict, total=False):
    platform: Required[str]
    redirectUri: Required[str]
    coreScopes: Required[list[str]]
    scopeAreas: Required[list[ListOAuthAppsResponseMetaPlatformsItemScopeAreasItem]]
    webhookRegisteredWith: Required[Literal["oauth-app", "meta-app"] | None]


class ListOAuthAppsResponseMeta(TypedDict, total=False):
    platforms: Required[list[ListOAuthAppsResponseMetaPlatformsItem]]


class ListOAuthAppsResponse(TypedDict, total=False):
    data: Required[list[OAuthApp]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListOAuthAppsResponseMeta]


class CreateOAuthAppBody(TypedDict, total=False):
    label: Required[str]
    clientSecret: Required[str]
    metaAppId: str
    metaAppSecret: str
    slackSigningSecret: str
    scopeAreas: list[
        Literal[
            "posting",
            "analytics",
            "comments",
            "messaging",
            "comments_read",
            "messaging_read",
            "ads",
            "ads_read",
            "email",
            "shared_mailboxes",
            "calendar",
            "files",
            "contacts",
            "directory",
        ]
    ]
    callbackOnConnectDomain: bool
    platform: Required[str]
    clientId: Required[str]


class UpdateOAuthAppBody(TypedDict, total=False):
    label: str
    clientSecret: str
    metaAppId: str
    metaAppSecret: str
    slackSigningSecret: str
    scopeAreas: list[
        Literal[
            "posting",
            "analytics",
            "comments",
            "messaging",
            "comments_read",
            "messaging_read",
            "ads",
            "ads_read",
            "email",
            "shared_mailboxes",
            "calendar",
            "files",
            "contacts",
            "directory",
        ]
    ]
    callbackOnConnectDomain: bool


class DeleteOAuthAppQuery(TypedDict, total=False):
    confirm: bool


class DeleteOAuthAppResponse(TypedDict, total=False):
    disconnectedAccounts: Required[int]


class ListConnectionInvitesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: str


class ListConnectionInvitesResponse(TypedDict, total=False):
    data: Required[list[ConnectInvite]]
    pagination: Required[PlatformQueryPagePagination]


class CreateConnectionInviteBody(TypedDict, total=False):
    profileId: Required[str]
    platform: Required[
        Literal[
            "facebook",
            "instagram",
            "linkedin",
            "twitter",
            "threads",
            "tiktok",
            "youtube",
            "pinterest",
            "bluesky",
            "snapchat",
            "googlebusiness",
        ]
    ]
    accountId: str
    loginMethod: Literal["instagram_login", "facebook_login"]
    expiresInDays: int


class ListConnectionDomainsResponse(TypedDict, total=False):
    data: Required[list[ConnectionDomain]]
    pagination: Required[PlatformQueryPagePagination]


class CreateConnectionDomainBody(TypedDict, total=False):
    hostname: Required[str]


class UpdateConnectionDomainBody(TypedDict, total=False):
    connectEnabled: Required[bool]


class ListConnectionOrganizationsResponse(TypedDict, total=False):
    data: Required[list[OrganizationConnection]]
    pagination: Required[PlatformQueryPagePagination]


class CreateConnectionOrganizationBodyOption1(TypedDict, total=False):
    provider: Required[Literal["google"]]
    profileId: Required[str]
    scopes: Required[list[Literal["email", "calendar", "files", "contacts"]]]
    allowedEmails: list[str]
    domain: Required[str]
    adminEmail: str


class CreateConnectionOrganizationBodyOption2(TypedDict, total=False):
    provider: Required[Literal["microsoft"]]
    profileId: Required[str]
    scopes: Required[list[Literal["email", "calendar", "files", "contacts"]]]
    allowedEmails: list[str]
    redirectUrl: str


class UpdateConnectionOrganizationBody(TypedDict, total=False):
    allowedEmails: list[str] | None
    adminEmail: str | None


class DeleteConnectionOrganizationResponse(TypedDict, total=False):
    id: Required[str]
    deleted: Required[Literal[True]]
    mailboxAccountIds: Required[list[str]]


class CreateConnectionOrganizationCheckBody(TypedDict, total=False):
    email: str


class ListConnectionOrganizationUsersResponse(TypedDict, total=False):
    data: Required[list[OrganizationUser]]
    pagination: Required[PlatformQueryPagePagination]


class CreateConnectionBodyOption1(TypedDict, total=False):
    platform: Required[Literal["openaiads"]]
    profileId: Required[str]
    apiKey: Required[str]


class CreateConnectionBodyOption2(TypedDict, total=False):
    platform: Required[Literal["whopads"]]
    profileId: Required[str]
    apiKey: Required[str]


class CreateConnectionBodyOption3(TypedDict, total=False):
    platform: Required[Literal["bluesky"]]
    profileId: Required[str]
    identifier: Required[str]
    appPassword: Required[str]


class CreateConnectionBodyOption4(TypedDict, total=False):
    platform: Required[Literal["awin"]]
    profileId: Required[str]
    apiKey: Required[str]
    advertiserId: Required[str]
    name: str


class CreateConnectionBodyOption5(TypedDict, total=False):
    platform: Required[Literal["klaviyo"]]
    profileId: Required[str]
    apiKey: Required[str]
    name: str


class CreateConnectionBodyOption6(TypedDict, total=False):
    platform: Required[Literal["mailchimp"]]
    profileId: Required[str]
    apiKey: Required[str]
    name: str


class CreateConnectionBodyOption7(TypedDict, total=False):
    platform: Required[Literal["customendpoint"]]
    profileId: Required[str]
    url: Required[str]
    headers: dict[str, str]
    signingSecret: Required[str]
    name: str


class CreateConnectionBodyOption8(TypedDict, total=False):
    platform: Required[Literal["impact"]]
    profileId: Required[str]
    accountSid: Required[str]
    authToken: Required[str]
    programId: Required[str]
    eventTypeId: Required[str]
    name: str


class CreateConnectionBodyOption9(TypedDict, total=False):
    platform: Required[Literal["attentive"]]
    profileId: Required[str]
    apiKey: Required[str]
    name: str


class CreateConnectionBodyOption10(TypedDict, total=False):
    platform: Required[Literal["tradedeskads"]]
    profileId: Required[str]
    advertiserId: Required[str]
    trackerId: Required[str]
    name: str


class CreateConnectionBodyOption11(TypedDict, total=False):
    platform: Required[Literal["tradedeskdsp"]]
    profileId: Required[str]
    partnerId: Required[str]
    apiToken: Required[str]
    adAccountIds: list[str]
    name: str


class CreateConnectionBodyOption12(TypedDict, total=False):
    platform: Required[Literal["outbrainads"]]
    profileId: Required[str]
    outbrainMarketerId: Required[str]
    name: str


class CreateConnectionBodyOption13(TypedDict, total=False):
    platform: Required[Literal["criteoads"]]
    profileId: Required[str]
    criteoPartnerId: Required[str]
    name: str


class CreateConnectionBodyOption14(TypedDict, total=False):
    platform: Required[Literal["spotifyads"]]
    profileId: Required[str]
    accessToken: Required[str]
    spotifyConnectionId: Required[str]
    name: str


class CreateConnectionBodyOption15(TypedDict, total=False):
    platform: Required[Literal["quoraads"]]
    profileId: Required[str]
    accessToken: Required[str]
    quoraAccountId: Required[str]
    name: str


class CreateConnectionBodyOption16(TypedDict, total=False):
    platform: Required[Literal["nextdoorads"]]
    profileId: Required[str]
    accessToken: Required[str]
    nextdoorPixelId: Required[str]
    name: str


class CreateConnectionBodyOption17(TypedDict, total=False):
    platform: Required[Literal["adrollads"]]
    profileId: Required[str]
    accessToken: Required[str]
    advertisableEid: Required[str]
    pixelEid: Required[str]
    name: str


class CreateConnectionBodyOption18(TypedDict, total=False):
    platform: Required[Literal["taboolaads"]]
    profileId: Required[str]
    taboolaAccountId: Required[str]
    clientId: str
    clientSecret: str
    name: str


class CreateConnectionBodyOption19(TypedDict, total=False):
    platform: Required[Literal["line"]]
    profileId: Required[str]
    channelId: Required[str]
    channelSecret: Required[str]


class CreateConnectionBodyOption20(TypedDict, total=False):
    platform: Required[Literal["wechat"]]
    profileId: Required[str]
    appId: Required[str]
    appSecret: Required[str]
    displayName: str


class CreateConnectionBodyOption21(TypedDict, total=False):
    platform: Required[Literal["telegram"]]
    profileId: Required[str]
    chatId: Required[str]


class CreateConnectionBodyOption22(TypedDict, total=False):
    platform: Required[Literal["applovinads"]]
    profileId: Required[str]
    apiKey: str
    eventKey: str
    campaignApiKey: str
    accountId: str
    reportKey: str
    reconnectAccountId: str
    name: str


class CreateConnectionBodyOption23(TypedDict, total=False):
    platform: Required[Literal["paddle"]]
    profileId: Required[str]
    apiKey: Required[str]
    name: str


class CreateConnectionBodyOption24(TypedDict, total=False):
    platform: Required[Literal["chargebee"]]
    profileId: Required[str]
    site: Required[str]
    apiKey: Required[str]
    name: str


class CreateConnectionBodyOption25(TypedDict, total=False):
    platform: Required[
        Literal[
            "tiktok",
            "youtube",
            "twitter",
            "threads",
            "linkedin",
            "facebook",
            "snapchat",
            "pinterest",
            "discord",
        ]
    ]
    profileId: Required[str]
    reconnectAccountId: str
    redirectUrl: Required[str]
    scopes: list[
        Literal[
            "posting",
            "analytics",
            "comments",
            "messaging",
            "comments_read",
            "messaging_read",
            "ads",
            "ads_read",
            "email",
            "shared_mailboxes",
            "calendar",
            "files",
            "contacts",
            "directory",
        ]
    ]
    oauthAppId: str


class CreateConnectionBodyOption26(TypedDict, total=False):
    platform: Required[Literal["googlebusiness"]]
    profileId: Required[str]
    reconnectAccountId: str
    redirectUrl: str
    scopes: list[
        Literal[
            "posting",
            "analytics",
            "comments",
            "messaging",
            "comments_read",
            "messaging_read",
            "ads",
            "ads_read",
            "email",
            "shared_mailboxes",
            "calendar",
            "files",
            "contacts",
            "directory",
        ]
    ]
    oauthAppId: str
    fromAccountId: str
    locationId: str
    googleAccountId: str


class CreateConnectionBodyOption27(TypedDict, total=False):
    platform: Required[Literal["google", "microsoft"]]
    profileId: Required[str]
    reconnectAccountId: str
    redirectUrl: str
    scopes: list[
        Literal[
            "posting",
            "analytics",
            "comments",
            "messaging",
            "comments_read",
            "messaging_read",
            "ads",
            "ads_read",
            "email",
            "shared_mailboxes",
            "calendar",
            "files",
            "contacts",
            "directory",
        ]
    ]
    oauthAppId: str
    fromOrgConnectionId: str
    email: str
    name: str


class CreateConnectionBodyOption28(TypedDict, total=False):
    platform: Required[Literal["whatsapp"]]
    profileId: Required[str]
    reconnectAccountId: str
    redirectUrl: str
    accessToken: str
    wabaId: str
    phoneNumberId: str
    pin: str
    oauthAppId: str
    code: str
    isCoexistence: bool
    expectedPhoneNumber: str


class CreateConnectionBodyOption29(TypedDict, total=False):
    platform: Required[Literal["instagram"]]
    profileId: Required[str]
    reconnectAccountId: str
    redirectUrl: Required[str]
    scopes: list[
        Literal[
            "posting",
            "analytics",
            "comments",
            "messaging",
            "comments_read",
            "messaging_read",
            "ads",
            "ads_read",
            "email",
            "shared_mailboxes",
            "calendar",
            "files",
            "contacts",
            "directory",
        ]
    ]
    oauthAppId: str
    loginMethod: Literal["instagram_login", "facebook_login"]


class CreateConnectionBodyOption30(TypedDict, total=False):
    platform: Required[Literal["slack"]]
    profileId: Required[str]
    reconnectAccountId: str
    redirectUrl: str
    scopes: list[
        Literal[
            "posting",
            "analytics",
            "comments",
            "messaging",
            "comments_read",
            "messaging_read",
            "ads",
            "ads_read",
            "email",
            "shared_mailboxes",
            "calendar",
            "files",
            "contacts",
            "directory",
        ]
    ]
    oauthAppId: str
    fromAccountId: str


class CreateConnectionBodyOption31(TypedDict, total=False):
    platform: Required[
        Literal[
            "googleanalytics",
            "googlesearchconsole",
            "campaignmanager360",
            "googletagmanager",
            "amazonads",
            "hubspot",
            "stripe",
            "wix",
            "salesforce",
            "gohighlevel",
        ]
    ]
    profileId: Required[str]
    reconnectAccountId: str
    redirectUrl: Required[str]
    region: Literal["NA", "EU", "FE"]
    access: Literal["ads", "ads_read"]
    environment: Literal["production", "sandbox"]


class CreateConnectionBodyOption32(TypedDict, total=False):
    platform: Required[Literal["wordpress"]]
    profileId: Required[str]
    reconnectAccountId: str
    redirectUrl: str
    siteUrl: str
    username: str
    applicationPassword: str


class CreateConnectionBodyOption33(TypedDict, total=False):
    platform: Required[Literal["webflow"]]
    profileId: Required[str]
    reconnectAccountId: str
    redirectUrl: str
    siteToken: str


class CreateConnectionBodyOption34(TypedDict, total=False):
    platform: Required[Literal["shopify"]]
    profileId: Required[str]
    shop: Required[str]
    accessToken: str
    redirectUrl: str


class CreateConnectionBodyOption35(TypedDict, total=False):
    platform: Required[Literal["email"]]
    profileId: Required[str]
    reconnectAccountId: str
    redirectUrl: Required[str]
    email: str
    name: str


class CreateConnectionBodyOption36(TypedDict, total=False):
    platform: Required[Literal["linkedinads", "pinterestads"]]
    profileId: Required[str]
    accountId: str
    adAccountIds: list[str]
    reconnectAccountId: str


class CreateConnectionBodyOption37(TypedDict, total=False):
    platform: Required[Literal["metaads"]]
    profileId: Required[str]
    accountId: str
    adAccountIds: list[str]
    reconnectAccountId: str
    redirectUrl: str
    loginMode: Literal["business"]
    pageId: str
    permissionLevel: Literal["full", "advertise"]


class CreateConnectionBodyOption38(TypedDict, total=False):
    platform: Required[Literal["tiktokads"]]
    profileId: Required[str]
    redirectUrl: Required[str]
    accountId: str
    adAccountIds: list[str]
    access: Literal["ads", "ads_read"]


class CreateConnectionBodyOption39(TypedDict, total=False):
    platform: Required[Literal["xads"]]
    profileId: Required[str]
    redirectUrl: Required[str]
    accountId: Required[str]
    access: Literal["ads", "ads_read"]


class CreateConnectionBodyOption40(TypedDict, total=False):
    platform: Required[Literal["googleads"]]
    profileId: Required[str]
    redirectUrl: Required[str]
    adAccountIds: list[str]
    access: Literal["ads", "ads_read"]


class CreateConnectionBodyOption41(TypedDict, total=False):
    platform: Required[Literal["redditads"]]
    profileId: Required[str]
    redirectUrl: Required[str]
    adAccountIds: list[str]


class CreateConnectionBodyOption42(TypedDict, total=False):
    platform: Required[Literal["microsoftads"]]
    profileId: Required[str]
    redirectUrl: Required[str]
    adAccountIds: list[str]
    identityProvider: Literal["microsoft", "google"]
    access: Literal["ads", "ads_read"]


class CreateConnectionBodyOption43(TypedDict, total=False):
    platform: Required[Literal["snapchatads"]]
    profileId: Required[str]
    redirectUrl: str
    adAccountIds: list[str]
    access: Literal["ads", "ads_read"]
    accessToken: str
    pixelId: str
    name: str


class CompleteConnectionBody(TypedDict, total=False):
    optionIds: Required[list[str]]


class CreateConnectionCodeBody(TypedDict, total=False):
    code: Required[str]
    state: Required[str]


class ListAccountsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: str
    platform: str
    status: Literal["connected", "disconnected", "parked"]
    includeOverLimit: bool
    include: str


class ListAccountsResponse(TypedDict, total=False):
    data: Required[list[Account]]
    pagination: Required[PlatformQueryPagePagination]


class ListAccountHealthQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: str
    platform: str
    status: Literal["healthy", "warning", "error"]
    include: str


class ListAccountHealthResponse(TypedDict, total=False):
    data: Required[list[AccountHealth]]
    pagination: Required[PlatformQueryPagePagination]
    summary: AccountHealthSummary


class ListAccountGroupsResponse(TypedDict, total=False):
    data: Required[list[AccountGroup]]
    pagination: Required[PlatformQueryPagePagination]


class CreateAccountGroupBody(TypedDict, total=False):
    name: Required[str]
    accountIds: Required[list[str]]


class UpdateAccountGroupBody(TypedDict, total=False):
    name: str
    accountIds: list[str]


class GetAccountQuery(TypedDict, total=False):
    include: str


class UpdateAccountBodyXCapabilities(TypedDict, total=False):
    analytics: bool
    inbox: bool


class UpdateAccountBody(TypedDict, total=False):
    username: str
    displayName: str
    xCapabilities: UpdateAccountBodyXCapabilities
    metaAdsSyncEnabled: bool


class DeleteAccountQuery(TypedDict, total=False):
    purge: bool


class ListAccountPostsResponse(TypedDict, total=False):
    data: Required[list[AccountPost]]
    pagination: Required[PlatformQueryPagePagination]


class ListExternalPostsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    include: str


class ListExternalPostsResponsePagination(TypedDict, total=False):
    nextCursor: Required[str | None]
    hasMore: Required[bool]
    total: ListTotal


class ListExternalPostsResponse(TypedDict, total=False):
    data: Required[list[ExternalPost]]
    pagination: Required[ListExternalPostsResponsePagination]


class ListPostReactionsResponse(TypedDict, total=False):
    platform: Required[Literal["facebook", "linkedin"]]
    postId: Required[str]
    total: Required[float | None]
    byType: Required[dict[str, float] | None]
    data: Required[list[PostReaction]]
    pagination: Required[PlatformQueryPagePagination]


class CreateExternalPostsSyncBody(TypedDict, total=False):
    url: str
    postId: str


class GetYouTubeVideoCaptionsQuery(TypedDict, total=False):
    language: str
    format: Literal["json", "srt"]
    refresh: bool


class CreateAccountProfileMoveBody(TypedDict, total=False):
    profileId: Required[str]


class GetAccountRelationshipQuery(TypedDict, total=False):
    refresh: bool


class GetAccountAdminConsentUrlQuery(TypedDict, total=False):
    redirectUrl: str


class GetAccountAdminConsentUrlResponse(TypedDict, total=False):
    adminConsentUrl: Required[str]


class UpdateAccountSettingsBodyOption1(TypedDict, total=False):
    platform: Required[Literal["stripe"]]
    forwardSales: Required[bool]


class UpdateAccountSettingsBodyOption2(TypedDict, total=False):
    platform: Required[Literal["salesforce"]]
    syncContacts: bool
    logMessages: bool
    createAs: Literal["lead", "contact"]
    logDeliveryStatus: bool
    useOpportunitiesInResults: bool
    reportOpportunitiesToAds: bool


class UpdateAccountSettingsBodyOption3(TypedDict, total=False):
    platform: Required[Literal["hubspot"]]
    syncContacts: bool
    logMessages: bool
    logDeliveryStatus: bool
    contactDefaults: dict[str, str]
    reportDeals: bool
    useDealsAsResults: bool
    qualifiedLeads: AccountSettingsOption3SettingsQualifiedLeadsOption1


class UpdateAccountSettingsBodyOption4(TypedDict, total=False):
    platform: Required[Literal["gohighlevel"]]
    relayConversions: bool
    writeBackAttribution: bool
    reportToAds: bool
    syncContacts: bool
    logMessages: bool
    logDeliveryStatus: bool
    syncAdLeads: bool
    mirrorConversations: bool


class UpdateAccountSettingsBodyOption5(TypedDict, total=False):
    platform: Required[Literal["slack"]]
    defaultUsername: str
    defaultIconUrl: str
    applyToWorkspace: bool


class UpdateAccountSettingsBodyOption6(TypedDict, total=False):
    platform: Required[Literal["discord"]]
    webhookUsername: str
    webhookAvatarUrl: str


class UpdateAccountSettingsBodyOption7(TypedDict, total=False):
    platform: Required[Literal["bluesky"]]
    defaultLangs: Required[list[str] | None]


class UpdateAccountSettingsBodyOption8(TypedDict, total=False):
    platform: Required[Literal["shopify"]]
    forwardOrders: Required[bool]


class UpdateAccountSettingsBodyOption9(TypedDict, total=False):
    platform: Required[Literal["wordpress"]]
    forwardOrders: Required[bool]


class UpdateAccountSettingsBodyOption10(TypedDict, total=False):
    platform: Required[Literal["paddle"]]
    forwardSales: Required[bool]


class UpdateAccountSettingsBodyOption11(TypedDict, total=False):
    platform: Required[Literal["whopads"]]
    forwardSales: Required[bool]


class UpdateAccountSettingsBodyOption12(TypedDict, total=False):
    platform: Required[Literal["chargebee"]]
    forwardSales: Required[bool]


class CreateBusinessAgentOnboardingResponse(TypedDict, total=False):
    agentId: Required[str]


class GetBusinessAgentSettingsQuery(TypedDict, total=False):
    agentId: str


class UpdateBusinessAgentSettingsBodyRollout(TypedDict, total=False):
    enabled: Required[bool]


class UpdateBusinessAgentSettingsBodyHandoff(TypedDict, total=False):
    enabled: Required[bool]
    message: str
    message_selection: Literal["DEFAULT", "AGENT", "CUSTOM"]


class UpdateBusinessAgentSettingsBodyFollowup(TypedDict, total=False):
    enabled: Required[bool]
    followup_interval_in_seconds: Literal[0, 300, 900, 1800, 3600, 7200, 28800, 86400]
    message: str


class UpdateBusinessAgentSettingsBody(TypedDict, total=False):
    rollout: UpdateBusinessAgentSettingsBodyRollout
    handoff: UpdateBusinessAgentSettingsBodyHandoff
    followup: UpdateBusinessAgentSettingsBodyFollowup
    ai_audience: Literal["EVERYONE", "ALLOWLISTED_ONLY"]
    never_say_phrases: list[str]


class UpdateBusinessAgentBudgetBodyBudgetsItem(TypedDict, total=False):
    budget_id: str
    unit_type: Required[Literal["token", "ai_turn"]]
    time_window: Required[
        Literal["one_day", "seven_days", "fourteen_days", "thirty_days"]
    ]
    max_budget: Required[int]


class UpdateBusinessAgentBudgetBody(TypedDict, total=False):
    budgets: Required[list[UpdateBusinessAgentBudgetBodyBudgetsItem]]


class UpdateBusinessAgentBusinessInformationBodyContactInfo(TypedDict, total=False):
    email: str
    hours_of_operation: str
    address: str


class UpdateBusinessAgentBusinessInformationBody(TypedDict, total=False):
    payment_method: str
    return_policy: str
    purchase_info: str
    delivery_and_shipping: str
    business_description: str
    contact_info: UpdateBusinessAgentBusinessInformationBodyContactInfo


class DeleteBusinessAgentBusinessInformationResponse(TypedDict, total=False):
    reset: Required[Literal[True]]


class UpdateMessagingProfileBodyMenuOption1ItemButtonsItem(TypedDict, total=False):
    type: Required[Literal["postback", "web_url"]]
    title: Required[str]
    payload: str
    url: str
    webviewHeightRatio: Literal["compact", "tall", "full"]


class UpdateMessagingProfileBodyMenuOption1Item(TypedDict, total=False):
    locale: Required[str]
    composerInputDisabled: bool
    buttons: Required[list[UpdateMessagingProfileBodyMenuOption1ItemButtonsItem]]


class UpdateMessagingProfileBody(TypedDict, total=False):
    menu: list[UpdateMessagingProfileBodyMenuOption1Item] | None
    getStarted: MessagingProfileGetStartedOption1 | None
    greeting: list[MessagingProfileGreetingOption1Item] | None
    iceBreakers: list[MessagingProfileIceBreakersOption1Item] | None
    commands: list[MessagingProfileCommandsOption1Item] | None


class ListAccountStoriesQuery(TypedDict, total=False):
    type: Literal["story", "live"]
    includeExpired: bool
    limit: int


class ListAccountStoriesResponse(TypedDict, total=False):
    data: Required[list[AccountStory]]


class GetPublishingLimitsQuery(TypedDict, total=False):
    mediaType: Literal["video", "photo"]


class GetProfileLookupQuery(TypedDict, total=False):
    username: str
    url: str
    displayName: str
    limit: int


class ListSoundsQuery(TypedDict, total=False):
    type: Literal["music", "original_sound"]
    q: str
    countryCode: str


class ListSoundsResponse(TypedDict, total=False):
    data: Required[list[Sound]]


class SearchPlacesQuery(TypedDict, total=False):
    query: Required[str]


class SearchPlacesResponse(TypedDict, total=False):
    data: Required[list[Place]]


class ListAccountMentionsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    type: Literal["tagged", "visitor"]


class ListAccountMentionsResponse(TypedDict, total=False):
    data: Required[list[AccountMention]]
    pagination: Required[PlatformQueryPagePagination]


class GetAccountMentionQuery(TypedDict, total=False):
    kind: Required[Literal["media", "comment"]]


class ListSlackWorkspaceMembersQuery(TypedDict, total=False):
    search: str
    limit: int


class CreateAccountDestinationValidationBodyStorefrontAddress(TypedDict, total=False):
    regionCode: Required[str]
    languageCode: str
    postalCode: str
    administrativeArea: str
    locality: str
    addressLines: Required[list[str]]


class CreateAccountDestinationValidationBodyServiceAreaPlacesPlaceInfosItem(
    TypedDict, total=False
):
    placeName: Required[str]
    placeId: Required[str]


class CreateAccountDestinationValidationBodyServiceAreaPlaces(TypedDict, total=False):
    placeInfos: Required[
        list[CreateAccountDestinationValidationBodyServiceAreaPlacesPlaceInfosItem]
    ]


class CreateAccountDestinationValidationBodyServiceArea(TypedDict, total=False):
    businessType: Required[
        Literal["CUSTOMER_LOCATION_ONLY", "CUSTOMER_AND_BUSINESS_LOCATION"]
    ]
    regionCode: str
    places: CreateAccountDestinationValidationBodyServiceAreaPlaces


class CreateAccountDestinationValidationBody(TypedDict, total=False):
    kind: Required[Literal["location"]]
    title: Required[str]
    languageCode: Required[str]
    primaryCategory: Required[str]
    additionalCategories: list[str]
    storefrontAddress: CreateAccountDestinationValidationBodyStorefrontAddress
    serviceArea: CreateAccountDestinationValidationBodyServiceArea
    phone: str
    websiteUri: str
    description: str
    regularHours: dict[str, JsonValue]


class ListAccountDestinationsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    search: str
    refresh: bool


class ListAccountDestinationsResponse(TypedDict, total=False):
    data: Required[list[AccountDestination]]
    pagination: Required[PlatformQueryPagePagination]


class CreateAccountDestinationBodyOption1(TypedDict, total=False):
    kind: Required[Literal["board"]]
    name: Required[str]
    description: str
    privacy: Literal["PUBLIC", "PROTECTED", "SECRET"]


class CreateAccountDestinationBodyOption2(TypedDict, total=False):
    kind: Required[Literal["playlist"]]
    name: Required[str]
    description: str
    privacy: Literal["private", "public", "unlisted"]


class UpdateDefaultAccountDestinationBody(TypedDict, total=False):
    id: Required[str]
    googleAccountId: str


class ListBusinessAgentFaqsResponse(TypedDict, total=False):
    data: Required[list[BusinessAgentFaq]]


class CreateBusinessAgentFaqBody(TypedDict, total=False):
    question: Required[str]
    answer: Required[str]
    metadata: dict[str, str]


class DeleteBusinessAgentFaqResponse(TypedDict, total=False):
    deleted: Required[Literal[True]]


class ListBusinessAgentWebsitesResponse(TypedDict, total=False):
    data: Required[list[BusinessAgentWebsite]]


class CreateBusinessAgentWebsiteBody(TypedDict, total=False):
    url: Required[str]
    included_sub_domains: list[str]
    included_url_patterns: list[str]
    excluded_sub_domains: list[str]
    excluded_url_patterns: list[str]
    single_urls: list[str]


class ListBusinessAgentFilesResponse(TypedDict, total=False):
    data: Required[list[BusinessAgentFile]]


class CreateBusinessAgentFileBody(TypedDict, total=False):
    url: Required[str]
    fileName: str


class ListBusinessAgentSkillsResponse(TypedDict, total=False):
    data: Required[list[BusinessAgentSkill]]


class CreateBusinessAgentSkillBody(TypedDict, total=False):
    title: str
    description: str
    skill: Required[str]


class ListBusinessAgentUiSkillsResponse(TypedDict, total=False):
    data: Required[list[BusinessAgentUiSkill]]
    pagination: Required[PlatformQueryPagePagination]


class CreateBusinessAgentUiSkillBody(TypedDict, total=False):
    title: str
    component_type: Required[
        Literal[
            "carousel_quick_reply",
            "carousel_url",
            "cta_url",
            "flow",
            "image",
            "interactive_list",
            "interactive_reply_buttons",
            "location",
            "location_request",
        ]
    ]
    status: Required[Literal["enabled", "disabled"]]
    instruction: Required[str]
    flow_id: int


class ListBusinessAgentAllowlistResponse(TypedDict, total=False):
    data: Required[list[BusinessAgentAllowlistEntry]]


class CreateBusinessAgentAllowlistEntryBody(TypedDict, total=False):
    consumer_phone_number: Required[str]


class ListBusinessAgentConnectorsResponse(TypedDict, total=False):
    data: Required[list[BusinessAgentConnector]]


class CreateBusinessAgentConnectorBodyAuthConfigOauth2ClientCredentials(
    TypedDict, total=False
):
    token_url: Required[str]
    scopes_to_request: list[str]
    token_request_content_type: str
    client_id: Required[str]
    client_secret: Required[str]


class CreateBusinessAgentConnectorBodyAuthConfigApiKeyHeadersItem(
    TypedDict, total=False
):
    field_name: Required[str]
    value: Required[str]
    prefix: str


class CreateBusinessAgentConnectorBodyAuthConfigApiKey(TypedDict, total=False):
    headers: list[CreateBusinessAgentConnectorBodyAuthConfigApiKeyHeadersItem]
    query_params: list[CreateBusinessAgentConnectorBodyAuthConfigApiKeyHeadersItem]
    body_params: list[CreateBusinessAgentConnectorBodyAuthConfigApiKeyHeadersItem]


class CreateBusinessAgentConnectorBodyAuthConfig(TypedDict, total=False):
    oauth2_client_credentials: (
        CreateBusinessAgentConnectorBodyAuthConfigOauth2ClientCredentials
    )
    api_key: CreateBusinessAgentConnectorBodyAuthConfigApiKey


class CreateBusinessAgentConnectorBodyUserAuthInjectionConfig(TypedDict, total=False):
    location: Required[str]
    field_name: Required[str]
    prefix: str


class CreateBusinessAgentConnectorBody(TypedDict, total=False):
    name: Required[str]
    description: str
    base_url: Required[str]
    connector_protocol: str
    auth_type: Required[Literal["OAUTH2_CLIENT_CREDENTIALS", "API_KEY", "NONE"]]
    auth_config: CreateBusinessAgentConnectorBodyAuthConfig
    user_auth_injection_config: CreateBusinessAgentConnectorBodyUserAuthInjectionConfig
    requires_certificate: bool


class ListBusinessAgentConnectorToolsResponse(TypedDict, total=False):
    data: Required[list[BusinessAgentConnectorTool]]


class CreateBusinessAgentConnectorToolBody(TypedDict, total=False):
    name: Required[str]
    description: Required[str]
    request_definition: Required[dict[str, JsonValue]]
    user_auth_required: bool
    user_auth_action_config: dict[str, JsonValue]
    transformation_spec: dict[str, JsonValue]


class CreateBusinessAgentConnectorCredentialsBodyOption1(TypedDict, total=False):
    kind: Required[Literal["api_key"]]
    api_key_config: Required[CreateBusinessAgentConnectorBodyAuthConfigApiKey]


class CreateBusinessAgentConnectorCredentialsBodyOption2(TypedDict, total=False):
    kind: Required[Literal["oauth"]]
    oauth_config: Required[
        CreateBusinessAgentConnectorBodyAuthConfigOauth2ClientCredentials
    ]


class CreateBusinessAgentConnectorCredentialsBodyOption3(TypedDict, total=False):
    kind: Required[Literal["certificate"]]
    client_certificate: Required[str]
    client_key: Required[str]
    ca_certificate: str


class GetBusinessAgentConnectorLogsQuery(TypedDict, total=False):
    startTime: int
    endTime: int
    limit: int
    toolId: str
    includeStats: bool
    summaryOnly: bool
    topN: int


class CreateBusinessAgentConnectorToolRunBody(TypedDict, total=False):
    input: Required[str]


class CreateBusinessAgentTestMessageBody(TypedDict, total=False):
    message: Required[str]
    conversationId: str


class CreateBusinessAgentEventBody(TypedDict, total=False):
    to: Required[str]
    type: Required[str]
    description: Required[str]
    payload: Required[str]


class CreateBusinessAgentEvalRunBody(TypedDict, total=False):
    evalCaseIds: Required[list[str]]


class ListBusinessAgentEvalSummariesQuery(TypedDict, total=False):
    ids: Required[str]


class UpdateAdIdentityResponse(TypedDict, total=False):
    identityId: Required[str]
    displayName: Required[str]


class UpdatePageInfoBody(TypedDict, total=False):
    about: str
    description: str
    website: str
    phone: str
    emails: list[str]
    hours: dict[str, str]


class ListBusinessPartnersResponsePage(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    business: Required[DefaultDestination | None]
    instagramAccount: Required[DestinationPageInstagramAccountOption1 | None]


class ListBusinessPartnersResponseDataItem(TypedDict, total=False):
    businessId: Required[str]
    name: Required[str | None]
    tasks: Required[list[str]]


class ListBusinessPartnersResponse(TypedDict, total=False):
    page: Required[ListBusinessPartnersResponsePage]
    data: Required[list[ListBusinessPartnersResponseDataItem]]


class CreateBusinessPartnerBody(TypedDict, total=False):
    businessId: Required[str]
    tasks: list[
        Literal[
            "MANAGE",
            "CREATE_CONTENT",
            "MODERATE",
            "MESSAGING",
            "ADVERTISE",
            "ANALYZE",
            "MODERATE_COMMUNITY",
            "MANAGE_JOBS",
            "PAGES_MESSAGING",
            "PAGES_MESSAGING_SUBSCRIPTIONS",
            "READ_PAGE_MAILBOXES",
            "VIEW_MONETIZATION_INSIGHTS",
            "MANAGE_LEADS",
            "CASHIER_ROLE",
            "GLOBAL_STRUCTURE_MANAGEMENT",
            "PROFILE_PLUS_FULL_CONTROL",
            "PROFILE_PLUS_MANAGE",
            "PROFILE_PLUS_FACEBOOK_ACCESS",
            "PROFILE_PLUS_CREATE_CONTENT",
            "PROFILE_PLUS_MODERATE",
            "PROFILE_PLUS_MODERATE_DELEGATE_COMMUNITY",
            "PROFILE_PLUS_MESSAGING",
            "PROFILE_PLUS_ADVERTISE",
            "PROFILE_PLUS_ANALYZE",
            "PROFILE_PLUS_REVENUE",
            "PROFILE_PLUS_MANAGE_LEADS",
            "PROFILE_PLUS_CREATIVE_MANAGEMENT",
            "PROFILE_PLUS_CREATOR_MANAGEMENT",
            "PROFILE_PLUS_GLOBAL_STRUCTURE_MANAGEMENT",
        ]
    ]


class CreateBusinessPartnerResponsePartner(TypedDict, total=False):
    businessId: Required[str]
    tasks: Required[list[str]]


class CreateBusinessPartnerResponse(TypedDict, total=False):
    page: Required[ListBusinessPartnersResponsePage]
    partner: Required[CreateBusinessPartnerResponsePartner]
    alreadyShared: Required[bool]


class ListPostCollaboratorsResponse(TypedDict, total=False):
    data: Required[list[InstagramCollaborator]]


class GetHashtagQuery(TypedDict, total=False):
    limit: int


class ListAccountAlbumsResponse(TypedDict, total=False):
    data: Required[list[FacebookAlbum]]
    pagination: Required[PlatformQueryPagePagination]


class ListAccountBlockedUsersResponse(TypedDict, total=False):
    data: Required[list[FacebookBlockedUser]]
    pagination: Required[PlatformQueryPagePagination]


class BlockAccountUserBody(TypedDict, total=False):
    psid: str
    userId: str


class BlockAccountUserResponse(TypedDict, total=False):
    id: Required[str]
    blocked: Required[bool]


class UnblockAccountUserResponse(TypedDict, total=False):
    id: Required[str]
    unblocked: Required[bool]


class CreatePickerSessionBody(TypedDict, total=False):
    accountId: Required[str]
    redirectUrl: str
    fileIds: list[str]
    mimeTypes: list[str]
    multiselect: bool


class ListFilesQuery(TypedDict, total=False):
    accountId: Required[str]
    folderId: str
    q: str
    limit: int
    cursor: str


class ListFilesResponse(TypedDict, total=False):
    data: Required[list[File]]
    pagination: Required[PlatformQueryPagePagination]


class UploadFileBody(TypedDict, total=False):
    accountId: Required[str]
    name: Required[str]
    contentType: Required[str]
    parentId: str
    url: Required[str]
    convertTo: Literal[
        "application/vnd.google-apps.document",
        "application/vnd.google-apps.spreadsheet",
        "application/vnd.google-apps.presentation",
    ]


class CreateFileFolderBody(TypedDict, total=False):
    accountId: Required[str]
    name: Required[str]
    parentId: str


class UpdateFileBody(TypedDict, total=False):
    accountId: Required[str]
    name: str
    parentId: str


class ListCalendarsQuery(TypedDict, total=False):
    accountId: Required[str]
    timezone: str


class ListCalendarsResponse(TypedDict, total=False):
    data: Required[list[Calendar]]


class CreateCalendarFreeBusyQueryBodyAccountsItem(TypedDict, total=False):
    accountId: Required[str]
    calendarIds: list[str]
    emails: list[str]


CreateCalendarFreeBusyQueryBody = TypedDict(
    "CreateCalendarFreeBusyQueryBody",
    {
        "accountIds": "list[str]",
        "accounts": "list[CreateCalendarFreeBusyQueryBodyAccountsItem]",
        "from": "Required[str]",
        "to": "Required[str]",
    },
    total=False,
)


class CreateCalendarFreeBusyQueryResponse(TypedDict, total=False):
    data: Required[list[CalendarFreeBusy]]


class CreateCalendarAvailabilityQueryBodyParticipantsItemOpenHoursItem(
    TypedDict, total=False
):
    days: Required[list[int]]
    timezone: Required[str]
    start: Required[str]
    end: Required[str]
    exdates: list[str]


class CreateCalendarAvailabilityQueryBodyParticipantsItem(TypedDict, total=False):
    accountId: Required[str]
    openHours: list[CreateCalendarAvailabilityQueryBodyParticipantsItemOpenHoursItem]


class CreateCalendarAvailabilityQueryBodyBuffer(TypedDict, total=False):
    before: int
    after: int


CreateCalendarAvailabilityQueryBody = TypedDict(
    "CreateCalendarAvailabilityQueryBody",
    {
        "participants": "Required[list[CreateCalendarAvailabilityQueryBodyParticipantsItem]]",
        "from": "Required[str]",
        "to": "Required[str]",
        "durationMinutes": "Required[int]",
        "intervalMinutes": "int",
        "roundTo": "int",
        "buffer": "CreateCalendarAvailabilityQueryBodyBuffer",
        "defaultOpenHours": "list[CreateCalendarAvailabilityQueryBodyParticipantsItemOpenHoursItem]",
        "method": 'Literal["collective", "max_availability"]',
    },
    total=False,
)

ListCalendarEventsQuery = TypedDict(
    "ListCalendarEventsQuery",
    {
        "accountId": "Required[str]",
        "calendarId": "str",
        "from": "Required[str]",
        "to": "Required[str]",
        "title": "str",
        "location": "str",
        "showCancelled": "bool",
        "expandRecurring": "bool",
        "icalUid": "str",
        "sortOrder": 'Literal["asc", "desc"]',
        "cursor": "str",
        "limit": "int",
        "timezone": "str",
    },
    total=False,
)


class ListCalendarEventsResponse(TypedDict, total=False):
    data: Required[list[CalendarEvent]]
    pagination: Required[PlatformQueryPagePagination]
    stale: Literal[True]
    asOf: str
    partial: Literal[True]
    coveredFrom: str
    coveredTo: str


class CreateCalendarEventBodyParticipantsItem(TypedDict, total=False):
    email: Required[str]
    name: str
    optional: bool
    resource: bool


class CreateCalendarEventBodyRemindersOverridesItem(TypedDict, total=False):
    method: Literal["popup", "email"]
    minutes: Required[int]


class CreateCalendarEventBodyReminders(TypedDict, total=False):
    useDefault: bool
    overrides: list[CreateCalendarEventBodyRemindersOverridesItem]


class CreateCalendarEventBodyConferencingOption2(TypedDict, total=False):
    provider: Required[Literal["zoom"]]
    zoomAccountId: str


class CreateCalendarEventBody(TypedDict, total=False):
    title: Required[str]
    description: str
    location: str
    start: Required[str]
    end: Required[str]
    allDay: bool
    timezone: str
    participants: list[CreateCalendarEventBodyParticipantsItem]
    recurrence: list[str]
    reminders: CreateCalendarEventBodyReminders
    conferencing: (
        Literal["google_meet", "teams", "zoom"]
        | CreateCalendarEventBodyConferencingOption2
    )
    busy: bool
    visibility: Literal["default", "public", "private"]
    metadata: dict[str, str]
    notifyParticipants: Literal["all", "external", "none"]
    accountId: Required[str]
    calendarId: str


class GetCalendarEventQuery(TypedDict, total=False):
    accountId: Required[str]
    timezone: str
    calendarId: str


class UpdateCalendarEventBody(TypedDict, total=False):
    title: str
    description: str
    location: str
    start: str
    end: str
    allDay: bool
    timezone: str
    participants: list[CreateCalendarEventBodyParticipantsItem]
    recurrence: list[str]
    reminders: CreateCalendarEventBodyReminders
    conferencing: Literal["google_meet", "teams"]
    busy: bool
    visibility: Literal["default", "public", "private"]
    metadata: dict[str, str]
    notifyParticipants: Literal["all", "external", "none"]
    accountId: Required[str]
    calendarId: str


class DeleteCalendarEventQuery(TypedDict, total=False):
    accountId: Required[str]
    timezone: str
    calendarId: str
    notifyParticipants: Literal["all", "external", "none"]


ListCalendarEventInstancesQuery = TypedDict(
    "ListCalendarEventInstancesQuery",
    {
        "accountId": "Required[str]",
        "timezone": "str",
        "calendarId": "str",
        "from": "Required[str]",
        "to": "Required[str]",
        "cursor": "str",
        "limit": "int",
    },
    total=False,
)


class CreateCalendarEventRsvpBody(TypedDict, total=False):
    accountId: Required[str]
    calendarId: str
    status: Required[Literal["accepted", "declined", "tentative"]]
    comment: str
    sendResponse: bool


class GetGoogleBusinessLocationQuery(TypedDict, total=False):
    fields: str
    refresh: bool


class UpdateGoogleBusinessLocationBody(TypedDict, total=False):
    updateMask: Required[str]
    changes: Required[dict[str, JsonValue]]


class ListGoogleBusinessMediaResponse(TypedDict, total=False):
    data: Required[list[GoogleBusinessMediaItem]]
    pagination: Required[PlatformQueryPagePagination]


class CreateGoogleBusinessMediaBody(TypedDict, total=False):
    sourceUrl: Required[str]
    mediaFormat: Literal["PHOTO", "VIDEO"]
    description: str
    category: Literal[
        "CATEGORY_UNSPECIFIED",
        "COVER",
        "PROFILE",
        "LOGO",
        "EXTERIOR",
        "INTERIOR",
        "PRODUCT",
        "FOOD_AND_DRINK",
        "MENU",
        "COMMON_AREA",
        "ROOMS",
        "TEAMS",
        "AT_WORK",
        "ADDITIONAL",
    ]


class UpdateGoogleBusinessServicesBody(TypedDict, total=False):
    serviceItems: Required[list[GoogleBusinessServicesServiceItemsItem]]


class UpdateGoogleBusinessAttributesBodyAttributesItemRepeatedEnumValue(
    TypedDict, total=False
):
    setValues: list[str]
    unsetValues: list[str]


class UpdateGoogleBusinessAttributesBodyAttributesItemUriValuesItem(
    TypedDict, total=False
):
    uri: Required[str]


class UpdateGoogleBusinessAttributesBodyAttributesItem(TypedDict, total=False):
    name: Required[str]
    valueType: Literal[
        "ATTRIBUTE_VALUE_TYPE_UNSPECIFIED", "BOOL", "ENUM", "URL", "REPEATED_ENUM"
    ]
    values: list[JsonValue]
    repeatedEnumValue: UpdateGoogleBusinessAttributesBodyAttributesItemRepeatedEnumValue
    uriValues: list[UpdateGoogleBusinessAttributesBodyAttributesItemUriValuesItem]


class UpdateGoogleBusinessAttributesBody(TypedDict, total=False):
    attributes: Required[list[UpdateGoogleBusinessAttributesBodyAttributesItem]]
    attributeMask: Required[str]


class UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributesPrice(
    TypedDict, total=False
):
    currencyCode: Required[str]
    units: Required[str]
    nanos: int


class UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributesPortionSize(
    TypedDict, total=False
):
    quantity: Required[int]
    unit: Required[list[GoogleBusinessServicesServiceItemsItemFreeFormServiceItemLabel]]


class UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributesIngredientsItem(
    TypedDict, total=False
):
    labels: Required[
        list[GoogleBusinessServicesServiceItemsItemFreeFormServiceItemLabel]
    ]


class UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributes(
    TypedDict, total=False
):
    price: (
        UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributesPrice
    )
    spiciness: Literal["SPICINESS_UNSPECIFIED", "MILD", "MEDIUM", "HOT"]
    allergen: list[str]
    dietaryRestriction: list[str]
    nutritionFacts: dict[str, JsonValue]
    servesNumPeople: int
    preparationMethods: list[str]
    portionSize: UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributesPortionSize
    mediaKeys: list[str]
    ingredients: list[
        UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributesIngredientsItem
    ]


class UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemOptionsItem(
    TypedDict, total=False
):
    labels: Required[
        list[GoogleBusinessServicesServiceItemsItemFreeFormServiceItemLabel]
    ]
    attributes: Required[
        UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributes
    ]


class UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItem(
    TypedDict, total=False
):
    labels: Required[
        list[GoogleBusinessServicesServiceItemsItemFreeFormServiceItemLabel]
    ]
    attributes: (
        UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributes
    )
    options: list[
        UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemOptionsItem
    ]


class UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItem(TypedDict, total=False):
    labels: Required[
        list[GoogleBusinessServicesServiceItemsItemFreeFormServiceItemLabel]
    ]
    items: list[UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItem]


class UpdateGoogleBusinessFoodMenusBodyMenusItem(TypedDict, total=False):
    labels: Required[
        list[GoogleBusinessServicesServiceItemsItemFreeFormServiceItemLabel]
    ]
    sourceUrl: str
    sections: list[UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItem]
    cuisines: list[str]


class UpdateGoogleBusinessFoodMenusBody(TypedDict, total=False):
    menus: Required[list[UpdateGoogleBusinessFoodMenusBodyMenusItem]]
    updateMask: str


class ListGoogleBusinessPlaceActionsResponse(TypedDict, total=False):
    data: Required[list[GoogleBusinessPlaceAction]]
    pagination: Required[PlatformQueryPagePagination]


class CreateGoogleBusinessPlaceActionBody(TypedDict, total=False):
    uri: Required[str]
    placeActionType: Required[
        Literal[
            "APPOINTMENT",
            "ONLINE_APPOINTMENT",
            "DINING_RESERVATION",
            "FOOD_ORDERING",
            "FOOD_DELIVERY",
            "FOOD_TAKEOUT",
            "SHOP_ONLINE",
        ]
    ]


class UpdateGoogleBusinessPlaceActionBody(TypedDict, total=False):
    uri: str
    placeActionType: Literal[
        "APPOINTMENT",
        "ONLINE_APPOINTMENT",
        "DINING_RESERVATION",
        "FOOD_ORDERING",
        "FOOD_DELIVERY",
        "FOOD_TAKEOUT",
        "SHOP_ONLINE",
    ]


class StartGoogleBusinessVerificationBodyContext(TypedDict, total=False):
    address: Required[dict[str, JsonValue]]


class StartGoogleBusinessVerificationBodyToken(TypedDict, total=False):
    tokenString: Required[str]


class StartGoogleBusinessVerificationBody(TypedDict, total=False):
    method: Required[
        Literal["ADDRESS", "EMAIL", "PHONE_CALL", "SMS", "AUTO", "VETTED_PARTNER"]
    ]
    languageCode: str
    phoneNumber: str
    emailAddress: str
    mailerContact: str
    context: StartGoogleBusinessVerificationBodyContext
    token: StartGoogleBusinessVerificationBodyToken


class FetchGoogleBusinessVerificationOptionsBody(TypedDict, total=False):
    languageCode: Required[str]
    context: StartGoogleBusinessVerificationBodyContext


class CompleteGoogleBusinessVerificationBody(TypedDict, total=False):
    pin: Required[str]


class ListGoogleBusinessAttributeMetadataResponse(TypedDict, total=False):
    data: Required[list[GoogleBusinessAttributeMetadata]]
    pagination: Required[PlatformQueryPagePagination]


class ListGoogleBusinessCategoriesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    regionCode: Required[str]
    languageCode: Required[str]
    search: str


class ListGoogleBusinessCategoriesResponse(TypedDict, total=False):
    data: Required[list[GoogleBusinessCategory]]
    pagination: Required[PlatformQueryPagePagination]


class ListGoogleBusinessCategoryAttributeMetadataQuery(TypedDict, total=False):
    limit: int
    cursor: str
    regionCode: Required[str]
    languageCode: str


class ListManagedBusinessesResponse(TypedDict, total=False):
    data: Required[list[ManagedBusiness]]
    pagination: Required[PlatformQueryPagePagination]


class CreateManagedBusinessBody(TypedDict, total=False):
    entityType: Literal["business", "individual"]
    legalName: Required[str]
    website: Required[str]
    industry: Required[
        Literal[
            "ecommerce",
            "software",
            "agency",
            "professional_services",
            "education",
            "hospitality",
            "local_services",
            "media",
            "real_estate",
            "nonprofit",
            "other",
            "crypto",
            "gambling",
            "finance",
            "health",
            "weight_loss",
            "political",
            "dating",
            "adult",
            "weapons",
            "tobacco",
        ]
    ]
    vatId: str
    country: Required[str]
    currency: Literal["USD"]
    contactName: Required[str]
    contactEmail: Required[str]
    contactPhone: str
    registeredAddress: str
    registrationDocumentKey: str
    brandName: str
    applyingFor: Literal["own", "client"]
    clientNote: str
    acceptFee: Required[Literal[True]]
    profileId: str


class UpdateManagedBusinessBody(TypedDict, total=False):
    profileId: str | None
    registeredAddress: str
    registrationDocumentKey: str
    representativeIdDocumentKey: str


class ConfirmManagedBusinessEmailBody(TypedDict, total=False):
    code: Required[str]


class ChangeManagedBusinessContactEmailBody(TypedDict, total=False):
    contactEmail: Required[str]


class AnswerManagedBusinessInfoRequestBody(TypedDict, total=False):
    answer: Required[str]
    requestId: str


class LookupManagedAdsRegistryBody(TypedDict, total=False):
    country: Required[str]
    vatId: str
    companyNumber: str
    website: str


class CreateManagedAdsDocumentUploadBody(TypedDict, total=False):
    contentType: Required[Literal["application/pdf", "image/jpeg", "image/png"]]


class ListManagedAdAccountsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: str
    platform: str


class ListManagedAdAccountsResponse(TypedDict, total=False):
    data: Required[list[ManagedAdAccountResource]]
    pagination: Required[PlatformQueryPagePagination]


class OpenManagedAdAccountBody(TypedDict, total=False):
    platform: Required[Literal["metaads", "googleads"]]
    profileId: Required[str]
    timeZone: Required[str]
    enrollmentId: str
    customerLegalName: str
    name: str
    endAdvertiserId: str
    dsaPayor: str
    alertEmail: str


GetManagedAdSpendStatementQuery = TypedDict(
    "GetManagedAdSpendStatementQuery",
    {
        "from": "Required[str]",
        "to": "Required[str]",
        "currency": 'Literal["usd", "eur"]',
    },
    total=False,
)


class GetAdUrlTagsResponse(TypedDict, total=False):
    adId: Required[str]
    platform: Required[str]
    urlTags: Required[dict[str, JsonValue]]


class UpdateAdUrlTagsQuery(TypedDict, total=False):
    stage: Literal["true", "false"]


class UpdateAdUrlTagsBodyCreative(TypedDict, total=False):
    headline: Required[str]
    body: Required[str]
    callToAction: Required[str]
    linkUrl: Required[str]
    imageUrl: Required[str]
    videoUrl: str
    callToActionLink: str


class UpdateAdUrlTagsBody(TypedDict, total=False):
    urlTags: list[AdAccountAdRequestTrackingUrlTagsItem]
    creative: UpdateAdUrlTagsBodyCreative
    trackingUrlTemplate: str
    finalUrlSuffix: str
    dynamicValueParameters: dict[str, str]
    customValueParameters: dict[str, str]


class ListAdAccountsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    profileId: str
    platform: Literal[
        "facebook",
        "instagram",
        "google",
        "tiktok",
        "linkedin",
        "pinterest",
        "twitter",
        "openai",
        "reddit",
        "microsoft",
        "amazon",
        "tradedesk",
        "applovin",
        "snapchat",
        "taboola",
        "apple",
    ]
    adAccountId: str
    include: str


class ListAdAccountsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    platformAdAccountId: Required[str]
    name: Required[str | None]
    currency: Required[str | None]
    timezone: Required[str | None]
    businessName: Required[str | None]
    status: Required[str | None]
    lastDiscoveredAt: Required[str | None]
    hourlyMetrics: Required[bool]
    details: dict[str, JsonValue] | None


class ListAdAccountsResponseMeta(TypedDict, total=False):
    stale: Required[bool]
    staleSince: Required[str | None]


class ListAdAccountsResponse(TypedDict, total=False):
    data: Required[list[ListAdAccountsResponseDataItem]]
    pagination: Required[ListExternalPostsResponsePagination]
    meta: Required[ListAdAccountsResponseMeta]


class CreateAdAccountBodyOption1(TypedDict, total=False):
    accountId: Required[str]
    platform: Literal["meta"]
    businessId: Required[str]
    name: Required[str]
    currency: Required[str]
    timezoneId: Required[int]
    endAdvertiser: Literal["NONE"] | str
    mediaAgency: Literal["NONE"] | str
    partner: Literal["NONE"] | str
    invoice: bool
    invoiceGroupId: str
    invoicingEmails: list[str]
    io: bool
    poNumber: str
    fundingId: str
    adAccountCreatedFromBmFlag: bool


class CreateAdAccountBodyOption2(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["google"]]
    managerCustomerId: Required[str]
    name: Required[str]
    currency: Required[str]
    timeZone: Required[str]


class CreateAdAccountResponse(TypedDict, total=False):
    platform: Literal["google"]
    adAccountId: str
    businessId: str
    managerCustomerId: str
    connectionUpdated: bool
    warnings: list[str]
    paymentMethodRequired: bool
    adsManagerUrl: str
    nextSteps: str
    validateOnly: bool


class ListAdAccountAdsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: str
    platform: Literal[
        "facebook",
        "instagram",
        "google",
        "tiktok",
        "linkedin",
        "pinterest",
        "twitter",
        "openai",
        "reddit",
        "microsoft",
        "amazon",
        "tradedesk",
        "applovin",
        "snapchat",
        "taboola",
        "apple",
    ]
    campaignId: str
    adSetId: str
    status: Literal[
        "active",
        "pending_review",
        "paused",
        "rejected",
        "error",
        "completed",
        "cancelled",
        "not_deleted",
    ]
    origin: Literal["all", "zernio", "external"]
    platformAdId: str
    pageId: str
    effectiveObjectStoryId: str
    effectiveInstagramMediaId: str
    fromDate: str
    toDate: str
    include: str


class ListAdAccountAdsResponseMeta(TypedDict, total=False):
    backfillPending: Required[bool]
    fromDate: Required[str | None]
    toDate: Required[str | None]
    stale: Required[bool]
    staleSince: Required[str | None]


class ListAdAccountAdsResponse(TypedDict, total=False):
    data: Required[list[Ad]]
    pagination: Required[ListExternalPostsResponsePagination]
    meta: Required[ListAdAccountAdsResponseMeta]


class CreateAdAccountAdQuery(TypedDict, total=False):
    connectionId: str
    stage: Literal["true", "false"]


class CreateCampaignResultsUploadBodyRowsItem(TypedDict, total=False):
    date: Required[str]
    campaignId: str
    utmCampaign: str
    campaignName: str
    adAccountId: str
    values: Required[dict[str, float]]


class CreateCampaignResultsUploadBody(TypedDict, total=False):
    rows: Required[list[CreateCampaignResultsUploadBodyRowsItem]]


class SearchAdAccountTargetingQuery(TypedDict, total=False):
    q: Required[str]
    dimension: Required[
        Literal[
            "geo",
            "interest",
            "interestSuggestion",
            "interestKeyword",
            "behavior",
            "hashtag",
            "income",
            "language",
            "workPosition",
            "workEmployer",
            "workIndustry",
            "industry",
            "jobFunction",
            "jobTitle",
            "seniority",
            "companySize",
            "skill",
            "community",
            "conversationKeyword",
        ]
    ]
    geoType: Literal[
        "all",
        "country",
        "country_group",
        "region",
        "city",
        "subcity",
        "neighborhood",
        "place",
        "zip",
        "metro_area",
        "geo_market",
    ]
    countryCode: str
    locale: str
    limit: int
    connectionId: str


class SearchAdAccountTargetingResponse(TypedDict, total=False):
    results: Required[JsonValue]


class UpdateResultsSettingsBodyProfit(TypedDict, total=False):
    marginPercent: Required[float | None]
    costPerOrder: float | None


class UpdateResultsSettingsBody(TypedDict, total=False):
    resultEvents: list[str] | None
    profit: UpdateResultsSettingsBodyProfit
    tagNewAds: bool


class ListResultMetricsResponse(TypedDict, total=False):
    data: Required[list[CampaignResultMetric]]


class PutResultMetricBody(TypedDict, total=False):
    label: Required[str]
    kind: Required[Literal["count", "money", "percent", "ratio"]]
    currency: str | None
    formula: str | None


class BrowseAdAccountTargetingQuery(TypedDict, total=False):
    connectionId: str
    type: str
    parentNodeId: str
    selectable: bool


class BrowseAdAccountTargetingResponseNodesItem(TypedDict, total=False):
    nodeId: Required[str]
    parentNodeId: Required[str | None]
    id: Required[str | None]
    name: Required[str]
    type: Required[str | None]
    path: Required[list[str]]
    selectable: Required[bool]
    description: str
    audienceSizeLowerBound: float
    audienceSizeUpperBound: float


class BrowseAdAccountTargetingResponse(TypedDict, total=False):
    nodes: Required[list[BrowseAdAccountTargetingResponseNodesItem]]


class GetAdPreviewsQuery(TypedDict, total=False):
    accountId: str
    formats: str
    productItemIds: str


class GetAdPreviewsResponsePreviewsItem(TypedDict, total=False):
    format: Required[str]
    html: Required[str | None]
    url: str


class GetAdPreviewsResponse(TypedDict, total=False):
    adId: Required[str]
    platform: Required[str]
    platformAdId: Required[str]
    synced: Required[bool]
    previews: Required[list[GetAdPreviewsResponsePreviewsItem]]


class SearchAdLibraryQuery(TypedDict, total=False):
    limit: int
    cursor: str
    accountId: str
    platform: Literal["meta", "linkedin"]
    q: str
    pageIds: str
    advertiser: str
    countries: str
    adType: Literal[
        "ALL",
        "POLITICAL_AND_ISSUE_ADS",
        "HOUSING_ADS",
        "EMPLOYMENT_ADS",
        "FINANCIAL_PRODUCTS_AND_SERVICES_ADS",
    ]
    status: Literal["ACTIVE", "INACTIVE", "ALL"]
    platforms: str
    mediaType: Literal["ALL", "IMAGE", "MEME", "VIDEO", "NONE"]
    languages: str
    since: str
    until: str
    searchType: Literal["KEYWORD_UNORDERED", "KEYWORD_EXACT_PHRASE"]
    fields: str
    includeMedia: bool


class SearchAdLibraryResponse(TypedDict, total=False):
    data: Required[list[JsonValue]]
    pagination: Required[PlatformQueryPagePagination]
    platform: Required[Literal["meta", "linkedin"]]


class ListAccountLeadFormsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    adAccountId: str
    pageId: str


class ListAccountLeadFormsResponse(TypedDict, total=False):
    data: Required[list[JsonValue]]
    pagination: Required[PlatformQueryPagePagination]


class CreateAccountLeadFormResponseOption1(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    platform: Required[Literal["meta", "linkedin"]]
    pageId: Required[str | None]
    adAccountId: Required[str | None]


class GetLeadFormQuery(TypedDict, total=False):
    accountId: Required[str]
    pageId: str
    fields: str


class DeleteLeadFormQuery(TypedDict, total=False):
    accountId: Required[str]
    pageId: str
    stage: Literal["true", "false"]


class CreateLeadFormTestLeadBody(TypedDict, total=False):
    accountId: Required[str]
    fieldData: list[ProductOptionsItem]


class CreateLeadFormTestLeadResponse(TypedDict, total=False):
    id: Required[str]
    formId: Required[str]


class DeleteLeadFormTestLeadsResponse(TypedDict, total=False):
    deleted: Required[list[str]]


class ListAdAccountCreativesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    include: str
    fields: str


class GetCreativeQuery(TypedDict, total=False):
    accountId: Required[str]
    fields: str
    thumbnailWidth: int
    thumbnailHeight: int


class UpdateCreativeQuery(TypedDict, total=False):
    accountId: Required[str]
    stage: Literal["true", "false"]


class UpdateCreativeBody(TypedDict, total=False):
    name: Required[str]


class ValidateAdAccountCreativeQuery(TypedDict, total=False):
    connectionId: str


class ValidateAdAccountCreativeResponseNodesItem(TypedDict, total=False):
    node: Required[str]
    status: Required[Literal["validated", "skipped", "unverified"]]
    reason: str


class ValidateAdAccountCreativeResponse(TypedDict, total=False):
    nodes: Required[list[ValidateAdAccountCreativeResponseNodesItem]]


class ListAdAccountSmartPlusMaterialsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    fromDate: Required[str]
    toDate: Required[str]
    level: Literal["ad", "adGroup"]
    smartPlusAdId: str
    adGroupId: str


class ListAdAccountSmartPlusMaterialsResponseMeta(TypedDict, total=False):
    totalRows: Required[float]
    missingRows: Required[float]


class ListAdAccountSmartPlusMaterialsResponse(TypedDict, total=False):
    data: Required[list[JsonValue]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountSmartPlusMaterialsResponseMeta]


class ListAdAccountSmartPlusReviewsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    includeDeleted: bool
    maxAgeSeconds: int


class ListAdAccountSmartPlusReviewsResponseMetaCounts(TypedDict, total=False):
    fresh: Required[float]
    stale: Required[float]
    pending: Required[float]
    failed: Required[float]


class ListAdAccountSmartPlusReviewsResponseMeta(TypedDict, total=False):
    totalSmartPlusAds: Required[float]
    incomplete: Required[bool]
    allFresh: Required[bool]
    oldestReadAt: Required[str | None]
    counts: Required[ListAdAccountSmartPlusReviewsResponseMetaCounts]
    pendingSmartPlusAdIds: Required[list[str]]
    failedSmartPlusAds: Required[list[JsonValue]]


class ListAdAccountSmartPlusReviewsResponse(TypedDict, total=False):
    data: Required[list[JsonValue]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountSmartPlusReviewsResponseMeta]


class GetAdSmartPlusReviewResponse(TypedDict, total=False):
    adId: Required[str]
    platform: Required[str]
    platformAdId: Required[str | None]


class CreateAdAccountReachEstimateBody(TypedDict, total=False):
    spec: TargetingSpec
    rawTargeting: dict[str, JsonValue]
    optimizationGoal: str


class CreateAdAccountReachEstimateResponseOption1(TypedDict, total=False):
    available: Required[Literal[False]]


class CreateAdAccountReachEstimateResponseOption2(TypedDict, total=False):
    available: Required[Literal[True]]
    lower: Required[float]
    upper: Required[float]
    daily: float
    active: float
    currency: str
    estimateReady: bool
    estimable: bool


class CreateAdAccountPreviewBody(TypedDict, total=False):
    formats: list[str]
    existingCreativeId: str
    creativeSpec: dict[str, JsonValue]
    productItemIds: list[str]


class CreateAdAccountPreviewResponsePreviewsItem(TypedDict, total=False):
    format: Required[str]
    html: Required[str | None]


class CreateAdAccountPreviewResponse(TypedDict, total=False):
    previews: Required[list[CreateAdAccountPreviewResponsePreviewsItem]]


class ListAccountInstagramPostsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    adAccountId: str
    igUserId: str


class ListAccountInstagramPostsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    caption: str
    mediaType: Required[str]
    mediaUrl: str
    thumbnailUrl: str
    permalink: str
    timestamp: Required[str]


class ListAccountInstagramPostsResponse(TypedDict, total=False):
    data: Required[list[ListAccountInstagramPostsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]
    igUserId: Required[str]
    username: Required[str]


class ListAdAccountInstagramIdentitiesResponseAccountsItem(TypedDict, total=False):
    igUserId: Required[str]
    username: Required[str]
    profilePictureUrl: str
    isPageBacked: Required[bool]
    source: Required[
        Literal[
            "ad_account", "page_backed", "business", "business_partner", "promote_pages"
        ]
    ]


class ListAdAccountInstagramIdentitiesResponsePagesItemInstagramBusinessAccount(
    TypedDict, total=False
):
    igUserId: Required[str]
    username: Required[str]
    profilePictureUrl: str


class ListAdAccountInstagramIdentitiesResponsePagesItem(TypedDict, total=False):
    pageId: Required[str]
    name: Required[str]
    instagramBusinessAccount: (
        ListAdAccountInstagramIdentitiesResponsePagesItemInstagramBusinessAccount
    )
    connectedInstagramAccount: (
        ListAdAccountInstagramIdentitiesResponsePagesItemInstagramBusinessAccount
    )


class ListAdAccountInstagramIdentitiesResponseResolved(TypedDict, total=False):
    pageId: Required[str | None]
    igUserId: Required[str | None]
    source: Required[
        Literal[
            "ad_account", "page_backed", "business", "business_partner", "promote_pages"
        ]
        | None
    ]


class ListAdAccountInstagramIdentitiesResponse(TypedDict, total=False):
    accounts: Required[list[ListAdAccountInstagramIdentitiesResponseAccountsItem]]
    pages: Required[list[ListAdAccountInstagramIdentitiesResponsePagesItem]]
    resolved: Required[ListAdAccountInstagramIdentitiesResponseResolved]


class ListAccountCatalogsQuery(TypedDict, total=False):
    catalogAccountId: str
    adAccountId: str
    businessId: str


class ListAccountCatalogsResponse(TypedDict, total=False):
    businessId: Required[str | None]
    data: Required[list[JsonValue]]


class GetCatalogQuery(TypedDict, total=False):
    accountId: Required[str]
    catalogAccountId: str


class ListCatalogProductsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    accountId: Required[str]
    catalogAccountId: str
    retailerId: str


class ListAdAccountImagesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    fields: str


class CreateAdAccountImageBody(TypedDict, total=False):
    imageBase64: Required[str]
    filename: str


class CreateAdAccountImageResponseImage(TypedDict, total=False):
    hash: Required[str]
    url: Required[str]


class CreateAdAccountImageResponse(TypedDict, total=False):
    image: Required[CreateAdAccountImageResponseImage]


class CreateAdAccountVideoBody(TypedDict, total=False):
    videoUrl: Required[str]
    filename: str
    name: str


class GetAdAccountVideoResponse(TypedDict, total=False):
    id: Required[str]
    status: Required[Literal["processing", "ready", "error"]]
    platformStatus: Required[str | None]
    processingProgress: Required[float | None]
    error: Required[str | None]
    thumbnailUrl: Required[str | None]


class GetAdMediaResponseMediaItem(TypedDict, total=False):
    type: Required[Literal["image", "video"]]
    url: Required[str]
    thumbnailUrl: str
    videoId: str
    length: float
    index: float


class GetAdMediaResponse(TypedDict, total=False):
    adId: Required[str]
    platform: Required[str]
    platformAdId: Required[str]
    synced: Required[bool]
    media: Required[list[GetAdMediaResponseMediaItem]]


class ListManagedAdReviewsResponse(TypedDict, total=False):
    data: Required[list[ManagedAdReview]]
    pagination: Required[PlatformQueryPagePagination]


class SetAdAccountMonthlyCapBody(TypedDict, total=False):
    monthlyCapCents: Required[int | None]


class ListAdAccountHighDemandPeriodsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    campaignId: str
    adSetId: str


class CreateAdAccountHighDemandPeriodBody(TypedDict, total=False):
    campaignId: str
    adSetId: str
    budgetValue: Required[float]
    budgetValueType: Required[Literal["ABSOLUTE", "MULTIPLIER"]]
    timeStart: Required[int]
    timeEnd: Required[int]
    recurrenceType: Literal["ONE_TIME", "WEEKLY", "MONTHLY"]
    currency: str


class CreateAdAccountHighDemandPeriodResponseOption1(TypedDict, total=False):
    id: Required[str]
    objectId: Required[str]


class ListAdAccountLiveCampaignsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    status: str


class ListAdAccountLiveCampaignsResponseMeta(TypedDict, total=False):
    platform: Required[str]
    currency: Required[str]
    readAt: Required[str]


class ListAdAccountLiveCampaignsResponse(TypedDict, total=False):
    data: Required[list[LiveCampaign]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountLiveCampaignsResponseMeta]


class ListAdAccountLiveAdSetsResponse(TypedDict, total=False):
    data: Required[list[LiveAdSet]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountLiveCampaignsResponseMeta]


class ListAdAccountActivityQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    since: str
    until: str
    objectId: str


class ListAdAccountValueRuleSetsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str


class ListAdAccountValueRuleSetsResponseDataItemRulesItemCriteriaItem(
    TypedDict, total=False
):
    id: str
    criteriaType: Required[str]
    operator: Required[str]
    criteriaValues: Required[list[str]]
    criteriaValueTypes: Required[list[str]]


class ListAdAccountValueRuleSetsResponseDataItemRulesItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    adjustSign: Required[Literal["INCREASE", "DECREASE"]]
    adjustValue: Required[float]
    status: str
    criteria: Required[
        list[ListAdAccountValueRuleSetsResponseDataItemRulesItemCriteriaItem]
    ]


class ListAdAccountValueRuleSetsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    rules: Required[list[ListAdAccountValueRuleSetsResponseDataItemRulesItem]]


class ListAdAccountValueRuleSetsResponse(TypedDict, total=False):
    data: Required[list[ListAdAccountValueRuleSetsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class ListAdAccountAdvertisableAppsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    supportedPlatforms: Required[list[str]]
    storeUrls: Required[dict[str, str]]


class ListAdAccountAdvertisableAppsResponse(TypedDict, total=False):
    data: Required[list[ListAdAccountAdvertisableAppsResponseDataItem]]


class GetAdAccountDsaDefaultsResponse(TypedDict, total=False):
    beneficiary: Required[str | None]
    payor: Required[str | None]


class ListAdAccountDsaRecommendationsResponse(TypedDict, total=False):
    data: Required[list[str]]


class ListAdAccountPresetsQuery(TypedDict, total=False):
    connectionId: str
    pageId: str


class ListAdAccountPresetsResponse(TypedDict, total=False):
    data: Required[list[AdPreset]]


class ListAdAccountRecommendationsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    campaignId: str
    types: str


class ListAdAccountRecommendationsResponseMeta(TypedDict, total=False):
    cachedAt: Required[str | None]
    platformStale: Required[bool]


class ListAdAccountRecommendationsResponse(TypedDict, total=False):
    data: Required[list[GoogleAdsRecommendation]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountRecommendationsResponseMeta]


class ApplyAdAccountRecommendationsBodyRecommendationsItem(TypedDict, total=False):
    resourceName: Required[str]
    parameters: dict[str, dict[str, JsonValue]]


class ApplyAdAccountRecommendationsBody(TypedDict, total=False):
    recommendations: Required[
        list[ApplyAdAccountRecommendationsBodyRecommendationsItem]
    ]


class ApplyAdAccountRecommendationsResponseOption1(TypedDict, total=False):
    data: Required[list[GoogleAdsRecommendationResult]]


class DismissAdAccountRecommendationsBody(TypedDict, total=False):
    resourceNames: Required[list[str]]


class ListAdAccountBidStrategiesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    fromDate: str
    toDate: str


class ListAdAccountBidStrategiesResponseMeta(TypedDict, total=False):
    cachedAt: Required[str | None]
    platformStale: Required[bool]
    currency: Required[str]


class ListAdAccountBidStrategiesResponse(TypedDict, total=False):
    data: Required[list[GoogleAdsBidStrategy]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountBidStrategiesResponseMeta]


class CreateAdAccountBidStrategyBody(TypedDict, total=False):
    name: Required[str]
    type: Required[
        Literal[
            "TARGET_CPA",
            "TARGET_ROAS",
            "MAXIMIZE_CONVERSIONS",
            "MAXIMIZE_CONVERSION_VALUE",
            "TARGET_IMPRESSION_SHARE",
        ]
    ]
    targetCpa: float
    targetRoas: float
    targetImpressionShare: AdAccountAdRequestTargetImpressionShare


class CreateAdAccountBidStrategyResponseOption1(TypedDict, total=False):
    id: Required[str]
    resourceName: Required[str]


class UpdateAdAccountBidStrategyBody(TypedDict, total=False):
    name: str
    type: Literal[
        "TARGET_CPA",
        "TARGET_ROAS",
        "MAXIMIZE_CONVERSIONS",
        "MAXIMIZE_CONVERSION_VALUE",
        "TARGET_IMPRESSION_SHARE",
    ]
    targetCpa: float
    targetRoas: float
    targetImpressionShare: AdAccountAdRequestTargetImpressionShare


class ListAdAccountSharedBudgetsResponse(TypedDict, total=False):
    data: Required[list[GoogleAdsSharedBudget]]
    pagination: Required[PlatformQueryPagePagination]


class CreateAdAccountSharedBudgetBody(TypedDict, total=False):
    name: Required[str]
    amount: Required[float]
    type: Literal["daily", "lifetime"]


class ListAdAccountConversionActionsResponse(TypedDict, total=False):
    data: Required[list[GoogleAdsConversionActionName]]
    pagination: Required[PlatformQueryPagePagination]


class GetAdAccountResponse(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]
    platformAdAccountId: Required[str]
    name: Required[str | None]
    currency: Required[str | None]
    timezone: Required[str | None]
    businessName: Required[str | None]
    status: Required[str | None]
    lastDiscoveredAt: Required[str | None]
    hourlyMetrics: Required[bool]
    finance: Required[AdAccountFinance | None]


class UpdateAdAccountBody(TypedDict, total=False):
    defaultDsaBeneficiary: str
    defaultDsaPayor: str
    name: str
    spendCap: float | None
    resetAmountSpent: bool
    trackingUrlTemplate: str
    finalUrlSuffix: str


class UpdateAdAccountResponseOption1UrlTracking(TypedDict, total=False):
    trackingUrlTemplate: str
    finalUrlSuffix: str


class UpdateAdAccountResponseOption1(TypedDict, total=False):
    adAccountId: Required[str]
    urlTracking: UpdateAdAccountResponseOption1UrlTracking
    dsaDefaults: JsonValue
    settings: dict[str, JsonValue]


class GetAdAccountHealthResponseBlockersItem(TypedDict, total=False):
    check: Required[
        Literal[
            "account_status",
            "payment",
            "spend_cap",
            "page",
            "instagram",
            "lead_terms",
            "pixel",
            "whatsapp",
            "last_refusal",
        ]
    ]
    code: Required[str]
    message: Required[str]
    hint: Required[str]
    fix: ErrorErrorDetailsOption10Fix


class GetAdAccountHealthResponseChecksItem(TypedDict, total=False):
    id: Required[
        Literal[
            "account_status",
            "payment",
            "spend_cap",
            "page",
            "instagram",
            "lead_terms",
            "pixel",
            "whatsapp",
            "last_refusal",
        ]
    ]
    status: Required[Literal["ok", "warning", "error", "missing", "unknown"]]
    title: Required[str]
    message: Required[str]
    code: str
    hint: str
    fix: ErrorErrorDetailsOption10Fix


class GetAdAccountHealthResponse(TypedDict, total=False):
    adAccountId: Required[str]
    status: Required[Literal["ok", "attention", "blocked"]]
    ready: Required[bool]
    blockers: Required[list[GetAdAccountHealthResponseBlockersItem]]
    checks: Required[list[GetAdAccountHealthResponseChecksItem]]
    checkedAt: Required[str]


class ListAdAccountTikTokIdentitiesResponseDataItem(TypedDict, total=False):
    identityId: Required[str]
    identityType: Required[str]
    displayName: Required[str | None]
    username: Required[str | None]
    profileImage: Required[str | None]
    identityAuthorizedBcId: Required[str | None]


class ListAdAccountTikTokIdentitiesResponse(TypedDict, total=False):
    data: Required[list[ListAdAccountTikTokIdentitiesResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class ListAdAccountKeywordsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    campaignId: str
    adSetId: str
    status: Literal["active", "paused"]
    matchType: Literal["exact", "phrase", "broad"]
    negative: bool
    search: str


class ListAdAccountKeywordsResponse(TypedDict, total=False):
    data: Required[list[AdKeyword]]
    pagination: Required[PlatformQueryPagePagination]


class CreateAdAccountKeywordsBody(TypedDict, total=False):
    adSetId: Required[str]
    keywords: Required[list[str | AdAccountAdRequestKeywordsItemOption2]]
    negative: bool


class CreateAdAccountKeywordsResponseOption1(TypedDict, total=False):
    data: Required[list[AdKeyword]]


class GenerateKeywordIdeasBody(TypedDict, total=False):
    countries: list[str]
    languageConstantId: str
    network: Literal["GOOGLE_SEARCH", "GOOGLE_SEARCH_AND_PARTNERS"]
    includeAdultKeywords: bool
    seedKeywords: list[str]
    seedUrl: str
    pageSize: int
    pageToken: str


class GenerateKeywordIdeasResponsePaging(TypedDict, total=False):
    nextPageToken: Required[str | None]


class GenerateKeywordIdeasResponse(TypedDict, total=False):
    data: Required[list[dict[str, JsonValue]]]
    aggregateMetricResults: Required[JsonValue]
    paging: Required[GenerateKeywordIdeasResponsePaging]


class ReadKeywordHistoricalMetricsBody(TypedDict, total=False):
    countries: list[str]
    languageConstantId: str
    network: Literal["GOOGLE_SEARCH", "GOOGLE_SEARCH_AND_PARTNERS"]
    includeAdultKeywords: bool
    keywords: Required[list[str]]
    includeAverageCpc: bool


class ReadKeywordHistoricalMetricsResponse(TypedDict, total=False):
    data: Required[list[dict[str, JsonValue]]]
    aggregateMetricResults: Required[JsonValue]


class ListAdAccountSearchTermsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    fromDate: str
    toDate: str
    campaignId: str
    adSetId: str


class ListAdAccountSearchTermsResponse(TypedDict, total=False):
    data: Required[list[AdSearchTerm]]
    pagination: Required[PlatformQueryPagePagination]


class UpdateKeywordBody(TypedDict, total=False):
    status: Literal["active", "paused"]
    cpcBid: float


class ListAdAccountExtensionAssetsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    type: Required[Literal["callouts", "sitelinks", "structuredSnippets", "callAssets"]]
    connectionId: str


class ListAdAccountExtensionAssetsResponse(TypedDict, total=False):
    data: Required[list[GoogleAccountExtensionAsset]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountRecommendationsResponseMeta]


class CreateAdAccountExtensionAssetsBodyOption1(TypedDict, total=False):
    type: Required[Literal["callouts"]]
    assets: Required[list[str]]


class CreateAdAccountExtensionAssetsBodyOption2(TypedDict, total=False):
    type: Required[Literal["sitelinks"]]
    assets: Required[list[AdAccountAdRequestSitelinksItem]]


class CreateAdAccountExtensionAssetsBodyOption3(TypedDict, total=False):
    type: Required[Literal["structuredSnippets"]]
    assets: Required[list[AdAccountAdRequestStructuredSnippetsItem]]


class CreateAdAccountExtensionAssetsBodyOption4(TypedDict, total=False):
    type: Required[Literal["callAssets"]]
    assets: Required[list[AdAccountAdRequestCallAssetsItem]]


class CreateAdAccountExtensionAssetsResponseOption1(TypedDict, total=False):
    data: Required[list[GoogleAccountExtensionAssetAdded]]


class UpdateAdAccountExtensionAssetsBodyUpdatesItemSitelinkAsset(
    TypedDict, total=False
):
    linkText: str
    description1: str
    description2: str
    linkUrl: str


class UpdateAdAccountExtensionAssetsBodyUpdatesItemCalloutAsset(TypedDict, total=False):
    calloutText: Required[str]


class UpdateAdAccountExtensionAssetsBodyUpdatesItem(TypedDict, total=False):
    assetResourceName: Required[str]
    sitelinkAsset: UpdateAdAccountExtensionAssetsBodyUpdatesItemSitelinkAsset
    finalUrls: list[str]
    calloutAsset: UpdateAdAccountExtensionAssetsBodyUpdatesItemCalloutAsset
    structuredSnippetAsset: AdAccountAdRequestStructuredSnippetsItem
    callAsset: AdAccountAdRequestCallAssetsItem


class UpdateAdAccountExtensionAssetsBody(TypedDict, total=False):
    type: Required[Literal["callouts", "sitelinks", "structuredSnippets", "callAssets"]]
    updates: Required[list[UpdateAdAccountExtensionAssetsBodyUpdatesItem]]


class UpdateAdAccountExtensionAssetsResponseOption1(TypedDict, total=False):
    updated: Required[float]


class DeleteAdAccountExtensionAssetQuery(TypedDict, total=False):
    type: Required[Literal["callouts", "sitelinks", "structuredSnippets", "callAssets"]]
    connectionId: str
    stage: Literal["true", "false"]


class ListAdAccountLabelsResponse(TypedDict, total=False):
    data: Required[list[AdLabel]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountRecommendationsResponseMeta]


class CreateAdAccountLabelBody(TypedDict, total=False):
    name: Required[str]
    backgroundColor: str
    description: str


class UpdateAdAccountLabelBody(TypedDict, total=False):
    name: str
    backgroundColor: str
    description: str


class CreateAdAccountLabelAssignmentsBody(TypedDict, total=False):
    campaignIds: list[str]
    adSetIds: list[str]
    adIds: list[str]
    keywordIds: list[str]


class CreateAdAccountLabelAssignmentsResponseOption1(TypedDict, total=False):
    attached: Required[float]
    unchanged: Required[float]


class DeleteAdAccountLabelAssignmentsQuery(TypedDict, total=False):
    campaignIds: str | list[str]
    adSetIds: str | list[str]
    adIds: str | list[str]
    keywordIds: str | list[str]
    connectionId: str
    stage: Literal["true", "false"]


class DeleteAdAccountLabelAssignmentsResponseOption1(TypedDict, total=False):
    detached: Required[float]
    unchanged: Required[float]


class ListAdAccountNegativeKeywordListsResponse(TypedDict, total=False):
    data: Required[list[GoogleNegativeKeywordList]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountRecommendationsResponseMeta]


class CreateAdAccountNegativeKeywordListBody(TypedDict, total=False):
    name: Required[str]
    keywords: list[str | AdAccountAdRequestKeywordsItemOption2]


class CreateAdAccountNegativeKeywordListResponseOption1(TypedDict, total=False):
    id: Required[str]
    resourceName: Required[str]
    created: Required[float]


class UpdateAdAccountNegativeKeywordListResponseOption1(TypedDict, total=False):
    updated: Required[bool]


class UpdateAdAccountNegativeKeywordListKeywordsBody(TypedDict, total=False):
    keywords: list[str | AdAccountAdRequestKeywordsItemOption2]
    add: list[str | AdAccountAdRequestKeywordsItemOption2]
    remove: list[str | AdAccountAdRequestKeywordsItemOption2]


class ListAdAccountUserInvitationsResponse(TypedDict, total=False):
    data: Required[list[GoogleUserAccessInvitation]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountRecommendationsResponseMeta]


class CreateAdAccountUserInvitationBody(TypedDict, total=False):
    emailAddress: Required[str]
    accessRole: Required[Literal["ADMIN", "STANDARD", "READ_ONLY", "EMAIL_ONLY"]]
    validateOnly: bool


class ListAdAccountUserInvitationApprovalsResponse(TypedDict, total=False):
    data: Required[list[GoogleUserInvitationApproval]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountRecommendationsResponseMeta]


class CreateAdAccountManagerLinkBody(TypedDict, total=False):
    managerCustomerId: Required[str]
    validateOnly: bool


class UpdateAdAccountManagerLinkBody(TypedDict, total=False):
    managerCustomerId: Required[str]
    validateOnly: bool
    action: Required[Literal["accept", "decline", "cancel", "unlink"]]


class ValidateAdAccountAdResponseAppliedDefaults(TypedDict, total=False):
    name: str
    budgetType: Literal["daily"]
    endDate: str
    goal: str
    countries: list[str]


class ValidateAdAccountAdResponse(TypedDict, total=False):
    nodes: Required[list[ValidateAdAccountCreativeResponseNodesItem]]
    appliedDefaults: Required[ValidateAdAccountAdResponseAppliedDefaults]


class ListConnectionAdAccountsQuery(TypedDict, total=False):
    selectedOnly: bool
    adAccountId: str
    limit: int


class ListConnectionAdAccountsResponseDataItem(TypedDict, total=False):
    id: Required[str | None]
    platformAdAccountId: Required[str]
    name: str | None
    currency: str | None
    selected: Required[bool]
    selectable: bool
    unusableReason: str | None


class ListConnectionAdAccountsResponseMeta(TypedDict, total=False):
    cachedAt: Required[str | None]
    platformStale: Required[bool]
    stale: Required[bool]
    staleSince: Required[str | None]


class ListConnectionAdAccountsResponse(TypedDict, total=False):
    data: Required[list[ListConnectionAdAccountsResponseDataItem]]
    meta: Required[ListConnectionAdAccountsResponseMeta]


class ListBusinessesResponseDataItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    verificationStatus: Required[str | None]
    createdAt: Required[str | None]
    advertiserCount: Required[float | None]


class ListBusinessesResponse(TypedDict, total=False):
    data: Required[list[ListBusinessesResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class ListBusinessUsersResponseDataItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    email: Required[str | None]
    role: Required[str | None]
    type: Required[Literal["person", "system_user"]]


class ListBusinessUsersResponse(TypedDict, total=False):
    data: Required[list[ListBusinessUsersResponseDataItem]]


class ListPageUsersQuery(TypedDict, total=False):
    businessId: Required[str]


class ListPageUsersResponseDataItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    tasks: Required[list[str]]


class ListPageUsersResponse(TypedDict, total=False):
    data: Required[list[ListPageUsersResponseDataItem]]


class AssignPageUserBody(TypedDict, total=False):
    businessId: Required[str]
    tasks: Required[
        list[
            Literal[
                "MANAGE",
                "CREATE_CONTENT",
                "MODERATE",
                "MESSAGING",
                "ADVERTISE",
                "ANALYZE",
            ]
        ]
    ]


class AssignPageUserResponseOption1(TypedDict, total=False):
    userId: Required[str]
    tasks: Required[list[str]]


class ListAdAccountUsersQuery(TypedDict, total=False):
    businessId: Required[str]
    connectionId: str


class AssignAdAccountUserBody(TypedDict, total=False):
    tasks: Required[list[Literal["MANAGE", "ADVERTISE", "ANALYZE", "DRAFT"]]]


class ListAdAccountCampaignsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    fromDate: str
    toDate: str
    sort: Literal["created-desc", "created-asc", "spend-desc", "spend-asc"]
    include: str
    granularity: Literal["total", "day"]
    compare: Literal["previous"]
    model: Literal[
        "last_click",
        "first_touch",
        "last_non_direct",
        "linear",
        "position_based",
        "time_decay",
        "w_shaped",
    ]
    platform: Literal[
        "facebook",
        "instagram",
        "google",
        "tiktok",
        "linkedin",
        "pinterest",
        "twitter",
        "openai",
        "reddit",
        "microsoft",
        "amazon",
        "tradedesk",
        "applovin",
        "snapchat",
        "taboola",
        "apple",
    ]
    campaignId: str
    status: str
    search: str
    origin: Literal["all", "zernio"]
    pageId: str
    profileId: str
    updatedSince: str
    hasDelivery: bool
    minSpend: float
    includeMetrics: bool


class ListAdAccountCampaignsResponseMetaPreviousRange(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]


class ListAdAccountCampaignsResponseMetaResultMetricsItem(TypedDict, total=False):
    key: Required[str]
    label: Required[str]
    kind: Required[str]
    currency: Required[str | None]
    formula: Required[str | None]
    builtIn: Required[bool]


class ListAdAccountCampaignsResponseMeta(TypedDict, total=False):
    backfillPending: Required[bool]
    fromDate: Required[str | None]
    toDate: Required[str | None]
    previousRange: ListAdAccountCampaignsResponseMetaPreviousRange
    syncedAt: Required[str | None]
    resultMetrics: list[ListAdAccountCampaignsResponseMetaResultMetricsItem]
    stale: Required[bool]
    staleSince: Required[str | None]


class ListAdAccountCampaignsResponse(TypedDict, total=False):
    data: Required[list[CampaignListItem]]
    pagination: Required[ListExternalPostsResponsePagination]
    meta: Required[ListAdAccountCampaignsResponseMeta]


class ListLeadsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    accountId: str
    accountIds: str
    formId: str
    status: str
    campaignId: str
    platform: Literal["meta", "google", "linkedin", "web"]
    q: str
    adAccountId: str
    since: int
    until: int
    include: str


class ListLeadsResponseDataItemAttributionOption1(TypedDict, total=False):
    clickIds: dict[str, str]
    utm: dict[str, str]
    visitorId: str
    sourceUrl: str
    siteId: str


class ListLeadsResponseDataItem(TypedDict, total=False):
    id: Required[str | None]
    platform: Required[str | None]
    publisherPlatform: Required[Literal["facebook", "instagram"] | None]
    leadgenId: Required[str]
    formId: Required[str | None]
    formName: Required[str | None]
    accountId: Required[str]
    adId: Required[str | None]
    adsetId: Required[str | None]
    campaignId: Required[str | None]
    isOrganic: Required[bool]
    createdTime: Required[str | None]
    fields: Required[dict[str, JsonValue] | None]
    fieldData: Required[list[JsonValue] | None]
    consents: Required[JsonValue]
    contentNotRetained: Required[bool]
    status: Required[str | None]
    statusChangedAt: Required[str | None]
    value: Required[float | None]
    currency: Required[str | None]
    contactId: Required[str | None]
    firstContactedAt: Required[str | None]
    conversationId: Required[str | None]
    webhookDeliveredAt: Required[str | None]
    attribution: Required[ListLeadsResponseDataItemAttributionOption1 | None]


class ListLeadsResponseMeta(TypedDict, total=False):
    source: Required[Literal["stored", "live"]]
    lastCheckedAt: Required[str | None]
    contentNotRetained: Required[bool]


class ListLeadsResponse(TypedDict, total=False):
    data: Required[list[ListLeadsResponseDataItem]]
    pagination: Required[ListExternalPostsResponsePagination]
    meta: Required[ListLeadsResponseMeta]


class CreateLeadBody(TypedDict, total=False):
    profileId: Required[str]
    email: str
    phone: str
    fields: dict[str, str]
    formId: str
    formName: str
    leadId: str
    submittedAt: str
    sourceUrl: str
    visitorId: str
    clickIds: dict[str, str]
    utm: dict[str, str]


class CreateLeadResponseOption1(TypedDict, total=False):
    lead: Required[ListLeadsResponseDataItem]
    created: Required[bool]


class UpdateLeadBody(TypedDict, total=False):
    status: Required[
        Literal[
            "new", "contacted", "unreachable", "qualified", "converted", "disqualified"
        ]
    ]
    value: float
    currency: str


class DeleteLeadResponseDeleted(TypedDict, total=False):
    id: Required[str]
    leadgenId: Required[str]


class DeleteLeadResponse(TypedDict, total=False):
    deleted: Required[DeleteLeadResponseDeleted]
    metaDeletion: Required[Literal["deleted", "not_found", "kept", "failed"]]
    metaError: str


class ListFormLeadsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    accountId: Required[str]
    since: int
    until: int
    include: str


class GetAdMetricsQuery(TypedDict, total=False):
    adId: Required[str]
    granularity: Literal["total", "day"]
    fromDate: str
    toDate: str
    breakdowns: str
    attributionWindows: str


class GetAdMetricsResponseDataItemSummary(TypedDict, total=False):
    spend: Required[float]
    impressions: Required[float]
    reach: Required[float]
    clicks: Required[float]
    engagement: Required[float]
    ctr: Required[float]
    cpc: Required[float]
    cpm: Required[float]
    conversions: Required[float]
    allConversions: Required[float]
    costPerConversion: Required[float]
    actions: Required[dict[str, float]]
    actionValues: Required[dict[str, float]]
    purchaseValue: Required[float]
    roas: Required[float]
    costPerAction: Required[dict[str, float]]
    outboundClicks: Required[float]
    outboundClicksCtr: Required[float]
    inlineLinkClicks: Required[float]
    inlineLinkClickCtr: Required[float]
    uniqueClicks: Required[float]
    uniqueCtr: Required[float]
    funnel: Required[dict[str, float]]
    engagementBreakdown: Required[dict[str, float]]
    videoPlayActions: Required[float]
    video30SecWatchedActions: Required[float]
    videoThruplayWatchedActions: Required[float]
    videoP25WatchedActions: Required[float]
    videoP50WatchedActions: Required[float]
    videoP75WatchedActions: Required[float]
    videoP95WatchedActions: Required[float]
    videoP100WatchedActions: Required[float]
    videoAvgTimeWatchedActions: Required[float]
    video2SecWatchedActions: Required[float]
    video6SecWatchedActions: Required[float]
    video6SecFocusedViews: Required[float]
    costPerThruplay: Required[float]
    lastSyncedAt: Required[str | None]
    qualityRanking: str
    engagementRateRanking: str
    conversionRateRanking: str
    videoTotalWatchTime: float


class GetAdMetricsResponseDataItem(TypedDict, total=False):
    adId: Required[str]
    name: Required[str]
    platform: Required[str]
    status: Required[str]
    currency: Required[str | None]
    summary: Required[GetAdMetricsResponseDataItemSummary]
    daily: list[CampaignListItemDailyItem]
    breakdowns: dict[str, JsonValue]
    unsupportedBreakdowns: list[str]
    breakdownHints: dict[str, str]
    breakdownsRange: JsonValue
    breakdownErrors: list[JsonValue]
    breakdownDroppedMetrics: dict[str, list[str]]


class GetAdMetricsResponseMeta(TypedDict, total=False):
    fromDate: Required[str | None]
    toDate: Required[str | None]
    backfillPending: Required[bool]
    missingIds: Required[list[str]]
    stale: Required[bool]
    staleSince: Required[str | None]


class GetAdMetricsResponse(TypedDict, total=False):
    data: Required[list[GetAdMetricsResponseDataItem]]
    meta: Required[GetAdMetricsResponseMeta]


class GetCampaignMetricsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    fromDate: Required[str]
    toDate: Required[str]
    campaignId: str
    metrics: str
    granularity: Literal["total", "day"]
    breakdowns: str
    model: Literal[
        "last_click",
        "first_touch",
        "last_non_direct",
        "linear",
        "position_based",
        "time_decay",
        "w_shaped",
    ]


class GetCampaignMetricsResponseDataItemMetrics(TypedDict, total=False):
    spend: float
    impressions: float
    reach: float
    clicks: float
    engagement: float
    ctr: float
    cpc: float
    cpm: float
    conversions: float
    allConversions: float
    costPerConversion: float
    actions: dict[str, float]
    actionValues: dict[str, float]
    purchaseValue: float
    roas: float
    costPerAction: dict[str, float]
    outboundClicks: float
    outboundClicksCtr: float
    inlineLinkClicks: float
    inlineLinkClickCtr: float
    uniqueClicks: float
    uniqueCtr: float
    funnel: dict[str, float]
    engagementBreakdown: dict[str, float]
    videoPlayActions: float
    video30SecWatchedActions: float
    videoThruplayWatchedActions: float
    videoP25WatchedActions: float
    videoP50WatchedActions: float
    videoP75WatchedActions: float
    videoP95WatchedActions: float
    videoP100WatchedActions: float
    videoAvgTimeWatchedActions: float
    video2SecWatchedActions: float
    video6SecWatchedActions: float
    video6SecFocusedViews: float
    costPerThruplay: float


class GetCampaignMetricsResponseDataItemDailyItem(TypedDict, total=False):
    spend: float
    impressions: float
    reach: float
    clicks: float
    engagement: float
    ctr: float
    cpc: float
    cpm: float
    conversions: float
    allConversions: float
    costPerConversion: float
    actions: dict[str, float]
    actionValues: dict[str, float]
    purchaseValue: float
    roas: float
    costPerAction: dict[str, float]
    outboundClicks: float
    outboundClicksCtr: float
    inlineLinkClicks: float
    inlineLinkClickCtr: float
    uniqueClicks: float
    uniqueCtr: float
    funnel: dict[str, float]
    engagementBreakdown: dict[str, float]
    videoPlayActions: float
    video30SecWatchedActions: float
    videoThruplayWatchedActions: float
    videoP25WatchedActions: float
    videoP50WatchedActions: float
    videoP75WatchedActions: float
    videoP95WatchedActions: float
    videoP100WatchedActions: float
    videoAvgTimeWatchedActions: float
    video2SecWatchedActions: float
    video6SecWatchedActions: float
    video6SecFocusedViews: float
    costPerThruplay: float
    date: Required[str]


class GetCampaignMetricsResponseDataItem(TypedDict, total=False):
    platform: Required[str]
    adAccountId: Required[str | None]
    campaignId: Required[str]
    results: dict[str, float]
    name: str | None
    currency: str | None
    metrics: GetCampaignMetricsResponseDataItemMetrics
    daily: list[GetCampaignMetricsResponseDataItemDailyItem]
    lastSyncedAt: str | None
    platformAdAccountId: Required[str]
    breakdowns: dict[str, JsonValue]
    unsupportedBreakdowns: list[str]
    breakdownHints: dict[str, str]
    breakdownsRange: JsonValue
    breakdownErrors: list[JsonValue]
    breakdownDroppedMetrics: dict[str, list[str]]


class GetCampaignMetricsResponseMeta(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]
    stale: Required[bool]
    staleSince: Required[str | None]
    missingIds: list[str]


class GetCampaignMetricsResponse(TypedDict, total=False):
    data: Required[list[GetCampaignMetricsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[GetCampaignMetricsResponseMeta]


class GetAdSetMetricsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    fromDate: Required[str]
    toDate: Required[str]
    adSetId: str
    campaignId: str
    metrics: Required[str]
    granularity: Literal["total", "day"]


class GetAdSetMetricsResponseDataItem(TypedDict, total=False):
    platform: Required[str]
    adAccountId: Required[str | None]
    campaignId: Required[str | None]
    adSetId: Required[str]
    name: Required[str | None]
    currency: Required[str | None]
    metrics: Required[GetCampaignMetricsResponseDataItemMetrics]
    daily: list[GetCampaignMetricsResponseDataItemDailyItem]
    lastSyncedAt: Required[str | None]
    platformAdAccountId: Required[str]


class GetAdSetMetricsResponse(TypedDict, total=False):
    data: Required[list[GetAdSetMetricsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[GetCampaignMetricsResponseMeta]


class GetAdAccountMetricsQuery(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]
    adAccountId: str
    granularity: Literal["total", "day"]
    goal: str
    compare: Literal["previous"]
    model: Literal[
        "last_click",
        "first_touch",
        "last_non_direct",
        "linear",
        "position_based",
        "time_decay",
        "w_shaped",
    ]
    connectionId: str


class GetAdAccountMetricsResponseDailyItem(TypedDict, total=False):
    date: Required[str]
    currency: Required[str | None]
    spend: Required[float]
    impressions: Required[float]
    reach: Required[float]
    clicks: Required[float]
    engagement: Required[float]
    ctr: Required[float]
    cpc: Required[float]
    cpm: Required[float]
    conversions: Required[float]
    allConversions: Required[float]
    conversionsByType: Required[dict[str, float]]
    costPerConversion: Required[float]
    actions: Required[dict[str, float]]
    actionValues: Required[dict[str, float]]
    purchaseValue: Required[float]
    roas: Required[float]


class GetAdAccountMetricsResponseMeta(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]
    stale: Required[bool]
    staleSince: Required[str | None]
    previousFromDate: str
    previousToDate: str
    backfillPending: bool


class GetAdAccountMetricsResponse(TypedDict, total=False):
    results: Required[dict[str, float]]
    daily: list[GetAdAccountMetricsResponseDailyItem]
    previousDaily: list[GetAdAccountMetricsResponseDailyItem]
    meta: Required[GetAdAccountMetricsResponseMeta]


class QueryMetaAdsBodyFilteringItem(TypedDict, total=False):
    field: Required[str]
    operator: Required[str]
    value: Required[JsonValue]


class QueryMetaAdsBody(TypedDict, total=False):
    accountId: Required[str]
    adAccountId: Required[str]
    level: Literal["ad", "adset", "campaign", "account"]
    fields: list[str]
    breakdowns: list[str]
    actionBreakdowns: list[str]
    actionAttributionWindows: list[str]
    actionReportTime: str
    useUnifiedAttributionSetting: bool
    filtering: list[QueryMetaAdsBodyFilteringItem]
    datePreset: str
    fromDate: str
    toDate: str
    timeIncrement: Literal["monthly", "all_days"] | int
    objectId: str
    limit: int
    cursor: str


class QueryGoogleAdsBody(TypedDict, total=False):
    accountId: Required[str]
    adAccountId: str
    query: Required[str]
    cursor: str


class QueryTikTokAdsBody(TypedDict, total=False):
    accountId: Required[str]
    adAccountId: Required[str]
    reportType: Literal["BASIC", "AUDIENCE"]
    dataLevel: Required[
        Literal[
            "AUCTION_ADVERTISER", "AUCTION_CAMPAIGN", "AUCTION_ADGROUP", "AUCTION_AD"
        ]
    ]
    dimensions: Required[list[str]]
    metrics: Required[list[str]]
    filtering: list[QueryMetaAdsBodyFilteringItem]
    fromDate: Required[str]
    toDate: Required[str]
    pageSize: int
    cursor: str


class CreateAdCopyBody(TypedDict, total=False):
    adSetId: str
    reuseSourceCreative: bool
    renameStrategy: Literal["DEEP_RENAME", "ONLY_TOP_LEVEL_RENAME", "NO_RENAME"]
    renamePrefix: str
    renameSuffix: str
    syncAfter: bool


class CreateAdSetCopyBody(TypedDict, total=False):
    platform: str
    campaignId: str
    websiteOnly: bool
    deepCopy: bool
    startTime: str
    endTime: str
    renameStrategy: Literal["DEEP_RENAME", "ONLY_TOP_LEVEL_RENAME", "NO_RENAME"]
    renamePrefix: str
    renameSuffix: str
    syncAfter: bool


class CreateCampaignStatusChangeBodyCampaignsItem(TypedDict, total=False):
    platformCampaignId: Required[str]
    platform: Required[str]


class CreateCampaignStatusChangeBody(TypedDict, total=False):
    status: Required[Literal["active", "paused"]]
    campaigns: Required[list[CreateCampaignStatusChangeBodyCampaignsItem]]


class CreateCampaignCopyBody(TypedDict, total=False):
    platform: str
    deepCopy: bool
    startTime: str
    endTime: str
    renameStrategy: Literal["DEEP_RENAME", "ONLY_TOP_LEVEL_RENAME", "NO_RENAME"]
    renamePrefix: str
    renameSuffix: str
    syncAfter: bool


class ListAdAccountAudiencesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    connectionId: str
    type: Literal[
        "customer_list",
        "company_list",
        "engagement",
        "meta_engagement",
        "website",
        "website_retargeting",
        "lookalike",
    ]


class ListAdAccountAudiencesResponse(TypedDict, total=False):
    data: Required[list[AdAudienceListItem]]
    pagination: Required[PlatformQueryPagePagination]


class GetAudienceResponse(TypedDict, total=False):
    id: Required[str]
    accountId: Required[str]
    platform: Required[str]
    type: Required[str]
    name: Required[str]
    description: Required[str | None]
    platformAdAccountId: Required[str | None]
    platformAudienceId: Required[str | None]
    status: Required[str]
    size: Required[float]
    retentionDays: Required[float | None]
    source: Required[str | None]
    lookalikeSpec: Required[dict[str, JsonValue] | None]
    createdAt: Required[str]
    updatedAt: Required[str]
    platformData: Required[dict[str, JsonValue] | None]


class UpdateAudienceBodyCombinedListRulesItem(TypedDict, total=False):
    operator: Required[Literal["any", "all", "none"]]
    userListIds: Required[list[str]]


class UpdateAudienceBody(TypedDict, total=False):
    name: str
    description: str
    urlContains: str | list[str] | None
    retentionDays: int
    combinedListRules: list[UpdateAudienceBodyCombinedListRulesItem]
    membershipStatus: Literal["open", "closed"]


class ReplaceAudienceCompaniesBody(TypedDict, total=False):
    companies: Required[list[AdAudienceRequestOption2CompaniesItem]]


class ReplaceAudienceCompaniesResponseOption1(TypedDict, total=False):
    numReceived: Required[float]


class ListAdAccountSavedAudiencesResponse(TypedDict, total=False):
    data: Required[list[MetaSavedAudience]]
    pagination: Required[PlatformQueryPagePagination]


class ListTargetingPresetsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: Required[str]
    accountId: str


class ListTargetingPresetsResponse(TypedDict, total=False):
    data: Required[list[TargetingPreset]]
    pagination: Required[PlatformQueryPagePagination]


class CreateTargetingPresetBody(TypedDict, total=False):
    accountId: Required[str]
    name: Required[str]
    description: str
    spec: Required[TargetingSpec]


class UpdateTargetingPresetBody(TypedDict, total=False):
    name: str
    description: str
    spec: TargetingSpec


class AddAudienceUsersBodyUsersItemConsent(TypedDict, total=False):
    adUserData: Literal["granted", "denied", "unspecified"]
    adPersonalization: Literal["granted", "denied", "unspecified"]


class AddAudienceUsersBodyUsersItem(TypedDict, total=False):
    email: str
    phone: str
    firstName: str
    lastName: str
    birthYear: str
    birthMonth: str
    birthDay: str
    gender: str
    city: str
    state: str
    zip: str
    country: str
    externalId: str
    xHandle: str
    consent: AddAudienceUsersBodyUsersItemConsent
    region: str


class AddAudienceUsersBody(TypedDict, total=False):
    users: Required[list[AddAudienceUsersBodyUsersItem]]
    consent: AddAudienceUsersBodyUsersItemConsent
    dataSource: Literal["first_party", "partner_provided", "both"]


class AddAudienceUsersResponse(TypedDict, total=False):
    numReceived: Required[float]
    numInvalid: Required[float | None]
    numDroppedForConsent: Required[float]


class RemoveAudienceUsersResponse(TypedDict, total=False):
    numReceived: Required[float]
    numInvalid: Required[float]
    invalidEntrySamples: Required[dict[str, str]]


class ListAdChangesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    adAccountId: str
    status: Literal["staged", "confirming", "confirmed", "failed", "expired"]
    createdBy: str


class ListAdChangesResponse(TypedDict, total=False):
    data: Required[list[AdChangeSummaryOutput]]
    pagination: Required[PlatformQueryPagePagination]


class CreateAdChangeConfirmationsBody(TypedDict, total=False):
    ids: Required[list[str]]


class CreateAdChangeConfirmationsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    outcome: Required[Literal["confirmed", "failed", "not_found", "not_staged"]]
    change: Required[AdChangeSummaryOutput | None]
    error: Required[ConnectionErrorOption1 | None]


class CreateAdChangeConfirmationsResponse(TypedDict, total=False):
    data: Required[list[CreateAdChangeConfirmationsResponseDataItem]]


class UpdateAdChangeBody(TypedDict, total=False):
    body: Required[dict[str, JsonValue]]


class RestageAdChangeBody(TypedDict, total=False):
    acknowledge: bool


class UpdateCampaignBody(TypedDict, total=False):
    allowSharedBudgetUpdate: bool
    budget: AdAccountBoostRequestBudget
    bidStrategy: Literal[
        "LOWEST_COST_WITHOUT_CAP",
        "LOWEST_COST_WITH_BID_CAP",
        "COST_CAP",
        "LOWEST_COST_WITH_MIN_ROAS",
    ]
    bidAmount: float
    roasAverageFloor: float
    portfolioBidStrategyId: str
    targetImpressionShare: AdAccountAdRequestTargetImpressionShare
    manualCpc: AdAccountAdRequestManualCpc
    networkSettings: AdAccountAdRequestNetworkSettings
    sharedBudgetId: str | None
    trackingUrlTemplate: str
    finalUrlSuffix: str
    name: str
    platformSpecificData: dict[str, JsonValue]
    status: Literal["active", "paused"]


class UpdateCampaignTargetingBodyDevicesItemOption2(TypedDict, total=False):
    device: Required[Literal["MOBILE", "DESKTOP", "TABLET", "CONNECTED_TV"]]
    bidModifier: Required[Literal[0] | float]


class UpdateCampaignTargetingBodyLocationsOption2(TypedDict, total=False):
    countries: list[str]
    regions: list[AdAccountAdRequestZipsItem]
    cities: list[AdAccountAdRequestZipsItem]
    zips: list[AdAccountAdRequestZipsItem]
    metros: list[AdAccountAdRequestZipsItem]


class UpdateCampaignTargetingBody(TypedDict, total=False):
    devices: list[
        Literal["MOBILE", "DESKTOP", "TABLET", "CONNECTED_TV"]
        | UpdateCampaignTargetingBodyDevicesItemOption2
    ]
    locations: list[str] | UpdateCampaignTargetingBodyLocationsOption2
    excludedLocations: list[str] | UpdateCampaignTargetingBodyLocationsOption2
    languages: list[str]
    locationTargetingType: Literal["presence", "presence_or_interest"]
    audienceInclude: list[str] | None
    audienceExclude: list[str] | None
    audienceMode: Literal["observation", "targeting"]


class GetCampaignAdScheduleQuery(TypedDict, total=False):
    includePerformance: bool
    fromDate: str
    toDate: str
    windowDays: int


class UpdateCampaignAdScheduleBodyScheduleItem(TypedDict, total=False):
    dayOfWeek: Required[
        Literal[
            "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"
        ]
    ]
    startHour: Required[int]
    startMinute: Literal[0] | Literal[15] | Literal[30] | Literal[45]
    endHour: Required[int]
    endMinute: Literal[0] | Literal[15] | Literal[30] | Literal[45]
    bidModifier: float | None


class UpdateCampaignAdScheduleBody(TypedDict, total=False):
    schedule: Required[list[UpdateCampaignAdScheduleBodyScheduleItem]]


class ListCampaignNegativeKeywordListsResponse(TypedDict, total=False):
    data: Required[list[GoogleNegativeKeywordList]]
    meta: Required[ListAdAccountRecommendationsResponseMeta]


class UpdateCampaignNegativeKeywordListsBody(TypedDict, total=False):
    listIds: list[str]
    add: list[str]
    remove: list[str]


class UpdateCampaignConversionGoalsBodyGoalsItem(TypedDict, total=False):
    category: Required[str]
    origin: Required[str]
    biddable: Required[bool]


class UpdateCampaignConversionGoalsBody(TypedDict, total=False):
    goals: list[UpdateCampaignConversionGoalsBodyGoalsItem]
    goalConfigLevel: Literal["CUSTOMER", "CAMPAIGN"]
    customConversionGoalId: str | None


class CreateCampaignAssetsBody(TypedDict, total=False):
    sitelinks: list[AdAccountAdRequestSitelinksItem]
    callouts: list[str]
    structuredSnippets: list[AdAccountAdRequestStructuredSnippetsItem]
    callAssets: list[AdAccountAdRequestCallAssetsItem]
    images: list[str]
    businessName: str
    businessLogo: str


class UpdateCampaignAssetsBody(TypedDict, total=False):
    updates: Required[list[UpdateAdAccountExtensionAssetsBodyUpdatesItem]]


class DeleteCampaignAssetsBody(TypedDict, total=False):
    assetResourceNames: Required[list[str]]
    campaignAssetResourceNames: Required[list[str]]


class ListCampaignNegativeKeywordsResponse(TypedDict, total=False):
    data: Required[list[NegativeKeyword]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListAdAccountRecommendationsResponseMeta]


class UpdateAdSetBodyTargetingRegionsItem(TypedDict, total=False):
    key: Required[str]
    name: str


class UpdateAdSetBodyTargetingCitiesItem(TypedDict, total=False):
    key: Required[str]
    name: str
    radius: float
    distanceUnit: Literal["mile", "kilometer"]


class UpdateAdSetBodyTargetingCustomLocationsItem(TypedDict, total=False):
    latitude: Required[float]
    longitude: Required[float]
    radius: Required[float]
    distanceUnit: Required[Literal["mile", "kilometer"]]
    name: str
    address: str


class UpdateAdSetBodyTargetingExcludedLocations(TypedDict, total=False):
    countries: list[str]
    countryGroups: list[
        Literal[
            "africa",
            "asia",
            "europe",
            "north_america",
            "south_america",
            "oceania",
            "central_america",
            "caribbean",
            "eea",
            "euro_area",
            "nafta",
            "mercosur",
            "afta",
            "apec",
            "gcc",
            "cisfta",
            "emerging_markets",
            "itunes_app_store",
            "android_free_store",
            "android_paid_store",
        ]
    ]
    regions: list[UpdateAdSetBodyTargetingRegionsItem]
    cities: list[UpdateAdSetBodyTargetingCitiesItem]
    zips: list[UpdateAdSetBodyTargetingRegionsItem]
    places: list[UpdateAdSetBodyTargetingRegionsItem]
    neighborhoods: list[UpdateAdSetBodyTargetingRegionsItem]
    customLocations: list[UpdateAdSetBodyTargetingCustomLocationsItem]


class UpdateAdSetBodyTargetingInterestsItem(TypedDict, total=False):
    id: Required[str]
    name: str


class UpdateAdSetBodyTargetingPlacements(TypedDict, total=False):
    publisherPlatforms: list[
        Literal[
            "facebook",
            "instagram",
            "threads",
            "messenger",
            "audience_network",
            "whatsapp",
        ]
    ]
    facebookPositions: list[
        Literal[
            "feed",
            "right_hand_column",
            "marketplace",
            "story",
            "search",
            "instream_video",
            "facebook_reels",
            "facebook_reels_overlay",
            "profile_feed",
            "notification",
        ]
    ]
    instagramPositions: list[
        Literal[
            "stream",
            "story",
            "explore",
            "explore_home",
            "reels",
            "profile_feed",
            "ig_search",
            "profile_reels",
        ]
    ]
    messengerPositions: list[Literal["messenger_home", "sponsored_messages", "story"]]
    audienceNetworkPositions: list[Literal["classic", "rewarded_video"]]
    threadsPositions: list[Literal["threads_stream"]]
    whatsappPositions: list[Literal["status"]]
    devicePlatforms: list[Literal["mobile", "desktop"]]


class UpdateAdSetBodyTargeting(TypedDict, total=False):
    countries: list[str]
    countryGroups: list[
        Literal[
            "africa",
            "asia",
            "europe",
            "north_america",
            "south_america",
            "oceania",
            "central_america",
            "caribbean",
            "eea",
            "euro_area",
            "nafta",
            "mercosur",
            "afta",
            "apec",
            "gcc",
            "cisfta",
            "emerging_markets",
            "itunes_app_store",
            "android_free_store",
            "android_paid_store",
        ]
    ]
    regions: list[UpdateAdSetBodyTargetingRegionsItem]
    cities: list[UpdateAdSetBodyTargetingCitiesItem]
    zips: list[UpdateAdSetBodyTargetingRegionsItem]
    metros: list[UpdateAdSetBodyTargetingRegionsItem]
    customLocations: list[UpdateAdSetBodyTargetingCustomLocationsItem]
    places: list[UpdateAdSetBodyTargetingRegionsItem]
    neighborhoods: list[UpdateAdSetBodyTargetingRegionsItem]
    excludedLocations: UpdateAdSetBodyTargetingExcludedLocations
    ageMin: int
    ageMax: int
    gender: Literal["all", "male", "female"]
    incomeTier: Literal["top_5", "top_10", "top_10_25", "top_25_50"]
    languages: list[str]
    userOs: list[str]
    userDevice: list[str]
    interests: list[UpdateAdSetBodyTargetingInterestsItem]
    behaviors: list[UpdateAdSetBodyTargetingInterestsItem]
    workPositions: list[UpdateAdSetBodyTargetingInterestsItem]
    workEmployers: list[UpdateAdSetBodyTargetingInterestsItem]
    workIndustries: list[UpdateAdSetBodyTargetingInterestsItem]
    industries: list[str]
    companySizes: list[str]
    seniorities: list[str]
    jobFunctions: list[str]
    jobTitles: list[str]
    skills: list[str]
    audienceInclude: list[str]
    audienceExclude: list[str]
    devices: list[Literal["MOBILE", "DESKTOP", "TABLET", "CONNECTED_TV"]]
    placements: UpdateAdSetBodyTargetingPlacements
    communities: list[str]
    excludedCommunities: list[str]
    conversationKeywords: list[str]
    excludedConversationKeywords: list[str]
    advantage_audience: Literal[0] | Literal[1] | bool
    advantageAudience: Literal[0] | Literal[1] | bool


class UpdateAdSetBody(TypedDict, total=False):
    budget: AdAccountBoostRequestBudget
    status: Literal["active", "paused"]
    name: str
    bidStrategy: Literal[
        "LOWEST_COST_WITHOUT_CAP",
        "LOWEST_COST_WITH_BID_CAP",
        "COST_CAP",
        "LOWEST_COST_WITH_MIN_ROAS",
    ]
    bidAmount: float
    roasAverageFloor: float
    valueRuleSetId: str
    valueRulesApplied: bool
    dsaBeneficiary: str
    dsaPayor: str
    regionalRegulatedCategories: list[str]
    regionalRegulationIdentities: dict[str, str | float]
    platformSpecificData: dict[str, JsonValue]
    smartTargeting: AdAccountAdRequestSmartTargeting
    placements: AdAccountAdRequestTargetingPlacements | None
    targeting: UpdateAdSetBodyTargeting
    startDate: JsonValue
    endDate: JsonValue
    rawTargeting: dict[str, JsonValue]


class UpdateAdSetAudiencesBody(TypedDict, total=False):
    audienceInclude: list[str] | None
    audienceExclude: list[str] | None


class UpdateAdBodyAssetGroupImages(TypedDict, total=False):
    landscape: list[str]
    square: list[str]
    logo: list[str]


class UpdateAdBodyAssetGroup(TypedDict, total=False):
    finalUrl: str
    headlines: list[str]
    longHeadline: str
    descriptions: list[str]
    businessName: str
    images: UpdateAdBodyAssetGroupImages
    youtubeVideoIds: list[str]


class UpdateAdBodyDemandGenImages(TypedDict, total=False):
    landscape: list[str]
    square: list[str]
    portrait: list[str]
    logo: list[str]


class UpdateAdBodyDemandGen(TypedDict, total=False):
    finalUrl: str
    businessName: str
    headlines: list[str]
    longHeadlines: list[str]
    descriptions: list[str]
    callToAction: str
    images: UpdateAdBodyDemandGenImages
    youtubeVideoIds: list[str]
    channels: list[
        Literal[
            "youtube_in_stream",
            "youtube_in_feed",
            "youtube_shorts",
            "discover",
            "gmail",
            "display",
        ]
    ]
    audience: AdAccountAdRequestDemandGenAudience
    audienceId: str


class UpdateAdBodyTargetingInterestsOption1Item(TypedDict, total=False):
    id: Required[str | float]
    name: str


class UpdateAdBodyTargeting(TypedDict, total=False):
    countries: list[str]
    countryGroups: list[
        Literal[
            "africa",
            "asia",
            "europe",
            "north_america",
            "south_america",
            "oceania",
            "central_america",
            "caribbean",
            "eea",
            "euro_area",
            "nafta",
            "mercosur",
            "afta",
            "apec",
            "gcc",
            "cisfta",
            "emerging_markets",
            "itunes_app_store",
            "android_free_store",
            "android_paid_store",
        ]
    ]
    locations: list[str] | AdAccountBoostRequestTargetingExcludedLocations
    keywords: list[JsonValue]
    negativeKeywords: list[JsonValue]
    devices: list[
        Literal["MOBILE", "DESKTOP", "TABLET", "CONNECTED_TV"]
        | UpdateCampaignTargetingBodyDevicesItemOption2
    ]
    languages: list[str]
    interests: list[UpdateAdBodyTargetingInterestsOption1Item] | None
    behaviors: list[UpdateAdBodyTargetingInterestsOption1Item] | None
    industries: list[str | float] | None
    companySizes: list[str | float] | None
    seniorities: list[str | float] | None
    jobFunctions: list[str | float] | None
    jobTitles: list[str | float] | None
    skills: list[str | float] | None
    audienceInclude: list[str | float] | None
    audienceExclude: list[str | float] | None
    placements: AdAccountAdRequestTargetingPlacements
    advantage_audience: Literal[0] | Literal[1] | bool
    advantageAudience: Literal[0] | Literal[1] | bool


class UpdateAdBodyCreative(TypedDict, total=False):
    promotion: JsonValue
    creativeFeatures: dict[str, Literal["OPT_IN", "OPT_OUT"]]
    catalogFormat: Literal[
        "single_image",
        "carousel_images_multi_items",
        "carousel_images_single_item",
        "carousel_slideshows",
    ]
    messageExtensions: list[AdAccountAdRequestMessageExtensionsItem]
    headline: str
    longHeadline: str
    businessName: str
    body: str
    bodies: list[str]
    headlines: list[str]
    description: str
    descriptions: list[str]
    callToAction: str
    callToActionLink: str
    linkUrl: str
    imageUrl: str
    squareImageUrl: str
    videoUrl: str
    videoId: str
    existingCreativeId: str
    leadGenFormId: str
    caption: str
    platformPostId: str
    sparkAuthCode: str


class UpdateAdBody(TypedDict, total=False):
    headlines: list[AdAccountAdRequestAdditionalHeadlinesItemOption2]
    descriptions: list[AdAccountAdRequestAdditionalDescriptionsItemOption2]
    finalUrls: list[str]
    path1: str
    path2: str
    assetGroup: UpdateAdBodyAssetGroup
    demandGen: UpdateAdBodyDemandGen
    status: Literal["active", "paused"]
    budget: AdAccountBoostRequestBudget
    targeting: UpdateAdBodyTargeting
    name: str
    creative: UpdateAdBodyCreative
    rawTargeting: JsonValue


class ListAdAccountAlertsQuery(TypedDict, total=False):
    connectionId: str
    includeDismissed: bool


class ListAdAccountAlertsResponseMetaCounts(TypedDict, total=False):
    error: Required[float]
    warning: Required[float]
    info: Required[float]


class ListAdAccountAlertsResponseMeta(TypedDict, total=False):
    counts: Required[ListAdAccountAlertsResponseMetaCounts]


class ListAdAccountAlertsResponse(TypedDict, total=False):
    data: Required[list[AdAlert]]
    meta: Required[ListAdAccountAlertsResponseMeta]


class DismissAdAccountAlertResponse(TypedDict, total=False):
    id: Required[str]
    dismissed: Required[Literal[True]]
    dismissedUntil: Required[str]


class GetMetricsCatalogQuery(TypedDict, total=False):
    entity: Literal[
        "posts",
        "accounts",
        "insights",
        "inbox",
        "ads",
        "campaigns",
        "ad-sets",
        "ad-accounts",
        "tracking",
    ]
    platform: Literal[
        "tiktok",
        "instagram",
        "facebook",
        "youtube",
        "linkedin",
        "twitter",
        "threads",
        "pinterest",
        "reddit",
        "bluesky",
        "googlebusiness",
        "telegram",
        "snapchat",
        "whatsapp",
        "discord",
        "slack",
        "google",
        "microsoft",
        "openai",
        "applovin",
    ]


class GetMetricsCatalogResponse(TypedDict, total=False):
    data: Required[list[MetricEntity]]
    pagination: Required[PlatformQueryPagePagination]


class GetPostMetricsQuery(TypedDict, total=False):
    postId: str
    platformPostId: str
    accountId: str
    profileId: str
    metrics: str
    groupBy: str
    fromDate: str
    toDate: str
    platform: Literal[
        "tiktok",
        "instagram",
        "facebook",
        "youtube",
        "linkedin",
        "twitter",
        "threads",
        "pinterest",
        "reddit",
        "bluesky",
        "googlebusiness",
        "telegram",
        "snapchat",
        "whatsapp",
        "discord",
        "slack",
    ]
    granularity: Literal["total", "day"]
    origin: Literal["all", "zernio", "external"]
    sort: str
    include: str
    changedSince: str
    limit: int
    cursor: str


class GetPostMetricsResponseMetaMetricsSample(TypedDict, total=False):
    posts: Required[int]
    limit: Required[int]


class GetPostMetricsResponseMeta(TypedDict, total=False):
    entity: Required[Literal["posts"]]
    granularity: Required[Literal["total", "day"]]
    fromDate: Required[str | None]
    toDate: Required[str | None]
    missingIds: Required[list[str]]
    total: Required[int | None]
    syncRequestedAccountIds: list[str]
    analyticsOff: list[AnalyticsOffAccount]
    metricsSample: GetPostMetricsResponseMetaMetricsSample
    stale: Required[bool]
    staleSince: Required[str | None]


class GetPostMetricsResponse(TypedDict, total=False):
    data: Required[
        list[
            PostMetricRow
            | PostMetricGroup
            | PostMetricSlot
            | PostMetricAge
            | PostMetricFormat
            | PostMetricChange
        ]
    ]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[GetPostMetricsResponseMeta]


class GetAccountMetricsQuery(TypedDict, total=False):
    accountId: str
    profileId: str
    metrics: str
    groupBy: str
    fromDate: str
    toDate: str
    platform: Literal[
        "tiktok",
        "instagram",
        "facebook",
        "youtube",
        "linkedin",
        "twitter",
        "threads",
        "pinterest",
        "reddit",
        "bluesky",
        "googlebusiness",
        "telegram",
        "snapchat",
        "whatsapp",
        "discord",
        "slack",
    ]
    granularity: Literal["total", "day", "week", "month"]
    attribution: Literal["publish", "received"]
    limit: int
    cursor: str


class GetAccountMetricsResponseMeta(TypedDict, total=False):
    entity: Required[Literal["accounts"]]
    granularity: Required[Literal["total", "day", "week", "month"]]
    groupBy: Required[Literal["account", "platform", "none"]]
    attribution: Required[Literal["publish", "received"]]
    fromDate: Required[str]
    toDate: Required[str]
    stale: Required[bool]
    staleSince: Required[str | None]


class GetAccountMetricsResponse(TypedDict, total=False):
    data: Required[list[AccountMetricRow]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[GetAccountMetricsResponseMeta]


class GetInsightsMetricsQuery(TypedDict, total=False):
    accountId: Required[str]
    metrics: str
    platformPostId: str
    granularity: Literal["total", "day"]
    groupBy: str
    breakdown: str
    timeframe: Literal["this_week", "this_month"]
    cursor: str
    limit: int
    fromDate: str
    toDate: str


class GetInsightsMetricsResponseMetaUnavailableMetricsItem(TypedDict, total=False):
    metric: Required[str]
    reason: Required[str]
    message: Required[str]


class GetInsightsMetricsResponseMetaUnitsValue(TypedDict, total=False):
    unit: Required[str]
    currency: Required[str | None]


class GetInsightsMetricsResponseMetaVideo(TypedDict, total=False):
    title: Required[str | None]
    publishedAt: Required[str | None]
    durationSeconds: Required[float | None]


class GetInsightsMetricsResponseMeta(TypedDict, total=False):
    entity: Required[Literal["insights"]]
    accountId: Required[str]
    platformPostId: Required[str | None]
    platform: Required[str]
    granularity: Required[Literal["total", "day"]]
    groupBy: Required[str]
    timeframe: Required[Literal["this_week", "this_month"] | None]
    fromDate: Required[str | None]
    toDate: Required[str | None]
    unavailableMetrics: Required[
        list[GetInsightsMetricsResponseMetaUnavailableMetricsItem]
    ]
    units: Required[dict[str, GetInsightsMetricsResponseMetaUnitsValue]]
    dataDelay: Required[str | None]
    provisionalSince: Required[str | None]
    stale: Required[bool]
    video: GetInsightsMetricsResponseMetaVideo
    lastSyncedAt: str | None
    syncPending: bool
    source: Literal["live", "archived", "cached", "unavailable"]


class GetInsightsMetricsResponse(TypedDict, total=False):
    data: Required[list[InsightMetricRow]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[GetInsightsMetricsResponseMeta]


class GetInboxMetricsQuery(TypedDict, total=False):
    conversationId: str
    accountId: str
    profileId: str
    metrics: str
    groupBy: str
    fromDate: str
    toDate: str
    platform: str
    source: str
    granularity: Literal["total", "day", "week"]
    sort: str
    include: str
    limit: int
    cursor: str


class GetInboxMetricsResponseMeta(TypedDict, total=False):
    entity: Required[Literal["inbox"]]
    granularity: Required[Literal["total", "day", "week"]]
    groupBy: Required[list[str]]
    fromDate: Required[str]
    toDate: Required[str]
    total: Required[int | None]
    totalIsCapped: Required[bool]
    stale: Required[bool]
    staleSince: Required[str | None]


class GetInboxMetricsResponse(TypedDict, total=False):
    data: Required[list[InboxMetricRow]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[GetInboxMetricsResponseMeta]


class QueryGoogleAnalyticsBodyOption1DateRangesItem(TypedDict, total=False):
    startDate: Required[str]
    endDate: Required[str]
    name: str


class QueryGoogleAnalyticsBodyOption1(TypedDict, total=False):
    reportType: Required[Literal["standard"]]
    accountId: Required[str]
    dimensions: list[str]
    metrics: Required[list[str]]
    dimensionFilter: dict[str, JsonValue]
    metricFilter: dict[str, JsonValue]
    orderBys: list[dict[str, JsonValue]]
    limit: int
    dateRanges: list[QueryGoogleAnalyticsBodyOption1DateRangesItem]
    keepEmptyRows: bool
    currencyCode: str
    cursor: str


class QueryGoogleAnalyticsBodyOption2MinuteRangesItem(TypedDict, total=False):
    startMinutesAgo: int
    endMinutesAgo: int
    name: str


class QueryGoogleAnalyticsBodyOption2(TypedDict, total=False):
    reportType: Required[Literal["realtime"]]
    accountId: Required[str]
    dimensions: list[str]
    metrics: Required[list[str]]
    dimensionFilter: dict[str, JsonValue]
    metricFilter: dict[str, JsonValue]
    orderBys: list[dict[str, JsonValue]]
    limit: int
    minuteRanges: list[QueryGoogleAnalyticsBodyOption2MinuteRangesItem]


class CreateSearchConsoleUrlInspectionBody(TypedDict, total=False):
    accountId: Required[str]
    inspectionUrl: Required[str]
    languageCode: str


class CreateMetricReportBody(TypedDict, total=False):
    accountId: Required[str]
    adAccountId: Required[str]
    level: Literal["ad", "adset", "campaign", "account"]
    fields: list[str]
    breakdowns: list[str]
    actionBreakdowns: list[str]
    actionAttributionWindows: list[str]
    actionReportTime: str
    useUnifiedAttributionSetting: bool
    filtering: list[QueryMetaAdsBodyFilteringItem]
    fromDate: Required[str]
    toDate: Required[str]
    timeIncrement: Literal["monthly", "all_days"] | int
    source: Required[Literal["meta-ads"]]


class ListAutomationTemplatesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    source: Literal["team", "zernio"]


class ListAutomationTemplatesResponse(TypedDict, total=False):
    data: Required[list[AutomationTemplateSummary]]
    pagination: Required[PlatformQueryPagePagination]


class CreateAutomationTemplateBodyFromOption1(TypedDict, total=False):
    automationIds: Required[list[str]]


class CreateAutomationTemplateBodyFromOption2(TypedDict, total=False):
    templateId: Required[str]


CreateAutomationTemplateBody = TypedDict(
    "CreateAutomationTemplateBody",
    {
        "name": "Required[str]",
        "description": "str",
        "from": "CreateAutomationTemplateBodyFromOption1 | CreateAutomationTemplateBodyFromOption2",
        "automations": "list[dict[str, JsonValue]]",
    },
    total=False,
)

UpdateAutomationTemplateBody = TypedDict(
    "UpdateAutomationTemplateBody",
    {
        "name": "str",
        "description": "str",
        "visibility": 'Literal["team", "link"]',
        "from": "CreateAutomationTemplateBodyFromOption1 | CreateAutomationTemplateBodyFromOption2",
        "automations": "list[dict[str, JsonValue]]",
    },
    total=False,
)


class InstallAutomationTemplateBodyTargetsItem(TypedDict, total=False):
    inputs: Required[dict[str, JsonValue]]


class InstallAutomationTemplateBody(TypedDict, total=False):
    inputs: dict[str, JsonValue]
    targets: list[InstallAutomationTemplateBodyTargetsItem]
    status: Literal["active", "paused"]


ListAutomationActionsQuery = TypedDict(
    "ListAutomationActionsQuery",
    {
        "limit": "int",
        "cursor": "str",
        "automationId": "str",
        "accountId": "str",
        "type": "str",
        "from": "str",
        "to": "str",
    },
    total=False,
)


class ListAutomationActionsResponse(TypedDict, total=False):
    data: Required[list[AutomationAction]]
    pagination: Required[PlatformQueryPagePagination]


class UpdateAutomationControlsBody(TypedDict, total=False):
    paused: Required[bool]


class UpdateAdAccountAutomationControlsBody(TypedDict, total=False):
    paused: bool
    dailyRaiseLimit: float | None


class ListAutomationAlertsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    automationId: str
    adAccountId: str
    state: Literal["pending", "open", "resolved"]


class ListAutomationAlertsResponse(TypedDict, total=False):
    data: Required[list[AutomationAlert]]
    pagination: Required[PlatformQueryPagePagination]


class PreviewAutomationDraftBody(TypedDict, total=False):
    name: JsonValue
    description: JsonValue
    status: JsonValue
    trigger: JsonValue
    orTriggers: JsonValue
    subjects: JsonValue
    filter: JsonValue
    conditions: JsonValue
    alert: JsonValue
    steps: JsonValue
    limits: JsonValue
    graph: JsonValue


class BacktestAutomationDraftQuery(TypedDict, total=False):
    days: int


class ListAutomationsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    kind: Required[
        Literal["ad_rule", "event", "scheduled", "sequence", "comment", "workflow"]
    ]
    profileId: str
    q: str


class ListAutomationsResponse(TypedDict, total=False):
    data: Required[list[Automation]]
    pagination: Required[PlatformQueryPagePagination]


class DuplicateAutomationBody(TypedDict, total=False):
    name: str


class TakeOverAutomationResponse(TypedDict, total=False):
    id: Required[str]
    userId: Required[str]


class ListAutomationApprovalsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    status: Literal["pending", "approved", "rejected", "expired", "cancelled"]


class ListAutomationApprovalsResponse(TypedDict, total=False):
    data: Required[list[AutomationApproval]]
    pagination: Required[PlatformQueryPagePagination]


class ApproveAutomationApprovalBody(TypedDict, total=False):
    token: str


class CreateAutomationDryRunBody(TypedDict, total=False):
    event: dict[str, JsonValue]
    subjectId: str


class CreateAutomationDryRunResponse(TypedDict, total=False):
    decision: Required[AutomationDryRunDecision]


class GetAutomationDryRunSampleResponse(TypedDict, total=False):
    kind: Required[str]
    sample: Required[AutomationDryRunSample]


class ListAutomationRunsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    status: Literal["live", "paused", "completed", "exited", "failed"]


class ListAutomationRunsResponse(TypedDict, total=False):
    data: Required[list[AutomationRunOutput]]
    pagination: Required[PlatformQueryPagePagination]


class ListAutomationRunEventsResponse(TypedDict, total=False):
    data: Required[list[AutomationRunEvent]]


class StartAutomationRunBody(TypedDict, total=False):
    conversationId: str
    contactId: str
    to: str
    variables: dict[str, JsonValue]


class StartAutomationRunResponseWarningsItem(TypedDict, total=False):
    code: Required[Literal["outside_messaging_window"]]
    message: Required[str]
    lastIncomingAt: Required[str | None]


class StartAutomationRunResponse(TypedDict, total=False):
    runId: Required[str]
    automationId: Required[str]
    warnings: list[StartAutomationRunResponseWarningsItem]


class StartAutomationManualRunBody(TypedDict, total=False):
    conversationId: str
    contactId: str
    to: str
    text: str


class StartAutomationManualRunResponse(TypedDict, total=False):
    runId: Required[str]
    automationId: Required[str]


class CreateAutomationEnrollmentBody(TypedDict, total=False):
    contactIds: Required[list[str]]


class ListAutomationVersionsResponse(TypedDict, total=False):
    data: Required[list[AutomationVersion]]


class ListBlogsResponse(TypedDict, total=False):
    data: Required[list[Blog]]
    pagination: Required[PlatformQueryPagePagination]


class CreateBlogBody(TypedDict, total=False):
    accountId: Required[str]
    title: Required[str]
    handle: str


class UpdateBlogBody(TypedDict, total=False):
    title: str
    handle: str


class ListBlogArticlesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    handle: str


class ListBlogArticlesResponse(TypedDict, total=False):
    data: Required[list[BlogArticle]]
    pagination: Required[PlatformQueryPagePagination]


class CreateBlogArticleBodySeo(TypedDict, total=False):
    title: str
    description: str


class CreateBlogArticleBody(TypedDict, total=False):
    title: Required[str]
    bodyHtml: str
    handle: str
    tags: list[str]
    author: str
    excerpt: str
    image: TwitterPlatformOptionsArticleCover
    seo: CreateBlogArticleBodySeo
    isPublished: bool
    publishDate: str
    fieldData: dict[str, JsonValue]


class UpdateBlogArticleBody(TypedDict, total=False):
    title: str
    bodyHtml: str
    handle: str
    tags: list[str]
    author: str
    excerpt: str
    image: TwitterPlatformOptionsArticleCover
    seo: CreateBlogArticleBodySeo
    isPublished: bool
    publishDate: str
    fieldData: dict[str, JsonValue]


class ListOperationsQuery(TypedDict, total=False):
    q: str


class ListOperationsResponse(TypedDict, total=False):
    data: Required[list[OperationSummary]]
    pagination: Required[PlatformQueryPagePagination]


class ListDiscordMembersResponse(TypedDict, total=False):
    data: Required[list[DiscordMember]]
    pagination: Required[PlatformQueryPagePagination]


class SearchDiscordMembersQuery(TypedDict, total=False):
    query: Required[str]
    limit: int


class SearchDiscordMembersResponse(TypedDict, total=False):
    data: Required[list[DiscordMember]]


class AddDiscordMemberRoleBody(TypedDict, total=False):
    roleId: Required[str]


class ListDiscordRolesResponse(TypedDict, total=False):
    data: Required[list[DiscordRole]]


class CreateDiscordRoleBody(TypedDict, total=False):
    name: Required[str]
    color: int
    hoist: bool
    mentionable: bool
    permissions: str


class UpdateDiscordRoleBody(TypedDict, total=False):
    name: str
    color: int
    hoist: bool
    mentionable: bool
    permissions: str


class ListDiscordEventsQuery(TypedDict, total=False):
    withUserCount: bool


class ListDiscordEventsResponse(TypedDict, total=False):
    data: Required[list[DiscordScheduledEvent]]


class CreateDiscordEventBodyEntityOption1(TypedDict, total=False):
    type: Required[Literal["external"]]
    location: Required[str]
    endsAt: Required[str]


class CreateDiscordEventBodyEntityOption2(TypedDict, total=False):
    type: Required[Literal["voice"]]
    channelId: Required[str]
    endsAt: str


class CreateDiscordEventBodyEntityOption3(TypedDict, total=False):
    type: Required[Literal["stage"]]
    channelId: Required[str]
    endsAt: str


class CreateDiscordEventBody(TypedDict, total=False):
    name: Required[str]
    description: str
    startsAt: Required[str]
    entity: Required[
        CreateDiscordEventBodyEntityOption1
        | CreateDiscordEventBodyEntityOption2
        | CreateDiscordEventBodyEntityOption3
    ]
    imageUrl: str


class UpdateDiscordEventBody(TypedDict, total=False):
    name: str
    description: str
    startsAt: str
    endsAt: str
    location: str
    status: Literal["scheduled", "active", "completed", "cancelled"]
    imageUrl: str


class ListDiscordPinsResponse(TypedDict, total=False):
    data: Required[list[DiscordMessage]]


class CreateDiscordThreadBody(TypedDict, total=False):
    name: Required[str]
    messageId: str
    autoArchiveDuration: Literal[60] | Literal[1440] | Literal[4320] | Literal[10080]


class SendDiscordDirectMessageBodyEmbedsItemFooter(TypedDict, total=False):
    text: Required[str]
    icon_url: str


class SendDiscordDirectMessageBodyEmbedsItemAuthor(TypedDict, total=False):
    name: Required[str]
    url: str
    icon_url: str


class SendDiscordDirectMessageBodyEmbedsItem(TypedDict, total=False):
    title: str
    description: str
    url: str
    color: int
    image: TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
    thumbnail: TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
    footer: SendDiscordDirectMessageBodyEmbedsItemFooter
    author: SendDiscordDirectMessageBodyEmbedsItemAuthor
    fields: list[DiscordPlatformOptionsEmbedsItemFieldsItem]


class SendDiscordDirectMessageBodyAttachmentsItem(TypedDict, total=False):
    type: Required[Literal["image", "video", "gif", "document"]]
    url: Required[str]
    filename: str
    mimeType: str
    size: int


class SendDiscordDirectMessageBody(TypedDict, total=False):
    userId: Required[str]
    content: str
    embeds: list[SendDiscordDirectMessageBodyEmbedsItem]
    attachments: list[SendDiscordDirectMessageBodyAttachmentsItem]
    tts: bool


class SearchXTweetsQuery(TypedDict, total=False):
    query: Required[str]
    limit: int
    cursor: str
    sinceId: str
    untilId: str
    startTime: str
    endTime: str
    sortOrder: Literal["recency", "relevancy"]


class SearchXTweetsResponse(TypedDict, total=False):
    data: Required[list[XTweet]]
    pagination: Required[PlatformQueryPagePagination]
    newestId: Required[str | None]
    oldestId: Required[str | None]


class RetweetXTweetBody(TypedDict, total=False):
    tweetId: Required[str]


class FollowXUserBody(TypedDict, total=False):
    userId: Required[str]


class ListWhatsAppSandboxSessionsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    phoneE164: Required[str]
    status: Required[str]
    expiresAt: Required[str]
    activatedAt: Required[str | None]
    createdAt: Required[str | None]


class ListWhatsAppSandboxSessionsResponse(TypedDict, total=False):
    data: Required[list[ListWhatsAppSandboxSessionsResponseDataItem]]
    sandboxNumber: Required[str | None]


class StartWhatsAppSandboxSessionBody(TypedDict, total=False):
    phone: Required[str]


class StartWhatsAppSandboxSessionResponse(TypedDict, total=False):
    session: Required[ListWhatsAppSandboxSessionsResponseDataItem]
    sandboxNumber: Required[str | None]


class ListWhatsAppTemplatesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    name: str
    status: Literal[
        "APPROVED",
        "REJECTED",
        "PENDING",
        "PAUSED",
        "DISABLED",
        "IN_APPEAL",
        "PENDING_DELETION",
    ]
    language: str


class ListWhatsAppTemplatesResponse(TypedDict, total=False):
    data: Required[list[WhatsAppTemplate]]
    pagination: Required[PlatformQueryPagePagination]


class CreateWhatsAppTemplateBodyComponentsItemOption1ExampleHeaderTextNamedParamsItem(
    TypedDict, total=False
):
    param_name: Required[str]
    example: Required[str]


class CreateWhatsAppTemplateBodyComponentsItemOption1Example(TypedDict, total=False):
    header_text: list[str]
    header_text_named_params: list[
        CreateWhatsAppTemplateBodyComponentsItemOption1ExampleHeaderTextNamedParamsItem
    ]
    header_handle: list[str]


class CreateWhatsAppTemplateBodyComponentsItemOption1(TypedDict, total=False):
    type: Required[Literal["header"]]
    format: Required[Literal["text", "image", "video", "gif", "document", "location"]]
    text: str
    example: CreateWhatsAppTemplateBodyComponentsItemOption1Example


class CreateWhatsAppTemplateBodyComponentsItemOption2Example(TypedDict, total=False):
    body_text: list[list[str]]
    body_text_named_params: list[
        CreateWhatsAppTemplateBodyComponentsItemOption1ExampleHeaderTextNamedParamsItem
    ]


class CreateWhatsAppTemplateBodyComponentsItemOption2(TypedDict, total=False):
    type: Required[Literal["body"]]
    text: str
    add_security_recommendation: bool
    example: CreateWhatsAppTemplateBodyComponentsItemOption2Example


class CreateWhatsAppTemplateBodyComponentsItemOption3(TypedDict, total=False):
    type: Required[Literal["footer"]]
    text: str
    code_expiration_minutes: int


class CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption1(
    TypedDict, total=False
):
    type: Required[Literal["quick_reply"]]
    text: Required[str]


class CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption2(
    TypedDict, total=False
):
    type: Required[Literal["url"]]
    text: Required[str]
    url: Required[str]
    example: list[str]


class CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption3(
    TypedDict, total=False
):
    type: Required[Literal["phone_number"]]
    text: Required[str]
    phone_number: Required[str]


class CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption4(
    TypedDict, total=False
):
    type: Required[Literal["otp"]]
    text: str
    otp_type: Required[Literal["copy_code", "one_tap", "zero_tap"]]
    autofill_text: str
    package_name: str
    signature_hash: str


class CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption5(
    TypedDict, total=False
):
    type: Required[Literal["flow"]]
    text: Required[str]
    flow_id: str
    flow_name: str
    flow_json: str
    flow_action: str
    navigate_screen: str


class CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption6(
    TypedDict, total=False
):
    type: Required[Literal["copy_code"]]
    example: Required[str]


class CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption7(
    TypedDict, total=False
):
    type: Required[Literal["mpm"]]
    text: Required[str]


class CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption8(
    TypedDict, total=False
):
    type: Required[Literal["catalog"]]
    text: Required[str]


class CreateWhatsAppTemplateBodyComponentsItemOption4(TypedDict, total=False):
    type: Required[Literal["buttons"]]
    buttons: Required[
        list[
            CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption1
            | CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption2
            | CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption3
            | CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption4
            | CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption5
            | CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption6
            | CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption7
            | CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption8
        ]
    ]


class CreateWhatsAppTemplateBodyComponentsItemOption5LimitedTimeOffer(
    TypedDict, total=False
):
    text: Required[str]
    has_expiration: bool


class CreateWhatsAppTemplateBodyComponentsItemOption5(TypedDict, total=False):
    type: Required[Literal["limited_time_offer"]]
    limited_time_offer: Required[
        CreateWhatsAppTemplateBodyComponentsItemOption5LimitedTimeOffer
    ]


class CreateWhatsAppTemplateBodyComponentsItemOption6CardsItem(TypedDict, total=False):
    components: Required[
        list[
            CreateWhatsAppTemplateBodyComponentsItemOption1
            | CreateWhatsAppTemplateBodyComponentsItemOption2
            | CreateWhatsAppTemplateBodyComponentsItemOption4
        ]
    ]


class CreateWhatsAppTemplateBodyComponentsItemOption6(TypedDict, total=False):
    type: Required[Literal["carousel"]]
    cards: Required[list[CreateWhatsAppTemplateBodyComponentsItemOption6CardsItem]]


class CreateWhatsAppTemplateBody(TypedDict, total=False):
    name: Required[str]
    category: Required[Literal["AUTHENTICATION", "MARKETING", "UTILITY"]]
    language: Required[str]
    parameterFormat: Literal["positional", "named"]
    components: list[
        CreateWhatsAppTemplateBodyComponentsItemOption1
        | CreateWhatsAppTemplateBodyComponentsItemOption2
        | CreateWhatsAppTemplateBodyComponentsItemOption3
        | CreateWhatsAppTemplateBodyComponentsItemOption4
        | CreateWhatsAppTemplateBodyComponentsItemOption5
        | CreateWhatsAppTemplateBodyComponentsItemOption6
    ]
    libraryTemplateName: str
    libraryTemplateBodyInputs: dict[str, JsonValue]
    libraryTemplateButtonInputs: list[dict[str, JsonValue]]
    messageSendTtlSeconds: int


class UpdateWhatsAppTemplateBody(TypedDict, total=False):
    components: list[
        CreateWhatsAppTemplateBodyComponentsItemOption1
        | CreateWhatsAppTemplateBodyComponentsItemOption2
        | CreateWhatsAppTemplateBodyComponentsItemOption3
        | CreateWhatsAppTemplateBodyComponentsItemOption4
        | CreateWhatsAppTemplateBodyComponentsItemOption5
        | CreateWhatsAppTemplateBodyComponentsItemOption6
    ]
    messageSendTtlSeconds: int


class GetWhatsAppLibraryTemplateQuery(TypedDict, total=False):
    language: str


class UpdateWhatsAppFlowsEncryptionKeyBody(TypedDict, total=False):
    businessPublicKey: Required[str]


class ListWhatsAppFlowsResponse(TypedDict, total=False):
    data: Required[list[WhatsAppFlow]]
    pagination: Required[PlatformQueryPagePagination]


class CreateWhatsAppFlowBody(TypedDict, total=False):
    name: Required[str]
    categories: Required[
        list[
            Literal[
                "SIGN_UP",
                "SIGN_IN",
                "APPOINTMENT_BOOKING",
                "LEAD_GENERATION",
                "CONTACT_US",
                "CUSTOMER_SUPPORT",
                "SURVEY",
                "OTHER",
            ]
        ]
    ]
    cloneFlowId: str
    asVersion: bool
    endpointUri: str


class UpdateWhatsAppFlowBody(TypedDict, total=False):
    name: str
    categories: list[
        Literal[
            "SIGN_UP",
            "SIGN_IN",
            "APPOINTMENT_BOOKING",
            "LEAD_GENERATION",
            "CONTACT_US",
            "CUSTOMER_SUPPORT",
            "SURVEY",
            "OTHER",
        ]
    ]
    endpointUri: str
    flowJson: str | dict[str, JsonValue]
    status: Literal["published", "deprecated"]


class ListWhatsAppFlowAssetsResponse(TypedDict, total=False):
    data: Required[list[WhatsAppFlowAsset]]


class GetWhatsAppFlowPreviewQuery(TypedDict, total=False):
    invalidate: bool


class ListWhatsAppFlowVersionsResponse(TypedDict, total=False):
    data: Required[list[WhatsAppFlowVersion]]


class UpdateWhatsAppBusinessProfileBody(TypedDict, total=False):
    about: str
    address: str | None
    description: str | None
    email: str | None
    websites: list[str]
    vertical: str | None
    photoUrl: str
    displayName: str
    username: str | None
    usernameTransfer: bool


class ListWhatsAppFlowResponsesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    flowId: str
    fromDate: str
    sort: Literal["received-desc", "received-asc"]


class ListWhatsAppFlowResponsesResponse(TypedDict, total=False):
    data: Required[list[WhatsAppFlowResponse]]
    pagination: Required[PlatformQueryPagePagination]


class ListWhatsAppBlockedUsersResponseDataItem(TypedDict, total=False):
    waId: Required[str]


class ListWhatsAppBlockedUsersResponse(TypedDict, total=False):
    data: Required[list[ListWhatsAppBlockedUsersResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class BlockWhatsAppUsersBody(TypedDict, total=False):
    users: Required[list[str]]


class BlockWhatsAppUsersResponseBlockedItem(TypedDict, total=False):
    input: Required[str]
    waId: Required[str]


class BlockWhatsAppUsersResponseFailedItem(TypedDict, total=False):
    input: Required[str]
    errors: Required[list[str]]


class BlockWhatsAppUsersResponse(TypedDict, total=False):
    blocked: Required[list[BlockWhatsAppUsersResponseBlockedItem]]
    failed: Required[list[BlockWhatsAppUsersResponseFailedItem]]


class UnblockWhatsAppUsersResponse(TypedDict, total=False):
    unblocked: Required[list[BlockWhatsAppUsersResponseBlockedItem]]
    failed: Required[list[BlockWhatsAppUsersResponseFailedItem]]


class GetWhatsAppBlockedUserResponse(TypedDict, total=False):
    waId: Required[str]
    blocked: Required[bool]
    syncedAt: Required[str | None]


class GetWhatsAppCommerceSettingsQuery(TypedDict, total=False):
    catalogAccountId: str


class GetWhatsAppCommerceSettingsResponse(TypedDict, total=False):
    isCartEnabled: Required[bool]
    isCatalogVisible: Required[bool]


class UpdateWhatsAppCommerceSettingsBody(TypedDict, total=False):
    isCartEnabled: bool
    isCatalogVisible: bool
    catalogAccountId: str


class ListWhatsAppCatalogsResponse(TypedDict, total=False):
    data: Required[list[ErrorErrorDetailsOption11BusinessesItem]]


class LinkWhatsAppCatalogBody(TypedDict, total=False):
    catalogId: Required[str]
    catalogAccountId: str


class ListWhatsAppAccountEventsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    type: Required[str]
    severity: Required[Literal["info", "success", "warning", "critical"]]
    title: Required[str]
    detail: Required[str | None]
    createdAt: Required[str]


class ListWhatsAppAccountEventsResponse(TypedDict, total=False):
    data: Required[list[ListWhatsAppAccountEventsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class GetWhatsAppConversationalAutomationResponseCommandsItem(TypedDict, total=False):
    name: Required[str]
    description: Required[str]


class GetWhatsAppConversationalAutomationResponse(TypedDict, total=False):
    welcomeMessageEnabled: Required[bool]
    prompts: Required[list[str]]
    commands: Required[list[GetWhatsAppConversationalAutomationResponseCommandsItem]]


class UpdateWhatsAppConversationalAutomationBody(TypedDict, total=False):
    welcomeMessageEnabled: bool
    prompts: list[str]
    commands: list[GetWhatsAppConversationalAutomationResponseCommandsItem]


class GetWhatsAppAccountResponsePhoneOption1(TypedDict, total=False):
    displayPhoneNumber: Required[str | None]
    verifiedName: Required[str | None]
    nameStatus: Required[str | None]
    newDisplayName: Required[str | None]
    newNameStatus: Required[str | None]
    nameRejectionReason: Required[str | None]
    qualityRating: Required[str | None]
    messagingLimitTier: Required[str | None]
    messagingLimitTierFromCache: Required[bool]
    throughputLevel: Required[str | None]
    codeVerificationStatus: Required[str | None]
    platformType: Required[str | None]
    status: Required[str | None]
    isOfficialBusinessAccount: Required[bool]
    health: Required[dict[str, JsonValue] | None]


class GetWhatsAppAccountResponseWabaOption1(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    businessVerificationStatus: Required[str | None]
    timezoneId: Required[str | None]
    currency: Required[str | None]
    health: Required[dict[str, JsonValue] | None]


class GetWhatsAppAccountResponse(TypedDict, total=False):
    phone: Required[GetWhatsAppAccountResponsePhoneOption1 | None]
    waba: Required[GetWhatsAppAccountResponseWabaOption1 | None]


class GetWhatsAppCallingResponse(TypedDict, total=False):
    callingEnabled: Required[bool]
    phoneNumber: Required[str | None]
    callDeepLink: Required[str | None]
    forwardTo: Required[str | None]
    recordingEnabled: Required[bool]
    sipAuthUsername: Required[str | None]
    sipAuthPasswordConfigured: Required[bool]
    callIconCountries: Required[list[str] | None]
    outboundDisabled: Required[bool]
    callerIdMode: Required[Literal["business", "platform"]]
    callerIdVerified: Required[bool]
    maxCallDurationSeconds: Required[int | None]
    forwardCallerId: Required[Literal["business", "caller"]]
    billingEligible: Required[bool]
    messagingLimitTier: Required[str | None]


class EnableWhatsAppCallingBody(TypedDict, total=False):
    forwardTo: Required[str]
    sipAuthUsername: str
    sipAuthPassword: str
    recordingEnabled: bool
    transcriptionEnabled: bool
    callIconCountries: list[str]
    maxCallDurationSeconds: int
    forwardCallerId: Literal["business", "caller"]


class UpdateWhatsAppCallingBody(TypedDict, total=False):
    forwardTo: str
    sipAuthUsername: str | None
    sipAuthPassword: str | None
    recordingEnabled: bool
    transcriptionEnabled: bool
    callIconCountries: list[str] | None
    maxCallDurationSeconds: int | None
    forwardCallerId: Literal["business", "caller"]


class StartWhatsAppCallerIdVerificationBody(TypedDict, total=False):
    method: Literal["sms", "call"]


class StartWhatsAppCallerIdVerificationResponse(TypedDict, total=False):
    verified: Required[bool]
    codeSent: bool
    method: Literal["sms", "call"]


class RegisterWhatsAppNumberBody(TypedDict, total=False):
    pin: str


class RegisterWhatsAppNumberResponse(TypedDict, total=False):
    registered: Required[Literal[True]]
    accountId: Required[str]
    phoneNumberId: Required[str]


class RequestWhatsAppVerificationCodeBody(TypedDict, total=False):
    method: Literal["sms", "voice"]
    language: str


class RequestWhatsAppVerificationCodeResponse(TypedDict, total=False):
    accountId: Required[str]
    phoneNumberId: Required[str]
    codeSent: Required[bool]
    method: Required[Literal["sms", "voice"] | None]


class VerifyWhatsAppVerificationCodeResponse(TypedDict, total=False):
    verified: Required[Literal[True]]
    accountId: Required[str]
    phoneNumberId: Required[str]


class ListWhatsAppGroupsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    subject: Required[str | None]
    createdAt: Required[str | None]


class ListWhatsAppGroupsResponse(TypedDict, total=False):
    data: Required[list[ListWhatsAppGroupsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class CreateWhatsAppGroupBody(TypedDict, total=False):
    subject: Required[str]
    description: str
    joinApprovalMode: Literal["approval_required", "auto_approve"]


class CreateWhatsAppGroupResponse(TypedDict, total=False):
    id: Required[str]
    inviteLink: Required[str | None]


class GetWhatsAppGroupResponseParticipantsItem(TypedDict, total=False):
    user: Required[str]
    admin: Required[bool]


class GetWhatsAppGroupResponse(TypedDict, total=False):
    id: Required[str]
    subject: Required[str | None]
    description: Required[str | None]
    joinApprovalMode: Required[str | None]
    participants: Required[list[GetWhatsAppGroupResponseParticipantsItem]]
    participantCount: Required[float | None]
    createdAt: Required[str | None]
    isSuspended: Required[bool]


class UpdateWhatsAppGroupBody(TypedDict, total=False):
    subject: str
    description: str
    joinApprovalMode: Literal["approval_required", "auto_approve"]


class CreateWhatsAppGroupInviteLinkResponse(TypedDict, total=False):
    inviteLink: Required[str]


class ListWhatsAppGroupJoinRequestsResponseDataItem(TypedDict, total=False):
    user: Required[str]
    requestedAt: Required[str | None]


class ListWhatsAppGroupJoinRequestsResponse(TypedDict, total=False):
    data: Required[list[ListWhatsAppGroupJoinRequestsResponseDataItem]]


class ApproveWhatsAppGroupJoinRequestsBody(TypedDict, total=False):
    phoneNumbers: Required[list[str]]


class ListPhoneNumbersQuery(TypedDict, total=False):
    limit: int
    cursor: str
    status: Literal[
        "pending_payment",
        "provisioning",
        "verifying",
        "pending_regulatory",
        "regulatory_declined",
        "active",
        "suspended",
        "releasing",
        "released",
    ]
    profileId: str


class ListPhoneNumbersResponseDataItemSmsOption1(TypedDict, total=False):
    capable: Required[bool]
    mmsCapable: Required[bool]
    domesticOnly: Required[bool]
    checkedAt: Required[str]


class ListPhoneNumbersResponseDataItemSmsInboundWhileOffOption1(TypedDict, total=False):
    lastAt: Required[str]
    count: Required[int]


class ListPhoneNumbersResponseDataItemVoice(TypedDict, total=False):
    pstnEnabled: Required[bool]
    whatsAppCallingEnabled: Required[bool]


class ListPhoneNumbersResponseDataItemPaymentHoldOption1(TypedDict, total=False):
    since: Required[str]
    releaseOn: Required[str]


class ListPhoneNumbersResponseDataItem(TypedDict, total=False):
    id: Required[str]
    phoneNumber: Required[str]
    status: Required[
        Literal[
            "pending_payment",
            "provisioning",
            "verifying",
            "pending_regulatory",
            "regulatory_declined",
            "active",
            "suspended",
            "releasing",
            "released",
        ]
    ]
    country: Required[str | None]
    numberType: Required[str | None]
    profileId: Required[str]
    whatsAppAccountId: Required[str | None]
    sipTrunkId: Required[str | None]
    monthlyCents: Required[int]
    sms: Required[ListPhoneNumbersResponseDataItemSmsOption1 | None]
    smsInboundWhileOff: Required[
        ListPhoneNumbersResponseDataItemSmsInboundWhileOffOption1 | None
    ]
    voice: Required[ListPhoneNumbersResponseDataItemVoice]
    paymentHold: Required[ListPhoneNumbersResponseDataItemPaymentHoldOption1 | None]
    createdAt: Required[str]
    provisionedAt: Required[str | None]
    activatedAt: Required[str | None]


class ListPhoneNumbersResponse(TypedDict, total=False):
    data: Required[list[ListPhoneNumbersResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]
    sandbox: Required[SharedWhatsAppSandbox]


class PurchasePhoneNumberBody(TypedDict, total=False):
    profileId: Required[str]
    country: str
    numberType: Literal["local", "mobile", "national", "toll_free"]
    areaCode: str
    phoneNumber: str
    connectWhatsApp: bool
    whatsAppLater: bool
    sms: bool
    allowMultiple: bool


class PurchasePhoneNumberResponsePhoneNumberOption1(TypedDict, total=False):
    id: Required[str]
    phoneNumber: Required[str]
    status: str
    country: str
    profileId: Required[str]


class PurchasePhoneNumberResponseDocumentsOption1(TypedDict, total=False):
    country: Required[str]
    numberType: Required[str]


class PurchasePhoneNumberResponse(TypedDict, total=False):
    outcome: Required[
        Literal["purchased", "in_progress", "already_purchased", "documents_required"]
    ]
    phoneNumber: Required[PurchasePhoneNumberResponsePhoneNumberOption1 | None]
    documents: Required[PurchasePhoneNumberResponseDocumentsOption1 | None]


class ListPhoneNumberCountriesResponseDataItemTypesItem(TypedDict, total=False):
    numberType: Required[str]
    fulfilment: Required[Literal["instant", "request"]]
    tier: Required[int | None]
    needsKyc: Required[bool]
    monthlyCents: Required[int | None]
    whatsAppAvailable: Required[bool]
    smsAvailable: Required[bool]
    callsAvailable: Required[bool]
    inStock: Required[bool]
    preOrderable: Required[bool]


class ListPhoneNumberCountriesResponseDataItem(TypedDict, total=False):
    code: Required[str]
    name: Required[str]
    inStock: Required[bool]
    preOrderable: Required[bool]
    whatsAppCallingAvailable: Required[bool]
    types: Required[list[ListPhoneNumberCountriesResponseDataItemTypesItem]]


class ListPhoneNumberCountriesResponse(TypedDict, total=False):
    data: Required[list[ListPhoneNumberCountriesResponseDataItem]]


class GetPhoneNumberAvailabilityQuery(TypedDict, total=False):
    country: Required[str]
    numberType: str
    sms: bool


class GetPhoneNumberAvailabilityResponseAreasInStockItem(TypedDict, total=False):
    ndc: Required[str]
    ndcs: Required[list[str]]
    name: Required[str]
    aliases: list[str]
    count: Required[int]


class GetPhoneNumberAvailabilityResponseAreasPreOrderItem(TypedDict, total=False):
    ndc: Required[str]
    ndcs: Required[list[str]]
    name: Required[str]
    aliases: list[str]


class GetPhoneNumberAvailabilityResponseAreasOutOfStockItem(TypedDict, total=False):
    ndc: Required[str]
    ndcs: Required[list[str]]
    name: Required[str]
    aliases: list[str]
    listed: Required[int]


class GetPhoneNumberAvailabilityResponseAreas(TypedDict, total=False):
    inStock: Required[list[GetPhoneNumberAvailabilityResponseAreasInStockItem]]
    preOrder: Required[list[GetPhoneNumberAvailabilityResponseAreasPreOrderItem]]
    outOfStock: Required[list[GetPhoneNumberAvailabilityResponseAreasOutOfStockItem]]
    checkedAt: Required[str | None]


class GetPhoneNumberAvailabilityResponse(TypedDict, total=False):
    country: Required[str]
    numberType: Required[str]
    tier: Required[int]
    needsKyc: Required[bool]
    available: Required[bool | None]
    deliverableCount: Required[int | None]
    checkedAt: Required[str | None]
    preOrderable: Required[bool]
    addressConstraint: Required[Literal["geo", "country", "none"]]
    areas: Required[GetPhoneNumberAvailabilityResponseAreas]


class SearchPhoneNumbersQuery(TypedDict, total=False):
    country: str
    numberType: Literal["local", "mobile", "national", "toll_free"]
    areaCode: str
    locality: str
    contains: str
    sms: bool
    limit: int


class SearchPhoneNumbersResponseDataItem(TypedDict, total=False):
    phoneNumber: Required[str]
    features: Required[list[str]]
    locality: Required[str | None]
    bestEffort: Required[bool]


class SearchPhoneNumbersResponse(TypedDict, total=False):
    data: Required[list[SearchPhoneNumbersResponseDataItem]]
    country: Required[str]
    numberType: Required[str]
    monthlyCents: Required[int | None]


class ListPhoneNumberPortInsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    status: Required[str]
    phoneNumbers: Required[list[str]]
    fastPortEligible: Required[bool | None]
    focDatetimeRequested: Required[str | None]
    focDatetimeActual: Required[str | None]
    declineReason: Required[str | None]
    submittedAt: Required[str | None]
    portedAt: Required[str | None]
    createdAt: Required[str]


class ListPhoneNumberPortInsResponse(TypedDict, total=False):
    data: Required[list[ListPhoneNumberPortInsResponseDataItem]]


class CreatePhoneNumberPortInBodyEndUser(TypedDict, total=False):
    entityName: Required[str]
    authPersonName: Required[str]
    billingPhoneNumber: str
    accountNumber: Required[str]
    pinPasscode: str
    taxIdentifier: str
    businessIdentifier: str
    streetAddress: Required[str]
    extendedAddress: str
    locality: Required[str]
    administrativeArea: str
    postalCode: Required[str]
    countryCode: Required[Literal["US", "CA", "GB", "ES", "DE", "FR", "NL", "AU", "BR"]]


class CreatePhoneNumberPortInBodyRequirementsItem(TypedDict, total=False):
    requirementTypeId: Required[str]
    fieldValue: Required[str]


class CreatePhoneNumberPortInBody(TypedDict, total=False):
    profileId: str
    phoneNumbers: Required[list[str]]
    endUser: Required[CreatePhoneNumberPortInBodyEndUser]
    loaDocumentId: Required[str]
    invoiceDocumentId: Required[str]
    focDatetimeRequested: str
    customerReference: str
    portType: Literal["full", "partial"]
    requirements: list[CreatePhoneNumberPortInBodyRequirementsItem]


class CreatePhoneNumberPortInResponseOrdersItem(TypedDict, total=False):
    id: Required[str]
    status: Required[str]
    phoneNumbers: Required[list[str]]
    error: Required[str | None]


class CreatePhoneNumberPortInResponse(TypedDict, total=False):
    orders: Required[list[CreatePhoneNumberPortInResponseOrdersItem]]


class CancelPhoneNumberPortInResponse(TypedDict, total=False):
    id: Required[str]
    status: Required[str]


class GetPhoneNumberPortInRequirementsResponse(TypedDict, total=False):
    country: Required[str]
    requirements: Required[list[dict[str, JsonValue]]]


class GetPhoneNumberPortInCountryRequirementsQuery(TypedDict, total=False):
    country: Required[str]
    numberType: Literal["local", "mobile", "national", "toll_free"]


class GetPhoneNumberPortInCountryRequirementsResponse(TypedDict, total=False):
    country: Required[str]
    numberType: Required[str]
    supported: Required[bool]
    fields: Required[list[dict[str, JsonValue]]]


class CheckPhoneNumberPortabilityBody(TypedDict, total=False):
    phoneNumbers: Required[list[str]]
    claims: bool


class CheckPhoneNumberPortabilityResponseResultsItem(TypedDict, total=False):
    phoneNumber: Required[str]
    portable: Required[bool]
    fastPortable: Required[bool | None]
    notPortableReason: Required[str | None]
    phoneNumberType: Required[str | None]
    lineType: Required[str | None]
    carrierName: Required[str | None]
    countryCode: Required[str | None]
    claimId: str


class CheckPhoneNumberPortabilityResponse(TypedDict, total=False):
    results: Required[list[CheckPhoneNumberPortabilityResponseResultsItem]]


class UploadPhoneNumberPortInDocumentBody(TypedDict, total=False):
    url: Required[str]
    kind: Literal["loa", "invoice", "document"]


class UploadPhoneNumberPortInDocumentResponse(TypedDict, total=False):
    documentId: Required[str]


class GetPhoneNumberPortInClaimResponse(TypedDict, total=False):
    phoneNumber: Required[str]
    countryCode: Required[str | None]


class ListSipTrunksResponseDataItemTermination(TypedDict, total=False):
    uri: Required[str]
    username: Required[str]


class ListSipTrunksResponseDataItem(TypedDict, total=False):
    id: Required[str]
    label: Required[str]
    sipHost: Required[str]
    sipPort: Required[float | None]
    transport: Required[str | None]
    termination: Required[ListSipTrunksResponseDataItemTermination]
    numbersAttached: Required[float]
    createdAt: Required[str | None]


class ListSipTrunksResponse(TypedDict, total=False):
    data: Required[list[ListSipTrunksResponseDataItem]]
    enabled: Required[bool]


class CreateSipTrunkBody(TypedDict, total=False):
    label: Required[str]
    sipHost: Required[str]
    sipPort: int
    transport: Literal["tls", "tcp", "udp"]


class CreateSipTrunkResponse(TypedDict, total=False):
    id: Required[str]
    label: Required[str]
    sipHost: Required[str]
    sipPort: Required[float | None]
    transport: Required[str | None]
    termination: Required[ListSipTrunksResponseDataItemTermination]
    numbersAttached: Required[float]
    createdAt: Required[str | None]
    digestPassword: Required[str]


class GetSipTrunkResponseNumbersItem(TypedDict, total=False):
    id: Required[str]
    phoneNumber: Required[str]


class GetSipTrunkResponse(TypedDict, total=False):
    id: Required[str]
    label: Required[str]
    sipHost: Required[str]
    sipPort: Required[float | None]
    transport: Required[str | None]
    termination: Required[ListSipTrunksResponseDataItemTermination]
    numbersAttached: Required[float]
    createdAt: Required[str | None]
    numbers: Required[list[GetSipTrunkResponseNumbersItem]]


class DeleteSipTrunkResponse(TypedDict, total=False):
    deleted: Required[Literal[True]]
    detachedNumbers: Required[list[str]]


class RotateSipTrunkCredentialsResponse(TypedDict, total=False):
    termination: Required[ListSipTrunksResponseDataItemTermination]
    digestPassword: Required[str]


class ListStockWatchesResponseDataItem(TypedDict, total=False):
    id: Required[str]
    country: Required[str]
    countryName: Required[str | None]
    numberType: Required[str | None]
    areaCode: Required[str | None]
    createdAt: Required[str]


class ListStockWatchesResponse(TypedDict, total=False):
    data: Required[list[ListStockWatchesResponseDataItem]]


class CreateStockWatchBody(TypedDict, total=False):
    country: Required[str]
    numberType: Literal["local", "mobile", "national", "toll_free", "commercial"]
    areaCode: str


class CreateStockWatchResponse(TypedDict, total=False):
    id: Required[str]
    country: Required[str]
    countryName: Required[str | None]
    numberType: Required[str | None]
    areaCode: Required[str | None]
    createdAt: Required[str]
    created: Required[bool]
    preOrderable: Required[bool]


class GetPhoneNumberRemediationResponseFieldsItem(TypedDict, total=False):
    requirementId: Required[str]
    label: Required[str]
    kind: Required[Literal["text", "date", "address", "file", "action"]]
    audience: Literal["business", "individual"]
    classes: list[Literal["natural_person", "legal_entity", "sole_proprietorship"]]
    description: str
    example: str
    hint: str
    localTo: str
    addressMatch: Literal["geographic", "country", "worldwide", "none"]
    acceptableValues: list[str]
    regex: str
    minLength: float
    maxLength: float
    recencyMonths: float
    flagged: bool


class GetPhoneNumberRemediationResponseExistingAddressOption1(TypedDict, total=False):
    requirementId: Required[str]
    summary: Required[str]


class GetPhoneNumberRemediationResponseExisting(TypedDict, total=False):
    values: Required[dict[str, str]]
    documents: Required[dict[str, str]]
    address: Required[GetPhoneNumberRemediationResponseExistingAddressOption1 | None]


class GetPhoneNumberRemediationResponse(TypedDict, total=False):
    country: Required[str | None]
    numberType: Required[str]
    fields: Required[list[GetPhoneNumberRemediationResponseFieldsItem]]
    existing: Required[GetPhoneNumberRemediationResponseExisting]
    siblingCount: Required[float]
    actionRequired: Required[bool]
    declineReason: Required[str | None]
    entityType: Required[str | None]
    suggestedFieldIds: Required[list[str]]


class RespondToPhoneNumberRemediationBodyDocumentsItem(TypedDict, total=False):
    requirementId: Required[str]
    documentId: Required[str]
    issuedAt: str


class RespondToPhoneNumberRemediationBodyAddress(TypedDict, total=False):
    requirementId: Required[str]
    country_code: Required[str]
    business_name: str
    first_name: str
    last_name: str
    street_address: Required[str]
    extended_address: str
    locality: Required[str]
    administrative_area: str
    postal_code: Required[str]


class RespondToPhoneNumberRemediationBody(TypedDict, total=False):
    values: dict[str, str]
    documents: list[RespondToPhoneNumberRemediationBodyDocumentsItem]
    address: RespondToPhoneNumberRemediationBodyAddress
    addresses: list[RespondToPhoneNumberRemediationBodyAddress]
    entityType: Literal["individual", "business"]
    endUserFirstName: str
    endUserLastName: str
    message: str
    attachments: list[
        TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
    ]
    bypassDocReview: bool


class RespondToPhoneNumberRemediationResponseAdvisoriesItem(TypedDict, total=False):
    requirementId: str
    concern: Required[str]
    severity: Literal["block", "warn"]
    code: Literal["area_match", "kyc_fix", "kyc_held"]


class RespondToPhoneNumberRemediationResponse(TypedDict, total=False):
    status: Required[Literal["resubmitted", "replied"]]
    posted: Required[bool]
    phoneNumber: Required[CancelPhoneNumberPortInResponse]
    siblingsResubmitted: Required[float]
    advisories: Required[list[RespondToPhoneNumberRemediationResponseAdvisoriesItem]]


class ReusePhoneNumberSmsRegistrationBody(TypedDict, total=False):
    registrationId: str


class ReusePhoneNumberSmsRegistrationResponse(TypedDict, total=False):
    registrationId: Required[str]
    status: Required[str]


class ListBrandedCallingBusinessesResponseDataItemOrganizationContactOption1(
    TypedDict, total=False
):
    firstName: str
    lastName: str
    email: str
    jobTitle: str
    phoneNumber: str


class ListBrandedCallingBusinessesResponseDataItem(TypedDict, total=False):
    id: Required[str]
    legalName: Required[str]
    doingBusinessAs: Required[str | None]
    organizationType: Required[str]
    organizationLegalType: Required[str]
    countryCode: Required[str]
    jurisdictionOfIncorporation: Required[str | None]
    website: Required[str | None]
    feinLast4: Required[str | None]
    industry: Required[str]
    numberOfEmployees: Required[str | None]
    organizationContact: Required[
        ListBrandedCallingBusinessesResponseDataItemOrganizationContactOption1 | None
    ]
    billingContact: Required[
        ListBrandedCallingBusinessesResponseDataItemOrganizationContactOption1 | None
    ]
    physicalAddress: Required[dict[str, JsonValue] | None]
    billingAddress: Required[dict[str, JsonValue] | None]
    registered: Required[bool]
    createdAt: Required[str | None]


class ListBrandedCallingBusinessesResponse(TypedDict, total=False):
    data: Required[list[ListBrandedCallingBusinessesResponseDataItem]]


class CreateBrandedCallingBusinessBodyOrganizationContact(TypedDict, total=False):
    firstName: Required[str]
    lastName: Required[str]
    email: Required[str]
    jobTitle: Required[str]
    phoneNumber: Required[str]


class CreateBrandedCallingBusinessBodyBillingContact(TypedDict, total=False):
    firstName: Required[str]
    lastName: Required[str]
    email: Required[str]
    jobTitle: str
    phoneNumber: Required[str]


class CreateBrandedCallingBusinessBodyPhysicalAddress(TypedDict, total=False):
    streetAddress: Required[str]
    extendedAddress: str
    city: Required[str]
    administrativeArea: Required[str]
    postalCode: Required[str]
    country: Required[str]


class CreateBrandedCallingBusinessBody(TypedDict, total=False):
    legalName: Required[str]
    doingBusinessAs: Required[str]
    organizationType: Required[Literal["commercial", "government", "non_profit"]]
    organizationLegalType: Required[
        Literal["corporation", "llc", "partnership", "nonprofit", "other"]
    ]
    countryCode: Required[str]
    jurisdictionOfIncorporation: Required[str]
    website: Required[str]
    fein: Required[str]
    industry: Required[
        Literal[
            "accounting",
            "finance",
            "billing",
            "collections",
            "business",
            "charity",
            "nonprofit",
            "communications",
            "telecom",
            "customer service",
            "support",
            "delivery",
            "shipping",
            "logistics",
            "education",
            "financial",
            "banking",
            "government",
            "public",
            "healthcare",
            "health",
            "pharmacy",
            "medical",
            "insurance",
            "legal",
            "law",
            "notifications",
            "scheduling",
            "real estate",
            "property",
            "retail",
            "ecommerce",
            "sales",
            "marketing",
            "software",
            "technology",
            "tech",
            "media",
            "surveys",
            "market research",
            "travel",
            "hospitality",
            "hotel",
        ]
    ]
    numberOfEmployees: Required[
        Literal[
            "1-10", "11-50", "51-200", "201-500", "501-2000", "2001-10000", "10001+"
        ]
    ]
    organizationContact: Required[CreateBrandedCallingBusinessBodyOrganizationContact]
    billingContact: Required[CreateBrandedCallingBusinessBodyBillingContact]
    physicalAddress: Required[CreateBrandedCallingBusinessBodyPhysicalAddress]
    billingAddress: Required[CreateBrandedCallingBusinessBodyPhysicalAddress]


class CheckBrandedCallingIdentityBodyAuthorizer(TypedDict, total=False):
    name: Required[str]
    email: Required[str]


class CheckBrandedCallingIdentityBodyReferencesBusinessItem(TypedDict, total=False):
    fullName: Required[str]
    jobTitle: str
    organization: str
    relationshipToRegistrant: str
    phoneNumber: Required[str]
    email: Required[str]
    timezone: Required[str]


class CheckBrandedCallingIdentityBodyReferences(TypedDict, total=False):
    business: Required[list[CheckBrandedCallingIdentityBodyReferencesBusinessItem]]
    financial: Required[CheckBrandedCallingIdentityBodyReferencesBusinessItem]


class CheckBrandedCallingIdentityBody(TypedDict, total=False):
    businessId: Required[str]
    displayName: Required[str]
    callReasons: Required[list[str]]
    logoUrl: str
    authorizer: Required[CheckBrandedCallingIdentityBodyAuthorizer]
    references: Required[CheckBrandedCallingIdentityBodyReferences]


class CheckBrandedCallingIdentityResponseFindingsItem(TypedDict, total=False):
    code: Required[str]
    severity: Required[Literal["block", "warn"]]
    field: Required[str]
    message: Required[str]


class CheckBrandedCallingIdentityResponse(TypedDict, total=False):
    ok: Required[bool]
    findings: Required[list[CheckBrandedCallingIdentityResponseFindingsItem]]


class ListBrandedCallingIdentitiesResponseDataItemAuthorizer(TypedDict, total=False):
    name: Required[str | None]
    email: Required[str | None]


class ListBrandedCallingIdentitiesResponseDataItemRejectionReasonsItem(
    TypedDict, total=False
):
    code: Required[str]
    title: Required[str]
    detail: Required[str]
    message: str | None


class ListBrandedCallingIdentitiesResponseDataItemNumbersItem(TypedDict, total=False):
    phoneNumberId: Required[str]
    phoneNumber: Required[str]
    status: Required[str]
    rejectionReason: Required[
        ListBrandedCallingIdentitiesResponseDataItemRejectionReasonsItem | None
    ]
    verifiedAt: Required[str | None]
    addedAt: Required[str | None]


class ListBrandedCallingIdentitiesResponseDataItem(TypedDict, total=False):
    id: Required[str]
    businessId: Required[str]
    displayName: Required[str]
    callReasons: Required[list[str]]
    callReasonsPreApproved: Required[bool | None]
    logoUrl: Required[str | None]
    authorizer: Required[ListBrandedCallingIdentitiesResponseDataItemAuthorizer]
    references: Required[JsonValue]
    status: Required[str]
    rejectionReasons: Required[
        list[ListBrandedCallingIdentitiesResponseDataItemRejectionReasonsItem]
    ]
    reviewNote: Required[str | None]
    reviewRequest: Required[JsonValue]
    emailVerifiedAt: Required[str | None]
    submittedAt: Required[str | None]
    verifiedAt: Required[str | None]
    expiringAt: Required[str | None]
    numbers: Required[list[ListBrandedCallingIdentitiesResponseDataItemNumbersItem]]
    createdAt: Required[str | None]
    updatedAt: Required[str | None]


class ListBrandedCallingIdentitiesResponse(TypedDict, total=False):
    data: Required[list[ListBrandedCallingIdentitiesResponseDataItem]]


class UpdateBrandedCallingIdentityBodyReviewAnswersValue(TypedDict, total=False):
    text: str
    url: str


class UpdateBrandedCallingIdentityBody(TypedDict, total=False):
    displayName: str
    callReasons: list[str]
    logoUrl: str
    authorizer: CheckBrandedCallingIdentityBodyAuthorizer
    references: CheckBrandedCallingIdentityBodyReferences
    reviewAnswers: dict[str, UpdateBrandedCallingIdentityBodyReviewAnswersValue]
    reviewNote: str


class SendBrandedCallingEmailVerificationResponse(TypedDict, total=False):
    sent: Required[Literal[True]]


class ListBrandedCallingIdentityNumbersResponse(TypedDict, total=False):
    data: Required[list[ListBrandedCallingIdentitiesResponseDataItemNumbersItem]]


class AddBrandedCallingIdentityNumbersBodySignature(TypedDict, total=False):
    imageBase64: Required[str]
    signerName: str


class AddBrandedCallingIdentityNumbersBody(TypedDict, total=False):
    phoneNumberIds: Required[list[str]]
    signature: Required[AddBrandedCallingIdentityNumbersBodySignature]


class RemoveBrandedCallingIdentityNumbersQuery(TypedDict, total=False):
    phoneNumbers: Required[str]


class RemoveBrandedCallingIdentityNumbersResponse(TypedDict, total=False):
    removed: Required[list[str]]


class CreateBrandedCallingLinkBody(TypedDict, total=False):
    businessId: str
    identityId: str


class GetPhoneNumberKycFormQuery(TypedDict, total=False):
    country: Required[str]
    numberType: Literal["local", "mobile", "national", "toll_free"]
    profileId: str


class GetPhoneNumberKycFormResponseFieldsItem(TypedDict, total=False):
    requirementId: Required[str]
    label: Required[str]
    kind: Required[Literal["text", "date", "address", "file", "action"]]
    audience: Literal["business", "individual"]
    classes: list[Literal["natural_person", "legal_entity", "sole_proprietorship"]]
    description: str
    example: str
    hint: str
    localTo: str
    addressMatch: Literal["geographic", "country", "worldwide", "none"]
    acceptableValues: list[str]
    regex: str
    minLength: float
    maxLength: float
    recencyMonths: float


class GetPhoneNumberKycFormResponseReusableOption1DetailsItem(TypedDict, total=False):
    label: Required[str]
    value: Required[str]
    documentId: str


class GetPhoneNumberKycFormResponseReusableOption1OptionsItem(TypedDict, total=False):
    id: Required[str]
    fromPhoneNumber: Required[str]
    instant: Required[bool]
    details: Required[list[GetPhoneNumberKycFormResponseReusableOption1DetailsItem]]


class GetPhoneNumberKycFormResponseReusableOption1(TypedDict, total=False):
    available: Required[Literal[True]]
    fromPhoneNumber: Required[str]
    details: Required[list[GetPhoneNumberKycFormResponseReusableOption1DetailsItem]]
    options: Required[list[GetPhoneNumberKycFormResponseReusableOption1OptionsItem]]


class GetPhoneNumberKycFormResponse(TypedDict, total=False):
    country: Required[str]
    numberType: Required[str]
    fields: Required[list[GetPhoneNumberKycFormResponseFieldsItem]]
    fieldsCheckedAt: Required[str | None]
    reusable: Required[GetPhoneNumberKycFormResponseReusableOption1 | None]
    pendingReview: Required[bool]


class CheckPhoneNumberKycAddressBody(TypedDict, total=False):
    country: Required[str]
    street_address: Required[str]
    extended_address: str
    locality: Required[str]
    administrative_area: str
    postal_code: Required[str]


class CheckPhoneNumberKycAddressResponse(TypedDict, total=False):
    valid: Required[bool]
    checked: Required[bool]
    message: Required[str | None]
    suggestions: Required[list[dict[str, JsonValue]]]


class UploadPhoneNumberKycDocumentBodyOption2(TypedDict, total=False):
    frontUrl: Required[str]
    backUrl: Required[str]


class ReviewPhoneNumberKycBody(TypedDict, total=False):
    country: Required[str]
    numberType: Required[str]
    values: dict[str, str]
    address: dict[str, str]
    docs: Required[list[RespondToPhoneNumberRemediationBodyDocumentsItem]]
    areaCode: str
    sms: bool


class ReviewPhoneNumberKycResponse(TypedDict, total=False):
    ran: Required[bool]
    advisories: Required[list[RespondToPhoneNumberRemediationResponseAdvisoriesItem]]


class SubmitPhoneNumberKycBodyReviewAdvisoriesItem(TypedDict, total=False):
    requirementId: str
    concern: Required[str]


class SubmitPhoneNumberKycBody(TypedDict, total=False):
    profileId: Required[str]
    country: Required[str]
    numberType: Literal["local", "mobile", "national", "toll_free"]
    values: dict[str, str]
    documents: list[RespondToPhoneNumberRemediationBodyDocumentsItem]
    address: RespondToPhoneNumberRemediationBodyAddress
    addresses: list[RespondToPhoneNumberRemediationBodyAddress]
    entityType: Literal["individual", "business"]
    endUserFirstName: str
    endUserLastName: str
    reuse: bool
    reuseOptionId: str
    areaCode: str
    phoneNumber: str
    preOrder: bool
    quantity: int
    connectWhatsApp: bool
    whatsAppLater: bool
    sms: bool
    purchaseIntentId: str
    reviewAdvisories: list[SubmitPhoneNumberKycBodyReviewAdvisoriesItem]


class SubmitPhoneNumberKycResponseNumbersItem(TypedDict, total=False):
    id: Required[str]
    status: Required[str]
    phoneNumber: Required[str | None]
    country: Required[str]


class SubmitPhoneNumberKycResponseAdvisoriesItem(TypedDict, total=False):
    requirementId: str
    concern: Required[str]
    severity: Literal["block", "warn"]


class SubmitPhoneNumberKycResponse(TypedDict, total=False):
    status: Required[Literal["submitted", "reused", "already_submitted"]]
    preOrder: Required[bool]
    numbers: Required[list[SubmitPhoneNumberKycResponseNumbersItem]]
    verifyUrl: Required[str | None]
    advisories: Required[list[SubmitPhoneNumberKycResponseAdvisoriesItem]]


class CreatePhoneNumberKycLinkBodyBranding(TypedDict, total=False):
    companyName: str
    logoUrl: str
    brandColor: str


class CreatePhoneNumberKycLinkBody(TypedDict, total=False):
    profileId: Required[str]
    country: Required[str]
    numberType: Literal["local", "mobile", "national", "toll_free"]
    branding: CreatePhoneNumberKycLinkBodyBranding
    redirectUrl: str
    areaCode: str
    language: Literal["en", "es", "pt-BR"]
    purchaseIntentId: str


class CreatePhoneNumberKycLinkResponse(TypedDict, total=False):
    url: Required[str]
    token: Required[str]
    expiresAt: Required[str]


class UpdatePhoneNumberBody(TypedDict, total=False):
    profileId: str
    sipTrunkId: str | None


class ReleasePhoneNumberResponse(TypedDict, total=False):
    id: Required[str]
    outcome: Required[Literal["released", "request_cancelled"]]
    releasedAt: Required[str | None]


class RequestPhoneNumberWhatsAppCodeBody(TypedDict, total=False):
    method: Literal["sms", "voice"]


class RequestPhoneNumberWhatsAppCodeResponse(TypedDict, total=False):
    status: Required[Literal["code_sent", "already_verified", "replaced"]]
    method: Required[Literal["sms", "voice"] | None]
    newPhoneNumber: Required[str | None]


class EnablePhoneNumberSmsResponse(TypedDict, total=False):
    state: Required[Literal["enabled", "pending", "not_ready", "not_capable"]]
    smsCapable: Required[bool | None]
    mmsCapable: Required[bool | None]
    domesticOnly: Required[bool | None]
    registrationRequired: Required[bool]
    registrationStatus: Required[str | None]


class GetPhoneNumberVoiceResponseBusinessHoursItem(TypedDict, total=False):
    day: Required[int]
    open: Required[str]
    close: Required[str]


class GetPhoneNumberVoiceResponseIvrOptionsItem(TypedDict, total=False):
    digit: Required[str]
    forwardTo: Required[str]
    label: str


class GetPhoneNumberVoiceResponse(TypedDict, total=False):
    enabled: Required[bool]
    forwardTo: Required[str | None]
    ringInBrowser: Required[bool]
    recordingEnabled: Required[bool]
    transcriptionEnabled: Required[bool]
    transcriptionLanguage: Required[str]
    voicemailEnabled: Required[bool]
    voicemailGreeting: Required[str | None]
    businessHoursEnabled: Required[bool]
    businessHoursTimezone: Required[str | None]
    businessHours: Required[list[GetPhoneNumberVoiceResponseBusinessHoursItem]]
    blockedCallers: Required[list[str]]
    forwardCallerId: Required[Literal["business", "caller"]]
    ivrEnabled: Required[bool]
    ivrPrompt: Required[str | None]
    ivrOptions: Required[list[GetPhoneNumberVoiceResponseIvrOptionsItem]]


class EnablePhoneNumberVoiceBody(TypedDict, total=False):
    forwardTo: str
    ringInBrowser: bool
    recordingEnabled: bool
    transcriptionEnabled: bool
    transcriptionLanguage: str
    voicemailEnabled: bool
    voicemailGreeting: str
    businessHoursEnabled: bool
    businessHoursTimezone: str
    businessHours: list[GetPhoneNumberVoiceResponseBusinessHoursItem]
    blockedCallers: list[str]
    forwardCallerId: Literal["business", "caller"]
    ivrEnabled: bool
    ivrPrompt: str
    ivrOptions: list[GetPhoneNumberVoiceResponseIvrOptionsItem]


class ListRcsBrandsResponse(TypedDict, total=False):
    data: Required[list[RcsBrand]]


class ListRcsAgentsQuery(TypedDict, total=False):
    includeClosed: bool


class ListRcsAgentsResponse(TypedDict, total=False):
    data: Required[list[RcsAgent]]


class CreateRcsAgentBodyProfilePhone(TypedDict, total=False):
    number: Required[str]
    label: Required[str]


class CreateRcsAgentBodyProfileWebsite(TypedDict, total=False):
    url: Required[str]
    label: Required[str]


class CreateRcsAgentBodyProfileEmail(TypedDict, total=False):
    address: Required[str]
    label: Required[str]


class CreateRcsAgentBodyProfile(TypedDict, total=False):
    description: Required[str]
    logoUrl: Required[str]
    heroUrl: Required[str]
    brandColor: Required[str]
    privacyPolicyUrl: Required[str]
    termsUrl: Required[str]
    phone: CreateRcsAgentBodyProfilePhone
    website: CreateRcsAgentBodyProfileWebsite
    email: CreateRcsAgentBodyProfileEmail


class CreateRcsAgentBodyBrandAddress(TypedDict, total=False):
    line1: Required[str]
    line2: str
    city: Required[str]
    state: str
    postalCode: Required[str]
    country: Required[str]


class CreateRcsAgentBodyBrandContact(TypedDict, total=False):
    firstName: Required[str]
    lastName: Required[str]
    title: str
    email: Required[str]
    phone: Required[str]


class CreateRcsAgentBodyBrand(TypedDict, total=False):
    displayName: Required[str]
    legalName: Required[str]
    legalEntityType: Required[
        Literal[
            "LIMITED_LIABILITY_COMPANY",
            "SOLE_PROPRIETORSHIP",
            "PARTNERSHIP",
            "CORPORATION",
            "S_CORPORATION",
        ]
    ]
    organizationType: Required[
        Literal["PRIVATE_PROFIT", "PUBLIC_PROFIT", "NON_PROFIT", "GOVERNMENT"]
    ]
    websiteUrl: Required[str]
    taxId: Required[str]
    stockSymbol: str
    address: Required[CreateRcsAgentBodyBrandAddress]
    contact: Required[CreateRcsAgentBodyBrandContact]


class CreateRcsAgentBody(TypedDict, total=False):
    displayName: Required[str]
    useCase: Required[Literal["MULTI_USE", "PROMOTIONAL", "TRANSACTIONAL", "OTP"]]
    profile: Required[CreateRcsAgentBodyProfile]
    profileId: Required[str]
    brandId: str
    brand: CreateRcsAgentBodyBrand
    smsFallbackFrom: str


class UpdateRcsAgentBody(TypedDict, total=False):
    displayName: str
    useCase: Literal["MULTI_USE", "PROMOTIONAL", "TRANSACTIONAL", "OTP"]
    profile: CreateRcsAgentBodyProfile
    brand: CreateRcsAgentBodyBrand
    smsFallbackFrom: str | None


class RequestRcsAgentLaunchBodyInteractionsItem(TypedDict, total=False):
    type: Required[
        Literal[
            "TRANSACTIONAL_UPDATES",
            "CUSTOMER_SUPPORT",
            "LOYALTY_OR_REWARD",
            "MARKETING_OR_PROMOTIONAL",
            "ACCOUNT_ALERTS",
            "TWO_WAY_CONVERSATION",
            "OTHER",
        ]
    ]
    description: str


class RequestRcsAgentLaunchBodyConsentOptInMethodsItem(TypedDict, total=False):
    type: Required[
        Literal["SMS", "WEBSITE", "MOBILE_APP", "QR_CODE", "SALE_POINT", "OTHER"]
    ]
    description: str


class RequestRcsAgentLaunchBodyConsent(TypedDict, total=False):
    optInMethods: Required[list[RequestRcsAgentLaunchBodyConsentOptInMethodsItem]]
    callToAction: Required[str]
    callToActionUrl: str
    callToActionMediaUrl: str
    doubleOptIn: Required[bool]
    doubleOptInMessage: str
    optInMessage: Required[str]
    helpResponse: Required[str]
    optOutResponse: Required[str]


class RequestRcsAgentLaunchBody(TypedDict, total=False):
    companyOverview: Required[str]
    agentOverview: Required[str]
    interactions: Required[list[RequestRcsAgentLaunchBodyInteractionsItem]]
    messageExamples: Required[list[str]]
    consent: Required[RequestRcsAgentLaunchBodyConsent]
    testVideoUrl: Required[str]
    additionalInformation: str


class ListRcsTestDevicesResponse(TypedDict, total=False):
    data: Required[list[RcsTestDevice]]


class AddRcsTestDeviceBody(TypedDict, total=False):
    phoneNumber: Required[str]


class CheckRcsCapabilitiesBody(TypedDict, total=False):
    numbers: Required[list[str]]


class CheckRcsCapabilitiesResponse(TypedDict, total=False):
    data: Required[list[RcsCapability]]


class UploadRcsAssetBody(TypedDict, total=False):
    kind: Required[Literal["logo", "banner"]]
    imageUrl: Required[str]


class ListSmsCarrierOptOutsResponse(TypedDict, total=False):
    data: Required[list[SmsCarrierOptOut]]
    pagination: Required[PlatformQueryPagePagination]


class ListSmsSenderIdsResponse(TypedDict, total=False):
    data: Required[list[SmsSenderId]]
    budget: Required[SmsSenderIdBudget]


class CreateSmsSenderIdBody(TypedDict, total=False):
    senderId: Required[str]


class RequestSmsSenderIdLimitBody(TypedDict, total=False):
    requestedCap: Required[int]
    reason: Required[str]


class RequestSmsSenderIdLimitResponse(TypedDict, total=False):
    requested: Required[Literal[True]]
    requestedCap: Required[float]
    levels: Required[list[float]]


class LookupSmsNumberQuery(TypedDict, total=False):
    number: Required[str]


class ListSmsRegistrationsQuery(TypedDict, total=False):
    includeDeactivated: bool


class ListSmsRegistrationsResponse(TypedDict, total=False):
    data: Required[list[SmsRegistration]]


class CreateSmsRegistrationBodyBrand(TypedDict, total=False):
    entityType: Required[
        Literal[
            "PRIVATE_PROFIT",
            "PUBLIC_PROFIT",
            "NON_PROFIT",
            "GOVERNMENT",
            "SOLE_PROPRIETOR",
        ]
    ]
    displayName: Required[str]
    companyName: str
    ein: str
    phone: str
    mobilePhone: str
    street: Required[str]
    city: Required[str]
    state: Required[str]
    postalCode: Required[str]
    country: Required[str]
    email: str
    website: Required[str]
    vertical: Required[
        Literal[
            "AGRICULTURE",
            "COMMUNICATION",
            "CONSTRUCTION",
            "EDUCATION",
            "ENERGY",
            "ENTERTAINMENT",
            "FINANCIAL",
            "GAMBLING",
            "GOVERNMENT",
            "HEALTHCARE",
            "HOSPITALITY",
            "HUMAN_RESOURCES",
            "INSURANCE",
            "LEGAL",
            "MANUFACTURING",
            "NGO",
            "POLITICAL",
            "POSTAL",
            "PROFESSIONAL",
            "REAL_ESTATE",
            "RETAIL",
            "TECHNOLOGY",
            "TRANSPORTATION",
        ]
    ]
    stockSymbol: str


class CreateSmsRegistrationBodyCampaign(TypedDict, total=False):
    usecase: Required[str]
    subUsecases: list[
        Literal[
            "2FA",
            "ACCOUNT_NOTIFICATION",
            "CUSTOMER_CARE",
            "DELIVERY_NOTIFICATION",
            "FRAUD_ALERT",
            "HIGHER_EDUCATION",
            "MARKETING",
            "POLLING_VOTING",
            "PUBLIC_SERVICE_ANNOUNCEMENT",
            "SECURITY_ALERT",
        ]
    ]
    description: Required[str]
    messageFlow: Required[str]
    sample1: Required[str]
    sample2: Required[str]
    helpMessage: str
    optinKeywords: Required[str]
    optinMessage: str
    optoutKeywords: Required[str]
    optoutMessage: str
    helpKeywords: Required[str]
    embeddedLink: bool
    embeddedPhone: bool
    numberPool: bool
    ageGated: bool
    directLending: bool
    privacyPolicyLink: str
    termsAndConditionsLink: str


class CreateSmsRegistrationBodyTollFree(TypedDict, total=False):
    businessName: Required[str]
    corporateWebsite: Required[str]
    phoneNumbers: Required[list[str]]
    useCase: Required[str]
    useCaseSummary: Required[str]
    productionMessageContent: Required[str]
    optInWorkflow: Required[str]
    optInWorkflowImageUrls: Required[list[str]]
    messageVolume: Required[
        Literal[
            "10",
            "100",
            "1,000",
            "10,000",
            "100,000",
            "250,000",
            "500,000",
            "750,000",
            "1,000,000",
            "5,000,000",
            "10,000,000+",
        ]
    ]
    additionalInformation: Required[str]
    businessAddr1: Required[str]
    businessAddr2: str
    businessCity: Required[str]
    businessState: Required[str]
    businessZip: Required[str]
    businessContactFirstName: Required[str]
    businessContactLastName: Required[str]
    businessContactEmail: Required[str]
    businessContactPhone: Required[str]
    businessRegistrationNumber: Required[str]
    businessRegistrationType: Required[str]
    businessRegistrationCountry: Required[str]
    entityType: Literal[
        "PRIVATE_PROFIT", "PUBLIC_PROFIT", "NON_PROFIT", "GOVERNMENT", "SOLE_PROPRIETOR"
    ]
    privacyPolicyLink: str
    termsAndConditionsLink: str
    optInKeyword: str


class CreateSmsRegistrationBody(TypedDict, total=False):
    registrationType: Required[
        Literal["standard_10dlc", "sole_prop_10dlc", "toll_free"]
    ]
    phoneNumbers: list[str]
    brand: CreateSmsRegistrationBodyBrand
    campaign: CreateSmsRegistrationBodyCampaign
    tollFree: CreateSmsRegistrationBodyTollFree
    wizardValues: dict[str, str]
    resubmitRequestId: str
    messagingBrandName: str
    submitTimezone: str


class CheckSmsRegistrationBody(TypedDict, total=False):
    registrationType: Required[Literal["standard_10dlc", "sole_prop_10dlc"]]
    phoneNumbers: list[str]
    brand: Required[CreateSmsRegistrationBodyBrand]
    campaign: Required[CreateSmsRegistrationBodyCampaign]
    messagingBrandName: str


class CreateSmsRegistrationLinkBody(TypedDict, total=False):
    numberId: Required[str]


class HostSmsOptInProofBody(TypedDict, total=False):
    imageUrl: Required[str]


class DeactivateSmsRegistrationResponse(TypedDict, total=False):
    status: Required[Literal["deactivated"]]


class AppealSmsRegistrationBody(TypedDict, total=False):
    appealReason: Required[str]
    messageFlow: str
    sample1: str
    sample2: str


class AppealSmsRegistrationResponse(TypedDict, total=False):
    status: Required[Literal["pending"]]


class RespondToSmsRegistrationReviewBodyAnswersItem(TypedDict, total=False):
    pointId: Required[str]
    text: str
    url: str
    files: list[str]


class RespondToSmsRegistrationReviewBody(TypedDict, total=False):
    note: str
    files: list[str]
    answers: list[RespondToSmsRegistrationReviewBodyAnswersItem]
    requestId: str


class RespondToSmsRegistrationReviewResponse(TypedDict, total=False):
    status: Required[Literal["requested", "rejected"]]


class VerifySmsRegistrationCodeBody(TypedDict, total=False):
    otpPin: Required[str]


class VerifySmsRegistrationCodeResponse(TypedDict, total=False):
    verified: Required[bool]


class ListImessageSendersQuery(TypedDict, total=False):
    includeCanceled: bool


class ListImessageSendersResponse(TypedDict, total=False):
    data: Required[list[ImessageSender]]


class OrderImessageSenderBodyContact(TypedDict, total=False):
    firstName: Required[str]
    lastName: str
    photoUrl: str


class OrderImessageSenderBody(TypedDict, total=False):
    profileId: Required[str]
    kind: Required[Literal["phone", "email"]]
    region: Literal["US", "GB"]
    availableNumberId: str
    zipCode: str
    emailName: str
    emailDomain: str
    displayName: str
    contact: OrderImessageSenderBodyContact


class RegisterImessageSenderBody(TypedDict, total=False):
    profileId: Required[str]
    sender: Required[str]
    displayName: str
    provider: Literal["loopmessage"]


class UpdateImessageSenderBody(TypedDict, total=False):
    displayName: str
    contact: OrderImessageSenderBodyContact
    callForwardingNumber: str | None


class CreateImessageOptInLinkBody(TypedDict, total=False):
    body: Required[str]
    parameters: dict[str, str]
    optInCode: str


class ListImessageAvailableNumbersQuery(TypedDict, total=False):
    region: Literal["US", "GB"]


class ListImessageAvailableNumbersResponse(TypedDict, total=False):
    data: Required[list[ImessageAvailableNumber]]


class CreateImessageGroupBody(TypedDict, total=False):
    accountId: Required[str]
    contacts: Required[list[str]]
    text: Required[str]
    name: str
    channel: Literal["imessage", "sms", "rcs", "whatsapp"]


class CreateImessageGroupResponse(TypedDict, total=False):
    requestId: Required[str | None]


class GetImessageGroupResponse(TypedDict, total=False):
    conversationId: Required[str]
    group: Required[ImessageGroup]


class UpdateImessageGroupBody(TypedDict, total=False):
    accountId: Required[str]
    name: str
    photoUrl: Literal[""] | str


class UpdateImessageGroupResponse(TypedDict, total=False):
    conversationId: Required[str]


class AddImessageGroupParticipantBody(TypedDict, total=False):
    accountId: Required[str]
    contact: Required[str]


class AddImessageGroupParticipantResponse(TypedDict, total=False):
    conversationId: Required[str]
    contact: Required[str]


class ListImessageSandboxContactsResponse(TypedDict, total=False):
    sandbox: Required[ImessageSandbox]
    data: Required[list[ImessageSandboxContact]]


class AddImessageSandboxContactBody(TypedDict, total=False):
    handle: Required[str]


class ListImessageAudienceQuery(TypedDict, total=False):
    limit: int
    cursor: str
    accountId: str
    status: Literal["subscribed", "unsubscribed"]
    search: str


class ListImessageAudienceResponse(TypedDict, total=False):
    data: Required[list[ImessageAudienceContact]]
    pagination: Required[PlatformQueryPagePagination]


class ListCommentedPostsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: str
    accountId: str
    platform: Literal[
        "facebook",
        "instagram",
        "twitter",
        "bluesky",
        "threads",
        "youtube",
        "linkedin",
        "reddit",
        "tiktok",
        "metaads",
    ]
    minComments: int
    since: str
    sort: Literal["created-desc", "created-asc", "comments-desc", "comments-asc"]


class ListCommentedPostsResponseMeta(TypedDict, total=False):
    accountsQueried: Required[float]
    accountsFailed: Required[float]
    failedAccounts: Required[list[JsonValue]]
    accountsSkipped: JsonValue


class ListCommentedPostsResponse(TypedDict, total=False):
    data: Required[list[CommentedPost]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[ListCommentedPostsResponseMeta]


class ListPostCommentsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    accountId: str
    postId: str
    adId: str
    placement: Literal["facebook", "instagram"]
    since: str
    until: str
    parentCommentId: str


class ListPostCommentsResponseMeta(TypedDict, total=False):
    platform: Required[str]
    postId: str
    adId: str


class ListPostCommentsResponse(TypedDict, total=False):
    data: Required[list[Comment]]
    pagination: Required[PlatformQueryPagePagination]
    post: JsonValue
    parentComment: JsonValue
    meta: Required[ListPostCommentsResponseMeta]


class CreateCommentBody(TypedDict, total=False):
    accountId: Required[str]
    postId: Required[str]
    text: Required[str]
    attachmentUrl: str
    attachmentType: Literal["image", "gif"]


class CreateCommentReplyQuery(TypedDict, total=False):
    since: str
    until: str


class CreateCommentReplyBody(TypedDict, total=False):
    text: Required[str]
    attachmentUrl: str
    attachmentType: Literal["image", "gif"]
    mentionAuthor: bool


class CreateCommentPrivateReplyBody(TypedDict, total=False):
    text: Required[str]
    quickReplies: list[dict[str, JsonValue]]
    buttons: list[dict[str, JsonValue]]


class UpdateCommentBody(TypedDict, total=False):
    hidden: bool
    liked: bool
    reactionType: Literal[
        "LIKE", "PRAISE", "EMPATHY", "INTEREST", "APPRECIATION", "ENTERTAINMENT"
    ]
    cid: str
    likeUri: str
    pinned: bool
    moderationStatus: Literal["published", "rejected", "heldForReview"]
    banAuthor: bool


class DeleteCommentResponse(TypedDict, total=False):
    id: Required[str]
    platform: Required[str]


class LikePostBody(TypedDict, total=False):
    reactionType: Literal[
        "LIKE", "PRAISE", "EMPATHY", "INTEREST", "APPRECIATION", "ENTERTAINMENT"
    ]
    cid: str


class UnlikePostQuery(TypedDict, total=False):
    likeUri: str


class ListMentionsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    accountId: str
    profileId: str
    order: Literal["desc", "asc"]


class ListMentionsResponse(TypedDict, total=False):
    data: Required[list[StoredMention]]
    pagination: Required[PlatformQueryPagePagination]


class SyncMentionsBody(TypedDict, total=False):
    accountId: str
    profileId: str


class ListReviewsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    accountId: str
    locations: str
    profileId: str
    minRating: int
    maxRating: int
    hasReply: bool
    platform: Literal["googlebusiness", "facebook"]
    recommendation: Literal["positive", "negative"]
    include: str


class ListReviewsResponsePagination(TypedDict, total=False):
    nextCursor: Required[str | None]
    hasMore: Required[bool]
    total: ListTotal


class ListReviewsResponse(TypedDict, total=False):
    data: Required[list[Review]]
    pagination: Required[ListReviewsResponsePagination]
    summary: ReviewSummary


class ListStoreLocationsResponse(TypedDict, total=False):
    data: Required[list[StoreLocation]]


class ListStoreChannelsResponse(TypedDict, total=False):
    data: Required[list[SalesChannel]]


class ListProductsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    status: Literal[
        "active",
        "draft",
        "pending_review",
        "rejected",
        "inactive",
        "archived",
        "deleted",
    ]
    query: str
    collectionId: str


class ListProductsResponse(TypedDict, total=False):
    data: Required[list[Product]]
    pagination: Required[PlatformQueryPagePagination]


class CreateProductBodyVariantsItem(TypedDict, total=False):
    sku: str
    price: Required[float | str]
    compareAtPrice: float | str | None
    options: list[ProductVariantsItemOptionsItem]


class CreateProductBody(TypedDict, total=False):
    title: Required[str]
    descriptionHtml: str
    handle: str
    vendor: str
    productType: str
    tags: list[str]
    seo: CreateBlogArticleBodySeo
    status: Literal["draft", "active"]
    images: list[TwitterPlatformOptionsArticleCover]
    options: list[ProductOptionsItem]
    variants: Required[list[CreateProductBodyVariantsItem]]


class CreateProductOperationBodyOption1(TypedDict, total=False):
    kind: Required[Literal["state"]]
    productIds: Required[list[str]]
    action: Required[Literal["activate", "deactivate", "archive", "delete"]]


class CreateProductOperationBodyOption2(TypedDict, total=False):
    kind: Required[Literal["tags"]]
    productIds: Required[list[str]]
    add: list[str]
    remove: list[str]


class UpdateProductBody(TypedDict, total=False):
    title: str
    descriptionHtml: str
    handle: str
    vendor: str
    productType: str
    tags: list[str]
    seo: CreateBlogArticleBodySeo


class DuplicateProductBody(TypedDict, total=False):
    title: Required[str]
    status: Literal["draft", "active"]
    includeImages: bool


class CreateVariantsBody(TypedDict, total=False):
    variants: Required[list[CreateProductBodyVariantsItem]]


class CreateVariantsResponse(TypedDict, total=False):
    data: Required[list[ProductVariant]]


class UpdateVariantPricesBodyVariantsItem(TypedDict, total=False):
    id: Required[str]
    price: float | str
    compareAtPrice: float | str | None


class UpdateVariantPricesBody(TypedDict, total=False):
    variants: Required[list[UpdateVariantPricesBodyVariantsItem]]


class DeleteVariantsBody(TypedDict, total=False):
    variantIds: Required[list[str]]


class DeleteVariantsResponse(TypedDict, total=False):
    deletedVariantIds: Required[list[str]]


class GetProductInventoryResponse(TypedDict, total=False):
    data: Required[list[InventoryItem]]


class ChangeProductInventoryBodyChangesItem(TypedDict, total=False):
    variantId: Required[str]
    locationId: Required[str]
    quantity: Required[int]


class ChangeProductInventoryBody(TypedDict, total=False):
    mode: Literal["set", "adjust"]
    changes: Required[list[ChangeProductInventoryBodyChangesItem]]


class CreateProductOptionsBody(TypedDict, total=False):
    options: Required[list[ProductOptionsItem]]
    createVariants: bool


class DeleteProductOptionsBody(TypedDict, total=False):
    names: Required[list[str]]


class AddProductImagesBody(TypedDict, total=False):
    images: Required[list[TwitterPlatformOptionsArticleCover]]


class RemoveProductImagesBody(TypedDict, total=False):
    imageIds: Required[list[str]]


class ReorderProductImagesResponse(TypedDict, total=False):
    pending: Required[bool]


class ListProductMetafieldsResponse(TypedDict, total=False):
    data: Required[list[ProductMetafield]]


class SetProductMetafieldsBody(TypedDict, total=False):
    metafields: Required[list[ProductMetafield]]


class DeleteProductMetafieldsBody(TypedDict, total=False):
    keys: Required[list[str]]


class DeleteProductMetafieldsResponse(TypedDict, total=False):
    deleted: Required[float]


class ChangeProductChannelsBody(TypedDict, total=False):
    publish: list[str]
    unpublish: list[str]


class ChangeProductChannelsResponse(TypedDict, total=False):
    published: Required[list[str]]
    unpublished: Required[list[str]]


class ListCollectionsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    query: str


class ListCollectionsResponse(TypedDict, total=False):
    data: Required[list[Collection]]
    pagination: Required[PlatformQueryPagePagination]


class CreateCollectionBody(TypedDict, total=False):
    title: Required[str]
    descriptionHtml: str
    handle: str
    sortOrder: Literal[
        "manual",
        "best_selling",
        "alpha_asc",
        "alpha_desc",
        "price_asc",
        "price_desc",
        "created",
        "created_desc",
        "most_relevant",
    ]
    seo: CreateBlogArticleBodySeo
    image: TwitterPlatformOptionsArticleCover


class UpdateCollectionBody(TypedDict, total=False):
    title: str
    descriptionHtml: str
    handle: str
    sortOrder: Literal[
        "manual",
        "best_selling",
        "alpha_asc",
        "alpha_desc",
        "price_asc",
        "price_desc",
        "created",
        "created_desc",
        "most_relevant",
    ]
    seo: CreateBlogArticleBodySeo
    image: TwitterPlatformOptionsArticleCover


class DeleteCollectionResponse(TypedDict, total=False):
    deleted: Required[Literal[True]]
    collectionId: Required[str]


class ChangeCollectionProductsBody(TypedDict, total=False):
    add: list[str]
    remove: list[str]


class ReorderCollectionProductsBodyMovesItem(TypedDict, total=False):
    productId: Required[str]
    position: Required[int]


class ReorderCollectionProductsBody(TypedDict, total=False):
    moves: Required[list[ReorderCollectionProductsBodyMovesItem]]


class ListCollectionMetafieldsResponse(TypedDict, total=False):
    data: Required[list[CollectionMetafield]]


class ListStorePagesResponse(TypedDict, total=False):
    data: Required[list[StorePage]]
    pagination: Required[PlatformQueryPagePagination]


class CreateStorePageBody(TypedDict, total=False):
    title: Required[str]
    handle: str
    bodyHtml: str
    isPublished: bool


class UpdateStorePageBody(TypedDict, total=False):
    title: str
    handle: str
    bodyHtml: str
    isPublished: bool


class DeleteStorePageResponse(TypedDict, total=False):
    deleted: Required[Literal[True]]
    pageId: Required[str]


class ListStoreDiscountsResponse(TypedDict, total=False):
    data: Required[list[StoreDiscount]]
    pagination: Required[PlatformQueryPagePagination]


class CreateStoreDiscountBody(TypedDict, total=False):
    method: Required[Literal["code", "automatic"]]
    type: Required[Literal["percentage", "fixed_amount", "free_shipping"]]
    title: Required[str]
    code: str
    percentage: float
    amount: float | str
    appliesOnEachItem: bool
    minimumSubtotal: float | str | None
    minimumQuantity: int | None
    usageLimit: int | None
    oncePerCustomer: bool
    startsAt: str
    endsAt: str | None
    productIds: list[str]
    collectionIds: list[str]
    customerIds: list[str]


class UpdateStoreDiscountBody(TypedDict, total=False):
    title: str
    code: str
    percentage: float
    amount: float | str
    appliesOnEachItem: bool
    minimumSubtotal: float | str | None
    minimumQuantity: int | None
    usageLimit: int | None
    oncePerCustomer: bool
    startsAt: str
    endsAt: str | None


class DeleteStoreDiscountResponse(TypedDict, total=False):
    deleted: Required[Literal[True]]
    discountId: Required[str]


class SetStoreDiscountStateBody(TypedDict, total=False):
    active: Required[bool]


class AddStoreDiscountCodesBody(TypedDict, total=False):
    codes: Required[list[str]]


class ListStoreMenusResponse(TypedDict, total=False):
    data: Required[list[StoreMenu]]


class CreateStoreMenuBody(TypedDict, total=False):
    title: Required[str]
    handle: Required[str]
    items: Required[list[StoreMenuItemInput]]


class ReplaceStoreMenuBody(TypedDict, total=False):
    title: Required[str]
    handle: str
    items: Required[list[StoreMenuItemInput]]


class DeleteStoreMenuResponse(TypedDict, total=False):
    deleted: Required[Literal[True]]
    menuId: Required[str]


class ListStoreRedirectsResponse(TypedDict, total=False):
    data: Required[list[StoreRedirect]]
    pagination: Required[PlatformQueryPagePagination]


class CreateStoreRedirectBody(TypedDict, total=False):
    path: Required[str]
    target: Required[str]


class UpdateStoreRedirectBody(TypedDict, total=False):
    path: str
    target: str


class DeleteStoreRedirectResponse(TypedDict, total=False):
    deleted: Required[Literal[True]]
    redirectId: Required[str]


class ListStoreMetaobjectDefinitionsResponse(TypedDict, total=False):
    data: Required[list[StoreMetaobjectDefinition]]


class ListStoreMetaobjectsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    type: Required[str]


class ListStoreMetaobjectsResponse(TypedDict, total=False):
    data: Required[list[StoreMetaobject]]
    pagination: Required[PlatformQueryPagePagination]


class CreateStoreMetaobjectBody(TypedDict, total=False):
    type: Required[str]
    handle: str
    fields: Required[list[AdAccountAdRequestTrackingUrlTagsItem]]


class UpdateStoreMetaobjectBody(TypedDict, total=False):
    handle: str
    fields: Required[list[AdAccountAdRequestTrackingUrlTagsItem]]


class DeleteStoreMetaobjectResponse(TypedDict, total=False):
    deleted: Required[Literal[True]]
    metaobjectId: Required[str]


class ListStoreMarketsResponse(TypedDict, total=False):
    data: Required[list[StoreMarket]]


class ListStorePriceListsResponse(TypedDict, total=False):
    data: Required[list[StorePriceList]]


class SetStorePriceListPricesBodyPricesItem(TypedDict, total=False):
    variantId: Required[str]
    price: Required[float | str]
    compareAtPrice: float | str | None


class SetStorePriceListPricesBody(TypedDict, total=False):
    prices: Required[list[SetStorePriceListPricesBodyPricesItem]]


class SetStorePriceListPricesResponse(TypedDict, total=False):
    priceListId: Required[str]
    updated: Required[float]


class DeleteStorePriceListPricesResponse(TypedDict, total=False):
    priceListId: Required[str]
    deleted: Required[float]


class UpsertStoreMarketingActivityBodyUtm(TypedDict, total=False):
    campaign: Required[str]
    source: Required[str]
    medium: Required[str]


class UpsertStoreMarketingActivityBodyBudget(TypedDict, total=False):
    type: Required[Literal["daily", "lifetime"]]
    amount: Required[float | str]


class UpsertStoreMarketingActivityBody(TypedDict, total=False):
    title: Required[str]
    url: Required[str]
    previewImageUrl: str
    utm: UpsertStoreMarketingActivityBodyUtm
    tactic: Required[
        Literal[
            "ad",
            "post",
            "message",
            "newsletter",
            "link",
            "affiliate",
            "retargeting",
            "loyalty",
            "seo",
        ]
    ]
    channel: Required[Literal["social", "search", "display", "email", "referral"]]
    status: Required[Literal["active", "inactive", "paused", "scheduled"]]
    budget: UpsertStoreMarketingActivityBodyBudget
    adSpend: float | str
    startedAt: str
    endedAt: str


class DeleteStoreMarketingActivityResponse(TypedDict, total=False):
    deleted: Required[Literal[True]]
    remoteId: Required[str]


class AddStoreMarketingEngagementBody(TypedDict, total=False):
    date: Required[str]
    impressions: int
    views: int
    clicks: int
    shares: int
    likes: int
    comments: int
    adSpend: float | str


class AddStoreMarketingEngagementResponse(TypedDict, total=False):
    remoteId: Required[str]
    recorded: Required[Literal[True]]


class ListStoreCatalogSyncsResponse(TypedDict, total=False):
    data: Required[list[CatalogSync]]


class CreateStoreCatalogSyncBody(TypedDict, total=False):
    catalogAccountId: Required[str]
    catalogId: Required[str]


class DeleteStoreCatalogSyncResponse(TypedDict, total=False):
    deleted: Required[Literal[True]]
    syncId: Required[str]


class ListStoreOrdersQuery(TypedDict, total=False):
    limit: int
    cursor: str
    createdAfter: str
    createdBefore: str
    updatedAfter: str
    customerId: str
    email: str
    number: str


class ListStoreOrdersResponse(TypedDict, total=False):
    data: Required[list[StoreOrder]]
    pagination: Required[PlatformQueryPagePagination]


class UpdateStoreOrderBodyShippingAddress(TypedDict, total=False):
    firstName: str | None
    lastName: str | None
    company: str | None
    phone: str | None
    line1: str | None
    line2: str | None
    city: str | None
    region: str | None
    postalCode: str | None
    countryCode: Required[str]


class UpdateStoreOrderBody(TypedDict, total=False):
    shippingAddress: Required[UpdateStoreOrderBodyShippingAddress]


class ValidateStoreOrderRefundBodyLineItemsItem(TypedDict, total=False):
    lineItemId: Required[str]
    quantity: Required[int]
    restock: bool


class ValidateStoreOrderRefundBodyShippingOption1(TypedDict, total=False):
    full: Required[Literal[True]]


class ValidateStoreOrderRefundBodyShippingOption2(TypedDict, total=False):
    amount: Required[float | str]


class ValidateStoreOrderRefundBody(TypedDict, total=False):
    lineItems: list[ValidateStoreOrderRefundBodyLineItemsItem]
    shipping: (
        ValidateStoreOrderRefundBodyShippingOption1
        | ValidateStoreOrderRefundBodyShippingOption2
    )
    amount: float | str
    currency: str


class CreateStoreOrderRefundBody(TypedDict, total=False):
    lineItems: list[ValidateStoreOrderRefundBodyLineItemsItem]
    shipping: (
        ValidateStoreOrderRefundBodyShippingOption1
        | ValidateStoreOrderRefundBodyShippingOption2
    )
    amount: float | str
    currency: str
    note: str
    notifyCustomer: bool


class CreateStoreOrderRefundResponse(TypedDict, total=False):
    refund: Required[StoreOrderRefund]
    order: Required[StoreOrder]


class ValidateStoreOrderEditBodyAddItem(TypedDict, total=False):
    variantId: Required[str]
    quantity: Required[int]


class ValidateStoreOrderEditBody(TypedDict, total=False):
    add: list[ValidateStoreOrderEditBodyAddItem]
    quantities: list[ValidateStoreOrderRefundBodyLineItemsItem]


class EditStoreOrderBody(TypedDict, total=False):
    add: list[ValidateStoreOrderEditBodyAddItem]
    quantities: list[ValidateStoreOrderRefundBodyLineItemsItem]
    notifyCustomer: bool
    staffNote: str


class CancelStoreOrderBody(TypedDict, total=False):
    reason: Required[
        Literal["customer", "declined", "fraud", "inventory", "staff", "other"]
    ]
    refund: bool
    restock: bool
    notifyCustomer: bool
    staffNote: str


class ListStoreCustomersQuery(TypedDict, total=False):
    limit: int
    cursor: str
    email: str
    phone: str
    search: str


class ListStoreCustomersResponse(TypedDict, total=False):
    data: Required[list[StoreCustomer]]
    pagination: Required[PlatformQueryPagePagination]


class CreateStoreDraftOrderBodyLineItemsItemOption2(TypedDict, total=False):
    title: Required[str]
    price: Required[float | str]
    quantity: Required[int]
    taxable: bool
    requiresShipping: bool


class CreateStoreDraftOrderBodyDiscount(TypedDict, total=False):
    type: Required[Literal["percentage", "fixed"]]
    value: Required[float]
    title: str


class CreateStoreDraftOrderBodyShipping(TypedDict, total=False):
    title: Required[str]
    price: Required[float | str]


class CreateStoreDraftOrderBody(TypedDict, total=False):
    customerId: str
    email: str
    lineItems: Required[
        list[
            ValidateStoreOrderEditBodyAddItem
            | CreateStoreDraftOrderBodyLineItemsItemOption2
        ]
    ]
    discount: CreateStoreDraftOrderBodyDiscount
    shipping: CreateStoreDraftOrderBodyShipping
    shippingAddress: UpdateStoreOrderBodyShippingAddress
    note: str
    tags: list[str]


class SendStoreDraftOrderInvoiceBody(TypedDict, total=False):
    to: str
    subject: str
    customMessage: str


class ListContactsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: str
    accountId: str
    search: str
    tags: str
    isSubscribed: bool
    platform: Literal[
        "instagram",
        "facebook",
        "telegram",
        "twitter",
        "bluesky",
        "reddit",
        "whatsapp",
        "slack",
        "sms",
        "rcs",
        "imessage",
        "line",
        "wechat",
        "tiktok",
        "google",
        "microsoft",
        "imap",
    ]
    include: str


class ListContactsResponse(TypedDict, total=False):
    data: Required[list[ListedContact]]
    pagination: Required[ListExternalPostsResponsePagination]


class CreateContactBodyChannel(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[str]
    platformIdentifier: Required[str]
    displayIdentifier: str


class CreateContactBody(TypedDict, total=False):
    profileId: Required[str]
    name: Required[str]
    email: str
    company: str
    tags: list[str]
    isSubscribed: bool
    customFields: dict[str, JsonValue]
    notes: str
    channel: CreateContactBodyChannel


class ListContactTagsQuery(TypedDict, total=False):
    profileId: str


class ListContactFieldsResponse(TypedDict, total=False):
    data: Required[list[ContactField]]


class CreateContactFieldBody(TypedDict, total=False):
    profileId: Required[str]
    name: Required[str]
    slug: str
    type: Required[Literal["text", "number", "date", "boolean", "select"]]
    options: list[str | float | bool]


class UpdateContactFieldBody(TypedDict, total=False):
    name: str
    options: list[str]


class CreateContactImportBodyContactsItem(TypedDict, total=False):
    name: Required[str]
    platformIdentifier: str
    displayIdentifier: str
    email: str
    company: str
    tags: list[str]
    notes: str
    isSubscribed: bool
    customFields: dict[str, JsonValue]


class CreateContactImportBody(TypedDict, total=False):
    profileId: Required[str]
    accountId: str
    contacts: Required[list[CreateContactImportBodyContactsItem]]


class ListContactOptOutsResponse(TypedDict, total=False):
    data: Required[list[ContactOptOut]]
    pagination: Required[PlatformQueryPagePagination]


class CreateContactOptOutResponse(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["sms", "imessage"]]
    contact: Required[str]
    optedOut: Required[Literal[True]]
    source: Required[str]


class DeleteContactOptOutQuery(TypedDict, total=False):
    accountId: Required[str]
    contact: Required[str]


class DeleteContactOptOutResponse(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[Literal["sms", "imessage"]]
    contact: Required[str]
    optedOut: Required[Literal[False]]


class UpdateContactBody(TypedDict, total=False):
    name: str
    email: str | None
    company: str | None
    avatarUrl: str | None
    tags: list[str]
    isSubscribed: bool
    isBlocked: bool
    notes: str | None
    customFields: dict[str, JsonValue]


class ListContactChannelsResponse(TypedDict, total=False):
    data: Required[list[ContactChannel]]


class ListBroadcastsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: str
    status: Literal["draft", "scheduled", "sending", "completed", "failed", "cancelled"]
    platform: Literal[
        "instagram",
        "facebook",
        "telegram",
        "twitter",
        "bluesky",
        "reddit",
        "whatsapp",
        "sms",
        "slack",
        "imessage",
        "line",
    ]
    include: str


class ListBroadcastsResponse(TypedDict, total=False):
    data: Required[list[Broadcast]]
    pagination: Required[ListExternalPostsResponsePagination]


class CreateBroadcastBodyMessageAttachmentsItem(TypedDict, total=False):
    type: str
    url: Required[str]
    filename: str


class CreateBroadcastBodyMessage(TypedDict, total=False):
    text: str
    attachments: list[CreateBroadcastBodyMessageAttachmentsItem]
    messageTag: str


class CreateBroadcastBodyTemplateVariableMappingValue(TypedDict, total=False):
    field: Required[str]
    customValue: str


class CreateBroadcastBodyTemplate(TypedDict, total=False):
    name: Required[str]
    language: Required[str]
    category: Literal["MARKETING", "UTILITY", "AUTHENTICATION"]
    components: list[JsonValue]
    variableMapping: dict[str, CreateBroadcastBodyTemplateVariableMappingValue]


class CreateBroadcastBodySegmentFilters(TypedDict, total=False):
    tags: list[str]
    isSubscribed: bool
    customFields: dict[str, JsonValue]


class CreateBroadcastBodyRecipients(TypedDict, total=False):
    contactIds: list[str]
    phones: list[str]


class CreateBroadcastBody(TypedDict, total=False):
    profileId: Required[str]
    accountId: Required[str]
    platform: Required[str]
    name: Required[str]
    description: str
    message: CreateBroadcastBodyMessage
    template: CreateBroadcastBodyTemplate
    segmentFilters: CreateBroadcastBodySegmentFilters
    recipients: CreateBroadcastBodyRecipients
    send: Literal[True]
    scheduledAt: str


class UpdateBroadcastBody(TypedDict, total=False):
    name: str
    description: str
    message: CreateBroadcastBodyMessage
    template: CreateBroadcastBodyTemplate
    segmentFilters: CreateBroadcastBodySegmentFilters


class ScheduleBroadcastBody(TypedDict, total=False):
    scheduledAt: Required[str]


class ListBroadcastRecipientsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    status: Literal["pending", "sent", "delivered", "read", "failed", "skipped"]


class ListBroadcastRecipientsResponseSummary(TypedDict, total=False):
    total: Required[int]
    pending: Required[int]
    sent: Required[int]
    delivered: Required[int]
    read: Required[int]
    failed: Required[int]
    skipped: Required[int]


class ListBroadcastRecipientsResponse(TypedDict, total=False):
    data: Required[list[BroadcastRecipient]]
    pagination: Required[PlatformQueryPagePagination]
    summary: Required[ListBroadcastRecipientsResponseSummary]


class CreateBroadcastRecipientImportBody(TypedDict, total=False):
    useSegment: Literal[True]
    contactIds: list[str]
    phones: list[str]


class ListCallsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: str
    channel: Literal["pstn", "whatsapp"]
    status: Literal["ringing", "answered", "ended", "failed"]
    direction: Literal["inbound", "outbound"]
    number: str


class ListCallsResponse(TypedDict, total=False):
    data: Required[list[Call]]
    pagination: Required[PlatformQueryPagePagination]


class CreateCallBody(TypedDict, total=False):
    to: Required[str]
    fromNumber: str
    forwardTo: str
    greeting: str
    recordOverride: bool
    transcribeOverride: bool
    transcriptionLanguage: str
    amd: bool
    voicemailDropMessage: str
    ringTimeoutSeconds: int


EstimateCallQuery = TypedDict(
    "EstimateCallQuery",
    {
        "to": "Required[str]",
        "from": "str",
        "fromNumberId": "str",
        "trunkId": "str",
        "via": 'Literal["trunk", "voice"]',
        "forwardTo": "str",
        "minutes": "int",
        "recording": "bool",
        "transcription": "bool",
    },
    total=False,
)


class DialFromBrowserSessionBody(TypedDict, total=False):
    to: Required[str]
    fromNumber: str
    recordOverride: bool
    ringTimeoutSeconds: int


class CreateInboundBrowserSessionBody(TypedDict, total=False):
    phoneNumberId: Required[str]


class GetCallPermissionsQuery(TypedDict, total=False):
    accountId: Required[str]
    to: Required[str]


class CreateCallPermissionRequestBody(TypedDict, total=False):
    accountId: Required[str]
    to: Required[str]
    bodyText: str


class CreateWhatsAppCallBody(TypedDict, total=False):
    accountId: Required[str]
    to: Required[str]
    forwardTo: str
    recordOverride: bool


class EstimateWhatsAppCallQuery(TypedDict, total=False):
    accountId: Required[str]
    to: Required[str]
    minutes: int
    recording: bool


class GetCallRecordingResponse(TypedDict, total=False):
    url: Required[str | None]
    contentNotRetained: Literal[True]


class TransferCallBody(TypedDict, total=False):
    to: Required[str]
    callerId: Literal["business", "caller"]


class TransferCallResponse(TypedDict, total=False):
    id: Required[str]
    transferredTo: Required[str]


class ListCrmContactsQuery(TypedDict, total=False):
    properties: str
    includeRaw: Literal["true", "false"]
    q: str
    email: str
    phone: str
    limit: int
    cursor: str


class ListCrmContactsResponse(TypedDict, total=False):
    data: Required[list[CrmContact]]
    pagination: Required[PlatformQueryPagePagination]


class CreateCrmContactBody(TypedDict, total=False):
    firstName: str | None
    lastName: str | None
    email: str | None
    phone: str | None
    company: str | None
    ownerId: str | None
    properties: dict[str, str | float | bool | None]
    createAs: Literal["lead", "contact"]


class GetCrmContactQuery(TypedDict, total=False):
    properties: str
    includeRaw: Literal["true", "false"]


class UpdateCrmContactBody(TypedDict, total=False):
    firstName: str | None
    lastName: str | None
    email: str | None
    phone: str | None
    company: str | None
    ownerId: str | None
    properties: dict[str, str | float | bool | None]


class CreateCrmActivityBody(TypedDict, total=False):
    body: Required[str]
    subject: str
    channel: Literal[
        "whatsapp",
        "sms",
        "email",
        "call",
        "meeting",
        "instagram",
        "messenger",
        "telegram",
        "other",
    ]
    direction: Literal["inbound", "outbound"]
    occurredAt: str


class ListCrmDealsQuery(TypedDict, total=False):
    properties: str
    includeRaw: Literal["true", "false"]
    stage: str
    updatedSince: str
    limit: int
    cursor: str


class ListCrmDealsResponse(TypedDict, total=False):
    data: Required[list[CrmDeal]]
    pagination: Required[PlatformQueryPagePagination]


class UpdateCrmDealBody(TypedDict, total=False):
    name: str
    stage: str
    amount: float | None
    currency: str
    closeDate: str | None
    ownerId: str
    properties: dict[str, str | float | bool | None]


class ListCrmOwnersQuery(TypedDict, total=False):
    limit: int
    cursor: str
    includeRaw: Literal["true", "false"]


class ListCrmOwnersResponse(TypedDict, total=False):
    data: Required[list[CrmOwner]]
    pagination: Required[PlatformQueryPagePagination]


class ListConversationsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: str
    accountId: str
    platform: Literal[
        "facebook",
        "instagram",
        "twitter",
        "bluesky",
        "reddit",
        "telegram",
        "whatsapp",
        "sms",
        "rcs",
        "slack",
        "tiktok",
        "imessage",
        "line",
        "wechat",
        "google",
        "microsoft",
        "imap",
    ]
    status: Literal["active", "archived"]
    folder: Literal["inbox", "requests"]
    tags: str
    unread: bool
    sort: Literal["last-message-desc", "last-message-asc"]
    include: str


class ListConversationsResponse(TypedDict, total=False):
    data: Required[list[Conversation]]
    pagination: Required[ListExternalPostsResponsePagination]
    meta: Required[ListCommentedPostsResponseMeta]


class SearchConversationsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    participant: Required[str]
    accountId: Required[str]


class SearchConversationsResponse(TypedDict, total=False):
    data: Required[list[ConversationParticipantMatch]]
    pagination: Required[PlatformQueryPagePagination]


class UpdateConversationBody(TypedDict, total=False):
    status: Required[Literal["active", "archived"]]


class ListConversationMessagesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    sort: Literal["sent-asc", "sent-desc"]
    include: str


class ListConversationMessagesResponseDataItemAttachmentsItem(TypedDict, total=False):
    id: str
    type: Required[str]
    url: str
    refreshUrl: str
    name: str
    mimeType: str
    previewUrl: str
    requiresExternalView: bool
    payload: JsonValue


class ListConversationMessagesResponseDataItemStoryReply(TypedDict, total=False):
    storyId: str
    storyUrl: str


class ListConversationMessagesResponseDataItemDeliveryError(TypedDict, total=False):
    code: float
    title: str
    message: str


class ListConversationMessagesResponseDataItemEditHistoryItem(TypedDict, total=False):
    text: Required[str | None]
    attachments: Required[list[JsonValue]]
    editedAt: Required[JsonValue]


class ListConversationMessagesResponseDataItem(TypedDict, total=False):
    id: Required[str]
    conversationId: Required[str]
    accountId: Required[str]
    platform: Required[str]
    direction: Required[Literal["incoming", "outgoing"]]
    message: Required[str | None]
    senderId: str
    senderName: str | None
    contentNotRetained: Literal[True]
    createdAt: str
    sentVia: Required[
        Literal[
            "human",
            "api",
            "broadcast",
            "sequence",
            "workflow",
            "comment_automation",
            "bulk-api",
        ]
        | None
    ]
    attachments: list[ListConversationMessagesResponseDataItemAttachmentsItem]
    storyReply: ListConversationMessagesResponseDataItemStoryReply
    isStoryMention: bool
    noRenderableContent: bool
    subject: str
    senderPhoneNumber: str
    deliveryError: ListConversationMessagesResponseDataItemDeliveryError
    isEdited: bool
    editedAt: str
    editCount: float
    editHistory: list[ListConversationMessagesResponseDataItemEditHistoryItem]
    isDeleted: bool
    deletedAt: str
    deliveryStatus: (
        Literal[
            "pending",
            "sent",
            "queued",
            "delivered",
            "read",
            "played",
            "failed",
            "deleted",
        ]
        | None
    )
    deliveredAt: str
    readAt: str
    sentAt: str
    reactions: list[JsonValue]
    metadata: dict[str, JsonValue]


class ListConversationMessagesResponse(TypedDict, total=False):
    data: Required[list[ListConversationMessagesResponseDataItem]]
    pagination: Required[ListExternalPostsResponsePagination]
    sortApplied: Required[Literal["sent-asc", "sent-desc"]]


class CreateConversationReadResponse(TypedDict, total=False):
    conversationId: Required[str]
    markedCount: Required[int]


class CreateThreadControlChangeBody(TypedDict, total=False):
    action: Required[Literal["release", "take", "pass", "request"]]
    target: Literal["ai_agent"]
    targetAppId: str
    metadata: str


class UpdateMessageBodyReplyMarkupKeyboardItemItem(TypedDict, total=False):
    text: Required[str]
    callbackData: str
    url: str


class UpdateMessageBodyReplyMarkup(TypedDict, total=False):
    type: Required[Literal["inline_keyboard"]]
    keyboard: Required[list[list[UpdateMessageBodyReplyMarkupKeyboardItemItem]]]


class UpdateMessageBody(TypedDict, total=False):
    text: str
    replyMarkup: UpdateMessageBodyReplyMarkup


class CreateMessageReactionBody(TypedDict, total=False):
    emoji: Required[str]


class ListConversationLabelsResponse(TypedDict, total=False):
    data: Required[list[ConversationLabel]]


class CreateConversationLabelBody(TypedDict, total=False):
    labelId: Required[str]


class SearchMessagesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    query: Required[str]
    fromDate: Required[str]
    toDate: str
    accountId: str
    profileId: str
    direction: Literal["incoming", "outgoing"]


class SearchMessagesResponseMetaAccountsSkippedItem(TypedDict, total=False):
    accountId: Required[str]
    platform: Required[str]


class SearchMessagesResponseMeta(TypedDict, total=False):
    accountsSearched: Required[float]
    accountsSkipped: Required[list[SearchMessagesResponseMetaAccountsSkippedItem]]
    contentNotRetained: Required[bool]


class SearchMessagesResponse(TypedDict, total=False):
    data: Required[list[MessageSearchHit]]
    pagination: Required[PlatformQueryPagePagination]
    meta: Required[SearchMessagesResponseMeta]


class SendMessageBodyLocation(TypedDict, total=False):
    latitude: Required[float]
    longitude: Required[float]
    name: str
    address: str


class SendMessageBodyFlowActionPayload(TypedDict, total=False):
    screen: Required[str]
    data: dict[str, JsonValue]


class SendMessageBodyFlow(TypedDict, total=False):
    flowId: Required[str]
    cta: Required[str]
    body: Required[str]
    action: Literal["navigate", "data_exchange"]
    token: str
    actionPayload: SendMessageBodyFlowActionPayload
    header: str
    footer: str
    draft: bool


class SendMessageBodyRcs(TypedDict, total=False):
    content: RcsContent
    fallbackText: str
    ttlSeconds: int


class SendMessageBody(TypedDict, total=False):
    conversationId: str
    accountId: str
    to: str
    toUsername: str
    skipDmCheck: bool
    message: str
    attachmentUrl: str
    attachmentType: Literal["image", "video", "audio", "file", "sticker"]
    attachmentName: str
    quickReplies: list[dict[str, JsonValue]]
    buttons: list[dict[str, JsonValue]]
    template: dict[str, JsonValue]
    sharedMediaId: str
    sticker: str
    replyMarkup: dict[str, JsonValue]
    interactive: dict[str, JsonValue]
    location: SendMessageBodyLocation
    contacts: list[dict[str, JsonValue]]
    messagingType: str
    messageTag: str
    replyTo: str
    category: Literal["utility"]
    linkPreview: bool
    voiceNote: bool
    subject: str
    effect: str
    contactCard: bool
    channel: str
    cc: list[str]
    flow: SendMessageBodyFlow
    mediaUrls: list[str]
    sendAt: str
    rcs: SendMessageBodyRcs


class ListCreatorCampaignsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    status: Literal["draft", "active", "paused", "closed"]
    profileId: str
    search: str
    include: str


class ListCreatorCampaignsResponse(TypedDict, total=False):
    data: Required[list[CreatorCampaign]]
    pagination: Required[ListExternalPostsResponsePagination]


class CreateCreatorCampaignBodyEconomicsOption1(TypedDict, total=False):
    type: Required[Literal["cpm"]]
    metric: Literal["views", "engagements"]
    engagementTypes: list[Literal["likes", "comments", "shares", "saves"]]
    ratePer1kCents: Required[int]
    minViewsToEarn: Required[int]
    organicViewsOnly: bool
    maxPayoutPerClipCents: int
    budgetCents: Required[int]


class CreateCreatorCampaignBodyEconomicsOption2ViewBonusesTiersItem(
    TypedDict, total=False
):
    views: Required[int]
    cents: Required[int]


class CreateCreatorCampaignBodyEconomicsOption2ViewBonuses(TypedDict, total=False):
    tiers: Required[list[CreateCreatorCampaignBodyEconomicsOption2ViewBonusesTiersItem]]
    maxCentsPerPost: int


class CreateCreatorCampaignBodyEconomicsOption2(TypedDict, total=False):
    type: Required[Literal["per_post"]]
    perApprovedPostCents: Required[int]
    maxPostsPerParticipant: int
    maxPostsPeriod: Literal["campaign", "week"]
    viewBonuses: CreateCreatorCampaignBodyEconomicsOption2ViewBonuses
    budgetCents: Required[int]


class CreateCreatorCampaignBodyEconomicsOption3Commission(TypedDict, total=False):
    percentOfSalesBps: int
    perOrderCents: int
    attribution: Literal["code_or_link", "code", "link"]


class CreateCreatorCampaignBodyEconomicsOption3(TypedDict, total=False):
    type: Required[Literal["retainer"]]
    mode: Literal["standard", "smart"]
    amountCents: Required[int]
    period: Required[Literal["week", "month", "once"]]
    requiredApprovedPosts: Required[int]
    commission: CreateCreatorCampaignBodyEconomicsOption3Commission
    budgetCents: Required[int]


class CreateCreatorCampaignBodyEconomicsOption4(TypedDict, total=False):
    type: Required[Literal["commission"]]
    percentOfSalesBps: int
    perOrderCents: int
    attribution: Literal["code_or_link", "code", "link"]
    budgetCents: Required[int]


class CreateCreatorCampaignBodyEconomicsOption5(TypedDict, total=False):
    type: Required[Literal["pool"]]
    budgetCents: Required[int]
    minViewsToQualify: Required[int]
    organicViewsOnly: bool


class CreateCreatorCampaignBodyEconomicsOption6(TypedDict, total=False):
    type: Required[Literal["ad_performance"]]
    metric: Required[
        Literal["spend", "purchases", "purchase_value", "clicks", "impressions"]
    ]
    rateBps: int
    centsPerUnit: int
    maxPayoutPerPostCents: int
    budgetCents: Required[int]


class CreateCreatorCampaignBodyCaps(TypedDict, total=False):
    maxParticipants: int
    maxSubmissionsPerParticipantPerDay: int
    maxAccountsPerParticipant: int
    maxXReadSpendCents: int
    authenticityThreshold: float


class CreateCreatorCampaignBodyBrandingOption1(TypedDict, total=False):
    brandName: str
    primaryColor: str
    logoUrl: str
    theme: dict[str, JsonValue]


class CreateCreatorCampaignBodyAutoPayoutOption1(TypedDict, total=False):
    enabled: Required[bool]
    cadence: Required[Literal["weekly", "daily", "biweekly"]]


class CreateCreatorCampaignBody(TypedDict, total=False):
    profileId: Required[str]
    name: Required[str]
    brandName: Required[str]
    economics: Required[
        CreateCreatorCampaignBodyEconomicsOption1
        | CreateCreatorCampaignBodyEconomicsOption2
        | CreateCreatorCampaignBodyEconomicsOption3
        | CreateCreatorCampaignBodyEconomicsOption4
        | CreateCreatorCampaignBodyEconomicsOption5
        | CreateCreatorCampaignBodyEconomicsOption6
    ]
    caps: CreateCreatorCampaignBodyCaps
    platforms: list[
        Literal[
            "tiktok",
            "instagram",
            "youtube",
            "threads",
            "pinterest",
            "facebook",
            "twitter",
        ]
    ]
    contentRules: str | None
    startsAt: str | None
    endsAt: str | None
    trackingDays: int
    trackingFrom: Literal["submission", "publish"]
    holdDays: int
    maxPostAgeMinutes: int | None
    settlement: Literal["none", "external", "treasury"]
    branding: CreateCreatorCampaignBodyBrandingOption1 | None
    storeAccountId: str | None
    landingUrl: str | None
    codeDiscountPercent: int | None
    autoPayout: CreateCreatorCampaignBodyAutoPayoutOption1 | None
    joinApproval: Literal["auto", "manual"]
    requireDraftApproval: bool
    sampleProductIds: list[str]
    sampleContentDueDays: int
    creatorReturnOrigins: list[str]
    hostedJoinPage: bool
    creatorPortalUrl: str | None


class UpdateCreatorCampaignBodyCaps(TypedDict, total=False):
    maxParticipants: int
    maxSubmissionsPerParticipantPerDay: int
    maxAccountsPerParticipant: int
    maxXReadSpendCents: int
    authenticityThreshold: Required[float]


class UpdateCreatorCampaignBody(TypedDict, total=False):
    name: str
    brandName: str
    platforms: list[
        Literal[
            "tiktok",
            "instagram",
            "youtube",
            "threads",
            "pinterest",
            "facebook",
            "twitter",
        ]
    ]
    contentRules: str | None
    startsAt: str | None
    endsAt: str | None
    trackingDays: int
    trackingFrom: Literal["submission", "publish"]
    holdDays: int
    maxPostAgeMinutes: int | None
    settlement: Literal["none", "external", "treasury"]
    economics: (
        CreateCreatorCampaignBodyEconomicsOption1
        | CreateCreatorCampaignBodyEconomicsOption2
        | CreateCreatorCampaignBodyEconomicsOption3
        | CreateCreatorCampaignBodyEconomicsOption4
        | CreateCreatorCampaignBodyEconomicsOption5
        | CreateCreatorCampaignBodyEconomicsOption6
    )
    caps: UpdateCreatorCampaignBodyCaps
    branding: CreateCreatorCampaignBodyBrandingOption1 | None
    storeAccountId: str | None
    landingUrl: str | None
    codeDiscountPercent: int | None
    autoPayout: CreateCreatorCampaignBodyAutoPayoutOption1 | None
    joinApproval: Literal["auto", "manual"]
    requireDraftApproval: bool
    sampleProductIds: list[str]
    sampleContentDueDays: int
    creatorReturnOrigins: list[str]
    hostedJoinPage: bool
    creatorPortalUrl: str | None


class RaiseCreatorCampaignBudgetBody(TypedDict, total=False):
    budgetCents: Required[int]


class CreateCreatorCampaignAdjustmentBody(TypedDict, total=False):
    participantId: Required[str]
    amountCents: Required[int]
    cause: Required[str]


class ListCreatorCampaignParticipantsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    status: Literal["invited", "pending", "active", "suspended", "removed", "denied"]
    include: str


class ListCreatorCampaignParticipantsResponse(TypedDict, total=False):
    data: Required[list[CreatorCampaignParticipant]]
    pagination: Required[ListExternalPostsResponsePagination]


class InviteCreatorCampaignParticipantBody(TypedDict, total=False):
    displayName: Required[str]
    email: str


class MoveCreatorCampaignParticipantBody(TypedDict, total=False):
    targetCampaignId: Required[str]


class SettleCreatorCampaignParticipantBody(TypedDict, total=False):
    amountCents: int
    externalReference: str
    recordOnly: bool


class ListCreatorCampaignSubmissionsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    participantId: str
    status: Literal[
        "received",
        "tracking",
        "pending_review",
        "approved",
        "rejected",
        "expired",
        "withdrawn",
    ]
    flag: Literal[
        "duplicate_media",
        "duplicate_post",
        "view_spike",
        "linked_accounts",
        "cross_operator",
        "unreachable",
        "post_deleted",
        "account_restricted",
        "low_authenticity",
        "x_read_cap",
        "paid_views",
        "organic_unverified",
    ]
    platform: Literal[
        "tiktok", "instagram", "youtube", "threads", "pinterest", "facebook", "twitter"
    ]
    minScore: int
    maxScore: int
    search: str
    sort: Literal[
        "submitted-desc",
        "submitted-asc",
        "views-desc",
        "views-asc",
        "engagements-desc",
        "engagements-asc",
        "earned-desc",
        "earned-asc",
        "authenticity-desc",
        "authenticity-asc",
    ]
    include: str


class ListCreatorCampaignSubmissionsResponse(TypedDict, total=False):
    data: Required[list[CreatorCampaignSubmission]]
    pagination: Required[ListExternalPostsResponsePagination]


class RejectCreatorCampaignSubmissionBody(TypedDict, total=False):
    reason: Required[str]


class ListCreatorCampaignDraftsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    participantId: str
    status: Literal["submitted", "approved", "revision_requested", "rejected"]
    include: str


class ListCreatorCampaignDraftsResponse(TypedDict, total=False):
    data: Required[list[CreatorCampaignDraft]]
    pagination: Required[ListExternalPostsResponsePagination]


class RequestCreatorCampaignDraftRevisionBodyCommentsItem(TypedDict, total=False):
    atMs: int | None
    body: Required[str]


class RequestCreatorCampaignDraftRevisionBody(TypedDict, total=False):
    note: str
    comments: list[RequestCreatorCampaignDraftRevisionBodyCommentsItem]


class ListCreatorCampaignSamplesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    participantId: str
    status: Literal["pending", "approved", "shipped", "declined"]
    include: str


class ListCreatorCampaignSamplesResponse(TypedDict, total=False):
    data: Required[list[CreatorCampaignSample]]
    pagination: Required[ListExternalPostsResponsePagination]


class ShipCreatorCampaignSampleBody(TypedDict, total=False):
    trackingUrl: str


class ListCreatorCampaignOrdersQuery(TypedDict, total=False):
    limit: int
    cursor: str
    participantId: str
    status: Literal["pending", "matched", "unmatched"]
    include: str


class ListCreatorCampaignOrdersResponse(TypedDict, total=False):
    data: Required[list[CreatorCampaignOrder]]
    pagination: Required[ListExternalPostsResponsePagination]


class ListCreatorCampaignReferralCodesResponse(TypedDict, total=False):
    data: Required[list[CreatorCampaignReferralCode]]
    pagination: Required[ListExternalPostsResponsePagination]


class GetCreatorCampaignMetricsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    campaignId: Required[str]
    groupBy: Literal["campaign", "participant", "post"]
    include: str
    fromDate: str
    toDate: str
    rankBy: Literal["spend", "roas", "purchases"]


class GetCreatorCampaignMetricsResponseMetaAdResultsOption1Capabilities(
    TypedDict, total=False
):
    partnershipAds: Required[bool]


class GetCreatorCampaignMetricsResponseMetaAdResultsOption1(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]
    capabilities: Required[
        GetCreatorCampaignMetricsResponseMetaAdResultsOption1Capabilities
    ]


class GetCreatorCampaignMetricsResponseMeta(TypedDict, total=False):
    entity: Required[Literal["creator-campaigns"]]
    campaignId: Required[str]
    groupBy: Required[Literal["campaign", "participant", "post"]]
    adResults: Required[GetCreatorCampaignMetricsResponseMetaAdResultsOption1 | None]


class GetCreatorCampaignMetricsResponse(TypedDict, total=False):
    data: Required[
        list[
            CreatorCampaignMetricsTotals
            | CreatorCampaignMetricsParticipant
            | CreatorCampaignMetricsPost
        ]
    ]
    pagination: Required[ListExternalPostsResponsePagination]
    meta: Required[GetCreatorCampaignMetricsResponseMeta]


class LaunchCreatorCampaignAdsBody(TypedDict, total=False):
    submissionIds: Required[list[str]]
    network: Required[Literal["meta", "tiktok"]]
    accountId: Required[str]
    adAccountId: Required[str]
    adSetId: str
    existingCampaignId: str
    dailyBudget: float
    identity: Required[Literal["brand", "creator"]]
    body: str
    headline: str
    callToAction: str
    linkUrl: str
    status: Literal["ACTIVE", "PAUSED"]


class ListPayoutLedgerEntriesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    campaignId: str
    participantId: str
    scopeType: str
    scopeId: str
    kind: Literal[
        "accrual",
        "approval",
        "hold_release",
        "adjustment",
        "settling",
        "settlement",
        "reversal",
        "topup",
        "transfer",
        "fee",
        "usage",
        "grant",
        "ad_spend",
        "ad_fee",
        "ad_spend_adjust",
    ]
    referenceType: str
    referenceId: str
    include: str


class ListPayoutLedgerEntriesResponse(TypedDict, total=False):
    data: Required[list[LedgerEntry]]
    pagination: Required[ListExternalPostsResponsePagination]


class GetPayoutBalancesQuery(TypedDict, total=False):
    scopeType: Required[str]
    scopeId: Required[str]
    currency: str


class ListPayoutPayablesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    campaignId: Required[str]
    include: str


class ListPayoutPayablesResponse(TypedDict, total=False):
    data: Required[list[CreatorPayable]]
    pagination: Required[ListExternalPostsResponsePagination]


class ListPayoutBatchesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    campaignId: str
    include: str


class ListPayoutBatchesResponse(TypedDict, total=False):
    data: Required[list[PayoutBatch]]
    pagination: Required[ListExternalPostsResponsePagination]


class CreatePayoutBatchBody(TypedDict, total=False):
    campaignId: Required[str]
    participantIds: list[str]
    excludeParticipantIds: list[str]
    paymentMethodId: str


class CreatePayoutBatchResponse(TypedDict, total=False):
    batch: Required[PayoutBatch]
    payment: Required[CardPayment]


class PreviewPayoutBatchBody(TypedDict, total=False):
    campaignId: Required[str]
    participantIds: list[str]
    excludeParticipantIds: list[str]


class ListBalanceTopUpsResponse(TypedDict, total=False):
    data: Required[list[BalanceTopUp]]
    pagination: Required[ListExternalPostsResponsePagination]


class CreateBalanceTopUpBody(TypedDict, total=False):
    amountCents: Required[int]
    method: Required[Literal["card", "bank_transfer"]]
    paymentMethodId: str


class CreateBalanceHostedTopUpBody(TypedDict, total=False):
    fundingKey: Required[str]
    amountCents: Required[int]
    expectedTotalCents: Required[int]


class PreviewBalanceTopUpBody(TypedDict, total=False):
    amountCents: Required[int]


class UpdateBalanceAutoRechargeBody(TypedDict, total=False):
    enabled: bool
    belowCents: int
    toCents: int
    monthlyLimitCents: int | None
    alertBelowCents: int | None
    consentWording: str


class CreateCreatorPortalLinkRecoveryBody(TypedDict, total=False):
    email: Required[str]
    campaignId: str


class JoinCreatorCampaignBody(TypedDict, total=False):
    displayName: str
    email: str


class StartCreatorPortalConnectionBody(TypedDict, total=False):
    platform: Required[str]
    windowUrl: str
    returnUrl: str


class CreateCreatorPortalSubmissionBody(TypedDict, total=False):
    url: Required[str]
    draftId: str


class UpdateCreatorPortalSubmissionBody(TypedDict, total=False):
    sparkAuthCode: Required[str | None]


class CreateCreatorPortalDraftUploadBody(TypedDict, total=False):
    filename: Required[str]
    contentType: Required[
        Literal[
            "video/mp4",
            "video/quicktime",
            "video/webm",
            "image/jpeg",
            "image/png",
            "image/webp",
        ]
    ]
    size: int


class CreateCreatorPortalDraftBody(TypedDict, total=False):
    mediaUrl: Required[str]
    mediaType: Required[Literal["video", "image"]]
    caption: str
    revisionOf: str


class CreateCreatorPortalSampleBodyShippingAddress(TypedDict, total=False):
    name: Required[str]
    line1: Required[str]
    line2: str
    city: Required[str]
    region: str
    postalCode: Required[str]
    country: Required[str]
    phone: str


class CreateCreatorPortalSampleBody(TypedDict, total=False):
    productId: Required[str]
    variantId: str
    shippingAddress: Required[CreateCreatorPortalSampleBodyShippingAddress]
    note: str


class ListCreatorPortalPayoutsResponse(TypedDict, total=False):
    data: Required[list[CreatorPortalPayoutEntry]]
    pagination: Required[ListExternalPostsResponsePagination]


class CreateCreatorPortalPayoutOnboardingBody(TypedDict, total=False):
    country: str
    returnUrl: str


class ListWebhooksResponse(TypedDict, total=False):
    data: Required[list[Webhook]]
    pagination: Required[PlatformQueryPagePagination]


class CreateWebhookBody(TypedDict, total=False):
    name: Required[str]
    url: Required[str]
    events: Required[
        list[
            Literal[
                "post.scheduled",
                "post.published",
                "post.failed",
                "post.partial",
                "post.cancelled",
                "post.platform.published",
                "post.platform.failed",
                "post.platform.deleted",
                "post.tiktok.url_resolved",
                "job.succeeded",
                "job.failed",
                "automation.run.completed",
                "automation.run.exited",
                "automation.run.failed",
                "automation.run.clicked",
                "ad_change.staged",
                "ad_change.confirmed",
                "ad_change.failed",
            ]
        ]
    ]
    isActive: bool
    customHeaders: dict[str, str]
    disabledResourceGroups: list[
        Literal[
            "publishing",
            "engagement",
            "messages",
            "contacts",
            "analytics",
            "ads",
            "telephony",
            "accounts",
            "billing",
            "webhooks",
            "commerce",
            "calendar",
            "files",
            "creator_campaigns",
            "money",
        ]
    ]
    profileIds: list[str]
    accountIds: list[str]


class UpdateWebhookBody(TypedDict, total=False):
    name: str
    url: str
    events: list[
        Literal[
            "post.scheduled",
            "post.published",
            "post.failed",
            "post.partial",
            "post.cancelled",
            "post.platform.published",
            "post.platform.failed",
            "post.platform.deleted",
            "post.tiktok.url_resolved",
            "job.succeeded",
            "job.failed",
            "automation.run.completed",
            "automation.run.exited",
            "automation.run.failed",
            "automation.run.clicked",
            "ad_change.staged",
            "ad_change.confirmed",
            "ad_change.failed",
        ]
    ]
    isActive: bool
    customHeaders: dict[str, str]
    disabledResourceGroups: list[
        Literal[
            "publishing",
            "engagement",
            "messages",
            "contacts",
            "analytics",
            "ads",
            "telephony",
            "accounts",
            "billing",
            "webhooks",
            "commerce",
            "calendar",
            "files",
            "creator_campaigns",
            "money",
        ]
    ]
    profileIds: list[str]
    accountIds: list[str]


class CreateWebhookTestBody(TypedDict, total=False):
    event: Literal[
        "post.scheduled",
        "post.pending_approval",
        "post.published",
        "post.failed",
        "post.partial",
        "post.cancelled",
        "post.recycled",
        "post.platform.published",
        "post.platform.failed",
        "post.platform.deleted",
        "post.tiktok.url_resolved",
        "post.external.created",
        "post.external.updated",
        "post.external.deleted",
        "account.connected",
        "account.disconnected",
        "account.permissions_changed",
        "account.rate_limited",
        "account.restricted",
        "account.recovered",
        "account.privacy_request",
        "account.ads.initial_sync_completed",
        "account.ads.sync_failed",
        "account.ads.sync_recovered",
        "calendar.event.created",
        "calendar.event.updated",
        "calendar.event.deleted",
        "file.created",
        "file.updated",
        "file.deleted",
        "file.picked",
        "email.sent",
        "email.opened",
        "email.link_clicked",
        "email.thread_replied",
        "email.send_failed",
        "email.bounced",
        "email.updated",
        "email.deleted",
        "contact.updated",
        "contact.deleted",
        "analytics.synced",
        "post.tracking_completed",
        "post.authenticity_changed",
        "message.received",
        "message.sent",
        "message.edited",
        "message.deleted",
        "message.delivered",
        "message.read",
        "message.played",
        "message.held",
        "message.failed",
        "reaction.received",
        "referral.received",
        "conversation.started",
        "conversation.control_changed",
        "contact.tag_added",
        "contact.tag_removed",
        "contact.field_changed",
        "sequence.enrolled",
        "sequence.exited",
        "workflow.run.started",
        "workflow.run.completed",
        "workflow.run.failed",
        "automation.check.completed",
        "automation.action.applied",
        "automation.action.failed",
        "automation.action.unknown",
        "automation.alert.opened",
        "automation.alert.escalated",
        "automation.alert.resolved",
        "support.run.completed",
        "support.run.failed",
        "call.received",
        "call.ended",
        "call.failed",
        "call.permission_request",
        "call.transcript_segment",
        "call.recording_ready",
        "comment.received",
        "mention.received",
        "review.new",
        "review.updated",
        "review.deleted",
        "review.restored",
        "ad.status_changed",
        "ad.created",
        "ad.updated",
        "ad.review.approved",
        "ad.review.rejected",
        "ad.delivery_issue",
        "campaign.created",
        "campaign.updated",
        "ad_set.created",
        "ad_set.updated",
        "campaign.budget.depleted",
        "ad_account.status_changed",
        "campaign.status_changed",
        "ad.video.processed",
        "ad_rule.triggered",
        "lead.received",
        "conversion.received",
        "tracking_site.ready",
        "managed_ads.application.submitted",
        "managed_ads.application.needs_info",
        "managed_ads.application.approved",
        "managed_ads.application.rejected",
        "managed_ads.account.opened",
        "managed_ads.account.ready",
        "managed_ads.account.paused",
        "managed_ads.account.resumed",
        "managed_ads.verification.action_needed",
        "managed_ads.verification.verified",
        "managed_ads.balance.low",
        "managed_ads.ad.review",
        "whatsapp.template.status_updated",
        "whatsapp.template.category_updated",
        "whatsapp.account.name_status_updated",
        "whatsapp.account.quality_updated",
        "whatsapp.account.status_updated",
        "whatsapp.account.alert_received",
        "whatsapp.contact.identity_changed",
        "whatsapp.number.activated",
        "whatsapp.number.declined",
        "whatsapp.number.action_required",
        "whatsapp.automatic_event",
        "whatsapp.number.verification_required",
        "whatsapp.number.suspended",
        "whatsapp.number.reactivated",
        "whatsapp.number.released",
        "whatsapp.number.kyc_submitted",
        "phone_number.stock_available",
        "sms.registration.action_required",
        "sms.registration.status_updated",
        "branded_calling.identity.status_updated",
        "branded_calling.identity.action_required",
        "branded_calling.number.status_updated",
        "rcs.agent.status_updated",
        "verification.approved",
        "verification.failed",
        "commerce.product.created",
        "commerce.product.updated",
        "commerce.product.deleted",
        "commerce.order.created",
        "commerce.order.updated",
        "commerce.order.refunded",
        "campaign_submission.received",
        "campaign_submission.flagged",
        "campaign_submission.pending_review",
        "campaign_submission.approved",
        "campaign_submission.rejected",
        "creator_campaign.budget_exhausted",
        "creator_campaign.closed",
        "campaign_payout.payable",
        "campaign_payout.settled",
        "campaign_payout.failed",
        "campaign_participant.joined",
        "campaign_participant.pending",
        "campaign_participant.approved",
        "campaign_participant.denied",
        "campaign_participant.suspended",
        "campaign_participant.removed",
        "campaign_draft.submitted",
        "campaign_draft.approved",
        "campaign_draft.revision_requested",
        "campaign_draft.rejected",
        "campaign_sample.requested",
        "campaign_sample.approved",
        "campaign_sample.shipped",
        "campaign_sample.declined",
        "balance.low",
        "balance.empty",
        "balance.charged",
        "billing.publishing_blocked",
        "billing.publishing_unblocked",
        "notification.sent",
        "api.changelog.published",
    ]


class ListTeamWebhookDeliveriesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    fromDate: str
    toDate: str
    status: Literal["success", "failed"]
    event: str
    eventId: str
    include: str
    webhookId: str


class ListTeamWebhookDeliveriesResponse(TypedDict, total=False):
    data: Required[list[TeamWebhookDelivery]]
    pagination: Required[PlatformQueryPagePagination]


class ListWebhookDeliveriesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    fromDate: str
    toDate: str
    status: Literal["success", "failed"]
    event: str
    eventId: str
    include: str


class ListWebhookDeliveriesResponseDataItem(TypedDict, total=False):
    id: Required[str]
    eventId: Required[str]
    event: Required[str]
    status: Required[str]
    statusCode: Required[float | None]
    url: Required[str]
    errorMessage: Required[str | None]
    attemptNumber: Required[float]
    responseTimeMs: Required[float | None]
    createdAt: Required[str]
    payload: JsonValue
    responseBody: str | None


class ListWebhookDeliveriesResponse(TypedDict, total=False):
    data: Required[list[ListWebhookDeliveriesResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class CreateWebhookRedeliveryResponse(TypedDict, total=False):
    deliveryId: Required[str]
    eventId: Required[str]


class GetWebhookDeliveryStatsResponseMeta(TypedDict, total=False):
    entity: Required[Literal["webhook-deliveries"]]
    days: Required[float]


class GetWebhookDeliveryStatsResponse(TypedDict, total=False):
    data: Required[list[WebhookDeliveryStats]]
    meta: Required[GetWebhookDeliveryStatsResponseMeta]


class GetWebhookDeliveryTimeseriesQuery(TypedDict, total=False):
    days: int
    bucketSeconds: int
    webhookId: str
    status: Literal["success", "failed"]
    event: str


class GetWebhookDeliveryTimeseriesResponseMeta(TypedDict, total=False):
    entity: Required[Literal["webhook-deliveries"]]
    days: Required[float]
    bucketSeconds: Required[float]


class GetWebhookDeliveryTimeseriesResponse(TypedDict, total=False):
    data: Required[list[WebhookDeliveryBucket]]
    meta: Required[GetWebhookDeliveryTimeseriesResponseMeta]


class GetWebhookDeliveryBreakdownQuery(TypedDict, total=False):
    days: int
    webhookId: str


class GetWebhookDeliveryBreakdownResponse(TypedDict, total=False):
    data: Required[WebhookDeliveryBreakdown]
    meta: Required[GetWebhookDeliveryStatsResponseMeta]


class ListLogsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    fromDate: str
    toDate: str
    type: Required[str]
    status: str
    excludeStatus: str
    platform: str
    excludePlatform: str
    accountId: str
    profileId: str
    apiKeyId: str
    errorMessage: str
    statusCode: int
    route: str
    includeReadReceipts: bool
    postId: str
    requestId: str
    search: str
    include: str


class ListLogsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    type: Required[
        Literal[
            "publishing",
            "connections",
            "messaging",
            "workflow_event",
            "api_request",
            "automation",
        ]
    ]
    createdAt: Required[str]
    status: Required[str | None]
    action: Required[str | None]
    eventType: Required[str | None]
    event: Required[str | None]
    platform: Required[str | None]
    accountId: Required[str | None]
    accountUsername: Required[str | None]
    profileId: Required[str | None]
    postId: Required[str | None]
    platformPostId: Required[str | None]
    platformPostUrl: Required[str | None]
    attemptNumber: Required[float | None]
    requestId: Required[str | None]
    apiKeyId: Required[str | None]
    method: Required[str | None]
    path: Required[str | None]
    pathPattern: Required[str | None]
    operationId: Required[str | None]
    endpoint: Required[str | None]
    contentPreview: Required[str | None]
    mediaCount: Required[float | None]
    userAgent: Required[str | None]
    ipAddress: Required[str | None]
    connectionMethod: Required[str | None]
    connectedUsername: Required[str | None]
    username: Required[str | None]
    statusCode: Required[float | None]
    durationMs: Required[float | None]
    errorCode: Required[str | None]
    errorMessage: Required[str | None]
    requestBody: str | None
    responseBody: str | None
    metadata: str | None


class ListLogsResponse(TypedDict, total=False):
    data: Required[list[ListLogsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class GetLogTimeseriesQuery(TypedDict, total=False):
    fromDate: str
    toDate: str
    bucketSeconds: int
    type: Required[str]
    status: str
    excludeStatus: str
    platform: str
    excludePlatform: str
    accountId: str
    profileId: str
    apiKeyId: str
    errorMessage: str
    statusCode: int
    route: str
    includeReadReceipts: bool


class GetLogTimeseriesResponseMeta(TypedDict, total=False):
    entity: Required[Literal["logs"]]
    fromDate: Required[str]
    toDate: Required[str]
    bucketSeconds: Required[float]


class GetLogTimeseriesResponse(TypedDict, total=False):
    data: Required[list[LogBucket]]
    meta: Required[GetLogTimeseriesResponseMeta]


class GetLogBreakdownQuery(TypedDict, total=False):
    fromDate: str
    toDate: str
    type: Required[str]
    search: str
    includeReadReceipts: bool


class GetLogBreakdownResponseMeta(TypedDict, total=False):
    entity: Required[Literal["logs"]]
    fromDate: Required[str]
    toDate: Required[str]


class GetLogBreakdownResponse(TypedDict, total=False):
    data: Required[LogBreakdown]
    meta: Required[GetLogBreakdownResponseMeta]


class ListTeamMembersResponse(TypedDict, total=False):
    data: Required[list[TeamMember]]
    pagination: Required[PlatformQueryPagePagination]


class CreateTeamInvitationsBody(TypedDict, total=False):
    scope: Required[Literal["all", "profiles"]]
    profileIds: list[str]
    role: Literal["admin", "member", "billing_admin", "viewer", "approver"]
    disabledResourceGroups: list[
        Literal[
            "publishing",
            "engagement",
            "messages",
            "contacts",
            "analytics",
            "ads",
            "telephony",
            "accounts",
            "billing",
            "webhooks",
            "commerce",
            "calendar",
            "files",
            "creator_campaigns",
            "money",
        ]
    ]
    emails: list[str]


class ListTeamAuditLogResponse(TypedDict, total=False):
    data: Required[list[TeamAuditEntry]]
    pagination: Required[PlatformQueryPagePagination]


class ListApiKeysQuery(TypedDict, total=False):
    limit: int
    cursor: str
    userId: str


class ListApiKeysResponse(TypedDict, total=False):
    data: Required[list[ApiKey]]
    pagination: Required[PlatformQueryPagePagination]


class CreateApiKeyBody(TypedDict, total=False):
    name: Required[str]
    expiresIn: int
    scope: Literal["full", "profiles"]
    profileIds: list[str]
    permission: Literal["read-write", "read"]
    disabledResourceGroups: list[
        Literal[
            "publishing",
            "engagement",
            "messages",
            "contacts",
            "analytics",
            "ads",
            "telephony",
            "accounts",
            "billing",
            "webhooks",
            "commerce",
            "calendar",
            "files",
            "creator_campaigns",
            "money",
        ]
    ]
    workspaceId: str


class GetCallUsageQuery(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]
    number: str
    profileId: str
    channel: Literal["whatsapp", "pstn"]
    groupBy: Literal["day", "number", "channel", "profile"]


class GetMessageUsageQuery(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]
    number: str
    profileId: str
    groupBy: Literal["day", "number", "profile"]


class ListBillingInvoicesResponse(TypedDict, total=False):
    data: Required[list[BillingInvoice]]
    pagination: Required[PlatformQueryPagePagination]


class CreateFeedbackBodyAgent(TypedDict, total=False):
    name: str
    model: str


class CreateFeedbackBody(TypedDict, total=False):
    type: Required[Literal["bug", "missing_feature", "docs", "other"]]
    summary: Required[str]
    details: str
    endpoint: str
    requestId: str
    expected: str
    actual: str
    agent: CreateFeedbackBodyAgent


class ListConnectedAppsResponse(TypedDict, total=False):
    data: Required[list[ConnectedApp]]


class ListSupportRunsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    threadId: Required[str]


class ListSupportRunsResponse(TypedDict, total=False):
    data: Required[list[SupportRun]]
    pagination: Required[PlatformQueryPagePagination]


class CreateSupportRunBodyContext(TypedDict, total=False):
    postId: str
    accountId: str
    profileId: str
    requestId: str


class CreateSupportRunBody(TypedDict, total=False):
    message: Required[str]
    threadId: str
    context: CreateSupportRunBodyContext
    maxCostUsd: float


CreateVerificationBody = TypedDict(
    "CreateVerificationBody",
    {
        "channel": 'Required[Literal["sms", "whatsapp"]]',
        "to": "Required[str]",
        "from": "str",
        "brandName": "str",
        "codeLength": "int",
        "ttlMinutes": "int",
    },
    total=False,
)


class ListWorkspacesResponse(TypedDict, total=False):
    data: Required[list[Workspace]]
    pagination: Required[PlatformQueryPagePagination]


class DeleteWorkspaceQuery(TypedDict, total=False):
    moveBalanceTo: str
    forfeitBalance: bool


class CreateWorkspaceApiKeyBody(TypedDict, total=False):
    name: Required[str]
    permission: Literal["read-write", "read"]
    expiresIn: int
    disabledResourceGroups: list[
        Literal[
            "publishing",
            "engagement",
            "messages",
            "contacts",
            "analytics",
            "ads",
            "telephony",
            "accounts",
            "billing",
            "webhooks",
            "commerce",
            "calendar",
            "files",
            "creator_campaigns",
            "money",
        ]
    ]


class ListPostsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    status: Literal[
        "draft",
        "pending_approval",
        "scheduled",
        "publishing",
        "published",
        "partial",
        "failed",
        "cancelled",
    ]
    profileId: str
    accountId: str
    fromDate: str
    toDate: str
    externalId: str
    sort: Literal["scheduled-desc", "scheduled-asc", "created-desc", "created-asc"]
    include: str


class ListPostsResponse(TypedDict, total=False):
    data: Required[list[Post]]
    pagination: Required[ListExternalPostsResponsePagination]


class CreatePostBody(TypedDict, total=False):
    content: str
    title: str
    mediaItems: list[MediaItem]
    platforms: list[
        TiktokDestination
        | InstagramDestination
        | FacebookDestination
        | YoutubeDestination
        | LinkedinDestination
        | TwitterDestination
        | ThreadsDestination
        | PinterestDestination
        | BlueskyDestination
        | GooglebusinessDestination
        | TelegramDestination
        | SnapchatDestination
        | WhatsappDestination
        | DiscordDestination
        | SlackDestination
    ]
    scheduledFor: str
    publishNow: bool
    isDraft: bool
    requiresApproval: bool
    timezone: str
    visibility: Literal["public", "private", "unlisted"]
    tags: list[str]
    hashtags: list[str]
    mentions: list[str]
    metadata: dict[str, JsonValue]
    recycling: PostRecyclingUpdate
    queuedFromProfile: str
    queueId: str
    profileId: str
    externalId: str


class UpdatePostBody(TypedDict, total=False):
    content: str | None
    title: str
    mediaItems: list[MediaItem]
    platforms: list[
        TiktokDestination
        | InstagramDestination
        | FacebookDestination
        | YoutubeDestination
        | LinkedinDestination
        | TwitterDestination
        | ThreadsDestination
        | PinterestDestination
        | BlueskyDestination
        | GooglebusinessDestination
        | TelegramDestination
        | SnapchatDestination
        | WhatsappDestination
        | DiscordDestination
        | SlackDestination
    ]
    scheduledFor: str | None
    publishNow: bool
    isDraft: bool
    requiresApproval: bool
    timezone: str
    visibility: Literal["public", "private", "unlisted"]
    tags: list[str]
    hashtags: list[str]
    mentions: list[str]
    metadata: dict[str, JsonValue]
    queuedFromProfile: str | None
    queueId: str | None
    recycling: PostRecyclingUpdate
    externalId: str | None


class CreatePostPinBody(TypedDict, total=False):
    platform: Required[Literal["facebook"]]
    accountId: str


class DeletePostPinQuery(TypedDict, total=False):
    platform: Required[Literal["facebook"]]
    accountId: str


class UpdatePostCommentSettingsBody(TypedDict, total=False):
    platform: Required[Literal["instagram"]]
    accountId: str
    enabled: Required[bool]


class CreatePostReviewBody(TypedDict, total=False):
    decision: Required[Literal["approve", "reject"]]
    comment: str


class CreatePostRetryBodyPlatformsItem(TypedDict, total=False):
    platform: Required[str]
    accountId: str


class CreatePostRetryBody(TypedDict, total=False):
    platforms: list[CreatePostRetryBodyPlatformsItem]


class CreatePostPlatformDeletionBody(TypedDict, total=False):
    platform: Required[
        Literal[
            "tiktok",
            "instagram",
            "facebook",
            "youtube",
            "linkedin",
            "twitter",
            "threads",
            "pinterest",
            "bluesky",
            "googlebusiness",
            "telegram",
            "snapchat",
            "whatsapp",
            "discord",
            "slack",
        ]
    ]
    accountId: str


class ValidatePostJobBody(TypedDict, total=False):
    csv: Required[str]


class CreateMediaUploadBody(TypedDict, total=False):
    filename: Required[str]
    contentType: Required[
        Literal[
            "image/jpeg",
            "image/jpg",
            "image/png",
            "image/webp",
            "image/gif",
            "video/mp4",
            "video/mpeg",
            "video/quicktime",
            "video/avi",
            "video/x-msvideo",
            "video/webm",
            "video/x-m4v",
            "application/pdf",
            "audio/mpeg",
            "audio/mp4",
            "audio/aac",
            "audio/ogg",
            "audio/wav",
            "audio/webm",
            "audio/x-m4a",
            "application/x-subrip",
            "text/vtt",
        ]
    ]
    size: float


class CreateMediaPreparationBody(TypedDict, total=False):
    url: Required[str]
    target: Required[
        Literal[
            "instagram",
            "instagram_story",
            "facebook",
            "facebook_reel",
            "facebook_story",
            "threads",
            "tiktok",
            "linkedin",
            "twitter",
            "bluesky",
            "pinterest",
            "reddit",
            "snapchat",
            "telegram",
            "googlebusiness",
            "youtube_thumbnail",
        ]
    ]


class ListProfilesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    name: str
    externalId: str
    includeOverLimit: bool
    include: str


class ListProfilesResponse(TypedDict, total=False):
    data: Required[list[ListedProfile]]
    pagination: Required[PlatformQueryPagePagination]


class CreateProfileBody(TypedDict, total=False):
    name: Required[str]
    description: str
    color: str
    timezone: str
    externalId: str
    contentRetention: Literal["standard", "none"]
    maxOutboundCallsPerHour: int | None
    maxDailyCallSpendUsd: float | None
    maxForwardedMinutesPerDay: int | None


class UpdateProfileBody(TypedDict, total=False):
    name: str
    description: str | None
    color: str | None
    timezone: str | None
    externalId: str | None
    isDefault: bool
    contentRetention: Literal["standard", "none"]
    maxOutboundCallsPerHour: int | None
    maxDailyCallSpendUsd: float | None
    maxForwardedMinutesPerDay: int | None


class ListQueuesResponse(TypedDict, total=False):
    data: Required[list[Queue]]
    pagination: Required[PlatformQueryPagePagination]


class CreateQueueBodySlotsItem(TypedDict, total=False):
    dayOfWeek: Required[int]
    time: Required[str]


class CreateQueueBody(TypedDict, total=False):
    name: Required[str]
    description: str | None
    timezone: Required[str]
    slots: Required[list[CreateQueueBodySlotsItem]]
    active: bool


class UpdateQueueBody(TypedDict, total=False):
    name: str
    description: str | None
    timezone: str
    slots: list[CreateQueueBodySlotsItem]
    active: bool
    isDefault: Literal[True]


class ListQueueSlotsQuery(TypedDict, total=False):
    count: int


ListTrackingEventsQuery = TypedDict(
    "ListTrackingEventsQuery",
    {
        "limit": "int",
        "cursor": "str",
        "profileId": "str",
        "from": "str",
        "to": "str",
        "eventName": "str",
        "source": 'Literal["api", "relay", "hubspot", "meta_leads", "google_leads", "linkedin_leads", "tiktok_leads", "shopify", "woocommerce", "stripe", "web", "salesforce", "postback", "form_leads", "gohighlevel", "paddle", "whop", "chargebee", "agentic_order", "agent_conversation"]',
        "platform": "str",
        "deliveryStatus": 'Literal["sent", "failed"]',
        "fromAd": "bool",
        "campaignId": "str",
    },
    total=False,
)


class ListTrackingEventsResponseDataItemUtm(TypedDict, total=False):
    source: Required[str | None]
    medium: Required[str | None]
    campaign: Required[str | None]
    content: Required[str | None]


class ListTrackingEventsResponseDataItemClickIds(TypedDict, total=False):
    gclid: Required[str | None]
    fbc: Required[str | None]


class ListTrackingEventsResponseDataItemAdOption1Option1(TypedDict, total=False):
    platform: Required[Literal["googleads"]]
    customerId: Required[str]
    campaignId: Required[str | None]
    adGroupId: Required[str | None]
    adId: Required[str | None]


class ListTrackingEventsResponseDataItemAdOption1Option2(TypedDict, total=False):
    platform: Required[Literal["metaads"]]
    adId: Required[str]
    campaignId: Required[str | None]
    adSetId: Required[str | None]


class ListTrackingEventsResponseDataItemCampaignOption1(TypedDict, total=False):
    via: Required[Literal["google_click", "zernio_tag", "matched", "utm"]]
    id: Required[str | None]
    name: Required[str | None]
    adGroupName: Required[str | None]
    adName: Required[str | None]


class ListTrackingEventsResponseDataItemDeliveriesItem(TypedDict, total=False):
    platform: Required[str]
    status: Required[str]
    eventNameSent: Required[str | None]


class ListTrackingEventsResponseDataItem(TypedDict, total=False):
    eventId: Required[str]
    profileId: Required[str]
    source: Required[str]
    eventName: Required[str]
    eventTime: Required[str]
    receivedAt: Required[str]
    actionSource: Required[str | None]
    value: Required[float | None]
    currency: Required[str | None]
    sourceUrl: Required[str | None]
    utm: Required[ListTrackingEventsResponseDataItemUtm]
    zrn: Required[str | None]
    clickIds: Required[ListTrackingEventsResponseDataItemClickIds]
    destinationsSent: Required[int]
    hasEmail: Required[bool]
    hasPhone: Required[bool]
    hasExternalId: Required[bool]
    ad: Required[
        ListTrackingEventsResponseDataItemAdOption1Option1
        | ListTrackingEventsResponseDataItemAdOption1Option2
        | None
    ]
    campaign: Required[ListTrackingEventsResponseDataItemCampaignOption1 | None]
    counted: Required[bool]
    pairedEventId: Required[str | None]
    deliveries: Required[list[ListTrackingEventsResponseDataItemDeliveriesItem]]


class ListTrackingEventsResponse(TypedDict, total=False):
    data: Required[list[ListTrackingEventsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class CreateTrackingEventsBodyEventsItemUserClickIds(TypedDict, total=False):
    fbc: str
    fbp: str
    gclid: str
    gbraid: str
    wbraid: str
    ttclid: str
    ttp: str
    twclid: str
    msclkid: str
    oppref: str
    li_fat_id: str
    epik: str
    rdt_cid: str
    rdt_uuid: str
    aleid: str
    alart: str
    zcid: str
    axwrt: str
    sccid: str
    scid: str
    tblci: str
    ob_click_id: str
    qclid: str
    ndclid: str
    irclickid: str
    awc: str
    dclid: str
    tdid: str
    adct: str
    adroll_fpc: str
    uid2: str
    uid2Token: str


class CreateTrackingEventsBodyEventsItemUser(TypedDict, total=False):
    email: str
    phone: str
    firstName: str
    lastName: str
    externalId: str
    ipAddress: str
    userAgent: str
    country: str
    city: str
    state: str
    zip: str
    dob: str
    gender: str
    leadId: str
    clickIds: CreateTrackingEventsBodyEventsItemUserClickIds
    gaClientId: str
    visitorId: str
    orderId: str


class CreateTrackingEventsBodyEventsItemConsent(TypedDict, total=False):
    adStorage: Literal["GRANTED", "DENIED"]
    adUserData: Literal["GRANTED", "DENIED"]
    adPersonalization: Literal["GRANTED", "DENIED"]
    analyticsStorage: Literal["GRANTED", "DENIED"]


class CreateTrackingEventsBodyEventsItemAgent(TypedDict, total=False):
    name: Required[
        Literal[
            "chatgpt",
            "claude",
            "perplexity",
            "gemini",
            "copilot",
            "meta_ai",
            "grok",
            "deepseek",
            "other",
        ]
    ]
    vendor: str
    protocol: Literal[
        "acp",
        "ucp",
        "shopify_agentic",
        "copilot_checkout",
        "perplexity_buy",
        "mcp",
        "business_agent",
        "browser",
    ]
    involvement: Literal["executed", "referred"]
    verified: bool
    verificationMethod: Literal["web_bot_auth", "visa_tap", "user_agent", "declared"]
    sessionId: str
    runId: str


class CreateTrackingEventsBodyEventsItemItemsItem(TypedDict, total=False):
    id: str
    name: str
    price: float
    quantity: int
    category: str


class CreateTrackingEventsBodyEventsItemMessaging(TypedDict, total=False):
    channel: Required[Literal["whatsapp", "messenger", "instagram_direct"]]
    wabaId: str
    pageId: str
    pageScopedUserId: str
    instagramScopedUserId: str
    instagramBusinessAccountId: str
    ctwaClid: str


class CreateTrackingEventsBodyEventsItem(TypedDict, total=False):
    eventName: Required[str]
    eventTime: Required[float]
    eventId: Required[str]
    user: Required[CreateTrackingEventsBodyEventsItemUser]
    consent: CreateTrackingEventsBodyEventsItemConsent
    agent: CreateTrackingEventsBodyEventsItemAgent
    value: float
    currency: str
    sourceUrl: str
    campaign: DiscordPlatformOptionsPollAnswersItemPollMediaEmoji
    items: list[CreateTrackingEventsBodyEventsItemItemsItem]
    actionSource: Literal[
        "web",
        "app",
        "offline",
        "crm",
        "phone_call",
        "system_generated",
        "business_messaging",
    ]
    messaging: CreateTrackingEventsBodyEventsItemMessaging
    platformData: dict[str, JsonValue]


class CreateTrackingEventsBodyDestinationsItem(TypedDict, total=False):
    accountId: Required[str]
    destinationId: Required[str]


class CreateTrackingEventsBody(TypedDict, total=False):
    profileId: Required[str]
    events: Required[list[CreateTrackingEventsBodyEventsItem]]
    destinations: list[CreateTrackingEventsBodyDestinationsItem]
    consent: CreateTrackingEventsBodyEventsItemConsent
    testCode: str
    mode: Literal["sync"]


class CreateTrackingEventsResponseDestinationsItemSkippedItem(TypedDict, total=False):
    eventIndex: Required[int]
    eventId: Required[str]
    code: str
    message: str


class CreateTrackingEventsResponseDestinationsItemProcessingRequestsItem(
    TypedDict, total=False
):
    requestId: Required[str]
    eventIds: Required[list[str]]


class CreateTrackingEventsResponseDestinationsItem(TypedDict, total=False):
    accountId: Required[str]
    destinationId: Required[str]
    platform: str
    eventsSent: Required[int]
    eventsFailed: Required[int]
    failures: Required[list[ConversionsSendJobResultOption1FailuresItem]]
    error: str
    traceId: str
    platformMessages: list[str]
    retrying: bool
    retryingEventIds: list[str]
    eventsDropped: Required[int]
    drops: Required[list[ConversionsSendJobResultOption1DropsItem]]
    eventsSkipped: Required[int]
    skipped: Required[list[CreateTrackingEventsResponseDestinationsItemSkippedItem]]
    processingRequests: list[
        CreateTrackingEventsResponseDestinationsItemProcessingRequestsItem
    ]


class CreateTrackingEventsResponse(TypedDict, total=False):
    eventsReceived: Required[int]
    stored: Required[bool]
    destinations: Required[list[CreateTrackingEventsResponseDestinationsItem]]
    queuedDestinations: Required[int]
    testCode: Required[str | None]
    warnings: list[ConnectionErrorOption1]


class GetTrackingEventQuery(TypedDict, total=False):
    profileId: Required[str]


class GetTrackingEventResponseEvent(TypedDict, total=False):
    eventId: Required[str]
    profileId: Required[str]
    source: Required[str]
    eventName: Required[str]
    eventTime: Required[str]
    receivedAt: Required[str]
    actionSource: Required[str | None]
    value: Required[float | None]
    currency: Required[str | None]
    sourceUrl: Required[str | None]
    utm: Required[ListTrackingEventsResponseDataItemUtm]
    zrn: Required[str | None]
    clickIds: Required[ListTrackingEventsResponseDataItemClickIds]
    destinationsSent: Required[int]
    hasEmail: Required[bool]
    hasPhone: Required[bool]
    hasExternalId: Required[bool]
    ad: Required[
        ListTrackingEventsResponseDataItemAdOption1Option1
        | ListTrackingEventsResponseDataItemAdOption1Option2
        | None
    ]
    campaign: Required[ListTrackingEventsResponseDataItemCampaignOption1 | None]
    counted: Required[bool]
    pairedEventId: Required[str | None]


class GetTrackingEventResponseDeliveriesItem(TypedDict, total=False):
    accountId: Required[str]
    destinationId: Required[str]
    platform: Required[str | None]
    status: Required[
        Literal["sent", "failed", "retrying", "dropped", "skipped_duplicate"]
    ]
    attempt: Required[int]
    error: Required[str | None]
    errorCode: Required[str | None]
    sentAt: Required[str]
    valueSent: Required[float | None]
    currencySent: Required[str | None]
    eventNameSent: Required[str | None]


class GetTrackingEventResponseTouchesItem(TypedDict, total=False):
    at: Required[str]
    kind: Required[str]
    platform: Required[str | None]
    adAccountId: Required[str | None]
    campaignId: Required[str | None]
    campaignName: Required[str | None]
    credit: Required[dict[str, float]]
    detail: Required[dict[str, JsonValue]]


class GetTrackingEventResponseAfterItem(TypedDict, total=False):
    eventId: Required[str]
    eventName: Required[str]
    source: Required[str]
    eventTime: Required[str]
    value: Required[float | None]
    currency: Required[str | None]


class GetTrackingEventResponse(TypedDict, total=False):
    event: Required[GetTrackingEventResponseEvent]
    deliveries: Required[list[GetTrackingEventResponseDeliveriesItem]]
    touches: Required[list[GetTrackingEventResponseTouchesItem]]
    after: Required[list[GetTrackingEventResponseAfterItem]]


class UpdateTrackingEventBody(TypedDict, total=False):
    profileId: Required[str]
    value: Required[float]
    currency: str


class UpdateTrackingEventResponseDestinationsItem(TypedDict, total=False):
    accountId: Required[str]
    destinationId: Required[str]
    platform: Required[str | None]
    status: Required[Literal["corrected", "not_supported", "failed"]]
    error: Required[str | None]


class UpdateTrackingEventResponse(TypedDict, total=False):
    eventId: Required[str]
    destinations: Required[list[UpdateTrackingEventResponseDestinationsItem]]
    value: Required[float]


class DeleteTrackingEventResponse(TypedDict, total=False):
    eventId: Required[str]
    destinations: Required[list[UpdateTrackingEventResponseDestinationsItem]]


class CreateTrackingAgenticOrderBodyOption1Agent(TypedDict, total=False):
    name: Required[
        Literal[
            "chatgpt",
            "claude",
            "perplexity",
            "gemini",
            "copilot",
            "meta_ai",
            "grok",
            "deepseek",
            "other",
        ]
    ]
    vendor: str
    protocol: Literal[
        "acp",
        "ucp",
        "shopify_agentic",
        "copilot_checkout",
        "perplexity_buy",
        "mcp",
        "business_agent",
        "browser",
    ]
    sessionId: str
    runId: str


class CreateTrackingAgenticOrderBodyOption1Buyer(TypedDict, total=False):
    email: str
    phone: str
    firstName: str
    lastName: str


class CreateTrackingAgenticOrderBodyOption1(TypedDict, total=False):
    profileId: Required[str]
    consent: CreateTrackingEventsBodyEventsItemConsent
    format: Required[Literal["ucp"]]
    payload: Required[dict[str, JsonValue]]
    agent: CreateTrackingAgenticOrderBodyOption1Agent
    buyer: CreateTrackingAgenticOrderBodyOption1Buyer


class CreateTrackingAgenticOrderBodyOption2(TypedDict, total=False):
    profileId: Required[str]
    consent: CreateTrackingEventsBodyEventsItemConsent
    format: Required[Literal["acp"]]
    payload: Required[dict[str, JsonValue]]
    agent: CreateTrackingAgenticOrderBodyOption1Agent
    buyer: CreateTrackingAgenticOrderBodyOption1Buyer
    currency: str


class CreateTrackingAgenticOrderBodyOption3(TypedDict, total=False):
    profileId: Required[str]
    consent: CreateTrackingEventsBodyEventsItemConsent
    format: Required[Literal["order"]]
    order: Required[AgenticOrder]
    agent: Required[CreateTrackingAgenticOrderBodyOption1Agent]


class ListForwardingRulesQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: Required[str]


class ListForwardingRulesResponse(TypedDict, total=False):
    data: Required[list[ForwardingRule]]
    pagination: Required[PlatformQueryPagePagination]


class CreateForwardingRuleBodyValueOverrideOption2(TypedDict, total=False):
    mode: Required[Literal["fixed"]]
    amount: Required[float]


class CreateForwardingRuleBody(TypedDict, total=False):
    profileId: Required[str]
    accountId: Required[str]
    destinationId: Required[str]
    eventNames: list[str]
    sources: list[
        Literal[
            "api",
            "relay",
            "hubspot",
            "meta_leads",
            "google_leads",
            "linkedin_leads",
            "tiktok_leads",
            "shopify",
            "woocommerce",
            "stripe",
            "web",
            "salesforce",
            "postback",
            "form_leads",
            "gohighlevel",
            "paddle",
            "whop",
            "chargebee",
            "agentic_order",
            "agent_conversation",
        ]
    ]
    eventNameMap: dict[str, str]
    valueOverride: (
        TrackingAdAccountRulesItemEventValuesOption1ValueOption1
        | CreateForwardingRuleBodyValueOverrideOption2
        | TrackingAdAccountRulesItemEventValuesOption1ValueOption3
    )
    valueCondition: ForwardingRuleValueConditionOption1
    eventValues: dict[
        str,
        TrackingAdAccountRulesItemEventValuesOption1ValueOption1
        | TrackingAdAccountRulesItemEventValuesOption1ValueOption2
        | TrackingAdAccountRulesItemEventValuesOption1ValueOption3,
    ]
    agentPolicy: Literal["send", "rename", "only", "exclude"]
    agentEventName: str
    apiSecret: str


class UpdateForwardingRuleBody(TypedDict, total=False):
    apiSecret: str
    eventNameMap: dict[str, str] | None
    valueOverride: (
        TrackingAdAccountRulesItemEventValuesOption1ValueOption1
        | CreateForwardingRuleBodyValueOverrideOption2
        | TrackingAdAccountRulesItemEventValuesOption1ValueOption3
    )
    valueCondition: ForwardingRuleValueConditionOption1 | None
    eventValues: (
        dict[
            str,
            TrackingAdAccountRulesItemEventValuesOption1ValueOption1
            | TrackingAdAccountRulesItemEventValuesOption1ValueOption2
            | TrackingAdAccountRulesItemEventValuesOption1ValueOption3,
        ]
        | None
    )
    agentPolicy: Literal["send", "rename", "only", "exclude"] | None
    agentEventName: str | None


class ListTrackingSitesResponse(TypedDict, total=False):
    data: Required[list[TrackingSite]]
    pagination: Required[PlatformQueryPagePagination]


class CreateTrackingSiteBodyOption1(TypedDict, total=False):
    profileId: Required[str]
    storeAccountId: Required[str]
    url: str
    tagManagerContainer: str


class CreateTrackingSiteBodyOption2(TypedDict, total=False):
    profileId: Required[str]
    url: Required[str]


class UpdateTrackingSiteBody(TypedDict, total=False):
    name: str
    domains: list[str]
    consentMode: Literal["eu_opt_in", "opt_in", "opt_out"]
    destinationsMode: Literal["auto", "manual"]
    conversionValue: Literal["revenue", "profit"]
    customHostname: str | None
    proxyPath: str | None
    customEvents: list[TrackingSiteCustomEventsItem] | None
    captureLeads: bool
    captureWidgets: bool
    googleTagIds: list[str] | None
    pixels: list[TrackingSitePixelsItem] | None
    consentModeBridge: bool
    linksOnly: bool


class ListTrackingSiteRecentHitsResponse(TypedDict, total=False):
    data: Required[list[TrackingSiteHit]]


class CreateTrackingSiteCheckBody(TypedDict, total=False):
    kind: Required[Literal["proxy", "tag", "hostname"]]


class CreateTrackingSiteTagManagerInstallBody(TypedDict, total=False):
    storeAccountId: Required[str]
    tagManagerContainer: Required[str]


class CreateTrackingSiteInstallEmailBody(TypedDict, total=False):
    to: Required[str]
    platform: Literal[
        "shopify",
        "wix",
        "webflow",
        "squarespace",
        "framer",
        "highlevel",
        "nextjs",
        "wordpress",
        "lovable",
        "vite",
    ]


class ListTrackingSiteSeenEventsResponse(TypedDict, total=False):
    data: Required[list[TrackingSiteSeenEvent]]


class ListTrackingSiteAdClicksResponse(TypedDict, total=False):
    data: Required[list[TrackingSiteAdClicks]]


class ListTrackingAdAccountsResponse(TypedDict, total=False):
    data: Required[list[TrackingAdAccount]]


class CreateTrackingAdAccountLinkBody(TypedDict, total=False):
    profileId: Required[str]
    accountId: Required[str]
    adAccountId: Required[str | None]
    destinationId: str
    replaceRuleId: str
    eventNames: list[str] | None
    sources: (
        list[
            Literal[
                "api",
                "relay",
                "hubspot",
                "meta_leads",
                "google_leads",
                "linkedin_leads",
                "tiktok_leads",
                "shopify",
                "woocommerce",
                "stripe",
                "web",
                "salesforce",
                "postback",
                "form_leads",
                "gohighlevel",
                "paddle",
                "whop",
                "chargebee",
                "agentic_order",
                "agent_conversation",
            ]
        ]
        | None
    )
    siteIds: list[str] | None
    webEventNames: list[str] | None
    eventValues: (
        dict[
            str,
            TrackingAdAccountRulesItemEventValuesOption1ValueOption1
            | TrackingAdAccountRulesItemEventValuesOption1ValueOption2
            | TrackingAdAccountRulesItemEventValuesOption1ValueOption3,
        ]
        | None
    )
    agentPolicy: Literal["send", "rename", "only", "exclude"]
    agentEventName: str | None
    newDestination: bool


class ListTrackingTagManagerContainersQuery(TypedDict, total=False):
    profileId: Required[str]
    accountId: Required[str]


class ListTrackingTagManagerContainersResponse(TypedDict, total=False):
    data: Required[list[TagManagerContainer]]


class ListTrackingLinksQuery(TypedDict, total=False):
    limit: int
    cursor: str
    profileId: str
    siteId: str


class ListTrackingLinksResponse(TypedDict, total=False):
    data: Required[list[TrackingLink]]
    pagination: Required[PlatformQueryPagePagination]


class CreateTrackingLinkBodyDestinationsItem(TypedDict, total=False):
    url: Required[str]
    weight: Required[int]


class CreateTrackingLinkBody(TypedDict, total=False):
    siteId: Required[str]
    name: Required[str]
    destinations: Required[list[CreateTrackingLinkBodyDestinationsItem]]
    campaign: TrackingLinkCampaignOption1


class UpdateTrackingLinkBody(TypedDict, total=False):
    name: str
    destinations: list[CreateTrackingLinkBodyDestinationsItem]
    campaign: TrackingLinkCampaignOption1 | None
    status: Literal["active", "paused"]


class GetTrackingLinkStatsQuery(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]


class ListConversionsResponseDataItem(TypedDict, total=False):
    eventId: Required[str]
    eventName: Required[str]
    status: Required[
        Literal["sent", "failed", "retrying", "dropped", "skipped_duplicate"]
    ]
    errorCode: Required[str | None]
    error: Required[str | None]
    platform: Required[str]
    destinationId: Required[str]
    source: Required[str]
    attempt: Required[int]
    sentAt: Required[str]
    valueSent: Required[float | None]
    currencySent: Required[str | None]


class ListConversionsResponse(TypedDict, total=False):
    data: Required[list[ListConversionsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class CreateConversionsBodyEventsItemOption2(TypedDict, total=False):
    eventName: Required[
        Literal[
            "LeadSubmitted",
            "Purchase",
            "AddToCart",
            "InitiateCheckout",
            "ViewContent",
            "QualifiedLead",
            "OrderCreated",
            "OrderCanceled",
            "OrderReturned",
        ]
    ]
    eventTime: float
    eventId: Required[str]
    conversationId: str
    phoneE164: str
    pageId: str
    value: float
    currency: str
    contentIds: list[str]
    email: str
    externalId: str


class CreateConversionsBody(TypedDict, total=False):
    accountId: Required[str]
    destinationId: str
    events: Required[
        list[
            CreateTrackingEventsBodyEventsItem | CreateConversionsBodyEventsItemOption2
        ]
    ]
    testCode: str
    consent: CreateTrackingEventsBodyEventsItemConsent


class CreateConversionAdjustmentsBodyAdjustmentsItemUser(TypedDict, total=False):
    email: str
    phone: str


class CreateConversionAdjustmentsBodyAdjustmentsItem(TypedDict, total=False):
    adjustmentType: Required[Literal["RETRACTION", "RESTATEMENT", "ENHANCEMENT"]]
    adjustmentTime: Required[float]
    orderId: str
    gclid: str
    conversionTime: float
    msclkid: str
    restatementValue: float
    currency: str
    userAgent: str
    user: CreateConversionAdjustmentsBodyAdjustmentsItemUser


class CreateConversionAdjustmentsBody(TypedDict, total=False):
    accountId: Required[str]
    destinationId: Required[str]
    adjustments: Required[list[CreateConversionAdjustmentsBodyAdjustmentsItem]]


class CreateConversionAdjustmentsResponseFailuresItem(TypedDict, total=False):
    adjustmentIndex: Required[float]
    message: Required[str]
    code: str | float


class CreateConversionAdjustmentsResponse(TypedDict, total=False):
    platform: Required[str]
    adjustmentsReceived: Required[float]
    adjustmentsFailed: Required[float]
    failures: list[CreateConversionAdjustmentsResponseFailuresItem]
    traceId: str


class ListTrackingDestinationsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    adAccountId: str
    accountId: str
    connectionId: str


class ListTrackingDestinationsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    type: Required[str | None]
    status: Required[Literal["active", "inactive"] | None]
    platform: Required[str]
    adAccountId: Required[str | None]
    platformAdAccountId: Required[str | None]


class ListTrackingDestinationsResponse(TypedDict, total=False):
    data: Required[list[ListTrackingDestinationsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class CreateTrackingDestinationBodyValue(TypedDict, total=False):
    currencyCode: Required[str]
    amount: Required[str]


class CreateTrackingDestinationBody(TypedDict, total=False):
    adAccountId: str
    connectionId: str
    accountId: str
    name: str
    type: str
    attributionType: Literal["LAST_TOUCH_BY_CAMPAIGN", "LAST_TOUCH_BY_CONVERSION"]
    postClickAttributionWindowSize: (
        Literal[1] | Literal[7] | Literal[30] | Literal[90] | Literal[365]
    )
    viewThroughAttributionWindowSize: (
        Literal[1] | Literal[7] | Literal[30] | Literal[90] | Literal[365]
    )
    valueType: Literal["DYNAMIC", "FIXED", "NO_VALUE"]
    autoAssociationType: Literal["ALL_CAMPAIGNS", "OBJECTIVE_BASED", "NONE"]
    countingType: Literal["MANY_PER_CLICK", "ONE_PER_CLICK"]
    primaryForGoal: bool
    value: CreateTrackingDestinationBodyValue


class CreateTrackingDestinationResponseOption1(TypedDict, total=False):
    id: Required[str]
    name: Required[str | None]
    type: Required[str | None]
    status: Required[Literal["active", "inactive"] | None]
    platform: Required[str]
    adAccountId: Required[str | None]
    platformAdAccountId: Required[str | None]
    created: Required[bool]


class GetTrackingDestinationQuery(TypedDict, total=False):
    adAccountId: Required[str]
    connectionId: str


class UpdateTrackingDestinationQuery(TypedDict, total=False):
    adAccountId: Required[str]
    connectionId: str
    stage: Literal["true", "false"]


class UpdateTrackingDestinationBody(TypedDict, total=False):
    name: str
    enabled: bool
    attributionType: Literal["LAST_TOUCH_BY_CAMPAIGN", "LAST_TOUCH_BY_CONVERSION"]
    postClickAttributionWindowSize: (
        Literal[1] | Literal[7] | Literal[30] | Literal[90] | Literal[365]
    )
    viewThroughAttributionWindowSize: (
        Literal[1] | Literal[7] | Literal[30] | Literal[90] | Literal[365]
    )
    valueType: Literal["DYNAMIC", "FIXED", "NO_VALUE"]
    value: CreateTrackingDestinationBodyValue


class ListTrackingDestinationCampaignsResponseDataItem(TypedDict, total=False):
    campaignId: Required[str]
    conversionId: Required[str]
    linkedAt: Required[str | None]


class ListTrackingDestinationCampaignsResponse(TypedDict, total=False):
    data: Required[list[ListTrackingDestinationCampaignsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class LinkTrackingDestinationCampaignsBody(TypedDict, total=False):
    campaignIds: Required[list[str]]


class LinkTrackingDestinationCampaignsResponseOption1FailedItem(TypedDict, total=False):
    campaignId: Required[str]
    reason: Required[str]


class LinkTrackingDestinationCampaignsResponseOption1(TypedDict, total=False):
    platform: Required[str]
    succeeded: Required[list[str]]
    failed: Required[list[LinkTrackingDestinationCampaignsResponseOption1FailedItem]]


class GetTrackingMetricsQuery(TypedDict, total=False):
    adAccountId: str
    accountId: str
    connectionId: str
    destinationId: str
    fromDate: Required[str]
    toDate: Required[str]
    granularity: Literal["total", "day", "month"]


class GetTrackingMetricsResponseDataPlatformOption1RowsItem(TypedDict, total=False):
    fromDate: Required[str]
    toDate: Required[str]
    metrics: Required[dict[str, float | str]]


class GetTrackingMetricsResponseDataPlatformOption1(TypedDict, total=False):
    granularity: Required[Literal["total", "day", "month"]]
    rows: Required[list[GetTrackingMetricsResponseDataPlatformOption1RowsItem]]


class GetTrackingMetricsResponseDataQualityOption1EventsItem(TypedDict, total=False):
    eventName: Required[str]
    compositeScore: Required[float | None]
    eventCoverage: Required[float | None]
    matchKeyCoverage: Required[dict[str, float | None]]


class GetTrackingMetricsResponseDataQualityOption1(TypedDict, total=False):
    events: Required[list[GetTrackingMetricsResponseDataQualityOption1EventsItem]]


class GetTrackingMetricsResponseDataDeliveriesOption1(TypedDict, total=False):
    sent: Required[int]
    accepted: Required[int]
    failed: Required[int]
    retrying: Required[int]
    dropped: Required[int]
    matchShare: Required[float | None]


class GetTrackingMetricsResponseData(TypedDict, total=False):
    platform: Required[GetTrackingMetricsResponseDataPlatformOption1 | None]
    quality: Required[GetTrackingMetricsResponseDataQualityOption1 | None]
    deliveries: Required[GetTrackingMetricsResponseDataDeliveriesOption1 | None]


class GetTrackingMetricsResponseMetaUnavailableItem(TypedDict, total=False):
    section: Required[Literal["platform", "quality", "deliveries"]]
    reason: Required[Literal["platform_not_supported", "no_dataset"]]
    message: Required[str]


class GetTrackingMetricsResponseMeta(TypedDict, total=False):
    entity: Required[Literal["tracking"]]
    platform: Required[str]
    adAccountId: Required[str | None]
    accountId: Required[str | None]
    destinationId: Required[str | None]
    fromDate: Required[str]
    toDate: Required[str]
    granularity: Required[Literal["total", "day", "month"]]
    unavailable: Required[list[GetTrackingMetricsResponseMetaUnavailableItem]]


class GetTrackingMetricsResponse(TypedDict, total=False):
    data: Required[GetTrackingMetricsResponseData]
    meta: Required[GetTrackingMetricsResponseMeta]


class GetEventsOverviewResponseMeta(TypedDict, total=False):
    entity: Required[Literal["events"]]
    profileId: Required[str]


class GetEventsOverviewResponse(TypedDict, total=False):
    data: Required[EventsOverview]
    meta: Required[GetEventsOverviewResponseMeta]


class GetEventsDailyQuery(TypedDict, total=False):
    profileId: Required[str]
    period: Literal["today", "7d", "30d", "90d"]
    eventName: str
    sources: str
    platform: str


class GetEventsDailyResponseMeta(TypedDict, total=False):
    entity: Required[Literal["events"]]
    profileId: Required[str]
    period: Required[Literal["today", "7d", "30d", "90d"]]


class GetEventsDailyResponse(TypedDict, total=False):
    data: Required[EventsDaily]
    meta: Required[GetEventsDailyResponseMeta]


class GetEventsDeliveryAccuracyQuery(TypedDict, total=False):
    profileId: Required[str]
    period: Literal["today", "7d", "30d", "90d"]


class GetEventsDeliveryAccuracyResponseDataItemDeliveries(TypedDict, total=False):
    events: Required[float]
    accepted: Required[float]
    failed: Required[float]
    retrying: Required[float]


class GetEventsDeliveryAccuracyResponseDataItemMatch(TypedDict, total=False):
    events: Required[float]
    identified: Required[float]
    email: Required[float]
    phone: Required[float]
    externalId: Required[float]
    clickId: Required[float]


class GetEventsDeliveryAccuracyResponseDataItemFailureReasonsItem(
    TypedDict, total=False
):
    code: Required[str]
    example: Required[str]
    events: Required[float]


class GetEventsDeliveryAccuracyResponseDataItem(TypedDict, total=False):
    ruleId: Required[str]
    profileId: Required[str]
    accountId: Required[str]
    platform: Required[str]
    accountName: Required[str]
    destinationId: Required[str]
    sales: Required[float]
    sent: Required[float]
    accepted: Required[float]
    failed: Required[float]
    retrying: Required[float]
    notSent: Required[float]
    accuracy: Required[float | None]
    deliveries: Required[GetEventsDeliveryAccuracyResponseDataItemDeliveries]
    match: Required[GetEventsDeliveryAccuracyResponseDataItemMatch]
    matchRate: Required[float | None]
    failureReasons: Required[
        list[GetEventsDeliveryAccuracyResponseDataItemFailureReasonsItem]
    ]


class GetEventsDeliveryAccuracyResponse(TypedDict, total=False):
    data: Required[list[GetEventsDeliveryAccuracyResponseDataItem]]
    meta: Required[GetEventsDailyResponseMeta]


class ListConversionAuditMonitorsResponse(TypedDict, total=False):
    data: Required[list[ConversionAuditMonitor]]


class ListTrackingConversionActionsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    adAccountId: Required[str]
    connectionId: str
    type: str


class ListTrackingConversionActionsResponseDataItemTagSnippetsItem(
    TypedDict, total=False
):
    type: Required[str]
    pageFormat: Required[str | None]
    globalSiteTag: Required[str | None]
    eventSnippet: Required[str | None]


class ListTrackingConversionActionsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    adAccountId: Required[str]
    name: Required[str]
    type: Required[str]
    status: Required[str]
    category: Required[str]
    origin: Required[str]
    primaryForGoal: Required[bool]
    countingType: Required[str | None]
    defaultValue: Required[float | None]
    defaultCurrency: Required[str | None]
    alwaysUseDefaultValue: Required[bool | None]
    clickThroughLookbackWindowDays: Required[float | None]
    viewThroughLookbackWindowDays: Required[float | None]
    tagSnippets: Required[
        list[ListTrackingConversionActionsResponseDataItemTagSnippetsItem]
    ]


class ListTrackingConversionActionsResponse(TypedDict, total=False):
    data: Required[list[ListTrackingConversionActionsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class CreateTrackingConversionActionBody(TypedDict, total=False):
    adAccountId: Required[str]
    connectionId: str
    name: Required[str]
    type: Required[Literal["WEBPAGE", "UPLOAD_CLICKS"]]
    category: Literal[
        "DEFAULT",
        "PAGE_VIEW",
        "PURCHASE",
        "SIGNUP",
        "DOWNLOAD",
        "ADD_TO_CART",
        "BEGIN_CHECKOUT",
        "SUBSCRIBE_PAID",
        "PHONE_CALL_LEAD",
        "IMPORTED_LEAD",
        "SUBMIT_LEAD_FORM",
        "BOOK_APPOINTMENT",
        "REQUEST_QUOTE",
        "GET_DIRECTIONS",
        "OUTBOUND_CLICK",
        "CONTACT",
        "ENGAGEMENT",
        "STORE_VISIT",
        "STORE_SALE",
        "QUALIFIED_LEAD",
        "CONVERTED_LEAD",
    ]
    countingType: Literal["ONE_PER_CLICK", "MANY_PER_CLICK"]
    defaultValue: float
    defaultCurrency: str
    alwaysUseDefaultValue: bool
    clickThroughLookbackWindowDays: int
    viewThroughLookbackWindowDays: int
    primaryForGoal: bool


class UpdateTrackingConversionActionBody(TypedDict, total=False):
    name: str
    status: Literal["ENABLED"]
    category: Literal[
        "DEFAULT",
        "PAGE_VIEW",
        "PURCHASE",
        "SIGNUP",
        "DOWNLOAD",
        "ADD_TO_CART",
        "BEGIN_CHECKOUT",
        "SUBSCRIBE_PAID",
        "PHONE_CALL_LEAD",
        "IMPORTED_LEAD",
        "SUBMIT_LEAD_FORM",
        "BOOK_APPOINTMENT",
        "REQUEST_QUOTE",
        "GET_DIRECTIONS",
        "OUTBOUND_CLICK",
        "CONTACT",
        "ENGAGEMENT",
        "STORE_VISIT",
        "STORE_SALE",
        "QUALIFIED_LEAD",
        "CONVERTED_LEAD",
    ]
    countingType: Literal["ONE_PER_CLICK", "MANY_PER_CLICK"]
    defaultValue: float
    defaultCurrency: str
    alwaysUseDefaultValue: bool
    clickThroughLookbackWindowDays: int
    viewThroughLookbackWindowDays: int
    primaryForGoal: bool


class ListTrackingGoalsQuery(TypedDict, total=False):
    limit: int
    cursor: str
    adAccountId: Required[str]
    connectionId: str


class ListTrackingGoalsResponseDataItemConversionActionsItem(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    status: Required[str]
    primaryForGoal: Required[bool]


class ListTrackingGoalsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    adAccountId: Required[str]
    category: Required[str]
    origin: Required[str]
    biddable: Required[bool]
    conversionActions: Required[
        list[ListTrackingGoalsResponseDataItemConversionActionsItem]
    ]


class ListTrackingGoalsResponse(TypedDict, total=False):
    data: Required[list[ListTrackingGoalsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class UpdateTrackingGoalsBody(TypedDict, total=False):
    goals: Required[list[UpdateCampaignConversionGoalsBodyGoalsItem]]


class UpdateTrackingGoalsResponseOption1(TypedDict, total=False):
    data: Required[list[ListTrackingGoalsResponseDataItem]]


class ListTrackingCustomGoalsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    adAccountId: Required[str]
    name: Required[str]
    status: Required[str]
    conversionActionIds: Required[list[str]]


class ListTrackingCustomGoalsResponse(TypedDict, total=False):
    data: Required[list[ListTrackingCustomGoalsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class CreateTrackingCustomGoalBody(TypedDict, total=False):
    adAccountId: Required[str]
    connectionId: str
    name: Required[str]
    conversionActionIds: Required[list[str]]


class UpdateTrackingCustomGoalBody(TypedDict, total=False):
    name: str
    conversionActionIds: list[str]


class ListTrackingCustomConversionsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    adAccountId: Required[str]
    name: Required[str | None]
    pixelId: Required[str | None]
    customEventType: Required[str | None]
    rule: Required[dict[str, JsonValue] | None]
    defaultConversionValue: Required[float | None]
    archived: Required[bool]


class ListTrackingCustomConversionsResponse(TypedDict, total=False):
    data: Required[list[ListTrackingCustomConversionsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class CreateTrackingCustomConversionBody(TypedDict, total=False):
    adAccountId: Required[str]
    connectionId: str
    name: Required[str]
    pixelId: Required[str]
    customEventType: Required[str]
    rule: Required[dict[str, JsonValue]]
    defaultConversionValue: float


class CreateTrackingCustomConversionResponse(TypedDict, total=False):
    id: Required[str]
    adAccountId: Required[str]
    name: Required[str | None]
    pixelId: Required[str | None]
    customEventType: Required[str | None]
    rule: Required[dict[str, JsonValue] | None]
    defaultConversionValue: Required[float | None]
    archived: Required[bool]
    reused: Required[bool]


class UpdateTrackingCustomConversionBody(TypedDict, total=False):
    name: str
    defaultConversionValue: float


class ListTrackingTagsResponseDataItemEventsOption1Item(TypedDict, total=False):
    id: Required[str]
    name: Required[str]
    type: Required[str | None]
    siteEvent: Required[str | None]
    siteEventId: Required[str | None]
    status: Required[str | None]
    defaultValue: Required[float | None]
    currency: Required[str | None]
    clickWindowDays: Required[float | None]
    viewWindowDays: Required[float | None]
    urlContains: Required[str | None]
    alwaysUseDefaultValue: Required[bool | None]
    primary: Required[bool | None]
    countingType: Required[Literal["one", "every"] | None]


class ListTrackingTagsResponseDataItem(TypedDict, total=False):
    id: Required[str]
    adAccountId: Required[str]
    platform: Required[str]
    kind: Required[Literal["pixel", "tag", "insight_tag"]]
    name: Required[str]
    status: Required[Literal["active", "inactive"]]
    siteTagId: Required[str | None]
    code: Required[str | None]
    installed: Required[bool | None]
    lastFiredAt: Required[str | None]
    createdAt: Required[str | None]
    unavailable: Required[bool | None]
    ownerBusinessId: Required[str | None]
    autoTagging: Required[bool | None]
    automaticMatchingFields: Required[list[str] | None]
    events: Required[list[ListTrackingTagsResponseDataItemEventsOption1Item] | None]


class ListTrackingTagsResponse(TypedDict, total=False):
    data: Required[list[ListTrackingTagsResponseDataItem]]
    pagination: Required[PlatformQueryPagePagination]


class CreateTrackingTagBody(TypedDict, total=False):
    adAccountId: Required[str]
    connectionId: str
    name: Required[str]
    defaultEventType: Literal[
        "order_created",
        "lead_created",
        "items_added",
        "contents_viewed",
        "checkout_started",
        "registration_completed",
        "subscription_created",
        "trial_started",
        "appointment_scheduled",
        "page_viewed",
        "app_installed",
        "app_opened",
    ]
    automaticMatchingFields: list[
        Literal[
            "em",
            "ph",
            "fn",
            "ln",
            "ge",
            "db",
            "ct",
            "st",
            "zp",
            "country",
            "external_id",
        ]
    ]


class UpdateTrackingTagBody(TypedDict, total=False):
    name: str
    enableAutomaticMatching: bool
    automaticMatchingFields: list[
        Literal[
            "em",
            "ph",
            "fn",
            "ln",
            "ge",
            "db",
            "ct",
            "st",
            "zp",
            "country",
            "external_id",
        ]
    ]
    firstPartyCookieStatus: Literal[
        "empty", "first_party_cookie_disabled", "first_party_cookie_enabled"
    ]
    dataUseSetting: Literal["advertising_and_analytics", "analytics_only", "empty"]
    autoTagging: bool
    enableFirstPartyCookies: bool


class GetTrackingTagStatsQuery(TypedDict, total=False):
    adAccountId: Required[str]
    connectionId: str
    aggregation: Literal[
        "event",
        "host",
        "url",
        "url_by_rule",
        "pixel_fire",
        "device_type",
        "device_os",
        "browser_type",
        "had_pii",
        "custom_data_field",
        "match_keys",
        "event_source",
        "event_detection_method",
        "event_processing_results",
        "event_total_counts",
        "event_value_count",
    ]
    startTime: int
    endTime: int


class GetTrackingTagStatsResponse(TypedDict, total=False):
    tagId: Required[str]
    adAccountId: Required[str]
    platform: Required[str]
    aggregation: Required[str | None]
    startTime: Required[str | None]
    endTime: Required[str | None]
    rows: Required[list[dict[str, JsonValue]]]


class ListTrackingTagEventsResponse(TypedDict, total=False):
    data: Required[list[ListTrackingTagsResponseDataItemEventsOption1Item]]


class CreateTrackingTagEventBody(TypedDict, total=False):
    name: Required[str]
    type: str
    siteEvent: Literal[
        "page_view",
        "view_content",
        "add_to_cart",
        "search",
        "initiate_checkout",
        "add_payment_info",
        "purchase",
    ]
    enabled: bool
    defaultValue: float
    currency: str
    clickWindowDays: int
    viewWindowDays: int
    urlContains: str
    alwaysUseDefaultValue: bool
    primary: bool
    countingType: Literal["one", "every"]
    adAccountId: Required[str]
    connectionId: str


class UpdateTrackingTagEventBody(TypedDict, total=False):
    name: str
    type: str
    siteEvent: Literal[
        "page_view",
        "view_content",
        "add_to_cart",
        "search",
        "initiate_checkout",
        "add_payment_info",
        "purchase",
    ]
    enabled: bool
    defaultValue: float
    currency: str
    clickWindowDays: int
    viewWindowDays: int
    urlContains: str
    alwaysUseDefaultValue: bool
    primary: bool
    countingType: Literal["one", "every"]


class DeleteTrackingTagEventResponse(TypedDict, total=False):
    id: Required[str]
    state: Required[Literal["deleted", "archived", "disabled"]]


class GetTrackingTagDiagnosticsResponseDataItem(TypedDict, total=False):
    key: Required[str]
    title: Required[str]
    description: Required[str | None]
    result: Required[str]
    actionUrl: Required[str | None]


class GetTrackingTagDiagnosticsResponse(TypedDict, total=False):
    data: Required[list[GetTrackingTagDiagnosticsResponseDataItem]]


class ListTrackingTagPartnersResponse(TypedDict, total=False):
    data: Required[list[DefaultDestination]]


class AssignTrackingTagUserBody(TypedDict, total=False):
    tasks: Required[list[str]]


class RemoveTrackingTagUserResponse(TypedDict, total=False):
    userId: Required[str]
    removed: Required[Literal[True]]


class ListTrackingTagSharedAccountsResponseDataItem(TypedDict, total=False):
    platformAdAccountId: Required[str]
    adAccountId: Required[str | None]
    name: Required[str | None]
    businessId: Required[str | None]


class ListTrackingTagSharedAccountsResponse(TypedDict, total=False):
    data: Required[list[ListTrackingTagSharedAccountsResponseDataItem]]


class ShareTrackingTagBody(TypedDict, total=False):
    targetAdAccountId: Required[str]


class InstallTrackingTagBody(TypedDict, total=False):
    adAccountId: Required[str]
    connectionId: str
    storeAccountId: Required[str]
    sidebarId: str
    verifyHomepage: bool


class InstallTrackingTagResponseTagsOption1Item(TypedDict, total=False):
    platform: Required[str]
    siteTagId: Required[str]


class InstallTrackingTagResponse(TypedDict, total=False):
    tagId: Required[str]
    storeAccountId: Required[str]
    storePlatform: Required[Literal["shopify", "wordpress", "wix", "webflow"]]
    site: Required[str | None]
    tagPlatform: Required[str]
    siteTagId: Required[str]
    installed: Required[bool]
    installedTagId: Required[str | None]
    replacedTagId: Required[str | None]
    tags: Required[list[InstallTrackingTagResponseTagsOption1Item] | None]
    details: Required[dict[str, JsonValue]]


AccountSettings: TypeAlias = (
    AccountSettingsOption1
    | AccountSettingsOption2
    | AccountSettingsOption3
    | AccountSettingsOption4
    | AccountSettingsOption5
    | AccountSettingsOption6
    | AccountSettingsOption7
    | AccountSettingsOption8
    | AccountSettingsOption9
    | AccountSettingsOption10
    | AccountSettingsOption11
    | AccountSettingsOption12
    | AccountSettingsOption13
)
WebhookSubscription: TypeAlias = WebhookSubscriptionOption1 | WebhookSubscriptionOption2
WebhookSubscriptionRepair: TypeAlias = (
    WebhookSubscriptionRepairOption1 | WebhookSubscriptionRepairOption2
)
BusinessAgentBusinessInformation: TypeAlias = dict[str, JsonValue]
PublishingLimits: TypeAlias = PublishingLimitsOption1 | PublishingLimitsOption2
ProfileLookup: TypeAlias = ProfileLookupOption1 | ProfileLookupOption2
Sound: TypeAlias = SoundOption1 | SoundOption2
AccountDestination: TypeAlias = (
    DestinationPage
    | DestinationLocation
    | DestinationBoard
    | DestinationOrganization
    | DestinationMember
    | DestinationPlaylist
    | DestinationChannel
)
BusinessAgentFaq: TypeAlias = ProfileLookupOption1MediaItem
BusinessAgentWebsite: TypeAlias = ProfileLookupOption1MediaItem
BusinessAgentFile: TypeAlias = ProfileLookupOption1MediaItem
BusinessAgentSkill: TypeAlias = ProfileLookupOption1MediaItem
BusinessAgentUiSkill: TypeAlias = ProfileLookupOption1MediaItem
BusinessAgentAllowlistEntry: TypeAlias = ProfileLookupOption1MediaItem
BusinessAgentConnector: TypeAlias = ProfileLookupOption1MediaItem
BusinessAgentConnectorTool: TypeAlias = ProfileLookupOption1MediaItem
BusinessAgentTestMessageAnswer: TypeAlias = dict[str, JsonValue]
BusinessAgentEvent: TypeAlias = dict[str, JsonValue]
BusinessAgentEvalRun: TypeAlias = dict[str, JsonValue]
BusinessAgentEvaluations: TypeAlias = BusinessAgentEvalSummaries
FacebookBlockedUser: TypeAlias = DefaultDestination
GoogleBusinessFoodMenu: TypeAlias = dict[str, JsonValue]
GoogleBusinessVoiceOfMerchantState: TypeAlias = dict[str, JsonValue]
GoogleBusinessVerificationOption: TypeAlias = dict[str, JsonValue]
LeadFormRequest: TypeAlias = LeadFormRequestOption1 | LeadFormRequestOption2
TargetingSpec: TypeAlias = AdAccountAdRequestTargeting
AdAudienceRequest: TypeAlias = (
    AdAudienceRequestOption1
    | AdAudienceRequestOption2
    | AdAudienceRequestOption3
    | AdAudienceRequestOption4
    | AdAudienceRequestOption5
    | AdAudienceRequestOption6
    | AdAudienceRequestOption7
    | AdAudienceRequestOption8
    | AdAudienceRequestOption9
)
OpenedManagedAdAccount: TypeAlias = (
    OpenedManagedAdAccountOption1 | OpenedManagedAdAccountOption2
)
GoogleAdsConversionActionName: TypeAlias = ErrorErrorDetailsOption11BusinessesItem
GoogleAccountExtensionAsset: TypeAlias = (
    GoogleAccountExtensionAssetOption1
    | GoogleAccountExtensionAssetOption2
    | GoogleAccountExtensionAssetOption3
    | GoogleAccountExtensionAssetOption4
)
GoogleAccountExtensionAssetAdded: TypeAlias = (
    GoogleAccountExtensionAssetAddedOption1
    | GoogleAccountExtensionAssetAddedOption2
    | GoogleAccountExtensionAssetAddedOption3
    | GoogleAccountExtensionAssetAddedOption4
)
AdLabel: TypeAlias = AdLabelOption1 | AdLabelOption2
CampaignNegativeKeywordListsChanged: TypeAlias = NegativeKeywordsChange
NegativeKeyword: TypeAlias = GoogleNegativeKeywordListDetailKeywordsItem
AdValidation: TypeAlias = AdSetValidation
PostMetricBreakdown: TypeAlias = dict[str, float]
AutomationTemplateInstall: TypeAlias = dict[str, JsonValue]
AutomationAction: TypeAlias = ProfileLookupOption1MediaItem
AutomationDraftPreview: TypeAlias = dict[str, JsonValue]
AutomationBacktest: TypeAlias = dict[str, JsonValue]
AutomationPreview: TypeAlias = dict[str, JsonValue]
SharedWhatsAppSandbox: TypeAlias = SharedWhatsAppSandboxOption1 | None
ImessageGroup: TypeAlias = dict[str, JsonValue] | None
SalesChannel: TypeAlias = ErrorErrorDetailsOption11BusinessesItem
ProductVariant: TypeAlias = ProductVariantsItem
CollectionMetafield: TypeAlias = ProductMetafield
StoreOrderRefund: TypeAlias = StoreOrderRefundsItem
BroadcastRecipientsAdded: TypeAlias = CreatedBroadcastRecipientsOption1
InboundBrowserSession: TypeAlias = (
    InboundBrowserSessionOption1 | InboundBrowserSessionOption2
)
RcsContent: TypeAlias = (
    RcsContentOption1 | RcsContentOption2 | RcsContentOption3 | RcsContentOption4
)
RcsSuggestion: TypeAlias = (
    RcsSuggestionOption1
    | RcsSuggestionOption2
    | RcsSuggestionOption3
    | RcsSuggestionOption4
    | RcsSuggestionOption5
    | RcsSuggestionOption6
)
ConversationLabel: TypeAlias = ErrorErrorDetailsOption11BusinessesItem
DestinationScheduledFor: TypeAlias = str
WhatsAppPlatformOptions: TypeAlias = dict[str, JsonValue]
FinishedJob: TypeAlias = (
    FinishedJobOption1
    | FinishedJobOption2
    | FinishedJobOption3
    | FinishedJobOption4
    | FinishedJobOption5
    | FinishedJobOption6
    | FinishedJobOption7
    | FinishedJobOption8
    | FinishedJobOption9
    | FinishedJobOption10
    | FinishedJobOption11
    | FinishedJobOption12
    | FinishedJobOption13
    | FinishedJobOption14
    | FinishedJobOption15
    | FinishedJobOption16
    | FinishedJobOption17
    | FinishedJobOption18
    | FinishedJobOption19
    | FinishedJobOption20
    | FinishedJobOption21
    | FinishedJobOption22
    | FinishedJobOption23
    | FinishedJobOption24
    | FinishedJobOption25
    | FinishedJobOption26
    | FinishedJobOption27
    | FinishedJobOption28
    | FinishedJobOption29
    | FinishedJobOption30
    | FinishedJobOption31
    | FinishedJobOption32
    | FinishedJobOption33
    | FinishedJobOption34
    | FinishedJobOption35
    | FinishedJobOption36
    | FinishedJobOption37
    | FinishedJobOption38
    | FinishedJobOption39
    | FinishedJobOption40
    | FinishedJobOption41
)
Job: TypeAlias = (
    PublishJob
    | ExternalPostsSyncJob
    | MediaPreparationJob
    | BroadcastSendJob
    | CampaignResultsUploadJob
    | BroadcastRecipientImportJob
    | ContactImportJob
    | CustomFieldDeleteJob
    | SequenceEnrollmentJob
    | AccountDisconnectJob
    | AccountProfileMoveJob
    | ProfileDeleteJob
    | PostEditJob
    | PostUnpublishJob
    | QueueDeleteJob
    | QueueDeleteAllJob
    | AdCopyJob
    | AdSetCopyJob
    | CampaignCopyJob
    | CampaignStatusChangeJob
    | AdsSyncJob
    | PostBulkUploadJob
    | PostBulkDeleteJob
    | QueueReshuffleJob
    | YouTubeVideoEditJob
    | ProductStateChangeJob
    | ProductTagsChangeJob
    | CollectionProductsChangeJob
    | OrderEditJob
    | OrderCancelJob
    | CatalogSyncRunJob
    | MetricReportJob
    | AdCreateJob
    | AdBoostJob
    | AdMessagingJob
    | AdVideoUploadJob
    | CreatorAdsLaunchJob
    | TeamMemberRemovalJob
    | SupportRunJob
    | ConversionAuditScanJob
    | AutomationApprovalJob
    | MentionsSyncJob
    | ConversionsSendJob
    | NegativeKeywordsWriteJob
    | PostBulkValidationJob
)
MediaValidation: TypeAlias = MediaValidationOption1 | MediaValidationOption2
TrackingSiteDnsSetup: TypeAlias = (
    TrackingSiteDnsSetupOption1 | TrackingSiteDnsSetupOption2
)
TrackingSiteCheck: TypeAlias = (
    TrackingSiteCheckOption1 | TrackingSiteCheckOption2 | TrackingSiteCheckOption3
)
ConversionAudit: TypeAlias = ConversionAuditScanJobResultOption1
CreateCustomEndpointTestResponse: TypeAlias = CustomEndpointTest
DiscoverImapSettingsResponse: TypeAlias = MailDiscovery
ConnectImapMailboxResponse: TypeAlias = ImapConnection
DeclareEmailSendAsResponse: TypeAlias = EmailSendAsIdentity
RemoveEmailSendAsQuery: TypeAlias = ListEmailSendAsQuery
ListEmailSharedMailboxesQuery: TypeAlias = ListEmailSendAsQuery
AddEmailSharedMailboxResponse: TypeAlias = EmailSharedMailbox
CreateEmailSignatureResponse: TypeAlias = EmailSignature
ImportEmailSignaturesResponse: TypeAlias = ListEmailSignaturesResponse
GetEmailSignatureResponse: TypeAlias = EmailSignature
UpdateEmailSignatureResponse: TypeAlias = EmailSignature
DeleteEmailSignatureResponse: TypeAlias = DeletedResource
ListEmailDraftsItem: TypeAlias = EmailDraft
CreateEmailDraftResponse: TypeAlias = EmailDraft
GetEmailDraftQuery: TypeAlias = ListEmailSendAsQuery
GetEmailDraftResponse: TypeAlias = EmailDraft
UpdateEmailDraftResponse: TypeAlias = EmailDraft
DeleteEmailDraftQuery: TypeAlias = ListEmailSendAsQuery
DeleteEmailDraftResponse: TypeAlias = DeletedResource
SendEmailDraftBody: TypeAlias = ImportEmailSignaturesBody
SendEmailDraftResponse: TypeAlias = EmailMessage
ListEmailMessagesItem: TypeAlias = EmailMessage
SendEmailMessageResponse: TypeAlias = EmailMessage
ReplyToEmailMessageResponse: TypeAlias = EmailMessage
ForwardEmailMessageResponse: TypeAlias = EmailMessage
ListScheduledEmailMessagesItem: TypeAlias = ScheduledEmail
ScheduleEmailMessageResponse: TypeAlias = ScheduledEmail
GetScheduledEmailMessageQuery: TypeAlias = ListEmailSendAsQuery
GetScheduledEmailMessageResponse: TypeAlias = ScheduledEmail
CancelScheduledEmailMessageQuery: TypeAlias = ListEmailSendAsQuery
CancelScheduledEmailMessageResponse: TypeAlias = ScheduledEmail
GetEmailMessageResponse: TypeAlias = EmailMessage
UpdateEmailMessageResponse: TypeAlias = EmailMessage
TrashEmailMessageQuery: TypeAlias = ListEmailSendAsQuery
TrashEmailMessageResponse: TypeAlias = TrashedFile
GetEmailThreadResponse: TypeAlias = EmailThreadWithMessages
UpdateEmailThreadBody: TypeAlias = UpdateEmailMessageBody
UpdateEmailThreadResponse: TypeAlias = EmailThread
ListEmailLabelsQuery: TypeAlias = ListEmailSendAsQuery
CreateEmailLabelResponse: TypeAlias = EmailLabel
DeleteEmailLabelQuery: TypeAlias = ListEmailSendAsQuery
DeleteEmailLabelResponse: TypeAlias = DeletedResource
ListEmailThreadsQuery: TypeAlias = ListEmailMessagesQuery
ListEmailThreadsItem: TypeAlias = EmailThread
DownloadEmailAttachmentQuery: TypeAlias = ListEmailSendAsQuery
ListEmailFoldersQuery: TypeAlias = ListEmailSendAsQuery
ListAddressBookGroupsQuery: TypeAlias = ListEmailSendAsQuery
GetConnectionSettingsResponse: TypeAlias = ConnectionSettings
UpdateConnectionSettingsResponse: TypeAlias = ConnectionSettings
ListOAuthAppsItem: TypeAlias = OAuthApp
CreateOAuthAppResponse: TypeAlias = OAuthApp
GetOAuthAppResponse: TypeAlias = OAuthApp
UpdateOAuthAppResponse: TypeAlias = OAuthApp
CreateOAuthAppCheckResponse: TypeAlias = OAuthApp
ListConnectionInvitesItem: TypeAlias = ConnectInvite
CreateConnectionInviteResponse: TypeAlias = ConnectInvite
GetConnectionInviteResponse: TypeAlias = ConnectInvite
DeleteConnectionInviteResponse: TypeAlias = dict[str, JsonValue]
ListConnectionDomainsQuery: TypeAlias = ListOAuthAppsQuery
ListConnectionDomainsItem: TypeAlias = ConnectionDomain
CreateConnectionDomainResponse: TypeAlias = ConnectionDomain
GetConnectionDomainResponse: TypeAlias = ConnectionDomain
UpdateConnectionDomainResponse: TypeAlias = ConnectionDomain
DeleteConnectionDomainResponse: TypeAlias = DeletedResource
CreateConnectionDomainCheckResponse: TypeAlias = ConnectionDomain
ListConnectionOrganizationsQuery: TypeAlias = ListConnectionInvitesQuery
ListConnectionOrganizationsItem: TypeAlias = OrganizationConnection
CreateConnectionOrganizationBody: TypeAlias = (
    CreateConnectionOrganizationBodyOption1 | CreateConnectionOrganizationBodyOption2
)
CreateConnectionOrganizationResponse: TypeAlias = OrganizationConnection
GetConnectionOrganizationResponse: TypeAlias = OrganizationConnection
UpdateConnectionOrganizationResponse: TypeAlias = OrganizationConnection
CreateConnectionOrganizationCheckResponse: TypeAlias = OrganizationConnection
ListConnectionOrganizationUsersQuery: TypeAlias = ListOAuthAppsQuery
ListConnectionOrganizationUsersItem: TypeAlias = OrganizationUser
CreateConnectionBody: TypeAlias = (
    CreateConnectionBodyOption1
    | CreateConnectionBodyOption2
    | CreateConnectionBodyOption3
    | CreateConnectionBodyOption4
    | CreateConnectionBodyOption5
    | CreateConnectionBodyOption6
    | CreateConnectionBodyOption7
    | CreateConnectionBodyOption8
    | CreateConnectionBodyOption9
    | CreateConnectionBodyOption10
    | CreateConnectionBodyOption11
    | CreateConnectionBodyOption12
    | CreateConnectionBodyOption13
    | CreateConnectionBodyOption14
    | CreateConnectionBodyOption15
    | CreateConnectionBodyOption16
    | CreateConnectionBodyOption17
    | CreateConnectionBodyOption18
    | CreateConnectionBodyOption19
    | CreateConnectionBodyOption20
    | CreateConnectionBodyOption21
    | CreateConnectionBodyOption22
    | CreateConnectionBodyOption23
    | CreateConnectionBodyOption24
    | CreateConnectionBodyOption25
    | CreateConnectionBodyOption26
    | CreateConnectionBodyOption27
    | CreateConnectionBodyOption28
    | CreateConnectionBodyOption29
    | CreateConnectionBodyOption30
    | CreateConnectionBodyOption31
    | CreateConnectionBodyOption32
    | CreateConnectionBodyOption33
    | CreateConnectionBodyOption34
    | CreateConnectionBodyOption35
    | CreateConnectionBodyOption36
    | CreateConnectionBodyOption37
    | CreateConnectionBodyOption38
    | CreateConnectionBodyOption39
    | CreateConnectionBodyOption40
    | CreateConnectionBodyOption41
    | CreateConnectionBodyOption42
    | CreateConnectionBodyOption43
)
CreateConnectionResponse: TypeAlias = Connection
GetWhatsAppSdkConfigResponse: TypeAlias = WhatsAppSdkConfig
GetWeChatIpAllowlistResponse: TypeAlias = WeChatIpAllowlist
GetConnectionResponse: TypeAlias = Connection
CompleteConnectionResponse: TypeAlias = Connection
CreateConnectionCodeResponse: TypeAlias = Connection
ListAccountsItem: TypeAlias = Account
ListAccountHealthItem: TypeAlias = AccountHealth
ListAccountGroupsQuery: TypeAlias = ListOAuthAppsQuery
ListAccountGroupsItem: TypeAlias = AccountGroup
CreateAccountGroupResponse: TypeAlias = AccountGroup
GetAccountGroupResponse: TypeAlias = AccountGroup
UpdateAccountGroupResponse: TypeAlias = AccountGroup
DeleteAccountGroupResponse: TypeAlias = DeletedResource
GetAccountResponse: TypeAlias = Account
UpdateAccountResponse: TypeAlias = Account
DeleteAccountResponse: TypeAlias = AccountDisconnectJob
GetAccountHealthResponse: TypeAlias = AccountHealth
CreateAccountHealthCheckResponse: TypeAlias = AccountHealthCheck
ListAccountPostsQuery: TypeAlias = ListOAuthAppsQuery
ListAccountPostsItem: TypeAlias = AccountPost
ListExternalPostsItem: TypeAlias = ExternalPost
ListPostReactionsQuery: TypeAlias = ListOAuthAppsQuery
ListPostReactionsItem: TypeAlias = PostReaction
CreateExternalPostsSyncResponse: TypeAlias = ExternalPostsSyncJob
CreateYouTubeVideoEditBody: TypeAlias = YouTubeVideoEdit
CreateYouTubeVideoEditResponse: TypeAlias = YouTubeVideoEditJob
GetYouTubeVideoCaptionsResponse: TypeAlias = VideoTranscript
ParkAccountsBody: TypeAlias = ParkAccountsRequest
ParkAccountsResponse: TypeAlias = ParkAccountsResult
UnparkAccountsBody: TypeAlias = ParkAccountsRequest
UnparkAccountsResponse: TypeAlias = UnparkAccountsResult
CreateAccountProfileMoveResponse: TypeAlias = AccountProfileMoveJob
GetAccountRelationshipResponse: TypeAlias = AccountRelationship
GetAccountSettingsResponse: TypeAlias = AccountSettings
UpdateAccountSettingsBody: TypeAlias = (
    UpdateAccountSettingsBodyOption1
    | UpdateAccountSettingsBodyOption2
    | UpdateAccountSettingsBodyOption3
    | UpdateAccountSettingsBodyOption4
    | UpdateAccountSettingsBodyOption5
    | UpdateAccountSettingsBodyOption6
    | UpdateAccountSettingsBodyOption7
    | UpdateAccountSettingsBodyOption8
    | UpdateAccountSettingsBodyOption9
    | UpdateAccountSettingsBodyOption10
    | UpdateAccountSettingsBodyOption11
    | UpdateAccountSettingsBodyOption12
)
UpdateAccountSettingsResponse: TypeAlias = AccountSettings
GetWebhookSubscriptionResponse: TypeAlias = WebhookSubscription
CreateWebhookSubscriptionRepairResponse: TypeAlias = WebhookSubscriptionRepair
GetBusinessAgentResponse: TypeAlias = BusinessAgentStatus
GetBusinessAgentSettingsResponse: TypeAlias = BusinessAgentSettingsList
UpdateBusinessAgentSettingsQuery: TypeAlias = GetBusinessAgentSettingsQuery
UpdateBusinessAgentSettingsResponse: TypeAlias = BusinessAgentSettings
GetBusinessAgentBudgetResponse: TypeAlias = BusinessAgentBudgets
UpdateBusinessAgentBudgetResponse: TypeAlias = BusinessAgentBudgets
GetBusinessAgentBusinessInformationResponse: TypeAlias = (
    BusinessAgentBusinessInformation
)
UpdateBusinessAgentBusinessInformationResponse: TypeAlias = (
    BusinessAgentBusinessInformation
)
GetHubSpotContactPropertiesResponse: TypeAlias = HubSpotContactProperties
GetMessagingProfileResponse: TypeAlias = MessagingProfile
UpdateMessagingProfileResponse: TypeAlias = MessagingProfile
GetAccountCapabilitiesResponse: TypeAlias = AccountCapabilities
GetPublishingLimitsResponse: TypeAlias = PublishingLimits
GetProfileLookupResponse: TypeAlias = ProfileLookup
GetSoundResponse: TypeAlias = Sound
ListAccountMentionsItem: TypeAlias = AccountMention
GetAccountMentionResponse: TypeAlias = ProfileLookupOption1MediaItem
ListSlackWorkspaceMembersResponse: TypeAlias = SlackWorkspaceMembers
CreateAccountDestinationValidationResponse: TypeAlias = DestinationLocationValidation
ListAccountDestinationsItem: TypeAlias = AccountDestination
CreateAccountDestinationBody: TypeAlias = (
    CreateAccountDestinationBodyOption1
    | CreateAccountDestinationBodyOption2
    | CreateAccountDestinationValidationBody
)
CreateAccountDestinationResponse: TypeAlias = AccountDestination
UpdateDefaultAccountDestinationResponse: TypeAlias = DefaultDestination
CreateBusinessAgentFaqResponse: TypeAlias = BusinessAgentFaq
GetBusinessAgentFaqResponse: TypeAlias = BusinessAgentFaq
UpdateBusinessAgentFaqBody: TypeAlias = CreateBusinessAgentFaqBody
UpdateBusinessAgentFaqResponse: TypeAlias = BusinessAgentFaq
CreateBusinessAgentWebsiteResponse: TypeAlias = BusinessAgentWebsite
GetBusinessAgentWebsiteResponse: TypeAlias = BusinessAgentWebsite
UpdateBusinessAgentWebsiteBody: TypeAlias = CreateBusinessAgentWebsiteBody
UpdateBusinessAgentWebsiteResponse: TypeAlias = BusinessAgentWebsite
DeleteBusinessAgentWebsiteResponse: TypeAlias = DeleteBusinessAgentFaqResponse
CreateBusinessAgentFileResponse: TypeAlias = BusinessAgentFile
GetBusinessAgentFileResponse: TypeAlias = BusinessAgentFile
DeleteBusinessAgentFileResponse: TypeAlias = DeleteBusinessAgentFaqResponse
CreateBusinessAgentSkillResponse: TypeAlias = BusinessAgentSkill
GetBusinessAgentSkillResponse: TypeAlias = BusinessAgentSkill
UpdateBusinessAgentSkillBody: TypeAlias = CreateBusinessAgentSkillBody
UpdateBusinessAgentSkillResponse: TypeAlias = BusinessAgentSkill
DeleteBusinessAgentSkillResponse: TypeAlias = DeleteBusinessAgentFaqResponse
ListBusinessAgentUiSkillsQuery: TypeAlias = ListOAuthAppsQuery
ListBusinessAgentUiSkillsItem: TypeAlias = BusinessAgentUiSkill
CreateBusinessAgentUiSkillResponse: TypeAlias = BusinessAgentUiSkill
GetBusinessAgentUiSkillResponse: TypeAlias = BusinessAgentUiSkill
UpdateBusinessAgentUiSkillBody: TypeAlias = CreateBusinessAgentUiSkillBody
UpdateBusinessAgentUiSkillResponse: TypeAlias = BusinessAgentUiSkill
DeleteBusinessAgentUiSkillResponse: TypeAlias = DeleteBusinessAgentFaqResponse
CreateBusinessAgentAllowlistEntryResponse: TypeAlias = BusinessAgentAllowlistEntry
DeleteBusinessAgentAllowlistEntryResponse: TypeAlias = DeleteBusinessAgentFaqResponse
CreateBusinessAgentConnectorResponse: TypeAlias = BusinessAgentConnector
GetBusinessAgentConnectorResponse: TypeAlias = BusinessAgentConnector
UpdateBusinessAgentConnectorBody: TypeAlias = CreateBusinessAgentConnectorBody
UpdateBusinessAgentConnectorResponse: TypeAlias = BusinessAgentConnector
DeleteBusinessAgentConnectorResponse: TypeAlias = DeleteBusinessAgentFaqResponse
CreateBusinessAgentConnectorToolResponse: TypeAlias = BusinessAgentConnectorTool
GetBusinessAgentConnectorToolResponse: TypeAlias = BusinessAgentConnectorTool
UpdateBusinessAgentConnectorToolBody: TypeAlias = CreateBusinessAgentConnectorToolBody
UpdateBusinessAgentConnectorToolResponse: TypeAlias = BusinessAgentConnectorTool
DeleteBusinessAgentConnectorToolResponse: TypeAlias = DeleteBusinessAgentFaqResponse
CreateBusinessAgentConnectorCredentialsBody: TypeAlias = (
    CreateBusinessAgentConnectorCredentialsBodyOption1
    | CreateBusinessAgentConnectorCredentialsBodyOption2
    | CreateBusinessAgentConnectorCredentialsBodyOption3
)
CreateBusinessAgentConnectorCredentialsResponse: TypeAlias = BusinessAgentConnector
CreateBusinessAgentConnectorToolRefreshResponse: TypeAlias = BusinessAgentConnector
GetBusinessAgentConnectorLogsResponse: TypeAlias = BusinessAgentConnectorLogs
CreateBusinessAgentConnectorToolRunResponse: TypeAlias = BusinessAgentConnectorToolRun
CreateBusinessAgentTestMessageResponse: TypeAlias = BusinessAgentTestMessageAnswer
CreateBusinessAgentEventResponse: TypeAlias = BusinessAgentEventAccepted
GetBusinessAgentEventResponse: TypeAlias = BusinessAgentEvent
ListBusinessAgentEvalCasesResponse: TypeAlias = BusinessAgentEvalCases
CreateBusinessAgentEvalRunResponse: TypeAlias = BusinessAgentEvalRunStarted
GetBusinessAgentEvalRunResponse: TypeAlias = BusinessAgentEvalRun
ListBusinessAgentEvalSummariesResponse: TypeAlias = BusinessAgentEvalSummaries
ListBusinessAgentEvaluationsQuery: TypeAlias = ListBusinessAgentEvalSummariesQuery
ListBusinessAgentEvaluationsResponse: TypeAlias = BusinessAgentEvaluations
UpdateAdIdentityBody: TypeAlias = AdAccountAdRequestBrandIdentity
GetPageInfoResponse: TypeAlias = FacebookPageInfo
UpdatePageInfoResponse: TypeAlias = FacebookPageInfo
GetHashtagResponse: TypeAlias = InstagramHashtagResearch
ListAccountAlbumsQuery: TypeAlias = ListOAuthAppsQuery
ListAccountAlbumsItem: TypeAlias = FacebookAlbum
ListAccountBlockedUsersQuery: TypeAlias = ListOAuthAppsQuery
ListAccountBlockedUsersItem: TypeAlias = FacebookBlockedUser
UnblockAccountUserBody: TypeAlias = BlockAccountUserBody
CreatePickerSessionResponse: TypeAlias = PickerSession
ListFilesItem: TypeAlias = File
UploadFileResponse: TypeAlias = File
CreateFileFolderResponse: TypeAlias = File
GetFileQuery: TypeAlias = ListEmailSendAsQuery
GetFileResponse: TypeAlias = File
UpdateFileResponse: TypeAlias = File
DeleteFileQuery: TypeAlias = ListEmailSendAsQuery
DeleteFileResponse: TypeAlias = TrashedFile
DownloadFileQuery: TypeAlias = ListEmailSendAsQuery
CreateFileShareLinkBody: TypeAlias = ImportEmailSignaturesBody
CreateFileShareLinkResponse: TypeAlias = FileShareLink
CreateCalendarAvailabilityQueryResponse: TypeAlias = CalendarAvailability
ListCalendarEventsItem: TypeAlias = CalendarEvent
CreateCalendarEventResponse: TypeAlias = CalendarEvent
GetCalendarEventResponse: TypeAlias = CalendarEvent
UpdateCalendarEventResponse: TypeAlias = CalendarEvent
DeleteCalendarEventResponse: TypeAlias = DeletedResource
ListCalendarEventInstancesResponse: TypeAlias = ListCalendarEventsResponse
ListCalendarEventInstancesItem: TypeAlias = CalendarEvent
CreateCalendarEventRsvpResponse: TypeAlias = CalendarEvent
GetGoogleBusinessLocationResponse: TypeAlias = GoogleBusinessLocationDetails
UpdateGoogleBusinessLocationResponse: TypeAlias = GoogleBusinessLocationDetails
ListGoogleBusinessMediaQuery: TypeAlias = ListOAuthAppsQuery
ListGoogleBusinessMediaItem: TypeAlias = GoogleBusinessMediaItem
CreateGoogleBusinessMediaResponse: TypeAlias = GoogleBusinessMediaItem
DeleteGoogleBusinessMediaResponse: TypeAlias = DeleteBusinessAgentFaqResponse
GetGoogleBusinessServicesResponse: TypeAlias = GoogleBusinessServices
UpdateGoogleBusinessServicesResponse: TypeAlias = GoogleBusinessServices
GetGoogleBusinessAttributesResponse: TypeAlias = GoogleBusinessAttributes
UpdateGoogleBusinessAttributesResponse: TypeAlias = GoogleBusinessAttributes
GetGoogleBusinessFoodMenusResponse: TypeAlias = GoogleBusinessFoodMenus
UpdateGoogleBusinessFoodMenusResponse: TypeAlias = GoogleBusinessFoodMenus
ListGoogleBusinessPlaceActionsQuery: TypeAlias = ListOAuthAppsQuery
ListGoogleBusinessPlaceActionsItem: TypeAlias = GoogleBusinessPlaceAction
CreateGoogleBusinessPlaceActionResponse: TypeAlias = GoogleBusinessPlaceAction
UpdateGoogleBusinessPlaceActionResponse: TypeAlias = GoogleBusinessPlaceAction
DeleteGoogleBusinessPlaceActionResponse: TypeAlias = DeleteBusinessAgentFaqResponse
GetGoogleBusinessVerificationsResponse: TypeAlias = GoogleBusinessVerifications
StartGoogleBusinessVerificationResponse: TypeAlias = GoogleBusinessVerification
FetchGoogleBusinessVerificationOptionsResponse: TypeAlias = (
    GoogleBusinessVerificationOptions
)
CompleteGoogleBusinessVerificationResponse: TypeAlias = GoogleBusinessVerification
ListGoogleBusinessAttributeMetadataQuery: TypeAlias = ListOAuthAppsQuery
ListGoogleBusinessAttributeMetadataItem: TypeAlias = GoogleBusinessAttributeMetadata
ListGoogleBusinessCategoriesItem: TypeAlias = GoogleBusinessCategory
ListGoogleBusinessCategoryAttributeMetadataResponse: TypeAlias = (
    ListGoogleBusinessAttributeMetadataResponse
)
ListGoogleBusinessCategoryAttributeMetadataItem: TypeAlias = (
    GoogleBusinessAttributeMetadata
)
ListManagedBusinessesQuery: TypeAlias = ListConnectionInvitesQuery
ListManagedBusinessesItem: TypeAlias = ManagedBusiness
CreateManagedBusinessResponse: TypeAlias = ManagedBusiness
GetManagedBusinessResponse: TypeAlias = ManagedBusiness
UpdateManagedBusinessResponse: TypeAlias = ManagedBusiness
ConfirmManagedBusinessEmailResponse: TypeAlias = ManagedBusiness
ResendManagedBusinessEmailCodeResponse: TypeAlias = ManagedBusiness
ChangeManagedBusinessContactEmailResponse: TypeAlias = ManagedBusiness
AnswerManagedBusinessInfoRequestResponse: TypeAlias = ManagedBusiness
LookupManagedAdsRegistryResponse: TypeAlias = ManagedRegistryPrefill
CreateManagedAdsDocumentUploadResponse: TypeAlias = ManagedDocumentUpload
AskManagedAdsOwnersResponse: TypeAlias = ManagedOwnerRequest
ListManagedAdAccountsItem: TypeAlias = ManagedAdAccountResource
OpenManagedAdAccountResponse: TypeAlias = OpenedManagedAdAccount
GetManagedAdAccountResponse: TypeAlias = ManagedAdAccountResource
GetManagedAdBudgetResponse: TypeAlias = ManagedAdBudget
GetManagedAdSpendStatementResponse: TypeAlias = ManagedAdSpendStatement
UpdateAdUrlTagsResponse: TypeAlias = GetAdUrlTagsResponse | AdChange
ListAdAccountsItem: TypeAlias = ListAdAccountsResponseDataItem
CreateAdAccountBody: TypeAlias = CreateAdAccountBodyOption1 | CreateAdAccountBodyOption2
ListAdAccountAdsItem: TypeAlias = Ad
CreateAdAccountAdBody: TypeAlias = AdAccountAdRequest
CreateAdAccountAdResponse: TypeAlias = AdCreateJob | AdChange
CreateCampaignResultsUploadResponse: TypeAlias = CampaignResultsUploadJob
GetResultsSettingsResponse: TypeAlias = AdsResultsSettings
UpdateResultsSettingsResponse: TypeAlias = AdsResultsSettings
PutResultMetricResponse: TypeAlias = CampaignResultMetric
SearchAdLibraryItem: TypeAlias = JsonValue
ListAccountLeadFormsItem: TypeAlias = JsonValue
CreateAccountLeadFormQuery: TypeAlias = UpdateAdUrlTagsQuery
CreateAccountLeadFormBody: TypeAlias = LeadFormRequest
CreateAccountLeadFormResponse: TypeAlias = (
    CreateAccountLeadFormResponseOption1 | AdChange
)
GetLeadFormResponse: TypeAlias = JsonValue
DeleteLeadFormResponse: TypeAlias = AdChange
DeleteLeadFormTestLeadsQuery: TypeAlias = ListEmailSendAsQuery
DeleteLeadFormTestLeadQuery: TypeAlias = ListEmailSendAsQuery
DeleteLeadFormTestLeadResponse: TypeAlias = DeleteLeadFormTestLeadsResponse
ListAdAccountCreativesResponse: TypeAlias = ListAccountLeadFormsResponse
ListAdAccountCreativesItem: TypeAlias = JsonValue
CreateAdAccountCreativeQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountCreativeBody: TypeAlias = CreativeRequest
CreateAdAccountCreativeResponse: TypeAlias = AdChangeJobOption1 | AdChange
GetCreativeResponse: TypeAlias = dict[str, JsonValue]
UpdateCreativeResponse: TypeAlias = ErrorErrorDetailsOption11BusinessesItem | AdChange
DeleteCreativeQuery: TypeAlias = UpdateCreativeQuery
DeleteCreativeResponse: TypeAlias = AdChange
ValidateAdAccountCreativeBody: TypeAlias = CreativeRequest
ListAdAccountSmartPlusMaterialsItem: TypeAlias = JsonValue
ListAdAccountSmartPlusReviewsItem: TypeAlias = JsonValue
CreateAdAccountReachEstimateQuery: TypeAlias = ValidateAdAccountCreativeQuery
CreateAdAccountReachEstimateResponse: TypeAlias = (
    CreateAdAccountReachEstimateResponseOption1
    | CreateAdAccountReachEstimateResponseOption2
)
CreateAdAccountPreviewQuery: TypeAlias = ValidateAdAccountCreativeQuery
ListAccountInstagramPostsItem: TypeAlias = ListAccountInstagramPostsResponseDataItem
ListAdAccountInstagramIdentitiesQuery: TypeAlias = ValidateAdAccountCreativeQuery
GetCatalogResponse: TypeAlias = JsonValue
ListCatalogProductsResponse: TypeAlias = ListAccountLeadFormsResponse
ListCatalogProductsItem: TypeAlias = JsonValue
GetCatalogProductQuery: TypeAlias = GetCatalogQuery
GetCatalogProductResponse: TypeAlias = JsonValue
ListCatalogProductSetsQuery: TypeAlias = GetCatalogQuery
ListCatalogProductSetsResponse: TypeAlias = BusinessAgentEvalSummaries
ListCatalogFeedsQuery: TypeAlias = GetCatalogQuery
ListCatalogFeedsResponse: TypeAlias = BusinessAgentEvalSummaries
GetCatalogBatchQuery: TypeAlias = GetCatalogQuery
GetCatalogBatchResponse: TypeAlias = JsonValue
ListAdAccountImagesResponse: TypeAlias = ListAccountLeadFormsResponse
ListAdAccountImagesItem: TypeAlias = JsonValue
CreateAdAccountImageQuery: TypeAlias = ValidateAdAccountCreativeQuery
ListAdAccountVideosQuery: TypeAlias = ListAdAccountImagesQuery
ListAdAccountVideosResponse: TypeAlias = ListAccountLeadFormsResponse
ListAdAccountVideosItem: TypeAlias = JsonValue
CreateAdAccountVideoQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountVideoResponse: TypeAlias = AdVideoUploadJob | AdChange
GetAdAccountVideoQuery: TypeAlias = ValidateAdAccountCreativeQuery
DeleteAdAccountVideoQuery: TypeAlias = CreateAdAccountAdQuery
DeleteAdAccountVideoResponse: TypeAlias = AdChange
GetAdMediaQuery: TypeAlias = ListEmailSignaturesQuery
ListManagedAdReviewsQuery: TypeAlias = ListOAuthAppsQuery
ListManagedAdReviewsItem: TypeAlias = ManagedAdReview
GetManagedAdsCapabilitiesResponse: TypeAlias = ManagedAdsCapabilities
GetManagedAdAccountPageResponse: TypeAlias = ManagedAdAccountPage
GetManagedAdAccountMerchantCenterResponse: TypeAlias = ManagedMerchantCenter
GetAdAccountAppAuthorizationQuery: TypeAlias = ValidateAdAccountCreativeQuery
GetAdAccountAppAuthorizationResponse: TypeAlias = ManagedAppAuthorization
SetAdAccountMonthlyCapQuery: TypeAlias = ValidateAdAccountCreativeQuery
SetAdAccountMonthlyCapResponse: TypeAlias = ManagedAdAccount
ListAdAccountHighDemandPeriodsResponse: TypeAlias = ListAccountLeadFormsResponse
ListAdAccountHighDemandPeriodsItem: TypeAlias = JsonValue
CreateAdAccountHighDemandPeriodQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountHighDemandPeriodResponse: TypeAlias = (
    CreateAdAccountHighDemandPeriodResponseOption1 | AdChange
)
ListAdAccountLiveCampaignsItem: TypeAlias = LiveCampaign
ListAdAccountLiveAdSetsQuery: TypeAlias = ListAdAccountLiveCampaignsQuery
ListAdAccountLiveAdSetsItem: TypeAlias = LiveAdSet
ListAdAccountActivityResponse: TypeAlias = ListAccountLeadFormsResponse
ListAdAccountActivityItem: TypeAlias = JsonValue
ListAdAccountValueRuleSetsItem: TypeAlias = ListAdAccountValueRuleSetsResponseDataItem
GetAdAccountValueRuleSetQuery: TypeAlias = ValidateAdAccountCreativeQuery
GetAdAccountValueRuleSetResponse: TypeAlias = ListAdAccountValueRuleSetsResponseDataItem
ListAdAccountStudiesQuery: TypeAlias = ListAdAccountImagesQuery
ListAdAccountStudiesResponse: TypeAlias = ListAccountLeadFormsResponse
ListAdAccountStudiesItem: TypeAlias = JsonValue
ListAdAccountAdvertisableAppsQuery: TypeAlias = ValidateAdAccountCreativeQuery
GetAdAccountDsaDefaultsQuery: TypeAlias = ValidateAdAccountCreativeQuery
ListAdAccountDsaRecommendationsQuery: TypeAlias = ValidateAdAccountCreativeQuery
ListAdAccountRecommendationsItem: TypeAlias = GoogleAdsRecommendation
ApplyAdAccountRecommendationsQuery: TypeAlias = CreateAdAccountAdQuery
ApplyAdAccountRecommendationsResponse: TypeAlias = (
    ApplyAdAccountRecommendationsResponseOption1 | AdChange
)
DismissAdAccountRecommendationsQuery: TypeAlias = CreateAdAccountAdQuery
DismissAdAccountRecommendationsResponse: TypeAlias = (
    ApplyAdAccountRecommendationsResponseOption1 | AdChange
)
ListAdAccountBidStrategiesItem: TypeAlias = GoogleAdsBidStrategy
CreateAdAccountBidStrategyQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountBidStrategyResponse: TypeAlias = (
    CreateAdAccountBidStrategyResponseOption1 | AdChange
)
UpdateAdAccountBidStrategyQuery: TypeAlias = CreateAdAccountAdQuery
UpdateAdAccountBidStrategyResponse: TypeAlias = AdChangeJobOption1 | AdChange
ListAdAccountSharedBudgetsQuery: TypeAlias = ListAdAccountValueRuleSetsQuery
ListAdAccountSharedBudgetsItem: TypeAlias = GoogleAdsSharedBudget
CreateAdAccountSharedBudgetQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountSharedBudgetResponse: TypeAlias = (
    CreateAdAccountBidStrategyResponseOption1 | AdChange
)
ListAdAccountConversionActionsQuery: TypeAlias = ListAdAccountValueRuleSetsQuery
ListAdAccountConversionActionsItem: TypeAlias = GoogleAdsConversionActionName
UpdateAdAccountQuery: TypeAlias = CreateAdAccountAdQuery
UpdateAdAccountResponse: TypeAlias = UpdateAdAccountResponseOption1 | AdChange
CreateAdAccountFinanceRefreshQuery: TypeAlias = ValidateAdAccountCreativeQuery
CreateAdAccountFinanceRefreshResponse: TypeAlias = AdAccountFinance
GetAdAccountHealthQuery: TypeAlias = ValidateAdAccountCreativeQuery
CreateAdAccountHealthCheckQuery: TypeAlias = ValidateAdAccountCreativeQuery
CreateAdAccountHealthCheckResponse: TypeAlias = GetAdAccountHealthResponse
ListAdAccountTikTokIdentitiesQuery: TypeAlias = ListAdAccountValueRuleSetsQuery
ListAdAccountTikTokIdentitiesItem: TypeAlias = (
    ListAdAccountTikTokIdentitiesResponseDataItem
)
ListAdAccountKeywordsItem: TypeAlias = AdKeyword
CreateAdAccountKeywordsQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountKeywordsResponse: TypeAlias = (
    CreateAdAccountKeywordsResponseOption1 | AdChange
)
GenerateKeywordIdeasQuery: TypeAlias = ValidateAdAccountCreativeQuery
ReadKeywordHistoricalMetricsQuery: TypeAlias = ValidateAdAccountCreativeQuery
ListAdAccountSearchTermsItem: TypeAlias = AdSearchTerm
UpdateKeywordQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateKeywordResponse: TypeAlias = AdKeyword | AdChange
DeleteKeywordQuery: TypeAlias = UpdateAdUrlTagsQuery
DeleteKeywordResponse: TypeAlias = AdChange
ListAdAccountExtensionAssetsItem: TypeAlias = GoogleAccountExtensionAsset
CreateAdAccountExtensionAssetsQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountExtensionAssetsBody: TypeAlias = (
    CreateAdAccountExtensionAssetsBodyOption1
    | CreateAdAccountExtensionAssetsBodyOption2
    | CreateAdAccountExtensionAssetsBodyOption3
    | CreateAdAccountExtensionAssetsBodyOption4
)
CreateAdAccountExtensionAssetsResponse: TypeAlias = (
    CreateAdAccountExtensionAssetsResponseOption1 | AdChange
)
UpdateAdAccountExtensionAssetsQuery: TypeAlias = CreateAdAccountAdQuery
UpdateAdAccountExtensionAssetsResponse: TypeAlias = (
    UpdateAdAccountExtensionAssetsResponseOption1 | AdChange
)
DeleteAdAccountExtensionAssetResponse: TypeAlias = AdChange
ListAdAccountLabelsQuery: TypeAlias = ListAdAccountValueRuleSetsQuery
ListAdAccountLabelsItem: TypeAlias = AdLabel
CreateAdAccountLabelQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountLabelResponse: TypeAlias = (
    CreateAdAccountBidStrategyResponseOption1 | AdChange
)
UpdateAdAccountLabelQuery: TypeAlias = CreateAdAccountAdQuery
UpdateAdAccountLabelResponse: TypeAlias = AdLabelOption1 | AdChange
DeleteAdAccountLabelQuery: TypeAlias = CreateAdAccountAdQuery
DeleteAdAccountLabelResponse: TypeAlias = AdChange
CreateAdAccountLabelAssignmentsQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountLabelAssignmentsResponse: TypeAlias = (
    CreateAdAccountLabelAssignmentsResponseOption1 | AdChange
)
DeleteAdAccountLabelAssignmentsBody: TypeAlias = CreateAdAccountLabelAssignmentsBody
DeleteAdAccountLabelAssignmentsResponse: TypeAlias = (
    DeleteAdAccountLabelAssignmentsResponseOption1 | AdChange
)
ListAdAccountNegativeKeywordListsQuery: TypeAlias = ListAdAccountValueRuleSetsQuery
ListAdAccountNegativeKeywordListsItem: TypeAlias = GoogleNegativeKeywordList
CreateAdAccountNegativeKeywordListQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountNegativeKeywordListResponse: TypeAlias = (
    CreateAdAccountNegativeKeywordListResponseOption1 | AdChange
)
GetAdAccountNegativeKeywordListQuery: TypeAlias = ValidateAdAccountCreativeQuery
GetAdAccountNegativeKeywordListResponse: TypeAlias = GoogleNegativeKeywordListDetail
UpdateAdAccountNegativeKeywordListQuery: TypeAlias = CreateAdAccountAdQuery
UpdateAdAccountNegativeKeywordListBody: TypeAlias = UpdateCreativeBody
UpdateAdAccountNegativeKeywordListResponse: TypeAlias = (
    UpdateAdAccountNegativeKeywordListResponseOption1 | AdChange
)
DeleteAdAccountNegativeKeywordListQuery: TypeAlias = CreateAdAccountAdQuery
DeleteAdAccountNegativeKeywordListResponse: TypeAlias = AdChange
UpdateAdAccountNegativeKeywordListKeywordsQuery: TypeAlias = CreateAdAccountAdQuery
UpdateAdAccountNegativeKeywordListKeywordsResponse: TypeAlias = (
    NegativeKeywordsChange | NegativeKeywordsWriteJob | AdChange
)
ListAdAccountUserInvitationsQuery: TypeAlias = ListAdAccountValueRuleSetsQuery
ListAdAccountUserInvitationsItem: TypeAlias = GoogleUserAccessInvitation
CreateAdAccountUserInvitationQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountUserInvitationResponse: TypeAlias = (
    GoogleUserAccessInvitationSent | AdChange
)
DeleteAdAccountUserInvitationQuery: TypeAlias = CreateAdAccountAdQuery
DeleteAdAccountUserInvitationResponse: TypeAlias = AdChange
ListAdAccountUserInvitationApprovalsQuery: TypeAlias = ListAdAccountValueRuleSetsQuery
ListAdAccountUserInvitationApprovalsItem: TypeAlias = GoogleUserInvitationApproval
DeleteAdAccountUserInvitationApprovalQuery: TypeAlias = CreateAdAccountAdQuery
DeleteAdAccountUserInvitationApprovalResponse: TypeAlias = AdChange
CreateAdAccountManagerLinkQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountManagerLinkResponse: TypeAlias = GoogleManagerLink | AdChange
UpdateAdAccountManagerLinkQuery: TypeAlias = CreateAdAccountAdQuery
UpdateAdAccountManagerLinkResponse: TypeAlias = GoogleManagerLink | AdChange
ValidateAdAccountAdQuery: TypeAlias = ValidateAdAccountCreativeQuery
ValidateAdAccountAdBody: TypeAlias = AdAccountAdRequest
CreateAdAccountBoostQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountBoostBody: TypeAlias = AdAccountBoostRequest
CreateAdAccountBoostResponse: TypeAlias = AdBoostJob | AdChange
ValidateAdAccountBoostQuery: TypeAlias = ValidateAdAccountCreativeQuery
ValidateAdAccountBoostBody: TypeAlias = AdAccountBoostRequest
ValidateAdAccountBoostResponse: TypeAlias = ValidateAdAccountCreativeResponse
CreateAdAccountMessagingAdQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountMessagingAdBody: TypeAlias = AdAccountMessagingAdRequest
CreateAdAccountMessagingAdResponse: TypeAlias = AdMessagingJob | AdChange
ValidateAdAccountMessagingAdQuery: TypeAlias = ValidateAdAccountCreativeQuery
ValidateAdAccountMessagingAdBody: TypeAlias = AdAccountMessagingAdRequest
ValidateAdAccountMessagingAdResponse: TypeAlias = ValidateAdAccountCreativeResponse
ValidateAdAccountBody: TypeAlias = CreateAdAccountBodyOption2
ValidateAdAccountResponse: TypeAlias = CreateAdAccountResponse
ListBusinessesQuery: TypeAlias = ListOAuthAppsQuery
ListBusinessesItem: TypeAlias = ListBusinessesResponseDataItem
AssignPageUserQuery: TypeAlias = UpdateAdUrlTagsQuery
AssignPageUserResponse: TypeAlias = AssignPageUserResponseOption1 | AdChange
RemovePageUserQuery: TypeAlias = UpdateAdUrlTagsQuery
RemovePageUserResponse: TypeAlias = AdChange
ListAdAccountUsersResponse: TypeAlias = ListPageUsersResponse
AssignAdAccountUserQuery: TypeAlias = CreateAdAccountAdQuery
AssignAdAccountUserResponse: TypeAlias = AssignPageUserResponseOption1 | AdChange
RemoveAdAccountUserQuery: TypeAlias = CreateAdAccountAdQuery
RemoveAdAccountUserResponse: TypeAlias = AdChange
ListAdAccountCampaignsItem: TypeAlias = CampaignListItem
CreateAdAccountCampaignQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountCampaignBody: TypeAlias = AdAccountCampaignRequest
CreateAdAccountCampaignResponse: TypeAlias = CreatedAdAccountCampaign | AdChange
ValidateAdAccountCampaignQuery: TypeAlias = ValidateAdAccountCreativeQuery
ValidateAdAccountCampaignBody: TypeAlias = AdAccountCampaignRequest
ValidateAdAccountCampaignResponse: TypeAlias = ValidateAdAccountCreativeResponse
ListLeadsItem: TypeAlias = ListLeadsResponseDataItem
CreateLeadResponse: TypeAlias = CreateLeadResponseOption1
UpdateLeadQuery: TypeAlias = ListEmailSignaturesQuery
UpdateLeadResponse: TypeAlias = ListLeadsResponseDataItem
DeleteLeadQuery: TypeAlias = ListEmailSignaturesQuery
ListFormLeadsResponse: TypeAlias = ListLeadsResponse
ListFormLeadsItem: TypeAlias = ListLeadsResponseDataItem
GetCampaignMetricsItem: TypeAlias = GetCampaignMetricsResponseDataItem
GetAdSetMetricsItem: TypeAlias = GetAdSetMetricsResponseDataItem
QueryMetaAdsResponse: TypeAlias = PlatformQueryPage
QueryMetaAdsItem: TypeAlias = JsonValue
QueryGoogleAdsResponse: TypeAlias = PlatformQueryPage
QueryGoogleAdsItem: TypeAlias = JsonValue
QueryTikTokAdsResponse: TypeAlias = PlatformQueryPage
QueryTikTokAdsItem: TypeAlias = JsonValue
CreateAdsSyncBody: TypeAlias = CreateAccountProfileMoveBody
CreateAdsSyncResponse: TypeAlias = AdsSyncJob
CreateAdCopyQuery: TypeAlias = UpdateAdUrlTagsQuery
CreateAdCopyResponse: TypeAlias = AdCopyJob | AdChange
CreateAdSetCopyQuery: TypeAlias = UpdateAdUrlTagsQuery
CreateAdSetCopyResponse: TypeAlias = AdSetCopyJob | AdChange
CreateCampaignStatusChangeQuery: TypeAlias = UpdateAdUrlTagsQuery
CreateCampaignStatusChangeResponse: TypeAlias = CampaignStatusChangeJob | AdChange
CreateCampaignCopyQuery: TypeAlias = UpdateAdUrlTagsQuery
CreateCampaignCopyResponse: TypeAlias = CampaignCopyJob | AdChange
ListAdAccountAudiencesItem: TypeAlias = AdAudienceListItem
CreateAdAccountAudienceQuery: TypeAlias = CreateAdAccountAdQuery
CreateAdAccountAudienceBody: TypeAlias = AdAudienceRequest
CreateAdAccountAudienceResponse: TypeAlias = AdAudience | AdChange
UpdateAudienceQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateAudienceResponse: TypeAlias = AdAudience | AdChange
DeleteAudienceQuery: TypeAlias = UpdateAdUrlTagsQuery
DeleteAudienceResponse: TypeAlias = AdChange
ReplaceAudienceCompaniesQuery: TypeAlias = UpdateAdUrlTagsQuery
ReplaceAudienceCompaniesResponse: TypeAlias = (
    ReplaceAudienceCompaniesResponseOption1 | AdChange
)
ListAdAccountSavedAudiencesQuery: TypeAlias = ListAdAccountValueRuleSetsQuery
ListAdAccountSavedAudiencesItem: TypeAlias = MetaSavedAudience
GetAdAccountSavedAudienceQuery: TypeAlias = ValidateAdAccountCreativeQuery
GetAdAccountSavedAudienceResponse: TypeAlias = MetaSavedAudience
ListTargetingPresetsItem: TypeAlias = TargetingPreset
CreateTargetingPresetResponse: TypeAlias = TargetingPreset
GetTargetingPresetResponse: TypeAlias = TargetingPreset
UpdateTargetingPresetResponse: TypeAlias = TargetingPreset
RemoveAudienceUsersBody: TypeAlias = AddAudienceUsersBody
ListAdChangesItem: TypeAlias = AdChangeSummaryOutput
GetAdChangeResponse: TypeAlias = AdChange
UpdateAdChangeResponse: TypeAlias = AdChange
ConfirmAdChangeResponse: TypeAlias = (
    AdChange
    | AdCreateJob
    | AdBoostJob
    | AdMessagingJob
    | AdVideoUploadJob
    | AdCopyJob
    | AdSetCopyJob
    | CampaignCopyJob
    | CampaignStatusChangeJob
)
RestageAdChangeResponse: TypeAlias = AdChange
GetCampaignResponse: TypeAlias = Campaign
UpdateCampaignQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateCampaignResponse: TypeAlias = Campaign | AdChange
DeleteCampaignQuery: TypeAlias = UpdateAdUrlTagsQuery
DeleteCampaignResponse: TypeAlias = AdChange
GetCampaignTargetingResponse: TypeAlias = CampaignTargeting
UpdateCampaignTargetingQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateCampaignTargetingResponse: TypeAlias = CampaignTargeting | AdChange
GetCampaignAdScheduleResponse: TypeAlias = CampaignAdSchedule
UpdateCampaignAdScheduleQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateCampaignAdScheduleResponse: TypeAlias = CampaignAdScheduleWritten | AdChange
GetCampaignBiddingResponse: TypeAlias = CampaignBidding
UpdateCampaignNegativeKeywordListsQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateCampaignNegativeKeywordListsResponse: TypeAlias = (
    CampaignNegativeKeywordListsChanged | AdChange
)
GetCampaignConversionGoalsResponse: TypeAlias = CampaignConversionGoals
UpdateCampaignConversionGoalsQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateCampaignConversionGoalsResponse: TypeAlias = (
    CampaignConversionGoalsWritten | AdChange
)
ListCampaignAssetsResponse: TypeAlias = CampaignAssets
CreateCampaignAssetsQuery: TypeAlias = UpdateAdUrlTagsQuery
CreateCampaignAssetsResponse: TypeAlias = CampaignAssetsAttached | AdChange
UpdateCampaignAssetsQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateCampaignAssetsResponse: TypeAlias = (
    UpdateAdAccountExtensionAssetsResponseOption1 | AdChange
)
DeleteCampaignAssetsQuery: TypeAlias = UpdateAdUrlTagsQuery
DeleteCampaignAssetsResponse: TypeAlias = AdChange
ListCampaignNegativeKeywordsQuery: TypeAlias = ListOAuthAppsQuery
ListCampaignNegativeKeywordsItem: TypeAlias = NegativeKeyword
UpdateCampaignNegativeKeywordsQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateCampaignNegativeKeywordsBody: TypeAlias = (
    UpdateAdAccountNegativeKeywordListKeywordsBody
)
UpdateCampaignNegativeKeywordsResponse: TypeAlias = (
    CampaignNegativeKeywordsChange | NegativeKeywordsWriteJob | AdChange
)
GetAdSetResponse: TypeAlias = AdSet
UpdateAdSetQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateAdSetResponse: TypeAlias = AdSet | AdChange
DeleteAdSetQuery: TypeAlias = UpdateAdUrlTagsQuery
DeleteAdSetResponse: TypeAlias = AdChange
GetAdSetTargetingResponse: TypeAlias = AdSetTargeting
ValidateAdSetUpdateBody: TypeAlias = UpdateAdSetBody
ValidateAdSetUpdateResponse: TypeAlias = AdSetValidation
GetAdSetAudiencesResponse: TypeAlias = AdSetAudiences
UpdateAdSetAudiencesQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateAdSetAudiencesResponse: TypeAlias = AdSetAudiences | AdChange
GetAdQuery: TypeAlias = GetAccountQuery
GetAdResponse: TypeAlias = Ad
UpdateAdQuery: TypeAlias = UpdateAdUrlTagsQuery
UpdateAdResponse: TypeAlias = Ad | AdChange
DeleteAdQuery: TypeAlias = UpdateAdUrlTagsQuery
DeleteAdResponse: TypeAlias = AdChange
ValidateAdUpdateBody: TypeAlias = UpdateAdBody
ValidateAdUpdateResponse: TypeAlias = AdValidation
CreateAdReviewCheckResponse: TypeAlias = AdReviewCheck
DismissAdAccountAlertQuery: TypeAlias = ValidateAdAccountCreativeQuery
GetPostMetricsItem: TypeAlias = (
    PostMetricRow
    | PostMetricGroup
    | PostMetricSlot
    | PostMetricAge
    | PostMetricFormat
    | PostMetricChange
)
GetAccountMetricsItem: TypeAlias = AccountMetricRow
GetInsightsMetricsItem: TypeAlias = InsightMetricRow
GetInboxMetricsItem: TypeAlias = InboxMetricRow
QueryGoogleAnalyticsBody: TypeAlias = (
    QueryGoogleAnalyticsBodyOption1 | QueryGoogleAnalyticsBodyOption2
)
QueryGoogleAnalyticsResponse: TypeAlias = PlatformQueryPage
QueryGoogleAnalyticsItem: TypeAlias = JsonValue
GetGoogleAnalyticsMetadataQuery: TypeAlias = ListEmailSendAsQuery
GetGoogleAnalyticsMetadataResponse: TypeAlias = GoogleAnalyticsMetadata
ListSearchConsoleSitemapsQuery: TypeAlias = ListEmailSendAsQuery
ListSearchConsoleSitemapsResponse: TypeAlias = SearchConsoleSitemaps
CreateSearchConsoleUrlInspectionResponse: TypeAlias = SearchConsoleUrlInspection
CreateMetricReportResponse: TypeAlias = MetricReportJob
GetJobResultQuery: TypeAlias = ListOAuthAppsQuery
GetJobResultResponse: TypeAlias = PlatformQueryPage
GetJobResultItem: TypeAlias = JsonValue
ListAutomationTemplatesItem: TypeAlias = AutomationTemplateSummary
CreateAutomationTemplateResponse: TypeAlias = AutomationTemplate
GetAutomationTemplateResponse: TypeAlias = AutomationTemplate
UpdateAutomationTemplateResponse: TypeAlias = AutomationTemplate
DeleteAutomationTemplateResponse: TypeAlias = DeletedResource
InstallAutomationTemplateResponse: TypeAlias = AutomationTemplateInstall
GetSharedAutomationTemplateResponse: TypeAlias = AutomationTemplate
InstallSharedAutomationTemplateBody: TypeAlias = InstallAutomationTemplateBody
InstallSharedAutomationTemplateResponse: TypeAlias = AutomationTemplateInstall
ListAutomationActionsItem: TypeAlias = AutomationAction
UndoAutomationActionResponse: TypeAlias = AutomationActionUndo
GetAutomationControlsResponse: TypeAlias = AutomationControls
UpdateAutomationControlsResponse: TypeAlias = AutomationControls
UpdateAdAccountAutomationControlsResponse: TypeAlias = AutomationControls
ListAutomationAlertsItem: TypeAlias = AutomationAlert
GetAutomationCatalogResponse: TypeAlias = AutomationCatalog
PreviewAutomationDraftQuery: TypeAlias = GetHashtagQuery
PreviewAutomationDraftResponse: TypeAlias = AutomationDraftPreview
BacktestAutomationDraftBody: TypeAlias = PreviewAutomationDraftBody
BacktestAutomationDraftResponse: TypeAlias = AutomationBacktest
ListAutomationsItem: TypeAlias = Automation
CreateAutomationBody: TypeAlias = PreviewAutomationDraftBody
CreateAutomationResponse: TypeAlias = Automation
GetAutomationQuery: TypeAlias = GetAccountQuery
GetAutomationResponse: TypeAlias = Automation
UpdateAutomationBody: TypeAlias = PreviewAutomationDraftBody
UpdateAutomationResponse: TypeAlias = Automation
DeleteAutomationResponse: TypeAlias = DeletedResource
ActivateAutomationResponse: TypeAlias = Automation
PauseAutomationResponse: TypeAlias = Automation
PreviewAutomationQuery: TypeAlias = GetHashtagQuery
PreviewAutomationResponse: TypeAlias = AutomationPreview
BacktestAutomationQuery: TypeAlias = BacktestAutomationDraftQuery
BacktestAutomationResponse: TypeAlias = AutomationBacktest
DuplicateAutomationResponse: TypeAlias = Automation
ListAutomationApprovalsItem: TypeAlias = AutomationApproval
GetAutomationApprovalResponse: TypeAlias = AutomationApproval
ApproveAutomationApprovalResponse: TypeAlias = AutomationApprovalJob
RejectAutomationApprovalBody: TypeAlias = ApproveAutomationApprovalBody
RejectAutomationApprovalResponse: TypeAlias = AutomationApproval
ListAutomationRunsItem: TypeAlias = AutomationRunOutput
GetAutomationRunResponse: TypeAlias = AutomationRunDetail
ListAutomationRunEventsQuery: TypeAlias = GetHashtagQuery
CreateAutomationEnrollmentResponse: TypeAlias = SequenceEnrollmentJob
DeleteAutomationEnrollmentResponse: TypeAlias = DeletedResource
ListAutomationVersionsQuery: TypeAlias = GetHashtagQuery
GetAutomationVersionResponse: TypeAlias = AutomationVersionDetail
RestoreAutomationVersionResponse: TypeAlias = Automation
ListBlogsQuery: TypeAlias = ListEmailDraftsQuery
ListBlogsItem: TypeAlias = Blog
CreateBlogResponse: TypeAlias = Blog
GetBlogResponse: TypeAlias = Blog
UpdateBlogResponse: TypeAlias = Blog
DeleteBlogResponse: TypeAlias = DeletedResource
ListBlogArticlesItem: TypeAlias = BlogArticle
CreateBlogArticleResponse: TypeAlias = BlogArticle
GetBlogArticleResponse: TypeAlias = BlogArticle
UpdateBlogArticleResponse: TypeAlias = BlogArticle
DeleteBlogArticleResponse: TypeAlias = DeletedBlogArticle
ListDiscordMembersQuery: TypeAlias = ListOAuthAppsQuery
ListDiscordMembersItem: TypeAlias = DiscordMember
GetDiscordMemberResponse: TypeAlias = DiscordMember
AddDiscordMemberRoleResponse: TypeAlias = DiscordMemberRole
RemoveDiscordMemberRoleResponse: TypeAlias = DiscordMemberRole
CreateDiscordRoleResponse: TypeAlias = DiscordRole
UpdateDiscordRoleResponse: TypeAlias = DiscordRole
DeleteDiscordRoleResponse: TypeAlias = DeleteBusinessAgentFaqResponse
CreateDiscordEventResponse: TypeAlias = DiscordScheduledEvent
GetDiscordEventResponse: TypeAlias = DiscordScheduledEvent
UpdateDiscordEventResponse: TypeAlias = DiscordScheduledEvent
DeleteDiscordEventResponse: TypeAlias = DeleteBusinessAgentFaqResponse
PinDiscordMessageBody: TypeAlias = CallPermissionRequest
PinDiscordMessageResponse: TypeAlias = DiscordPin
UnpinDiscordMessageResponse: TypeAlias = DiscordPin
DeleteDiscordMessageResponse: TypeAlias = DeleteBusinessAgentFaqResponse
CrosspostDiscordMessageResponse: TypeAlias = DiscordMessage
CreateDiscordThreadResponse: TypeAlias = DiscordThread
SendDiscordDirectMessageResponse: TypeAlias = DiscordDirectMessage
SearchXTweetsItem: TypeAlias = XTweet
GetXTweetResponse: TypeAlias = XTweet
RetweetXTweetResponse: TypeAlias = XRetweet
UndoXRetweetResponse: TypeAlias = XRetweet
BookmarkXTweetBody: TypeAlias = RetweetXTweetBody
BookmarkXTweetResponse: TypeAlias = XBookmark
RemoveXBookmarkResponse: TypeAlias = XBookmark
FollowXUserResponse: TypeAlias = XFollow
UnfollowXUserResponse: TypeAlias = XFollow
DeleteWhatsAppSandboxSessionResponse: TypeAlias = DeletedResource
ListWhatsAppTemplatesItem: TypeAlias = WhatsAppTemplate
CreateWhatsAppTemplateResponse: TypeAlias = WhatsAppTemplate
GetWhatsAppTemplateResponse: TypeAlias = WhatsAppTemplate
UpdateWhatsAppTemplateResponse: TypeAlias = WhatsAppTemplate
DeleteWhatsAppTemplateResponse: TypeAlias = DeletedResource
GetWhatsAppLibraryTemplateResponse: TypeAlias = WhatsAppLibraryTemplate
GetWhatsAppFlowsEncryptionKeyResponse: TypeAlias = WhatsAppFlowsEncryptionKey
UpdateWhatsAppFlowsEncryptionKeyResponse: TypeAlias = WhatsAppFlowsEncryptionKey
ListWhatsAppFlowsQuery: TypeAlias = ListOAuthAppsQuery
ListWhatsAppFlowsItem: TypeAlias = WhatsAppFlow
CreateWhatsAppFlowResponse: TypeAlias = WhatsAppFlow
GetWhatsAppFlowResponse: TypeAlias = WhatsAppFlow
UpdateWhatsAppFlowResponse: TypeAlias = WhatsAppFlow
DeleteWhatsAppFlowResponse: TypeAlias = DeletedResource
GetWhatsAppFlowPreviewResponse: TypeAlias = WhatsAppFlowPreview
ListWhatsAppUsernameSuggestionsResponse: TypeAlias = (
    ListAdAccountDsaRecommendationsResponse
)
GetWhatsAppBusinessProfileQuery: TypeAlias = GetAccountQuery
GetWhatsAppBusinessProfileResponse: TypeAlias = WhatsAppBusinessProfile
UpdateWhatsAppBusinessProfileResponse: TypeAlias = WhatsAppBusinessProfile
ListWhatsAppFlowResponsesItem: TypeAlias = WhatsAppFlowResponse
ListWhatsAppBlockedUsersQuery: TypeAlias = ListOAuthAppsQuery
ListWhatsAppBlockedUsersItem: TypeAlias = ListWhatsAppBlockedUsersResponseDataItem
UnblockWhatsAppUsersBody: TypeAlias = BlockWhatsAppUsersBody
UpdateWhatsAppCommerceSettingsResponse: TypeAlias = GetWhatsAppCommerceSettingsResponse
ListWhatsAppCatalogsQuery: TypeAlias = GetWhatsAppCommerceSettingsQuery
LinkWhatsAppCatalogResponse: TypeAlias = ListWhatsAppCatalogsResponse
UnlinkWhatsAppCatalogQuery: TypeAlias = GetWhatsAppCommerceSettingsQuery
UnlinkWhatsAppCatalogResponse: TypeAlias = DeletedResource
ListWhatsAppAccountEventsQuery: TypeAlias = ListOAuthAppsQuery
ListWhatsAppAccountEventsItem: TypeAlias = ListWhatsAppAccountEventsResponseDataItem
UpdateWhatsAppConversationalAutomationResponse: TypeAlias = (
    GetWhatsAppConversationalAutomationResponse
)
ClearWhatsAppConversationalAutomationResponse: TypeAlias = (
    GetWhatsAppConversationalAutomationResponse
)
EnableWhatsAppCallingResponse: TypeAlias = GetWhatsAppCallingResponse
UpdateWhatsAppCallingResponse: TypeAlias = GetWhatsAppCallingResponse
DisableWhatsAppCallingResponse: TypeAlias = GetWhatsAppCallingResponse
VerifyWhatsAppCallerIdBody: TypeAlias = ConfirmManagedBusinessEmailBody
VerifyWhatsAppCallerIdResponse: TypeAlias = StartWhatsAppCallerIdVerificationResponse
VerifyWhatsAppVerificationCodeBody: TypeAlias = ConfirmManagedBusinessEmailBody
ListWhatsAppGroupsQuery: TypeAlias = ListOAuthAppsQuery
ListWhatsAppGroupsItem: TypeAlias = ListWhatsAppGroupsResponseDataItem
UpdateWhatsAppGroupResponse: TypeAlias = GetWhatsAppGroupResponse
DeleteWhatsAppGroupResponse: TypeAlias = DeletedResource
ApproveWhatsAppGroupJoinRequestsResponse: TypeAlias = (
    ApproveWhatsAppGroupJoinRequestsBody
)
RejectWhatsAppGroupJoinRequestsBody: TypeAlias = ApproveWhatsAppGroupJoinRequestsBody
RejectWhatsAppGroupJoinRequestsResponse: TypeAlias = (
    ApproveWhatsAppGroupJoinRequestsBody
)
AddWhatsAppGroupParticipantsBody: TypeAlias = ApproveWhatsAppGroupJoinRequestsBody
AddWhatsAppGroupParticipantsResponse: TypeAlias = ApproveWhatsAppGroupJoinRequestsBody
RemoveWhatsAppGroupParticipantsBody: TypeAlias = ApproveWhatsAppGroupJoinRequestsBody
RemoveWhatsAppGroupParticipantsResponse: TypeAlias = (
    ApproveWhatsAppGroupJoinRequestsBody
)
ListPhoneNumbersItem: TypeAlias = ListPhoneNumbersResponseDataItem
GetPhoneNumberClaimResponse: TypeAlias = dict[str, JsonValue]
DeleteStockWatchResponse: TypeAlias = DeleteBusinessAgentFaqResponse
CreateBrandedCallingBusinessResponse: TypeAlias = (
    ListBrandedCallingBusinessesResponseDataItem
)
GetBrandedCallingBusinessResponse: TypeAlias = (
    ListBrandedCallingBusinessesResponseDataItem
)
DeleteBrandedCallingBusinessResponse: TypeAlias = DeleteBusinessAgentFaqResponse
CreateBrandedCallingIdentityBody: TypeAlias = CheckBrandedCallingIdentityBody
CreateBrandedCallingIdentityResponse: TypeAlias = (
    ListBrandedCallingIdentitiesResponseDataItem
)
GetBrandedCallingIdentityResponse: TypeAlias = (
    ListBrandedCallingIdentitiesResponseDataItem
)
UpdateBrandedCallingIdentityResponse: TypeAlias = (
    ListBrandedCallingIdentitiesResponseDataItem
)
DeleteBrandedCallingIdentityResponse: TypeAlias = DeleteBusinessAgentFaqResponse
VerifyBrandedCallingEmailBody: TypeAlias = ConfirmManagedBusinessEmailBody
VerifyBrandedCallingEmailResponse: TypeAlias = (
    ListBrandedCallingIdentitiesResponseDataItem
)
AddBrandedCallingIdentityNumbersResponse: TypeAlias = (
    ListBrandedCallingIdentityNumbersResponse
)
ListBrandedCallingCallReasonsResponse: TypeAlias = BusinessAgentEvalSummaries
CreateBrandedCallingLinkResponse: TypeAlias = SmsRegistrationLink
UploadPhoneNumberKycDocumentBody: TypeAlias = (
    TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
    | UploadPhoneNumberKycDocumentBodyOption2
)
UploadPhoneNumberKycDocumentResponse: TypeAlias = (
    UploadPhoneNumberPortInDocumentResponse
)
GetPhoneNumberResponse: TypeAlias = ListPhoneNumbersResponseDataItem
UpdatePhoneNumberResponse: TypeAlias = ListPhoneNumbersResponseDataItem
DisablePhoneNumberSmsResponse: TypeAlias = InboundBrowserSessionOption1
EnablePhoneNumberVoiceResponse: TypeAlias = GetPhoneNumberVoiceResponse
DisablePhoneNumberVoiceResponse: TypeAlias = InboundBrowserSessionOption1
CreateRcsAgentResponse: TypeAlias = RcsAgent
GetRcsAgentResponse: TypeAlias = RcsAgent
UpdateRcsAgentResponse: TypeAlias = RcsAgent
DeactivateRcsAgentResponse: TypeAlias = RcsAgent
RequestRcsAgentLaunchResponse: TypeAlias = RcsAgent
AddRcsTestDeviceResponse: TypeAlias = RcsTestDevice
RemoveRcsTestDeviceResponse: TypeAlias = DeleteBusinessAgentFaqResponse
UploadRcsAssetResponse: TypeAlias = (
    TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
)
ListSmsCarrierOptOutsQuery: TypeAlias = ListEmailDraftsQuery
ListSmsCarrierOptOutsItem: TypeAlias = SmsCarrierOptOut
CreateSmsSenderIdResponse: TypeAlias = SmsSenderId
DeleteSmsSenderIdResponse: TypeAlias = DeleteBusinessAgentFaqResponse
LookupSmsNumberResponse: TypeAlias = SmsNumberLookup
CreateSmsRegistrationResponse: TypeAlias = SmsRegistrationSubmission
CheckSmsRegistrationResponse: TypeAlias = SmsRegistrationCheck
CreateSmsRegistrationLinkResponse: TypeAlias = SmsRegistrationLink
HostSmsOptInProofResponse: TypeAlias = (
    TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
)
GetSmsRegistrationResponse: TypeAlias = SmsRegistrationDetail
ResendSmsRegistrationCodeResponse: TypeAlias = (
    SendBrandedCallingEmailVerificationResponse
)
OrderImessageSenderResponse: TypeAlias = ImessageSender
RegisterImessageSenderResponse: TypeAlias = ImessageSender
GetImessageSenderResponse: TypeAlias = ImessageSenderDetail
UpdateImessageSenderResponse: TypeAlias = ImessageSender
CancelImessageSenderResponse: TypeAlias = ImessageSender
CreateImessageOptInLinkResponse: TypeAlias = ImessageOptInLink
ReserveImessageAvailableNumberResponse: TypeAlias = ImessageNumberReservation
GetImessageGroupQuery: TypeAlias = ListEmailSendAsQuery
RemoveImessageGroupParticipantQuery: TypeAlias = ListEmailSendAsQuery
RemoveImessageGroupParticipantResponse: TypeAlias = AddImessageGroupParticipantResponse
AddImessageSandboxContactResponse: TypeAlias = ImessageSandboxContact
RemoveImessageSandboxContactResponse: TypeAlias = DeleteBusinessAgentFaqResponse
ListImessageAudienceItem: TypeAlias = ImessageAudienceContact
ListCommentedPostsItem: TypeAlias = CommentedPost
ListPostCommentsItem: TypeAlias = Comment
CreateCommentResponse: TypeAlias = CreatedComment
CreateCommentReplyResponse: TypeAlias = CreatedComment
CreateCommentPrivateReplyResponse: TypeAlias = SentPrivateReply
UpdateCommentQuery: TypeAlias = CreateCommentReplyQuery
UpdateCommentResponse: TypeAlias = ChangedComment
DeleteCommentQuery: TypeAlias = CreateCommentReplyQuery
LikePostResponse: TypeAlias = PostLike
UnlikePostResponse: TypeAlias = PostLike
ListMentionsItem: TypeAlias = StoredMention
SyncMentionsResponse: TypeAlias = MentionsSyncJob
CreateMentionReplyBody: TypeAlias = DiscordPlatformOptionsPollQuestion
CreateMentionReplyResponse: TypeAlias = AdChangeJobOption1
ListReviewsItem: TypeAlias = Review
GetReviewResponse: TypeAlias = Review
CreateReviewReplyBody: TypeAlias = DiscordPlatformOptionsPollQuestion
CreateReviewReplyResponse: TypeAlias = Review
DeleteReviewReplyResponse: TypeAlias = Review
GetStoreResponse: TypeAlias = Store
ListProductsItem: TypeAlias = Product
CreateProductResponse: TypeAlias = Product
CreateProductOperationBody: TypeAlias = (
    CreateProductOperationBodyOption1 | CreateProductOperationBodyOption2
)
CreateProductOperationResponse: TypeAlias = ProductStateChangeJob | ProductTagsChangeJob
GetProductResponse: TypeAlias = Product
UpdateProductResponse: TypeAlias = Product
DuplicateProductResponse: TypeAlias = Product
UpdateVariantPricesResponse: TypeAlias = CreateVariantsResponse
ChangeProductInventoryResponse: TypeAlias = GetProductInventoryResponse
CreateProductOptionsResponse: TypeAlias = Product
DeleteProductOptionsResponse: TypeAlias = Product
AddProductImagesResponse: TypeAlias = Product
RemoveProductImagesResponse: TypeAlias = Product
ReorderProductImagesBody: TypeAlias = RemoveProductImagesBody
SetProductMetafieldsResponse: TypeAlias = ListProductMetafieldsResponse
ListCollectionsItem: TypeAlias = Collection
CreateCollectionResponse: TypeAlias = Collection
GetCollectionResponse: TypeAlias = Collection
UpdateCollectionResponse: TypeAlias = Collection
ChangeCollectionProductsResponse: TypeAlias = CollectionProductsChangeJob
ReorderCollectionProductsResponse: TypeAlias = ReorderProductImagesResponse
SetCollectionMetafieldsBody: TypeAlias = SetProductMetafieldsBody
SetCollectionMetafieldsResponse: TypeAlias = ListCollectionMetafieldsResponse
DeleteCollectionMetafieldsBody: TypeAlias = DeleteProductMetafieldsBody
DeleteCollectionMetafieldsResponse: TypeAlias = DeleteProductMetafieldsResponse
ChangeCollectionChannelsBody: TypeAlias = ChangeProductChannelsBody
ChangeCollectionChannelsResponse: TypeAlias = ChangeProductChannelsResponse
ListStorePagesQuery: TypeAlias = ListCollectionsQuery
ListStorePagesItem: TypeAlias = StorePage
CreateStorePageResponse: TypeAlias = StorePage
GetStorePageResponse: TypeAlias = StorePage
UpdateStorePageResponse: TypeAlias = StorePage
ListStoreDiscountsQuery: TypeAlias = ListCollectionsQuery
ListStoreDiscountsItem: TypeAlias = StoreDiscount
CreateStoreDiscountResponse: TypeAlias = StoreDiscount
GetStoreDiscountResponse: TypeAlias = StoreDiscount
UpdateStoreDiscountResponse: TypeAlias = StoreDiscount
SetStoreDiscountStateResponse: TypeAlias = StoreDiscount
AddStoreDiscountCodesResponse: TypeAlias = ReorderProductImagesResponse
CreateStoreMenuResponse: TypeAlias = StoreMenu
GetStoreMenuResponse: TypeAlias = StoreMenu
ReplaceStoreMenuResponse: TypeAlias = StoreMenu
ListStoreRedirectsQuery: TypeAlias = ListCollectionsQuery
ListStoreRedirectsItem: TypeAlias = StoreRedirect
CreateStoreRedirectResponse: TypeAlias = StoreRedirect
UpdateStoreRedirectResponse: TypeAlias = StoreRedirect
ListStoreMetaobjectsItem: TypeAlias = StoreMetaobject
CreateStoreMetaobjectResponse: TypeAlias = StoreMetaobject
GetStoreMetaobjectResponse: TypeAlias = StoreMetaobject
UpdateStoreMetaobjectResponse: TypeAlias = StoreMetaobject
DeleteStorePriceListPricesBody: TypeAlias = DeleteVariantsBody
UpsertStoreMarketingActivityResponse: TypeAlias = StoreMarketingActivity
CreateStoreCatalogSyncResponse: TypeAlias = CatalogSyncRunJob
GetStoreCatalogSyncResponse: TypeAlias = CatalogSync
RunStoreCatalogSyncResponse: TypeAlias = CatalogSyncRunJob
ListStoreOrdersItem: TypeAlias = StoreOrder
GetStoreOrderResponse: TypeAlias = StoreOrder
UpdateStoreOrderResponse: TypeAlias = StoreOrder
ValidateStoreOrderRefundResponse: TypeAlias = StoreRefundPreview
ValidateStoreOrderEditResponse: TypeAlias = StoreOrderEditPreview
EditStoreOrderResponse: TypeAlias = OrderEditJob
CancelStoreOrderResponse: TypeAlias = OrderCancelJob
ListStoreCustomersItem: TypeAlias = StoreCustomer
GetStoreCustomerResponse: TypeAlias = StoreCustomer
CreateStoreDraftOrderResponse: TypeAlias = StoreDraftOrder
GetStoreDraftOrderResponse: TypeAlias = StoreDraftOrder
SendStoreDraftOrderInvoiceResponse: TypeAlias = StoreDraftOrder
ListContactsItem: TypeAlias = ListedContact
CreateContactResponse: TypeAlias = CreatedContact
ListContactTagsResponse: TypeAlias = ListAdAccountDsaRecommendationsResponse
ListContactFieldsQuery: TypeAlias = ListContactTagsQuery
CreateContactFieldResponse: TypeAlias = ContactField
UpdateContactFieldResponse: TypeAlias = ContactField
DeleteCustomFieldResponse: TypeAlias = CustomFieldDeleteJob
CreateContactImportResponse: TypeAlias = ContactImportJob
ListContactOptOutsQuery: TypeAlias = ListOAuthAppsQuery
ListContactOptOutsItem: TypeAlias = ContactOptOut
CreateContactOptOutBody: TypeAlias = AddImessageGroupParticipantBody
GetContactResponse: TypeAlias = ContactWithChannels
UpdateContactResponse: TypeAlias = Contact
DeleteContactResponse: TypeAlias = DeletedResource
ListBroadcastsItem: TypeAlias = Broadcast
CreateBroadcastResponse: TypeAlias = CreatedBroadcast
GetBroadcastResponse: TypeAlias = Broadcast
UpdateBroadcastResponse: TypeAlias = Broadcast
DeleteBroadcastResponse: TypeAlias = DeletedResource
ScheduleBroadcastResponse: TypeAlias = Broadcast
CancelBroadcastResponse: TypeAlias = Broadcast
SendBroadcastResponse: TypeAlias = BroadcastSendJob
ListBroadcastRecipientsItem: TypeAlias = BroadcastRecipient
AddBroadcastRecipientsBody: TypeAlias = CreateBroadcastBodyRecipients
AddBroadcastRecipientsResponse: TypeAlias = BroadcastRecipientsAdded
CreateBroadcastRecipientImportResponse: TypeAlias = BroadcastRecipientImportJob
ListCallsItem: TypeAlias = Call
CreateCallResponse: TypeAlias = DialedCall
EstimateCallResponse: TypeAlias = CallEstimate
CreateBrowserCallSessionResponse: TypeAlias = BrowserCallSession
DialFromBrowserSessionResponse: TypeAlias = BrowserDialedCall
CreateInboundBrowserSessionResponse: TypeAlias = InboundBrowserSession
GetCallPermissionsResponse: TypeAlias = CallPermissions
CreateCallPermissionRequestResponse: TypeAlias = CallPermissionRequest
CreateWhatsAppCallResponse: TypeAlias = PlacedWhatsAppCall
EstimateWhatsAppCallResponse: TypeAlias = WhatsAppCallEstimate
GetCallResponse: TypeAlias = Call
EndCallResponse: TypeAlias = CancelPhoneNumberPortInResponse
GetProfileCallLimitsResponse: TypeAlias = ProfileCallLimits
ListCrmContactsItem: TypeAlias = CrmContact
CreateCrmContactResponse: TypeAlias = CrmContact
GetCrmContactResponse: TypeAlias = CrmContact
UpdateCrmContactResponse: TypeAlias = CrmContact
CreateCrmActivityResponse: TypeAlias = CrmActivity
ListCrmDealsItem: TypeAlias = CrmDeal
GetCrmDealQuery: TypeAlias = GetCrmContactQuery
GetCrmDealResponse: TypeAlias = CrmDeal
UpdateCrmDealResponse: TypeAlias = CrmDeal
ListCrmOwnersItem: TypeAlias = CrmOwner
ListConversationsItem: TypeAlias = Conversation
SearchConversationsItem: TypeAlias = ConversationParticipantMatch
GetConversationResponse: TypeAlias = ConversationDetail
UpdateConversationResponse: TypeAlias = UpdatedConversation
DeleteConversationResponse: TypeAlias = DeletedConversation
GetMessengerContactResponse: TypeAlias = MessengerContact
ListConversationMessagesItem: TypeAlias = ListConversationMessagesResponseDataItem
CreateTypingIndicatorResponse: TypeAlias = TypingIndicator
CreateThreadControlChangeResponse: TypeAlias = ThreadControlChange
UpdateMessageResponse: TypeAlias = UpdatedMessage
DeleteMessageResponse: TypeAlias = DeletedResource
CreateMessageReactionResponse: TypeAlias = MessageReaction
DeleteMessageReactionResponse: TypeAlias = DeletedMessageReaction
GetMessageAttachmentResponse: TypeAlias = MessageAttachment
CreateConversationLabelResponse: TypeAlias = ConversationLabelChange
DeleteConversationLabelResponse: TypeAlias = ConversationLabelChange
ListAccountConversationLabelsResponse: TypeAlias = ListConversationLabelsResponse
CreateAccountConversationLabelBody: TypeAlias = UpdateCreativeBody
CreateAccountConversationLabelResponse: TypeAlias = ConversationLabel
DeleteAccountConversationLabelResponse: TypeAlias = DeletedResource
SearchMessagesItem: TypeAlias = MessageSearchHit
SendMessageResponse: TypeAlias = SentMessage
ListCreatorCampaignsItem: TypeAlias = CreatorCampaign
CreateCreatorCampaignResponse: TypeAlias = CreatorCampaign
GetCreatorCampaignQuery: TypeAlias = GetAccountQuery
GetCreatorCampaignResponse: TypeAlias = CreatorCampaign
UpdateCreatorCampaignResponse: TypeAlias = CreatorCampaign
ActivateCreatorCampaignResponse: TypeAlias = CreatorCampaign
PauseCreatorCampaignResponse: TypeAlias = CreatorCampaign
CloseCreatorCampaignResponse: TypeAlias = CreatorCampaign
RaiseCreatorCampaignBudgetResponse: TypeAlias = CreatorCampaign
CreateCreatorCampaignInviteLinkResponse: TypeAlias = CreatorCampaignInviteLink
CreateCreatorCampaignAdjustmentResponse: TypeAlias = CreatorCampaignAdjustment
ListCreatorCampaignParticipantsItem: TypeAlias = CreatorCampaignParticipant
InviteCreatorCampaignParticipantResponse: TypeAlias = CreatorCampaignInvitedParticipant
GetCreatorCampaignParticipantResponse: TypeAlias = CreatorCampaignParticipant
ApproveCreatorCampaignParticipantResponse: TypeAlias = CreatorCampaignParticipant
DenyCreatorCampaignParticipantResponse: TypeAlias = CreatorCampaignParticipant
SuspendCreatorCampaignParticipantResponse: TypeAlias = CreatorCampaignParticipant
ReinstateCreatorCampaignParticipantResponse: TypeAlias = CreatorCampaignParticipant
RemoveCreatorCampaignParticipantResponse: TypeAlias = CreatorCampaignParticipant
ResendCreatorCampaignInviteResponse: TypeAlias = CreatorCampaignParticipant
MoveCreatorCampaignParticipantResponse: TypeAlias = CreatorCampaignParticipantMove
SettleCreatorCampaignParticipantResponse: TypeAlias = CreatorCampaignSettlement
ListCreatorCampaignSubmissionsItem: TypeAlias = CreatorCampaignSubmission
GetCreatorCampaignSubmissionResponse: TypeAlias = CreatorCampaignSubmission
ApproveCreatorCampaignSubmissionResponse: TypeAlias = CreatorCampaignSubmission
RejectCreatorCampaignSubmissionResponse: TypeAlias = CreatorCampaignSubmission
ReopenCreatorCampaignSubmissionResponse: TypeAlias = CreatorCampaignSubmission
ListCreatorCampaignDraftsItem: TypeAlias = CreatorCampaignDraft
GetCreatorCampaignDraftResponse: TypeAlias = CreatorCampaignDraft
ApproveCreatorCampaignDraftResponse: TypeAlias = CreatorCampaignDraft
RejectCreatorCampaignDraftBody: TypeAlias = RejectCreatorCampaignSubmissionBody
RejectCreatorCampaignDraftResponse: TypeAlias = CreatorCampaignDraft
RequestCreatorCampaignDraftRevisionResponse: TypeAlias = CreatorCampaignDraft
ListCreatorCampaignSamplesItem: TypeAlias = CreatorCampaignSample
ApproveCreatorCampaignSampleResponse: TypeAlias = CreatorCampaignSample
DeclineCreatorCampaignSampleBody: TypeAlias = RejectCreatorCampaignSubmissionBody
DeclineCreatorCampaignSampleResponse: TypeAlias = CreatorCampaignSample
ShipCreatorCampaignSampleResponse: TypeAlias = CreatorCampaignSample
ListCreatorCampaignOrdersItem: TypeAlias = CreatorCampaignOrder
ListCreatorCampaignReferralCodesQuery: TypeAlias = ListExternalPostsQuery
ListCreatorCampaignReferralCodesItem: TypeAlias = CreatorCampaignReferralCode
GetCreatorCampaignMetricsItem: TypeAlias = (
    CreatorCampaignMetricsTotals
    | CreatorCampaignMetricsParticipant
    | CreatorCampaignMetricsPost
)
LaunchCreatorCampaignAdsResponse: TypeAlias = CreatorAdsLaunchJob
ListPayoutLedgerEntriesItem: TypeAlias = LedgerEntry
GetPayoutBalancesResponse: TypeAlias = LedgerScopeBalances
ListPayoutPayablesItem: TypeAlias = CreatorPayable
ListPayoutBatchesItem: TypeAlias = PayoutBatch
PreviewPayoutBatchResponse: TypeAlias = PayoutBatchPreview
GetPayoutBatchResponse: TypeAlias = PayoutBatch
ConfirmPayoutBatchResponse: TypeAlias = PayoutBatch
CancelPayoutBatchResponse: TypeAlias = PayoutBatch
GetBalanceResponse: TypeAlias = Balance
ListBalanceTopUpsQuery: TypeAlias = ListExternalPostsQuery
ListBalanceTopUpsItem: TypeAlias = BalanceTopUp
CreateBalanceTopUpResponse: TypeAlias = BalanceTopUpPayment
CreateBalanceHostedTopUpResponse: TypeAlias = BalanceHostedTopUp
PreviewBalanceTopUpResponse: TypeAlias = BalanceTopUpPreview
ConfirmBalanceTopUpResponse: TypeAlias = BalanceTopUp
CancelBalanceTopUpResponse: TypeAlias = BalanceTopUp
GetBalanceTopUpInvoiceResponse: TypeAlias = BalanceTopUpInvoice
GetBalanceTopUpReceiptResponse: TypeAlias = BalanceTopUpReceipt
GetBalanceAutoRechargeResponse: TypeAlias = BalanceAutoRecharge
UpdateBalanceAutoRechargeResponse: TypeAlias = BalanceAutoRecharge
CreateCreatorPortalLinkRecoveryResponse: TypeAlias = CreatorPortalLinkRecovery
GetCreatorPortalResponse: TypeAlias = CreatorPortal
JoinCreatorCampaignResponse: TypeAlias = CreatorPortalJoin
StartCreatorPortalConnectionResponse: TypeAlias = CreatorPortalConnection
RemoveCreatorPortalAccountResponse: TypeAlias = DeletedResource
CreateCreatorPortalSubmissionResponse: TypeAlias = CreatorPortalSubmission
UpdateCreatorPortalSubmissionResponse: TypeAlias = CreatorPortalSparkCode
CreateCreatorPortalDraftUploadResponse: TypeAlias = CreatorPortalDraftUpload
CreateCreatorPortalDraftResponse: TypeAlias = CreatorPortalDraft
CreateCreatorPortalSampleResponse: TypeAlias = CreatorPortalSample
ListCreatorPortalPayoutsQuery: TypeAlias = ListExternalPostsQuery
ListCreatorPortalPayoutsItem: TypeAlias = CreatorPortalPayoutEntry
CreateCreatorPortalPayoutOnboardingResponse: TypeAlias = CreatorPortalPayoutOnboarding
CreateCreatorPortalPayoutLoginResponse: TypeAlias = CreatorPortalPayoutLogin
ListWebhooksQuery: TypeAlias = ListOAuthAppsQuery
ListWebhooksItem: TypeAlias = Webhook
CreateWebhookResponse: TypeAlias = CreatedWebhook
GetWebhookResponse: TypeAlias = Webhook
UpdateWebhookResponse: TypeAlias = Webhook
DeleteWebhookResponse: TypeAlias = DeletedResource
GetWebhookCredentialsResponse: TypeAlias = WebhookCredentials
CreateWebhookTestResponse: TypeAlias = WebhookTest
ListTeamWebhookDeliveriesItem: TypeAlias = TeamWebhookDelivery
ListWebhookDeliveriesItem: TypeAlias = ListWebhookDeliveriesResponseDataItem
GetWebhookDeliveryStatsQuery: TypeAlias = BacktestAutomationDraftQuery
ListLogsItem: TypeAlias = ListLogsResponseDataItem
ListPostLogsQuery: TypeAlias = ListExternalPostsQuery
ListPostLogsResponse: TypeAlias = ListLogsResponse
ListPostLogsItem: TypeAlias = ListLogsResponseDataItem
VerifyAuthResponse: TypeAlias = VerifiedKey
ListTeamMembersQuery: TypeAlias = ListOAuthAppsQuery
ListTeamMembersItem: TypeAlias = TeamMember
RemoveTeamMemberResponse: TypeAlias = RemovedTeamMember | TeamMemberRemovalJob
CreateTeamInvitationsResponse: TypeAlias = LinkInvitation | EmailedInvitations
ResendTeamInvitationResponse: TypeAlias = ResentInvitation
ListTeamAuditLogQuery: TypeAlias = ListOAuthAppsQuery
ListTeamAuditLogItem: TypeAlias = TeamAuditEntry
ListApiKeysItem: TypeAlias = ApiKey
CreateApiKeyResponse: TypeAlias = CreatedApiKey
GetApiKeyResponse: TypeAlias = ApiKey
DeleteApiKeyResponse: TypeAlias = DeletedResource
GetUsageResponse: TypeAlias = Usage
GetCallUsageResponse: TypeAlias = CallUsage
GetMessageUsageResponse: TypeAlias = MessageUsage
GetBillingResponse: TypeAlias = Billing
GetXPricingResponse: TypeAlias = XPricing
ListBillingInvoicesQuery: TypeAlias = ListOAuthAppsQuery
ListBillingInvoicesItem: TypeAlias = BillingInvoice
GetBillingInvoiceReceiptResponse: TypeAlias = BillingInvoiceReceipt
CreateFeedbackResponse: TypeAlias = Feedback
DeleteConnectedAppResponse: TypeAlias = RevokedConnectedApp
ListSupportRunsItem: TypeAlias = SupportRun
CreateSupportRunResponse: TypeAlias = StartedSupportRunJob
GetSupportRunResponse: TypeAlias = SupportRun
CreateVerificationResponse: TypeAlias = CreatedVerification
GetVerificationResponse: TypeAlias = Verification
CreateVerificationCheckBody: TypeAlias = ConfirmManagedBusinessEmailBody
CreateVerificationCheckResponse: TypeAlias = VerificationCheck
ListWorkspacesQuery: TypeAlias = ListOAuthAppsQuery
ListWorkspacesItem: TypeAlias = Workspace
CreateWorkspaceBody: TypeAlias = UpdateCreativeBody
CreateWorkspaceResponse: TypeAlias = Workspace
GetWorkspaceResponse: TypeAlias = Workspace
UpdateWorkspaceBody: TypeAlias = UpdateCreativeBody
UpdateWorkspaceResponse: TypeAlias = Workspace
DeleteWorkspaceResponse: TypeAlias = Workspace
CreateWorkspaceApiKeyResponse: TypeAlias = CreatedApiKey
ListPostsItem: TypeAlias = Post
CreatePostResponse: TypeAlias = Post
ValidatePostBody: TypeAlias = CreatePostBody
ValidatePostResponse: TypeAlias = PostValidation
GetPostQuery: TypeAlias = GetAccountQuery
GetPostResponse: TypeAlias = Post
UpdatePostResponse: TypeAlias = Post
DeletePostResponse: TypeAlias = DeletedResource
CreatePostEditBody: TypeAlias = (
    TwitterPostEdit
    | DiscordPostEdit
    | RedditPostEdit
    | LinkedinPostEdit
    | TelegramPostEdit
    | PinterestPostEdit
    | GooglebusinessPostEdit
    | SlackPostEdit
    | YoutubePostEdit
    | FacebookPostEdit
)
CreatePostEditResponse: TypeAlias = PostEditJob
CreatePostPinResponse: TypeAlias = PostPin
DeletePostPinResponse: TypeAlias = PostPin
UpdatePostCommentSettingsResponse: TypeAlias = PostCommentSettings
CreatePostReviewResponse: TypeAlias = Post
CreatePostRetryResponse: TypeAlias = PublishJob
CreatePostPlatformDeletionResponse: TypeAlias = PostUnpublishJob
UpdatePostRecyclingBody: TypeAlias = PostRecyclingUpdate
UpdatePostRecyclingResponse: TypeAlias = Post
DeletePostRecyclingResponse: TypeAlias = Post
GetJobResponse: TypeAlias = Job
ValidatePostJobResponse: TypeAlias = PostBulkValidationJob
CreatePostJobBody: TypeAlias = (
    PostImportJobRequest | PostDeleteJobRequest | QueueReshuffleJobRequest
)
CreatePostJobResponse: TypeAlias = (
    PostBulkUploadJob | PostBulkDeleteJob | QueueReshuffleJob
)
ValidateMediaBody: TypeAlias = (
    TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
)
ValidateMediaResponse: TypeAlias = MediaValidation
CreateMediaUploadResponse: TypeAlias = MediaUpload
CompleteMediaUploadResponse: TypeAlias = CompletedMediaUpload
CreateMediaUploadLinkResponse: TypeAlias = MediaUploadLink
GetMediaUploadLinkResponse: TypeAlias = MediaUploadLink
CreateMediaPreparationResponse: TypeAlias = MediaPreparationJob
ListProfilesItem: TypeAlias = ListedProfile
CreateProfileResponse: TypeAlias = Profile
GetProfileResponse: TypeAlias = Profile
UpdateProfileResponse: TypeAlias = Profile
DeleteProfileResponse: TypeAlias = ProfileDeleteJob
ListQueuesQuery: TypeAlias = ListOAuthAppsQuery
ListQueuesItem: TypeAlias = Queue
CreateQueueResponse: TypeAlias = Queue
DeleteQueuesResponse: TypeAlias = QueueDeleteAllJob
GetQueueResponse: TypeAlias = Queue
UpdateQueueResponse: TypeAlias = Queue
DeleteQueueResponse: TypeAlias = QueueDeleteJob
ListQueueSlotsResponse: TypeAlias = QueueSlotPreview
GetNextQueueSlotResponse: TypeAlias = NextQueueSlot
ListTrackingEventsItem: TypeAlias = ListTrackingEventsResponseDataItem
DeleteTrackingEventQuery: TypeAlias = GetTrackingEventQuery
CreateTrackingAgenticOrderBody: TypeAlias = (
    CreateTrackingAgenticOrderBodyOption1
    | CreateTrackingAgenticOrderBodyOption2
    | CreateTrackingAgenticOrderBodyOption3
)
CreateTrackingAgenticOrderResponse: TypeAlias = CreateTrackingEventsResponse
ListForwardingRulesItem: TypeAlias = ForwardingRule
CreateForwardingRuleResponse: TypeAlias = ForwardingRule
GetForwardingRuleResponse: TypeAlias = ForwardingRule
UpdateForwardingRuleResponse: TypeAlias = ForwardingRule
ListTrackingSitesQuery: TypeAlias = ListForwardingRulesQuery
ListTrackingSitesItem: TypeAlias = TrackingSite
CreateTrackingSiteBody: TypeAlias = (
    CreateTrackingSiteBodyOption1 | CreateTrackingSiteBodyOption2
)
CreateTrackingSiteResponse: TypeAlias = TrackingSite
GetTrackingSiteResponse: TypeAlias = TrackingSite
UpdateTrackingSiteResponse: TypeAlias = TrackingSite
RotateTrackingSiteKeyResponse: TypeAlias = TrackingSite
GetTrackingSiteDnsSetupResponse: TypeAlias = TrackingSiteDnsSetup
CreateTrackingSiteCheckResponse: TypeAlias = TrackingSiteCheck
CreateTrackingSiteTagManagerInstallResponse: TypeAlias = TrackingSite
CreateTrackingSiteInstallRetryResponse: TypeAlias = TrackingSite
CreateTrackingSiteInstallEmailResponse: TypeAlias = (
    SendBrandedCallingEmailVerificationResponse
)
ListTrackingAdAccountsQuery: TypeAlias = GetTrackingEventQuery
CreateTrackingAdAccountLinkResponse: TypeAlias = TrackingAdAccountLink
ListTrackingLinksItem: TypeAlias = TrackingLink
CreateTrackingLinkResponse: TypeAlias = TrackingLink
GetTrackingLinkResponse: TypeAlias = TrackingLink
UpdateTrackingLinkResponse: TypeAlias = TrackingLink
RotateTrackingLinkPostbackTokenResponse: TypeAlias = TrackingLink
GetTrackingLinkStatsResponse: TypeAlias = TrackingLinkStats
ListConversionsQuery: TypeAlias = ListEmailDraftsQuery
ListConversionsItem: TypeAlias = ListConversionsResponseDataItem
CreateConversionsResponse: TypeAlias = (
    ConversionsSendJobResultOption1 | ConversionsSendJob
)
ListTrackingDestinationsItem: TypeAlias = ListTrackingDestinationsResponseDataItem
CreateTrackingDestinationQuery: TypeAlias = UpdateAdUrlTagsQuery
CreateTrackingDestinationResponse: TypeAlias = (
    CreateTrackingDestinationResponseOption1 | AdChange
)
GetTrackingDestinationResponse: TypeAlias = ListTrackingDestinationsResponseDataItem
UpdateTrackingDestinationResponse: TypeAlias = (
    ListTrackingDestinationsResponseDataItem | AdChange
)
DeleteTrackingDestinationQuery: TypeAlias = UpdateTrackingDestinationQuery
DeleteTrackingDestinationResponse: TypeAlias = AdChange
ListTrackingDestinationCampaignsQuery: TypeAlias = GetTrackingDestinationQuery
LinkTrackingDestinationCampaignsQuery: TypeAlias = UpdateTrackingDestinationQuery
LinkTrackingDestinationCampaignsResponse: TypeAlias = (
    LinkTrackingDestinationCampaignsResponseOption1 | AdChange
)
UnlinkTrackingDestinationCampaignsQuery: TypeAlias = UpdateTrackingDestinationQuery
UnlinkTrackingDestinationCampaignsBody: TypeAlias = LinkTrackingDestinationCampaignsBody
UnlinkTrackingDestinationCampaignsResponse: TypeAlias = (
    LinkTrackingDestinationCampaignsResponseOption1 | AdChange
)
GetEventsOverviewQuery: TypeAlias = GetTrackingEventQuery
CreateConversionAuditBody: TypeAlias = (
    TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
)
CreateConversionAuditResponse: TypeAlias = ConversionAuditScanJob
GetConversionAuditResponse: TypeAlias = ConversionAudit
CreateConversionAuditMonitorBody: TypeAlias = (
    TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data
)
CreateConversionAuditMonitorResponse: TypeAlias = ConversionAuditMonitor
ListTrackingConversionActionsItem: TypeAlias = (
    ListTrackingConversionActionsResponseDataItem
)
CreateTrackingConversionActionQuery: TypeAlias = UpdateAdUrlTagsQuery
CreateTrackingConversionActionResponse: TypeAlias = (
    ListTrackingConversionActionsResponseDataItem | AdChange
)
UpdateTrackingConversionActionQuery: TypeAlias = UpdateTrackingDestinationQuery
UpdateTrackingConversionActionResponse: TypeAlias = (
    ListTrackingConversionActionsResponseDataItem | AdChange
)
DeleteTrackingConversionActionQuery: TypeAlias = UpdateTrackingDestinationQuery
DeleteTrackingConversionActionResponse: TypeAlias = AdChange
ListTrackingGoalsItem: TypeAlias = ListTrackingGoalsResponseDataItem
UpdateTrackingGoalsQuery: TypeAlias = UpdateTrackingDestinationQuery
UpdateTrackingGoalsResponse: TypeAlias = UpdateTrackingGoalsResponseOption1 | AdChange
ListTrackingCustomGoalsQuery: TypeAlias = ListTrackingGoalsQuery
ListTrackingCustomGoalsItem: TypeAlias = ListTrackingCustomGoalsResponseDataItem
CreateTrackingCustomGoalQuery: TypeAlias = UpdateAdUrlTagsQuery
CreateTrackingCustomGoalResponse: TypeAlias = (
    ListTrackingCustomGoalsResponseDataItem | AdChange
)
UpdateTrackingCustomGoalQuery: TypeAlias = UpdateTrackingDestinationQuery
UpdateTrackingCustomGoalResponse: TypeAlias = (
    ListTrackingCustomGoalsResponseDataItem | AdChange
)
DeleteTrackingCustomGoalQuery: TypeAlias = UpdateTrackingDestinationQuery
DeleteTrackingCustomGoalResponse: TypeAlias = AdChange
ListTrackingCustomConversionsQuery: TypeAlias = ListTrackingGoalsQuery
ListTrackingCustomConversionsItem: TypeAlias = (
    ListTrackingCustomConversionsResponseDataItem
)
GetTrackingCustomConversionQuery: TypeAlias = GetTrackingDestinationQuery
GetTrackingCustomConversionResponse: TypeAlias = (
    ListTrackingCustomConversionsResponseDataItem
)
UpdateTrackingCustomConversionQuery: TypeAlias = GetTrackingDestinationQuery
UpdateTrackingCustomConversionResponse: TypeAlias = (
    ListTrackingCustomConversionsResponseDataItem
)
DeleteTrackingCustomConversionQuery: TypeAlias = GetTrackingDestinationQuery
ListTrackingTagsQuery: TypeAlias = ListTrackingGoalsQuery
ListTrackingTagsItem: TypeAlias = ListTrackingTagsResponseDataItem
CreateTrackingTagResponse: TypeAlias = ListTrackingTagsResponseDataItem
GetTrackingTagQuery: TypeAlias = GetTrackingDestinationQuery
GetTrackingTagResponse: TypeAlias = ListTrackingTagsResponseDataItem
UpdateTrackingTagQuery: TypeAlias = GetTrackingDestinationQuery
UpdateTrackingTagResponse: TypeAlias = ListTrackingTagsResponseDataItem
ListTrackingTagEventsQuery: TypeAlias = GetTrackingDestinationQuery
CreateTrackingTagEventResponse: TypeAlias = (
    ListTrackingTagsResponseDataItemEventsOption1Item
)
UpdateTrackingTagEventQuery: TypeAlias = GetTrackingDestinationQuery
UpdateTrackingTagEventResponse: TypeAlias = (
    ListTrackingTagsResponseDataItemEventsOption1Item
)
DeleteTrackingTagEventQuery: TypeAlias = GetTrackingDestinationQuery
GetTrackingTagDiagnosticsQuery: TypeAlias = GetTrackingDestinationQuery
GetTrackingTagAuditQuery: TypeAlias = GetTrackingDestinationQuery
GetTrackingTagAuditResponse: TypeAlias = TrackingTagAudit
ListTrackingTagPartnersQuery: TypeAlias = GetTrackingDestinationQuery
ListTrackingTagUsersQuery: TypeAlias = GetTrackingDestinationQuery
ListTrackingTagUsersResponse: TypeAlias = ListPageUsersResponse
AssignTrackingTagUserQuery: TypeAlias = GetTrackingDestinationQuery
AssignTrackingTagUserResponse: TypeAlias = AssignPageUserResponseOption1
RemoveTrackingTagUserQuery: TypeAlias = GetTrackingDestinationQuery
ListTrackingTagSharedAccountsQuery: TypeAlias = GetTrackingDestinationQuery
ShareTrackingTagQuery: TypeAlias = GetTrackingDestinationQuery
UnshareTrackingTagQuery: TypeAlias = GetTrackingDestinationQuery
GetTrackingTagInstallQuery: TypeAlias = GetTrackingDestinationQuery
GetTrackingTagInstallResponse: TypeAlias = InstallTrackingTagResponse
RemoveTrackingTagInstallQuery: TypeAlias = GetTrackingDestinationQuery
RemoveTrackingTagInstallResponse: TypeAlias = InstallTrackingTagResponse

__all__ = [
    "Account",
    "AccountCapabilities",
    "AccountCapabilitiesAds",
    "AccountCapabilitiesAnalytics",
    "AccountCapabilitiesInbox",
    "AccountCapabilitiesInboxComments",
    "AccountCapabilitiesInboxReviews",
    "AccountCapabilitiesMessagingProfile",
    "AccountCapabilitiesMissingItem",
    "AccountCapabilitiesPosting",
    "AccountCapabilitiesPostingFirstComment",
    "AccountCapabilitiesPostingMedia",
    "AccountCapabilitiesPostingPolls",
    "AccountCapabilitiesPostingPostTypesItem",
    "AccountCapabilitiesPostingPostTypesItemSelectedByOption1",
    "AccountCapabilitiesPostingSchedulingOption1",
    "AccountCapabilitiesPostingTextOption1",
    "AccountCapabilitiesPostingThreadItems",
    "AccountDestination",
    "AccountDisconnectJob",
    "AccountDisconnectJobProgress",
    "AccountDisconnectJobResultOption1",
    "AccountGroup",
    "AccountHealth",
    "AccountHealthAnalyticsSyncOption1",
    "AccountHealthCheck",
    "AccountHealthCheckImapHealthOption1",
    "AccountHealthCheckImapHealthOption1Imap",
    "AccountHealthCheckImapHealthOption1ImapLastErrorOption1",
    "AccountHealthCheckLineWebhookOption1",
    "AccountHealthCheckMailboxOption1",
    "AccountHealthCheckPermissions",
    "AccountHealthCheckPermissionsPostingItem",
    "AccountHealthCheckPlatformConnectionOption1",
    "AccountHealthCheckPlatformConnectionOption1MessagingBlockersOption1Item",
    "AccountHealthCheckPlatformConnectionOption1MetaErrorOption1",
    "AccountHealthCheckSendCapOption1",
    "AccountHealthCheckTokenStatus",
    "AccountHealthMessagingRestrictionOption1",
    "AccountHealthPublishingRestrictionOption1",
    "AccountHealthSummary",
    "AccountInboundActivity",
    "AccountMention",
    "AccountMetricRow",
    "AccountPost",
    "AccountProfileMoveJob",
    "AccountProfileMoveJobResultOption1",
    "AccountRelationship",
    "AccountSettings",
    "AccountSettingsOption1",
    "AccountSettingsOption10",
    "AccountSettingsOption11",
    "AccountSettingsOption11Settings",
    "AccountSettingsOption12",
    "AccountSettingsOption13",
    "AccountSettingsOption1Settings",
    "AccountSettingsOption2",
    "AccountSettingsOption2Settings",
    "AccountSettingsOption3",
    "AccountSettingsOption3Settings",
    "AccountSettingsOption3SettingsQualifiedLeadsOption1",
    "AccountSettingsOption3SettingsSyncIssueOption1",
    "AccountSettingsOption4",
    "AccountSettingsOption4Settings",
    "AccountSettingsOption5",
    "AccountSettingsOption5Settings",
    "AccountSettingsOption6",
    "AccountSettingsOption6Settings",
    "AccountSettingsOption7",
    "AccountSettingsOption7Settings",
    "AccountSettingsOption8",
    "AccountSettingsOption8Settings",
    "AccountSettingsOption9",
    "AccountSettingsOption9Settings",
    "AccountStory",
    "ActivateAutomationResponse",
    "ActivateCreatorCampaignResponse",
    "Ad",
    "AdAccountAdRequest",
    "AdAccountAdRequestAdditionalDescriptionsItemOption2",
    "AdAccountAdRequestAdditionalHeadlinesItemOption2",
    "AdAccountAdRequestAssetGroup",
    "AdAccountAdRequestAssetGroupImages",
    "AdAccountAdRequestAttributionSpecItem",
    "AdAccountAdRequestBehaviorsItem",
    "AdAccountAdRequestBrandIdentity",
    "AdAccountAdRequestCallAssetsItem",
    "AdAccountAdRequestCallAssetsItemAdScheduleItem",
    "AdAccountAdRequestCarouselCardsItem",
    "AdAccountAdRequestCarouselCardsItemVideo",
    "AdAccountAdRequestCatalogIntroCardsItem",
    "AdAccountAdRequestCitiesItem",
    "AdAccountAdRequestCreativesItem",
    "AdAccountAdRequestCustomLocationsItem",
    "AdAccountAdRequestDemandGen",
    "AdAccountAdRequestDemandGenAudience",
    "AdAccountAdRequestDemandGenAudienceAgeRangesItem",
    "AdAccountAdRequestDemandGenCarouselCardsItem",
    "AdAccountAdRequestDemandGenCarouselCardsItemImages",
    "AdAccountAdRequestDemandGenImages",
    "AdAccountAdRequestDynamicCreative",
    "AdAccountAdRequestExcludedLocations",
    "AdAccountAdRequestImages",
    "AdAccountAdRequestKeywordsItemOption2",
    "AdAccountAdRequestManualCpc",
    "AdAccountAdRequestMerchantCenter",
    "AdAccountAdRequestMessageExtensionsItem",
    "AdAccountAdRequestNetworkSettings",
    "AdAccountAdRequestPlacementAssets",
    "AdAccountAdRequestPlacementAssetsRulesItem",
    "AdAccountAdRequestPromotedObject",
    "AdAccountAdRequestRegionsItem",
    "AdAccountAdRequestSitelinksItem",
    "AdAccountAdRequestSmartTargeting",
    "AdAccountAdRequestStructuredSnippetsItem",
    "AdAccountAdRequestTargetImpressionShare",
    "AdAccountAdRequestTargeting",
    "AdAccountAdRequestTargetingCitiesItem",
    "AdAccountAdRequestTargetingExcludedLocations",
    "AdAccountAdRequestTargetingPlacements",
    "AdAccountAdRequestTracking",
    "AdAccountAdRequestTrackingUrlTagsItem",
    "AdAccountAdRequestTranslationsItem",
    "AdAccountAdRequestVideo",
    "AdAccountAdRequestZipsItem",
    "AdAccountBoostRequest",
    "AdAccountBoostRequestBudget",
    "AdAccountBoostRequestPromoCodesItem",
    "AdAccountBoostRequestSchedule",
    "AdAccountBoostRequestSparkPostsItem",
    "AdAccountBoostRequestTargeting",
    "AdAccountBoostRequestTargetingExcludedLocations",
    "AdAccountBoostRequestTargetingLocations",
    "AdAccountBoostRequestTracking",
    "AdAccountCampaignRequest",
    "AdAccountFinance",
    "AdAccountFinanceFundingSourceOption1",
    "AdAccountMessagingAdRequest",
    "AdAccountMessagingAdRequestCreativesItem",
    "AdAccountMessagingAdRequestWelcomeMessage",
    "AdAccountMessagingAdRequestWelcomeMessageQuickRepliesItem",
    "AdAlert",
    "AdAlertEntity",
    "AdAudience",
    "AdAudienceListItem",
    "AdAudienceRequest",
    "AdAudienceRequestOption1",
    "AdAudienceRequestOption2",
    "AdAudienceRequestOption2CompaniesItem",
    "AdAudienceRequestOption3",
    "AdAudienceRequestOption4",
    "AdAudienceRequestOption5",
    "AdAudienceRequestOption6",
    "AdAudienceRequestOption6MatchRulesItem",
    "AdAudienceRequestOption7",
    "AdAudienceRequestOption8",
    "AdAudienceRequestOption9",
    "AdBoostJob",
    "AdChange",
    "AdChangeConfirmedWebhook",
    "AdChangeDiffOption1Item",
    "AdChangeFailedWebhook",
    "AdChangeInput",
    "AdChangeJobOption1",
    "AdChangePreviewOption1",
    "AdChangeStagedWebhook",
    "AdChangeStagedWebhookData",
    "AdChangeStagedWebhookDataObjectOption2",
    "AdChangeSummary",
    "AdChangeSummaryErrorOption1",
    "AdChangeSummaryJobOption1",
    "AdChangeSummaryOutput",
    "AdChangeSummaryTargetOption1",
    "AdChangeTargetOption1",
    "AdCopyJob",
    "AdCopyJobResultOption1",
    "AdCreateJob",
    "AdCreateJobErrorsItem",
    "AdCreateJobErrorsItemDetails",
    "AdCreateJobResultOption1",
    "AdCreateJobResultOption1AdsItem",
    "AdCreateJobResultOption1ManagedReview",
    "AdIssuesInfoOption1Item",
    "AdKeyword",
    "AdKeywordMetricsOption1",
    "AdKeywordQuality",
    "AdLabel",
    "AdLabelOption1",
    "AdLabelOption2",
    "AdMessagingJob",
    "AdMetrics",
    "AdPostOption1",
    "AdPreset",
    "AdPresetWelcomeMessage",
    "AdReviewCheck",
    "AdSearchTerm",
    "AdSet",
    "AdSetAttributionSpecItem",
    "AdSetAudiences",
    "AdSetAudiencesAudienceOption1",
    "AdSetCopyJob",
    "AdSetCopyJobResultOption1",
    "AdSetLearningOption1",
    "AdSetTargeting",
    "AdSetTargetingCreativesItem",
    "AdSetValidation",
    "AdSetValidationResultsItem",
    "AdValidation",
    "AdVideoUploadJob",
    "AdVideoUploadJobResultOption1",
    "AddAudienceUsersBody",
    "AddAudienceUsersBodyUsersItem",
    "AddAudienceUsersBodyUsersItemConsent",
    "AddAudienceUsersResponse",
    "AddBrandedCallingIdentityNumbersBody",
    "AddBrandedCallingIdentityNumbersBodySignature",
    "AddBrandedCallingIdentityNumbersResponse",
    "AddBroadcastRecipientsBody",
    "AddBroadcastRecipientsResponse",
    "AddDiscordMemberRoleBody",
    "AddDiscordMemberRoleResponse",
    "AddEmailSharedMailboxBody",
    "AddEmailSharedMailboxResponse",
    "AddImessageGroupParticipantBody",
    "AddImessageGroupParticipantResponse",
    "AddImessageSandboxContactBody",
    "AddImessageSandboxContactResponse",
    "AddProductImagesBody",
    "AddProductImagesResponse",
    "AddRcsTestDeviceBody",
    "AddRcsTestDeviceResponse",
    "AddStoreDiscountCodesBody",
    "AddStoreDiscountCodesResponse",
    "AddStoreMarketingEngagementBody",
    "AddStoreMarketingEngagementResponse",
    "AddWhatsAppGroupParticipantsBody",
    "AddWhatsAppGroupParticipantsResponse",
    "AddressBookGroup",
    "AddressBookPerson",
    "AdsResultsSettings",
    "AdsResultsSettingsProfit",
    "AdsSyncJob",
    "AdsSyncJobResultOption1",
    "AgenticOrder",
    "AnalyticsOffAccount",
    "AnswerManagedBusinessInfoRequestBody",
    "AnswerManagedBusinessInfoRequestResponse",
    "ApiKey",
    "AppealSmsRegistrationBody",
    "AppealSmsRegistrationResponse",
    "ApplyAdAccountRecommendationsBody",
    "ApplyAdAccountRecommendationsBodyRecommendationsItem",
    "ApplyAdAccountRecommendationsQuery",
    "ApplyAdAccountRecommendationsResponse",
    "ApplyAdAccountRecommendationsResponseOption1",
    "ApproveAutomationApprovalBody",
    "ApproveAutomationApprovalResponse",
    "ApproveCreatorCampaignDraftResponse",
    "ApproveCreatorCampaignParticipantResponse",
    "ApproveCreatorCampaignSampleResponse",
    "ApproveCreatorCampaignSubmissionResponse",
    "ApproveWhatsAppGroupJoinRequestsBody",
    "ApproveWhatsAppGroupJoinRequestsResponse",
    "AskManagedAdsOwnersResponse",
    "AssignAdAccountUserBody",
    "AssignAdAccountUserQuery",
    "AssignAdAccountUserResponse",
    "AssignPageUserBody",
    "AssignPageUserQuery",
    "AssignPageUserResponse",
    "AssignPageUserResponseOption1",
    "AssignTrackingTagUserBody",
    "AssignTrackingTagUserQuery",
    "AssignTrackingTagUserResponse",
    "Automation",
    "AutomationAction",
    "AutomationActionUndo",
    "AutomationAlert",
    "AutomationApproval",
    "AutomationApprovalJob",
    "AutomationApprovalJobResultOption1",
    "AutomationApprovalJobResultOption1Changes",
    "AutomationBacktest",
    "AutomationCatalog",
    "AutomationControls",
    "AutomationControlsAdAccountsItem",
    "AutomationDraftPreview",
    "AutomationDryRunDecision",
    "AutomationDryRunSample",
    "AutomationKeywordMisses",
    "AutomationKeywordMissesSamplesItem",
    "AutomationPreview",
    "AutomationRun",
    "AutomationRunClickedWebhook",
    "AutomationRunComment",
    "AutomationRunCommentPlatformErrorOption1",
    "AutomationRunCompletedWebhook",
    "AutomationRunCompletedWebhookData",
    "AutomationRunCompletedWebhookDataObjectOption2",
    "AutomationRunDetail",
    "AutomationRunDetailComment",
    "AutomationRunDetailCommentPlatformErrorOption1",
    "AutomationRunDetailSteps",
    "AutomationRunDetailSubjectOption1",
    "AutomationRunDetailTraceOption1Item",
    "AutomationRunEvent",
    "AutomationRunExitedWebhook",
    "AutomationRunFailedWebhook",
    "AutomationRunOutput",
    "AutomationRunSteps",
    "AutomationRunSubjectOption1",
    "AutomationTemplate",
    "AutomationTemplateInstall",
    "AutomationTemplateSummary",
    "AutomationTemplateSummaryPublisher",
    "AutomationVersion",
    "AutomationVersionDetail",
    "BacktestAutomationDraftBody",
    "BacktestAutomationDraftQuery",
    "BacktestAutomationDraftResponse",
    "BacktestAutomationQuery",
    "BacktestAutomationResponse",
    "Balance",
    "BalanceAutoRecharge",
    "BalanceHostedTopUp",
    "BalancePendingReleasesItem",
    "BalanceRecentCreditRechargesItem",
    "BalanceTopUp",
    "BalanceTopUpInvoice",
    "BalanceTopUpPayment",
    "BalanceTopUpPayoutBatchOption1",
    "BalanceTopUpPreview",
    "BalanceTopUpReceipt",
    "Billing",
    "BillingBalanceOption1",
    "BillingCaps",
    "BillingInvoice",
    "BillingInvoiceCardOption1",
    "BillingInvoiceReceipt",
    "BillingPeriod",
    "BillingPlan",
    "BillingPlanLimitsOption1",
    "BillingStatus",
    "BlockAccountUserBody",
    "BlockAccountUserResponse",
    "BlockWhatsAppUsersBody",
    "BlockWhatsAppUsersResponse",
    "BlockWhatsAppUsersResponseBlockedItem",
    "BlockWhatsAppUsersResponseFailedItem",
    "Blog",
    "BlogArticle",
    "BlogArticleImageOption1",
    "BlueskyDestination",
    "BlueskyPlatformOptions",
    "BlueskyPostLeg",
    "BookmarkXTweetBody",
    "BookmarkXTweetResponse",
    "Broadcast",
    "BroadcastRecipient",
    "BroadcastRecipientImportJob",
    "BroadcastRecipientsAdded",
    "BroadcastSendJob",
    "BroadcastSendJobResult",
    "BrowseAdAccountTargetingQuery",
    "BrowseAdAccountTargetingResponse",
    "BrowseAdAccountTargetingResponseNodesItem",
    "BrowserCallSession",
    "BrowserDialedCall",
    "BusinessAgentAllowlistEntry",
    "BusinessAgentBudgets",
    "BusinessAgentBudgetsBudgetsItem",
    "BusinessAgentBusinessInformation",
    "BusinessAgentConnector",
    "BusinessAgentConnectorLogs",
    "BusinessAgentConnectorTool",
    "BusinessAgentConnectorToolRun",
    "BusinessAgentEvalCases",
    "BusinessAgentEvalRun",
    "BusinessAgentEvalRunStarted",
    "BusinessAgentEvalSummaries",
    "BusinessAgentEvaluations",
    "BusinessAgentEvent",
    "BusinessAgentEventAccepted",
    "BusinessAgentFaq",
    "BusinessAgentFile",
    "BusinessAgentSettings",
    "BusinessAgentSettingsList",
    "BusinessAgentSkill",
    "BusinessAgentStatus",
    "BusinessAgentStatusManualStepsItem",
    "BusinessAgentTestMessageAnswer",
    "BusinessAgentUiSkill",
    "BusinessAgentWebsite",
    "Calendar",
    "CalendarAvailability",
    "CalendarAvailabilityTimeSlotsItem",
    "CalendarEvent",
    "CalendarEventConferencingOption1",
    "CalendarEventParticipantsItem",
    "CalendarEventReminders",
    "CalendarEventRemindersOverridesItem",
    "CalendarFreeBusy",
    "CalendarFreeBusyBusyOption1Item",
    "CalendarFreeBusyCalendarsItem",
    "CalendarFreeBusyPeopleItem",
    "Call",
    "CallEstimate",
    "CallEstimateBillingIncrementSeconds",
    "CallEstimateBreakdown",
    "CallEstimateRates",
    "CallEstimateRatesMobileOption1",
    "CallEstimateRatesMobileOption1NetworksItem",
    "CallEstimateTrunk",
    "CallPermissionRequest",
    "CallPermissions",
    "CallPermissionsActionsItem",
    "CallPermissionsActionsItemLimitsItem",
    "CallPermissionsPermission",
    "CallUsage",
    "CallUsageGroupsItem",
    "CallUsageTotals",
    "Campaign",
    "CampaignAdSchedule",
    "CampaignAdSchedulePerformance",
    "CampaignAdSchedulePerformanceByDayOfWeekItem",
    "CampaignAdSchedulePerformanceByHourItem",
    "CampaignAdScheduleScheduleItem",
    "CampaignAdScheduleWritten",
    "CampaignAssets",
    "CampaignAssetsAttached",
    "CampaignAssetsBusinessLogosItem",
    "CampaignAssetsBusinessNamesItem",
    "CampaignAssetsCallAssetsItem",
    "CampaignAssetsCalloutsItem",
    "CampaignAssetsImagesItem",
    "CampaignAssetsOtherAssetsItem",
    "CampaignAssetsSitelinksItem",
    "CampaignAssetsStructuredSnippetsItem",
    "CampaignBidding",
    "CampaignBiddingBidSpecOption1",
    "CampaignBudgetOption1",
    "CampaignConversionGoals",
    "CampaignConversionGoalsGoalsItem",
    "CampaignConversionGoalsWritten",
    "CampaignCopyJob",
    "CampaignCopyJobResultOption1",
    "CampaignListItem",
    "CampaignListItemAdSetsItem",
    "CampaignListItemAdSetsItemAdsItem",
    "CampaignListItemDailyItem",
    "CampaignListItemMetrics",
    "CampaignNegativeKeywordListsChanged",
    "CampaignNegativeKeywordsChange",
    "CampaignResultMetric",
    "CampaignResultsUploadJob",
    "CampaignResultsUploadJobResult",
    "CampaignStatusChangeJob",
    "CampaignStatusChangeJobResultOption1",
    "CampaignStatusChangeJobResultOption1ResultsItem",
    "CampaignStatusChangeJobResultOption1Totals",
    "CampaignTargeting",
    "CampaignTargetingDevicesItem",
    "CampaignTargetingLanguagesItem",
    "CampaignTargetingLocationsItem",
    "CancelBalanceTopUpResponse",
    "CancelBroadcastResponse",
    "CancelImessageSenderResponse",
    "CancelPayoutBatchResponse",
    "CancelPhoneNumberPortInResponse",
    "CancelScheduledEmailMessageQuery",
    "CancelScheduledEmailMessageResponse",
    "CancelStoreOrderBody",
    "CancelStoreOrderResponse",
    "CardPayment",
    "CatalogSync",
    "CatalogSyncRunJob",
    "CatalogSyncRunJobResult",
    "ChangeCollectionChannelsBody",
    "ChangeCollectionChannelsResponse",
    "ChangeCollectionProductsBody",
    "ChangeCollectionProductsResponse",
    "ChangeManagedBusinessContactEmailBody",
    "ChangeManagedBusinessContactEmailResponse",
    "ChangeProductChannelsBody",
    "ChangeProductChannelsResponse",
    "ChangeProductInventoryBody",
    "ChangeProductInventoryBodyChangesItem",
    "ChangeProductInventoryResponse",
    "ChangedComment",
    "CheckBrandedCallingIdentityBody",
    "CheckBrandedCallingIdentityBodyAuthorizer",
    "CheckBrandedCallingIdentityBodyReferences",
    "CheckBrandedCallingIdentityBodyReferencesBusinessItem",
    "CheckBrandedCallingIdentityResponse",
    "CheckBrandedCallingIdentityResponseFindingsItem",
    "CheckPhoneNumberKycAddressBody",
    "CheckPhoneNumberKycAddressResponse",
    "CheckPhoneNumberPortabilityBody",
    "CheckPhoneNumberPortabilityResponse",
    "CheckPhoneNumberPortabilityResponseResultsItem",
    "CheckRcsCapabilitiesBody",
    "CheckRcsCapabilitiesResponse",
    "CheckSmsRegistrationBody",
    "CheckSmsRegistrationResponse",
    "ClearWhatsAppConversationalAutomationResponse",
    "CloseCreatorCampaignResponse",
    "CoexistenceHistorySync",
    "Collection",
    "CollectionMetafield",
    "CollectionProductsChangeJob",
    "CollectionProductsChangeJobResultOption1",
    "Comment",
    "CommentFrom",
    "CommentedPost",
    "CompleteConnectionBody",
    "CompleteConnectionResponse",
    "CompleteGoogleBusinessVerificationBody",
    "CompleteGoogleBusinessVerificationResponse",
    "CompleteMediaUploadResponse",
    "CompletedMediaUpload",
    "ConfirmAdChangeResponse",
    "ConfirmBalanceTopUpResponse",
    "ConfirmManagedBusinessEmailBody",
    "ConfirmManagedBusinessEmailResponse",
    "ConfirmPayoutBatchResponse",
    "ConnectImapMailboxBody",
    "ConnectImapMailboxBodyIdentitiesItem",
    "ConnectImapMailboxBodyImap",
    "ConnectImapMailboxResponse",
    "ConnectInvite",
    "ConnectedApp",
    "Connection",
    "ConnectionDomain",
    "ConnectionDomainRecordsItem",
    "ConnectionErrorOption1",
    "ConnectionOptionsOption1Item",
    "ConnectionSettings",
    "ConnectionSettingsWelcomeScreen",
    "ConnectionSettingsWelcomeScreenThemeOption1",
    "Contact",
    "ContactChannel",
    "ContactField",
    "ContactImportJob",
    "ContactImportJobResultOption1",
    "ContactImportJobResultOption1FailedItem",
    "ContactOptOut",
    "ContactWithChannels",
    "Conversation",
    "ConversationDetail",
    "ConversationDetailParticipantsItem",
    "ConversationLabel",
    "ConversationLabelChange",
    "ConversationParticipantMatch",
    "ConversionAudit",
    "ConversionAuditMonitor",
    "ConversionAuditMonitorScoreHistoryItem",
    "ConversionAuditScanJob",
    "ConversionAuditScanJobResultOption1",
    "ConversionAuditScanJobResultOption1NetworksItem",
    "ConversionAuditScanJobResultOption1PublicReportOption1",
    "ConversionAuditScanJobResultOption1TopFixesItem",
    "ConversionsSendJob",
    "ConversionsSendJobResultOption1",
    "ConversionsSendJobResultOption1DropsItem",
    "ConversionsSendJobResultOption1FailuresItem",
    "ConversionsSendJobResultOption1QueuedItem",
    "CreateAccountConversationLabelBody",
    "CreateAccountConversationLabelResponse",
    "CreateAccountDestinationBody",
    "CreateAccountDestinationBodyOption1",
    "CreateAccountDestinationBodyOption2",
    "CreateAccountDestinationResponse",
    "CreateAccountDestinationValidationBody",
    "CreateAccountDestinationValidationBodyServiceArea",
    "CreateAccountDestinationValidationBodyServiceAreaPlaces",
    "CreateAccountDestinationValidationBodyServiceAreaPlacesPlaceInfosItem",
    "CreateAccountDestinationValidationBodyStorefrontAddress",
    "CreateAccountDestinationValidationResponse",
    "CreateAccountGroupBody",
    "CreateAccountGroupResponse",
    "CreateAccountHealthCheckResponse",
    "CreateAccountLeadFormBody",
    "CreateAccountLeadFormQuery",
    "CreateAccountLeadFormResponse",
    "CreateAccountLeadFormResponseOption1",
    "CreateAccountProfileMoveBody",
    "CreateAccountProfileMoveResponse",
    "CreateAdAccountAdBody",
    "CreateAdAccountAdQuery",
    "CreateAdAccountAdResponse",
    "CreateAdAccountAudienceBody",
    "CreateAdAccountAudienceQuery",
    "CreateAdAccountAudienceResponse",
    "CreateAdAccountBidStrategyBody",
    "CreateAdAccountBidStrategyQuery",
    "CreateAdAccountBidStrategyResponse",
    "CreateAdAccountBidStrategyResponseOption1",
    "CreateAdAccountBody",
    "CreateAdAccountBodyOption1",
    "CreateAdAccountBodyOption2",
    "CreateAdAccountBoostBody",
    "CreateAdAccountBoostQuery",
    "CreateAdAccountBoostResponse",
    "CreateAdAccountCampaignBody",
    "CreateAdAccountCampaignQuery",
    "CreateAdAccountCampaignResponse",
    "CreateAdAccountCreativeBody",
    "CreateAdAccountCreativeQuery",
    "CreateAdAccountCreativeResponse",
    "CreateAdAccountExtensionAssetsBody",
    "CreateAdAccountExtensionAssetsBodyOption1",
    "CreateAdAccountExtensionAssetsBodyOption2",
    "CreateAdAccountExtensionAssetsBodyOption3",
    "CreateAdAccountExtensionAssetsBodyOption4",
    "CreateAdAccountExtensionAssetsQuery",
    "CreateAdAccountExtensionAssetsResponse",
    "CreateAdAccountExtensionAssetsResponseOption1",
    "CreateAdAccountFinanceRefreshQuery",
    "CreateAdAccountFinanceRefreshResponse",
    "CreateAdAccountHealthCheckQuery",
    "CreateAdAccountHealthCheckResponse",
    "CreateAdAccountHighDemandPeriodBody",
    "CreateAdAccountHighDemandPeriodQuery",
    "CreateAdAccountHighDemandPeriodResponse",
    "CreateAdAccountHighDemandPeriodResponseOption1",
    "CreateAdAccountImageBody",
    "CreateAdAccountImageQuery",
    "CreateAdAccountImageResponse",
    "CreateAdAccountImageResponseImage",
    "CreateAdAccountKeywordsBody",
    "CreateAdAccountKeywordsQuery",
    "CreateAdAccountKeywordsResponse",
    "CreateAdAccountKeywordsResponseOption1",
    "CreateAdAccountLabelAssignmentsBody",
    "CreateAdAccountLabelAssignmentsQuery",
    "CreateAdAccountLabelAssignmentsResponse",
    "CreateAdAccountLabelAssignmentsResponseOption1",
    "CreateAdAccountLabelBody",
    "CreateAdAccountLabelQuery",
    "CreateAdAccountLabelResponse",
    "CreateAdAccountManagerLinkBody",
    "CreateAdAccountManagerLinkQuery",
    "CreateAdAccountManagerLinkResponse",
    "CreateAdAccountMessagingAdBody",
    "CreateAdAccountMessagingAdQuery",
    "CreateAdAccountMessagingAdResponse",
    "CreateAdAccountNegativeKeywordListBody",
    "CreateAdAccountNegativeKeywordListQuery",
    "CreateAdAccountNegativeKeywordListResponse",
    "CreateAdAccountNegativeKeywordListResponseOption1",
    "CreateAdAccountPreviewBody",
    "CreateAdAccountPreviewQuery",
    "CreateAdAccountPreviewResponse",
    "CreateAdAccountPreviewResponsePreviewsItem",
    "CreateAdAccountReachEstimateBody",
    "CreateAdAccountReachEstimateQuery",
    "CreateAdAccountReachEstimateResponse",
    "CreateAdAccountReachEstimateResponseOption1",
    "CreateAdAccountReachEstimateResponseOption2",
    "CreateAdAccountResponse",
    "CreateAdAccountSharedBudgetBody",
    "CreateAdAccountSharedBudgetQuery",
    "CreateAdAccountSharedBudgetResponse",
    "CreateAdAccountUserInvitationBody",
    "CreateAdAccountUserInvitationQuery",
    "CreateAdAccountUserInvitationResponse",
    "CreateAdAccountVideoBody",
    "CreateAdAccountVideoQuery",
    "CreateAdAccountVideoResponse",
    "CreateAdChangeConfirmationsBody",
    "CreateAdChangeConfirmationsResponse",
    "CreateAdChangeConfirmationsResponseDataItem",
    "CreateAdCopyBody",
    "CreateAdCopyQuery",
    "CreateAdCopyResponse",
    "CreateAdReviewCheckResponse",
    "CreateAdSetCopyBody",
    "CreateAdSetCopyQuery",
    "CreateAdSetCopyResponse",
    "CreateAdsSyncBody",
    "CreateAdsSyncResponse",
    "CreateApiKeyBody",
    "CreateApiKeyResponse",
    "CreateAutomationBody",
    "CreateAutomationDryRunBody",
    "CreateAutomationDryRunResponse",
    "CreateAutomationEnrollmentBody",
    "CreateAutomationEnrollmentResponse",
    "CreateAutomationResponse",
    "CreateAutomationTemplateBody",
    "CreateAutomationTemplateBodyFromOption1",
    "CreateAutomationTemplateBodyFromOption2",
    "CreateAutomationTemplateResponse",
    "CreateBalanceHostedTopUpBody",
    "CreateBalanceHostedTopUpResponse",
    "CreateBalanceTopUpBody",
    "CreateBalanceTopUpResponse",
    "CreateBlogArticleBody",
    "CreateBlogArticleBodySeo",
    "CreateBlogArticleResponse",
    "CreateBlogBody",
    "CreateBlogResponse",
    "CreateBrandedCallingBusinessBody",
    "CreateBrandedCallingBusinessBodyBillingContact",
    "CreateBrandedCallingBusinessBodyOrganizationContact",
    "CreateBrandedCallingBusinessBodyPhysicalAddress",
    "CreateBrandedCallingBusinessResponse",
    "CreateBrandedCallingIdentityBody",
    "CreateBrandedCallingIdentityResponse",
    "CreateBrandedCallingLinkBody",
    "CreateBrandedCallingLinkResponse",
    "CreateBroadcastBody",
    "CreateBroadcastBodyMessage",
    "CreateBroadcastBodyMessageAttachmentsItem",
    "CreateBroadcastBodyRecipients",
    "CreateBroadcastBodySegmentFilters",
    "CreateBroadcastBodyTemplate",
    "CreateBroadcastBodyTemplateVariableMappingValue",
    "CreateBroadcastRecipientImportBody",
    "CreateBroadcastRecipientImportResponse",
    "CreateBroadcastResponse",
    "CreateBrowserCallSessionResponse",
    "CreateBusinessAgentAllowlistEntryBody",
    "CreateBusinessAgentAllowlistEntryResponse",
    "CreateBusinessAgentConnectorBody",
    "CreateBusinessAgentConnectorBodyAuthConfig",
    "CreateBusinessAgentConnectorBodyAuthConfigApiKey",
    "CreateBusinessAgentConnectorBodyAuthConfigApiKeyHeadersItem",
    "CreateBusinessAgentConnectorBodyAuthConfigOauth2ClientCredentials",
    "CreateBusinessAgentConnectorBodyUserAuthInjectionConfig",
    "CreateBusinessAgentConnectorCredentialsBody",
    "CreateBusinessAgentConnectorCredentialsBodyOption1",
    "CreateBusinessAgentConnectorCredentialsBodyOption2",
    "CreateBusinessAgentConnectorCredentialsBodyOption3",
    "CreateBusinessAgentConnectorCredentialsResponse",
    "CreateBusinessAgentConnectorResponse",
    "CreateBusinessAgentConnectorToolBody",
    "CreateBusinessAgentConnectorToolRefreshResponse",
    "CreateBusinessAgentConnectorToolResponse",
    "CreateBusinessAgentConnectorToolRunBody",
    "CreateBusinessAgentConnectorToolRunResponse",
    "CreateBusinessAgentEvalRunBody",
    "CreateBusinessAgentEvalRunResponse",
    "CreateBusinessAgentEventBody",
    "CreateBusinessAgentEventResponse",
    "CreateBusinessAgentFaqBody",
    "CreateBusinessAgentFaqResponse",
    "CreateBusinessAgentFileBody",
    "CreateBusinessAgentFileResponse",
    "CreateBusinessAgentOnboardingResponse",
    "CreateBusinessAgentSkillBody",
    "CreateBusinessAgentSkillResponse",
    "CreateBusinessAgentTestMessageBody",
    "CreateBusinessAgentTestMessageResponse",
    "CreateBusinessAgentUiSkillBody",
    "CreateBusinessAgentUiSkillResponse",
    "CreateBusinessAgentWebsiteBody",
    "CreateBusinessAgentWebsiteResponse",
    "CreateBusinessPartnerBody",
    "CreateBusinessPartnerResponse",
    "CreateBusinessPartnerResponsePartner",
    "CreateCalendarAvailabilityQueryBody",
    "CreateCalendarAvailabilityQueryBodyBuffer",
    "CreateCalendarAvailabilityQueryBodyParticipantsItem",
    "CreateCalendarAvailabilityQueryBodyParticipantsItemOpenHoursItem",
    "CreateCalendarAvailabilityQueryResponse",
    "CreateCalendarEventBody",
    "CreateCalendarEventBodyConferencingOption2",
    "CreateCalendarEventBodyParticipantsItem",
    "CreateCalendarEventBodyReminders",
    "CreateCalendarEventBodyRemindersOverridesItem",
    "CreateCalendarEventResponse",
    "CreateCalendarEventRsvpBody",
    "CreateCalendarEventRsvpResponse",
    "CreateCalendarFreeBusyQueryBody",
    "CreateCalendarFreeBusyQueryBodyAccountsItem",
    "CreateCalendarFreeBusyQueryResponse",
    "CreateCallBody",
    "CreateCallPermissionRequestBody",
    "CreateCallPermissionRequestResponse",
    "CreateCallResponse",
    "CreateCampaignAssetsBody",
    "CreateCampaignAssetsQuery",
    "CreateCampaignAssetsResponse",
    "CreateCampaignCopyBody",
    "CreateCampaignCopyQuery",
    "CreateCampaignCopyResponse",
    "CreateCampaignResultsUploadBody",
    "CreateCampaignResultsUploadBodyRowsItem",
    "CreateCampaignResultsUploadResponse",
    "CreateCampaignStatusChangeBody",
    "CreateCampaignStatusChangeBodyCampaignsItem",
    "CreateCampaignStatusChangeQuery",
    "CreateCampaignStatusChangeResponse",
    "CreateCollectionBody",
    "CreateCollectionResponse",
    "CreateCommentBody",
    "CreateCommentPrivateReplyBody",
    "CreateCommentPrivateReplyResponse",
    "CreateCommentReplyBody",
    "CreateCommentReplyQuery",
    "CreateCommentReplyResponse",
    "CreateCommentResponse",
    "CreateConnectionBody",
    "CreateConnectionBodyOption1",
    "CreateConnectionBodyOption10",
    "CreateConnectionBodyOption11",
    "CreateConnectionBodyOption12",
    "CreateConnectionBodyOption13",
    "CreateConnectionBodyOption14",
    "CreateConnectionBodyOption15",
    "CreateConnectionBodyOption16",
    "CreateConnectionBodyOption17",
    "CreateConnectionBodyOption18",
    "CreateConnectionBodyOption19",
    "CreateConnectionBodyOption2",
    "CreateConnectionBodyOption20",
    "CreateConnectionBodyOption21",
    "CreateConnectionBodyOption22",
    "CreateConnectionBodyOption23",
    "CreateConnectionBodyOption24",
    "CreateConnectionBodyOption25",
    "CreateConnectionBodyOption26",
    "CreateConnectionBodyOption27",
    "CreateConnectionBodyOption28",
    "CreateConnectionBodyOption29",
    "CreateConnectionBodyOption3",
    "CreateConnectionBodyOption30",
    "CreateConnectionBodyOption31",
    "CreateConnectionBodyOption32",
    "CreateConnectionBodyOption33",
    "CreateConnectionBodyOption34",
    "CreateConnectionBodyOption35",
    "CreateConnectionBodyOption36",
    "CreateConnectionBodyOption37",
    "CreateConnectionBodyOption38",
    "CreateConnectionBodyOption39",
    "CreateConnectionBodyOption4",
    "CreateConnectionBodyOption40",
    "CreateConnectionBodyOption41",
    "CreateConnectionBodyOption42",
    "CreateConnectionBodyOption43",
    "CreateConnectionBodyOption5",
    "CreateConnectionBodyOption6",
    "CreateConnectionBodyOption7",
    "CreateConnectionBodyOption8",
    "CreateConnectionBodyOption9",
    "CreateConnectionCodeBody",
    "CreateConnectionCodeResponse",
    "CreateConnectionDomainBody",
    "CreateConnectionDomainCheckResponse",
    "CreateConnectionDomainResponse",
    "CreateConnectionInviteBody",
    "CreateConnectionInviteResponse",
    "CreateConnectionOrganizationBody",
    "CreateConnectionOrganizationBodyOption1",
    "CreateConnectionOrganizationBodyOption2",
    "CreateConnectionOrganizationCheckBody",
    "CreateConnectionOrganizationCheckResponse",
    "CreateConnectionOrganizationResponse",
    "CreateConnectionResponse",
    "CreateContactBody",
    "CreateContactBodyChannel",
    "CreateContactFieldBody",
    "CreateContactFieldResponse",
    "CreateContactImportBody",
    "CreateContactImportBodyContactsItem",
    "CreateContactImportResponse",
    "CreateContactOptOutBody",
    "CreateContactOptOutResponse",
    "CreateContactResponse",
    "CreateConversationLabelBody",
    "CreateConversationLabelResponse",
    "CreateConversationReadResponse",
    "CreateConversionAdjustmentsBody",
    "CreateConversionAdjustmentsBodyAdjustmentsItem",
    "CreateConversionAdjustmentsBodyAdjustmentsItemUser",
    "CreateConversionAdjustmentsResponse",
    "CreateConversionAdjustmentsResponseFailuresItem",
    "CreateConversionAuditBody",
    "CreateConversionAuditMonitorBody",
    "CreateConversionAuditMonitorResponse",
    "CreateConversionAuditResponse",
    "CreateConversionsBody",
    "CreateConversionsBodyEventsItemOption2",
    "CreateConversionsResponse",
    "CreateCreatorCampaignAdjustmentBody",
    "CreateCreatorCampaignAdjustmentResponse",
    "CreateCreatorCampaignBody",
    "CreateCreatorCampaignBodyAutoPayoutOption1",
    "CreateCreatorCampaignBodyBrandingOption1",
    "CreateCreatorCampaignBodyCaps",
    "CreateCreatorCampaignBodyEconomicsOption1",
    "CreateCreatorCampaignBodyEconomicsOption2",
    "CreateCreatorCampaignBodyEconomicsOption2ViewBonuses",
    "CreateCreatorCampaignBodyEconomicsOption2ViewBonusesTiersItem",
    "CreateCreatorCampaignBodyEconomicsOption3",
    "CreateCreatorCampaignBodyEconomicsOption3Commission",
    "CreateCreatorCampaignBodyEconomicsOption4",
    "CreateCreatorCampaignBodyEconomicsOption5",
    "CreateCreatorCampaignBodyEconomicsOption6",
    "CreateCreatorCampaignInviteLinkResponse",
    "CreateCreatorCampaignResponse",
    "CreateCreatorPortalDraftBody",
    "CreateCreatorPortalDraftResponse",
    "CreateCreatorPortalDraftUploadBody",
    "CreateCreatorPortalDraftUploadResponse",
    "CreateCreatorPortalLinkRecoveryBody",
    "CreateCreatorPortalLinkRecoveryResponse",
    "CreateCreatorPortalPayoutLoginResponse",
    "CreateCreatorPortalPayoutOnboardingBody",
    "CreateCreatorPortalPayoutOnboardingResponse",
    "CreateCreatorPortalSampleBody",
    "CreateCreatorPortalSampleBodyShippingAddress",
    "CreateCreatorPortalSampleResponse",
    "CreateCreatorPortalSubmissionBody",
    "CreateCreatorPortalSubmissionResponse",
    "CreateCrmActivityBody",
    "CreateCrmActivityResponse",
    "CreateCrmContactBody",
    "CreateCrmContactResponse",
    "CreateCustomEndpointTestResponse",
    "CreateDiscordEventBody",
    "CreateDiscordEventBodyEntityOption1",
    "CreateDiscordEventBodyEntityOption2",
    "CreateDiscordEventBodyEntityOption3",
    "CreateDiscordEventResponse",
    "CreateDiscordRoleBody",
    "CreateDiscordRoleResponse",
    "CreateDiscordThreadBody",
    "CreateDiscordThreadResponse",
    "CreateEmailDraftBody",
    "CreateEmailDraftBodyAttachmentsItem",
    "CreateEmailDraftResponse",
    "CreateEmailLabelBody",
    "CreateEmailLabelResponse",
    "CreateEmailSignatureBody",
    "CreateEmailSignatureResponse",
    "CreateExternalPostsSyncBody",
    "CreateExternalPostsSyncResponse",
    "CreateFeedbackBody",
    "CreateFeedbackBodyAgent",
    "CreateFeedbackResponse",
    "CreateFileFolderBody",
    "CreateFileFolderResponse",
    "CreateFileShareLinkBody",
    "CreateFileShareLinkResponse",
    "CreateForwardingRuleBody",
    "CreateForwardingRuleBodyValueOverrideOption2",
    "CreateForwardingRuleResponse",
    "CreateGoogleBusinessMediaBody",
    "CreateGoogleBusinessMediaResponse",
    "CreateGoogleBusinessPlaceActionBody",
    "CreateGoogleBusinessPlaceActionResponse",
    "CreateImessageGroupBody",
    "CreateImessageGroupResponse",
    "CreateImessageOptInLinkBody",
    "CreateImessageOptInLinkResponse",
    "CreateInboundBrowserSessionBody",
    "CreateInboundBrowserSessionResponse",
    "CreateLeadBody",
    "CreateLeadFormTestLeadBody",
    "CreateLeadFormTestLeadResponse",
    "CreateLeadResponse",
    "CreateLeadResponseOption1",
    "CreateManagedAdsDocumentUploadBody",
    "CreateManagedAdsDocumentUploadResponse",
    "CreateManagedBusinessBody",
    "CreateManagedBusinessResponse",
    "CreateMediaPreparationBody",
    "CreateMediaPreparationResponse",
    "CreateMediaUploadBody",
    "CreateMediaUploadLinkResponse",
    "CreateMediaUploadResponse",
    "CreateMentionReplyBody",
    "CreateMentionReplyResponse",
    "CreateMessageReactionBody",
    "CreateMessageReactionResponse",
    "CreateMetricReportBody",
    "CreateMetricReportResponse",
    "CreateOAuthAppBody",
    "CreateOAuthAppCheckResponse",
    "CreateOAuthAppResponse",
    "CreatePayoutBatchBody",
    "CreatePayoutBatchResponse",
    "CreatePhoneNumberKycLinkBody",
    "CreatePhoneNumberKycLinkBodyBranding",
    "CreatePhoneNumberKycLinkResponse",
    "CreatePhoneNumberPortInBody",
    "CreatePhoneNumberPortInBodyEndUser",
    "CreatePhoneNumberPortInBodyRequirementsItem",
    "CreatePhoneNumberPortInResponse",
    "CreatePhoneNumberPortInResponseOrdersItem",
    "CreatePickerSessionBody",
    "CreatePickerSessionResponse",
    "CreatePostBody",
    "CreatePostEditBody",
    "CreatePostEditResponse",
    "CreatePostJobBody",
    "CreatePostJobResponse",
    "CreatePostPinBody",
    "CreatePostPinResponse",
    "CreatePostPlatformDeletionBody",
    "CreatePostPlatformDeletionResponse",
    "CreatePostResponse",
    "CreatePostRetryBody",
    "CreatePostRetryBodyPlatformsItem",
    "CreatePostRetryResponse",
    "CreatePostReviewBody",
    "CreatePostReviewResponse",
    "CreateProductBody",
    "CreateProductBodyVariantsItem",
    "CreateProductOperationBody",
    "CreateProductOperationBodyOption1",
    "CreateProductOperationBodyOption2",
    "CreateProductOperationResponse",
    "CreateProductOptionsBody",
    "CreateProductOptionsResponse",
    "CreateProductResponse",
    "CreateProfileBody",
    "CreateProfileResponse",
    "CreateQueueBody",
    "CreateQueueBodySlotsItem",
    "CreateQueueResponse",
    "CreateRcsAgentBody",
    "CreateRcsAgentBodyBrand",
    "CreateRcsAgentBodyBrandAddress",
    "CreateRcsAgentBodyBrandContact",
    "CreateRcsAgentBodyProfile",
    "CreateRcsAgentBodyProfileEmail",
    "CreateRcsAgentBodyProfilePhone",
    "CreateRcsAgentBodyProfileWebsite",
    "CreateRcsAgentResponse",
    "CreateReviewReplyBody",
    "CreateReviewReplyResponse",
    "CreateSearchConsoleUrlInspectionBody",
    "CreateSearchConsoleUrlInspectionResponse",
    "CreateSipTrunkBody",
    "CreateSipTrunkResponse",
    "CreateSmsRegistrationBody",
    "CreateSmsRegistrationBodyBrand",
    "CreateSmsRegistrationBodyCampaign",
    "CreateSmsRegistrationBodyTollFree",
    "CreateSmsRegistrationLinkBody",
    "CreateSmsRegistrationLinkResponse",
    "CreateSmsRegistrationResponse",
    "CreateSmsSenderIdBody",
    "CreateSmsSenderIdResponse",
    "CreateStockWatchBody",
    "CreateStockWatchResponse",
    "CreateStoreCatalogSyncBody",
    "CreateStoreCatalogSyncResponse",
    "CreateStoreDiscountBody",
    "CreateStoreDiscountResponse",
    "CreateStoreDraftOrderBody",
    "CreateStoreDraftOrderBodyDiscount",
    "CreateStoreDraftOrderBodyLineItemsItemOption2",
    "CreateStoreDraftOrderBodyShipping",
    "CreateStoreDraftOrderResponse",
    "CreateStoreMenuBody",
    "CreateStoreMenuResponse",
    "CreateStoreMetaobjectBody",
    "CreateStoreMetaobjectResponse",
    "CreateStoreOrderRefundBody",
    "CreateStoreOrderRefundResponse",
    "CreateStorePageBody",
    "CreateStorePageResponse",
    "CreateStoreRedirectBody",
    "CreateStoreRedirectResponse",
    "CreateSupportRunBody",
    "CreateSupportRunBodyContext",
    "CreateSupportRunResponse",
    "CreateTargetingPresetBody",
    "CreateTargetingPresetResponse",
    "CreateTeamInvitationsBody",
    "CreateTeamInvitationsResponse",
    "CreateThreadControlChangeBody",
    "CreateThreadControlChangeResponse",
    "CreateTrackingAdAccountLinkBody",
    "CreateTrackingAdAccountLinkResponse",
    "CreateTrackingAgenticOrderBody",
    "CreateTrackingAgenticOrderBodyOption1",
    "CreateTrackingAgenticOrderBodyOption1Agent",
    "CreateTrackingAgenticOrderBodyOption1Buyer",
    "CreateTrackingAgenticOrderBodyOption2",
    "CreateTrackingAgenticOrderBodyOption3",
    "CreateTrackingAgenticOrderResponse",
    "CreateTrackingConversionActionBody",
    "CreateTrackingConversionActionQuery",
    "CreateTrackingConversionActionResponse",
    "CreateTrackingCustomConversionBody",
    "CreateTrackingCustomConversionResponse",
    "CreateTrackingCustomGoalBody",
    "CreateTrackingCustomGoalQuery",
    "CreateTrackingCustomGoalResponse",
    "CreateTrackingDestinationBody",
    "CreateTrackingDestinationBodyValue",
    "CreateTrackingDestinationQuery",
    "CreateTrackingDestinationResponse",
    "CreateTrackingDestinationResponseOption1",
    "CreateTrackingEventsBody",
    "CreateTrackingEventsBodyDestinationsItem",
    "CreateTrackingEventsBodyEventsItem",
    "CreateTrackingEventsBodyEventsItemAgent",
    "CreateTrackingEventsBodyEventsItemConsent",
    "CreateTrackingEventsBodyEventsItemItemsItem",
    "CreateTrackingEventsBodyEventsItemMessaging",
    "CreateTrackingEventsBodyEventsItemUser",
    "CreateTrackingEventsBodyEventsItemUserClickIds",
    "CreateTrackingEventsResponse",
    "CreateTrackingEventsResponseDestinationsItem",
    "CreateTrackingEventsResponseDestinationsItemProcessingRequestsItem",
    "CreateTrackingEventsResponseDestinationsItemSkippedItem",
    "CreateTrackingLinkBody",
    "CreateTrackingLinkBodyDestinationsItem",
    "CreateTrackingLinkResponse",
    "CreateTrackingSiteBody",
    "CreateTrackingSiteBodyOption1",
    "CreateTrackingSiteBodyOption2",
    "CreateTrackingSiteCheckBody",
    "CreateTrackingSiteCheckResponse",
    "CreateTrackingSiteInstallEmailBody",
    "CreateTrackingSiteInstallEmailResponse",
    "CreateTrackingSiteInstallRetryResponse",
    "CreateTrackingSiteResponse",
    "CreateTrackingSiteTagManagerInstallBody",
    "CreateTrackingSiteTagManagerInstallResponse",
    "CreateTrackingTagBody",
    "CreateTrackingTagEventBody",
    "CreateTrackingTagEventResponse",
    "CreateTrackingTagResponse",
    "CreateTypingIndicatorResponse",
    "CreateVariantsBody",
    "CreateVariantsResponse",
    "CreateVerificationBody",
    "CreateVerificationCheckBody",
    "CreateVerificationCheckResponse",
    "CreateVerificationResponse",
    "CreateWebhookBody",
    "CreateWebhookRedeliveryResponse",
    "CreateWebhookResponse",
    "CreateWebhookSubscriptionRepairResponse",
    "CreateWebhookTestBody",
    "CreateWebhookTestResponse",
    "CreateWhatsAppCallBody",
    "CreateWhatsAppCallResponse",
    "CreateWhatsAppFlowBody",
    "CreateWhatsAppFlowResponse",
    "CreateWhatsAppGroupBody",
    "CreateWhatsAppGroupInviteLinkResponse",
    "CreateWhatsAppGroupResponse",
    "CreateWhatsAppTemplateBody",
    "CreateWhatsAppTemplateBodyComponentsItemOption1",
    "CreateWhatsAppTemplateBodyComponentsItemOption1Example",
    "CreateWhatsAppTemplateBodyComponentsItemOption1ExampleHeaderTextNamedParamsItem",
    "CreateWhatsAppTemplateBodyComponentsItemOption2",
    "CreateWhatsAppTemplateBodyComponentsItemOption2Example",
    "CreateWhatsAppTemplateBodyComponentsItemOption3",
    "CreateWhatsAppTemplateBodyComponentsItemOption4",
    "CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption1",
    "CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption2",
    "CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption3",
    "CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption4",
    "CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption5",
    "CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption6",
    "CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption7",
    "CreateWhatsAppTemplateBodyComponentsItemOption4ButtonsItemOption8",
    "CreateWhatsAppTemplateBodyComponentsItemOption5",
    "CreateWhatsAppTemplateBodyComponentsItemOption5LimitedTimeOffer",
    "CreateWhatsAppTemplateBodyComponentsItemOption6",
    "CreateWhatsAppTemplateBodyComponentsItemOption6CardsItem",
    "CreateWhatsAppTemplateResponse",
    "CreateWorkspaceApiKeyBody",
    "CreateWorkspaceApiKeyResponse",
    "CreateWorkspaceBody",
    "CreateWorkspaceResponse",
    "CreateYouTubeVideoEditBody",
    "CreateYouTubeVideoEditResponse",
    "CreatedAdAccountCampaign",
    "CreatedApiKey",
    "CreatedBroadcast",
    "CreatedBroadcastRecipientsOption1",
    "CreatedComment",
    "CreatedContact",
    "CreatedContactChannelOption1",
    "CreatedVerification",
    "CreatedWebhook",
    "CreativeRequest",
    "CreativeRequestCarouselCardsItem",
    "CreatorAdsLaunchJob",
    "CreatorAdsLaunchJobResultOption1",
    "CreatorAdsLaunchJobResultOption1ResultsItem",
    "CreatorCampaign",
    "CreatorCampaignAdjustment",
    "CreatorCampaignDraft",
    "CreatorCampaignDraftVersionsItem",
    "CreatorCampaignInviteLink",
    "CreatorCampaignInvitedParticipant",
    "CreatorCampaignMetricsParticipant",
    "CreatorCampaignMetricsParticipantAds",
    "CreatorCampaignMetricsParticipantCreator",
    "CreatorCampaignMetricsPost",
    "CreatorCampaignMetricsPostAds",
    "CreatorCampaignMetricsTotals",
    "CreatorCampaignMetricsTotalsAds",
    "CreatorCampaignMetricsTotalsAuthenticityItem",
    "CreatorCampaignMetricsTotalsOrders",
    "CreatorCampaignMetricsTotalsSpend",
    "CreatorCampaignMetricsTotalsViews",
    "CreatorCampaignOrder",
    "CreatorCampaignParticipant",
    "CreatorCampaignParticipantAccountsItem",
    "CreatorCampaignParticipantBalances",
    "CreatorCampaignParticipantCreator",
    "CreatorCampaignParticipantMove",
    "CreatorCampaignParticipantMoveSubmissions",
    "CreatorCampaignParticipantPayout",
    "CreatorCampaignPayTerms",
    "CreatorCampaignReferralCode",
    "CreatorCampaignSample",
    "CreatorCampaignSettlement",
    "CreatorCampaignSubmission",
    "CreatorCampaignSubmissionCreator",
    "CreatorCampaignSubmissionSamplesItem",
    "CreatorPayable",
    "CreatorPortal",
    "CreatorPortalAccountsItem",
    "CreatorPortalCampaign",
    "CreatorPortalConnection",
    "CreatorPortalDraft",
    "CreatorPortalDraftUpload",
    "CreatorPortalJoin",
    "CreatorPortalLinkRecovery",
    "CreatorPortalParticipant",
    "CreatorPortalPayoutEntry",
    "CreatorPortalPayoutLogin",
    "CreatorPortalPayoutOnboarding",
    "CreatorPortalPayouts",
    "CreatorPortalSample",
    "CreatorPortalSparkCode",
    "CreatorPortalSubmission",
    "CreatorPortalSubmissionsItem",
    "CrmActivity",
    "CrmContact",
    "CrmDeal",
    "CrmOwner",
    "CrosspostDiscordMessageResponse",
    "CustomEndpointTest",
    "CustomFieldDeleteJob",
    "CustomFieldDeleteJobResultOption1",
    "DeactivateRcsAgentResponse",
    "DeactivateSmsRegistrationResponse",
    "DeclareEmailSendAsBody",
    "DeclareEmailSendAsResponse",
    "DeclineCreatorCampaignSampleBody",
    "DeclineCreatorCampaignSampleResponse",
    "DefaultDestination",
    "DeleteAccountConversationLabelResponse",
    "DeleteAccountGroupResponse",
    "DeleteAccountQuery",
    "DeleteAccountResponse",
    "DeleteAdAccountExtensionAssetQuery",
    "DeleteAdAccountExtensionAssetResponse",
    "DeleteAdAccountLabelAssignmentsBody",
    "DeleteAdAccountLabelAssignmentsQuery",
    "DeleteAdAccountLabelAssignmentsResponse",
    "DeleteAdAccountLabelAssignmentsResponseOption1",
    "DeleteAdAccountLabelQuery",
    "DeleteAdAccountLabelResponse",
    "DeleteAdAccountNegativeKeywordListQuery",
    "DeleteAdAccountNegativeKeywordListResponse",
    "DeleteAdAccountUserInvitationApprovalQuery",
    "DeleteAdAccountUserInvitationApprovalResponse",
    "DeleteAdAccountUserInvitationQuery",
    "DeleteAdAccountUserInvitationResponse",
    "DeleteAdAccountVideoQuery",
    "DeleteAdAccountVideoResponse",
    "DeleteAdQuery",
    "DeleteAdResponse",
    "DeleteAdSetQuery",
    "DeleteAdSetResponse",
    "DeleteApiKeyResponse",
    "DeleteAudienceQuery",
    "DeleteAudienceResponse",
    "DeleteAutomationEnrollmentResponse",
    "DeleteAutomationResponse",
    "DeleteAutomationTemplateResponse",
    "DeleteBlogArticleResponse",
    "DeleteBlogResponse",
    "DeleteBrandedCallingBusinessResponse",
    "DeleteBrandedCallingIdentityResponse",
    "DeleteBroadcastResponse",
    "DeleteBusinessAgentAllowlistEntryResponse",
    "DeleteBusinessAgentBusinessInformationResponse",
    "DeleteBusinessAgentConnectorResponse",
    "DeleteBusinessAgentConnectorToolResponse",
    "DeleteBusinessAgentFaqResponse",
    "DeleteBusinessAgentFileResponse",
    "DeleteBusinessAgentSkillResponse",
    "DeleteBusinessAgentUiSkillResponse",
    "DeleteBusinessAgentWebsiteResponse",
    "DeleteCalendarEventQuery",
    "DeleteCalendarEventResponse",
    "DeleteCampaignAssetsBody",
    "DeleteCampaignAssetsQuery",
    "DeleteCampaignAssetsResponse",
    "DeleteCampaignQuery",
    "DeleteCampaignResponse",
    "DeleteCollectionMetafieldsBody",
    "DeleteCollectionMetafieldsResponse",
    "DeleteCollectionResponse",
    "DeleteCommentQuery",
    "DeleteCommentResponse",
    "DeleteConnectedAppResponse",
    "DeleteConnectionDomainResponse",
    "DeleteConnectionInviteResponse",
    "DeleteConnectionOrganizationResponse",
    "DeleteContactOptOutQuery",
    "DeleteContactOptOutResponse",
    "DeleteContactResponse",
    "DeleteConversationLabelResponse",
    "DeleteConversationResponse",
    "DeleteCreativeQuery",
    "DeleteCreativeResponse",
    "DeleteCustomFieldResponse",
    "DeleteDiscordEventResponse",
    "DeleteDiscordMessageResponse",
    "DeleteDiscordRoleResponse",
    "DeleteEmailDraftQuery",
    "DeleteEmailDraftResponse",
    "DeleteEmailLabelQuery",
    "DeleteEmailLabelResponse",
    "DeleteEmailSignatureResponse",
    "DeleteFileQuery",
    "DeleteFileResponse",
    "DeleteGoogleBusinessMediaResponse",
    "DeleteGoogleBusinessPlaceActionResponse",
    "DeleteKeywordQuery",
    "DeleteKeywordResponse",
    "DeleteLeadFormQuery",
    "DeleteLeadFormResponse",
    "DeleteLeadFormTestLeadQuery",
    "DeleteLeadFormTestLeadResponse",
    "DeleteLeadFormTestLeadsQuery",
    "DeleteLeadFormTestLeadsResponse",
    "DeleteLeadQuery",
    "DeleteLeadResponse",
    "DeleteLeadResponseDeleted",
    "DeleteMessageReactionResponse",
    "DeleteMessageResponse",
    "DeleteOAuthAppQuery",
    "DeleteOAuthAppResponse",
    "DeletePostPinQuery",
    "DeletePostPinResponse",
    "DeletePostRecyclingResponse",
    "DeletePostResponse",
    "DeleteProductMetafieldsBody",
    "DeleteProductMetafieldsResponse",
    "DeleteProductOptionsBody",
    "DeleteProductOptionsResponse",
    "DeleteProfileResponse",
    "DeleteQueueResponse",
    "DeleteQueuesResponse",
    "DeleteReviewReplyResponse",
    "DeleteSipTrunkResponse",
    "DeleteSmsSenderIdResponse",
    "DeleteStockWatchResponse",
    "DeleteStoreCatalogSyncResponse",
    "DeleteStoreDiscountResponse",
    "DeleteStoreMarketingActivityResponse",
    "DeleteStoreMenuResponse",
    "DeleteStoreMetaobjectResponse",
    "DeleteStorePageResponse",
    "DeleteStorePriceListPricesBody",
    "DeleteStorePriceListPricesResponse",
    "DeleteStoreRedirectResponse",
    "DeleteTrackingConversionActionQuery",
    "DeleteTrackingConversionActionResponse",
    "DeleteTrackingCustomConversionQuery",
    "DeleteTrackingCustomGoalQuery",
    "DeleteTrackingCustomGoalResponse",
    "DeleteTrackingDestinationQuery",
    "DeleteTrackingDestinationResponse",
    "DeleteTrackingEventQuery",
    "DeleteTrackingEventResponse",
    "DeleteTrackingTagEventQuery",
    "DeleteTrackingTagEventResponse",
    "DeleteVariantsBody",
    "DeleteVariantsResponse",
    "DeleteWebhookResponse",
    "DeleteWhatsAppFlowResponse",
    "DeleteWhatsAppGroupResponse",
    "DeleteWhatsAppSandboxSessionResponse",
    "DeleteWhatsAppTemplateResponse",
    "DeleteWorkspaceQuery",
    "DeleteWorkspaceResponse",
    "DeletedBlogArticle",
    "DeletedConversation",
    "DeletedMessageReaction",
    "DeletedResource",
    "DenyCreatorCampaignParticipantResponse",
    "DestinationBoard",
    "DestinationChannel",
    "DestinationLocation",
    "DestinationLocationValidation",
    "DestinationMember",
    "DestinationOrganization",
    "DestinationPage",
    "DestinationPageInstagramAccountOption1",
    "DestinationPlaylist",
    "DestinationScheduledFor",
    "DialFromBrowserSessionBody",
    "DialFromBrowserSessionResponse",
    "DialedCall",
    "DisablePhoneNumberSmsResponse",
    "DisablePhoneNumberVoiceResponse",
    "DisableWhatsAppCallingResponse",
    "DiscordDestination",
    "DiscordDirectMessage",
    "DiscordMember",
    "DiscordMemberRole",
    "DiscordMemberUser",
    "DiscordMessage",
    "DiscordPin",
    "DiscordPlatformOptions",
    "DiscordPlatformOptionsEmbedsItem",
    "DiscordPlatformOptionsEmbedsItemAuthor",
    "DiscordPlatformOptionsEmbedsItemFieldsItem",
    "DiscordPlatformOptionsEmbedsItemFooter",
    "DiscordPlatformOptionsPoll",
    "DiscordPlatformOptionsPollAnswersItem",
    "DiscordPlatformOptionsPollAnswersItemPollMedia",
    "DiscordPlatformOptionsPollAnswersItemPollMediaEmoji",
    "DiscordPlatformOptionsPollQuestion",
    "DiscordPlatformOptionsThreadFromMessage",
    "DiscordPostEdit",
    "DiscordPostLeg",
    "DiscordRole",
    "DiscordScheduledEvent",
    "DiscordThread",
    "DiscoverImapSettingsBody",
    "DiscoverImapSettingsResponse",
    "DismissAdAccountAlertQuery",
    "DismissAdAccountAlertResponse",
    "DismissAdAccountRecommendationsBody",
    "DismissAdAccountRecommendationsQuery",
    "DismissAdAccountRecommendationsResponse",
    "DownloadEmailAttachmentQuery",
    "DownloadFileQuery",
    "DuplicateAutomationBody",
    "DuplicateAutomationResponse",
    "DuplicateProductBody",
    "DuplicateProductResponse",
    "EditStoreOrderBody",
    "EditStoreOrderResponse",
    "EmailDraft",
    "EmailDraftAttachmentsItem",
    "EmailDraftClean",
    "EmailDraftCleanForwardedOption1",
    "EmailDraftCleanRemoved",
    "EmailDraftFromOption1",
    "EmailFolder",
    "EmailLabel",
    "EmailLabelColorOption1",
    "EmailMessage",
    "EmailSendAsIdentity",
    "EmailSendAsIdentitySignatureOption1",
    "EmailSharedMailbox",
    "EmailSignature",
    "EmailThread",
    "EmailThreadWithMessages",
    "EmailedInvitations",
    "EmailedInvitationsResultsItem",
    "EmailedInvitationsSummary",
    "EnablePhoneNumberSmsResponse",
    "EnablePhoneNumberVoiceBody",
    "EnablePhoneNumberVoiceResponse",
    "EnableWhatsAppCallingBody",
    "EnableWhatsAppCallingResponse",
    "EndCallResponse",
    "Error",
    "ErrorError",
    "ErrorErrorDetailsOption1",
    "ErrorErrorDetailsOption10",
    "ErrorErrorDetailsOption10Fix",
    "ErrorErrorDetailsOption10HeldLoginOption1",
    "ErrorErrorDetailsOption10HeldLoginOption2",
    "ErrorErrorDetailsOption11",
    "ErrorErrorDetailsOption11BusinessesItem",
    "ErrorErrorDetailsOption11CandidatesItem",
    "ErrorErrorDetailsOption11LeftBehindItem",
    "ErrorErrorDetailsOption11UsesItem",
    "ErrorErrorDetailsOption12",
    "ErrorErrorDetailsOption12EnrollmentsItem",
    "ErrorErrorDetailsOption12ErrorsItem",
    "ErrorErrorDetailsOption12FailedItem",
    "ErrorErrorDetailsOption12FilesItem",
    "ErrorErrorDetailsOption12InstallationsItem",
    "ErrorErrorDetailsOption12InstallationsItemError",
    "ErrorErrorDetailsOption12MentionsItem",
    "ErrorErrorDetailsOption13",
    "ErrorErrorDetailsOption13Stages",
    "ErrorErrorDetailsOption13Suggestion",
    "ErrorErrorDetailsOption14",
    "ErrorErrorDetailsOption14AddressSuggestionsItem",
    "ErrorErrorDetailsOption2",
    "ErrorErrorDetailsOption3",
    "ErrorErrorDetailsOption4",
    "ErrorErrorDetailsOption5",
    "ErrorErrorDetailsOption6",
    "ErrorErrorDetailsOption6ProblemsItem",
    "ErrorErrorDetailsOption7",
    "ErrorErrorDetailsOption8",
    "ErrorErrorDetailsOption9",
    "ErrorErrorDetailsOption9CreatedObjectsItem",
    "ErrorErrorDetailsOption9UnconfirmedWrite",
    "ErrorErrorIssuesItem",
    "EstimateCallQuery",
    "EstimateCallResponse",
    "EstimateWhatsAppCallQuery",
    "EstimateWhatsAppCallResponse",
    "EventsDaily",
    "EventsDailyBreakdown",
    "EventsDailyBreakdownAgentsItem",
    "EventsDailyBreakdownAssistantsItem",
    "EventsDailyBreakdownAssistantsItemCreditValue",
    "EventsDailyBreakdownCampaignsItem",
    "EventsDailyBreakdownEventsItem",
    "EventsDailyBreakdownSourcesItem",
    "EventsDailyDaysItem",
    "EventsDailyDuplicatesRemovedOption1",
    "EventsDailyPixelMissedOption1Item",
    "EventsDailyPixelMissedOption1ItemDaysItem",
    "EventsDailyPlatformsItem",
    "EventsDailyPlatformsItemDaysItem",
    "EventsDailyPrevious",
    "EventsDailyTotals",
    "EventsOverview",
    "EventsOverviewEventNamesItem",
    "EventsOverviewPlatformsItem",
    "EventsOverviewPlatformsItemDroppedToday",
    "EventsOverviewPlatformsItemWarningsItem",
    "EventsOverviewSitesItem",
    "EventsOverviewSitesItemTotalsValue",
    "EventsOverviewSourcesItem",
    "EventsOverviewToday",
    "EventsOverviewWebsiteOption1",
    "EventsOverviewWebsiteOption1StepsItem",
    "ExternalPost",
    "ExternalPostMediaItem",
    "ExternalPostsSyncJob",
    "ExternalPostsSyncJobResultOption1",
    "ExternalPostsSyncJobResultOption1PostOption1",
    "ExternalPostsSyncJobResultOption1Synced",
    "FacebookAlbum",
    "FacebookBlockedUser",
    "FacebookDestination",
    "FacebookPageInfo",
    "FacebookPlatformOptions",
    "FacebookPlatformOptionsCarouselCardsItem",
    "FacebookPostEdit",
    "FacebookPostEditOptions",
    "FacebookPostLeg",
    "Feedback",
    "FetchGoogleBusinessVerificationOptionsBody",
    "FetchGoogleBusinessVerificationOptionsResponse",
    "File",
    "FileShareLink",
    "FinishedJob",
    "FinishedJobOption1",
    "FinishedJobOption10",
    "FinishedJobOption10ResultOption1",
    "FinishedJobOption11",
    "FinishedJobOption11ResultOption1",
    "FinishedJobOption12",
    "FinishedJobOption12ResultOption1",
    "FinishedJobOption13",
    "FinishedJobOption13ResultOption1",
    "FinishedJobOption14",
    "FinishedJobOption14ResultOption1",
    "FinishedJobOption15",
    "FinishedJobOption15ResultOption1",
    "FinishedJobOption16",
    "FinishedJobOption16ResultOption1",
    "FinishedJobOption17",
    "FinishedJobOption17ResultOption1",
    "FinishedJobOption17ResultOption1ResultsItem",
    "FinishedJobOption17ResultOption1Totals",
    "FinishedJobOption18",
    "FinishedJobOption18ResultOption1",
    "FinishedJobOption19",
    "FinishedJobOption19ResultOption1",
    "FinishedJobOption19ResultOption1CreatedItem",
    "FinishedJobOption19ResultOption1FailedItem",
    "FinishedJobOption1Progress",
    "FinishedJobOption1ResultOption1",
    "FinishedJobOption1ResultOption1PostOption1",
    "FinishedJobOption1ResultOption1Synced",
    "FinishedJobOption2",
    "FinishedJobOption20",
    "FinishedJobOption20ResultOption1",
    "FinishedJobOption21",
    "FinishedJobOption21ResultOption1",
    "FinishedJobOption22",
    "FinishedJobOption22ResultOption1",
    "FinishedJobOption23",
    "FinishedJobOption23ResultOption1",
    "FinishedJobOption23ResultOption1FailedItem",
    "FinishedJobOption24",
    "FinishedJobOption25",
    "FinishedJobOption25ResultOption1",
    "FinishedJobOption26",
    "FinishedJobOption26ResultOption1",
    "FinishedJobOption26ResultOption1Subtotal",
    "FinishedJobOption27",
    "FinishedJobOption27ResultOption1",
    "FinishedJobOption28",
    "FinishedJobOption28ResultOption1",
    "FinishedJobOption29",
    "FinishedJobOption29ErrorsItem",
    "FinishedJobOption29ErrorsItemDetails",
    "FinishedJobOption29ErrorsItemDetailsCreatedObjectsItem",
    "FinishedJobOption29ResultOption1",
    "FinishedJobOption29ResultOption1AdsItem",
    "FinishedJobOption29ResultOption1ManagedReview",
    "FinishedJobOption2ResultOption1",
    "FinishedJobOption3",
    "FinishedJobOption30",
    "FinishedJobOption31",
    "FinishedJobOption32",
    "FinishedJobOption32ResultOption1",
    "FinishedJobOption33",
    "FinishedJobOption33ResultOption1",
    "FinishedJobOption33ResultOption1ResultsItem",
    "FinishedJobOption34",
    "FinishedJobOption34ResultOption1",
    "FinishedJobOption35",
    "FinishedJobOption35ResultOption1",
    "FinishedJobOption36",
    "FinishedJobOption36ResultOption1",
    "FinishedJobOption36ResultOption1NetworksItem",
    "FinishedJobOption36ResultOption1PublicReportOption1",
    "FinishedJobOption36ResultOption1Report",
    "FinishedJobOption36ResultOption1ReportPlatformsItem",
    "FinishedJobOption36ResultOption1TopFixesItem",
    "FinishedJobOption37",
    "FinishedJobOption37ResultOption1",
    "FinishedJobOption37ResultOption1Changes",
    "FinishedJobOption38",
    "FinishedJobOption38ResultOption1",
    "FinishedJobOption39",
    "FinishedJobOption39ResultOption1",
    "FinishedJobOption39ResultOption1DropsItem",
    "FinishedJobOption39ResultOption1FailuresItem",
    "FinishedJobOption39ResultOption1QueuedItem",
    "FinishedJobOption3ResultOption1",
    "FinishedJobOption4",
    "FinishedJobOption40",
    "FinishedJobOption40ResultOption1",
    "FinishedJobOption41",
    "FinishedJobOption4ResultOption1",
    "FinishedJobOption4ResultOption1FailedItem",
    "FinishedJobOption5",
    "FinishedJobOption5ResultOption1",
    "FinishedJobOption6",
    "FinishedJobOption6ResultOption1",
    "FinishedJobOption6ResultOption1FailedItem",
    "FinishedJobOption7",
    "FinishedJobOption7ResultOption1",
    "FinishedJobOption8",
    "FinishedJobOption8ResultOption1",
    "FinishedJobOption9",
    "FinishedJobOption9ResultOption1",
    "FollowXUserBody",
    "FollowXUserResponse",
    "ForwardEmailMessageBody",
    "ForwardEmailMessageResponse",
    "ForwardingRule",
    "ForwardingRuleEventValuesOption1Value",
    "ForwardingRuleValueConditionOption1",
    "ForwardingRuleValueOverride",
    "GenerateKeywordIdeasBody",
    "GenerateKeywordIdeasQuery",
    "GenerateKeywordIdeasResponse",
    "GenerateKeywordIdeasResponsePaging",
    "GeoRestriction",
    "GetAccountAdminConsentUrlQuery",
    "GetAccountAdminConsentUrlResponse",
    "GetAccountCapabilitiesResponse",
    "GetAccountGroupResponse",
    "GetAccountHealthResponse",
    "GetAccountMentionQuery",
    "GetAccountMentionResponse",
    "GetAccountMetricsItem",
    "GetAccountMetricsQuery",
    "GetAccountMetricsResponse",
    "GetAccountMetricsResponseMeta",
    "GetAccountQuery",
    "GetAccountRelationshipQuery",
    "GetAccountRelationshipResponse",
    "GetAccountResponse",
    "GetAccountSettingsResponse",
    "GetAdAccountAppAuthorizationQuery",
    "GetAdAccountAppAuthorizationResponse",
    "GetAdAccountDsaDefaultsQuery",
    "GetAdAccountDsaDefaultsResponse",
    "GetAdAccountHealthQuery",
    "GetAdAccountHealthResponse",
    "GetAdAccountHealthResponseBlockersItem",
    "GetAdAccountHealthResponseChecksItem",
    "GetAdAccountMetricsQuery",
    "GetAdAccountMetricsResponse",
    "GetAdAccountMetricsResponseDailyItem",
    "GetAdAccountMetricsResponseMeta",
    "GetAdAccountNegativeKeywordListQuery",
    "GetAdAccountNegativeKeywordListResponse",
    "GetAdAccountResponse",
    "GetAdAccountSavedAudienceQuery",
    "GetAdAccountSavedAudienceResponse",
    "GetAdAccountValueRuleSetQuery",
    "GetAdAccountValueRuleSetResponse",
    "GetAdAccountVideoQuery",
    "GetAdAccountVideoResponse",
    "GetAdChangeResponse",
    "GetAdMediaQuery",
    "GetAdMediaResponse",
    "GetAdMediaResponseMediaItem",
    "GetAdMetricsQuery",
    "GetAdMetricsResponse",
    "GetAdMetricsResponseDataItem",
    "GetAdMetricsResponseDataItemSummary",
    "GetAdMetricsResponseMeta",
    "GetAdPreviewsQuery",
    "GetAdPreviewsResponse",
    "GetAdPreviewsResponsePreviewsItem",
    "GetAdQuery",
    "GetAdResponse",
    "GetAdSetAudiencesResponse",
    "GetAdSetMetricsItem",
    "GetAdSetMetricsQuery",
    "GetAdSetMetricsResponse",
    "GetAdSetMetricsResponseDataItem",
    "GetAdSetResponse",
    "GetAdSetTargetingResponse",
    "GetAdSmartPlusReviewResponse",
    "GetAdUrlTagsResponse",
    "GetApiKeyResponse",
    "GetAudienceResponse",
    "GetAutomationApprovalResponse",
    "GetAutomationCatalogResponse",
    "GetAutomationControlsResponse",
    "GetAutomationDryRunSampleResponse",
    "GetAutomationQuery",
    "GetAutomationResponse",
    "GetAutomationRunResponse",
    "GetAutomationTemplateResponse",
    "GetAutomationVersionResponse",
    "GetBalanceAutoRechargeResponse",
    "GetBalanceResponse",
    "GetBalanceTopUpInvoiceResponse",
    "GetBalanceTopUpReceiptResponse",
    "GetBillingInvoiceReceiptResponse",
    "GetBillingResponse",
    "GetBlogArticleResponse",
    "GetBlogResponse",
    "GetBrandedCallingBusinessResponse",
    "GetBrandedCallingIdentityResponse",
    "GetBroadcastResponse",
    "GetBusinessAgentBudgetResponse",
    "GetBusinessAgentBusinessInformationResponse",
    "GetBusinessAgentConnectorLogsQuery",
    "GetBusinessAgentConnectorLogsResponse",
    "GetBusinessAgentConnectorResponse",
    "GetBusinessAgentConnectorToolResponse",
    "GetBusinessAgentEvalRunResponse",
    "GetBusinessAgentEventResponse",
    "GetBusinessAgentFaqResponse",
    "GetBusinessAgentFileResponse",
    "GetBusinessAgentResponse",
    "GetBusinessAgentSettingsQuery",
    "GetBusinessAgentSettingsResponse",
    "GetBusinessAgentSkillResponse",
    "GetBusinessAgentUiSkillResponse",
    "GetBusinessAgentWebsiteResponse",
    "GetCalendarEventQuery",
    "GetCalendarEventResponse",
    "GetCallPermissionsQuery",
    "GetCallPermissionsResponse",
    "GetCallRecordingResponse",
    "GetCallResponse",
    "GetCallUsageQuery",
    "GetCallUsageResponse",
    "GetCampaignAdScheduleQuery",
    "GetCampaignAdScheduleResponse",
    "GetCampaignBiddingResponse",
    "GetCampaignConversionGoalsResponse",
    "GetCampaignMetricsItem",
    "GetCampaignMetricsQuery",
    "GetCampaignMetricsResponse",
    "GetCampaignMetricsResponseDataItem",
    "GetCampaignMetricsResponseDataItemDailyItem",
    "GetCampaignMetricsResponseDataItemMetrics",
    "GetCampaignMetricsResponseMeta",
    "GetCampaignResponse",
    "GetCampaignTargetingResponse",
    "GetCatalogBatchQuery",
    "GetCatalogBatchResponse",
    "GetCatalogProductQuery",
    "GetCatalogProductResponse",
    "GetCatalogQuery",
    "GetCatalogResponse",
    "GetCollectionResponse",
    "GetConnectionDomainResponse",
    "GetConnectionInviteResponse",
    "GetConnectionOrganizationResponse",
    "GetConnectionResponse",
    "GetConnectionSettingsResponse",
    "GetContactResponse",
    "GetConversationResponse",
    "GetConversionAuditResponse",
    "GetCreativeQuery",
    "GetCreativeResponse",
    "GetCreatorCampaignDraftResponse",
    "GetCreatorCampaignMetricsItem",
    "GetCreatorCampaignMetricsQuery",
    "GetCreatorCampaignMetricsResponse",
    "GetCreatorCampaignMetricsResponseMeta",
    "GetCreatorCampaignMetricsResponseMetaAdResultsOption1",
    "GetCreatorCampaignMetricsResponseMetaAdResultsOption1Capabilities",
    "GetCreatorCampaignParticipantResponse",
    "GetCreatorCampaignQuery",
    "GetCreatorCampaignResponse",
    "GetCreatorCampaignSubmissionResponse",
    "GetCreatorPortalResponse",
    "GetCrmContactQuery",
    "GetCrmContactResponse",
    "GetCrmDealQuery",
    "GetCrmDealResponse",
    "GetDiscordEventResponse",
    "GetDiscordMemberResponse",
    "GetEmailDraftQuery",
    "GetEmailDraftResponse",
    "GetEmailMessageQuery",
    "GetEmailMessageResponse",
    "GetEmailSignatureResponse",
    "GetEmailThreadQuery",
    "GetEmailThreadResponse",
    "GetEventsDailyQuery",
    "GetEventsDailyResponse",
    "GetEventsDailyResponseMeta",
    "GetEventsDeliveryAccuracyQuery",
    "GetEventsDeliveryAccuracyResponse",
    "GetEventsDeliveryAccuracyResponseDataItem",
    "GetEventsDeliveryAccuracyResponseDataItemDeliveries",
    "GetEventsDeliveryAccuracyResponseDataItemFailureReasonsItem",
    "GetEventsDeliveryAccuracyResponseDataItemMatch",
    "GetEventsOverviewQuery",
    "GetEventsOverviewResponse",
    "GetEventsOverviewResponseMeta",
    "GetFileQuery",
    "GetFileResponse",
    "GetForwardingRuleResponse",
    "GetGoogleAnalyticsMetadataQuery",
    "GetGoogleAnalyticsMetadataResponse",
    "GetGoogleBusinessAttributesResponse",
    "GetGoogleBusinessFoodMenusResponse",
    "GetGoogleBusinessLocationQuery",
    "GetGoogleBusinessLocationResponse",
    "GetGoogleBusinessServicesResponse",
    "GetGoogleBusinessVerificationsResponse",
    "GetHashtagQuery",
    "GetHashtagResponse",
    "GetHubSpotContactPropertiesResponse",
    "GetImessageGroupQuery",
    "GetImessageGroupResponse",
    "GetImessageSenderResponse",
    "GetInboxMetricsItem",
    "GetInboxMetricsQuery",
    "GetInboxMetricsResponse",
    "GetInboxMetricsResponseMeta",
    "GetInsightsMetricsItem",
    "GetInsightsMetricsQuery",
    "GetInsightsMetricsResponse",
    "GetInsightsMetricsResponseMeta",
    "GetInsightsMetricsResponseMetaUnavailableMetricsItem",
    "GetInsightsMetricsResponseMetaUnitsValue",
    "GetInsightsMetricsResponseMetaVideo",
    "GetJobResponse",
    "GetJobResultItem",
    "GetJobResultQuery",
    "GetJobResultResponse",
    "GetLeadFormQuery",
    "GetLeadFormResponse",
    "GetLogBreakdownQuery",
    "GetLogBreakdownResponse",
    "GetLogBreakdownResponseMeta",
    "GetLogTimeseriesQuery",
    "GetLogTimeseriesResponse",
    "GetLogTimeseriesResponseMeta",
    "GetManagedAdAccountMerchantCenterResponse",
    "GetManagedAdAccountPageResponse",
    "GetManagedAdAccountResponse",
    "GetManagedAdBudgetResponse",
    "GetManagedAdSpendStatementQuery",
    "GetManagedAdSpendStatementResponse",
    "GetManagedAdsCapabilitiesResponse",
    "GetManagedBusinessResponse",
    "GetMediaUploadLinkResponse",
    "GetMessageAttachmentResponse",
    "GetMessageUsageQuery",
    "GetMessageUsageResponse",
    "GetMessagingProfileResponse",
    "GetMessengerContactResponse",
    "GetMetricsCatalogQuery",
    "GetMetricsCatalogResponse",
    "GetNextQueueSlotResponse",
    "GetOAuthAppResponse",
    "GetPageInfoResponse",
    "GetPayoutBalancesQuery",
    "GetPayoutBalancesResponse",
    "GetPayoutBatchResponse",
    "GetPhoneNumberAvailabilityQuery",
    "GetPhoneNumberAvailabilityResponse",
    "GetPhoneNumberAvailabilityResponseAreas",
    "GetPhoneNumberAvailabilityResponseAreasInStockItem",
    "GetPhoneNumberAvailabilityResponseAreasOutOfStockItem",
    "GetPhoneNumberAvailabilityResponseAreasPreOrderItem",
    "GetPhoneNumberClaimResponse",
    "GetPhoneNumberKycFormQuery",
    "GetPhoneNumberKycFormResponse",
    "GetPhoneNumberKycFormResponseFieldsItem",
    "GetPhoneNumberKycFormResponseReusableOption1",
    "GetPhoneNumberKycFormResponseReusableOption1DetailsItem",
    "GetPhoneNumberKycFormResponseReusableOption1OptionsItem",
    "GetPhoneNumberPortInClaimResponse",
    "GetPhoneNumberPortInCountryRequirementsQuery",
    "GetPhoneNumberPortInCountryRequirementsResponse",
    "GetPhoneNumberPortInRequirementsResponse",
    "GetPhoneNumberRemediationResponse",
    "GetPhoneNumberRemediationResponseExisting",
    "GetPhoneNumberRemediationResponseExistingAddressOption1",
    "GetPhoneNumberRemediationResponseFieldsItem",
    "GetPhoneNumberResponse",
    "GetPhoneNumberVoiceResponse",
    "GetPhoneNumberVoiceResponseBusinessHoursItem",
    "GetPhoneNumberVoiceResponseIvrOptionsItem",
    "GetPostMetricsItem",
    "GetPostMetricsQuery",
    "GetPostMetricsResponse",
    "GetPostMetricsResponseMeta",
    "GetPostMetricsResponseMetaMetricsSample",
    "GetPostQuery",
    "GetPostResponse",
    "GetProductInventoryResponse",
    "GetProductResponse",
    "GetProfileCallLimitsResponse",
    "GetProfileLookupQuery",
    "GetProfileLookupResponse",
    "GetProfileResponse",
    "GetPublishingLimitsQuery",
    "GetPublishingLimitsResponse",
    "GetQueueResponse",
    "GetRcsAgentResponse",
    "GetResultsSettingsResponse",
    "GetReviewResponse",
    "GetScheduledEmailMessageQuery",
    "GetScheduledEmailMessageResponse",
    "GetSharedAutomationTemplateResponse",
    "GetSipTrunkResponse",
    "GetSipTrunkResponseNumbersItem",
    "GetSmsRegistrationResponse",
    "GetSoundResponse",
    "GetStoreCatalogSyncResponse",
    "GetStoreCustomerResponse",
    "GetStoreDiscountResponse",
    "GetStoreDraftOrderResponse",
    "GetStoreMenuResponse",
    "GetStoreMetaobjectResponse",
    "GetStoreOrderResponse",
    "GetStorePageResponse",
    "GetStoreResponse",
    "GetSupportRunResponse",
    "GetTargetingPresetResponse",
    "GetTrackingCustomConversionQuery",
    "GetTrackingCustomConversionResponse",
    "GetTrackingDestinationQuery",
    "GetTrackingDestinationResponse",
    "GetTrackingEventQuery",
    "GetTrackingEventResponse",
    "GetTrackingEventResponseAfterItem",
    "GetTrackingEventResponseDeliveriesItem",
    "GetTrackingEventResponseEvent",
    "GetTrackingEventResponseTouchesItem",
    "GetTrackingLinkResponse",
    "GetTrackingLinkStatsQuery",
    "GetTrackingLinkStatsResponse",
    "GetTrackingMetricsQuery",
    "GetTrackingMetricsResponse",
    "GetTrackingMetricsResponseData",
    "GetTrackingMetricsResponseDataDeliveriesOption1",
    "GetTrackingMetricsResponseDataPlatformOption1",
    "GetTrackingMetricsResponseDataPlatformOption1RowsItem",
    "GetTrackingMetricsResponseDataQualityOption1",
    "GetTrackingMetricsResponseDataQualityOption1EventsItem",
    "GetTrackingMetricsResponseMeta",
    "GetTrackingMetricsResponseMetaUnavailableItem",
    "GetTrackingSiteDnsSetupResponse",
    "GetTrackingSiteResponse",
    "GetTrackingTagAuditQuery",
    "GetTrackingTagAuditResponse",
    "GetTrackingTagDiagnosticsQuery",
    "GetTrackingTagDiagnosticsResponse",
    "GetTrackingTagDiagnosticsResponseDataItem",
    "GetTrackingTagInstallQuery",
    "GetTrackingTagInstallResponse",
    "GetTrackingTagQuery",
    "GetTrackingTagResponse",
    "GetTrackingTagStatsQuery",
    "GetTrackingTagStatsResponse",
    "GetUsageResponse",
    "GetVerificationResponse",
    "GetWeChatIpAllowlistResponse",
    "GetWebhookCredentialsResponse",
    "GetWebhookDeliveryBreakdownQuery",
    "GetWebhookDeliveryBreakdownResponse",
    "GetWebhookDeliveryStatsQuery",
    "GetWebhookDeliveryStatsResponse",
    "GetWebhookDeliveryStatsResponseMeta",
    "GetWebhookDeliveryTimeseriesQuery",
    "GetWebhookDeliveryTimeseriesResponse",
    "GetWebhookDeliveryTimeseriesResponseMeta",
    "GetWebhookResponse",
    "GetWebhookSubscriptionResponse",
    "GetWhatsAppAccountResponse",
    "GetWhatsAppAccountResponsePhoneOption1",
    "GetWhatsAppAccountResponseWabaOption1",
    "GetWhatsAppBlockedUserResponse",
    "GetWhatsAppBusinessProfileQuery",
    "GetWhatsAppBusinessProfileResponse",
    "GetWhatsAppCallingResponse",
    "GetWhatsAppCommerceSettingsQuery",
    "GetWhatsAppCommerceSettingsResponse",
    "GetWhatsAppConversationalAutomationResponse",
    "GetWhatsAppConversationalAutomationResponseCommandsItem",
    "GetWhatsAppFlowPreviewQuery",
    "GetWhatsAppFlowPreviewResponse",
    "GetWhatsAppFlowResponse",
    "GetWhatsAppFlowsEncryptionKeyResponse",
    "GetWhatsAppGroupResponse",
    "GetWhatsAppGroupResponseParticipantsItem",
    "GetWhatsAppLibraryTemplateQuery",
    "GetWhatsAppLibraryTemplateResponse",
    "GetWhatsAppSdkConfigResponse",
    "GetWhatsAppTemplateResponse",
    "GetWorkspaceResponse",
    "GetXPricingResponse",
    "GetXTweetResponse",
    "GetYouTubeVideoCaptionsQuery",
    "GetYouTubeVideoCaptionsResponse",
    "GoogleAccountExtensionAsset",
    "GoogleAccountExtensionAssetAdded",
    "GoogleAccountExtensionAssetAddedOption1",
    "GoogleAccountExtensionAssetAddedOption2",
    "GoogleAccountExtensionAssetAddedOption3",
    "GoogleAccountExtensionAssetAddedOption4",
    "GoogleAccountExtensionAssetOption1",
    "GoogleAccountExtensionAssetOption1AdScheduleItem",
    "GoogleAccountExtensionAssetOption2",
    "GoogleAccountExtensionAssetOption3",
    "GoogleAccountExtensionAssetOption4",
    "GoogleAdsBidStrategy",
    "GoogleAdsBidStrategyTargetImpressionShareOption1",
    "GoogleAdsConversionActionName",
    "GoogleAdsRecommendation",
    "GoogleAdsRecommendationImpactOption1",
    "GoogleAdsRecommendationImpactOption1Base",
    "GoogleAdsRecommendationResult",
    "GoogleAdsSharedBudget",
    "GoogleAnalyticsMetadata",
    "GoogleBusinessAttribute",
    "GoogleBusinessAttributeMetadata",
    "GoogleBusinessAttributes",
    "GoogleBusinessCategory",
    "GoogleBusinessFoodMenu",
    "GoogleBusinessFoodMenus",
    "GoogleBusinessLocationDetails",
    "GoogleBusinessMediaItem",
    "GoogleBusinessPlaceAction",
    "GoogleBusinessPlatformOptions",
    "GoogleBusinessPlatformOptionsCallToAction",
    "GoogleBusinessPlatformOptionsEvent",
    "GoogleBusinessPlatformOptionsEventSchedule",
    "GoogleBusinessPlatformOptionsEventScheduleStartDateOption2",
    "GoogleBusinessPlatformOptionsEventScheduleStartTimeOption2",
    "GoogleBusinessPlatformOptionsOffer",
    "GoogleBusinessServices",
    "GoogleBusinessServicesServiceItemsItem",
    "GoogleBusinessServicesServiceItemsItemFreeFormServiceItem",
    "GoogleBusinessServicesServiceItemsItemFreeFormServiceItemLabel",
    "GoogleBusinessServicesServiceItemsItemPrice",
    "GoogleBusinessServicesServiceItemsItemStructuredServiceItem",
    "GoogleBusinessVerification",
    "GoogleBusinessVerificationOption",
    "GoogleBusinessVerificationOptions",
    "GoogleBusinessVerifications",
    "GoogleBusinessVoiceOfMerchantState",
    "GoogleManagerLink",
    "GoogleNegativeKeywordList",
    "GoogleNegativeKeywordListDetail",
    "GoogleNegativeKeywordListDetailKeywordsItem",
    "GoogleUserAccessInvitation",
    "GoogleUserAccessInvitationSent",
    "GoogleUserInvitationApproval",
    "GooglebusinessDestination",
    "GooglebusinessPostEdit",
    "GooglebusinessPostLeg",
    "HostSmsOptInProofBody",
    "HostSmsOptInProofResponse",
    "HubSpotContactProperties",
    "HubSpotContactProperty",
    "HubSpotContactPropertyOptionsItem",
    "ImapConnection",
    "ImapConnectionAccountOption1",
    "ImessageAudienceContact",
    "ImessageAudienceContactOptInOption1",
    "ImessageAvailableNumber",
    "ImessageGroup",
    "ImessageNumberReservation",
    "ImessageOptInLink",
    "ImessageSandbox",
    "ImessageSandboxContact",
    "ImessageSender",
    "ImessageSenderDetail",
    "ImessageSenderDetailHealthOption1",
    "ImportEmailSignaturesBody",
    "ImportEmailSignaturesResponse",
    "InboundBrowserSession",
    "InboundBrowserSessionOption1",
    "InboundBrowserSessionOption2",
    "InboxMetricRow",
    "InboxMetricRowAccountOption1",
    "InboxMetricRowConversationOption1",
    "InsightMetricRow",
    "InstagramCollaborator",
    "InstagramDestination",
    "InstagramHashtagMedia",
    "InstagramHashtagResearch",
    "InstagramPlatformOptions",
    "InstagramPlatformOptionsAudioConfiguration",
    "InstagramPlatformOptionsProductTagsItem",
    "InstagramPlatformOptionsTrialParams",
    "InstagramPlatformOptionsUserTagsItem",
    "InstagramPostLeg",
    "InstallAutomationTemplateBody",
    "InstallAutomationTemplateBodyTargetsItem",
    "InstallAutomationTemplateResponse",
    "InstallSharedAutomationTemplateBody",
    "InstallSharedAutomationTemplateResponse",
    "InstallTrackingTagBody",
    "InstallTrackingTagResponse",
    "InstallTrackingTagResponseTagsOption1Item",
    "InventoryItem",
    "InventoryItemLevelsItem",
    "InviteCreatorCampaignParticipantBody",
    "InviteCreatorCampaignParticipantResponse",
    "Job",
    "JobFailedWebhook",
    "JobSucceededWebhook",
    "JobSucceededWebhookData",
    "JobSucceededWebhookDataObjectOption2",
    "JoinCreatorCampaignBody",
    "JoinCreatorCampaignResponse",
    "JsonValue",
    "LaunchCreatorCampaignAdsBody",
    "LaunchCreatorCampaignAdsResponse",
    "LeadFormRequest",
    "LeadFormRequestOption1",
    "LeadFormRequestOption1ContextCard",
    "LeadFormRequestOption1CustomDisclaimer",
    "LeadFormRequestOption1CustomDisclaimerCheckboxesItem",
    "LeadFormRequestOption1QuestionsItem",
    "LeadFormRequestOption1QuestionsItemOptionsItem",
    "LeadFormRequestOption2",
    "LeadFormRequestOption2ConsentsItem",
    "LeadFormRequestOption2Locale",
    "LeadFormRequestOption2QuestionsItemOption1",
    "LeadFormRequestOption2QuestionsItemOption2",
    "LeadFormRequestOption2QuestionsItemOption2ChoicesItem",
    "LedgerEntry",
    "LedgerEntryDebit",
    "LedgerScopeBalances",
    "LikePostBody",
    "LikePostResponse",
    "LinkInvitation",
    "LinkTrackingDestinationCampaignsBody",
    "LinkTrackingDestinationCampaignsQuery",
    "LinkTrackingDestinationCampaignsResponse",
    "LinkTrackingDestinationCampaignsResponseOption1",
    "LinkTrackingDestinationCampaignsResponseOption1FailedItem",
    "LinkWhatsAppCatalogBody",
    "LinkWhatsAppCatalogResponse",
    "LinkedInPlatformOptions",
    "LinkedInPlatformOptionsAudience",
    "LinkedInPlatformOptionsAudienceInterfaceLocalesItem",
    "LinkedInPlatformOptionsPoll",
    "LinkedinDestination",
    "LinkedinPostEdit",
    "LinkedinPostLeg",
    "ListAccountAlbumsItem",
    "ListAccountAlbumsQuery",
    "ListAccountAlbumsResponse",
    "ListAccountBlockedUsersItem",
    "ListAccountBlockedUsersQuery",
    "ListAccountBlockedUsersResponse",
    "ListAccountCatalogsQuery",
    "ListAccountCatalogsResponse",
    "ListAccountConversationLabelsResponse",
    "ListAccountDestinationsItem",
    "ListAccountDestinationsQuery",
    "ListAccountDestinationsResponse",
    "ListAccountGroupsItem",
    "ListAccountGroupsQuery",
    "ListAccountGroupsResponse",
    "ListAccountHealthItem",
    "ListAccountHealthQuery",
    "ListAccountHealthResponse",
    "ListAccountInstagramPostsItem",
    "ListAccountInstagramPostsQuery",
    "ListAccountInstagramPostsResponse",
    "ListAccountInstagramPostsResponseDataItem",
    "ListAccountLeadFormsItem",
    "ListAccountLeadFormsQuery",
    "ListAccountLeadFormsResponse",
    "ListAccountMentionsItem",
    "ListAccountMentionsQuery",
    "ListAccountMentionsResponse",
    "ListAccountPostsItem",
    "ListAccountPostsQuery",
    "ListAccountPostsResponse",
    "ListAccountStoriesQuery",
    "ListAccountStoriesResponse",
    "ListAccountsItem",
    "ListAccountsQuery",
    "ListAccountsResponse",
    "ListAdAccountActivityItem",
    "ListAdAccountActivityQuery",
    "ListAdAccountActivityResponse",
    "ListAdAccountAdsItem",
    "ListAdAccountAdsQuery",
    "ListAdAccountAdsResponse",
    "ListAdAccountAdsResponseMeta",
    "ListAdAccountAdvertisableAppsQuery",
    "ListAdAccountAdvertisableAppsResponse",
    "ListAdAccountAdvertisableAppsResponseDataItem",
    "ListAdAccountAlertsQuery",
    "ListAdAccountAlertsResponse",
    "ListAdAccountAlertsResponseMeta",
    "ListAdAccountAlertsResponseMetaCounts",
    "ListAdAccountAudiencesItem",
    "ListAdAccountAudiencesQuery",
    "ListAdAccountAudiencesResponse",
    "ListAdAccountBidStrategiesItem",
    "ListAdAccountBidStrategiesQuery",
    "ListAdAccountBidStrategiesResponse",
    "ListAdAccountBidStrategiesResponseMeta",
    "ListAdAccountCampaignsItem",
    "ListAdAccountCampaignsQuery",
    "ListAdAccountCampaignsResponse",
    "ListAdAccountCampaignsResponseMeta",
    "ListAdAccountCampaignsResponseMetaPreviousRange",
    "ListAdAccountCampaignsResponseMetaResultMetricsItem",
    "ListAdAccountConversionActionsItem",
    "ListAdAccountConversionActionsQuery",
    "ListAdAccountConversionActionsResponse",
    "ListAdAccountCreativesItem",
    "ListAdAccountCreativesQuery",
    "ListAdAccountCreativesResponse",
    "ListAdAccountDsaRecommendationsQuery",
    "ListAdAccountDsaRecommendationsResponse",
    "ListAdAccountExtensionAssetsItem",
    "ListAdAccountExtensionAssetsQuery",
    "ListAdAccountExtensionAssetsResponse",
    "ListAdAccountHighDemandPeriodsItem",
    "ListAdAccountHighDemandPeriodsQuery",
    "ListAdAccountHighDemandPeriodsResponse",
    "ListAdAccountImagesItem",
    "ListAdAccountImagesQuery",
    "ListAdAccountImagesResponse",
    "ListAdAccountInstagramIdentitiesQuery",
    "ListAdAccountInstagramIdentitiesResponse",
    "ListAdAccountInstagramIdentitiesResponseAccountsItem",
    "ListAdAccountInstagramIdentitiesResponsePagesItem",
    "ListAdAccountInstagramIdentitiesResponsePagesItemInstagramBusinessAccount",
    "ListAdAccountInstagramIdentitiesResponseResolved",
    "ListAdAccountKeywordsItem",
    "ListAdAccountKeywordsQuery",
    "ListAdAccountKeywordsResponse",
    "ListAdAccountLabelsItem",
    "ListAdAccountLabelsQuery",
    "ListAdAccountLabelsResponse",
    "ListAdAccountLiveAdSetsItem",
    "ListAdAccountLiveAdSetsQuery",
    "ListAdAccountLiveAdSetsResponse",
    "ListAdAccountLiveCampaignsItem",
    "ListAdAccountLiveCampaignsQuery",
    "ListAdAccountLiveCampaignsResponse",
    "ListAdAccountLiveCampaignsResponseMeta",
    "ListAdAccountNegativeKeywordListsItem",
    "ListAdAccountNegativeKeywordListsQuery",
    "ListAdAccountNegativeKeywordListsResponse",
    "ListAdAccountPresetsQuery",
    "ListAdAccountPresetsResponse",
    "ListAdAccountRecommendationsItem",
    "ListAdAccountRecommendationsQuery",
    "ListAdAccountRecommendationsResponse",
    "ListAdAccountRecommendationsResponseMeta",
    "ListAdAccountSavedAudiencesItem",
    "ListAdAccountSavedAudiencesQuery",
    "ListAdAccountSavedAudiencesResponse",
    "ListAdAccountSearchTermsItem",
    "ListAdAccountSearchTermsQuery",
    "ListAdAccountSearchTermsResponse",
    "ListAdAccountSharedBudgetsItem",
    "ListAdAccountSharedBudgetsQuery",
    "ListAdAccountSharedBudgetsResponse",
    "ListAdAccountSmartPlusMaterialsItem",
    "ListAdAccountSmartPlusMaterialsQuery",
    "ListAdAccountSmartPlusMaterialsResponse",
    "ListAdAccountSmartPlusMaterialsResponseMeta",
    "ListAdAccountSmartPlusReviewsItem",
    "ListAdAccountSmartPlusReviewsQuery",
    "ListAdAccountSmartPlusReviewsResponse",
    "ListAdAccountSmartPlusReviewsResponseMeta",
    "ListAdAccountSmartPlusReviewsResponseMetaCounts",
    "ListAdAccountStudiesItem",
    "ListAdAccountStudiesQuery",
    "ListAdAccountStudiesResponse",
    "ListAdAccountTikTokIdentitiesItem",
    "ListAdAccountTikTokIdentitiesQuery",
    "ListAdAccountTikTokIdentitiesResponse",
    "ListAdAccountTikTokIdentitiesResponseDataItem",
    "ListAdAccountUserInvitationApprovalsItem",
    "ListAdAccountUserInvitationApprovalsQuery",
    "ListAdAccountUserInvitationApprovalsResponse",
    "ListAdAccountUserInvitationsItem",
    "ListAdAccountUserInvitationsQuery",
    "ListAdAccountUserInvitationsResponse",
    "ListAdAccountUsersQuery",
    "ListAdAccountUsersResponse",
    "ListAdAccountValueRuleSetsItem",
    "ListAdAccountValueRuleSetsQuery",
    "ListAdAccountValueRuleSetsResponse",
    "ListAdAccountValueRuleSetsResponseDataItem",
    "ListAdAccountValueRuleSetsResponseDataItemRulesItem",
    "ListAdAccountValueRuleSetsResponseDataItemRulesItemCriteriaItem",
    "ListAdAccountVideosItem",
    "ListAdAccountVideosQuery",
    "ListAdAccountVideosResponse",
    "ListAdAccountsItem",
    "ListAdAccountsQuery",
    "ListAdAccountsResponse",
    "ListAdAccountsResponseDataItem",
    "ListAdAccountsResponseMeta",
    "ListAdChangesItem",
    "ListAdChangesQuery",
    "ListAdChangesResponse",
    "ListAddressBookGroupsQuery",
    "ListAddressBookGroupsResponse",
    "ListApiKeysItem",
    "ListApiKeysQuery",
    "ListApiKeysResponse",
    "ListAutomationActionsItem",
    "ListAutomationActionsQuery",
    "ListAutomationActionsResponse",
    "ListAutomationAlertsItem",
    "ListAutomationAlertsQuery",
    "ListAutomationAlertsResponse",
    "ListAutomationApprovalsItem",
    "ListAutomationApprovalsQuery",
    "ListAutomationApprovalsResponse",
    "ListAutomationRunEventsQuery",
    "ListAutomationRunEventsResponse",
    "ListAutomationRunsItem",
    "ListAutomationRunsQuery",
    "ListAutomationRunsResponse",
    "ListAutomationTemplatesItem",
    "ListAutomationTemplatesQuery",
    "ListAutomationTemplatesResponse",
    "ListAutomationVersionsQuery",
    "ListAutomationVersionsResponse",
    "ListAutomationsItem",
    "ListAutomationsQuery",
    "ListAutomationsResponse",
    "ListBalanceTopUpsItem",
    "ListBalanceTopUpsQuery",
    "ListBalanceTopUpsResponse",
    "ListBillingInvoicesItem",
    "ListBillingInvoicesQuery",
    "ListBillingInvoicesResponse",
    "ListBlogArticlesItem",
    "ListBlogArticlesQuery",
    "ListBlogArticlesResponse",
    "ListBlogsItem",
    "ListBlogsQuery",
    "ListBlogsResponse",
    "ListBrandedCallingBusinessesResponse",
    "ListBrandedCallingBusinessesResponseDataItem",
    "ListBrandedCallingBusinessesResponseDataItemOrganizationContactOption1",
    "ListBrandedCallingCallReasonsResponse",
    "ListBrandedCallingIdentitiesResponse",
    "ListBrandedCallingIdentitiesResponseDataItem",
    "ListBrandedCallingIdentitiesResponseDataItemAuthorizer",
    "ListBrandedCallingIdentitiesResponseDataItemNumbersItem",
    "ListBrandedCallingIdentitiesResponseDataItemRejectionReasonsItem",
    "ListBrandedCallingIdentityNumbersResponse",
    "ListBroadcastRecipientsItem",
    "ListBroadcastRecipientsQuery",
    "ListBroadcastRecipientsResponse",
    "ListBroadcastRecipientsResponseSummary",
    "ListBroadcastsItem",
    "ListBroadcastsQuery",
    "ListBroadcastsResponse",
    "ListBusinessAgentAllowlistResponse",
    "ListBusinessAgentConnectorToolsResponse",
    "ListBusinessAgentConnectorsResponse",
    "ListBusinessAgentEvalCasesResponse",
    "ListBusinessAgentEvalSummariesQuery",
    "ListBusinessAgentEvalSummariesResponse",
    "ListBusinessAgentEvaluationsQuery",
    "ListBusinessAgentEvaluationsResponse",
    "ListBusinessAgentFaqsResponse",
    "ListBusinessAgentFilesResponse",
    "ListBusinessAgentSkillsResponse",
    "ListBusinessAgentUiSkillsItem",
    "ListBusinessAgentUiSkillsQuery",
    "ListBusinessAgentUiSkillsResponse",
    "ListBusinessAgentWebsitesResponse",
    "ListBusinessPartnersResponse",
    "ListBusinessPartnersResponseDataItem",
    "ListBusinessPartnersResponsePage",
    "ListBusinessUsersResponse",
    "ListBusinessUsersResponseDataItem",
    "ListBusinessesItem",
    "ListBusinessesQuery",
    "ListBusinessesResponse",
    "ListBusinessesResponseDataItem",
    "ListCalendarEventInstancesItem",
    "ListCalendarEventInstancesQuery",
    "ListCalendarEventInstancesResponse",
    "ListCalendarEventsItem",
    "ListCalendarEventsQuery",
    "ListCalendarEventsResponse",
    "ListCalendarsQuery",
    "ListCalendarsResponse",
    "ListCallsItem",
    "ListCallsQuery",
    "ListCallsResponse",
    "ListCampaignAssetsResponse",
    "ListCampaignNegativeKeywordListsResponse",
    "ListCampaignNegativeKeywordsItem",
    "ListCampaignNegativeKeywordsQuery",
    "ListCampaignNegativeKeywordsResponse",
    "ListCatalogFeedsQuery",
    "ListCatalogFeedsResponse",
    "ListCatalogProductSetsQuery",
    "ListCatalogProductSetsResponse",
    "ListCatalogProductsItem",
    "ListCatalogProductsQuery",
    "ListCatalogProductsResponse",
    "ListCollectionMetafieldsResponse",
    "ListCollectionsItem",
    "ListCollectionsQuery",
    "ListCollectionsResponse",
    "ListCommentedPostsItem",
    "ListCommentedPostsQuery",
    "ListCommentedPostsResponse",
    "ListCommentedPostsResponseMeta",
    "ListConnectedAppsResponse",
    "ListConnectionAdAccountsQuery",
    "ListConnectionAdAccountsResponse",
    "ListConnectionAdAccountsResponseDataItem",
    "ListConnectionAdAccountsResponseMeta",
    "ListConnectionDomainsItem",
    "ListConnectionDomainsQuery",
    "ListConnectionDomainsResponse",
    "ListConnectionInvitesItem",
    "ListConnectionInvitesQuery",
    "ListConnectionInvitesResponse",
    "ListConnectionOrganizationUsersItem",
    "ListConnectionOrganizationUsersQuery",
    "ListConnectionOrganizationUsersResponse",
    "ListConnectionOrganizationsItem",
    "ListConnectionOrganizationsQuery",
    "ListConnectionOrganizationsResponse",
    "ListContactChannelsResponse",
    "ListContactFieldsQuery",
    "ListContactFieldsResponse",
    "ListContactOptOutsItem",
    "ListContactOptOutsQuery",
    "ListContactOptOutsResponse",
    "ListContactTagsQuery",
    "ListContactTagsResponse",
    "ListContactsItem",
    "ListContactsQuery",
    "ListContactsResponse",
    "ListConversationLabelsResponse",
    "ListConversationMessagesItem",
    "ListConversationMessagesQuery",
    "ListConversationMessagesResponse",
    "ListConversationMessagesResponseDataItem",
    "ListConversationMessagesResponseDataItemAttachmentsItem",
    "ListConversationMessagesResponseDataItemDeliveryError",
    "ListConversationMessagesResponseDataItemEditHistoryItem",
    "ListConversationMessagesResponseDataItemStoryReply",
    "ListConversationsItem",
    "ListConversationsQuery",
    "ListConversationsResponse",
    "ListConversionAuditMonitorsResponse",
    "ListConversionsItem",
    "ListConversionsQuery",
    "ListConversionsResponse",
    "ListConversionsResponseDataItem",
    "ListCreatorCampaignDraftsItem",
    "ListCreatorCampaignDraftsQuery",
    "ListCreatorCampaignDraftsResponse",
    "ListCreatorCampaignOrdersItem",
    "ListCreatorCampaignOrdersQuery",
    "ListCreatorCampaignOrdersResponse",
    "ListCreatorCampaignParticipantsItem",
    "ListCreatorCampaignParticipantsQuery",
    "ListCreatorCampaignParticipantsResponse",
    "ListCreatorCampaignReferralCodesItem",
    "ListCreatorCampaignReferralCodesQuery",
    "ListCreatorCampaignReferralCodesResponse",
    "ListCreatorCampaignSamplesItem",
    "ListCreatorCampaignSamplesQuery",
    "ListCreatorCampaignSamplesResponse",
    "ListCreatorCampaignSubmissionsItem",
    "ListCreatorCampaignSubmissionsQuery",
    "ListCreatorCampaignSubmissionsResponse",
    "ListCreatorCampaignsItem",
    "ListCreatorCampaignsQuery",
    "ListCreatorCampaignsResponse",
    "ListCreatorPortalPayoutsItem",
    "ListCreatorPortalPayoutsQuery",
    "ListCreatorPortalPayoutsResponse",
    "ListCrmContactsItem",
    "ListCrmContactsQuery",
    "ListCrmContactsResponse",
    "ListCrmDealsItem",
    "ListCrmDealsQuery",
    "ListCrmDealsResponse",
    "ListCrmOwnersItem",
    "ListCrmOwnersQuery",
    "ListCrmOwnersResponse",
    "ListDiscordEventsQuery",
    "ListDiscordEventsResponse",
    "ListDiscordMembersItem",
    "ListDiscordMembersQuery",
    "ListDiscordMembersResponse",
    "ListDiscordPinsResponse",
    "ListDiscordRolesResponse",
    "ListEmailDraftsItem",
    "ListEmailDraftsQuery",
    "ListEmailDraftsResponse",
    "ListEmailFoldersQuery",
    "ListEmailFoldersResponse",
    "ListEmailLabelsQuery",
    "ListEmailLabelsResponse",
    "ListEmailMessagesItem",
    "ListEmailMessagesQuery",
    "ListEmailMessagesResponse",
    "ListEmailSendAsQuery",
    "ListEmailSendAsResponse",
    "ListEmailSharedMailboxesQuery",
    "ListEmailSharedMailboxesResponse",
    "ListEmailSignaturesQuery",
    "ListEmailSignaturesResponse",
    "ListEmailThreadsItem",
    "ListEmailThreadsQuery",
    "ListEmailThreadsResponse",
    "ListExternalPostsItem",
    "ListExternalPostsQuery",
    "ListExternalPostsResponse",
    "ListExternalPostsResponsePagination",
    "ListFilesItem",
    "ListFilesQuery",
    "ListFilesResponse",
    "ListFormLeadsItem",
    "ListFormLeadsQuery",
    "ListFormLeadsResponse",
    "ListForwardingRulesItem",
    "ListForwardingRulesQuery",
    "ListForwardingRulesResponse",
    "ListGoogleBusinessAttributeMetadataItem",
    "ListGoogleBusinessAttributeMetadataQuery",
    "ListGoogleBusinessAttributeMetadataResponse",
    "ListGoogleBusinessCategoriesItem",
    "ListGoogleBusinessCategoriesQuery",
    "ListGoogleBusinessCategoriesResponse",
    "ListGoogleBusinessCategoryAttributeMetadataItem",
    "ListGoogleBusinessCategoryAttributeMetadataQuery",
    "ListGoogleBusinessCategoryAttributeMetadataResponse",
    "ListGoogleBusinessMediaItem",
    "ListGoogleBusinessMediaQuery",
    "ListGoogleBusinessMediaResponse",
    "ListGoogleBusinessPlaceActionsItem",
    "ListGoogleBusinessPlaceActionsQuery",
    "ListGoogleBusinessPlaceActionsResponse",
    "ListImessageAudienceItem",
    "ListImessageAudienceQuery",
    "ListImessageAudienceResponse",
    "ListImessageAvailableNumbersQuery",
    "ListImessageAvailableNumbersResponse",
    "ListImessageSandboxContactsResponse",
    "ListImessageSendersQuery",
    "ListImessageSendersResponse",
    "ListLeadsItem",
    "ListLeadsQuery",
    "ListLeadsResponse",
    "ListLeadsResponseDataItem",
    "ListLeadsResponseDataItemAttributionOption1",
    "ListLeadsResponseMeta",
    "ListLogsItem",
    "ListLogsQuery",
    "ListLogsResponse",
    "ListLogsResponseDataItem",
    "ListManagedAdAccountsItem",
    "ListManagedAdAccountsQuery",
    "ListManagedAdAccountsResponse",
    "ListManagedAdReviewsItem",
    "ListManagedAdReviewsQuery",
    "ListManagedAdReviewsResponse",
    "ListManagedBusinessesItem",
    "ListManagedBusinessesQuery",
    "ListManagedBusinessesResponse",
    "ListMentionsItem",
    "ListMentionsQuery",
    "ListMentionsResponse",
    "ListOAuthAppsItem",
    "ListOAuthAppsQuery",
    "ListOAuthAppsResponse",
    "ListOAuthAppsResponseMeta",
    "ListOAuthAppsResponseMetaPlatformsItem",
    "ListOAuthAppsResponseMetaPlatformsItemScopeAreasItem",
    "ListOperationsQuery",
    "ListOperationsResponse",
    "ListPageUsersQuery",
    "ListPageUsersResponse",
    "ListPageUsersResponseDataItem",
    "ListPayoutBatchesItem",
    "ListPayoutBatchesQuery",
    "ListPayoutBatchesResponse",
    "ListPayoutLedgerEntriesItem",
    "ListPayoutLedgerEntriesQuery",
    "ListPayoutLedgerEntriesResponse",
    "ListPayoutPayablesItem",
    "ListPayoutPayablesQuery",
    "ListPayoutPayablesResponse",
    "ListPhoneNumberCountriesResponse",
    "ListPhoneNumberCountriesResponseDataItem",
    "ListPhoneNumberCountriesResponseDataItemTypesItem",
    "ListPhoneNumberPortInsResponse",
    "ListPhoneNumberPortInsResponseDataItem",
    "ListPhoneNumbersItem",
    "ListPhoneNumbersQuery",
    "ListPhoneNumbersResponse",
    "ListPhoneNumbersResponseDataItem",
    "ListPhoneNumbersResponseDataItemPaymentHoldOption1",
    "ListPhoneNumbersResponseDataItemSmsInboundWhileOffOption1",
    "ListPhoneNumbersResponseDataItemSmsOption1",
    "ListPhoneNumbersResponseDataItemVoice",
    "ListPostCollaboratorsResponse",
    "ListPostCommentsItem",
    "ListPostCommentsQuery",
    "ListPostCommentsResponse",
    "ListPostCommentsResponseMeta",
    "ListPostLogsItem",
    "ListPostLogsQuery",
    "ListPostLogsResponse",
    "ListPostReactionsItem",
    "ListPostReactionsQuery",
    "ListPostReactionsResponse",
    "ListPostsItem",
    "ListPostsQuery",
    "ListPostsResponse",
    "ListProductMetafieldsResponse",
    "ListProductsItem",
    "ListProductsQuery",
    "ListProductsResponse",
    "ListProfilesItem",
    "ListProfilesQuery",
    "ListProfilesResponse",
    "ListQueueSlotsQuery",
    "ListQueueSlotsResponse",
    "ListQueuesItem",
    "ListQueuesQuery",
    "ListQueuesResponse",
    "ListRcsAgentsQuery",
    "ListRcsAgentsResponse",
    "ListRcsBrandsResponse",
    "ListRcsTestDevicesResponse",
    "ListResultMetricsResponse",
    "ListReviewsItem",
    "ListReviewsQuery",
    "ListReviewsResponse",
    "ListReviewsResponsePagination",
    "ListScheduledEmailMessagesItem",
    "ListScheduledEmailMessagesQuery",
    "ListScheduledEmailMessagesResponse",
    "ListSearchConsoleSitemapsQuery",
    "ListSearchConsoleSitemapsResponse",
    "ListSipTrunksResponse",
    "ListSipTrunksResponseDataItem",
    "ListSipTrunksResponseDataItemTermination",
    "ListSlackWorkspaceMembersQuery",
    "ListSlackWorkspaceMembersResponse",
    "ListSmsCarrierOptOutsItem",
    "ListSmsCarrierOptOutsQuery",
    "ListSmsCarrierOptOutsResponse",
    "ListSmsRegistrationsQuery",
    "ListSmsRegistrationsResponse",
    "ListSmsSenderIdsResponse",
    "ListSoundsQuery",
    "ListSoundsResponse",
    "ListStockWatchesResponse",
    "ListStockWatchesResponseDataItem",
    "ListStoreCatalogSyncsResponse",
    "ListStoreChannelsResponse",
    "ListStoreCustomersItem",
    "ListStoreCustomersQuery",
    "ListStoreCustomersResponse",
    "ListStoreDiscountsItem",
    "ListStoreDiscountsQuery",
    "ListStoreDiscountsResponse",
    "ListStoreLocationsResponse",
    "ListStoreMarketsResponse",
    "ListStoreMenusResponse",
    "ListStoreMetaobjectDefinitionsResponse",
    "ListStoreMetaobjectsItem",
    "ListStoreMetaobjectsQuery",
    "ListStoreMetaobjectsResponse",
    "ListStoreOrdersItem",
    "ListStoreOrdersQuery",
    "ListStoreOrdersResponse",
    "ListStorePagesItem",
    "ListStorePagesQuery",
    "ListStorePagesResponse",
    "ListStorePriceListsResponse",
    "ListStoreRedirectsItem",
    "ListStoreRedirectsQuery",
    "ListStoreRedirectsResponse",
    "ListSupportRunsItem",
    "ListSupportRunsQuery",
    "ListSupportRunsResponse",
    "ListTargetingPresetsItem",
    "ListTargetingPresetsQuery",
    "ListTargetingPresetsResponse",
    "ListTeamAuditLogItem",
    "ListTeamAuditLogQuery",
    "ListTeamAuditLogResponse",
    "ListTeamMembersItem",
    "ListTeamMembersQuery",
    "ListTeamMembersResponse",
    "ListTeamWebhookDeliveriesItem",
    "ListTeamWebhookDeliveriesQuery",
    "ListTeamWebhookDeliveriesResponse",
    "ListTotal",
    "ListTrackingAdAccountsQuery",
    "ListTrackingAdAccountsResponse",
    "ListTrackingConversionActionsItem",
    "ListTrackingConversionActionsQuery",
    "ListTrackingConversionActionsResponse",
    "ListTrackingConversionActionsResponseDataItem",
    "ListTrackingConversionActionsResponseDataItemTagSnippetsItem",
    "ListTrackingCustomConversionsItem",
    "ListTrackingCustomConversionsQuery",
    "ListTrackingCustomConversionsResponse",
    "ListTrackingCustomConversionsResponseDataItem",
    "ListTrackingCustomGoalsItem",
    "ListTrackingCustomGoalsQuery",
    "ListTrackingCustomGoalsResponse",
    "ListTrackingCustomGoalsResponseDataItem",
    "ListTrackingDestinationCampaignsQuery",
    "ListTrackingDestinationCampaignsResponse",
    "ListTrackingDestinationCampaignsResponseDataItem",
    "ListTrackingDestinationsItem",
    "ListTrackingDestinationsQuery",
    "ListTrackingDestinationsResponse",
    "ListTrackingDestinationsResponseDataItem",
    "ListTrackingEventsItem",
    "ListTrackingEventsQuery",
    "ListTrackingEventsResponse",
    "ListTrackingEventsResponseDataItem",
    "ListTrackingEventsResponseDataItemAdOption1Option1",
    "ListTrackingEventsResponseDataItemAdOption1Option2",
    "ListTrackingEventsResponseDataItemCampaignOption1",
    "ListTrackingEventsResponseDataItemClickIds",
    "ListTrackingEventsResponseDataItemDeliveriesItem",
    "ListTrackingEventsResponseDataItemUtm",
    "ListTrackingGoalsItem",
    "ListTrackingGoalsQuery",
    "ListTrackingGoalsResponse",
    "ListTrackingGoalsResponseDataItem",
    "ListTrackingGoalsResponseDataItemConversionActionsItem",
    "ListTrackingLinksItem",
    "ListTrackingLinksQuery",
    "ListTrackingLinksResponse",
    "ListTrackingSiteAdClicksResponse",
    "ListTrackingSiteRecentHitsResponse",
    "ListTrackingSiteSeenEventsResponse",
    "ListTrackingSitesItem",
    "ListTrackingSitesQuery",
    "ListTrackingSitesResponse",
    "ListTrackingTagEventsQuery",
    "ListTrackingTagEventsResponse",
    "ListTrackingTagManagerContainersQuery",
    "ListTrackingTagManagerContainersResponse",
    "ListTrackingTagPartnersQuery",
    "ListTrackingTagPartnersResponse",
    "ListTrackingTagSharedAccountsQuery",
    "ListTrackingTagSharedAccountsResponse",
    "ListTrackingTagSharedAccountsResponseDataItem",
    "ListTrackingTagUsersQuery",
    "ListTrackingTagUsersResponse",
    "ListTrackingTagsItem",
    "ListTrackingTagsQuery",
    "ListTrackingTagsResponse",
    "ListTrackingTagsResponseDataItem",
    "ListTrackingTagsResponseDataItemEventsOption1Item",
    "ListWebhookDeliveriesItem",
    "ListWebhookDeliveriesQuery",
    "ListWebhookDeliveriesResponse",
    "ListWebhookDeliveriesResponseDataItem",
    "ListWebhooksItem",
    "ListWebhooksQuery",
    "ListWebhooksResponse",
    "ListWhatsAppAccountEventsItem",
    "ListWhatsAppAccountEventsQuery",
    "ListWhatsAppAccountEventsResponse",
    "ListWhatsAppAccountEventsResponseDataItem",
    "ListWhatsAppBlockedUsersItem",
    "ListWhatsAppBlockedUsersQuery",
    "ListWhatsAppBlockedUsersResponse",
    "ListWhatsAppBlockedUsersResponseDataItem",
    "ListWhatsAppCatalogsQuery",
    "ListWhatsAppCatalogsResponse",
    "ListWhatsAppFlowAssetsResponse",
    "ListWhatsAppFlowResponsesItem",
    "ListWhatsAppFlowResponsesQuery",
    "ListWhatsAppFlowResponsesResponse",
    "ListWhatsAppFlowVersionsResponse",
    "ListWhatsAppFlowsItem",
    "ListWhatsAppFlowsQuery",
    "ListWhatsAppFlowsResponse",
    "ListWhatsAppGroupJoinRequestsResponse",
    "ListWhatsAppGroupJoinRequestsResponseDataItem",
    "ListWhatsAppGroupsItem",
    "ListWhatsAppGroupsQuery",
    "ListWhatsAppGroupsResponse",
    "ListWhatsAppGroupsResponseDataItem",
    "ListWhatsAppSandboxSessionsResponse",
    "ListWhatsAppSandboxSessionsResponseDataItem",
    "ListWhatsAppTemplatesItem",
    "ListWhatsAppTemplatesQuery",
    "ListWhatsAppTemplatesResponse",
    "ListWhatsAppUsernameSuggestionsResponse",
    "ListWorkspacesItem",
    "ListWorkspacesQuery",
    "ListWorkspacesResponse",
    "ListedContact",
    "ListedContactChannelOption1",
    "ListedProfile",
    "LiveAdSet",
    "LiveCampaign",
    "LogBreakdown",
    "LogBreakdownTopAccountsItem",
    "LogBreakdownTopApiKeysItem",
    "LogBreakdownTopErrorsItem",
    "LogBreakdownTopRoutesItem",
    "LogBucket",
    "LookupManagedAdsRegistryBody",
    "LookupManagedAdsRegistryResponse",
    "LookupSmsNumberQuery",
    "LookupSmsNumberResponse",
    "MailDiscovery",
    "ManagedAdAccount",
    "ManagedAdAccountPage",
    "ManagedAdAccountPageCandidatesItem",
    "ManagedAdAccountResource",
    "ManagedAdBudget",
    "ManagedAdBudgetAccountsItem",
    "ManagedAdBudgetAccountsItemConversionsOption1Option1",
    "ManagedAdBudgetAccountsItemDailyBudgetLimitOption1",
    "ManagedAdBudgetAccountsItemPauseOption1",
    "ManagedAdBudgetEnrollmentOption1",
    "ManagedAdBudgetNegativeBreakdown",
    "ManagedAdReview",
    "ManagedAdReviewPendingChangeOption1",
    "ManagedAdSpendStatement",
    "ManagedAdSpendStatementAccountsItem",
    "ManagedAdSpendStatementAccountsItemDaysItem",
    "ManagedAdSpendStatementBusinessesItem",
    "ManagedAdsCapabilities",
    "ManagedAdsCapabilitiesReservedBuying",
    "ManagedAdsCapabilitiesUnavailableCountriesItem",
    "ManagedAppAuthorization",
    "ManagedBusiness",
    "ManagedDocumentUpload",
    "ManagedMerchantCenter",
    "ManagedMerchantCenterMerchantCenterOption1",
    "ManagedMerchantCenterMerchantCenterOption1Verification",
    "ManagedOwnerRequest",
    "ManagedRegistryPrefill",
    "ManagedRegistryPrefillWebsiteOption1",
    "MediaItem",
    "MediaPreparationJob",
    "MediaPreparationJobResultOption1",
    "MediaUpload",
    "MediaUploadLink",
    "MediaUploadLinkFilesItem",
    "MediaValidation",
    "MediaValidationOption1",
    "MediaValidationOption1PlatformLimitsOption1Value",
    "MediaValidationOption2",
    "MentionsSyncJob",
    "MentionsSyncJobResultOption1",
    "MessageAttachment",
    "MessageReaction",
    "MessageSearchHit",
    "MessageUsage",
    "MessageUsageGroupsItem",
    "MessageUsageTotals",
    "MessagingProfile",
    "MessagingProfileCommandsOption1Item",
    "MessagingProfileGetStartedOption1",
    "MessagingProfileGreetingOption1Item",
    "MessagingProfileIceBreakersOption1Item",
    "MessagingProfileIceBreakersOption1ItemQuestionsItem",
    "MessagingProfileMenuOption1Item",
    "MessengerContact",
    "MetaSavedAudience",
    "MetricDefinition",
    "MetricEntity",
    "MetricEntityAttributionsItem",
    "MetricEntityGroupByItem",
    "MetricEntityIncludesItem",
    "MetricReportJob",
    "MetricReportJobResultOption1",
    "Money",
    "MoveCreatorCampaignParticipantBody",
    "MoveCreatorCampaignParticipantResponse",
    "NegativeKeyword",
    "NegativeKeywordsChange",
    "NegativeKeywordsWriteJob",
    "NextQueueSlot",
    "OAuthApp",
    "OAuthAppSlackEventsOption1",
    "OAuthAppWebhookOption1",
    "OpenManagedAdAccountBody",
    "OpenManagedAdAccountResponse",
    "OpenedManagedAdAccount",
    "OpenedManagedAdAccountOption1",
    "OpenedManagedAdAccountOption1Account",
    "OpenedManagedAdAccountOption1AccountPageConnection",
    "OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option1",
    "OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option2",
    "OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option3",
    "OpenedManagedAdAccountOption1AccountPageConnectionNextActionOption1Option4",
    "OpenedManagedAdAccountOption1ConversionsOption1",
    "OpenedManagedAdAccountOption1ConversionsOption1DestinationsItem",
    "OpenedManagedAdAccountOption1ConversionsOption1MissedEventsItem",
    "OpenedManagedAdAccountOption1ConversionsOption2",
    "OpenedManagedAdAccountOption1ConversionsOption3",
    "OpenedManagedAdAccountOption2",
    "OpenedManagedAdAccountOption2Enrollment",
    "OperationSummary",
    "OrderCancelJob",
    "OrderCancelJobResultOption1",
    "OrderEditJob",
    "OrderEditJobResultOption1",
    "OrderImessageSenderBody",
    "OrderImessageSenderBodyContact",
    "OrderImessageSenderResponse",
    "OrganizationConnection",
    "OrganizationConnectionSetupOption1",
    "OrganizationConnectionSetupOption1DnsRecord",
    "OrganizationConnectionSetupOption2",
    "OrganizationUser",
    "ParkAccountsBody",
    "ParkAccountsRequest",
    "ParkAccountsResponse",
    "ParkAccountsResult",
    "ParkAccountsResultResultsItem",
    "PauseAutomationResponse",
    "PauseCreatorCampaignResponse",
    "PayoutBatch",
    "PayoutBatchItemsItem",
    "PayoutBatchItemsItemCreator",
    "PayoutBatchItemsItemTransferOption1",
    "PayoutBatchPreview",
    "PickerSession",
    "PinDiscordMessageBody",
    "PinDiscordMessageResponse",
    "PinterestDestination",
    "PinterestPlatformOptions",
    "PinterestPostEdit",
    "PinterestPostLeg",
    "Place",
    "PlacedWhatsAppCall",
    "PlatformQueryPage",
    "PlatformQueryPageMeta",
    "PlatformQueryPagePagination",
    "Post",
    "PostBulkDeleteJob",
    "PostBulkDeleteJobResultOption1",
    "PostBulkUploadJob",
    "PostBulkUploadJobResultOption1",
    "PostBulkUploadJobResultOption1CreatedItem",
    "PostBulkUploadJobResultOption1FailedItem",
    "PostBulkValidationJob",
    "PostCancelledWebhook",
    "PostCommentSettings",
    "PostDeleteFilters",
    "PostDeleteJobRequest",
    "PostEditJob",
    "PostEditJobResultOption1",
    "PostFailedWebhook",
    "PostImportJobRequest",
    "PostJobValidation",
    "PostJobValidationOutput",
    "PostJobValidationOutputResultsItem",
    "PostJobValidationResultsItem",
    "PostLike",
    "PostMediaItem",
    "PostMetricAge",
    "PostMetricAuthenticity",
    "PostMetricAuthenticityReasonsItem",
    "PostMetricBreakdown",
    "PostMetricChange",
    "PostMetricContent",
    "PostMetricFormat",
    "PostMetricGroup",
    "PostMetricMediaItem",
    "PostMetricRow",
    "PostMetricRowSyncErrorOption1",
    "PostMetricSample",
    "PostMetricSlot",
    "PostPartialWebhook",
    "PostPin",
    "PostPlatformDeletedWebhook",
    "PostPlatformFailedWebhook",
    "PostPlatformPublishedWebhook",
    "PostPublishedWebhook",
    "PostReaction",
    "PostReactionFrom",
    "PostRecyclingUpdate",
    "PostScheduledWebhook",
    "PostScheduledWebhookData",
    "PostScheduledWebhookDataObjectOption2",
    "PostTiktokUrlResolvedWebhook",
    "PostUnpublishJob",
    "PostUnpublishJobResultOption1",
    "PostValidation",
    "PostValidationDestinationsItem",
    "PostValidationDestinationsItemCharactersOption1",
    "PostValidationIssuesItem",
    "PreviewAutomationDraftBody",
    "PreviewAutomationDraftQuery",
    "PreviewAutomationDraftResponse",
    "PreviewAutomationQuery",
    "PreviewAutomationResponse",
    "PreviewBalanceTopUpBody",
    "PreviewBalanceTopUpResponse",
    "PreviewPayoutBatchBody",
    "PreviewPayoutBatchResponse",
    "Product",
    "ProductFeaturedImageOption1",
    "ProductMetafield",
    "ProductOptionsItem",
    "ProductSeo",
    "ProductStateChangeJob",
    "ProductStateChangeJobResultOption1",
    "ProductStateChangeJobResultOption1FailedItem",
    "ProductTagsChangeJob",
    "ProductVariant",
    "ProductVariantsItem",
    "ProductVariantsItemOptionsItem",
    "Profile",
    "ProfileCallLimits",
    "ProfileCallLimitsProfile",
    "ProfileCallLimitsProfileOutboundCallsPerHour",
    "ProfileCallLimitsTeam",
    "ProfileDeleteJob",
    "ProfileDeleteJobResultOption1",
    "ProfileLookup",
    "ProfileLookupOption1",
    "ProfileLookupOption1MediaItem",
    "ProfileLookupOption1Profile",
    "ProfileLookupOption2",
    "PublishJob",
    "PublishJobErrorsItem",
    "PublishJobHeldUntilItem",
    "PublishJobResultOption1",
    "PublishingLimits",
    "PublishingLimitsOption1",
    "PublishingLimitsOption2",
    "PublishingLimitsOption2Creator",
    "PublishingLimitsOption2PostingLimits",
    "PublishingLimitsOption2PrivacyLevelsItem",
    "PurchasePhoneNumberBody",
    "PurchasePhoneNumberResponse",
    "PurchasePhoneNumberResponseDocumentsOption1",
    "PurchasePhoneNumberResponsePhoneNumberOption1",
    "PutResultMetricBody",
    "PutResultMetricResponse",
    "QueryGoogleAdsBody",
    "QueryGoogleAdsItem",
    "QueryGoogleAdsResponse",
    "QueryGoogleAnalyticsBody",
    "QueryGoogleAnalyticsBodyOption1",
    "QueryGoogleAnalyticsBodyOption1DateRangesItem",
    "QueryGoogleAnalyticsBodyOption2",
    "QueryGoogleAnalyticsBodyOption2MinuteRangesItem",
    "QueryGoogleAnalyticsItem",
    "QueryGoogleAnalyticsResponse",
    "QueryMetaAdsBody",
    "QueryMetaAdsBodyFilteringItem",
    "QueryMetaAdsItem",
    "QueryMetaAdsResponse",
    "QueryTikTokAdsBody",
    "QueryTikTokAdsItem",
    "QueryTikTokAdsResponse",
    "Queue",
    "QueueDeleteAllJob",
    "QueueDeleteAllJobResultOption1",
    "QueueDeleteJob",
    "QueueDeleteJobResultOption1",
    "QueueReshuffleJob",
    "QueueReshuffleJobRequest",
    "QueueReshuffleJobResultOption1",
    "QueueSlotPreview",
    "QueueSlotsItem",
    "RaiseCreatorCampaignBudgetBody",
    "RaiseCreatorCampaignBudgetResponse",
    "RcsAgent",
    "RcsBrand",
    "RcsCapability",
    "RcsCard",
    "RcsContent",
    "RcsContentOption1",
    "RcsContentOption2",
    "RcsContentOption3",
    "RcsContentOption4",
    "RcsMedia",
    "RcsSuggestion",
    "RcsSuggestionOption1",
    "RcsSuggestionOption2",
    "RcsSuggestionOption3",
    "RcsSuggestionOption4",
    "RcsSuggestionOption5",
    "RcsSuggestionOption6",
    "RcsTestDevice",
    "ReadKeywordHistoricalMetricsBody",
    "ReadKeywordHistoricalMetricsQuery",
    "ReadKeywordHistoricalMetricsResponse",
    "RedditPlatformOptions",
    "RedditPostEdit",
    "RedditPostLeg",
    "RegisterImessageSenderBody",
    "RegisterImessageSenderResponse",
    "RegisterWhatsAppNumberBody",
    "RegisterWhatsAppNumberResponse",
    "ReinstateCreatorCampaignParticipantResponse",
    "RejectAutomationApprovalBody",
    "RejectAutomationApprovalResponse",
    "RejectCreatorCampaignDraftBody",
    "RejectCreatorCampaignDraftResponse",
    "RejectCreatorCampaignSubmissionBody",
    "RejectCreatorCampaignSubmissionResponse",
    "RejectWhatsAppGroupJoinRequestsBody",
    "RejectWhatsAppGroupJoinRequestsResponse",
    "ReleasePhoneNumberResponse",
    "RemoveAdAccountUserQuery",
    "RemoveAdAccountUserResponse",
    "RemoveAudienceUsersBody",
    "RemoveAudienceUsersResponse",
    "RemoveBrandedCallingIdentityNumbersQuery",
    "RemoveBrandedCallingIdentityNumbersResponse",
    "RemoveCreatorCampaignParticipantResponse",
    "RemoveCreatorPortalAccountResponse",
    "RemoveDiscordMemberRoleResponse",
    "RemoveEmailSendAsQuery",
    "RemoveEmailSendAsResponse",
    "RemoveImessageGroupParticipantQuery",
    "RemoveImessageGroupParticipantResponse",
    "RemoveImessageSandboxContactResponse",
    "RemovePageUserQuery",
    "RemovePageUserResponse",
    "RemoveProductImagesBody",
    "RemoveProductImagesResponse",
    "RemoveRcsTestDeviceResponse",
    "RemoveTeamMemberResponse",
    "RemoveTrackingTagInstallQuery",
    "RemoveTrackingTagInstallResponse",
    "RemoveTrackingTagUserQuery",
    "RemoveTrackingTagUserResponse",
    "RemoveWhatsAppGroupParticipantsBody",
    "RemoveWhatsAppGroupParticipantsResponse",
    "RemoveXBookmarkResponse",
    "RemovedTeamMember",
    "RemovedTeamMemberRemovedUser",
    "ReopenCreatorCampaignSubmissionResponse",
    "ReorderCollectionProductsBody",
    "ReorderCollectionProductsBodyMovesItem",
    "ReorderCollectionProductsResponse",
    "ReorderProductImagesBody",
    "ReorderProductImagesResponse",
    "ReplaceAudienceCompaniesBody",
    "ReplaceAudienceCompaniesQuery",
    "ReplaceAudienceCompaniesResponse",
    "ReplaceAudienceCompaniesResponseOption1",
    "ReplaceStoreMenuBody",
    "ReplaceStoreMenuResponse",
    "ReplyToEmailMessageBody",
    "ReplyToEmailMessageResponse",
    "RequestCreatorCampaignDraftRevisionBody",
    "RequestCreatorCampaignDraftRevisionBodyCommentsItem",
    "RequestCreatorCampaignDraftRevisionResponse",
    "RequestPhoneNumberWhatsAppCodeBody",
    "RequestPhoneNumberWhatsAppCodeResponse",
    "RequestRcsAgentLaunchBody",
    "RequestRcsAgentLaunchBodyConsent",
    "RequestRcsAgentLaunchBodyConsentOptInMethodsItem",
    "RequestRcsAgentLaunchBodyInteractionsItem",
    "RequestRcsAgentLaunchResponse",
    "RequestSmsSenderIdLimitBody",
    "RequestSmsSenderIdLimitResponse",
    "RequestWhatsAppVerificationCodeBody",
    "RequestWhatsAppVerificationCodeResponse",
    "ResendCreatorCampaignInviteResponse",
    "ResendManagedBusinessEmailCodeResponse",
    "ResendSmsRegistrationCodeResponse",
    "ResendTeamInvitationResponse",
    "ResentInvitation",
    "ReserveImessageAvailableNumberResponse",
    "RespondToPhoneNumberRemediationBody",
    "RespondToPhoneNumberRemediationBodyAddress",
    "RespondToPhoneNumberRemediationBodyDocumentsItem",
    "RespondToPhoneNumberRemediationResponse",
    "RespondToPhoneNumberRemediationResponseAdvisoriesItem",
    "RespondToSmsRegistrationReviewBody",
    "RespondToSmsRegistrationReviewBodyAnswersItem",
    "RespondToSmsRegistrationReviewResponse",
    "ResponseTimeBucket",
    "RestageAdChangeBody",
    "RestageAdChangeResponse",
    "RestoreAutomationVersionResponse",
    "RetweetXTweetBody",
    "RetweetXTweetResponse",
    "ReusePhoneNumberSmsRegistrationBody",
    "ReusePhoneNumberSmsRegistrationResponse",
    "Review",
    "ReviewPhoneNumberKycBody",
    "ReviewPhoneNumberKycResponse",
    "ReviewReplyOption1",
    "ReviewReviewer",
    "ReviewSummary",
    "ReviewSummaryRatingCounts",
    "ReviewSummaryRecommendations",
    "ReviewThreadComment",
    "ReviewThreadCommentAuthor",
    "RevokedConnectedApp",
    "RotateSipTrunkCredentialsResponse",
    "RotateTrackingLinkPostbackTokenResponse",
    "RotateTrackingSiteKeyResponse",
    "RunStoreCatalogSyncResponse",
    "SalesChannel",
    "ScheduleBroadcastBody",
    "ScheduleBroadcastResponse",
    "ScheduleEmailMessageBody",
    "ScheduleEmailMessageResponse",
    "ScheduledEmail",
    "SearchAdAccountTargetingQuery",
    "SearchAdAccountTargetingResponse",
    "SearchAdLibraryItem",
    "SearchAdLibraryQuery",
    "SearchAdLibraryResponse",
    "SearchAddressBookPeopleQuery",
    "SearchAddressBookPeopleResponse",
    "SearchAddressBookPeopleResponseSourcesItem",
    "SearchConsoleSitemaps",
    "SearchConsoleSitemapsDataItem",
    "SearchConsoleSitemapsDataItemContentsItem",
    "SearchConsoleSitemapsMeta",
    "SearchConsoleUrlInspection",
    "SearchConsoleUrlInspectionData",
    "SearchConversationsItem",
    "SearchConversationsQuery",
    "SearchConversationsResponse",
    "SearchDiscordMembersQuery",
    "SearchDiscordMembersResponse",
    "SearchMessagesItem",
    "SearchMessagesQuery",
    "SearchMessagesResponse",
    "SearchMessagesResponseMeta",
    "SearchMessagesResponseMetaAccountsSkippedItem",
    "SearchPhoneNumbersQuery",
    "SearchPhoneNumbersResponse",
    "SearchPhoneNumbersResponseDataItem",
    "SearchPlacesQuery",
    "SearchPlacesResponse",
    "SearchXTweetsItem",
    "SearchXTweetsQuery",
    "SearchXTweetsResponse",
    "SendBrandedCallingEmailVerificationResponse",
    "SendBroadcastResponse",
    "SendDiscordDirectMessageBody",
    "SendDiscordDirectMessageBodyAttachmentsItem",
    "SendDiscordDirectMessageBodyEmbedsItem",
    "SendDiscordDirectMessageBodyEmbedsItemAuthor",
    "SendDiscordDirectMessageBodyEmbedsItemFooter",
    "SendDiscordDirectMessageResponse",
    "SendEmailDraftBody",
    "SendEmailDraftResponse",
    "SendEmailMessageBody",
    "SendEmailMessageResponse",
    "SendMessageBody",
    "SendMessageBodyFlow",
    "SendMessageBodyFlowActionPayload",
    "SendMessageBodyLocation",
    "SendMessageBodyRcs",
    "SendMessageResponse",
    "SendStoreDraftOrderInvoiceBody",
    "SendStoreDraftOrderInvoiceResponse",
    "SentMessage",
    "SentMessageAttachmentsItem",
    "SentPrivateReply",
    "SequenceEnrollmentJob",
    "SequenceEnrollmentJobResultOption1",
    "SequenceEnrollmentJobResultOption1FailedItem",
    "SetAdAccountMonthlyCapBody",
    "SetAdAccountMonthlyCapQuery",
    "SetAdAccountMonthlyCapResponse",
    "SetCollectionMetafieldsBody",
    "SetCollectionMetafieldsResponse",
    "SetProductMetafieldsBody",
    "SetProductMetafieldsResponse",
    "SetStoreDiscountStateBody",
    "SetStoreDiscountStateResponse",
    "SetStorePriceListPricesBody",
    "SetStorePriceListPricesBodyPricesItem",
    "SetStorePriceListPricesResponse",
    "SettleCreatorCampaignParticipantBody",
    "SettleCreatorCampaignParticipantResponse",
    "ShareTrackingTagBody",
    "ShareTrackingTagQuery",
    "SharedWhatsAppSandbox",
    "SharedWhatsAppSandboxOption1",
    "SharedWhatsAppSandboxOption1Template",
    "ShipCreatorCampaignSampleBody",
    "ShipCreatorCampaignSampleResponse",
    "SlackDestination",
    "SlackPlatformOptions",
    "SlackPostEdit",
    "SlackPostLeg",
    "SlackWorkspaceMembers",
    "SlackWorkspaceMembersDataItem",
    "SmsCarrierOptOut",
    "SmsNumberLookup",
    "SmsRegistration",
    "SmsRegistrationCheck",
    "SmsRegistrationCheckAdvisoriesItem",
    "SmsRegistrationCheckComposed",
    "SmsRegistrationDetail",
    "SmsRegistrationDetailCampaignContent",
    "SmsRegistrationLink",
    "SmsRegistrationReviewRequest",
    "SmsRegistrationReviewRequestPointsItem",
    "SmsRegistrationSubmission",
    "SmsRegistrationThroughput",
    "SmsSenderId",
    "SmsSenderIdBudget",
    "SmsSenderIdBudgetPendingRequestOption1",
    "SnapchatDestination",
    "SnapchatPlatformOptions",
    "SnapchatPostLeg",
    "Sound",
    "SoundOption1",
    "SoundOption2",
    "StartAutomationManualRunBody",
    "StartAutomationManualRunResponse",
    "StartAutomationRunBody",
    "StartAutomationRunResponse",
    "StartAutomationRunResponseWarningsItem",
    "StartCreatorPortalConnectionBody",
    "StartCreatorPortalConnectionResponse",
    "StartGoogleBusinessVerificationBody",
    "StartGoogleBusinessVerificationBodyContext",
    "StartGoogleBusinessVerificationBodyToken",
    "StartGoogleBusinessVerificationResponse",
    "StartWhatsAppCallerIdVerificationBody",
    "StartWhatsAppCallerIdVerificationResponse",
    "StartWhatsAppSandboxSessionBody",
    "StartWhatsAppSandboxSessionResponse",
    "StartedSupportRunJob",
    "StartedSupportRunJobResultOption1",
    "StartedSupportRunJobRun",
    "Store",
    "StoreAddress",
    "StoreCustomer",
    "StoreDiscount",
    "StoreDiscountAppliesToOption1Option1",
    "StoreDiscountAppliesToOption1Option2",
    "StoreDiscountAppliesToOption1Option3",
    "StoreDiscountMinimumOption1Option1",
    "StoreDiscountMinimumOption1Option2",
    "StoreDiscountValueOption1Option1",
    "StoreDiscountValueOption1Option2",
    "StoreDraftOrder",
    "StoreDraftOrderLineItemsItem",
    "StoreLocation",
    "StoreLocationAddress",
    "StoreMarket",
    "StoreMarketingActivity",
    "StoreMenu",
    "StoreMenuItem",
    "StoreMenuItemInput",
    "StoreMetaobject",
    "StoreMetaobjectDefinition",
    "StoreMetaobjectDefinitionFieldsItem",
    "StoreMetaobjectFieldsItem",
    "StoreMoney",
    "StoreOrder",
    "StoreOrderAttribution",
    "StoreOrderAttributionFirstVisitOption1",
    "StoreOrderAttributionFirstVisitOption1UtmOption1",
    "StoreOrderCustomerOption1",
    "StoreOrderEditPreview",
    "StoreOrderEditPreviewLineItemsItem",
    "StoreOrderFulfillmentsItem",
    "StoreOrderLineItemsItem",
    "StoreOrderLineItemsItemTaxLinesItem",
    "StoreOrderRefund",
    "StoreOrderRefundsItem",
    "StoreOrderRefundsItemLineItemsItem",
    "StoreOrderShippingLinesItem",
    "StorePage",
    "StorePriceList",
    "StoreRedirect",
    "StoreRefundPreview",
    "StoreRefundPreviewLineItemsItem",
    "StoreRefundPreviewTransactionsItem",
    "StoredMention",
    "SubmitPhoneNumberKycBody",
    "SubmitPhoneNumberKycBodyReviewAdvisoriesItem",
    "SubmitPhoneNumberKycResponse",
    "SubmitPhoneNumberKycResponseAdvisoriesItem",
    "SubmitPhoneNumberKycResponseNumbersItem",
    "SupportRun",
    "SupportRunDiagnosisOption1",
    "SupportRunJob",
    "SupportRunSupportTicketOption1",
    "SupportRunUsage",
    "SuspendCreatorCampaignParticipantResponse",
    "SyncMentionsBody",
    "SyncMentionsResponse",
    "TagManagerContainer",
    "TakeOverAutomationResponse",
    "TargetingPreset",
    "TargetingSpec",
    "TeamAuditEntry",
    "TeamAuditEntryActorOption1",
    "TeamMember",
    "TeamMemberRemovalJob",
    "TeamMemberRemovalJobResultOption1",
    "TeamWebhookDelivery",
    "TelegramDestination",
    "TelegramPlatformOptions",
    "TelegramPostEdit",
    "TelegramPostLeg",
    "ThreadControlChange",
    "ThreadControlChangeControl",
    "ThreadsDestination",
    "ThreadsPlatformOptions",
    "ThreadsPostLeg",
    "TikTokPlatformOptions",
    "TikTokPlatformOptionsMusicSoundInfo",
    "TiktokDestination",
    "TiktokPostLeg",
    "TiktokPostLegErrorOption1",
    "TrackingAdAccount",
    "TrackingAdAccountDestinationsItem",
    "TrackingAdAccountLink",
    "TrackingAdAccountRulesItem",
    "TrackingAdAccountRulesItemEventValuesOption1ValueOption1",
    "TrackingAdAccountRulesItemEventValuesOption1ValueOption2",
    "TrackingAdAccountRulesItemEventValuesOption1ValueOption3",
    "TrackingLink",
    "TrackingLinkCampaignOption1",
    "TrackingLinkDestinationsItem",
    "TrackingLinkStats",
    "TrackingLinkStatsDestinationsItem",
    "TrackingLinkStatsRevenueItem",
    "TrackingSite",
    "TrackingSiteAdClicks",
    "TrackingSiteCheck",
    "TrackingSiteCheckOption1",
    "TrackingSiteCheckOption2",
    "TrackingSiteCheckOption3",
    "TrackingSiteChecksItem",
    "TrackingSiteCustomEventsItem",
    "TrackingSiteCustomHostnameOption1",
    "TrackingSiteCustomHostnameOption1DnsRecord",
    "TrackingSiteDnsSetup",
    "TrackingSiteDnsSetupOption1",
    "TrackingSiteDnsSetupOption2",
    "TrackingSiteHit",
    "TrackingSiteInstall",
    "TrackingSitePixelsItem",
    "TrackingSiteProxyOption1",
    "TrackingSiteProxyOption1GoogleTagsItem",
    "TrackingSiteSeenEvent",
    "TrackingSiteSetup",
    "TrackingSiteTagCheck",
    "TrackingSiteTagCheckFailureOption1",
    "TrackingSiteTagCheckPublishedContainersItem",
    "TrackingTagAudit",
    "TrackingTagAuditDatasetOption1",
    "TrackingTagAuditDatasetsItem",
    "TrackingTagAuditEventsItem",
    "TrackingTagAuditEventsItemDailyItem",
    "TrackingTagAuditEventsItemDedupItem",
    "TrackingTagAuditEventsItemDiagnosticsItem",
    "TrackingTagAuditEventsItemMatchKeysItem",
    "TrackingTagAuditFindingsItem",
    "TrackingTagAuditFindingsItemFix",
    "TrackingTagAuditUnavailableItem",
    "TrackingTagAuditWindow",
    "TransferCallBody",
    "TransferCallResponse",
    "TrashEmailMessageQuery",
    "TrashEmailMessageResponse",
    "TrashedFile",
    "TwitterDestination",
    "TwitterPlatformOptions",
    "TwitterPlatformOptionsArticle",
    "TwitterPlatformOptionsArticleContentState",
    "TwitterPlatformOptionsArticleContentStateBlocksItem",
    "TwitterPlatformOptionsArticleContentStateBlocksItemData",
    "TwitterPlatformOptionsArticleContentStateBlocksItemDataCashtagsItem",
    "TwitterPlatformOptionsArticleContentStateBlocksItemEntityRangesItem",
    "TwitterPlatformOptionsArticleContentStateBlocksItemInlineStyleRangesItem",
    "TwitterPlatformOptionsArticleContentStateEntitiesItem",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption1",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption1Data",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption2Data",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption3",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption3Data",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption4",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption4Data",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption5",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption5Data",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption6",
    "TwitterPlatformOptionsArticleContentStateEntitiesItemValueOption7",
    "TwitterPlatformOptionsArticleCover",
    "TwitterPlatformOptionsPoll",
    "TwitterPlatformOptionsSensitiveMedia",
    "TwitterPlatformOptionsThreadItemsItem",
    "TwitterPostEdit",
    "TwitterPostLeg",
    "TypingIndicator",
    "UnblockAccountUserBody",
    "UnblockAccountUserResponse",
    "UnblockWhatsAppUsersBody",
    "UnblockWhatsAppUsersResponse",
    "UndoAutomationActionResponse",
    "UndoXRetweetResponse",
    "UnfollowXUserResponse",
    "UnlikePostQuery",
    "UnlikePostResponse",
    "UnlinkTrackingDestinationCampaignsBody",
    "UnlinkTrackingDestinationCampaignsQuery",
    "UnlinkTrackingDestinationCampaignsResponse",
    "UnlinkWhatsAppCatalogQuery",
    "UnlinkWhatsAppCatalogResponse",
    "UnparkAccountsBody",
    "UnparkAccountsResponse",
    "UnparkAccountsResult",
    "UnparkAccountsResultResultsItem",
    "UnpinDiscordMessageResponse",
    "UnshareTrackingTagQuery",
    "UpdateAccountBody",
    "UpdateAccountBodyXCapabilities",
    "UpdateAccountGroupBody",
    "UpdateAccountGroupResponse",
    "UpdateAccountResponse",
    "UpdateAccountSettingsBody",
    "UpdateAccountSettingsBodyOption1",
    "UpdateAccountSettingsBodyOption10",
    "UpdateAccountSettingsBodyOption11",
    "UpdateAccountSettingsBodyOption12",
    "UpdateAccountSettingsBodyOption2",
    "UpdateAccountSettingsBodyOption3",
    "UpdateAccountSettingsBodyOption4",
    "UpdateAccountSettingsBodyOption5",
    "UpdateAccountSettingsBodyOption6",
    "UpdateAccountSettingsBodyOption7",
    "UpdateAccountSettingsBodyOption8",
    "UpdateAccountSettingsBodyOption9",
    "UpdateAccountSettingsResponse",
    "UpdateAdAccountAutomationControlsBody",
    "UpdateAdAccountAutomationControlsResponse",
    "UpdateAdAccountBidStrategyBody",
    "UpdateAdAccountBidStrategyQuery",
    "UpdateAdAccountBidStrategyResponse",
    "UpdateAdAccountBody",
    "UpdateAdAccountExtensionAssetsBody",
    "UpdateAdAccountExtensionAssetsBodyUpdatesItem",
    "UpdateAdAccountExtensionAssetsBodyUpdatesItemCalloutAsset",
    "UpdateAdAccountExtensionAssetsBodyUpdatesItemSitelinkAsset",
    "UpdateAdAccountExtensionAssetsQuery",
    "UpdateAdAccountExtensionAssetsResponse",
    "UpdateAdAccountExtensionAssetsResponseOption1",
    "UpdateAdAccountLabelBody",
    "UpdateAdAccountLabelQuery",
    "UpdateAdAccountLabelResponse",
    "UpdateAdAccountManagerLinkBody",
    "UpdateAdAccountManagerLinkQuery",
    "UpdateAdAccountManagerLinkResponse",
    "UpdateAdAccountNegativeKeywordListBody",
    "UpdateAdAccountNegativeKeywordListKeywordsBody",
    "UpdateAdAccountNegativeKeywordListKeywordsQuery",
    "UpdateAdAccountNegativeKeywordListKeywordsResponse",
    "UpdateAdAccountNegativeKeywordListQuery",
    "UpdateAdAccountNegativeKeywordListResponse",
    "UpdateAdAccountNegativeKeywordListResponseOption1",
    "UpdateAdAccountQuery",
    "UpdateAdAccountResponse",
    "UpdateAdAccountResponseOption1",
    "UpdateAdAccountResponseOption1UrlTracking",
    "UpdateAdBody",
    "UpdateAdBodyAssetGroup",
    "UpdateAdBodyAssetGroupImages",
    "UpdateAdBodyCreative",
    "UpdateAdBodyDemandGen",
    "UpdateAdBodyDemandGenImages",
    "UpdateAdBodyTargeting",
    "UpdateAdBodyTargetingInterestsOption1Item",
    "UpdateAdChangeBody",
    "UpdateAdChangeResponse",
    "UpdateAdIdentityBody",
    "UpdateAdIdentityResponse",
    "UpdateAdQuery",
    "UpdateAdResponse",
    "UpdateAdSetAudiencesBody",
    "UpdateAdSetAudiencesQuery",
    "UpdateAdSetAudiencesResponse",
    "UpdateAdSetBody",
    "UpdateAdSetBodyTargeting",
    "UpdateAdSetBodyTargetingCitiesItem",
    "UpdateAdSetBodyTargetingCustomLocationsItem",
    "UpdateAdSetBodyTargetingExcludedLocations",
    "UpdateAdSetBodyTargetingInterestsItem",
    "UpdateAdSetBodyTargetingPlacements",
    "UpdateAdSetBodyTargetingRegionsItem",
    "UpdateAdSetQuery",
    "UpdateAdSetResponse",
    "UpdateAdUrlTagsBody",
    "UpdateAdUrlTagsBodyCreative",
    "UpdateAdUrlTagsQuery",
    "UpdateAdUrlTagsResponse",
    "UpdateAudienceBody",
    "UpdateAudienceBodyCombinedListRulesItem",
    "UpdateAudienceQuery",
    "UpdateAudienceResponse",
    "UpdateAutomationBody",
    "UpdateAutomationControlsBody",
    "UpdateAutomationControlsResponse",
    "UpdateAutomationResponse",
    "UpdateAutomationTemplateBody",
    "UpdateAutomationTemplateResponse",
    "UpdateBalanceAutoRechargeBody",
    "UpdateBalanceAutoRechargeResponse",
    "UpdateBlogArticleBody",
    "UpdateBlogArticleResponse",
    "UpdateBlogBody",
    "UpdateBlogResponse",
    "UpdateBrandedCallingIdentityBody",
    "UpdateBrandedCallingIdentityBodyReviewAnswersValue",
    "UpdateBrandedCallingIdentityResponse",
    "UpdateBroadcastBody",
    "UpdateBroadcastResponse",
    "UpdateBusinessAgentBudgetBody",
    "UpdateBusinessAgentBudgetBodyBudgetsItem",
    "UpdateBusinessAgentBudgetResponse",
    "UpdateBusinessAgentBusinessInformationBody",
    "UpdateBusinessAgentBusinessInformationBodyContactInfo",
    "UpdateBusinessAgentBusinessInformationResponse",
    "UpdateBusinessAgentConnectorBody",
    "UpdateBusinessAgentConnectorResponse",
    "UpdateBusinessAgentConnectorToolBody",
    "UpdateBusinessAgentConnectorToolResponse",
    "UpdateBusinessAgentFaqBody",
    "UpdateBusinessAgentFaqResponse",
    "UpdateBusinessAgentSettingsBody",
    "UpdateBusinessAgentSettingsBodyFollowup",
    "UpdateBusinessAgentSettingsBodyHandoff",
    "UpdateBusinessAgentSettingsBodyRollout",
    "UpdateBusinessAgentSettingsQuery",
    "UpdateBusinessAgentSettingsResponse",
    "UpdateBusinessAgentSkillBody",
    "UpdateBusinessAgentSkillResponse",
    "UpdateBusinessAgentUiSkillBody",
    "UpdateBusinessAgentUiSkillResponse",
    "UpdateBusinessAgentWebsiteBody",
    "UpdateBusinessAgentWebsiteResponse",
    "UpdateCalendarEventBody",
    "UpdateCalendarEventResponse",
    "UpdateCampaignAdScheduleBody",
    "UpdateCampaignAdScheduleBodyScheduleItem",
    "UpdateCampaignAdScheduleQuery",
    "UpdateCampaignAdScheduleResponse",
    "UpdateCampaignAssetsBody",
    "UpdateCampaignAssetsQuery",
    "UpdateCampaignAssetsResponse",
    "UpdateCampaignBody",
    "UpdateCampaignConversionGoalsBody",
    "UpdateCampaignConversionGoalsBodyGoalsItem",
    "UpdateCampaignConversionGoalsQuery",
    "UpdateCampaignConversionGoalsResponse",
    "UpdateCampaignNegativeKeywordListsBody",
    "UpdateCampaignNegativeKeywordListsQuery",
    "UpdateCampaignNegativeKeywordListsResponse",
    "UpdateCampaignNegativeKeywordsBody",
    "UpdateCampaignNegativeKeywordsQuery",
    "UpdateCampaignNegativeKeywordsResponse",
    "UpdateCampaignQuery",
    "UpdateCampaignResponse",
    "UpdateCampaignTargetingBody",
    "UpdateCampaignTargetingBodyDevicesItemOption2",
    "UpdateCampaignTargetingBodyLocationsOption2",
    "UpdateCampaignTargetingQuery",
    "UpdateCampaignTargetingResponse",
    "UpdateCollectionBody",
    "UpdateCollectionResponse",
    "UpdateCommentBody",
    "UpdateCommentQuery",
    "UpdateCommentResponse",
    "UpdateConnectionDomainBody",
    "UpdateConnectionDomainResponse",
    "UpdateConnectionOrganizationBody",
    "UpdateConnectionOrganizationResponse",
    "UpdateConnectionSettingsBody",
    "UpdateConnectionSettingsBodyWelcomeScreen",
    "UpdateConnectionSettingsBodyWelcomeScreenTheme",
    "UpdateConnectionSettingsResponse",
    "UpdateContactBody",
    "UpdateContactFieldBody",
    "UpdateContactFieldResponse",
    "UpdateContactResponse",
    "UpdateConversationBody",
    "UpdateConversationResponse",
    "UpdateCreativeBody",
    "UpdateCreativeQuery",
    "UpdateCreativeResponse",
    "UpdateCreatorCampaignBody",
    "UpdateCreatorCampaignBodyCaps",
    "UpdateCreatorCampaignResponse",
    "UpdateCreatorPortalSubmissionBody",
    "UpdateCreatorPortalSubmissionResponse",
    "UpdateCrmContactBody",
    "UpdateCrmContactResponse",
    "UpdateCrmDealBody",
    "UpdateCrmDealResponse",
    "UpdateDefaultAccountDestinationBody",
    "UpdateDefaultAccountDestinationResponse",
    "UpdateDiscordEventBody",
    "UpdateDiscordEventResponse",
    "UpdateDiscordRoleBody",
    "UpdateDiscordRoleResponse",
    "UpdateEmailDraftBody",
    "UpdateEmailDraftResponse",
    "UpdateEmailMessageBody",
    "UpdateEmailMessageResponse",
    "UpdateEmailSignatureBody",
    "UpdateEmailSignatureResponse",
    "UpdateEmailThreadBody",
    "UpdateEmailThreadResponse",
    "UpdateFileBody",
    "UpdateFileResponse",
    "UpdateForwardingRuleBody",
    "UpdateForwardingRuleResponse",
    "UpdateGoogleBusinessAttributesBody",
    "UpdateGoogleBusinessAttributesBodyAttributesItem",
    "UpdateGoogleBusinessAttributesBodyAttributesItemRepeatedEnumValue",
    "UpdateGoogleBusinessAttributesBodyAttributesItemUriValuesItem",
    "UpdateGoogleBusinessAttributesResponse",
    "UpdateGoogleBusinessFoodMenusBody",
    "UpdateGoogleBusinessFoodMenusBodyMenusItem",
    "UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItem",
    "UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItem",
    "UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributes",
    "UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributesIngredientsItem",
    "UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributesPortionSize",
    "UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemAttributesPrice",
    "UpdateGoogleBusinessFoodMenusBodyMenusItemSectionsItemItemsItemOptionsItem",
    "UpdateGoogleBusinessFoodMenusResponse",
    "UpdateGoogleBusinessLocationBody",
    "UpdateGoogleBusinessLocationResponse",
    "UpdateGoogleBusinessPlaceActionBody",
    "UpdateGoogleBusinessPlaceActionResponse",
    "UpdateGoogleBusinessServicesBody",
    "UpdateGoogleBusinessServicesResponse",
    "UpdateImessageGroupBody",
    "UpdateImessageGroupResponse",
    "UpdateImessageSenderBody",
    "UpdateImessageSenderResponse",
    "UpdateKeywordBody",
    "UpdateKeywordQuery",
    "UpdateKeywordResponse",
    "UpdateLeadBody",
    "UpdateLeadQuery",
    "UpdateLeadResponse",
    "UpdateManagedBusinessBody",
    "UpdateManagedBusinessResponse",
    "UpdateMessageBody",
    "UpdateMessageBodyReplyMarkup",
    "UpdateMessageBodyReplyMarkupKeyboardItemItem",
    "UpdateMessageResponse",
    "UpdateMessagingProfileBody",
    "UpdateMessagingProfileBodyMenuOption1Item",
    "UpdateMessagingProfileBodyMenuOption1ItemButtonsItem",
    "UpdateMessagingProfileResponse",
    "UpdateOAuthAppBody",
    "UpdateOAuthAppResponse",
    "UpdatePageInfoBody",
    "UpdatePageInfoResponse",
    "UpdatePhoneNumberBody",
    "UpdatePhoneNumberResponse",
    "UpdatePostBody",
    "UpdatePostCommentSettingsBody",
    "UpdatePostCommentSettingsResponse",
    "UpdatePostRecyclingBody",
    "UpdatePostRecyclingResponse",
    "UpdatePostResponse",
    "UpdateProductBody",
    "UpdateProductResponse",
    "UpdateProfileBody",
    "UpdateProfileResponse",
    "UpdateQueueBody",
    "UpdateQueueResponse",
    "UpdateRcsAgentBody",
    "UpdateRcsAgentResponse",
    "UpdateResultsSettingsBody",
    "UpdateResultsSettingsBodyProfit",
    "UpdateResultsSettingsResponse",
    "UpdateStoreDiscountBody",
    "UpdateStoreDiscountResponse",
    "UpdateStoreMetaobjectBody",
    "UpdateStoreMetaobjectResponse",
    "UpdateStoreOrderBody",
    "UpdateStoreOrderBodyShippingAddress",
    "UpdateStoreOrderResponse",
    "UpdateStorePageBody",
    "UpdateStorePageResponse",
    "UpdateStoreRedirectBody",
    "UpdateStoreRedirectResponse",
    "UpdateTargetingPresetBody",
    "UpdateTargetingPresetResponse",
    "UpdateTrackingConversionActionBody",
    "UpdateTrackingConversionActionQuery",
    "UpdateTrackingConversionActionResponse",
    "UpdateTrackingCustomConversionBody",
    "UpdateTrackingCustomConversionQuery",
    "UpdateTrackingCustomConversionResponse",
    "UpdateTrackingCustomGoalBody",
    "UpdateTrackingCustomGoalQuery",
    "UpdateTrackingCustomGoalResponse",
    "UpdateTrackingDestinationBody",
    "UpdateTrackingDestinationQuery",
    "UpdateTrackingDestinationResponse",
    "UpdateTrackingEventBody",
    "UpdateTrackingEventResponse",
    "UpdateTrackingEventResponseDestinationsItem",
    "UpdateTrackingGoalsBody",
    "UpdateTrackingGoalsQuery",
    "UpdateTrackingGoalsResponse",
    "UpdateTrackingGoalsResponseOption1",
    "UpdateTrackingLinkBody",
    "UpdateTrackingLinkResponse",
    "UpdateTrackingSiteBody",
    "UpdateTrackingSiteResponse",
    "UpdateTrackingTagBody",
    "UpdateTrackingTagEventBody",
    "UpdateTrackingTagEventQuery",
    "UpdateTrackingTagEventResponse",
    "UpdateTrackingTagQuery",
    "UpdateTrackingTagResponse",
    "UpdateVariantPricesBody",
    "UpdateVariantPricesBodyVariantsItem",
    "UpdateVariantPricesResponse",
    "UpdateWebhookBody",
    "UpdateWebhookResponse",
    "UpdateWhatsAppBusinessProfileBody",
    "UpdateWhatsAppBusinessProfileResponse",
    "UpdateWhatsAppCallingBody",
    "UpdateWhatsAppCallingResponse",
    "UpdateWhatsAppCommerceSettingsBody",
    "UpdateWhatsAppCommerceSettingsResponse",
    "UpdateWhatsAppConversationalAutomationBody",
    "UpdateWhatsAppConversationalAutomationResponse",
    "UpdateWhatsAppFlowBody",
    "UpdateWhatsAppFlowResponse",
    "UpdateWhatsAppFlowsEncryptionKeyBody",
    "UpdateWhatsAppFlowsEncryptionKeyResponse",
    "UpdateWhatsAppGroupBody",
    "UpdateWhatsAppGroupResponse",
    "UpdateWhatsAppTemplateBody",
    "UpdateWhatsAppTemplateResponse",
    "UpdateWorkspaceBody",
    "UpdateWorkspaceResponse",
    "UpdatedConversation",
    "UpdatedMessage",
    "UploadFileBody",
    "UploadFileResponse",
    "UploadPhoneNumberKycDocumentBody",
    "UploadPhoneNumberKycDocumentBodyOption2",
    "UploadPhoneNumberKycDocumentResponse",
    "UploadPhoneNumberPortInDocumentBody",
    "UploadPhoneNumberPortInDocumentResponse",
    "UploadRcsAssetBody",
    "UploadRcsAssetResponse",
    "UpsertStoreMarketingActivityBody",
    "UpsertStoreMarketingActivityBodyBudget",
    "UpsertStoreMarketingActivityBodyUtm",
    "UpsertStoreMarketingActivityResponse",
    "Usage",
    "UsageCurrentPeriod",
    "UsageLimits",
    "ValidateAdAccountAdBody",
    "ValidateAdAccountAdQuery",
    "ValidateAdAccountAdResponse",
    "ValidateAdAccountAdResponseAppliedDefaults",
    "ValidateAdAccountBody",
    "ValidateAdAccountBoostBody",
    "ValidateAdAccountBoostQuery",
    "ValidateAdAccountBoostResponse",
    "ValidateAdAccountCampaignBody",
    "ValidateAdAccountCampaignQuery",
    "ValidateAdAccountCampaignResponse",
    "ValidateAdAccountCreativeBody",
    "ValidateAdAccountCreativeQuery",
    "ValidateAdAccountCreativeResponse",
    "ValidateAdAccountCreativeResponseNodesItem",
    "ValidateAdAccountMessagingAdBody",
    "ValidateAdAccountMessagingAdQuery",
    "ValidateAdAccountMessagingAdResponse",
    "ValidateAdAccountResponse",
    "ValidateAdSetUpdateBody",
    "ValidateAdSetUpdateResponse",
    "ValidateAdUpdateBody",
    "ValidateAdUpdateResponse",
    "ValidateMediaBody",
    "ValidateMediaResponse",
    "ValidatePostBody",
    "ValidatePostJobBody",
    "ValidatePostJobResponse",
    "ValidatePostResponse",
    "ValidateStoreOrderEditBody",
    "ValidateStoreOrderEditBodyAddItem",
    "ValidateStoreOrderEditResponse",
    "ValidateStoreOrderRefundBody",
    "ValidateStoreOrderRefundBodyLineItemsItem",
    "ValidateStoreOrderRefundBodyShippingOption1",
    "ValidateStoreOrderRefundBodyShippingOption2",
    "ValidateStoreOrderRefundResponse",
    "Verification",
    "VerificationCheck",
    "VerifiedKey",
    "VerifiedKeyKeyOption1",
    "VerifiedKeyLimits",
    "VerifiedKeyOauthTokenOption1",
    "VerifiedKeyTeam",
    "VerifiedKeyUser",
    "VerifyAuthResponse",
    "VerifyBrandedCallingEmailBody",
    "VerifyBrandedCallingEmailResponse",
    "VerifySmsRegistrationCodeBody",
    "VerifySmsRegistrationCodeResponse",
    "VerifyWhatsAppCallerIdBody",
    "VerifyWhatsAppCallerIdResponse",
    "VerifyWhatsAppVerificationCodeBody",
    "VerifyWhatsAppVerificationCodeResponse",
    "VideoTranscript",
    "VideoTranscriptAvailableTracksItem",
    "VideoTranscriptCuesItem",
    "WeChatIpAllowlist",
    "Webhook",
    "WebhookCredentials",
    "WebhookDeliveryBreakdown",
    "WebhookDeliveryBucket",
    "WebhookDeliveryStats",
    "WebhookSubscription",
    "WebhookSubscriptionOption1",
    "WebhookSubscriptionOption2",
    "WebhookSubscriptionRepair",
    "WebhookSubscriptionRepairOption1",
    "WebhookSubscriptionRepairOption2",
    "WebhookTest",
    "WhatsAppBusinessProfile",
    "WhatsAppBusinessProfileDisplayName",
    "WhatsAppBusinessProfileUsername",
    "WhatsAppCallEstimate",
    "WhatsAppCallEstimateBreakdown",
    "WhatsAppCallEstimateRates",
    "WhatsAppFlow",
    "WhatsAppFlowAsset",
    "WhatsAppFlowPreview",
    "WhatsAppFlowResponse",
    "WhatsAppFlowVersion",
    "WhatsAppFlowsEncryptionKey",
    "WhatsAppLibraryTemplate",
    "WhatsAppPlatformOptions",
    "WhatsAppSdkConfig",
    "WhatsAppTemplate",
    "WhatsappDestination",
    "WhatsappPostLeg",
    "Workspace",
    "WorkspaceBilling",
    "XBookmark",
    "XFollow",
    "XPricing",
    "XPricingOperationsItem",
    "XPricingOperationsItemTriggeredByItem",
    "XPricingTiersItem",
    "XRetweet",
    "XTweet",
    "XTweetAuthor",
    "YouTubePlatformOptions",
    "YouTubePostEditOptions",
    "YouTubeVideoEdit",
    "YouTubeVideoEditJob",
    "YouTubeVideoEditJobResultOption1",
    "YoutubeDestination",
    "YoutubePostEdit",
    "YoutubePostLeg",
]
