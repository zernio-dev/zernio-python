"""Contract tests for the conversions setup tools.

respx mocks only the HTTP boundary; the tools run against the real Late client
through the in-memory FastMCP client.
"""

from __future__ import annotations

import json

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp.conversion_snippets import QUEUE_LINE
from late.mcp.server import mcp

API = "https://zernio.com/api/v1"
SNIPPET = '<script async src="https://edge.zernio-edge.com/z.js?s=zs_abc"></script>'

LIVE_SITE = {
    "id": "site_1",
    "profileId": "prof_1",
    "name": "brand.com",
    "domains": ["brand.com"],
    "status": "active",
    "install": {"method": "snippet", "snippet": SNIPPET},
    "setup": {"status": "failed"},
    "checks": [
        {"key": "script", "status": "passed"},
        {
            "key": "metaads:act_1:px_1",
            "status": "failed",
            "detail": "Reconnect the Meta account.",
        },
    ],
}
NEW_SITE = {
    **LIVE_SITE,
    "id": "site_2",
    "domains": ["shop.brand.com"],
    "setup": {"status": "pending"},
    "checks": [{"key": "script", "status": "pending"}],
}
RULE = {
    "id": "rule_1",
    "accountId": "acc_1",
    "destinationId": "px_1",
    "eventNames": ["Purchase"],
    "sources": None,
}


@pytest.fixture(autouse=True)
def _api_key(monkeypatch):
    monkeypatch.setenv("ZERNIO_API_KEY", "sk_test")


async def _call(name: str, **args) -> str:
    async with Client(mcp) as client:
        result = await client.call_tool(name, args, raise_on_error=False)
    return result.content[0].text


def _mock_sites(*sites: dict) -> respx.Route:
    return respx.get(f"{API}/tracking-sites").mock(
        return_value=httpx.Response(
            200, json={"sites": list(sites), "pagination": {"nextCursor": None}}
        )
    )


@respx.mock
async def test_setup_shows_the_live_tag_the_failed_check_and_each_rule():
    sites = _mock_sites(LIVE_SITE)
    respx.get(f"{API}/events/forwarding-rules").mock(
        return_value=httpx.Response(200, json={"forwardingRules": [RULE]})
    )

    out = await _call("conversions_get_setup", profile_id="prof_1")

    assert sites.calls.last.request.url.params["profileId"] == "prof_1"
    assert "brand.com (site_id: site_1): tag live, setup failed" in out
    assert "check metaads:act_1:px_1 failed: Reconnect the Meta account." in out
    assert (
        "account acc_1 -> destination px_1 (Purchase; every source; rule_id: rule_1)"
        in out
    )
    assert out.splitlines()[-1] == (
        'NEXT STEP (required, the last step of the setup): conversions_send_test_event(profile_id="prof_1", '
        'event_name="Purchase"). The setup is verified once every destination reports sent in test mode '
        "or no test mode. No test code is needed."
    )


@respx.mock
async def test_setup_without_a_site_says_to_create_one():
    _mock_sites()
    respx.get(f"{API}/events/forwarding-rules").mock(
        return_value=httpx.Response(200, json={"forwardingRules": []})
    )

    out = await _call("conversions_get_setup", profile_id="prof_1")

    last = out.splitlines()[-1]
    assert last.startswith(
        'NEXT STEP: no tracking site yet. Call conversions_create_tracking_site(profileId="prof_1"'
    )
    assert 'conversions_get_install_snippet(stack="site_tag", profile_id="prof_1")' in last
    assert last.endswith(
        'then finish with conversions_send_test_event(profile_id="prof_1", event_name="Purchase") '
        "(required: it verifies delivery to each destination)."
    )


