/** What every screen gets from the app: the host, navigation and actions. */
import type { App } from "@modelcontextprotocol/ext-apps";
import type { View } from "../api";

export interface ActResult {
  ok: boolean;
  text: string;
  data?: unknown;
}

export interface Ctx {
  app: App;
  locale?: string;
  fullscreen: boolean;
  /**
   * Whether the host makes the user approve the app's tool calls (Claude,
   * ChatGPT; see GUARDING_HOSTS in mcp-app.tsx). Where it does not, actions
   * that publish, retry, reply or message go through the chat instead.
   */
  hostGuardsWrites: boolean;
  /** "Claude" or "ChatGPT" for button labels; undefined in other hosts ("Ask in chat"). */
  assistant?: string;
  navigate(view: View, args?: Record<string, unknown>): void;
  /**
   * Calls a write tool for a button. Hosts that guard writes ask the user to
   * approve it; elsewhere external writes are refused (see hostGuardsWrites).
   */
  act(tool: string, args: Record<string, unknown>): Promise<ActResult>;
  /** Hands a task that needs judgement to the chat, in the user's voice. */
  ask(text: string): Promise<boolean>;
  /** Tells Claude what just happened on screen, without a chat message. */
  tell(text: string): void;
}

/** "Ask Claude" in Claude, "Ask ChatGPT" in ChatGPT, "Ask in chat" elsewhere. */
export function askLabel(ctx: Pick<Ctx, "assistant">): string {
  return ctx.assistant ? `Ask ${ctx.assistant}` : "Ask in chat";
}
