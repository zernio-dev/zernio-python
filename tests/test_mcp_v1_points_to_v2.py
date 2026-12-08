from __future__ import annotations

from fastmcp import Client

from late.mcp import server
from late.mcp.chatgpt_server import chatgpt_mcp
from late.mcp.hubspot import HUBSPOT_INSTRUCTIONS
from late.mcp.resources import V2_NOTICE

V2_SERVER_URL = "https://mcp.zernio.com/v2/mcp"
MIGRATION_GUIDE_URL = (
    "https://docs.zernio.com/resources/migrations/migrate-sdk-and-mcp-to-v2"
)


def test_the_notice_names_the_v2_server_the_guide_and_the_end_of_support() -> None:
    assert V2_SERVER_URL in V2_NOTICE
    assert MIGRATION_GUIDE_URL in V2_NOTICE
    assert "deprecated" in V2_NOTICE
    assert "support ends on March 7, 2027" in V2_NOTICE


def test_mcp_instructions_end_with_the_v2_notice() -> None:
    instructions = server.mcp.instructions or ""

    assert instructions.endswith(V2_NOTICE)
    assert instructions.startswith("\nZernio is marketing infrastructure for agents")


async def test_zernio_overview_tells_agents_about_v2() -> None:
    async with Client(server.mcp) as client:
        result = await client.call_tool("zernio_overview", {})

    assert V2_NOTICE in result.content[0].text


async def test_the_overview_resource_tells_agents_about_v2() -> None:
    async with Client(server.mcp) as client:
        contents = await client.read_resource("zernio://docs/overview")

    assert V2_NOTICE in contents[0].text


def test_hubspot_and_chatgpt_instructions_stay_without_the_notice() -> None:
    assert V2_SERVER_URL not in HUBSPOT_INSTRUCTIONS
    assert V2_SERVER_URL not in (chatgpt_mcp.instructions or "")
