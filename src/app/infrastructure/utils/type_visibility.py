from typing import Annotated, TypeVar

from pydantic import Field

ValueT = TypeVar("ValueT")

Private = Annotated[ValueT, Field(exclude=True)]


class type_visibility:
    Private = Private


__all__ = ["Private", "type_visibility"]
