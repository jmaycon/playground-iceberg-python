from playground_iceberg_python.config.application_config import ApplicationConfig


class ApplicationRunner:
    def __init__(self, app_config: ApplicationConfig | None = None):
        self.app_config = app_config or ApplicationConfig()

    def run(self) -> None:
        service = self.app_config.flight_ticket_service()
        table = service.create_or_load_table()
        ticket = service.sample_ticket()
        service.insert_ticket(ticket)
        rows = service.fetch_tickets()

        print(f"Iceberg catalog '{self.app_config.settings.catalog_name}' ready against {self.app_config.settings.jdbc_uri}")
        print(
            f"Table created or loaded: {'.'.join(self.app_config.settings.iceberg_table_identifier.to_tuple()) if self.app_config.settings.iceberg_table_identifier else f'{self.app_config.settings.namespace}.{self.app_config.settings.table}'} "
            f"(format-version={table.properties.get('format-version')})"
        )
        print("Sample payload validated through Pydantic:")
        print(ticket.model_dump_json(indent=2))
        print("Rows fetched via Trino:")
        print(rows)
