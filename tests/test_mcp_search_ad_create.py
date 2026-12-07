"""The ad create tools carry a ~100K-character field reference. Indexed whole, BM25's length normalisation kept
ad_campaigns_create_standalone_ad out of search_tools results for lead form queries (customer feedback, 2026-12-03).
"""

import re

import pytest
from fastmcp import Client

from late.mcp.server import mcp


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
