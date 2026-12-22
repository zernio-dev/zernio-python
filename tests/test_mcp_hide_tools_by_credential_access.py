"""tools/list shows only the tools the credential's resource groups allow, API keys included.

The v2 verify answer's `access` (asked alongside the v1 verify, cached with it) names the groups refused to the credential (a restricted API
key's own, a connector's, and those turned off for the member who owns it,
merged by the API), the groups it may only read, whether it writes nothing,
and whether it is itself restricted (then admin-plane operations always 403).
Operations the API refuses to every OAuth token (x-api-key-only: the billing
plan and card operations) are hidden from OAuth callers. A verify answer
without these fields lists every tool, as before.
"""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path

import httpx
import pytest
import respx
from fastmcp import Client
from fastmcp.server.auth import AccessToken

from late.mcp import auth as mcp_auth
from late.mcp import token_access
from late.mcp.api_reads import api_reads, replaced_v1_reads
from late.mcp.auth import OAUTH_SCOPES, ZernioTokenVerifier
from late.mcp.chatgpt_server import chatgpt_mcp
from late.mcp.generated_tools import TOOL_GROUP_READS, TOOL_RESOURCE_GROUPS
from late.mcp.server import mcp
from late.mcp.v2 import execute
from late.mcp.v2 import server as v2_server
from late.mcp.v2.spec import index_spec, read_snapshot

pytestmark = pytest.mark.anyio

FULL = " ".join(OAUTH_SCOPES)


@pytest.fixture
def anyio_backend():
    return "asyncio"


def _verify_answer(**access) -> dict:
    """A v1 verify answer, with `access` as the v2 verify answer gives it (in tests only)."""
    answer = {"valid": True, "userId": "u1", "authType": "api_key", "scope": None}
    if access:
        answer["access"] = access
    return answer


@pytest.fixture
def caller(monkeypatch):
    """Sign the in-memory client in with the claims the v1 and v2 verify answers give."""

    def sign_in(answer: dict) -> None:
        response = httpx.Response(200, json={k: v for k, v in answer.items() if k != "access"})
        claims = {**mcp_auth._identity_in(response), **mcp_auth.access_claims(answer.get("access"))}
        token = AccessToken(token="t", client_id="zernio", scopes=[], claims=claims)
        monkeypatch.setattr(token_access, "get_access_token", lambda: token)

    return sign_in


async def _tools(server) -> dict:
    async with Client(server) as client:
        return {tool.name: tool for tool in await client.list_tools()}


async def _search_names(query: str) -> list[str]:
    async with Client(mcp) as client:
        result = await client.call_tool("search_tools", {"query": query})
    return re.findall(r"^### ([a-z0-9]+(?:_[a-z0-9]+)+)$", result.content[0].text, re.MULTILINE)


# ---------------------------------------------------------------------------
# The rule
# ---------------------------------------------------------------------------


def test_the_v2_access_becomes_claims():
    claims = mcp_auth.access_claims(
        {
            "disabledResourceGroups": ["messages", "ads"],
            "readOnlyResourceGroups": ["accounts"],
            "readOnly": False,
            "restricted": True,
        }
    )
    assert claims == {
        "disabled_groups": "messages ads",
        "read_only_groups": "accounts",
        "read_only": "0",
        "restricted": "1",
    }
    assert mcp_auth.access_claims(None) == {}
    assert mcp_auth.access_claims({"disabledResourceGroups": "ads"}) == {}


def test_a_verify_answer_without_access_grants_everything():
    assert mcp_auth._identity_in(httpx.Response(200, json=_verify_answer())) == {"user_id": "u1"}
    access = token_access.access_of(None, "", "", False, False)
    assert access.sees_everything


