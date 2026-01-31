import os
import os
from typing import Any

from app.application.flight_ticket_service import (
    FlightTicketService,
)
from app.config.dynaconf_settings_loader import (
    DynaconfSettingsLoader,
)
from app.infrastructure.iceberg.iceberg_module import IcebergModule
from app.infrastructure.iceberg.table_identifier import (
    CatalogNamespace,
    CatalogTableName,
)
from app.application.flight_tickets.flight_ticket_repository import (
    FlightTicketRepository,
)
from app.application.flight_tickets.flight_ticket_schema import FlightTicketSchema

from app.infrastructure.aws.aws_credentials import AwsCredentials
from app.infrastructure.iceberg.catalog_properties import (
    CatalogProperties,
)
from app.infrastructure.iceberg.spark_properties import (
    SparkProperties,
)
from app.infrastructure.iceberg.spark_session_factory import (
    SparkSessionFactory,
)


class ApplicationConfig:
    def __init__(self):
        self.aws_credentials = self.build_aws_credentials()
        self.settings = self.iceberg_settings()
        self._spark = None

    def flight_ticket_schema(self) -> FlightTicketSchema:
        return FlightTicketSchema()

    def spark_session(self):
        if self._spark is None:
            credentials = self.aws_credentials
            os.environ["AWS_REGION"] = credentials.region
            os.environ["AWS_DEFAULT_REGION"] = credentials.region
            os.environ["AWS_ACCESS_KEY_ID"] = credentials.access_key
            os.environ["AWS_SECRET_ACCESS_KEY"] = credentials.secret_key
            self._spark = SparkSessionFactory(
                spark=self.settings.spark,
                catalog=self.settings.catalog,
            ).create_session()
        return self._spark

    def flight_ticket_repository(self) -> FlightTicketRepository:
        table_identifier = self.settings.catalog.table_identifier
        if table_identifier is None:
            raise ValueError("Iceberg table_identifier must be configured.")
        return FlightTicketRepository(
            spark=self.spark_session(),
            table_identifier=table_identifier,
            schema=self.flight_ticket_schema(),
        )

    def flight_ticket_service(self) -> FlightTicketService:
        return FlightTicketService(
            flight_ticket_repository=self.flight_ticket_repository()
        )

    def properties(self) -> dict:
        dynaconf = DynaconfSettingsLoader.load()
        properties = dynaconf.as_dict()
        return properties

    def iceberg_settings(self) -> IcebergModule:
        dynaconf = DynaconfSettingsLoader.load()
        data = dynaconf.as_dict()
        flight_tickets = self._get_section(
            data,
            "FLIGHT_TICKETS",
            "FLIGHT-TICKETS",
            "flight-tickets",
            "flight_tickets",
        )
        iceberg_settings = self._get_value(flight_tickets, "iceberg")
        catalog_settings = self._get_value(iceberg_settings, "catalog")
        engine_settings = self._get_value(iceberg_settings, "enginee")
        spark_settings = self._get_value(engine_settings, "spark")
        return IcebergModule.model_validate(
            {
                "catalog": CatalogProperties.model_validate(
                    {
                        "name": self._get_value(catalog_settings, "name"),
                        "namespace": CatalogNamespace(
                            value=self._get_value(catalog_settings, "namespace")
                        ),
                        "table": CatalogTableName(
                            value=self._get_value(catalog_settings, "table")
                        ),
                    }
                ),
                "spark": SparkProperties.model_validate(
                    {
                        "app_name": self._get_value(spark_settings, "app_name"),
                        "config": self._get_value(spark_settings, "config"),
                    }
                ),
                "aws_credentials": self.aws_credentials,
            }
        )

    def build_aws_credentials(self) -> AwsCredentials:
        dynaconf = DynaconfSettingsLoader.load()
        data = dynaconf.as_dict()
        aws_settings = self._get_section(data, "AWS", "aws")
        return AwsCredentials.model_validate(
            {
                "region": self._get_value(aws_settings, "region"),
                "access_key": self._get_value(aws_settings, "access_key"),
                "secret_key": self._get_value(aws_settings, "secret_key"),
            }
        )

    def _get_section(self, data: dict, *keys: str) -> dict:
        for key in keys:
            if key in data:
                return data[key]
        message = f"Missing settings section. Expected one of: {', '.join(keys)}"
        raise KeyError(message)

    def _get_value(self, data: dict, key: str, default: Any = None) -> Any:
        if key in data:
            return data[key]
        upper = key.upper()
        if upper in data:
            return data[upper]
        lower = key.lower()
        if lower in data:
            return data[lower]
        dashed = key.replace("_", "-")
        if dashed in data:
            return data[dashed]
        if default is not None:
            return default
        message = f"Missing settings key '{key}'"
        raise KeyError(message)
