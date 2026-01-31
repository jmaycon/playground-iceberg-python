from pyspark.sql import SparkSession

from pyspark.sql import SparkSession

from app.infrastructure.iceberg.table_identifier import TableIdentifier
from app.domain.flight_ticket import FlightTicket
from app.application.flight_tickets.flight_ticket_schema import (
    FlightTicketSchema,
)
from app.application.flight_tickets.spark_iceberg_writer import SparkIcebergWriter


class FlightTicketRepository:
    spark: SparkSession
    table_identifier: TableIdentifier
    schema: FlightTicketSchema
    writer: SparkIcebergWriter

    def __init__(
        self,
        spark: SparkSession,
        table_identifier: TableIdentifier,
        schema: FlightTicketSchema,
    ):
        self.spark = spark
        self.table_identifier = table_identifier
        self.schema = schema
        self.writer = SparkIcebergWriter(
            spark=self.spark,
            table_identifier=table_identifier,
            ticket_schema=self.schema,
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
            f"{self.table_identifier.catalog_name}."
            f"{self.table_identifier.namespace.value}"
        )
        self.spark.sql(f"CREATE NAMESPACE IF NOT EXISTS {namespace_identifier}")
        ddl = self.schema.iceberg_create_sql(self._full_table_name())
        self.spark.sql(ddl)
        self.spark.sql(
            f"ALTER TABLE {self._full_table_name()} SET TBLPROPERTIES ("
            f"'write.update.mode'='merge-on-read', "
            f"'write.delete.mode'='merge-on-read', "
            f"'write.merge.mode'='merge-on-read'"
            f")"
        )

    def _full_table_name(self) -> str:
        full_table_name = self.table_identifier.full_table_name
        if full_table_name is None:
            raise ValueError("Iceberg full_table_name must be configured.")
        return full_table_name
