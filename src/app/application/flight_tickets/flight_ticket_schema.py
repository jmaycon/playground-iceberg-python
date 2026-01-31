import pyarrow as pa
from dataclasses import dataclass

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


@dataclass(frozen=True)
class FlightTicketSchema:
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
                            StructField(
                                "flight_number", SparkStringType(), nullable=False
                            ),
                            StructField(
                                "departure_airport", SparkStringType(), nullable=False
                            ),
                            StructField(
                                "arrival_airport", SparkStringType(), nullable=False
                            ),
                            StructField(
                                "departure_time", SparkTimestampType(), nullable=False
                            ),
                            StructField(
                                "arrival_time", SparkTimestampType(), nullable=False
                            ),
                        ]
                    ),
                    nullable=False,
                ),
                StructField(
                    "passenger",
                    SparkStructType(
                        [
                            StructField(
                                "first_name", SparkStringType(), nullable=False
                            ),
                            StructField("last_name", SparkStringType(), nullable=False),
                            StructField(
                                "date_of_birth", SparkDateType(), nullable=False
                            ),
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
                                StructField(
                                    "weight_kg", SparkDecimalType(5, 3), nullable=False
                                ),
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
        PARTITIONED BY (bucket(32, ticket_id))
        TBLPROPERTIES (
          'format-version'='{format_version}',
          'write.update.mode'='merge-on-read',
          'write.delete.mode'='merge-on-read',
          'write.merge.mode'='merge-on-read'
        )
        """
