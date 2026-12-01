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
    ["edit inbox message", "edit a message in an inbox conversation", "edit inbox messages"],
)
async def test_a_query_spelling_out_a_hidden_tool_finds_it_first(query):
    assert (await _search_names(query))[0] == "messages_edit_inbox_message"


async def test_two_word_actions_keep_the_text_ranking():
    # "get" + "post" would name posts_get_post; comment queries must not lead with it.
    assert (await _search_names("get comments on a post"))[0] != "posts_get_post"


def test_instructions_name_the_dm_send_tool():
    assert "messages_send_inbox_message" in mcp.instructions
