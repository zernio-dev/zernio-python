"""Spec context (operation description, x-platforms, enums) must reach MCP tools."""

import asyncio
import importlib
from pathlib import Path
from typing import Any, Literal
from unittest.mock import Mock

import pytest
from fastmcp import FastMCP


@pytest.fixture
def generator(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    return importlib.import_module("generate_mcp_tools")


def _register_probe(
    generator,
    operation: dict[str, Any],
    *,
    spec: dict[str, Any] | None = None,
    client: Mock | None = None,
):
    handler = generator.generate_tool_handler(
        "probe_tool",
        "probe",
        "probe",
        operation["summary"],
        generator.extract_parameters(operation, spec),
        True,
        operation["summary"],
        operation.get("description", ""),
        operation.get("x-platforms", []),
    )
    source = "\n".join(
        ["def register(mcp, _get_client):"]
        + [f"    {line}" if line.strip() else "" for line in handler.split("\n")]
    )
    namespace: dict[str, Any] = {
        "Any": Any,
        "Literal": Literal,
        "ToolAnnotations": __import__("mcp.types").types.ToolAnnotations,
        "_format_response": lambda _response: "ok",
    }
    exec(compile(source, "<generated-probe>", "exec"), namespace)
    mcp = FastMCP("probe")
    namespace["register"](mcp, lambda: client)
    return mcp


GOOGLE_ONLY_OPERATION = {
    "summary": "Read a Google campaign's targeting",
    "description": 'Google only; every other platform returns 501.\nQuotes " and a backslash \\ survive.',
    "x-platforms": ["google"],
    "parameters": [
        {
            "name": "campaignId",
            "in": "path",
            "required": True,
            "schema": {"type": "string"},
            "description": "Campaign id",
        },
        {
            "name": "platform",
            "in": "query",
            "schema": {"type": "string", "enum": ["google"]},
        },
    ],
}


def test_tool_description_carries_the_operation_description_and_platforms(generator):
    mcp = _register_probe(generator, GOOGLE_ONLY_OPERATION)
    tool = asyncio.run(mcp.list_tools())[0]

    assert tool.description == (
        "Read a Google campaign's targeting\n\n"
        "Google only; every other platform returns 501.\n"
        'Quotes " and a backslash \\ survive.\n\n'
        "Platforms: google"
    )
    assert (
        tool.parameters["properties"]["campaign_id"]["description"]
        == "Campaign id (required)"
    )


def test_a_value_outside_a_string_enum_is_rejected_before_the_api_is_called(generator):
    mcp = _register_probe(generator, GOOGLE_ONLY_OPERATION)

    with pytest.raises(Exception, match="Input should be 'google'"):
        asyncio.run(
            mcp.call_tool(
                "probe_tool", {"campaign_id": "619014164", "platform": "linkedin"}
            )
        )


ADS_LIST_OPERATION = {
    "summary": "List campaigns",
    "x-platforms": ["meta", "google", "x"],
    "parameters": [
        {
            "name": "platform",
            "in": "query",
            "schema": {"type": "string", "enum": ["facebook", "instagram", "google", "twitter"]},
        },
    ],
}


def test_platforms_line_lists_the_platform_enum_when_x_platforms_disagrees(generator):
    mcp = _register_probe(generator, ADS_LIST_OPERATION)
    tool = asyncio.run(mcp.list_tools())[0]

    assert tool.description.startswith(
        "List campaigns\n\n"
        "Platforms (the platform parameter takes): facebook, instagram, google, twitter\n\n"
        "Args:"
    )
    with pytest.raises(Exception, match="Input should be 'facebook'"):
        asyncio.run(mcp.call_tool("probe_tool", {"platform": "meta"}))


def test_platforms_line_keeps_x_platforms_without_a_platform_enum(generator):
    operation = {"summary": "List leads", "x-platforms": ["meta", "linkedin"], "parameters": []}
    mcp = _register_probe(generator, operation)
    tool = asyncio.run(mcp.list_tools())[0]

    assert tool.description == "List leads\n\nPlatforms: meta, linkedin"


def test_long_operation_descriptions_are_capped(generator):
    lines = generator.build_tool_description_lines("Summary", "word " * 1000, [])

    description = "\n".join(lines[2:])
    assert len(description) <= generator.MAX_TOOL_DESCRIPTION_CHARS + len(" ...")
    assert description.endswith(" ...")


def test_non_string_enums_keep_their_plain_type(generator):
    assert generator._string_enum_literal({"type": "integer", "enum": [1, 2]}) is None
    assert generator._string_enum_literal({"type": "string"}) is None
    assert (
        generator._string_enum_literal({"type": "string", "enum": ["a", None]})
        == "Literal['a']"
    )


BULK_OPERATION = {
    "summary": "Pause or resume many campaigns",
    "requestBody": {
        "content": {
            "application/json": {
                "schema": {
                    "type": "object",
                    "required": ["campaigns"],
                    "properties": {
                        "campaigns": {
                            "type": "array",
                            "description": "Campaigns to update.",
                            "items": {
                                "type": "object",
                                "required": ["platformCampaignId", "platform"],
                                "properties": {
                                    "platformCampaignId": {
                                        "type": "string",
                                        "description": "The campaign id on the ad platform.",
                                    },
                                    "platform": {"type": "string", "enum": ["google", "facebook"]},
                                    "labels": {"type": "array", "items": {"type": "string"}},
                                },
                            },
                        },
                    },
                }
            }
        }
    },
}


def test_array_of_objects_params_name_their_item_fields(generator):
    mcp = _register_probe(generator, BULK_OPERATION)
    tool = asyncio.run(mcp.list_tools())[0]

    assert tool.parameters["properties"]["campaigns"]["description"] == (
        "Campaigns to update. Each item is an object with keys: "
        "platformCampaignId (string, required) - The campaign id on the ad platform.; "
        "platform (one of: google, facebook; required); "
        "labels (list of string) (required)"
    )


def test_nested_field_summary_is_empty_for_scalars_and_scalar_lists(generator):
    assert generator.describe_nested_fields({"type": "string"}, {}) == ""
    assert generator.describe_nested_fields({"type": "array", "items": {"type": "string"}}, {}) == ""


def test_object_params_name_their_fields(generator):
    schema = {"type": "object", "properties": {"amount": {"type": "number"}}}
    assert generator.describe_nested_fields(schema, {}) == "Object with keys: amount (number)"


def test_referenced_path_parameter_reaches_the_tool_and_the_sdk_call(generator):
    spec = {
        "components": {
            "parameters": {
                "AccountId": {
                    "name": "accountId",
                    "in": "path",
                    "required": True,
                    "schema": {"type": "string"},
                }
            }
        }
    }
    operation = {
        "summary": "Read the probe status",
        "parameters": [{"$ref": "#/components/parameters/AccountId"}],
    }
    client = Mock()
    mcp = _register_probe(generator, operation, spec=spec, client=client)
    tool = asyncio.run(mcp.list_tools())[0]

    assert tool.parameters["required"] == ["account_id"]

    asyncio.run(mcp.call_tool("probe_tool", {"account_id": "acc_1"}))

    client.probe.probe.assert_called_once_with(account_id="acc_1")


def test_agent_descriptions_replace_the_spec_reference_text(generator):
    long_text = "word " * 400
    params = [
        {"name": "buttons", "description": long_text},
        {"name": "subject", "description": long_text},
    ]

    trimmed = {p["name"]: p["description"] for p in generator._with_agent_descriptions("sendInboxMessage", params)}

    assert trimmed["buttons"] == generator.AGENT_PARAM_DESCRIPTIONS["sendInboxMessage"]["buttons"]
    assert len(trimmed["subject"]) <= generator.MAX_TRIMMED_PARAM_DESCRIPTION_CHARS + len(" ...")
    assert generator._with_agent_descriptions("listPosts", params) == params


def test_every_agent_param_description_names_a_real_parameter(generator):
    import yaml

    spec = yaml.safe_load((Path(__file__).resolve().parents[1] / "openapi.yaml").read_text())
    operations = {
        op["operationId"]: (op, path_item)
        for path_item in spec["paths"].values()
        for op in path_item.values()
        if isinstance(op, dict) and "operationId" in op
    }
    for operation_id, overrides in generator.AGENT_PARAM_DESCRIPTIONS.items():
        operation, path_item = operations[operation_id]
        names = {p["name"] for p in generator.extract_parameters(operation, spec, path_item)}
        assert set(overrides) <= names, operation_id


def test_the_dm_send_tool_definition_stays_small():
    from late.mcp.generated_tools import register_generated_tools

    mcp = FastMCP("probe")
    register_generated_tools(mcp, lambda: None)
    tool = {t.name: t for t in asyncio.run(mcp.list_tools())}["messages_send_inbox_message"]

    assert "https://docs.zernio.com/messages/send-inbox-message" in tool.description
    assert len(tool.description) + len(str(tool.parameters)) < 10_000


def test_the_upload_url_tool_steers_agents_to_the_right_media_path():
    from late.mcp.generated_tools import register_generated_tools

    mcp = FastMCP("probe")
    register_generated_tools(mcp, lambda: None)
    tool = {t.name: t for t in asyncio.run(mcp.list_tools())}["media_get_media_presigned_url"]

    # A public URL needs no upload, a file on the user's device has its own tool,
    # and the PUT spells out the flags that make it work first time.
    assert "media_urls" in tool.description
    assert "media_generate_upload_link" in tool.description
    assert "curl -T" in tool.description
    assert "Content-Type" in tool.description
    assert len(tool.description) < 1000


def _described(generator, schema: dict[str, Any], description: str = "", operation_id: str = "probe") -> str:
    operation = {
        "parameters": [{"name": "limit", "in": "query", "schema": schema, "description": description}]
    }
    params = generator._with_number_ranges(operation_id, generator.extract_parameters(operation))
    return params[0]["description"]


@pytest.mark.parametrize(
    ("schema", "description", "expected"),
    [
        ({"type": "integer", "minimum": 0, "maximum": 25}, "How many posts.", "0 to 25. How many posts."),
        ({"type": "integer", "maximum": 200}, "", "At most 200."),
        ({"type": "integer", "minimum": 1}, "Page size.", "Page size."),
        ({"type": "integer", "minimum": 1, "maximum": 25000}, "Up to 25,000 rows.", "Up to 25,000 rows."),
        ({"type": "integer", "minimum": 1, "maximum": 100}, "Costs 1000.", "1 to 100. Costs 1000."),
    ],
)
def test_a_number_argument_opens_with_the_range_the_api_accepts(generator, schema, description, expected):
    assert _described(generator, schema, description) == expected


def test_a_clamped_page_size_keeps_its_own_maximum(generator):
    operation_id = next(iter(generator.LISTING_PAGE_SIZES))
    schema = {"type": "integer", "minimum": 1, "maximum": 500}

    assert _described(generator, schema, "Page size.", operation_id) == "Page size."


def test_chatgpt_sees_how_many_posts_the_dashboard_takes():
    from late.mcp.chatgpt_tools import _ListedToolsOnly
    from late.mcp.generated_tools import register_generated_tools

    mcp = FastMCP("chatgpt")
    register_generated_tools(_ListedToolsOnly(mcp, ["analytics_get_analytics_dashboard"]), lambda: None)
    [tool] = asyncio.run(mcp.list_tools())

    assert "top_posts: 0 to 25." in tool.description
    assert "recent_posts: 0 to 25." in tool.description


@pytest.mark.parametrize(("asked", "sent"), [(50, 25), (25, 25), (0, 0)])
def test_the_dashboard_lowers_a_post_count_above_the_maximum(asked, sent):
    from late.mcp.generated_tools import register_generated_tools

    client = Mock()
    client.analytics.get_analytics_dashboard.return_value = {}
    mcp = FastMCP("probe")
    register_generated_tools(mcp, lambda: client)
    asyncio.run(
        mcp.call_tool(
            "analytics_get_analytics_dashboard",
            {"from_date": "2026-12-01", "to_date": "2026-12-31", "top_posts": asked, "recent_posts": asked},
        )
    )

    sent_arguments = client.analytics.get_analytics_dashboard.call_args.kwargs
    assert (sent_arguments["top_posts"], sent_arguments["recent_posts"]) == (sent, sent)
