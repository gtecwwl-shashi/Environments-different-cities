import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="High Altitude Oxygen Cascade", layout="wide")

st.title("🏔️ Altitude Oxygen Cascade Challenge")

# --- 1. Location Presets Database ---
presets = {
    "Sea Level (0m)": {"pb": 101.3, "paco2": 5.3, "note": "Baseline: Normal PO2."},
    "Mexico City (2,240m)": {"pb": 78.0, "paco2": 4.8, "note": "Mild Hypoxia: Body begins to compensate."},
    "Everest Base Camp (5,364m)": {"pb": 54.0, "paco2": 4.0, "note": "Significant Hypoxia: Heavy breathing required."},
    "Everest Summit (8,848m)": {"pb": 33.7, "paco2": 3.0, "note": "The Death Zone: Survival limit on room air."}
}

st.sidebar.header("Location Presets")
location = st.sidebar.selectbox("Select Altitude:", list(presets.keys()))
data = presets[location]

# --- 2. Physiological Calculation ---
pb = data["pb"]
paco2 = data["paco2"] # PaCO2 drops as altitude increases (hyperventilation)
fio2 = 0.21
rq = 0.8

p_atm = fio2 * pb
p_trach = fio2 * (pb - 6.3)
p_alv = p_trach - (paco2 / rq)
p_art = p_alv - 1.5
p_mito = 1.2 if p_art > 2.0 else 0.1

truth_vals = [max(0.1, round(v, 1)) for v in [p_atm, p_trach, p_alv, p_art, p_mito]]
stages = ["Atmosphere", "Trachea", "Alveoli", "Artery", "Mitochondria"]

# --- 3. Interactive Quiz ---
st.subheader(f"Current Location: {location}")
st.info(f"Setting: {data['note']} (PB = {pb} kPa)")

user_vals = []
cols = st.columns(len(stages))

for i, stage in enumerate(stages):
    with cols[i]:
        u_val = st.number_input(f"{stage} (kPa)", min_value=0.0, value=0.0, step=0.1, key=f"v_{location}_{i}")
        user_vals.append(u_val)

# --- 4. Validation ---
if st.button("Submit & Reveal Reality"):
    fig = go.Figure()

    # User Prediction
    fig.add_trace(go.Scatter(
        x=stages, y=user_vals, name='Your Prediction',
        line=dict(color='#bdc3c7', dash='dot', shape='hv'),
        marker=dict(size=8, symbol='x')
    ))

    # Strict Reveal Logic
    revealed_points = [t if abs(u - t) <= 0.5 else None for u, t in zip(user_vals, truth_vals)]
    
    fig.add_trace(go.Scatter(
        x=stages, y=revealed_points, name='Correct Hits',
        mode='markers+text',
        text=[f"{v} kPa" if v is not None else "" for v in revealed_points],
        textposition="top center",
        marker=dict(size=18, color='#27ae60', symbol='diamond-tall', line=dict(width=2, color='white'))
    ))

    fig.update_layout(
        title=f"Verification: {location}",
        yaxis_title="PO2 (kPa)",
        template="plotly_white",
        yaxis=dict(range=[0, 25]),
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)
    
    # Teaching Moment
    if location == "Everest Summit":
        st.error("📉 **Death Zone Logic:** Notice that at the summit, the Alveolar PO2 is only ~3.3 kPa. This is barely enough to keep a human conscious!")

if st.button("Reset Scenario"):
    st.rerun()
