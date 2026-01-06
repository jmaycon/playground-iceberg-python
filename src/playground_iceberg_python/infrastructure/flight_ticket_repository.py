from playground_iceberg_python.config.iceberg_config_properties import (
    IcebergConfigProperties,
)
from playground_iceberg_python.infrastructure.iceberg_identifiers import (
    CatalogNamespace,
    IcebergIdentifiers,
)
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


class FlightTicketRepository:
    def __init__(self, config: IcebergConfigProperties):
        self.config = config
        self.schema = FlightTicketSchema().schema

    def create_or_load_table(self):
        catalog = IcebergIdentifiers.load_catalog(self.config)
        namespace = IcebergIdentifiers.namespace_from_config(self.config.namespace)
        IcebergIdentifiers.create_namespace_if_absent(catalog, namespace)
        identifier = self.config.iceberg_table_identifier.to_tuple()
        if IcebergIdentifiers.table_exists(catalog, namespace, self.config.table):
            table = catalog.load_table(identifier)
            if table.properties.get("format-version") != "2":
                catalog.drop_table(identifier)
            else:
                return table

        try:
            return catalog.create_table(
                identifier=identifier,
                schema=self.schema,
                properties={"format-version": "2"},
            )
        except NotImplementedError as error:
            raise RuntimeError(
                "PyIceberg cannot write format-version=3 tables yet; see issue 1551"
            ) from error
