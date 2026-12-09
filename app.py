import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import html
import re
import urllib.request
import urllib.parse
import ssl
import io
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# Configuração da página
st.set_page_config(page_title="GD - SERVIÇOS", layout="wide", initial_sidebar_state="collapsed")

if "tema_escuro" not in st.session_state:
    st.session_state["tema_escuro"] = False
if "modo_celular" not in st.session_state:
    st.session_state["modo_celular"] = False

# ==========================================
# PALETA DE CORES CALIBRADA (PADRÃO AZUL ESCURO #030A26 + AMARELO OURO #F5B800)
# ==========================================
PALETA_AZUL_ESCURO = [
    "#030A26", "#0A194E", "#132A7A", "#1E3F9E", "#2B56C2",
    "#3B6EE0", "#5487F5", "#729FFF", "#94B8FF", "#B8D0FF"
]

if st.session_state["tema_escuro"]:
    COR_FUNDO_APP = "#0B1120"
    COR_TEXTO_GERAL = "#F8FAFC"
    COR_TEXTO_SECUNDARIO = "#CBD5E1"
    COR_CARD_FUNDO = "#1E293B"
    COR_CARD_BORDA = "#334155"
    COR_KPI_VALOR = "#F5B800"
    COR_PLOT_BG = "#1E293B"
    COR_BARRA_PADRAO = "#38BDF8"
    COR_TXT_DENTRO_PADRAO = "#030A26"
    COR_BARRA_SELECIONADA = "#F5B800"
    COR_TXT_DENTRO_SEL = "#030A26"
    COR_CUSTO_BARRA = "#F5B800"
    COR_CUSTO_TXT_FORA = "#F8FAFC"
    COR_ATRASO_BG = "#450A0A"
    COR_ATRASO_BORDA = "#991B1B"
    COR_ATRASO_TITULO = "#FCA5A5"
    COR_ATRASO_TEXTO = "#FECACA"
    COR_TABELA_FUNDO = "#030A26"
    COR_TABELA_TEXTO = "#F8FAFC"
    COR_TABELA_ATRASO_BG = "#991B1B"
    COR_TABELA_ATRASO_TXT = "#FFFFFF"
    COR_TABELA_CRITICO_BG = "#000000"
    COR_TABELA_CRITICO_TXT = "#F5B800"
    COR_CONTROLE_BG = "#1E293B"
    COR_CONTROLE_BORDA = "#475569"
    COR_HIST_META_BAR = "#F5B800"
    COR_HIST_META_TXT = "#F5B800"
    COR_HIST_REAL_BAR = "#38BDF8"
    COR_HIST_REAL_TXT = "#38BDF8"
    COR_HIST_ACUM_BAR = "#D97706"
    COR_HIST_ACUM_TXT = "#FCD34D"
    COR_HIST_YTD_BAR = "#0284C7"
    COR_HIST_YTD_TXT = "#7DD3FC"
else:
    COR_FUNDO_APP = "#F8FAFC"
    COR_TEXTO_GERAL = "#030A26"
    COR_TEXTO_SECUNDARIO = "#334155"
    COR_CARD_FUNDO = "#FFFFFF"
    COR_CARD_BORDA = "#CBD5E1"
    COR_KPI_VALOR = "#030A26"
    COR_PLOT_BG = "#FFFFFF"
    COR_BARRA_PADRAO = "#030A26"
    COR_TXT_DENTRO_PADRAO = "#FFFFFF"
    COR_BARRA_SELECIONADA = "#F5B800"
    COR_TXT_DENTRO_SEL = "#030A26"
    COR_CUSTO_BARRA = "#F5B800"
    COR_CUSTO_TXT_FORA = "#030A26"
    COR_ATRASO_BG = "#FEF2F2"
    COR_ATRASO_BORDA = "#FECACA"
    COR_ATRASO_TITULO = "#B91C1C"
    COR_ATRASO_TEXTO = "#7F1D1D"
    COR_TABELA_FUNDO = "#030A26"
    COR_TABELA_TEXTO = "#FFFFFF"
    COR_TABELA_ATRASO_BG = "#991B1B"
    COR_TABELA_ATRASO_TXT = "#FFFFFF"
    COR_TABELA_CRITICO_BG = "#000000"
    COR_TABELA_CRITICO_TXT = "#FFFFFF"
    COR_CONTROLE_BG = "#FFFFFF"
    COR_CONTROLE_BORDA = "#CBD5E1"
    COR_HIST_META_BAR = "#F5B800"
    COR_HIST_META_TXT = "#92400E"
    COR_HIST_REAL_BAR = "#030A26"
    COR_HIST_REAL_TXT = "#030A26"
    COR_HIST_ACUM_BAR = "#B45309"
    COR_HIST_ACUM_TXT = "#78350F"
    COR_HIST_YTD_BAR = "#1E3A8A"
    COR_HIST_YTD_TXT = "#1E3A8A"

is_mobile = st.session_state["modo_celular"]
PADDING_LATERAL = "0.6rem" if is_mobile else "1.5rem"
FONT_TITULO = "19px" if is_mobile else "24px"
FONT_KPI = "44px" if is_mobile else "56px"

