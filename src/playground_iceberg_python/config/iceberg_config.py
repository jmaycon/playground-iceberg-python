from dataclasses import dataclass

from pyiceberg.catalog import load_catalog
from pyiceberg.exceptions import NoSuchTableError, TableAlreadyExistsError
from pyiceberg.table import Table

from playground_iceberg_python.config.iceberg_config_properties import IcebergConfigProperties
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


@dataclass(frozen=True)
class IcebergConfig:
    properties: IcebergConfigProperties
    table: Table

    @staticmethod
    def initialize(properties: IcebergConfigProperties) -> "IcebergConfig":
        schema = FlightTicketSchema().schema
        catalog = load_catalog(properties.catalog_name, **properties.catalog_parameters)
        namespace = properties.catalog_namespace.to_tuple()
        identifier = properties.iceberg_table_identifier.to_tuple()

        def create_table() -> Table:
            return catalog.create_table(
                identifier=identifier,
                schema=schema,
                properties={"format-version": "2"},
            )

        try:
            table = catalog.load_table(identifier)
            if table.properties.get("format-version") != "2":
                catalog.drop_table(identifier)
                table = create_table()
            return IcebergConfig(properties=properties, table=table)
        except NoSuchTableError:
            table = create_table()
            return IcebergConfig(properties=properties, table=table)
        except TableAlreadyExistsError:
            table = catalog.load_table(identifier)
            if table.properties.get("format-version") != "2":
                catalog.drop_table(identifier)
                table = create_table()
            return IcebergConfig(properties=properties, table=table)
