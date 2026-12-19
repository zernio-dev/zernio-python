/**
 * The Zernio MCP App, on the ext-apps React hooks (the pattern of the SDK's
 * basic-server-react example), drawn in the dashboard's design system v2.
 *
 * Every tool in src/late/mcp/apps/tools.py opens this app on its screen and
 * hands it `{view, data, args}`. The app switches screens and refreshes by
 * calling those same tools, so one set of components draws everything.
 */
import type { App, McpUiHostContext } from "@modelcontextprotocol/ext-apps";
import { useApp, useHostStyles } from "@modelcontextprotocol/ext-apps/react";
import { Expand } from "pixelarticons/react/Expand.js";
import { Reload } from "pixelarticons/react/Reload.js";
import { type CSSProperties, StrictMode, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  type AccountsHealth,
  type AdsData,
  type AnalyticsData,
  type CallResult,
  type CommentsData,
  type ConversationData,
  failureOf,
  type HomeData,
  type InboxData,
  type PostsData,
  type PreviewData,
  type Screen,
  screenOf,
  TABS,
  textOf,
  TOOLS,
  type View,
  VIEW_TITLES,
} from "./api";
import { PUBLISH_TOOL } from "./actions";
import { HAS_ORIGIN, installFonts, ORIGIN } from "./fonts";
import { Accounts } from "./screens/Accounts";
import { Ads } from "./screens/Ads";
import { Analytics } from "./screens/Analytics";
import { Comments } from "./screens/Comments";
import { ConversationView } from "./screens/Conversation";
import type { ActResult, Ctx } from "./screens/context";
import { Home } from "./screens/Home";
import { Inbox } from "./screens/Inbox";
import { Posts } from "./screens/Posts";
import { Preview } from "./screens/Preview";
import { Button, Notice, Spinner, Tabs } from "./ui";
import "./global.css";

installFonts();

/** How long to wait for the opening tool's result before loading the screen ourselves. */
const RESULT_GRACE_MS = 2500;

/**
 * Hosts whose own approval step guards the app's write tool calls (Claude asks
 * the user before any tool call from an app; ChatGPT does the same for write
 * tools). Elsewhere a call from the app may run unasked, so the app does not
 * offer to publish there: the user can save a draft, or ask the chat.
 */
// Unanchored: the names these hosts send are free-form and undocumented
// ("Claude", "claude-ai", "chatgpt"...). A host that merely names itself after
// one of them gets Publish now; that host's own confirmations then apply.
const GUARDING_HOSTS = /claude|anthropic|chatgpt|openai/i;

function hostGuardsWrites(app: { getHostVersion(): { name?: string } | undefined }): boolean {
  return GUARDING_HOSTS.test(app.getHostVersion()?.name ?? "");
}

/** The assistant's name for buttons ("Ask Claude"), or undefined in hosts we do not know. */
function assistantName(app: { getHostVersion(): { name?: string } | undefined }): string | undefined {
  const name = app.getHostVersion()?.name ?? "";
  if (/claude|anthropic/i.test(name)) return "Claude";
  if (/chatgpt|openai/i.test(name)) return "ChatGPT";
  return undefined;
}

/**
 * The tool calls the app may make in hosts that do not guard writes: reads,
 * saving a draft, and changes that stay inside Zernio or finish on the
 * network's own page. Anything else (publish, schedule, retry, reply, DM) is
 * routed through the chat by the screens, and act() refuses it as a backstop.
 */
function allowedUnguarded(tool: string, args: Record<string, unknown>): boolean {
  if (tool.startsWith("show_") || tool === "zernio_open_app") return true;
  if (tool === "ui_dismiss_ads_alert" || tool === "ui_reconnect_account") return true;
  return tool === PUBLISH_TOOL && args.is_draft === true && !args.publish_now && !args.scheduled_for;
}

/** How long the content must hold a height the frame does not fit before we stop waiting for the host to grow it. */
const UNGROWN_FRAME_MS = 1000;

/**
 * Sizes the app to its frame.
 *
 * The app reports its natural height (what it needs with nothing scrolling)
 * and hosts like Claude grow the frame to match. Some hosts give a fixed
 * height or a cap (containerDimensions), or ignore the report and keep a short
 * frame, which clipped the preview's image, accounts and buttons. While the
 * content does not fit such a frame the app is "bounded": the header stays,
 * the screen scrolls inside the frame, and a screen's actions stick to the
 * bottom. It keeps reporting its natural height, so a host that grows the
 * frame later, or a shorter screen, takes it back out of bounded mode.
 *
 * This replaces ext-apps autoResize, which measures the page itself and would
 * report the bounded page's height, the frame's, so the frame never grew again.
 */
