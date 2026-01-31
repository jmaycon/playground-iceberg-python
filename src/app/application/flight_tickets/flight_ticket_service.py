from faker import Faker
from faker import Faker

from app.domain.flight_ticket import FlightTicket
from app.domain.flight_ticket_sample import FlightTicketSample
from app.application.flight_tickets.flight_ticket_repository import (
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

    def fetch_tickets(self, limit: int) -> list[dict]:
        return self.flight_ticket_repository.fetch(limit)

    def populate_random(self, total: int, batch_size: int = 100_000) -> None:
        faker = Faker()
        remaining = total
        while remaining > 0:
            current_batch = min(batch_size, remaining)
            batch = [
                FlightTicketSample.random_sample(faker) for _ in range(current_batch)
            ]
            self.flight_ticket_repository.insert_many(batch)
            remaining -= current_batch
