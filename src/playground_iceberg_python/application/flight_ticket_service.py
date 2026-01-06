from playground_iceberg_python.domain.flight_ticket import FlightTicket
from playground_iceberg_python.domain.flight_ticket_sample import FlightTicketSample
from playground_iceberg_python.infrastructure.flight_ticket_repository import (
    FlightTicketRepository,
)
from playground_iceberg_python.infrastructure.pyiceberg_writer import PyIcebergWriter
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


class FlightTicketService:
    def __init__(self, flight_ticket_repository: FlightTicketRepository):
        self.flight_ticket_repository = flight_ticket_repository
        self.schema = FlightTicketSchema()
        self.writer = PyIcebergWriter(self.flight_ticket_repository.get_table(), self.schema)

    def sample_ticket(self) -> FlightTicket:
        return FlightTicketSample.sample()

    @property
    def table(self):
        return self.flight_ticket_repository.get_table()

    def insert_ticket(self, ticket: FlightTicket) -> None:
        self.writer.insert(ticket)

    def fetch_tickets(self) -> list[dict]:
        return self.writer.fetch()
