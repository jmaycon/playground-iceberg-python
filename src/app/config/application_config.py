import os
import os

from app.application.flight_tickets.flight_ticket_service import (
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
from pyspark.sql import SparkSession


class ApplicationConfig:
    def __init__(self):
        self.aws_credentials = self.build_aws_credentials()
        self.settings = self.iceberg_settings()
        self._spark = None
        os.environ["AWS_REGION"] = self.aws_credentials.region
        os.environ["AWS_DEFAULT_REGION"] = self.aws_credentials.region
        os.environ["AWS_ACCESS_KEY_ID"] = self.aws_credentials.access_key
        os.environ["AWS_SECRET_ACCESS_KEY"] = self.aws_credentials.secret_key

    def flight_ticket_schema(self) -> FlightTicketSchema:
        return FlightTicketSchema()

    def spark_session(self):
        if self._spark is None:
            self._spark = SparkSessionFactory(
                spark=self.settings.spark,
                catalog=self.settings.catalog,
            ).create_session()
        return self._spark

    def flight_ticket_repository(self) -> FlightTicketRepository:
        table_identifier = self.settings.catalog.table_identifier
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
        return DynaconfSettingsLoader.load().as_dict()

    def iceberg_settings(self) -> IcebergModule:
        data = DynaconfSettingsLoader.load().as_dict()
        iceberg_settings = data["FLIGHT_TICKETS"]["ICEBERG"]
        catalog_settings = iceberg_settings["CATALOG"]
        spark_settings = iceberg_settings["ENGINEE"]["SPARK"]
        return IcebergModule.model_validate(
            {
                "catalog": CatalogProperties.model_validate(
                    {
                        "name": catalog_settings["NAME"],
                        "namespace": CatalogNamespace(
                            value=catalog_settings["NAMESPACE"]
                        ),
                        "table": CatalogTableName(value=catalog_settings["TABLE"]),
                    }
                ),
                "spark": SparkProperties.model_validate(
                    {
                        "app_name": spark_settings["APP_NAME"],
                        "config": spark_settings["CONFIG"],
                    }
                ),
            }
        )

    def build_aws_credentials(self) -> AwsCredentials:
        data = DynaconfSettingsLoader.load().as_dict()
        aws_settings = data["AWS"]
        return AwsCredentials.model_validate(
            {
                "region": aws_settings["REGION"],
                "access_key": aws_settings["ACCESS_KEY"],
                "secret_key": aws_settings["SECRET_KEY"],
            }
        )
