from playground_iceberg_python.config.application_config import ApplicationConfig


class ApplicationRunner:
    def __init__(self, app_config: ApplicationConfig | None = None):
        self.app_config = app_config or ApplicationConfig()

    def run(self) -> None:
        service = self.app_config.flight_ticket_service()
        total_records = 10_000_000
        batch_size = 100_000
        service.populate_random(total=total_records, batch_size=batch_size)
        sample_rows = service.fetch_tickets(limit=5)

        print(f"Iceberg catalog '{self.app_config.settings.catalog_name}' ready against {self.app_config.settings.jdbc_uri}")
        print(f"Table ready: {self.app_config.settings.full_table_name}")
        print(f"Populated {total_records} random tickets in batches of {batch_size}.")
        print("Sample rows fetched via PySpark Iceberg:")
        print(sample_rows)
