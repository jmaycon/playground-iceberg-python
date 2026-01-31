from dataclasses import dataclass
from typing import Any, Iterable
import json
import uuid

from pyspark.sql import DataFrame, SparkSession

from playground_iceberg_python.config.iceberg_properties import IcebergProperties
from playground_iceberg_python.domain.flight_ticket import FlightTicket
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


@dataclass
class SparkIcebergWriter:
    spark: SparkSession
    properties: IcebergProperties
    schema: FlightTicketSchema

    def __post_init__(self) -> None:
        self.identifier = (
            f"{self.properties.catalog.name}.{self.properties.namespace}.{self.properties.table}"
        )

    def insert(self, ticket: FlightTicket) -> None:
        self.insert_many([ticket])

    def insert_many(self, tickets: Iterable[FlightTicket]) -> None:
        dataframe = self._dataframe_for(list(tickets))
        self.upsert_merge_on_read(list(tickets))

    def upsert_merge_on_read(self, tickets: Iterable[FlightTicket]) -> None:
        staged = self._dataframe_for(list(tickets))
        staged = staged.dropDuplicates(["ticket_id"]) # Deduplicate within the batch
       
        self.spark.sql(f"SHOW TBLPROPERTIES {self.identifier}").show(truncate=False)


        view = f"staged_tickets_{uuid.uuid4().hex}"
        staged.createOrReplaceTempView(view)

        try:
            self.spark.sql(
                f"""
                MERGE INTO {self.identifier} AS target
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
        json_rows = self.spark.table(self.identifier).limit(limit).toJSON().collect()
        return [json.loads(row) for row in json_rows]

    def _dataframe_for(self, tickets: list[FlightTicket]) -> DataFrame:
        payload = [self._to_row(ticket) for ticket in tickets]
        dataframe = self.spark.createDataFrame(payload, schema=self.schema.spark_schema())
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