def test_allows_by_group():
    restricted = token_access.access_of(None, "messages", "accounts", False, True)
    assert not token_access.allows(restricted, scopes=(), write=False, group="messages")
    assert token_access.allows(restricted, scopes=(), write=False, group="accounts")
    assert not token_access.allows(restricted, scopes=(), write=True, group="accounts")
    assert not token_access.allows(restricted, scopes=(), write=False, group="admin-plane")
    assert not token_access.allows(restricted, scopes=(), write=False, group="session")
    # No known group: the API decides.
    assert token_access.allows(restricted, scopes=(), write=True, group=None)

    viewer = token_access.access_of(None, "", "", True, False)
    assert token_access.allows(viewer, scopes=(), write=False, group="publishing")
    assert not token_access.allows(viewer, scopes=(), write=True, group="publishing")
    assert token_access.allows(viewer, scopes=(), write=True, group="public")
    # An unrestricted member's key keeps admin-plane tools.
    assert token_access.allows(viewer, scopes=(), write=False, group="admin-plane")


def test_a_group_both_read_only_and_disabled_is_read_only_as_the_api_checks_it():
    # The API keeps a connector's read-only group on its stored denylist too.
    access = token_access.access_of(None, "messages", "messages", False, False)
    assert token_access.allows(access, scopes=(), write=False, group="messages")
    assert not token_access.allows(access, scopes=(), write=True, group="messages")


def test_side_effect_free_posts_count_as_reads_for_the_group_gate():
    assert api_reads("POST", "/v1/calendar/free-busy")
    assert api_reads("POST", "/v1/automations/{automationId}/backtest")
    assert api_reads("POST", "/v1/posts/validations")
    assert not api_reads("POST", "/v1/calendar/events")
    assert replaced_v1_reads(("POST /v1/calendar/availability",))
    assert not replaced_v1_reads(())
    assert {"calendar_free_busy", "automations_backtest_automation"} <= TOOL_GROUP_READS
    viewer = token_access.access_of(None, "", "", True, False)
    # A POST read keeps its readOnlyHint=False (client approval) but passes the gate.
    assert token_access.allows(viewer, scopes=(), write=True, group="calendar", group_write=False)


def test_api_key_only_operations_are_refused_to_oauth_only():
    oauth = token_access.access_of(FULL, "", "", False, False)
    key = token_access.access_of(None, "", "", False, False)
    assert not token_access.allows(oauth, scopes=(), write=True, group="money", api_key_only=True)
    assert token_access.allows(key, scopes=(), write=True, group="money", api_key_only=True)


# ---------------------------------------------------------------------------
# /chatgpt: exactly the tools the access allows
# ---------------------------------------------------------------------------


async def test_chatgpt_full_api_key_sees_every_tool(caller):
    caller(_verify_answer())
    every_tool = await _tools(chatgpt_mcp)
    caller(
        _verify_answer(
            disabledResourceGroups=[], readOnlyResourceGroups=[], readOnly=False, restricted=False
        )
    )
    assert set(await _tools(chatgpt_mcp)) == set(every_tool)


async def test_chatgpt_restricted_and_read_only_keys_still_see_every_tool(caller):
    # ChatGPT keeps one tool list for the whole app, so /chatgpt never hides per
    # credential; the API refuses the call and the refusal says what to change.
    caller(_verify_answer())
    every_tool = set(await _tools(chatgpt_mcp))
    caller(
        _verify_answer(
            disabledResourceGroups=["messages", "ads"],
            readOnlyResourceGroups=["publishing"],
            readOnly=False,
            restricted=True,
        )
    )
    assert set(await _tools(chatgpt_mcp)) == every_tool
    caller(_verify_answer(readOnly=True, restricted=False))
    assert set(await _tools(chatgpt_mcp)) == every_tool


# ---------------------------------------------------------------------------
# /mcp: the pinned list and search_tools
# ---------------------------------------------------------------------------


async def test_mcp_restricted_key_hides_inbox_and_admin_plane(caller):
    caller(_verify_answer())
    every_tool = set(await _tools(mcp))
    assert (await _search_names("create api key"))[0] == "api_keys_create_api_key"

    caller(_verify_answer(disabledResourceGroups=["messages"], restricted=True))
    listed = set(await _tools(mcp))
    assert "messages_list_inbox_conversations" in every_tool
    assert "messages_list_inbox_conversations" not in listed
    assert {"search_tools", "call_tool", "posts_create"} <= listed
    found = await _search_names("create api key")
    assert "api_keys_create_api_key" not in found
    assert not any(TOOL_RESOURCE_GROUPS.get(n) in {"messages", "admin-plane"} for n in found)

    # The catalog stays whole for the next, unrestricted caller.
    caller(_verify_answer())
    assert (await _search_names("create api key"))[0] == "api_keys_create_api_key"


