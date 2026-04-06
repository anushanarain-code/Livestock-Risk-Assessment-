import streamlit as st
from PIL import Image, ImageStat, ImageFilter
import numpy as np

st.set_page_config(layout="wide")

# =========================
# HEADER
# =========================
st.title("🐔 Livestock Welfare Inspection & Decision Intelligence System")
st.caption("Policy-grade | Semi-automated | AI-upgradeable")

st.info("Upload → Perception → Interpretation → Decision → Policy")

# =========================
# ARCHITECTURE
# =========================
st.markdown("## 🧠 System Architecture")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 1. Perception Layer")
    st.write("Extracts species + welfare signals")

with col2:
    st.markdown("### 2. Interpretation Layer")
    st.write("Signals → score → welfare risk")

with col3:
    st.markdown("### 3. Decision Layer")
    st.write("Actor-specific outputs")

st.markdown("👉 Transparent system (NOT a black box)")

# =========================
# CONTEXT
# =========================
st.sidebar.header("📍 Context")

species_input = st.sidebar.selectbox("Species", ["Poultry", "Dairy"])
district = st.sidebar.text_input("District", "Sample District")

actor = st.sidebar.selectbox(
    "Target Actor",
    ["Policymaker", "Financial Institution", "Enforcement Agency", "NGO"]
)

# =========================
# FIELD-GRADE SPECIES DETECTION
# =========================
def detect_species(img):

    img = img.resize((224,224))
    arr = np.array(img)

    gray = img.convert("L")
    stat = ImageStat.Stat(gray)

    contrast = stat.stddev[0]

    edges = gray.filter(ImageFilter.FIND_EDGES)
    edge_density = ImageStat.Stat(edges).mean[0]

    texture = np.var(arr)

    # Spatial density
    threshold = np.mean(arr)
    dense_pixels = np.sum(arr > threshold)
    density_ratio = dense_pixels / arr.size

    # Color clustering
    color_std = np.std(arr)

    poultry_score = 0
    dairy_score = 0

    # Poultry patterns
    if edge_density > 28: poultry_score += 2
    if texture > 900: poultry_score += 2
    if density_ratio > 0.55: poultry_score += 1
    if color_std > 50: poultry_score += 1

    # Dairy patterns
    if edge_density < 25: dairy_score += 2
    if texture < 800: dairy_score += 2
    if density_ratio < 0.5: dairy_score += 1
    if color_std < 45: dairy_score += 1

    diff = abs(poultry_score - dairy_score)

    if diff <= 1:
        return "Uncertain", 0.4

    if poultry_score > dairy_score:
        confidence = min(0.9, 0.5 + diff * 0.1)
        return "Poultry", round(confidence,2)
    else:
        confidence = min(0.9, 0.5 + diff * 0.1)
        return "Dairy", round(confidence,2)

# =========================
# PERCEPTION
# =========================
def perception(img):

    gray = img.convert("L")
    stat = ImageStat.Stat(gray)

    contrast = stat.stddev[0]

    edges = gray.filter(ImageFilter.FIND_EDGES)
    edge_density = ImageStat.Stat(edges).mean[0]

    color_var = np.mean(ImageStat.Stat(img.convert("RGB")).stddev)

    crowding = min(5, max(1, edge_density / 10))
    cleanliness = min(5, max(1, color_var / 15))
    injury = min(5, max(1, (30 - contrast) / 6))

    return {
        "crowding": round(crowding,2),
        "cleanliness": round(cleanliness,2),
        "injury": round(injury,2)
    }

# =========================
# INTERPRETATION
# =========================
def interpret(signals, species):

    if species == "Poultry":
        score = signals["crowding"]*0.5 + signals["cleanliness"]*0.3 + signals["injury"]*0.2
    else:
        score = signals["crowding"]*0.3 + signals["cleanliness"]*0.4 + signals["injury"]*0.3

    if score >= 3.5:
        return score, "High", "High risk of disease transmission and distress"
    elif score >= 2.5:
        return score, "Moderate", "Moderate welfare concern"
    else:
        return score, "Low", "Acceptable conditions"

# =========================
# DECISION
# =========================
def decision(actor, risk):

    if actor == "Policymaker":
        return ["Increase inspections", "Strengthen regulation"]

    if actor == "Financial Institution":
        return ["Flag ESG risk", "Review exposure"]

    if actor == "Enforcement Agency":
        return ["Immediate inspection", "Issue compliance notice"]

    if actor == "NGO":
        return ["Advocacy campaign", "Field investigation"]

# =========================
# MAIN
# =========================
uploaded = st.file_uploader(
    "📸 Upload Images",
    type=["jpg","png","jpeg"],
    accept_multiple_files=True
)

scores = []

if uploaded:

    for i, f in enumerate(uploaded):

        img = Image.open(f)

        st.subheader(f"🏠 Farm {i+1}")
        st.image(img, width=250)

        # -------- SPECIES DETECTION --------
        detected, confidence = detect_species(img)

        st.write(f"🔍 Detected Species: **{detected}**")
        st.write(f"Confidence: {confidence}")

        if detected == "Uncertain":
            st.warning("⚠️ System uncertain — using selected species")

        elif detected != species_input:
            st.error("⚠️ Species mismatch — review input")

        # -------- PERCEPTION --------
        signals = perception(img)
        st.write("🧠 Signals:", signals)

        # -------- INTERPRETATION --------
        score, risk, meaning = interpret(signals, species_input)

        st.write(f"Score: {round(score,2)}")
        st.write(f"Risk Level: {risk}")
        st.write(f"Risk Meaning: {meaning}")

        # -------- DECISION --------
        st.write("🎯 Actor-Specific Actions")
        for a in decision(actor, risk):
            st.write("-", a)

        scores.append(score)

# =========================
# DASHBOARD
# =========================
if scores:
    st.subheader("📊 System Dashboard")

    avg = np.mean(scores)

    col1, col2 = st.columns(2)
    col1.metric("Average Score", round(avg,2))
    col2.metric("Farms Analysed", len(scores))

# =========================
# DISTRICT
# =========================
if scores:
    st.subheader("🏛️ District Intelligence")

    avg = np.mean(scores)

    if avg > 3.5:
        status = "High Concern"
    elif avg > 2.5:
        status = "Moderate Concern"
    else:
        status = "Low Concern"

    st.write("District:", district)
    st.write("Average Score:", round(avg,2))
    st.write("Status:", status)

# =========================
# FOOTER
# =========================
st.markdown("---")
st.caption("© Anusha Narain | Ahimsa Fellowship (2025–26)")