function useFrameFit(app: App | undefined, hostContext: McpUiHostContext | undefined, fullscreen: boolean) {
  const main = useRef<HTMLElement>(null);
  const scroller = useRef<HTMLDivElement>(null);
  const stack = useRef<HTMLDivElement>(null);
  const [bounded, setBounded] = useState(false);
  const [moreBelow, setMoreBelow] = useState(false);
  const dims = hostContext?.containerDimensions as { height?: number; maxHeight?: number } | undefined;
  const fixedHeight = dims?.height !== undefined;
  const maxHeight = dims?.maxHeight;

  useEffect(() => {
    if (!app) return;
    let frame = 0;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let sent = { height: 0 };
    let pending = 0;
    let pendingRoom = 0;

    const natural = (): number => {
      const el = main.current;
      if (!el) return Math.ceil(document.documentElement.getBoundingClientRect().height);
      const cs = getComputedStyle(el);
      let height = parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom);
      for (const child of Array.from(el.children) as HTMLElement[]) {
        const ccs = getComputedStyle(child);
        const measured = child === scroller.current && stack.current ? stack.current : child;
        const body = measured.getBoundingClientRect().height;
        height += body + parseFloat(ccs.marginTop) + parseFloat(ccs.marginBottom);
      }
      return Math.ceil(height);
    };

    const measure = () => {
      frame = 0;
      const height = natural();
      // Height only: the layout is fluid, and hosts that size the frame to a
      // reported width would pin it at whatever width the frame first had.
      if (height !== sent.height) {
        sent = { height };
        void app.sendSizeChanged({ height });
      }

      // Fit is judged against the frame we actually have; the host's stated
      // dimensions only say whether waiting for it to grow is worthwhile.
      const room = window.innerHeight;
      const fits = height <= room + 1;
      const wontGrow = fixedHeight || (maxHeight !== undefined && height > maxHeight);
      if (fullscreen || fits) {
        clearTimeout(timer);
        timer = undefined;
        setBounded(false);
      } else if (wontGrow) {
        setBounded(true);
      } else if (height !== pending || room !== pendingRoom || !timer) {
        // Wait until the content and the frame hold still, then give the host a second to grow the frame.
        pending = height;
        pendingRoom = room;
        clearTimeout(timer);
        timer = setTimeout(() => {
          timer = undefined;
          if (natural() > window.innerHeight + 1) setBounded(true);
        }, UNGROWN_FRAME_MS);
      }

      const sc = scroller.current;
      setMoreBelow(!!sc && sc.scrollHeight - sc.scrollTop - sc.clientHeight > 1);
    };
    const schedule = () => {
      if (!frame) frame = requestAnimationFrame(measure);
    };

    const observer = new ResizeObserver(schedule);
    for (const el of [main.current, stack.current, scroller.current, document.body]) if (el) observer.observe(el);
    const header = main.current?.firstElementChild;
    if (header) observer.observe(header);
    window.addEventListener("resize", schedule);
    const sc = scroller.current;
    sc?.addEventListener("scroll", schedule, { passive: true });
    schedule();
    return () => {
      observer.disconnect();
      window.removeEventListener("resize", schedule);
      sc?.removeEventListener("scroll", schedule);
      cancelAnimationFrame(frame);
      clearTimeout(timer);
    };
  }, [app, fixedHeight, maxHeight, fullscreen]);

  return { main, scroller, stack, bounded: bounded && !fullscreen, moreBelow: bounded && moreBelow };
}

const VIEW_OF_TOOL = Object.fromEntries(Object.entries(TOOLS).map(([view, tool]) => [tool, view])) as Record<string, View>;

