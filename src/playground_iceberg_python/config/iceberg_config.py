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
        Greenfield: load if present, otherwise create once (format-version=2).
        """
        schema = FlightTicketSchema().schema
        catalog = load_catalog(properties.catalog_name, **properties.catalog_parameters)
        namespace = properties.catalog_namespace.to_tuple()
        identifier = properties.iceberg_table_identifier.to_tuple()

        existing = {str(t).split(".")[-1] for t in catalog.list_tables(namespace)}
        if properties.catalog_table_name.value in existing:
            table = catalog.load_table(identifier)
            return IcebergConfig(properties=properties, table=table)

        try:
            catalog.drop_table(identifier)
        except Exception:
            pass
        table = catalog.create_table(
            identifier=identifier,
            schema=schema,
            properties={"format-version": "2"},
        )
        return IcebergConfig(properties=properties, table=table)
