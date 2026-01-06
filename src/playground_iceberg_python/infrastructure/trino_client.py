import json
from dataclasses import dataclass
from typing import Any

import trino

from playground_iceberg_python.config.trino_config import TrinoConfig
from playground_iceberg_python.domain.flight_ticket import FlightTicket, Baggage


@dataclass(frozen=True)
class TrinoClient:
    """
    Thin Trino wrapper for inserts and reads.
    Example: TrinoClient(config).insert(ticket)
    """

    config: TrinoConfig

    def _connection(self):
        return trino.dbapi.connect(
            host=self.config.host,
            port=self.config.port,
            user=self.config.user,
            catalog=self.config.catalog,
            schema=self.config.schema,
        )

    def insert_ticket(self, ticket: FlightTicket) -> None:
        sql = self._build_insert_sql(ticket)
        with self._connection() as conn:
            cur = conn.cursor()
            cur.execute(sql)
            cur.fetchall()

    def fetch_tickets(self) -> list[dict[str, Any]]:
        sql = f"SELECT * FROM {self.config.catalog}.{self.config.schema}.flight_tickets"
        with self._connection() as conn:
            cur = conn.cursor()
            cur.execute(sql)
            columns = [col[0] for col in cur.description]
            rows = cur.fetchall()
        return [dict(zip(columns, row)) for row in rows]

    def _build_insert_sql(self, ticket: FlightTicket) -> str:
        baggage_rows = ", ".join(self._format_baggage(bag) for bag in ticket.baggage)
        meal = "NULL" if ticket.meal_preference is None else f"'{ticket.meal_preference}'"
        flight = ticket.flight
        passenger = ticket.passenger
        return f"""
        INSERT INTO {self.config.catalog}.{self.config.schema}.flight_tickets VALUES (
            UUID '{ticket.ticket_uuid}',
            '{ticket.ticket_id}',
            DECIMAL '{ticket.price}',
            ROW('{flight.flight_number}','{flight.departure_airport}','{flight.arrival_airport}', timestamp '{flight.departure_time}', timestamp '{flight.arrival_time}'),
            ROW('{passenger.first_name}','{passenger.last_name}', DATE '{passenger.date_of_birth}'),
            '{ticket.seat}',
            ARRAY[{baggage_rows}],
            {meal}
        )
        """

    @staticmethod
    def _format_baggage(baggage: Baggage) -> str:
        return f"ROW(DECIMAL '{baggage.weight_kg}', '{baggage.type}')"
