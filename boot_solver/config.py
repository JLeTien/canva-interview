import json
from dataclasses import dataclass

# Named aliases make function signatures self-documenting without adding classes.
type BootConfig = dict[str, "Dimensions"]
type LuggageConfig = dict[str, "Dimensions"]


@dataclass(frozen=True)
class Dimensions:
    """Immutable rectangular cuboid dimensions in centimetres."""

    length: float
    width: float
    height: float

    @property
    def volume(self) -> float:
        """Total volume in cubic centimetres."""
        return self.length * self.width * self.height


def load_config(path: str) -> tuple[BootConfig, LuggageConfig]:
    """Load boot and luggage dimensions from a JSON file.

    Args:
        path: Filesystem path to the JSON config file.

    Returns:
        A ``(boots, luggage)`` tuple where each value is a dict mapping
        name strings to :class:`Dimensions` objects.

    Raises:
        FileNotFoundError: if *path* does not exist.
        json.JSONDecodeError: if the file is not valid JSON.
        ValueError: if any dimension value is missing, non-numeric, or non-positive.
    """
    try:
        with open(path) as f:
            data = json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"Config file not found: {path}")
    # json.JSONDecodeError is not caught here — stdlib's message is already clear
    # and the caller gets the precise line/column of the syntax error.

    boots = _parse_section(data.get("boots", {}), "boots")
    luggage = _parse_section(data.get("luggage", {}), "luggage")
    return boots, luggage


def _parse_section(section: dict, label: str) -> dict[str, Dimensions]:
    return {name: _parse_dims(raw, f"{label}.{name}") for name, raw in section.items()}


def _parse_dims(raw: dict, location: str) -> Dimensions:
    fields: dict[str, float] = {}
    for field in ("length", "width", "height"):
        value = raw.get(field)
        if value is None:
            raise ValueError(f"{location}: missing field '{field}'")
        if not isinstance(value, (int, float)) or value <= 0:
            raise ValueError(
                f"{location}.{field}: expected a positive number, got {value!r}"
            )
        fields[field] = float(value)
    return Dimensions(**fields)
