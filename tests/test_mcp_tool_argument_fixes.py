"""The arguments agents send on their first calls, which the tools used to reject.

From Axiom zernio-mcp, 2026-11-25 to 12-09: accounts_get given account_id (824
users), posts_list given account/profile/platform/date filters (700+),
media_get_media_presigned_url without filename/content_type (171), and
call_tool with a guessed tool name (929).
"""

from __future__ import annotations

import json

import httpx
import pytest
import respx
from fastmcp import Client

from late.mcp.middleware.presigned_upload import (
    invalid_upload_message,
    with_content_type,
)
from late.mcp.server import mcp

API = "https://api.test.com"
ACCOUNT_ID = "65f0c1a2b3c4d5e6f7a8b9c0"
OTHER_ID = "65f0c1a2b3c4d5e6f7a8b9c1"


@pytest.fixture(autouse=True)
def api_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ZERNIO_API_KEY", "test_api_key")
    monkeypatch.setenv("ZERNIO_BASE_URL", API)


async def _call(name: str, arguments: dict) -> tuple[bool, str]:
    async with Client(mcp) as client:
        result = await client.call_tool(name, arguments, raise_on_error=False)
    return result.is_error, result.content[0].text


def _account(
    account_id: str, platform: str = "instagram", username: str = "acme"
) -> dict:
    return {
        "_id": account_id,
        "platform": platform,
        "username": username,
        "profileId": "prof_1",
        "isActive": True,
    }


def _accounts_page(
    accounts: list[dict], next_cursor: str | None = None
) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "accounts": accounts,
            "hasAnalyticsAccess": False,
            "pagination": {"limit": 25, "nextCursor": next_cursor},
        },
    )


def _mock_account(account: dict) -> respx.Route:
    return respx.get(f"{API}/v1/accounts/{account['_id']}").mock(
        return_value=httpx.Response(200, json={"account": account})
    )


# ---------------------------------------------------------------------------
# accounts_get
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("key", ["account_id", "accountId", "id"])
@respx.mock
async def test_accounts_get_looks_an_account_up_by_id(key: str) -> None:
    route = _mock_account(_account(ACCOUNT_ID, username="acme_ig"))
    listing = respx.get(f"{API}/v1/accounts")

    is_error, text = await _call("accounts_get", {key: ACCOUNT_ID})

    assert not is_error, text
    assert route.call_count == 1
    assert listing.call_count == 0
    assert text == f"Platform: instagram\nUsername: acme_ig\nID: {ACCOUNT_ID}"


@respx.mock
async def test_accounts_get_takes_an_id_passed_as_platform() -> None:
    route = _mock_account(_account(ACCOUNT_ID))

    is_error, text = await _call("accounts_get", {"platform": ACCOUNT_ID})

    assert not is_error, text
    assert route.call_count == 1
    assert f"ID: {ACCOUNT_ID}" in text


@respx.mock
async def test_accounts_get_by_id_through_call_tool() -> None:
    route = _mock_account(_account(ACCOUNT_ID))

    is_error, text = await _call(
        "call_tool", {"name": "accounts_get", "arguments": {"account_id": ACCOUNT_ID}}
    )

    assert not is_error, text
    assert route.call_count == 1


@respx.mock
async def test_accounts_get_by_id_notes_a_platform_that_does_not_match() -> None:
    _mock_account(_account(ACCOUNT_ID, platform="twitter"))

    _, text = await _call(
        "accounts_get", {"platform": "instagram", "account_id": ACCOUNT_ID}
    )

    assert f"ID: {ACCOUNT_ID}" in text
    assert "Note: this account is on twitter, not instagram." in text


@respx.mock
async def test_accounts_get_with_an_unknown_id_says_so_in_one_line() -> None:
    respx.get(f"{API}/v1/accounts/{ACCOUNT_ID}").mock(
        return_value=httpx.Response(404, json={"error": "Account not found"})
    )

    is_error, text = await _call("accounts_get", {"account_id": ACCOUNT_ID})

    assert not is_error, text
    assert text == (
        f"No account with id {ACCOUNT_ID}. "
        "accounts_list lists the connected accounts and their ids."
    )


