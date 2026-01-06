from dataclasses import dataclass

from pyiceberg.catalog import Catalog, load_catalog

from playground_iceberg_python.config.iceberg_config_properties import (
    IcebergConfigProperties,
)


@dataclass(frozen=True)
class CatalogNamespace:
    namespace: str

    def to_tuple(self) -> tuple[str, ...]:
        return (self.namespace,)


@dataclass(frozen=True)
class CatalogTableName:
    name: str

    def value(self) -> str:
        return self.name


class IcebergIdentifiers:
    """
    Helpers for names and existence checks.
    Example: IcebergIdentifiers.create_namespace_if_absent(catalog, CatalogNamespace(\"playground\"))
    """

    @staticmethod
    def namespace_from_config(namespace: str) -> CatalogNamespace:
        return CatalogNamespace(namespace=namespace)

    @staticmethod
    def create_namespace_if_absent(catalog: Catalog, namespace: CatalogNamespace) -> None:
        namespaces = {CatalogNamespace(ns_parts[0]) for ns_parts in catalog.list_namespaces()}
        if namespace not in namespaces:
            catalog.create_namespace(namespace.to_tuple())

    @staticmethod
    def table_exists(catalog: Catalog, namespace: CatalogNamespace, table: str) -> bool:
        return table in IcebergIdentifiers._table_names(catalog, namespace)

    @staticmethod
    def _table_names(catalog: Catalog, namespace: CatalogNamespace) -> set[str]:
        return {str(table).split(".")[-1] for table in catalog.list_tables(namespace.to_tuple())}

    @staticmethod
    def load_catalog(config: IcebergConfigProperties) -> Catalog:
        return load_catalog(config.catalog_name, **config.catalog_parameters)
