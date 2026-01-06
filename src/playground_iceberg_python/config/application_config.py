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
from playground_iceberg_python.infrastructure.trino_client import TrinoClient


class ApplicationConfig:
    """
    Spring Boot-inspired assembly: Dynaconf properties -> config objects -> services.
    """

    def __init__(self):
        self.settings = self._load_settings()

    def flight_ticket_service(self) -> FlightTicketService:
        iceberg_config = IcebergConfig.initialize(self.settings)
        repository = FlightTicketRepository(iceberg_config)
        trino_client = TrinoClient(self.settings.trino)
        return FlightTicketService(repository, trino_client)

    def _load_settings(self) -> IcebergConfigProperties:
        dynaconf = DynaconfSettingsLoader.load()
        data = dynaconf.as_dict()
        catalog_name = data["CATALOG_NAME"]
        namespace = data["NAMESPACE"]
        table = data["TABLE"]
        warehouse = data["WAREHOUSE"]
        jdbc_uri = data["JDBC_URI"]
        s3_settings = data["S3"]
        trino_settings = data["TRINO"]
        return IcebergConfigProperties(
            catalog_name=catalog_name,
            namespace=namespace,
            table=table,
            warehouse=warehouse,
            jdbc_uri=jdbc_uri,
            s3=S3Config(
                endpoint=s3_settings.get("endpoint"),
                region=s3_settings.get("region"),
                access_key=s3_settings.get("access_key"),
                secret_key=s3_settings.get("secret_key"),
                path_style=s3_settings.get("path_style"),
            ),
            trino=TrinoConfig(
                host=trino_settings.get("host"),
                port=trino_settings.get("port"),
                user=trino_settings.get("user"),
                catalog=trino_settings.get("catalog"),
                schema=trino_settings.get("schema"),
            ),
        )
