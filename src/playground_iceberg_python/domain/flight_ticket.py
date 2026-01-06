from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class FlightDetails(BaseModel):
    model_config = ConfigDict(frozen=True)

    flight_number: str
    departure_airport: str
    arrival_airport: str
    departure_time: datetime
    arrival_time: datetime


class Passenger(BaseModel):
    model_config = ConfigDict(frozen=True)

    first_name: str
    last_name: str
    date_of_birth: date


class Baggage(BaseModel):
    model_config = ConfigDict(frozen=True)

    weight_kg: Decimal
    type: str = Field(default="Unknown")


class FlightTicket(BaseModel):
    model_config = ConfigDict(frozen=True)

    ticket_uuid: UUID
    ticket_id: str
    price: Decimal
    flight: FlightDetails
    passenger: Passenger
    seat: str
    baggage: list[Baggage]
    meal_preference: Optional[str] = None