@respx.mock
async def test_accounts_get_by_platform_still_works() -> None:
    route = respx.get(f"{API}/v1/accounts").mock(
        return_value=_accounts_page([_account(ACCOUNT_ID, username="acme_ig")])
    )

    is_error, text = await _call("accounts_get", {"platform": "Instagram"})

    assert not is_error, text
    assert route.calls.last.request.url.params["platform"] == "instagram"
    assert text == f"Platform: instagram\nUsername: acme_ig\nID: {ACCOUNT_ID}"


@respx.mock
async def test_accounts_get_lists_every_match_when_a_platform_has_several() -> None:
    respx.get(f"{API}/v1/accounts").mock(
        return_value=_accounts_page(
            [
                _account(ACCOUNT_ID, username="brand_a"),
                _account(OTHER_ID, username="brand_b"),
            ]
        )
    )

    is_error, text = await _call("accounts_get", {"platform": "instagram"})

    assert not is_error, text
    assert "\n" not in text
    assert text == (
        f"2 instagram accounts: {ACCOUNT_ID} (brand_a); {OTHER_ID} (brand_b). "
        "Call accounts_get with account_id set to one of them."
    )


@respx.mock
async def test_accounts_get_says_when_the_matches_shown_are_only_the_first() -> None:
    respx.get(f"{API}/v1/accounts").mock(
        return_value=_accounts_page(
            [_account(ACCOUNT_ID, username="a"), _account(OTHER_ID, username="b")],
            next_cursor="c2",
        )
    )

    _, text = await _call("accounts_get", {"platform": "instagram"})

    assert text.startswith("More than 2 instagram accounts; the first 2: ")
    assert ACCOUNT_ID in text and OTHER_ID in text
    assert "accounts_list" in text


@respx.mock
async def test_accounts_get_with_no_account_on_the_platform_says_how_to_connect() -> (
    None
):
    respx.get(f"{API}/v1/accounts").mock(return_value=_accounts_page([]))

    is_error, text = await _call("accounts_get", {"platform": "tiktok"})

    assert not is_error, text
    assert "\n" not in text
    assert text.startswith("No tiktok account connected. Connect one at ")


@respx.mock
async def test_accounts_get_with_a_value_that_is_neither_platform_nor_id() -> None:
    respx.get(f"{API}/v1/accounts").mock(return_value=_accounts_page([]))

    _, text = await _call("accounts_get", {"platform": "acme"})

    assert text.startswith(
        "No acme accounts: 'acme' is neither a platform nor an account id."
    )
    assert "instagram" in text


async def test_accounts_get_without_platform_or_id_asks_for_one() -> None:
    is_error, text = await _call("accounts_get", {})

    assert not is_error, text
    assert text == (
        "Pass platform (e.g. instagram) or account_id. "
        "accounts_list lists every connected account."
    )


# ---------------------------------------------------------------------------
# posts_list
# ---------------------------------------------------------------------------


def _mock_posts(
    posts: list[dict] | None = None, pagination: dict | None = None
) -> respx.Route:
    return respx.get(f"{API}/v1/posts").mock(
        return_value=httpx.Response(
            200, json={"posts": posts or [], "pagination": pagination or {}}
        )
    )