def _clear_auth_caches():
    mcp_auth._VERIFIED_AT.clear()
    mcp_auth._IDENTITY_BY_TOKEN.clear()
    mcp_auth._ACCESS_BY_TOKEN.clear()
    for lookup in mcp_auth._ACCESS_LOOKUPS.values():
        lookup.cancel()
    mcp_auth._ACCESS_LOOKUPS.clear()


ADS_OFF = {"access": {"disabledResourceGroups": ["ads"]}}


async def test_mcp_member_restriction_through_a_full_key_comes_from_the_v2_verify(monkeypatch):
    # The API merges the member's disabled groups into the key's v2 `access`; the
    # verifier keeps them on the grant, so the cached grant still hides them.
    _clear_auth_caches()
    with respx.mock:
        respx.get(mcp_auth._VERIFY_URL).mock(return_value=httpx.Response(200, json=_verify_answer()))
        v2 = respx.get(mcp_auth._ACCESS_URL).mock(
            return_value=httpx.Response(
                200,
                json={
                    "access": {
                        "disabledResourceGroups": ["analytics", "webhooks"],
                        "readOnlyResourceGroups": [],
                        "readOnly": False,
                        "restricted": False,
                    }
                },
            )
        )
        verifier = ZernioTokenVerifier()
        granted = await verifier.verify_token("sk_member_key")
        cached = await verifier.verify_token("sk_member_key")
    assert v2.call_count == 1
    assert cached.claims["resolved_by"] == "cache"
    assert cached.claims["disabled_groups"] == "analytics webhooks"

    monkeypatch.setattr(token_access, "get_access_token", lambda: granted)
    # The key itself is not restricted: its admin-plane tools stay.
    found = await _search_names("create api key")
    assert found[0] == "api_keys_create_api_key"


@pytest.mark.parametrize(
    "v2_answer",
    [
        httpx.Response(500),
        httpx.Response(404),
        httpx.Response(200, json={"apiKeyId": "k"}),
        httpx.ConnectError("down"),
    ],
    ids=["5xx", "404", "no-access", "unreachable"],
)
async def test_a_failing_v2_verify_never_fails_auth_and_hides_nothing(v2_answer):
    _clear_auth_caches()
    with respx.mock:
        respx.get(mcp_auth._VERIFY_URL).mock(return_value=httpx.Response(200, json=_verify_answer()))
        route = respx.get(mcp_auth._ACCESS_URL)
        if isinstance(v2_answer, Exception):
            route.mock(side_effect=v2_answer)
        else:
            route.mock(return_value=v2_answer)
        granted = await ZernioTokenVerifier().verify_token("sk_key")
    assert granted is not None
    assert not {"disabled_groups", "read_only_groups", "read_only", "restricted"} & set(granted.claims)


async def test_a_slow_v2_verify_does_not_hold_auth_and_lands_for_the_next_request(monkeypatch):
    import asyncio

    _clear_auth_caches()
    monkeypatch.setattr(mcp_auth, "_ACCESS_WAIT_SECONDS", 0.05)
    release = asyncio.Event()

    async def slow(_request):
        await release.wait()
        return httpx.Response(200, json=ADS_OFF)

    with respx.mock:
        respx.get(mcp_auth._VERIFY_URL).mock(return_value=httpx.Response(200, json=_verify_answer()))
        respx.get(mcp_auth._ACCESS_URL).mock(side_effect=slow)
        verifier = ZernioTokenVerifier()
        granted = await verifier.verify_token("sk_slow")
        assert "disabled_groups" not in granted.claims
        release.set()
        await asyncio.gather(*mcp_auth._ACCESS_LOOKUPS.values())
        assert (await verifier.verify_token("sk_slow")).claims["disabled_groups"] == "ads"
    assert not mcp_auth._ACCESS_LOOKUPS


