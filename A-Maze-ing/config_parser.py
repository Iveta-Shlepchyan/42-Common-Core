import os
from typing import Any, Dict, Tuple

REQUIRED_KEYS = ("WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT")
OPTIONAL_KEYS = ("SEED",)
INT_KEYS = ("WIDTH", "HEIGHT", "SEED")
POINT_KEYS = ("ENTRY", "EXIT")


class ConfigError(ValueError):
    """Raised for any problem with the configuration file or its values."""


def _parse_int(key: str, value: str, line_number: int) -> int:
    try:
        return int(value)
    except ValueError:
        raise ConfigError(f"Line {line_number}: {key} must be an integer, "
                          f"got '{value}'.") from None


def _parse_point(key: str, value: str, line_number: int) -> Tuple[int, int]:
    parts = [p.strip() for p in value.split(",")]
    if len(parts) != 2:
        raise ConfigError(f"Line {line_number}: {key} must be 'x,y', "
                          f"got '{value}'.")
    return (_parse_int(key, parts[0], line_number),
            _parse_int(key, parts[1], line_number))


def _parse_bool(key: str, value: str, line_number: int) -> bool:
    lowered = value.lower()
    if lowered not in ("true", "false"):
        raise ConfigError(f"Line {line_number}: {key} must be 'True' or "
                          f"'False', got '{value}'.")
    return lowered == "true"


def _read_lines(config_path: str) -> Dict[str, Any]:
    config: Dict[str, Any] = {}

    try:
        with open(config_path, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except FileNotFoundError:
        raise ConfigError(f"Config file '{config_path}' not found.") from None
    except IsADirectoryError:
        raise ConfigError(f"'{config_path}' is a directory, "
                          "not a file.") from None
    except PermissionError:
        raise ConfigError(f"No permission to read '{config_path}'.") from None
    except UnicodeDecodeError:
        raise ConfigError(f"'{config_path}' is not a valid UTF-8 "
                          "text file.") from None
    except OSError as err:
        raise ConfigError(f"Cannot read '{config_path}': {err}.") from None

    for line_number, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue

        if "=" not in line:
            raise ConfigError(f"Line {line_number}: Invalid format, "
                              "expected KEY=VALUE.")

        key, value = (s.strip() for s in line.split("=", 1))

        if key not in REQUIRED_KEYS + OPTIONAL_KEYS:
            raise ConfigError(f"Line {line_number}: Unknown key '{key}'.")
        if key in config:
            raise ConfigError(f"Line {line_number}: Duplicate key '{key}'.")
        if not value:
            raise ConfigError(f"Line {line_number}: {key} has no value.")

        if key in INT_KEYS:
            config[key] = _parse_int(key, value, line_number)
        elif key in POINT_KEYS:
            config[key] = _parse_point(key, value, line_number)
        elif key == "PERFECT":
            config[key] = _parse_bool(key, value, line_number)
        else:
            config[key] = value

    return config


def _validate_data(config: Dict[str, Any]) -> None:
    missing = [k for k in REQUIRED_KEYS if k not in config]
    if missing:
        raise ConfigError("Missing required parameters: "
                          f"{', '.join(missing)}.")

    width, height = config["WIDTH"], config["HEIGHT"]
    if width <= 0 or height <= 0:
        raise ConfigError("WIDTH and HEIGHT must be greater than 0.")

    for key in POINT_KEYS:
        x, y = config[key]
        if not (0 <= x < width and 0 <= y < height):
            raise ConfigError(f"{key} coordinates {config[key]} "
                              "out of bounds.")

    if config["ENTRY"] == config["EXIT"]:
        raise ConfigError("ENTRY and EXIT coordinates cannot be identical.")


def _validate_output_file(path: str) -> None:
    if not path:
        raise ConfigError("OUTPUT_FILE parameter cannot be empty.")
    if os.path.isdir(path):
        raise ConfigError(f"OUTPUT_FILE '{path}' is a directory.")

    parent = os.path.dirname(os.path.abspath(path))
    if not os.path.isdir(parent):
        raise ConfigError(f"OUTPUT_FILE directory '{parent}' "
                          "does not exist.")
    if os.path.exists(path):
        if not os.access(path, os.W_OK):
            raise ConfigError(f"No permission to write '{path}'.")
    elif not os.access(parent, os.W_OK):
        raise ConfigError(f"No permission to create files in '{parent}'.")


def parse_config(config_path: str) -> Dict[str, Any]:
    """Read and fully validate a config file.

    Returns a dict with WIDTH, HEIGHT, ENTRY, EXIT, OUTPUT_FILE, PERFECT
    and optionally SEED. Raises ConfigError (a ValueError) on any problem.
    """
    config = _read_lines(config_path)
    _validate_data(config)
    _validate_output_file(config["OUTPUT_FILE"])
    return config
