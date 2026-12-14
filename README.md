# TerraPulse EO — All-Weather Satellite Environmental Intelligence

> **Doomsnight 2026 | GDG on Campus NSEC | Problem 03: Satellite-Based Environmental Monitoring**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Google Earth Engine](https://img.shields.io/badge/Data-Google_Earth_Engine-34A853.svg)](https://earthengine.google.com/)
[![Gemini API](https://img.shields.io/badge/AI-Gemini_API-4285F4.svg)](https://ai.google.dev/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Overview
Rapid urbanization, deforestation, and climate change continuously transform natural ecosystems. Traditional optical satellite pipelines fail during heavy monsoon cloud cover and generate false alarms from seasonal farming cycles.

**TerraPulse EO** fuses **Sentinel-2 optical imagery (10m)** with cloud-piercing **Sentinel-1 Synthetic Aperture Radar (SAR)** to detect three simultaneous ecological threats:
1. **Deforestation & Canopy Loss** (`NDVI` drop + `SAR VH` backscatter drop)
2. **Illegal Urban Encroachment** (`NDBI` built-up expansion)
3. **Wetland & Water Shrinkage** (`MNDWI` surface-water delta)

## System Architecture

```mermaid
flowchart LR
    A[Sentinel-2 Optical<br/>10m Multispectral] --> C[Cloud-Side Fusion<br/>Google Earth Engine]
    B[Sentinel-1 SAR<br/>All-Weather Radar] --> C
    C --> D[Same-Season Delta<br/>Change Detection]
    D --> E[Severity Scorer<br/>0-100 Hotspot GeoJSON]
    E --> F[Gemini API<br/>Incident Briefs]
    E --> G[Interactive Dashboard<br/>Streamlit Command Center]
```

## Featured Case Studies
* **East Kolkata Wetlands (Ramsar Site):** Quantifying urban concrete encroachment onto protected peri-urban wetlands (2021–2026).
* **Indian Sundarbans:** Monitoring mangrove shoreline erosion and cyclone recovery through monsoon cloud cover.

## Quickstart

```bash
git clone https://github.com/<your-username>/terra-pulse-eo.git
cd terra-pulse-eo
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### Run the Interactive Dashboard
```bash
streamlit run frontend/app.py
```

### Run the FastAPI Backend (Optional API Mode)
```bash
uvicorn backend.main:app --reload
```

> **Demo Mode Included:** If `GEE_PROJECT_ID` or `GEMINI_API_KEY` is not yet configured, TerraPulse EO automatically loads cached regional telemetry for the East Kolkata Wetlands and Sundarbans so you can test and present immediately.
