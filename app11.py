import streamlit as st
import yfinance as yf
import pandas as pd
import io
import plotly.graph_objects as go
import time



# MOT DE PASSE SECRET
MOT_DE_PASSE_SECRET = "finance2026"

# AUTHENTIFICATION
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:
    st.markdown("""
        <style>
        .stApp { background-color: #EAF4FF !important; }
        .stTextInput > div > div > input {
            background-color: white;
            color: #0D1B2A;
            border-radius: 8px;
        }
        .stButton > button {
            background-color: #1A73E8 !important;
            color: white !important;
            border-radius: 8px;
            width: 100%;
        }
        h1 { color: #0D1B2A !important; text-align: center; }
        </style>
    """, unsafe_allow_html=True)

    st.title("🔐 Accès à l'application")

    col_left, col_center, col_right = st.columns([1, 2, 1])
    with col_center:
        nom = st.text_input("Nom")
        prenom = st.text_input("Prénom")
        mot_de_passe = st.text_input("Mot de passe", type="password")

        if st.button("Se connecter", key="login_btn"):
            if not nom.strip() or not prenom.strip() or not mot_de_passe.strip():
                st.error("Veuillez remplir tous les champs.")
            elif mot_de_passe != MOT_DE_PASSE_SECRET:
                st.error("❌ Mot de passe incorrect.")
            else:
                st.session_state["logged_in"] = True
                st.session_state["nom"] = nom.strip()
                st.session_state["prenom"] = prenom.strip()
                st.rerun()

    st.stop()

