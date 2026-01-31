import os
from typing import Any

from app.application.flight_ticket_service import (
    FlightTicketService,
)
from app.config.dynaconf_settings_loader import (
    DynaconfSettingsLoader,
)
from app.config.iceberg_properties import IcebergProperties
from app.infrastructure.flight_ticket_repository import FlightTicketRepository
from app.infrastructure.flight_ticket_schema import FlightTicketSchema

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
    """
    Spring Boot-inspired assembly: Dynaconf properties -> config objects -> services.
    """

    def __init__(self):
        self.settings = self.iceberg_properties()
        self.aws_credentials = self.build_aws_credentials()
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
                aws_credentials=credentials,
            ).create_session()
        return self._spark

    def flight_ticket_repository(self) -> FlightTicketRepository:
        return FlightTicketRepository(
            spark=self.spark_session(),
            properties=self.settings,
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

    def iceberg_properties(self) -> IcebergProperties:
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
        catalog_properties_settings = self._get_value(catalog_settings, "properties")
        engine_settings = self._get_value(iceberg_settings, "enginee")
        spark_settings = self._get_value(engine_settings, "spark")
        return IcebergProperties.model_validate(
            {
                "catalog": CatalogProperties.model_validate(
                    {
                        "name": self._get_value(catalog_settings, "name"),
                        "warehouse": self._get_value(catalog_settings, "warehouse"),
                        "catalog_impl": self._get_value(
                            catalog_properties_settings, "catalog-impl"
                        ),
                        "io_impl": self._get_value(
                            catalog_properties_settings, "io-impl"
                        ),
                        "s3_endpoint": self._get_value(
                            catalog_properties_settings, "s3.endpoint"
                        ),
                        "s3_path_style_access": bool(
                            self._get_value(
                                catalog_properties_settings, "s3.path-style-access"
                            )
                        ),
                        "glue_catalog_id": self._get_value(
                            catalog_properties_settings, "glue.catalog-id"
                        ),
                        "glue_region": self._get_value(
                            catalog_properties_settings, "glue.region"
                        ),
                    }
                ),
                "namespace": self._get_value(catalog_settings, "namespace"),
                "table": self._get_value(catalog_settings, "table"),
                "format_version": int(
                    self._get_value(catalog_settings, "format_version")
                ),
                "spark": SparkProperties.model_validate(
                    {
                        "app_name": self._get_value(
                            spark_settings,
                            "app_name",
                        ),
                        "master": self._get_value(spark_settings, "master"),
                        "ui_enabled": self._get_value(spark_settings, "ui_enabled"),
                        "show_console_progress": self._get_value(
                            spark_settings, "show_console_progress"
                        ),
                        "java_dependencies": self._get_value(
                            spark_settings, "java_dependencies"
                        ),
                        "commit_retry_num_retries": int(
                            self._get_value(spark_settings, "commit_retry_num_retries")
                        ),
                        "commit_retry_min_wait_ms": int(
                            self._get_value(spark_settings, "commit_retry_min_wait_ms")
                        ),
                        "commit_retry_max_wait_ms": int(
                            self._get_value(spark_settings, "commit_retry_max_wait_ms")
                        ),
                    }
                ),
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
