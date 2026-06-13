from boot_solver.config import Dimensions


def rotations(d: Dimensions) -> list[Dimensions]:
    """Return all 6 axis-aligned orientations of d (every permutation of its three dimensions)."""
    l, w, h = d.length, d.width, d.height
    return [
        Dimensions(l, w, h),
        Dimensions(l, h, w),
        Dimensions(w, l, h),
        Dimensions(w, h, l),
        Dimensions(h, l, w),
        Dimensions(h, w, l),
    ]


def can_pack(boot: Dimensions, items: list[Dimensions]) -> bool:
    """Return True if all items can be packed into boot.

    Uses a 3D guillotine heuristic:
      1. Sort items largest-volume-first to reduce free-space fragmentation.
      2. For each item, try all 6 orientations against all current free spaces.
      3. On a successful fit, replace the used space with up to 3 guillotine sub-spaces.
      4. If any item cannot be placed, return False immediately.

    Correctness guarantee: never returns a false positive.
    Known limitation: may return False for arrangements the heuristic cannot discover.
    """
    if not items:
        return True

    sorted_items = sorted(items, key=lambda d: d.volume, reverse=True)
    free_spaces: list[Dimensions] = [boot]

    for item in sorted_items:
        placed = False

        for orientation in rotations(item):
            for i, space in enumerate(free_spaces):
                if _fits(orientation, space):
                    # Replace this space with the up-to-3 remainders left after placement.
                    free_spaces.pop(i)
                    free_spaces.extend(_split(space, orientation))
                    placed = True
                    break
            if placed:
                # Double-break: exit the orientations loop once a space has been found.
                break

        if not placed:
            return False

    return True


def _fits(item: Dimensions, space: Dimensions) -> bool:
    """True if item fits inside space without rotation (caller applies rotation via rotations())."""
    return (
        item.length <= space.length
        and item.width  <= space.width
        and item.height <= space.height
    )


def _split(space: Dimensions, item: Dimensions) -> list[Dimensions]:
    """Guillotine-split space after placing item in its lower-left-front corner.

    Produces up to 3 non-overlapping rectangles that together cover every part
    of the original space not occupied by the item:

        ┌──────────────────────┐
        │   item  │  right (1) │  ← full original width and height
        ├─────────┤            │
        │ back(2) │            │  ← item.length wide, full original height
        ├─────────┘            │
        │ above(3)             │  ← item footprint, remaining height
        └──────────────────────┘

    Only non-zero remainders are returned.
    """
    remainders = []

    # (1) To the right of the item — spans the full original width and height.
    if space.length > item.length:
        remainders.append(Dimensions(
            space.length - item.length,
            space.width,
            space.height,
        ))

    # (2) Behind the item — same length as the item, spans the full original height.
    if space.width > item.width:
        remainders.append(Dimensions(
            item.length,
            space.width - item.width,
            space.height,
        ))

    # (3) Above the item — constrained to the item's footprint.
    if space.height > item.height:
        remainders.append(Dimensions(
            item.length,
            item.width,
            space.height - item.height,
        ))

    return remainders
