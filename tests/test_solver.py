import json
import time
import pytest
import boot_solver.solver as solver
from boot_solver import can_fit, configure


# ── Fixtures ──────────────────────────────────────────────────────────────────

MINIMAL_CONFIG = {
    "boots": {
        "large_suv":      {"length": 105, "width": 110, "height": 56},
        "small_hatchback": {"length": 78,  "width": 100, "height": 48},
    },
    "luggage": {
        "large_suitcase": {"length": 75, "width": 48, "height": 30},
        "small_suitcase": {"length": 55, "width": 35, "height": 20},
    },
}


@pytest.fixture(autouse=True)
def use_minimal_config(tmp_path):
    """Point solver at a tiny in-memory config for every test; restore afterwards."""
    config_file = tmp_path / "dims.json"
    config_file.write_text(json.dumps(MINIMAL_CONFIG))
    configure(str(config_file))
    yield
    # Reset to default so tests in other modules are not affected.
    configure(solver._DEFAULT_CONFIG_PATH)


# ── AC-5: unknown luggage type raises ValueError ──────────────────────────────

def test_unknown_luggage_type_raises():
    with pytest.raises(ValueError, match="Unknown luggage type"):
        can_fit({"doesnt_exist": 1})


def test_unknown_type_message_includes_the_name():
    with pytest.raises(ValueError, match="mystery_bag"):
        can_fit({"mystery_bag": 2})


def test_multiple_unknown_types_all_named():
    with pytest.raises(ValueError, match="alpha") as exc_info:
        can_fit({"alpha": 1, "beta": 1})
    assert "beta" in str(exc_info.value)


# ── AC-6: zero quantity is treated as absent ──────────────────────────────────

def test_zero_quantity_does_not_raise():
    # large_suitcase with qty=0 must not trigger a packing failure.
    result = can_fit({"large_suitcase": 0})
    assert all(result.values())


def test_zero_and_nonzero_mixed():
    # qty=0 entry ignored; one small suitcase fits in both boots.
    result = can_fit({"large_suitcase": 0, "small_suitcase": 1})
    assert result["large_suv"] is True


# ── AC-7: empty input → all True ─────────────────────────────────────────────

def test_empty_input_returns_all_true():
    result = can_fit({})
    assert result == {"large_suv": True, "small_hatchback": True}


# ── AC-8: missing JSON file raises FileNotFoundError ─────────────────────────

def test_missing_config_file_raises(tmp_path):
    configure(str(tmp_path / "no_such_file.json"))
    with pytest.raises(FileNotFoundError):
        can_fit({})


# ── AC-9: all car types appear in output ─────────────────────────────────────

def test_output_contains_every_car_type():
    result = can_fit({"small_suitcase": 1})
    assert set(result.keys()) == {"large_suv", "small_hatchback"}


def test_output_key_count_matches_config_boot_count():
    result = can_fit({})
    assert len(result) == len(MINIMAL_CONFIG["boots"])


# ── AC-10: determinism — same input always returns same output ────────────────

def test_same_input_twice_returns_identical_output():
    first  = can_fit({"large_suitcase": 1})
    second = can_fit({"large_suitcase": 1})
    assert first == second


def test_determinism_with_multiple_items():
    input_data = {"large_suitcase": 1, "small_suitcase": 2}
    assert can_fit(input_data) == can_fit(input_data)


# ── End-to-end sanity: AC-1 and AC-2 wired through can_fit() ─────────────────

def test_single_small_suitcase_fits_in_large_suv():
    # AC-1 exercised through the public interface.
    assert can_fit({"small_suitcase": 1})["large_suv"] is True


def test_five_large_suitcases_do_not_fit_in_small_hatchback():
    # AC-2 exercised through the public interface.
    assert can_fit({"large_suitcase": 5})["small_hatchback"] is False


# ── NFR-1: performance — 20 items × 10 car types in under 1 second ───────────

# Ten car types with varying boot sizes synthesised to stress the packer.
_PERF_CONFIG = {
    "boots": {f"car_{i}": {"length": 80 + i * 5, "width": 90 + i * 3, "height": 50 + i * 2} for i in range(10)},
    "luggage": {"item": {"length": 30, "width": 20, "height": 15}},
}


def test_performance_under_one_second(tmp_path):
    config_file = tmp_path / "perf.json"
    config_file.write_text(json.dumps(_PERF_CONFIG))
    configure(str(config_file))

    start = time.perf_counter()
    can_fit({"item": 20})
    elapsed = time.perf_counter() - start

    assert elapsed < 1.0, f"Solver took {elapsed:.3f}s for 20 items × 10 cars (limit: 1s)"
