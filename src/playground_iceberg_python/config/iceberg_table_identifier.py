from dataclasses import dataclass


@dataclass(frozen=True)
class CatalogNamespace:
    value: str

    def to_tuple(self) -> tuple[str, ...]:
        return (self.value,)


@dataclass(frozen=True)
class CatalogTableName:
    value: str


@dataclass(frozen=True)
class IcebergTableIdentifier:
    namespace: CatalogNamespace
    table: CatalogTableName

    def to_tuple(self) -> tuple[str, str]:
        return (self.namespace.value, self.table.value)