@respx.mock
async def test_setup_with_a_tag_not_seen_yet_says_to_install_it():
    _mock_sites(NEW_SITE)
    respx.get(f"{API}/events/forwarding-rules").mock(
        return_value=httpx.Response(200, json={"forwardingRules": [RULE]})
    )

    out = await _call("conversions_get_setup", profile_id="prof_1")

    assert "tag not seen yet" in out
    last = out.splitlines()[-1]
    assert last.startswith(
        "NEXT STEP: install the tag on shop.brand.com (site_id: site_2). Call "
        'conversions_get_install_snippet(stack="site_tag", site_id="site_2"), paste it, open the site once'
    )
    assert 'then finish with conversions_send_test_event(profile_id="prof_1", event_name="Purchase")' in last


@respx.mock
async def test_setup_prefills_an_event_name_the_rules_take():
    _mock_sites(LIVE_SITE)
    respx.get(f"{API}/events/forwarding-rules").mock(
        return_value=httpx.Response(
            200, json={"forwardingRules": [{**RULE, "eventNames": ["Lead"]}]}
        )
    )

    out = await _call("conversions_get_setup", profile_id="prof_1")

    assert 'conversions_send_test_event(profile_id="prof_1", event_name="Lead")' in out.splitlines()[-1]


@respx.mock
async def test_test_event_sends_the_dashboard_request_and_reports_each_destination():
    _mock_sites(LIVE_SITE)
    send = respx.post(f"{API}/events").mock(
        return_value=httpx.Response(
            200,
            json={
                "destinations": [
                    {
                        "accountId": "acc_1",
                        "destinationId": "px_1",
                        "platform": "metaads",
                        "eventsSent": 1,
                        "failures": [],
                    },
                    {
                        "accountId": "acc_2",
                        "destinationId": "ca_1",
                        "platform": "googleads",
                        "eventsSent": 0,
                        "failures": [],
                        "skipped": [
                            {"eventIndex": 0, "message": "No test mode", "code": "TEST_MODE_UNSUPPORTED"}
                        ],
                    },
                    {
                        "accountId": "acc_3",
                        "destinationId": "tt_1",
                        "platform": "tiktokads",
                        "eventsSent": 0,
                        "failures": [{"message": "Invalid pixel", "code": 40001}],
                    },
                    {
                        "accountId": "acc_4",
                        "destinationId": "li_1",
                        "platform": "linkedinads",
                        "eventsSent": 0,
                        "failures": [],
                    },
                ]
            },
        )
    )

    out = await _call(
        "conversions_send_test_event", profile_id="prof_1", value=80, currency="eur"
    )

    body = json.loads(send.calls.last.request.content)
    event = body["events"][0]
    assert body["profileId"] == "prof_1"
    assert body["testCode"] == "ZERNIO_TEST"
    assert body["mode"] == "sync"
    assert event["eventName"] == "Purchase"
    assert event["eventId"].startswith("zernio_test_")
    assert event["user"]["email"] == "test@zernio.com"
    assert event["user"]["externalId"] == event["eventId"]
    assert event["user"]["userAgent"]
    assert event["sourceUrl"] == "https://brand.com/"
    assert (event["value"], event["currency"]) == (80, "EUR")
    assert "metaads px_1 (account acc_1): sent in test mode" in out
    assert (
        "googleads ca_1 (account acc_2): not sent: this platform has no test mode"
        in out
    )
    assert "tiktokads tt_1 (account acc_3): refused: Invalid pixel" in out
    assert (
        "linkedinads li_1 (account acc_4): not sent: its forwarding rule does not take this Purchase event"
        in out
    )
    summary = out.splitlines()[-1]
    assert summary.startswith(
        "Delivery verified by Zernio: 1 of 4 destinations accepted the test event"
    )
    assert "Fix the reasons above for the others" in summary
    assert "default test code (ZERNIO_TEST)" in summary
    assert "Meta Events Manager > your dataset > Test events" in summary
    assert "send again with test_code set to that code" in summary


