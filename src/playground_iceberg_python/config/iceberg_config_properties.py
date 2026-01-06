from pydantic import BaseModel, Field, model_validator

from playground_iceberg_python.config.s3_config import S3Config
from playground_iceberg_python.config.iceberg_table_identifier import IcebergTableIdentifier
from playground_iceberg_python.config.trino_config import TrinoConfig


class IcebergConfigProperties(BaseModel):
    catalog_name: str
    namespace: str
    table: str
    warehouse: str
    jdbc_uri: str
    s3: S3Config
    trino: TrinoConfig
    catalog_parameters: dict[str, str] = Field(default_factory=dict)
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
        self.iceberg_table_identifier = IcebergTableIdentifier(namespace=self.namespace, table=self.table)
        return self
