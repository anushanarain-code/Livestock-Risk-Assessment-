import streamlit as st
from PIL import Image, ImageStat, ImageFilter
import numpy as np

st.set_page_config(layout="wide")

# =========================
# HEADER
# =========================
st.title("🐔 Livestock Welfare Inspection & Decision Intelligence System")
st.caption("Policy-grade | Semi-automated | AI-assisted (prototype)")

st.info("Upload → Perception → Interpretation → Decision → Policy")

# =========================
# ABOUT
# =========================
st.markdown("## 🧠 About This Tool")

st.write("""
This system supports:
- Field inspections  
- Welfare risk identification  
- Policy prioritisation  
- Enforcement planning  

It combines:
- Image-based signals  
- Rule-based scoring  
- Decision logic  
- Actor-specific outputs  

👉 This is a **decision intelligence system**, not just a scoring tool.
""")

# =========================
# ARCHITECTURE
# =========================
st.markdown("## 🧠 System Architecture")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 1. Perception Layer")
    st.write("Extracts signals from images (crowding, cleanliness, injury)")

with col2:
    st.markdown("### 2. Interpretation Layer")
    st.write("Signals → score → welfare risk")

with col3:
    st.markdown("### 3. Decision Layer")
    st.write("Actor-specific strategy outputs")

st.markdown("👉 Transparent system (NOT a black box)")

# =========================
# CONTEXT
# =========================
st.sidebar.header("📍 Context")

species_input = st.sidebar.selectbox("Species (Inspector Input)", ["Poultry", "Dairy"])
district = st.sidebar.text_input("District", "Sample District")

actor = st.sidebar.selectbox(
    "Target Actor",
    ["Policymaker", "Financial Institution", "Enforcement Agency", "NGO"]
)

# =========================
# SAFE SPECIES DETECTION (DEMO ONLY)
# =========================
def detect_species_demo(img):

    gray = img.convert("L")
    stat = ImageStat.Stat(gray)

    contrast = stat.stddev[0]
    edges = gray.filter(ImageFilter.FIND_EDGES)
    edge_density = ImageStat.Stat(edges).mean[0]

    if edge_density > 30:
        return "Poultry (AI guess)", 0.6
    else:
        return "Dairy (AI guess)", 0.6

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
        "Crowding": round(crowding,2),
        "Cleanliness": round(cleanliness,2),
        "Injury Risk": round(injury,2)
    }

# =========================
# INTERPRETATION
# =========================
def interpret(signals, species):

    if species == "Poultry":
        score = signals["Crowding"]*0.5 + signals["Cleanliness"]*0.3 + signals["Injury Risk"]*0.2
    else:
        score = signals["Crowding"]*0.3 + signals["Cleanliness"]*0.4 + signals["Injury Risk"]*0.3

    if score >= 3.5:
        return score, "High", "High risk of disease transmission and animal distress"
    elif score >= 2.5:
        return score, "Moderate", "Moderate welfare concern requiring monitoring"
    else:
        return score, "Low", "Relatively acceptable conditions"

# =========================
# DECISION
# =========================
def decision(actor, risk):

    if actor == "Policymaker":
        return [
            "Prioritise inspections in high-risk areas",
            "Strengthen regulatory enforcement"
        ]

    if actor == "Financial Institution":
        return [
            "Flag ESG risk",
            "Review exposure to high-risk producers"
        ]

    if actor == "Enforcement Agency":
        return [
            "Conduct immediate inspection",
            "Issue compliance notice if required"
        ]

    if actor == "NGO":
        return [
            "Launch targeted advocacy campaign",
            "Document and escalate violations"
        ]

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

        # AI ASSIST
        detected, confidence = detect_species_demo(img)
        st.write(f"🤖 AI Assist (experimental): {detected} | Confidence: {confidence}")

        # PERCEPTION
        signals = perception(img)
        st.write("🧠 Perception Output:", signals)

        # INTERPRETATION
        score, risk, meaning = interpret(signals, species_input)

        st.write(f"📊 Score: {round(score,2)}")
        st.write(f"⚠️ Risk Level: {risk}")
        st.write(f"📌 Risk Meaning: {meaning}")

        # DECISION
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
