from dataclasses import dataclass

from playground_iceberg_python.infrastructure.iceberg.catalog.catalog_properties import (
    CatalogProperties,
)


@dataclass(frozen=True)
class RestCatalog:
    properties: CatalogProperties

    def build_spark_catalog_configs(self) -> dict[str, str]:
        configs = {
            "catalog-impl": "org.apache.iceberg.rest.RESTCatalog",
            "uri": self.properties.uri,
            "warehouse": self.properties.warehouse,
        }
        configs.update(self.properties.parameters)
        return configs
