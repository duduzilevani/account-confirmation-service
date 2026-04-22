# configurations.py
import os
import configparser
from pathlib import Path


class Config:
    """Simple configuration loader using config.ini"""

    def __init__(self, config_file: str = "config.ini") -> None:
        self.config = configparser.ConfigParser()
        self.config_path = self._find_config_file(config_file)
        self.config.read(self.config_path)

    def _find_config_file(self, filename: str) -> str:
        """
        Locate config file dynamically:
        1. Current working directory
        2. Project root (one level up)
        """
        cwd_path = Path(os.getcwd()) / filename
        if cwd_path.exists():
            return str(cwd_path)

        base_dir = Path(__file__).resolve().parent.parent
        fallback_path = base_dir / filename
        if fallback_path.exists():
            return str(fallback_path)

        raise FileNotFoundError(f"{filename} not found in project directories")

    def get(self, section: str, key: str, fallback: str | None = None) -> str:
        """Get value from config file"""
        if not self.config.has_section(section):
            raise ValueError(f"Section [{section}] not found in {self.config_path}")

        return self.config.get(section, key, fallback=fallback)