@respx.mock
async def test_posts_list_maps_each_filter_to_the_api_query_param() -> None:
    route = _mock_posts()

    is_error, text = await _call(
        "posts_list",
        {
            "status": "scheduled",
            "account_id": ACCOUNT_ID,
            "profile_id": "prof_1",
            "platform": "Instagram",
            "date_from": "2026-12-01",
            "date_to": "2026-12-31",
            "search": "launch",
            "page": 2,
            "limit": 5,
        },
    )

    assert not is_error, text
    params = route.calls.last.request.url.params
    assert params["status"] == "scheduled"
    assert params["accountId"] == ACCOUNT_ID
    assert params["profileId"] == "prof_1"
    assert params["platform"] == "instagram"
    assert params["fromDate"] == "2026-12-01"
    assert params["toDate"] == "2026-12-31"
    assert params["search"] == "launch"
    assert params["page"] == "2"
    assert params["limit"] == "5"
    assert "dateFrom" not in params and "dateTo" not in params
    assert text == (
        "No posts on page 2 with status=scheduled, account_id=65f0c1a2b3c4d5e6f7a8b9c0, "
        "profile_id=prof_1, platform=instagram, date_from=2026-12-01, "
        "date_to=2026-12-31, search=launch."
    )


@respx.mock
async def test_posts_list_without_filters_sends_none() -> None:
    route = _mock_posts()

    is_error, text = await _call("posts_list", {})

    assert not is_error, text
    params = route.calls.last.request.url.params
    for name in (
        "status",
        "accountId",
        "profileId",
        "platform",
        "fromDate",
        "toDate",
        "search",
    ):
        assert name not in params
    assert text == "No posts found."


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        ({"accountId": ACCOUNT_ID}, {"accountId": ACCOUNT_ID}),
        ({"profileId": "prof_1"}, {"profileId": "prof_1"}),
        (
            {"dateFrom": "2026-12-01", "dateTo": "2026-12-02"},
            {"fromDate": "2026-12-01", "toDate": "2026-12-02"},
        ),
        (
            {"from_date": "2026-12-01", "to_date": "2026-12-02"},
            {"fromDate": "2026-12-01", "toDate": "2026-12-02"},
        ),
        (
            {"fromDate": "2026-12-01", "toDate": "2026-12-02"},
            {"fromDate": "2026-12-01", "toDate": "2026-12-02"},
        ),
        (
            {"start_date": "2026-12-01", "end_date": "2026-12-02"},
            {"fromDate": "2026-12-01", "toDate": "2026-12-02"},
        ),
        ({"query": "launch"}, {"search": "launch"}),
    ],
)
@pytest.mark.parametrize("via_call_tool", [False, True])
@respx.mock
async def test_posts_list_accepts_the_names_agents_use(
    arguments: dict, expected: dict, via_call_tool: bool
) -> None:
    route = _mock_posts()

    if via_call_tool:
        is_error, text = await _call(
            "call_tool", {"name": "posts_list", "arguments": arguments}
        )
    else:
        is_error, text = await _call("posts_list", arguments)

    assert not is_error, text
    params = route.calls.last.request.url.params
    for name, value in expected.items():
        assert params[name] == value


@respx.mock
async def test_posts_list_names_the_next_page() -> None:
    _mock_posts(
        [{"_id": "p1", "content": "hello", "status": "scheduled", "platforms": []}],
        {"page": 1, "pages": 3, "limit": 1, "total": 3},
    )

    _, text = await _call("posts_list", {"account_id": ACCOUNT_ID, "limit": 1})

    assert text.startswith(f"Found 1 post(s) with account_id={ACCOUNT_ID}:")
    assert "ID: p1" in text
    assert text.endswith("Call posts_list again with the same filters and page=2.")


# ---------------------------------------------------------------------------
# posts_get_post: post_id and postId
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("key", ["post_id", "postId"])
@pytest.mark.parametrize("via_call_tool", [False, True])
@respx.mock
async def test_posts_get_post_takes_post_id_and_post_id_in_camelcase(
    key: str, via_call_tool: bool
) -> None:
    route = respx.get(f"{API}/v1/posts/post_1").mock(
        return_value=httpx.Response(200, json={"post": {"_id": "post_1"}})
    )
    arguments = {key: "post_1"}

    if via_call_tool:
        is_error, text = await _call(
            "call_tool", {"name": "posts_get_post", "arguments": arguments}
        )
    else:
        is_error, text = await _call("posts_get_post", arguments)

    assert not is_error, text
    assert route.call_count == 1


