from pydantic import BaseModel, ConfigDict, model_validator

from pydantic import BaseModel, ConfigDict, model_validator

from app.infrastructure.utils.model_validator import NonEmptyStr


class CatalogNamespace(BaseModel):
    model_config = ConfigDict(frozen=True)

    value: NonEmptyStr

    def to_tuple(self) -> tuple[str, ...]:
        return (self.value,)


class CatalogTableName(BaseModel):
    model_config = ConfigDict(frozen=True)

    value: NonEmptyStr


class TableIdentifier(BaseModel):
    model_config = ConfigDict(frozen=True)

    catalog_name: NonEmptyStr
    namespace: CatalogNamespace
    table: CatalogTableName
    full_table_name: str | None = None

    def to_tuple(self) -> tuple[str, str]:
        return (self.namespace.value, self.table.value)

    @model_validator(mode="after")
    def _post_construct(self) -> "TableIdentifier":
        full_table_name = (
            f"{self.catalog_name}.{self.namespace.value}.{self.table.value}"
        )
        return self.model_copy(update={"full_table_name": full_table_name})


__all__ = ["CatalogNamespace", "CatalogTableName", "TableIdentifier"]
