from pydantic import BaseModel, ConfigDict

from app.infrastructure.utils.model_validator import NonEmptyStr


class CatalogTableName(BaseModel):
    model_config = ConfigDict(frozen=True)

    value: NonEmptyStr


__all__ = ["CatalogTableName"]
