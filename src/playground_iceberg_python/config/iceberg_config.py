from pydantic import BaseModel, ConfigDict, model_validator
from pyiceberg.catalog import load_catalog
from pyiceberg.exceptions import NoSuchTableError
from pyiceberg.table import Table

from playground_iceberg_python.config.iceberg_config_properties import IcebergConfigProperties
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


class IcebergConfig(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    properties: IcebergConfigProperties
    table: Table | None = None

    @model_validator(mode="after")
    def _post_construct(self) -> "IcebergConfig":
        """
        Load the table when present; otherwise create it once (format-version from config).
        Note: PyIceberg cannot write format-version=3 yet (see https://github.com/apache/iceberg-python/issues/1551).
        """
        catalog = self._load_catalog()
        self._create_namespace_if_absent(catalog)
        identifier = self.properties.iceberg_table_identifier.to_tuple()
        if self._table_exists(catalog, identifier):
            self.table = catalog.load_table(identifier)
            return self
        self.table = catalog.create_table(
            identifier=identifier,
            schema=FlightTicketSchema().schema,
            properties={"format-version": str(self.properties.format_version)},
        )
        return self

    def _load_catalog(self):
        return load_catalog(self.properties.catalog_name, **self.properties.catalog_parameters)

    def _create_namespace_if_absent(self, catalog) -> None:
        namespace = self.properties.catalog_namespace.to_tuple()
        existing_namespaces = [
            tuple(entry) if not isinstance(entry, tuple) else entry for entry in catalog.list_namespaces()
        ]
        if namespace in existing_namespaces:
            return
        catalog.create_namespace(namespace)

    def _table_exists(self, catalog, identifier: tuple[str, ...]) -> bool:
        try:
            catalog.load_table(identifier)
            return True
        except NoSuchTableError:
            return False
