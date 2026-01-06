from dataclasses import dataclass, field

from pyiceberg.catalog import Catalog, load_catalog
from pyiceberg.exceptions import NamespaceAlreadyExistsError, NoSuchTableError
from pyiceberg.table import Table

from playground_iceberg_python.config.iceberg_properties import IcebergProperties
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


@dataclass
class IcebergTableManager:
    properties: IcebergProperties
    schema: FlightTicketSchema = field(default_factory=FlightTicketSchema)
    table: Table = field(init=False)

    def __post_init__(self) -> None:
        self.table = self._bootstrap()

    def _bootstrap(self) -> Table:
        catalog = self._load_catalog()
        self._ensure_namespace(catalog)
        return self._load_or_create_table(catalog)

    def _load_catalog(self) -> Catalog:
        return load_catalog(self.properties.catalog_name, **self.properties.catalog_parameters)

    def _ensure_namespace(self, catalog: Catalog) -> None:
        namespace = self.properties.catalog_namespace.to_tuple()
        if hasattr(catalog, "namespace_exists") and catalog.namespace_exists(namespace):
            return
        try:
            catalog.create_namespace(namespace)
        except NamespaceAlreadyExistsError:
            return

    def _load_or_create_table(self, catalog: Catalog) -> Table:
        ident = self.properties.iceberg_table_identifier.to_tuple()
        table: Table | None = None
        try:
            table = catalog.load_table(ident)
        except NoSuchTableError:
            table = catalog.create_table(
                identifier=ident,
                schema=self.schema.iceberg_schema(),
                properties={"format-version": str(self.properties.format_version)},
            )
        return table
