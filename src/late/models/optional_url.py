"""URL type of the optional URL fields in the generated models."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import AnyUrl, BeforeValidator


def _blank_as_none(value: Any) -> Any:
    return None if isinstance(value, str) and not value.strip() else value


# The API can answer "" for a URL that is not set. AnyUrl rejects it, and one such
# field would fail the whole response, so a blank URL reads as None.
OptionalUrl = Annotated[AnyUrl | None, BeforeValidator(_blank_as_none)]
