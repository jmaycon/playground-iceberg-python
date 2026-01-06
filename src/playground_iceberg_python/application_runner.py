from playground_iceberg_python.config.application_config import ApplicationConfig


class ApplicationRunner:
    def __init__(self, app_config: ApplicationConfig | None = None):
        self.app_config = app_config or ApplicationConfig()

    def run(self) -> None:
        service = self.app_config.flight_ticket_service()
        ticket = service.sample_ticket()
        service.insert_ticket(ticket)
        table = service.table
        rows = service.fetch_tickets()

        print(f"Iceberg catalog '{self.app_config.settings.catalog_name}' ready against {self.app_config.settings.jdbc_uri}")
        print(f"Table ready: {'.'.join(self.app_config.settings.iceberg_table_identifier.to_tuple())}")
        format_version = table.properties.get("format-version") or str(self.app_config.settings.format_version)
        print(f"Table format version: {format_version}")
        print("Sample payload validated through Pydantic:")
        print(ticket.model_dump_json(indent=2))
        print("Rows fetched via PyIceberg:")
        print(rows)
