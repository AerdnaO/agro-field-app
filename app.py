import streamlit as st
from modules import malattie, fenologia, rendimento

st.set_page_config(
    page_title="AgroField — Viticoltura",
    page_icon="🍇",
    layout="wide",
)

# ── Sidebar navigazione ──────────────────────────────────────────────
with st.sidebar:
    st.title("🍇 AgroField")
    st.caption("Notazioni agronomiche in viticoltura")
    st.divider()
    pagina = st.radio(
        "Modulo",
        ["Osservazioni Malattia", "Fenologia", "Rendimento"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("v0.1.0 — stack: Streamlit · Supabase · Grafana")

# ── Router ───────────────────────────────────────────────────────────
if pagina == "Osservazioni Malattia":
    malattie.show()
elif pagina == "Fenologia":
    fenologia.show()
elif pagina == "Rendimento":
    rendimento.show()
