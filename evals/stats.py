from math import sqrt


def wilson(passed, total, z=1.96):
    """95% confidence interval for a pass rate. Holds up better than the simple formula on small samples."""
    if not total:
        return None
    p = passed / total
    middle = p + z * z / (2 * total)
    spread = z * sqrt(p * (1 - p) / total + z * z / (4 * total * total))
    scale = 1 + z * z / total
    return max(0.0, (middle - spread) / scale), min(1.0, (middle + spread) / scale)


def rate(values):
    """Summarise True/False results. None means the check does not apply to that case."""
    values = [v for v in values if v is not None]
    passed, interval = sum(values), wilson(sum(values), len(values))
    return {"passed": passed, "total": len(values),
            "rate": round(passed / len(values), 4) if values else None,
            "ci95": [round(x, 4) for x in interval] if interval else None}
