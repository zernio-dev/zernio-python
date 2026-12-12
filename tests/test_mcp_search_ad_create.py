"""The ad create tools carry a ~100K-character field reference. Indexed whole, BM25's length normalisation kept
ad_campaigns_create_standalone_ad out of search_tools results for lead form queries (customer feedback, 2026-12-03).
"""

import re

import pytest
from fastmcp import Client
from fastmcp.tools import Tool

from late.mcp.server import (
    _AnnotatedBM25SearchTransform,
    _search_transform,
    _searchable_text,
    mcp,
)


async def _search_names(query: str) -> list[str]:
    async with Client(mcp) as client:
        result = await client.call_tool("search_tools", {"query": query})
    return re.findall(
        r"^### ([a-z0-9]+(?:_[a-z0-9]+)+)$", result.content[0].text, re.MULTILINE
    )


@pytest.mark.parametrize(
    "query",
    [
        "instant form ad",
        "lead ad",
        "lead form ad",
        "create ad with lead form",
        "create a Meta lead ad with an instant form",
        "leadGenFormId",
        "standalone ad",
        "create ad",
        "create_ad",
        "Create ad",
    ],
)
async def test_lead_form_ad_queries_find_the_general_ad_create(query):
    assert "ad_campaigns_create_standalone_ad" in (await _search_names(query))[:3]


@pytest.mark.parametrize(
    "query", ["messaging ad", "click to message ad", "create messaging ad"]
)
async def test_messaging_ad_queries_find_the_messaging_ad_create(query):
    assert (await _search_names(query))[0] == "messaging_ads_create_messaging_ad"


def test_searchable_text_drops_callouts_and_retry_note_but_keeps_platforms():
    tool = Tool(
        name="ad_campaigns_create_standalone_ad",
        description=(
            "Create standalone ad\n\n"
            "General create ad endpoint, also for lead ads and lead form ads.\n\n"
            "**The ad goes live by default**: leaving status out creates every level switched on.\n\n"
            "- Send status: PAUSED to hold it.\n\n"
            "Platforms: meta, google, tiktok\n\n"
            "Safe to retry: an identical call within 24 hours returns the first result.\n\n"
            "Args:\n"
            "    account_id: Account id.\n"
            "Platforms: ignored_inside_args"
        ),
        parameters={"type": "object", "properties": {}},
    )
    text = _searchable_text(tool)
    assert "lead ads and lead form ads" in text
    assert "Platforms: meta, google, tiktok" in text
    assert "goes live by default" not in text
    assert "Safe to retry:" not in text
    assert "ignored_inside_args" not in text


@pytest.mark.parametrize("query", ["lead ad", "lead form ad"])
async def test_lead_ad_queries_survive_truncated_standalone_ad_description(query):
    """When OpenAPI text grows past MAX_TOOL_DESCRIPTION_CHARS and drops the first
    ### heading, the callout and Safe to retry note must not bury standalone ad."""
    async with Client(mcp) as client:
        await client.call_tool("search_tools", {"query": "lead ad"})
    tools = list(_search_transform._visible_tools)
    patched = []
    for tool in tools:
        if tool.name == "ad_campaigns_create_standalone_ad":
            tool = tool.model_copy(
                update={
                    "description": (
                        "Create standalone ad\n\n"
                        "Creates a paid ad with your own creative, building the campaign and ad set "
                        "it needs or adding it to existing ones.\n\n"
                        "This is the general create ad endpoint, also for lead ads and lead form ads "
                        "(instant form ads on Meta, lead gen form ads on LinkedIn): create the lead "
                        "form with POST /v1/ads/lead-forms, then pass its id as `leadGenFormId` with "
                        "`goal: lead_generation` so the ad opens that form.\n\n"
                        "Click-to-Message ads use POST /v1/ads/messaging.\n\n"
                        "**The ad goes live by default**: leaving `status` out creates every level "
                        "switched on, except for Google Performance Max and Demand Gen campaigns "
                        "and The Trade Desk, which are always created paused.\n\n"
                        "- Send `status: PAUSED` to hold it, or `stage: true` to review the create "
                        "before it reaches the network.\n"
                        "- On Meta each ad account takes 30 creates per 5 minutes. `validateOnly` "
                        "checks count against that cap; staging does not, and the confirm counts "
                        "as the create.\n\n"
                        "Platforms: meta, google, tiktok, linkedin, pinterest, x, openai, reddit, "
                        "microsoft, amazon, snapchat, apple\n\n"
                        "Safe to retry: an identical call within 24 hours returns the first result "
                        "instead of creating a second one, and answers 409 while the first is still "
                        "running. To create another on purpose, or if that 409 does not clear, "
                        "change an argument such as the name.\n\n"
                        "Args:\n"
                        "    account_id: Account id (required)"
                    )
                }
            )
        patched.append(tool)

    fresh = _AnnotatedBM25SearchTransform(max_results=_search_transform._max_results)
    names = [t.name for t in await fresh._search(patched, query)]
    assert "ad_campaigns_create_standalone_ad" in names[:3]
