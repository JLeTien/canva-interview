import os
from boot_solver.config import Dimensions, load_config
from boot_solver import packer

# Resolved relative to this file so the package works from any working directory.
_DEFAULT_CONFIG_PATH = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "data", "dimensions.json")
)

_config_path: str = _DEFAULT_CONFIG_PATH
_boots: dict[str, Dimensions] | None = None
_luggage: dict[str, Dimensions] | None = None


def configure(path: str) -> None:
    """Set the JSON config file path and clear any cached config.

    Must be called before the first can_fit() call if a non-default path is needed,
    or in tests to point at a temporary fixture file.
    """
    global _config_path, _boots, _luggage
    _config_path = path
    _boots = None
    _luggage = None


def _ensure_loaded() -> tuple[dict[str, Dimensions], dict[str, Dimensions]]:
    """Lazy-load the config once and cache it for the lifetime of the process."""
    global _boots, _luggage
    if _boots is None:
        _boots, _luggage = load_config(_config_path)
    return _boots, _luggage  # type: ignore[return-value]  # _luggage is set by load_config


def can_fit(luggage_input: dict[str, int]) -> dict[str, bool]:
    """Return whether the requested luggage fits in each car boot from the config.

    Args:
        luggage_input: maps luggage type name to quantity.
                       Zero-quantity entries are silently skipped (AC-6).

    Returns:
        A dict keyed by every car type in the config, value True if all items fit.

    Raises:
        ValueError: if any luggage type in luggage_input is not in the config (AC-5).
        FileNotFoundError: if the configured JSON file does not exist (AC-8).
    """
    boots, luggage = _ensure_loaded()

    # Validate all types upfront so the error message names every unknown key at once.
    unknown = sorted(k for k in luggage_input if k not in luggage)
    if unknown:
        raise ValueError(f"Unknown luggage type(s): {', '.join(unknown)}")

    # Expand each type × quantity into a flat list; qty=0 entries contribute nothing.
    items: list[Dimensions] = [
        luggage[name]
        for name, qty in luggage_input.items()
        for _ in range(qty)
        if qty > 0
    ]

    return {
        car_type: packer.can_pack(boot_dims, items)
        for car_type, boot_dims in boots.items()
    }
