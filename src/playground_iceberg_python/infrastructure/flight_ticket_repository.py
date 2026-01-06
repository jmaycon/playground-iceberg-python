from playground_iceberg_python.config.iceberg_config import IcebergConfig


class FlightTicketRepository:
    def __init__(self, iceberg_config: IcebergConfig):
        self.iceberg_config = iceberg_config

    def get_table(self):
        return self.iceberg_config.table
