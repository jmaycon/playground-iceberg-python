from pydantic import BaseModel, ConfigDict
from pyiceberg.schema import Schema
from pyiceberg.types import (
    DateType,
    DecimalType,
    ListType,
    NestedField,
    StringType,
    StructType,
    TimestampType,
    UUIDType,
)


class FlightTicketSchema:
    
    def __init__(self):
        self.schema = self.build()

    def build(self) -> Schema:
        schema = Schema(
            NestedField(1, "ticket_uuid", UUIDType(), required=True),
            NestedField(2, "ticket_id", StringType(), required=True),
            NestedField(3, "price", DecimalType(10, 2), required=True),
            NestedField(
                4,
                "flight",
                StructType(
                    NestedField(5, "flight_number", StringType(), required=True),
                    NestedField(6, "departure_airport", StringType(), required=True),
                    NestedField(7, "arrival_airport", StringType(), required=True),
                    NestedField(8, "departure_time", TimestampType(), required=True),
                    NestedField(9, "arrival_time", TimestampType(), required=True),
                ),
                required=True,
            ),
            NestedField(
                10,
                "passenger",
                StructType(
                    NestedField(11, "first_name", StringType(), required=True),
                    NestedField(12, "last_name", StringType(), required=True),
                    NestedField(13, "date_of_birth", DateType(), required=True),
                ),
                required=True,
            ),
            NestedField(14, "seat", StringType(), required=True),
            NestedField(
                15,
                "baggage",
                ListType(
                    16,
                    StructType(
                        NestedField(18, "weight_kg", DecimalType(5, 3), required=True),
                        NestedField(19, "type", StringType(), required=True),
                    ),
                    element_required=True,
                ),
                required=True,
            ),
            NestedField(20, "meal_preference", StringType(), required=False),
        )
        return schema
