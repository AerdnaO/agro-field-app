import streamlit as st
import pandas as pd
from datetime import date
from utils.supabase_client import get_supabase


PATOGENI = [
    "Peronospora (Plasmopara viticola)",
    "Oidio (Erysiphe necator)",
    "Botrite (Botrytis cinerea)",
    "Escoriosi (Diaporthe ampelina)",
    "Mal dell'esca",
    "Altro",
]

ORGANI = ["Foglia", "Grappolo", "Germoglio", "Tralcio", "Radice"]

STADI_BBCH = [
    "09 - Gemma gonfia",
    "11 - Prima foglia visibile",
    "13 - 3 foglie distese",
    "55 - Grappoli visibili",
    "57 - Fiori separati",
    "65 - Piena fioritura",
    "71 - Allegagione",
    "75 - Acini pisello",
    "81 - Invaiatura",
    "89 - Vendemmia",
]


def carica_parcelle():
    sb = get_supabase()
    res = sb.table("parcelle").select("id, nome, varieta").execute()
    return res.data or []


def show():
    st.header("🍇 Osservazioni Malattia")

    tab_insert, tab_storico = st.tabs(["➕ Nuova osservazione", "📋 Storico"])

    # ── TAB INSERIMENTO ──────────────────────────────────────────────
    with tab_insert:
        parcelle = carica_parcelle()
        if not parcelle:
            st.warning("Nessuna parcella trovata. Aggiungine una prima in Supabase.")
            return

        parcella_opts = {f"{p['nome']} ({p['varieta']})": p["id"] for p in parcelle}

        with st.form("form_malattia", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                data_obs = st.date_input("Data osservazione", value=date.today())
                parcella_label = st.selectbox("Parcella / Vigneto", list(parcella_opts.keys()))
                patogeno = st.selectbox("Patogeno", PATOGENI)
                organo = st.selectbox("Organo colpito", ORGANI)
            with col2:
                stadio = st.selectbox("Stadio fenologico (BBCH)", STADI_BBCH)
                incidenza = st.number_input("Incidenza (%)", min_value=0.0, max_value=100.0, step=0.5)
                severita = st.slider("Severità (1–5)", min_value=1, max_value=5, value=1)
                operatore = st.text_input("Operatore")

            note = st.text_area("Note")
            submitted = st.form_submit_button("💾 Salva osservazione", use_container_width=True)

        if submitted:
            sb = get_supabase()
            payload = {
                "data_osservazione": str(data_obs),
                "parcella_id": parcella_opts[parcella_label],
                "patogeno": patogeno,
                "organo_colpito": organo,
                "stadio_bbch": stadio,
                "incidenza_pct": incidenza,
                "severita": severita,
                "operatore": operatore or None,
                "note": note or None,
            }
            res = sb.table("osservazioni_malattia").insert(payload).execute()
            if res.data:
                st.success("✅ Osservazione salvata correttamente!")
            else:
                st.error("❌ Errore nel salvataggio. Controlla la connessione a Supabase.")

    # ── TAB STORICO ──────────────────────────────────────────────────
    with tab_storico:
        sb = get_supabase()
        res = (
            sb.table("osservazioni_malattia")
            .select("*, parcelle(nome, varieta)")
            .order("data_osservazione", desc=True)
            .limit(200)
            .execute()
        )
        dati = res.data or []

        if not dati:
            st.info("Nessuna osservazione ancora registrata.")
            return

        df = pd.DataFrame(dati)
        df["parcella"] = df["parcelle"].apply(
            lambda x: f"{x['nome']} ({x['varieta']})" if x else "—"
        )
        df = df.drop(columns=["parcelle", "id", "parcella_id"], errors="ignore")
        df = df.rename(columns={
            "data_osservazione": "Data",
            "patogeno": "Patogeno",
            "organo_colpito": "Organo",
            "stadio_bbch": "Stadio BBCH",
            "incidenza_pct": "Incidenza (%)",
            "severita": "Severità",
            "operatore": "Operatore",
            "note": "Note",
            "parcella": "Parcella",
            "created_at": "Inserito il",
        })

        # Filtri rapidi
        col1, col2 = st.columns(2)
        with col1:
            filtro_patogeno = st.multiselect("Filtra per patogeno", df["Patogeno"].unique().tolist())
        with col2:
            filtro_parcella = st.multiselect("Filtra per parcella", df["Parcella"].unique().tolist())

        if filtro_patogeno:
            df = df[df["Patogeno"].isin(filtro_patogeno)]
        if filtro_parcella:
            df = df[df["Parcella"].isin(filtro_parcella)]

        st.dataframe(df, use_container_width=True, hide_index=True)
        st.caption(f"{len(df)} osservazioni visualizzate")
