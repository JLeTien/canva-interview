# boot_solver

A pure-Python solver that determines whether a set of luggage items can physically fit inside a car boot (trunk). Evaluates every car type defined in a JSON config file and returns a per-car feasibility result.

---

## Quick start

```python
from boot_solver import can_fit

results = can_fit({"large_suitcase": 2, "backpack": 3})

for car, fits in results.items():
    print(f"{car}: {'fits' if fits else 'does not fit'}")
```

```
volkswagen_golf: does not fit
skoda_superb: fits
dacia_duster: fits
lada_niva: does not fit
```

---

## CLI

```bash
python -m boot_solver --config data/dimensions.json --input '{"large_suitcase": 1, "backpack": 2}'
```

Use `--config` to point at a custom dimensions file. If omitted, `data/dimensions.json` (relative to the package root) is used.

---

## JSON config schema

The dimensions file must be valid JSON with two top-level keys:

```jsonc
{
  "boots": {
    "<car_name>": { "length": <cm>, "width": <cm>, "height": <cm> }
  },
  "luggage": {
    "<item_name>": { "length": <cm>, "width": <cm>, "height": <cm> }
  }
}
```

- All dimension values must be **positive numbers** (integers or floats), in **centimetres**.
- Keys are arbitrary strings used as identifiers in the API input and output.
- At least one boot and one luggage type are recommended, but empty sections are valid.

### Bundled example (`data/dimensions.json`)

| Car | Length | Width | Height |
|-----|--------|-------|--------|
| `volkswagen_golf` | 78 cm | 100 cm | 48 cm |
| `skoda_superb` | 105 cm | 110 cm | 56 cm |
| `dacia_duster` | 97 cm | 99 cm | 83.6 cm |
| `lada_niva` | 54.1 cm | 104.1 cm | 87.7 cm |

| Luggage | Length | Width | Height |
|---------|--------|-------|--------|
| `large_suitcase` | 75 cm | 48 cm | 30 cm |
| `medium_suitcase` | 65 cm | 42 cm | 25 cm |
| `small_suitcase` | 55 cm | 35 cm | 20 cm |
| `duffel_bag` | 60 cm | 30 cm | 25 cm |
| `backpack` | 45 cm | 25 cm | 20 cm |

---

## API reference

### `can_fit(luggage_input: dict[str, int]) -> dict[str, bool]`

Returns a dict mapping every car type in the config to a boolean.

- `True` — all items fit.
- `False` — one or more items cannot be placed (may be a heuristic false negative; never a false positive).

**Raises** `ValueError` if a luggage type key is not present in the config.  
**Raises** `FileNotFoundError` if the config file cannot be found.

Luggage items may be rotated freely in any of the 6 axis-aligned orientations. Items are sorted largest-volume-first before packing to reduce fragmentation.

### `configure(path: str) -> None`

Override the config file path. Must be called before the first `can_fit()` call if you need a non-default path. Clears any cached config so the new file is read on the next call.

---

## Algorithm

The packer uses a **3D guillotine heuristic**:

1. Sort items by descending volume.
2. For each item, try all 6 orientations against all current free rectangular subspaces.
3. On a fit, replace the used subspace with up to 3 guillotine remainder rectangles.
4. If any item cannot be placed, return `False` immediately.

This runs in O(n²) in the number of items — well within the sub-second budget for typical luggage counts (≤ 20 items, ≤ 10 car types). It is a heuristic: it will never return a false positive, but may return a false negative for exotic arrangements it cannot discover.

---

## Running tests

```bash
python3.13 -m pytest
```

No third-party dependencies are required. The test suite uses only the Python standard library and `pytest`.
