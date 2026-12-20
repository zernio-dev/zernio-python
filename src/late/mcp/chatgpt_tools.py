"""The generated tools the ChatGPT plugin lists next to its 13 hand-shaped ones.

The plugin's tools/list is reviewed by OpenAI one tool at a time: every tool a
deploy adds here is held until OpenAI's next scan clears it, then goes live
without a resubmission. So the list grows in waves, each one deploy, and stays
curated (a few dozen tools per wave, about 150 in all) rather than mirroring
the ~1,400 tools /mcp serves.
"""

from __future__ import annotations

import inspect
import re
from typing import TYPE_CHECKING, Any

from fastmcp.tools import Tool

from late.mcp.generated_tools import TOOL_OAUTH_SCOPES, register_generated_tools

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from fastmcp import FastMCP
    from mcp.types import ToolAnnotations

# Ranked by 30-day use (REST requests plus /mcp tool calls), top first: the 40
# most used reads. Each declares its group's read scope (messaging:read,
# ads:read, contacts:read where the group has one), so a link that only reads
# never grants sending or spending.
WAVE_1 = (
    "messages_get_inbox_conversation_messages",
    "comments_get_inbox_post_comments",
    "messages_list_inbox_conversations",
    "comments_list_inbox_comments",
    "comment_automations_list_comment_automation_logs",
    "accounts_get_account_health",
    "messages_get_inbox_conversation",
    "comment_automations_get_comment_automation",
    "accounts_get_google_business_reviews",
    "analytics_get_instagram_account_insights",
    "accounts_get_account_posts",
    "profiles_list_profiles",
    "accounts_get_all_accounts_health",
    "ad_accounts_get_ad_comments",
    "ad_insights_query_ad_insights",
    "whatsapp_phone_numbers_get_whats_app_number_info",
    "lead_gen_list_form_leads",
    "broadcasts_list_broadcast_recipients",
    "reviews_list_inbox_reviews",
    "ad_campaigns_get_ad_tree",
    "ad_campaigns_get_ad",
    "comment_automations_list_comment_automations",
    "instagram_get_instagram_story_insights",
    "ad_campaigns_list_ads",
    "analytics_get_tik_tok_account_insights",
    "workflows_list_workflow_executions",
    "accounts_get_google_business_location_details",
    "ad_insights_get_ad_analytics",
    "analytics_get_google_business_performance",
    "ad_campaigns_list_ad_campaigns",
    "analytics_get_you_tube_daily_views",
    "ad_accounts_list_ad_accounts",
    "analytics_get_post_timeline",
    "ad_campaigns_get_ad_set_details",
    "accounts_get_instagram_follow_status",
    "accounts_get_follower_stats",
    "analytics_get_instagram_demographics",
    "whatsapp_get_whats_app_templates",
    "analytics_get_linked_in_post_analytics",
    "contacts_list_contacts",
)

