"""Locate the installed application's data directory and load optional .env files."""

from __future__ import annotations

from collections.abc import Mapping, MutableMapping
import os
from pathlib import Path


class ApplicationEnvironmentError(RuntimeError):
    """The installed application storage environment is not configured."""


def default_data_root() -> Path:
    """Return the standard default application data directory."""
    return (Path.home() / ".local" / "share" / "proforge").resolve()


def parse_dotenv(text: str) -> dict[str, str]:
    """Parse a minimal KEY=VALUE .env file without external dependencies."""
    values: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export ") and len(line) > 7:
            line = line[7:].strip()
        if "=" not in line:
            continue
        key, raw_value = line.split("=", 1)
        key = key.strip()
        if not key or any(ch.isspace() for ch in key):
            continue
        raw_value = raw_value.strip()
        if len(raw_value) >= 2 and raw_value[0] == raw_value[-1] and raw_value[0] in ("'", '"'):
            quote = raw_value[0]
            value = raw_value[1:-1]
            if quote == '"':
                value = value.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")
        else:
            # Strip unquoted inline comments preceded by whitespace.
            for idx, ch in enumerate(raw_value):
                if ch == "#" and idx > 0 and raw_value[idx - 1].isspace():
                    raw_value = raw_value[:idx].rstrip()
                    break
            value = raw_value
        values[key] = value
    return values


def load_dotenv(
    path: Path | str | None = None,
    environment: MutableMapping[str, str] | None = None,
) -> dict[str, str]:
    """Load missing keys from a .env file into the process environment.

    Existing shell environment variables always take precedence over .env.
    """
    target = Path.cwd() / ".env" if path is None else Path(path)
    if not target.is_file():
        return {}
    parsed = parse_dotenv(target.read_text(encoding="utf-8"))
    env = os.environ if environment is None else environment
    loaded: dict[str, str] = {}
    for key, value in parsed.items():
        if key not in env or env[key] == "":
            env[key] = value
            loaded[key] = value
    return loaded


def application_data_root(
    environment: Mapping[str, str] | None = None,
) -> Path:
    """Read the absolute application data directory, defaulting to ~/.local/share/proforge."""
    values = os.environ if environment is None else environment
    configured = values.get("PROTEIN_WORKBENCH_DATA_ROOT")
    if configured is None or not configured.strip():
        return default_data_root()
    data_root = Path(configured.strip()).expanduser()
    if not data_root.is_absolute():
        raise ApplicationEnvironmentError(
            "PROTEIN_WORKBENCH_DATA_ROOT must be absolute"
        )
    return data_root