st.markdown(f"""
    <style>
    .stApp {{
        background-color: {COR_FUNDO_APP};
        color: {COR_TEXTO_GERAL};
    }}
    .block-container {{
        padding-top: 0.6rem;
        padding-bottom: 0.8rem;
        padding-left: {PADDING_LATERAL};
        padding-right: {PADDING_LATERAL};
    }}
    [data-testid="collapsedControl"], header[data-testid="stHeader"] {{
        display: none;
    }}
    h1, h2, h3, .section-title {{
        color: {COR_TEXTO_GERAL};
    }}
    .section-title {{
        font-size: 14px;
        font-weight: 700;
        margin-top: 6px;
        margin-bottom: 4px;
        letter-spacing: 0.3px;
    }}
    [data-testid="stWidgetLabel"] p {{
        color: {COR_TEXTO_GERAL};
        font-weight: 600;
        font-size: 13px;
    }}
    [data-baseweb="button-group"] button {{
        background-color: {COR_CONTROLE_BG};
        color: {COR_TEXTO_GERAL};
        border-color: {COR_CONTROLE_BORDA};
    }}
    [data-baseweb="button-group"] button[aria-checked="true"] {{
        background-color: #030A26 !important;
        color: #F5B800 !important;
        border-color: #F5B800 !important;
        font-weight: bold;
    }}
    [data-baseweb="button-group"] button[aria-checked="true"] p {{
        color: #F5B800 !important;
    }}
    [data-testid="stDataFrame"] {{
        border: 2px solid #030A26;
        border-radius: 6px;
        background-color: #030A26;
    }}
    .top-navbar {{
        background-color: #030A26;
        border: 1px solid #1E293B;
        padding: 8px 14px;
        border-radius: 6px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 8px;
    }}
    .brand-title {{
        color: #F5B800;
        font-size: {FONT_TITULO};
        font-weight: bold;
        letter-spacing: 1px;
    }}
    .clock-info {{
        color: #FFFFFF;
        font-size: 12px;
        font-weight: 500;
    }}
    .kpi-card {{
        border: 1px solid {COR_CARD_BORDA};
        border-radius: 8px;
        padding: 12px;
        text-align: center;
        background-color: {COR_CARD_FUNDO};
        box-shadow: 0 2px 4px rgba(0,0,0,0.06);
        margin-bottom: 8px;
    }}
    .kpi-title {{
        font-size: 14px;
        font-weight: bold;
        color: {COR_TEXTO_SECUNDARIO};
    }}
    .kpi-value {{
        font-size: {FONT_KPI};
        font-weight: bold;
        color: {COR_KPI_VALOR};
        line-height: 1.05;
    }}
    .comp-box {{
        background-color: {COR_CARD_FUNDO};
        border: 1px solid {COR_CARD_BORDA};
        border-left: 5px solid #030A26;
        border-radius: 6px;
        padding: 9px 13px;
        margin-bottom: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        font-size: 13px;
        line-height: 1.4;
        color: {COR_TEXTO_GERAL};
    }}
    .comp-box-gold {{
        border-left-color: #F5B800;
    }}
    .comp-box-red {{
        border-left-color: #DC2626;
    }}
    .comp-label {{
        font-weight: 800;
        color: {"#F5B800" if st.session_state["tema_escuro"] else "#030A26"};
        text-transform: uppercase;
        font-size: 12px;
        letter-spacing: 0.4px;
        margin-bottom: 2px;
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
    .critico-box {{
        background-color: #000000;
        border: 1px solid #F5B800;
        border-radius: 6px;
        padding: 6px;
        margin-top: 6px;
        text-align: left;
    }}
    .critico-header {{
        color: #F5B800;
        font-weight: bold;
        font-size: 13px;
        text-align: center;
        margin-bottom: 4px;
    }}
    .critico-item {{
        font-size: 12px;
        color: #FFFFFF;
        display: flex;
        justify-content: space-between;
        border-bottom: 1px dashed #334155;
        padding: 2px 4px;
    }}
    .matriz-wrapper {{
        width: 100%;
        overflow-x: auto;
        border: 2px solid #030A26;
        border-radius: 8px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.12);
    }}
    .matriz-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: {"12px" if is_mobile else "13px"};
        background-color: #030A26;
        color: #FFFFFF;
    }}
    .matriz-table th {{
        background-color: #030A26;
        color: #F5B800;
        font-weight: 800;
        text-align: left;
        padding: 10px 10px;
        border-bottom: 2px solid #F5B800;
        border-right: 1px solid #1E293B;
        white-space: normal;
        vertical-align: bottom;
    }}
    .matriz-table td {{
        padding: 9px 10px;
        border-bottom: 1px solid #1E293B;
        border-right: 1px solid #1E293B;
        vertical-align: top;
        line-height: 1.45;
        white-space: normal;
        word-wrap: break-word;
    }}
    .matriz-table tr:nth-child(even) td {{
        background-color: #0A153A;
    }}
    .matriz-table tr:nth-child(odd) td {{
        background-color: #030A26;
    }}
    .matriz-col-papel {{
        color: #F5B800;
        font-weight: 700;
        min-width: 140px;
    }}
    .matriz-col-desc {{
        color: #F8FAFC;
        min-width: 280px;
        white-space: normal !important;
    }}
    .matriz-badge-raci {{
        display: inline-block;
        background-color: #14532D;
        color: #4ADE80;
        border: 1px solid #22C55E;
        font-weight: 800;
        padding: 2px 8px;
        border-radius: 4px;
        text-align: center;
    }}
    .matriz-badge-asterisco {{
        display: inline-block;
        background-color: #7F1D1D;
        color: #FCA5A5;
        border: 1px solid #EF4444;
        font-weight: 800;
        padding: 2px 8px;
        border-radius: 4px;
        text-align: center;
    }}
    </style>
""", unsafe_allow_html=True)

# Planilhas conectadas
SHEET_ID = "1cVPTnNjHplHsHaXUTfLDWQuN6jVsEww8Jr7GMD9piA4"
SHEET_ID_A3 = "1Tqxt0js4MXRJpcArj1yDTIgtefmmb_oQE2XJbdfsQh0"
BASE_URL_SHEETS = "https://" + "docs.google.com/spreadsheets/d"

NOMES_ABAS = {
    "OS": "3 - OS",
    "RECLAMACOES": "1 - RECLAMAÇÕES",
    "MATRIZ": "MATRIZ DE RESPONSABILIDADE",
}

GIDS_ABAS = {
    "OS": "",
    "RECLAMACOES": "",
    "MATRIZ": "",
}

def sanitizar_url(url):
    """Remove qualquer colchete ou formatação Markdown caso o texto seja colado com auto-link."""
    url_limpa = str(url).strip()
    match = re.match(r"^\[([^\]]+)\]\(.*\)$", url_limpa)
    if match:
        url_limpa = match.group(1)
    return url_limpa.lstrip("[").rstrip("]")

def limpar_celula_texto(valor):
    """Remove o '.0' de números inteiros lidos como float e trata valores nulos."""
    if valor is None or pd.isna(valor):
        return ""
    if isinstance(valor, (int, np.integer)):
        return str(valor)
    if isinstance(valor, (float, np.floating)):
        if valor.is_integer():
            return str(int(valor))
        return str(valor)
    texto = str(valor).strip()
    if texto.lower() in ["nan", "none", "<na>"]:
        return ""
    texto = re.sub(r"^(\-?\d+)\.0$", r"\1", texto)
    return texto

