"""boot_solver — 3D bin-packing feasibility checker for car boots.

Typical usage::

    from boot_solver import can_fit

    results = can_fit({"large_suitcase": 2, "backpack": 3})
    for car, fits in results.items():
        print(car, "✓" if fits else "✗")

The JSON config path defaults to ``data/dimensions.json`` relative to the
package root. Call :func:`configure` before the first :func:`can_fit` call
to use a different file.
"""

from boot_solver.solver import can_fit, configure

__all__ = ["can_fit", "configure"]
