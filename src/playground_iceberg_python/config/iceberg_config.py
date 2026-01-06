from dataclasses import dataclass

from pyiceberg.catalog import load_catalog
from pyiceberg.table import Table

from playground_iceberg_python.config.iceberg_config_properties import IcebergConfigProperties
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


@dataclass(frozen=True)
class IcebergConfig:
    properties: IcebergConfigProperties
    table: Table

    @staticmethod
    def initialize(properties: IcebergConfigProperties) -> "IcebergConfig":
        """
        Greenfield: create table if missing, otherwise load existing; always format-version=2.
        """
        schema = FlightTicketSchema().schema
        catalog = load_catalog(properties.catalog_name, **properties.catalog_parameters)
        namespace = properties.catalog_namespace.to_tuple()
        identifier = properties.iceberg_table_identifier.to_tuple()

        try:
            table = catalog.load_table(identifier)
            return IcebergConfig(properties=properties, table=table)
        except Exception:
            table = catalog.create_table(
                identifier=identifier,
                schema=schema,
                properties={"format-version": "2"},
            )
            return IcebergConfig(properties=properties, table=table)
