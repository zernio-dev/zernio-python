from __future__ import annotations

from ..operation import OperationSpec

OPERATIONS: dict[str, OperationSpec] = {
    "createCustomEndpointTest": OperationSpec(
        method="POST", path="/accounts/{accountId}/custom-endpoint-tests"
    ),
    "discoverImapSettings": OperationSpec(
        method="POST", path="/connections/imap/discovery"
    ),
    "connectImapMailbox": OperationSpec(method="POST", path="/connections/imap"),
    "listEmailSendAs": OperationSpec(method="GET", path="/email/send-as"),
    "declareEmailSendAs": OperationSpec(method="POST", path="/email/send-as"),
    "removeEmailSendAs": OperationSpec(method="DELETE", path="/email/send-as/{email}"),
    "listEmailSharedMailboxes": OperationSpec(
        method="GET", path="/email/shared-mailboxes"
    ),
    "addEmailSharedMailbox": OperationSpec(
        method="POST", path="/email/shared-mailboxes"
    ),
    "listEmailSignatures": OperationSpec(method="GET", path="/email/signatures"),
    "createEmailSignature": OperationSpec(method="POST", path="/email/signatures"),
    "importEmailSignatures": OperationSpec(
        method="POST", path="/email/signatures/imports"
    ),
    "getEmailSignature": OperationSpec(
        method="GET", path="/email/signatures/{signatureId}"
    ),
    "updateEmailSignature": OperationSpec(
        method="PATCH", path="/email/signatures/{signatureId}"
    ),
    "deleteEmailSignature": OperationSpec(
        method="DELETE", path="/email/signatures/{signatureId}"
    ),
    "listEmailDrafts": OperationSpec(
        method="GET", path="/email/drafts", cursor="query"
    ),
    "createEmailDraft": OperationSpec(
        method="POST", path="/email/drafts", idempotency_required=True
    ),
    "getEmailDraft": OperationSpec(method="GET", path="/email/drafts/{draftId}"),
    "updateEmailDraft": OperationSpec(method="PATCH", path="/email/drafts/{draftId}"),
    "deleteEmailDraft": OperationSpec(method="DELETE", path="/email/drafts/{draftId}"),
    "sendEmailDraft": OperationSpec(
        method="POST", path="/email/drafts/{draftId}/send", idempotency_required=True
    ),
    "listEmailMessages": OperationSpec(
        method="GET", path="/email/messages", cursor="query"
    ),
    "sendEmailMessage": OperationSpec(
        method="POST", path="/email/messages", idempotency_required=True
    ),
    "replyToEmailMessage": OperationSpec(
        method="POST",
        path="/email/messages/{messageId}/replies",
        idempotency_required=True,
    ),
    "forwardEmailMessage": OperationSpec(
        method="POST",
        path="/email/messages/{messageId}/forwards",
        idempotency_required=True,
    ),
    "listScheduledEmailMessages": OperationSpec(
        method="GET", path="/email/scheduled-messages", cursor="query"
    ),
    "scheduleEmailMessage": OperationSpec(
        method="POST", path="/email/scheduled-messages", idempotency_required=True
    ),
    "getScheduledEmailMessage": OperationSpec(
        method="GET", path="/email/scheduled-messages/{scheduleId}"
    ),
    "cancelScheduledEmailMessage": OperationSpec(
        method="DELETE", path="/email/scheduled-messages/{scheduleId}"
    ),
    "getEmailMessage": OperationSpec(method="GET", path="/email/messages/{messageId}"),
    "updateEmailMessage": OperationSpec(
        method="PATCH", path="/email/messages/{messageId}"
    ),
    "trashEmailMessage": OperationSpec(
        method="DELETE", path="/email/messages/{messageId}"
    ),
    "getEmailThread": OperationSpec(method="GET", path="/email/threads/{threadId}"),
    "updateEmailThread": OperationSpec(
        method="PATCH", path="/email/threads/{threadId}"
    ),
    "listEmailLabels": OperationSpec(method="GET", path="/email/labels"),
    "createEmailLabel": OperationSpec(method="POST", path="/email/labels"),
    "deleteEmailLabel": OperationSpec(method="DELETE", path="/email/labels/{labelId}"),
    "listEmailThreads": OperationSpec(
        method="GET", path="/email/threads", cursor="query"
    ),
    "downloadEmailAttachment": OperationSpec(
        method="GET",
        path="/email/messages/{messageId}/attachments/{attachmentId}",
        binary=True,
    ),
    "listEmailFolders": OperationSpec(method="GET", path="/email/folders"),
    "getEmailTracking": OperationSpec(
        method="GET", path="/email/tracking/{trackingId}"
    ),
    "searchAddressBookPeople": OperationSpec(method="GET", path="/address-book/people"),
    "listAddressBookGroups": OperationSpec(method="GET", path="/address-book/groups"),
    "getConnectionSettings": OperationSpec(method="GET", path="/connections/settings"),
    "updateConnectionSettings": OperationSpec(
        method="PATCH", path="/connections/settings"
    ),
    "listOAuthApps": OperationSpec(
        method="GET", path="/connections/oauth-apps", cursor="query"
    ),
    "createOAuthApp": OperationSpec(method="POST", path="/connections/oauth-apps"),
    "getOAuthApp": OperationSpec(method="GET", path="/connections/oauth-apps/{appId}"),
    "updateOAuthApp": OperationSpec(
        method="PATCH", path="/connections/oauth-apps/{appId}"
    ),
    "deleteOAuthApp": OperationSpec(
        method="DELETE", path="/connections/oauth-apps/{appId}"
    ),
    "createOAuthAppCheck": OperationSpec(
        method="POST", path="/connections/oauth-apps/{appId}/checks"
    ),
    "listConnectionInvites": OperationSpec(
        method="GET", path="/connections/invites", cursor="query"
    ),
    "createConnectionInvite": OperationSpec(method="POST", path="/connections/invites"),
    "getConnectionInvite": OperationSpec(
        method="GET", path="/connections/invites/{inviteId}"
    ),
    "deleteConnectionInvite": OperationSpec(
        method="DELETE", path="/connections/invites/{inviteId}"
    ),
    "listConnectionDomains": OperationSpec(
        method="GET", path="/connections/domains", cursor="query"
    ),
    "createConnectionDomain": OperationSpec(method="POST", path="/connections/domains"),
    "getConnectionDomain": OperationSpec(
        method="GET", path="/connections/domains/{domainId}"
    ),
    "updateConnectionDomain": OperationSpec(
        method="PATCH", path="/connections/domains/{domainId}"
    ),
    "deleteConnectionDomain": OperationSpec(
        method="DELETE", path="/connections/domains/{domainId}"
    ),
    "createConnectionDomainCheck": OperationSpec(
        method="POST", path="/connections/domains/{domainId}/checks"
    ),
    "listConnectionOrganizations": OperationSpec(
        method="GET", path="/connections/organizations", cursor="query"
    ),
    "createConnectionOrganization": OperationSpec(
        method="POST", path="/connections/organizations"
    ),
    "getConnectionOrganization": OperationSpec(
        method="GET", path="/connections/organizations/{orgConnectionId}"
    ),
    "updateConnectionOrganization": OperationSpec(
        method="PATCH", path="/connections/organizations/{orgConnectionId}"
    ),
    "deleteConnectionOrganization": OperationSpec(
        method="DELETE", path="/connections/organizations/{orgConnectionId}"
    ),
    "createConnectionOrganizationCheck": OperationSpec(
        method="POST", path="/connections/organizations/{orgConnectionId}/checks"
    ),
    "listConnectionOrganizationUsers": OperationSpec(
        method="GET",
        path="/connections/organizations/{orgConnectionId}/users",
        cursor="query",
    ),
    "createConnection": OperationSpec(method="POST", path="/connections"),
    "getWhatsAppSdkConfig": OperationSpec(
        method="GET", path="/connections/whatsapp/sdk-config"
    ),
    "getWeChatIpAllowlist": OperationSpec(
        method="GET", path="/connections/wechat/ip-allowlist"
    ),
    "getConnection": OperationSpec(method="GET", path="/connections/{connectionId}"),
    "listConnectionOptions": OperationSpec(
        method="GET", path="/connections/{connectionId}/options", cursor="query"
    ),
    "completeConnection": OperationSpec(
        method="POST", path="/connections/{connectionId}/complete"
    ),
    "createConnectionCode": OperationSpec(
        method="POST", path="/connections/{connectionId}/code"
    ),
    "listAccounts": OperationSpec(method="GET", path="/accounts", cursor="query"),
    "listAccountHealth": OperationSpec(
        method="GET", path="/account-health", cursor="query"
    ),
    "listAccountGroups": OperationSpec(
        method="GET", path="/accounts/groups", cursor="query"
    ),
    "createAccountGroup": OperationSpec(
        method="POST", path="/accounts/groups", idempotency_required=True
    ),
    "getAccountGroup": OperationSpec(method="GET", path="/accounts/groups/{groupId}"),
    "updateAccountGroup": OperationSpec(
        method="PATCH", path="/accounts/groups/{groupId}"
    ),
    "deleteAccountGroup": OperationSpec(
        method="DELETE", path="/accounts/groups/{groupId}"
    ),
    "getAccount": OperationSpec(method="GET", path="/accounts/{accountId}"),
    "updateAccount": OperationSpec(method="PATCH", path="/accounts/{accountId}"),
    "deleteAccount": OperationSpec(
        method="DELETE",
        path="/accounts/{accountId}",
        idempotency_required=True,
        job=True,
    ),
    "getAccountHealth": OperationSpec(
        method="GET", path="/accounts/{accountId}/health"
    ),
    "createAccountHealthCheck": OperationSpec(
        method="POST", path="/accounts/{accountId}/health-checks"
    ),
    "listAccountPosts": OperationSpec(
        method="GET", path="/accounts/{accountId}/posts", cursor="query"
    ),
    "listExternalPosts": OperationSpec(
        method="GET", path="/accounts/{accountId}/external-posts", cursor="query"
    ),
    "listTeamExternalPosts": OperationSpec(
        method="GET", path="/external-posts", cursor="query"
    ),
    "listPostReactions": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/posts/{postId}/reactions",
        cursor="query",
    ),
    "createExternalPostsSync": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/external-posts/syncs",
        idempotency_required=True,
        job=True,
    ),
    "createYouTubeVideoEdit": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/youtube-videos/{videoId}/edits",
        idempotency_required=True,
        job=True,
    ),
    "getYouTubeVideoCaptions": OperationSpec(
        method="GET", path="/accounts/{accountId}/youtube-videos/{videoId}/captions"
    ),
    "parkAccounts": OperationSpec(
        method="POST", path="/accounts/park", idempotency_required=True
    ),
    "unparkAccounts": OperationSpec(
        method="POST", path="/accounts/unpark", idempotency_required=True
    ),
    "createAccountProfileMove": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/profile-moves",
        idempotency_required=True,
        job=True,
    ),
    "getAccountRelationship": OperationSpec(
        method="GET", path="/accounts/{accountId}/relationships/{userId}"
    ),
    "getAccountAdminConsentUrl": OperationSpec(
        method="GET", path="/accounts/{accountId}/admin-consent-url"
    ),
    "getAccountSettings": OperationSpec(
        method="GET", path="/accounts/{accountId}/settings"
    ),
    "updateAccountSettings": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/settings"
    ),
    "getFunnelTracking": OperationSpec(
        method="GET", path="/accounts/{accountId}/funnel-tracking"
    ),
    "setUpFunnelTracking": OperationSpec(
        method="POST", path="/accounts/{accountId}/funnel-tracking"
    ),
    "createFunnelTrackingCheck": OperationSpec(
        method="POST", path="/accounts/{accountId}/funnel-tracking/checks"
    ),
    "createWonDealBackfill": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/won-deal-backfills",
        idempotency_required=True,
        job=True,
    ),
    "getWebhookSubscription": OperationSpec(
        method="GET", path="/accounts/{accountId}/webhook-subscription"
    ),
    "createWebhookSubscriptionRepair": OperationSpec(
        method="POST", path="/accounts/{accountId}/webhook-subscription/repairs"
    ),
    "getBusinessAgent": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent"
    ),
    "createBusinessAgentOnboarding": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/onboarding",
        idempotency_required=True,
    ),
    "getBusinessAgentSettings": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/settings"
    ),
    "updateBusinessAgentSettings": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/business-agent/settings"
    ),
    "getBusinessAgentBudget": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/budget"
    ),
    "updateBusinessAgentBudget": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/business-agent/budget"
    ),
    "getBusinessAgentBusinessInformation": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/business-information"
    ),
    "updateBusinessAgentBusinessInformation": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/business-agent/business-information"
    ),
    "deleteBusinessAgentBusinessInformation": OperationSpec(
        method="DELETE",
        path="/accounts/{accountId}/business-agent/business-information",
    ),
    "getHubSpotContactProperties": OperationSpec(
        method="GET", path="/accounts/{accountId}/contact-properties"
    ),
    "listAudienceSyncs": OperationSpec(
        method="GET", path="/accounts/{accountId}/audience-syncs", cursor="query"
    ),
    "createAudienceSync": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/audience-syncs",
        idempotency_required=True,
    ),
    "getAudienceSync": OperationSpec(
        method="GET", path="/accounts/{accountId}/audience-syncs/{syncId}"
    ),
    "deleteAudienceSync": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/audience-syncs/{syncId}"
    ),
    "listAccountContactTags": OperationSpec(
        method="GET", path="/accounts/{accountId}/contact-tags"
    ),
    "getMessagingProfile": OperationSpec(
        method="GET", path="/accounts/{accountId}/messaging-profile"
    ),
    "updateMessagingProfile": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/messaging-profile"
    ),
    "listAccountStories": OperationSpec(
        method="GET", path="/accounts/{accountId}/stories"
    ),
    "getAccountCapabilities": OperationSpec(
        method="GET", path="/accounts/{accountId}/capabilities"
    ),
    "getPublishingLimits": OperationSpec(
        method="GET", path="/accounts/{accountId}/publishing-limits"
    ),
    "getAccountDailyPostUsage": OperationSpec(
        method="GET", path="/accounts/{accountId}/daily-post-usage"
    ),
    "getProfileLookup": OperationSpec(
        method="GET", path="/accounts/{accountId}/profile-lookups", cursor="query"
    ),
    "getOrganizationLookup": OperationSpec(
        method="GET", path="/accounts/{accountId}/organization-lookups"
    ),
    "listSounds": OperationSpec(method="GET", path="/accounts/{accountId}/sounds"),
    "getSound": OperationSpec(
        method="GET", path="/accounts/{accountId}/sounds/{soundId}"
    ),
    "searchPlaces": OperationSpec(method="GET", path="/accounts/{accountId}/places"),
    "listAccountMentions": OperationSpec(
        method="GET", path="/accounts/{accountId}/mentions", cursor="query"
    ),
    "getAccountMention": OperationSpec(
        method="GET", path="/accounts/{accountId}/mentions/{mentionId}"
    ),
    "listSlackWorkspaceMembers": OperationSpec(
        method="GET", path="/accounts/{accountId}/members"
    ),
    "listGoogleChatSpaces": OperationSpec(
        method="GET", path="/accounts/{accountId}/spaces"
    ),
    "updateGoogleChatSpaces": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/spaces"
    ),
    "createAccountDestinationValidation": OperationSpec(
        method="POST", path="/accounts/{accountId}/destinations/validations"
    ),
    "listAccountDestinations": OperationSpec(
        method="GET", path="/accounts/{accountId}/destinations", cursor="query"
    ),
    "createAccountDestination": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/destinations",
        idempotency_required=True,
    ),
    "updateDefaultAccountDestination": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/destinations/default"
    ),
    "updateAccountDestination": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/destinations/{destinationId}"
    ),
    "listBusinessAgentFaqs": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/faqs"
    ),
    "createBusinessAgentFaq": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/faqs",
        idempotency_required=True,
    ),
    "getBusinessAgentFaq": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/faqs/{itemId}"
    ),
    "updateBusinessAgentFaq": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/business-agent/faqs/{itemId}"
    ),
    "deleteBusinessAgentFaq": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/business-agent/faqs/{itemId}"
    ),
    "listBusinessAgentWebsites": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/websites"
    ),
    "createBusinessAgentWebsite": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/websites",
        idempotency_required=True,
    ),
    "getBusinessAgentWebsite": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/websites/{itemId}"
    ),
    "updateBusinessAgentWebsite": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/business-agent/websites/{itemId}"
    ),
    "deleteBusinessAgentWebsite": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/business-agent/websites/{itemId}"
    ),
    "listBusinessAgentFiles": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/files"
    ),
    "createBusinessAgentFile": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/files",
        idempotency_required=True,
    ),
    "getBusinessAgentFile": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/files/{itemId}"
    ),
    "deleteBusinessAgentFile": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/business-agent/files/{itemId}"
    ),
    "listBusinessAgentSkills": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/skills"
    ),
    "createBusinessAgentSkill": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/skills",
        idempotency_required=True,
    ),
    "getBusinessAgentSkill": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/skills/{itemId}"
    ),
    "updateBusinessAgentSkill": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/business-agent/skills/{itemId}"
    ),
    "deleteBusinessAgentSkill": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/business-agent/skills/{itemId}"
    ),
    "listBusinessAgentUiSkills": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/business-agent/ui-skills",
        cursor="query",
    ),
    "createBusinessAgentUiSkill": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/ui-skills",
        idempotency_required=True,
    ),
    "getBusinessAgentUiSkill": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/ui-skills/{itemId}"
    ),
    "updateBusinessAgentUiSkill": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/business-agent/ui-skills/{itemId}"
    ),
    "deleteBusinessAgentUiSkill": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/business-agent/ui-skills/{itemId}"
    ),
    "listBusinessAgentAllowlist": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/allowlist"
    ),
    "createBusinessAgentAllowlistEntry": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/allowlist",
        idempotency_required=True,
    ),
    "deleteBusinessAgentAllowlistEntry": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/business-agent/allowlist/{itemId}"
    ),
    "listBusinessAgentConnectors": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/connectors"
    ),
    "createBusinessAgentConnector": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/connectors",
        idempotency_required=True,
    ),
    "getBusinessAgentConnector": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/connectors/{itemId}"
    ),
    "updateBusinessAgentConnector": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/business-agent/connectors/{itemId}"
    ),
    "deleteBusinessAgentConnector": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/business-agent/connectors/{itemId}"
    ),
    "listBusinessAgentConnectorTools": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/business-agent/connectors/{connectorId}/tools",
    ),
    "createBusinessAgentConnectorTool": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/connectors/{connectorId}/tools",
        idempotency_required=True,
    ),
    "getBusinessAgentConnectorTool": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/business-agent/connectors/{connectorId}/tools/{itemId}",
    ),
    "updateBusinessAgentConnectorTool": OperationSpec(
        method="PATCH",
        path="/accounts/{accountId}/business-agent/connectors/{connectorId}/tools/{itemId}",
    ),
    "deleteBusinessAgentConnectorTool": OperationSpec(
        method="DELETE",
        path="/accounts/{accountId}/business-agent/connectors/{connectorId}/tools/{itemId}",
    ),
    "createBusinessAgentConnectorCredentials": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/connectors/{connectorId}/credentials",
    ),
    "createBusinessAgentConnectorToolRefresh": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/connectors/{connectorId}/tool-refreshes",
    ),
    "getBusinessAgentConnectorLogs": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/business-agent/connectors/{connectorId}/logs",
    ),
    "createBusinessAgentConnectorToolRun": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/connectors/{connectorId}/tools/{itemId}/runs",
    ),
    "createBusinessAgentTestMessage": OperationSpec(
        method="POST", path="/accounts/{accountId}/business-agent/test-messages"
    ),
    "createBusinessAgentEvent": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/events",
        idempotency_required=True,
    ),
    "getBusinessAgentEvent": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/events/{eventId}"
    ),
    "listBusinessAgentEvalCases": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/eval-cases"
    ),
    "createBusinessAgentEvalRun": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/business-agent/eval-runs",
        idempotency_required=True,
    ),
    "getBusinessAgentEvalRun": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/eval-runs/{jobId}"
    ),
    "listBusinessAgentEvalSummaries": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/eval-summaries"
    ),
    "listBusinessAgentEvaluations": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-agent/evaluations"
    ),
    "updateAdIdentity": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/ad-identity"
    ),
    "getPageInfo": OperationSpec(method="GET", path="/accounts/{accountId}/page-info"),
    "updatePageInfo": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/page-info"
    ),
    "getPageImages": OperationSpec(
        method="GET", path="/accounts/{accountId}/page-images"
    ),
    "updatePageImages": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/page-images"
    ),
    "listCollaborationInvites": OperationSpec(
        method="GET", path="/accounts/{accountId}/collaboration-invites", cursor="query"
    ),
    "createCollaborationInviteResponse": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/collaboration-invites/{mediaId}/responses",
    ),
    "listCollaborativeMedia": OperationSpec(
        method="GET", path="/accounts/{accountId}/collaborative-media", cursor="query"
    ),
    "createLocationSearch": OperationSpec(
        method="POST", path="/accounts/{accountId}/location-searches"
    ),
    "listBusinessPartners": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-partners"
    ),
    "createBusinessPartner": OperationSpec(
        method="POST", path="/accounts/{accountId}/business-partners"
    ),
    "deleteBusinessPartner": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/business-partners/{businessId}"
    ),
    "listPostCollaborators": OperationSpec(
        method="GET", path="/accounts/{accountId}/posts/{postId}/collaborators"
    ),
    "getHashtag": OperationSpec(
        method="GET", path="/accounts/{accountId}/hashtags/{hashtag}"
    ),
    "listAccountAlbums": OperationSpec(
        method="GET", path="/accounts/{accountId}/albums", cursor="query"
    ),
    "listAccountBlockedUsers": OperationSpec(
        method="GET", path="/accounts/{accountId}/blocked-users", cursor="query"
    ),
    "blockAccountUser": OperationSpec(
        method="POST", path="/accounts/{accountId}/blocked-users"
    ),
    "unblockAccountUser": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/blocked-users"
    ),
    "createPickerSession": OperationSpec(method="POST", path="/files/picker-sessions"),
    "listFiles": OperationSpec(method="GET", path="/files", cursor="query"),
    "uploadFile": OperationSpec(
        method="POST", path="/files", idempotency_required=True
    ),
    "createFileFolder": OperationSpec(
        method="POST", path="/files/folders", idempotency_required=True
    ),
    "getFile": OperationSpec(method="GET", path="/files/{fileId}"),
    "updateFile": OperationSpec(method="PATCH", path="/files/{fileId}"),
    "deleteFile": OperationSpec(method="DELETE", path="/files/{fileId}"),
    "downloadFile": OperationSpec(
        method="GET", path="/files/{fileId}/download", binary=True
    ),
    "createFileShareLink": OperationSpec(
        method="POST", path="/files/{fileId}/share-links"
    ),
    "listCalendars": OperationSpec(method="GET", path="/calendars"),
    "createCalendarFreeBusyQuery": OperationSpec(
        method="POST", path="/calendars/free-busy-queries"
    ),
    "createCalendarAvailabilityQuery": OperationSpec(
        method="POST", path="/calendars/availability-queries"
    ),
    "listCalendarEvents": OperationSpec(
        method="GET", path="/calendars/events", cursor="query"
    ),
    "createCalendarEvent": OperationSpec(
        method="POST", path="/calendars/events", idempotency_required=True
    ),
    "getCalendarEvent": OperationSpec(method="GET", path="/calendars/events/{eventId}"),
    "updateCalendarEvent": OperationSpec(
        method="PATCH", path="/calendars/events/{eventId}"
    ),
    "deleteCalendarEvent": OperationSpec(
        method="DELETE", path="/calendars/events/{eventId}"
    ),
    "listCalendarEventInstances": OperationSpec(
        method="GET", path="/calendars/events/{eventId}/instances", cursor="query"
    ),
    "createCalendarEventRsvp": OperationSpec(
        method="POST",
        path="/calendars/events/{eventId}/rsvps",
        idempotency_required=True,
    ),
    "getAppStoreListing": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/listing"
    ),
    "updateAppStoreListing": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/apps/{appId}/listing"
    ),
    "getAppStoreListingMedia": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/listing/media"
    ),
    "uploadAppStoreListingMedia": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/apps/{appId}/listing/media",
        idempotency_required=True,
    ),
    "listAppStoreReviewSummaries": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/review-summaries"
    ),
    "addAppStoreListingLocale": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/apps/{appId}/listing/locales",
        idempotency_required=True,
    ),
    "removeAppStoreListingLocale": OperationSpec(
        method="DELETE",
        path="/accounts/{accountId}/apps/{appId}/listing/locales/{locale}",
    ),
    "listAppStoreVersions": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/versions"
    ),
    "createAppStoreVersion": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/apps/{appId}/versions",
        idempotency_required=True,
    ),
    "getAppStoreAnalytics": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/analytics"
    ),
    "getAppStoreVersion": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/versions/{versionId}"
    ),
    "updateAppStoreVersion": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/apps/{appId}/versions/{versionId}"
    ),
    "listAppStoreVersionBuilds": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/apps/{appId}/versions/{versionId}/builds",
    ),
    "submitAppStoreVersion": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/apps/{appId}/versions/{versionId}/submission",
        idempotency_required=True,
    ),
    "cancelAppStoreVersionSubmission": OperationSpec(
        method="DELETE",
        path="/accounts/{accountId}/apps/{appId}/versions/{versionId}/submission",
    ),
    "getAppStorePhasedRelease": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/apps/{appId}/versions/{versionId}/phased-release",
    ),
    "createAppStorePhasedRelease": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/apps/{appId}/versions/{versionId}/phased-release",
        idempotency_required=True,
    ),
    "updateAppStorePhasedRelease": OperationSpec(
        method="PATCH",
        path="/accounts/{accountId}/apps/{appId}/versions/{versionId}/phased-release",
    ),
    "listAppStoreProductPageTests": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/product-page-tests"
    ),
    "createAppStoreProductPageTest": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/apps/{appId}/product-page-tests",
        idempotency_required=True,
    ),
    "getAppStoreProductPageTest": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/apps/{appId}/product-page-tests/{testId}",
    ),
    "updateAppStoreProductPageTest": OperationSpec(
        method="PATCH",
        path="/accounts/{accountId}/apps/{appId}/product-page-tests/{testId}",
    ),
    "createAppStoreTestTreatment": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/apps/{appId}/product-page-tests/{testId}/treatments",
        idempotency_required=True,
    ),
    "updateAppStoreTestTreatment": OperationSpec(
        method="PATCH",
        path="/accounts/{accountId}/apps/{appId}/product-page-tests/{testId}/treatments/{treatmentId}",
    ),
    "deleteAppStoreTestTreatment": OperationSpec(
        method="DELETE",
        path="/accounts/{accountId}/apps/{appId}/product-page-tests/{testId}/treatments/{treatmentId}",
    ),
    "addAppStoreTestTreatmentLocale": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/apps/{appId}/product-page-tests/{testId}/treatments/{treatmentId}/locales",
        idempotency_required=True,
    ),
    "removeAppStoreTestTreatmentLocale": OperationSpec(
        method="DELETE",
        path="/accounts/{accountId}/apps/{appId}/product-page-tests/{testId}/treatments/{treatmentId}/locales/{locale}",
    ),
    "listAppStoreProductPages": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/product-pages"
    ),
    "getAppStoreProductPage": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/product-pages/{pageId}"
    ),
    "updateAppStoreProductPage": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/apps/{appId}/product-pages/{pageId}"
    ),
    "getAppStoreSearchKeywords": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/search-keywords"
    ),
    "getAppStoreListingSearchKeywords": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/listing/search-keywords"
    ),
    "getAppStoreProductPageSearchKeywords": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/apps/{appId}/product-pages/{pageId}/search-keywords",
    ),
    "listAppStoreInAppEvents": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/in-app-events"
    ),
    "createAppStoreInAppEvent": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/apps/{appId}/in-app-events",
        idempotency_required=True,
    ),
    "getAppStoreInAppEvent": OperationSpec(
        method="GET", path="/accounts/{accountId}/apps/{appId}/in-app-events/{eventId}"
    ),
    "updateAppStoreInAppEvent": OperationSpec(
        method="PATCH",
        path="/accounts/{accountId}/apps/{appId}/in-app-events/{eventId}",
    ),
    "getGoogleBusinessLocation": OperationSpec(
        method="GET", path="/accounts/{accountId}/locations/{locationId}"
    ),
    "updateGoogleBusinessLocation": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/locations/{locationId}"
    ),
    "listGoogleBusinessMedia": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/locations/{locationId}/media",
        cursor="query",
    ),
    "createGoogleBusinessMedia": OperationSpec(
        method="POST", path="/accounts/{accountId}/locations/{locationId}/media"
    ),
    "deleteGoogleBusinessMedia": OperationSpec(
        method="DELETE",
        path="/accounts/{accountId}/locations/{locationId}/media/{mediaId}",
    ),
    "getGoogleBusinessServices": OperationSpec(
        method="GET", path="/accounts/{accountId}/locations/{locationId}/services"
    ),
    "updateGoogleBusinessServices": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/locations/{locationId}/services"
    ),
    "getGoogleBusinessAttributes": OperationSpec(
        method="GET", path="/accounts/{accountId}/locations/{locationId}/attributes"
    ),
    "updateGoogleBusinessAttributes": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/locations/{locationId}/attributes"
    ),
    "getGoogleBusinessFoodMenus": OperationSpec(
        method="GET", path="/accounts/{accountId}/locations/{locationId}/food-menus"
    ),
    "updateGoogleBusinessFoodMenus": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/locations/{locationId}/food-menus"
    ),
    "listGoogleBusinessPlaceActions": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/locations/{locationId}/place-actions",
        cursor="query",
    ),
    "createGoogleBusinessPlaceAction": OperationSpec(
        method="POST", path="/accounts/{accountId}/locations/{locationId}/place-actions"
    ),
    "updateGoogleBusinessPlaceAction": OperationSpec(
        method="PATCH",
        path="/accounts/{accountId}/locations/{locationId}/place-actions/{placeActionId}",
    ),
    "deleteGoogleBusinessPlaceAction": OperationSpec(
        method="DELETE",
        path="/accounts/{accountId}/locations/{locationId}/place-actions/{placeActionId}",
    ),
    "getGoogleBusinessVerifications": OperationSpec(
        method="GET", path="/accounts/{accountId}/locations/{locationId}/verifications"
    ),
    "startGoogleBusinessVerification": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/locations/{locationId}/verifications",
        idempotency_required=True,
    ),
    "fetchGoogleBusinessVerificationOptions": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/locations/{locationId}/verification-options",
    ),
    "completeGoogleBusinessVerification": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/locations/{locationId}/verifications/{verificationId}/complete",
        idempotency_required=True,
    ),
    "listGoogleBusinessAttributeMetadata": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/locations/{locationId}/attribute-metadata",
        cursor="query",
    ),
    "listGoogleBusinessCategories": OperationSpec(
        method="GET", path="/accounts/{accountId}/business-categories", cursor="query"
    ),
    "listGoogleBusinessCategoryAttributeMetadata": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/business-categories/{categoryId}/attribute-metadata",
        cursor="query",
    ),
    "listManagedBusinesses": OperationSpec(
        method="GET", path="/ads/managed-businesses", cursor="query"
    ),
    "createManagedBusiness": OperationSpec(
        method="POST", path="/ads/managed-businesses", idempotency_required=True
    ),
    "getManagedBusiness": OperationSpec(
        method="GET", path="/ads/managed-businesses/{enrollmentId}"
    ),
    "updateManagedBusiness": OperationSpec(
        method="PATCH", path="/ads/managed-businesses/{enrollmentId}"
    ),
    "withdrawManagedBusiness": OperationSpec(
        method="DELETE", path="/ads/managed-businesses/{enrollmentId}"
    ),
    "confirmManagedBusinessEmail": OperationSpec(
        method="POST", path="/ads/managed-businesses/{enrollmentId}/verify-email"
    ),
    "resendManagedBusinessEmailCode": OperationSpec(
        method="POST", path="/ads/managed-businesses/{enrollmentId}/resend-verification"
    ),
    "changeManagedBusinessContactEmail": OperationSpec(
        method="POST", path="/ads/managed-businesses/{enrollmentId}/contact-email"
    ),
    "answerManagedBusinessInfoRequest": OperationSpec(
        method="POST", path="/ads/managed-businesses/{enrollmentId}/info-answer"
    ),
    "verifyManagedBusinessDns": OperationSpec(
        method="POST", path="/ads/managed-businesses/{enrollmentId}/verify-dns"
    ),
    "lookupManagedAdsRegistry": OperationSpec(
        method="POST", path="/ads/managed-registry-lookups"
    ),
    "createManagedAdsDocumentUpload": OperationSpec(
        method="POST", path="/ads/managed-document-uploads"
    ),
    "askManagedAdsOwners": OperationSpec(
        method="POST", path="/ads/managed-owner-requests"
    ),
    "listManagedAdAccounts": OperationSpec(
        method="GET", path="/ads/managed-ad-accounts", cursor="query"
    ),
    "openManagedAdAccount": OperationSpec(
        method="POST", path="/ads/managed-ad-accounts", idempotency_required=True
    ),
    "createManagedAdsOnboarding": OperationSpec(
        method="POST", path="/ads/managed-onboardings", idempotency_required=True
    ),
    "getManagedAdAccount": OperationSpec(
        method="GET", path="/ads/managed-ad-accounts/{managedAdAccountId}"
    ),
    "getManagedAdBudget": OperationSpec(method="GET", path="/ads/managed-budget"),
    "getManagedAdSpendStatement": OperationSpec(
        method="GET", path="/ads/managed-spend-statement"
    ),
    "getAdUrlTags": OperationSpec(method="GET", path="/ads/{adId}/url-tags"),
    "updateAdUrlTags": OperationSpec(method="PATCH", path="/ads/{adId}/url-tags"),
    "listAdAccounts": OperationSpec(method="GET", path="/ad-accounts", cursor="query"),
    "createAdAccount": OperationSpec(
        method="POST", path="/ad-accounts", idempotency_required=True
    ),
    "listAdAccountAds": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/ads", cursor="query"
    ),
    "createAdAccountAd": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/ads",
        idempotency_required=True,
        job=True,
    ),
    "listAdAccountAdSets": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/ad-sets", cursor="query"
    ),
    "createCampaignResultsUpload": OperationSpec(
        method="POST", path="/campaign-results", idempotency_required=True
    ),
    "searchAdAccountTargeting": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/targeting/search"
    ),
    "getResultsSettings": OperationSpec(method="GET", path="/ads/results-settings"),
    "updateResultsSettings": OperationSpec(
        method="PATCH", path="/ads/results-settings"
    ),
    "listResultMetrics": OperationSpec(method="GET", path="/campaign-results/metrics"),
    "putResultMetric": OperationSpec(
        method="PATCH", path="/campaign-results/metrics/{key}"
    ),
    "deleteResultMetric": OperationSpec(
        method="DELETE", path="/campaign-results/metrics/{key}"
    ),
    "browseAdAccountTargeting": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/targeting/browse"
    ),
    "getAdPreviews": OperationSpec(method="GET", path="/ads/{adId}/previews"),
    "searchAdLibrary": OperationSpec(method="GET", path="/ad-library", cursor="query"),
    "listAccountLeadForms": OperationSpec(
        method="GET", path="/accounts/{accountId}/lead-forms", cursor="query"
    ),
    "createAccountLeadForm": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/lead-forms",
        idempotency_required=True,
    ),
    "getLeadForm": OperationSpec(method="GET", path="/lead-forms/{formId}"),
    "deleteLeadForm": OperationSpec(method="DELETE", path="/lead-forms/{formId}"),
    "createLeadFormTestLead": OperationSpec(
        method="POST", path="/lead-forms/{formId}/test-leads", idempotency_required=True
    ),
    "deleteLeadFormTestLeads": OperationSpec(
        method="DELETE", path="/lead-forms/{formId}/test-leads"
    ),
    "deleteLeadFormTestLead": OperationSpec(
        method="DELETE", path="/lead-forms/{formId}/test-leads/{leadId}"
    ),
    "listAdAccountCreatives": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/creatives", cursor="query"
    ),
    "createAdAccountCreative": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/creatives",
        idempotency_required=True,
    ),
    "getCreative": OperationSpec(method="GET", path="/creatives/{creativeId}"),
    "updateCreative": OperationSpec(method="PATCH", path="/creatives/{creativeId}"),
    "deleteCreative": OperationSpec(method="DELETE", path="/creatives/{creativeId}"),
    "validateAdAccountCreative": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/creatives/validations"
    ),
    "listAdAccountSmartPlusMaterials": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/smart-plus-materials",
        cursor="query",
    ),
    "listAdAccountSmartPlusReviews": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/smart-plus-reviews",
        cursor="query",
    ),
    "getAdSmartPlusReview": OperationSpec(
        method="GET", path="/ads/{adId}/smart-plus-review"
    ),
    "createAdAccountReachEstimate": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/reach-estimates"
    ),
    "createAdAccountBidPricingEstimate": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/bid-pricing-estimates"
    ),
    "createAdAccountSupplyForecast": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/supply-forecasts"
    ),
    "getAdAccountIosFourteenCampaignLimits": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/ios-fourteen-campaign-limits"
    ),
    "createAdAccountRfPrediction": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/rf-predictions",
        idempotency_required=True,
    ),
    "getAdAccountRfPrediction": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/rf-predictions/{predictionId}"
    ),
    "deleteAdAccountRfPrediction": OperationSpec(
        method="DELETE", path="/ad-accounts/{adAccountId}/rf-predictions/{predictionId}"
    ),
    "createAdAccountRfReservation": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/rf-predictions/{predictionId}/reservations",
        idempotency_required=True,
    ),
    "createAdAccountPreview": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/previews"
    ),
    "listAccountInstagramPosts": OperationSpec(
        method="GET", path="/accounts/{accountId}/instagram-posts", cursor="query"
    ),
    "getAdAccountPartnershipContent": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/partnership-ads/content"
    ),
    "listPartnershipContent": OperationSpec(
        method="GET", path="/accounts/{accountId}/partnership-content"
    ),
    "createPartnershipAdCode": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/instagram-posts/{mediaId}/partnership-ad-code",
        idempotency_required=True,
    ),
    "deletePartnershipAdCode": OperationSpec(
        method="DELETE",
        path="/accounts/{accountId}/instagram-posts/{mediaId}/partnership-ad-code",
    ),
    "createTikTokSparkCode": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/tiktok-posts/{platformPostId}/spark-code",
        idempotency_required=True,
    ),
    "listPostBoostAccess": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/instagram-posts/{mediaId}/boost-access",
    ),
    "allowPostBoost": OperationSpec(
        method="PATCH",
        path="/accounts/{accountId}/instagram-posts/{mediaId}/boost-access/{brandUsername}",
    ),
    "removePostBoostAccess": OperationSpec(
        method="DELETE",
        path="/accounts/{accountId}/instagram-posts/{mediaId}/boost-access/{brandUsername}",
    ),
    "checkApprovedCreators": OperationSpec(
        method="GET", path="/accounts/{accountId}/approved-creators"
    ),
    "approveCreator": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/approved-creators/{username}"
    ),
    "removeApprovedCreator": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/approved-creators/{username}"
    ),
    "listPartnershipPermissions": OperationSpec(
        method="GET",
        path="/accounts/{accountId}/partnership-permissions",
        cursor="query",
    ),
    "createPartnershipPermission": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/partnership-permissions",
        idempotency_required=True,
    ),
    "listAdAccountInstagramIdentities": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/instagram-identities"
    ),
    "listAccountCatalogs": OperationSpec(
        method="GET", path="/accounts/{accountId}/catalogs"
    ),
    "createCatalog": OperationSpec(
        method="POST", path="/accounts/{accountId}/catalogs", idempotency_required=True
    ),
    "getCatalog": OperationSpec(method="GET", path="/catalogs/{catalogId}"),
    "deleteCatalog": OperationSpec(method="DELETE", path="/catalogs/{catalogId}"),
    "listCatalogProducts": OperationSpec(
        method="GET", path="/catalogs/{catalogId}/products", cursor="query"
    ),
    "createCatalogProduct": OperationSpec(
        method="POST", path="/catalogs/{catalogId}/products", idempotency_required=True
    ),
    "getCatalogProduct": OperationSpec(
        method="GET", path="/catalogs/{catalogId}/products/{productId}"
    ),
    "updateCatalogProduct": OperationSpec(
        method="PATCH", path="/catalogs/{catalogId}/products/{productId}"
    ),
    "deleteCatalogProduct": OperationSpec(
        method="DELETE", path="/catalogs/{catalogId}/products/{productId}"
    ),
    "listCatalogProductSets": OperationSpec(
        method="GET", path="/catalogs/{catalogId}/product-sets"
    ),
    "createCatalogProductSet": OperationSpec(
        method="POST",
        path="/catalogs/{catalogId}/product-sets",
        idempotency_required=True,
    ),
    "listCatalogFeeds": OperationSpec(method="GET", path="/catalogs/{catalogId}/feeds"),
    "createCatalogFeed": OperationSpec(
        method="POST", path="/catalogs/{catalogId}/feeds", idempotency_required=True
    ),
    "getCatalogBatch": OperationSpec(
        method="GET", path="/catalogs/{catalogId}/batches/{handle}"
    ),
    "createCatalogProductOperations": OperationSpec(
        method="POST",
        path="/catalogs/{catalogId}/product-operations",
        idempotency_required=True,
    ),
    "listCatalogFeedUploads": OperationSpec(
        method="GET", path="/catalogs/{catalogId}/feeds/{feedId}/uploads"
    ),
    "createCatalogFeedUpload": OperationSpec(
        method="POST",
        path="/catalogs/{catalogId}/feeds/{feedId}/uploads",
        idempotency_required=True,
    ),
    "updateCatalogProductSet": OperationSpec(
        method="PATCH", path="/catalogs/{catalogId}/product-sets/{productSetId}"
    ),
    "deleteCatalogProductSet": OperationSpec(
        method="DELETE", path="/catalogs/{catalogId}/product-sets/{productSetId}"
    ),
    "listAdAccountImages": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/images", cursor="query"
    ),
    "createAdAccountImage": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/images"
    ),
    "listAdAccountVideos": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/videos", cursor="query"
    ),
    "createAdAccountVideo": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/videos",
        idempotency_required=True,
        job=True,
    ),
    "getAdAccountVideo": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/videos/{videoId}"
    ),
    "deleteAdAccountVideo": OperationSpec(
        method="DELETE", path="/ad-accounts/{adAccountId}/videos/{videoId}"
    ),
    "getAdMedia": OperationSpec(method="GET", path="/ads/{adId}/media"),
    "listManagedAdReviews": OperationSpec(
        method="GET", path="/ads/managed-reviews", cursor="query"
    ),
    "getManagedAdChange": OperationSpec(
        method="GET", path="/ads/managed-changes/{changeId}"
    ),
    "getManagedAdsCapabilities": OperationSpec(
        method="GET", path="/ads/managed-capabilities"
    ),
    "getManagedAdAccountPage": OperationSpec(
        method="GET", path="/ads/managed-ad-accounts/{managedAdAccountId}/page"
    ),
    "startManagedAdAccountPageShare": OperationSpec(
        method="POST",
        path="/ads/managed-ad-accounts/{managedAdAccountId}/page",
        idempotency_required=True,
    ),
    "cancelManagedAdAccountPageShare": OperationSpec(
        method="DELETE", path="/ads/managed-ad-accounts/{managedAdAccountId}/page"
    ),
    "getManagedAdAccountMerchantCenter": OperationSpec(
        method="GET",
        path="/ads/managed-ad-accounts/{managedAdAccountId}/merchant-center",
    ),
    "startManagedAdAccountMerchantCenter": OperationSpec(
        method="POST",
        path="/ads/managed-ad-accounts/{managedAdAccountId}/merchant-center",
        idempotency_required=True,
    ),
    "getManagedAdAccountMerchantCenterConnection": OperationSpec(
        method="GET",
        path="/ads/managed-ad-accounts/{managedAdAccountId}/merchant-center/connection",
    ),
    "connectManagedAdAccountMerchantCenter": OperationSpec(
        method="POST",
        path="/ads/managed-ad-accounts/{managedAdAccountId}/merchant-center/connection",
    ),
    "getAdAccountAppAuthorization": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/app-authorizations/{appId}"
    ),
    "createManagedAdReviewRecheck": OperationSpec(
        method="POST",
        path="/ads/managed-reviews/{adId}/rechecks",
        idempotency_required=True,
        job=True,
    ),
    "createManagedAdReviewDispute": OperationSpec(
        method="POST", path="/ads/managed-reviews/{adId}/disputes"
    ),
    "createManagedAdAccountPageCheck": OperationSpec(
        method="POST", path="/ads/managed-ad-accounts/{managedAdAccountId}/page/checks"
    ),
    "refreshManagedAdAccountPageInstagram": OperationSpec(
        method="POST",
        path="/ads/managed-ad-accounts/{managedAdAccountId}/page/instagram-refreshes",
    ),
    "createManagedAdAccountPagePortfolio": OperationSpec(
        method="POST",
        path="/ads/managed-ad-accounts/{managedAdAccountId}/page/portfolios",
        idempotency_required=True,
    ),
    "createManagedAdAccountMerchantCenterCheck": OperationSpec(
        method="POST",
        path="/ads/managed-ad-accounts/{managedAdAccountId}/merchant-center/checks",
    ),
    "createManagedAdAccountConversionLink": OperationSpec(
        method="POST",
        path="/ads/managed-ad-accounts/{managedAdAccountId}/conversion-links",
    ),
    "getManagedAccountPage": OperationSpec(
        method="GET", path="/ads/managed-accounts/{managedAdAccountId}/page"
    ),
    "startManagedAccountPageShare": OperationSpec(
        method="POST",
        path="/ads/managed-accounts/{managedAdAccountId}/page",
        idempotency_required=True,
    ),
    "cancelManagedAccountPageShare": OperationSpec(
        method="DELETE", path="/ads/managed-accounts/{managedAdAccountId}/page"
    ),
    "getManagedAccountMerchantCenter": OperationSpec(
        method="GET", path="/ads/managed-accounts/{managedAdAccountId}/merchant-center"
    ),
    "startManagedAccountMerchantCenter": OperationSpec(
        method="POST",
        path="/ads/managed-accounts/{managedAdAccountId}/merchant-center",
        idempotency_required=True,
    ),
    "createManagedAccountPageCheck": OperationSpec(
        method="POST", path="/ads/managed-accounts/{managedAdAccountId}/page/checks"
    ),
    "refreshManagedAccountPageInstagram": OperationSpec(
        method="POST",
        path="/ads/managed-accounts/{managedAdAccountId}/page/instagram-refreshes",
    ),
    "createManagedAccountPagePortfolio": OperationSpec(
        method="POST",
        path="/ads/managed-accounts/{managedAdAccountId}/page/portfolios",
        idempotency_required=True,
    ),
    "createManagedAccountMerchantCenterCheck": OperationSpec(
        method="POST",
        path="/ads/managed-accounts/{managedAdAccountId}/merchant-center/checks",
    ),
    "createManagedAccountConversionLink": OperationSpec(
        method="POST",
        path="/ads/managed-accounts/{managedAdAccountId}/conversion-links",
    ),
    "pauseManagedAdAccount": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/pause",
        idempotency_required=True,
        job=True,
    ),
    "resumeManagedAdAccount": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/resume",
        idempotency_required=True,
    ),
    "stopManagedAdAccountSpend": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/spend-stops",
        idempotency_required=True,
        job=True,
    ),
    "keepManagedAdAccount": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/keep", idempotency_required=True
    ),
    "closeManagedAdAccount": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/close",
        idempotency_required=True,
        job=True,
    ),
    "setAdAccountMonthlyCap": OperationSpec(
        method="PATCH",
        path="/ad-accounts/{adAccountId}/monthly-cap",
        idempotency_required=True,
    ),
    "listAdAccountHighDemandPeriods": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/high-demand-periods",
        cursor="query",
    ),
    "createAdAccountHighDemandPeriod": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/high-demand-periods",
        idempotency_required=True,
    ),
    "listAdAccountLiveCampaigns": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/live-campaigns", cursor="query"
    ),
    "listAdAccountLiveAdSets": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/live-ad-sets", cursor="query"
    ),
    "listAdAccountActivity": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/activity", cursor="query"
    ),
    "listAdAccountCharges": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/charges", cursor="query"
    ),
    "listAdAccountValueRuleSets": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/value-rule-sets", cursor="query"
    ),
    "createAdAccountValueRuleSet": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/value-rule-sets",
        idempotency_required=True,
    ),
    "getAdAccountValueRuleSet": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/value-rule-sets/{valueRuleSetId}"
    ),
    "updateAdAccountValueRuleSet": OperationSpec(
        method="PATCH",
        path="/ad-accounts/{adAccountId}/value-rule-sets/{valueRuleSetId}",
    ),
    "deleteAdAccountValueRuleSet": OperationSpec(
        method="DELETE",
        path="/ad-accounts/{adAccountId}/value-rule-sets/{valueRuleSetId}",
    ),
    "listAdAccountStudies": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/studies", cursor="query"
    ),
    "listAdAccountAdvertisableApps": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/advertisable-apps"
    ),
    "getAdAccountDsaDefaults": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/dsa-defaults"
    ),
    "listAdAccountDsaRecommendations": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/dsa-recommendations"
    ),
    "listAdAccountPresets": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/presets"
    ),
    "listAdAccountRecommendations": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/recommendations", cursor="query"
    ),
    "applyAdAccountRecommendations": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/recommendations/applications",
        idempotency_required=True,
    ),
    "dismissAdAccountRecommendations": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/recommendations/dismissals",
        idempotency_required=True,
    ),
    "listAdAccountBidStrategies": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/bid-strategies", cursor="query"
    ),
    "createAdAccountBidStrategy": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/bid-strategies",
        idempotency_required=True,
    ),
    "updateAdAccountBidStrategy": OperationSpec(
        method="PATCH",
        path="/ad-accounts/{adAccountId}/bid-strategies/{strategyId}",
        idempotency_required=True,
    ),
    "listAdAccountSharedBudgets": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/shared-budgets", cursor="query"
    ),
    "createAdAccountSharedBudget": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/shared-budgets",
        idempotency_required=True,
    ),
    "listAdAccountConversionActions": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/conversion-actions",
        cursor="query",
    ),
    "listAdAccountExperiments": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/experiments", cursor="query"
    ),
    "createAdAccountExperiment": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/experiments",
        idempotency_required=True,
    ),
    "getAdAccountExperiment": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/experiments/{experimentId}"
    ),
    "deleteAdAccountExperiment": OperationSpec(
        method="DELETE", path="/ad-accounts/{adAccountId}/experiments/{experimentId}"
    ),
    "listAdAccountExperimentErrors": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/experiments/{experimentId}/errors",
    ),
    "startAdAccountExperiment": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/experiments/{experimentId}/start",
        idempotency_required=True,
    ),
    "endAdAccountExperiment": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/experiments/{experimentId}/end",
        idempotency_required=True,
    ),
    "applyAdAccountExperiment": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/experiments/{experimentId}/apply",
        idempotency_required=True,
    ),
    "getAdAccount": OperationSpec(method="GET", path="/ad-accounts/{adAccountId}"),
    "updateAdAccount": OperationSpec(method="PATCH", path="/ad-accounts/{adAccountId}"),
    "createAdAccountFinanceRefresh": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/finance-refreshes"
    ),
    "getAdAccountHealth": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/health"
    ),
    "createAdAccountHealthCheck": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/health-checks"
    ),
    "listAdAccountTikTokIdentities": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/tiktok-identities",
        cursor="query",
    ),
    "listAdAccountKeywords": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/keywords", cursor="query"
    ),
    "createAdAccountKeywords": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/keywords",
        idempotency_required=True,
    ),
    "generateKeywordIdeas": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/keyword-ideas"
    ),
    "readKeywordHistoricalMetrics": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/keyword-historical-metrics"
    ),
    "forecastKeywords": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/keyword-forecasts"
    ),
    "listAdAccountSearchTerms": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/search-terms", cursor="query"
    ),
    "listAdAccountAppleImpressionShare": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/apple-impression-share",
        cursor="query",
    ),
    "listAdAccountAppleSearchTermPopularity": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/apple-search-term-popularity",
        cursor="query",
    ),
    "listAdAccountAppleLowVolumeSearchTerms": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/apple-low-volume-search-terms",
        cursor="query",
    ),
    "listAdAccountAppleProductPages": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/apple-product-pages",
        cursor="query",
    ),
    "listAdAccountAppleBudgetOrders": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/apple-budget-orders",
        cursor="query",
    ),
    "createAdAccountAppleBudgetOrder": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/apple-budget-orders",
        idempotency_required=True,
    ),
    "updateAdAccountAppleBudgetOrder": OperationSpec(
        method="PATCH",
        path="/ad-accounts/{adAccountId}/apple-budget-orders/{budgetOrderId}",
    ),
    "deleteAdAccountAppleBudgetOrder": OperationSpec(
        method="DELETE",
        path="/ad-accounts/{adAccountId}/apple-budget-orders/{budgetOrderId}",
    ),
    "listAdAccountLocalServicesLeads": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/local-services-leads",
        cursor="query",
    ),
    "listAdAccountLocalServicesLeadConversations": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/local-services-leads/{leadId}/conversations",
    ),
    "updateKeyword": OperationSpec(method="PATCH", path="/keywords/{keywordId}"),
    "deleteKeyword": OperationSpec(method="DELETE", path="/keywords/{keywordId}"),
    "listAdAccountExtensionAssets": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/extension-assets", cursor="query"
    ),
    "createAdAccountExtensionAssets": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/extension-assets",
        idempotency_required=True,
    ),
    "updateAdAccountExtensionAssets": OperationSpec(
        method="PATCH", path="/ad-accounts/{adAccountId}/extension-assets"
    ),
    "deleteAdAccountExtensionAsset": OperationSpec(
        method="DELETE", path="/ad-accounts/{adAccountId}/extension-assets/{assetId}"
    ),
    "listAdAccountCustomizers": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/customizers", cursor="query"
    ),
    "createAdAccountCustomizer": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/customizers",
        idempotency_required=True,
    ),
    "deleteAdAccountCustomizer": OperationSpec(
        method="DELETE", path="/ad-accounts/{adAccountId}/customizers/{customizerId}"
    ),
    "listAdAccountCustomizerValues": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/customizers/{customizerId}/values",
        cursor="query",
    ),
    "setAdAccountCustomizerValues": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/customizers/{customizerId}/values",
    ),
    "deleteAdAccountCustomizerValue": OperationSpec(
        method="DELETE",
        path="/ad-accounts/{adAccountId}/customizers/{customizerId}/values/{valueId}",
    ),
    "listAdAccountLabels": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/labels", cursor="query"
    ),
    "createAdAccountLabel": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/labels",
        idempotency_required=True,
    ),
    "updateAdAccountLabel": OperationSpec(
        method="PATCH", path="/ad-accounts/{adAccountId}/labels/{labelId}"
    ),
    "deleteAdAccountLabel": OperationSpec(
        method="DELETE", path="/ad-accounts/{adAccountId}/labels/{labelId}"
    ),
    "createAdAccountLabelAssignments": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/labels/{labelId}/assignments"
    ),
    "deleteAdAccountLabelAssignments": OperationSpec(
        method="DELETE", path="/ad-accounts/{adAccountId}/labels/{labelId}/assignments"
    ),
    "listAdAccountBrands": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/brands"
    ),
    "listAdAccountBrandLists": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/brand-lists", cursor="query"
    ),
    "createAdAccountBrandList": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/brand-lists",
        idempotency_required=True,
    ),
    "getAdAccountBrandList": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/brand-lists/{listId}"
    ),
    "updateAdAccountBrandList": OperationSpec(
        method="PATCH", path="/ad-accounts/{adAccountId}/brand-lists/{listId}"
    ),
    "deleteAdAccountBrandList": OperationSpec(
        method="DELETE", path="/ad-accounts/{adAccountId}/brand-lists/{listId}"
    ),
    "listAdAccountExclusions": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/exclusions", cursor="query"
    ),
    "updateAdAccountExclusions": OperationSpec(
        method="PATCH", path="/ad-accounts/{adAccountId}/exclusions"
    ),
    "listAdAccountSeasonalityAdjustments": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/seasonality-adjustments",
        cursor="query",
    ),
    "createAdAccountSeasonalityAdjustment": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/seasonality-adjustments",
        idempotency_required=True,
    ),
    "getAdAccountSeasonalityAdjustment": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/seasonality-adjustments/{adjustmentId}",
    ),
    "updateAdAccountSeasonalityAdjustment": OperationSpec(
        method="PATCH",
        path="/ad-accounts/{adAccountId}/seasonality-adjustments/{adjustmentId}",
    ),
    "deleteAdAccountSeasonalityAdjustment": OperationSpec(
        method="DELETE",
        path="/ad-accounts/{adAccountId}/seasonality-adjustments/{adjustmentId}",
    ),
    "listAdAccountDataExclusions": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/data-exclusions", cursor="query"
    ),
    "createAdAccountDataExclusion": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/data-exclusions",
        idempotency_required=True,
    ),
    "getAdAccountDataExclusion": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/data-exclusions/{exclusionId}"
    ),
    "updateAdAccountDataExclusion": OperationSpec(
        method="PATCH", path="/ad-accounts/{adAccountId}/data-exclusions/{exclusionId}"
    ),
    "deleteAdAccountDataExclusion": OperationSpec(
        method="DELETE", path="/ad-accounts/{adAccountId}/data-exclusions/{exclusionId}"
    ),
    "listAdAccountConversionValueRuleSets": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/conversion-value-rule-sets",
        cursor="query",
    ),
    "createAdAccountConversionValueRuleSet": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/conversion-value-rule-sets",
        idempotency_required=True,
    ),
    "getAdAccountConversionValueRuleSet": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/conversion-value-rule-sets/{ruleSetId}",
    ),
    "updateAdAccountConversionValueRuleSet": OperationSpec(
        method="PATCH",
        path="/ad-accounts/{adAccountId}/conversion-value-rule-sets/{ruleSetId}",
    ),
    "deleteAdAccountConversionValueRuleSet": OperationSpec(
        method="DELETE",
        path="/ad-accounts/{adAccountId}/conversion-value-rule-sets/{ruleSetId}",
    ),
    "listAdAccountNegativeKeywordLists": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/negative-keyword-lists",
        cursor="query",
    ),
    "createAdAccountNegativeKeywordList": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/negative-keyword-lists",
        idempotency_required=True,
    ),
    "getAdAccountNegativeKeywordList": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/negative-keyword-lists/{listId}"
    ),
    "updateAdAccountNegativeKeywordList": OperationSpec(
        method="PATCH",
        path="/ad-accounts/{adAccountId}/negative-keyword-lists/{listId}",
    ),
    "deleteAdAccountNegativeKeywordList": OperationSpec(
        method="DELETE",
        path="/ad-accounts/{adAccountId}/negative-keyword-lists/{listId}",
    ),
    "updateAdAccountNegativeKeywordListKeywords": OperationSpec(
        method="PATCH",
        path="/ad-accounts/{adAccountId}/negative-keyword-lists/{listId}/keywords",
        idempotency_required=True,
    ),
    "listAdAccountUserInvitations": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/user-invitations", cursor="query"
    ),
    "createAdAccountUserInvitation": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/user-invitations",
        idempotency_required=True,
    ),
    "deleteAdAccountUserInvitation": OperationSpec(
        method="DELETE",
        path="/ad-accounts/{adAccountId}/user-invitations/{invitationId}",
    ),
    "listAdAccountUserInvitationApprovals": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/user-invitation-approvals",
        cursor="query",
    ),
    "deleteAdAccountUserInvitationApproval": OperationSpec(
        method="DELETE",
        path="/ad-accounts/{adAccountId}/user-invitation-approvals/{multiPartyAuthReviewId}",
    ),
    "createAdAccountManagerLink": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/manager-links",
        idempotency_required=True,
    ),
    "updateAdAccountManagerLink": OperationSpec(
        method="PATCH", path="/ad-accounts/{adAccountId}/manager-links/{managerLinkId}"
    ),
    "getAdAccountHierarchy": OperationSpec(
        method="GET", path="/accounts/{accountId}/ad-account-hierarchy"
    ),
    "getAdAccountBilling": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/billing"
    ),
    "createAdAccountBillingSetup": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/billing-setups",
        idempotency_required=True,
    ),
    "validateAdAccountAd": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/ads/validations"
    ),
    "createAdAccountCreativeTest": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/creative-tests",
        idempotency_required=True,
        job=True,
    ),
    "getAdAccountCreativeTest": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/creative-tests/{testId}"
    ),
    "createAdAccountBoost": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/boosts",
        idempotency_required=True,
        job=True,
    ),
    "validateAdAccountBoost": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/boosts/validations"
    ),
    "createAdAccountMessagingAd": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/messaging-ads",
        idempotency_required=True,
        job=True,
    ),
    "validateAdAccountMessagingAd": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/messaging-ads/validations"
    ),
    "createAdAccountYoutubeAd": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/youtube-ads",
        idempotency_required=True,
        job=True,
    ),
    "listConnectionAdAccounts": OperationSpec(
        method="GET", path="/accounts/{accountId}/ad-accounts"
    ),
    "getConnectionMetaCampaign": OperationSpec(
        method="GET", path="/accounts/{accountId}/meta-campaigns/{campaignId}"
    ),
    "getConnectionMetaAdSet": OperationSpec(
        method="GET", path="/accounts/{accountId}/meta-ad-sets/{adSetId}"
    ),
    "validateAdAccount": OperationSpec(method="POST", path="/ad-accounts/validations"),
    "listBusinesses": OperationSpec(
        method="GET", path="/accounts/{accountId}/businesses", cursor="query"
    ),
    "listBusinessUsers": OperationSpec(
        method="GET", path="/accounts/{accountId}/businesses/{businessId}/users"
    ),
    "listPageUsers": OperationSpec(
        method="GET", path="/accounts/{accountId}/pages/{pageId}/users"
    ),
    "assignPageUser": OperationSpec(
        method="PATCH", path="/accounts/{accountId}/pages/{pageId}/users/{userId}"
    ),
    "removePageUser": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/pages/{pageId}/users/{userId}"
    ),
    "listAdAccountUsers": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/users"
    ),
    "assignAdAccountUser": OperationSpec(
        method="PATCH", path="/ad-accounts/{adAccountId}/users/{userId}"
    ),
    "removeAdAccountUser": OperationSpec(
        method="DELETE", path="/ad-accounts/{adAccountId}/users/{userId}"
    ),
    "listAdAccountCampaigns": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/campaigns", cursor="query"
    ),
    "createAdAccountCampaign": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/campaigns",
        idempotency_required=True,
    ),
    "validateAdAccountCampaign": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/campaigns/validations"
    ),
    "listLeads": OperationSpec(method="GET", path="/leads", cursor="query"),
    "createLead": OperationSpec(
        method="POST", path="/leads", idempotency_required=True
    ),
    "updateLead": OperationSpec(method="PATCH", path="/leads/{leadId}"),
    "deleteLead": OperationSpec(method="DELETE", path="/leads/{leadId}"),
    "listFormLeads": OperationSpec(
        method="GET", path="/lead-forms/{formId}/leads", cursor="query"
    ),
    "getAdMetrics": OperationSpec(method="GET", path="/metrics/ads"),
    "getCampaignMetrics": OperationSpec(
        method="GET", path="/metrics/campaigns", cursor="query"
    ),
    "getAdSetMetrics": OperationSpec(
        method="GET", path="/metrics/ad-sets", cursor="query"
    ),
    "getAdAccountMetrics": OperationSpec(method="GET", path="/metrics/ad-accounts"),
    "listConversionGoalDays": OperationSpec(
        method="GET", path="/metrics/ad-accounts/conversion-goals", cursor="query"
    ),
    "listCreativeAssets": OperationSpec(
        method="GET", path="/metrics/ad-accounts/creative-assets"
    ),
    "listLandingPages": OperationSpec(
        method="GET", path="/metrics/ad-accounts/landing-pages", cursor="query"
    ),
    "listConversionActionDays": OperationSpec(
        method="GET", path="/metrics/ad-accounts/conversion-actions", cursor="query"
    ),
    "queryMetaAds": OperationSpec(
        method="POST", path="/metrics/platform-queries/meta-ads", cursor="body"
    ),
    "queryGoogleAds": OperationSpec(
        method="POST", path="/metrics/platform-queries/google-ads", cursor="body"
    ),
    "queryTikTokAds": OperationSpec(
        method="POST", path="/metrics/platform-queries/tiktok-ads", cursor="body"
    ),
    "createAdsSync": OperationSpec(
        method="POST", path="/ads/syncs", idempotency_required=True, job=True
    ),
    "createAdCopy": OperationSpec(
        method="POST", path="/ads/{adId}/copies", idempotency_required=True, job=True
    ),
    "createAdSetCopy": OperationSpec(
        method="POST",
        path="/ad-sets/{adSetId}/copies",
        idempotency_required=True,
        job=True,
    ),
    "createCampaignStatusChange": OperationSpec(
        method="POST",
        path="/campaigns/status-changes",
        idempotency_required=True,
        job=True,
    ),
    "createCampaignCopy": OperationSpec(
        method="POST",
        path="/campaigns/{campaignId}/copies",
        idempotency_required=True,
        job=True,
    ),
    "listAdAccountAudiences": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/audiences", cursor="query"
    ),
    "createAdAccountAudience": OperationSpec(
        method="POST",
        path="/ad-accounts/{adAccountId}/audiences",
        idempotency_required=True,
    ),
    "getAudience": OperationSpec(method="GET", path="/audiences/{audienceId}"),
    "updateAudience": OperationSpec(method="PATCH", path="/audiences/{audienceId}"),
    "deleteAudience": OperationSpec(method="DELETE", path="/audiences/{audienceId}"),
    "replaceAudienceCompanies": OperationSpec(
        method="POST", path="/audiences/{audienceId}/companies"
    ),
    "listAdAccountSavedAudiences": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/saved-audiences", cursor="query"
    ),
    "getAdAccountSavedAudience": OperationSpec(
        method="GET",
        path="/ad-accounts/{adAccountId}/saved-audiences/{savedAudienceId}",
    ),
    "listTargetingPresets": OperationSpec(
        method="GET", path="/targeting-presets", cursor="query"
    ),
    "createTargetingPreset": OperationSpec(method="POST", path="/targeting-presets"),
    "getTargetingPreset": OperationSpec(
        method="GET", path="/targeting-presets/{presetId}"
    ),
    "updateTargetingPreset": OperationSpec(
        method="PATCH", path="/targeting-presets/{presetId}"
    ),
    "deleteTargetingPreset": OperationSpec(
        method="DELETE", path="/targeting-presets/{presetId}"
    ),
    "addAudienceUsers": OperationSpec(
        method="POST", path="/audiences/{audienceId}/users"
    ),
    "removeAudienceUsers": OperationSpec(
        method="DELETE", path="/audiences/{audienceId}/users"
    ),
    "listAdChanges": OperationSpec(method="GET", path="/ads/changes", cursor="query"),
    "createAdChangeConfirmations": OperationSpec(
        method="POST",
        path="/ads/changes/confirmations",
        idempotency_required=True,
        job=True,
    ),
    "createAdChangeDiscards": OperationSpec(
        method="POST", path="/ads/changes/discards"
    ),
    "getAdChange": OperationSpec(method="GET", path="/ads/changes/{changeId}"),
    "updateAdChange": OperationSpec(method="PATCH", path="/ads/changes/{changeId}"),
    "deleteAdChange": OperationSpec(method="DELETE", path="/ads/changes/{changeId}"),
    "confirmAdChange": OperationSpec(
        method="POST", path="/ads/changes/{changeId}/confirm", job=True
    ),
    "restageAdChange": OperationSpec(
        method="POST", path="/ads/changes/{changeId}/restage"
    ),
    "requestAdChangeApproval": OperationSpec(
        method="POST", path="/ads/changes/{changeId}/request-approval"
    ),
    "approveAdChange": OperationSpec(
        method="POST", path="/ads/changes/{changeId}/approve"
    ),
    "rejectAdChange": OperationSpec(
        method="POST", path="/ads/changes/{changeId}/reject"
    ),
    "resolveAdChange": OperationSpec(
        method="POST", path="/ads/changes/{changeId}/resolution"
    ),
    "getCampaign": OperationSpec(method="GET", path="/campaigns/{campaignId}"),
    "updateCampaign": OperationSpec(method="PATCH", path="/campaigns/{campaignId}"),
    "deleteCampaign": OperationSpec(method="DELETE", path="/campaigns/{campaignId}"),
    "getCampaignLiveStatus": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/live-status"
    ),
    "getCampaignTargeting": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/targeting"
    ),
    "updateCampaignTargeting": OperationSpec(
        method="PATCH", path="/campaigns/{campaignId}/targeting"
    ),
    "listAssetGroups": OperationSpec(method="GET", path="/asset-groups"),
    "createAssetGroup": OperationSpec(
        method="POST", path="/asset-groups", idempotency_required=True
    ),
    "getAssetGroup": OperationSpec(method="GET", path="/asset-groups/{assetGroupId}"),
    "updateAssetGroup": OperationSpec(
        method="PATCH", path="/asset-groups/{assetGroupId}"
    ),
    "deleteAssetGroup": OperationSpec(
        method="DELETE", path="/asset-groups/{assetGroupId}"
    ),
    "createAssetGroupAssets": OperationSpec(
        method="POST",
        path="/asset-groups/{assetGroupId}/assets",
        idempotency_required=True,
    ),
    "updateAssetGroupListingGroupFilters": OperationSpec(
        method="PATCH", path="/asset-groups/{assetGroupId}/listing-group-filters"
    ),
    "createAdSet": OperationSpec(
        method="POST", path="/ad-sets", idempotency_required=True
    ),
    "listAdSetAssets": OperationSpec(method="GET", path="/ad-sets/{adSetId}/assets"),
    "createAdSetAssets": OperationSpec(
        method="POST", path="/ad-sets/{adSetId}/assets", idempotency_required=True
    ),
    "updateAdSetAssets": OperationSpec(
        method="PATCH", path="/ad-sets/{adSetId}/assets"
    ),
    "deleteAdSetAssets": OperationSpec(
        method="DELETE", path="/ad-sets/{adSetId}/assets"
    ),
    "getCampaignAdSchedule": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/ad-schedule"
    ),
    "updateCampaignAdSchedule": OperationSpec(
        method="PATCH", path="/campaigns/{campaignId}/ad-schedule"
    ),
    "getCampaignLocationBidAdjustments": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/location-bid-adjustments"
    ),
    "updateCampaignLocationBidAdjustments": OperationSpec(
        method="PATCH", path="/campaigns/{campaignId}/location-bid-adjustments"
    ),
    "getCampaignBidding": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/bidding"
    ),
    "getCampaignTextGuidelines": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/text-guidelines"
    ),
    "updateCampaignTextGuidelines": OperationSpec(
        method="PATCH", path="/campaigns/{campaignId}/text-guidelines"
    ),
    "listCampaignBrandLists": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/brand-lists"
    ),
    "updateCampaignBrandLists": OperationSpec(
        method="PATCH", path="/campaigns/{campaignId}/brand-lists"
    ),
    "listCampaignExclusions": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/exclusions", cursor="query"
    ),
    "updateCampaignExclusions": OperationSpec(
        method="PATCH", path="/campaigns/{campaignId}/exclusions"
    ),
    "listCampaignNegativeKeywordLists": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/negative-keyword-lists"
    ),
    "updateCampaignNegativeKeywordLists": OperationSpec(
        method="PATCH", path="/campaigns/{campaignId}/negative-keyword-lists"
    ),
    "getCampaignConversionGoals": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/conversion-goals"
    ),
    "updateCampaignConversionGoals": OperationSpec(
        method="PATCH", path="/campaigns/{campaignId}/conversion-goals"
    ),
    "listCampaignAssets": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/assets"
    ),
    "createCampaignAssets": OperationSpec(
        method="POST", path="/campaigns/{campaignId}/assets", idempotency_required=True
    ),
    "updateCampaignAssets": OperationSpec(
        method="PATCH", path="/campaigns/{campaignId}/assets"
    ),
    "deleteCampaignAssets": OperationSpec(
        method="DELETE", path="/campaigns/{campaignId}/assets"
    ),
    "listCampaignNegativeKeywords": OperationSpec(
        method="GET", path="/campaigns/{campaignId}/negative-keywords", cursor="query"
    ),
    "updateCampaignNegativeKeywords": OperationSpec(
        method="PATCH",
        path="/campaigns/{campaignId}/negative-keywords",
        idempotency_required=True,
    ),
    "getAdSet": OperationSpec(method="GET", path="/ad-sets/{adSetId}"),
    "updateAdSet": OperationSpec(method="PATCH", path="/ad-sets/{adSetId}"),
    "deleteAdSet": OperationSpec(method="DELETE", path="/ad-sets/{adSetId}"),
    "getAdSetLiveStatus": OperationSpec(
        method="GET", path="/ad-sets/{adSetId}/live-status"
    ),
    "getAdSetTargeting": OperationSpec(
        method="GET", path="/ad-sets/{adSetId}/targeting"
    ),
    "getAdSetAdResults": OperationSpec(
        method="GET", path="/ad-sets/{adSetId}/ad-results"
    ),
    "validateAdSetUpdate": OperationSpec(
        method="POST", path="/ad-sets/{adSetId}/validations"
    ),
    "getAdSetAudiences": OperationSpec(
        method="GET", path="/ad-sets/{adSetId}/audiences"
    ),
    "updateAdSetAudiences": OperationSpec(
        method="PATCH", path="/ad-sets/{adSetId}/audiences"
    ),
    "getAd": OperationSpec(method="GET", path="/ads/{adId}"),
    "updateAd": OperationSpec(method="PATCH", path="/ads/{adId}"),
    "deleteAd": OperationSpec(method="DELETE", path="/ads/{adId}"),
    "getAdLiveStatus": OperationSpec(method="GET", path="/ads/{adId}/live-status"),
    "validateAdUpdate": OperationSpec(method="POST", path="/ads/{adId}/validations"),
    "createAdReviewCheck": OperationSpec(
        method="POST", path="/ads/{adId}/review-checks"
    ),
    "listAdAccountAlerts": OperationSpec(
        method="GET", path="/ad-accounts/{adAccountId}/alerts"
    ),
    "dismissAdAccountAlert": OperationSpec(
        method="POST", path="/ad-accounts/{adAccountId}/alerts/{alertId}/dismissals"
    ),
    "getMetricsCatalog": OperationSpec(method="GET", path="/metrics/catalog"),
    "getPostMetrics": OperationSpec(
        method="GET", path="/metrics/posts", cursor="query"
    ),
    "getAccountMetrics": OperationSpec(
        method="GET", path="/metrics/accounts", cursor="query"
    ),
    "getInsightsMetrics": OperationSpec(
        method="GET", path="/metrics/insights", cursor="query"
    ),
    "getInboxMetrics": OperationSpec(
        method="GET", path="/metrics/inbox", cursor="query"
    ),
    "getAppMetrics": OperationSpec(method="GET", path="/metrics/apps"),
    "getAttributionMetrics": OperationSpec(method="GET", path="/metrics/attribution"),
    "queryGoogleAnalytics": OperationSpec(
        method="POST", path="/metrics/platform-queries/google-analytics", cursor="body"
    ),
    "querySearchConsole": OperationSpec(
        method="POST",
        path="/metrics/platform-queries/google-search-console",
        cursor="body",
    ),
    "getGoogleAnalyticsMetadata": OperationSpec(
        method="GET", path="/metrics/platform-queries/google-analytics/metadata"
    ),
    "listSearchConsoleSitemaps": OperationSpec(
        method="GET", path="/metrics/platform-queries/google-search-console/sitemaps"
    ),
    "createSearchConsoleUrlInspection": OperationSpec(
        method="POST",
        path="/metrics/platform-queries/google-search-console/url-inspections",
    ),
    "getCampaignManagerStandardReport": OperationSpec(
        method="GET",
        path="/metrics/platform-queries/campaign-manager-360/standard-report",
    ),
    "getCampaignManagerFloodlightReport": OperationSpec(
        method="GET",
        path="/metrics/platform-queries/campaign-manager-360/floodlight-report",
    ),
    "listCampaignManagerCampaigns": OperationSpec(
        method="GET",
        path="/metrics/platform-queries/campaign-manager-360/campaigns",
        cursor="query",
    ),
    "listCampaignManagerAds": OperationSpec(
        method="GET",
        path="/metrics/platform-queries/campaign-manager-360/ads",
        cursor="query",
    ),
    "createMetricReport": OperationSpec(
        method="POST", path="/metrics/jobs", idempotency_required=True, job=True
    ),
    "getJobResult": OperationSpec(
        method="GET", path="/jobs/{jobId}/result", cursor="query"
    ),
    "listPostWindows": OperationSpec(
        method="GET", path="/metrics/post-windows", cursor="query"
    ),
    "createPostWindow": OperationSpec(
        method="POST", path="/metrics/post-windows", idempotency_required=True, job=True
    ),
    "getPostWindow": OperationSpec(
        method="GET", path="/metrics/post-windows/{windowId}"
    ),
    "deletePostWindow": OperationSpec(
        method="DELETE", path="/metrics/post-windows/{windowId}"
    ),
    "getShareCard": OperationSpec(method="GET", path="/metrics/share-card"),
    "getShareCardImage": OperationSpec(
        method="GET", path="/metrics/share-card/image", binary=True
    ),
    "listAutomationTemplates": OperationSpec(
        method="GET", path="/automations/templates", cursor="query"
    ),
    "createAutomationTemplate": OperationSpec(
        method="POST", path="/automations/templates", idempotency_required=True
    ),
    "getAutomationTemplate": OperationSpec(
        method="GET", path="/automations/templates/{templateId}"
    ),
    "updateAutomationTemplate": OperationSpec(
        method="PATCH", path="/automations/templates/{templateId}"
    ),
    "deleteAutomationTemplate": OperationSpec(
        method="DELETE", path="/automations/templates/{templateId}"
    ),
    "installAutomationTemplate": OperationSpec(
        method="POST",
        path="/automations/templates/{templateId}/install",
        idempotency_required=True,
    ),
    "getSharedAutomationTemplate": OperationSpec(
        method="GET", path="/automations/shared-templates/{shareToken}"
    ),
    "installSharedAutomationTemplate": OperationSpec(
        method="POST",
        path="/automations/shared-templates/{shareToken}/install",
        idempotency_required=True,
    ),
    "listAutomationActions": OperationSpec(
        method="GET", path="/automations/actions", cursor="query"
    ),
    "undoAutomationAction": OperationSpec(
        method="POST", path="/automations/actions/{actionId}/undo"
    ),
    "getAutomationControls": OperationSpec(method="GET", path="/automations/controls"),
    "updateAutomationControls": OperationSpec(
        method="PATCH", path="/automations/controls"
    ),
    "updateAdAccountAutomationControls": OperationSpec(
        method="PATCH", path="/automations/controls/ad-accounts/{adAccountId}"
    ),
    "listAutomationAlerts": OperationSpec(
        method="GET", path="/automations/alerts", cursor="query"
    ),
    "getAutomationSettings": OperationSpec(method="GET", path="/automations/settings"),
    "updateAutomationSettings": OperationSpec(
        method="PATCH", path="/automations/settings"
    ),
    "getAiProviders": OperationSpec(method="GET", path="/automations/ai-providers"),
    "updateAiProviders": OperationSpec(
        method="PATCH", path="/automations/ai-providers"
    ),
    "updateAiProvider": OperationSpec(
        method="PATCH", path="/automations/ai-providers/{provider}"
    ),
    "deleteAiProvider": OperationSpec(
        method="DELETE", path="/automations/ai-providers/{provider}"
    ),
    "getAutomationCatalog": OperationSpec(method="GET", path="/automations/catalog"),
    "exportCollectedContacts": OperationSpec(
        method="GET", path="/automations/collected-contacts/export"
    ),
    "previewAutomationDraft": OperationSpec(
        method="POST", path="/automations/previews"
    ),
    "backtestAutomationDraft": OperationSpec(
        method="POST", path="/automations/backtests"
    ),
    "listAutomations": OperationSpec(method="GET", path="/automations", cursor="query"),
    "createAutomation": OperationSpec(
        method="POST", path="/automations", idempotency_required=True
    ),
    "getAutomation": OperationSpec(method="GET", path="/automations/{automationId}"),
    "updateAutomation": OperationSpec(
        method="PATCH", path="/automations/{automationId}"
    ),
    "deleteAutomation": OperationSpec(
        method="DELETE", path="/automations/{automationId}"
    ),
    "activateAutomation": OperationSpec(
        method="POST", path="/automations/{automationId}/activate"
    ),
    "pauseAutomation": OperationSpec(
        method="POST", path="/automations/{automationId}/pause"
    ),
    "previewAutomation": OperationSpec(
        method="POST", path="/automations/{automationId}/preview"
    ),
    "backtestAutomation": OperationSpec(
        method="POST", path="/automations/{automationId}/backtests"
    ),
    "duplicateAutomation": OperationSpec(
        method="POST",
        path="/automations/{automationId}/duplicate",
        idempotency_required=True,
    ),
    "takeOverAutomation": OperationSpec(
        method="POST", path="/automations/{automationId}/take-over"
    ),
    "listAutomationApprovals": OperationSpec(
        method="GET", path="/automations/{automationId}/approvals", cursor="query"
    ),
    "getAutomationApproval": OperationSpec(
        method="GET", path="/automations/{automationId}/approvals/{approvalId}"
    ),
    "approveAutomationApproval": OperationSpec(
        method="POST",
        path="/automations/{automationId}/approvals/{approvalId}/approve",
        idempotency_required=True,
        job=True,
    ),
    "rejectAutomationApproval": OperationSpec(
        method="POST", path="/automations/{automationId}/approvals/{approvalId}/reject"
    ),
    "createAutomationDryRun": OperationSpec(
        method="POST", path="/automations/{automationId}/dry-runs"
    ),
    "getAutomationDryRunSample": OperationSpec(
        method="GET", path="/automations/{automationId}/dry-runs/sample"
    ),
    "listAutomationRuns": OperationSpec(
        method="GET", path="/automations/{automationId}/runs", cursor="query"
    ),
    "getAutomationRun": OperationSpec(
        method="GET", path="/automations/{automationId}/runs/{runId}"
    ),
    "listAutomationRunEvents": OperationSpec(
        method="GET", path="/automations/{automationId}/runs/{runId}/events"
    ),
    "startAutomationRun": OperationSpec(
        method="POST", path="/automations/{automationId}/run", idempotency_required=True
    ),
    "startAutomationManualRun": OperationSpec(
        method="POST",
        path="/automations/{automationId}/manual-runs",
        idempotency_required=True,
    ),
    "createAutomationEnrollment": OperationSpec(
        method="POST",
        path="/automations/{automationId}/enrollments",
        idempotency_required=True,
        job=True,
    ),
    "deleteAutomationEnrollment": OperationSpec(
        method="DELETE", path="/automations/{automationId}/enrollments/{contactId}"
    ),
    "listAutomationVersions": OperationSpec(
        method="GET", path="/automations/{automationId}/versions"
    ),
    "getAutomationVersion": OperationSpec(
        method="GET", path="/automations/{automationId}/versions/{version}"
    ),
    "restoreAutomationVersion": OperationSpec(
        method="POST", path="/automations/{automationId}/versions/{version}/restore"
    ),
    "listBlogs": OperationSpec(method="GET", path="/blogs", cursor="query"),
    "createBlog": OperationSpec(
        method="POST", path="/blogs", idempotency_required=True
    ),
    "getBlog": OperationSpec(method="GET", path="/blogs/{blogId}"),
    "updateBlog": OperationSpec(method="PATCH", path="/blogs/{blogId}"),
    "deleteBlog": OperationSpec(method="DELETE", path="/blogs/{blogId}"),
    "listBlogArticles": OperationSpec(
        method="GET", path="/blogs/{blogId}/articles", cursor="query"
    ),
    "createBlogArticle": OperationSpec(
        method="POST", path="/blogs/{blogId}/articles", idempotency_required=True
    ),
    "listBlogDrafts": OperationSpec(
        method="GET", path="/blogs/{blogId}/drafts", cursor="query"
    ),
    "unscheduleBlogArticles": OperationSpec(
        method="POST", path="/blogs/{blogId}/articles/unschedule"
    ),
    "createBlogArticleOnBlogs": OperationSpec(
        method="POST", path="/blog-articles", idempotency_required=True, job=True
    ),
    "getBlogArticle": OperationSpec(
        method="GET", path="/blogs/{blogId}/articles/{articleId}"
    ),
    "updateBlogArticle": OperationSpec(
        method="PATCH", path="/blogs/{blogId}/articles/{articleId}"
    ),
    "deleteBlogArticle": OperationSpec(
        method="DELETE", path="/blogs/{blogId}/articles/{articleId}"
    ),
    "listBlogDeliveries": OperationSpec(
        method="GET", path="/blogs/{blogId}/deliveries", cursor="query"
    ),
    "createBlogTestDelivery": OperationSpec(method="POST", path="/blogs/{blogId}/test"),
    "listOperations": OperationSpec(method="GET", path="/operations"),
    "listDiscordMembers": OperationSpec(
        method="GET", path="/channels/discord/{accountId}/members", cursor="query"
    ),
    "searchDiscordMembers": OperationSpec(
        method="GET", path="/channels/discord/{accountId}/members/search"
    ),
    "getDiscordMember": OperationSpec(
        method="GET", path="/channels/discord/{accountId}/members/{userId}"
    ),
    "addDiscordMemberRole": OperationSpec(
        method="POST", path="/channels/discord/{accountId}/members/{userId}/roles"
    ),
    "removeDiscordMemberRole": OperationSpec(
        method="DELETE",
        path="/channels/discord/{accountId}/members/{userId}/roles/{roleId}",
    ),
    "listDiscordRoles": OperationSpec(
        method="GET", path="/channels/discord/{accountId}/roles"
    ),
    "createDiscordRole": OperationSpec(
        method="POST", path="/channels/discord/{accountId}/roles"
    ),
    "updateDiscordRole": OperationSpec(
        method="PATCH", path="/channels/discord/{accountId}/roles/{roleId}"
    ),
    "deleteDiscordRole": OperationSpec(
        method="DELETE", path="/channels/discord/{accountId}/roles/{roleId}"
    ),
    "listDiscordEvents": OperationSpec(
        method="GET", path="/channels/discord/{accountId}/events"
    ),
    "createDiscordEvent": OperationSpec(
        method="POST", path="/channels/discord/{accountId}/events"
    ),
    "getDiscordEvent": OperationSpec(
        method="GET", path="/channels/discord/{accountId}/events/{eventId}"
    ),
    "updateDiscordEvent": OperationSpec(
        method="PATCH", path="/channels/discord/{accountId}/events/{eventId}"
    ),
    "deleteDiscordEvent": OperationSpec(
        method="DELETE", path="/channels/discord/{accountId}/events/{eventId}"
    ),
    "listDiscordPins": OperationSpec(
        method="GET", path="/channels/discord/{accountId}/channels/{channelId}/pins"
    ),
    "pinDiscordMessage": OperationSpec(
        method="POST", path="/channels/discord/{accountId}/channels/{channelId}/pins"
    ),
    "unpinDiscordMessage": OperationSpec(
        method="DELETE",
        path="/channels/discord/{accountId}/channels/{channelId}/pins/{messageId}",
    ),
    "deleteDiscordMessage": OperationSpec(
        method="DELETE",
        path="/channels/discord/{accountId}/channels/{channelId}/messages/{messageId}",
    ),
    "crosspostDiscordMessage": OperationSpec(
        method="POST",
        path="/channels/discord/{accountId}/channels/{channelId}/messages/{messageId}/crosspost",
    ),
    "createDiscordThread": OperationSpec(
        method="POST", path="/channels/discord/{accountId}/channels/{channelId}/threads"
    ),
    "sendDiscordDirectMessage": OperationSpec(
        method="POST", path="/channels/discord/{accountId}/dms"
    ),
    "listRedditPosts": OperationSpec(
        method="GET", path="/channels/reddit/{accountId}/posts", cursor="query"
    ),
    "listRedditPostComments": OperationSpec(
        method="GET", path="/channels/reddit/{accountId}/posts/{postId}/comments"
    ),
    "voteOnReddit": OperationSpec(
        method="POST", path="/channels/reddit/{accountId}/votes"
    ),
    "updateRedditPostFlair": OperationSpec(
        method="PATCH", path="/channels/reddit/{accountId}/posts/{postId}/flair"
    ),
    "searchXTweets": OperationSpec(
        method="GET", path="/channels/x/{accountId}/search", cursor="query"
    ),
    "getXTweet": OperationSpec(
        method="GET", path="/channels/x/{accountId}/tweets/{tweetId}"
    ),
    "retweetXTweet": OperationSpec(
        method="POST", path="/channels/x/{accountId}/retweets"
    ),
    "undoXRetweet": OperationSpec(
        method="DELETE", path="/channels/x/{accountId}/retweets/{tweetId}"
    ),
    "bookmarkXTweet": OperationSpec(
        method="POST", path="/channels/x/{accountId}/bookmarks"
    ),
    "removeXBookmark": OperationSpec(
        method="DELETE", path="/channels/x/{accountId}/bookmarks/{tweetId}"
    ),
    "followXUser": OperationSpec(method="POST", path="/channels/x/{accountId}/follows"),
    "unfollowXUser": OperationSpec(
        method="DELETE", path="/channels/x/{accountId}/follows/{userId}"
    ),
    "listWhatsAppSandboxSessions": OperationSpec(
        method="GET", path="/channels/whatsapp/sandbox/sessions"
    ),
    "startWhatsAppSandboxSession": OperationSpec(
        method="POST", path="/channels/whatsapp/sandbox/sessions"
    ),
    "deleteWhatsAppSandboxSession": OperationSpec(
        method="DELETE", path="/channels/whatsapp/sandbox/sessions/{sessionId}"
    ),
    "listWhatsAppTemplates": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/templates", cursor="query"
    ),
    "createWhatsAppTemplate": OperationSpec(
        method="POST",
        path="/channels/whatsapp/{accountId}/templates",
        idempotency_required=True,
    ),
    "getWhatsAppTemplate": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/templates/{templateId}"
    ),
    "updateWhatsAppTemplate": OperationSpec(
        method="PATCH", path="/channels/whatsapp/{accountId}/templates/{templateId}"
    ),
    "deleteWhatsAppTemplate": OperationSpec(
        method="DELETE", path="/channels/whatsapp/{accountId}/templates/{templateId}"
    ),
    "listWhatsAppLibraryTemplates": OperationSpec(
        method="GET",
        path="/channels/whatsapp/{accountId}/template-library",
        cursor="query",
    ),
    "getWhatsAppLibraryTemplate": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/template-library/{name}"
    ),
    "getWhatsAppFlowsEncryptionKey": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/flows/encryption-key"
    ),
    "updateWhatsAppFlowsEncryptionKey": OperationSpec(
        method="PATCH", path="/channels/whatsapp/{accountId}/flows/encryption-key"
    ),
    "listWhatsAppFlows": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/flows", cursor="query"
    ),
    "createWhatsAppFlow": OperationSpec(
        method="POST",
        path="/channels/whatsapp/{accountId}/flows",
        idempotency_required=True,
    ),
    "getWhatsAppFlow": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/flows/{flowId}"
    ),
    "updateWhatsAppFlow": OperationSpec(
        method="PATCH", path="/channels/whatsapp/{accountId}/flows/{flowId}"
    ),
    "deleteWhatsAppFlow": OperationSpec(
        method="DELETE", path="/channels/whatsapp/{accountId}/flows/{flowId}"
    ),
    "listWhatsAppFlowAssets": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/flows/{flowId}/json"
    ),
    "getWhatsAppFlowPreview": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/flows/{flowId}/preview"
    ),
    "listWhatsAppFlowVersions": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/flows/{flowId}/versions"
    ),
    "listWhatsAppUsernameSuggestions": OperationSpec(
        method="GET",
        path="/channels/whatsapp/{accountId}/business-profile/username-suggestions",
    ),
    "getWhatsAppBusinessProfile": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/business-profile"
    ),
    "updateWhatsAppBusinessProfile": OperationSpec(
        method="PATCH", path="/channels/whatsapp/{accountId}/business-profile"
    ),
    "getWhatsAppPricingAnalytics": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/pricing-analytics"
    ),
    "listWhatsAppFlowResponses": OperationSpec(
        method="GET",
        path="/channels/whatsapp/{accountId}/flow-responses",
        cursor="query",
    ),
    "listWhatsAppBlockedUsers": OperationSpec(
        method="GET",
        path="/channels/whatsapp/{accountId}/blocked-users",
        cursor="query",
    ),
    "blockWhatsAppUsers": OperationSpec(
        method="POST", path="/channels/whatsapp/{accountId}/blocked-users"
    ),
    "unblockWhatsAppUsers": OperationSpec(
        method="DELETE", path="/channels/whatsapp/{accountId}/blocked-users"
    ),
    "getWhatsAppBlockedUser": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/blocked-users/{user}"
    ),
    "getWhatsAppCommerceSettings": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/commerce-settings"
    ),
    "updateWhatsAppCommerceSettings": OperationSpec(
        method="PATCH", path="/channels/whatsapp/{accountId}/commerce-settings"
    ),
    "listWhatsAppCatalogs": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/catalogs"
    ),
    "linkWhatsAppCatalog": OperationSpec(
        method="POST", path="/channels/whatsapp/{accountId}/catalogs"
    ),
    "unlinkWhatsAppCatalog": OperationSpec(
        method="DELETE", path="/channels/whatsapp/{accountId}/catalogs/{catalogId}"
    ),
    "listWhatsAppAccountEvents": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/events", cursor="query"
    ),
    "getWhatsAppConversationalAutomation": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/conversational-automation"
    ),
    "updateWhatsAppConversationalAutomation": OperationSpec(
        method="PATCH", path="/channels/whatsapp/{accountId}/conversational-automation"
    ),
    "clearWhatsAppConversationalAutomation": OperationSpec(
        method="DELETE", path="/channels/whatsapp/{accountId}/conversational-automation"
    ),
    "getWhatsAppAccount": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}"
    ),
    "getWhatsAppCalling": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/calling"
    ),
    "enableWhatsAppCalling": OperationSpec(
        method="POST", path="/channels/whatsapp/{accountId}/calling"
    ),
    "updateWhatsAppCalling": OperationSpec(
        method="PATCH", path="/channels/whatsapp/{accountId}/calling"
    ),
    "disableWhatsAppCalling": OperationSpec(
        method="DELETE", path="/channels/whatsapp/{accountId}/calling"
    ),
    "startWhatsAppCallerIdVerification": OperationSpec(
        method="POST", path="/channels/whatsapp/{accountId}/calling/caller-id"
    ),
    "verifyWhatsAppCallerId": OperationSpec(
        method="POST", path="/channels/whatsapp/{accountId}/calling/caller-id/verify"
    ),
    "registerWhatsAppNumber": OperationSpec(
        method="POST", path="/channels/whatsapp/{accountId}/registration"
    ),
    "requestWhatsAppVerificationCode": OperationSpec(
        method="POST", path="/channels/whatsapp/{accountId}/verification-code"
    ),
    "verifyWhatsAppVerificationCode": OperationSpec(
        method="POST", path="/channels/whatsapp/{accountId}/verification-code/verify"
    ),
    "downloadWhatsAppMedia": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/media/{mediaId}", binary=True
    ),
    "listWhatsAppGroups": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/groups", cursor="query"
    ),
    "createWhatsAppGroup": OperationSpec(
        method="POST", path="/channels/whatsapp/{accountId}/groups"
    ),
    "getWhatsAppGroup": OperationSpec(
        method="GET", path="/channels/whatsapp/{accountId}/groups/{groupId}"
    ),
    "updateWhatsAppGroup": OperationSpec(
        method="PATCH", path="/channels/whatsapp/{accountId}/groups/{groupId}"
    ),
    "deleteWhatsAppGroup": OperationSpec(
        method="DELETE", path="/channels/whatsapp/{accountId}/groups/{groupId}"
    ),
    "createWhatsAppGroupInviteLink": OperationSpec(
        method="POST",
        path="/channels/whatsapp/{accountId}/groups/{groupId}/invite-links",
    ),
    "listWhatsAppGroupJoinRequests": OperationSpec(
        method="GET",
        path="/channels/whatsapp/{accountId}/groups/{groupId}/join-requests",
    ),
    "approveWhatsAppGroupJoinRequests": OperationSpec(
        method="POST",
        path="/channels/whatsapp/{accountId}/groups/{groupId}/join-requests",
    ),
    "rejectWhatsAppGroupJoinRequests": OperationSpec(
        method="DELETE",
        path="/channels/whatsapp/{accountId}/groups/{groupId}/join-requests",
    ),
    "addWhatsAppGroupParticipants": OperationSpec(
        method="POST",
        path="/channels/whatsapp/{accountId}/groups/{groupId}/participants",
    ),
    "removeWhatsAppGroupParticipants": OperationSpec(
        method="DELETE",
        path="/channels/whatsapp/{accountId}/groups/{groupId}/participants",
    ),
    "listPhoneNumbers": OperationSpec(
        method="GET", path="/phone-numbers", cursor="query"
    ),
    "purchasePhoneNumber": OperationSpec(
        method="POST", path="/phone-numbers", idempotency_required=True
    ),
    "listPhoneNumberCountries": OperationSpec(
        method="GET", path="/phone-numbers/countries"
    ),
    "getPhoneNumberAvailability": OperationSpec(
        method="GET", path="/phone-numbers/availability"
    ),
    "searchPhoneNumbers": OperationSpec(method="GET", path="/phone-numbers/search"),
    "searchMaskedPhoneNumbers": OperationSpec(
        method="GET", path="/phone-numbers/masked-search"
    ),
    "listPhoneNumberPortIns": OperationSpec(
        method="GET", path="/phone-numbers/port-ins"
    ),
    "createPhoneNumberPortIn": OperationSpec(
        method="POST", path="/phone-numbers/port-ins"
    ),
    "cancelPhoneNumberPortIn": OperationSpec(
        method="DELETE", path="/phone-numbers/port-ins/{portInId}"
    ),
    "getPhoneNumberPortInRequirements": OperationSpec(
        method="GET", path="/phone-numbers/port-ins/{portInId}/requirements"
    ),
    "getPhoneNumberPortInCountryRequirements": OperationSpec(
        method="GET", path="/phone-numbers/port-in-requirements"
    ),
    "checkPhoneNumberPortability": OperationSpec(
        method="POST", path="/phone-numbers/port-in-checks"
    ),
    "uploadPhoneNumberPortInDocument": OperationSpec(
        method="POST", path="/phone-numbers/port-in-documents"
    ),
    "getPhoneNumberClaim": OperationSpec(
        method="GET", path="/phone-numbers/claims/{claimId}"
    ),
    "getPhoneNumberPortInClaim": OperationSpec(
        method="GET", path="/phone-numbers/port-in-claims/{claimId}"
    ),
    "listSipTrunks": OperationSpec(method="GET", path="/phone-numbers/sip-trunks"),
    "createSipTrunk": OperationSpec(method="POST", path="/phone-numbers/sip-trunks"),
    "getSipTrunk": OperationSpec(
        method="GET", path="/phone-numbers/sip-trunks/{sipTrunkId}"
    ),
    "updateSipTrunk": OperationSpec(
        method="PATCH", path="/phone-numbers/sip-trunks/{sipTrunkId}"
    ),
    "deleteSipTrunk": OperationSpec(
        method="DELETE", path="/phone-numbers/sip-trunks/{sipTrunkId}"
    ),
    "listSipTrunkCarrierCalls": OperationSpec(
        method="GET", path="/phone-numbers/sip-trunks/{sipTrunkId}/carrier-calls"
    ),
    "rotateSipTrunkCredentials": OperationSpec(
        method="POST", path="/phone-numbers/sip-trunks/{sipTrunkId}/credentials"
    ),
    "listStockWatches": OperationSpec(
        method="GET", path="/phone-numbers/stock-watches"
    ),
    "createStockWatch": OperationSpec(
        method="POST", path="/phone-numbers/stock-watches"
    ),
    "deleteStockWatch": OperationSpec(
        method="DELETE", path="/phone-numbers/stock-watches/{stockWatchId}"
    ),
    "getPhoneNumberRemediation": OperationSpec(
        method="GET", path="/phone-numbers/{phoneNumberId}/remediation"
    ),
    "respondToPhoneNumberRemediation": OperationSpec(
        method="POST", path="/phone-numbers/{phoneNumberId}/remediation/responses"
    ),
    "reusePhoneNumberSmsRegistration": OperationSpec(
        method="POST", path="/phone-numbers/{phoneNumberId}/sms/registration"
    ),
    "listBrandedCallingBusinesses": OperationSpec(
        method="GET", path="/branded-calling/businesses"
    ),
    "createBrandedCallingBusiness": OperationSpec(
        method="POST", path="/branded-calling/businesses", idempotency_required=True
    ),
    "getBrandedCallingBusiness": OperationSpec(
        method="GET", path="/branded-calling/businesses/{businessId}"
    ),
    "deleteBrandedCallingBusiness": OperationSpec(
        method="DELETE", path="/branded-calling/businesses/{businessId}"
    ),
    "checkBrandedCallingIdentity": OperationSpec(
        method="POST", path="/branded-calling/identity-checks"
    ),
    "listBrandedCallingIdentities": OperationSpec(
        method="GET", path="/branded-calling/identities"
    ),
    "createBrandedCallingIdentity": OperationSpec(
        method="POST", path="/branded-calling/identities", idempotency_required=True
    ),
    "getBrandedCallingIdentity": OperationSpec(
        method="GET", path="/branded-calling/identities/{identityId}"
    ),
    "updateBrandedCallingIdentity": OperationSpec(
        method="PATCH", path="/branded-calling/identities/{identityId}"
    ),
    "deleteBrandedCallingIdentity": OperationSpec(
        method="DELETE", path="/branded-calling/identities/{identityId}"
    ),
    "sendBrandedCallingEmailVerification": OperationSpec(
        method="POST",
        path="/branded-calling/identities/{identityId}/email-verification",
    ),
    "verifyBrandedCallingEmail": OperationSpec(
        method="POST",
        path="/branded-calling/identities/{identityId}/email-verification/verify",
    ),
    "listBrandedCallingIdentityNumbers": OperationSpec(
        method="GET", path="/branded-calling/identities/{identityId}/numbers"
    ),
    "addBrandedCallingIdentityNumbers": OperationSpec(
        method="POST", path="/branded-calling/identities/{identityId}/numbers"
    ),
    "removeBrandedCallingIdentityNumbers": OperationSpec(
        method="DELETE", path="/branded-calling/identities/{identityId}/numbers"
    ),
    "listBrandedCallingCallReasons": OperationSpec(
        method="GET", path="/branded-calling/call-reasons"
    ),
    "createBrandedCallingLink": OperationSpec(
        method="POST", path="/branded-calling/links"
    ),
    "getPhoneNumberKycForm": OperationSpec(
        method="GET", path="/phone-numbers/kyc-form"
    ),
    "checkPhoneNumberKycAddress": OperationSpec(
        method="POST", path="/phone-numbers/kyc-address-checks"
    ),
    "uploadPhoneNumberKycDocument": OperationSpec(
        method="POST", path="/phone-numbers/kyc-documents"
    ),
    "downloadPhoneNumberKycDocument": OperationSpec(
        method="GET", path="/phone-numbers/kyc-documents/{documentId}", binary=True
    ),
    "reviewPhoneNumberKyc": OperationSpec(
        method="POST", path="/phone-numbers/kyc-reviews"
    ),
    "submitPhoneNumberKyc": OperationSpec(
        method="POST", path="/phone-numbers/kyc-submissions", idempotency_required=True
    ),
    "createPhoneNumberKycLink": OperationSpec(
        method="POST", path="/phone-numbers/kyc-links"
    ),
    "getPhoneNumber": OperationSpec(
        method="GET", path="/phone-numbers/{phoneNumberId}"
    ),
    "updatePhoneNumber": OperationSpec(
        method="PATCH", path="/phone-numbers/{phoneNumberId}"
    ),
    "releasePhoneNumber": OperationSpec(
        method="DELETE", path="/phone-numbers/{phoneNumberId}"
    ),
    "requestPhoneNumberWhatsAppCode": OperationSpec(
        method="POST", path="/phone-numbers/{phoneNumberId}/whatsapp/verification-code"
    ),
    "enablePhoneNumberSms": OperationSpec(
        method="POST", path="/phone-numbers/{phoneNumberId}/sms"
    ),
    "disablePhoneNumberSms": OperationSpec(
        method="DELETE", path="/phone-numbers/{phoneNumberId}/sms"
    ),
    "getPhoneNumberVoice": OperationSpec(
        method="GET", path="/phone-numbers/{phoneNumberId}/voice"
    ),
    "enablePhoneNumberVoice": OperationSpec(
        method="POST", path="/phone-numbers/{phoneNumberId}/voice"
    ),
    "disablePhoneNumberVoice": OperationSpec(
        method="DELETE", path="/phone-numbers/{phoneNumberId}/voice"
    ),
    "listRcsBrands": OperationSpec(method="GET", path="/channels/rcs/brands"),
    "listRcsAgents": OperationSpec(method="GET", path="/channels/rcs/agents"),
    "createRcsAgent": OperationSpec(
        method="POST", path="/channels/rcs/agents", idempotency_required=True
    ),
    "getRcsAgent": OperationSpec(method="GET", path="/channels/rcs/agents/{agentId}"),
    "updateRcsAgent": OperationSpec(
        method="PATCH", path="/channels/rcs/agents/{agentId}"
    ),
    "deactivateRcsAgent": OperationSpec(
        method="DELETE", path="/channels/rcs/agents/{agentId}"
    ),
    "requestRcsAgentLaunch": OperationSpec(
        method="POST", path="/channels/rcs/agents/{agentId}/launch-requests"
    ),
    "listRcsTestDevices": OperationSpec(
        method="GET", path="/channels/rcs/agents/{agentId}/test-devices"
    ),
    "addRcsTestDevice": OperationSpec(
        method="POST", path="/channels/rcs/agents/{agentId}/test-devices"
    ),
    "removeRcsTestDevice": OperationSpec(
        method="DELETE",
        path="/channels/rcs/agents/{agentId}/test-devices/{testDeviceId}",
    ),
    "checkRcsCapabilities": OperationSpec(
        method="POST", path="/channels/rcs/agents/{agentId}/capability-checks"
    ),
    "uploadRcsAsset": OperationSpec(method="POST", path="/channels/rcs/assets"),
    "listSmsCarrierOptOuts": OperationSpec(
        method="GET", path="/channels/sms/carrier-opt-outs", cursor="query"
    ),
    "listSmsSenderIds": OperationSpec(method="GET", path="/channels/sms/sender-ids"),
    "createSmsSenderId": OperationSpec(method="POST", path="/channels/sms/sender-ids"),
    "deleteSmsSenderId": OperationSpec(
        method="DELETE", path="/channels/sms/sender-ids/{accountId}"
    ),
    "requestSmsSenderIdLimit": OperationSpec(
        method="POST", path="/channels/sms/sender-id-limit-requests"
    ),
    "lookupSmsNumber": OperationSpec(method="GET", path="/channels/sms/lookups"),
    "listSmsRegistrations": OperationSpec(
        method="GET", path="/channels/sms/registrations"
    ),
    "createSmsRegistration": OperationSpec(
        method="POST", path="/channels/sms/registrations", idempotency_required=True
    ),
    "checkSmsRegistration": OperationSpec(
        method="POST", path="/channels/sms/registration-checks"
    ),
    "createSmsRegistrationLink": OperationSpec(
        method="POST", path="/channels/sms/registration-links"
    ),
    "hostSmsOptInProof": OperationSpec(
        method="POST", path="/channels/sms/opt-in-proofs"
    ),
    "getSmsRegistration": OperationSpec(
        method="GET", path="/channels/sms/registrations/{registrationId}"
    ),
    "deactivateSmsRegistration": OperationSpec(
        method="DELETE", path="/channels/sms/registrations/{registrationId}"
    ),
    "appealSmsRegistration": OperationSpec(
        method="POST", path="/channels/sms/registrations/{registrationId}/appeals"
    ),
    "respondToSmsRegistrationReview": OperationSpec(
        method="POST", path="/channels/sms/registrations/{registrationId}/responses"
    ),
    "resendSmsRegistrationCode": OperationSpec(
        method="POST",
        path="/channels/sms/registrations/{registrationId}/verification-code",
    ),
    "verifySmsRegistrationCode": OperationSpec(
        method="POST",
        path="/channels/sms/registrations/{registrationId}/verification-code/verify",
    ),
    "listImessageSenders": OperationSpec(
        method="GET", path="/channels/imessage/senders"
    ),
    "orderImessageSender": OperationSpec(
        method="POST", path="/channels/imessage/senders", idempotency_required=True
    ),
    "registerImessageSender": OperationSpec(
        method="POST",
        path="/channels/imessage/senders/registrations",
        idempotency_required=True,
    ),
    "getImessageSender": OperationSpec(
        method="GET", path="/channels/imessage/senders/{senderId}"
    ),
    "updateImessageSender": OperationSpec(
        method="PATCH", path="/channels/imessage/senders/{senderId}"
    ),
    "cancelImessageSender": OperationSpec(
        method="DELETE", path="/channels/imessage/senders/{senderId}"
    ),
    "createImessageOptInLink": OperationSpec(
        method="POST", path="/channels/imessage/senders/{senderId}/opt-in-links"
    ),
    "listImessageAvailableNumbers": OperationSpec(
        method="GET", path="/channels/imessage/available-numbers"
    ),
    "reserveImessageAvailableNumber": OperationSpec(
        method="POST",
        path="/channels/imessage/available-numbers/{numberId}/reservations",
    ),
    "createImessageGroup": OperationSpec(
        method="POST", path="/channels/imessage/groups"
    ),
    "getImessageGroup": OperationSpec(
        method="GET", path="/channels/imessage/groups/{conversationId}"
    ),
    "updateImessageGroup": OperationSpec(
        method="PATCH", path="/channels/imessage/groups/{conversationId}"
    ),
    "addImessageGroupParticipant": OperationSpec(
        method="POST", path="/channels/imessage/groups/{conversationId}/participants"
    ),
    "removeImessageGroupParticipant": OperationSpec(
        method="DELETE",
        path="/channels/imessage/groups/{conversationId}/participants/{contact}",
    ),
    "listImessageSandboxContacts": OperationSpec(
        method="GET", path="/channels/imessage/sandbox/contacts"
    ),
    "addImessageSandboxContact": OperationSpec(
        method="POST", path="/channels/imessage/sandbox/contacts"
    ),
    "removeImessageSandboxContact": OperationSpec(
        method="DELETE", path="/channels/imessage/sandbox/contacts/{contactId}"
    ),
    "listImessageAudience": OperationSpec(
        method="GET", path="/channels/imessage/audience", cursor="query"
    ),
    "listCommentedPosts": OperationSpec(
        method="GET", path="/comments/posts", cursor="query"
    ),
    "listPostComments": OperationSpec(method="GET", path="/comments", cursor="query"),
    "createComment": OperationSpec(
        method="POST", path="/comments", idempotency_required=True
    ),
    "createCommentReply": OperationSpec(
        method="POST", path="/comments/{commentId}/replies", idempotency_required=True
    ),
    "createCommentPrivateReply": OperationSpec(
        method="POST",
        path="/comments/{commentId}/private-replies",
        idempotency_required=True,
    ),
    "updateComment": OperationSpec(method="PATCH", path="/comments/{commentId}"),
    "deleteComment": OperationSpec(method="DELETE", path="/comments/{commentId}"),
    "likePost": OperationSpec(
        method="POST", path="/accounts/{accountId}/posts/{postId}/like"
    ),
    "unlikePost": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/posts/{postId}/like"
    ),
    "reportComment": OperationSpec(
        method="POST", path="/comments/{commentId}/reports", idempotency_required=True
    ),
    "reportPost": OperationSpec(
        method="POST",
        path="/accounts/{accountId}/posts/{postId}/reports",
        idempotency_required=True,
    ),
    "listMentions": OperationSpec(method="GET", path="/mentions", cursor="query"),
    "syncMentions": OperationSpec(
        method="POST", path="/mentions/syncs", idempotency_required=True, job=True
    ),
    "createMentionReply": OperationSpec(
        method="POST", path="/mentions/{mentionId}/replies", idempotency_required=True
    ),
    "createMediaMentionReply": OperationSpec(
        method="POST", path="/mentions/replies", idempotency_required=True
    ),
    "listReviews": OperationSpec(method="GET", path="/reviews", cursor="query"),
    "getReview": OperationSpec(method="GET", path="/reviews/{reviewId}"),
    "createReviewReply": OperationSpec(
        method="POST", path="/reviews/{reviewId}/replies"
    ),
    "deleteReviewReply": OperationSpec(
        method="DELETE", path="/reviews/{reviewId}/replies"
    ),
    "getStore": OperationSpec(method="GET", path="/stores/{accountId}"),
    "listStoreLocations": OperationSpec(
        method="GET", path="/stores/{accountId}/locations"
    ),
    "listStoreChannels": OperationSpec(
        method="GET", path="/stores/{accountId}/channels"
    ),
    "listProducts": OperationSpec(
        method="GET", path="/stores/{accountId}/products", cursor="query"
    ),
    "createProduct": OperationSpec(
        method="POST", path="/stores/{accountId}/products", idempotency_required=True
    ),
    "searchStoreProducts": OperationSpec(
        method="POST", path="/stores/{accountId}/products/search"
    ),
    "getStorefrontProduct": OperationSpec(
        method="GET", path="/stores/{accountId}/catalog/products/{productId}"
    ),
    "createStoreCart": OperationSpec(
        method="POST", path="/stores/{accountId}/carts", idempotency_required=True
    ),
    "updateStoreCart": OperationSpec(
        method="PATCH", path="/stores/{accountId}/carts/{cartId}"
    ),
    "createStoreCheckout": OperationSpec(
        method="POST", path="/stores/{accountId}/checkouts", idempotency_required=True
    ),
    "createProductOperation": OperationSpec(
        method="POST",
        path="/stores/{accountId}/product-operations",
        idempotency_required=True,
        job=True,
    ),
    "getProduct": OperationSpec(
        method="GET", path="/stores/{accountId}/products/{productId}"
    ),
    "updateProduct": OperationSpec(
        method="PATCH", path="/stores/{accountId}/products/{productId}"
    ),
    "duplicateProduct": OperationSpec(
        method="POST",
        path="/stores/{accountId}/products/{productId}/duplicate",
        idempotency_required=True,
    ),
    "createVariants": OperationSpec(
        method="POST",
        path="/stores/{accountId}/products/{productId}/variants",
        idempotency_required=True,
    ),
    "updateVariantPrices": OperationSpec(
        method="PATCH", path="/stores/{accountId}/products/{productId}/variants"
    ),
    "deleteVariants": OperationSpec(
        method="DELETE", path="/stores/{accountId}/products/{productId}/variants"
    ),
    "getProductInventory": OperationSpec(
        method="GET", path="/stores/{accountId}/products/{productId}/inventory"
    ),
    "changeProductInventory": OperationSpec(
        method="POST",
        path="/stores/{accountId}/products/{productId}/inventory",
        idempotency_required=True,
    ),
    "createProductOptions": OperationSpec(
        method="POST",
        path="/stores/{accountId}/products/{productId}/options",
        idempotency_required=True,
    ),
    "deleteProductOptions": OperationSpec(
        method="DELETE", path="/stores/{accountId}/products/{productId}/options"
    ),
    "addProductImages": OperationSpec(
        method="POST",
        path="/stores/{accountId}/products/{productId}/images",
        idempotency_required=True,
    ),
    "removeProductImages": OperationSpec(
        method="DELETE", path="/stores/{accountId}/products/{productId}/images"
    ),
    "reorderProductImages": OperationSpec(
        method="POST", path="/stores/{accountId}/products/{productId}/images/reorder"
    ),
    "listProductMetafields": OperationSpec(
        method="GET", path="/stores/{accountId}/products/{productId}/metafields"
    ),
    "setProductMetafields": OperationSpec(
        method="PATCH", path="/stores/{accountId}/products/{productId}/metafields"
    ),
    "deleteProductMetafields": OperationSpec(
        method="DELETE", path="/stores/{accountId}/products/{productId}/metafields"
    ),
    "changeProductChannels": OperationSpec(
        method="POST", path="/stores/{accountId}/products/{productId}/channels"
    ),
    "listCollections": OperationSpec(
        method="GET", path="/stores/{accountId}/collections", cursor="query"
    ),
    "createCollection": OperationSpec(
        method="POST", path="/stores/{accountId}/collections", idempotency_required=True
    ),
    "getCollection": OperationSpec(
        method="GET", path="/stores/{accountId}/collections/{collectionId}"
    ),
    "updateCollection": OperationSpec(
        method="PATCH", path="/stores/{accountId}/collections/{collectionId}"
    ),
    "deleteCollection": OperationSpec(
        method="DELETE", path="/stores/{accountId}/collections/{collectionId}"
    ),
    "changeCollectionProducts": OperationSpec(
        method="POST",
        path="/stores/{accountId}/collections/{collectionId}/products",
        idempotency_required=True,
        job=True,
    ),
    "reorderCollectionProducts": OperationSpec(
        method="POST", path="/stores/{accountId}/collections/{collectionId}/reorder"
    ),
    "listCollectionMetafields": OperationSpec(
        method="GET", path="/stores/{accountId}/collections/{collectionId}/metafields"
    ),
    "setCollectionMetafields": OperationSpec(
        method="PATCH", path="/stores/{accountId}/collections/{collectionId}/metafields"
    ),
    "deleteCollectionMetafields": OperationSpec(
        method="DELETE",
        path="/stores/{accountId}/collections/{collectionId}/metafields",
    ),
    "changeCollectionChannels": OperationSpec(
        method="POST", path="/stores/{accountId}/collections/{collectionId}/channels"
    ),
    "listStorePages": OperationSpec(
        method="GET", path="/stores/{accountId}/pages", cursor="query"
    ),
    "createStorePage": OperationSpec(
        method="POST", path="/stores/{accountId}/pages", idempotency_required=True
    ),
    "getStorePage": OperationSpec(
        method="GET", path="/stores/{accountId}/pages/{pageId}"
    ),
    "updateStorePage": OperationSpec(
        method="PATCH", path="/stores/{accountId}/pages/{pageId}"
    ),
    "deleteStorePage": OperationSpec(
        method="DELETE", path="/stores/{accountId}/pages/{pageId}"
    ),
    "listStoreDiscounts": OperationSpec(
        method="GET", path="/stores/{accountId}/discounts", cursor="query"
    ),
    "createStoreDiscount": OperationSpec(
        method="POST", path="/stores/{accountId}/discounts", idempotency_required=True
    ),
    "getStoreDiscount": OperationSpec(
        method="GET", path="/stores/{accountId}/discounts/{discountId}"
    ),
    "updateStoreDiscount": OperationSpec(
        method="PATCH", path="/stores/{accountId}/discounts/{discountId}"
    ),
    "deleteStoreDiscount": OperationSpec(
        method="DELETE", path="/stores/{accountId}/discounts/{discountId}"
    ),
    "setStoreDiscountState": OperationSpec(
        method="POST", path="/stores/{accountId}/discounts/{discountId}/state"
    ),
    "addStoreDiscountCodes": OperationSpec(
        method="POST",
        path="/stores/{accountId}/discounts/{discountId}/codes",
        idempotency_required=True,
    ),
    "listStoreMenus": OperationSpec(method="GET", path="/stores/{accountId}/menus"),
    "createStoreMenu": OperationSpec(
        method="POST", path="/stores/{accountId}/menus", idempotency_required=True
    ),
    "getStoreMenu": OperationSpec(
        method="GET", path="/stores/{accountId}/menus/{menuId}"
    ),
    "replaceStoreMenu": OperationSpec(
        method="PATCH", path="/stores/{accountId}/menus/{menuId}"
    ),
    "deleteStoreMenu": OperationSpec(
        method="DELETE", path="/stores/{accountId}/menus/{menuId}"
    ),
    "listStoreRedirects": OperationSpec(
        method="GET", path="/stores/{accountId}/redirects", cursor="query"
    ),
    "createStoreRedirect": OperationSpec(
        method="POST", path="/stores/{accountId}/redirects", idempotency_required=True
    ),
    "updateStoreRedirect": OperationSpec(
        method="PATCH", path="/stores/{accountId}/redirects/{redirectId}"
    ),
    "deleteStoreRedirect": OperationSpec(
        method="DELETE", path="/stores/{accountId}/redirects/{redirectId}"
    ),
    "listStoreMetaobjectDefinitions": OperationSpec(
        method="GET", path="/stores/{accountId}/metaobject-definitions"
    ),
    "listStoreMetaobjects": OperationSpec(
        method="GET", path="/stores/{accountId}/metaobjects", cursor="query"
    ),
    "createStoreMetaobject": OperationSpec(
        method="POST", path="/stores/{accountId}/metaobjects", idempotency_required=True
    ),
    "getStoreMetaobject": OperationSpec(
        method="GET", path="/stores/{accountId}/metaobjects/{metaobjectId}"
    ),
    "updateStoreMetaobject": OperationSpec(
        method="PATCH", path="/stores/{accountId}/metaobjects/{metaobjectId}"
    ),
    "deleteStoreMetaobject": OperationSpec(
        method="DELETE", path="/stores/{accountId}/metaobjects/{metaobjectId}"
    ),
    "listStoreMarkets": OperationSpec(method="GET", path="/stores/{accountId}/markets"),
    "listStorePriceLists": OperationSpec(
        method="GET", path="/stores/{accountId}/price-lists"
    ),
    "setStorePriceListPrices": OperationSpec(
        method="PATCH", path="/stores/{accountId}/price-lists/{priceListId}/prices"
    ),
    "deleteStorePriceListPrices": OperationSpec(
        method="DELETE", path="/stores/{accountId}/price-lists/{priceListId}/prices"
    ),
    "upsertStoreMarketingActivity": OperationSpec(
        method="PATCH", path="/stores/{accountId}/marketing-activities/{remoteId}"
    ),
    "deleteStoreMarketingActivity": OperationSpec(
        method="DELETE", path="/stores/{accountId}/marketing-activities/{remoteId}"
    ),
    "addStoreMarketingEngagement": OperationSpec(
        method="POST",
        path="/stores/{accountId}/marketing-activities/{remoteId}/engagements",
        idempotency_required=True,
    ),
    "listStoreCatalogSyncs": OperationSpec(
        method="GET", path="/stores/{accountId}/catalog-syncs"
    ),
    "createStoreCatalogSync": OperationSpec(
        method="POST",
        path="/stores/{accountId}/catalog-syncs",
        idempotency_required=True,
        job=True,
    ),
    "getStoreCatalogSync": OperationSpec(
        method="GET", path="/stores/{accountId}/catalog-syncs/{syncId}"
    ),
    "deleteStoreCatalogSync": OperationSpec(
        method="DELETE", path="/stores/{accountId}/catalog-syncs/{syncId}"
    ),
    "runStoreCatalogSync": OperationSpec(
        method="POST",
        path="/stores/{accountId}/catalog-syncs/{syncId}/run",
        idempotency_required=True,
        job=True,
    ),
    "listStoreOrders": OperationSpec(
        method="GET", path="/stores/{accountId}/orders", cursor="query"
    ),
    "getStoreOrder": OperationSpec(
        method="GET", path="/stores/{accountId}/orders/{orderId}"
    ),
    "updateStoreOrder": OperationSpec(
        method="PATCH", path="/stores/{accountId}/orders/{orderId}"
    ),
    "validateStoreOrderRefund": OperationSpec(
        method="POST", path="/stores/{accountId}/orders/{orderId}/refunds/validations"
    ),
    "createStoreOrderRefund": OperationSpec(
        method="POST",
        path="/stores/{accountId}/orders/{orderId}/refunds",
        idempotency_required=True,
    ),
    "validateStoreOrderEdit": OperationSpec(
        method="POST", path="/stores/{accountId}/orders/{orderId}/edits/validations"
    ),
    "editStoreOrder": OperationSpec(
        method="POST",
        path="/stores/{accountId}/orders/{orderId}/edits",
        idempotency_required=True,
        job=True,
    ),
    "cancelStoreOrder": OperationSpec(
        method="POST",
        path="/stores/{accountId}/orders/{orderId}/cancel",
        idempotency_required=True,
        job=True,
    ),
    "listStoreCustomers": OperationSpec(
        method="GET", path="/stores/{accountId}/customers", cursor="query"
    ),
    "getStoreCustomer": OperationSpec(
        method="GET", path="/stores/{accountId}/customers/{customerId}"
    ),
    "createStoreDraftOrder": OperationSpec(
        method="POST",
        path="/stores/{accountId}/draft-orders",
        idempotency_required=True,
    ),
    "getStoreDraftOrder": OperationSpec(
        method="GET", path="/stores/{accountId}/draft-orders/{draftOrderId}"
    ),
    "sendStoreDraftOrderInvoice": OperationSpec(
        method="POST",
        path="/stores/{accountId}/draft-orders/{draftOrderId}/invoice",
        idempotency_required=True,
    ),
    "listContacts": OperationSpec(method="GET", path="/contacts", cursor="query"),
    "createContact": OperationSpec(
        method="POST", path="/contacts", idempotency_required=True
    ),
    "listContactTags": OperationSpec(method="GET", path="/contacts/tags"),
    "listContactFields": OperationSpec(method="GET", path="/contacts/fields"),
    "createContactField": OperationSpec(
        method="POST", path="/contacts/fields", idempotency_required=True
    ),
    "updateContactField": OperationSpec(
        method="PATCH", path="/contacts/fields/{fieldId}"
    ),
    "deleteCustomField": OperationSpec(
        method="DELETE",
        path="/contacts/fields/{fieldId}",
        idempotency_required=True,
        job=True,
    ),
    "createContactImport": OperationSpec(
        method="POST", path="/contacts/imports", idempotency_required=True, job=True
    ),
    "listContactOptOuts": OperationSpec(
        method="GET", path="/contacts/opt-outs", cursor="query"
    ),
    "createContactOptOut": OperationSpec(method="POST", path="/contacts/opt-outs"),
    "deleteContactOptOut": OperationSpec(method="DELETE", path="/contacts/opt-outs"),
    "exportContactOptOuts": OperationSpec(
        method="GET", path="/contacts/opt-outs/export"
    ),
    "getContact": OperationSpec(method="GET", path="/contacts/{contactId}"),
    "updateContact": OperationSpec(method="PATCH", path="/contacts/{contactId}"),
    "deleteContact": OperationSpec(method="DELETE", path="/contacts/{contactId}"),
    "listContactChannels": OperationSpec(
        method="GET", path="/contacts/{contactId}/channels"
    ),
    "listBroadcasts": OperationSpec(method="GET", path="/broadcasts", cursor="query"),
    "createBroadcast": OperationSpec(
        method="POST", path="/broadcasts", idempotency_required=True
    ),
    "getBroadcast": OperationSpec(method="GET", path="/broadcasts/{broadcastId}"),
    "updateBroadcast": OperationSpec(method="PATCH", path="/broadcasts/{broadcastId}"),
    "deleteBroadcast": OperationSpec(method="DELETE", path="/broadcasts/{broadcastId}"),
    "scheduleBroadcast": OperationSpec(
        method="POST", path="/broadcasts/{broadcastId}/schedule"
    ),
    "cancelBroadcast": OperationSpec(
        method="POST", path="/broadcasts/{broadcastId}/cancel"
    ),
    "sendBroadcast": OperationSpec(
        method="POST",
        path="/broadcasts/{broadcastId}/send",
        idempotency_required=True,
        job=True,
    ),
    "listBroadcastRecipients": OperationSpec(
        method="GET", path="/broadcasts/{broadcastId}/recipients", cursor="query"
    ),
    "addBroadcastRecipients": OperationSpec(
        method="POST", path="/broadcasts/{broadcastId}/recipients"
    ),
    "createBroadcastRecipientImport": OperationSpec(
        method="POST",
        path="/broadcasts/{broadcastId}/recipient-imports",
        idempotency_required=True,
        job=True,
    ),
    "listCalls": OperationSpec(method="GET", path="/calls", cursor="query"),
    "createCall": OperationSpec(
        method="POST", path="/calls", idempotency_required=True
    ),
    "estimateCall": OperationSpec(method="GET", path="/calls/estimate"),
    "listCallTools": OperationSpec(method="GET", path="/calls/tools"),
    "createBrowserCallSession": OperationSpec(
        method="POST", path="/calls/browser-sessions"
    ),
    "dialFromBrowserSession": OperationSpec(
        method="POST",
        path="/calls/browser-sessions/{credentialId}/dials",
        idempotency_required=True,
    ),
    "createInboundBrowserSession": OperationSpec(
        method="POST", path="/calls/inbound-browser-sessions"
    ),
    "getCallPermissions": OperationSpec(method="GET", path="/calls/permissions"),
    "createCallPermissionRequest": OperationSpec(
        method="POST", path="/calls/permission-requests", idempotency_required=True
    ),
    "createWhatsAppCall": OperationSpec(
        method="POST", path="/calls/whatsapp", idempotency_required=True
    ),
    "estimateWhatsAppCall": OperationSpec(
        method="GET", path="/calls/whatsapp/estimate"
    ),
    "getCall": OperationSpec(method="GET", path="/calls/{callId}"),
    "getCallRecording": OperationSpec(method="GET", path="/calls/{callId}/recording"),
    "endCall": OperationSpec(method="POST", path="/calls/{callId}/end"),
    "transferCall": OperationSpec(method="POST", path="/calls/{callId}/transfer"),
    "lookupCallProducts": OperationSpec(
        method="POST", path="/calls/{callId}/product-lookup"
    ),
    "sendCallCheckoutLink": OperationSpec(
        method="POST", path="/calls/{callId}/checkout-links", idempotency_required=True
    ),
    "getProfileCallLimits": OperationSpec(
        method="GET", path="/profiles/{profileId}/call-limits"
    ),
    "listCrmContacts": OperationSpec(
        method="GET", path="/crms/{accountId}/contacts", cursor="query"
    ),
    "createCrmContact": OperationSpec(
        method="POST", path="/crms/{accountId}/contacts", idempotency_required=True
    ),
    "getCrmContact": OperationSpec(
        method="GET", path="/crms/{accountId}/contacts/{contactId}"
    ),
    "updateCrmContact": OperationSpec(
        method="PATCH", path="/crms/{accountId}/contacts/{contactId}"
    ),
    "createCrmActivity": OperationSpec(
        method="POST",
        path="/crms/{accountId}/contacts/{contactId}/activities",
        idempotency_required=True,
    ),
    "listCrmDeals": OperationSpec(
        method="GET", path="/crms/{accountId}/deals", cursor="query"
    ),
    "getCrmDeal": OperationSpec(method="GET", path="/crms/{accountId}/deals/{dealId}"),
    "updateCrmDeal": OperationSpec(
        method="PATCH", path="/crms/{accountId}/deals/{dealId}"
    ),
    "listCrmOwners": OperationSpec(
        method="GET", path="/crms/{accountId}/owners", cursor="query"
    ),
    "listConversations": OperationSpec(
        method="GET", path="/conversations", cursor="query"
    ),
    "searchConversations": OperationSpec(
        method="GET", path="/conversations/search", cursor="query"
    ),
    "purgeConversations": OperationSpec(
        method="POST", path="/conversations/purge", idempotency_required=True
    ),
    "getConversation": OperationSpec(
        method="GET", path="/conversations/{conversationId}"
    ),
    "updateConversation": OperationSpec(
        method="PATCH", path="/conversations/{conversationId}"
    ),
    "deleteConversation": OperationSpec(
        method="DELETE", path="/conversations/{conversationId}"
    ),
    "getMessengerContact": OperationSpec(
        method="GET", path="/conversations/{conversationId}/messenger-contact"
    ),
    "listConversationMessages": OperationSpec(
        method="GET", path="/conversations/{conversationId}/messages", cursor="query"
    ),
    "createConversationRead": OperationSpec(
        method="POST", path="/conversations/{conversationId}/reads"
    ),
    "createTypingIndicator": OperationSpec(
        method="POST", path="/conversations/{conversationId}/typing-indicators"
    ),
    "createThreadControlChange": OperationSpec(
        method="POST", path="/conversations/{conversationId}/thread-control"
    ),
    "updateMessage": OperationSpec(
        method="PATCH", path="/conversations/{conversationId}/messages/{messageId}"
    ),
    "deleteMessage": OperationSpec(
        method="DELETE", path="/conversations/{conversationId}/messages/{messageId}"
    ),
    "createMessageReaction": OperationSpec(
        method="POST",
        path="/conversations/{conversationId}/messages/{messageId}/reactions",
    ),
    "deleteMessageReaction": OperationSpec(
        method="DELETE",
        path="/conversations/{conversationId}/messages/{messageId}/reactions",
    ),
    "getMessageAttachment": OperationSpec(
        method="GET",
        path="/conversations/{conversationId}/messages/{messageId}/attachments/{index}",
    ),
    "listConversationLabels": OperationSpec(
        method="GET", path="/conversations/{conversationId}/labels"
    ),
    "createConversationLabel": OperationSpec(
        method="POST", path="/conversations/{conversationId}/labels"
    ),
    "deleteConversationLabel": OperationSpec(
        method="DELETE", path="/conversations/{conversationId}/labels/{labelId}"
    ),
    "listAccountConversationLabels": OperationSpec(
        method="GET", path="/accounts/{accountId}/conversation-labels"
    ),
    "createAccountConversationLabel": OperationSpec(
        method="POST", path="/accounts/{accountId}/conversation-labels"
    ),
    "deleteAccountConversationLabel": OperationSpec(
        method="DELETE", path="/accounts/{accountId}/conversation-labels/{labelId}"
    ),
    "searchMessages": OperationSpec(
        method="GET", path="/messages/search", cursor="query"
    ),
    "sendMessage": OperationSpec(
        method="POST", path="/messages", idempotency_required=True
    ),
    "listCreatorCampaigns": OperationSpec(
        method="GET", path="/creator-campaigns", cursor="query"
    ),
    "createCreatorCampaign": OperationSpec(
        method="POST", path="/creator-campaigns", idempotency_required=True
    ),
    "getCreatorCampaign": OperationSpec(
        method="GET", path="/creator-campaigns/{campaignId}"
    ),
    "updateCreatorCampaign": OperationSpec(
        method="PATCH", path="/creator-campaigns/{campaignId}"
    ),
    "activateCreatorCampaign": OperationSpec(
        method="POST", path="/creator-campaigns/{campaignId}/activate"
    ),
    "pauseCreatorCampaign": OperationSpec(
        method="POST", path="/creator-campaigns/{campaignId}/pause"
    ),
    "closeCreatorCampaign": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/close",
        idempotency_required=True,
    ),
    "raiseCreatorCampaignBudget": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/budget",
        idempotency_required=True,
    ),
    "createCreatorCampaignInviteLink": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/invite-links",
        idempotency_required=True,
    ),
    "createCreatorCampaignAdjustment": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/adjustments",
        idempotency_required=True,
    ),
    "listCreatorCampaignParticipants": OperationSpec(
        method="GET",
        path="/creator-campaigns/{campaignId}/participants",
        cursor="query",
    ),
    "inviteCreatorCampaignParticipant": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/participants",
        idempotency_required=True,
    ),
    "getCreatorCampaignParticipant": OperationSpec(
        method="GET",
        path="/creator-campaigns/{campaignId}/participants/{participantId}",
    ),
    "updateCreatorCampaignParticipant": OperationSpec(
        method="PATCH",
        path="/creator-campaigns/{campaignId}/participants/{participantId}",
    ),
    "approveCreatorCampaignParticipant": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/participants/{participantId}/approve",
    ),
    "denyCreatorCampaignParticipant": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/participants/{participantId}/deny",
    ),
    "suspendCreatorCampaignParticipant": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/participants/{participantId}/suspend",
    ),
    "reinstateCreatorCampaignParticipant": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/participants/{participantId}/reinstate",
    ),
    "removeCreatorCampaignParticipant": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/participants/{participantId}/remove",
    ),
    "resendCreatorCampaignInvite": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/participants/{participantId}/resend-invite",
        idempotency_required=True,
    ),
    "rotateCreatorCampaignParticipantToken": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/participants/{participantId}/rotate-token",
        idempotency_required=True,
    ),
    "moveCreatorCampaignParticipant": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/participants/{participantId}/move",
    ),
    "settleCreatorCampaignParticipant": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/participants/{participantId}/settlements",
        idempotency_required=True,
    ),
    "listCreatorCampaignSubmissions": OperationSpec(
        method="GET", path="/creator-campaigns/{campaignId}/submissions", cursor="query"
    ),
    "getCreatorCampaignSubmission": OperationSpec(
        method="GET", path="/creator-campaigns/{campaignId}/submissions/{submissionId}"
    ),
    "approveCreatorCampaignSubmission": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/submissions/{submissionId}/approve",
        idempotency_required=True,
    ),
    "rejectCreatorCampaignSubmission": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/submissions/{submissionId}/reject",
        idempotency_required=True,
    ),
    "reopenCreatorCampaignSubmission": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/submissions/{submissionId}/reopen",
        idempotency_required=True,
    ),
    "listCreatorCampaignDrafts": OperationSpec(
        method="GET", path="/creator-campaigns/{campaignId}/drafts", cursor="query"
    ),
    "getCreatorCampaignDraft": OperationSpec(
        method="GET", path="/creator-campaigns/{campaignId}/drafts/{draftId}"
    ),
    "approveCreatorCampaignDraft": OperationSpec(
        method="POST", path="/creator-campaigns/{campaignId}/drafts/{draftId}/approve"
    ),
    "rejectCreatorCampaignDraft": OperationSpec(
        method="POST", path="/creator-campaigns/{campaignId}/drafts/{draftId}/reject"
    ),
    "requestCreatorCampaignDraftRevision": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/drafts/{draftId}/request-revision",
    ),
    "listCreatorCampaignSamples": OperationSpec(
        method="GET", path="/creator-campaigns/{campaignId}/samples", cursor="query"
    ),
    "getCreatorCampaignSample": OperationSpec(
        method="GET", path="/creator-campaigns/{campaignId}/samples/{sampleId}"
    ),
    "approveCreatorCampaignSample": OperationSpec(
        method="POST", path="/creator-campaigns/{campaignId}/samples/{sampleId}/approve"
    ),
    "declineCreatorCampaignSample": OperationSpec(
        method="POST", path="/creator-campaigns/{campaignId}/samples/{sampleId}/decline"
    ),
    "shipCreatorCampaignSample": OperationSpec(
        method="POST", path="/creator-campaigns/{campaignId}/samples/{sampleId}/ship"
    ),
    "listCreatorCampaignOrders": OperationSpec(
        method="GET", path="/creator-campaigns/{campaignId}/orders", cursor="query"
    ),
    "listCreatorCampaignReferralCodes": OperationSpec(
        method="GET",
        path="/creator-campaigns/{campaignId}/referral-codes",
        cursor="query",
    ),
    "listCreatorCampaignSubmissionAds": OperationSpec(
        method="GET",
        path="/creator-campaigns/{campaignId}/submission-ads",
        cursor="query",
    ),
    "listCreatorCampaignAdLaunches": OperationSpec(
        method="GET", path="/creator-campaigns/{campaignId}/ad-launches", cursor="query"
    ),
    "launchCreatorCampaignAds": OperationSpec(
        method="POST",
        path="/creator-campaigns/{campaignId}/ad-launches",
        idempotency_required=True,
        job=True,
    ),
    "getCreatorCampaignMetrics": OperationSpec(
        method="GET", path="/metrics/creator-campaigns", cursor="query"
    ),
    "listPayoutLedgerEntries": OperationSpec(
        method="GET", path="/payouts/ledger-entries", cursor="query"
    ),
    "getPayoutBalances": OperationSpec(method="GET", path="/payouts/balances"),
    "listPayoutPayables": OperationSpec(
        method="GET", path="/payouts/payables", cursor="query"
    ),
    "listPayoutBatches": OperationSpec(
        method="GET", path="/payouts/batches", cursor="query"
    ),
    "createPayoutBatch": OperationSpec(
        method="POST", path="/payouts/batches", idempotency_required=True
    ),
    "previewPayoutBatch": OperationSpec(method="POST", path="/payouts/batch-previews"),
    "getPayoutBatch": OperationSpec(method="GET", path="/payouts/batches/{batchId}"),
    "confirmPayoutBatch": OperationSpec(
        method="POST",
        path="/payouts/batches/{batchId}/confirm",
        idempotency_required=True,
    ),
    "cancelPayoutBatch": OperationSpec(
        method="POST",
        path="/payouts/batches/{batchId}/cancel",
        idempotency_required=True,
    ),
    "getBalance": OperationSpec(method="GET", path="/balance"),
    "listBalanceTopUps": OperationSpec(
        method="GET", path="/balance/top-ups", cursor="query"
    ),
    "createBalanceTopUp": OperationSpec(
        method="POST", path="/balance/top-ups", idempotency_required=True
    ),
    "listPayees": OperationSpec(method="GET", path="/payouts/payees", cursor="query"),
    "createPayeeOnboardingLink": OperationSpec(
        method="POST", path="/payouts/payees/{payeeId}/onboarding-links"
    ),
    "createBalanceHostedTopUp": OperationSpec(
        method="POST", path="/balance/hosted-top-ups"
    ),
    "previewBalanceTopUp": OperationSpec(
        method="POST", path="/balance/top-up-previews"
    ),
    "confirmBalanceTopUp": OperationSpec(
        method="POST",
        path="/balance/top-ups/{topupId}/confirm",
        idempotency_required=True,
    ),
    "cancelBalanceTopUp": OperationSpec(
        method="POST",
        path="/balance/top-ups/{topupId}/cancel",
        idempotency_required=True,
    ),
    "getBalanceTopUpInvoice": OperationSpec(
        method="GET", path="/balance/top-ups/{topupId}/invoice"
    ),
    "getBalanceTopUpReceipt": OperationSpec(
        method="GET", path="/balance/top-ups/{topupId}/receipt"
    ),
    "downloadBalanceTopUpReceipt": OperationSpec(
        method="GET", path="/balance/top-ups/{topupId}/receipt/pdf", binary=True
    ),
    "getBalanceAutoRecharge": OperationSpec(
        method="GET", path="/balance/auto-recharge"
    ),
    "updateBalanceAutoRecharge": OperationSpec(
        method="PATCH", path="/balance/auto-recharge", idempotency_required=True
    ),
    "createCreatorPortalLinkRecovery": OperationSpec(
        method="POST", path="/creator-portal/link-recoveries", idempotency_required=True
    ),
    "getCreatorPortal": OperationSpec(method="GET", path="/creator-portal/{token}"),
    "joinCreatorCampaign": OperationSpec(
        method="POST", path="/creator-portal/{token}/joins", idempotency_required=True
    ),
    "startCreatorPortalConnection": OperationSpec(
        method="POST", path="/creator-portal/{token}/connections"
    ),
    "getCreatorPortalConnection": OperationSpec(
        method="GET", path="/creator-portal/{token}/connections/{connectionId}"
    ),
    "completeCreatorPortalConnection": OperationSpec(
        method="POST",
        path="/creator-portal/{token}/connections/{connectionId}/complete",
    ),
    "removeCreatorPortalAccount": OperationSpec(
        method="DELETE", path="/creator-portal/{token}/accounts/{accountId}"
    ),
    "createCreatorPortalSubmission": OperationSpec(
        method="POST",
        path="/creator-portal/{token}/submissions",
        idempotency_required=True,
    ),
    "updateCreatorPortalSubmission": OperationSpec(
        method="PATCH", path="/creator-portal/{token}/submissions/{submissionId}"
    ),
    "createCreatorPortalDraftUpload": OperationSpec(
        method="POST", path="/creator-portal/{token}/draft-uploads"
    ),
    "createCreatorPortalDraft": OperationSpec(
        method="POST", path="/creator-portal/{token}/drafts", idempotency_required=True
    ),
    "createCreatorPortalSample": OperationSpec(
        method="POST", path="/creator-portal/{token}/samples", idempotency_required=True
    ),
    "listCreatorPortalPayouts": OperationSpec(
        method="GET", path="/creator-portal/{token}/payouts", cursor="query"
    ),
    "createCreatorPortalPayoutOnboarding": OperationSpec(
        method="POST", path="/creator-portal/{token}/payout-onboardings"
    ),
    "createCreatorPortalPayoutLogin": OperationSpec(
        method="POST", path="/creator-portal/{token}/payout-logins"
    ),
    "getCreatorPortalPayoutStatement": OperationSpec(
        method="GET",
        path="/creator-portal/{token}/payouts/{transferId}/statement",
        binary=True,
    ),
    "listWebhooks": OperationSpec(method="GET", path="/webhooks", cursor="query"),
    "createWebhook": OperationSpec(
        method="POST", path="/webhooks", idempotency_required=True
    ),
    "getWebhook": OperationSpec(method="GET", path="/webhooks/{webhookId}"),
    "updateWebhook": OperationSpec(method="PATCH", path="/webhooks/{webhookId}"),
    "deleteWebhook": OperationSpec(method="DELETE", path="/webhooks/{webhookId}"),
    "getWebhookCredentials": OperationSpec(
        method="GET", path="/webhooks/{webhookId}/credentials"
    ),
    "createWebhookTest": OperationSpec(
        method="POST", path="/webhooks/{webhookId}/tests"
    ),
    "listTeamWebhookDeliveries": OperationSpec(
        method="GET", path="/webhook-deliveries", cursor="query"
    ),
    "listWebhookDeliveries": OperationSpec(
        method="GET", path="/webhooks/{webhookId}/deliveries", cursor="query"
    ),
    "createWebhookRedelivery": OperationSpec(
        method="POST",
        path="/webhooks/{webhookId}/deliveries/{deliveryId}/redeliveries",
        idempotency_required=True,
    ),
    "getWebhookDeliveryStats": OperationSpec(
        method="GET", path="/metrics/webhook-deliveries/per-webhook"
    ),
    "getWebhookDeliveryTimeseries": OperationSpec(
        method="GET", path="/metrics/webhook-deliveries/timeseries"
    ),
    "getWebhookDeliveryBreakdown": OperationSpec(
        method="GET", path="/metrics/webhook-deliveries/breakdown"
    ),
    "listLogs": OperationSpec(method="GET", path="/logs", cursor="query"),
    "listPostLogs": OperationSpec(
        method="GET", path="/posts/{postId}/logs", cursor="query"
    ),
    "getLogTimeseries": OperationSpec(method="GET", path="/metrics/logs/timeseries"),
    "getLogBreakdown": OperationSpec(method="GET", path="/metrics/logs/breakdown"),
    "createLogExport": OperationSpec(
        method="POST", path="/log-exports", idempotency_required=True, job=True
    ),
    "exportLogs": OperationSpec(method="GET", path="/logs/export"),
    "getLogExportLink": OperationSpec(method="GET", path="/log-exports/{jobId}/link"),
    "verifyAuth": OperationSpec(method="GET", path="/auth/verify"),
    "listTeamMembers": OperationSpec(
        method="GET", path="/team/members", cursor="query"
    ),
    "removeTeamMember": OperationSpec(
        method="DELETE",
        path="/team/members/{userId}",
        idempotency_required=True,
        job=True,
    ),
    "changeTeamMemberRole": OperationSpec(
        method="PATCH", path="/team/members/{userId}/role"
    ),
    "listTeamInvitations": OperationSpec(
        method="GET", path="/team/invitations", cursor="query"
    ),
    "createTeamInvitations": OperationSpec(
        method="POST", path="/team/invitations", idempotency_required=True
    ),
    "resendTeamInvitation": OperationSpec(
        method="POST",
        path="/team/invitations/{invitationId}/resend",
        idempotency_required=True,
    ),
    "listTeamAuditLog": OperationSpec(
        method="GET", path="/team/audit-log", cursor="query"
    ),
    "cancelTeamInvitation": OperationSpec(
        method="DELETE", path="/team/invitations/{invitationId}"
    ),
    "listTeamJoinRequests": OperationSpec(
        method="GET", path="/team/join-requests", cursor="query"
    ),
    "approveTeamJoinRequest": OperationSpec(
        method="POST",
        path="/team/join-requests/{requestId}/approve",
        idempotency_required=True,
    ),
    "declineTeamJoinRequest": OperationSpec(
        method="POST",
        path="/team/join-requests/{requestId}/decline",
        idempotency_required=True,
    ),
    "getContentRetention": OperationSpec(method="GET", path="/content-retention"),
    "updateContentRetention": OperationSpec(method="PATCH", path="/content-retention"),
    "getNotificationSettings": OperationSpec(
        method="GET", path="/notification-settings"
    ),
    "updateNotificationSettings": OperationSpec(
        method="PATCH", path="/notification-settings"
    ),
    "listApiKeys": OperationSpec(method="GET", path="/api-keys", cursor="query"),
    "createApiKey": OperationSpec(method="POST", path="/api-keys"),
    "getApiKey": OperationSpec(method="GET", path="/api-keys/{keyId}"),
    "deleteApiKey": OperationSpec(method="DELETE", path="/api-keys/{keyId}"),
    "getUsage": OperationSpec(method="GET", path="/usage"),
    "getCallUsage": OperationSpec(method="GET", path="/usage/calls"),
    "getMessageUsage": OperationSpec(method="GET", path="/usage/messages"),
    "getBillingAddOns": OperationSpec(method="GET", path="/billing/add-ons"),
    "getUsageSpend": OperationSpec(method="GET", path="/usage/spend"),
    "getBilling": OperationSpec(method="GET", path="/billing"),
    "updateBilling": OperationSpec(method="PATCH", path="/billing"),
    "listPaymentMethods": OperationSpec(method="GET", path="/billing/payment-methods"),
    "updatePaymentMethod": OperationSpec(
        method="PATCH",
        path="/billing/payment-methods/{paymentMethodId}",
        idempotency_required=True,
    ),
    "deletePaymentMethod": OperationSpec(
        method="DELETE", path="/billing/payment-methods/{paymentMethodId}"
    ),
    "createCardVerification": OperationSpec(
        method="POST", path="/billing/card-verifications"
    ),
    "getBillingCredits": OperationSpec(method="GET", path="/billing/credits"),
    "getBillingEmail": OperationSpec(method="GET", path="/billing/email"),
    "updateBillingEmail": OperationSpec(method="PATCH", path="/billing/email"),
    "previewBillingUsageSwitch": OperationSpec(
        method="GET", path="/billing/usage-switch/preview"
    ),
    "switchBillingToUsage": OperationSpec(
        method="POST", path="/billing/usage-switch", idempotency_required=True
    ),
    "reactivateBilling": OperationSpec(
        method="POST", path="/billing/reactivation", idempotency_required=True
    ),
    "getXPricing": OperationSpec(method="GET", path="/billing/x-pricing"),
    "listBillingInvoices": OperationSpec(
        method="GET", path="/billing/invoices", cursor="query"
    ),
    "createPaymentMethodSetupLink": OperationSpec(
        method="POST",
        path="/billing/payment-method-setup-links",
        idempotency_required=True,
    ),
    "getPaymentMethodSetupLink": OperationSpec(
        method="GET", path="/billing/payment-method-setup-links/{sessionId}"
    ),
    "getBillingDetails": OperationSpec(method="GET", path="/billing/details"),
    "updateBillingDetails": OperationSpec(
        method="PATCH", path="/billing/details", idempotency_required=True
    ),
    "getBillingInvoiceReceipt": OperationSpec(
        method="GET", path="/billing/invoices/{invoiceId}/receipt"
    ),
    "createFeedback": OperationSpec(method="POST", path="/feedback"),
    "getFeedback": OperationSpec(method="GET", path="/feedback/{feedbackId}"),
    "listConnectedApps": OperationSpec(method="GET", path="/connected-apps"),
    "deleteConnectedApp": OperationSpec(
        method="DELETE", path="/connected-apps/{clientId}"
    ),
    "listSupportRuns": OperationSpec(
        method="GET", path="/support/runs", cursor="query"
    ),
    "createSupportRun": OperationSpec(
        method="POST", path="/support/runs", idempotency_required=True, job=True
    ),
    "getSupportRun": OperationSpec(method="GET", path="/support/runs/{runId}"),
    "createVerification": OperationSpec(
        method="POST", path="/verifications", idempotency_required=True
    ),
    "getVerification": OperationSpec(
        method="GET", path="/verifications/{verificationId}"
    ),
    "createVerificationCheck": OperationSpec(
        method="POST", path="/verifications/{verificationId}/checks"
    ),
    "listWorkspaces": OperationSpec(method="GET", path="/workspaces", cursor="query"),
    "createWorkspace": OperationSpec(
        method="POST", path="/workspaces", idempotency_required=True
    ),
    "getWorkspace": OperationSpec(method="GET", path="/workspaces/{workspaceId}"),
    "updateWorkspace": OperationSpec(method="PATCH", path="/workspaces/{workspaceId}"),
    "deleteWorkspace": OperationSpec(
        method="DELETE", path="/workspaces/{workspaceId}", idempotency_required=True
    ),
    "getWorkspaceInboxSync": OperationSpec(
        method="GET", path="/workspaces/{workspaceId}/inbox-sync"
    ),
    "updateWorkspaceInboxSync": OperationSpec(
        method="PATCH", path="/workspaces/{workspaceId}/inbox-sync"
    ),
    "getWorkspaceAdChangeApproval": OperationSpec(
        method="GET", path="/workspaces/{workspaceId}/ad-change-approval"
    ),
    "updateWorkspaceAdChangeApproval": OperationSpec(
        method="PATCH", path="/workspaces/{workspaceId}/ad-change-approval"
    ),
    "getWorkspaceManagedAdsWhiteLabel": OperationSpec(
        method="GET", path="/workspaces/{workspaceId}/managed-ads-white-label"
    ),
    "updateWorkspaceManagedAdsWhiteLabel": OperationSpec(
        method="PATCH", path="/workspaces/{workspaceId}/managed-ads-white-label"
    ),
    "getWorkspaceNotificationSettings": OperationSpec(
        method="GET", path="/workspaces/{workspaceId}/notification-settings"
    ),
    "updateWorkspaceNotificationSettings": OperationSpec(
        method="PATCH", path="/workspaces/{workspaceId}/notification-settings"
    ),
    "listPosts": OperationSpec(method="GET", path="/posts", cursor="query"),
    "createPost": OperationSpec(
        method="POST", path="/posts", idempotency_required=True
    ),
    "validatePost": OperationSpec(method="POST", path="/posts/validations"),
    "getPost": OperationSpec(method="GET", path="/posts/{postId}"),
    "updatePost": OperationSpec(method="PATCH", path="/posts/{postId}"),
    "deletePost": OperationSpec(method="DELETE", path="/posts/{postId}"),
    "hidePost": OperationSpec(method="POST", path="/posts/{postId}/hide"),
    "createPostEdit": OperationSpec(
        method="POST", path="/posts/{postId}/edits", idempotency_required=True, job=True
    ),
    "createPostPin": OperationSpec(method="POST", path="/posts/{postId}/pin"),
    "deletePostPin": OperationSpec(method="DELETE", path="/posts/{postId}/pin"),
    "updatePostCommentSettings": OperationSpec(
        method="PATCH", path="/posts/{postId}/comment-settings"
    ),
    "getPostPoll": OperationSpec(method="GET", path="/posts/{postId}/poll"),
    "createPostReview": OperationSpec(method="POST", path="/posts/{postId}/reviews"),
    "createPostRetry": OperationSpec(method="POST", path="/posts/{postId}/retries"),
    "createPostPlatformDeletion": OperationSpec(
        method="POST",
        path="/posts/{postId}/platform-deletions",
        idempotency_required=True,
        job=True,
    ),
    "updatePostRecycling": OperationSpec(
        method="PATCH", path="/posts/{postId}/recycling"
    ),
    "deletePostRecycling": OperationSpec(
        method="DELETE", path="/posts/{postId}/recycling"
    ),
    "getJob": OperationSpec(method="GET", path="/jobs/{jobId}"),
    "validatePostJob": OperationSpec(
        method="POST",
        path="/post-jobs/validations",
        idempotency_required=True,
        job=True,
    ),
    "createPostJob": OperationSpec(
        method="POST", path="/post-jobs", idempotency_required=True, job=True
    ),
    "validateMedia": OperationSpec(method="POST", path="/media/validations"),
    "createMediaUpload": OperationSpec(
        method="POST", path="/media/uploads", idempotency_required=True
    ),
    "completeMediaUpload": OperationSpec(
        method="POST", path="/media/uploads/{uploadId}/complete"
    ),
    "createMediaUploadLink": OperationSpec(
        method="POST", path="/media/upload-links", idempotency_required=True
    ),
    "getMediaUploadLink": OperationSpec(
        method="GET", path="/media/upload-links/{uploadLinkId}"
    ),
    "createMediaPreparation": OperationSpec(
        method="POST", path="/media/preparations", idempotency_required=True, job=True
    ),
    "listProfiles": OperationSpec(method="GET", path="/profiles", cursor="query"),
    "createProfile": OperationSpec(
        method="POST", path="/profiles", idempotency_required=True
    ),
    "getProfile": OperationSpec(method="GET", path="/profiles/{profileId}"),
    "updateProfile": OperationSpec(method="PATCH", path="/profiles/{profileId}"),
    "deleteProfile": OperationSpec(
        method="DELETE",
        path="/profiles/{profileId}",
        idempotency_required=True,
        job=True,
    ),
    "setupProfilePayoutCard": OperationSpec(
        method="POST", path="/profiles/{profileId}/payout-card/setup"
    ),
    "getProfilePayoutCard": OperationSpec(
        method="GET", path="/profiles/{profileId}/payout-card"
    ),
    "deleteProfilePayoutCard": OperationSpec(
        method="DELETE", path="/profiles/{profileId}/payout-card"
    ),
    "getProfileWorkspaceMoveOptions": OperationSpec(
        method="GET", path="/profiles/{profileId}/workspace-move-options"
    ),
    "createProfileWorkspaceMove": OperationSpec(
        method="POST",
        path="/profiles/{profileId}/workspace-moves",
        idempotency_required=True,
    ),
    "listQueues": OperationSpec(
        method="GET", path="/profiles/{profileId}/queues", cursor="query"
    ),
    "createQueue": OperationSpec(
        method="POST", path="/profiles/{profileId}/queues", idempotency_required=True
    ),
    "deleteQueues": OperationSpec(
        method="DELETE",
        path="/profiles/{profileId}/queues",
        idempotency_required=True,
        job=True,
    ),
    "getQueue": OperationSpec(
        method="GET", path="/profiles/{profileId}/queues/{queueId}"
    ),
    "updateQueue": OperationSpec(
        method="PATCH", path="/profiles/{profileId}/queues/{queueId}"
    ),
    "deleteQueue": OperationSpec(
        method="DELETE",
        path="/profiles/{profileId}/queues/{queueId}",
        idempotency_required=True,
        job=True,
    ),
    "listQueueSlots": OperationSpec(
        method="GET", path="/profiles/{profileId}/queues/{queueId}/slots"
    ),
    "getNextQueueSlot": OperationSpec(
        method="GET", path="/profiles/{profileId}/queues/{queueId}/slots/next"
    ),
    "listTrackingEvents": OperationSpec(
        method="GET", path="/tracking/events", cursor="query"
    ),
    "createTrackingEvents": OperationSpec(
        method="POST", path="/tracking/events", idempotency_required=True
    ),
    "getTrackingEvent": OperationSpec(method="GET", path="/tracking/events/{eventId}"),
    "updateTrackingEvent": OperationSpec(
        method="PATCH", path="/tracking/events/{eventId}"
    ),
    "deleteTrackingEvent": OperationSpec(
        method="DELETE", path="/tracking/events/{eventId}"
    ),
    "createTrackingAgenticOrder": OperationSpec(
        method="POST", path="/tracking/agentic-orders", idempotency_required=True
    ),
    "listForwardingRules": OperationSpec(
        method="GET", path="/tracking/forwarding-rules", cursor="query"
    ),
    "createForwardingRule": OperationSpec(
        method="POST", path="/tracking/forwarding-rules"
    ),
    "getForwardingRule": OperationSpec(
        method="GET", path="/tracking/forwarding-rules/{ruleId}"
    ),
    "updateForwardingRule": OperationSpec(
        method="PATCH", path="/tracking/forwarding-rules/{ruleId}"
    ),
    "deleteForwardingRule": OperationSpec(
        method="DELETE", path="/tracking/forwarding-rules/{ruleId}"
    ),
    "listTrackingSites": OperationSpec(
        method="GET", path="/tracking/sites", cursor="query"
    ),
    "createTrackingSite": OperationSpec(
        method="POST", path="/tracking/sites", idempotency_required=True
    ),
    "getTrackingSite": OperationSpec(method="GET", path="/tracking/sites/{siteId}"),
    "updateTrackingSite": OperationSpec(
        method="PATCH", path="/tracking/sites/{siteId}"
    ),
    "deleteTrackingSite": OperationSpec(
        method="DELETE", path="/tracking/sites/{siteId}"
    ),
    "rotateTrackingSiteKey": OperationSpec(
        method="POST",
        path="/tracking/sites/{siteId}/key-rotations",
        idempotency_required=True,
    ),
    "getTrackingSiteDnsSetup": OperationSpec(
        method="GET", path="/tracking/sites/{siteId}/dns-setup"
    ),
    "listTrackingSiteRecentHits": OperationSpec(
        method="GET", path="/tracking/sites/{siteId}/recent-hits"
    ),
    "createTrackingSiteCheck": OperationSpec(
        method="POST", path="/tracking/sites/{siteId}/checks"
    ),
    "createTrackingSiteTagManagerInstall": OperationSpec(
        method="POST",
        path="/tracking/sites/{siteId}/tag-manager-installs",
        idempotency_required=True,
    ),
    "createTrackingSiteInstallRetry": OperationSpec(
        method="POST", path="/tracking/sites/{siteId}/install-retries"
    ),
    "createTrackingSiteInstallEmail": OperationSpec(
        method="POST",
        path="/tracking/sites/{siteId}/install-emails",
        idempotency_required=True,
    ),
    "listTrackingSiteSeenEvents": OperationSpec(
        method="GET", path="/tracking/sites/{siteId}/seen-events"
    ),
    "listTrackingSiteAdClicks": OperationSpec(
        method="GET", path="/tracking/sites/{siteId}/ad-clicks"
    ),
    "listTrackingAdAccounts": OperationSpec(method="GET", path="/tracking/ad-accounts"),
    "createTrackingAdAccountLink": OperationSpec(
        method="POST", path="/tracking/ad-account-links", idempotency_required=True
    ),
    "listTrackingTagManagerContainers": OperationSpec(
        method="GET", path="/tracking/tag-manager-containers"
    ),
    "listTrackingLinks": OperationSpec(
        method="GET", path="/tracking/links", cursor="query"
    ),
    "createTrackingLink": OperationSpec(
        method="POST", path="/tracking/links", idempotency_required=True
    ),
    "getTrackingLink": OperationSpec(method="GET", path="/tracking/links/{linkId}"),
    "updateTrackingLink": OperationSpec(
        method="PATCH", path="/tracking/links/{linkId}"
    ),
    "deleteTrackingLink": OperationSpec(
        method="DELETE", path="/tracking/links/{linkId}"
    ),
    "rotateTrackingLinkPostbackToken": OperationSpec(
        method="POST",
        path="/tracking/links/{linkId}/postback-token-rotations",
        idempotency_required=True,
    ),
    "getTrackingLinkStats": OperationSpec(
        method="GET", path="/tracking/links/{linkId}/stats"
    ),
    "listConversions": OperationSpec(
        method="GET", path="/tracking/conversions", cursor="query"
    ),
    "createConversions": OperationSpec(method="POST", path="/tracking/conversions"),
    "createConversionAdjustments": OperationSpec(
        method="POST", path="/tracking/conversions/adjustments"
    ),
    "listTrackingDestinations": OperationSpec(
        method="GET", path="/tracking/destinations", cursor="query"
    ),
    "createTrackingDestination": OperationSpec(
        method="POST", path="/tracking/destinations"
    ),
    "getTrackingDestination": OperationSpec(
        method="GET", path="/tracking/destinations/{destinationId}"
    ),
    "updateTrackingDestination": OperationSpec(
        method="PATCH", path="/tracking/destinations/{destinationId}"
    ),
    "deleteTrackingDestination": OperationSpec(
        method="DELETE", path="/tracking/destinations/{destinationId}"
    ),
    "listTrackingDestinationCampaigns": OperationSpec(
        method="GET", path="/tracking/destinations/{destinationId}/campaigns"
    ),
    "linkTrackingDestinationCampaigns": OperationSpec(
        method="POST", path="/tracking/destinations/{destinationId}/campaigns"
    ),
    "unlinkTrackingDestinationCampaigns": OperationSpec(
        method="DELETE", path="/tracking/destinations/{destinationId}/campaigns"
    ),
    "getTrackingMetrics": OperationSpec(method="GET", path="/metrics/tracking"),
    "getEventsOverview": OperationSpec(method="GET", path="/metrics/events/overview"),
    "getEventsDaily": OperationSpec(method="GET", path="/metrics/events/daily"),
    "getEventsDeliveryAccuracy": OperationSpec(
        method="GET", path="/metrics/events/delivery-accuracy"
    ),
    "getEventsConversionPaths": OperationSpec(
        method="GET", path="/metrics/events/conversion-paths"
    ),
    "getEventsSurveyAnswers": OperationSpec(
        method="GET", path="/metrics/events/survey-answers"
    ),
    "getEventsLtvCohorts": OperationSpec(
        method="GET", path="/metrics/events/ltv-cohorts"
    ),
    "listEventNames": OperationSpec(method="GET", path="/metrics/events/names"),
    "createConversionAudit": OperationSpec(
        method="POST", path="/tracking/audits", idempotency_required=True, job=True
    ),
    "getConversionAudit": OperationSpec(method="GET", path="/tracking/audits/{host}"),
    "listConversionAuditMonitors": OperationSpec(
        method="GET", path="/tracking/audit-monitors"
    ),
    "createConversionAuditMonitor": OperationSpec(
        method="POST", path="/tracking/audit-monitors"
    ),
    "deleteConversionAuditMonitor": OperationSpec(
        method="DELETE", path="/tracking/audit-monitors/{monitorId}"
    ),
    "listTrackingConversionActions": OperationSpec(
        method="GET", path="/tracking/conversion-actions", cursor="query"
    ),
    "createTrackingConversionAction": OperationSpec(
        method="POST", path="/tracking/conversion-actions"
    ),
    "updateTrackingConversionAction": OperationSpec(
        method="PATCH", path="/tracking/conversion-actions/{actionId}"
    ),
    "deleteTrackingConversionAction": OperationSpec(
        method="DELETE", path="/tracking/conversion-actions/{actionId}"
    ),
    "listTrackingGoals": OperationSpec(
        method="GET", path="/tracking/goals", cursor="query"
    ),
    "updateTrackingGoals": OperationSpec(method="PATCH", path="/tracking/goals"),
    "listTrackingCustomGoals": OperationSpec(
        method="GET", path="/tracking/custom-goals", cursor="query"
    ),
    "createTrackingCustomGoal": OperationSpec(
        method="POST", path="/tracking/custom-goals"
    ),
    "updateTrackingCustomGoal": OperationSpec(
        method="PATCH", path="/tracking/custom-goals/{goalId}"
    ),
    "deleteTrackingCustomGoal": OperationSpec(
        method="DELETE", path="/tracking/custom-goals/{goalId}"
    ),
    "listTrackingCustomConversions": OperationSpec(
        method="GET", path="/tracking/custom-conversions", cursor="query"
    ),
    "createTrackingCustomConversion": OperationSpec(
        method="POST", path="/tracking/custom-conversions"
    ),
    "getTrackingCustomConversion": OperationSpec(
        method="GET", path="/tracking/custom-conversions/{customConversionId}"
    ),
    "updateTrackingCustomConversion": OperationSpec(
        method="PATCH", path="/tracking/custom-conversions/{customConversionId}"
    ),
    "deleteTrackingCustomConversion": OperationSpec(
        method="DELETE", path="/tracking/custom-conversions/{customConversionId}"
    ),
    "listTrackingTags": OperationSpec(
        method="GET", path="/tracking/tags", cursor="query"
    ),
    "createTrackingTag": OperationSpec(method="POST", path="/tracking/tags"),
    "getTrackingTag": OperationSpec(method="GET", path="/tracking/tags/{tagId}"),
    "updateTrackingTag": OperationSpec(method="PATCH", path="/tracking/tags/{tagId}"),
    "getTrackingTagStats": OperationSpec(
        method="GET", path="/tracking/tags/{tagId}/stats"
    ),
    "listTrackingTagEvents": OperationSpec(
        method="GET", path="/tracking/tags/{tagId}/events"
    ),
    "createTrackingTagEvent": OperationSpec(
        method="POST", path="/tracking/tags/{tagId}/events"
    ),
    "updateTrackingTagEvent": OperationSpec(
        method="PATCH", path="/tracking/tags/{tagId}/events/{eventId}"
    ),
    "deleteTrackingTagEvent": OperationSpec(
        method="DELETE", path="/tracking/tags/{tagId}/events/{eventId}"
    ),
    "getTrackingTagDiagnostics": OperationSpec(
        method="GET", path="/tracking/tags/{tagId}/diagnostics"
    ),
    "getTrackingTagAudit": OperationSpec(
        method="GET", path="/tracking/tags/{tagId}/audit"
    ),
    "listTrackingTagPartners": OperationSpec(
        method="GET", path="/tracking/tags/{tagId}/partners"
    ),
    "listTrackingTagUsers": OperationSpec(
        method="GET", path="/tracking/tags/{tagId}/users"
    ),
    "assignTrackingTagUser": OperationSpec(
        method="PATCH", path="/tracking/tags/{tagId}/users/{userId}"
    ),
    "removeTrackingTagUser": OperationSpec(
        method="DELETE", path="/tracking/tags/{tagId}/users/{userId}"
    ),
    "listTrackingTagSharedAccounts": OperationSpec(
        method="GET", path="/tracking/tags/{tagId}/shared-accounts"
    ),
    "shareTrackingTag": OperationSpec(
        method="POST", path="/tracking/tags/{tagId}/shared-accounts"
    ),
    "unshareTrackingTag": OperationSpec(
        method="DELETE",
        path="/tracking/tags/{tagId}/shared-accounts/{targetAdAccountId}",
    ),
    "installTrackingTag": OperationSpec(
        method="POST", path="/tracking/tags/{tagId}/installs"
    ),
    "getTrackingTagInstall": OperationSpec(
        method="GET", path="/tracking/tags/{tagId}/installs/{storeAccountId}"
    ),
    "removeTrackingTagInstall": OperationSpec(
        method="DELETE", path="/tracking/tags/{tagId}/installs/{storeAccountId}"
    ),
}
