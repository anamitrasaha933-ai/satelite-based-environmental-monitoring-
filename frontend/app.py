"""TerraPulse EO — Interactive Streamlit Command Center."""

from __future__ import annotations
import json
import sys
from dataclasses import asdict
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.severity_scorer import calculate_severity
from backend.gemini_reporter import generate_incident_brief

load_dotenv()

st.set_page_config(
    page_title="TerraPulse EO | Satellite Environmental Monitoring",
    page_icon="🛰️",
    layout="wide",
)

CASE_STUDIES = {
    "East Kolkata Wetlands (Ramsar Site)": {
        "geojson": ROOT_DIR / "data" / "cached_aois" / "ekw_2021_2026.geojson",
        "metrics": {
            "ndvi_change": -0.214,
            "ndbi_change": 0.198,
            "mndwi_change": -0.165,
            "sar_vh_change_db": -2.42,
        },
        "area_hectares": 18.4,
        "protected_zone": True,
        "trend": pd.DataFrame(
            {
                "Year": [2021, 2022, 2023, 2024, 2025, 2026],
                "Wetland & Vegetation (NDVI)": [0.58, 0.54, 0.49, 0.45, 0.41, 0.37],
                "Urban Built-Up (NDBI)": [0.12, 0.16, 0.20, 0.24, 0.28, 0.32],
            }
        ),
    },
    "Indian Sundarbans (Mangrove Delta)": {
        "geojson": ROOT_DIR / "data" / "cached_aois" / "sundarbans_erosion.geojson",
        "metrics": {
            "ndvi_change": -0.278,
            "ndbi_change": 0.032,
            "mndwi_change": 0.145,
            "sar_vh_change_db": -3.15,
        },
        "area_hectares": 26.7,
        "protected_zone": True,
        "trend": pd.DataFrame(
            {
                "Year": [2021, 2022, 2023, 2024, 2025, 2026],
                "Mangrove Canopy (NDVI)": [0.74, 0.71, 0.65, 0.59, 0.52, 0.46],
                "Shoreline Inundation (MNDWI)": [0.18, 0.21, 0.25, 0.27, 0.30, 0.33],
            }
        ),
    },
}

st.title("🛰️ TerraPulse EO — Satellite Environmental Intelligence")
st.caption("Doomsnight 2026 | Problem 03: Multi-Sensor Sentinel-2 Optical + Sentinel-1 SAR Monitoring")

with st.sidebar:
    st.header("Monitoring Controls")
    selected_region = st.selectbox("Select Area of Interest (AOI)", list(CASE_STUDIES.keys()))
    sensor_mode = st.radio(
        "Sensor Fusion Mode",
        ["Optical + SAR Fusion (All-Weather)", "Sentinel-1 SAR Only (Cloud-Piercing)", "Sentinel-2 Optical Only"],
    )
    monsoon_sim = st.toggle("Simulate 90% Monsoon Cloud Cover", value=False)
    st.divider()
    st.markdown("**Time Window (Same-Season Match)**")
    st.write("Baseline: `Nov–Dec 2021`")
    st.write("Current: `Nov–Dec 2026`")

study = CASE_STUDIES[selected_region]
metrics = study["metrics"]
severity = asdict(
    calculate_severity(
        ndvi_change=metrics["ndvi_change"],
        ndbi_change=metrics["ndbi_change"],
        mndwi_change=metrics["mndwi_change"],
        sar_vh_change_db=metrics["sar_vh_change_db"],
        area_hectares=study["area_hectares"],
        protected_zone=study["protected_zone"],
    )
)

if monsoon_sim and sensor_mode == "Sentinel-2 Optical Only":
    st.warning(
        "Heavy cloud cover (90%) detected! Optical-only monitoring is occluded. "
        "Switch to **Optical + SAR Fusion** or **Sentinel-1 SAR Only** to pierce monsoon clouds."
    )

col1, col2, col3, col4 = st.columns(4)
col1.metric("Damage Severity Score", f"{severity['score']} / 100", severity["level"], delta_color="inverse")
col2.metric("Vegetation Delta (NDVI)", f"{metrics['ndvi_change']:+.3f}", "Canopy Loss", delta_color="inverse")
col3.metric("Urban Sprawl (NDBI)", f"{metrics['ndbi_change']:+.3f}", "Built-Up Gain", delta_color="inverse")
col4.metric("SAR Radar Delta (VH)", f"{metrics['sar_vh_change_db']:+.2f} dB", "Cloud-Proof Confirmed")

left, right = st.columns([1.2, 1])

with left:
    st.subheader("Flagged Ecological Hotspots")
    geojson_data = json.loads(study["geojson"].read_text(encoding="utf-8"))
    rows = []
    for feat in geojson_data["features"]:
        props = feat["properties"]
        ring = feat["geometry"]["coordinates"][0]
        lon = sum(pt[0] for pt in ring) / len(ring)
        lat = sum(pt[1] for pt in ring) / len(ring)
        rows.append(
            {
                "Hotspot": props["name"],
                "Threat": props["threat"],
                "Area (ha)": props["area_ha"],
                "Severity": props["severity"],
                "lat": lat,
                "lon": lon,
            }
        )
    df_hotspots = pd.DataFrame(rows)
    st.map(df_hotspots[["lat", "lon"]], zoom=10)
    st.dataframe(df_hotspots[["Hotspot", "Threat", "Area (ha)", "Severity"]], use_container_width=True, hide_index=True)

with right:
    st.subheader("5-Year Multi-Temporal Trend")
    fig = px.line(
        study["trend"],
        x="Year",
        y=study["trend"].columns[1:],
        markers=True,
        template="plotly_dark",
    )
    fig.update_layout(legend_title_text="Index", height=320, margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("AI Ecological Incident Brief")
    if st.button("Generate Authority Brief (Gemini API)", type="primary"):
        with st.spinner("Synthesizing satellite telemetry..."):
            st.markdown(generate_incident_brief(selected_region, metrics, severity))
    else:
        st.info("Click **Generate Authority Brief** to convert flagged hotspot telemetry into an actionable report.")
