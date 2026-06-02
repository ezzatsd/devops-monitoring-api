import json
import logging
import pathlib

from models import Server

logger = logging.getLogger(__name__)


class ConfigError(ValueError):
    """Raised when configuration loading fails."""

    pass


class ConfigLoader:
    """Loads server configuration from a JSON file."""

    def __init__(self, path: str):
        self.path = pathlib.Path(path)

    def load(self) -> list[Server]:
        """Load and return servers from the config file.

        Raises:
            ConfigError: If the file is missing, invalid, or has bad server data.
        """
        try:
            raw = self.path.read_text(encoding="utf-8")
            data = json.loads(raw)
            servers = [Server(**item) for item in data]
        except FileNotFoundError as error:
            raise ConfigError(f"Configuration file not found: {self.path}") from error
        except json.JSONDecodeError as error:
            raise ConfigError(f"Invalid JSON in configuration file: {self.path}") from error
        except TypeError as error:
            raise ConfigError(f"Invalid server configuration in: {self.path}") from error

        logger.info("Loaded %s servers from %s", len(servers), self.path)
        return servers
