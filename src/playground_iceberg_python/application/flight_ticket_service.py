from playground_iceberg_python.domain.flight_ticket import FlightTicket
from playground_iceberg_python.domain.flight_ticket_sample import FlightTicketSample
from playground_iceberg_python.infrastructure.flight_ticket_repository import (
    FlightTicketRepository,
)


class FlightTicketService:
    def __init__(self, flight_ticket_repository: FlightTicketRepository):
        self.flight_ticket_repository = flight_ticket_repository

    def sample_ticket(self) -> FlightTicket:
        return FlightTicketSample.sample()

    def insert_ticket(self, ticket: FlightTicket) -> None:
        self.flight_ticket_repository.insert(ticket)

    def upsert_ticket(self, ticket: FlightTicket) -> None:
        self.flight_ticket_repository.upsert_copy_on_write(ticket)

    def fetch_tickets(self) -> list[dict]:
        return self.flight_ticket_repository.fetch()
