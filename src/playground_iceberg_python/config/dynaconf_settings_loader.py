from pathlib import Path

from dynaconf import Dynaconf


class DynaconfSettingsLoader:
    @staticmethod
    def load() -> Dynaconf:
        project_root = Path(__file__).resolve().parents[3]
        resources_dir = project_root / "resources"
        settings_files = [str(resources_dir / "application.yml")]
        return Dynaconf(
            settings_files=settings_files,
            environments=False,
            envvar_prefix=None,
            lowercase_read=False,
            load_dotenv=True,
            root_path=project_root,
        )
