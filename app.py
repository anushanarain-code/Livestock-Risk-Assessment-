import streamlit as st

# =========================
# TITLE
# =========================
st.title("Livestock Risk Assessment Report (LIHRA)")

# =========================
# CONTEXT
# =========================
geo = st.selectbox("Assessment Level", ["District", "State", "National"], key="geo")
district = st.text_input("Enter Region Name", key="district")
region = district if district else f"this {geo.lower()}"

tone = st.selectbox("Narrative Tone", ["Policy", "Academic", "Advocacy"], key="tone")

# =========================
# INPUTS
# =========================
st.subheader("Enter Indicator Scores (0–5)")

indicators = [
    "Stocking Density","Confinement System","Transport & Slaughter",
    "Livestock Density","Waste Load","Pollution",
    "Worker Safety","Informal Labour","Exposure"
]

scores = {}
for i in indicators:
    scores[i] = st.slider(i, 0, 5, key=f"main_{i}")

# =========================
# CALCULATIONS
# =========================
sd, cs, ts = scores["Stocking Density"], scores["Confinement System"], scores["Transport & Slaughter"]
ld, wl, pc = scores["Livestock Density"], scores["Waste Load"], scores["Pollution"]
ws, il, ex = scores["Worker Safety"], scores["Informal Labour"], scores["Exposure"]

animal = ((sd+cs+ts)/15)*100
env = ((ld+wl+pc)/15)*100
worker = ((ws+il+ex)/15)*100
composite = (animal+env+worker)/3

def cat(x):
    if x>80: return "Extreme"
    elif x>60: return "High"
    elif x>40: return "Elevated"
    elif x>20: return "Moderate"
    else: return "Low"

# =========================
# RESULTS
# =========================
st.header("Results")

st.write(f"Animal Welfare: {animal:.1f} ({cat(animal)})")
st.write(f"Environmental: {env:.1f} ({cat(env)})")
st.write(f"Worker: {worker:.1f} ({cat(worker)})")
st.write(f"Composite: {composite:.1f} ({cat(composite)})")

# =========================
# HEAT PROFILE
# =========================
st.subheader("Risk Heat Profile")

st.write(
    f"Animal welfare risk is {cat(animal).lower()}, environmental pressure is {cat(env).lower()}, "
    f"and worker risk is {cat(worker).lower()}. This distribution shows how risk is currently spread across domains, "
    "and whether pressures are concentrated or diffuse."
)

# =========================
# HEATMAP (INDICATORS)
# =========================
st.subheader("Risk Heatmap (Indicators)")

for k,v in scores.items():
    st.write(f"{k}: {v}")

# =========================
# TOP DRIVERS
# =========================
top = sorted(scores.items(), key=lambda x:x[1], reverse=True)[:3]
top_names = [i[0] for i in top]

st.subheader("Top Drivers of Risk")

st.write(
    f"The current risk profile is primarily driven by {top_names[0]}, {top_names[1]}, and {top_names[2]}. "
    "These indicators represent the most intense pressure points and are likely shaping the system’s overall behaviour."
)

# =========================
# EXECUTIVE SUMMARY
# =========================
st.header("Executive Summary")

st.write(
    f"This assessment of {region} identifies a {cat(composite).lower()}-risk livestock system characterised by interacting pressures "
    "across animal welfare, environmental systems, and labour conditions. These pressures are not isolated; rather, they reinforce one another, "
    "creating pathways through which risk can accumulate and intensify over time. Even where current scores appear low, the structural configuration "
    "of the system suggests that vulnerabilities may emerge if conditions change."
)

# =========================
# SYSTEM SUMMARY
# =========================
st.subheader("System Summary")

st.write(
    "Taken together, the scores indicate a system where production intensity, environmental load, and labour exposure interact in ways that shape overall risk. "
    "Where multiple domains show elevated or aligned pressures, risks are less likely to remain contained. Instead, they may propagate across the system, "
    "making stabilisation more difficult without coordinated intervention."
)

# =========================
# COST EFFECTIVENESS
# =========================
st.header("Intervention Cost-Effectiveness")

ranking = sorted(scores.items(), key=lambda x: x[1], reverse=True)

st.write(
    "The following ranking reflects where interventions are likely to generate the highest reduction in system-wide risk relative to effort:"
)

for i in ranking[:3]:
    st.write(i[0])

# =========================
# SINGLE INTERVENTION SIMULATION
# =========================
st.header("Intervention Simulation")

focus = st.selectbox("Select intervention focus", indicators, key="sim_focus")
reduction = st.slider("Reduce selected indicator by", 0, 3, key="sim_red")

sim_scores = scores.copy()
sim_scores[focus] = max(0, sim_scores[focus] - reduction)

sd_s, cs_s, ts_s = sim_scores["Stocking Density"], sim_scores["Confinement System"], sim_scores["Transport & Slaughter"]
ld_s, wl_s, pc_s = sim_scores["Livestock Density"], sim_scores["Waste Load"], sim_scores["Pollution"]
ws_s, il_s, ex_s = sim_scores["Worker Safety"], sim_scores["Informal Labour"], sim_scores["Exposure"]

