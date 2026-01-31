from dataclasses import dataclass
from urllib.parse import urlparse

from pydantic import BaseModel, ConfigDict, Field, model_validator

from playground_iceberg_python.config.s3_config import S3Config
from playground_iceberg_python.infrastructure.iceberg.catalog.catalog_properties import (
    CatalogProperties,
)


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


class IcebergProperties(BaseModel):
    model_config = ConfigDict(frozen=True)

    catalog_name: str
    namespace: str
    table: str
    warehouse: str
    jdbc_uri: str
    format_version: int
    s3: S3Config
    catalog_parameters: dict[str, str] = Field(default_factory=dict)
    catalog_properties: CatalogProperties | None = None
    catalog_namespace: CatalogNamespace | None = None
    catalog_table_name: CatalogTableName | None = None
    iceberg_table_identifier: TableIdentifier | None = None
    spark_jdbc_uri: str | None = None
    jdbc_user: str | None = None
    jdbc_password: str | None = None
    full_table_name: str | None = None

    @model_validator(mode="after")
    def _post_construct(self) -> "IcebergProperties":
        raw_jdbc = self.jdbc_uri[5:] if self.jdbc_uri.startswith("jdbc:") else self.jdbc_uri
        parsed_jdbc = urlparse(raw_jdbc)
        jdbc_user = parsed_jdbc.username or ""
        jdbc_password = parsed_jdbc.password or ""
        host = parsed_jdbc.hostname or ""
        port = f":{parsed_jdbc.port}" if parsed_jdbc.port else ""
        path = parsed_jdbc.path or ""
        spark_jdbc_uri = f"jdbc:{parsed_jdbc.scheme}://{host}{port}{path}"
        catalog_parameters = {
            "type": "jdbc",
            "uri": spark_jdbc_uri,
            "warehouse": self.warehouse,
            "s3.endpoint": self.s3.endpoint,
            "s3.region": self.s3.region,
            "s3.access-key-id": self.s3.access_key,
            "s3.secret-access-key": self.s3.secret_key,
            "s3.path-style-access": str(self.s3.path_style).lower(),
        }
        catalog_properties = CatalogProperties(
            name=self.catalog_name,
            uri=spark_jdbc_uri,
            warehouse=self.warehouse,
            parameters=catalog_parameters,
        )
        catalog_namespace = CatalogNamespace(value=self.namespace)
        catalog_table_name = CatalogTableName(value=self.table)
        table_identifier = TableIdentifier(namespace=catalog_namespace, table=catalog_table_name)
        full_table_name = f"{self.catalog_name}.{self.namespace}.{self.table}"
        return self.model_copy(
            update={
                "catalog_parameters": catalog_parameters,
                "catalog_properties": catalog_properties,
                "catalog_namespace": catalog_namespace,
                "catalog_table_name": catalog_table_name,
                "iceberg_table_identifier": table_identifier,
                "spark_jdbc_uri": spark_jdbc_uri,
                "jdbc_user": jdbc_user,
                "jdbc_password": jdbc_password,
                "full_table_name": full_table_name,
            }
        )
