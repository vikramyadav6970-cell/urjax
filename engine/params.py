"""Parameter loader for URJA-X.

Reads strictly from config/params.yaml in accordance with AGENTS.md Rule 5.
No magic numbers in code.
"""

from pathlib import Path
from typing import Any, Dict
import yaml

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "params.yaml"


def load_params(config_path: Path | str | None = None) -> Dict[str, Any]:
    """Load configuration parameters from YAML.

    Args:
        config_path: Optional path to params.yaml. Defaults to config/params.yaml.

    Returns:
        Dictionary containing all structured parameters.

    Raises:
        FileNotFoundError: If the specified configuration file does not exist.
    """
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found at: {path}")

    with open(path, "r", encoding="utf-8") as f:
        params = yaml.safe_load(f)
    return params


class ParamsRegistry:
    """Singleton-like registry for global parameter access."""

    _instance = None
    _params = None

    @classmethod
    def get(cls, config_path: Path | str | None = None) -> Dict[str, Any]:
        """Retrieve cached parameters or load them on first access."""
        if cls._params is None or config_path is not None:
            cls._params = load_params(config_path)
        return cls._params

    @classmethod
    def reload(cls, config_path: Path | str | None = None) -> Dict[str, Any]:
        """Force reload parameters from disk."""
        cls._params = load_params(config_path)
        return cls._params
