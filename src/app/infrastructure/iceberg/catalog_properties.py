from pydantic import BaseModel, ConfigDict

from pydantic import BaseModel, ConfigDict, model_validator

from app.infrastructure.iceberg.table_identifier import (
    CatalogNamespace,
    CatalogTableName,
    TableIdentifier,
)
from app.infrastructure.utils.model_validator import NonEmptyStr
from app.infrastructure.utils.type_visibility import Private


class CatalogProperties(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: Private[NonEmptyStr]
    namespace: Private[CatalogNamespace]
    table: Private[CatalogTableName]
    table_identifier: TableIdentifier | None = None

    @model_validator(mode="after")
    def _post_construct(self) -> "CatalogProperties":
        table_identifier = TableIdentifier(
            catalog_name=self.name,
            namespace=self.namespace,
            table=self.table,
        )
        return self.model_copy(update={"table_identifier": table_identifier})
