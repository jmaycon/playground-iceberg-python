from pathlib import Path

from pydantic import BaseModel, ConfigDict, model_validator

from playground_iceberg_python.config.iceberg_properties import IcebergProperties
from playground_iceberg_python.infrastructure.iceberg.catalog.rest_catalog import (
    RestCatalog,
)
from playground_iceberg_python.infrastructure.iceberg.engine.spark_session_factory import (
    SparkSessionFactory,
)


class IcebergModule(BaseModel):
    model_config = ConfigDict(frozen=True)

    properties: IcebergProperties
    jars_dir: Path
    engine: SparkSessionFactory
    catalog: RestCatalog

    def __init__(self, properties: IcebergProperties, jars_dir: Path) -> None:
        catalog_properties = properties.catalog_properties
        if catalog_properties is None:
            raise ValueError("Iceberg catalog properties must be configured.")

        super().__init__(
            properties=properties,
            jars_dir=jars_dir,
            engine=SparkSessionFactory(properties=properties, jars_dir=jars_dir),
            catalog=RestCatalog(catalog_properties),
        )

    @model_validator(mode="after")
    def _post_construct(self) -> "IcebergModule":
        if not self.properties.catalog_properties:
            raise ValueError("Iceberg catalog properties must be configured.")
        if not self.properties.catalog_properties.uri:
            raise ValueError("Iceberg catalog uri must be configured.")
        if not self.properties.catalog_properties.warehouse:
            raise ValueError("Iceberg catalog warehouse must be configured.")
        return self
