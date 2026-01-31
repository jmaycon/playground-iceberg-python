from pydantic import BaseModel, ConfigDict, Field


class CatalogProperties(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    uri: str
    warehouse: str
    parameters: dict[str, str] = Field(default_factory=dict)

    def build_parameters(self) -> dict[str, str]:
        parameters = dict(self.parameters)
        parameters["uri"] = self.uri
        parameters["warehouse"] = self.warehouse
        return parameters
