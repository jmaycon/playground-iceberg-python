from dataclasses import dataclass

from pyiceberg.catalog import load_catalog
from pyiceberg.exceptions import NoSuchTableError
from pyiceberg.table import Table

from playground_iceberg_python.config.iceberg_config_properties import IcebergConfigProperties
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


@dataclass(frozen=True)
class IcebergConfig:
    properties: IcebergConfigProperties
    table: Table

    def __init__(self, properties: IcebergConfigProperties):
        object.__setattr__(self, "properties", properties)
        table = self._load_or_create()
        object.__setattr__(self, "table", table)

    def _load_or_create(self) -> Table:
        """
        Load the table when present; otherwise create it once (format-version from config).
        Note: PyIceberg cannot write format-version=3 yet (see https://github.com/apache/iceberg-python/issues/1551).
        """
        catalog = self._load_catalog()
        self._create_namespace_if_absent(catalog)
        identifier = self.properties.iceberg_table_identifier.to_tuple()
        if self._table_exists(catalog, identifier):
            return catalog.load_table(identifier)
        return catalog.create_table(
            identifier=identifier,
            schema=FlightTicketSchema().schema,
            properties={"format-version": str(self.properties.format_version)},
        )

    def _load_catalog(self):
        return load_catalog(self.properties.catalog_name, **self.properties.catalog_parameters)

    def _create_namespace_if_absent(self, catalog) -> None:
        namespace = self.properties.catalog_namespace.to_tuple()
        normalized = []
        for existing in catalog.list_namespaces():
            normalized.append(tuple(existing) if not isinstance(existing, tuple) else existing)
        if namespace in normalized:
            return
        catalog.create_namespace(namespace)

    def _table_exists(self, catalog, identifier: tuple[str, ...]) -> bool:
        try:
            catalog.load_table(identifier)
            return True
        except NoSuchTableError:
            return False
