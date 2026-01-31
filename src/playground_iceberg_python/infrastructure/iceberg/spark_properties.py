from pydantic import BaseModel, ConfigDict

from playground_iceberg_python.config.iceberg_properties import IcebergProperties
from playground_iceberg_python.config.s3_config import S3Config


class SparkProperties(BaseModel):
    model_config = ConfigDict(frozen=True)

    catalog_name: str
    warehouse: str
    jdbc_uri: str
    spark_jdbc_uri: str | None
    jdbc_user: str | None
    jdbc_password: str | None
    s3: S3Config

    @classmethod
    def from_iceberg_properties(cls, properties: IcebergProperties) -> "SparkProperties":
        return cls(
            catalog_name=properties.catalog_name,
            warehouse=properties.warehouse,
            jdbc_uri=properties.jdbc_uri,
            spark_jdbc_uri=properties.spark_jdbc_uri,
            jdbc_user=properties.jdbc_user,
            jdbc_password=properties.jdbc_password,
            s3=properties.s3,
        )
