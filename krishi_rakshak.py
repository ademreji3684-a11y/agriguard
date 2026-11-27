"""
Krishi Rakshak (AgriGuard) - Hyperlocal Climate-Resilient Farming (Kerala)
Python / Streamlit port of the original HTML dashboard.

Run:
    pip install streamlit pandas
    streamlit run krishi_rakshak.py

NOTE: Data for panchayats other than Meppadi, and the contents of the
Plant Doctor / Database / Alerts / Report tabs, are placeholders because the
original HTML was cut off before those sections.
"""
from datetime import datetime

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

# --------------------------------------------------------------------------
# Translations (EN / Malayalam)
# --------------------------------------------------------------------------
I18N = {
    "en": {
        "appTitle": "Krishi Rakshak",
        "appSubtitle": "Hyperlocal Climate-Resilience & Precision Farming • Kerala",
        "tabDashboard": "Panchayat Hub & GIS",
        "tabDoctor": "Scan My Plant (AI Doctor)",
        "tabDatabase": "Kerala Plant Database",
        "tabAlerts": "WhatsApp / SMS / IVR",
        "tabReport": "Krishi Bhavan Report",
        "kpiRain": "24h Hyperlocal Rain",
        "kpiFlood": "Flood & Runoff Risk",
        "kpiSoil": "IoT Soil Moisture",
        "kpiNdvi": "Satellite NDVI Index",
        "gisTitle": "Hyperlocal GIS Flood-Risk & Satellite NDVI Map",
        "gisSub": "Select a farm parcel to inspect elevation, inundation risk & crop advice",
        "layerFlood": "Flood Inundation",
        "layerNdvi": "Satellite NDVI",
        "language": "Language",
        "panchayat": "Panchayat",
        "dispatch": "Dispatch Farmer Alert",
    },
    "ml": {
        "appTitle": "കൃഷി രക്ഷക്",
        "appSubtitle": "പ്രാദേശിക കാലാവസ്ഥാ പ്രതിരോധവും കൃത്യതാ കൃഷിയും • കേരളം",
        "tabDashboard": "പഞ്ചായത്ത് ഹബ് & ജിഐഎസ്",
        "tabDoctor": "എന്റെ ചെടി സ്കാൻ ചെയ്യൂ (AI ഡോക്ടർ)",
        "tabDatabase": "കേരള സസ്യ ഡാറ്റാബേസ്",
        "tabAlerts": "വാട്സ്ആപ്പ് / SMS / IVR",
        "tabReport": "കൃഷിഭവൻ റിപ്പോർട്ട്",
        "kpiRain": "24 മണിക്കൂർ മഴ",
        "kpiFlood": "വെള്ളപ്പൊക്ക സാധ്യത",
        "kpiSoil": "മണ്ണിലെ ഈർപ്പം",
        "kpiNdvi": "ഉപഗ്രഹ NDVI സൂചിക",
        "gisTitle": "പ്രാദേശിക ജിഐഎസ് വെള്ളപ്പൊക്ക & NDVI മാപ്പ്",
        "gisSub": "ഉയരം, വെള്ളപ്പൊക്ക സാധ്യത, വിള ഉപദേശം എന്നിവ കാണാൻ ഒരു പ്ലോട്ട് തിരഞ്ഞെടുക്കുക",
        "layerFlood": "വെള്ളപ്പൊക്കം",
        "layerNdvi": "ഉപഗ്രഹ NDVI",
        "language": "ഭാഷ",
        "panchayat": "പഞ്ചായത്ത്",
        "dispatch": "കർഷകർക്ക് അലേർട്ട് അയയ്ക്കുക",
    },
}

