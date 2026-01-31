from app.config.application_config import ApplicationConfig


class ApplicationRunner:
    def __init__(self, app_config: ApplicationConfig | None = None):
        self.app_config = app_config or ApplicationConfig()

    def run(self) -> None:
        service = self.app_config.flight_ticket_service()
        ticket = service.sample_ticket()
        updated_ticket = ticket.model_copy(update={"price": ticket.price + 10})
        service.upsert_ticket(updated_ticket)
        total_records = 10_000_000_000
        batch_size = 10_000
        service.populate_random(total=total_records, batch_size=batch_size)
        sample_rows = service.fetch_tickets(limit=5)

        print(f"Iceberg catalog '{self.app_config.settings.catalog.name}' ready.")
        table_identifier = self.app_config.settings.catalog.table_identifier
        full_table_name = table_identifier.full_table_name if table_identifier else None
        print(f"Table ready: {full_table_name}")
        print(
            "Inserted one sample ticket, applied an upsert, then bulk-loaded random tickets."
        )
        print(f"Bulk load size: {total_records} rows in batches of {batch_size}.")
        print("Sample rows fetched via PySpark Iceberg (post-merge-on-read):")
        print(sample_rows)
