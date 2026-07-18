from dataclasses import dataclass


@dataclass(frozen=True)
class IconOptimize:
    sharpness: float | None = None
    unsharp_radius: float | None = None
    unsharp_percent: int | None = None
    unsharp_threshold: int | None = None


ICON_OPTIMIZE = {
    256: IconOptimize(),

    128: IconOptimize(
        sharpness=1.10,
    ),

    64: IconOptimize(
        unsharp_radius=1,
        unsharp_percent=120,
        unsharp_threshold=3,
    ),

    48: IconOptimize(
        unsharp_radius=1,
        unsharp_percent=140,
        unsharp_threshold=3,
    ),

    32: IconOptimize(
        unsharp_radius=1,
        unsharp_percent=170,
        unsharp_threshold=2,
    ),

    16: IconOptimize(
        unsharp_radius=1,
        unsharp_percent=220,
        unsharp_threshold=1,
    ),
}