# --------------------------------------------------------------------------
# Panchayat data (only Meppadi is taken from the source HTML)
# --------------------------------------------------------------------------
PANCHAYATS = {
    "meppadi": {
        "label": "Meppadi, Wayanad",
        "tag": "MEPPADI PANCHAYAT • WAYANAD",
        "coords": "11.5542° N, 76.1349° E • Elev: 890m",
        "grid": "Meppadi Ward 4 (2.4 km²)",
        "advisory": "Localized Heavy Rain & Slope Runoff Alert (48mm expected in 24h). "
                    "Clear hillside drainage trenches around Black Pepper & Coffee root zones.",
        "rain": "48.5 mm", "rain_tag": "IMD Grid #KL-12",
        "rain_desc": "Temp: 23°C • Humidity: 89% • Wind: 14 km/h",
        "flood": "Moderate-High", "flood_desc": "Chaliyar / Kabini Micro-Watershed Buffer",
        "soil": "68%", "soil_badge": "Optimal", "soil_desc": "Node #KR-04 • Depth 15cm • pH 6.2",
        "ndvi": "0.76", "ndvi_desc": "Healthy Canopy Density • Low Fungal Stress",
    },
    "champakulam": {
        "label": "Champakulam, Kuttanad",
        "tag": "CHAMPAKULAM PANCHAYAT • ALAPPUZHA",
        "coords": "9.4500° N, 76.4000° E • Elev: 1m (below sea level zones)",
        "grid": "Champakulam Ward 7 (3.1 km²)",
        "advisory": "Placeholder: Kayal water-level rise expected. Check bund integrity around paddy blocks.",
        "rain": "32.0 mm", "rain_tag": "IMD Grid #KL-07",
        "rain_desc": "Temp: 28°C • Humidity: 92% • Wind: 9 km/h",
        "flood": "High", "flood_desc": "Pamba / Manimala Delta Buffer",
        "soil": "91%", "soil_badge": "Saturated", "soil_desc": "Node #KR-11 • Depth 15cm • pH 5.4",
        "ndvi": "0.68", "ndvi_desc": "Moderate Canopy • Waterlogging Stress",
    },
    "alathur": {
        "label": "Alathur, Palakkad",
        "tag": "ALATHUR PANCHAYAT • PALAKKAD",
        "coords": "10.6400° N, 76.5400° E • Elev: 85m",
        "grid": "Alathur Ward 2 (2.8 km²)",
        "advisory": "Placeholder: Dry spell expected. Schedule drip irrigation for early morning.",
        "rain": "2.0 mm", "rain_tag": "IMD Grid #KL-09",
        "rain_desc": "Temp: 33°C • Humidity: 58% • Wind: 18 km/h",
        "flood": "Low", "flood_desc": "Gayatripuzha Basin Buffer",
        "soil": "34%", "soil_badge": "Dry", "soil_desc": "Node #KR-07 • Depth 15cm • pH 6.8",
        "ndvi": "0.59", "ndvi_desc": "Mild Moisture Stress",
    },
    "devikulam": {
        "label": "Devikulam, Idukki",
        "tag": "DEVIKULAM PANCHAYAT • IDUKKI",
        "coords": "10.0900° N, 77.0600° E • Elev: 1650m",
        "grid": "Devikulam Ward 5 (2.2 km²)",
        "advisory": "Placeholder: Cold night / frost risk for cardamom nurseries. Use shade covers.",
        "rain": "12.0 mm", "rain_tag": "IMD Grid #KL-15",
        "rain_desc": "Temp: 11°C • Humidity: 81% • Wind: 20 km/h",
        "flood": "Low-Moderate", "flood_desc": "Landslide-prone slopes: monitor",
        "soil": "55%", "soil_badge": "Good", "soil_desc": "Node #KR-02 • Depth 15cm • pH 5.9",
        "ndvi": "0.81", "ndvi_desc": "Dense Canopy • Low Stress",
    },
}

# Parcel data from the SVG map
PARCELS = {
    "A": {
        "name": "Parcel A (Lowland)", "crop": "Nendran Banana", "elev": "842 m",
        "risk": "High", "ndvi": 0.61,
        "points": "65,155 215,140 245,225 85,235",
        "flood_color": "#f43f5e", "ndvi_color": "#eab308",
        "text": (115, 185),
        "advice": "High inundation risk. Dig drainage channels and stake banana plants against wind.",
    },
    "B": {
        "name": "Parcel B (Mid-Slope)", "crop": "Black Pepper & Ukshi", "elev": "875 m",
        "risk": "Moderate runoff", "ndvi": 0.74,
        "points": "235,65 385,55 405,135 250,145",
        "flood_color": "#f59e0b", "ndvi_color": "#22c55e",
        "text": (272, 98),
        "advice": "Moderate runoff. Clear contour trenches and mulch root zones to limit erosion.",
    },
    "C": {
        "name": "Parcel C (Terrace)", "crop": "Cardamom / Nursery", "elev": "912 m",
        "risk": "Low (safe ridge)", "ndvi": 0.84,
        "points": "415,115 565,105 575,205 425,215",
        "flood_color": "#10b981", "ndvi_color": "#15803d",
        "text": (448, 155),
        "advice": "Safe ridge. Good location for nursery stock and seed storage during heavy rain.",
    },
}

