"""Install snippets for Zernio conversions, one per stack an assistant installs into."""

from __future__ import annotations

from typing import Any, Literal

Stack = Literal["site_tag", "node", "python", "lovable"]
SITE_STACKS: frozenset[str] = frozenset({"site_tag", "lovable"})

SETUP_DOCS_URL = "https://docs.zernio.com/products/conversions-api/ai-assistant"
EVENTS_URL = "https://zernio.com/api/v1/events"

# Meta, TikTok and Reddit mark an event as a test only when it carries a code, so
# one is always sent, as the dashboard's Send test event does.
PLACEHOLDER_TEST_CODE = "ZERNIO_TEST"
TEST_EVENT_EMAIL = "test@zernio.com"
# Meta refuses a website event without client_user_agent; the dashboard sends the browser's.
TEST_EVENT_USER_AGENT = "Mozilla/5.0 (compatible; ZernioMCP/1.0; +https://zernio.com)"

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
    "Only Purchase, Lead and CompleteRegistration are forwarded as conversions.",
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


def test_event_call(profile_id: str, event_name: str = "Purchase") -> str:
    """The exact conversions_send_test_event call an agent makes to finish the setup."""
    return f'conversions_send_test_event(profile_id="{profile_id}", event_name="{event_name}")'


def test_event_next_step(profile_id: str, event_name: str = "Purchase") -> str:
    """The line that ends an install answer: the test event is the setup's required last step."""
    return (
        f"NEXT STEP (required, the last step of the setup): {test_event_call(profile_id, event_name)}. "
        "The setup is verified once every destination reports sent in test mode or no test mode. No test code is needed."
    )


def test_curl(profile_id: str, source_url: str = "") -> str:
    """A curl that sends one test conversion with the test flag, so the install is checked without running the app."""
    source = f'"sourceUrl":"{source_url}",' if source_url else ""
    stamp = "'\"$(date +%s)\"'"
    unique = "'\"$(date +%s)$$\"'"
    body = (
        f'{{"profileId":"{profile_id}","testCode":"{PLACEHOLDER_TEST_CODE}","mode":"sync",'
        f'"events":[{{"eventName":"Purchase","eventTime":{stamp},"eventId":"zernio_test_{unique}",'
        f'"actionSource":"web",{source}"user":{{"email":"{TEST_EVENT_EMAIL}","userAgent":"{TEST_EVENT_USER_AGENT}"}}}}]}}'
    )
    return "\n".join(
        [
            "Check the API key, forwarding rules and destinations without running the app: this sends one "
            "Purchase in test mode (testCode), which is not stored and records no real conversion. "
            "Set ZERNIO_API_KEY in the shell first (POSIX shell; on Windows use Git Bash or WSL):",
            "",
            "```bash",
            f"curl -sS {EVENTS_URL} \\",
            '  -H "Authorization: Bearer $ZERNIO_API_KEY" \\',
            '  -H "Content-Type: application/json" \\',
            f"  -d '{body}'",
            "```",
            "",
            'A destination that took the event shows "eventsSent": 1 under "destinations"; one with no test mode '
            "lists it under skipped, and a failure names the platform's reason.",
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


def _domain(site: dict[str, Any]) -> str:
    domains = site.get("domains") or []
    return domains[0] if domains else site.get("name") or site["id"]


def site_label(site: dict[str, Any]) -> str:
    return f"{_domain(site)} (site_id: {site['id']})"
