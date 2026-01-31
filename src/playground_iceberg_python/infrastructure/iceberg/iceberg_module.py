from pydantic import BaseModel, ConfigDict, model_validator

from playground_iceberg_python.config.iceberg_properties import IcebergProperties
from playground_iceberg_python.infrastructure.aws.aws_credentials import AwsCredentials
from playground_iceberg_python.infrastructure.iceberg.catalog_properties import (
    CatalogProperties,
)
from playground_iceberg_python.infrastructure.iceberg.spark_session_factory import (
    SparkSessionFactory,
)


class IcebergModule(BaseModel):
    model_config = ConfigDict(frozen=True)

    properties: IcebergProperties
    engine: SparkSessionFactory
    catalog: CatalogProperties

    def __init__(
        self,
        properties: IcebergProperties,
        aws_credentials: AwsCredentials,
    ) -> None:
        catalog_properties = properties.catalog

        super().__init__(
            properties=properties,
            engine=SparkSessionFactory(
                spark=properties.spark,
                catalog=catalog_properties,
                aws_credentials=aws_credentials,
            ),
            catalog=catalog_properties,
        )

    @model_validator(mode="after")
    def _post_construct(self) -> "IcebergModule":
        if not self.properties.catalog.uri:
            raise ValueError("Iceberg catalog uri must be configured.")
        if not self.properties.catalog.warehouse:
            raise ValueError("Iceberg catalog warehouse must be configured.")
        return self
