from pydantic import BaseModel, PrivateAttr, model_validator
from pyiceberg.catalog import Catalog, load_catalog
from pyiceberg.exceptions import NoSuchTableError
from pyiceberg.table import Table, TableProperties

from playground_iceberg_python.config.iceberg_properties import IcebergProperties
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


class IcebergTableManager(BaseModel):
    properties: IcebergProperties
    schema: FlightTicketSchema = FlightTicketSchema()

    _table: Table | None = PrivateAttr(default=None)

    @model_validator(mode="after")
    def _post_construct(self) -> "IcebergTableManager":        
        self._table = self.table()
        return self

    @property
    def table(self) -> Table:
        if self._table is None:
            catalog = self._load_catalog()
            self._ensure_namespace(catalog)
            self._table = self._load_or_create_table(catalog)
        return self._table

        
    def _load_catalog(self) -> Catalog:
        return load_catalog(self.properties.catalog_name, **self.properties.catalog_parameters)

    def _ensure_namespace(self, catalog: Catalog) -> None:
        catalog.create_namespace_if_not_exists(self.properties.catalog_namespace.to_tuple())

    def _load_or_create_table(self, catalog: Catalog) -> Table:
        ident = self.properties.iceberg_table_identifier.to_tuple()
        try:
            return catalog.load_table(ident)
        except NoSuchTableError:
            return catalog.create_table(
                identifier=ident,
                schema=self.schema.schema,
                properties={TableProperties.FORMAT_VERSION: str(self.properties.format_version)},
            )
