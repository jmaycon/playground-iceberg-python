from playground_iceberg_python.domain.flight_ticket import FlightTicket
from playground_iceberg_python.domain.flight_ticket_sample import FlightTicketSample
from playground_iceberg_python.infrastructure.flight_ticket_repository import (
    FlightTicketRepository,
)
from playground_iceberg_python.infrastructure.trino_client import TrinoClient


class FlightTicketService:
    def __init__(self, flight_ticket_repository: FlightTicketRepository, trino_client: TrinoClient):
        self.flight_ticket_repository = flight_ticket_repository
        self.trino_client = trino_client

    def create_or_load_table(self):
        return self.flight_ticket_repository.create_or_load_table()

    def sample_ticket(self) -> FlightTicket:
        return FlightTicketSample.sample()

    def insert_ticket(self, ticket: FlightTicket) -> None:
        self.trino_client.insert_ticket(ticket)

    def fetch_tickets(self) -> list[dict]:
        return self.trino_client.fetch_tickets()
