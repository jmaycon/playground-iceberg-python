from playground_iceberg_python.config.iceberg_table_manager import IcebergTableManager


class FlightTicketRepository:
    def __init__(self, iceberg_manager: IcebergTableManager):
        self.iceberg_manager = iceberg_manager

    def get_table(self):
        return self.iceberg_manager.table