# ---------------------------------------------------------------------------
# media_get_media_presigned_url
# ---------------------------------------------------------------------------


def _mock_presign() -> respx.Route:
    return respx.post(f"{API}/v1/media/presign").mock(
        return_value=httpx.Response(
            200,
            json={"uploadUrl": "https://up.test/x", "publicUrl": "https://cdn.test/x"},
        )
    )


def _sent(route: respx.Route) -> dict:
    return json.loads(route.calls.last.request.content)


@pytest.mark.parametrize(
    ("arguments", "content_type"),
    [
        ({"filename": "photo.JPG"}, "image/jpeg"),
        ({"filename": "clip.mov"}, "video/quicktime"),
        ({"filename": "voice.m4a"}, "audio/mp4"),
        ({"filename": "photo.png", "content_type": "png"}, "image/png"),
        ({"filename": "photo.png", "content_type": "IMAGE/PNG"}, "image/png"),
        ({"filename": "clip.mov", "content_type": "video/mov"}, "video/quicktime"),
        (
            {"filename": "clip.mp4", "content_type": "application/octet-stream"},
            "video/mp4",
        ),
        ({"file_name": "photo.webp"}, "image/webp"),
        ({"fileName": "photo.gif", "mimeType": "image/gif"}, "image/gif"),
        ({"filename": "a.pdf", "mime_type": "application/pdf"}, "application/pdf"),
        ({"filename": "a.mp3", "file_type": "mp3"}, "audio/mpeg"),
    ],
)
@respx.mock
async def test_presigned_url_infers_or_normalises_content_type(
    arguments: dict, content_type: str
) -> None:
    route = _mock_presign()

    is_error, text = await _call("media_get_media_presigned_url", arguments)

    assert not is_error, text
    assert _sent(route)["contentType"] == content_type


@respx.mock
async def test_presigned_url_takes_aliases_through_call_tool() -> None:
    route = _mock_presign()

    is_error, text = await _call(
        "call_tool",
        {
            "name": "media_get_media_presigned_url",
            "arguments": {"file_name": "photo.jpg", "file_size": 10},
        },
    )

    assert not is_error, text
    assert _sent(route) == {
        "filename": "photo.jpg",
        "contentType": "image/jpeg",
        "size": 10,
    }


@respx.mock
async def test_presigned_url_leaves_a_supported_content_type_alone() -> None:
    route = _mock_presign()

    await _call(
        "media_get_media_presigned_url",
        {"filename": "a.jpg", "content_type": "image/jpg"},
    )

    assert _sent(route)["contentType"] == "image/jpg"


@pytest.mark.parametrize("via_call_tool", [False, True])
async def test_presigned_url_without_either_names_both(via_call_tool: bool) -> None:
    if via_call_tool:
        is_error, text = await _call(
            "call_tool", {"name": "media_get_media_presigned_url", "arguments": {}}
        )
    else:
        is_error, text = await _call("media_get_media_presigned_url", {})

    assert is_error
    assert text.startswith(
        "media_get_media_presigned_url needs filename and content_type; "
        "missing: filename, content_type. filename is the file's name with its extension "
        "(e.g. photo.jpg); content_type is its MIME type (e.g. image/jpeg)"
    )
    assert "validation error" not in text


async def test_presigned_url_without_filename_names_filename() -> None:
    is_error, text = await _call(
        "media_get_media_presigned_url", {"content_type": "image/png"}
    )

    assert is_error
    assert "missing: filename." in text


async def test_presigned_url_with_an_extension_it_cannot_map_asks_for_content_type() -> (
    None
):
    is_error, text = await _call(
        "media_get_media_presigned_url", {"filename": "photo.heic"}
    )

    assert is_error
    assert text.startswith(
        "media_get_media_presigned_url needs content_type, the file's MIME type "
        "(e.g. image/jpeg), and it could not be worked out from filename 'photo.heic'. "
        "Supported content types: image/jpeg, "
    )


