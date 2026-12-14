"""Environmental Damage Severity Scoring (0-100) and classification."""

from __future__ import annotations
from dataclasses import dataclass


@dataclass
class SeverityResult:
    score: int
    level: str
    primary_threat: str
    sar_confirmed: bool


def calculate_severity(
    ndvi_change: float,
    ndbi_change: float,
    mndwi_change: float,
    sar_vh_change_db: float,
    area_hectares: float = 12.0,
    protected_zone: bool = True,
) -> SeverityResult:
    """Calculate a 0-100 severity score combining optical indices, SAR confirmation, and area."""
    veg_loss = max(0.0, -ndvi_change) * 140.0
    urban_gain = max(0.0, ndbi_change) * 130.0
    water_loss = max(0.0, -mndwi_change) * 110.0
    sar_penalty = max(0.0, -sar_vh_change_db) * 8.0
    area_factor = min(20.0, area_hectares * 0.6)

    raw_score = veg_loss + urban_gain + water_loss + sar_penalty + area_factor
    if protected_zone:
        raw_score *= 1.25

    score = int(max(0, min(100, round(raw_score))))
    sar_confirmed = sar_vh_change_db <= -1.2

    if score >= 75:
        level = "CRITICAL"
    elif score >= 50:
        level = "HIGH"
    elif score >= 25:
        level = "MODERATE"
    else:
        level = "LOW"

    threats = {
        "Illegal Urban Encroachment": max(0.0, ndbi_change),
        "Deforestation / Canopy Loss": max(0.0, -ndvi_change),
        "Wetland & Water Shrinkage": max(0.0, -mndwi_change),
    }
    primary_threat = max(threats, key=threats.get)

    return SeverityResult(
        score=score,
        level=level,
        primary_threat=primary_threat,
        sar_confirmed=sar_confirmed,
    )
