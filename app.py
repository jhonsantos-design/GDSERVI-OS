import streamlit as st
import pandas as pd
import plotly.express as px
import re
import urllib.request
import urllib.parse
import ssl
import io
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# Configuração da página
st.set_page_config(page_title="GD - SERVIÇOS", layout="wide", initial_sidebar_state="collapsed")

# Inicializa o estado do tema antes de aplicar o CSS
if "tema_escuro" not in st.session_state:
    st.session_state["tema_escuro"] = False

# ==========================================
# PALETA DE CORES DINÂMICA (CLARO VS ESCURO)
# ==========================================
if st.session_state["tema_escuro"]:
    COR_FUNDO_APP = "#0B1120"
    COR_TEXTO_GERAL = "#F1F5F9"
    COR_CARD_FUNDO = "#1E293B"
    COR_CARD_BORDA = "#334155"
    COR_KPI_TITULO = "#CBD5E1"
    COR_KPI_VALOR = "#F5B800"
    COR_PLOT_BG = "#1E293B"
    COR_BARRA_PADRAO = "#38BDF8"      # Azul claro para contrastar no fundo escuro
    COR_BARRA_TEXTO = "#0F172A"
    COR_BARRA_SELECIONADA = "#F5B800"
    COR_CUSTO_TEXTO = "#F8FAFC"
    COR_ATRASO_BG = "#450A0A"
    COR_ATRASO_BORDA = "#991B1B"
    COR_ATRASO_TITULO = "#FCA5A5"
    COR_ATRASO_TEXTO = "#FECACA"
    COR_TABELA_ATRASO_BG = "#7F1D1D"
    COR_TABELA_ATRASO_TXT = "#FFFFFF"
else:
    COR_FUNDO_APP = "#FFFFFF"
    COR_TEXTO_GERAL = "#1E293B"
    COR_CARD_FUNDO = "#FFFFFF"
    COR_CARD_BORDA = "#E0E0E0"
    COR_KPI_TITULO = "#333333"
    COR_KPI_VALOR = "#030A26"
    COR_PLOT_BG = "#FFFFFF"
    COR_BARRA_PADRAO = "#030A26"      # Azul marinho padrão
    COR_BARRA_TEXTO = "#FFFFFF"
    COR_BARRA_SELECIONADA = "#F5B800"
    COR_CUSTO_TEXTO = "#030A26"
    COR_ATRASO_BG = "#FFEBEE"
    COR_ATRASO_BORDA = "#FFCDD2"
    COR_ATRASO_TITULO = "#B71C1C"
    COR_ATRASO_TEXTO = "#7F0000"
    COR_TABELA_ATRASO_BG = "#FFCDD2"
    COR_TABELA_ATRASO_TXT = "#7F0000"

# Estilo CSS otimizado para TV + Tema Dinâmico
st.markdown(f"""
    <style>
    .stApp {{
        background-color: {COR_FUNDO_APP};
        color: {COR_TEXTO_GERAL};
    }}
    .block-container {{
        padding-top: 0.8rem;
        padding-bottom: 0.5rem;
        padding-left: 1.5rem;
        padding-right: 1.5rem;
    }}
    [data-testid="collapsedControl"], header[data-testid="stHeader"] {{
        display: none;
    }}
    /* Garante legibilidade dos textos e labels no tema escolhido */
    .stMarkdown, p, label, .stCaption {{
        color: {COR_TEXTO_GERAL} !important;
    }}
    .top-navbar {{
        background-color: #030A26;
        border: 1px solid #1E293B;
        padding: 10px 20px;
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 10px;
    }}
    .brand-title {{
        color: #F5B800;
        font-size: 24px;
        font-weight: bold;
        letter-spacing: 1px;
    }}
    .clock-info {{
        color: #FFFFFF;
        font-size: 14px;
        font-weight: 500;
    }}
    .kpi-card {{
        border: 1px solid {COR_CARD_BORDA};
        border-radius: 8px;
        padding: 12px;
        text-align: center;
        background-color: {COR_CARD_FUNDO};
        box-shadow: 0 2px 4px rgba(0,0,0,0.08);
    }}
    .kpi-title {{
        font-size: 15px;
        font-weight: bold;
        color: {COR_KPI_TITULO};
    }}
    .kpi-value {{
        font-size: 56px;
        font-weight: bold;
        color: {COR_KPI_VALOR};
        line-height: 1.05;
    }}
    .atraso-box {{
        background-color: {COR_ATRASO_BG};
        border: 1px solid {COR_ATRASO_BORDA};
        border-radius: 6px;
        padding: 6px;
        margin-top: 8px;
        text-align: left;
    }}
    .atraso-header {{
        color: {COR_ATRASO_TITULO};
        font-weight: bold;
        font-size: 13px;
        text-align: center;
        margin-bottom: 4px;
    }}
    .atraso-item {{
        font-size: 12px;
        color: {COR_ATRASO_TEXTO};
        display: flex;
        justify-content: space-between;
        border-bottom: 1px dashed {COR_ATRASO_BORDA};
        padding: 2px 4px;
    }}
    </style>
""", unsafe_allow_html=True)

