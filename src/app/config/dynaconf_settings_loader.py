from pathlib import Path

from dynaconf import Dynaconf


class DynaconfSettingsLoader:
    @staticmethod
    def load() -> Dynaconf:
        """
        Load Dynaconf settings from resources/application.yml.
        Example: DynaconfSettingsLoader.load()
        """
        config_dir = Path(__file__).resolve().parent
        project_root = config_dir.parent.parent.parent
        settings_files = [str(project_root / "resources" / "application.yml")]
        return Dynaconf(
            settings_files=settings_files,
            environments=False,
            envvar_prefix=None,
            load_dotenv=True,
            root_path=project_root,
        )
