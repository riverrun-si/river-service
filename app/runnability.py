def compute_status(
    level_cm: float | None,
    min_runnable_cm: float,
    high_cm: float,
    dangerous_cm: float,
) -> str:
    if level_cm is None:
        return "unknown"
    if level_cm < min_runnable_cm:
        return "too_low"
    if level_cm < high_cm:
        return "runnable"
    if level_cm < dangerous_cm:
        return "high"
    return "dangerous"


def compute_trend(
    level_cm: float | None,
    previous_level_cm: float | None,
    tolerance_cm: float,
) -> str:
    if level_cm is None or previous_level_cm is None:
        return "unknown"
    change = level_cm - previous_level_cm
    if change > tolerance_cm:
        return "rising"
    if change < -tolerance_cm:
        return "falling"
    return "steady"