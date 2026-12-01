"""In search_tools results, a `### ` line must only ever start a tool.

Tool descriptions carry their own headings ("### Platform support"). Left as-is in the flat markdown, a client
that splits results on headings read them as tools and attached messages_create_inbox_conversation's
participant_id/participant_username to messages_send_inbox_message (Grok client, 2026-11-17).
"""

import re

from fastmcp import Client

from late.mcp.server import mcp


async def _search(query: str) -> str:
    async with Client(mcp) as client:
        result = await client.call_tool("search_tools", {"query": query})
    return "\n".join(getattr(item, "text", "") for item in result.content)


async def test_every_result_heading_is_a_tool_name():
    for query in ("send message", "reply to conversation", "inbox message"):
        text = await _search(query)
        headings = re.findall(r"^### (.+)$", text, re.MULTILINE)
        assert headings, query
        assert all(re.fullmatch(r"[a-z0-9_]+", heading) for heading in headings), (
            query,
            headings,
        )


async def test_a_tool_section_lists_only_its_own_parameters():
    # messages_send_inbox_message is pinned now, so the conversation-creating
    # sibling, whose description also carries headings, holds the regression.
    text = await _search("create inbox conversation")
    section = re.search(
        r"^### messages_create_inbox_conversation\n(.*?)(?=^### |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    assert section is not None
    params = re.findall(r"^- `([a-z_]+)`", section.group(1), re.MULTILINE)
    assert params[:2] == ["account_id", "participant_id"]
    assert "conversation_id" not in params