async def test_presigned_url_with_an_unsupported_content_type_lists_the_supported() -> (
    None
):
    is_error, text = await _call(
        "media_get_media_presigned_url",
        {"filename": "photo.heic", "content_type": "image/heic"},
    )

    assert is_error
    assert text.startswith(
        "content_type 'image/heic' is not supported. Supported content types: "
    )
    assert "video/mp4" in text


async def test_presigned_url_other_validation_errors_are_left_as_they_are() -> None:
    is_error, text = await _call(
        "media_get_media_presigned_url",
        {"filename": "a.jpg", "content_type": "image/jpeg", "size": "big"},
    )

    assert is_error
    assert "size" in text
    assert "needs filename" not in text


def test_content_type_is_never_set_to_a_type_the_tool_does_not_accept() -> None:
    arguments = {"filename": "a.mov"}

    assert with_content_type(arguments, ("image/jpeg",)) is arguments
    assert with_content_type(arguments, ()) is arguments


def test_an_upload_with_both_arguments_valid_has_no_message() -> None:
    arguments = {"filename": "a.jpg", "content_type": "image/jpeg"}

    assert invalid_upload_message(arguments, ("image/jpeg",)) is None


# ---------------------------------------------------------------------------
# Unknown tool names
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("via_call_tool", [False, True])
async def test_an_unknown_tool_suggests_up_to_three_with_did_you_mean(
    via_call_tool: bool,
) -> None:
    if via_call_tool:
        is_error, text = await _call(
            "call_tool", {"name": "posts_lst", "arguments": {}}
        )
    else:
        is_error, text = await _call("posts_lst", {})

    assert is_error
    first, _, rest = text.partition("?")
    assert first.startswith("Unknown tool 'posts_lst'. Did you mean: posts_list, ")
    assert (
        len(first.removeprefix("Unknown tool 'posts_lst'. Did you mean: ").split(", "))
        == 3
    )
    assert "search_tools" in rest


async def test_a_guessed_name_puts_the_real_tool_in_did_you_mean() -> None:
    _, text = await _call("call_tool", {"name": "list_posts", "arguments": {}})

    assert text.startswith("Unknown tool 'list_posts'. Did you mean: ")
    suggestions = text.split("Did you mean: ", 1)[1].split("?", 1)[0].split(", ")
    assert "posts_list" in suggestions


# ---------------------------------------------------------------------------
# Review fixes
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "account_id",
    ["abc/../../posts?x=1", f"{ACCOUNT_ID}/posts", f"{ACCOUNT_ID}?x=1", "acc_1"],
)
@respx.mock
async def test_accounts_get_never_puts_a_non_object_id_in_the_path(
    account_id: str,
) -> None:
    is_error, text = await _call("accounts_get", {"account_id": account_id})

    assert not is_error, text
    assert text == (
        f"No account with id {account_id}. "
        "accounts_list lists the connected accounts and their ids."
    )
    assert not respx.calls


@pytest.mark.parametrize("body", [{}, {"account": None}, {"account": {}}])
@respx.mock
async def test_accounts_get_treats_a_200_without_an_account_as_not_found(
    body: dict,
) -> None:
    respx.get(f"{API}/v1/accounts/{ACCOUNT_ID}").mock(
        return_value=httpx.Response(200, json=body)
    )

    _, text = await _call("accounts_get", {"account_id": ACCOUNT_ID})

    assert text.startswith(f"No account with id {ACCOUNT_ID}.")


@pytest.mark.parametrize("status", [403, 500])
@respx.mock
async def test_accounts_get_by_id_raises_other_api_errors(status: int) -> None:
    respx.get(f"{API}/v1/accounts/{ACCOUNT_ID}").mock(
        return_value=httpx.Response(status, json={"error": "nope"})
    )

    is_error, text = await _call("accounts_get", {"account_id": ACCOUNT_ID})

    assert is_error
    assert "No account with id" not in text


