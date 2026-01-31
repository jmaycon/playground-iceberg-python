from typing import Any, Iterable
import json
import uuid
from typing import Any, Iterable

from pyspark.sql import DataFrame, SparkSession

from app.infrastructure.iceberg.table_identifier import TableIdentifier
from app.domain.flight_ticket import FlightTicket
from app.application.flight_tickets.flight_ticket_schema import (
    FlightTicketSchema,
)


class SparkIcebergWriter:
    def __init__(
        self,
        spark: SparkSession,
        table_identifier: TableIdentifier,
        ticket_schema: FlightTicketSchema,
    ) -> None:
        self.spark = spark
        self.table_identifier = table_identifier
        self.ticket_schema = ticket_schema
        namespace_identifier = (
            f"{self.table_identifier.catalog_name}."
            f"{self.table_identifier.namespace.value}"
        )
        self.spark.sql(f"CREATE NAMESPACE IF NOT EXISTS {namespace_identifier}")
        ddl = self.schema.create_iceberg_table_sql(self.table_identifier.full_table_name())
        self.spark.sql(ddl)

    def insert(self, ticket: FlightTicket) -> None:
        self.insert_many([ticket])

    def insert_many(self, tickets: Iterable[FlightTicket]) -> None:
        self.upsert_merge_on_read(list(tickets))

    def upsert_merge_on_read(self, tickets: Iterable[FlightTicket]) -> None:
        staged = self._dataframe_for(list(tickets))
        staged = staged.dropDuplicates(["ticket_id"])  # Deduplicate within the batch

        self.spark.sql(f"SHOW TBLPROPERTIES {self._full_table_name()}").show(
            truncate=False
        )

        view = f"staged_tickets_{uuid.uuid4().hex}"
        staged.createOrReplaceTempView(view)

        try:
            self.spark.sql(
                f"""
                MERGE INTO {self._full_table_name()} AS target
                USING {view} AS source
                ON target.ticket_id = source.ticket_id

                WHEN MATCHED THEN UPDATE SET
                ticket_uuid     = source.ticket_uuid,
                price           = source.price,
                flight          = source.flight,
                passenger       = source.passenger,
                seat            = source.seat,
                baggage         = source.baggage,
                meal_preference = source.meal_preference

                WHEN NOT MATCHED THEN INSERT (
                ticket_uuid,
                ticket_id,
                price,
                flight,
                passenger,
                seat,
                baggage,
                meal_preference
                ) VALUES (
                source.ticket_uuid,
                source.ticket_id,
                source.price,
                source.flight,
                source.passenger,
                source.seat,
                source.baggage,
                source.meal_preference
                )
                """
            )
        finally:
            self.spark.catalog.dropTempView(view)

    def fetch(self, limit: int) -> list[dict[str, Any]]:
        json_rows = (
            self.spark.table(self._full_table_name()).limit(limit).toJSON().collect()
        )
        return [json.loads(row) for row in json_rows]

    def _dataframe_for(self, tickets: list[FlightTicket]) -> DataFrame:
        payload = [self._to_row(ticket) for ticket in tickets]
        dataframe = self.spark.createDataFrame(
            payload, schema=self.ticket_schema.spark_schema()
        )
        return dataframe

    def _to_row(self, ticket: FlightTicket) -> dict[str, Any]:
        flight = ticket.flight
        passenger = ticket.passenger
        baggage = [{"weight_kg": b.weight_kg, "type": b.type} for b in ticket.baggage]
        row = {
            "ticket_uuid": ticket.ticket_uuid.bytes,
            "ticket_id": ticket.ticket_id,
            "price": ticket.price,
            "flight": {
                "flight_number": flight.flight_number,
                "departure_airport": flight.departure_airport,
                "arrival_airport": flight.arrival_airport,
                "departure_time": flight.departure_time,
                "arrival_time": flight.arrival_time,
            },
            "passenger": {
                "first_name": passenger.first_name,
                "last_name": passenger.last_name,
                "date_of_birth": passenger.date_of_birth,
            },
            "seat": ticket.seat,
            "baggage": baggage,
            "meal_preference": ticket.meal_preference,
        }
        return row

    def _full_table_name(self) -> str:
        full_table_name = self.table_identifier.full_table_name
        if full_table_name is None:
            raise ValueError("Iceberg full_table_name must be configured.")
        return full_table_name