@st.cache_data(ttl=180)
def carregar_aba(chave_aba):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    gid = GIDS_ABAS.get(chave_aba, "").strip()
    if gid:
        url = f"{BASE_URL_SHEETS}/{SHEET_ID}/export?format=csv&gid={gid}"
    else:
        nome_real = NOMES_ABAS.get(chave_aba, chave_aba).strip()
        aba_encoded = urllib.parse.quote(nome_real)
        url = f"{BASE_URL_SHEETS}/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={aba_encoded}"

    url = sanitizar_url(url)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=15) as response:
        conteudo = response.read().decode("utf-8", errors="replace")

    if conteudo.strip().startswith("<!DOCTYPE html") or "<html" in conteudo[:200].lower():
        raise ValueError("O Google Sheets pediu login. Verifique se a planilha está como 'Qualquer pessoa com o link'.")

    if not conteudo.strip():
        raise ValueError(f"A aba '{NOMES_ABAS.get(chave_aba, chave_aba)}' retornou vazia.")

    df = pd.read_csv(io.StringIO(conteudo))
    df.columns = df.columns.str.strip()
    return df

@st.cache_data(ttl=180)
def carregar_matriz_responsabilidade():
    """Carrega todas as colunas da aba MATRIZ DE RESPONSABILIDADE removendo '.0' dos números."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    nome_real = NOMES_ABAS["MATRIZ"]
    aba_encoded = urllib.parse.quote(nome_real)
    url = sanitizar_url(f"{BASE_URL_SHEETS}/{SHEET_ID}/gviz/tq?tqx=out:csv&sheet={aba_encoded}")

    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=15) as response:
        conteudo = response.read().decode("utf-8", errors="replace")

    df_raw = pd.read_csv(io.StringIO(conteudo), header=None, dtype=str)
    df_raw = df_raw.dropna(how="all").reset_index(drop=True)

    cabecalho = [limpar_celula_texto(v) for v in df_raw.iloc[0]]
    df_dados = df_raw.iloc[1:].copy().reset_index(drop=True)
    df_dados.columns = cabecalho
    df_dados = df_dados.map(limpar_celula_texto)
    return df_dados

def renderizar_matriz_html(df_matriz):
    """Gera tabela HTML estilizada: remove '.0', exibe todas as colunas e aplica badge vermelho no '*'."""
    colunas = list(df_matriz.columns)
    idx_desc = None
    for idx, col in enumerate(colunas):
        if any(k in col.lower() for k in ["responsabilidade", "descri", "atividade", "atribui", "função", "funcao"]):
            idx_desc = idx
            break
    if idx_desc is None and len(colunas) > 1:
        comprimentos = [df_matriz.iloc[:, i].astype(str).str.len().mean() for i in range(len(colunas))]
        idx_desc = int(np.argmax(comprimentos))

    ths = "".join([f"<th>{html.escape(limpar_celula_texto(c))}</th>" for c in colunas])
    linhas_html = []
    for _, row in df_matriz.iterrows():
        tds = []
        for idx in range(len(colunas)):
            texto_bruto = limpar_celula_texto(row.iloc[idx])
            texto_seguro = html.escape(texto_bruto).replace("\n", "<br>")
            if texto_bruto == "*" or ("*" in texto_bruto and len(texto_bruto) <= 3):
                tds.append(f'<td style="text-align:center;"><span class="matriz-badge-asterisco">{texto_seguro}</span></td>')
            elif idx == 0:
                tds.append(f'<td class="matriz-col-papel">{texto_seguro}</td>')
            elif idx == idx_desc:
                tds.append(f'<td class="matriz-col-desc">{texto_seguro}</td>')
            elif texto_bruto.upper() in ["R", "A", "C", "I", "X", "RESPONSÁVEL", "APROVADOR"]:
                tds.append(f'<td style="text-align:center;"><span class="matriz-badge-raci">{texto_seguro}</span></td>')
            else:
                tds.append(f"<td>{texto_seguro}</td>")
        linhas_html.append(f"<tr>{''.join(tds)}</tr>")

    tabela_html = f"""
    <div class="matriz-wrapper">
        <table class="matriz-table">
            <thead><tr>{ths}</tr></thead>
            <tbody>{''.join(linhas_html)}</tbody>
        </table>
    </div>
    """
    st.markdown(tabela_html, unsafe_allow_html=True)

def converter_numero_pt(valor):
    if pd.isna(valor):
        return None
    texto = str(valor).strip()
    if not texto or texto.lower() in ["nan", "none", "-", ""]:
        return None
    texto_limpo = re.sub(r"[^\d,.\-]", "", texto)
    if not texto_limpo:
        return None
    texto_limpo = texto_limpo.replace(",", ".")
    try:
        return float(texto_limpo)
    except ValueError:
        return None

@st.cache_data(ttl=180)
def carregar_indicadores_a3():
    """Lê a aba INDICADORES (A1:E45) e separa os 3 blocos de TMR mesmo sem linhas vazias entre eles."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    aba_encoded = urllib.parse.quote("INDICADORES")
    range_encoded = urllib.parse.quote("A1:E45")
    url = sanitizar_url(f"{BASE_URL_SHEETS}/{SHEET_ID_A3}/gviz/tq?tqx=out:csv&sheet={aba_encoded}&range={range_encoded}")

    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=15) as response:
        conteudo = response.read().decode("utf-8", errors="replace")

    if conteudo.strip().startswith("<!DOCTYPE html") or "<html" in conteudo[:200].lower():
        raise ValueError("A planilha do A3 pediu login. Configure-a como 'Qualquer pessoa com o link'.")

    df_raw = pd.read_csv(io.StringIO(conteudo), header=None)

    padrao_mes = re.compile(r"^(jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)", re.IGNORECASE)
    blocos = []
    bloco_atual = []

    for _, row in df_raw.iterrows():
        col_a = str(row[0]).strip() if pd.notna(row[0]) else ""
        if col_a and len(col_a) <= 15 and padrao_mes.match(col_a):
            if bloco_atual and (col_a.lower().startswith("jan") or len(bloco_atual) >= 12):
                blocos.append(pd.DataFrame(bloco_atual))
                bloco_atual = []

            mes_curto = col_a[:3].lower()
            bloco_atual.append({
                "mes": mes_curto,
                "mes_completo": col_a,
                "meta": converter_numero_pt(row[1]) if len(row) > 1 else None,
                "real": converter_numero_pt(row[2]) if len(row) > 2 else None,
                "meta_acum": converter_numero_pt(row[3]) if len(row) > 3 else None,
                "ytd": converter_numero_pt(row[4]) if len(row) > 4 else None,
            })
        else:
            if len(bloco_atual) >= 2:
                blocos.append(pd.DataFrame(bloco_atual))
            bloco_atual = []

    if len(bloco_atual) >= 2:
        blocos.append(pd.DataFrame(bloco_atual))

    return blocos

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