@respx.mock
async def test_posts_list_sends_its_defaults() -> None:
    route = _mock_posts()

    await _call("posts_list", {})

    params = dict(route.calls.last.request.url.params)
    assert params == {
        "page": "1",
        "limit": "10",
        "view": "full",
        "source": "zernio",
        "includeHidden": "false",
        "sortBy": "scheduled-desc",
    }


@respx.mock
async def test_posts_list_clamps_page_to_one() -> None:
    route = _mock_posts()

    _, text = await _call("posts_list", {"page": 0})

    assert route.calls.last.request.url.params["page"] == "1"
    assert text == "No posts found."


@respx.mock
async def test_posts_list_past_the_last_page_says_which_page_is_empty() -> None:
    _mock_posts([], {"page": 4, "pages": 3})

    _, text = await _call("posts_list", {"page": 4, "platform": "instagram"})

    assert text == "No posts on page 4 with platform=instagram."


_ONE_POST = [{"_id": "p1", "content": "hello", "status": "scheduled", "platforms": []}]


@pytest.mark.parametrize(
    "pagination",
    [None, {"page": 3, "pages": 3}, {"page": 1}],
    ids=["no-pagination", "last-page", "no-page-count"],
)
@respx.mock
async def test_posts_list_names_no_next_page_when_there_is_none(
    pagination: dict | None,
) -> None:
    respx.get(f"{API}/v1/posts").mock(
        return_value=httpx.Response(
            200,
            json={"posts": _ONE_POST}
            if pagination is None
            else {"posts": _ONE_POST, "pagination": pagination},
        )
    )

    _, text = await _call("posts_list", {"page": (pagination or {}).get("page", 1)})

    assert "ID: p1" in text
    assert "More posts exist" not in text


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        (
            {"since": "2026-12-01", "until": "2026-12-02"},
            {"fromDate": "2026-12-01", "toDate": "2026-12-02"},
        ),
        (
            {"after": "2026-12-01", "before": "2026-12-02"},
            {"fromDate": "2026-12-01", "toDate": "2026-12-02"},
        ),
        (
            {"startDate": "2026-12-01", "endDate": "2026-12-02"},
            {"fromDate": "2026-12-01", "toDate": "2026-12-02"},
        ),
    ],
)
@respx.mock
async def test_posts_list_takes_the_other_date_aliases(
    arguments: dict, expected: dict
) -> None:
    route = _mock_posts()

    is_error, text = await _call("posts_list", arguments)

    assert not is_error, text
    params = route.calls.last.request.url.params
    for name, value in expected.items():
        assert params[name] == value


@pytest.mark.parametrize(
    ("tool", "arguments", "param", "value"),
    [
        (
            "posts_list",
            {"date_from": "2026-12-01", "dateFrom": "2026-12-01"},
            "fromDate",
            "2026-12-01",
        ),
        (
            "posts_list",
            {"date_from": "2026-12-01", "since": "2026-12-01"},
            "fromDate",
            "2026-12-01",
        ),
        (
            "posts_list",
            {"since": "2026-12-01", "start_date": "2026-12-01"},
            "fromDate",
            "2026-12-01",
        ),
        ("posts_get_post", {"post_id": "post_1", "postId": "post_1"}, None, None),
    ],
)
@respx.mock
async def test_an_alias_with_the_same_value_as_its_parameter_is_dropped(
    tool: str, arguments: dict, param: str | None, value: str | None
) -> None:
    posts = _mock_posts()
    post = respx.get(f"{API}/v1/posts/post_1").mock(
        return_value=httpx.Response(200, json={"post": {"_id": "post_1"}})
    )

    is_error, text = await _call(tool, arguments)

    assert not is_error, text
    if param:
        assert posts.calls.last.request.url.params[param] == value
    else:
        assert post.call_count == 1