# CONFIGURATION
st.set_page_config(layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #EAF4FF !important; }
    section[data-testid="stSidebar"] { background-color: #D6EAFF !important; }
    h1, h2, h3, h4, h5, h6 {
        color: #0D1B2A !important;
        font-family: 'Segoe UI', sans-serif;
    }
    .stMetric {
        background-color: white !important;
        padding: 15px;
        border-radius: 8px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.1);
    }
    .stButton > button {
        background-color: #1A73E8 !important;
        color: white !important;
        border-radius: 8px;
    }
    </style>
""", unsafe_allow_html=True)

st.title("📊 TABLEAU DE BORD - Yahoo Finance")
st.write(f"Bienvenue, {st.session_state['prenom']} {st.session_state['nom']} 👋")

# RECUPERATION DES DONNEES
def get_data(tickers, period):
    data = {}
    for ticker in tickers:
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period)
            info = stock.info
            data[ticker] = {"hist": hist, "info": info}
            time.sleep(0.5)
        except Exception as e:
            st.warning(f"Erreur pour {ticker} : {e}")
    return data
 

 
# SIDEBAR FILTRES
st.sidebar.header("🔄 Contrôle")

if st.sidebar.button("Actualiser les données", key="refresh_btn"):
    st.rerun()

ticker_list = ["AAPL", "MSFT", "TSLA", "GOOGL", "NVDA", "AMZN", "META"]
chosen_ticker = st.sidebar.selectbox("Entreprise", ticker_list, key="ticker_select")

period_map = {
    "1 mois": "1mo",
    "3 mois": "3mo",
    "6 mois": "6mo",
    "1 an": "1y",
    "2 ans": "2y",
    "5 ans": "5y",
    "Max": "max"
}
selected_period_label = st.sidebar.selectbox("Période", list(period_map.keys()), key="period_select")
selected_period = period_map[selected_period_label]

# ✅ DONNEES CHARGEES EN PREMIER
all_data = get_data(ticker_list, selected_period)
d = all_data.get(chosen_ticker, {})
if not d:
    st.error("Aucune donnée disponible.")
    st.stop()

hist = d.get("hist", pd.DataFrame())
info = d.get("info", {})

if hist.empty:
    st.error("Aucune donnée pour ce ticker.")
    st.stop()

# ✅ FILTRE PAR DATE (hist est défini ici)
st.sidebar.markdown("---")
st.sidebar.subheader("📅 Analyse par date")
dates_dispo = hist.index.strftime('%Y-%m-%d').tolist()
selected_date = st.sidebar.selectbox("Choisissez une date", dates_dispo, key="date_select")

row = hist[hist.index.strftime('%Y-%m-%d') == selected_date].iloc[0]

st.sidebar.markdown("---")
st.sidebar.markdown(f"### 📊 Analyse du {selected_date}")
st.sidebar.write(f"**Ouverture :** {row.Open.item():.2f} $")
st.sidebar.write(f"**Clôture :** {row.Close.item():.2f} $")
st.sidebar.write(f"**Volume :** {row.Volume.item():,.0f}")


# KPI
price = hist.Close.iloc[-1] if len(hist) > 0 else 0.0
change = hist.Close.pct_change().iloc[-1] * 100 if len(hist) > 1 else 0
volume = hist.Volume.iloc[-1] if "Volume" in hist.columns else 0
market_cap = info.get("marketCap", None)
mcap = f"{market_cap / 1e9:.2f} Md$" if market_cap else "N/A"

st.header(f"Synthèse - {chosen_ticker}")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Prix actuel", f"{price:.2f} $")
with col2:
    st.metric("Variation", f"{change:+.2f} %")
with col3:
    st.metric("Volume", f"{volume:,.0f}")
with col4:
    st.metric("Cap. boursière", mcap)


     # RECUPERATION DE LA LIGNE SELECTIONNEE
selected_row = hist[hist.index.strftime('%Y-%m-%d') == selected_date].iloc[0]

st.markdown("#### 🧠 Interprétation du marché")

st.write(
    f"**{selected_row.name.strftime('%Y-%m-%d')}** | "
    f"Ouverture : **{selected_row.Open.item():.2f} $** • "
    f"Clôture : **{selected_row.Close.item():.2f} $** • "
    f"Volume : **{selected_row.Volume.item():,.0f}**"
)

# ANALYSE PRIX
variation = hist.Close.pct_change().loc[selected_row.name] * 100

if selected_row.Close.item() > selected_row.Open.item():
    st.success(
        f"Le titre a gagné {variation:.2f}% durant la séance."
    )
elif selected_row.Close.item() < selected_row.Open.item():

    st.error(
        f"Le titre a perdu {abs(variation):.2f}% durant la séance."
    )
else:
    st.info(
        "Le prix est resté stable durant la séance."
    )

# ANALYSE VOLUME
volume_moyen = hist.Volume.mean()

if selected_row.Volume.item() > volume_moyen * 1.5:

    st.warning(
        "Volume très élevé → Forte activité des investisseurs."
    )
elif selected_row.Volume.item() < volume_moyen * 0.5:
    st.info(
        "Volume faible → Peu d’échanges aujourd’hui."
    )
else:
    st.success(
        "Volume normal → Activité habituelle du marché."
    )

# GRAPHIQUES
st.markdown("## 📊 Analyse du marché")
c1, c2 = st.columns(2)

with c1:
    st.markdown("### 📈 Prix de clôture")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist.index, y=hist.Close, mode="lines", line=dict(color="#1A73E8")))
    fig.update_layout(template="plotly_white", height=350, title="Close")
    st.plotly_chart(fig, use_container_width=True, key="close_chart")

with c2:
    st.markdown("### 🕯️ Candlestick")
    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=hist.index,
        open=hist.Open,
        high=hist.High,
        low=hist.Low,
        close=hist.Close
    ))
    fig.update_layout(template="plotly_white", height=350, xaxis_rangeslider_visible=False)
    st.plotly_chart(fig, use_container_width=True, key="candle_chart")

c3, c4 = st.columns(2)

with c3:
    st.markdown("###  Open Price vs Close Price")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist.index, y=hist.Open, name="Open", line=dict(color="#F5A623")))
    fig.add_trace(go.Scatter(x=hist.index, y=hist.Close, name="Close", line=dict(color="#1A73E8")))
    fig.update_layout(template="plotly_white", height=350)
    st.plotly_chart(fig, use_container_width=True, key="open_close_chart")

with c4:
    st.markdown("###  Volume")
    fig = go.Figure()
    fig.add_bar(x=hist.index, y=hist.Volume, marker_color="#1A73E8")
    fig.update_layout(template="plotly_white", height=350)
    st.plotly_chart(fig, use_container_width=True, key="volume_chart")

# BASE DE DONNEES
st.markdown("---")
st.header("📋 Données brutes")
st.dataframe(hist)

csv = hist.to_csv().encode("utf-8")
st.download_button(
    label=f"⬇ Télécharger {chosen_ticker} en CSV",
    data=csv,
    file_name=f"{chosen_ticker}_{selected_period_label}.csv",
    mime="text/csv",
    key="download_csv"
)

hist_clean = hist.copy()
hist_clean.index = hist_clean.index.tz_localize(None)
buffer = io.BytesIO()
hist_clean.reset_index().to_excel(buffer, index=False)
st.download_button(
    "⬇ Télécharger en Excel",
    buffer.getvalue(),
    file_name=f"{chosen_ticker}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    key="download_excel"
)

# BOUTON DECONNEXION
st.sidebar.markdown("---")
if st.sidebar.button("🚪 Se déconnecter", key="logout_btn"):
    st.session_state["logged_in"] = False
    st.rerun()


    
  