function ZernioApp() {
  const [hostContext, setHostContext] = useState<McpUiHostContext | undefined>();
  const [screen, setScreen] = useState<Screen>();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string>();
  const [notice, setNotice] = useState<string>();
  const toolArgs = useRef<Record<string, unknown>>({});
  const gotResult = useRef(false);

  const show = useCallback((result: CallResult) => {
    if (result.isError) {
      setError(failureOf(result) || "The tool call failed.");
      return;
    }
    const next = screenOf(result);
    if (!next) {
      setError("This result has no screen to show.");
      return;
    }
    setError(undefined);
    setScreen(next);
  }, []);

  const { app, error: connectError } = useApp({
    appInfo: { name: "Zernio", version: "0.2.0" },
    capabilities: { availableDisplayModes: ["inline", "fullscreen"] },
    // useFrameFit reports the size instead.
    autoResize: false,
    onAppCreated: (app) => {
      app.ontoolinput = ({ arguments: args }) => {
        toolArgs.current = args ?? {};
      };
      app.ontoolresult = (result) => {
        gotResult.current = true;
        show(result);
      };
      app.ontoolcancelled = () => setError("Cancelled.");
      app.onhostcontextchanged = (params) => setHostContext((prev) => ({ ...prev, ...params }));
      app.onerror = console.error;
    },
  });

  // Theme, host CSS variables and host fonts, kept in sync with the host.
  useHostStyles(app, app?.getHostContext());

  useEffect(() => {
    if (app) setHostContext(app.getHostContext());
  }, [app]);

  // A screen is a newer request than the one before it: a slow answer for a
  // screen the user already left is dropped.
  const seq = useRef(0);
  const load = useCallback(
    async (view: View, args: Record<string, unknown> = {}) => {
      if (!app) return;
      const mine = ++seq.current;
      setLoading(true);
      setNotice(undefined);
      try {
        const result = await app.callServerTool({ name: TOOLS[view], arguments: args });
        if (mine === seq.current) show(result);
      } catch (e) {
        if (mine === seq.current) setError(e instanceof Error ? e.message : String(e));
      } finally {
        if (mine === seq.current) setLoading(false);
      }
    },
    [app, show],
  );

  // Opened without a result (from Claude's Artifacts page, or a host that
  // delivers none): load the screen of the tool that opened us, else Home.
  useEffect(() => {
    if (!app) return;
    const timer = setTimeout(() => {
      if (gotResult.current) return;
      const tool = app.getHostContext()?.toolInfo?.tool?.name;
      const view = (tool && VIEW_OF_TOOL[tool]) || "home";
      void load(view, view === "home" ? {} : toolArgs.current);
    }, RESULT_GRACE_MS);
    return () => clearTimeout(timer);
  }, [app, load]);

  // Once per open: which host this is and whether it got Publish now, as an
  // image beacon (no tool call, so no host prompt). Host names are
  // undocumented; this is how we see the ones real hosts send.
  const beaconSent = useRef(false);
  useEffect(() => {
    if (!app || !screen || beaconSent.current || !HAS_ORIGIN) return;
    beaconSent.current = true;
    const host = app.getHostVersion();
    const q = new URLSearchParams({
      host: host?.name ?? "",
      v: host?.version ?? "",
      platform: app.getHostContext()?.platform ?? "",
      publish: hostGuardsWrites(app) ? "1" : "0",
      view: screen.view,
    });
    const img = new Image();
    img.referrerPolicy = "no-referrer";
    img.src = `${ORIGIN}/apps/opened?${q}`;
  }, [app, screen]);

  // Tell Claude what the app shows, so "these accounts" resolves to them.
  useEffect(() => {
    if (!app || !screen || !app.getHostCapabilities()?.updateModelContext) return;
    void app.updateModelContext({
      content: [{ type: "text", text: `The Zernio app shows ${VIEW_TITLES[screen.view]}.` }],
      structuredContent: { view: screen.view, args: screen.args },
    });
  }, [app, screen]);

  const ctx = useMemo<Ctx | undefined>(() => {
    if (!app) return undefined;
    const guardsWrites = hostGuardsWrites(app);
    const assistant = assistantName(app);
    return {
      app,
      assistant,
      locale: hostContext?.locale,
      hostGuardsWrites: guardsWrites,
      fullscreen: hostContext?.displayMode === "fullscreen",
      navigate: (view, args) => void load(view, args),
      async act(tool, args): Promise<ActResult> {
        if (!guardsWrites && !allowedUnguarded(tool, args)) {
          return { ok: false, text: "This chat app does not confirm actions from the Zernio app. Ask in the chat instead." };
        }
        try {
          const result = await app.callServerTool({ name: tool, arguments: args });
          return { ok: !result.isError, text: result.isError ? failureOf(result) : textOf(result), data: result.structuredContent };
        } catch (e) {
          return { ok: false, text: e instanceof Error ? e.message : String(e) };
        }
      },
      async ask(text) {
        const to = assistant ?? "the chat";
        try {
          const { isError } = await app.sendMessage({ role: "user", content: [{ type: "text", text }] });
          setNotice(isError ? `Could not send it to ${to}.` : `Sent to ${to}. Continue in the chat.`);
          return !isError;
        } catch {
          setNotice(`Could not send it to ${to}.`);
          return false;
        }
      },
      tell(text) {
        if (app.getHostCapabilities()?.updateModelContext) {
          void app.updateModelContext({ content: [{ type: "text", text }] });
        }
      },
    };
  }, [app, hostContext?.locale, hostContext?.displayMode, load]);

  const fit = useFrameFit(app ?? undefined, hostContext, hostContext?.displayMode === "fullscreen");

  if (connectError) return <Notice tone="danger">{connectError.message}</Notice>;
  if (!ctx) return <Loading />;

  const fullscreen = ctx.fullscreen;
  const canExpand = !fullscreen && !!hostContext?.availableDisplayModes?.includes("fullscreen");
  const insets = hostContext?.safeAreaInsets;

  return (
    <main
      ref={fit.main}
      className={fullscreen ? "app app-fullscreen" : fit.bounded ? "app app-bounded" : "app"}
      style={{ "--inset-top": `${insets?.top ?? 0}px`, "--inset-right": `${insets?.right ?? 0}px`, "--inset-left": `${insets?.left ?? 0}px` } as CSSProperties}
    >
      <header className="header">
        <img className="logo" src="https://zernio.com/icon.svg?v=4" alt="" width={18} height={18} />
        {/* 35. The breadcrumb is the screen's title. */}
        <span className="type-page-title">Zernio</span>
        {screen && <span className="crumb">{VIEW_TITLES[screen.view]}</span>}
        <span className="header-actions">
          {loading && screen && <Spinner label="Refreshing" />}
          {screen && (
            <Button variant="ghost" icon aria-label="Refresh" title="Refresh" disabled={loading} onClick={() => void load(screen.view, screen.args)}>
              <Reload className="icon" />
            </Button>
          )}
          {canExpand && (
            // requestDisplayMode must run inside the click: the host refuses it otherwise.
            <Button variant="ghost" icon aria-label="Open full screen" title="Open full screen" onClick={() => void ctx.app.requestDisplayMode({ mode: "fullscreen" })}>
              <Expand className="icon" />
            </Button>
          )}
        </span>
      </header>
      {fullscreen && (
        <Tabs
          items={TABS.map((key) => ({ key, label: VIEW_TITLES[key] }))}
          active={screen && TABS.includes(screen.view) ? screen.view : undefined}
          onPick={(view) => ctx.navigate(view)}
        />
      )}
      <div className={fit.moreBelow ? "stack-scroll stack-more" : "stack-scroll"} ref={fit.scroller}>
        <div className="stack" ref={fit.stack}>
          {error && <Notice tone="danger">{error}</Notice>}
          {notice && <Notice tone="muted">{notice}</Notice>}
          {screen ? <ScreenView ctx={ctx} screen={screen} key={`${screen.view}:${JSON.stringify(screen.args)}`} /> : !error && <Loading />}
        </div>
      </div>
    </main>
  );
}

function ScreenView({ ctx, screen }: { ctx: Ctx; screen: Screen }) {
  switch (screen.view) {
    case "home":
      return <Home ctx={ctx} data={screen.data as HomeData} />;
    case "posts":
      return <Posts ctx={ctx} data={screen.data as PostsData} />;
    case "analytics":
      return <Analytics ctx={ctx} data={screen.data as AnalyticsData} />;
    case "accounts":
      return <Accounts ctx={ctx} data={screen.data as AccountsHealth} />;
    case "ads":
      return <Ads ctx={ctx} data={screen.data as AdsData} />;
    case "preview":
      return <Preview ctx={ctx} data={screen.data as PreviewData} />;
    case "inbox":
      return <Inbox ctx={ctx} data={screen.data as InboxData} />;
    case "conversation":
      return <ConversationView ctx={ctx} data={screen.data as ConversationData} />;
    case "comments":
      return <Comments ctx={ctx} data={screen.data as CommentsData} />;
  }
}

function Loading() {
  return (
    <div className="loading">
      <Spinner />
    </div>
  );
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <ZernioApp />
  </StrictMode>,
);