# Placeholder plant database
PLANT_DB = pd.DataFrame([
    {"Crop": "Black Pepper", "Malayalam": "കുരുമുളക്", "Common issue": "Quick wilt (Phytophthora)",
     "Advice": "Improve drainage; Trichoderma + Bordeaux mixture"},
    {"Crop": "Nendran Banana", "Malayalam": "നേന്ത്രവാഴ", "Common issue": "Sigatoka leaf spot",
     "Advice": "Remove infected leaves; copper-based spray"},
    {"Crop": "Cardamom", "Malayalam": "ഏലം", "Common issue": "Katte (mosaic) virus",
     "Advice": "Use disease-free suckers; rogue infected clumps"},
    {"Crop": "Coconut", "Malayalam": "തെങ്ങ്", "Common issue": "Bud rot",
     "Advice": "Clean crown; apply 1% Bordeaux paste"},
    {"Crop": "Paddy", "Malayalam": "നെല്ല്", "Common issue": "Blast / brown spot",
     "Advice": "Balanced nitrogen; resistant varieties"},
])


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def build_gis_svg(layer: str, selected: str) -> str:
    """Builds the interactive-looking GIS map as an inline SVG."""
    parts = [
        '<svg viewBox="0 0 600 260" xmlns="http://www.w3.org/2000/svg" '
        'style="width:100%;background:#0f172a;border-radius:12px">',
        '<path d="M0,40 Q150,70 300,35 T600,55" fill="none" stroke="#334155" stroke-width="1.5" stroke-dasharray="4 4"/>',
        '<path d="M0,130 Q180,100 340,145 T600,120" fill="none" stroke="#334155" stroke-width="1.5" stroke-dasharray="4 4"/>',
        '<path d="M0,210 Q200,240 420,195 T600,225" fill="none" stroke="#334155" stroke-width="1.5" stroke-dasharray="4 4"/>',
        '<path d="M30,250 C140,190 220,170 310,120 C400,70 490,65 585,15" fill="none" '
        'stroke="#38bdf8" stroke-width="8" stroke-linecap="round" opacity="0.65"/>',
        '<text x="435" y="45" fill="#7dd3fc" font-size="10" font-weight="bold">Stream / Thodu</text>',
    ]
    for pid, p in PARCELS.items():
        color = p["flood_color"] if layer == "flood" else p["ndvi_color"]
        stroke_w = 4 if pid == selected else 2.5
        x, y = p["text"]
        parts.append(
            f'<polygon points="{p["points"]}" fill="{color}" fill-opacity="0.45" '
            f'stroke="{color}" stroke-width="{stroke_w}"/>'
            f'<text x="{x}" y="{y}" fill="#fff" font-size="12" font-weight="bold">{p["name"]}</text>'
            f'<text x="{x}" y="{y + 17}" fill="#e2e8f0" font-size="10">{p["crop"]} • {p["elev"]}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def diagnose(filename: str) -> dict:
    """Placeholder 'AI doctor': swap in a real model / API call here."""
    name = filename.lower()
    for crop in PLANT_DB["Crop"]:
        if crop.split()[-1].lower() in name:
            row = PLANT_DB[PLANT_DB["Crop"] == crop].iloc[0]
            return {"crop": crop, "issue": row["Common issue"], "advice": row["Advice"], "confidence": 0.62}
    return {"crop": "Unknown", "issue": "Could not identify", "advice": "Consult your Krishi Bhavan officer.",
            "confidence": 0.0}


# --------------------------------------------------------------------------
# App
# --------------------------------------------------------------------------
st.set_page_config(page_title="Krishi Rakshak | AgriGuard", page_icon="🌱", layout="wide")

if "lang" not in st.session_state:
    st.session_state.lang = "en"
if "alert_log" not in st.session_state:
    st.session_state.alert_log = []

# Header controls
h1, h2, h3 = st.columns([4, 2, 1.2])
with h2:
    key = st.selectbox(
        I18N[st.session_state.lang]["panchayat"],
        list(PANCHAYATS),
        format_func=lambda k: PANCHAYATS[k]["label"],
    )
with h3:
    lang_choice = st.radio(
        I18N[st.session_state.lang]["language"], ["EN", "മലയാളം"], horizontal=True,
        index=0 if st.session_state.lang == "en" else 1,
    )
    st.session_state.lang = "en" if lang_choice == "EN" else "ml"

T = I18N[st.session_state.lang]
P = PANCHAYATS[key]

with h1:
    st.title(f"🌱 {T['appTitle']}  `AgriGuard`")
    st.caption(T["appSubtitle"])

# Advisory banner
st.warning(f"**{P['tag']}**  ·  {P['coords']}\n\n{P['advisory']}", icon="⚠️")

tabs = st.tabs([T["tabDashboard"], T["tabDoctor"], T["tabDatabase"], T["tabAlerts"], T["tabReport"]])

# ---- Tab 1: Dashboard -----------------------------------------------------
with tabs[0]:
    k1, k2, k3, k4 = st.columns(4)
    k1.metric(T["kpiRain"], P["rain"], P["rain_tag"], delta_color="off")
    k1.caption(P["rain_desc"])
    k2.metric(T["kpiFlood"], P["flood"])
    k2.caption(P["flood_desc"])
    k3.metric(T["kpiSoil"], P["soil"], P["soil_badge"], delta_color="off")
    k3.caption(P["soil_desc"])
    k4.metric(T["kpiNdvi"], P["ndvi"], "Sentinel-2", delta_color="off")
    k4.caption(P["ndvi_desc"])

    st.subheader(T["gisTitle"])
    st.caption(f"{T['gisSub']}  ·  GIS GRID: {P['grid']}")

    c_map, c_info = st.columns([2, 1])
    with c_info:
        layer_label = st.radio("Layer", [T["layerFlood"], T["layerNdvi"]], horizontal=True)
        layer = "flood" if layer_label == T["layerFlood"] else "ndvi"
        pid = st.radio("Parcel", list(PARCELS), format_func=lambda k: PARCELS[k]["name"])
        sel = PARCELS[pid]
        st.markdown(
            f"**{sel['name']}**  \nCrop: {sel['crop']}  \nElevation: {sel['elev']}  \n"
            f"Flood risk: {sel['risk']}  \nNDVI: {sel['ndvi']}"
        )
        st.info(sel["advice"])
        if layer == "flood":
            st.caption("🔴 High Flood · 🟠 Runoff Zone · 🟢 Safe Ridge")
        else:
            st.caption("NDVI: yellow = stressed, dark green = dense healthy canopy")
    with c_map:
        components.html(build_gis_svg(layer, pid), height=300)

    if st.button(f"📤 {T['dispatch']}"):
        st.session_state.alert_log.append((datetime.now(), key, P["advisory"]))
        st.toast("Alert queued - see the WhatsApp / SMS / IVR tab")

# ---- Tab 2: Plant doctor --------------------------------------------------
with tabs[1]:
    st.subheader(T["tabDoctor"])
    img = st.file_uploader("Upload a leaf / plant photo", type=["jpg", "jpeg", "png"])
    if img:
        st.image(img, width=320)
        r = diagnose(img.name)
        st.success(f"**Crop:** {r['crop']}  \n**Issue:** {r['issue']}  \n"
                   f"**Advice:** {r['advice']}  \n**Confidence:** {r['confidence']:.0%}")
        st.caption("Placeholder logic matches on filename. Replace diagnose() with a real vision model.")

# ---- Tab 3: Database ------------------------------------------------------
with tabs[2]:
    st.subheader(T["tabDatabase"])
    q = st.text_input("Search crop / issue")
    df = PLANT_DB
    if q:
        mask = df.apply(lambda col: col.astype(str).str.contains(q, case=False)).any(axis=1)
        df = df[mask]
    st.dataframe(df, use_container_width=True, hide_index=True)

# ---- Tab 4: Alerts --------------------------------------------------------
with tabs[3]:
    st.subheader(T["tabAlerts"])
    channels = st.multiselect("Channels", ["WhatsApp", "SMS", "IVR voice call"], default=["WhatsApp", "SMS"])
    msg = st.text_area("Message", value=P["advisory"], height=120)
    if st.button("Send alert"):
        st.session_state.alert_log.append((datetime.now(), key, msg))
        st.success(f"Simulated dispatch to {', '.join(channels) or 'no channels'} "
                   f"for {P['label']}. (Hook up Twilio / WhatsApp Cloud API here.)")
    if st.session_state.alert_log:
        st.markdown("**Dispatch log**")
        for ts, k, m in reversed(st.session_state.alert_log):
            st.text(f"{ts:%d %b %H:%M} | {PANCHAYATS[k]['label']} | {m[:80]}")

# ---- Tab 5: Report --------------------------------------------------------
with tabs[4]:
    st.subheader(T["tabReport"])
    lines = [
        "FARM RESILIENCE REPORT - KRISHI BHAVAN",
        f"Generated: {datetime.now():%d %b %Y %H:%M}",
        f"Panchayat: {P['label']}",
        f"Location: {P['coords']}",
        "",
        f"24h rainfall: {P['rain']} ({P['rain_tag']})",
        f"Flood & runoff risk: {P['flood']} - {P['flood_desc']}",
        f"Soil moisture: {P['soil']} ({P['soil_badge']}) - {P['soil_desc']}",
        f"NDVI: {P['ndvi']} - {P['ndvi_desc']}",
        "",
        "PARCELS",
    ] + [f"- {p['name']}: {p['crop']}, {p['elev']}, risk {p['risk']}, NDVI {p['ndvi']}. {p['advice']}"
         for p in PARCELS.values()] + ["", f"ADVISORY: {P['advisory']}"]
    report = "\n".join(lines)
    st.code(report, language=None)
    st.download_button("Download report (.txt)", report, file_name=f"farm_report_{key}.txt")