async def test_a_failing_v2_verify_keeps_what_was_known():
    _clear_auth_caches()
    with respx.mock:
        respx.get(mcp_auth._VERIFY_URL).mock(return_value=httpx.Response(200, json=_verify_answer()))
        access = respx.get(mcp_auth._ACCESS_URL)
        access.mock(return_value=httpx.Response(200, json=ADS_OFF))
        verifier = ZernioTokenVerifier()
        await verifier.verify_token("sk_known")
        # Re-verify after the TTL: the access lookup is rate limited this time.
        mcp_auth._VERIFIED_AT[mcp_auth.token_cache_key("sk_known")] -= mcp_auth._FRESH_TTL_SECONDS + 1
        access.mock(return_value=httpx.Response(429))
        assert (await verifier.verify_token("sk_known")).claims["disabled_groups"] == "ads"
        # A 200 without `access` clears it.
        mcp_auth._VERIFIED_AT[mcp_auth.token_cache_key("sk_known")] -= mcp_auth._FRESH_TTL_SECONDS + 1
        access.mock(return_value=httpx.Response(200, json={"apiKeyId": "k"}))
        assert "disabled_groups" not in (await verifier.verify_token("sk_known")).claims


async def test_forgetting_a_token_cancels_its_pending_lookup(monkeypatch):
    import asyncio

    _clear_auth_caches()
    monkeypatch.setattr(mcp_auth, "_ACCESS_WAIT_SECONDS", 0.01)
    release = asyncio.Event()

    async def slow(_request):
        await release.wait()
        return httpx.Response(200, json=ADS_OFF)

    with respx.mock:
        respx.get(mcp_auth._VERIFY_URL).mock(return_value=httpx.Response(200, json=_verify_answer()))
        respx.get(mcp_auth._ACCESS_URL).mock(side_effect=slow)
        await ZernioTokenVerifier().verify_token("sk_revoked")
        mcp_auth.forget_rejected_token("sk_revoked")
        release.set()
        await asyncio.sleep(0.05)
    assert not mcp_auth._ACCESS_BY_TOKEN
    assert not mcp_auth._ACCESS_LOOKUPS


async def test_no_access_lookup_without_an_access_url(monkeypatch):
    _clear_auth_caches()
    monkeypatch.setattr(mcp_auth, "_ACCESS_URL", None)
    with respx.mock:
        respx.get(mcp_auth._VERIFY_URL).mock(return_value=httpx.Response(200, json=_verify_answer()))
        granted = await ZernioTokenVerifier().verify_token("sk_staging")
        assert len(respx.calls) == 1
    assert "disabled_groups" not in granted.claims


async def test_a_rejected_token_keeps_no_access():
    _clear_auth_caches()
    with respx.mock:
        respx.get(mcp_auth._VERIFY_URL).mock(return_value=httpx.Response(401))
        respx.get(mcp_auth._ACCESS_URL).mock(
            return_value=httpx.Response(200, json={"access": {"disabledResourceGroups": ["ads"]}})
        )
        assert await ZernioTokenVerifier().verify_token("sk_bad") is None
    assert not mcp_auth._ACCESS_BY_TOKEN


# ---------------------------------------------------------------------------
# /v2/mcp
# ---------------------------------------------------------------------------

KEY_ONLY_OPERATION = {
    "operationId": "switchBillingToUsage",
    "summary": "Switch a plan to usage-based billing",
    "tags": ["Usage and billing"],
    "x-cost-class": "write",
    "x-idempotency": "required",
    "x-resource-group": "money",
    "x-api-key-only": True,
    "responses": {"200": {"description": "ok"}},
}

V2_GROUPS = {
    "listPosts": "publishing",
    "createPost": "publishing",
    "listConversations": "messages",
    "sendMessage": "messages",
}


