"""Automated ecological incident report generator using the Gemini API."""

from __future__ import annotations
import os
from typing import Any


def generate_incident_brief(region_name: str, metrics: dict[str, Any], severity: dict[str, Any]) -> str:
    """Generate an actionable brief for municipal/forest authorities via Gemini API."""
    api_key = os.getenv("GEMINI_API_KEY")
    prompt = (
        f"You are an environmental remote-sensing analyst. Write a concise 120-word "
        f"ecological incident brief for local authorities regarding {region_name}. "
        f"Metrics: NDVI delta={metrics['ndvi_change']}, NDBI delta={metrics['ndbi_change']}, "
        f"MNDWI delta={metrics['mndwi_change']}, SAR VH delta={metrics['sar_vh_change_db']} dB. "
        f"Severity Score={severity['score']}/100 ({severity['level']}), "
        f"Primary Threat={severity['primary_threat']}, SAR Confirmed={severity['sar_confirmed']}. "
        f"Include: 1) Observed Change, 2) Ecological Risk, 3) Immediate Recommended Field Action."
    )

    if api_key and api_key != "your-gemini-api-key":
        try:
            from google import genai

            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            if response and response.text:
                return response.text.strip()
        except Exception:
            pass

    sar_note = (
        "confirmed independently through cloud-piercing Sentinel-1 SAR backscatter drops"
        if severity["sar_confirmed"]
        else "pending secondary Sentinel-1 SAR overpass confirmation"
    )
    return (
        f"**Incident Brief — {region_name} ({severity['level']} | Score: {severity['score']}/100)**\n\n"
        f"- **Observed Change:** Multi-temporal analysis detected **{severity['primary_threat']}** "
        f"(NDVI {metrics['ndvi_change']:+.3f}, NDBI {metrics['ndbi_change']:+.3f}, "
        f"MNDWI {metrics['mndwi_change']:+.3f}), {sar_note} ({metrics['sar_vh_change_db']:+.2f} dB).\n"
        f"- **Ecological Risk:** Continued conversion threatens regional flood absorption, biodiversity "
        f"corridors, and carbon storage capacity.\n"
        f"- **Recommended Field Action:** Dispatch rapid ground-verification survey to the flagged "
        f"GeoJSON coordinates, cross-check land-use permits, and issue a stop-work notice if unauthorized."
    )
