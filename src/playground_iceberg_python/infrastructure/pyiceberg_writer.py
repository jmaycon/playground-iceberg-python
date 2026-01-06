from dataclasses import dataclass
from decimal import Decimal
from typing import Any

import pyarrow as pa
from pyiceberg.table import Table

from playground_iceberg_python.domain.flight_ticket import FlightTicket


@dataclass
class PyIcebergWriter:
    table: Table

    def __init__(self, table: Table):
        self.table = table

    def insert(self, ticket: FlightTicket) -> None:
        arrow_table = pa.Table.from_pylist([self._to_arrow_row(ticket)], schema=self._arrow_schema())
        self.table.append(arrow_table)

    def fetch(self) -> list[dict[str, Any]]:
        pa_table = self.table.scan().to_arrow()
        return pa_table.to_pylist()

    def _to_arrow_row(self, ticket: FlightTicket) -> dict[str, Any]:
        flight = ticket.flight
        passenger = ticket.passenger
        baggage = [
            {"weight_kg": b.weight_kg, "type": b.type} for b in ticket.baggage
        ]
        return {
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

    @staticmethod
    def _arrow_schema() -> pa.Schema:
        """
        Build the PyArrow schema that matches the Iceberg table.
        Example: PyIcebergWriter._arrow_schema()
        """
        baggage_struct = pa.struct(
            [
                pa.field("weight_kg", pa.decimal128(5, 3), nullable=False),
                pa.field("type", pa.string(), nullable=False),
            ]
        )
        flight_struct = pa.struct(
            [
                pa.field("flight_number", pa.string(), nullable=False),
                pa.field("departure_airport", pa.string(), nullable=False),
                pa.field("arrival_airport", pa.string(), nullable=False),
                pa.field("departure_time", pa.timestamp("ms"), nullable=False),
                pa.field("arrival_time", pa.timestamp("ms"), nullable=False),
            ]
        )
        passenger_struct = pa.struct(
            [
                pa.field("first_name", pa.string(), nullable=False),
                pa.field("last_name", pa.string(), nullable=False),
                pa.field("date_of_birth", pa.date32(), nullable=False),
            ]
        )
        return pa.schema(
            [
                pa.field("ticket_uuid", pa.binary(16), nullable=False),
                pa.field("ticket_id", pa.string(), nullable=False),
                pa.field("price", pa.decimal128(10, 2), nullable=False),
                pa.field("flight", flight_struct, nullable=False),
                pa.field("passenger", passenger_struct, nullable=False),
                pa.field("seat", pa.string(), nullable=False),
                pa.field("baggage", pa.list_(pa.field("item", baggage_struct, nullable=False)), nullable=False),
                pa.field("meal_preference", pa.string(), nullable=True),
            ]
        )
