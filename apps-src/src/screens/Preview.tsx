/**
 * Post preview: the post as it will go out, the account each platform reaches,
 * validation, and Publish now (two steps) or Save as draft.
 *
 * Publish now shows only in hosts that make the user approve the app's tool
 * calls (ctx.hostGuardsWrites). In other chat hosts a click could publish without
 * any approval, so there the app saves drafts only and points to the chat.
 */
import { Image } from "pixelarticons/react/Image.js";
import { Video } from "pixelarticons/react/Video.js";
import { useState } from "react";
import { PUBLISH_TOOL } from "../actions";
import { platformName, type PreviewData } from "../api";
import { Button, Notice, PlatformTile, Row, Rows, Section, StatusPill } from "../ui";
import { askLabel, type Ctx } from "./context";

type Outcome = { ok: boolean; text: string };

/** Where a user connects social accounts; the server's no-account message points here too. */
const CONNECT_URL = "https://zernio.com/dashboard/connections";

/** The server's "No <platform> account connected / in profile" message, as opposed to an ambiguous pick. */
function notConnected(error: string): boolean {
  return /^No \S+ account (connected|in profile)/.test(error);
}

/** The confirm button names where the post goes, so a short frame never hides it. */
function publishLabel(targets: PreviewData["targets"]): string {
  const names = [...new Set(targets.map((t) => platformName(t.platform)))];
  if (names.length === 0 || names.length > 3) return `Publish to ${targets.length} ${targets.length === 1 ? "platform" : "platforms"} now`;
  const list = names.length === 1 ? names[0] : `${names.slice(0, -1).join(", ")} and ${names[names.length - 1]}`;
  return `Publish to ${list} now`;
}

export function Preview({ ctx, data }: { ctx: Ctx; data: PreviewData }) {
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState<"publish" | "draft" | null>(null);
  const [outcome, setOutcome] = useState<Outcome>();
  const errors = data.validation?.errors ?? [];
  const warnings = data.validation?.warnings ?? [];
  const unresolved = data.targets.filter((t) => t.error);
  const blocked = unresolved.length > 0 || data.validation?.valid === false;
  // Why Publish now is off, next to it.
  const unconnected = [...new Set(unresolved.filter((t) => t.error && notConnected(t.error)).map((t) => platformName(t.platform)))];
  const blockedHint = !blocked ? undefined
    : unconnected.length === unresolved.length && unconnected.length > 0 ? `Connect ${unconnected.join(" and ")} to publish.`
    : unresolved.length > 0 ? "Pick an account above to publish."
    : "Fix the errors above to publish.";
  const length = Array.from(data.content).length;

  const submit = async (mode: "publish" | "draft") => {
    setBusy(mode);
    setConfirming(false);
    const result = await ctx.act(PUBLISH_TOOL, { ...data.request, ...(mode === "publish" ? { publish_now: true } : { is_draft: true }) });
    // posts_cross_post reports account problems as text starting with ❌.
    const ok = result.ok && !result.text.trim().startsWith("❌");
    setOutcome({ ok, text: result.text });
    setBusy(null);
    ctx.tell(
      ok
        ? `From the Zernio app the user ${mode === "publish" ? "published" : "saved as a draft"} the previewed post. ${result.text}`
        : `Submitting the previewed post from the Zernio app failed. ${!result.ok && result.data ? JSON.stringify(result.data) : result.text}`,
    );
  };

  return (
    <>
      <Section title="Post" actions={<span className="row-secondary">{length} characters</span>}>
        <p className="post-body">{data.content}</p>
        {data.media.length > 0 && (
          <div className="media">
            {data.media.slice(0, 4).map((m, i) =>
              m.type === "image" ? (
                <img key={i} src={m.url} alt={`Attached image ${i + 1}`} loading="lazy" />
              ) : (
                <span key={i} className="media-tile" title={m.url}>
                  {m.type === "video" ? <Video className="icon" /> : <Image className="icon" />}
                </span>
              ),
            )}
          </div>
        )}
      </Section>

      <Section title="Goes out to" count={data.targets.length}>
        <Rows>
          {data.targets.map((t, i) => (
            <Row
              key={i}
              lead={<PlatformTile platform={t.platform} />}
              name={platformName(t.platform)}
              secondary={t.handle ? `@${t.handle}` : undefined}
              state={
                !t.error ? <StatusPill label="Ready" tone="success" />
                : notConnected(t.error) ? <StatusPill label="Not connected" tone="warning" reason={t.error} />
                : <StatusPill label="Pick an account" tone="danger" reason={t.error} />
              }
              fix={
                t.error && notConnected(t.error) ? (
                  <Button size="sm" onClick={() => void ctx.app.openLink({ url: CONNECT_URL })}>Connect</Button>
                ) : t.error ? (
                  <Button size="sm" onClick={() => void ctx.ask(`Preview this post again for ${platformName(t.platform)}: I'll tell you which account. ${t.error}`)}>
                    {askLabel(ctx)}
                  </Button>
                ) : undefined
              }
            />
          ))}
        </Rows>
      </Section>

      {errors.map((e, i) => <Notice key={`e${i}`} tone="danger">{e.platform ? `${platformName(e.platform)}: ` : ""}{e.error}</Notice>)}
      {warnings.map((w, i) => <Notice key={`w${i}`} tone="warning">{w.platform ? `${platformName(w.platform)}: ` : ""}{w.warning}</Notice>)}

      {outcome ? (
        <Notice tone={outcome.ok ? "success" : "danger"}>{outcome.text}</Notice>
      ) : (
        <div className="actions actions-sticky">
          {confirming ? (
            <>
              <Button variant="primary" disabled={!!busy} onClick={() => void submit("publish")}>
                {busy === "publish" ? "Publishing…" : publishLabel(data.targets)}
              </Button>
              <Button onClick={() => setConfirming(false)}>Cancel</Button>
            </>
          ) : ctx.hostGuardsWrites ? (
            <>
              <Button variant="primary" disabled={blocked || !!busy} onClick={() => setConfirming(true)}>Publish now</Button>
              <Button disabled={!!busy} onClick={() => void submit("draft")}>{busy === "draft" ? "Saving…" : "Save as draft"}</Button>
              {blockedHint && <span className="actions-hint">{blockedHint}</span>}
            </>
          ) : (
            <>
              <Button variant="primary" disabled={!!busy} onClick={() => void submit("draft")}>{busy === "draft" ? "Saving…" : "Save as draft"}</Button>
              <span className="actions-hint">To publish, ask in the chat.</span>
            </>
          )}
        </div>
      )}
    </>
  );
}