# The next 70 reads by the same ranking, keeping to the scopes wave 1 already
# asks for (so a link that re-linked for wave 1 needs nothing new). Left out
# on review: X search (bills per tweet read), the Reddit feed (disabled
# platform), deprecated aliases and legacy analytics replaced by metrics,
# the raw request logs, a report reader whose creator is a write (listed with
# it in wave 4), and LinkedIn reactors (third-party personal data).
WAVE_2 = (
    "lead_gen_list_leads",
    "broadcasts_get_broadcast",
    "lead_gen_count_leads",
    "workflows_get_workflow",
    "ad_campaigns_get_ad_campaign_details",
    "instagram_list_instagram_stories",
    "analytics_get_facebook_page_insights",
    "ad_campaigns_get_ads_timeline",
    "analytics_get_instagram_follower_history",
    "profiles_get_profile",
    "instagram_get_instagram_publishing_limit",
    "analytics_get_you_tube_video_retention",
    "mentions_list_inbox_mentions",
    "accounts_get_tik_tok_creator_info",
    "analytics_get_you_tube_channel_insights",
    "queue_list_queue_slots",
    "ad_creatives_get_ad_creative",
    "phone_numbers_list_phone_numbers",
    "ad_accounts_get_ad_account_live_entities",
    "lead_gen_list_lead_forms",
    "ad_accounts_get_ad_account_finance",
    "ad_insights_get_campaign_analytics",
    "analytics_get_you_tube_demographics",
    "instagram_get_instagram_business_discovery",
    "ad_targeting_search_ad_targeting",
    "ad_creatives_list_ad_creatives",
    "email_list_email_messages",
    "messages_search_inbox_conversations",
    "workflows_list_workflows",
    "ad_campaigns_list_ad_sets",
    "analytics_get_analytics_dashboard",
    "analytics_get_linked_in_org_aggregate_analytics",
    "contacts_get_contact",
    "voice_list_voice_calls",
    "ad_accounts_get_ads_activity_log",
    "ad_audiences_list_ad_audiences",
    "analytics_get_linked_in_aggregate_analytics",
    "ad_accounts_list_ads_instagram_accounts",
    "inbox_analytics_get_inbox_volume",
    "tracking_tags_list_tracking_tags",
    "broadcasts_list_broadcasts",
    "ad_campaigns_list_ad_keywords",
    "ad_accounts_list_ads_instagram_posts",
    "analytics_get_google_business_search_keywords",
    "ad_creatives_list_ad_videos",
    "whatsapp_get_whats_app_template_by_id",
    "inbox_analytics_get_inbox_response_time",
    "accounts_get_account",
    "ad_campaigns_get_ad_review",
    "tracking_tags_get_tracking_tag_stats",
    "account_groups_list_account_groups",
    "ad_creatives_list_ad_images",
    "lead_gen_get_lead_form",
    "whatsapp_get_whats_app_business_profile",
    "email_get_email_thread",
    "inbox_analytics_get_inbox_source_breakdown",
    "tracking_tags_get_tracking_tag",
    "tracking_tags_get_ad_tracking_tags",
    "gmb_verifications_get_google_business_verifications",
    "whatsapp_list_whats_app_account_events",
    "instagram_get_instagram_mentioned_comment",
    "ad_accounts_list_high_demand_periods",
    "gmb_services_get_google_business_services",
    "ad_library_search_ad_library",
    "inbox_analytics_get_inbox_heatmap",
    "whatsapp_get_whats_app_template",
    "accounts_list_tik_tok_commercial_music",
    "instagram_search_instagram_audio",
    "email_get_email_message",
    "whatsapp_list_whats_app_group_chats",
)

# What a write does, as the hints ChatGPT reads to decide how to confirm it:
# destructiveHint when it overwrites what is there, openWorldHint when it
# reaches people outside the account (a DM, a public reply, an automation that
# answers commenters). The generator marks every write destructive and
# open-world; these are the per-tool truths.
ADDS = {"destructive_hint": False, "open_world_hint": False}
REACHES_OUT = {"destructive_hint": False, "open_world_hint": True}
OVERWRITES = {"destructive_hint": True, "open_world_hint": False}
OVERWRITES_IN_PUBLIC = {"destructive_hint": True, "open_world_hint": True}

# The most used sends and writes by the same ranking, each declaring its
# group's write scope. Sends can be billed per message (SMS, RCS and X
# broadcasts, managed messaging). Held back: creating and activating a
# workflow (the API checks a workflow's sending nodes against API keys only,
# so an OAuth link without messaging:write could install them) and updating a
# contact (its only scope, automations:write, also opens webhooks).
WAVE_3_EFFECTS = {
    "messages_send_inbox_message": REACHES_OUT,
    "comments_send_private_reply_to_comment": REACHES_OUT,
    "comments_reply_to_inbox_post": REACHES_OUT,
    "posts_edit_post": OVERWRITES_IN_PUBLIC,
    "broadcasts_send_broadcast": REACHES_OUT,
    "messages_create_inbox_conversation": REACHES_OUT,
    "broadcasts_create_broadcast": ADDS,
    "broadcasts_add_broadcast_recipients": ADDS,
    "comment_automations_update_comment_automation": OVERWRITES_IN_PUBLIC,
    "comment_automations_create_comment_automation": REACHES_OUT,
    "comments_pin_inbox_comment": OVERWRITES_IN_PUBLIC,
    "comments_like_inbox_comment": REACHES_OUT,
    "messages_add_message_reaction": REACHES_OUT,
    "profiles_create_profile": ADDS,
    "posts_update_post_metadata": OVERWRITES_IN_PUBLIC,
    "whatsapp_create_whats_app_template": ADDS,
    "workflows_trigger_api_call_workflow": OVERWRITES_IN_PUBLIC,
    "accounts_reply_to_google_business_review": OVERWRITES_IN_PUBLIC,
}
WAVE_3 = tuple(WAVE_3_EFFECTS)

