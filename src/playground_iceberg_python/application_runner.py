from decimal import Decimal

from playground_iceberg_python.config.application_config import ApplicationConfig


class ApplicationRunner:
    def __init__(self, app_config: ApplicationConfig | None = None):
        self.app_config = app_config or ApplicationConfig()

    def run(self) -> None:
        service = self.app_config.flight_ticket_service()
        ticket = service.sample_ticket()
        service.insert_ticket(ticket)
        updated_ticket = ticket.model_copy(update={"price": Decimal("279.99")})
        service.upsert_ticket(updated_ticket)
        rows = service.fetch_tickets()

        print(f"Iceberg catalog '{self.app_config.settings.catalog_name}' ready against {self.app_config.settings.jdbc_uri}")
        print(f"Table ready: {self.app_config.settings.full_table_name}")
        print("Using Spark Iceberg copy-on-write MERGE for upsert.")
        print("Sample payload validated through Pydantic:")
        print(ticket.model_dump_json(indent=2))
        print("Rows fetched via PySpark Iceberg:")
        print(rows)
