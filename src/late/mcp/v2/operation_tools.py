from __future__ import annotations

from typing import TYPE_CHECKING

from fastmcp.exceptions import McpError
from fastmcp.server.transforms import GetToolNext, Transform
from mcp.types import INVALID_PARAMS

from late.mcp.requested_tools import (
    ALL_TOOLS,
    closest_names,
    requested_tools,
    unknown_tools_message,
)
from late.mcp.v2.input_schema import tool_name

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

    from fastmcp.resources import Resource, ResourceTemplate
    from fastmcp.server.context import Context
    from fastmcp.server.transforms import (
        GetResourceNext,
        GetResourceTemplateNext,
    )
    from fastmcp.tools import Tool
    from fastmcp.utilities.versions import VersionSpec

    from late.mcp.middleware.tool_guidance import ExplicitTools
    from late.mcp.v2.spec import Operation


class OperationToolsTransform(Transform):
    def __init__(
        self,
        *,
        operations: Mapping[str, Operation],
        tool_of: Callable[[Operation], Tool],
        other_tools: Sequence[str],
        explicit_tools: ExplicitTools = lambda: None,
    ) -> None:
        super().__init__()
        self._explicit_tools = explicit_tools
        self._operation_by_tool = {
            tool_name(operation_id): operation
            for operation_id, operation in operations.items()
        }
        self._tool_of = tool_of
        self._known_names = [*other_tools, *self._operation_by_tool]
        self._served: dict[str, Tool] = {}

    def operation_tool(self, name: str) -> Tool | None:
        operation = self._operation_by_tool.get(name)
        if operation is None:
            return None
        if name not in self._served:
            self._served[name] = self._tool_of(operation)
        return self._served[name]

    async def list_tools(self, tools: Sequence[Tool]) -> Sequence[Tool]:
        explicit = self._explicit_tools()
        if explicit is not None:
            return self._named_tools(tools, explicit)
        requested = requested_tools()
        if requested is None:
            return tools
        by_name = {tool.name: tool for tool in tools}
        if requested == [ALL_TOOLS]:
            return [*tools, *self._unlisted_operation_tools(by_name)]
        selected = {
            name: by_name.get(name) or self.operation_tool(name) for name in requested
        }
        unknown = [name for name, tool in selected.items() if tool is None]
        if unknown:
            message = unknown_tools_message(
                unknown, [*by_name, *self._operation_by_tool]
            )
            raise McpError(code=INVALID_PARAMS, message=message)
        return [tool for tool in selected.values() if tool is not None]

    def _named_tools(self, tools: Sequence[Tool], names: Sequence[str]) -> list[Tool]:
        by_name = {tool.name: tool for tool in tools}
        named = [by_name.get(name) or self.operation_tool(name) for name in names]
        return [tool for tool in named if tool is not None]

    def _unlisted_operation_tools(self, listed: Mapping[str, Tool]) -> list[Tool]:
        names = [name for name in self._operation_by_tool if name not in listed]
        return [
            tool for name in names if (tool := self.operation_tool(name)) is not None
        ]

    async def get_tool(
        self, name: str, call_next: GetToolNext, *, version: VersionSpec | None = None
    ) -> Tool | None:
        explicit = self._explicit_tools()
        if explicit is not None and name not in explicit:
            return None
        tool = await call_next(name, version=version)
        return tool if tool is not None else self.operation_tool(name)

    async def list_resources(self, resources: Sequence[Resource]) -> Sequence[Resource]:
        return [] if self._explicit_tools() is not None else resources

    async def get_resource(
        self,
        uri: str,
        call_next: GetResourceNext,
        *,
        version: VersionSpec | None = None,
    ) -> Resource | None:
        if self._explicit_tools() is not None:
            return None
        return await call_next(uri, version=version)

    async def list_resource_templates(
        self, templates: Sequence[ResourceTemplate]
    ) -> Sequence[ResourceTemplate]:
        return [] if self._explicit_tools() is not None else templates

    async def get_resource_template(
        self,
        uri: str,
        call_next: GetResourceTemplateNext,
        *,
        version: VersionSpec | None = None,
    ) -> ResourceTemplate | None:
        if self._explicit_tools() is not None:
            return None
        return await call_next(uri, version=version)

    async def closest_tools(self, name: str, _ctx: Context | None) -> list[str]:
        return closest_names(name, self._known_names)