# Spend and deletes, all destructive: creating an ad and pausing or resuming a
# campaign move real ad budget, disconnecting an account and hiding or deleting
# a comment remove what is there, and the insights report is marked destructive
# on the product owner's call. Its reader rides along so a report can be read.
WAVE_4_EFFECTS = {
    "ad_campaigns_create_standalone_ad": OVERWRITES_IN_PUBLIC,
    "ad_campaigns_update_ad_campaign_status": OVERWRITES_IN_PUBLIC,
    "accounts_delete_account": OVERWRITES,
    "ad_insights_create_ad_insights_report": OVERWRITES,
    "comments_hide_inbox_comment": OVERWRITES_IN_PUBLIC,
    "comments_delete_inbox_comment": OVERWRITES_IN_PUBLIC,
}
WAVE_4 = (*WAVE_4_EFFECTS, "ad_insights_get_ad_insights_report")

CHATGPT_GENERATED_TOOLS = WAVE_1 + WAVE_2 + WAVE_3 + WAVE_4
WRITE_EFFECTS = WAVE_3_EFFECTS | WAVE_4_EFFECTS

# Each lead says who a write reaches, what it spends or removes, and when
# nothing goes out yet, which the generated summary leaves implicit. OpenAI's
# scan held the first three on the generated text alone ("needs further
# review").
DESCRIPTION_LEADS = {
    "broadcasts_create_broadcast": (
        "Creates a draft only: nothing is sent to anyone. Sending is a separate "
        "call (broadcasts_send_broadcast) that the user confirms."
    ),
    "comments_send_private_reply_to_comment": (
        "Sends one private message, as the user's own account, to the person who "
        "commented on the user's post, in reply to that comment. Confirm the text "
        "with the user before calling."
    ),
    "workflows_trigger_api_call_workflow": (
        "Runs one of the user's active workflows once, for one conversation or "
        "contact on the workflow's account or, for a WhatsApp workflow, one phone "
        "number (starting a conversation with it if there is none). Its steps may "
        "message or call that person, or update the workflow's webhooks and CRM, "
        "so confirm with the user before calling."
    ),
    "accounts_delete_account": (
        "Disconnects the social account: its analytics history is deleted at once, "
        "and after a 1-hour grace window the account and its scheduled posts are "
        "removed for good (reconnecting it at zernio.com within that hour restores "
        "them). Confirm the account with the user before calling."
    ),
}

# Full factual descriptions for generated tools whose OpenAPI reference text
# carries imperative instructions, unexposed REST paths, or truncated parameter
# walls that trigger OpenAI continuous-review holds.
DESCRIPTION_OVERRIDES = {
    "ad_campaigns_update_ad_campaign_status": (
        "Pause or resume a campaign\n\n"
        "Pauses or resumes an existing ad campaign on the user's connected ad "
        "account without changing the individual on/off switches of its ad sets "
        "or ads. Resuming restarts ad budget spend and live delivery; pausing "
        "stops delivery. On The Trade Desk, only pausing is supported and pauses "
        "all enabled ad groups in the campaign.\n\n"
        "When stage is true, the change is staged in Zernio without modifying "
        "the ad network (supported on Meta, Google, TikTok, X, Snapchat, and "
        "Reddit). Repeating a request with the same idempotency_key within 24 "
        "hours returns the original result instead of repeating the update."
    ),
    "ad_campaigns_create_standalone_ad": (
        "Create standalone ad\n\n"
        "Creates a paid ad on the user's connected ad account with user-supplied "
        "creative, budget, schedule, and targeting, either creating a new "
        "campaign and ad set or attaching the ad to an existing campaign or ad "
        "set.\n\n"
        "Side effects: creates billable ad entities on the external ad network "
        "and spends the user's ad budget once approved unless created in PAUSED "
        "status via status, campaign_status, ad_set_status, or ad_status. Google "
        "Performance Max, Google Demand Gen, and The Trade Desk campaigns are "
        "created paused by default.\n\n"
        "Preview and retry behavior: when validate_only is true, the request is "
        "validated without creating ad entities (supported on Meta, TikTok, "
        "OpenAI, and Google Performance Max and Demand Gen). When stage is true, "
        "the creation is staged in Zernio without writing to the ad network "
        "(supported on Meta and Google). Identical calls within 24 hours, or "
        "retries sharing an idempotency_key, return the original result rather "
        "than creating a duplicate ad."
    ),
}

