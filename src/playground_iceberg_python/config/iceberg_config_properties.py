from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict, Field, model_validator

from playground_iceberg_python.config.s3_config import S3Config
from playground_iceberg_python.config.trino_config import TrinoConfig


@dataclass(frozen=True)
class CatalogNamespace:
    value: str

    def to_tuple(self) -> tuple[str, ...]:
        return (self.value,)


@dataclass(frozen=True)
class CatalogTableName:
    value: str


@dataclass(frozen=True)
class TableIdentifier:
    namespace: CatalogNamespace
    table: CatalogTableName

    def to_tuple(self) -> tuple[str, str]:
        return (self.namespace.value, self.table.value)


class IcebergConfigProperties(BaseModel):
    model_config = ConfigDict(frozen=True)

    catalog_name: str
    namespace: str
    table: str
    warehouse: str
    jdbc_uri: str
    format_version: int
    s3: S3Config
    trino: TrinoConfig
    catalog_parameters: dict[str, str] = Field(default_factory=dict)
    catalog_namespace: CatalogNamespace | None = None
    catalog_table_name: CatalogTableName | None = None
    iceberg_table_identifier: TableIdentifier | None = None

    @model_validator(mode="after")
    def _post_construct(self) -> "IcebergConfigProperties":
        catalog_parameters = {
            "type": "sql",
            "uri": self.jdbc_uri,
            "warehouse": self.warehouse,
            "s3.endpoint": self.s3.endpoint,
            "s3.region": self.s3.region,
            "s3.access-key-id": self.s3.access_key,
            "s3.secret-access-key": self.s3.secret_key,
            "s3.path-style-access": str(self.s3.path_style).lower(),
        }
        catalog_namespace = CatalogNamespace(value=self.namespace)
        catalog_table_name = CatalogTableName(value=self.table)
        table_identifier = TableIdentifier(namespace=catalog_namespace, table=catalog_table_name)
        return self.model_copy(
            update={
                "catalog_parameters": catalog_parameters,
                "catalog_namespace": catalog_namespace,
                "catalog_table_name": catalog_table_name,
                "iceberg_table_identifier": table_identifier,
            }
        )
