from playground_iceberg_python.config.iceberg_properties import IcebergProperties
from playground_iceberg_python.infrastructure.iceberg.catalog.rest_catalog import (
    RestCatalog,
)
from playground_iceberg_python.infrastructure.iceberg.engine.iceberg_engine import (
    IcebergEngine,
)


class IcebergModule:
    properties: IcebergProperties
    engine: IcebergEngine
    catalog: RestCatalog

    def __init__(self, properties: IcebergProperties) -> None:
        if properties.catalog_properties is None:
            raise ValueError("Iceberg catalog properties must be configured.")
        if not properties.catalog_properties.uri:
            raise ValueError("Iceberg catalog uri must be configured.")
        if not properties.catalog_properties.warehouse:
            raise ValueError("Iceberg catalog warehouse must be configured.")

        self.properties = properties
        self.engine = IcebergEngine(name="spark")
        self.catalog = RestCatalog(properties.catalog_properties)
