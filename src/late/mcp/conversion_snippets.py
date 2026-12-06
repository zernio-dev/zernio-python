"""Install snippets for Zernio conversions, one per stack an assistant installs into."""

from __future__ import annotations

from typing import Any, Literal

Stack = Literal["site_tag", "node", "python", "lovable"]
SITE_STACKS: frozenset[str] = frozenset({"site_tag", "lovable"})

SETUP_DOCS_URL = "https://docs.zernio.com/products/conversions-api/ai-assistant"

# Lets a page call zernio() before the async tag has loaded; the tag drains the queue.
QUEUE_LINE = (
    "<script>if (typeof window.zernio !== 'function') window.zernio = function () "
    "{ (window.zernio.q = window.zernio.q || []).push(arguments); };</script>"
)


_INSTALLERS = {"googletagmanager": "its Google Tag Manager container"}

_BROWSER_TRACK = [
    "```js",
    "zernio('track', 'Purchase', { eventId: 'order_' + order.id, value: order.total, currency: order.currency });",
    "```",
    "",
    "Use the same eventId in the server-side track() call for this conversion, so ad platforms count it once.",
    "Purchase, Lead, CompleteRegistration, Subscribe, StartTrial, SubmitApplication, Schedule and Contact are "
    "forwarded as conversions, plus the site's own events marked as conversions; funnel steps (ViewContent, "
    "AddToCart, InitiateCheckout...) go only to destinations that optimise on them.",
]


def site_tag_snippet(site: dict[str, Any]) -> str:
    install = site.get("install") or {}
    method = install.get("method") or "snippet"
    if method != "snippet":
        installer = _INSTALLERS.get(method, f"its {method} store app")
        return "\n".join(
            [
                f"{_domain(site)} gets the Zernio tag from {installer}. Do not paste the tag again.",
                "To send a conversion the store does not report, add this line inside <head> so a call made "
                "before the tag loads is kept:",
                "",
                "```html",
                QUEUE_LINE,
                "```",
                "",
                "Then call this in the browser right after the conversion:",
                "",
                *_BROWSER_TRACK,
            ]
        )
    return "\n".join(
        [
            f"Site tag for {_domain(site)}. Paste both lines inside <head> on every page:",
            "",
            "```html",
            QUEUE_LINE,
            install["snippet"],
            "```",
            "",
            "Then, in the browser right after the conversion, send it with your own id for it:",
            "",
            *_BROWSER_TRACK,
        ]
    )


def node_snippet(profile_id: str) -> str:
    return "\n".join(
        [
            "Server side, Node.js (`npm install @zernio/node`, 0.2.1904 or later). The client reads ZERNIO_API_KEY from the environment:",
            "",
            "```typescript",
            "import Zernio from '@zernio/node';",
            "",
            "const zernio = new Zernio();",
            "",
            "// After the conversion is confirmed (order paid, lead saved), with the eventId the site tag used:",
            "await zernio.track('Purchase', {",
            f"  profileId: '{profile_id}',",
            "  eventId: `order_${order.id}`,",
            "  value: order.total,",
            "  currency: order.currency,",
            "  user: { email: customer.email, ip: req.ip, userAgent: req.headers['user-agent'] },",
            "});",
            "```",
            "",
            "Send email and phone in plain text: Zernio hashes them per platform and refuses pre-hashed values.",
        ]
    )


def python_snippet(profile_id: str) -> str:
    return "\n".join(
        [
            "Server side, Python (`pip install zernio-sdk`, 1.4.2167 or later). The client reads ZERNIO_API_KEY from the environment:",
            "",
            "```python",
            "from zernio import Zernio",
            "",
            "zernio = Zernio()",
            "",
            "# After the conversion is confirmed (order paid, lead saved), with the eventId the site tag used:",
            "zernio.track(",
            '    "Purchase",',
            f'    profile_id="{profile_id}",',
            '    event_id=f"order_{order.id}",',
            "    value=float(order.total),",
            "    currency=order.currency,",
            '    user={"email": customer.email, "ip": client_ip, "user_agent": user_agent},',
            ")",
            "```",
            "",
            "Send email and phone in plain text: Zernio hashes them per platform and refuses pre-hashed values.",
        ]
    )


# Workaround: a copy of lovablePrompt in the Zernio dashboard (components/ads/plan-platform-install.ts),
# until the API returns the prompt with the site. Keep both worded the same.
def lovable_prompt(site: dict[str, Any]) -> str:
    return "\n".join(
        [
            "Add Zernio conversion tracking to this app.",
            "",
            "In index.html, inside <head>, add this script tag exactly as written:",
            site["install"]["snippet"],
            "",
            'After a user signs up, call window.zernio?.("track", "CompleteRegistration", { eventId: "signup_" + user.id }) and window.zernio?.("identify", { email: user.email, externalId: user.id }).',
            'After a payment succeeds, call window.zernio?.("track", "Purchase", { eventId: "order_" + order.id, value: order.total, currency: order.currency }), with value in currency units, not cents.',
            'After a lead form or booking is submitted, call window.zernio?.("track", "Lead", { eventId: "lead_" + lead.id }).',
            "Declare window.zernio as an optional function in a global .d.ts so TypeScript accepts these calls.",
            "",
            "If the app uses Supabase and stores orders, also confirm each purchase from the backend so it still counts when the browser blocks the tag:",
            f'create a Supabase Edge Function "zernio-order" that receives the orders table\'s Insert webhook and sends POST https://zernio.com/api/v1/events with profileId "{site["profileId"]}" and the same eventId "order_" + order.id, reading ZERNIO_API_KEY from Supabase secrets.',
            "The function must reject any request whose x-webhook-secret header does not equal the ZERNIO_WEBHOOK_SECRET secret, and the webhook must send that header.",
            "Follow https://docs.zernio.com/products/server-side-tracking/supabase-lovable for the function code, and tell me which secrets to set.",
            "",
            "Use the values above. Do not invent another tag, site id or domain.",
        ]
    )


# HighLevel's shared funnel host serves HighLevel's own pages, never the customer's (Zernio's pickOwnDomain).
_HIGHLEVEL_SITES_HOST = "sites.leadconnectorhq.com"


def _domain(site: dict[str, Any]) -> str:
    domains = site.get("domains") or []
    own = next((domain for domain in domains if domain != _HIGHLEVEL_SITES_HOST), None)
    return own or (domains[0] if domains else site.get("name") or site["id"])


def site_label(site: dict[str, Any]) -> str:
    return f"{_domain(site)} (site_id: {site['id']})"
