from pyspark.sql import SparkSession
from pyspark.sql import SparkSession

from app.infrastructure.iceberg.iceberg_settings import IcebergSettings
from app.domain.flight_ticket import FlightTicket
from app.application.flight_tickets.flight_ticket_schema import (
    FlightTicketSchema,
)
from app.application.flight_tickets.spark_iceberg_writer import SparkIcebergWriter


class FlightTicketRepository:
    def __init__(
        self,
        spark: SparkSession,
        properties: IcebergSettings,
        schema: FlightTicketSchema,
    ):
        self.spark = spark
        self.properties = properties
        self.schema = schema
        self.identifier = self.properties.full_table_name
        self.writer = SparkIcebergWriter(
            spark=self.spark, properties=self.properties, schema=self.schema
        )
        self._ensure_table_exists()

    def insert(self, ticket: FlightTicket) -> None:
        self.writer.insert(ticket)

    def insert_many(self, tickets: list[FlightTicket]) -> None:
        self.writer.insert_many(tickets)

    def upsert_copy_on_write(self, ticket: FlightTicket) -> None:
        self.writer.upsert_merge_on_read([ticket])

    def fetch(self, limit: int) -> list[dict]:
        return self.writer.fetch(limit)

    def _ensure_table_exists(self) -> None:
        namespace_identifier = (
            f"{self.properties.catalog.name}.{self.properties.namespace.value}"
        )
        self.spark.sql(f"CREATE NAMESPACE IF NOT EXISTS {namespace_identifier}")
        ddl = self.schema.iceberg_create_sql(
            self.identifier, self.properties.format_version
        )
        self.spark.sql(ddl)
        self.spark.sql(
            f"ALTER TABLE {self.identifier} SET TBLPROPERTIES ("
            f"'write.update.mode'='merge-on-read', "
            f"'write.delete.mode'='merge-on-read', "
            f"'write.merge.mode'='merge-on-read'"
            f")"
        )
