from pydantic import BaseModel, ConfigDict, model_validator

from app.infrastructure.iceberg.catalog_namespace import CatalogNamespace
from app.infrastructure.iceberg.catalog_properties import CatalogProperties
from app.infrastructure.iceberg.catalog_table_name import CatalogTableName
from app.infrastructure.iceberg.spark_properties import SparkProperties
from app.infrastructure.iceberg.table_identifier import TableIdentifier


class IcebergSettings(BaseModel):
    model_config = ConfigDict(frozen=True)

    catalog: CatalogProperties
    namespace: CatalogNamespace
    table: CatalogTableName
    format_version: int
    spark: SparkProperties
    table_identifier: TableIdentifier | None = None
    full_table_name: str | None = None

    @model_validator(mode="after")
    def _post_construct(self) -> "IcebergSettings":
        table_identifier = TableIdentifier(namespace=self.namespace, table=self.table)
        full_table_name = (
            f"{self.catalog.name}.{self.namespace.value}.{self.table.value}"
        )
        return self.model_copy(
            update={
                "table_identifier": table_identifier,
                "full_table_name": full_table_name,
            }
        )


__all__ = ["IcebergSettings"]