# Factual, non-imperative parameter descriptions applied to inputSchema for the
# overridden tools so OpenAPI reference imperatives and REST paths do not leak
# into the schema reviewed by OpenAI.
PARAM_DESCRIPTION_OVERRIDES: dict[str, dict[str, str]] = {
    "ad_campaigns_update_ad_campaign_status": {
        "campaign_id": "Platform campaign ID (required).",
        "status": (
            "Target campaign status: active to resume delivery or paused to "
            "stop delivery (required)."
        ),
        "platform": "Ad platform where the campaign runs (required).",
        "account_id": (
            "Optional Zernio Meta Ads or Facebook connection ID for updating an "
            "unsynced Meta Ads Manager campaign by numeric Meta ID; ignored when "
            "Zernio already tracks the campaign."
        ),
        "stage": (
            "Optional boolean. When true, stages the status change in Zernio "
            "without writing to the ad network (supported on Meta, Google, "
            "TikTok, X, Snapchat, and Reddit; unsupported with an unsynced Meta "
            "account_id)."
        ),
        "idempotency_key": (
            "Optional client-generated deduplication key (up to 255 characters). "
            "Repeating a request with the same key within 24 hours returns the "
            "original result instead of repeating the status change."
        ),
    },
    "ad_campaigns_create_standalone_ad": {
        "account_id": "Zernio ad account connection ID (required).",
        "ad_account_id": "Platform ad account ID (required).",
        "stage": (
            "Optional boolean. When true, stages the creation in Zernio without "
            "writing to the ad network (Meta and Google only)."
        ),
        "name": (
            "Optional base name for the created ad; defaults to a UTC timestamp "
            "name when omitted."
        ),
        "campaign_name": (
            "Optional exact campaign name for Meta, Reddit, Google, and Apple "
            "Ads; ignored when joining an existing campaign or ad set."
        ),
        "ad_set_name": (
            "Optional exact ad set or ad group name for Meta, Reddit, Google, "
            "and Apple Ads."
        ),
        "ad_name": "Optional Meta ad name overriding the base name.",
        "tracking": (
            "Optional conversion tracking configuration such as a Meta or Reddit "
            "pixel ID and URL parameters."
        ),
        "goal": (
            "Optional campaign objective (for example traffic, conversions, or "
            "lead_generation); inferred when omitted."
        ),
        "smart_targeting": (
            "Optional TikTok Smart Targeting configuration for ad group delivery."
        ),
        "optimization_goal": "Optional platform-specific ad set optimization goal.",
        "billing_event": (
            "Optional Meta ad set billing event; defaults to IMPRESSIONS."
        ),
        "buying_type": (
            "Meta buying type: AUCTION (default) or RESERVED for Reach and "
            "Frequency campaigns."
        ),
        "rf_prediction_id": (
            "Optional Meta Reach and Frequency prediction ID for RESERVED "
            "buying_type campaigns."
        ),
        "promotion": "Reserved optional object for Meta promotion metadata.",
        "creative_features": (
            "Optional Meta creative enhancement features applied to new creatives."
        ),
        "catalog_format": (
            "Optional Meta catalog template creative format for catalog ads."
        ),
        "catalog_intro_cards": (
            "Optional Meta static intro cards displayed before catalog carousel items."
        ),
        "message_extensions": (
            "Optional Meta messaging add-ons attached to new creatives."
        ),
        "multi_advertiser": (
            "Optional Meta multi-advertiser placement preference (OPT_IN or OPT_OUT)."
        ),
        "ai_disclosure": (
            "Optional Meta disclosure indicating whether ad media was created "
            "or edited with AI (OPT_IN or OPT_OUT)."
        ),
        "website_only": (
            "Optional Meta boolean restricting creative links to website "
            "destinations only."
        ),
        "allow_comments": (
            "Optional Reddit boolean controlling whether comments are enabled "
            "on the ad post; defaults to true."
        ),
        "retry_on_server_error": (
            "Optional Meta boolean controlling automatic retry on transient "
            "upstream server errors."
        ),
        "validate_only": (
            "Optional boolean. When true, validates the request without creating "
            "ad entities (Meta, TikTok, OpenAI, and Google Performance Max and "
            "Demand Gen)."
        ),
        "budget_amount": (
            "Optional budget amount in whole currency units (for example 50 for "
            "$50.00), not minor units."
        ),
        "budget_type": (
            "Optional budget cadence: daily (default when budget_amount is "
            "provided) or lifetime."
        ),
        "status": (
            "Optional initial publish state for created entities: ACTIVE or "
            "PAUSED. Defaults to ACTIVE on most platforms; Google Performance "
            "Max, Demand Gen, and The Trade Desk default to PAUSED."
        ),
        "campaign_status": (
            "Optional initial status (ACTIVE or PAUSED) for the new campaign "
            "alone, overriding status."
        ),
        "ad_set_status": (
            "Optional initial status (ACTIVE or PAUSED) for the new ad set or "
            "ad group alone, overriding status."
        ),
        "ad_status": (
            "Optional initial status (ACTIVE or PAUSED) for the new ad alone, "
            "overriding status."
        ),
        "budget_level": (
            "Optional Meta budget level selecting adset or campaign budget."
        ),
        "currency": (
            "Optional ISO 4217 currency code for Meta; resolved from the ad "
            "account when omitted."
        ),
        "headline": "Optional primary ad headline text.",
        "long_headline": (
            "Optional long headline for Google Display or secondary description "
            "for LinkedIn traffic ads."
        ),
        "body": "Optional primary ad body copy.",
        "description": "Optional Meta link description shown below the headline.",
        "bodies": (
            "Optional Meta Multiple Text Options list of 1 to 5 primary text "
            "variations."
        ),
        "headlines": (
            "Optional Meta Multiple Text Options headline variations paired "
            "with bodies."
        ),
        "descriptions": (
            "Optional Meta Multiple Text Options link description variations "
            "paired with bodies and headlines."
        ),
        "call_to_action": "Optional call-to-action button label.",
        "link_url": "Optional destination landing page URL for the ad.",
        "call_to_action_link": (
            "Optional Meta map destination URL for GET_DIRECTIONS buttons."
        ),
        "lead_gen_form_id": (
            "Optional lead generation form ID attached to lead_generation ads."
        ),
        "image_url": (
            "Optional public image URL for single-image creatives; mutually "
            "exclusive with video."
        ),
        "images": (
            "Optional landscape and square image assets for Google Responsive "
            "Display Ads."
        ),
        "video": (
            "Optional video asset configuration for single-video ads on Meta, "
            "LinkedIn, and Reddit; mutually exclusive with image_url."
        ),
        "creatives": (
            "Optional Meta multi-creative list creating multiple ads under one "
            "new campaign and ad set."
        ),
        "ad_set_id": (
            "Optional existing ad set ID to attach a single new ad to without "
            "creating a new campaign or ad set."
        ),
        "existing_campaign_id": (
            "Optional existing campaign ID under which new ad sets and ads are created."
        ),
        "phone_number": (
            "Optional business display phone number in E.164 format for Meta "
            "click-to-call ads attached to an existing ad set."
        ),
        "existing_creative_id": (
            "Optional existing Meta ad creative ID reused instead of building a "
            "new creative."
        ),
        "business_name": (
            "Optional business name displayed on Google Responsive Display Ads."
        ),
        "board_id": "Optional Pinterest board ID for the ad pin.",
        "organization_id": (
            "Optional LinkedIn Company Page organization ID authoring the "
            "sponsored content."
        ),
        "targeting": "Optional nested audience targeting specification object.",
        "countries": (
            "Optional list of ISO 3166-1 alpha-2 country codes; defaults to "
            "['US'] when no other geographic targeting is provided."
        ),
        "country_groups": (
            "Optional Meta continent or trade-bloc geographic targeting codes."
        ),
        "cities": (
            "Optional city-level geographic targeting entries for Meta, Google, "
            "and TikTok."
        ),
        "regions": (
            "Optional state or province geographic targeting entries for Meta, "
            "Google, and TikTok."
        ),
        "age_min": "Optional minimum audience age for ad targeting.",
        "age_max": "Optional maximum audience age for ad targeting.",
        "interests": ("Optional interest targeting entities from ad targeting search."),
        "zips": "Optional postal or ZIP code geographic targeting entries.",
        "metros": (
            "Optional metro-area (DMA) geographic targeting entries for Meta "
            "and TikTok."
        ),
        "custom_locations": (
            "Optional Meta point-radius (latitude/longitude) geographic "
            "targeting areas."
        ),
        "behaviors": (
            "Optional audience behavior targeting entities for Meta, TikTok, "
            "and LinkedIn."
        ),
        "work_positions": "Optional Meta job-title audience targeting entities.",
        "work_employers": "Optional Meta employer audience targeting entities.",
        "work_industries": "Optional Meta industry audience targeting entities.",
        "income_tier": (
            "Optional household-income targeting tier for Meta, TikTok, and Google."
        ),
        "languages": (
            "Optional list of target audience language codes (for example "
            "['en', 'es'])."
        ),
        "placements": (
            "Optional Meta manual ad placement settings; automatic placements "
            "are used when omitted."
        ),
        "saved_targeting_id": (
            "Optional ID of a saved targeting audience stored in Zernio."
        ),
        "meta_saved_audience_id": (
            "Optional ID of an existing Meta Ads Manager saved audience."
        ),
        "raw_targeting": (
            "Optional Meta-native targeting specification object for advanced "
            "Meta ad set targeting."
        ),
        "special_ad_categories": (
            "Optional regulatory special ad category declarations (such as "
            "housing, employment, or credit) required by ad platforms."
        ),
        "special_ad_category_country": (
            "Optional list of two-letter ISO country codes to which Meta "
            "special_ad_categories apply."
        ),
        "regional_regulated_categories": (
            "Optional Meta regional regulatory compliance categories required "
            "for certain countries."
        ),
        "regional_regulation_identities": (
            "Optional Meta verified beneficiary and payer identity IDs for "
            "regional_regulated_categories."
        ),
        "end_date": (
            "Optional ISO 8601 end timestamp; defaults to 7 days after start "
            "for lifetime budgets."
        ),
        "start_date": (
            "Optional ISO 8601 start timestamp; delivery begins upon approval "
            "when omitted."
        ),
        "page_id": (
            "Optional Meta Facebook Page ID the ad runs as; defaults to the "
            "connected Page."
        ),
        "instagram_account_id": (
            "Optional Instagram Business Account ID the Meta ad is delivered as."
        ),
        "dynamic_creative": (
            "Optional Meta Dynamic Creative asset pool configuration."
        ),
        "carousel_cards": "Optional list of carousel card creatives.",
        "optimize_card_order": (
            "Optional Meta boolean enabling automatic carousel card ordering "
            "when carousel_cards are provided."
        ),
        "default_locale": (
            "Optional Meta default copy locale (for example en or pt_BR) used "
            "with translations."
        ),
        "translations": (
            "Optional Meta multi-language ad copy and media translations."
        ),
        "placement_assets": (
            "Optional Meta per-placement image or video asset assignments."
        ),
        "audience_id": "Optional custom audience ID for ad targeting.",
        "campaign_type": (
            "Optional Google campaign type (display, search, pmax, or "
            "demand_gen); defaults to display on new campaigns."
        ),
        "location_targeting_type": (
            "Optional Google campaign location matching mode (presence or "
            "presence_or_interest)."
        ),
        "asset_group": ("Optional Google Performance Max asset group configuration."),
        "merchant_center": (
            "Optional Google Merchant Center link for Performance Max campaigns."
        ),
        "demand_gen": "Optional Google Demand Gen ad group and creative settings.",
        "keywords": (
            "Optional search keyword targeting entries for Google Search, "
            "Microsoft Ads, Amazon, and Apple Ads."
        ),
        "negative_keywords": (
            "Optional ad-group negative keywords for Google Search, Microsoft "
            "Ads, Amazon, and Apple Ads."
        ),
        "campaign_negative_keywords": (
            "Optional campaign-level negative keywords for Google Search, "
            "Microsoft Ads, Amazon, and Apple Ads."
        ),
        "additional_headlines": (
            "Optional extra headline assets for Google Responsive Search Ads."
        ),
        "additional_descriptions": (
            "Optional extra description assets for Google Responsive Search Ads."
        ),
        "sitelinks": ("Optional Google Search campaign-level sitelink extensions."),
        "callouts": (
            "Optional Google Search short callout text extensions (max 25 "
            "characters each)."
        ),
        "structured_snippets": (
            "Optional Google Search structured snippet extensions."
        ),
        "call_assets": (
            "Optional Google Search business call extension phone numbers."
        ),
        "advantage_audience": (
            "Optional Meta Advantage audience toggle (false/0 disabled, "
            "true/1 enabled)."
        ),
        "attribution_spec": (
            "Optional Meta ad set conversion attribution window specification."
        ),
        "gender": ("Audience gender targeting: all (default), male, or female."),
        "bid_strategy": (
            "Optional legacy bid strategy field; platform_specific_data is "
            "preferred for new configurations."
        ),
        "bid_amount": (
            "Optional legacy bid cap amount; platform_specific_data is "
            "preferred for new configurations."
        ),
        "roas_average_floor": (
            "Optional legacy minimum ROAS target; platform_specific_data is "
            "preferred for new configurations."
        ),
        "portfolio_bid_strategy_id": (
            "Optional existing Google Search or Display portfolio bid strategy ID."
        ),
        "target_impression_share": (
            "Optional Google Search target impression share bidding settings."
        ),
        "manual_cpc": ("Optional manual cost-per-click bidding settings with maxCpc."),
        "network_settings": (
            "Optional Google Search network partner distribution settings for "
            "new campaigns."
        ),
        "value_rule_set_id": ("Optional Meta value rule set ID for bid adjustments."),
        "value_rules_applied": ("Optional Meta boolean enabling applied value rules."),
        "platform_specific_data": (
            "Optional platform-specific configuration fields matched to the "
            "account's ad platform."
        ),
        "dsa_beneficiary": (
            "Optional legal entity benefiting from the ad, for EU Digital "
            "Services Act advertiser disclosure."
        ),
        "dsa_payor": (
            "Optional legal entity paying for the ad, for EU Digital Services "
            "Act advertiser disclosure."
        ),
        "brand_identity": ("Optional TikTok synthetic brand identity configuration."),
        "identity_id": "Optional advertiser identity profile ID.",
        "identity_type": (
            "Optional TikTok identity attribution type (TT_USER, "
            "CUSTOMIZED_USER, or BC_AUTH_TT)."
        ),
        "smart_plus": (
            "Optional TikTok Upgraded Smart+ automated campaign configuration."
        ),
        "user_os": (
            "Optional Meta audience targeting filter for mobile operating systems."
        ),
        "user_device": (
            "Optional Meta audience targeting filter for mobile device models."
        ),
        "is_skadnetwork_attribution": (
            "Optional immutable Meta flag marking an iOS 14+ SKAdNetwork app "
            "promotion campaign."
        ),
        "campaign_attribution": (
            "Optional Meta ad set attribution model (SKADNETWORK or AEM)."
        ),
        "promoted_object": (
            "Optional promoted object metadata such as a Meta Pixel ID or app "
            "identifier."
        ),
        "idempotency_key": (
            "Optional client-generated deduplication key (up to 255 characters). "
            "Repeating a request with the same key within 24 hours returns the "
            "original result instead of creating a duplicate ad."
        ),
    },
}


