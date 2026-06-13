import json
import pytest
from boot_solver.config import Dimensions, load_config


# ── Helpers ──────────────────────────────────────────────────────────────────

def write_json(path, data):
    path.write_text(json.dumps(data))
    return str(path)


MINIMAL_VALID = {
    "boots":   {"golf": {"length": 78.0, "width": 100.0, "height": 48.0}},
    "luggage": {"large_suitcase": {"length": 75, "width": 48, "height": 30}},
}


# ── Happy path ────────────────────────────────────────────────────────────────

def test_returns_correct_dimensions(tmp_path):
    boots, luggage = load_config(write_json(tmp_path / "d.json", MINIMAL_VALID))

    assert boots["golf"] == Dimensions(length=78.0, width=100.0, height=48.0)
    assert luggage["large_suitcase"] == Dimensions(length=75.0, width=48.0, height=30.0)


def test_all_keys_loaded(tmp_path):
    data = {
        "boots": {
            "golf":   {"length": 78.0,  "width": 100.0, "height": 48.0},
            "superb": {"length": 105.0, "width": 110.0, "height": 56.0},
            "duster": {"length": 97.0,  "width": 99.0,  "height": 83.6},
        },
        "luggage": {
            "large_suitcase":  {"length": 75, "width": 48, "height": 30},
            "medium_suitcase": {"length": 65, "width": 42, "height": 25},
            "small_suitcase":  {"length": 55, "width": 35, "height": 20},
        },
    }
    boots, luggage = load_config(write_json(tmp_path / "d.json", data))

    assert set(boots)   == {"golf", "superb", "duster"}
    assert set(luggage) == {"large_suitcase", "medium_suitcase", "small_suitcase"}


def test_integers_coerced_to_float(tmp_path):
    # Integers are valid input; _parse_dims must store them as float.
    data = {
        "boots":   {"car": {"length": 100, "width": 80, "height": 60}},
        "luggage": {"bag": {"length": 50,  "width": 40, "height": 30}},
    }
    boots, _ = load_config(write_json(tmp_path / "d.json", data))

    assert boots["car"].length == 100.0
    assert isinstance(boots["car"].length, float)


def test_loads_real_dimensions_file():
    # Smoke-test against the actual config used in production.
    boots, luggage = load_config("data/dimensions.json")

    assert len(boots)   == 4
    assert len(luggage) == 5
    assert "volkswagen_golf" in boots
    assert "large_suitcase"  in luggage


def test_volume_property(tmp_path):
    boots, _ = load_config(write_json(tmp_path / "d.json", MINIMAL_VALID))
    golf = boots["golf"]

    assert golf.volume == pytest.approx(78.0 * 100.0 * 48.0)


# ── Error cases ───────────────────────────────────────────────────────────────

def test_file_not_found_raises():
    with pytest.raises(FileNotFoundError, match="Config file not found"):
        load_config("/no/such/file.json")


def test_invalid_json_raises(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("{ not valid json }")
    with pytest.raises(json.JSONDecodeError):
        load_config(str(bad))


def test_negative_dimension_raises(tmp_path):
    data = {"boots": {"car": {"length": -10, "width": 80, "height": 60}}, "luggage": {}}
    with pytest.raises(ValueError, match="boots.car.length"):
        load_config(write_json(tmp_path / "d.json", data))


def test_zero_dimension_raises(tmp_path):
    data = {"boots": {"car": {"length": 0, "width": 80, "height": 60}}, "luggage": {}}
    with pytest.raises(ValueError, match="boots.car.length"):
        load_config(write_json(tmp_path / "d.json", data))


def test_missing_field_raises(tmp_path):
    data = {"boots": {"car": {"length": 100, "width": 80}}, "luggage": {}}  # no height
    with pytest.raises(ValueError, match="missing field 'height'"):
        load_config(write_json(tmp_path / "d.json", data))


def test_non_numeric_dimension_raises(tmp_path):
    data = {"boots": {"car": {"length": "big", "width": 80, "height": 60}}, "luggage": {}}
    with pytest.raises(ValueError, match="boots.car.length"):
        load_config(write_json(tmp_path / "d.json", data))


def test_luggage_validation_also_raises(tmp_path):
    data = {"boots": {}, "luggage": {"bag": {"length": 50, "width": -5, "height": 20}}}
    with pytest.raises(ValueError, match="luggage.bag.width"):
        load_config(write_json(tmp_path / "d.json", data))
