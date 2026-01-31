from dataclasses import dataclass


@dataclass(frozen=True)
class CatalogProperties:
    name: str
    uri: str
    warehouse: str
    parameters: dict[str, str]

    def build_parameters(self) -> dict[str, str]:
        parameters = dict(self.parameters)
        parameters["uri"] = self.uri
        parameters["warehouse"] = self.warehouse
        return parameters
