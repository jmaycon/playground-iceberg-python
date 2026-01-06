from playground_iceberg_python.application.flight_ticket_service import (
    FlightTicketService,
)
from playground_iceberg_python.config.dynaconf_settings_loader import (
    DynaconfSettingsLoader,
)
from playground_iceberg_python.config.iceberg_properties import IcebergProperties
from playground_iceberg_python.config.iceberg_table_manager import IcebergTableManager
from playground_iceberg_python.config.s3_config import S3Config
from playground_iceberg_python.infrastructure.flight_ticket_repository import FlightTicketRepository
from playground_iceberg_python.infrastructure.flight_ticket_schema import FlightTicketSchema


class ApplicationConfig:
    """
    Spring Boot-inspired assembly: Dynaconf properties -> config objects -> services.
    """

    def __init__(self):
        self.settings = self.iceberg_properties()

    def flight_ticket_schema(self) -> FlightTicketSchema:
        return FlightTicketSchema()
    
    def iceberg_table_manager(self) -> IcebergTableManager:
        return IcebergTableManager(properties=self.settings, icebergSchema=self.flight_ticket_schema())
    
    def flight_ticket_repository(self) -> FlightTicketRepository:        
        return FlightTicketRepository(iceberg_manager=self.iceberg_table_manager())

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