SHEET_ID = "1cVPTnNjHplHsHaXUTfLDWQuN6jVsEww8Jr7GMD9piA4"

NOMES_ABAS = {
    "OS": "3 - OS",
    "RECLAMACOES": "1 - RECLAMAÇÕES",
}

GIDS_ABAS = {
    "OS": "",
    "RECLAMACOES": "",
}

@st.cache_data(ttl=180)
def carregar_aba(chave_aba):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    gid = GIDS_ABAS.get(chave_aba, "").strip()
    if gid:
        url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={gid}"
    else:
        nome_real = NOMES_ABAS.get(chave_aba, chave_aba)
        aba_encoded = urllib.parse.quote(nome_real)
        url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={aba_encoded}"

    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=15) as response:
        conteudo = response.read().decode("utf-8", errors="replace")

    if conteudo.strip().startswith("<!DOCTYPE html") or "<html" in conteudo[:200].lower():
        raise ValueError("O Google Sheets pediu login. Verifique se a planilha está como 'Qualquer pessoa com o link'.")

    if not conteudo.strip():
        raise ValueError(f"A aba '{NOMES_ABAS.get(chave_aba, chave_aba)}' retornou vazia. Confira o nome exato na planilha.")

    df = pd.read_csv(io.StringIO(conteudo))
    df.columns = df.columns.str.strip()
    return df

def encontrar_coluna(df, candidatos):
    cols_lower = {c.lower(): c for c in df.columns}
    for cand in candidatos:
        if cand.lower() in cols_lower:
            return cols_lower[cand.lower()]
    return None

def converter_data_pt(valor):
    if pd.isna(valor):
        return pd.NaT
    texto = str(valor).strip().lower()
    dt = pd.to_datetime(texto, dayfirst=True, errors="coerce")
    if pd.notna(dt):
        return dt
    
    meses = {
        "jan": "01", "fev": "02", "mar": "03", "abr": "04",
        "mai": "05", "jun": "06", "jul": "07", "ago": "08",
        "set": "09", "out": "10", "nov": "11", "dez": "12"
    }
    match = re.search(r"(\d{1,2})\s+de\s+([a-z]{3})\.?\s+de\s+(\d{4})", texto)
    if match:
        dia, mes_str, ano = match.groups()
        mes_num = meses.get(mes_str)
        if mes_num:
            return pd.to_datetime(f"{int(dia):02d}/{mes_num}/{ano}", format="%d/%m/%Y", errors="coerce")
    return pd.NaT

# ==========================================
# CONTROLE DO MODO TV, TEMA E NAVEGAÇÃO
# ==========================================
opcoes_menu = ["Início", "Laboratório", "Suporte Técnico", "Custos", "Apontamentos", "3W"]

if "pagina_atual" not in st.session_state:
    st.session_state["pagina_atual"] = "Laboratório"
if "ultimo_tick" not in st.session_state:
    st.session_state["ultimo_tick"] = 0

agora_str = datetime.now().strftime("%d/%m/%Y • %H:%M")

st.markdown(f"""
    <div class="top-navbar">
        <div class="brand-title">GD - SERVIÇOS</div>
        <div class="clock-info">🕒 Atualizado: {agora_str}</div>
    </div>
""", unsafe_allow_html=True)

nav_c1, nav_c2, nav_c3, nav_c4 = st.columns([2.2, 0.65, 0.65, 0.55])

with nav_c2:
    tema_sel = st.toggle("🌙 Escuro", value=st.session_state["tema_escuro"])
    if tema_sel != st.session_state["tema_escuro"]:
        st.