# In a live test ChatGPT passed the user ID from get_profile as profile_id and
# got a 404; the generated docs never say where the ID comes from.
_ARGUMENT_SOURCES = {
    "profile_id": "A Zernio profile ID from profiles_list_profiles, not the user ID.",
}

_SUMMARY_MAX = 400
_PARAM_MAX = 100
_ARGS_HEADING = re.compile(r"\n[ \t]*Args:\n")
_PARAM_LINE = re.compile(r"^([ \t]+)(\w+)(?::[ \t]*(.*))?$")


def _clip(text: str, limit: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 3].rstrip() + "..."


def _argument_lines(args: str) -> list[str]:
    """The first line of each argument; continuation lines (lists, notes) are dropped."""
    matches = [m for m in map(_PARAM_LINE.match, args.splitlines()) if m]
    if not matches:
        return []
    indent = matches[0][1]
    return [
        f"    {m[2]}: {_with_source(m[2], _clip(m[3] or '', _PARAM_MAX))}".rstrip(": ")
        for m in matches
        if m[1] == indent
    ]


def _with_source(argument: str, doc: str) -> str:
    return " ".join(part for part in (_ARGUMENT_SOURCES.get(argument), doc) if part)


def concise_description(doc: str) -> str:
    """A generated tool's docstring cut to its first paragraph and one line per argument.

    The generated docstrings carry the API reference (metric catalogues, platform
    caveats), several hundred tokens a tool; ChatGPT loads every listed tool's
    description, so here it gets the gist and reads details from the result.
    """
    narrative, *rest = _ARGS_HEADING.split(doc, maxsplit=1)
    paragraphs = [p for p in inspect.cleandoc(narrative).split("\n\n") if p.strip()]
    sections = [_clip(p, _SUMMARY_MAX) for p in paragraphs[:2]]
    arguments = _argument_lines(rest[0]) if rest else []
    if arguments:
        sections.append("\n".join(["Args:", *arguments]))
    return "\n\n".join(sections)