def calcular_dias_uteis(serie_datas, data_ref):
    def _calc(dt):
        if pd.isna(dt):
            return np.nan
        d_ini = np.datetime64(dt.date(), 'D')
        d_fim = np.datetime64(data_ref.date(), 'D')
        if d_ini > d_fim:
            return 0
        return int(np.busday_count(d_ini, d_fim))
    return serie_datas.apply(_calc)

# ==========================================
# CONTROLE DO MODO TV, TEMA, CELULAR E NAVEGAÇÃO
# ==========================================
opcoes_menu = ["Compromisso", "Laboratório", "Suporte Técnico", "Custos", "Apontamentos", "3W"]

if "pagina_atual" not in st.session_state or st.session_state["pagina_atual"] not in opcoes_menu:
    st.session_state["pagina_atual"] = "Compromisso"
if "ultimo_tick" not in st.session_state:
    st.session_state["ultimo_tick"] = 0

agora_str = datetime.now().strftime("%d/%m %H:%M")

st.markdown(f"""
    <div class="top-navbar">
        <div class="brand-title">GD - SERVIÇOS</div>
        <div class="clock-info">🕒 {agora_str}</div>
    </div>
""", unsafe_allow_html=True)

nav_c1, nav_c2, nav_c3, nav_c4, nav_c5 = st.columns([2.0, 0.55, 0.6, 0.6, 0.5])

with nav_c2:
    tema_sel = st.toggle("🌙 Escuro", value=st.session_state["tema_escuro"])
    if tema_sel != st.session_state["tema_escuro"]:
        st.session_state["tema_escuro"] = tema_sel
        st.rerun()

with nav_c3:
    cel_sel = st.toggle("📱 Celular", value=st.session_state["modo_celular"])
    if cel_sel != st.session_state["modo_celular"]:
        st.session_state["modo_celular"] = cel_sel
        st.rerun()

with nav_c4:
    modo_tv = st.toggle("📺 TV", value=False)

with nav_c5:
    segundos_troca = st.selectbox(
        "Tempo", [15, 30, 45, 60], index=1,
        format_func=lambda x: f"⏱️ {x}s", label_visibility="collapsed",
        disabled=not modo_tv
    )

if modo_tv:
    tick = st_autorefresh(interval=segundos_troca * 1000, key="tv_rotacao")
    if tick > st.session_state["ultimo_tick"]:
        st.session_state["ultimo_tick"] = tick
        idx_atual = opcoes_menu.index(st.session_state["pagina_atual"])
        proximo_idx = (idx_atual + 1) % len(opcoes_menu)
        st.session_state["pagina_atual"] = opcoes_menu[proximo_idx]

with nav_c1:
    escolha = st.segmented_control(
        "Navegação",
        options=opcoes_menu,
        default=st.session_state["pagina_atual"],
        key=f"nav_{st.session_state['pagina_atual']}",
        label_visibility="collapsed"
    )
    if escolha and escolha != st.session_state["pagina_atual"]:
        st.session_state["pagina_atual"] = escolha
        st.rerun()

