from pydantic import BaseModel, ConfigDict, model_validator

from app.infrastructure.utils.model_validator import NonEmptyStr

from app.infrastructure.iceberg.catalog_properties import (
    CatalogProperties,
)
from app.infrastructure.iceberg.spark_properties import (
    SparkProperties,
)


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

    namespace: CatalogNamespace
    table: CatalogTableName

    def to_tuple(self) -> tuple[str, str]:
        return (self.namespace.value, self.table.value)


class IcebergProperties(BaseModel):
    model_config = ConfigDict(frozen=True)

    catalog: CatalogProperties
    namespace: NonEmptyStr
    table: NonEmptyStr
    format_version: int
    spark: SparkProperties
    catalog_namespace: CatalogNamespace | None = None
    catalog_table_name: CatalogTableName | None = None
    iceberg_table_identifier: TableIdentifier | None = None
    full_table_name: str | None = None

    @model_validator(mode="after")
    def _post_construct(self) -> "IcebergProperties":
        catalog_namespace = CatalogNamespace(value=self.namespace)
        catalog_table_name = CatalogTableName(value=self.table)
        table_identifier = TableIdentifier(
            namespace=catalog_namespace, table=catalog_table_name
        )
        full_table_name = f"{self.catalog.name}.{self.namespace}.{self.table}"
        return self.model_copy(
            update={
                "catalog_namespace": catalog_namespace,
                "catalog_table_name": catalog_table_name,
                "iceberg_table_identifier": table_identifier,
                "full_table_name": full_table_name,
            }
        )
