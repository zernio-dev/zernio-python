from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from fastmcp.server.transforms import GetToolNext, Transform

from late.mcp.requested_tools import (
    ALL_TOOLS,
    TOOLS_QUERY_PARAM,
    closest_names,
    requested_tools,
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


MAX_NAMED_TOOLS = 50
MAX_SUGGESTED_UNKNOWN = 10


@dataclass(frozen=True)
class NamedTools:
    names: list[str]
    unknown: list[str]
    over_cap: list[str]


@dataclass(frozen=True)
class AppToolNames:
    widgets: Sequence[str] = ()
    app_only: Sequence[str] = ()


class OperationToolsTransform(Transform):
    def __init__(
        self,
        *,
        operations: Mapping[str, Operation],
        tool_of: Callable[[Operation], Tool],
        other_tools: Sequence[str],
        always_listed: Sequence[str] = (),
        explicit_tools: ExplicitTools = lambda: None,
        app_tools: AppToolNames | None = None,
    ) -> None:
        super().__init__()
        self._explicit_tools = explicit_tools
        self._always_listed = always_listed
        self._operation_by_tool = {
            tool_name(operation_id): operation
            for operation_id, operation in operations.items()
        }
        self._tool_by_operation_id = {
            operation_id: tool_name(operation_id) for operation_id in operations
        }
        self._tool_of = tool_of
        self._app_tools = app_tools or AppToolNames()
        self._known = frozenset([*other_tools, *self._operation_by_tool])
        self._known_names = [
            name
            for name in [*other_tools, *self._operation_by_tool]
            if name not in self._app_tools.app_only
        ]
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
        named = self.named_tools(requested).names
        listed = [
            *named,
            *(
                name
                for name in [*self._always_listed, *self._app_only_for(named)]
                if name not in named
            ),
        ]
        return [
            tool
            for name in listed
            if (tool := by_name.get(name) or self.operation_tool(name)) is not None
        ]

    def _app_only_for(self, named: Sequence[str]) -> Sequence[str]:
        if any(name in self._app_tools.widgets for name in named):
            return self._app_tools.app_only
        return ()

    def named_tools(self, requested: Sequence[str]) -> NamedTools:
        names: list[str] = []
        unknown: list[str] = []
        for name in requested:
            resolved = self._resolved_name(name)
            if resolved is None:
                unknown.append(name)
            elif resolved not in names:
                names.append(resolved)
        return NamedTools(
            names=names[:MAX_NAMED_TOOLS],
            unknown=unknown,
            over_cap=names[MAX_NAMED_TOOLS:],
        )

    def _resolved_name(self, name: str) -> str | None:
        if name in self._known:
            return name
        return self._tool_by_operation_id.get(name)

    def skipped_tools_notice(self, reachable: Callable[[object], bool]) -> str | None:
        requested = requested_tools()
        if requested is None or requested == [ALL_TOOLS]:
            return None
        if self._explicit_tools() is not None:
            return None
        named = self.named_tools(requested)
        unreachable = [
            name
            for name in named.names
            if (operation := self._operation_by_tool.get(name)) is not None
            and not reachable(operation.operation_id)
        ]
        skipped = [
            *(
                self._unknown_line(name)
                for name in named.unknown[:MAX_SUGGESTED_UNKNOWN]
            ),
            *(f"{name} (unknown)" for name in named.unknown[MAX_SUGGESTED_UNKNOWN:]),
            *(f"{name} (this sign-in cannot call it)" for name in unreachable),
            *(
                f"{name} (over the limit of {MAX_NAMED_TOOLS})"
                for name in named.over_cap
            ),
        ]
        if not skipped:
            return None
        return (
            f"?{TOOLS_QUERY_PARAM}= on this connection skipped: {'; '.join(skipped)}. "
            "The other named tools, search_operations and call_operation are listed."
        )

    def _unknown_line(self, name: str) -> str:
        closest = closest_names(name, self._known_names)
        hint = f", closest: {', '.join(closest)}" if closest else ""
        return f"{name} (unknown{hint})"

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
