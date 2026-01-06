from dataclasses import dataclass

from pydantic import BaseModel, Field, model_validator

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
class IcebergTableIdentifier:
    namespace: CatalogNamespace
    table: CatalogTableName

    def to_tuple(self) -> tuple[str, str]:
        return (self.namespace.value, self.table.value)


class IcebergConfigProperties(BaseModel):
    catalog_name: str
    namespace: str
    table: str
    warehouse: str
    jdbc_uri: str
    s3: S3Config
    trino: TrinoConfig
    catalog_parameters: dict[str, str] = Field(default_factory=dict)
    catalog_namespace: CatalogNamespace | None = Field(default=None)
    catalog_table_name: CatalogTableName | None = Field(default=None)
    iceberg_table_identifier: IcebergTableIdentifier | None = Field(default=None)

    @model_validator(mode="after")
    def _post_construct(self) -> "IcebergConfigProperties":
        self.catalog_parameters = {
            "type": "sql",
            "uri": self.jdbc_uri,
            "warehouse": self.warehouse,
            "s3.endpoint": self.s3.endpoint,
            "s3.region": self.s3.region,
            "s3.access-key-id": self.s3.access_key,
            "s3.secret-access-key": self.s3.secret_key,
            "s3.path-style-access": str(self.s3.path_style).lower(),
        }
        self.catalog_namespace = CatalogNamespace(value=self.namespace)
        self.catalog_table_name = CatalogTableName(value=self.table)
        self.iceberg_table_identifier = IcebergTableIdentifier(
            namespace=self.catalog_namespace, table=self.catalog_table_name
        )
        return self