def _v2(groups: dict[str, str] | None = V2_GROUPS, *, key_only_pinned: bool = False):
    raw = copy.deepcopy(read_snapshot())
    for item in raw["paths"].values():
        for operation in item.values():
            if not isinstance(operation, dict):
                continue
            if groups is None:
                operation.pop("x-resource-group", None)
                operation.pop("x-resource-group-any-of", None)
            elif operation.get("operationId") in groups:
                operation["x-resource-group"] = groups[operation["operationId"]]
            if key_only_pinned and operation.get("operationId") == "createPost":
                operation["x-api-key-only"] = True
    raw["paths"]["/billing/usage-switch"] = {"post": copy.deepcopy(KEY_ONLY_OPERATION)}
    spec = index_spec(raw, source="snapshot+groups")
    return spec, v2_server.build_v2_server(spec)


def test_v2_spec_reads_the_group_and_key_only():
    spec, _ = _v2()
    operation = spec.operations["switchBillingToUsage"]
    assert operation.resource_groups == ("money",)
    assert operation.api_key_only
    assert spec.operations["listPosts"].resource_groups == ("publishing",)
    assert not spec.operations["listPosts"].api_key_only


async def test_v2_restricted_key_hides_its_groups(caller):
    _, server = _v2()
    caller(_verify_answer())
    every_tool = set(await _tools(server))
    assert {"list_conversations", "send_message", "create_post"} <= every_tool

    caller(_verify_answer(disabledResourceGroups=["messages"], readOnlyResourceGroups=["publishing"], restricted=True))
    listed = set(await _tools(server))
    assert not listed & {"list_conversations", "send_message", "create_post"}
    assert {"list_posts", "search_operations", "call_operation"} <= listed


async def test_v2_without_groups_in_the_spec_lists_everything(caller):
    _, server = _v2(groups=None)
    caller(_verify_answer())
    every_tool = set(await _tools(server))
    caller(_verify_answer(disabledResourceGroups=["messages"], readOnly=True, restricted=True))
    assert set(await _tools(server)) == every_tool


async def test_v2_hides_a_key_only_pinned_tool_from_oauth_only(caller):
    _, server = _v2(key_only_pinned=True)
    caller(_verify_answer())
    assert "create_post" in await _tools(server)
    caller({**_verify_answer(), "authType": "oauth", "scope": FULL, "clientId": "c"})
    assert "create_post" not in await _tools(server)


@respx.mock
async def test_v2_search_hides_key_only_plan_ops_from_oauth_and_groups_from_restricted_keys(
    caller, monkeypatch
):
    _, server = _v2()
    monkeypatch.setattr(v2_server, "caller_bearer", lambda: "late_at_t")
    rows = [
        {"operationId": "listPosts", "method": "GET", "path": "/posts"},
        {"operationId": "listConversations", "method": "GET", "path": "/conversations"},
        {"operationId": "switchBillingToUsage", "method": "POST", "path": "/billing/usage-switch"},
    ]
    respx.get(f"{execute.DEFAULT_API_URL}/operations").mock(
        return_value=httpx.Response(200, json={"data": rows})
    )

    async def found() -> list[str]:
        async with Client(server) as client:
            result = await client.call_tool("search_operations", {"query": "o"})
        return [row["operationId"] for row in json.loads(result.content[0].text)["data"]]

    caller(_verify_answer())
    assert await found() == ["listPosts", "listConversations", "switchBillingToUsage"]
    caller({**_verify_answer(), "authType": "oauth", "scope": FULL, "clientId": "c"})
    assert await found() == ["listPosts", "listConversations"]
    caller(_verify_answer(disabledResourceGroups=["messages", "money"], restricted=True))
    assert await found() == ["listPosts"]


def test_v2_side_effect_free_posts_stay_for_a_read_only_key(caller):
    spec, _ = _v2()
    free_busy = next(
        op for op in spec.operations.values() if op.replaces_v1 == ("POST /v1/calendar/free-busy",)
    )
    create_event = next(
        op for op in spec.operations.values() if op.replaces_v1 == ("POST /v1/calendar/events",)
    )
    assert v2_server.group_reads(free_busy) and not v2_server.group_reads(create_event)
    for op in (free_busy, create_event):
        object.__setattr__(op, "resource_groups", ("calendar",))
    caller(_verify_answer(readOnly=True))
    reaches = v2_server.caller_reaches_operation(spec)
    assert reaches(free_busy.operation_id)
    assert not reaches(create_event.operation_id)


