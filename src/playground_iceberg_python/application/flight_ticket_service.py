from playground_iceberg_python.domain.flight_ticket import FlightTicket
from playground_iceberg_python.domain.flight_ticket_sample import FlightTicketSample
from playground_iceberg_python.infrastructure.flight_ticket_repository import (
    FlightTicketRepository,
)
from playground_iceberg_python.infrastructure.trino_client import TrinoClient
from playground_iceberg_python.infrastructure.pyiceberg_writer import PyIcebergWriter


class FlightTicketService:
    def __init__(self, flight_ticket_repository: FlightTicketRepository, trino_client: TrinoClient):
        self.flight_ticket_repository = flight_ticket_repository
        self.trino_client = trino_client
        self.writer = PyIcebergWriter(self.flight_ticket_repository.get_table())

    def create_or_load_table(self):
        return self.flight_ticket_repository.get_table()

    def sample_ticket(self) -> FlightTicket:
        return FlightTicketSample.sample()

    def insert_ticket(self, ticket: FlightTicket) -> None:
        self.writer.insert(ticket)

    def fetch_tickets(self) -> list[dict]:
        return self.writer.fetch()
