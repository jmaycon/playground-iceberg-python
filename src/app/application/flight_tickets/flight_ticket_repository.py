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

    def insert(self, ticket: FlightTicket) -> None:
        self.writer.insert(ticket)

    def insert_many(self, tickets: list[FlightTicket]) -> None:
        self.writer.insert_many(tickets)

    def upsert_copy_on_write(self, ticket: FlightTicket) -> None:
        self.writer.upsert_merge_on_read([ticket])

    def fetch(self, limit: int) -> list[dict]:
        return self.writer.fetch(limit)



