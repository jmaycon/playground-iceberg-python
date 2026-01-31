import os
from playground_iceberg_python.application.flight_ticket_service import (
    FlightTicketService,
)
from playground_iceberg_python.config.dynaconf_settings_loader import (
    DynaconfSettingsLoader,
)
from pathlib import Path

from playground_iceberg_python.config.iceberg_properties import IcebergProperties
from playground_iceberg_python.config.s3_config import S3Config
from playground_iceberg_python.infrastructure.flight_ticket_repository import FlightTicketRepository
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema
from playground_iceberg_python.infrastructure.iceberg.spark_properties import (
    SparkProperties,
)
from playground_iceberg_python.infrastructure.iceberg.spark_session_factory import (
    SparkSessionFactory,
)


class ApplicationConfig:
    """
    Spring Boot-inspired assembly: Dynaconf properties -> config objects -> services.
    """

    def __init__(self):
        self.settings = self.iceberg_properties()
        self._spark = None

    def flight_ticket_schema(self) -> FlightTicketSchema:
        return FlightTicketSchema()

    def spark_session(self):
        if self._spark is None:
            project_root = Path(__file__).resolve().parents[3]
            jars_dir = project_root / "resources" / "jars"
            os.environ["AWS_REGION"] = self.settings.s3.region
            os.environ["AWS_DEFAULT_REGION"] = self.settings.s3.region
            os.environ["AWS_ACCESS_KEY_ID"] = self.settings.s3.access_key
            os.environ["AWS_SECRET_ACCESS_KEY"] = self.settings.s3.secret_key
            spark_properties = SparkProperties.from_iceberg_properties(self.settings)
            self._spark = SparkSessionFactory(
                properties=spark_properties,
                jars_dir=jars_dir,
            ).build()
        return self._spark

    def flight_ticket_repository(self) -> FlightTicketRepository:
        return FlightTicketRepository(
            spark=self.spark_session(),
            properties=self.settings,
            schema=self.flight_ticket_schema(),
        )

    def flight_ticket_service(self) -> FlightTicketService:
        return FlightTicketService(flight_ticket_repository=self.flight_ticket_repository())

    def properties(self) -> dict:
        dynaconf = DynaconfSettingsLoader.load()
        properties = dynaconf.as_dict()
        return properties

    def iceberg_properties(self) -> IcebergProperties:
        dynaconf = DynaconfSettingsLoader.load()
        data = dynaconf.as_dict()
        iceberg_settings = data["ICEBERG"]
        s3_settings = data["S3"]
        return IcebergProperties.model_validate(
            {
                "catalog_name": iceberg_settings["catalog_name"],
                "namespace": iceberg_settings["namespace"],
                "table": iceberg_settings["table"],
                "warehouse": iceberg_settings["warehouse"],
                "jdbc_uri": iceberg_settings["jdbc_uri"],
                "format_version": int(iceberg_settings["format_version"]),
                "s3": {
                    "endpoint": s3_settings["endpoint"],
                    "region": s3_settings["region"],
                    "access_key": s3_settings["access_key"],
                    "secret_key": s3_settings["secret_key"],
                    "path_style": bool(s3_settings["path_style"]),
                },
            }
        )
