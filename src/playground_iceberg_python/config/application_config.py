from playground_iceberg_python.application.flight_ticket_service import (
    FlightTicketService,
)
from playground_iceberg_python.config.dynaconf_settings_loader import (
    DynaconfSettingsLoader,
)
from playground_iceberg_python.config.iceberg_config import IcebergConfig
from playground_iceberg_python.config.iceberg_config_properties import IcebergConfigProperties
from playground_iceberg_python.config.s3_config import S3Config
from playground_iceberg_python.config.trino_config import TrinoConfig
from playground_iceberg_python.infrastructure.flight_ticket_repository import FlightTicketRepository


class ApplicationConfig:
    """
    Spring Boot-inspired assembly: Dynaconf properties -> config objects -> services.
    """

    def __init__(self):
        self.settings = self._load_settings()

    def flight_ticket_service(self) -> FlightTicketService:
        iceberg_config = IcebergConfig(properties=self.settings)
        repository = FlightTicketRepository(iceberg_config)
        return FlightTicketService(repository)

    def _load_settings(self) -> IcebergConfigProperties:
        dynaconf = DynaconfSettingsLoader.load()
        data = dynaconf.as_dict()
        iceberg_settings = data["ICEBERG"]
        s3_settings = data["S3"]
        trino_settings = data["TRINO"]
        return IcebergConfigProperties.model_validate(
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
                "trino": {
                    "host": trino_settings["host"],
                    "port": int(trino_settings["port"]),
                    "user": trino_settings["user"],
                    "catalog": trino_settings["catalog"],
                    "schema": trino_settings["schema"],
                },
            }
        )
