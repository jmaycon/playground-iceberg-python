from dataclasses import dataclass
from decimal import Decimal
from typing import Any

import pyarrow as pa
from pyiceberg.table import Table

from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema
from playground_iceberg_python.domain.flight_ticket import FlightTicket


@dataclass
class PyIcebergWriter:
    table: Table
    schema: FlightTicketSchema

    def __init__(self, table: Table, schema: FlightTicketSchema):
        self.table = table
        self.schema = schema

    def insert(self, ticket: FlightTicket) -> None:
        arrow_table = pa.Table.from_pylist([self._to_arrow_row(ticket)], schema=self.schema.arrow_schema())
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
