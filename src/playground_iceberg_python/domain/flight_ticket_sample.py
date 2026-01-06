from datetime import date, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from uuid import uuid4

from faker import Faker

from playground_iceberg_python.domain.flight_ticket import (
    Baggage,
    FlightDetails,
    FlightTicket,
    Passenger,
)


class FlightTicketSample:
    """
    Factory for FlightTicket payloads.
    Example: FlightTicketSample.sample()
    """

    @staticmethod
    def sample() -> FlightTicket:
        departure = datetime(2024, 11, 5, 14, 30)
        arrival = datetime(2024, 11, 5, 18, 5)
        return FlightTicket(
            ticket_uuid=uuid4(),
            ticket_id="TCK-44923",
            price=Decimal("249.99"),
            flight=FlightDetails(
                flight_number="IB2042",
                departure_airport="JFK",
                arrival_airport="SFO",
                departure_time=departure,
                arrival_time=arrival,
            ),
            passenger=Passenger(
                first_name="Ada",
                last_name="Lovelace",
                date_of_birth=date(1985, 12, 10),
            ),
            seat="14A",
            baggage=[
                Baggage(weight_kg=Decimal("8.500"), type="CARRY_ON"),
                Baggage(weight_kg=Decimal("18.750"), type="CHECKED"),
            ],
            meal_preference="VEGETARIAN",
        )

    @staticmethod
    def random_sample() -> FlightTicket:
        """
        Generate a random FlightTicket using Faker.
        Example: FlightTicketSample.random_sample()
        """
        faker = Faker()
        departure = FlightTicketSample._fake_departure_time(faker)
        arrival = FlightTicketSample._fake_arrival_time(faker, departure)
        flight_number = FlightTicketSample._fake_flight_number(faker)
        price_value = FlightTicketSample._fake_price(faker)

        return FlightTicket(
            ticket_uuid=uuid4(),
            ticket_id=FlightTicketSample._fake_ticket_id(faker),
            price=price_value,
            flight=FlightDetails(
                flight_number=flight_number,
                departure_airport=FlightTicketSample._fake_airport(faker, ("JFK", "SFO", "LAX", "ORD", "SEA")),
                arrival_airport=FlightTicketSample._fake_airport(faker, ("ATL", "MIA", "BOS", "DFW", "DEN")),
                departure_time=departure,
                arrival_time=arrival,
            ),
            passenger=Passenger(
                first_name=faker.first_name(),
                last_name=faker.last_name(),
                date_of_birth=faker.date_of_birth(minimum_age=18, maximum_age=75),
            ),
            seat=FlightTicketSample._fake_seat(faker),
            baggage=[
                Baggage(weight_kg=FlightTicketSample._fake_baggage_weight(faker), type="CARRY_ON"),
                Baggage(weight_kg=FlightTicketSample._fake_baggage_weight(faker), type="CHECKED"),
            ],
            meal_preference=faker.random_element(elements=("VEGETARIAN", "VEGAN", "STANDARD", "HALAL", None)),
        )

    @staticmethod
    def _fake_departure_time(faker: Faker) -> datetime:
        base_departure = faker.date_time_between(start_date="+1d", end_date="+5d")
        return base_departure.replace(minute=0, second=0, microsecond=0)

    @staticmethod
    def _fake_arrival_time(faker: Faker, departure: datetime) -> datetime:
        duration_hours = faker.random_int(min=2, max=8)
        return departure + timedelta(hours=duration_hours, minutes=faker.random_int(min=0, max=55))

    @staticmethod
    def _fake_flight_number(faker: Faker) -> str:
        return f"{faker.random_uppercase_letter()}{faker.random_uppercase_letter()}{faker.random_int(min=100, max=999)}"

    @staticmethod
    def _fake_price(faker: Faker) -> Decimal:
        return Decimal(str(faker.pyfloat(left_digits=3, right_digits=2, positive=True))).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

    @staticmethod
    def _fake_ticket_id(faker: Faker) -> str:
        return f"TCK-{faker.random_int(min=10000, max=99999)}"

    @staticmethod
    def _fake_airport(faker: Faker, options: tuple[str, ...]) -> str:
        return faker.random_element(elements=options)

    @staticmethod
    def _fake_seat(faker: Faker) -> str:
        return f"{faker.random_int(min=1, max=32)}{faker.random_element(elements=list('ABCDEF'))}"

    @staticmethod
    def _fake_baggage_weight(faker: Faker) -> Decimal:
        return Decimal(str(faker.pyfloat(left_digits=2, right_digits=3, positive=True))).quantize(
            Decimal("0.001"), rounding=ROUND_HALF_UP
        )