comp_s = (((sd_s+cs_s+ts_s)/15)*100 + ((ld_s+wl_s+pc_s)/15)*100 + ((ws_s+il_s+ex_s)/15)*100)/3

impact = composite - comp_s

st.write(f"New Composite Score: {comp_s:.1f}")
st.write(f"Risk Reduction: {impact:.1f} points")

st.write(
    "This simulation suggests that targeted improvements in the selected indicator could meaningfully reduce overall system risk, "
    "particularly if the indicator plays a central role in shaping system-wide pressures."
)

# =========================
# MULTI INTERVENTION
# =========================
st.subheader("Multi-Intervention Simulation")

multi = st.multiselect("Select indicators to improve", indicators, key="multi")
multi_red = st.slider("Reduction level per indicator", 0, 3, key="multi_red")

multi_scores = scores.copy()
for i in multi:
    multi_scores[i] = max(0, multi_scores[i] - multi_red)

sd_m, cs_m, ts_m = multi_scores["Stocking Density"], multi_scores["Confinement System"], multi_scores["Transport & Slaughter"]
ld_m, wl_m, pc_m = multi_scores["Livestock Density"], multi_scores["Waste Load"], multi_scores["Pollution"]
ws_m, il_m, ex_m = multi_scores["Worker Safety"], multi_scores["Informal Labour"], multi_scores["Exposure"]

comp_m = (((sd_m+cs_m+ts_m)/15)*100 + ((ld_m+wl_m+pc_m)/15)*100 + ((ws_m+il_m+ex_m)/15)*100)/3

impact_m = composite - comp_m

st.write(f"New Composite Score: {comp_m:.1f}")
st.write(f"Risk Reduction: {impact_m:.1f} points")

# =========================
# SCENARIO
# =========================
st.header("Scenario Analysis")

scenario = st.selectbox("Select Scenario", ["Current","Best Case","Worst Case"], key="sc")

if scenario == "Best Case":
    sc_val = composite - 15
elif scenario == "Worst Case":
    sc_val = composite + 15
else:
    sc_val = composite

st.write(
    f"Under the {scenario.lower()} scenario, the system would move toward a composite risk level of approximately {sc_val:.1f}. "
    "This provides a directional understanding of how improvements or deterioration could shift system stability."
)

# =========================
# FORECAST
# =========================
st.header("Risk Forecast")

if composite > 70:
    forecast = "high probability of continued or worsening systemic risk"
elif composite > 50:
    forecast = "moderate risk of escalation if pressures persist"
else:
    forecast = "relative stability with localized vulnerabilities"

st.write(
    f"Based on current structural conditions, the system shows {forecast}. "
    "This reflects the interaction between production intensity and the pathways through which risk propagates."
)

# =========================
# GEOGRAPHIC
# =========================
st.header("Geographic Interpretation")

st.write(
    f"At the {geo.lower()} level, these findings should be interpreted as indicative of broader structural patterns. "
    "Scaling this assessment upward suggests that similar risk dynamics may be replicated across comparable systems."
)

# =========================
# COMPARISON
# =========================
st.header("Comparative Mode")

if st.checkbox("Enable Comparison", key="cmp"):

    comp = {}
    for i in indicators:
        comp[i] = st.slider(f"{i} (Comparison)", 0, 5, key=f"cmp_{i}")

    sd_c, cs_c, ts_c = comp["Stocking Density"], comp["Confinement System"], comp["Transport & Slaughter"]
    ld_c, wl_c, pc_c = comp["Livestock Density"], comp["Waste Load"], comp["Pollution"]
    ws_c, il_c, ex_c = comp["Worker Safety"], comp["Informal Labour"], comp["Exposure"]

    animal_c = ((sd_c+cs_c+ts_c)/15)*100
    env_c = ((ld_c+wl_c+pc_c)/15)*100
    worker_c = ((ws_c+il_c+ex_c)/15)*100
    comp_c = (animal_c+env_c+worker_c)/3

    st.subheader("Delta Analysis")

    st.write(f"Animal Welfare Difference: {abs(animal-animal_c):.1f}")
    st.write(f"Environmental Difference: {abs(env-env_c):.1f}")
    st.write(f"Worker Difference: {abs(worker-worker_c):.1f}")
    st.write(f"Overall Difference: {abs(composite-comp_c):.1f}")

    st.subheader("Comparative Insight")

    st.write(
        "Differences across domains indicate how structural conditions diverge between the two systems. "
        "Where gaps are largest, these domains are likely driving overall divergence in risk outcomes."
    )

# =========================
# DOWNLOAD
# =========================
report = f"""
LIHRA REPORT

Region: {region}
Composite Score: {composite:.1f}
Top Drivers: {', '.join(top_names)}

---
Developed by Anusha Narain
Ahimsa Fellowship (2025–26)
"""

st.download_button("Download Report", report, file_name="lihra.txt", key="dl")

# =========================
# CREDIT FOOTER
# =========================
st.markdown("---")
st.caption("Developed by Anusha Narain | Ahimsa Fellowship (2025–26)")