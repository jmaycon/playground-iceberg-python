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
from pyspark.sql.types import (
    ArrayType,
    BinaryType,
    DecimalType as SparkDecimalType,
    StringType as SparkStringType,
    StructField,
    StructType as SparkStructType,
    TimestampType as SparkTimestampType,
    DateType as SparkDateType,
)


class FlightTicketSchema(BaseModel):
    model_config = ConfigDict(frozen=True)

    def iceberg_schema(self) -> Schema:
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

    def arrow_schema(self) -> pa.Schema:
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

    def spark_schema(self) -> SparkStructType:
        return SparkStructType(
            [
                StructField("ticket_uuid", BinaryType(), nullable=False),
                StructField("ticket_id", SparkStringType(), nullable=False),
                StructField("price", SparkDecimalType(10, 2), nullable=False),
                StructField(
                    "flight",
                    SparkStructType(
                        [
                            StructField("flight_number", SparkStringType(), nullable=False),
                            StructField("departure_airport", SparkStringType(), nullable=False),
                            StructField("arrival_airport", SparkStringType(), nullable=False),
                            StructField("departure_time", SparkTimestampType(), nullable=False),
                            StructField("arrival_time", SparkTimestampType(), nullable=False),
                        ]
                    ),
                    nullable=False,
                ),
                StructField(
                    "passenger",
                    SparkStructType(
                        [
                            StructField("first_name", SparkStringType(), nullable=False),
                            StructField("last_name", SparkStringType(), nullable=False),
                            StructField("date_of_birth", SparkDateType(), nullable=False),
                        ]
                    ),
                    nullable=False,
                ),
                StructField("seat", SparkStringType(), nullable=False),
                StructField(
                    "baggage",
                    ArrayType(
                        SparkStructType(
                            [
                                StructField("weight_kg", SparkDecimalType(5, 3), nullable=False),
                                StructField("type", SparkStringType(), nullable=False),
                            ]
                        ),
                        containsNull=False,
                    ),
                    nullable=False,
                ),
                StructField("meal_preference", SparkStringType(), nullable=True),
            ]
        )

    def iceberg_create_sql(self, identifier: str, format_version: int) -> str:
        return f"""
        CREATE TABLE IF NOT EXISTS {identifier} (
          ticket_uuid BINARY,
          ticket_id STRING,
          price DECIMAL(10, 2),
          flight STRUCT<
            flight_number: STRING,
            departure_airport: STRING,
            arrival_airport: STRING,
            departure_time: TIMESTAMP,
            arrival_time: TIMESTAMP
          >,
          passenger STRUCT<
            first_name: STRING,
            last_name: STRING,
            date_of_birth: DATE
          >,
          seat STRING,
          baggage ARRAY<STRUCT<weight_kg: DECIMAL(5, 3), type: STRING>>,
          meal_preference STRING
        )
        USING iceberg
        TBLPROPERTIES (
          'format-version'='{format_version}',
          'write.update.mode'='copy-on-write',
          'write.delete.mode'='copy-on-write',
          'write.merge.mode'='copy-on-write'
        )
        """
