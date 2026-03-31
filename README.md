# 🍇 AgroField — Notazioni Agronomiche in Viticoltura

App web per la raccolta e visualizzazione di osservazioni agronomiche in campo vitivinicolo.  
Costruita con uno stack 100% gratuito e open source.

## Stack

| Layer | Tecnologia |
|---|---|
| Frontend / App | [Streamlit](https://streamlit.io) |
| Database | [Supabase](https://supabase.com) (PostgreSQL) |
| Dashboard meteo | [Grafana](https://grafana.com) |
| Deploy | [Streamlit Community Cloud](https://streamlit.io/cloud) |
| CI/CD | GitHub Actions |

## Moduli

- ✅ **Osservazioni Malattia** — patogeno, incidenza, severità, stadio BBCH
- 🔜 **Fenologia** — scala BBCH per varietà e parcella
- 🔜 **Rendimento** — produzione, qualità, stime per ettaro

## Setup locale

### 1. Clona il repo
```bash
git clone https://github.com/TUO_USERNAME/agro-field-app.git
cd agro-field-app
```

### 2. Installa le dipendenze
```bash
pip install -r requirements.txt
```

### 3. Configura i secrets
Copia il file di esempio e inserisci le tue credenziali Supabase:
```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# poi modifica secrets.toml con URL e KEY di Supabase
```

### 4. Avvia l'app
```bash
streamlit run app.py
```

## Setup Supabase

Esegui questo SQL nel **SQL Editor** di Supabase per creare le tabelle:

```sql
CREATE TABLE parcelle (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  nome TEXT NOT NULL,
  varieta TEXT NOT NULL,
  comune TEXT,
  superficie_ha NUMERIC(5,2),
  note TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE osservazioni_malattia (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  data_osservazione DATE NOT NULL,
  parcella_id UUID REFERENCES parcelle(id) ON DELETE SET NULL,
  patogeno TEXT NOT NULL,
  incidenza_pct NUMERIC(5,2),
  severita INT CHECK (severita BETWEEN 1 AND 5),
  stadio_bbch TEXT,
  organo_colpito TEXT,
  note TEXT,
  operatore TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_osservazioni_data ON osservazioni_malattia(data_osservazione);
CREATE INDEX idx_osservazioni_parcella ON osservazioni_malattia(parcella_id);
```

## Deploy su Streamlit Community Cloud

1. Pusha il repo su GitHub (pubblico)
2. Vai su [share.streamlit.io](https://share.streamlit.io)
3. Collega il repo → seleziona `app.py`
4. Aggiungi i secrets (SUPABASE_URL e SUPABASE_KEY) nella sezione **Secrets**
5. Deploy automatico ad ogni `git push`

## Struttura del progetto

```
agro-field-app/
├── .streamlit/
│   └── secrets.toml.example
├── modules/
│   ├── malattie.py
│   ├── fenologia.py
│   └── rendimento.py
├── utils/
│   └── supabase_client.py
├── app.py
├── requirements.txt
└── README.md
```

---

Progetto sviluppato come parte di un portfolio data per applicazioni in agricoltura di precisione.
