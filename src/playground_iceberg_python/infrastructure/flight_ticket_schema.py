from dataclasses import dataclass
import pyarrow as pa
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


@dataclass
class FlightTicketSchema:
    
    icebergSchema: Schema
    arrowSchema: pa.Schema

    def __init__(self):
        self.icebergSchema = self._iceberg_schema()
        self.arrowSchema = self._arrow_schema()

    def iceberg_schema(self) -> Schema:
        return self.icebergSchema

    def arrow_schema(self) -> pa.Schema:
        return self.arrowSchema

    def _iceberg_schema(self) -> Schema:
        return Schema(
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

    def _arrow_schema(self) -> pa.Schema:
        baggage_struct = pa.struct(
            [
                pa.field("weight_kg", pa.decimal128(5, 3), nullable=False),
                pa.field("type", pa.string(), nullable=False),
            ]
        )
        flight_struct = pa.struct(
            [
                pa.field("flight_number", pa.string(), nullable=False),
                pa.field("departure_airport", pa.string(), nullable=False),
                pa.field("arrival_airport", pa.string(), nullable=False),
                pa.field("departure_time", pa.timestamp("ms"), nullable=False),
                pa.field("arrival_time", pa.timestamp("ms"), nullable=False),
            ]
        )
        passenger_struct = pa.struct(
            [
                pa.field("first_name", pa.string(), nullable=False),
                pa.field("last_name", pa.string(), nullable=False),
                pa.field("date_of_birth", pa.date32(), nullable=False),
            ]
        )
        return pa.schema(
            [
                pa.field("ticket_uuid", pa.binary(16), nullable=False),
                pa.field("ticket_id", pa.string(), nullable=False),
                pa.field("price", pa.decimal128(10, 2), nullable=False),
                pa.field("flight", flight_struct, nullable=False),
                pa.field("passenger", passenger_struct, nullable=False),
                pa.field("seat", pa.string(), nullable=False),
                pa.field("baggage", pa.list_(pa.field("item", baggage_struct, nullable=False)), nullable=False),
                pa.field("meal_preference", pa.string(), nullable=True),
            ]
        )
