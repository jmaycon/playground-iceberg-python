from pathlib import Path

from pydantic import BaseModel, ConfigDict, model_validator


class SparkProperties(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    app_name: str
    master: str
    ui_enabled: bool
    show_console_progress: bool
    java_dependencies: Path
    java_dependencies_classpath: str = ""

    @model_validator(mode="after")
    def _post_construct(self) -> "SparkProperties":
        if not self.java_dependencies.exists():
            message = f"Spark java_dependencies path not found: {self.java_dependencies}"
            raise FileNotFoundError(message)
        if not self.java_dependencies.is_dir():
            message = f"Spark java_dependencies path is not a directory: {self.java_dependencies}"
            raise FileNotFoundError(message)
        jar_paths = tuple(str(path.resolve()) for path in self.java_dependencies.glob("*.jar"))
        if not jar_paths:
            message = f"No Spark/Iceberg jars found in {self.java_dependencies}"
            raise FileNotFoundError(message)
        classpath = ":".join(jar_paths)
        return self.model_copy(update={"java_dependencies_classpath": classpath})
