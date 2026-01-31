from pydantic import BaseModel, ConfigDict

from app.infrastructure.iceberg.catalog_namespace import CatalogNamespace
from app.infrastructure.iceberg.catalog_table_name import CatalogTableName


class TableIdentifier(BaseModel):
    model_config = ConfigDict(frozen=True)

    namespace: CatalogNamespace
    table: CatalogTableName

    def to_tuple(self) -> tuple[str, str]:
        return (self.namespace.value, self.table.value)


__all__ = ["TableIdentifier"]