pagina = st.session_state["pagina_atual"]
st.markdown(f"<hr style='margin: 6px 0 10px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)

# ==========================================
# PÁGINA 1: COMPROMISSO (DIRETRIZES + INDICADORES DO A3 + MATRIZ DE RESPONSABILIDADE)
# ==========================================
if pagina == "Compromisso":
    def formatar_rotulo(v):
        if v is None or pd.isna(v) or v == 0:
            return ""
        val_fmt = f"{v:.1f}" if round(v, 1) == round(v, 2) else f"{v:.2f}"
        val_fmt = val_fmt.rstrip("0").rstrip(".")
        return val_fmt.replace(".", ",")

    def criar_grafico_tmr_df(titulo, df_ind, incluir_linha_tendencia=False, altura=365):
        meses = df_ind["mes"].tolist()
        metas = df_ind["meta"].tolist()
        reais = df_ind["real"].tolist()
        meta_acum = [v if (v is not None and not pd.isna(v) and v != 0) else None for v in df_ind["meta_acum"].tolist()]
        ytd = [v if (v is not None and not pd.isna(v) and v != 0) else None for v in df_ind["ytd"].tolist()]

        todos_vals = [v for v in (metas + reais + meta_acum + ytd) if v is not None and not pd.isna(v)]
        y_max = max(todos_vals) * 1.28 if todos_vals else 10

        pares_validos = [
            (m, r) for m, r in zip(metas, reais)
            if m is not None and not pd.isna(m) and m > 0
            and r is not None and not pd.isna(r) and r > 0
        ]
        meta_batida_geral = True
        if pares_validos:
            ultima_meta, ultimo_real = pares_validos[-1]
            meta_batida_geral = ultimo_real <= ultima_meta

        rosto_icone = "😊" if meta_batida_geral else "😟"
        rosto_bg = "rgba(22, 163, 74, 0.16)" if meta_batida_geral else "rgba(220, 38, 38, 0.16)"
        rosto_borda = "#16A34A" if meta_batida_geral else "#DC2626"

        fig = go.Figure()

        # Barra 1: Meta Mensal
        fig.add_trace(go.Bar(
            name="Meta",
            x=meses,
            y=metas,
            marker=dict(color=COR_HIST_META_BAR, line=dict(color="#030A26", width=0.8)),
            text=[formatar_rotulo(v) for v in metas],
            textposition="outside",
            textangle=0,
            cliponaxis=False,
            textfont=dict(color=COR_HIST_META_TXT, size=12, weight="bold")
        ))

        # Barra 2: Mensal Realizado
        fig.add_trace(go.Bar(
            name="Realizado",
            x=meses,
            y=reais,
            marker=dict(color=COR_HIST_REAL_BAR, line=dict(color="#F5B800", width=0.8)),
            text=[formatar_rotulo(v) for v in reais],
            textposition="outside",
            textangle=0,
            cliponaxis=False,
            textfont=dict(color=COR_HIST_REAL_TXT, size=12, weight="bold")
        ))

        # Barra 3: Meta Acumulado
        if any(v is not None for v in meta_acum):
            fig.add_trace(go.Bar(
                name="Meta Acum.",
                x=meses,
                y=meta_acum,
                marker=dict(color=COR_HIST_ACUM_BAR),
                text=[formatar_rotulo(v) for v in meta_acum],
                textposition="outside",
                textangle=0,
                cliponaxis=False,
                textfont=dict(color=COR_HIST_ACUM_TXT, size=12, weight="bold")
            ))

        # Barra 4: YTD
        if any(v is not None for v in ytd):
            fig.add_trace(go.Bar(
                name="YTD",
                x=meses,
                y=ytd,
                marker=dict(color=COR_HIST_YTD_BAR),
                text=[formatar_rotulo(v) for v in ytd],
                textposition="outside",
                textangle=0,
                cliponaxis=False,
                textfont=dict(color=COR_HIST_YTD_TXT, size=12, weight="bold")
            ))

        if incluir_linha_tendencia:
            fig.add_trace(go.Scatter(
                name="Tendência Meta",
                x=meses,
                y=metas,
                mode="lines",
                line=dict(color="#EF4444", width=2.5),
                showlegend=False
            ))

        fig.add_annotation(
            text=rosto_icone,
            xref="paper", yref="paper",
            x=0.99, y=1.15,
            xanchor="right", yanchor="top",
            showarrow=False,
            font=dict(size=24),
            bgcolor=rosto_bg,
            bordercolor=rosto_borda,
            borderwidth=1.5,
            borderpad=3
        )

        fig.update_layout(
            title=dict(
                text=f"<b>{titulo}</b>",
                font=dict(size=13 if is_mobile else 14, color=COR_TEXTO_GERAL),
                x=0.45, xanchor="center", y=0.97
            ),
            barmode="group",
            bargap=0.14,
            bargroupgap=0.05,
            uniformtext=dict(minsize=11, mode="show"),
            height=altura,
            margin=dict(l=12, r=12, t=72, b=36),
            plot_bgcolor=COR_PLOT_BG,
            paper_bgcolor=COR_PLOT_BG,
            yaxis=dict(
                range=[0, y_max],
                gridcolor=COR_CARD_BORDA,
                tickfont=dict(color=COR_TEXTO_GERAL, size=12, weight="bold")
            ),
            xaxis=dict(
                tickangle=0,
                tickfont=dict(color=COR_TEXTO_GERAL, size=12, weight="bold")
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom", y=1.01,
                xanchor="center", x=0.45,
                font=dict(color=COR_TEXTO_GERAL, size=11, weight="bold")
            )
        )
        return fig

    # Bloco 1: Diretrizes Estratégicas
    c_dir1, c_dir2 = st.columns(2) if not is_mobile else (st.container(), st.container())
    with c_dir1:
        st.markdown("""
            <div class="comp-box">
                <div class="comp-label">🎯 Propósito do GD de Serviços</div>
                Assegurar a estabilidade e o ritmo do fluxo de reparos e trocas em garantia, eliminando gargalos no Gemba para garantir a disponibilidade de equipamentos reparados e o cumprimento dos prazos prometidos aos clientes.
            </div>
            <div class="comp-box comp-box-gold">
                <div class="comp-label">🧭 Conexão Estratégica A3E#1 VALOR (Hoshin Kanri)</div>
                Reduzir o tempo médio de resolução (TMR) para os equipamentos em garantia no laboratório e casos de falha em produtos com menos de 7 dias de uso (DOA).
            </div>
        """, unsafe_allow_html=True)
    with c_dir2:
        st.markdown("""
            <div class="comp-box comp-box-gold">
                <div class="comp-label">📊 Variáveis e Metrificação SMART</div>
                • Atingir o resultado em um TMR combinado (DOA+Laboratório) de <b>6 dias</b> em dez/26.<br>
                • Ter uma redução do tempo médio de resolução do DOA de <b>12 dias para 10 dias</b> até dez/26.<br>
                • Ter uma redução do tempo médio de consertos no laboratório de <b>3 para 2 dias</b> até dez/26.
            </div>
            <div class="comp-box comp-box-red">
                <div class="comp-label">⚡ Mecanismo de Reação</div>
                Contenção imediata de desvios via apontamentos, 3W e abertura de A3 para falhas reincidentes, acionando a Cadeia de Ajuda em caso de bloqueio.
            </div>
        """, unsafe_allow_html=True)

    st.markdown(f"<hr style='margin: 6px 0 8px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">HISTÓRICO DE INDICADORES (TMR - DIAS)</div>', unsafe_allow_html=True)

    # Bloco 2: Os 3 Gráficos puxados da aba INDICADORES (A1:E45)
    try:
        blocos_ind = carregar_indicadores_a3()
        titulos_graficos = [
            "1. TMR GERAL (DOA + LAB / 2)",
            "2. TMR - DOA",
            "3. TMR - LABORATÓRIO"
        ]

        if not blocos_ind:
            st.warning("Nenhuma tabela de meses encontrada no intervalo A1:E45 da aba INDICADORES.")
        elif is_mobile:
            for i, df_bloco in enumerate(blocos_ind[:3]):
                st.plotly_chart(
                    criar_grafico_tmr_df(titulos_graficos[i], df_bloco, incluir_linha_tendencia=(i == 0), altura=345),
                    use_container_width=True, key=f"hist_mob_{i}"
                )
        else:
            colunas_graficos = st.columns(len(blocos_ind[:3]))
            for i, df_bloco in enumerate(blocos_ind[:3]):
                with colunas_graficos[i]:
                    st.plotly_chart(
                        criar_grafico_tmr_df(titulos_graficos[i], df_bloco, incluir_linha_tendencia=(i == 0), altura=365),
                        use_container_width=True, key=f"hist_desk_{i}"
                    )

    except Exception as e:
        st.error(f"Erro ao carregar a aba INDICADORES do A3: {e}")

    st.markdown(f"<hr style='margin: 8px 0 8px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">MATRIZ DE RESPONSABILIDADE (PAPÉIS & RESPONSABILIDADES)</div>', unsafe_allow_html=True)

    # Bloco 3: Tabela MATRIZ DE RESPONSABILIDADE
    try:
        df_matriz = carregar_matriz_responsabilidade()
        renderizar_matriz_html(df_matriz)
    except Exception as e:
        st.error(f"Erro ao carregar a aba MATRIZ DE RESPONSABILIDADE: {e}")

# ==========================================
# PÁGINA 2: LABORATÓRIO
# ==========================================
elif pagina == "Laboratório":
    for key in ["filtro_sit", "filtro_custo", "filtro_mod", "filtro_cli", "filtro_os"]:
        if key not in st.session_state:
            st.session_state[key] = None

    def limpar_filtros():
        for key in ["filtro_sit", "filtro_custo", "filtro_mod", "filtro_cli", "filtro_os"]:
            st.session_state[key] = None

    bar_c1, bar_c2, bar_c3 = st.columns([2.2, 1.0, 0.8])
    with bar_c1:
        filtros_ativos = [v for v in [
            st.session_state["filtro_sit"], st.session_state["filtro_custo"],
            st.session_state["filtro_mod"], st.session_state["filtro_cli"],
            st.session_state["filtro_os"]
        ] if v is not None]
        if filtros_ativos:
            st.markdown(f"<span style='color:{COR_TEXTO_GERAL}; font-weight:bold; font-size:13px;'>🔍 Filtros: {' | '.join([str(f) for f in filtros_ativos])}</span>", unsafe_allow_html=True)
        else:
            st.caption("📅 Prazo calculado em dias úteis (segunda a sexta).")
    with bar_c2:
        so_atrasadas = st.toggle("🚨 Apenas fora do prazo", value=False)
    with bar_c3:
        if filtros_ativos:
            st.button("🔄 Limpar Filtros", on_click=limpar_filtros, type="primary", use_container_width=True)

    try:
        df_base = carregar_aba("OS")
        
        col_num = encontrar_coluna(df_base, ["Número", "Numero", "NÚMERO", "OS"])
        col_situacao = encontrar_coluna(df_base, ["Situação", "Situacao", "SITUAÇÃO", "SITUACAO", "Status"])
        col_custo = encontrar_coluna(df_base, ["Tipo de custo", "Tipo de Custo", "TIPO DE CUSTO", "Custo"])
        col_modelo = encontrar_coluna(df_base, ["Desc. modelo base", "Modelo", "Produto", "DESC. MODELO BASE"])
        col_modelo_derivado = encontrar_coluna(df_base, ["Desc. modelo derivado", "Desc. Modelo Derivado", "DESC. MODELO DERIVADO", "Modelo Derivado"])
        col_cliente = encontrar_coluna(df_base, ["Cliente", "CLIENTE", "Razão Social"])
        col_emissao = encontrar_coluna(df_base, ["Emissão", "Emissao", "EMISSÃO", "Data", "Data Emissão"])
        col_liberacao = encontrar_coluna(df_base, ["Liberação", "Liberacao", "LIBERAÇÃO", "LIBERACAO"])
        col_problemas = encontrar_coluna(df_base, ["Problemas", "PROBLEMAS", "Problema", "Defeito"])

        hoje = pd.Timestamp.now().normalize()
        if col_emissao:
            datas_emissao_dt = df_base[col_emissao].apply(converter_data_pt)
            df_base["Dias Úteis"] = calcular_dias_uteis(datas_emissao_dt, hoje)
        else:
            df_base["Dias Úteis"] = 0

        if col_liberacao:
            datas_lib_dt = df_base[col_liberacao].apply(converter_data_pt)
            df_base["_dias_liberacao"] = calcular_dias_uteis(datas_lib_dt, hoje)
        else:
            df_base["_dias_liberacao"] = np.nan

        def classificar_status_prazo(row):
            """
            Retorna:
              'critico' -> Preto (liberada > 100 dias após a data de liberação)
              'atraso'  -> Vermelho (regras reformuladas)
              'normal'  -> Padrão
            """
            if not col_situacao:
                return "normal"
            sit = str(row[col_situacao]).strip().lower()
            dias_emissao = row.get("Dias Úteis")
            dias_lib = row.get("_dias_liberacao")

            # Regras específicas para "liberada" baseadas na data de liberação
            if sit in ["liberada", "liberado"]:
                if pd.notna(dias_lib):
                    if dias_lib > 100:
                        return "critico"
                    if dias_lib > 45:
                        return "atraso"
                return "normal"

            if pd.isna(dias_emissao):
                return "normal"

            # Demais regras baseadas na data de emissão
            if sit == "aguardando_manu" and dias_emissao >= 2:
                return "atraso"
            if sit == "manutencao" and dias_emissao >= 3:
                return "atraso"
            if sit == "orcamento" and dias_emissao >= 4:
                return "atraso"
            if sit in ["aguardando aprov", "aguardando_aprov"] and dias_emissao > 25:
                return "atraso"
            if sit == "aberta" and dias_emissao > 90:
                return "atraso"

            return "normal"

        df_base["_nivel_prazo"] = df_base.apply(classificar_status_prazo, axis=1)
        df_base["_atrasada"] = df_base["_nivel_prazo"].isin(["atraso", "critico"])

        if so_atrasadas:
            df_base = df_base[df_base["_atrasada"]]

        def filtrar_exceto(excluir_chave=None):
            df_temp = df_base.copy()
            if excluir_chave != "filtro_sit" and st.session_state["filtro_sit"] and col_situacao:
                df_temp = df_temp[df_temp[col_situacao] == st.session_state["filtro_sit"]]
            if excluir_chave != "filtro_custo" and st.session_state["filtro_custo"] and col_custo:
                df_temp = df_temp[df_temp[col_custo] == st.session_state["filtro_custo"]]
            if excluir_chave != "filtro_mod" and st.session_state["filtro_mod"] and col_modelo:
                df_temp = df_temp[df_temp[col_modelo] == st.session_state["filtro_mod"]]
            if excluir_chave != "filtro_cli" and st.session_state["filtro_cli"] and col_cliente:
                df_temp = df_temp[df_temp[col_cliente] == st.session_state["filtro_cli"]]
            if excluir_chave != "filtro_os" and st.session_state["filtro_os"] and col_num:
                df_temp = df_temp[df_temp[col_num].astype(str) == str(st.session_state["filtro_os"])]
            return df_temp

        df_filtrado = filtrar_exceto(excluir_chave=None)

        def render_kpi():
            total_os = len(df_filtrado)
            df_criticas = df_filtrado[df_filtrado["_nivel_prazo"] == "critico"]
            df_atrasadas = df_filtrado[df_filtrado["_nivel_prazo"] == "atraso"]
            total_criticas = len(df_criticas)
            total_atrasadas = len(df_atrasadas)

            blocos_alerta = []

            if total_criticas > 0 and col_situacao:
                cont_crit = df_criticas[col_situacao].value_counts()
                itens_crit = "".join([
                    f'<div class="critico-item"><span>{st_nome}:</span><b>{qtd}</b></div>'
                    for st_nome, qtd in cont_crit.items()
                ])
                blocos_alerta.append(f"""
                <div class="critico-box">
                    <div class="critico-header">⚫ {total_criticas} crítico (&gt;100d lib.)</div>
                    {itens_crit}
                </div>
                """)

            if total_atrasadas > 0 and col_situacao:
                cont_atraso = df_atrasadas[col_situacao].value_counts()
                itens = "".join([
                    f'<div class="atraso-item"><span>{st_nome}:</span><b>{qtd}</b></div>'
                    for st_nome, qtd in cont_atraso.items()
                ])
                blocos_alerta.append(f"""
                <div class="atraso-box">
                    <div class="atraso-header">🚨 {total_atrasadas} fora do prazo</div>
                    {itens}
                </div>
                """)

            if blocos_alerta:
                detalhe_html = "".join(blocos_alerta)
            else:
                cor_ok = "#4ADE80" if st.session_state["tema_escuro"] else "#15803D"
                detalhe_html = f'<div style="color: {cor_ok}; font-weight: bold; font-size: 13px; margin-top: 8px;">✅ Nenhuma OS atrasada</div>'

            st.markdown(f"""
                <div class="kpi-card">
                    <div class="kpi-title">OS - TOTAL</div>
                    <div class="kpi-value">{total_os}</div>
                    {detalhe_html}
                </div>
            """, unsafe_allow_html=True)

        def render_grafico_situacao(altura=300):
            st.markdown('<div class="section-title">OS - POR SITUAÇÃO</div>', unsafe_allow_html=True)
            if col_situacao:
                df_g_sit = filtrar_exceto("filtro_sit")
                cont_sit = df_g_sit[col_situacao].value_counts().reset_index()
                cont_sit.columns = ["Situação", "Quantidade"]
                cont_sit = cont_sit.sort_values("Quantidade", ascending=True)
                
                cores_sit = [
                    COR_BARRA_SELECIONADA if val == st.session_state["filtro_sit"] else COR_BARRA_PADRAO
                    for val in cont_sit["Situação"]
                ]
                cores_txt_sit = [
                    COR_TXT_DENTRO_SEL if val == st.session_state["filtro_sit"] else COR_TXT_DENTRO_PADRAO
                    for val in cont_sit["Situação"]
                ]
                
                fig_sit = px.bar(cont_sit, x="Quantidade", y="Situação", orientation="h", text="Quantidade")
                fig_sit.update_traces(
                    marker_color=cores_sit, textposition="auto",
                    insidetextfont=dict(color=cores_txt_sit, weight="bold"),
                    outsidetextfont=dict(color=COR_TEXTO_GERAL, weight="bold")
                )
                fig_sit.update_layout(
                    height=altura, margin=dict(l=0, r=25, t=5, b=5),
                    xaxis_visible=False, yaxis_title=None,
                    yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=11 if is_mobile else 12)),
                    plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select"
                )
                evento_sit = st.plotly_chart(fig_sit, use_container_width=True, on_select="rerun", key="chart_sit")
                if evento_sit and evento_sit.selection.points:
                    clicado = evento_sit.selection.points[0]["y"]
                    st.session_state["filtro_sit"] = None if st.session_state["filtro_sit"] == clicado else clicado
                    st.rerun()

        def render_tabela(altura=300):
            st.markdown('<div class="section-title">DETALHAMENTO DAS OS</div>', unsafe_allow_html=True)
            col_mod_tabela = col_modelo_derivado if col_modelo_derivado else col_modelo
            ordem_prioritaria = [
                col_num,
                col_emissao,
                col_situacao,
                "Dias Úteis",
                col_custo,
                col_cliente,
                col_mod_tabela,
                col_liberacao,
                col_problemas,
            ]
            cols_principais = [c for c in ordem_prioritaria if c and c in df_filtrado.columns]
            if is_mobile:
                cols_existentes = cols_principais
            else:
                cols_restantes = [
                    c for c in df_filtrado.columns
                    if not str(c).startswith("_") and c not in cols_principais
                ]
                cols_existentes = cols_principais + cols_restantes
            
            df_exibir = df_filtrado[cols_existentes].copy().reset_index(drop=True)
            df_exibir = df_exibir.map(limpar_celula_texto)
            niveis_idx = df_filtrado["_nivel_prazo"].reset_index(drop=True)

            def estilizar_linhas(row):
                nivel = niveis_idx.loc[row.name]
                if nivel == "critico":
                    return [f"background-color: {COR_TABELA_CRITICO_BG}; color: {COR_TABELA_CRITICO_TXT}; font-weight: bold;"] * len(row)
                if nivel == "atraso":
                    return [f"background-color: {COR_TABELA_ATRASO_BG}; color: {COR_TABELA_ATRASO_TXT}; font-weight: bold;"] * len(row)
                bg_linha = "#030A26" if row.name % 2 == 0 else "#0A153A"
                return [f"background-color: {bg_linha}; color: #FFFFFF;"] * len(row)

            styler = (
                df_exibir.style
                .apply(estilizar_linhas, axis=1)
                .set_table_styles([
                    {"selector": "th", "props": [("background-color", "#030A26"), ("color", "#F5B800"), ("font-weight", "bold")]}
                ])
            )

            evento_tabela = st.dataframe(
                styler,
                height=altura, use_container_width=True, hide_index=True,
                on_select="rerun", selection_mode="single-row", key="tabela_os"
            )
            if evento_tabela and evento_tabela.selection.rows and col_num:
                linha_idx = evento_tabela.selection.rows[0]
                os_clicada = str(df_exibir.loc[linha_idx, col_num])
                st.session_state["filtro_os"] = None if st.session_state["filtro_os"] == os_clicada else os_clicada
                st.rerun()

        def render_grafico_custo(altura=315):
            st.markdown('<div class="section-title">OS - TIPO DE CUSTO</div>', unsafe_allow_html=True)
            if col_custo:
                df_g_custo = filtrar_exceto("filtro_custo")
                cont_custo = df_g_custo[col_custo].value_counts().reset_index()
                cont_custo.columns = ["Tipo de Custo", "Quantidade"]
                cont_custo = cont_custo.sort_values("Quantidade", ascending=True)

                cores_custo = [
                    "#38BDF8" if val == st.session_state["filtro_custo"] else COR_CUSTO_BARRA
                    for val in cont_custo["Tipo de Custo"]
                ]

                fig_custo = px.bar(cont_custo, x="Quantidade", y="Tipo de Custo", orientation="h", text="Quantidade")
                fig_custo.update_traces(
                    marker_color=cores_custo, textposition="outside",
                    outsidetextfont=dict(color=COR_CUSTO_TXT_FORA, weight="bold")
                )
                fig_custo.update_layout(
                    height=altura, margin=dict(l=0, r=35, t=5, b=5),
                    xaxis_visible=False, yaxis_title=None,
                    yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=11 if is_mobile else 12)),
                    plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select"
                )
                ev_custo = st.plotly_chart(fig_custo, use_container_width=True, on_select="rerun", key="chart_custo")
                if ev_custo and ev_custo.selection.points:
                    clicado = ev_custo.selection.points[0]["y"]
                    st.session_state["filtro_custo"] = None if st.session_state["filtro_custo"] == clicado else clicado
                    st.rerun()

        def render_grafico_modelo(altura=315):
            st.markdown('<div class="section-title">OS - POR MODELO DE PRODUTO</div>', unsafe_allow_html=True)
            if col_modelo:
                df_g_mod = filtrar_exceto("filtro_mod")
                cont_mod = df_g_mod[col_modelo].value_counts().head(8 if is_mobile else 10).reset_index()
                cont_mod.columns = ["Modelo", "Quantidade"]
                if is_mobile:
                    cont_mod["Modelo_Exib"] = cont_mod["Modelo"].astype(str).str.slice(0, 22) + "..."
                else:
                    cont_mod["Modelo_Exib"] = cont_mod["Modelo"]
                cont_mod = cont_mod.sort_values("Quantidade", ascending=True)

                cores_mod = [
                    COR_BARRA_SELECIONADA if val == st.session_state["filtro_mod"] else COR_BARRA_PADRAO
                    for val in cont_mod["Modelo"]
                ]
                cores_txt_mod = [
                    COR_TXT_DENTRO_SEL if val == st.session_state["filtro_mod"] else COR_TXT_DENTRO_PADRAO
                    for val in cont_mod["Modelo"]
                ]

                fig_mod = px.bar(cont_mod, x="Quantidade", y="Modelo_Exib", orientation="h", text="Quantidade", custom_data=["Modelo"])
                fig_mod.update_traces(
                    marker_color=cores_mod, textposition="auto",
                    insidetextfont=dict(color=cores_txt_mod, weight="bold"),
                    outsidetextfont=dict(color=COR_TEXTO_GERAL, weight="bold")
                )
                fig_mod.update_layout(
                    height=altura, margin=dict(l=0, r=25, t=5, b=5),
                    xaxis_visible=False, yaxis_title=None,
                    yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=10 if is_mobile else 11)),
                    plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select"
                )
                ev_mod = st.plotly_chart(fig_mod, use_container_width=True, on_select="rerun", key="chart_mod")
                if ev_mod and ev_mod.selection.points:
                    clicado = ev_mod.selection.points[0]["customdata"][0]
                    st.session_state["filtro_mod"] = None if st.session_state["filtro_mod"] == clicado else clicado
                    st.rerun()

        def render_grafico_cliente(altura=315):
            st.markdown('<div class="section-title">OS - POR CLIENTE</div>', unsafe_allow_html=True)
            if col_cliente:
                df_g_cli = filtrar_exceto("filtro_cli")
                cont_cli = df_g_cli[col_cliente].value_counts().head(8 if is_mobile else 10).reset_index()
                cont_cli.columns = ["Cliente", "Quantidade"]

                cores_pizza = [
                    "#F5B800" if cli == st.session_state["filtro_cli"] else PALETA_AZUL_ESCURO[i % len(PALETA_AZUL_ESCURO)]
                    for i, cli in enumerate(cont_cli["Cliente"])
                ]

                fig_cli = px.pie(
                    cont_cli, values="Quantidade", names="Cliente", hole=0.45
                )
                fig_cli.update_traces(
                    marker=dict(colors=cores_pizza, line=dict(color="#FFFFFF", width=1.5)),
                    textinfo="value",
                    textfont=dict(color="#FFFFFF", size=13, weight="bold")
                )
                
                legenda_cfg = (
                    dict(orientation="h", yanchor="top", y=-0.05, xanchor="center", x=0.5, font=dict(color=COR_TEXTO_GERAL, size=10))
                    if is_mobile else
                    dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.0, font=dict(color=COR_TEXTO_GERAL, size=11))
                )
                fig_cli.update_layout(
                    height=altura, margin=dict(l=0, r=0, t=5, b=5),
                    plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG,
                    legend=legenda_cfg, clickmode="event+select"
                )
                ev_cli = st.plotly_chart(fig_cli, use_container_width=True, on_select="rerun", key="chart_cli")
                if ev_cli and ev_cli.selection.points:
                    clicado = ev_cli.selection.points[0]["label"]
                    st.session_state["filtro_cli"] = None if st.session_state["filtro_cli"] == clicado else clicado
                    st.rerun()

        if is_mobile:
            render_kpi()
            render_grafico_situacao(altura=240)
            render_tabela(altura=260)
            render_grafico_custo(altura=230)
            render_grafico_modelo(altura=280)
            render_grafico_cliente(altura=360)
        else:
            top_c1, top_c2, top_c3 = st.columns([1.05, 0.8, 2.15])
            with top_c1:
                render_grafico_situacao(altura=300)
            with top_c2:
                render_kpi()
            with top_c3:
                render_tabela(altura=300)

            st.markdown(f"<hr style='margin: 8px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)

            bot_c1, bot_c2, bot_c3 = st.columns([1.05, 1.45, 1.3])
            with bot_c1:
                render_grafico_custo(altura=315)
            with bot_c2:
                render_grafico_modelo(altura=315)
            with bot_c3:
                render_grafico_cliente(altura=315)

    except Exception as e:
        st.error(f"Erro ao carregar a aba OS: {e}")

# ==========================================
# PÁGINA 3: SUPORTE TÉCNICO
# ==========================================
elif pagina == "Suporte Técnico":
    try:
        df_reclamacoes = carregar_aba("RECLAMACOES")
        
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            regioes = ["Todas"] + list(df_reclamacoes["REGIÃO"].dropna().unique())
            regiao_sel = st.selectbox("Filtrar por Região:", regioes)
        with col_f2:
            status_list = ["Todos"] + list(df_reclamacoes["STATUS"].dropna().unique())
            status_sel = st.selectbox("Filtrar por Status:", status_list)
            
        df_filtrado = df_reclamacoes.copy()
        if regiao_sel != "Todas":
            df_filtrado = df_filtrado[df_filtrado["REGIÃO"] == regiao_sel]
        if status_sel != "Todos":
            df_filtrado = df_filtrado[df_filtrado["STATUS"] == status_sel]

        st.subheader("RECLAMAÇÕES")
        st.dataframe(df_filtrado, use_container_width=True, hide_index=True)
        
    except Exception as e:
        st.error(f"Erro ao carregar a aba RECLAMAÇÕES: {e}")

# ==========================================
# DEMAIS PÁGINAS
# ==========================================
else:
    st.info(f"Estrutura da página **{pagina}** pronta para receber os gráficos e tabelas.")
