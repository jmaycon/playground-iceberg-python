from dataclasses import dataclass, field

from pyiceberg.catalog import load_catalog
from pyiceberg.exceptions import NoSuchTableError
from pyiceberg.table import Table

from playground_iceberg_python.config.iceberg_config_properties import IcebergConfigProperties
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


@dataclass
class IcebergConfig:
    properties: IcebergConfigProperties
    table: Table = field(init=False)

    def __post_init__(self) -> None:
        self.table = self._load_or_create()

    def _load_catalog(self):
        return load_catalog(self.properties.catalog_name, **self.properties.catalog_parameters)

    def _load_or_create(self) -> Table:
        catalog = self._load_catalog()
        self._create_namespace_if_absent(catalog)

        identifier = self.properties.iceberg_table_identifier.to_tuple()
        if self._table_exists(catalog, identifier):
            table = catalog.load_table(identifier)
        else:
            table = catalog.create_table(
                identifier=identifier,
                schema=FlightTicketSchema().schema,
                properties={"format-version": str(self.properties.format_version)},
            )
        return table

    def _create_namespace_if_absent(self, catalog) -> None:
        namespace = self.properties.catalog_namespace.to_tuple()
        existing = [
            tuple(entry) if not isinstance(entry, tuple) else entry
            for entry in catalog.list_namespaces()
        ]
        if namespace in existing:
            return
        catalog.create_namespace(namespace)

    def _table_exists(self, catalog, identifier: tuple[str, ...]) -> bool:
        exists = True
        try:
            catalog.load_table(identifier)
        except NoSuchTableError:
            exists = False
        return exists
