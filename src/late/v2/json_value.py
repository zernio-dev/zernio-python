from __future__ import annotations

from typing import TYPE_CHECKING

from typing_extensions import TypeAliasType

if TYPE_CHECKING:
    from typing import TypeAlias

    JsonValue: TypeAlias = (
        "str | int | float | bool | None | list[JsonValue] | dict[str, JsonValue]"
    )
else:
    JsonValue = TypeAliasType(
        "JsonValue",
        str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"],
    )
