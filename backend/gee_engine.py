"""Multi-sensor Google Earth Engine (Sentinel-2 Optical + Sentinel-1 SAR) pipeline."""

from __future__ import annotations
import os
from typing import Any

try:
    import ee
except ImportError:
    ee = None


def init_earth_engine(project_id: str | None = None) -> bool:
    """Initialize Google Earth Engine if credentials and project ID are available."""
    if ee is None:
        return False
    proj = project_id or os.getenv("GEE_PROJECT_ID")
    if not proj or proj == "your-google-cloud-project-id":
        return False
    try:
        ee.Initialize(project=proj)
        return True
    except Exception:
        return False


def mask_s2_clouds(image: Any) -> Any:
    qa = image.select("QA60")
    cloud_bit_mask = 1 << 10
    cirrus_bit_mask = 1 << 11
    mask = qa.bitwiseAnd(cloud_bit_mask).eq(0).And(qa.bitwiseAnd(cirrus_bit_mask).eq(0))
    return image.updateMask(mask).divide(10000)


def get_optical_indices(aoi: Any, start_date: str, end_date: str) -> Any:
    s2 = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(aoi)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 25))
        .map(mask_s2_clouds)
        .median()
        .clip(aoi)
    )
    ndvi = s2.normalizedDifference(["B8", "B4"]).rename("NDVI")
    ndbi = s2.normalizedDifference(["B11", "B8"]).rename("NDBI")
    mndwi = s2.normalizedDifference(["B3", "B11"]).rename("MNDWI")
    return ee.Image.cat([ndvi, ndbi, mndwi])


def get_sar_backscatter(aoi: Any, start_date: str, end_date: str) -> Any:
    return (
        ee.ImageCollection("COPERNICUS/S1_GRD")
        .filterBounds(aoi)
        .filterDate(start_date, end_date)
        .filter(ee.Filter.eq("instrumentMode", "IW"))
        .filter(ee.Filter.listContains("transmitterReceiverPolarisation", "VH"))
        .select(["VV", "VH"])
        .median()
        .clip(aoi)
    )


def compute_environmental_delta(
    coords: list,
    t1_range: tuple[str, str],
    t2_range: tuple[str, str],
) -> dict[str, Any]:
    """Compute matched-season optical & SAR deltas over a polygon, with demo fallback."""
    if init_earth_engine():
        aoi = ee.Geometry.Polygon(coords)
        opt_delta = get_optical_indices(aoi, *t2_range).subtract(
            get_optical_indices(aoi, *t1_range)
        )
        vh_delta = (
            get_sar_backscatter(aoi, *t2_range)
            .select("VH")
            .subtract(get_sar_backscatter(aoi, *t1_range).select("VH"))
            .rename("VH_DELTA")
        )
        stats = (
            opt_delta.addBands(vh_delta)
            .reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=aoi,
                scale=20,
                maxPixels=1e8,
            )
            .getInfo()
        )
        return {
            "mode": "live_gee",
            "ndvi_change": round(float(stats.get("NDVI") or 0.0), 4),
            "ndbi_change": round(float(stats.get("NDBI") or 0.0), 4),
            "mndwi_change": round(float(stats.get("MNDWI") or 0.0), 4),
            "sar_vh_change_db": round(float(stats.get("VH_DELTA") or 0.0), 4),
        }

    # Offline/cached demonstration fallback when GEE credentials are not set
    return {
        "mode": "demo_cached",
        "ndvi_change": -0.214,
        "ndbi_change": 0.186,
        "mndwi_change": -0.142,
        "sar_vh_change_db": -2.35,
    }
