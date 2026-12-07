# HubSpot listing on API v2: changes to submit

Text for the "Zernio Social Media" app (HubSpot developer portal 149921101, repo `zernio-hubspot-mcp`, file `listing/listing.md`) once its MCP server answers with the API v2 tools. Nothing here is submitted yet.

## What changes and what stays

- `mcpUrl` stays `https://mcp.zernio.com/mcp` and `mcpClientId` stays the same. The connection keeps its OAuth grant, so installed portals do not reconnect.
- The tool list changes: 21 v1 tools become 19 v2 tools today, 21 once the API ships the agent upload link operations (`createMediaUploadLink`, `getMediaUploadLink`, API PR #14547). The server lists the pair as soon as the live spec has them.
- Still no generic dispatcher: a HubSpot token lists and calls only these tools, on `/v2/mcp` today and on `/mcp` after the v2 switch (`late/mcp/v2/hubspot.py`).
- Tool arguments follow the API v2 reference: camelCase names, request bodies in `body`, cursors (`cursor` from `pagination.nextCursor`) instead of pages, and writes that run in the background answer a job to follow with `get_job`.
- Submit when `/mcp` serves v2 to HubSpot's client, or earlier if HubSpot accepts a listing that names the tools before they go live.

## mcpUseCases (1-5)

1. Draft and schedule social media posts for a campaign, launch or event across connected accounts.
2. Report on how recent social posts and accounts performed (impressions, engagement, followers, best times to post).
3. Review and reply to social media DMs and comments from Breeze.
4. Check which social accounts are connected and whether any need reconnecting.

## mcpTools

| name | description | accessType |
|------|-------------|------------|
| list_accounts | Lists the social accounts connected to your Zernio workspace | readOnly |
| list_profiles | Lists your Zernio profiles (groups of social accounts) | readOnly |
| list_posts | Lists your drafts, scheduled, published and failed posts | readOnly |
| get_post | Shows one post with its per-platform status | readOnly |
| create_post | Creates a draft, schedules a post or publishes it right away | write |
| update_post | Edits a post that is not published yet | write |
| delete_post | Deletes a post that is not published yet | write |
| get_job | Follows a write that runs in the background until it finishes | readOnly |
| create_media_upload_link | Gives the user a link to upload an image or video (listed once the API ships it) | write |
| get_media_upload_link | Checks whether the user's upload finished and returns its URL (listed once the API ships it) | readOnly |
| create_media_upload | Gets an upload URL for a file the agent holds | write |
| complete_media_upload | Confirms an upload and returns the file's public URL | write |
| get_post_metrics | Returns impressions, engagement and views for your posts, and the best times to post | readOnly |
| get_account_metrics | Returns followers and totals per account, per day, week or month | readOnly |
| list_conversations | Lists DM conversations across connected accounts | readOnly |
| list_conversation_messages | Reads the messages of one conversation | readOnly |
| send_message | Sends a DM reply, or starts a new DM conversation | write |
| list_commented_posts | Lists your posts that have comments | readOnly |
| list_post_comments | Reads the comments on one post | readOnly |
| create_comment | Comments on a post as one of your accounts | write |
| create_comment_reply | Replies to a comment in its thread | write |

HubSpot's connection lists exactly these tools; there is no generic `search_operations`/`call_operation` dispatcher for it (zernio-python `late/mcp/v2/hubspot.py`).

## v1 to v2 tool map

| v1 tool (listed today) | v2 tool |
|---|---|
| accounts_list | list_accounts |
| profiles_list | list_profiles |
| posts_list | list_posts |
| posts_get | get_post |
| posts_create, posts_publish_now | create_post (`publishNow: true` publishes at once) |
| posts_update | update_post |
| posts_delete | delete_post |
| media_generate_upload_link | create_media_upload_link |
| media_check_upload_status | get_media_upload_link |
| media_get_media_presigned_url | create_media_upload, then complete_media_upload |
| analytics_get_analytics, analytics_get_best_time_to_post | get_post_metrics (`groupBy=dayOfWeek,hour` for the best times) |
| analytics_get_daily_metrics | get_account_metrics |
| messages_list_inbox_conversations | list_conversations |
| messages_get_inbox_conversation_messages | list_conversation_messages |
| messages_send_inbox_message, messages_create_inbox_conversation | send_message |
| comments_list_inbox_comments | list_commented_posts |
| comments_get_inbox_post_comments | list_post_comments |
| comments_reply_to_inbox_post | create_comment (on the post), create_comment_reply (on a comment) |
| (new) | get_job |

## Unchanged sections

Listing info, shared data and support stay as they are.