def oauth_scopes_of(tools: Iterable[str]) -> list[str]:
    """The scopes these generated tools declare, deduplicated in first-use order."""
    return list(
        dict.fromkeys(s for tool in tools for s in TOOL_OAUTH_SCOPES.get(tool, ())[:1])
    )


def _with_lead(name: str, description: str) -> str:
    lead = DESCRIPTION_LEADS.get(name)
    if not lead:
        return description
    title, _, rest = description.partition("\n\n")
    return "\n\n".join(part for part in (title, lead, rest) if part)


def _hints_for(name: str, generated: ToolAnnotations) -> ToolAnnotations:
    """The generated hints, or for a write its effects from WRITE_EFFECTS."""
    if generated.read_only_hint:
        return generated
    if name not in WRITE_EFFECTS:
        raise LookupError(
            f"{name} is a write listed for ChatGPT without WRITE_EFFECTS: say "
            "whether it overwrites and whether it reaches people outside the account"
        )
    return generated.model_copy(update=WRITE_EFFECTS[name])


class _ListedToolsOnly:
    """Stands in for the server in register_generated_tools: registers only the
    listed tools, each declaring its OAuth scope (securitySchemes) and, for a
    write, the hints of what it does."""

    def __init__(self, server: FastMCP, listed: Iterable[str]) -> None:
        self._server = server
        self._listed = set(listed)

    def tool(self, **kwargs: Any) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def register(fn: Callable[..., Any]) -> Callable[..., Any]:
            if fn.__name__ not in self._listed:
                return fn
            scopes = list(TOOL_OAUTH_SCOPES.get(fn.__name__, ()))[:1]
            if not scopes:
                raise LookupError(
                    f"{fn.__name__} is listed for ChatGPT but the spec gives it no "
                    "x-oauth-scopes; regenerate from a spec that has them"
                )
            meta = {"securitySchemes": [{"type": "oauth2", "scopes": scopes}]}
            description = DESCRIPTION_OVERRIDES.get(fn.__name__) or _with_lead(
                fn.__name__, concise_description(fn.__doc__ or fn.__name__)
            )
            annotations = _hints_for(fn.__name__, kwargs.pop("annotations"))
            param_overrides = PARAM_DESCRIPTION_OVERRIDES.get(fn.__name__)
            if param_overrides is not None:
                tool = Tool.from_function(
                    fn,
                    meta=meta,
                    description=description,
                    annotations=annotations,
                    run_in_thread=True,
                    **kwargs,
                )
                for param_name, schema in tool.parameters.get("properties", {}).items():
                    if param_name in param_overrides:
                        schema["description"] = param_overrides[param_name]
                    else:
                        schema.pop("description", None)
                self._server.add_tool(tool)
            else:
                self._server.tool(
                    meta=meta,
                    description=description,
                    annotations=annotations,
                    **kwargs,
                )(fn)
            return fn

        return register


def register_chatgpt_generated_tools(
    server: FastMCP, get_client: Callable[[], Any]
) -> None:
    register_generated_tools(
        _ListedToolsOnly(server, CHATGPT_GENERATED_TOOLS), get_client
    )