@respx.mock
async def test_test_event_with_the_meta_code_needs_no_events_manager_hint():
    _mock_sites(LIVE_SITE)
    respx.post(f"{API}/events").mock(
        return_value=httpx.Response(
            200,
            json={
                "destinations": [
                    {"accountId": "acc_1", "destinationId": "px_1", "platform": "metaads", "eventsSent": 1, "failures": []}
                ]
            },
        )
    )

    out = await _call("conversions_send_test_event", profile_id="prof_1", test_code="TEST123")

    assert out.splitlines()[-1] == (
        "Delivery verified by Zernio: 1 of 1 destination accepted the test event "
        "(the outcomes above are each platform's own answer)."
    )


@respx.mock
async def test_test_event_says_when_no_destination_took_it():
    _mock_sites(LIVE_SITE)
    respx.post(f"{API}/events").mock(
        return_value=httpx.Response(
            200,
            json={
                "destinations": [
                    {
                        "accountId": "acc_3",
                        "destinationId": "tt_1",
                        "platform": "tiktokads",
                        "eventsSent": 0,
                        "failures": [{"message": "Invalid pixel", "code": 40001}],
                    }
                ]
            },
        )
    )

    out = await _call("conversions_send_test_event", profile_id="prof_1")

    assert out.splitlines()[-1] == (
        "Delivery: none of the 1 destination took the test event. Fix the reasons above, then send it again."
    )


@respx.mock
async def test_test_event_to_platforms_without_a_test_mode_needs_no_fix():
    _mock_sites(LIVE_SITE)
    respx.post(f"{API}/events").mock(
        return_value=httpx.Response(
            200,
            json={
                "destinations": [
                    {
                        "accountId": "acc_2",
                        "destinationId": "ca_1",
                        "platform": "googleads",
                        "eventsSent": 0,
                        "failures": [],
                        "skipped": [{"eventIndex": 0, "code": "TEST_MODE_UNSUPPORTED", "message": "No test mode"}],
                    }
                ]
            },
        )
    )

    out = await _call("conversions_send_test_event", profile_id="prof_1")

    assert "googleads ca_1 (account acc_2): not sent: this platform has no test mode" in out
    assert out.splitlines()[-1].startswith("Nothing to fix: none of the 1 destination has a test mode")


@respx.mock
async def test_test_event_forwards_the_meta_test_code_and_explains_no_destination():
    sites = _mock_sites(LIVE_SITE)
    send = respx.post(f"{API}/events").mock(
        return_value=httpx.Response(200, json={"destinations": []})
    )

    out = await _call(
        "conversions_send_test_event",
        profile_id="prof_1",
        event_name="Lead",
        test_code="TEST123",
        source_url="https://brand.com/thanks",
    )

    body = json.loads(send.calls.last.request.content)
    assert body["testCode"] == "TEST123"
    assert body["events"][0]["sourceUrl"] == "https://brand.com/thanks"
    assert "value" not in body["events"][0]
    assert not sites.called
    assert out.startswith("No destination took the test event")


@respx.mock
async def test_site_tag_snippet_has_the_queue_line_the_site_tag_and_a_shared_event_id():
    _mock_sites(LIVE_SITE)

    out = await _call(
        "conversions_get_install_snippet", stack="site_tag", profile_id="prof_1"
    )

    assert QUEUE_LINE in out
    assert SNIPPET in out
    assert "zernio('track', 'Purchase', { eventId: 'order_' + order.id" in out
    assert "open the site once" in out.splitlines()[-2]
    assert out.splitlines()[-1].startswith(
        "NEXT STEP (required, the last step of the setup): "
        'conversions_send_test_event(profile_id="prof_1", event_name="Purchase").'
    )


@respx.mock
async def test_a_profile_with_several_sites_asks_for_the_site_id():
    _mock_sites(LIVE_SITE, NEW_SITE)

    out = await _call(
        "conversions_get_install_snippet", stack="lovable", profile_id="prof_1"
    )

    assert "Pass site_id and retry" in out
    assert "shop.brand.com (site_id: site_2)" in out


