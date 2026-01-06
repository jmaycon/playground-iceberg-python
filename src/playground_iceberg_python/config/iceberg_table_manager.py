from dataclasses import dataclass, field

from pyiceberg.catalog import Catalog, load_catalog
from pyiceberg.exceptions import NoSuchTableError
from pyiceberg.table import Table

from playground_iceberg_python.config.iceberg_properties import IcebergProperties, TableIdentifier
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


@dataclass
class IcebergTableManager:
    properties: IcebergProperties
    table: Table = field(init=False)

    def __post_init__(self) -> None:
        self.table = self._load_or_create()

    def _load_catalog(self) -> Catalog:
        return load_catalog(self.properties.catalog_name, **self.properties.catalog_parameters)

    def _load_or_create(self) -> Table:
        catalog = self._load_catalog()
        self._create_namespace_if_absent(catalog)

        identifier = self.properties.iceberg_table_identifier
        if self._table_exists(catalog, identifier):
            table = catalog.load_table(identifier.to_tuple)
        else:
            table = catalog.create_table(
                identifier=identifier.to_tuple(),
                schema=FlightTicketSchema().schema,
                properties={"format-version": str(self.properties.format_version)},
            )
        return table

    def _create_namespace_if_absent(self, catalog: Catalog) -> None:
        namespace = self.properties.catalog_namespace.to_tuple()
        if hasattr(catalog, "namespace_exists") and catalog.namespace_exists(namespace):
            return

        existing = catalog.list_namespaces()
        normalized = [tuple(entry) if not isinstance(entry, tuple) else entry for entry in existing]
        if namespace in normalized:
            return

        catalog.create_namespace(namespace)

    def _table_exists(self, catalog: Catalog, identifier: TableIdentifier) -> bool:
        exists = True
        try:
            catalog.load_table(identifier.to_tuple)
        except NoSuchTableError:
            exists = False
        return exists
