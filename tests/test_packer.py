import pytest
from boot_solver.config import Dimensions
from boot_solver.packer import can_pack, rotations


# ── rotations() ───────────────────────────────────────────────────────────────

def test_rotations_returns_six():
    assert len(rotations(Dimensions(1, 2, 3))) == 6


def test_rotations_covers_all_six_permutations():
    rots = {(r.length, r.width, r.height) for r in rotations(Dimensions(1, 2, 3))}
    assert rots == {(1,2,3), (1,3,2), (2,1,3), (2,3,1), (3,1,2), (3,2,1)}


def test_rotations_cube_all_identical():
    # Cube has only one unique orientation; all 6 permutations should be equal.
    assert all(r == Dimensions(5, 5, 5) for r in rotations(Dimensions(5, 5, 5)))


# ── Edge cases ────────────────────────────────────────────────────────────────

def test_empty_items_always_fits():
    # Nothing to pack always succeeds, even in the tiniest boot.
    assert can_pack(Dimensions(1, 1, 1), []) is True


# ── AC-1: single item fits ────────────────────────────────────────────────────

def test_single_item_fits_exactly():
    # Item dimensions are identical to the boot — exact fit.
    boot = Dimensions(75, 48, 30)
    assert can_pack(boot, [Dimensions(75, 48, 30)]) is True


def test_single_small_suitcase_in_large_suv_boot():
    # AC-1: small suitcase (55×35×20) in an SUV-class boot (105×110×56).
    boot = Dimensions(105, 110, 56)
    assert can_pack(boot, [Dimensions(55, 35, 20)]) is True


def test_single_item_fits_with_room_to_spare():
    boot = Dimensions(200, 200, 200)
    assert can_pack(boot, [Dimensions(10, 10, 10)]) is True


# ── AC-2: items do not fit ────────────────────────────────────────────────────

def test_single_item_larger_than_boot_in_all_orientations():
    # Every rotation of (20,20,20) exceeds the (10,10,10) boot.
    assert can_pack(Dimensions(10, 10, 10), [Dimensions(20, 20, 20)]) is False


def test_five_large_suitcases_exceed_hatchback_boot():
    # AC-2: 5 × large suitcase (75×48×30) — combined volume 540,000 cm³
    # exceeds a golf-sized boot (78×100×48) at 374,400 cm³.
    boot  = Dimensions(78, 100, 48)
    items = [Dimensions(75, 48, 30)] * 5
    assert can_pack(boot, items) is False


# ── Multiple items ────────────────────────────────────────────────────────────

def test_two_items_fill_boot_exactly():
    # Two half-cuboid items fill the boot perfectly when split along the length axis.
    boot  = Dimensions(100, 50, 50)
    items = [Dimensions(50, 50, 50), Dimensions(50, 50, 50)]
    assert can_pack(boot, items) is True


def test_three_items_fit():
    boot  = Dimensions(90, 50, 50)
    items = [Dimensions(30, 50, 50), Dimensions(30, 50, 50), Dimensions(30, 50, 50)]
    assert can_pack(boot, items) is True


def test_two_items_combined_volume_exceeds_boot():
    # Combined item volume (1,200) exceeds boot volume (1,000).
    boot  = Dimensions(10, 10, 10)
    items = [Dimensions(6, 10, 10), Dimensions(6, 10, 10)]
    assert can_pack(boot, items) is False


# ── AC-3: rotation required ───────────────────────────────────────────────────

def test_item_fits_only_when_rotated():
    # AC-3: boot is tall and narrow; item (80×25×25) only fits when stood on end
    # as (25, 25, 80) — default orientation (80, 25, 25) fails because 80 > 30.
    boot = Dimensions(30, 30, 100)
    assert can_pack(boot, [Dimensions(80, 25, 25)]) is True


def test_item_in_transposed_boot_requires_rotation():
    # Item fits only when its longest axis is aligned with the boot's shortest axis.
    boot = Dimensions(20, 100, 20)
    item = Dimensions(15, 15, 90)  # default: 90 > 20; rotated (15, 90, 15): fits
    assert can_pack(boot, [item]) is True


# ── AC-4: exact volume match, wrong shape ─────────────────────────────────────

def test_item_same_volume_as_boot_but_too_long_in_all_orientations():
    # AC-4: every rotation of (100, 2, 5) has 100 as one dimension; 100 > 10.
    boot = Dimensions(10, 10, 10)   # volume = 1,000
    item = Dimensions(100, 2, 5)    # volume = 1,000 — same volume, wrong shape
    assert can_pack(boot, [item]) is False


def test_items_fill_volume_exactly_but_shape_prevents_packing():
    # Four items whose combined volume equals the boot, but are all too wide.
    # boot  = 10 × 10 × 10 = 1,000
    # items = 4 × (25 × 2 × 5) = 4 × 250 = 1,000 — but 25 > 10 in every rotation
    boot  = Dimensions(10, 10, 10)
    items = [Dimensions(25, 2, 5)] * 4
    assert can_pack(boot, items) is False
