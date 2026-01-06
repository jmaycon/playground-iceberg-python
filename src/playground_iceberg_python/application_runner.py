from playground_iceberg_python.config.application_config import ApplicationConfig


class ApplicationRunner:
    def __init__(self, app_config: ApplicationConfig | None = None):
        self.app_config = app_config or ApplicationConfig()

    def run(self) -> None:
        service = self.app_config.flight_ticket_service()
        ticket = service.sample_ticket()
#        service.insert_ticket(ticket)
        updated_ticket = ticket.model_copy(update={"price": ticket.price + 10})
        service..upsert_ticket(updated_ticket)
        sample_rows = service.fetch_tickets(limit=5)

        print(f"Iceberg catalog '{self.app_config.settings.catalog_name}' ready against {self.app_config.settings.jdbc_uri}")
        print(f"Table ready: {self.app_config.settings.full_table_name}")
        print("Inserted one sample ticket and applied an upsert.")
        print("Sample rows fetched via PySpark Iceberg:")
        print(sample_rows)
