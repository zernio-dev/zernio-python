import type { AdsAlert } from "./api";

export interface ToolCall {
  tool: string;
  args: Record<string, unknown>;
}

const API_V2 = import.meta.env.MODE === "v2";

export const PUBLISH_TOOL = API_V2 ? "ui_publish_post" : "posts_cross_post";

export function retryPost(postId: string): ToolCall {
  return { tool: API_V2 ? "ui_retry_post" : "posts_retry", args: { post_id: postId } };
}

export function replyToComment(reply: { postId: string; accountId: string; commentId: string; message: string }): ToolCall {
  if (API_V2) return { tool: "ui_reply_to_comment", args: { comment_id: reply.commentId, message: reply.message } };
  return {
    tool: "comments_reply_to_inbox_post",
    args: { post_id: reply.postId, account_id: reply.accountId, message: reply.message, comment_id: reply.commentId },
  };
}

export function dismissAlert(alert: AdsAlert): ToolCall {
  if (API_V2) {
    const connection = alert.connectionId ? { connection_id: alert.connectionId } : {};
    return { tool: "ui_dismiss_ads_alert", args: { alert_id: alert.id, ad_account_id: alert.adAccountId, ...connection } };
  }
  return { tool: "ui_dismiss_ads_alert", args: { alert_id: alert.id } };
}