@respx.mock
async def test_lovable_prompt_carries_the_site_tag_and_the_profile_id():
    respx.get(f"{API}/tracking-sites/site_1").mock(
        return_value=httpx.Response(200, json={"site": LIVE_SITE})
    )

    out = await _call(
        "conversions_get_install_snippet", stack="lovable", site_id="site_1"
    )

    assert out.startswith("Add Zernio conversion tracking to this app.")
    assert SNIPPET in out
    assert 'profileId "prof_1"' in out
    prompt, agent_note = out.split("\n---\n")
    assert "NEXT STEP" not in prompt
    assert agent_note.splitlines()[-1].startswith(
        'NEXT STEP (required, the last step of the setup): conversions_send_test_event(profile_id="prof_1"'
    )


@pytest.mark.parametrize(
    ("stack", "expected"),
    [
        (
            "node",
            [
                "import Zernio from '@zernio/node';",
                "await zernio.track('Purchase', {",
                "profileId: '66a1f0c2a4b9d3e8f1a2b3c4'",
            ],
        ),
        (
            "python",
            ["from zernio import Zernio", "zernio.track(", 'profile_id="66a1f0c2a4b9d3e8f1a2b3c4"'],
        ),
    ],
)
async def test_server_snippets_need_no_api_call(stack, expected):
    with respx.mock(assert_all_called=False) as router:
        out = await _call(
            "conversions_get_install_snippet", stack=stack, profile_id="66a1f0c2a4b9d3e8f1a2b3c4"
        )

    assert not router.calls
    for line in expected:
        assert line in out
    assert "curl -sS https://zernio.com/api/v1/events" in out
    assert '-H "Authorization: Bearer $ZERNIO_API_KEY"' in out
    body = _curl_body(out)
    assert (body["profileId"], body["testCode"], body["mode"]) == ("66a1f0c2a4b9d3e8f1a2b3c4", "ZERNIO_TEST", "sync")
    assert body["events"][0]["eventName"] == "Purchase"
    assert "sourceUrl" not in body["events"][0]
    assert out.splitlines()[-1].startswith(
        "NEXT STEP (required, the last step of the setup): "
        'conversions_send_test_event(profile_id="66a1f0c2a4b9d3e8f1a2b3c4"'
    )


async def test_a_server_snippet_refuses_a_made_up_profile_id():
    out = await _call("conversions_get_install_snippet", stack="node", profile_id="prof_1'; rm -rf /")

    assert out.startswith("\u274c profile_id")
    assert "curl" not in out


def _curl_body(out: str) -> dict:
    """The curl's -d body as the shell sends it, with $(date +%s) filled in."""
    line = next(x for x in out.splitlines() if x.startswith("  -d '"))
    shell_quoted = line.removeprefix("  -d '").removesuffix("'")
    filled = shell_quoted.replace("'\"$(date +%s)$$\"'", "176530000042").replace("'\"$(date +%s)\"'", "1765300000")
    return json.loads(filled)


@respx.mock
async def test_a_server_snippet_for_a_site_tests_from_its_home_page():
    respx.get(f"{API}/tracking-sites/site_1").mock(
        return_value=httpx.Response(200, json={"site": LIVE_SITE})
    )

    out = await _call("conversions_get_install_snippet", stack="node", site_id="site_1")

    assert _curl_body(out)["events"][0]["sourceUrl"] == "https://brand.com/"


async def test_a_server_snippet_without_a_profile_asks_for_one():
    out = await _call("conversions_get_install_snippet", stack="node")

    assert "Pass profile_id" in out


@respx.mock
async def test_a_store_installed_site_is_not_told_to_paste_the_tag_again():
    _mock_sites(
        {
            **LIVE_SITE,
            "install": {
                "method": "shopify",
                "snippet": SNIPPET,
                "storeAccountId": "acc_9",
            },
        }
    )

    out = await _call(
        "conversions_get_install_snippet", stack="site_tag", profile_id="prof_1"
    )

    assert "from its shopify store app. Do not paste the tag again." in out
    assert SNIPPET not in out
    assert QUEUE_LINE in out
    assert "zernio('track', 'Purchase'" in out
