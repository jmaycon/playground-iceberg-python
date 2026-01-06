from dataclasses import dataclass


@dataclass(frozen=True)
class IcebergTableIdentifier:
    namespace: str
    table: str

    def to_tuple(self) -> tuple[str, str]:
        return (self.namespace, self.table)
