from pydantic import BaseModel, ConfigDict

from app.infrastructure.utils.model_validator import NonEmptyStr


class CatalogNamespace(BaseModel):
    model_config = ConfigDict(frozen=True)

    value: NonEmptyStr

    def to_tuple(self) -> tuple[str, ...]:
        return (self.value,)


__all__ = ["CatalogNamespace"]
