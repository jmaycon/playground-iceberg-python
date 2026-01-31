from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.infrastructure.utils.model_validator import NonEmptyStr


class FlightDetails(BaseModel):
    model_config = ConfigDict(frozen=True)

    flight_number: NonEmptyStr
    departure_airport: NonEmptyStr
    arrival_airport: NonEmptyStr
    departure_time: datetime
    arrival_time: datetime


class Passenger(BaseModel):
    model_config = ConfigDict(frozen=True)

    first_name: NonEmptyStr
    last_name: NonEmptyStr
    date_of_birth: date


class Baggage(BaseModel):
    model_config = ConfigDict(frozen=True)

    weight_kg: Decimal
    type: NonEmptyStr = Field(default="Unknown")


class FlightTicket(BaseModel):
    model_config = ConfigDict(frozen=True)

    ticket_uuid: UUID
    ticket_id: NonEmptyStr
    price: Decimal
    flight: FlightDetails
    passenger: Passenger
    seat: NonEmptyStr
    baggage: list[Baggage]
    meal_preference: Optional[NonEmptyStr] = None