# Two operations of the public v2 spec, without their responses: a read that takes
# accounts, messages or ads, and a write that takes accounts or messages.
ANY_OF_OPERATIONS = json.loads(
    (Path(__file__).parent / "fixtures" / "v2_any_of_group_operations.json").read_text()
)


def _v2_any_of():
    raw = copy.deepcopy(read_snapshot())
    raw["paths"].update(copy.deepcopy(ANY_OF_OPERATIONS["paths"]))
    spec = index_spec(raw, source="snapshot+any-of")
    return spec, v2_server.build_v2_server(spec)


def test_v2_spec_reads_every_group_of_an_any_of_operation():
    spec, _ = _v2_any_of()
    assert spec.operations["listAutomations"].resource_groups == ("accounts", "messages", "ads")
    assert spec.operations["pauseAutomation"].resource_groups == ("accounts", "messages")
    assert spec.operations["listPosts"].resource_groups == ("publishing",)


@pytest.mark.parametrize(
    ("access", "lists", "pauses"),
    [
        ({"disabledResourceGroups": ["accounts", "messages", "ads"]}, False, False),
        ({"disabledResourceGroups": ["accounts", "messages"]}, True, False),
        ({"disabledResourceGroups": ["accounts", "ads"]}, True, True),
        ({"disabledResourceGroups": ["messages", "ads"]}, True, True),
        (
            {"disabledResourceGroups": ["accounts"], "readOnlyResourceGroups": ["messages"]},
            True,
            False,
        ),
        (
            {"disabledResourceGroups": ["ads"], "readOnlyResourceGroups": ["accounts"]},
            True,
            True,
        ),
        ({"readOnly": True}, True, False),
    ],
    ids=[
        "no group",
        "only the read's third group",
        "only the second group",
        "only the first group",
        "second group read-only",
        "first group read-only, second open",
        "read-only key",
    ],
)
def test_v2_any_one_open_group_reaches_an_any_of_operation(caller, access, lists, pauses):
    spec, _ = _v2_any_of()
    caller(_verify_answer(**access, restricted=True))
    reaches = v2_server.caller_reaches_operation(spec)
    assert (reaches("listAutomations"), reaches("pauseAutomation")) == (lists, pauses)


@respx.mock
async def test_v2_search_hides_an_any_of_operation_only_without_all_its_groups(caller, monkeypatch):
    _, server = _v2_any_of()
    monkeypatch.setattr(v2_server, "caller_bearer", lambda: "sk_t")
    rows = [
        {"operationId": "listAutomations", "method": "GET", "path": "/automations"},
        {
            "operationId": "pauseAutomation",
            "method": "POST",
            "path": "/automations/{automationId}/pause",
        },
    ]
    respx.get(f"{execute.DEFAULT_API_URL}/operations").mock(
        return_value=httpx.Response(200, json={"data": rows})
    )

    async def found() -> list[str]:
        async with Client(server) as client:
            result = await client.call_tool("search_operations", {"query": "automation"})
        return [row["operationId"] for row in json.loads(result.content[0].text)["data"]]

    caller(_verify_answer(disabledResourceGroups=["accounts", "messages", "ads"], restricted=True))
    assert await found() == []
    caller(_verify_answer(disabledResourceGroups=["accounts", "messages"], restricted=True))
    assert await found() == ["listAutomations"]
    caller(_verify_answer(disabledResourceGroups=["accounts", "ads"], restricted=True))
    assert await found() == ["listAutomations", "pauseAutomation"]


async def test_an_any_of_tool_is_listed_only_with_one_of_its_groups(caller):
    _, server = _v2_any_of()
    tool = (await _tools(server))["list_posts"]
    groups = {"list_posts": ("accounts", "messages")}
    caller(_verify_answer(disabledResourceGroups=["accounts", "messages"], restricted=True))
    assert not token_access.reachable_tools([tool], {}, groups)
    caller(_verify_answer(disabledResourceGroups=["accounts"], restricted=True))
    assert token_access.reachable_tools([tool], {}, groups) == [tool]