@pytest.mark.parametrize(
    ("tool", "arguments", "message"),
    [
        (
            "posts_list",
            {"date_from": "2026-12-01", "since": "2026-11-01"},
            "'date_from' and 'since' both set 'date_from' with different values; send 'date_from' once.",
        ),
        (
            "posts_list",
            {"since": "2026-12-01", "start_date": "2026-11-01"},
            "'since' and 'start_date' both set 'date_from' with different values; send 'date_from' once.",
        ),
        (
            "media_get_media_presigned_url",
            {"filename": "a.jpg", "name": "b.jpg"},
            "'filename' and 'name' both set 'filename' with different values; send 'filename' once.",
        ),
        (
            "accounts_get",
            {"account_id": ACCOUNT_ID, "id": OTHER_ID},
            "'account_id' and 'id' both set 'account_id' with different values; send 'account_id' once.",
        ),
    ],
)
@respx.mock
async def test_an_alias_with_a_different_value_is_refused_naming_both(
    tool: str, arguments: dict, message: str
) -> None:
    is_error, text = await _call(tool, arguments)

    assert is_error
    assert text == message
    assert not respx.calls


@respx.mock
async def test_presigned_url_never_overrides_a_supported_content_type() -> None:
    route = _mock_presign()

    await _call(
        "media_get_media_presigned_url",
        {"filename": "a.mp4", "content_type": "audio/mp4"},
    )

    assert _sent(route)["contentType"] == "audio/mp4"


@pytest.mark.parametrize(
    ("arguments", "content_type"),
    [
        ({"filename": "voice.webm", "content_type": "audio/x-webm"}, "audio/webm"),
        ({"filename": "voice.webm", "content_type": "audio/webm"}, "audio/webm"),
        ({"filename": "clip.webm"}, "video/webm"),
    ],
)
@respx.mock
async def test_presigned_url_keeps_audio_webm_audio(
    arguments: dict, content_type: str
) -> None:
    route = _mock_presign()

    is_error, text = await _call("media_get_media_presigned_url", arguments)

    assert not is_error, text
    assert _sent(route)["contentType"] == content_type


async def test_presigned_url_missing_filename_and_a_bad_size_reports_both() -> None:
    is_error, text = await _call(
        "media_get_media_presigned_url", {"content_type": "image/png", "size": "big"}
    )

    assert is_error
    assert "missing: filename." in text
    assert "Also invalid: size: " in text
    assert "big" not in text


# ---------------------------------------------------------------------------
# call_tool with arguments as a JSON string
# ---------------------------------------------------------------------------


@respx.mock
async def test_call_tool_decodes_arguments_sent_as_a_json_string() -> None:
    route = _mock_posts()

    is_error, text = await _call(
        "call_tool",
        {
            "name": "posts_list",
            "arguments": json.dumps({"accountId": ACCOUNT_ID, "since": "2026-12-01"}),
        },
    )

    assert not is_error, text
    params = route.calls.last.request.url.params
    assert params["accountId"] == ACCOUNT_ID
    assert params["fromDate"] == "2026-12-01"


@respx.mock
async def test_call_tool_takes_a_blank_arguments_string_as_none() -> None:
    route = _mock_posts()

    is_error, text = await _call("call_tool", {"name": "posts_list", "arguments": " "})

    assert not is_error, text
    assert route.call_count == 1


@pytest.mark.parametrize(
    ("encoded", "message"),
    [
        (
            '{"limit": 5',
            "arguments must be a JSON object; got invalid JSON at char 11.",
        ),
        ("[1, 2]", "arguments must be a JSON object; got an array."),
        ('"posts"', "arguments must be a JSON object; got a string."),
        ("5", "arguments must be a JSON object; got a number."),
    ],
)
@respx.mock
async def test_call_tool_refuses_arguments_that_are_not_a_json_object(
    encoded: str, message: str
) -> None:
    is_error, text = await _call(
        "call_tool", {"name": "posts_list", "arguments": encoded}
    )

    assert is_error
    assert text == message
    assert not respx.calls
