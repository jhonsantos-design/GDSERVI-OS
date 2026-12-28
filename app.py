import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import html
import json
import re
import zipfile
import xml.etree.ElementTree as ET
import unicodedata
import urllib.request
import urllib.parse
import ssl
import io
from difflib import SequenceMatcher
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# Configuração da página
st.set_page_config(page_title="GD - SERVIÇOS", layout="wide", initial_sidebar_state="collapsed")

if "tema_escuro" not in st.session_state:
    st.session_state["tema_escuro"] = False
if "modo_celular" not in st.session_state:
    st.session_state["modo_celular"] = False

# ==========================================
# PALETA DE CORES CALIBRADA (AZUL ESCURO #030A26 + AMARELO OURO #F5B800)
# ==========================================
PALETA_AZUL_ESCURO = [
    "#030A26", "#0A194E", "#132A7A", "#1E3F9E", "#2B56C2",
    "#3B6EE0", "#5487F5", "#729FFF", "#94B8FF", "#B8D0FF"
]

PALETA_DOURADO_QUENTE = [
    "#F5B800", "#D97706", "#B45309", "#FBBF24", "#92400E",
    "#FCD34D", "#78350F", "#FDE68A", "#D97706", "#FEF3C7"
]

if st.session_state["tema_escuro"]:
    COR_FUNDO_APP = "#0B1120"
    COR_TEXTO_GERAL = "#F8FAFC"
    COR_TEXTO_SECUNDARIO = "#E2E8F0"
    COR_CARD_FUNDO = "#1E293B"
    COR_CARD_BORDA = "#475569"
    COR_KPI_VALOR = "#F5B800"
    COR_PLOT_BG = "#1E293B"
    COR_BARRA_PADRAO = "#38BDF8"
    COR_TXT_DENTRO_PADRAO = "#030A26"
    COR_BARRA_SELECIONADA = "#F5B800"
    COR_TXT_DENTRO_SEL = "#030A26"
    COR_CUSTO_BARRA = "#38BDF8"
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
    COR_TEXTO_SECUNDARIO = "#1E293B"
    COR_CARD_FUNDO = "#FFFFFF"
    COR_CARD_BORDA = "#CBD5E1"
    COR_KPI_VALOR = "#030A26"
    COR_PLOT_BG = "#FFFFFF"
    COR_BARRA_PADRAO = "#030A26"
    COR_TXT_DENTRO_PADRAO = "#FFFFFF"
    COR_BARRA_SELECIONADA = "#F5B800"
    COR_TXT_DENTRO_SEL = "#030A26"
    COR_CUSTO_BARRA = "#030A26"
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
PADDING_LATERAL = "0.6rem" if is_mobile else "1.1rem"
FONT_TITULO = "24px" if is_mobile else "32px"
FONT_KPI = "46px" if is_mobile else "56px"
FONT_KPI_MEDIO = "38px" if is_mobile else "52px"
FONT_EIXO_PLOT = 14 if is_mobile else 16
FONT_BARRA_PLOT = 14 if is_mobile else 16

st.markdown(f"""
    <style>
    .stApp {{
        background-color: {COR_FUNDO_APP};
        color: {COR_TEXTO_GERAL};
        font-size: 18px;
    }}
    .block-container {{
        padding-top: 0.4rem;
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
        font-size: {"16px" if is_mobile else "19px"};
        font-weight: 900;
        margin-top: 4px;
        margin-bottom: 6px;
        letter-spacing: 0.5px;
        border-bottom: 2.5px solid {COR_CARD_BORDA};
        padding-bottom: 3px;
        text-transform: uppercase;
    }}
    [data-testid="stWidgetLabel"] p {{
        color: {COR_TEXTO_GERAL};
        font-weight: 800;
        font-size: 16px;
    }}
    button:focus-visible, input:focus-visible, select:focus-visible, [tabindex]:focus-visible {{
        outline: 4px solid #F5B800 !important;
        outline-offset: 2px !important;
        box-shadow: 0 0 0 6px rgba(245, 184, 0, 0.35) !important;
    }}
    /* Cabeçalhos coloridos dos agrupamentos do menu */
    .nav-hdr-comp {{
        background-color: #0F172A;
        color: #F5B800;
        border: 1.5px solid #F5B800;
        font-size: 11px;
        font-weight: 900;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        padding: 4px 8px;
        border-radius: 6px;
        text-align: center;
        margin-bottom: 5px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .nav-hdr-vc {{
        background-color: #1E3A8A;
        color: #FFFFFF;
        border: 1.5px solid #60A5FA;
        font-size: 11px;
        font-weight: 900;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        padding: 4px 8px;
        border-radius: 6px;
        text-align: center;
        margin-bottom: 5px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .nav-hdr-rp {{
        background-color: #7F1D1D;
        color: #FFFFFF;
        border: 1.5px solid #FCA5A5;
        font-size: 11px;
        font-weight: 900;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        padding: 4px 8px;
        border-radius: 6px;
        text-align: center;
        margin-bottom: 5px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .nav-hdr-ex {{
        background-color: #065F46;
        color: #FFFFFF;
        border: 1.5px solid #34D399;
        font-size: 11px;
        font-weight: 900;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        padding: 4px 8px;
        border-radius: 6px;
        text-align: center;
        margin-bottom: 5px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    /* Seletor real do Streamlit para botão INATIVO (secondary) */
    button[data-testid="stBaseButton-secondary"], .stButton button[kind="secondary"] {{
        background-color: {COR_CONTROLE_BG} !important;
        color: {COR_TEXTO_GERAL} !important;
        border: 1.5px solid {COR_CONTROLE_BORDA} !important;
        font-size: 13.5px !important;
        font-weight: 700 !important;
        min-height: 40px !important;
        padding: 4px 6px !important;
        border-radius: 6px !important;
        box-shadow: none !important;
    }}
    button[data-testid="stBaseButton-secondary"] p, .stButton button[kind="secondary"] p {{
        color: {COR_TEXTO_GERAL} !important;
        font-size: 13.5px !important;
        font-weight: 700 !important;
    }}
    button[data-testid="stBaseButton-secondary"]:hover:not(:disabled) {{
        background-color: {"#334155" if st.session_state["tema_escuro"] else "#E2E8F0"} !important;
        border-color: #030A26 !important;
    }}
    /* Seletor real do Streamlit para botão ATIVO (primary): destaque dourado forte */
    button[data-testid="stBaseButton-primary"], .stButton button[kind="primary"] {{
        background-color: #F5B800 !important;
        color: #030A26 !important;
        border: 2.5px solid #030A26 !important;
        box-shadow: 0 3px 10px rgba(245, 184, 0, 0.55) !important;
        font-size: 14px !important;
        font-weight: 900 !important;
        min-height: 40px !important;
        padding: 4px 6px !important;
        border-radius: 6px !important;
    }}
    button[data-testid="stBaseButton-primary"] p, button[data-testid="stBaseButton-primary"] span,
    .stButton button[kind="primary"] p, .stButton button[kind="primary"] span {{
        color: #030A26 !important;
        font-size: 14px !important;
        font-weight: 900 !important;
    }}
    button[data-testid="stBaseButton-primary"]:hover:not(:disabled) {{
        background-color: #FACC15 !important;
        color: #030A26 !important;
    }}
    .stButton button:disabled {{
        background-color: #1E293B !important;
        color: #94A3B8 !important;
        border-color: #475569 !important;
        opacity: 0.65 !important;
    }}
    .stButton button:disabled p {{
        color: #94A3B8 !important;
    }}
    input, select, [data-baseweb="select"] div, [data-baseweb="input"] input {{
        font-size: 16px !important;
    }}
    [data-baseweb="select"] > div {{
        background-color: #030A26 !important;
        color: #FFFFFF !important;
        border: 1.5px solid #475569 !important;
    }}
    [data-baseweb="select"] span, [data-baseweb="select"] div {{
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }}
    [data-baseweb="select"] svg {{
        fill: #F5B800 !important;
    }}
    ul[role="listbox"] {{
        background-color: #030A26 !important;
        border: 1.5px solid #F5B800 !important;
    }}
    ul[role="listbox"] li {{
        color: #FFFFFF !important;
        font-size: 16px !important;
        font-weight: 700 !important;
    }}
    ul[role="listbox"] li:hover, ul[role="listbox"] li[aria-selected="true"] {{
        background-color: #0A194E !important;
        color: #F5B800 !important;
    }}
    [data-baseweb="input"] > div {{
        background-color: #030A26 !important;
        border: 1.5px solid #475569 !important;
    }}
    [data-baseweb="input"] input {{
        color: #FFFFFF !important;
        font-weight: 700 !important;
    }}
    [data-baseweb="input"] input::placeholder {{
        color: #CBD5E1 !important;
    }}
    [data-testid="stDataFrame"] {{
        border: 2.5px solid #030A26;
        border-radius: 8px;
        background-color: #030A26;
        font-size: 17px !important;
    }}
    [data-testid="stDataFrame"] * {{
        font-size: 16px !important;
    }}
    .top-navbar {{
        background-color: #030A26;
        border: 1.5px solid #1E293B;
        padding: 8px 18px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 8px;
        flex-wrap: wrap;
        gap: 8px;
    }}
    .brand-title {{
        color: #F5B800;
        font-size: {FONT_TITULO};
        font-weight: 900;
        letter-spacing: 1.2px;
    }}
    .clock-info {{
        color: #FFFFFF;
        font-size: 18px;
        font-weight: 800;
    }}
    [data-testid="stHorizontalBlock"] {{
        align-items: stretch;
    }}
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > div {{
        height: 100%;
    }}
    .kpi-card {{
        border: 2px solid {COR_CARD_BORDA};
        border-radius: 10px;
        padding: 12px 12px;
        text-align: center;
        background-color: {COR_CARD_FUNDO};
        box-shadow: 0 3px 8px rgba(0,0,0,0.09);
        margin-bottom: 8px;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}
    .kpi-card-sup {{
        border: 2px solid {COR_CARD_BORDA};
        border-radius: 10px;
        padding: 14px 12px;
        text-align: center;
        background-color: {COR_CARD_FUNDO};
        box-shadow: 0 3px 8px rgba(0,0,0,0.09);
        min-height: 225px;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}
    .kpi-card-lab {{
        border: 2px solid {COR_CARD_BORDA};
        border-radius: 10px;
        padding: 7px 10px;
        text-align: center;
        background-color: {COR_CARD_FUNDO};
        box-shadow: 0 2px 6px rgba(0,0,0,0.08);
        margin-bottom: 6px;
    }}
    .kpi-title {{
        font-size: {"15px" if is_mobile else "17.5px"};
        font-weight: 900;
        color: {COR_TEXTO_SECUNDARIO};
        letter-spacing: 0.4px;
    }}
    .kpi-value {{
        font-size: {FONT_KPI};
        font-weight: 900;
        color: {COR_KPI_VALOR};
        line-height: 1.02;
        margin-top: 2px;
    }}
    .kpi-sub {{
        font-size: {"14.5px" if is_mobile else "16.5px"};
        color: {COR_TEXTO_SECUNDARIO};
        margin-top: 4px;
        font-weight: 700;
    }}
    /* Cards de Papéis, Responsabilidades e Frequência na Reunião (Página Compromisso) */
    .raci-person-card {{
        background-color: #030A26;
        border: 2px solid #1E293B;
        border-left: 7px solid #F5B800;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
        color: #FFFFFF;
        box-shadow: 0 3px 8px rgba(0,0,0,0.14);
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}
    .raci-person-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        border-bottom: 1.5px solid #1E293B;
        padding-bottom: 8px;
        margin-bottom: 8px;
        flex-wrap: wrap;
    }}
    .raci-person-name {{
        color: #F5B800;
        font-size: 20px;
        font-weight: 900;
        letter-spacing: 0.4px;
    }}
    .raci-freq-summary {{
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        align-items: center;
    }}
    .raci-pill-presenca {{
        background-color: #14532D;
        color: #4ADE80;
        border: 1.5px solid #22C55E;
        font-size: 14px;
        font-weight: 900;
        padding: 3px 10px;
        border-radius: 999px;
        white-space: nowrap;
    }}
    .raci-pill-ausencia {{
        background-color: #7F1D1D;
        color: #FCA5A5;
        border: 1.5px solid #EF4444;
        font-size: 14px;
        font-weight: 900;
        padding: 3px 10px;
        border-radius: 999px;
        white-space: nowrap;
    }}
    .raci-pill-pct {{
        background-color: #1E293B;
        color: #F5B800;
        border: 1.5px solid #F5B800;
        font-size: 14px;
        font-weight: 900;
        padding: 3px 10px;
        border-radius: 999px;
        white-space: nowrap;
    }}
    .raci-days-strip {{
        display: flex;
        flex-wrap: wrap;
        gap: 5px;
        margin-top: 10px;
        padding-top: 8px;
        border-top: 1px dashed #334155;
    }}
    .raci-day-x {{
        background-color: #14532D;
        color: #4ADE80;
        border: 1px solid #22C55E;
        border-radius: 5px;
        padding: 2px 7px;
        font-size: 13px;
        font-weight: 900;
    }}
    .raci-day-ast {{
        background-color: #7F1D1D;
        color: #FCA5A5;
        border: 1px solid #EF4444;
        border-radius: 5px;
        padding: 2px 7px;
        font-size: 13px;
        font-weight: 900;
    }}
    .raci-person-body {{
        color: #F8FAFC;
        font-size: 17px;
        line-height: 1.48;
        font-weight: 500;
    }}
    /* Cards do Mural Kaizen */
    .kaizen-card {{
        background-color: #030A26;
        border: 2px solid #1E293B;
        border-left: 7px solid #22C55E;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
        color: #FFFFFF;
        box-shadow: 0 3px 8px rgba(0,0,0,0.14);
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}
    .kaizen-title {{
        color: #F5B800;
        font-size: 19px;
        font-weight: 900;
        margin-bottom: 6px;
    }}
    .kaizen-body {{
        color: #F8FAFC;
        font-size: 16.5px;
        line-height: 1.45;
    }}
    .kaizen-footer {{
        margin-top: 10px;
        padding-top: 8px;
        border-top: 1px dashed #334155;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 6px;
        font-size: 14.5px;
        color: #CBD5E1;
    }}
    .inout-grid {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 6px;
        margin-top: 4px;
    }}
    .inout-pill-in {{
        background-color: rgba(2, 132, 199, 0.16);
        border: 1.5px solid #0284C7;
        border-radius: 7px;
        padding: 4px 6px;
        text-align: center;
    }}
    .inout-pill-out {{
        background-color: rgba(22, 163, 74, 0.16);
        border: 1.5px solid #16A34A;
        border-radius: 7px;
        padding: 4px 6px;
        text-align: center;
    }}
    .inout-lbl {{
        font-size: 12.5px;
        font-weight: 800;
        color: {COR_TEXTO_SECUNDARIO};
        text-transform: uppercase;
    }}
    .inout-num-in {{
        font-size: 24px;
        font-weight: 900;
        color: {"#38BDF8" if st.session_state["tema_escuro"] else "#0369A1"};
        line-height: 1.05;
    }}
    .inout-num-out {{
        font-size: 24px;
        font-weight: 900;
        color: {"#4ADE80" if st.session_state["tema_escuro"] else "#15803D"};
        line-height: 1.05;
    }}
    .custo-prog-track {{
        width: 100%;
        height: 14px;
        background-color: {"#334155" if st.session_state["tema_escuro"] else "#E2E8F0"};
        border-radius: 999px;
        overflow: hidden;
        margin-top: 10px;
        margin-bottom: 6px;
    }}
    .custo-prog-fill {{
        height: 100%;
        border-radius: 999px;
    }}
    .teste-badge-warn {{
        background-color: rgba(245, 184, 0, 0.22);
        border: 2px solid #F5B800;
        color: {"#FDE047" if st.session_state["tema_escuro"] else "#92400E"};
        border-radius: 8px;
        padding: 4px 8px;
        margin-top: 4px;
        font-size: 14.5px;
        font-weight: 800;
    }}
    .tmr-regiao-box {{
        margin-top: 6px;
        padding-top: 5px;
        border-top: 1.5px dashed {COR_CARD_BORDA};
        text-align: left;
    }}
    .tmr-regiao-item {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 15px;
        padding: 2px 4px;
        color: {COR_TEXTO_GERAL};
    }}
    .teste-badge-ok {{
        background-color: rgba(22, 163, 74, 0.16);
        border: 2px solid #16A34A;
        color: {"#4ADE80" if st.session_state["tema_escuro"] else "#15803D"};
        border-radius: 8px;
        padding: 4px 8px;
        margin-top: 4px;
        font-size: 14.5px;
        font-weight: 800;
    }}
    .teste-badge-alerta {{
        background-color: {COR_ATRASO_BG};
        border: 2px solid {COR_ATRASO_BORDA};
        color: {COR_ATRASO_TITULO};
        border-radius: 8px;
        padding: 4px 8px;
        margin-top: 4px;
        font-size: 14.5px;
        font-weight: 800;
    }}
    .comp-box {{
        background-color: {COR_CARD_FUNDO};
        border: 1.5px solid {COR_CARD_BORDA};
        border-left: 7px solid #030A26;
        border-radius: 8px;
        padding: 12px 16px;
        margin-bottom: 8px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.07);
        font-size: {"15.5px" if is_mobile else "18px"};
        line-height: 1.45;
        color: {COR_TEXTO_GERAL};
    }}
    .comp-box-gold {{
        border-left-color: #F5B800;
    }}
    .comp-box-red {{
        border-left-color: #DC2626;
    }}
    .comp-label {{
        font-weight: 900;
        color: {"#F5B800" if st.session_state["tema_escuro"] else "#030A26"};
        text-transform: uppercase;
        font-size: {"14.5px" if is_mobile else "17px"};
        letter-spacing: 0.5px;
        margin-bottom: 4px;
    }}
    .atraso-box {{
        background-color: {COR_ATRASO_BG};
        border: 2px solid {COR_ATRASO_BORDA};
        border-radius: 8px;
        padding: 6px 8px;
        margin-top: 4px;
        text-align: left;
    }}
    .atraso-header {{
        color: {COR_ATRASO_TITULO};
        font-weight: 900;
        font-size: 15.5px;
        text-align: center;
        margin-bottom: 3px;
    }}
    .atraso-item {{
        font-size: 14.5px;
        color: {COR_ATRASO_TEXTO};
        display: flex;
        justify-content: space-between;
        border-bottom: 1px dashed {COR_ATRASO_BORDA};
        padding: 2px 4px;
    }}
    .acao-alerta-vermelho {{
        background-color: #991B1B;
        color: #FFFFFF;
        border: 1.5px solid #FCA5A5;
        border-radius: 6px;
        padding: 5px 8px;
        margin-top: 4px;
        font-size: 14px;
        line-height: 1.3;
        text-align: left;
    }}
    .critico-box {{
        background-color: #000000;
        border: 2px solid #F5B800;
        border-radius: 8px;
        padding: 6px 8px;
        margin-top: 4px;
        text-align: left;
    }}
    .critico-header {{
        color: #F5B800;
        font-weight: 900;
        font-size: 15.5px;
        text-align: center;
        margin-bottom: 3px;
    }}
    .critico-item {{
        font-size: 14.5px;
        color: #FFFFFF;
        display: flex;
        justify-content: space-between;
        border-bottom: 1px dashed #334155;
        padding: 2px 4px;
    }}
    .acao-alerta-critico {{
        background-color: #000000;
        border: 1.5px solid #F5B800;
        border-left: 5px solid #F5B800;
        color: #FDE047;
        border-radius: 6px;
        padding: 5px 8px;
        margin-top: 4px;
        font-size: 14px;
        line-height: 1.3;
        text-align: left;
    }}
    .banner-acao-topo {{
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
    }}
    .pill-acao-vermelha {{
        background-color: #991B1B;
        color: #FFFFFF;
        border: 1.5px solid #FCA5A5;
        border-radius: 8px;
        padding: 6px 12px;
        font-size: 15.5px;
        font-weight: 800;
        line-height: 1.35;
    }}
    .pill-acao-preta {{
        background-color: #000000;
        color: #FDE047;
        border: 1.5px solid #F5B800;
        border-radius: 8px;
        padding: 6px 12px;
        font-size: 15.5px;
        font-weight: 800;
        line-height: 1.35;
    }}
    .matriz-wrapper {{
        width: 100%;
        overflow-x: auto;
        border: 2.5px solid #030A26;
        border-radius: 8px;
        box-shadow: 0 3px 8px rgba(0,0,0,0.16);
    }}
    .matriz-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: {"15.5px" if is_mobile else "18px"};
        background-color: #030A26;
        color: #FFFFFF;
    }}
    .matriz-table th {{
        background-color: #030A26;
        color: #F5B800;
        font-weight: 900;
        text-align: left;
        padding: 12px 12px;
        border-bottom: 2.5px solid #F5B800;
        border-right: 1px solid #1E293B;
        white-space: normal;
        word-wrap: break-word;
        vertical-align: bottom;
        font-size: {"15px" if is_mobile else "17.5px"};
    }}
    .matriz-table td {{
        padding: 11px 12px;
        border-bottom: 1px solid #1E293B;
        border-right: 1px solid #1E293B;
        vertical-align: middle;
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
        font-weight: 900;
        min-width: 160px;
    }}
    .matriz-col-desc {{
        color: #F8FAFC;
        min-width: 320px;
        white-space: normal !important;
    }}
    .sipoc-ativ-th {{
        background-color: #030A26 !important;
        color: #F5B800 !important;
        border-left: 3px solid #F5B800 !important;
        border-right: 3px solid #F5B800 !important;
    }}
    .sipoc-ativ-td {{
        background-color: #030A26 !important;
        color: #FFFFFF !important;
        font-weight: 800 !important;
        border-left: 3px solid #F5B800 !important;
        border-right: 3px solid #F5B800 !important;
    }}
    .matriz-badge-raci {{
        display: inline-block;
        background-color: #14532D;
        color: #4ADE80;
        border: 2px solid #22C55E;
        font-weight: 900;
        padding: 3px 10px;
        border-radius: 6px;
        text-align: center;
        font-size: 16px;
    }}
    .matriz-badge-asterisco {{
        display: inline-block;
        background-color: #7F1D1D;
        color: #FCA5A5;
        border: 2px solid #EF4444;
        font-weight: 900;
        padding: 3px 10px;
        border-radius: 6px;
        text-align: center;
        font-size: 16px;
    }}
    /* RADAR CARDS */
    .radar-col-card {{
        background-color: {COR_CARD_FUNDO};
        border: 2px solid {COR_CARD_BORDA};
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
        box-shadow: 0 3px 8px rgba(0,0,0,0.09);
        height: 100%;
    }}
    .radar-col-card-dark {{
        background-color: #030A26;
        border: 2.5px solid #F5B800;
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 10px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.18);
        height: 100%;
        color: #FFFFFF;
    }}
    .radar-scroll-list {{
        max-height: 310px;
        overflow-y: auto;
        padding-right: 4px;
    }}
    .radar-header-a3 {{
        background-color: #991B1B;
        color: #FFFFFF;
        font-weight: 900;
        font-size: 18.5px;
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .radar-header-3w {{
        background-color: #B45309;
        color: #FFFFFF;
        font-weight: 900;
        font-size: 18.5px;
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .radar-header-ok {{
        background-color: #14532D;
        color: #4ADE80;
        border: 2px solid #22C55E;
        font-weight: 900;
        font-size: 18.5px;
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .radar-header-acomp {{
        background-color: #030A26;
        color: #38BDF8;
        border: 2px solid #38BDF8;
        font-weight: 900;
        font-size: 18.5px;
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .radar-header-nota {{
        background-color: #030A26;
        color: #F5B800;
        border: 2px solid #F5B800;
        font-weight: 900;
        font-size: 19px;
        padding: 10px 14px;
        border-radius: 8px;
        margin-bottom: 10px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .radar-item {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 9px 12px;
        margin-bottom: 8px;
        border-radius: 8px;
        background-color: {"#0F172A" if st.session_state["tema_escuro"] else "#F1F5F9"};
        border-left: 6px solid #64748B;
        font-size: {"16px" if is_mobile else "17.5px"};
        font-weight: 600;
        line-height: 1.42;
        color: {COR_TEXTO_GERAL};
    }}
    .radar-item-dark {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 9px 12px;
        margin-bottom: 8px;
        border-radius: 8px;
        background-color: #0A153A;
        border-left: 6px solid #F5B800;
        font-size: {"16px" if is_mobile else "17.5px"};
        font-weight: 700;
        line-height: 1.42;
        color: #FFFFFF;
    }}
    .radar-item-a3 {{
        border-left-color: #DC2626;
    }}
    .radar-item-3w {{
        border-left-color: #D97706;
    }}
    .radar-item-ok {{
        border-left-color: #16A34A;
    }}
    .radar-item-acomp {{
        border-left-color: #0284C7;
    }}
    .nota-highlight {{
        background-color: #FEF08A;
        color: #030A26;
        font-weight: 900;
        padding: 2px 7px;
        border-radius: 5px;
        border: 1px solid #EAB308;
    }}
    .nota-meta-banner {{
        background-color: #030A26;
        color: #FFFFFF;
        border: 2px solid #F5B800;
        border-radius: 10px;
        padding: 12px 18px;
        margin-bottom: 12px;
        font-size: {"16px" if is_mobile else "18.5px"};
        line-height: 1.45;
    }}
    .radar-num {{
        font-weight: 900;
        color: {"#F5B800" if st.session_state["tema_escuro"] else "#030A26"};
        margin-right: 6px;
    }}
    .radar-pill-qtd {{
        font-weight: 900;
        font-size: 16px;
        padding: 4px 11px;
        border-radius: 999px;
        white-space: nowrap;
        background-color: #030A26;
        color: #F5B800;
    }}
    .radar-pill-doa {{
        font-weight: 900;
        font-size: 13.5px;
        padding: 2px 8px;
        border-radius: 5px;
        background-color: #991B1B;
        color: #FFFFFF;
        margin-right: 6px;
    }}
    .radar-pill-ndoa {{
        font-weight: 900;
        font-size: 13.5px;
        padding: 2px 8px;
        border-radius: 5px;
        background-color: #B45309;
        color: #FFFFFF;
        margin-right: 6px;
    }}
    .radar-pill-st {{
        font-weight: 800;
        font-size: 13px;
        padding: 2px 8px;
        border-radius: 5px;
        background-color: #1E293B;
        color: #F5B800;
        margin-left: 5px;
    }}
    .w3-badge-interno {{
        display: inline-block;
        background-color: #1E3A8A;
        color: #93C5FD;
        border: 1.5px solid #3B82F6;
        font-weight: 900;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 14px;
        white-space: nowrap;
    }}
    .w3-badge-externo {{
        display: inline-block;
        background-color: #581C87;
        color: #F3E8FF;
        border: 1.5px solid #C084FC;
        font-weight: 900;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 14px;
        white-space: nowrap;
    }}
    .radar-empty {{
        text-align: center;
        padding: 18px 10px;
        font-size: 17px;
        font-weight: 700;
        color: {COR_TEXTO_SECUNDARIO};
        opacity: 0.85;
    }}
    .page-indicator-box {{
        background-color: #030A26;
        color: #F5B800;
        border: 2px solid #F5B800;
        border-radius: 8px;
        padding: 10px 12px;
        text-align: center;
        font-size: 17px;
        font-weight: 900;
    }}
    .apont-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: {"16px" if is_mobile else "18.5px"};
        background-color: #030A26;
        color: #FFFFFF;
    }}
    .apont-table th {{
        background-color: #030A26;
        color: #F5B800;
        font-weight: 900;
        text-align: center;
        padding: 12px 9px;
        border-bottom: 2.5px solid #F5B800;
        border-right: 1px solid #1E293B;
        white-space: nowrap;
        font-size: {"15px" if is_mobile else "18px"};
    }}
    .apont-table td {{
        padding: 11px 10px;
        border-bottom: 1px solid #1E293B;
        border-right: 1px solid #1E293B;
        vertical-align: middle;
        line-height: 1.4;
    }}
    .apont-table tr:nth-child(even) td {{
        background-color: #0A153A;
    }}
    .apont-table tr:nth-child(odd) td {{
        background-color: #030A26;
    }}
    .apont-prog-wrap {{
        width: 110px;
        height: 13px;
        background-color: #1E293B;
        border-radius: 999px;
        overflow: hidden;
        margin: 0 auto;
        border: 1.5px solid #475569;
    }}
    .apont-prog-bar {{
        height: 100%;
        border-radius: 999px;
    }}
    .apont-badge-3w-aberto {{
        display: inline-block;
        background-color: #14532D;
        color: #4ADE80;
        border: 2px solid #22C55E;
        font-weight: 900;
        padding: 5px 12px;
        border-radius: 6px;
        font-size: 16px;
        white-space: nowrap;
    }}
    .apont-badge-3w {{
        display: inline-block;
        background-color: #D97706;
        color: #FFFFFF;
        border: 2px solid #FCD34D;
        font-weight: 900;
        padding: 5px 12px;
        border-radius: 6px;
        font-size: 16px;
        white-space: nowrap;
    }}
    .apont-badge-a3 {{
        display: inline-block;
        background-color: #DC2626;
        color: #FFFFFF;
        border: 2px solid #FCA5A5;
        font-weight: 900;
        padding: 5px 12px;
        border-radius: 6px;
        font-size: 16px;
        white-space: nowrap;
    }}
    .apont-badge-ok {{
        display: inline-block;
        background-color: #1E293B;
        color: #CBD5E1;
        border: 1.5px solid #475569;
        font-weight: 700;
        padding: 5px 12px;
        border-radius: 6px;
        font-size: 15.5px;
        white-space: nowrap;
    }}
    .w3-badge-conc {{
        display: inline-block;
        background-color: #14532D;
        color: #4ADE80;
        border: 2px solid #22C55E;
        font-weight: 900;
        padding: 5px 14px;
        border-radius: 999px;
        font-size: 16px;
        white-space: nowrap;
    }}
    .w3-badge-and {{
        display: inline-block;
        background-color: #78350F;
        color: #FDE047;
        border: 2px solid #F5B800;
        font-weight: 900;
        padding: 5px 14px;
        border-radius: 999px;
        font-size: 16px;
        white-space: nowrap;
    }}
    .w3-badge-atr {{
        display: inline-block;
        background-color: #7F1D1D;
        color: #FCA5A5;
        border: 2px solid #EF4444;
        font-weight: 900;
        padding: 5px 14px;
        border-radius: 999px;
        font-size: 16px;
        white-space: nowrap;
    }}
    .w3-area-pill {{
        display: inline-block;
        background-color: #1E293B;
        color: #F5B800;
        border: 1.5px solid #475569;
        font-weight: 800;
        padding: 5px 12px;
        border-radius: 6px;
        font-size: 16px;
        white-space: nowrap;
    }}
    .w3-table a, .aut-gmaps-link {{
        color: #38BDF8 !important;
        text-decoration: underline;
        font-weight: 800;
    }}
    </style>
""", unsafe_allow_html=True)

# ==========================================
# PLANILHAS CONECTADAS (BASE GD, BASE GD REV2 E A3)
# ==========================================
SHEET_ID = "1cVPTnNjHplHsHaXUTfLDWQuN6jVsEww8Jr7GMD9piA4"       # Base GD
SHEET_ID_REV2 = ""                                               # <-- COLOQUE AQUI O ID DA PLANILHA "Base GD rev2"
SHEET_ID_A3 = "1Tqxt0js4MXRJpcArj1yDTIgtefmmb_oQE2XJbdfsQh0"    # A3 Indicadores

NOMES_ABAS = {
    "OS": "3 - OS",
    "OS2": "OS2",
    "RECLAMACOES": "1 - RECLAMAÇÕES",
    "CUSTOS": "2 - CUSTOS",
    "APONTAMENTOS": "APONTAMENTOS",
    "W3": "3W",
    "W3_EXTERNO": "3W EXTERNO",
    "A3": "A3",
    "MURAL_KAIZEN": "MURAL KAIZEN",
    "MATRIZ": "MATRIZ DE RESPONSABILIDADE",
    "PEDIDOS_TESTE": "PEDIDOS PARA TESTE",
    "PECAS": "PEÇAS",
    "ASSUNTOS_GERAIS": "ASSUNTOS GERAIS",
    "CADEIA_AJUDA": "CADEIA DE AJUDA",
    "SIPOC": "SIPOC",
    "AUTORIZADAS": "AUTORIZADAS",
}

GIDS_ABAS = {
    "OS": "",
    "OS2": "",
    "RECLAMACOES": "",  # <-- COLOQUE AQUI O GID DA ABA 1 - RECLAMAÇÕES (EX: "123456789")
    "CUSTOS": "",
    "APONTAMENTOS": "",
    "W3": "",
    "W3_EXTERNO": "",
    "A3": "",
    "MURAL_KAIZEN": "",
    "MATRIZ": "",
    "PEDIDOS_TESTE": "",
    "PECAS": "",
    "ASSUNTOS_GERAIS": "",
    "CADEIA_AJUDA": "",
    "SIPOC": "",
    "AUTORIZADAS": "",
}

def _obter_sheet_id_para_chave(chave_aba):
    chaves_rev2 = {"ASSUNTOS_GERAIS", "W3_EXTERNO", "A3", "MURAL_KAIZEN", "CADEIA_AJUDA", "SIPOC", "AUTORIZADAS"}
    if chave_aba in chaves_rev2 and SHEET_ID_REV2.strip():
        return SHEET_ID_REV2.strip()
    return SHEET_ID

def processar_clique_grafico(evento, chart_key, filtro_key, extrair_valor_fn, curve_filtro=None, on_change_cb=None):
    """Controla cliques nos gráficos e sincroniza opcionalmente widgets vinculados."""
    if not evento:
        return
    pontos = evento.selection.points
    if curve_filtro is not None and pontos:
        pontos = [p for p in pontos if p.get("curve_number") == curve_filtro]

    if not pontos:
        return

    val_atual = str(extrair_valor_fn(pontos[0])).strip()
    if not val_atual:
        return

    last_key = f"_last_val_{chart_key}"
    if st.session_state.get(last_key) != val_atual:
        st.session_state[last_key] = val_atual
        novo_val = None if st.session_state[filtro_key] == val_atual else val_atual
        st.session_state[filtro_key] = novo_val
        if on_change_cb is not None:
            on_change_cb(novo_val)
        st.rerun()

def montar_url_sheets(sheet_id, nome_aba="", gid="", range_celulas=""):
    """Monta a URL de exportação do Google Sheets sem strings literais que gerem auto-links."""
    if gid:
        path = f"/spreadsheets/d/{sheet_id}/export"
        query = urllib.parse.urlencode({"format": "csv", "gid": gid})
    else:
        path = f"/spreadsheets/d/{sheet_id}/gviz/tq"
        params = {"tqx": "out:csv", "sheet": nome_aba}
        if range_celulas:
            params["range"] = range_celulas
        query = urllib.parse.urlencode(params)
    return urllib.parse.urlunparse(("https", "docs.google.com", path, "", query, ""))

def normalizar_texto_sem_acento(texto):
    if pd.isna(texto):
        return ""
    nfkd = unicodedata.normalize("NFKD", str(texto).strip().upper())
    return "".join([c for c in nfkd if not unicodedata.combining(c)])

def normalizar_chave_comparacao(texto):
    base = normalizar_texto_sem_acento(texto)
    base = re.sub(r"[^A-Z0-9\s]", " ", base)
    return re.sub(r"\s+", " ", base).strip()

def existe_na_base_3w(descricao_apont, lista_problemas_3w_norm):
    desc_norm = normalizar_chave_comparacao(descricao_apont)
    if not desc_norm:
        return False
    for prob_norm in lista_problemas_3w_norm:
        if not prob_norm:
            continue
        if desc_norm == prob_norm:
            return True
        if len(desc_norm) >= 12 and (desc_norm in prob_norm or prob_norm in desc_norm):
            return True
        if SequenceMatcher(None, desc_norm, prob_norm).ratio() >= 0.85:
            return True
    return False

def limpar_celula_texto(valor):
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

def formatar_texto_com_links_html(texto):
    seguro = html.escape(limpar_celula_texto(texto)).replace("\n", "<br>")
    return re.sub(
        r"(https?://[^\s<]+)",
        r'<a href="\1" target="_blank" rel="noopener noreferrer">🔗 Abrir documento/link</a>',
        seguro
    )

@st.cache_data(ttl=180)
def carregar_aba(chave_aba, sheet_id_override=None, header_row=0, permitir_vazia=False):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    alvo_id = sheet_id_override if sheet_id_override else _obter_sheet_id_para_chave(chave_aba)
    gid = GIDS_ABAS.get(chave_aba, "").strip()
    nome_real = NOMES_ABAS.get(chave_aba, chave_aba).strip()
    url = montar_url_sheets(alvo_id, nome_aba=nome_real, gid=gid)

    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=15) as response:
        conteudo = response.read().decode("utf-8", errors="replace")

    if conteudo.strip().startswith("<!DOCTYPE html") or "<html" in conteudo[:200].lower():
        raise ValueError("O Google Sheets pediu login. Verifique se a planilha está como 'Qualquer pessoa com o link'.")

    if not conteudo.strip():
        if permitir_vazia:
            return pd.DataFrame()
        raise ValueError(f"A aba '{nome_real}' retornou vazia.")

    df = pd.read_csv(io.StringIO(conteudo), header=header_row)
    if header_row is not None:
        df.columns = df.columns.astype(str).str.strip()
        df = df.loc[:, ~df.columns.duplicated()].copy()
    return df

@st.cache_data(ttl=180)
def extrair_imagens_aba_xlsx(sheet_id_alvo, nome_aba_alvo):
    """Extrai imagens embutidas (drawings) de uma aba específica do Google Sheets exportado em XLSX."""
    imagens_bytes = []
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        path = f"/spreadsheets/d/{sheet_id_alvo}/export"
        url_xlsx = urllib.parse.urlunparse(("https", "docs.google.com", path, "", "format=xlsx", ""))
        req = urllib.request.Request(url_xlsx, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=20) as response:
            xlsx_bytes = response.read()

        with zipfile.ZipFile(io.BytesIO(xlsx_bytes), "r") as zf:
            ns = {
                "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
                "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
            }
            wb_xml = ET.fromstring(zf.read("xl/workbook.xml"))
            wb_rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
            rid_to_target = {rel.attrib["Id"]: rel.attrib["Target"] for rel in wb_rels}

            target_sheet = None
            alvo_norm = normalizar_texto_sem_acento(nome_aba_alvo)
            for sh in wb_xml.findall(".//m:sheets/m:sheet", ns):
                if normalizar_texto_sem_acento(sh.attrib.get("name", "")) == alvo_norm:
                    rid = sh.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                    target_sheet = rid_to_target.get(rid)
                    break

            if target_sheet:
                if not target_sheet.startswith("xl/"):
                    target_sheet = f"xl/{target_sheet.lstrip('/')}"
                sh_xml = ET.fromstring(zf.read(target_sheet))
                sh_rels_path = target_sheet.replace("xl/worksheets/", "xl/worksheets/_rels/") + ".rels"

                if sh_rels_path in zf.namelist():
                    sh_rels_xml = ET.fromstring(zf.read(sh_rels_path))
                    rid_to_draw = {rel.attrib["Id"]: rel.attrib["Target"] for rel in sh_rels_xml}

                    for dr in sh_xml.findall(".//m:drawing", ns):
                        dr_rid = dr.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                        dr_target = rid_to_draw.get(dr_rid)
                        if dr_target:
                            dr_path = "xl/" + dr_target.replace("../", "").lstrip("/")
                            dr_rels_path = dr_path.replace("xl/drawings/", "xl/drawings/_rels/") + ".rels"
                            if dr_rels_path in zf.namelist():
                                dr_rels_xml = ET.fromstring(zf.read(dr_rels_path))
                                for rel in dr_rels_xml:
                                    img_target = rel.attrib.get("Target", "")
                                    if "media/" in img_target:
                                        img_path = "xl/" + img_target.replace("../", "").lstrip("/")
                                        if img_path in zf.namelist():
                                            imagens_bytes.append(zf.read(img_path))

            if not imagens_bytes:
                midias = [n for n in zf.namelist() if n.startswith("xl/media/")]
                if len(midias) == 1:
                    imagens_bytes.append(zf.read(midias[0]))
    except Exception:
        pass
    return imagens_bytes

def _classificar_rgb_para_gatilho(r, g, b):
    if r > 220 and g > 220 and b > 220:
        return ""
    if b > 80 and r < 80:
        return ""
    if r >= 170 and g <= 75 and b <= 75:
        return "A3"
    if r >= 180 and 75 < g <= 215 and b <= 95:
        return "3W"
    return ""

@st.cache_data(ttl=180)
def _ler_mapa_cores_xlsx(aba_alvo_nome):
    mapa_cores = {}
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

        path = f"/spreadsheets/d/{SHEET_ID}/export"
        url_xlsx = urllib.parse.urlunparse(("https", "docs.google.com", path, "", "format=xlsx", ""))
        req = urllib.request.Request(url_xlsx, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, context=ctx, timeout=15) as response:
            xlsx_bytes = response.read()

        with zipfile.ZipFile(io.BytesIO(xlsx_bytes), "r") as zf:
            styles_xml = ET.fromstring(zf.read("xl/styles.xml"))
            ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}

            fills_rgb = []
            for fill in styles_xml.findall(".//m:fills/m:fill", ns):
                pat = fill.find("m:patternFill", ns)
                tipo_cor = ""
                if pat is not None and pat.attrib.get("patternType") not in (None, "none"):
                    fg = pat.find("m:fgColor", ns)
                    if fg is not None and "rgb" in fg.attrib:
                        argb = fg.attrib["rgb"]
                        hx = argb[-6:]
                        if len(hx) == 6:
                            r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
                            tipo_cor = _classificar_rgb_para_gatilho(r, g, b)
                fills_rgb.append(tipo_cor)

            xf_para_tipo = []
            for xf in styles_xml.findall(".//m:cellXfs/m:xf", ns):
                fill_id = int(xf.attrib.get("fillId", "0"))
                tipo = fills_rgb[fill_id] if fill_id < len(fills_rgb) else ""
                xf_para_tipo.append(tipo)

            wb_xml = ET.fromstring(zf.read("xl/workbook.xml"))
            rels_xml = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
            rid_to_target = {}
            for rel in rels_xml:
                rid_to_target[rel.attrib["Id"]] = rel.attrib["Target"]

            target_sheet = None
            alvo_norm = normalizar_texto_sem_acento(aba_alvo_nome)
            for sh in wb_xml.findall(".//m:sheets/m:sheet", ns):
                if normalizar_texto_sem_acento(sh.attrib.get("name", "")) == alvo_norm:
                    rid = sh.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                    target_sheet = rid_to_target.get(rid)
                    break

            if target_sheet:
                if not target_sheet.startswith("xl/"):
                    target_sheet = f"xl/{target_sheet.lstrip('/')}"
                sh_xml = ET.fromstring(zf.read(target_sheet))
                for c_el in sh_xml.findall(".//m:sheetData/m:row/m:c", ns):
                    ref = c_el.attrib.get("r", "")
                    s_idx = int(c_el.attrib.get("s", "0"))
                    tipo_c = xf_para_tipo[s_idx] if s_idx < len(xf_para_tipo) else ""
                    if ref and tipo_c:
                        mapa_cores[ref] = tipo_c
    except Exception:
        pass
    return mapa_cores

def _indice_para_col_excel(idx_zero):
    resultado = ""
    n = idx_zero + 1
    while n > 0:
        n, rem = divmod(n - 1, 26)
        resultado = chr(65 + rem) + resultado
    return resultado

@st.cache_data(ttl=180)
def carregar_apontamentos_com_cores():
    df_ap_raw = carregar_aba("APONTAMENTOS")
    mapa_cores = _ler_mapa_cores_xlsx(NOMES_ABAS["APONTAMENTOS"])

    lista_problemas_3w_norm = []
    for ch_3w in ["W3", "W3_EXTERNO"]:
        try:
            df_3w_ref = carregar_aba(ch_3w)
            col_prob_3w = encontrar_coluna(df_3w_ref, ["PROBLEMA", "Problema"])
            if col_prob_3w:
                lista_problemas_3w_norm.extend([
                    normalizar_chave_comparacao(p)
                    for p in df_3w_ref[col_prob_3w].dropna().tolist()
                    if str(p).strip() != ""
                ])
        except Exception:
            pass

    colunas = list(df_ap_raw.columns)
    col_item = colunas[0]
    col_desc = colunas[1]

    cols_dias = []
    for idx_c, c_nome in enumerate(colunas):
        if idx_c < 2:
            continue
        lbl = limpar_celula_texto(c_nome)
        if lbl.isdigit():
            cols_dias.append((idx_c, c_nome, lbl))

    nomes_dias = [c[2] for c in cols_dias]
    registros = []

    for row_idx, row in df_ap_raw.iterrows():
        item_txt = limpar_celula_texto(row[col_item])
        desc_txt = limpar_celula_texto(row[col_desc])

        if not item_txt.isdigit() or not desc_txt:
            continue

        excel_row_num = row_idx + 2
        marcacoes = []
        tem_cor_3w = False
        tem_cor_a3 = False
        qtd_x = 0

        for idx_c, c_orig, _ in cols_dias:
            v_str = limpar_celula_texto(row[c_orig])
            eh_x = v_str.upper() == "X"
            coord_excel = f"{_indice_para_col_excel(idx_c)}{excel_row_num}"
            tipo_cor = mapa_cores.get(coord_excel, "")

            if eh_x:
                qtd_x += 1
            if tipo_cor == "3W":
                tem_cor_3w = True
            elif tipo_cor == "A3":
                tem_cor_a3 = True

            marcacoes.append((eh_x, tipo_cor))

        tem_na_aba_3w = existe_na_base_3w(desc_txt, lista_problemas_3w_norm)

        if tem_cor_a3 or qtd_x >= 10:
            gatilho = "A3"
            status_acao = "A3 de resolução de problemas"
            prioridade = 1
        elif tem_cor_3w or qtd_x >= 5:
            gatilho = "3W"
            if tem_na_aba_3w:
                status_acao = "3W ABERTO"
                prioridade = 3
            else:
                status_acao = "Abrir 3W"
                prioridade = 2
        else:
            gatilho = "Monitoramento"
            status_acao = "em acompanhamento"
            prioridade = 4

        registros.append({
            "Item": int(item_txt),
            "Descrição": desc_txt,
            "Qtd": qtd_x,
            "Gatilho": gatilho,
            "StatusAcao": status_acao,
            "Prioridade": prioridade,
            "Tem3W": tem_na_aba_3w,
            "Marcacoes": marcacoes,
        })

    return registros, nomes_dias

@st.cache_data(ttl=180)
def carregar_matriz_responsabilidade():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    url = montar_url_sheets(SHEET_ID, nome_aba=NOMES_ABAS["MATRIZ"])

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

def renderizar_papeis_e_frequencia_cards(df_matriz):
    """Interpreta colunas numeradas (1..31) como dias do mês atual: 'X' = Presença e '*' = Ausência."""
    colunas = list(df_matriz.columns)
    if len(colunas) == 0:
        return

    idx_papel = 0
    idx_desc = None
    for idx, col in enumerate(colunas):
        c_norm = normalizar_texto_sem_acento(col)
        if any(k in c_norm for k in ["RESPONSABILIDADE", "DESCRI", "ATIVIDADE", "ATRIBUI", "FUNCAO"]):
            idx_desc = idx
            break
    if idx_desc is None and len(colunas) > 1:
        comprimentos = [df_matriz.iloc[:, i].astype(str).str.len().mean() for i in range(len(colunas))]
        idx_desc = int(np.argmax(comprimentos))

    idxs_dias = []
    for i, c in enumerate(colunas):
        if i in (idx_papel, idx_desc):
            continue
        lbl = limpar_celula_texto(c)
        if lbl.isdigit():
            idxs_dias.append((i, int(lbl)))
    idxs_dias.sort(key=lambda x: x[1])

    mes_ano_atual = datetime.now().strftime("%m/%Y")
    cards_html = []

    for _, row in df_matriz.iterrows():
        papel_txt = limpar_celula_texto(row.iloc[idx_papel])
        desc_txt = limpar_celula_texto(row.iloc[idx_desc]) if idx_desc is not None else ""
        if not papel_txt and not desc_txt:
            continue

        presencas = 0
        ausencias = 0
        badges_dias = []

        for col_i, dia_num in idxs_dias:
            val_cel = limpar_celula_texto(row.iloc[col_i]).upper()
            if val_cel == "X":
                presencas += 1
                badges_dias.append(f'<span class="raci-day-x" title="Dia {dia_num:02d}/{mes_ano_atual}: Presente">D{dia_num:02d}: X</span>')
            elif val_cel == "*":
                ausencias += 1
                badges_dias.append(f'<span class="raci-day-ast" title="Dia {dia_num:02d}/{mes_ano_atual}: Ausente">D{dia_num:02d}: *</span>')

        total_reunioes = presencas + ausencias
        pct_freq = (presencas / total_reunioes * 100.0) if total_reunioes > 0 else 0.0

        resumo_freq_html = (
            f'<div class="raci-freq-summary">'
            f'<span class="raci-pill-presenca">✅ Presenças (X): {presencas}</span>'
            f'<span class="raci-pill-ausencia">❌ Ausências (*): {ausencias}</span>'
            f'<span class="raci-pill-pct">📊 {pct_freq:.0f}% ({mes_ano_atual})</span>'
            f'</div>'
            if total_reunioes > 0 else ""
        )

        strip_dias_html = f'<div class="raci-days-strip">{"".join(badges_dias)}</div>' if badges_dias else ""
        desc_formatada = html.escape(desc_txt).replace("\n", "<br>")

        cards_html.append(
            f'<div class="raci-person-card">'
            f'<div>'
            f'<div class="raci-person-header">'
            f'<div class="raci-person-name">👤 {html.escape(papel_txt)}</div>'
            f'{resumo_freq_html}'
            f'</div>'
            f'<div class="raci-person-body">{desc_formatada}</div>'
            f'</div>'
            f'{strip_dias_html}'
            f'</div>'
        )

    for i in range(0, len(cards_html), 2):
        cols_r = st.columns(2) if not is_mobile else [st.container(), st.container()]
        for j in range(2):
            if i + j < len(cards_html):
                with cols_r[j]:
                    st.markdown(cards_html[i + j], unsafe_allow_html=True)

def renderizar_matriz_html(df_matriz, destacar_col_atividades=False):
    colunas = list(df_matriz.columns)
    idx_desc = None
    idx_ativ = None
    for idx, col in enumerate(colunas):
        c_low = normalizar_texto_sem_acento(col)
        if any(k in c_low for k in ["ATIVIDADE", "ATIVIDADES"]):
            idx_ativ = idx
        if any(k in c_low for k in ["RESPONSABILIDADE", "DESCRI", "ATIVIDADE", "ATRIBUI", "FUNCAO"]):
            if idx_desc is None:
                idx_desc = idx
    if idx_desc is None and len(colunas) > 1:
        comprimentos = [df_matriz.iloc[:, i].astype(str).str.len().mean() for i in range(len(colunas))]
        idx_desc = int(np.argmax(comprimentos))

    ths_list = []
    for idx, c in enumerate(colunas):
        cls_th = ' class="sipoc-ativ-th"' if (destacar_col_atividades and idx == idx_ativ) else ""
        ths_list.append(f'<th{cls_th}>{html.escape(limpar_celula_texto(c))}</th>')
    ths = "".join(ths_list)

    linhas_html = []
    for _, row in df_matriz.iterrows():
        tds = []
        for idx in range(len(colunas)):
            texto_bruto = limpar_celula_texto(row.iloc[idx])
            texto_seguro = html.escape(texto_bruto).replace("\n", "<br>")
            if destacar_col_atividades and idx == idx_ativ:
                tds.append(f'<td class="sipoc-ativ-td">{texto_seguro}</td>')
            elif texto_bruto == "*" or ("*" in texto_bruto and len(texto_bruto) <= 3):
                tds.append(f'<td style="text-align:center;" title="Ausência"><span class="matriz-badge-asterisco">{texto_seguro}</span></td>')
            elif idx == 0:
                tds.append(f'<td class="matriz-col-papel">{texto_seguro}</td>')
            elif idx == idx_desc:
                tds.append(f'<td class="matriz-col-desc">{texto_seguro}</td>')
            elif texto_bruto.upper() in ["R", "A", "C", "I", "X", "RESPONSÁVEL", "APROVADOR"]:
                tds.append(f'<td style="text-align:center;" title="Presença"><span class="matriz-badge-raci">{texto_seguro}</span></td>')
            else:
                tds.append(f"<td>{texto_seguro}</td>")
        linhas_html.append(f"<tr>{''.join(tds)}</tr>")

    tabela_html = (
        f'<div class="matriz-wrapper" tabindex="0">'
        f'<table class="matriz-table">'
        f'<thead><tr>{ths}</tr></thead>'
        f'<tbody>{"".join(linhas_html)}</tbody>'
        f'</table></div>'
    )
    st.markdown(tabela_html, unsafe_allow_html=True)

def converter_numero_pt(valor):
    if pd.isna(valor):
        return None
    if isinstance(valor, (int, float, np.integer, np.floating)):
        return float(valor)
    texto = str(valor).strip()
    if not texto or texto.lower() in ["nan", "none", "-", ""]:
        return None
    texto_limpo = re.sub(r"[^\d,.\-]", "", texto)
    if not texto_limpo:
        return None
    if "," in texto_limpo and "." in texto_limpo:
        if texto_limpo.rfind(",") > texto_limpo.rfind("."):
            texto_limpo = texto_limpo.replace(".", "").replace(",", ".")
        else:
            texto_limpo = texto_limpo.replace(",", "")
    elif "," in texto_limpo:
        texto_limpo = texto_limpo.replace(",", ".")
    try:
        return float(texto_limpo)
    except ValueError:
        return None

def formatar_moeda_br(valor):
    if valor is None or pd.isna(valor):
        return "-"
    sinal = "-" if valor < 0 else ""
    v_abs = abs(float(valor))
    texto_en = f"{v_abs:,.2f}"
    texto_br = texto_en.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{sinal}R$ {texto_br}"

@st.cache_data(ttl=180)
def carregar_indicadores_a3():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    url = montar_url_sheets(SHEET_ID_A3, nome_aba="INDICADORES", range_celulas="A1:E45")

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
    cols_norm = {normalizar_texto_sem_acento(c): c for c in df.columns}
    for cand in candidatos:
        cand_norm = normalizar_texto_sem_acento(cand)
        if cand_norm in cols_norm:
            return cols_norm[cand_norm]
    for cand in candidatos:
        cand_norm = normalizar_texto_sem_acento(cand)
        for c_norm, c_orig in cols_norm.items():
            if cand_norm in c_norm:
                return c_orig
    return None

def converter_data_pt(valor):
    if pd.isna(valor):
        return pd.NaT
    texto = str(valor).strip().lower()
    if not texto or texto in ["nan", "none", "-", "nat", ""]:
        return pd.NaT

    parte_data = texto.split()[0] if re.match(r"^\d{1,4}[/\-]\d{1,2}[/\-]\d{2,4}", texto) else texto

    for fmt in ("%d/%m/%Y", "%d/%m/%y", "%d-%m-%Y", "%d-%m-%y", "%Y-%m-%d", "%Y/%m/%d"):
        try:
            return pd.to_datetime(parte_data, format=fmt)
        except ValueError:
            pass

    meses = {
        "jan": "01", "fev": "02", "mar": "03", "abr": "04",
        "mai": "05", "jun": "06", "jul": "07", "ago": "08",
        "set": "09", "out": "10", "nov": "11", "dez": "12"
    }
    match_mes = re.search(r"(\d{1,2})[/\-\s]+(?:de\s+)?([a-z]{3})\.?(?:\s+de)?[/\-\s]+(\d{2,4})", texto)
    if match_mes:
        dia, mes_str, ano = match_mes.groups()
        mes_num = meses.get(mes_str)
        if mes_num:
            ano_full = f"20{ano}" if len(ano) == 2 else ano
            return pd.to_datetime(f"{int(dia):02d}/{mes_num}/{ano_full}", format="%d/%m/%Y", errors="coerce")

    return pd.to_datetime(texto, dayfirst=True, errors="coerce")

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

def contar_dias_uteis_entre(dt_inicio, dt_fim):
    if pd.isna(dt_inicio) or pd.isna(dt_fim):
        return np.nan
    d_ini = np.datetime64(dt_inicio.date(), 'D')
    d_fim = np.datetime64(dt_fim.date(), 'D')
    if d_ini > d_fim:
        return 0
    return int(np.busday_count(d_ini, d_fim))

ESTADOS_BR_MAP = {
    "AC": ("AC", "Norte", -9.0238, -70.8120),
    "ACRE": ("AC", "Norte", -9.0238, -70.8120),
    "AL": ("AL", "Nordeste", -9.5713, -36.7820),
    "ALAGOAS": ("AL", "Nordeste", -9.5713, -36.7820),
    "AM": ("AM", "Norte", -3.4168, -65.8561),
    "AMAZONAS": ("AM", "Norte", -3.4168, -65.8561),
    "AP": ("AP", "Norte", 1.4102, -51.7700),
    "AMAPA": ("AP", "Norte", 1.4102, -51.7700),
    "BA": ("BA", "Nordeste", -12.5797, -41.7007),
    "BAHIA": ("BA", "Nordeste", -12.5797, -41.7007),
    "CE": ("CE", "Nordeste", -5.4984, -39.3206),
    "CEARA": ("CE", "Nordeste", -5.4984, -39.3206),
    "DF": ("DF", "Centro-Oeste", -15.7998, -47.8645),
    "DISTRITO FEDERAL": ("DF", "Centro-Oeste", -15.7998, -47.8645),
    "ES": ("ES", "Sudeste", -19.1834, -40.3089),
    "ESPIRITO SANTO": ("ES", "Sudeste", -19.1834, -40.3089),
    "GO": ("GO", "Centro-Oeste", -15.8270, -49.8362),
    "GOIAS": ("GO", "Centro-Oeste", -15.8270, -49.8362),
    "MA": ("MA", "Nordeste", -4.9609, -45.2744),
    "MARANHAO": ("MA", "Nordeste", -4.9609, -45.2744),
    "MG": ("MG", "Sudeste", -18.5122, -44.5550),
    "MINAS GERAIS": ("MG", "Sudeste", -18.5122, -44.5550),
    "MS": ("MS", "Centro-Oeste", -20.7722, -54.7852),
    "MATO GROSSO DO SUL": ("MS", "Centro-Oeste", -20.7722, -54.7852),
    "MT": ("MT", "Centro-Oeste", -12.6819, -56.9211),
    "MATO GROSSO": ("MT", "Centro-Oeste", -12.6819, -56.9211),
    "PA": ("PA", "Norte", -3.4168, -52.2166),
    "PARA": ("PA", "Norte", -3.4168, -52.2166),
    "PB": ("PB", "Nordeste", -7.2400, -36.7820),
    "PARAIBA": ("PB", "Nordeste", -7.2400, -36.7820),
    "PE": ("PE", "Nordeste", -8.8137, -36.9541),
    "PERNAMBUCO": ("PE", "Nordeste", -8.8137, -36.9541),
    "PI": ("PI", "Nordeste", -7.7183, -42.7289),
    "PIAUI": ("PI", "Nordeste", -7.7183, -42.7289),
    "PR": ("PR", "Sul", -24.8932, -51.5548),
    "PARANA": ("PR", "Sul", -24.8932, -51.5548),
    "RJ": ("RJ", "Sudeste", -22.9068, -43.1729),
    "RIO DE JANEIRO": ("RJ", "Sudeste", -22.9068, -43.1729),
    "RN": ("RN", "Nordeste", -5.4026, -36.9541),
    "RIO GRANDE DO NORTE": ("RN", "Nordeste", -5.4026, -36.9541),
    "RO": ("RO", "Norte", -10.8300, -63.3400),
    "RONDONIA": ("RO", "Norte", -10.8300, -63.3400),
    "RR": ("RR", "Norte", 2.7376, -62.0751),
    "RORAIMA": ("RR", "Norte", 2.7376, -62.0751),
    "RS": ("RS", "Sul", -30.0346, -51.2177),
    "RIO GRANDE DO SUL": ("RS", "Sul", -30.0346, -51.2177),
    "SC": ("SC", "Sul", -27.2423, -50.2189),
    "SANTA CATARINA": ("SC", "Sul", -27.2423, -50.2189),
    "SE": ("SE", "Nordeste", -10.5741, -37.3857),
    "SERGIPE": ("SE", "Nordeste", -10.5741, -37.3857),
    "SP": ("SP", "Sudeste", -22.1965, -48.7972),
    "SAO PAULO": ("SP", "Sudeste", -22.1965, -48.7972),
    "TO": ("TO", "Norte", -10.1753, -48.2982),
    "TOCANTINS": ("TO", "Norte", -10.1753, -48.2982),
}

SIGLAS_UF_OFICIAIS = {v[0]: v for v in ESTADOS_BR_MAP.values()}

def extrair_uf_oficial(val_uf, val_endereco="", val_nome="", val_cidade=""):
    """Normaliza e corrige abreviações de UF a partir da coluna UF, endereço, cidade ou nome."""
    for fonte in [val_uf, val_endereco, val_cidade, val_nome]:
        txt = normalizar_texto_sem_acento(fonte)
        if not txt:
            continue
        if txt in ESTADOS_BR_MAP:
            return ESTADOS_BR_MAP[txt][0]
        for nome_ext in sorted(ESTADOS_BR_MAP.keys(), key=len, reverse=True):
            if len(nome_ext) > 2 and re.search(rf"\b{re.escape(nome_ext)}\b", txt):
                return ESTADOS_BR_MAP[nome_ext][0]
        tokens = re.findall(r"\b([A-Z]{2})\b", txt)
        for tok in reversed(tokens):
            if tok in SIGLAS_UF_OFICIAIS:
                return tok
    return ""

def _parsear_endereco_br(endereco_raw, cidade_raw, uf_raw, cep_raw=""):
    """Extrai rua/número, CEP de 8 dígitos e cidade limpa de strings como 'Carlos de Laet, 3312 - Boqueirão - 81650040 - Curitiba/PR'."""
    end_txt = limpar_celula_texto(endereco_raw)
    cid_txt = limpar_celula_texto(cidade_raw)
    uf_txt = limpar_celula_texto(uf_raw)
    cep_txt = re.sub(r"\D", "", limpar_celula_texto(cep_raw))

    if not cep_txt:
        m_cep = re.search(r"\b(\d{5})[\-\.]?(\d{3})\b", end_txt)
        if m_cep:
            cep_txt = m_cep.group(1) + m_cep.group(2)

    cep_fmt = f"{cep_txt[:5]}-{cep_txt[5:]}" if len(cep_txt) == 8 else ""

    partes = [p.strip() for p in re.split(r"\s+\-\s+", end_txt) if p.strip()]
    rua_num = partes[0] if partes else end_txt
    rua_num = re.sub(
        r"\b(sala|sl|loja|lj|andar|bloco|bl|galp[aã]o|fundos|sobreloja|cj|conj|box|lote|quadra|qd|lt|apto|ap)\b.*$",
        "", rua_num, flags=re.IGNORECASE
    ).strip(" ,.-")

    cid_limpa = re.sub(r"\s*/\s*[A-Za-z]{2}$", "", cid_txt).strip()
    return rua_num, cep_fmt, cid_limpa, uf_txt

@st.cache_data(ttl=86400)
def geocodificar_endereco_br(endereco, cidade, uf, cep=""):
    """Geocodifica a localização real via BrasilAPI (CEP) + Nominatim estruturado + Photon (Komoot)."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    rua_num, cep_fmt, cid_limpa, uf_limpa = _parsear_endereco_br(endereco, cidade, uf, cep)
    cep_digitos = re.sub(r"\D", "", cep_fmt)

    # 1. BrasilAPI v2 pelo CEP (retorna coordenadas oficiais brasileiras quando disponíveis)
    if len(cep_digitos) == 8:
        try:
            url_bapi = f"https://brasilapi.com.br/api/cep/v2/{cep_digitos}"
            req_b = urllib.request.Request(url_bapi, headers={"User-Agent": "GD-Servicos-Mapa/4.0"})
            with urllib.request.urlopen(req_b, context=ctx, timeout=5) as resp_b:
                d_b = json.loads(resp_b.read().decode("utf-8"))
                coords = d_b.get("location", {}).get("coordinates", {})
                lat_b = coords.get("latitude")
                lon_b = coords.get("longitude")
                if lat_b and lon_b:
                    return float(lat_b), float(lon_b), True
                if not rua_num and d_b.get("street"):
                    rua_num = d_b.get("street")
        except Exception:
            pass

    # 2. Nominatim estruturado (Rua+Número -> CEP -> Cidade/UF)
    tentativas = []
    if rua_num and cid_limpa and uf_limpa:
        p1 = {"street": rua_num, "city": cid_limpa, "state": uf_limpa, "country": "Brazil", "format": "json", "limit": 1}
        if cep_fmt:
            p1["postalcode"] = cep_fmt
        tentativas.append((urllib.parse.urlencode(p1), True))

        p2 = {"q": f"{rua_num}, {cid_limpa}, {uf_limpa}, Brasil", "format": "json", "limit": 1, "countrycodes": "br"}
        tentativas.append((urllib.parse.urlencode(p2), True))

    if cep_fmt:
        p3 = {"postalcode": cep_fmt, "country": "Brazil", "format": "json", "limit": 1}
        tentativas.append((urllib.parse.urlencode(p3), True))

    for query_str, eh_exato in tentativas:
        try:
            url = f"https://nominatim.openstreetmap.org/search?{query_str}"
            req = urllib.request.Request(url, headers={"User-Agent": "GD-Servicos-Mapa/4.0"})
            with urllib.request.urlopen(req, context=ctx, timeout=5) as resp:
                dados = json.loads(resp.read().decode("utf-8"))
                if dados:
                    return float(dados[0]["lat"]), float(dados[0]["lon"]), eh_exato
        except Exception:
            continue

    # 3. Photon (Komoot / OpenStreetMap) para ruas brasileiras sem prefixo "Rua/Av"
    if rua_num and cid_limpa:
        try:
            q_ph = urllib.parse.urlencode({"q": f"{rua_num}, {cid_limpa}, {uf_limpa}", "limit": 1})
            url_ph = f"https://photon.komoot.io/api/?{q_ph}"
            req_p = urllib.request.Request(url_ph, headers={"User-Agent": "GD-Servicos-Mapa/4.0"})
            with urllib.request.urlopen(req_p, context=ctx, timeout=5) as resp_p:
                d_p = json.loads(resp_p.read().decode("utf-8"))
                feats = d_p.get("features", [])
                if feats:
                    lon_ph, lat_ph = feats[0]["geometry"]["coordinates"]
                    return float(lat_ph), float(lon_ph), True
        except Exception:
            pass

    # 4. Fallback pelo centro da Cidade + UF
    if cid_limpa and uf_limpa:
        try:
            p4 = urllib.parse.urlencode({"city": cid_limpa, "state": uf_limpa, "country": "Brazil", "format": "json", "limit": 1})
            url_c = f"https://nominatim.openstreetmap.org/search?{p4}"
            req_c = urllib.request.Request(url_c, headers={"User-Agent": "GD-Servicos-Mapa/4.0"})
            with urllib.request.urlopen(req_c, context=ctx, timeout=5) as resp_c:
                dados_c = json.loads(resp_c.read().decode("utf-8"))
                if dados_c:
                    return float(dados_c[0]["lat"]), float(dados_c[0]["lon"]), False
        except Exception:
            pass

    if uf_limpa in SIGLAS_UF_OFICIAIS:
        _, _, lat_u, lon_u = SIGLAS_UF_OFICIAIS[uf_limpa]
        return lat_u, lon_u, False
    return None, None, False

# ==========================================
# CONTROLE DO MODO TV, TEMA, CELULAR E MENU AGRUPADO POR SEÇÕES
# ==========================================
GRUPOS_MENU = [
    ("COMPROMISSO", ["Compromisso"]),
    ("VARIÁVEIS DE CONTROLE", ["Notas", "Laboratório", "Suporte Técnico", "Custos", "Padrão de Trabalho", "Cadeia de ajuda"]),
    ("RESOLUÇÃO DE PROBLEMAS", ["Apontamentos", "3W", "A3", "Mural Kaizen"]),
    ("INFORMAÇÕES EXTRAS", ["Autorizadas"]),
]
TODAS_PAGINAS = [p for _, pags in GRUPOS_MENU for p in pags]

if "pagina_atual" not in st.session_state or st.session_state["pagina_atual"] not in TODAS_PAGINAS:
    st.session_state["pagina_atual"] = "Compromisso"
if "ultimo_tick" not in st.session_state:
    st.session_state["ultimo_tick"] = 0

agora_str = datetime.now().strftime("%d/%m %H:%M")

# Cabeçalho limpo
st.markdown(f"""
    <div class="top-navbar">
        <div class="brand-title">GD - SERVIÇOS</div>
        <div class="clock-info">🕒 {agora_str}</div>
    </div>
""", unsafe_allow_html=True)

# Barra de Menu com cabeçalhos coloridos distintos por agrupamento e destaque real no botão ativo
m_c1, m_c2, m_c3, m_c4, m_c5 = st.columns([0.85, 3.0, 2.1, 0.85, 0.95]) if not is_mobile else (st.container(), st.container(), st.container(), st.container(), st.container())

with m_c1:
    st.markdown('<div class="nav-hdr-comp">COMPROMISSO</div>', unsafe_allow_html=True)
    ativo_comp = st.session_state["pagina_atual"] == "Compromisso"
    if st.button("Compromisso", key="nav_btn_Compromisso", type="primary" if ativo_comp else "secondary", use_container_width=True):
        st.session_state["pagina_atual"] = "Compromisso"
        st.rerun()

with m_c2:
    st.markdown('<div class="nav-hdr-vc">VARIÁVEIS DE CONTROLE</div>', unsafe_allow_html=True)
    pags_vc = ["Notas", "Laboratório", "Suporte Técnico", "Custos", "Padrão de Trabalho", "Cadeia de ajuda"]
    cols_vc = st.columns(len(pags_vc)) if not is_mobile else [st.container() for _ in pags_vc]
    for idx_v, p_nome in enumerate(pags_vc):
        with cols_vc[idx_v]:
            ativo_v = st.session_state["pagina_atual"] == p_nome
            if st.button(p_nome, key=f"nav_btn_{p_nome}", type="primary" if ativo_v else "secondary", use_container_width=True):
                st.session_state["pagina_atual"] = p_nome
                st.rerun()

with m_c3:
    st.markdown('<div class="nav-hdr-rp">RESOLUÇÃO DE PROBLEMAS</div>', unsafe_allow_html=True)
    pags_rp = ["Apontamentos", "3W", "A3", "Mural Kaizen"]
    cols_rp = st.columns(len(pags_rp)) if not is_mobile else [st.container() for _ in pags_rp]
    for idx_r, p_nome in enumerate(pags_rp):
        with cols_rp[idx_r]:
            ativo_r = st.session_state["pagina_atual"] == p_nome
            if st.button(p_nome, key=f"nav_btn_{p_nome}", type="primary" if ativo_r else "secondary", use_container_width=True):
                st.session_state["pagina_atual"] = p_nome
                st.rerun()

with m_c4:
    st.markdown('<div class="nav-hdr-ex">INFORMAÇÕES EXTRAS</div>', unsafe_allow_html=True)
    ativo_aut = st.session_state["pagina_atual"] == "Autorizadas"
    if st.button("Autorizadas", key="nav_btn_Autorizadas", type="primary" if ativo_aut else "secondary", use_container_width=True):
        st.session_state["pagina_atual"] = "Autorizadas"
        st.rerun()

with m_c5:
    t1, t2 = st.columns(2)
    with t1:
        tema_sel = st.toggle("🌙", value=st.session_state["tema_escuro"], help="Tema Escuro")
        if tema_sel != st.session_state["tema_escuro"]:
            st.session_state["tema_escuro"] = tema_sel
            st.rerun()
    with t2:
        cel_sel = st.toggle("📱", value=st.session_state["modo_celular"], help="Modo Celular")
        if cel_sel != st.session_state["modo_celular"]:
            st.session_state["modo_celular"] = cel_sel
            st.rerun()
    t3, t4 = st.columns([0.85, 1.15])
    with t3:
        modo_tv = st.toggle("📺", value=False, help="Rotação TV")
    with t4:
        segundos_troca = st.selectbox(
            "Tempo", [15, 30, 45, 60], index=1,
            format_func=lambda x: f"{x}s", label_visibility="collapsed",
            disabled=not modo_tv
        )

if modo_tv:
    tick = st_autorefresh(interval=segundos_troca * 1000, key="tv_rotacao")
    if tick > st.session_state["ultimo_tick"]:
        st.session_state["ultimo_tick"] = tick
        idx_atual = TODAS_PAGINAS.index(st.session_state["pagina_atual"])
        proximo_idx = (idx_atual + 1) % len(TODAS_PAGINAS)
        st.session_state["pagina_atual"] = TODAS_PAGINAS[proximo_idx]
        st.rerun()

pagina = st.session_state["pagina_atual"]
st.markdown(f"<hr style='margin: 4px 0 8px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)

# ==========================================
# PÁGINA 1: COMPROMISSO
# ==========================================
if pagina == "Compromisso":
    def formatar_rotulo(v):
        if v is None or pd.isna(v) or v == 0:
            return ""
        val_fmt = f"{v:.1f}" if round(v, 1) == round(v, 2) else f"{v:.2f}"
        val_fmt = val_fmt.rstrip("0").rstrip(".")
        return val_fmt.replace(".", ",")

    def criar_grafico_tmr_df(titulo, df_ind, incluir_linha_tendencia=False, altura=380):
        meses = df_ind["mes"].tolist()
        metas = df_ind["meta"].tolist()
        reais = df_ind["real"].tolist()
        meta_acum = [v if (v is not None and not pd.isna(v) and v != 0) else None for v in df_ind["meta_acum"].tolist()]
        ytd = [v if (v is not None and not pd.isna(v) and v != 0) else None for v in df_ind["ytd"].tolist()]

        todos_vals = [v for v in (metas + reais + meta_acum + ytd) if v is not None and not pd.isna(v)]
        y_max = max(todos_vals) * 1.32 if todos_vals else 10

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

        fig.add_trace(go.Bar(
            name="Meta",
            x=meses,
            y=metas,
            marker=dict(color=COR_HIST_META_BAR, line=dict(color="#030A26", width=0.8)),
            text=[formatar_rotulo(v) for v in metas],
            textposition="outside",
            textangle=0,
            cliponaxis=False,
            textfont=dict(color=COR_HIST_META_TXT, size=FONT_BARRA_PLOT, weight="bold")
        ))

        fig.add_trace(go.Bar(
            name="Realizado",
            x=meses,
            y=reais,
            marker=dict(color=COR_HIST_REAL_BAR, line=dict(color="#F5B800", width=0.8)),
            text=[formatar_rotulo(v) for v in reais],
            textposition="outside",
            textangle=0,
            cliponaxis=False,
            textfont=dict(color=COR_HIST_REAL_TXT, size=FONT_BARRA_PLOT, weight="bold")
        ))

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
                textfont=dict(color=COR_HIST_ACUM_TXT, size=FONT_BARRA_PLOT, weight="bold")
            ))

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
                textfont=dict(color=COR_HIST_YTD_TXT, size=FONT_BARRA_PLOT, weight="bold")
            ))

        if incluir_linha_tendencia:
            fig.add_trace(go.Scatter(
                name="Tendência Meta",
                x=meses,
                y=metas,
                mode="lines",
                line=dict(color="#EF4444", width=3.5),
                showlegend=False
            ))

        fig.add_annotation(
            text=rosto_icone,
            xref="paper", yref="paper",
            x=0.99, y=1.15,
            xanchor="right", yanchor="top",
            showarrow=False,
            font=dict(size=28),
            bgcolor=rosto_bg,
            bordercolor=rosto_borda,
            borderwidth=2,
            borderpad=4
        )

        fig.update_layout(
            title=dict(
                text=f"<b>{titulo}</b>",
                font=dict(size=17 if is_mobile else 19, color=COR_TEXTO_GERAL),
                x=0.45, xanchor="center", y=0.97
            ),
            barmode="group",
            bargap=0.14,
            bargroupgap=0.05,
            uniformtext=dict(minsize=14, mode="show"),
            height=altura,
            margin=dict(l=14, r=14, t=78, b=40),
            plot_bgcolor=COR_PLOT_BG,
            paper_bgcolor=COR_PLOT_BG,
            yaxis=dict(
                range=[0, y_max],
                gridcolor=COR_CARD_BORDA,
                tickfont=dict(color=COR_TEXTO_GERAL, size=FONT_EIXO_PLOT, weight="bold")
            ),
            xaxis=dict(
                tickangle=0,
                tickfont=dict(color=COR_TEXTO_GERAL, size=FONT_EIXO_PLOT, weight="bold")
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom", y=1.01,
                xanchor="center", x=0.45,
                font=dict(color=COR_TEXTO_GERAL, size=14, weight="bold")
            )
        )
        return fig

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

    try:
        blocos_ind = carregar_indicadores_a3()
        titulos_graficos = [
            "1. TMR - DOA",
            "2. TMR - LABORATÓRIO",
            "3. TMR GERAL (DOA + LAB / 2)"
        ]

        if not blocos_ind:
            st.warning("Nenhuma tabela de meses encontrada no intervalo A1:E45 da aba INDICADORES.")
        elif is_mobile:
            for i, df_bloco in enumerate(blocos_ind[:3]):
                st.plotly_chart(
                    criar_grafico_tmr_df(titulos_graficos[i], df_bloco, incluir_linha_tendencia=(i == 2), altura=360),
                    use_container_width=True, key=f"hist_mob_{i}"
                )
        else:
            colunas_graficos = st.columns(len(blocos_ind[:3]))
            for i, df_bloco in enumerate(blocos_ind[:3]):
                with colunas_graficos[i]:
                    st.plotly_chart(
                        criar_grafico_tmr_df(titulos_graficos[i], df_bloco, incluir_linha_tendencia=(i == 2), altura=385),
                        use_container_width=True, key=f"hist_desk_{i}"
                    )

    except Exception as e:
        st.error(f"Erro ao carregar a aba INDICADORES do A3: {e}")

    st.markdown(f"<hr style='margin: 8px 0 8px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
    st.markdown('<div class="section-title">👥 PAPÉIS, RESPONSABILIDADES E FREQUÊNCIA NA REUNIÃO DO GD (X = PRESENÇA | * = AUSÊNCIA)</div>', unsafe_allow_html=True)

    try:
        df_matriz = carregar_matriz_responsabilidade()
        renderizar_papeis_e_frequencia_cards(df_matriz)
        with st.expander("📋 Ver tabela completa da Matriz de Responsabilidade"):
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
            st.session_state.pop(f"_last_val_{key}", None)
        for ck in ["chart_sit", "chart_custo", "chart_mod", "chart_cli"]:
            st.session_state.pop(f"_last_val_{ck}", None)

    try:
        df_base = carregar_aba("OS")
        
        col_num = encontrar_coluna(df_base, ["Número", "Numero", "NÚMERO", "OS"])
        col_situacao = encontrar_coluna(df_base, ["Situação", "Situacao", "SITUAÇÃO", "SITUACAO", "Status"])
        col_custo = encontrar_coluna(df_base, ["Tipo de custo", "Tipo de Custo", "TIPO DE CUSTO", "Custo"])
        col_modelo = encontrar_coluna(df_base, ["Desc. modelo base", "Modelo", "Produto", "DESC. MODELO BASE"])
        col_modelo_derivado = encontrar_coluna(df_base, ["Desc. modelo derivado", "Desc. Modelo Derivado", "DESC. MODELO DERIVADO", "Modelo Derivado"])
        col_cliente = encontrar_coluna(df_base, ["Cliente", "CLIENTE", "Razão Social"])
        col_emissao = encontrar_coluna(df_base, ["Emissão", "Emissao", "EMISSÃO", "Data", "Data Emissão"])
        col_liberacao = encontrar_coluna(df_base, ["Liberação", "Liberacao", "LIBERAÇÃO", "LIBERACAO", "Data Liberação", "Data de Liberação", "Dt. Liberação"])
        col_problemas = encontrar_coluna(df_base, ["Problemas", "PROBLEMAS", "Problema", "Defeito"])

        hoje = pd.Timestamp.now().normalize()
        if col_emissao:
            datas_emissao_dt = df_base[col_emissao].apply(converter_data_pt)
            df_base["Dias Úteis"] = calcular_dias_uteis(datas_emissao_dt, hoje)
            df_base["_dias_corridos_emissao"] = (hoje - datas_emissao_dt).dt.days
        else:
            df_base["Dias Úteis"] = 0
            df_base["_dias_corridos_emissao"] = 0

        if col_liberacao:
            datas_lib_dt = df_base[col_liberacao].apply(converter_data_pt)
            df_base["Dias Lib."] = calcular_dias_uteis(datas_lib_dt, hoje)
        else:
            df_base["Dias Lib."] = np.nan

        def avaliar_os_prazo_e_acao(row):
            if not col_situacao:
                return ("normal", "")
            sit_norm = normalizar_texto_sem_acento(row[col_situacao])
            custo_norm = normalizar_texto_sem_acento(row[col_custo]) if col_custo else ""
            dias_emissao = row.get("Dias Úteis")
            dias_corridos = row.get("_dias_corridos_emissao")
            dias_lib = row.get("Dias Lib.")

            if "LIBERAD" in sit_norm:
                dias_ref_lib = dias_lib if pd.notna(dias_lib) else dias_emissao
                if pd.notna(dias_ref_lib):
                    if dias_ref_lib > 100:
                        return ("critico", "Período de abandono, verificar retorno de notificação")
                    if dias_ref_lib > 45:
                        return ("atraso", "Enviar notificação de retirada")
                return ("normal", "")

            if pd.isna(dias_emissao):
                return ("normal", "")

            if "DEVOLUCAO" in custo_norm and "TROCA" in custo_norm:
                dias_ref_dev = dias_corridos if pd.notna(dias_corridos) else dias_emissao
                if dias_ref_dev >= 90:
                    return ("atraso", "")
                return ("normal", "")

            if sit_norm == "AGUARDANDO_MANU" and dias_emissao >= 2:
                return ("atraso", "")
            if sit_norm == "MANUTENCAO" and dias_emissao >= 3:
                return ("atraso", "")
            if sit_norm == "ORCAMENTO" and dias_emissao >= 4:
                return ("atraso", "")
            if ("AGUARDANDO" in sit_norm and "APROV" in sit_norm) and dias_emissao > 25:
                return ("atraso", "")
            if sit_norm == "ABERTA" and dias_emissao > 90:
                return ("atraso", "")

            return ("normal", "")

        resultados_prazo = df_base.apply(avaliar_os_prazo_e_acao, axis=1)
        df_base["_nivel_prazo"] = [r[0] for r in resultados_prazo]
        df_base["_acao_execucao"] = [r[1] for r in resultados_prazo]
        df_base["_atrasada"] = df_base["_nivel_prazo"].isin(["atraso", "critico"])

        bar_c1, bar_c2, bar_c3 = st.columns([2.2, 0.95, 0.85])
        with bar_c2:
            so_atrasadas = st.toggle("🚨 Apenas fora do prazo", value=False)
        with bar_c3:
            filtros_ativos = [v for v in [
                st.session_state["filtro_sit"], st.session_state["filtro_custo"],
                st.session_state["filtro_mod"], st.session_state["filtro_cli"],
                st.session_state["filtro_os"]
            ] if v is not None]
            if filtros_ativos:
                st.button("🔄 Limpar Filtros", on_click=limpar_filtros, type="primary", use_container_width=True)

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

        df_acao_crit = df_filtrado[df_filtrado["_acao_execucao"] == "Período de abandono, verificar retorno de notificação"]
        df_acao_45 = df_filtrado[df_filtrado["_acao_execucao"] == "Enviar notificação de retirada"]

        def formatar_lista_os(df_sub):
            if not col_num or len(df_sub) == 0:
                return ""
            nums = [limpar_celula_texto(x) for x in df_sub[col_num].tolist() if limpar_celula_texto(x)]
            if not nums:
                return ""
            return f" (OS: {', '.join(nums[:10])}{'...' if len(nums) > 10 else ''})"

        os_c_txt = formatar_lista_os(df_acao_crit)
        os_45_txt = formatar_lista_os(df_acao_45)

        with bar_c1:
            pilulas_html = []
            if len(df_acao_crit) > 0:
                pilulas_html.append(
                    f'<div class="pill-acao-preta">⚫ <b>CRÍTICO ({len(df_acao_crit)}):</b> Período de abandono, verificar retorno de notificação{os_c_txt}</div>'
                )
            if len(df_acao_45) > 0:
                pilulas_html.append(
                    f'<div class="pill-acao-vermelha">🚨 <b>AÇÃO ({len(df_acao_45)}):</b> Enviar notificação de retirada{os_45_txt}</div>'
                )

            if filtros_ativos:
                st.markdown(f"<span style='color:{COR_TEXTO_GERAL}; font-weight:900; font-size:16px;'>🔍 Filtros: {' | '.join([str(f) for f in filtros_ativos])}</span>", unsafe_allow_html=True)
            elif not pilulas_html:
                st.markdown(f"<span style='color:{COR_TEXTO_SECUNDARIO}; font-size:15px; font-weight:700;'>📅 Dias úteis (Dev. Troca = 90d a partir da emissão).</span>", unsafe_allow_html=True)

            if pilulas_html:
                st.markdown(f'<div class="banner-acao-topo">{"".join(pilulas_html)}</div>', unsafe_allow_html=True)

        def render_card_inout():
            try:
                df_os2 = carregar_aba("OS2", sheet_id_override=SHEET_ID)
                df_os2_limpo = df_os2.dropna(how="all").copy()
                if len(df_os2_limpo) == 0:
                    return

                col_dt_2 = encontrar_coluna(df_os2_limpo, ["DATA", "Data", "DIA"])
                col_abertas_2 = encontrar_coluna(df_os2_limpo, ["NOVAS OS ABERTAS", "OS ABERTAS", "ABERTAS", "ENTRADA", "IN"])
                col_liberadas_2 = encontrar_coluna(df_os2_limpo, ["OS LIBERADAS", "LIBERADAS", "SAÍDA", "SAIDA", "OUT"])

                qtd_abertas = None
                qtd_liberadas = None
                dt_ref_2 = ""

                if col_abertas_2 or col_liberadas_2:
                    df_val2 = df_os2_limpo.copy()
                    if col_abertas_2 and col_liberadas_2:
                        df_val2 = df_val2[df_val2[col_abertas_2].notna() | df_val2[col_liberadas_2].notna()]
                    elif col_abertas_2:
                        df_val2 = df_val2[df_val2[col_abertas_2].notna()]
                    elif col_liberadas_2:
                        df_val2 = df_val2[df_val2[col_liberadas_2].notna()]

                    if len(df_val2) > 0:
                        linha_2 = df_val2.iloc[-1]
                        if col_dt_2:
                            dts_2 = df_val2[col_dt_2].apply(converter_data_pt)
                            match_h2 = df_val2[dts_2 == hoje]
                            if len(match_h2) > 0:
                                linha_2 = match_h2.iloc[-1]
                            dt_ref_2 = limpar_celula_texto(linha_2[col_dt_2])

                        if col_abertas_2:
                            qtd_abertas = converter_numero_pt(linha_2[col_abertas_2])
                        if col_liberadas_2:
                            qtd_liberadas = converter_numero_pt(linha_2[col_liberadas_2])
                else:
                    for _, r2 in df_os2_limpo.iterrows():
                        linha_txt = " ".join([normalizar_texto_sem_acento(v) for v in r2.values if pd.notna(v)])
                        nums_r = [converter_numero_pt(v) for v in r2.values if converter_numero_pt(v) is not None]
                        if "ABERT" in linha_txt and nums_r:
                            qtd_abertas = nums_r[-1]
                        if "LIBERAD" in linha_txt and nums_r:
                            qtd_liberadas = nums_r[-1]

                ab_fmt = f"{int(qtd_abertas)}" if (qtd_abertas is not None and float(qtd_abertas).is_integer()) else (f"{qtd_abertas:.1f}".replace(".", ",") if qtd_abertas is not None else "-")
                lib_fmt = f"{int(qtd_liberadas)}" if (qtd_liberadas is not None and float(qtd_liberadas).is_integer()) else (f"{qtd_liberadas:.1f}".replace(".", ",") if qtd_liberadas is not None else "-")
                sub_dt2 = f" ({dt_ref_2})" if dt_ref_2 else " (Dia Ant.)"

                st.markdown(f"""
                    <div class="kpi-card-lab">
                        <div class="kpi-title">📥📤 IN/OUT{sub_dt2}</div>
                        <div class="inout-grid">
                            <div class="inout-pill-in">
                                <div class="inout-lbl">Novas Abertas</div>
                                <div class="inout-num-in">{ab_fmt}</div>
                            </div>
                            <div class="inout-pill-out">
                                <div class="inout-lbl">Liberadas</div>
                                <div class="inout-num-out">{lib_fmt}</div>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
            except Exception as err_os2:
                st.warning(f"Aba 'OS2': {err_os2}")

        def render_card_pedidos_teste():
            try:
                df_teste = carregar_aba("PEDIDOS_TESTE")
                col_dt_t = encontrar_coluna(df_teste, ["DATA", "Data"])
                col_itens_t = encontrar_coluna(df_teste, ["ITENS PARA TESTE DO HOJE", "ITENS PARA TESTE", "Itens"])
                col_media_t = encontrar_coluna(df_teste, ["MÉDIA DIÁRIA", "MEDIA DIARIA", "Média"])

                if col_itens_t and col_media_t:
                    df_t_valido = df_teste[df_teste[col_itens_t].notna()].copy()
                    if len(df_t_valido) > 0:
                        linha_alvo = df_t_valido.iloc[-1]
                        if col_dt_t:
                            dts_t = df_t_valido[col_dt_t].apply(converter_data_pt)
                            match_hoje = df_t_valido[dts_t == hoje]
                            if len(match_hoje) > 0:
                                linha_alvo = match_hoje.iloc[-1]

                        qtd_hoje = converter_numero_pt(linha_alvo[col_itens_t])
                        media_diaria = converter_numero_pt(linha_alvo[col_media_t])
                        data_ref_txt = limpar_celula_texto(linha_alvo[col_dt_t]) if col_dt_t else ""

                        qtd_fmt = f"{int(qtd_hoje)}" if (qtd_hoje is not None and qtd_hoje.is_integer()) else (f"{qtd_hoje:.1f}".replace(".", ",") if qtd_hoje is not None else "-")
                        media_fmt = f"{media_diaria:.2f}".replace(".", ",") if media_diaria is not None else "-"

                        if qtd_hoje is not None and media_diaria is not None and qtd_hoje > media_diaria:
                            diff = qtd_hoje - media_diaria
                            diff_fmt = f"{int(diff)}" if diff.is_integer() else f"{diff:.1f}".replace(".", ",")
                            cor_val_teste = "#DC2626" if not st.session_state["tema_escuro"] else "#FCA5A5"
                            status_badge = f'<div class="teste-badge-alerta">🚨 Acima média (+{diff_fmt})</div>'
                        else:
                            cor_val_teste = "#15803D" if not st.session_state["tema_escuro"] else "#4ADE80"
                            status_badge = '<div class="teste-badge-ok">✅ Dentro da média</div>'

                        sub_data = f" ({data_ref_txt})" if data_ref_txt else ""
                        st.markdown(f"""
                            <div class="kpi-card-lab">
                                <div class="kpi-title">🧪 PEDIDOS P/ TESTE{sub_data}</div>
                                <div style="display:flex; justify-content:center; align-items:baseline; gap:10px; margin-top:2px;">
                                    <span style="font-size:30px; font-weight:900; color:{cor_val_teste}; line-height:1;">{qtd_fmt}</span>
                                    <span style="font-size:15px; font-weight:700; color:{COR_TEXTO_SECUNDARIO};">Média: <b>{media_fmt}</b></span>
                                </div>
                                {status_badge}
                            </div>
                        """, unsafe_allow_html=True)
            except Exception as err_t:
                st.warning(f"Aba 'PEDIDOS PARA TESTE': {err_t}")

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
                acao_crit_card = f'<div class="acao-alerta-critico">⚫ <b>Ação:</b> Período de abandono, verificar retorno de notificação{os_c_txt}</div>'
                blocos_alerta.append(f"""
                <div class="critico-box">
                    <div class="critico-header">⚫ {total_criticas} crítico (&gt;100d lib.)</div>
                    {itens_crit}
                    {acao_crit_card}
                </div>
                """)

            if total_atrasadas > 0 and col_situacao:
                cont_atraso = df_atrasadas[col_situacao].value_counts()
                itens = "".join([
                    f'<div class="atraso-item"><span>{st_nome}:</span><b>{qtd}</b></div>'
                    for st_nome, qtd in cont_atraso.items()
                ])
                acao_45_card = ""
                if len(df_acao_45) > 0:
                    acao_45_card = f'<div class="acao-alerta-vermelho">📩 <b>Ação ({len(df_acao_45)}):</b> Enviar notificação de retirada{os_45_txt}</div>'

                blocos_alerta.append(f"""
                <div class="atraso-box">
                    <div class="atraso-header">🚨 {total_atrasadas} fora do prazo</div>
                    {itens}
                    {acao_45_card}
                </div>
                """)

            if blocos_alerta:
                detalhe_html = "".join(blocos_alerta)
            else:
                cor_ok = "#4ADE80" if st.session_state["tema_escuro"] else "#15803D"
                detalhe_html = f'<div style="color: {cor_ok}; font-weight: 900; font-size: 15.5px; margin-top: 3px;">✅ Nenhuma OS atrasada</div>'

            st.markdown(f"""
                <div class="kpi-card-lab">
                    <div class="kpi-title">OS - TOTAL</div>
                    <div class="kpi-value" style="font-size:46px;">{total_os}</div>
                    {detalhe_html}
                </div>
            """, unsafe_allow_html=True)

            render_card_inout()
            render_card_pedidos_teste()

        def render_grafico_situacao(altura=330):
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
                    insidetextfont=dict(color=cores_txt_sit, size=FONT_BARRA_PLOT, weight="bold"),
                    outsidetextfont=dict(color=COR_TEXTO_GERAL, size=FONT_BARRA_PLOT, weight="bold")
                )
                fig_sit.update_layout(
                    height=altura, margin=dict(l=0, r=35, t=4, b=4),
                    xaxis_visible=False, yaxis_title=None,
                    yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=FONT_EIXO_PLOT, weight="bold")),
                    plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select"
                )
                sig_lab = f"{st.session_state['filtro_sit']}_{st.session_state['filtro_custo']}_{st.session_state['filtro_mod']}_{st.session_state['filtro_cli']}"
                evento_sit = st.plotly_chart(fig_sit, use_container_width=True, on_select="rerun", selection_mode="points", key=f"chart_sit_{sig_lab}")
                processar_clique_grafico(evento_sit, "chart_sit", "filtro_sit", lambda p: p["y"])

        def render_tabela(altura=330):
            st.markdown('<div class="section-title">DETALHAMENTO DAS OS</div>', unsafe_allow_html=True)
            col_mod_tabela = col_modelo_derivado if col_modelo_derivado else col_modelo
            ordem_prioritaria = [
                col_num,
                col_emissao,
                col_situacao,
                col_liberacao,
                "Dias Lib.",
                "Dias Úteis",
                col_custo,
                col_cliente,
                col_mod_tabela,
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

            cols_unicas = []
            vistos = set()
            for c in cols_existentes:
                if c not in vistos:
                    cols_unicas.append(c)
                    vistos.add(c)
            
            df_exibir = df_filtrado[cols_unicas].copy().reset_index(drop=True)
            df_exibir = df_exibir.map(limpar_celula_texto)
            niveis_idx = df_filtrado["_nivel_prazo"].reset_index(drop=True)

            def estilizar_linhas(row):
                nivel = niveis_idx.loc[row.name]
                if nivel == "critico":
                    return [f"background-color: {COR_TABELA_CRITICO_BG}; color: {COR_TABELA_CRITICO_TXT}; font-weight: bold; font-size: 16px;"] * len(row)
                if nivel == "atraso":
                    return [f"background-color: {COR_TABELA_ATRASO_BG}; color: {COR_TABELA_ATRASO_TXT}; font-weight: bold; font-size: 16px;"] * len(row)
                bg_linha = "#030A26" if row.name % 2 == 0 else "#0A153A"
                return [f"background-color: {bg_linha}; color: #FFFFFF; font-size: 16px;"] * len(row)

            styler = (
                df_exibir.style
                .apply(estilizar_linhas, axis=1)
                .set_table_styles([
                    {"selector": "th", "props": [("background-color", "#030A26"), ("color", "#F5B800"), ("font-weight", "bold"), ("font-size", "16px")]}
                ])
            )

            evento_tabela = st.dataframe(
                styler,
                height=altura, use_container_width=True, hide_index=True,
                on_select="rerun", selection_mode="single-row", key="tabela_os"
            )
            if evento_tabela and col_num:
                rows_sel = evento_tabela.selection.rows
                sig_tab = str(rows_sel[0]) if rows_sel else None
                if sig_tab != st.session_state.get("_last_val_tabela_os"):
                    st.session_state["_last_val_tabela_os"] = sig_tab
                    if sig_tab is not None:
                        os_clicada = str(df_exibir.loc[rows_sel[0], col_num])
                        st.session_state["filtro_os"] = None if st.session_state["filtro_os"] == os_clicada else os_clicada
                        st.rerun()

        def render_grafico_custo(altura=275):
            st.markdown('<div class="section-title">OS - TIPO DE CUSTO</div>', unsafe_allow_html=True)
            if col_custo:
                df_g_custo = filtrar_exceto("filtro_custo")
                cont_custo = df_g_custo[col_custo].value_counts().reset_index()
                cont_custo.columns = ["Tipo de Custo", "Quantidade"]
                cont_custo = cont_custo.sort_values("Quantidade", ascending=True)

                cores_custo = [
                    COR_BARRA_SELECIONADA if val == st.session_state["filtro_custo"] else COR_CUSTO_BARRA
                    for val in cont_custo["Tipo de Custo"]
                ]
                cores_txt_custo = [
                    COR_TXT_DENTRO_SEL if val == st.session_state["filtro_custo"] else COR_TXT_DENTRO_PADRAO
                    for val in cont_custo["Tipo de Custo"]
                ]

                fig_custo = px.bar(cont_custo, x="Quantidade", y="Tipo de Custo", orientation="h", text="Quantidade")
                fig_custo.update_traces(
                    marker_color=cores_custo, textposition="auto",
                    insidetextfont=dict(color=cores_txt_custo, size=FONT_BARRA_PLOT, weight="bold"),
                    outsidetextfont=dict(color=COR_CUSTO_TXT_FORA, size=FONT_BARRA_PLOT, weight="bold")
                )
                fig_custo.update_layout(
                    height=altura, margin=dict(l=0, r=35, t=4, b=4),
                    xaxis_visible=False, yaxis_title=None,
                    yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=FONT_EIXO_PLOT, weight="bold")),
                    plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select"
                )
                sig_lab = f"{st.session_state['filtro_sit']}_{st.session_state['filtro_custo']}_{st.session_state['filtro_mod']}_{st.session_state['filtro_cli']}"
                ev_custo = st.plotly_chart(fig_custo, use_container_width=True, on_select="rerun", selection_mode="points", key=f"chart_custo_{sig_lab}")
                processar_clique_grafico(ev_custo, "chart_custo", "filtro_custo", lambda p: p["y"])

        def render_grafico_modelo(altura=275):
            st.markdown('<div class="section-title">OS - POR MODELO DE PRODUTO</div>', unsafe_allow_html=True)
            if col_modelo:
                df_g_mod = filtrar_exceto("filtro_mod")
                cont_mod = df_g_mod[col_modelo].value_counts().head(8).reset_index()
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
                    insidetextfont=dict(color=cores_txt_mod, size=FONT_BARRA_PLOT, weight="bold"),
                    outsidetextfont=dict(color=COR_TEXTO_GERAL, size=FONT_BARRA_PLOT, weight="bold")
                )
                fig_mod.update_layout(
                    height=altura, margin=dict(l=0, r=35, t=4, b=4),
                    xaxis_visible=False, yaxis_title=None,
                    yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=14 if is_mobile else 15, weight="bold")),
                    plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select"
                )
                sig_lab = f"{st.session_state['filtro_sit']}_{st.session_state['filtro_custo']}_{st.session_state['filtro_mod']}_{st.session_state['filtro_cli']}"
                ev_mod = st.plotly_chart(fig_mod, use_container_width=True, on_select="rerun", selection_mode="points", key=f"chart_mod_{sig_lab}")
                processar_clique_grafico(ev_mod, "chart_mod", "filtro_mod", lambda p: p["customdata"][0])

        def render_grafico_cliente(altura=275):
            st.markdown('<div class="section-title">OS - POR CLIENTE</div>', unsafe_allow_html=True)
            if col_cliente:
                df_g_cli = filtrar_exceto("filtro_cli")
                cont_cli = df_g_cli[col_cliente].value_counts().head(8).reset_index()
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
                    textfont=dict(color="#FFFFFF", size=16, weight="bold")
                )
                
                legenda_cfg = (
                    dict(orientation="h", yanchor="top", y=-0.05, xanchor="center", x=0.5, font=dict(color=COR_TEXTO_GERAL, size=13, weight="bold"))
                    if is_mobile else
                    dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.0, font=dict(color=COR_TEXTO_GERAL, size=14, weight="bold"))
                )
                fig_cli.update_layout(
                    height=altura, margin=dict(l=0, r=0, t=4, b=4),
                    plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG,
                    legend=legenda_cfg, clickmode="event+select"
                )
                sig_lab = f"{st.session_state['filtro_sit']}_{st.session_state['filtro_custo']}_{st.session_state['filtro_mod']}_{st.session_state['filtro_cli']}"
                ev_cli = st.plotly_chart(fig_cli, use_container_width=True, on_select="rerun", selection_mode="points", key=f"chart_cli_{sig_lab}")
                processar_clique_grafico(ev_cli, "chart_cli", "filtro_cli", lambda p: p["label"])

        if is_mobile:
            render_kpi()
            render_grafico_situacao(altura=280)
            render_tabela(altura=300)
            render_grafico_custo(altura=260)
            render_grafico_modelo(altura=300)
            render_grafico_cliente(altura=360)
        else:
            top_c1, top_c2, top_c3 = st.columns([1.05, 0.92, 2.03])
            with top_c1:
                render_grafico_situacao(altura=330)
            with top_c2:
                render_kpi()
            with top_c3:
                render_tabela(altura=330)

            st.markdown(f"<hr style='margin: 6px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)

            bot_c1, bot_c2, bot_c3 = st.columns([1.05, 1.45, 1.3])
            with bot_c1:
                render_grafico_custo(altura=275)
            with bot_c2:
                render_grafico_modelo(altura=275)
            with bot_c3:
                render_grafico_cliente(altura=275)

    except Exception as e:
        st.error(f"Erro ao carregar a aba OS: {e}")

# ==========================================
# PÁGINA 3: SUPORTE TÉCNICO
# ==========================================
elif pagina == "Suporte Técnico":
    for key in ["sup_filtro_status", "sup_filtro_acao", "sup_filtro_retorno", "sup_filtro_regiao", "sup_filtro_rc", "sup_filtro_doa"]:
        if key not in st.session_state:
            st.session_state[key] = None

    def limpar_filtros_sup():
        for key in ["sup_filtro_status", "sup_filtro_acao", "sup_filtro_retorno", "sup_filtro_regiao", "sup_filtro_rc", "sup_filtro_doa"]:
            st.session_state[key] = None
        st.session_state.pop("_last_val_tabela_reclamacoes_interativa", None)

    try:
        df_rec = carregar_aba("RECLAMACOES")

        col_rc = encontrar_coluna(df_rec, ["RC", "Número", "Numero"])
        col_emissao_r = encontrar_coluna(df_rec, ["DIRECIONADO EM", "DIRECIONADO", "EMISSÃO", "EMISSAO", "Emissão"])
        col_doa = encontrar_coluna(df_rec, ["DOA?", "DOA"])
        col_cliente_r = encontrar_coluna(df_rec, ["CLIENTE", "Cliente"])
        col_regiao_r = encontrar_coluna(df_rec, ["REGIÃO", "REGIAO", "Região"])
        col_produto_r = encontrar_coluna(df_rec, ["PRODUTO", "Produto", "Modelo"])
        col_previa = encontrar_coluna(df_rec, ["PREVIA DA FALHA", "PRÉVIA DA FALHA", "Falha", "Problemas"])
        col_acao = encontrar_coluna(df_rec, ["AÇÃO", "ACAO", "Ação"])
        col_status_r = encontrar_coluna(df_rec, ["STATUS", "Status", "Situação"])
        col_nf = encontrar_coluna(df_rec, ["NF", "Nota Fiscal"])
        col_limite = encontrar_coluna(df_rec, ["DATA LIMITE PARA RESOLUÇÃO", "DATA LIMITE"])
        col_finalizacao = encontrar_coluna(df_rec, ["DATA DE FINALIZAÇÃO", "DATA FINALIZAÇÃO", "Finalização"])
        col_total_dias = encontrar_coluna(df_rec, ["TOTAL DE DIAS", "Dias"])
        col_retorno = encontrar_coluna(df_rec, ["RETORNO DO PRODUTO", "Retorno"])

        if col_rc and col_cliente_r:
            df_rec = df_rec[df_rec[col_rc].notna() | df_rec[col_cliente_r].notna()].copy()

        hoje = pd.Timestamp.now().normalize()
        dt_emissao_s = df_rec[col_emissao_r].apply(converter_data_pt) if col_emissao_r else pd.Series(pd.NaT, index=df_rec.index)
        dt_limite_s = df_rec[col_limite].apply(converter_data_pt) if col_limite else pd.Series(pd.NaT, index=df_rec.index)
        dt_fim_s = df_rec[col_finalizacao].apply(converter_data_pt) if col_finalizacao else pd.Series(pd.NaT, index=df_rec.index)

        meses_pt_abrev = {
            1: "jan", 2: "fev", 3: "mar", 4: "abr", 5: "mai", 6: "jun",
            7: "jul", 8: "ago", 9: "set", 10: "out", 11: "nov", 12: "dez"
        }
        df_rec["_periodo_ordem"] = dt_emissao_s.dt.to_period("M")
        df_rec["_mes_abertura"] = dt_emissao_s.apply(
            lambda d: f"{meses_pt_abrev[d.month]}/{d.year}" if pd.notna(d) else "Sem data"
        )

        periodos_validos = (
            df_rec[df_rec["_periodo_ordem"].notna()][["_periodo_ordem", "_mes_abertura"]]
            .drop_duplicates()
            .sort_values("_periodo_ordem")
        )
        opcoes_meses = ["Todos os meses"] + periodos_validos["_mes_abertura"].tolist()

        bar_s1, bar_s2, bar_s3, bar_s4, bar_s5 = st.columns([1.4, 0.95, 0.75, 0.85, 0.55])
        with bar_s1:
            busca_sup = st.text_input(
                "Buscar RC",
                placeholder="🔎 Buscar RC, cliente, produto ou falha...",
                label_visibility="collapsed"
            )
        with bar_s2:
            mes_selecionado = st.selectbox(
                "Mês de abertura",
                options=opcoes_meses,
                index=0,
                label_visibility="collapsed"
            )
        with bar_s3:
            apenas_doa = st.toggle("🎯 Apenas DOA", value=False)
        with bar_s4:
            apenas_fora_prazo_sup = st.toggle("🚨 Fora do prazo", value=False)
        with bar_s5:
            filtros_sup_ativos = [v for v in [
                st.session_state["sup_filtro_status"], st.session_state["sup_filtro_acao"],
                st.session_state["sup_filtro_retorno"], st.session_state["sup_filtro_regiao"],
                st.session_state["sup_filtro_rc"], st.session_state["sup_filtro_doa"]
            ] if v is not None]
            if filtros_sup_ativos:
                st.button("🔄 Limpar", on_click=limpar_filtros_sup, type="primary", use_container_width=True)

        if filtros_sup_ativos:
            st.markdown(
                f"<span style='color:{COR_TEXTO_GERAL}; font-weight:900; font-size:17px;'>🔍 Filtros ativos: {' | '.join([str(f) for f in filtros_sup_ativos])}</span>",
                unsafe_allow_html=True
            )

        def calcular_dias_rc(idx):
            d_ini = dt_emissao_s.loc[idx]
            d_fim = dt_fim_s.loc[idx]

            if pd.notna(d_ini) and pd.notna(d_fim) and d_fim >= d_ini:
                return contar_dias_uteis_entre(d_ini, d_fim)
            if pd.notna(d_ini) and hoje >= d_ini:
                return contar_dias_uteis_entre(d_ini, hoje)
            return np.nan

        df_rec["Dias Resolução"] = [calcular_dias_rc(i) for i in df_rec.index]

        def obter_meta_regiao_doa(regiao_txt):
            reg = normalizar_texto_sem_acento(regiao_txt)
            if "NORDESTE" in reg:
                return 10
            if "CENTRO" in reg and "OESTE" in reg:
                return 9
            if "SUDESTE" in reg:
                return 5
            if "SUL" in reg:
                return 4
            return None

        def avaliar_prazo_rc(idx):
            eh_doa = normalizar_texto_sem_acento(df_rec.loc[idx, col_doa]) == "SIM" if col_doa else False
            status_txt = normalizar_texto_sem_acento(df_rec.loc[idx, col_status_r]) if col_status_r else ""
            concluido = "CONCLU" in status_txt or "FINALIZ" in status_txt

            if eh_doa:
                dias_res = df_rec.loc[idx, "Dias Resolução"]
                reg_val = df_rec.loc[idx, col_regiao_r] if col_regiao_r else ""
                meta_dias = obter_meta_regiao_doa(reg_val)

                if pd.isna(dias_res) or meta_dias is None:
                    return "normal"

                if dias_res > meta_dias:
                    return "atraso_concluido" if concluido else "atraso_doa_aberto"
                return "ok"
            else:
                d_lim = dt_limite_s.loc[idx]
                if not concluido and pd.notna(d_lim) and hoje > d_lim:
                    return "atraso_nao_doa_aberto"
                if concluido and pd.notna(d_lim) and pd.notna(dt_fim_s.loc[idx]) and dt_fim_s.loc[idx] > d_lim:
                    return "atraso_concluido"
                return "normal"

        df_rec["_prazo_status"] = [avaliar_prazo_rc(i) for i in df_rec.index]
        df_rec["_eh_doa"] = df_rec[col_doa].apply(lambda v: normalizar_texto_sem_acento(v) == "SIM") if col_doa else False
        df_rec["_fora_prazo_aberto"] = df_rec["_prazo_status"].isin(["atraso_doa_aberto", "atraso_nao_doa_aberto"])
        df_rec["_fora_prazo_qualquer"] = df_rec["_prazo_status"].isin(["atraso_doa_aberto", "atraso_nao_doa_aberto", "atraso_concluido"])
        df_rec["_concluido"] = df_rec[col_status_r].apply(
            lambda v: ("CONCLU" in normalizar_texto_sem_acento(v) or "FINALIZ" in normalizar_texto_sem_acento(v))
        ) if col_status_r else False

        if busca_sup.strip():
            termo_s = normalizar_texto_sem_acento(busca_sup)
            def _match_sup(row):
                campos = [
                    row.get(col_rc, "") if col_rc else "",
                    row.get(col_cliente_r, "") if col_cliente_r else "",
                    row.get(col_produto_r, "") if col_produto_r else "",
                    row.get(col_previa, "") if col_previa else "",
                    row.get(col_regiao_r, "") if col_regiao_r else "",
                ]
                return any(termo_s in normalizar_texto_sem_acento(c) for c in campos)
            df_rec = df_rec[df_rec.apply(_match_sup, axis=1)]

        if mes_selecionado != "Todos os meses":
            df_rec = df_rec[df_rec["_mes_abertura"] == mes_selecionado]

        if apenas_doa and col_doa:
            df_rec = df_rec[df_rec["_eh_doa"]]

        if apenas_fora_prazo_sup:
            df_rec = df_rec[df_rec["_fora_prazo_qualquer"]]

        def filtrar_sup_exceto(excluir_chave=None):
            df_t = df_rec.copy()
            if excluir_chave != "sup_filtro_status" and st.session_state["sup_filtro_status"] and col_status_r:
                df_t = df_t[df_t[col_status_r].astype(str).str.strip() == st.session_state["sup_filtro_status"]]
            if excluir_chave != "sup_filtro_acao" and st.session_state["sup_filtro_acao"] and col_acao:
                df_t = df_t[df_t[col_acao].astype(str).str.strip() == st.session_state["sup_filtro_acao"]]
            if excluir_chave != "sup_filtro_retorno" and st.session_state["sup_filtro_retorno"] and col_retorno:
                df_t = df_t[df_t[col_retorno].astype(str).str.strip() == st.session_state["sup_filtro_retorno"]]
            if excluir_chave != "sup_filtro_regiao" and st.session_state["sup_filtro_regiao"] and col_regiao_r:
                df_t = df_t[df_t[col_regiao_r].astype(str).str.strip() == st.session_state["sup_filtro_regiao"]]
            if excluir_chave != "sup_filtro_doa" and st.session_state["sup_filtro_doa"] and col_doa:
                df_t = df_t[df_t[col_doa].astype(str).str.strip() == st.session_state["sup_filtro_doa"]]
            if excluir_chave != "sup_filtro_rc" and st.session_state["sup_filtro_rc"] and col_rc:
                df_t = df_t[df_t[col_rc].astype(str).str.strip() == str(st.session_state["sup_filtro_rc"])]
            return df_t

        df_sup_filtrado = filtrar_sup_exceto(excluir_chave=None).reset_index(drop=True)

        total_rcs = len(df_sup_filtrado)
        qtd_concluidos = int(df_sup_filtrado["_concluido"].sum())
        qtd_execucao = total_rcs - qtd_concluidos
        qtd_exec_fora_prazo = int(df_sup_filtrado["_fora_prazo_aberto"].sum())
        qtd_conc_fora_prazo = int((df_sup_filtrado["_prazo_status"] == "atraso_concluido").sum())

        regioes_card4_html = ""
        df_doa_only = df_sup_filtrado[df_sup_filtrado["_eh_doa"]].copy()
        qtd_doa = len(df_doa_only)
        tmr_doa_val = df_doa_only["Dias Resolução"].dropna().mean() if qtd_doa > 0 else np.nan
        tmr_doa_str = f"{tmr_doa_val:.1f}".replace(".", ",") + "d" if pd.notna(tmr_doa_val) else "-"

        if col_regiao_r and len(df_doa_only) > 0:
            df_doa_reg = df_doa_only[df_doa_only[col_regiao_r].notna() & df_doa_only["Dias Resolução"].notna()].copy()
            df_doa_reg["_reg_limpa"] = df_doa_reg[col_regiao_r].astype(str).str.strip()
            df_doa_reg = df_doa_reg[df_doa_reg["_reg_limpa"] != ""]
            if len(df_doa_reg) > 0:
                medias_reg = df_doa_reg.groupby("_reg_limpa")["Dias Resolução"].mean().sort_values(ascending=False)
                itens_reg = []
                for reg_nome, media_r in medias_reg.items():
                    meta_r = obter_meta_regiao_doa(reg_nome)
                    media_fmt = f"{media_r:.1f}".replace(".", ",") + "d"
                    if meta_r is not None:
                        acima = media_r > meta_r
                        cor_r = ("#FCA5A5" if st.session_state["tema_escuro"] else "#DC2626") if acima else ("#4ADE80" if st.session_state["tema_escuro"] else "#15803D")
                        meta_txt = f" <span style='opacity:0.85; font-size:13.5px;'>(meta {meta_r}d)</span>"
                    else:
                        cor_r = COR_KPI_VALOR
                        meta_txt = ""
                    itens_reg.append(
                        f'<div class="tmr-regiao-item"><span>{html.escape(reg_nome)}{meta_txt}</span><b style="color:{cor_r};">{media_fmt}</b></div>'
                    )
                regioes_card4_html = f'<div class="tmr-regiao-box">{"".join(itens_reg)}</div>'

        k1, k2, k3, k4, k5 = st.columns(5) if not is_mobile else (st.container(), st.container(), st.container(), st.container(), st.container())

        with k1:
            st.markdown(f"""
                <div class="kpi-card-sup">
                    <div class="kpi-title">1. TOTAL DE RCs</div>
                    <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO};">{total_rcs}</div>
                    <div class="kpi-sub">Casos DOA: <b>{qtd_doa}</b> &nbsp;|&nbsp; Não DOA: <b>{total_rcs - qtd_doa}</b></div>
                </div>
            """, unsafe_allow_html=True)

        with k2:
            cor_exec = "#F5B800" if st.session_state["tema_escuro"] else "#B45309"
            st.markdown(f"""
                <div class="kpi-card-sup">
                    <div class="kpi-title">2. ⏳ EM PROCESSO</div>
                    <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO}; color: {cor_exec};">{qtd_execucao}</div>
                    <div class="kpi-sub">🚨 Fora do prazo: <b>{qtd_exec_fora_prazo}</b></div>
                </div>
            """, unsafe_allow_html=True)

        with k3:
            cor_conc = "#4ADE80" if st.session_state["tema_escuro"] else "#15803D"
            st.markdown(f"""
                <div class="kpi-card-sup">
                    <div class="kpi-title">3. ✅ FINALIZADAS</div>
                    <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO}; color: {cor_conc};">{qtd_concluidos}</div>
                    <div class="kpi-sub">⚠️ Finalizadas fora prazo: <b>{qtd_conc_fora_prazo}</b></div>
                </div>
            """, unsafe_allow_html=True)

        with k4:
            cor_tmr_card = ("#FCA5A5" if st.session_state["tema_escuro"] else "#DC2626") if (pd.notna(tmr_doa_val) and tmr_doa_val > 10) else COR_KPI_VALOR
            st.markdown(f"""
                <div class="kpi-card-sup">
                    <div>
                        <div class="kpi-title">4. 🎯 TMR DOA & REGIÕES</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO}; color: {cor_tmr_card};">{tmr_doa_str}</div>
                        <div class="kpi-sub">Meta Geral dez/26: <b>10 dias</b></div>
                    </div>
                    {regioes_card4_html}
                </div>
            """, unsafe_allow_html=True)

        with k5:
            try:
                df_pecas = carregar_aba("PECAS")
                col_dt_p = encontrar_coluna(df_pecas, ["DATA", "Data"])
                col_resp_p = encontrar_coluna(df_pecas, ["E-MAILS A RESPONDER HOJE", "EMAILS A RESPONDER HOJE", "A RESPONDER HOJE", "RESPONDER"])
                col_media_p = encontrar_coluna(df_pecas, ["MÉDIA DIÁRIA", "MEDIA DIARIA", "Média"])
                col_trat_p = encontrar_coluna(df_pecas, ["EMAILS TRATADOS NO DIA ANTERIOR", "TRATADOS", "DIA ANTERIOR"])
                col_fora_p = encontrar_coluna(df_pecas, ["FORA DO PRAZO", "24 H", "24H"])

                if col_resp_p and col_media_p:
                    df_p_val = df_pecas[df_pecas[col_resp_p].notna()].copy()
                    if len(df_p_val) > 0:
                        linha_p = df_p_val.iloc[-1]
                        if col_dt_p:
                            dts_p = df_p_val[col_dt_p].apply(converter_data_pt)
                            match_hoje_p = df_p_val[dts_p == hoje]
                            if len(match_hoje_p) > 0:
                                linha_p = match_hoje_p.iloc[-1]

                        qtd_resp_p = converter_numero_pt(linha_p[col_resp_p])
                        media_p = converter_numero_pt(linha_p[col_media_p])
                        trat_p = converter_numero_pt(linha_p[col_trat_p]) if col_trat_p else None
                        fora_p = converter_numero_pt(linha_p[col_fora_p]) if col_fora_p else None
                        dt_p_txt = limpar_celula_texto(linha_p[col_dt_p]) if col_dt_p else ""

                        resp_fmt = f"{int(qtd_resp_p)}" if (qtd_resp_p is not None and qtd_resp_p.is_integer()) else (f"{qtd_resp_p:.1f}".replace(".", ",") if qtd_resp_p is not None else "-")
                        media_p_fmt = f"{media_p:.2f}".replace(".", ",") if media_p is not None else "-"

                        if qtd_resp_p is not None and media_p is not None and qtd_resp_p > media_p:
                            diff_p = qtd_resp_p - media_p
                            diff_p_fmt = f"{int(diff_p)}" if diff_p.is_integer() else f"{diff_p:.1f}".replace(".", ",")
                            cor_val_p = "#DC2626" if not st.session_state["tema_escuro"] else "#FCA5A5"
                            badge_p = f'<div class="teste-badge-alerta">🚨 Acima média (+{diff_p_fmt})</div>'
                        else:
                            cor_val_p = "#15803D" if not st.session_state["tema_escuro"] else "#4ADE80"
                            badge_p = '<div class="teste-badge-ok">✅ Dentro da média</div>'

                        detalhes_p = []
                        if trat_p is not None:
                            trat_fmt = f"{int(trat_p)}" if trat_p.is_integer() else f"{trat_p:.1f}".replace(".", ",")
                            detalhes_p.append(f'<div class="tmr-regiao-item"><span>Respondidos dia ant.:</span><b>{trat_fmt}</b></div>')
                        if fora_p is not None:
                            fora_fmt = f"{int(fora_p)}" if fora_p.is_integer() else f"{fora_p:.1f}".replace(".", ",")
                            cor_fp = ("#FCA5A5" if st.session_state["tema_escuro"] else "#DC2626") if fora_p > 0 else ("#4ADE80" if st.session_state["tema_escuro"] else "#15803D")
                            detalhes_p.append(f'<div class="tmr-regiao-item"><span>Fora prazo (24h):</span><b style="color:{cor_fp};">{fora_fmt}</b></div>')

                        extra_p_html = f'<div class="tmr-regiao-box">{"".join(detalhes_p)}</div>' if detalhes_p else ""
                        sub_dt_p = f" ({dt_p_txt})" if dt_p_txt else ""

                        st.markdown(f"""
                            <div class="kpi-card-sup">
                                <div>
                                    <div class="kpi-title">5. 📧 E-MAILS PEÇAS{sub_dt_p}</div>
                                    <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO}; color: {cor_val_p};">{resp_fmt}</div>
                                    <div class="kpi-sub">A responder vs Média: <b>{media_p_fmt}</b></div>
                                    {badge_p}
                                </div>
                                {extra_p_html}
                            </div>
                        """, unsafe_allow_html=True)
            except Exception as err_p:
                st.warning(f"Aba 'PEÇAS': {err_p}")

        def montar_lista_rcs_detalhada(df_sub, classe_item, msg_vazio, modo="geral"):
            if len(df_sub) == 0:
                return f'<div class="radar-empty">{msg_vazio}</div>'
            blocos = []
            for _, r_al in df_sub.iterrows():
                rc_num = limpar_celula_texto(r_al[col_rc]) if col_rc else "-"
                eh_doa_al = bool(r_al["_eh_doa"])
                pill_tipo = '<span class="radar-pill-doa">DOA</span>' if eh_doa_al else '<span class="radar-pill-ndoa">NÃO DOA</span>'
                cli_nm = limpar_celula_texto(r_al[col_cliente_r]) if col_cliente_r else "-"
                reg_nm = limpar_celula_texto(r_al[col_regiao_r]) if col_regiao_r else "-"
                st_nm = limpar_celula_texto(r_al[col_status_r]) if col_status_r else "-"
                acao_nm = limpar_celula_texto(r_al[col_acao]) if col_acao else "-"
                prod_nm = limpar_celula_texto(r_al[col_produto_r]) if col_produto_r else "-"
                falha_nm = limpar_celula_texto(r_al[col_previa]) if col_previa else "-"
                em_nm = limpar_celula_texto(r_al[col_emissao_r]) if col_emissao_r else "-"
                fim_nm = limpar_celula_texto(r_al[col_finalizacao]) if col_finalizacao else "-"
                lim_nm = limpar_celula_texto(r_al[col_limite]) if col_limite else "-"
                dias_num = r_al["Dias Resolução"]
                dias_v = limpar_celula_texto(dias_num)
                meta_reg = obter_meta_regiao_doa(reg_nm)

                if modo == "doa_atraso" and pd.notna(dias_num) and meta_reg is not None:
                    excesso = int(dias_num - meta_reg)
                    sub_prazo = f"Meta {reg_nm}: {meta_reg}d • +{excesso}d acima"
                elif modo == "doa_prazo" and pd.notna(dias_num) and meta_reg is not None:
                    restante = int(meta_reg - dias_num)
                    sub_prazo = f"Meta {reg_nm}: {meta_reg}d • Faltam {restante}d" if restante > 0 else f"Meta {reg_nm}: {meta_reg}d • Vence hoje"
                elif modo == "conc_atraso":
                    if eh_doa_al and pd.notna(dias_num) and meta_reg is not None:
                        sub_prazo = f"Fim: {fim_nm} • Meta DOA {reg_nm}: {meta_reg}d (+{int(dias_num - meta_reg)}d)"
                    else:
                        sub_prazo = f"Fim: {fim_nm} • Limite: {lim_nm}"
                else:
                    sub_prazo = f"Meta DOA: {meta_reg}d" if (eh_doa_al and meta_reg is not None) else (f"Limite: {lim_nm}" if lim_nm else "")

                linha_datas_conc = f" • 📅 Dir.: {html.escape(em_nm)} → Fim: {html.escape(fim_nm)}" if (modo == "conc_atraso" and em_nm) else ""
                linha_acao = f" • 🛠️ {html.escape(acao_nm)}" if acao_nm else ""

                blocos.append(
                    f'<div class="radar-item {classe_item}">'
                    f'<div>{pill_tipo}<span class="radar-num">RC {html.escape(rc_num)}</span> • <b>{html.escape(cli_nm)}</b> ({html.escape(reg_nm)})'
                    f'<span class="radar-pill-st">{html.escape(st_nm)}</span>{linha_datas_conc}'
                    f'<br><span style="font-size:15px; opacity:0.9;">📦 {html.escape(prod_nm[:44])} &nbsp;|&nbsp; ⚠️ {html.escape(falha_nm[:60])}{linha_acao}</span></div>'
                    f'<div style="text-align:right; white-space:nowrap;"><span class="radar-pill-qtd">{dias_v}d</span>'
                    f'<br><span style="font-size:13px; font-weight:800; opacity:0.9;">{html.escape(sub_prazo)}</span></div>'
                    f'</div>'
                )
            return f'<div class="radar-scroll-list">{"".join(blocos)}</div>'

        st.markdown(f"<hr style='margin: 8px 0 8px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">🎯 RADAR DOA — RECLAMAÇÕES DOA EM PROCESSO E SEUS PRAZOS</div>', unsafe_allow_html=True)

        df_doa_em_proc = df_sup_filtrado[(df_sup_filtrado["_eh_doa"]) & (~df_sup_filtrado["_concluido"])].copy()
        df_doa_proc_atraso = df_doa_em_proc[df_doa_em_proc["_prazo_status"] == "atraso_doa_aberto"].sort_values("Dias Resolução", ascending=False)
        df_doa_proc_no_prazo = df_doa_em_proc[df_doa_em_proc["_prazo_status"] != "atraso_doa_aberto"].sort_values("Dias Resolução", ascending=False)

        d_c1, d_c2 = st.columns(2) if not is_mobile else (st.container(), st.container())
        with d_c1:
            st.markdown(
                f'<div class="radar-col-card">'
                f'<div class="radar-header-a3"><span>🚨 DOA EM PROCESSO — FORA DO PRAZO</span><span>{len(df_doa_proc_atraso)}</span></div>'
                f'{montar_lista_rcs_detalhada(df_doa_proc_atraso, "radar-item-a3", "✅ Nenhuma RC DOA em processo fora do prazo!", modo="doa_atraso")}'
                f'</div>',
                unsafe_allow_html=True
            )
        with d_c2:
            st.markdown(
                f'<div class="radar-col-card">'
                f'<div class="radar-header-3w"><span>⏳ DOA EM PROCESSO — DENTRO DO PRAZO</span><span>{len(df_doa_proc_no_prazo)}</span></div>'
                f'{montar_lista_rcs_detalhada(df_doa_proc_no_prazo, "radar-item-3w", "Nenhuma RC DOA em processo no prazo neste filtro", modo="doa_prazo")}'
                f'</div>',
                unsafe_allow_html=True
            )

        st.markdown(f"<hr style='margin: 8px 0 8px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">⚠️ CONCLUÍDAS FORA DO PRAZO & PENDÊNCIAS NÃO DOA</div>', unsafe_allow_html=True)

        df_conc_fora_lista = df_sup_filtrado[df_sup_filtrado["_prazo_status"] == "atraso_concluido"].sort_values("Dias Resolução", ascending=False)
        df_nao_doa_atraso = df_sup_filtrado[df_sup_filtrado["_prazo_status"] == "atraso_nao_doa_aberto"].sort_values("Dias Resolução", ascending=False)

        c_f1, c_f2 = st.columns(2) if not is_mobile else (st.container(), st.container())
        with c_f1:
            st.markdown(
                f'<div class="radar-col-card">'
                f'<div class="radar-header-3w"><span>⚠️ CONCLUÍDAS FORA DO PRAZO (DOA & NÃO DOA)</span><span>{len(df_conc_fora_lista)}</span></div>'
                f'{montar_lista_rcs_detalhada(df_conc_fora_lista, "radar-item-3w", "✅ Nenhuma RC concluída fora do prazo neste filtro", modo="conc_atraso")}'
                f'</div>',
                unsafe_allow_html=True
            )
        with c_f2:
            st.markdown(
                f'<div class="radar-col-card">'
                f'<div class="radar-header-acomp"><span>📌 NÃO DOA EM PROCESSO FORA DO PRAZO</span><span>{len(df_nao_doa_atraso)}</span></div>'
                f'{montar_lista_rcs_detalhada(df_nao_doa_atraso, "radar-item-acomp", "✅ Nenhuma RC Não DOA em processo fora do prazo", modo="geral")}'
                f'</div>',
                unsafe_allow_html=True
            )

        st.markdown(f"<hr style='margin: 8px 0 8px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">🌎 RADAR DE RCs — POR REGIÃO (TMR DOA vs. META REGIONAL)</div>', unsafe_allow_html=True)

        if col_regiao_r and col_regiao_r in df_sup_filtrado.columns:
            df_reg_valid = df_sup_filtrado.copy()
            df_reg_valid["_reg_exib"] = df_reg_valid[col_regiao_r].fillna("Sem Região").astype(str).str.strip().replace("", "Sem Região")
            regioes_unicas = sorted(df_reg_valid["_reg_exib"].unique().tolist())

            if regioes_unicas:
                cols_reg_cards = st.columns(min(len(regioes_unicas), 4)) if not is_mobile else [st.container() for _ in regioes_unicas]
                for idx_rg, reg_titulo in enumerate(regioes_unicas):
                    col_destino = cols_reg_cards[idx_rg % len(cols_reg_cards)]
                    df_sub_reg = df_reg_valid[df_reg_valid["_reg_exib"] == reg_titulo].sort_values("Dias Resolução", ascending=False)

                    meta_reg_num = obter_meta_regiao_doa(reg_titulo)
                    df_doa_rg = df_sub_reg[df_sub_reg["_eh_doa"]]
                    tmr_rg = df_doa_rg["Dias Resolução"].dropna().mean() if len(df_doa_rg) > 0 else np.nan

                    if pd.notna(tmr_rg) and meta_reg_num is not None:
                        tmr_rg_fmt = f"{tmr_rg:.1f}".replace(".", ",") + "d"
                        info_meta_hdr = f" • TMR: {tmr_rg_fmt} (Meta {meta_reg_num}d)"
                        classe_hdr_rg = "radar-header-a3" if tmr_rg > meta_reg_num else "radar-header-ok"
                        classe_it_rg = "radar-item-a3" if tmr_rg > meta_reg_num else "radar-item-ok"
                    elif pd.notna(tmr_rg):
                        tmr_rg_fmt = f"{tmr_rg:.1f}".replace(".", ",") + "d"
                        info_meta_hdr = f" • TMR: {tmr_rg_fmt}"
                        classe_hdr_rg = "radar-header-acomp"
                        classe_it_rg = "radar-item-acomp"
                    else:
                        info_meta_hdr = ""
                        classe_hdr_rg = "radar-header-acomp"
                        classe_it_rg = "radar-item-acomp"

                    with col_destino:
                        st.markdown(
                            f'<div class="radar-col-card">'
                            f'<div class="{classe_hdr_rg}"><span>🌎 {html.escape(reg_titulo)}{info_meta_hdr}</span><span>{len(df_sub_reg)}</span></div>'
                            f'{montar_lista_rcs_detalhada(df_sub_reg, classe_it_rg, "Nenhuma RC nesta região", modo="geral")}'
                            f'</div>',
                            unsafe_allow_html=True
                        )

        st.markdown(f"<hr style='margin: 10px 0 10px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
        st.markdown('<div class="section-title">PLANILHA COMPLETA DE RECLAMAÇÕES (CLIQUE NO CABEÇALHO DAS COLUNAS PARA FILTRAR / ORDENAR)</div>', unsafe_allow_html=True)

        df_tab_sup = df_sup_filtrado.copy()
        df_tab_sup["Status Prazo"] = df_tab_sup["_prazo_status"].map({
            "atraso_doa_aberto": "🚨 DOA fora prazo",
            "atraso_nao_doa_aberto": "🚨 Fora prazo",
            "atraso_concluido": "⚠️ Concl. fora prazo",
            "ok": "✅ No prazo",
            "normal": "✅ No prazo",
        }).fillna("✅ No prazo")

        ordem_sup = [
            col_rc,
            col_emissao_r,
            col_doa,
            col_status_r,
            "Dias Resolução",
            "Status Prazo",
            col_limite,
            col_finalizacao,
            col_acao,
            col_retorno,
            col_cliente_r,
            col_regiao_r,
            col_produto_r,
            col_previa,
            col_nf,
        ]
        cols_sup_principais = [c for c in ordem_sup if c and c in df_tab_sup.columns]
        if is_mobile:
            cols_sup_exibir = cols_sup_principais[:9]
        else:
            cols_sup_restantes = [
                c for c in df_tab_sup.columns
                if not str(c).startswith("_") and c not in cols_sup_principais and c != col_total_dias
            ]
            cols_sup_exibir = cols_sup_principais + cols_sup_restantes

        cols_unicas_sup = []
        vistos_sup = set()
        for c in cols_sup_exibir:
            if c not in vistos_sup:
                cols_unicas_sup.append(c)
                vistos_sup.add(c)

        df_sup_exibir = df_tab_sup[cols_unicas_sup].copy().reset_index(drop=True)
        df_sup_exibir = df_sup_exibir.map(limpar_celula_texto)
        prazos_sup_idx = df_tab_sup["_prazo_status"].reset_index(drop=True)

        def estilizar_linhas_sup(row):
            p_st = prazos_sup_idx.loc[row.name]
            if p_st in ["atraso_doa_aberto", "atraso_nao_doa_aberto"]:
                return [f"background-color: {COR_TABELA_ATRASO_BG}; color: {COR_TABELA_ATRASO_TXT}; font-weight: bold; font-size: 16.5px;"] * len(row)
            bg_linha = "#030A26" if row.name % 2 == 0 else "#0A153A"
            return [f"background-color: {bg_linha}; color: #FFFFFF; font-size: 16.5px;"] * len(row)

        styler_sup = (
            df_sup_exibir.style
            .apply(estilizar_linhas_sup, axis=1)
            .set_table_styles([
                {"selector": "th", "props": [("background-color", "#030A26"), ("color", "#F5B800"), ("font-weight", "bold"), ("font-size", "16.5px")]}
            ])
        )

        ev_tab_sup = st.dataframe(
            styler_sup,
            height=420,
            use_container_width=True,
            hide_index=True,
            on_select="rerun",
            selection_mode="single-row",
            key="tabela_reclamacoes_interativa"
        )
        if ev_tab_sup and col_rc:
            rows_sel_s = ev_tab_sup.selection.rows
            sig_tab_s = str(rows_sel_s[0]) if rows_sel_s else None
            if sig_tab_s != st.session_state.get("_last_val_tabela_reclamacoes_interativa"):
                st.session_state["_last_val_tabela_reclamacoes_interativa"] = sig_tab_s
                if sig_tab_s is not None:
                    rc_clicada = str(df_sup_exibir.loc[rows_sel_s[0], col_rc]).strip()
                    st.session_state["sup_filtro_rc"] = None if st.session_state["sup_filtro_rc"] == rc_clicada else rc_clicada
                    st.rerun()

    except Exception as e:
        st.error(f"Erro ao carregar a aba RECLAMAÇÕES: {e}")

# ==========================================
# PÁGINA 4: CUSTOS
# ==========================================
elif pagina == "Custos":
    try:
        df_custos = carregar_aba("CUSTOS")

        col_gar_acum = encontrar_coluna(df_custos, ["CUSTOS GARANTIA ACUMULADO", "GARANTIA ACUMULADO"])
        col_gar_lim = encontrar_coluna(df_custos, ["LIMITE MENSAL GARANTIA", "LIMITE GARANTIA"])
        col_uso_acum = encontrar_coluna(df_custos, ["USO E CONSUMO ACUMULADO", "CONSUMO ACUMULADO"])
        col_uso_lim = encontrar_coluna(df_custos, ["LIMITE MENSAL USO E CONSUMO", "LIMITE USO E CONSUMO"])
        col_ptgm_acum = encontrar_coluna(df_custos, ["PTGM ACUMULADO", "PTGM"])
        col_ptgm_lim = encontrar_coluna(df_custos, ["VALOR LIMITE", "LIMITE PTGM"])

        df_c_valido = df_custos.dropna(how="all").copy()
        if len(df_c_valido) == 0:
            st.warning("A aba '2 - CUSTOS' não possui valores preenchidos.")
        else:
            linha_c = df_c_valido.iloc[-1]

            gar_acum = converter_numero_pt(linha_c[col_gar_acum]) if col_gar_acum else 0.0
            gar_lim = converter_numero_pt(linha_c[col_gar_lim]) if col_gar_lim else 0.0
            uso_acum = converter_numero_pt(linha_c[col_uso_acum]) if col_uso_acum else 0.0
            uso_lim = converter_numero_pt(linha_c[col_uso_lim]) if col_uso_lim else 0.0
            ptgm_acum = converter_numero_pt(linha_c[col_ptgm_acum]) if col_ptgm_acum else 0.0
            ptgm_lim = converter_numero_pt(linha_c[col_ptgm_lim]) if col_ptgm_lim else 0.0

            itens_custo = [
                {
                    "titulo": "🛡️ CUSTOS GARANTIA",
                    "nome_curto": "Custos Garantia",
                    "acumulado": gar_acum or 0.0,
                    "limite": gar_lim or 0.0,
                },
                {
                    "titulo": "🧰 USO E CONSUMO",
                    "nome_curto": "Uso e Consumo",
                    "acumulado": uso_acum or 0.0,
                    "limite": uso_lim or 0.0,
                },
                {
                    "titulo": "📦 PTGM",
                    "nome_curto": "PTGM",
                    "acumulado": ptgm_acum or 0.0,
                    "limite": ptgm_lim or 0.0,
                },
            ]

            cols_kpi_c = st.columns(3) if not is_mobile else (st.container(), st.container(), st.container())

            for idx_c, item in enumerate(itens_custo):
                acum = item["acumulado"]
                lim = item["limite"]
                pct = (acum / lim * 100.0) if lim > 0 else 0.0
                saldo = lim - acum
                pct_barra = min(pct, 100.0)

                if lim > 0 and acum > lim:
                    cor_val = "#FCA5A5" if st.session_state["tema_escuro"] else "#DC2626"
                    cor_barra = "#DC2626"
                    excesso_txt = formatar_moeda_br(abs(saldo))
                    badge_html = f'<div class="teste-badge-alerta">🚨 LIMITE ULTRAPASSADO (+{excesso_txt})</div>'
                    saldo_html = f"Excedido em: <b style='color:{cor_val};'>{excesso_txt}</b> ({pct:.1f}%)"
                elif pct >= 85.0:
                    cor_val = "#F5B800" if st.session_state["tema_escuro"] else "#B45309"
                    cor_barra = "#F5B800"
                    saldo_txt = formatar_moeda_br(saldo)
                    badge_html = f'<div class="teste-badge-warn">⚠️ Atenção: {pct:.1f}% do limite mensal</div>'
                    saldo_html = f"Saldo restante: <b>{saldo_txt}</b> ({pct:.1f}%)"
                else:
                    cor_val = "#4ADE80" if st.session_state["tema_escuro"] else "#15803D"
                    cor_barra = "#16A34A"
                    saldo_txt = formatar_moeda_br(saldo)
                    badge_html = f'<div class="teste-badge-ok">✅ Dentro do limite ({pct:.1f}%)</div>'
                    saldo_html = f"Saldo disponível: <b>{saldo_txt}</b>"

                with cols_kpi_c[idx_c]:
                    st.markdown(f"""
                        <div class="kpi-card">
                            <div class="kpi-title">{item['titulo']}</div>
                            <div class="kpi-value" style="font-size: {'42px' if is_mobile else '54px'}; color: {cor_val};">{formatar_moeda_br(acum)}</div>
                            <div class="kpi-sub">Limite mensal: <b>{formatar_moeda_br(lim)}</b></div>
                            <div class="custo-prog-track">
                                <div class="custo-prog-fill" style="width: {pct_barra:.1f}%; background-color: {cor_barra};"></div>
                            </div>
                            <div class="kpi-sub">{saldo_html}</div>
                            {badge_html}
                        </div>
                    """, unsafe_allow_html=True)

            st.markdown(f"<hr style='margin: 10px 0 12px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)

            cg1, cg2 = st.columns([1.35, 1.0]) if not is_mobile else (st.container(), st.container())

            with cg1:
                st.markdown('<div class="section-title">ACUMULADO vs. LIMITE MENSAL (R$)</div>', unsafe_allow_html=True)
                nomes_cat = [it["nome_curto"] for it in itens_custo]
                vals_acum = [it["acumulado"] for it in itens_custo]
                vals_lim = [it["limite"] for it in itens_custo]
                y_max_c = max(vals_acum + vals_lim) * 1.32 if (vals_acum + vals_lim) else 100

                cores_barras_acum = [
                    "#DC2626" if (it["limite"] > 0 and it["acumulado"] > it["limite"]) else COR_BARRA_PADRAO
                    for it in itens_custo
                ]

                fig_c_comp = go.Figure()
                fig_c_comp.add_trace(go.Bar(
                    name="Acumulado",
                    x=nomes_cat,
                    y=vals_acum,
                    marker=dict(color=cores_barras_acum, line=dict(color="#F5B800", width=0.8)),
                    text=[formatar_moeda_br(v) for v in vals_acum],
                    textposition="outside",
                    cliponaxis=False,
                    textfont=dict(color=COR_TEXTO_GERAL, size=FONT_BARRA_PLOT, weight="bold")
                ))
                fig_c_comp.add_trace(go.Bar(
                    name="Limite Mensal",
                    x=nomes_cat,
                    y=vals_lim,
                    marker=dict(color="#F5B800", line=dict(color="#030A26", width=0.8)),
                    text=[formatar_moeda_br(v) for v in vals_lim],
                    textposition="outside",
                    cliponaxis=False,
                    textfont=dict(color=COR_HIST_META_TXT, size=FONT_BARRA_PLOT, weight="bold")
                ))
                fig_c_comp.update_layout(
                    barmode="group",
                    bargap=0.24,
                    bargroupgap=0.08,
                    height=360,
                    margin=dict(l=16, r=16, t=54, b=38),
                    plot_bgcolor=COR_PLOT_BG,
                    paper_bgcolor=COR_PLOT_BG,
                    yaxis=dict(
                        range=[0, y_max_c],
                        gridcolor=COR_CARD_BORDA,
                        tickfont=dict(color=COR_TEXTO_GERAL, size=FONT_EIXO_PLOT, weight="bold")
                    ),
                    xaxis=dict(
                        tickfont=dict(color=COR_TEXTO_GERAL, size=FONT_EIXO_PLOT, weight="bold")
                    ),
                    legend=dict(
                        orientation="h",
                        yanchor="bottom", y=1.02,
                        xanchor="center", x=0.5,
                        font=dict(color=COR_TEXTO_GERAL, size=16, weight="bold")
                    )
                )
                st.plotly_chart(fig_c_comp, use_container_width=True, key="chart_custos_comp")

            with cg2:
                st.markdown('<div class="section-title">% CONSUMIDO DO LIMITE MENSAL</div>', unsafe_allow_html=True)
                pcts_lista = [
                    round((it["acumulado"] / it["limite"] * 100.0), 1) if it["limite"] > 0 else 0.0
                    for it in itens_custo
                ]
                cores_pct = [
                    "#DC2626" if p > 100 else ("#F5B800" if p >= 85 else "#16A34A")
                    for p in pcts_lista
                ]
                x_max_pct = max(max(pcts_lista) * 1.32, 120)

                fig_c_pct = go.Figure()
                fig_c_pct.add_trace(go.Bar(
                    x=pcts_lista,
                    y=nomes_cat,
                    orientation="h",
                    marker_color=cores_pct,
                    text=[f"{p:.1f}%".replace(".", ",") for p in pcts_lista],
                    textposition="outside",
                    cliponaxis=False,
                    textfont=dict(color=COR_TEXTO_GERAL, size=FONT_BARRA_PLOT, weight="bold")
                ))
                fig_c_pct.add_vline(
                    x=100,
                    line_width=3,
                    line_dash="dash",
                    line_color="#DC2626",
                    annotation_text="Teto 100%",
                    annotation_position="top right",
                    annotation_font=dict(color="#DC2626", size=15, weight="bold")
                )
                fig_c_pct.update_layout(
                    height=360,
                    margin=dict(l=12, r=45, t=54, b=38),
                    plot_bgcolor=COR_PLOT_BG,
                    paper_bgcolor=COR_PLOT_BG,
                    xaxis=dict(
                        range=[0, x_max_pct],
                        gridcolor=COR_CARD_BORDA,
                        ticksuffix="%",
                        tickfont=dict(color=COR_TEXTO_GERAL, size=FONT_EIXO_PLOT, weight="bold")
                    ),
                    yaxis=dict(
                        autorange="reversed",
                        tickfont=dict(color=COR_TEXTO_GERAL, size=FONT_EIXO_PLOT, weight="bold")
                    )
                )
                st.plotly_chart(fig_c_pct, use_container_width=True, key="chart_custos_pct")

    except Exception as e:
        st.error(f"Erro ao carregar a aba 2 - CUSTOS: {e}")

# ==========================================
# PÁGINA 5: APONTAMENTOS
# ==========================================
elif pagina == "Apontamentos":
    if "apont_pagina_idx" not in st.session_state:
        st.session_state["apont_pagina_idx"] = 0

    try:
        registros_apont, nomes_dias = carregar_apontamentos_com_cores()

        if not registros_apont:
            st.warning("Nenhum apontamento encontrado na aba 'APONTAMENTOS'.")
        else:
            df_ap = pd.DataFrame(registros_apont)

            total_itens_ap = len(df_ap)
            qtd_3w_aberto_ap = int((df_ap["StatusAcao"] == "3W ABERTO").sum())
            qtd_abrir_3w_ap = int((df_ap["StatusAcao"] == "Abrir 3W").sum())
            qtd_abrir_a3_ap = int((df_ap["StatusAcao"] == "A3 de resolução de problemas").sum())

            ak1, ak2, ak3, ak4 = st.columns(4) if not is_mobile else (st.container(), st.container(), st.container(), st.container())
            with ak1:
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">📋 DESVIOS APONTADOS</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO};">{total_itens_ap}</div>
                        <div class="kpi-sub">Ocorrências (X): <b>{int(df_ap['Qtd'].sum())}</b></div>
                    </div>
                """, unsafe_allow_html=True)
            with ak2:
                cor_a3 = "#FCA5A5" if st.session_state["tema_escuro"] else "#DC2626"
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">🔴 A3 DE RESOLUÇÃO DE PROBLEMAS</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO}; color: {cor_a3};">{qtd_abrir_a3_ap}</div>
                        <div class="kpi-sub">Gatilho: <b>≥ 10 ocorrências</b></div>
                    </div>
                """, unsafe_allow_html=True)
            with ak3:
                cor_3w = "#F59E0B" if st.session_state["tema_escuro"] else "#D97706"
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">🟠 ABRIR 3W (PENDENTE)</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO}; color: {cor_3w};">{qtd_abrir_3w_ap}</div>
                        <div class="kpi-sub">Gatilho: <b>5 a 9 ocorrências</b></div>
                    </div>
                """, unsafe_allow_html=True)
            with ak4:
                cor_3w_ok = "#4ADE80" if st.session_state["tema_escuro"] else "#15803D"
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">🟢 3W ABERTO</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO}; color: {cor_3w_ok};">{qtd_3w_aberto_ap}</div>
                        <div class="kpi-sub">Já cadastrados na aba 3W</div>
                    </div>
                """, unsafe_allow_html=True)

            st.markdown('<div class="section-title">RADAR DE SITUAÇÕES E AÇÕES</div>', unsafe_allow_html=True)

            df_a3_lista = df_ap[df_ap["StatusAcao"] == "A3 de resolução de problemas"].sort_values(["Qtd", "Item"], ascending=[False, True])
            df_abrir_3w_lista = df_ap[df_ap["StatusAcao"] == "Abrir 3W"].sort_values(["Qtd", "Item"], ascending=[False, True])
            df_3w_aberto_lista = df_ap[df_ap["StatusAcao"] == "3W ABERTO"].sort_values(["Qtd", "Item"], ascending=[False, True])
            df_acomp_lista = df_ap[df_ap["StatusAcao"] == "em acompanhamento"].sort_values(["Qtd", "Item"], ascending=[False, True])

            def montar_lista_radar(df_sub, classe_item, msg_vazio):
                if len(df_sub) == 0:
                    return f'<div class="radar-empty">{msg_vazio}</div>'
                blocos = []
                for _, r_it in df_sub.iterrows():
                    blocos.append(
                        f'<div class="radar-item {classe_item}">'
                        f'<div><span class="radar-num">#{r_it["Item"]}</span> {html.escape(r_it["Descrição"])}</div>'
                        f'<span class="radar-pill-qtd">{r_it["Qtd"]}x</span>'
                        f'</div>'
                    )
                return f'<div class="radar-scroll-list">{"".join(blocos)}</div>'

            r_top1, r_top2 = st.columns(2) if not is_mobile else (st.container(), st.container())
            with r_top1:
                st.markdown(
                    f'<div class="radar-col-card">'
                    f'<div class="radar-header-a3"><span>🔴 A3 DE RESOLUÇÃO DE PROBLEMAS</span><span>{len(df_a3_lista)}</span></div>'
                    f'{montar_lista_radar(df_a3_lista, "radar-item-a3", "✅ Nenhum desvio em nível A3")}'
                    f'</div>',
                    unsafe_allow_html=True
                )
            with r_top2:
                st.markdown(
                    f'<div class="radar-col-card">'
                    f'<div class="radar-header-3w"><span>🟠 ABRIR 3W</span><span>{len(df_abrir_3w_lista)}</span></div>'
                    f'{montar_lista_radar(df_abrir_3w_lista, "radar-item-3w", "✅ Nenhum 3W pendente de abertura")}'
                    f'</div>',
                    unsafe_allow_html=True
                )

            r_bot1, r_bot2 = st.columns(2) if not is_mobile else (st.container(), st.container())
            with r_bot1:
                st.markdown(
                    f'<div class="radar-col-card">'
                    f'<div class="radar-header-ok"><span>🟢 3W ABERTO</span><span>{len(df_3w_aberto_lista)}</span></div>'
                    f'{montar_lista_radar(df_3w_aberto_lista, "radar-item-ok", "Nenhum plano 3W ativo")}'
                    f'</div>',
                    unsafe_allow_html=True
                )
            with r_bot2:
                st.markdown(
                    f'<div class="radar-col-card">'
                    f'<div class="radar-header-acomp"><span>🔵 EM ACOMPANHAMENTO</span><span>{len(df_acomp_lista)}</span></div>'
                    f'{montar_lista_radar(df_acomp_lista, "radar-item-acomp", "Nenhum item em acompanhamento")}'
                    f'</div>',
                    unsafe_allow_html=True
                )

            st.markdown(f"<hr style='margin: 10px 0 10px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
            st.markdown('<div class="section-title">MATRIZ DE APONTAMENTOS DIÁRIOS</div>', unsafe_allow_html=True)

            ap_b1, ap_b2, ap_b3, ap_b4 = st.columns([1.3, 1.15, 0.9, 0.95])
            with ap_b1:
                busca_ap = st.text_input(
                    "Buscar desvio",
                    placeholder="🔎 Filtrar descrição...",
                    label_visibility="collapsed"
                )
            with ap_b2:
                filtro_gatilho = st.selectbox(
                    "Filtro gatilho",
                    options=[
                        "Todos os apontamentos",
                        "Pendentes de Ação (Abrir 3W / A3)",
                        "A3 de resolução de problemas",
                        "Abrir 3W",
                        "3W ABERTO",
                        "em acompanhamento",
                    ],
                    index=0,
                    label_visibility="collapsed"
                )
            with ap_b3:
                ordenar_ap = st.selectbox(
                    "Ordenar",
                    options=["Mais Críticos Primeiro", "Item (1..N)"],
                    index=0,
                    label_visibility="collapsed"
                )
            with ap_b4:
                bloco_dias_sel = st.selectbox(
                    "Dias exibidos",
                    options=["Dias 1 a 15", "Dias 16 a 30", "Todos (1 a 30)"],
                    index=0,
                    label_visibility="collapsed"
                )

            df_ap_filt = df_ap.copy()
            if busca_ap.strip():
                termo_norm = normalizar_texto_sem_acento(busca_ap)
                df_ap_filt = df_ap_filt[
                    df_ap_filt["Descrição"].apply(lambda t: termo_norm in normalizar_texto_sem_acento(t))
                ]

            if filtro_gatilho == "Pendentes de Ação (Abrir 3W / A3)":
                df_ap_filt = df_ap_filt[df_ap_filt["StatusAcao"].isin(["Abrir 3W", "A3 de resolução de problemas"])]
            elif filtro_gatilho != "Todos os apontamentos":
                df_ap_filt = df_ap_filt[df_ap_filt["StatusAcao"] == filtro_gatilho]

            if ordenar_ap == "Mais Críticos Primeiro":
                df_ap_filt = df_ap_filt.sort_values(["Prioridade", "Qtd", "Item"], ascending=[True, False, True]).reset_index(drop=True)
            else:
                df_ap_filt = df_ap_filt.sort_values("Item", ascending=True).reset_index(drop=True)

            linhas_por_pag = 8
            total_linhas_ap = len(df_ap_filt)
            total_pags_ap = max(1, (total_linhas_ap + linhas_por_pag - 1) // linhas_por_pag)

            if st.session_state["apont_pagina_idx"] >= total_pags_ap:
                st.session_state["apont_pagina_idx"] = 0

            pag_c1, pag_c2, pag_c3 = st.columns([1.0, 1.4, 1.0])
            with pag_c1:
                if st.button("⬆ LINHAS ANTERIORES (SUBIR)", key="btn_ap_prev", disabled=(st.session_state["apont_pagina_idx"] == 0), use_container_width=True):
                    st.session_state["apont_pagina_idx"] = max(0, st.session_state["apont_pagina_idx"] - 1)
                    st.rerun()
            with pag_c2:
                ini_r = st.session_state["apont_pagina_idx"] * linhas_por_pag
                fim_r = min(ini_r + linhas_por_pag, total_linhas_ap)
                st.markdown(
                    f'<div class="page-indicator-box">📄 Exibindo linhas {ini_r + 1 if total_linhas_ap > 0 else 0} a {fim_r} de {total_linhas_ap} &nbsp;(Página {st.session_state["apont_pagina_idx"] + 1}/{total_pags_ap})</div>',
                    unsafe_allow_html=True
                )
            with pag_c3:
                if st.button("⬇ PRÓXIMAS LINHAS (DESCER)", key="btn_ap_next", disabled=(st.session_state["apont_pagina_idx"] >= total_pags_ap - 1), use_container_width=True):
                    st.session_state["apont_pagina_idx"] = min(total_pags_ap - 1, st.session_state["apont_pagina_idx"] + 1)
                    st.rerun()

            df_ap_pagina = df_ap_filt.iloc[ini_r:fim_r]

            indices_dias_visiveis = []
            for i_d, d_lbl in enumerate(nomes_dias):
                d_num = int(d_lbl) if d_lbl.isdigit() else 0
                if bloco_dias_sel == "Dias 1 a 15" and not (1 <= d_num <= 15):
                    continue
                if bloco_dias_sel == "Dias 16 a 30" and not (16 <= d_num <= 30):
                    continue
                indices_dias_visiveis.append((i_d, d_lbl))

            ths_dias = []
            for _, d_lbl in indices_dias_visiveis:
                if d_lbl == "5":
                    ths_dias.append('<th style="background-color:#D97706; color:#FFFFFF; min-width:38px;">5</th>')
                elif d_lbl == "10":
                    ths_dias.append('<th style="background-color:#DC2626; color:#FFFFFF; min-width:38px;">10</th>')
                else:
                    ths_dias.append(f'<th style="min-width:34px;">{html.escape(d_lbl)}</th>')

            linhas_ap_html = []
            for _, row_ap in df_ap_pagina.iterrows():
                st_acao = row_ap["StatusAcao"]
                qtd_val = row_ap["Qtd"]

                if st_acao == "A3 de resolução de problemas":
                    badge_g = '<span class="apont-badge-a3">🔴 A3 de resolução de problemas</span>'
                    cor_prog = "#DC2626"
                elif st_acao == "3W ABERTO":
                    badge_g = '<span class="apont-badge-3w-aberto">🟢 3W ABERTO</span>'
                    cor_prog = "#22C55E"
                elif st_acao == "Abrir 3W":
                    badge_g = '<span class="apont-badge-3w">🟠 Abrir 3W</span>'
                    cor_prog = "#F59E0B"
                else:
                    badge_g = '<span class="apont-badge-ok">em acompanhamento</span>'
                    cor_prog = "#38BDF8"

                pct_prog = min(int((qtd_val / 10.0) * 100), 100)
                barra_html = (
                    f'<div class="apont-prog-wrap" title="{qtd_val}/10 ocorrências">'
                    f'<div class="apont-prog-bar" style="width:{pct_prog}%; background-color:{cor_prog};"></div>'
                    f'</div>'
                )

                tds_dias = []
                marc_lista = row_ap["Marcacoes"]
                for i_d, _ in indices_dias_visiveis:
                    eh_x, tipo_cor = marc_lista[i_d] if i_d < len(marc_lista) else (False, "")
                    txt_x = "X" if eh_x else ""
                    if tipo_cor == "A3":
                        tds_dias.append(f'<td style="background-color:#DC2626; color:#FFFFFF; font-weight:900; text-align:center;">{txt_x}</td>')
                    elif tipo_cor == "3W":
                        tds_dias.append(f'<td style="background-color:#D97706; color:#FFFFFF; font-weight:900; text-align:center;">{txt_x}</td>')
                    else:
                        tds_dias.append(f'<td style="text-align:center; font-weight:900;">{txt_x}</td>')

                linha_tr = (
                    f'<tr>'
                    f'<td style="text-align:center; color:#F5B800; font-weight:900; min-width:56px;">{row_ap["Item"]}</td>'
                    f'<td style="min-width:340px; font-weight:700;">{html.escape(row_ap["Descrição"])}</td>'
                    f'<td style="text-align:center; font-weight:900; font-size:21px;">{qtd_val}</td>'
                    f'<td style="text-align:center;">{barra_html}</td>'
                    f'<td style="text-align:center; white-space:nowrap;">{badge_g}</td>'
                    f'{"".join(tds_dias)}'
                    f'</tr>'
                )
                linhas_ap_html.append(linha_tr)

            tabela_ap_html = (
                f'<div class="matriz-wrapper" tabindex="0">'
                f'<table class="apont-table">'
                f'<thead><tr>'
                f'<th style="min-width:56px;">Item</th>'
                f'<th style="text-align:left; min-width:340px;">Descrição do Desvio</th>'
                f'<th style="min-width:75px;">Total</th>'
                f'<th style="min-width:125px;">Meta (10)</th>'
                f'<th style="min-width:240px;">Status / Ação</th>'
                f'{"".join(ths_dias)}'
                f'</tr></thead>'
                f'<tbody>{"".join(linhas_ap_html)}</tbody>'
                f'</table></div>'
            )
            st.markdown(tabela_ap_html, unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Erro ao carregar a aba APONTAMENTOS: {e}")

# ==========================================
# PÁGINA 6: 3W (3W DEPARTAMENTO + 3W EXTERNO)
# ==========================================
elif pagina == "3W":
    for key in ["w3_filtro_area", "w3_filtro_resp"]:
        if key not in st.session_state:
            st.session_state[key] = None
    if "w3_pagina_idx" not in st.session_state:
        st.session_state["w3_pagina_idx"] = 0

    def limpar_filtros_w3():
        st.session_state["w3_filtro_area"] = None
        st.session_state["w3_filtro_resp"] = None
        st.session_state["w3_pagina_idx"] = 0
        for ck in ["chart_w3_area", "chart_w3_resp"]:
            st.session_state.pop(f"_last_val_{ck}", None)

    def _preparar_df_w3(df_raw, origem_label):
        c_prob = encontrar_coluna(df_raw, ["PROBLEMA", "Problema", "DESVIO"])
        c_area = encontrar_coluna(df_raw, ["ÁREA", "AREA", "Área", "Setor", "RESPONSÁVEL ÁREA"])
        c_acao = encontrar_coluna(df_raw, ["AÇÃO", "ACAO", "Ação", "PLANO DE AÇÃO"])
        c_resp = encontrar_coluna(df_raw, ["RESPONSÁVEL", "RESPONSAVEL", "Responsável", "DONO"])
        c_ini = encontrar_coluna(df_raw, ["INÍCIO", "INICIO", "Início", "Data Início"])
        c_fim = encontrar_coluna(df_raw, ["FIM", "Fim", "Prazo", "Data Fim"])
        c_status = encontrar_coluna(df_raw, ["STATUS", "Status", "Situação"])

        df_p = df_raw.copy()
        if c_prob:
            df_p = df_p[df_p[c_prob].notna()].copy()
            df_p = df_p[df_p[c_prob].astype(str).str.strip() != ""].copy()

        hoje_ref = pd.Timestamp.now().normalize()
        dt_i = df_p[c_ini].apply(converter_data_pt) if c_ini else pd.Series(pd.NaT, index=df_p.index)
        dt_f = df_p[c_fim].apply(converter_data_pt) if c_fim else pd.Series(pd.NaT, index=df_p.index)

        out = pd.DataFrame(index=df_p.index)
        out["Origem"] = origem_label
        out["Problema"] = df_p[c_prob].apply(limpar_celula_texto) if c_prob else ""
        out["Área"] = df_p[c_area].apply(limpar_celula_texto) if c_area else ""
        out["Ação"] = df_p[c_acao].apply(limpar_celula_texto) if c_acao else ""
        out["Responsável"] = df_p[c_resp].apply(limpar_celula_texto) if c_resp else ""
        out["Início"] = df_p[c_ini].apply(limpar_celula_texto) if c_ini else ""
        out["Fim"] = df_p[c_fim].apply(limpar_celula_texto) if c_fim else ""
        out["StatusOrig"] = df_p[c_status].apply(limpar_celula_texto) if c_status else ""
        out["Dias Úteis"] = [
            contar_dias_uteis_entre(dt_i.loc[i], dt_f.loc[i])
            if (pd.notna(dt_i.loc[i]) and pd.notna(dt_f.loc[i])) else np.nan
            for i in df_p.index
        ]

        estados = []
        for i in df_p.index:
            st_raw = normalizar_texto_sem_acento(out.loc[i, "StatusOrig"])
            if "CONCLU" in st_raw or "FINALIZ" in st_raw:
                estados.append("Concluído")
            elif pd.notna(dt_f.loc[i]) and hoje_ref > dt_f.loc[i]:
                estados.append("Em Atraso")
            else:
                estados.append("Em Andamento")
        out["_estado_w3"] = estados
        return out

    try:
        lista_dfs_w3 = []
        erro_w3_ext = None
        try:
            df_w3_int_raw = carregar_aba("W3", sheet_id_override=SHEET_ID)
            lista_dfs_w3.append(_preparar_df_w3(df_w3_int_raw, "3W Departamento"))
        except Exception as e_int:
            st.warning(f"Aba '3W': {e_int}")

        try:
            df_w3_ext_raw = carregar_aba("W3_EXTERNO")
            lista_dfs_w3.append(_preparar_df_w3(df_w3_ext_raw, "3W Externo"))
        except Exception as e_ext:
            erro_w3_ext = str(e_ext)

        if not lista_dfs_w3:
            st.error("Nenhuma aba 3W pôde ser carregada.")
        else:
            df_w3 = pd.concat(lista_dfs_w3, ignore_index=True)

            if erro_w3_ext:
                st.info(f"ℹ️ Aba '3W EXTERNO' ainda não conectada ({erro_w3_ext}). Verifique `SHEET_ID_REV2`.")

            w3_b0, w3_b1, w3_b2, w3_b3, w3_b4 = st.columns([1.2, 1.45, 0.9, 0.85, 0.6])
            with w3_b0:
                filtro_origem_w3 = st.selectbox(
                    "Origem 3W",
                    options=["Todos (Departamento + Externo)", "3W Departamento", "3W Externo"],
                    index=0,
                    label_visibility="collapsed"
                )
            with w3_b1:
                busca_w3 = st.text_input(
                    "Buscar 3W",
                    placeholder="🔎 Buscar por problema, ação, área ou responsável...",
                    label_visibility="collapsed"
                )
            with w3_b2:
                filtro_status_w3 = st.selectbox(
                    "Status 3W",
                    options=["Todos os status", "Concluído", "Em Andamento", "Em Atraso"],
                    index=0,
                    label_visibility="collapsed"
                )
            with w3_b3:
                so_atrasados_w3 = st.toggle("🚨 Apenas atrasados", value=False)
            with w3_b4:
                filtros_w3_ativos = [v for v in [st.session_state["w3_filtro_area"], st.session_state["w3_filtro_resp"]] if v is not None]
                if filtros_w3_ativos:
                    st.button("🔄 Limpar", on_click=limpar_filtros_w3, type="primary", use_container_width=True)

            if filtros_w3_ativos:
                st.markdown(
                    f"<span style='color:{COR_TEXTO_GERAL}; font-weight:900; font-size:17px;'>🔍 Filtros ativos: {' | '.join(filtros_w3_ativos)}</span>",
                    unsafe_allow_html=True
                )

            df_w3_base = df_w3.copy()
            if filtro_origem_w3 != "Todos (Departamento + Externo)":
                df_w3_base = df_w3_base[df_w3_base["Origem"] == filtro_origem_w3]

            if busca_w3.strip():
                termo_w3 = normalizar_texto_sem_acento(busca_w3)
                def _match_w3(row):
                    campos = [row["Problema"], row["Ação"], row["Área"], row["Responsável"], row["Origem"]]
                    return any(termo_w3 in normalizar_texto_sem_acento(c) for c in campos)
                df_w3_base = df_w3_base[df_w3_base.apply(_match_w3, axis=1)]

            if filtro_status_w3 != "Todos os status":
                df_w3_base = df_w3_base[df_w3_base["_estado_w3"] == filtro_status_w3]

            if so_atrasados_w3:
                df_w3_base = df_w3_base[df_w3_base["_estado_w3"] == "Em Atraso"]

            def filtrar_w3_exceto(excluir_chave=None):
                df_t = df_w3_base.copy()
                if excluir_chave != "w3_filtro_area" and st.session_state["w3_filtro_area"]:
                    df_t = df_t[df_t["Área"] == st.session_state["w3_filtro_area"]]
                if excluir_chave != "w3_filtro_resp" and st.session_state["w3_filtro_resp"]:
                    df_t = df_t[df_t["Responsável"] == st.session_state["w3_filtro_resp"]]
                return df_t

            df_w3_filt = filtrar_w3_exceto(excluir_chave=None).reset_index(drop=True)

            total_w3 = len(df_w3_filt)
            qtd_dep_w3 = int((df_w3_filt["Origem"] == "3W Departamento").sum())
            qtd_ext_w3 = int((df_w3_filt["Origem"] == "3W Externo").sum())
            qtd_conc_w3 = int((df_w3_filt["_estado_w3"] == "Concluído").sum())
            qtd_and_w3 = int((df_w3_filt["_estado_w3"] == "Em Andamento").sum())
            qtd_atr_w3 = int((df_w3_filt["_estado_w3"] == "Em Atraso").sum())

            wk1, wk2, wk3, wk4 = st.columns(4) if not is_mobile else (st.container(), st.container(), st.container(), st.container())
            with wk1:
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">📋 TOTAL DE 3W</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO};">{total_w3}</div>
                        <div class="kpi-sub">Departamento: <b>{qtd_dep_w3}</b> &nbsp;|&nbsp; Externo: <b>{qtd_ext_w3}</b></div>
                    </div>
                """, unsafe_allow_html=True)
            with wk2:
                cor_w3_atr = "#FCA5A5" if st.session_state["tema_escuro"] else "#DC2626"
                atr_dep = int(((df_w3_filt["_estado_w3"] == "Em Atraso") & (df_w3_filt["Origem"] == "3W Departamento")).sum())
                atr_ext = int(((df_w3_filt["_estado_w3"] == "Em Atraso") & (df_w3_filt["Origem"] == "3W Externo")).sum())
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">🚨 EM ATRASO</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO}; color: {cor_w3_atr};">{qtd_atr_w3}</div>
                        <div class="kpi-sub">Departamento: <b>{atr_dep}</b> &nbsp;|&nbsp; Externo: <b>{atr_ext}</b></div>
                    </div>
                """, unsafe_allow_html=True)
            with wk3:
                cor_w3_and = "#F5B800" if st.session_state["tema_escuro"] else "#B45309"
                and_dep = int(((df_w3_filt["_estado_w3"] == "Em Andamento") & (df_w3_filt["Origem"] == "3W Departamento")).sum())
                and_ext = int(((df_w3_filt["_estado_w3"] == "Em Andamento") & (df_w3_filt["Origem"] == "3W Externo")).sum())
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">⏳ EM ANDAMENTO</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO}; color: {cor_w3_and};">{qtd_and_w3}</div>
                        <div class="kpi-sub">Departamento: <b>{and_dep}</b> &nbsp;|&nbsp; Externo: <b>{and_ext}</b></div>
                    </div>
                """, unsafe_allow_html=True)
            with wk4:
                cor_w3_ok = "#4ADE80" if st.session_state["tema_escuro"] else "#15803D"
                conc_dep = int(((df_w3_filt["_estado_w3"] == "Concluído") & (df_w3_filt["Origem"] == "3W Departamento")).sum())
                conc_ext = int(((df_w3_filt["_estado_w3"] == "Concluído") & (df_w3_filt["Origem"] == "3W Externo")).sum())
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">✅ CONCLUÍDOS</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO}; color: {cor_w3_ok};">{qtd_conc_w3}</div>
                        <div class="kpi-sub">Departamento: <b>{conc_dep}</b> &nbsp;|&nbsp; Externo: <b>{conc_ext}</b></div>
                    </div>
                """, unsafe_allow_html=True)

            st.markdown('<div class="section-title">RADAR DOS PLANOS 3W (DEPARTAMENTO & EXTERNO) POR STATUS</div>', unsafe_allow_html=True)

            df_w3_atr_lista = df_w3_filt[df_w3_filt["_estado_w3"] == "Em Atraso"]
            df_w3_and_lista = df_w3_filt[df_w3_filt["_estado_w3"] == "Em Andamento"]
            df_w3_conc_lista = df_w3_filt[df_w3_filt["_estado_w3"] == "Concluído"]

            def montar_lista_radar_w3(df_sub, classe_item, msg_vazio):
                if len(df_sub) == 0:
                    return f'<div class="radar-empty">{msg_vazio}</div>'
                blocos = []
                for idx_w, r_w in df_sub.iterrows():
                    orig_pill = (
                        '<span class="w3-badge-externo">3W EXTERNO</span>'
                        if r_w["Origem"] == "3W Externo" else
                        '<span class="w3-badge-interno">3W DEPARTAMENTO</span>'
                    )
                    blocos.append(
                        f'<div class="radar-item {classe_item}">'
                        f'<div>{orig_pill} <span class="radar-num">#{idx_w + 1}</span> {html.escape(r_w["Problema"])}'
                        f'<br><span style="font-size:15.5px; opacity:0.85;">🏢 {html.escape(r_w["Área"])} &nbsp;•&nbsp; 👤 {html.escape(r_w["Responsável"])}</span></div>'
                        f'<span class="radar-pill-qtd">Fim: {html.escape(r_w["Fim"] or "-")}</span>'
                        f'</div>'
                    )
                return f'<div class="radar-scroll-list">{"".join(blocos)}</div>'

            wc_r1, wc_r2, wc_r3 = st.columns(3) if not is_mobile else (st.container(), st.container(), st.container())
            with wc_r1:
                st.markdown(
                    f'<div class="radar-col-card">'
                    f'<div class="radar-header-a3"><span>🚨 EM ATRASO</span><span>{len(df_w3_atr_lista)}</span></div>'
                    f'{montar_lista_radar_w3(df_w3_atr_lista, "radar-item-a3", "✅ Nenhum plano 3W em atraso")}'
                    f'</div>',
                    unsafe_allow_html=True
                )
            with wc_r2:
                st.markdown(
                    f'<div class="radar-col-card">'
                    f'<div class="radar-header-3w"><span>⏳ EM ANDAMENTO</span><span>{len(df_w3_and_lista)}</span></div>'
                    f'{montar_lista_radar_w3(df_w3_and_lista, "radar-item-3w", "Nenhum plano em andamento")}'
                    f'</div>',
                    unsafe_allow_html=True
                )
            with wc_r3:
                st.markdown(
                    f'<div class="radar-col-card">'
                    f'<div class="radar-header-ok"><span>✅ CONCLUÍDOS</span><span>{len(df_w3_conc_lista)}</span></div>'
                    f'{montar_lista_radar_w3(df_w3_conc_lista, "radar-item-ok", "Nenhum plano concluído neste filtro")}'
                    f'</div>',
                    unsafe_allow_html=True
                )

            st.markdown(f"<hr style='margin: 10px 0 10px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
            wg1, wg2 = st.columns(2) if not is_mobile else (st.container(), st.container())

            with wg1:
                st.markdown('<div class="section-title">3W - POR ÁREA</div>', unsafe_allow_html=True)
                df_g_area = filtrar_w3_exceto("w3_filtro_area")
                s_area = df_g_area["Área"][df_g_area["Área"] != ""]
                cont_area = s_area.value_counts().reset_index()
                cont_area.columns = ["Área", "Quantidade"]
                cont_area = cont_area.sort_values("Quantidade", ascending=True)

                cores_area = [COR_BARRA_SELECIONADA if val == st.session_state["w3_filtro_area"] else COR_BARRA_PADRAO for val in cont_area["Área"]]
                cores_txt_area = [COR_TXT_DENTRO_SEL if val == st.session_state["w3_filtro_area"] else COR_TXT_DENTRO_PADRAO for val in cont_area["Área"]]

                fig_area = px.bar(cont_area, x="Quantidade", y="Área", orientation="h", text="Quantidade")
                fig_area.update_traces(marker_color=cores_area, textposition="auto", insidetextfont=dict(color=cores_txt_area, size=FONT_BARRA_PLOT, weight="bold"), outsidetextfont=dict(color=COR_TEXTO_GERAL, size=FONT_BARRA_PLOT, weight="bold"))
                fig_area.update_layout(height=265, margin=dict(l=0, r=35, t=5, b=5), xaxis_visible=False, yaxis_title=None, yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=FONT_EIXO_PLOT, weight="bold")), plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select")
                sig_w3 = f"{st.session_state['w3_filtro_area']}_{st.session_state['w3_filtro_resp']}"
                ev_area = st.plotly_chart(fig_area, use_container_width=True, on_select="rerun", selection_mode="points", key=f"chart_w3_area_{sig_w3}")
                processar_clique_grafico(ev_area, "chart_w3_area", "w3_filtro_area", lambda p: p["y"])

            with wg2:
                st.markdown('<div class="section-title">3W - POR RESPONSÁVEL</div>', unsafe_allow_html=True)
                df_g_resp = filtrar_w3_exceto("w3_filtro_resp")
                s_resp = df_g_resp["Responsável"][df_g_resp["Responsável"] != ""]
                cont_resp = s_resp.value_counts().reset_index()
                cont_resp.columns = ["Responsável", "Quantidade"]
                cont_resp = cont_resp.sort_values("Quantidade", ascending=True)

                cores_resp = [COR_BARRA_SELECIONADA if val == st.session_state["w3_filtro_resp"] else COR_BARRA_PADRAO for val in cont_resp["Responsável"]]
                cores_txt_resp = [COR_TXT_DENTRO_SEL if val == st.session_state["w3_filtro_resp"] else COR_TXT_DENTRO_PADRAO for val in cont_resp["Responsável"]]

                fig_resp = px.bar(cont_resp, x="Quantidade", y="Responsável", orientation="h", text="Quantidade")
                fig_resp.update_traces(marker_color=cores_resp, textposition="auto", insidetextfont=dict(color=cores_txt_resp, size=FONT_BARRA_PLOT, weight="bold"), outsidetextfont=dict(color=COR_TEXTO_GERAL, size=FONT_BARRA_PLOT, weight="bold"))
                fig_resp.update_layout(height=265, margin=dict(l=0, r=35, t=5, b=5), xaxis_visible=False, yaxis_title=None, yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=FONT_EIXO_PLOT, weight="bold")), plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select")
                sig_w3 = f"{st.session_state['w3_filtro_area']}_{st.session_state['w3_filtro_resp']}"
                ev_resp = st.plotly_chart(fig_resp, use_container_width=True, on_select="rerun", selection_mode="points", key=f"chart_w3_resp_{sig_w3}")
                processar_clique_grafico(ev_resp, "chart_w3_resp", "w3_filtro_resp", lambda p: p["y"])

            st.markdown(f"<hr style='margin: 8px 0 10px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
            st.markdown('<div class="section-title">DETALHAMENTO DOS PLANOS 3W (DEPARTAMENTO & EXTERNO)</div>', unsafe_allow_html=True)

            w3_por_pag = 6
            total_pags_w3 = max(1, (total_w3 + w3_por_pag - 1) // w3_por_pag)
            if st.session_state["w3_pagina_idx"] >= total_pags_w3:
                st.session_state["w3_pagina_idx"] = 0

            wp_c1, wp_c2, wp_c3 = st.columns([1.0, 1.4, 1.0])
            with wp_c1:
                if st.button("⬆ PLANOS ANTERIORES (SUBIR)", key="btn_w3_prev", disabled=(st.session_state["w3_pagina_idx"] == 0), use_container_width=True):
                    st.session_state["w3_pagina_idx"] = max(0, st.session_state["w3_pagina_idx"] - 1)
                    st.rerun()
            with wp_c2:
                ini_w3 = st.session_state["w3_pagina_idx"] * w3_por_pag
                fim_w3 = min(ini_w3 + w3_por_pag, total_w3)
                st.markdown(
                    f'<div class="page-indicator-box">📄 Exibindo planos {ini_w3 + 1 if total_w3 > 0 else 0} a {fim_w3} de {total_w3} &nbsp;(Página {st.session_state["w3_pagina_idx"] + 1}/{total_pags_w3})</div>',
                    unsafe_allow_html=True
                )
            with wp_c3:
                if st.button("⬇ PRÓXIMOS PLANOS (DESCER)", key="btn_w3_next", disabled=(st.session_state["w3_pagina_idx"] >= total_pags_w3 - 1), use_container_width=True):
                    st.session_state["w3_pagina_idx"] = min(total_pags_w3 - 1, st.session_state["w3_pagina_idx"] + 1)
                    st.rerun()

            df_w3_pagina = df_w3_filt.iloc[ini_w3:fim_w3]

            linhas_w3_html = []
            for idx_item, (_, row_w) in enumerate(df_w3_pagina.iterrows(), start=ini_w3 + 1):
                orig_badge = (
                    '<span class="w3-badge-externo">3W EXTERNO</span>'
                    if row_w["Origem"] == "3W Externo" else
                    '<span class="w3-badge-interno">3W DEPARTAMENTO</span>'
                )
                prob_txt = html.escape(row_w["Problema"])
                area_txt = html.escape(row_w["Área"])
                acao_html = formatar_texto_com_links_html(row_w["Ação"])
                resp_txt = html.escape(row_w["Responsável"])
                ini_txt = html.escape(row_w["Início"])
                fim_txt = html.escape(row_w["Fim"])
                dias_u = limpar_celula_texto(row_w["Dias Úteis"])
                dias_u_fmt = f"{dias_u}d" if dias_u else "-"

                estado = row_w["_estado_w3"]
                status_orig = row_w["StatusOrig"] or estado
                if estado == "Concluído":
                    badge_st = f'<span class="w3-badge-conc">✅ {html.escape(status_orig)}</span>'
                elif estado == "Em Atraso":
                    badge_st = f'<span class="w3-badge-atr">🚨 {html.escape(status_orig)}</span>'
                else:
                    badge_st = f'<span class="w3-badge-and">⏳ {html.escape(status_orig)}</span>'

                area_pill = f'<span class="w3-area-pill">{area_txt}</span>' if area_txt else "-"

                linhas_w3_html.append(
                    f'<tr>'
                    f'<td style="text-align:center; color:#F5B800; font-weight:900;">{idx_item}</td>'
                    f'<td style="text-align:center;">{orig_badge}</td>'
                    f'<td style="min-width:250px; font-weight:700;">{prob_txt}</td>'
                    f'<td style="text-align:center;">{area_pill}</td>'
                    f'<td style="min-width:320px;">{acao_html}</td>'
                    f'<td style="text-align:center; font-weight:800; white-space:nowrap;">{resp_txt}</td>'
                    f'<td style="text-align:center; white-space:nowrap;">{ini_txt}</td>'
                    f'<td style="text-align:center; white-space:nowrap;">{fim_txt}</td>'
                    f'<td style="text-align:center; font-weight:800;">{dias_u_fmt}</td>'
                    f'<td style="text-align:center;">{badge_st}</td>'
                    f'</tr>'
                )

            tabela_w3_html = (
                f'<div class="matriz-wrapper" tabindex="0">'
                f'<table class="matriz-table w3-table">'
                f'<thead><tr>'
                f'<th style="width:52px; text-align:center;">#</th>'
                f'<th style="text-align:center;">TIPO</th>'
                f'<th>PROBLEMA</th>'
                f'<th style="text-align:center;">ÁREA</th>'
                f'<th>AÇÃO</th>'
                f'<th style="text-align:center;">RESPONSÁVEL</th>'
                f'<th style="text-align:center;">INÍCIO</th>'
                f'<th style="text-align:center;">FIM</th>'
                f'<th style="text-align:center;">DIAS ÚTEIS</th>'
                f'<th style="text-align:center;">STATUS</th>'
                f'</tr></thead>'
                f'<tbody>{"".join(linhas_w3_html)}</tbody>'
                f'</table></div>'
            )
            st.markdown(tabela_w3_html, unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Erro ao carregar a aba 3W: {e}")

# ==========================================
# PÁGINA 7: A3 (BASE: ABA "A3" DA PLANILHA BASE GD REV2)
# ==========================================
elif pagina == "A3":
    st.markdown('<div class="section-title">📕 A3 DE RESOLUÇÃO DE PROBLEMAS (PROVENIENTES DE APONTAMENTOS / 3W)</div>', unsafe_allow_html=True)
    try:
        df_a3 = carregar_aba("A3")
        df_a3 = df_a3.dropna(how="all").copy()

        if len(df_a3) == 0:
            st.info("Nenhum A3 cadastrado na aba 'A3' da Base GD rev2 ainda.")
        else:
            c_titulo_a3 = encontrar_coluna(df_a3, ["TÍTULO", "TITULO", "PROBLEMA", "DESVIO", "TEMA", "A3"])
            c_origem_a3 = encontrar_coluna(df_a3, ["ORIGEM", "3W", "APONTAMENTO", "FONTE"])
            c_area_a3 = encontrar_coluna(df_a3, ["ÁREA", "AREA", "SETOR"])
            c_causa_a3 = encontrar_coluna(df_a3, ["CAUSA RAIZ", "CAUSA", "ANÁLISE", "ANALISE"])
            c_acao_a3 = encontrar_coluna(df_a3, ["AÇÃO", "ACAO", "PLANO", "CONTRAMEDIDA"])
            c_resp_a3 = encontrar_coluna(df_a3, ["RESPONSÁVEL", "RESPONSAVEL", "LÍDER", "LIDER", "DONO"])
            c_ini_a3 = encontrar_coluna(df_a3, ["INÍCIO", "INICIO", "ABERTURA", "DATA"])
            c_fim_a3 = encontrar_coluna(df_a3, ["FIM", "PRAZO", "PREVISÃO", "PREVISAO", "CONCLUSÃO"])
            c_status_a3 = encontrar_coluna(df_a3, ["STATUS", "SITUAÇÃO", "SITUACAO", "ETAPA"])
            c_link_a3 = encontrar_coluna(df_a3, ["LINK", "DOCUMENTO", "ARQUIVO", "URL"])

            if not c_titulo_a3:
                c_titulo_a3 = df_a3.columns[0]

            df_a3["_titulo"] = df_a3[c_titulo_a3].apply(limpar_celula_texto)
            df_a3 = df_a3[df_a3["_titulo"] != ""].copy()

            hoje_a3 = pd.Timestamp.now().normalize()
            dt_fim_a3 = df_a3[c_fim_a3].apply(converter_data_pt) if c_fim_a3 else pd.Series(pd.NaT, index=df_a3.index)

            def _classificar_a3(idx):
                st_t = normalizar_texto_sem_acento(df_a3.loc[idx, c_status_a3]) if c_status_a3 else ""
                if "CONCLU" in st_t or "FINALIZ" in st_t or "ENCERRAD" in st_t:
                    return "Concluído"
                d_f = dt_fim_a3.loc[idx]
                if pd.notna(d_f) and hoje_a3 > d_f:
                    return "Em Atraso"
                return "Em Andamento"

            df_a3["_estado"] = [_classificar_a3(i) for i in df_a3.index]

            a3_f1, a3_f2, a3_f3, a3_f4 = st.columns([1.6, 1.0, 1.0, 0.6])
            with a3_f1:
                busca_a3 = st.text_input("Buscar A3", placeholder="🔎 Buscar problema, causa raiz, responsável...", label_visibility="collapsed")
            with a3_f2:
                st_sel_a3 = st.selectbox("Status A3", options=["Todos os status", "Em Atraso", "Em Andamento", "Concluído"], index=0, label_visibility="collapsed")
            with a3_f3:
                op_resp_a3 = ["Todos responsáveis"] + sorted([x for x in df_a3[c_resp_a3].dropna().astype(str).str.strip().unique() if x]) if c_resp_a3 else ["Todos responsáveis"]
                resp_sel_a3 = st.selectbox("Responsável A3", options=op_resp_a3, index=0, label_visibility="collapsed")
            with a3_f4:
                if st.button("🔄 Atualizar", key="btn_ref_a3", use_container_width=True):
                    carregar_aba.clear()
                    st.rerun()

            df_a3_f = df_a3.copy()
            if busca_a3.strip():
                t_a3 = normalizar_texto_sem_acento(busca_a3)
                df_a3_f = df_a3_f[df_a3_f.apply(lambda r: any(t_a3 in normalizar_texto_sem_acento(v) for v in r.values), axis=1)]
            if st_sel_a3 != "Todos os status":
                df_a3_f = df_a3_f[df_a3_f["_estado"] == st_sel_a3]
            if resp_sel_a3 != "Todos responsáveis" and c_resp_a3:
                df_a3_f = df_a3_f[df_a3_f[c_resp_a3].astype(str).str.strip() == resp_sel_a3]

            tot_a3 = len(df_a3_f)
            atr_a3 = int((df_a3_f["_estado"] == "Em Atraso").sum())
            and_a3 = int((df_a3_f["_estado"] == "Em Andamento").sum())
            conc_a3 = int((df_a3_f["_estado"] == "Concluído").sum())

            ak1, ak2, ak3, ak4 = st.columns(4) if not is_mobile else (st.container(), st.container(), st.container(), st.container())
            with ak1:
                st.markdown(f'<div class="kpi-card"><div class="kpi-title">📕 TOTAL DE A3</div><div class="kpi-value" style="font-size:{FONT_KPI_MEDIO};">{tot_a3}</div><div class="kpi-sub">Oriundos de Apontamentos / 3W</div></div>', unsafe_allow_html=True)
            with ak2:
                cor_a3_atr = "#FCA5A5" if st.session_state["tema_escuro"] else "#DC2626"
                st.markdown(f'<div class="kpi-card"><div class="kpi-title">🚨 EM ATRASO</div><div class="kpi-value" style="font-size:{FONT_KPI_MEDIO}; color:{cor_a3_atr};">{atr_a3}</div><div class="kpi-sub">Prazo expirado</div></div>', unsafe_allow_html=True)
            with ak3:
                cor_a3_and = "#F5B800" if st.session_state["tema_escuro"] else "#B45309"
                st.markdown(f'<div class="kpi-card"><div class="kpi-title">⏳ EM ANDAMENTO</div><div class="kpi-value" style="font-size:{FONT_KPI_MEDIO}; color:{cor_a3_and};">{and_a3}</div><div class="kpi-sub">Em investigação / plano</div></div>', unsafe_allow_html=True)
            with ak4:
                cor_a3_ok = "#4ADE80" if st.session_state["tema_escuro"] else "#15803D"
                st.markdown(f'<div class="kpi-card"><div class="kpi-title">✅ CONCLUÍDOS</div><div class="kpi-value" style="font-size:{FONT_KPI_MEDIO}; color:{cor_a3_ok};">{conc_a3}</div><div class="kpi-sub">Eficácia validada</div></div>', unsafe_allow_html=True)

            st.markdown(f"<hr style='margin: 8px 0 8px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)

            cols_a3_cards = st.columns(2) if not is_mobile else [st.container(), st.container()]
            for idx_card, (_, r3) in enumerate(df_a3_f.iterrows()):
                est3 = r3["_estado"]
                badge_est3 = (
                    '<span class="w3-badge-atr">🚨 EM ATRASO</span>' if est3 == "Em Atraso"
                    else ('<span class="w3-badge-conc">✅ CONCLUÍDO</span>' if est3 == "Concluído" else '<span class="w3-badge-and">⏳ EM ANDAMENTO</span>')
                )
                orig_txt = limpar_celula_texto(r3[c_origem_a3]) if c_origem_a3 else ""
                area_txt = limpar_celula_texto(r3[c_area_a3]) if c_area_a3 else ""
                causa_txt = limpar_celula_texto(r3[c_causa_a3]) if c_causa_a3 else ""
                acao_txt = limpar_celula_texto(r3[c_acao_a3]) if c_acao_a3 else ""
                resp_txt = limpar_celula_texto(r3[c_resp_a3]) if c_resp_a3 else "-"
                fim_txt = limpar_celula_texto(r3[c_fim_a3]) if c_fim_a3 else "-"
                link_txt = limpar_celula_texto(r3[c_link_a3]) if c_link_a3 else ""

                extras_a3 = []
                if orig_txt:
                    extras_a3.append(f"🔗 <b>Origem 3W/Apont.:</b> {html.escape(orig_txt)}")
                if area_txt:
                    extras_a3.append(f"🏢 <b>Área:</b> {html.escape(area_txt)}")
                if causa_txt:
                    extras_a3.append(f"🔍 <b>Causa Raiz:</b> {html.escape(causa_txt)}")
                if acao_txt:
                    extras_a3.append(f"🛠️ <b>Contramedida:</b> {formatar_texto_com_links_html(acao_txt)}")
                if link_txt and link_txt.startswith("http"):
                    extras_a3.append(f'<a class="aut-gmaps-link" href="{html.escape(link_txt)}" target="_blank" rel="noopener noreferrer">📄 Abrir documento A3</a>')

                with cols_a3_cards[idx_card % 2]:
                    st.markdown(f"""
                        <div class="raci-person-card">
                            <div>
                                <div class="raci-person-header">
                                    <div class="raci-person-name">📕 {html.escape(r3['_titulo'])}</div>
                                    {badge_est3}
                                </div>
                                <div class="raci-person-body">{"<br>".join(extras_a3) if extras_a3 else "Em análise pela equipe do GD."}</div>
                            </div>
                            <div class="raci-days-strip" style="justify-content:space-between;">
                                <span class="raci-pill-pct">👤 Líder: {html.escape(resp_txt)}</span>
                                <span class="raci-pill-pct">📅 Prazo: {html.escape(fim_txt)}</span>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)

            with st.expander("📋 Ver tabela completa da aba A3"):
                cols_vis_a3 = [c for c in df_a3_f.columns if not str(c).startswith("_")]
                renderizar_matriz_html(df_a3_f[cols_vis_a3])

    except Exception as e:
        st.error(f"Erro ao carregar a aba A3: {e}")

# ==========================================
# PÁGINA 8: MURAL KAIZEN (BASE: ABA "MURAL KAIZEN" DA PLANILHA BASE GD REV2)
# ==========================================
elif pagina == "Mural Kaizen":
    st.markdown('<div class="section-title">💡 MURAL KAIZEN — IDEIAS DE MELHORIA DA EQUIPE DO GD</div>', unsafe_allow_html=True)
    try:
        df_kz = carregar_aba("MURAL_KAIZEN")
        df_kz = df_kz.dropna(how="all").copy()

        if len(df_kz) == 0:
            st.info("Nenhuma ideia registrada na aba 'MURAL KAIZEN' da Base GD rev2 ainda.")
        else:
            c_ideia_kz = encontrar_coluna(df_kz, ["IDEIA", "MELHORIA", "KAIZEN", "PROPOSTA", "TÍTULO", "TITULO", "DESCRIÇÃO", "DESCRICAO"])
            c_autor_kz = encontrar_coluna(df_kz, ["AUTOR", "COLABORADOR", "RESPONSÁVEL", "RESPONSAVEL", "SUGERIDO POR", "NOME"])
            c_area_kz = encontrar_coluna(df_kz, ["ÁREA", "AREA", "SETOR", "PROCESSO"])
            c_benef_kz = encontrar_coluna(df_kz, ["BENEFÍCIO", "BENEFICIO", "GANHO", "IMPACTO", "RESULTADO", "DEPOIS"])
            c_data_kz = encontrar_coluna(df_kz, ["DATA", "REUNIÃO", "REUNIAO", "MÊS", "MES"])
            c_status_kz = encontrar_coluna(df_kz, ["STATUS", "SITUAÇÃO", "SITUACAO", "ETAPA"])

            if not c_ideia_kz:
                comprimentos = [df_kz[c].astype(str).str.len().mean() for c in df_kz.columns]
                c_ideia_kz = df_kz.columns[int(np.argmax(comprimentos))]

            df_kz["_ideia"] = df_kz[c_ideia_kz].apply(limpar_celula_texto)
            df_kz = df_kz[df_kz["_ideia"] != ""].copy()

            def _norm_status_kz(val):
                s = normalizar_texto_sem_acento(val)
                if "IMPLANT" in s or "CONCLU" in s or "APROV" in s or "FEIT" in s:
                    return "Implantada"
                if "EXEC" in s or "ANDAMENTO" in s or "TESTE" in s:
                    return "Em Execução"
                return "Em Análise"

            df_kz["_st_kz"] = df_kz[c_status_kz].apply(_norm_status_kz) if c_status_kz else "Em Análise"

            kz_f1, kz_f2, kz_f3, kz_f4 = st.columns([1.6, 1.0, 1.0, 0.6])
            with kz_f1:
                busca_kz = st.text_input("Buscar Kaizen", placeholder="🔎 Buscar ideia, melhoria, autor ou setor...", label_visibility="collapsed")
            with kz_f2:
                st_sel_kz = st.selectbox("Status Kaizen", options=["Todos os status", "Implantada", "Em Execução", "Em Análise"], index=0, label_visibility="collapsed")
            with kz_f3:
                op_autor_kz = ["Todos os autores"] + sorted([x for x in df_kz[c_autor_kz].dropna().astype(str).str.strip().unique() if x]) if c_autor_kz else ["Todos os autores"]
                autor_sel_kz = st.selectbox("Autor Kaizen", options=op_autor_kz, index=0, label_visibility="collapsed")
            with kz_f4:
                if st.button("🔄 Atualizar", key="btn_ref_kz", use_container_width=True):
                    carregar_aba.clear()
                    st.rerun()

            df_kz_f = df_kz.copy()
            if busca_kz.strip():
                t_kz = normalizar_texto_sem_acento(busca_kz)
                df_kz_f = df_kz_f[df_kz_f.apply(lambda r: any(t_kz in normalizar_texto_sem_acento(v) for v in r.values), axis=1)]
            if st_sel_kz != "Todos os status":
                df_kz_f = df_kz_f[df_kz_f["_st_kz"] == st_sel_kz]
            if autor_sel_kz != "Todos os autores" and c_autor_kz:
                df_kz_f = df_kz_f[df_kz_f[c_autor_kz].astype(str).str.strip() == autor_sel_kz]

            tot_kz = len(df_kz_f)
            imp_kz = int((df_kz_f["_st_kz"] == "Implantada").sum())
            exe_kz = int((df_kz_f["_st_kz"] == "Em Execução").sum())
            ana_kz = int((df_kz_f["_st_kz"] == "Em Análise").sum())

            kk1, kk2, kk3, kk4 = st.columns(4) if not is_mobile else (st.container(), st.container(), st.container(), st.container())
            with kk1:
                st.markdown(f'<div class="kpi-card"><div class="kpi-title">💡 IDEIAS KAIZEN</div><div class="kpi-value" style="font-size:{FONT_KPI_MEDIO};">{tot_kz}</div><div class="kpi-sub">Sugestões da equipe do GD</div></div>', unsafe_allow_html=True)
            with kk2:
                cor_kz_ok = "#4ADE80" if st.session_state["tema_escuro"] else "#15803D"
                st.markdown(f'<div class="kpi-card"><div class="kpi-title">✅ IMPLANTADAS</div><div class="kpi-value" style="font-size:{FONT_KPI_MEDIO}; color:{cor_kz_ok};">{imp_kz}</div><div class="kpi-sub">Melhorias aplicadas no Gemba</div></div>', unsafe_allow_html=True)
            with kk3:
                cor_kz_ex = "#F5B800" if st.session_state["tema_escuro"] else "#B45309"
                st.markdown(f'<div class="kpi-card"><div class="kpi-title">⚙️ EM EXECUÇÃO</div><div class="kpi-value" style="font-size:{FONT_KPI_MEDIO}; color:{cor_kz_ex};">{exe_kz}</div><div class="kpi-sub">Em implantação</div></div>', unsafe_allow_html=True)
            with kk4:
                st.markdown(f'<div class="kpi-card"><div class="kpi-title">🔎 EM ANÁLISE</div><div class="kpi-value" style="font-size:{FONT_KPI_MEDIO};">{ana_kz}</div><div class="kpi-sub">Avaliação de viabilidade</div></div>', unsafe_allow_html=True)

            st.markdown(f"<hr style='margin: 8px 0 8px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)

            cols_kz_cards = st.columns(2) if not is_mobile else [st.container(), st.container()]
            for idx_k, (_, rk) in enumerate(df_kz_f.iterrows()):
                st_k = rk["_st_kz"]
                st_orig_k = limpar_celula_texto(rk[c_status_kz]) if c_status_kz and limpar_celula_texto(rk[c_status_kz]) else st_k
                badge_k = (
                    f'<span class="w3-badge-conc">✅ {html.escape(st_orig_k)}</span>' if st_k == "Implantada"
                    else (f'<span class="w3-badge-and">⚙️ {html.escape(st_orig_k)}</span>' if st_k == "Em Execução" else f'<span class="w3-area-pill">🔎 {html.escape(st_orig_k)}</span>')
                )
                autor_k = limpar_celula_texto(rk[c_autor_kz]) if c_autor_kz else "Equipe GD"
                area_k = limpar_celula_texto(rk[c_area_kz]) if c_area_kz else ""
                benef_k = limpar_celula_texto(rk[c_benef_kz]) if c_benef_kz else ""
                data_k = limpar_celula_texto(rk[c_data_kz]) if c_data_kz else ""

                benef_html = f"<br><br>🎯 <b>Ganho / Benefício:</b> {formatar_texto_com_links_html(benef_k)}" if benef_k else ""
                area_pill_k = f" &nbsp;•&nbsp; 🏢 {html.escape(area_k)}" if area_k else ""
                data_pill_k = f"📅 {html.escape(data_k)}" if data_k else ""

                with cols_kz_cards[idx_k % 2]:
                    st.markdown(f"""
                        <div class="kaizen-card">
                            <div>
                                <div class="raci-person-header">
                                    <div class="kaizen-title">💡 Kaizen #{idx_k + 1}</div>
                                    {badge_k}
                                </div>
                                <div class="kaizen-body">{formatar_texto_com_links_html(rk['_ideia'])}{benef_html}</div>
                            </div>
                            <div class="kaizen-footer">
                                <span>👤 <b>{html.escape(autor_k)}</b>{area_pill_k}</span>
                                <span>{data_pill_k}</span>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Erro ao carregar a aba MURAL KAIZEN: {e}")

# ==========================================
# PÁGINA 9: NOTAS (BASE: ABA "ASSUNTOS GERAIS" DA PLANILHA BASE GD REV2)
# ==========================================
elif pagina == "Notas":
    try:
        df_ag = carregar_aba("ASSUNTOS_GERAIS")
        df_ag = df_ag.dropna(how="all").copy()

        if len(df_ag) == 0:
            st.warning("Nenhum registro encontrado na aba 'ASSUNTOS GERAIS'.")
        else:
            col_dt_ag = encontrar_coluna(df_ag, ["DATA", "Data", "DIA", "REUNIÃO", "REUNIAO"])
            col_area_ag = encontrar_coluna(df_ag, ["ÁREA", "AREA", "SETOR", "DEPARTAMENTO", "CATEGORIA", "TÓPICO", "TOPICO"])
            col_assunto_ag = encontrar_coluna(df_ag, ["ASSUNTO", "DESCRIÇÃO", "DESCRICAO", "COMENTÁRIO", "COMENTARIO", "NOTA", "OBSERVAÇÃO", "OBSERVACAO"])
            col_resp_ag = encontrar_coluna(df_ag, ["RESPONSÁVEL", "RESPONSAVEL", "DONO", "PARTICIPANTE"])
            col_status_ag = encontrar_coluna(df_ag, ["STATUS", "SITUAÇÃO", "SITUACAO", "DESTAQUE"])

            if not col_assunto_ag:
                comprimentos = [df_ag[c].astype(str).str.len().mean() for c in df_ag.columns]
                col_assunto_ag = df_ag.columns[int(np.argmax(comprimentos))]

            hoje_dt = pd.Timestamp.now().normalize()
            hoje_str_br = hoje_dt.strftime("%d/%m/%Y")

            if col_dt_ag:
                df_ag["_dt_obj"] = df_ag[col_dt_ag].apply(converter_data_pt)
                df_ag["_dt_str"] = df_ag.apply(
                    lambda r: r["_dt_obj"].strftime("%d/%m/%Y") if pd.notna(r["_dt_obj"]) else limpar_celula_texto(r[col_dt_ag]),
                    axis=1
                )
                datas_unicas = (
                    df_ag[df_ag["_dt_str"] != ""][["_dt_obj", "_dt_str"]]
                    .drop_duplicates(subset=["_dt_str"])
                    .sort_values("_dt_obj", ascending=False, na_position="last")
                )
                lista_datas_ag = ["Todas as datas"] + datas_unicas["_dt_str"].tolist()
                default_dt_idx = 0
                for idx_d, d_val in enumerate(lista_datas_ag):
                    if d_val == hoje_str_br:
                        default_dt_idx = idx_d
                        break
                if default_dt_idx == 0 and len(lista_datas_ag) > 1:
                    default_dt_idx = 1
            else:
                df_ag["_dt_str"] = ""
                lista_datas_ag = ["Todas as datas"]
                default_dt_idx = 0

            opcoes_areas_ag = ["Todas as áreas"]
            if col_area_ag:
                areas_u = sorted([x for x in df_ag[col_area_ag].dropna().astype(str).str.strip().unique() if x])
                opcoes_areas_ag += areas_u

            nb1, nb2, nb3, nb4 = st.columns([1.1, 1.1, 1.5, 0.7])
            with nb1:
                data_sel_ag = st.selectbox(
                    "Data da reunião",
                    options=lista_datas_ag,
                    index=default_dt_idx,
                    format_func=lambda d: f"{d} (Hoje)" if d == hoje_str_br else d,
                    label_visibility="collapsed"
                )
            with nb2:
                area_sel_ag = st.selectbox(
                    "Área / Tópico",
                    options=opcoes_areas_ag,
                    index=0,
                    label_visibility="collapsed"
                )
            with nb3:
                busca_ag = st.text_input(
                    "Buscar assunto",
                    placeholder="🔎 Buscar assunto, RC, cliente ou responsável...",
                    label_visibility="collapsed"
                )
            with nb4:
                if st.button("🔄 Atualizar", key="btn_refresh_ag", use_container_width=True):
                    carregar_aba.clear()
                    st.rerun()

            df_ag_filt = df_ag.copy()
            if data_sel_ag != "Todas as datas":
                df_ag_filt = df_ag_filt[df_ag_filt["_dt_str"] == data_sel_ag]
            if area_sel_ag != "Todas as áreas" and col_area_ag:
                df_ag_filt = df_ag_filt[df_ag_filt[col_area_ag].astype(str).str.strip() == area_sel_ag]
            if busca_ag.strip():
                t_ag = normalizar_texto_sem_acento(busca_ag)
                df_ag_filt = df_ag_filt[
                    df_ag_filt.apply(lambda r: any(t_ag in normalizar_texto_sem_acento(v) for v in r.values), axis=1)
                ]

            st.markdown(
                f'<div class="nota-meta-banner">'
                f'<span style="color:#F5B800; font-weight:900; font-size:23px;">📢 ASSUNTOS GERAIS PARA REUNIÃO ({html.escape(data_sel_ag)})</span>'
                f'<span style="color:#CBD5E1; font-weight:700;"> &nbsp;•&nbsp; {len(df_ag_filt)} apontamento(s)</span>'
                f'</div>',
                unsafe_allow_html=True
            )

            if len(df_ag_filt) == 0:
                st.info("Nenhum assunto encontrado para os filtros selecionados.")
            else:
                if col_area_ag:
                    df_ag_filt["_grupo_ag"] = df_ag_filt[col_area_ag].fillna("Assuntos Gerais").astype(str).str.strip().replace("", "Assuntos Gerais")
                else:
                    df_ag_filt["_grupo_ag"] = "Assuntos Gerais do Departamento"

                grupos_ag = list(df_ag_filt.groupby("_grupo_ag", sort=False))
                for i in range(0, len(grupos_ag), 2):
                    cols_ag = st.columns(2) if not is_mobile else [st.container(), st.container()]
                    for j in range(2):
                        if i + j >= len(grupos_ag):
                            break
                        grp_nome, df_grp = grupos_ag[i + j]
                        cards_itens_ag = []
                        for _, r_ag in df_grp.iterrows():
                            assunto_html = formatar_texto_com_links_html(r_ag[col_assunto_ag])
                            dt_badge = f'<span class="radar-pill-st">{html.escape(r_ag["_dt_str"])}</span>' if r_ag["_dt_str"] else ""
                            resp_badge = f' • 👤 <b>{html.escape(limpar_celula_texto(r_ag[col_resp_ag]))}</b>' if (col_resp_ag and limpar_celula_texto(r_ag[col_resp_ag])) else ""
                            st_badge = f' • <span class="nota-highlight">{html.escape(limpar_celula_texto(r_ag[col_status_ag]))}</span>' if (col_status_ag and limpar_celula_texto(r_ag[col_status_ag])) else ""

                            cards_itens_ag.append(
                                f'<div class="radar-item radar-item-acomp">'
                                f'<div>{assunto_html}{dt_badge}{resp_badge}{st_badge}</div>'
                                f'</div>'
                            )

                        with cols_ag[j]:
                            st.markdown(
                                f'<div class="radar-col-card">'
                                f'<div class="radar-header-nota"><span>📌 {html.escape(grp_nome)}</span><span>{len(df_grp)}</span></div>'
                                f'{"".join(cards_itens_ag)}'
                                f'</div>',
                                unsafe_allow_html=True
                            )

    except Exception as e:
        st.error(f"Erro ao carregar a aba ASSUNTOS GERAIS: {e}")

# ==========================================
# PÁGINA 10: CADEIA DE AJUDA
# ==========================================
elif pagina == "Cadeia de ajuda":
    st.markdown('<div class="section-title">🆘 CADEIA DE AJUDA — GD DE SERVIÇOS</div>', unsafe_allow_html=True)
    try:
        id_rev2 = _obter_sheet_id_para_chave("CADEIA_AJUDA")
        nome_aba_ca = NOMES_ABAS["CADEIA_AJUDA"]

        imagens_ca = extrair_imagens_aba_xlsx(id_rev2, nome_aba_ca)
        if imagens_ca:
            for img_bytes in imagens_ca:
                st.image(img_bytes, use_container_width=True)
        else:
            df_ca = carregar_aba("CADEIA_AJUDA", header_row=None, permitir_vazia=True)
            urls_imagem_encontradas = []
            if len(df_ca) > 0:
                df_ca = df_ca.dropna(how="all").dropna(axis=1, how="all").reset_index(drop=True)
                for val in df_ca.values.flatten():
                    txt_v = limpar_celula_texto(val)
                    if re.match(r"^https?://", txt_v, re.IGNORECASE):
                        urls_imagem_encontradas.append(txt_v)

            if urls_imagem_encontradas:
                for u_img in urls_imagem_encontradas:
                    st.image(u_img, use_container_width=True)
            else:
                ca_col1, ca_col2 = st.columns([1.15, 1.25]) if not is_mobile else (st.container(), st.container())
                with ca_col1:
                    st.markdown("""
                        <div class="radar-col-card">
                            <div class="radar-header-nota"><span>⏱️ NÍVEIS DE ESCALONAMENTO & TEMPO (MIN)</span></div>
                            <div class="radar-item radar-item-acomp"><div><span class="radar-num">NÍVEL 1 (0–10 min)</span> Aprendiz / Estagiário / Auxiliar</div><span class="radar-pill-qtd">10 min</span></div>
                            <div class="radar-item radar-item-acomp"><div><span class="radar-num">NÍVEL 2 (10–40 min)</span> Assistente / Técnico / Analista</div><span class="radar-pill-qtd">+30 min</span></div>
                            <div class="radar-item radar-item-3w"><div><span class="radar-num">NÍVEL 3 (40–70 min)</span> Coordenador</div><span class="radar-pill-qtd">+30 min</span></div>
                            <div class="radar-item radar-item-3w"><div><span class="radar-num">NÍVEL 4 (70–85 min)</span> Gerente</div><span class="radar-pill-qtd">+15 min</span></div>
                            <div class="radar-item radar-item-a3"><div><span class="radar-num">NÍVEL 5 (85–125 min)</span> Diretor</div><span class="radar-pill-qtd">+40 min</span></div>
                        </div>
                    """, unsafe_allow_html=True)
                with ca_col2:
                    st.markdown("""
                        <div class="radar-col-card">
                            <div class="radar-header-nota"><span>📞 RESPONSÁVEIS POR ÁREA — SERVIÇOS</span></div>
                            <div class="matriz-wrapper">
                                <table class="matriz-table">
                                    <thead>
                                        <tr>
                                            <th>ÁREA</th>
                                            <th style="text-align:center;">1º NÍVEL</th>
                                            <th style="text-align:center;">2º NÍVEL</th>
                                            <th style="text-align:center;">3º NÍVEL</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        <tr><td class="matriz-col-papel">Suporte</td><td style="text-align:center;">Alisson</td><td style="text-align:center;">Jhon</td><td style="text-align:center;">Anderson</td></tr>
                                        <tr><td class="matriz-col-papel">Laboratório</td><td style="text-align:center;">Rafael</td><td style="text-align:center;">Jhon</td><td style="text-align:center;">Anderson</td></tr>
                                        <tr><td class="matriz-col-papel">Recepção / Almox</td><td style="text-align:center;">Elsio</td><td style="text-align:center;">Jhon</td><td style="text-align:center;">Anderson</td></tr>
                                        <tr><td class="matriz-col-papel">ADM / Fiscal / Autorizadas</td><td style="text-align:center;">Maria</td><td style="text-align:center;">Jhon</td><td style="text-align:center;">Anderson</td></tr>
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Erro ao carregar a aba CADEIA DE AJUDA: {e}")

# ==========================================
# PÁGINA 11: PADRÃO DE TRABALHO (COLUNA "ATIVIDADES" EM DESTAQUE AZUL ESCURO)
# ==========================================
elif pagina == "Padrão de Trabalho":
    st.markdown('<div class="section-title">⚙️ PADRÃO DE TRABALHO — MATRIZ SIPOC</div>', unsafe_allow_html=True)
    try:
        df_sipoc_raw = carregar_aba("SIPOC", header_row=None)
        df_sipoc_raw = df_sipoc_raw.dropna(how="all").dropna(axis=1, how="all").reset_index(drop=True)

        if len(df_sipoc_raw) == 0:
            st.warning("A aba 'SIPOC' está vazia.")
        else:
            idx_hdr_sipoc = 0
            palavras_sipoc = {"FORNECEDOR", "SUPPLIER", "ENTRADA", "INPUT", "PROCESSO", "ATIVIDADE", "SAIDA", "OUTPUT", "CLIENTE"}
            for r_i, row_s in df_sipoc_raw.iterrows():
                vals_norm = {normalizar_texto_sem_acento(v) for v in row_s.values if pd.notna(v)}
                if sum(1 for v in vals_norm if any(p in v for p in palavras_sipoc)) >= 2:
                    idx_hdr_sipoc = r_i
                    break

            cab_sipoc = [limpar_celula_texto(v) or f"Etapa {i+1}" for i, v in enumerate(df_sipoc_raw.iloc[idx_hdr_sipoc])]
            df_sipoc = df_sipoc_raw.iloc[idx_hdr_sipoc + 1:].copy().reset_index(drop=True)
            df_sipoc.columns = cab_sipoc
            df_sipoc = df_sipoc.map(limpar_celula_texto)

            cols_principais_sipoc = [c for c in df_sipoc.columns[:5] if c]
            if len(cols_principais_sipoc) >= 3:
                cols_cards_sp = st.columns(len(cols_principais_sipoc)) if not is_mobile else [st.container() for _ in cols_principais_sipoc]
                estilos_hdr_sp = ["radar-header-acomp", "radar-header-3w", "radar-header-nota", "radar-header-ok", "radar-header-a3"]
                for idx_sp, col_sp in enumerate(cols_principais_sipoc):
                    eh_ativ = "ATIVIDADE" in normalizar_texto_sem_acento(col_sp)
                    itens_sp = [v for v in df_sipoc[col_sp].tolist() if v.strip() != ""]
                    if eh_ativ:
                        blocos_sp = [
                            f'<div class="radar-item-dark"><div>{html.escape(it_sp)}</div></div>'
                            for it_sp in itens_sp
                        ]
                        with cols_cards_sp[idx_sp]:
                            st.markdown(
                                f'<div class="radar-col-card-dark">'
                                f'<div class="radar-header-nota"><span>⚡ {html.escape(col_sp.upper())}</span><span>{len(itens_sp)}</span></div>'
                                f'{"".join(blocos_sp) if blocos_sp else "<div class=radar-empty>-</div>"}'
                                f'</div>',
                                unsafe_allow_html=True
                            )
                    else:
                        blocos_sp = [
                            f'<div class="radar-item radar-item-acomp"><div>{html.escape(it_sp)}</div></div>'
                            for it_sp in itens_sp
                        ]
                        hdr_cls = estilos_hdr_sp[idx_sp % len(estilos_hdr_sp)]
                        with cols_cards_sp[idx_sp]:
                            st.markdown(
                                f'<div class="radar-col-card">'
                                f'<div class="{hdr_cls}"><span>{html.escape(col_sp.upper())}</span><span>{len(itens_sp)}</span></div>'
                                f'{"".join(blocos_sp) if blocos_sp else "<div class=radar-empty>-</div>"}'
                                f'</div>',
                                unsafe_allow_html=True
                            )

            st.markdown(f"<hr style='margin: 10px 0 10px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
            st.markdown('<div class="section-title">ESTRUTURA COMPLETA DA PLANILHA SIPOC (COLUNA ATIVIDADES EM DESTAQUE)</div>', unsafe_allow_html=True)
            renderizar_matriz_html(df_sipoc, destacar_col_atividades=True)

    except Exception as e:
        st.error(f"Erro ao carregar a aba SIPOC: {e}")

# ==========================================
# PÁGINA 12: AUTORIZADAS (LOCALIZAÇÃO EXATA + AUTO-ZOOM + PINOS ESCUROS + INTERATIVIDADE COMPLETA)
# ==========================================
elif pagina == "Autorizadas":
    for k_aut in ["aut_filtro_reg", "aut_filtro_uf", "aut_filtro_cid", "aut_filtro_tipo", "aut_filtro_classe"]:
        if k_aut not in st.session_state:
            st.session_state[k_aut] = None
    if "aut_empresa_selecionada" not in st.session_state:
        st.session_state["aut_empresa_selecionada"] = "Todas as empresas"

    def limpar_filtros_aut():
        for k_aut in ["aut_filtro_reg", "aut_filtro_uf", "aut_filtro_cid", "aut_filtro_tipo", "aut_filtro_classe"]:
            st.session_state[k_aut] = None
        st.session_state["aut_empresa_selecionada"] = "Todas as empresas"
        for wid_k in ["aut_sel_reg", "aut_sel_uf", "aut_sel_cid", "aut_sel_tipo", "aut_sel_empresa"]:
            st.session_state.pop(wid_k, None)
        for ck in ["chart_aut_reg", "chart_aut_uf_pie", "chart_aut_cid_pie", "chart_aut_tipo", "chart_aut_classe", "mapa_autorizadas_br", "tabela_autorizadas_interativa"]:
            st.session_state.pop(f"_last_val_{ck}", None)

    try:
        df_aut = carregar_aba("AUTORIZADAS")
        df_aut = df_aut.dropna(how="all").copy()

        if len(df_aut) == 0:
            st.warning("Nenhum parceiro encontrado na aba 'AUTORIZADAS'.")
        else:
            col_nome_aut = encontrar_coluna(df_aut, ["NOME USUAL", "RAZÃO SOCIAL", "RAZAO SOCIAL", "NOME", "AUTORIZADA", "PARCEIRO", "ASSISTÊNCIA", "ASSISTENCIA", "CLIENTE"])
            col_reg_aut = encontrar_coluna(df_aut, ["REGIÃO", "REGIAO"])
            col_uf_aut = encontrar_coluna(df_aut, ["UF", "ESTADO", "SIGLA"])
            col_cid_aut = encontrar_coluna(df_aut, ["CIDADE", "MUNICÍPIO", "MUNICIPIO"])
            col_end_aut = encontrar_coluna(df_aut, ["ENDEREÇO", "ENDERECO", "LOGRADOURO", "RUA"])
            col_cep_aut = encontrar_coluna(df_aut, ["CEP"])
            col_lat_aut = encontrar_coluna(df_aut, ["LATITUDE", "LAT"])
            col_lon_aut = encontrar_coluna(df_aut, ["LONGITUDE", "LON", "LNG"])
            col_tel_aut = encontrar_coluna(df_aut, ["TELEFONE PRINCIPAL", "TELEFONE", "FONE", "CONTATO", "CELULAR", "WHATSAPP"])
            col_tipo_aut = encontrar_coluna(df_aut, ["TIPO DE ATENDIMENTO PRESTADO", "TIPO DE ATENDIMENTO", "ATENDIMENTO", "MODALIDADE"])
            col_classe_aut = encontrar_coluna(df_aut, ["CLASSE", "CLASSIFICAÇÃO", "CLASSIFICACAO", "CATEGORIA"])

            if not col_nome_aut:
                col_nome_aut = df_aut.columns[0]

            df_aut["_nome"] = df_aut[col_nome_aut].apply(limpar_celula_texto)
            df_aut = df_aut[df_aut["_nome"] != ""].copy()

            df_aut["_cidade"] = df_aut[col_cid_aut].apply(limpar_celula_texto) if col_cid_aut else ""
            df_aut["_endereco"] = df_aut[col_end_aut].apply(limpar_celula_texto) if col_end_aut else ""
            df_aut["_cep"] = df_aut[col_cep_aut].apply(limpar_celula_texto) if col_cep_aut else ""
            df_aut["_telefone"] = df_aut[col_tel_aut].apply(limpar_celula_texto) if col_tel_aut else ""
            df_aut["_tipo"] = df_aut[col_tipo_aut].apply(limpar_celula_texto) if col_tipo_aut else ""
            df_aut["_classe"] = df_aut[col_classe_aut].apply(limpar_celula_texto) if col_classe_aut else ""

            df_aut["_uf"] = df_aut.apply(
                lambda r: extrair_uf_oficial(
                    r[col_uf_aut] if col_uf_aut else "",
                    r["_endereco"],
                    r["_nome"],
                    r["_cidade"]
                ),
                axis=1
            )

            def _resolver_regiao(r):
                if col_reg_aut:
                    reg_plan = limpar_celula_texto(r[col_reg_aut])
                    if reg_plan and normalizar_texto_sem_acento(reg_plan) in ["NORTE", "NORDESTE", "CENTRO-OESTE", "CENTRO OESTE", "SUDESTE", "SUL"]:
                        return "Centro-Oeste" if "CENTRO" in normalizar_texto_sem_acento(reg_plan) else reg_plan.title()
                uf_c = r["_uf"]
                if uf_c in SIGLAS_UF_OFICIAIS:
                    return SIGLAS_UF_OFICIAIS[uf_c][1]
                return "Não informada"

            df_aut["_regiao"] = df_aut.apply(_resolver_regiao, axis=1)

            # Callbacks dos selectboxes superiores para sincronização imediata
            def _on_change_reg():
                val = st.session_state["aut_sel_reg"]
                st.session_state["aut_filtro_reg"] = None if val == "Todas as Regiões" else val
                st.session_state["aut_empresa_selecionada"] = "Todas as empresas"

            def _on_change_uf():
                val = st.session_state["aut_sel_uf"]
                st.session_state["aut_filtro_uf"] = None if val == "Todos os Estados" else val
                st.session_state["aut_empresa_selecionada"] = "Todas as empresas"

            def _on_change_cid():
                val = st.session_state["aut_sel_cid"]
                st.session_state["aut_filtro_cid"] = None if val == "Todas as Cidades" else val
                st.session_state["aut_empresa_selecionada"] = "Todas as empresas"

            def _on_change_tipo():
                val = st.session_state["aut_sel_tipo"]
                st.session_state["aut_filtro_tipo"] = None if val == "Todos Atendimentos" else val
                st.session_state["aut_empresa_selecionada"] = "Todas as empresas"

            def _on_change_emp():
                st.session_state["aut_empresa_selecionada"] = st.session_state["aut_sel_empresa"]

            op_reg_aut = ["Todas as Regiões"] + sorted([x for x in df_aut["_regiao"].unique() if x and x != "Não informada"])
            st.session_state["aut_sel_reg"] = st.session_state["aut_filtro_reg"] if st.session_state["aut_filtro_reg"] in op_reg_aut else "Todas as Regiões"

            df_temp_uf = df_aut if not st.session_state["aut_filtro_reg"] else df_aut[df_aut["_regiao"] == st.session_state["aut_filtro_reg"]]
            op_uf_aut = ["Todos os Estados"] + sorted([x for x in df_temp_uf["_uf"].unique() if x])
            st.session_state["aut_sel_uf"] = st.session_state["aut_filtro_uf"] if st.session_state["aut_filtro_uf"] in op_uf_aut else "Todos os Estados"

            df_temp_cid = df_temp_uf if not st.session_state["aut_filtro_uf"] else df_temp_uf[df_temp_uf["_uf"] == st.session_state["aut_filtro_uf"]]
            op_cid_aut = ["Todas as Cidades"] + sorted([x for x in df_temp_cid["_cidade"].unique() if x])
            st.session_state["aut_sel_cid"] = st.session_state["aut_filtro_cid"] if st.session_state["aut_filtro_cid"] in op_cid_aut else "Todas as Cidades"

            op_tipo_aut = ["Todos Atendimentos"] + sorted([x for x in df_aut["_tipo"].unique() if x])
            st.session_state["aut_sel_tipo"] = st.session_state["aut_filtro_tipo"] if st.session_state["aut_filtro_tipo"] in op_tipo_aut else "Todos Atendimentos"

            def filtrar_aut_exceto(excluir_chave=None, incluir_empresa=True):
                df_t = df_aut.copy()
                if excluir_chave != "aut_filtro_reg" and st.session_state["aut_filtro_reg"]:
                    df_t = df_t[df_t["_regiao"] == st.session_state["aut_filtro_reg"]]
                if excluir_chave != "aut_filtro_uf" and st.session_state["aut_filtro_uf"]:
                    df_t = df_t[df_t["_uf"] == st.session_state["aut_filtro_uf"]]
                if excluir_chave != "aut_filtro_cid" and st.session_state["aut_filtro_cid"]:
                    df_t = df_t[df_t["_cidade"] == st.session_state["aut_filtro_cid"]]
                if excluir_chave != "aut_filtro_tipo" and st.session_state["aut_filtro_tipo"]:
                    df_t = df_t[df_t["_tipo"] == st.session_state["aut_filtro_tipo"]]
                if excluir_chave != "aut_filtro_classe" and st.session_state["aut_filtro_classe"]:
                    df_t = df_t[df_t["_classe"] == st.session_state["aut_filtro_classe"]]
                if incluir_empresa and excluir_chave != "aut_empresa_selecionada" and st.session_state["aut_empresa_selecionada"] != "Todas as empresas":
                    df_t = df_t[df_t["_nome"] == st.session_state["aut_empresa_selecionada"]]
                return df_t

            df_aut_sem_emp = filtrar_aut_exceto(excluir_chave="aut_empresa_selecionada", incluir_empresa=False).reset_index(drop=True)
            op_empresas = ["Todas as empresas"] + sorted(df_aut_sem_emp["_nome"].unique().tolist())
            if st.session_state["aut_empresa_selecionada"] not in op_empresas:
                st.session_state["aut_empresa_selecionada"] = "Todas as empresas"
            st.session_state["aut_sel_empresa"] = st.session_state["aut_empresa_selecionada"]

            fa1, fa2, fa3, fa4, fa5, fa6 = st.columns([0.95, 0.8, 1.0, 1.15, 1.35, 0.55])
            with fa1:
                st.selectbox("Região", options=op_reg_aut, label_visibility="collapsed", key="aut_sel_reg", on_change=_on_change_reg)
            with fa2:
                st.selectbox("Estado (UF)", options=op_uf_aut, label_visibility="collapsed", key="aut_sel_uf", on_change=_on_change_uf)
            with fa3:
                st.selectbox("Cidade", options=op_cid_aut, label_visibility="collapsed", key="aut_sel_cid", on_change=_on_change_cid)
            with fa4:
                st.selectbox("Tipo Atendimento", options=op_tipo_aut, label_visibility="collapsed", key="aut_sel_tipo", on_change=_on_change_tipo)
            with fa5:
                st.selectbox("Selecionar Empresa", options=op_empresas, label_visibility="collapsed", key="aut_sel_empresa", on_change=_on_change_emp)
            with fa6:
                filtros_aut_ativos = [v for v in [
                    st.session_state["aut_filtro_reg"], st.session_state["aut_filtro_uf"],
                    st.session_state["aut_filtro_cid"], st.session_state["aut_filtro_tipo"],
                    st.session_state["aut_filtro_classe"],
                    None if st.session_state["aut_empresa_selecionada"] == "Todas as empresas" else st.session_state["aut_empresa_selecionada"]
                ] if v is not None]
                if filtros_aut_ativos:
                    st.button("🔄 Limpar", on_click=limpar_filtros_aut, type="primary", use_container_width=True)

            if filtros_aut_ativos:
                st.markdown(
                    f"<span style='color:{COR_TEXTO_GERAL}; font-weight:900; font-size:16px;'>🔍 Filtros ativos: {' | '.join(filtros_aut_ativos)}</span>",
                    unsafe_allow_html=True
                )

            df_aut_exibicao = filtrar_aut_exceto(excluir_chave=None, incluir_empresa=True).reset_index(drop=True)
            sig_aut_charts = "|".join([
                str(st.session_state["aut_filtro_reg"]),
                str(st.session_state["aut_filtro_uf"]),
                str(st.session_state["aut_filtro_cid"]),
                str(st.session_state["aut_filtro_tipo"]),
                str(st.session_state["aut_filtro_classe"]),
                str(st.session_state["aut_empresa_selecionada"]),
            ])

            if len(df_aut_exibicao) == 1:
                emp_row = df_aut_exibicao.iloc[0]
                q_gmaps = urllib.parse.urlencode({"api": "1", "query": f"{emp_row['_nome']}, {emp_row['_endereco']}, {emp_row['_cidade']} - {emp_row['_uf']}"})
                url_gmaps = f"https://www.google.com/maps/search/?{q_gmaps}"
                st.markdown(f"""
                    <div class="nota-meta-banner">
                        <span style="color:#F5B800; font-weight:900; font-size:22px;">🏢 {html.escape(emp_row['_nome'])}</span>
                        &nbsp;&nbsp;<span class="w3-badge-interno">{html.escape(emp_row['_cidade'])} - {html.escape(emp_row['_uf'])} ({html.escape(emp_row['_regiao'])})</span>
                        <br><span style="font-size:17px;">📞 <b>Telefone:</b> {html.escape(emp_row['_telefone'] or '-')} &nbsp;|&nbsp; 🛠️ <b>Atendimento:</b> {html.escape(emp_row['_tipo'] or '-')}</span>
                        <br><span style="font-size:16.5px;">📍 <b>Endereço:</b> {html.escape(emp_row['_endereco'] or '-')} &nbsp;—&nbsp; <a class="aut-gmaps-link" href="{url_gmaps}" target="_blank" rel="noopener noreferrer">🗺️ Abrir localização exata no Google Maps</a></span>
                    </div>
                """, unsafe_allow_html=True)

            ak1, ak2, ak3, ak4 = st.columns(4) if not is_mobile else (st.container(), st.container(), st.container(), st.container())
            with ak1:
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">🏢 AUTORIZADAS</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO};">{len(df_aut_exibicao)}</div>
                        <div class="kpi-sub">Total Rede: <b>{len(df_aut)}</b></div>
                    </div>
                """, unsafe_allow_html=True)
            with ak2:
                qtd_regs = df_aut_exibicao["_regiao"][df_aut_exibicao["_regiao"] != ""].nunique()
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">🌎 REGIÕES</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO};">{qtd_regs}</div>
                        <div class="kpi-sub">Cobertura regional</div>
                    </div>
                """, unsafe_allow_html=True)
            with ak3:
                qtd_ufs = df_aut_exibicao["_uf"][df_aut_exibicao["_uf"] != ""].nunique()
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">🗺️ ESTADOS (UFs)</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO};">{qtd_ufs}</div>
                        <div class="kpi-sub">Unidades Federativas</div>
                    </div>
                """, unsafe_allow_html=True)
            with ak4:
                qtd_cids = df_aut_exibicao["_cidade"][df_aut_exibicao["_cidade"] != ""].nunique()
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">📍 CIDADES</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO};">{qtd_cids}</div>
                        <div class="kpi-sub">Municípios atendidos</div>
                    </div>
                """, unsafe_allow_html=True)

            col_m1, col_m2, col_m3 = st.columns([1.25, 1.15, 1.15]) if not is_mobile else (st.container(), st.container(), st.container())

            with col_m1:
                st.markdown('<div class="section-title">🗺️ MAPA INTERATIVO (CLIQUE NO PINO PARA FILTRAR)</div>', unsafe_allow_html=True)

                dados_mapa = []
                for idx_m, r_p in df_aut_exibicao.iterrows():
                    lat_p = converter_numero_pt(r_p[col_lat_aut]) if col_lat_aut else None
                    lon_p = converter_numero_pt(r_p[col_lon_aut]) if col_lon_aut else None
                    exato = (lat_p is not None and lon_p is not None and -35 <= lat_p <= 6 and -75 <= lon_p <= -32)

                    if not exato:
                        lat_p, lon_p, exato = geocodificar_endereco_br(r_p["_endereco"], r_p["_cidade"], r_p["_uf"], r_p["_cep"])

                    if lat_p is not None and lon_p is not None:
                        dados_mapa.append({
                            "Nome": r_p["_nome"],
                            "Telefone": r_p["_telefone"] or "-",
                            "Cidade": r_p["_cidade"] or "-",
                            "UF": r_p["_uf"],
                            "Endereço": r_p["_endereco"] or "-",
                            "Atendimento": r_p["_tipo"] or "-",
                            "Lat": lat_p,
                            "Lon": lon_p,
                        })

                if dados_mapa:
                    df_mapa = pd.DataFrame(dados_mapa)

                    # Cálculo dinâmico de centro e zoom conforme a dispersão geográfica (dá zoom automático na cidade/estado)
                    if len(df_mapa) == 1:
                        centro_lat = float(df_mapa["Lat"].iloc[0])
                        centro_lon = float(df_mapa["Lon"].iloc[0])
                        zoom_mapa = 15.2
                    else:
                        centro_lat = float(df_mapa["Lat"].mean())
                        centro_lon = float(df_mapa["Lon"].mean())
                        span_lat = float(df_mapa["Lat"].max() - df_mapa["Lat"].min())
                        span_lon = float(df_mapa["Lon"].max() - df_mapa["Lon"].min())
                        max_span = max(span_lat, span_lon)
                        if max_span < 0.05:
                            zoom_mapa = 12.2
                        elif max_span < 0.25:
                            zoom_mapa = 10.5
                        elif max_span < 1.5:
                            zoom_mapa = 7.5
                        elif max_span < 6.0:
                            zoom_mapa = 5.4
                        else:
                            zoom_mapa = 3.2

                    fig_mapa = go.Figure()
                    # Camada externa (anel dourado para destaque tipo pino/alvo)
                    fig_mapa.add_trace(go.Scattermap(
                        lat=df_mapa["Lat"],
                        lon=df_mapa["Lon"],
                        mode="markers",
                        marker=dict(size=20, color="#F5B800", opacity=0.95),
                        hoverinfo="skip",
                        showlegend=False
                    ))
                    # Camada interna (núcleo azul-marinho escuro #030A26 de alto contraste)
                    fig_mapa.add_trace(go.Scattermap(
                        lat=df_mapa["Lat"],
                        lon=df_mapa["Lon"],
                        mode="markers",
                        marker=dict(size=12, color="#030A26", opacity=1.0),
                        customdata=df_mapa[["Nome", "Telefone", "Cidade", "UF", "Endereço", "Atendimento"]].values,
                        hovertemplate=(
                            "<b>📍 %{customdata[0]}</b><br>"
                            "📞 Tel: %{customdata[1]}<br>"
                            "🏙️ %{customdata[2]} - %{customdata[3]}<br>"
                            "🏠 %{customdata[4]}<br>"
                            "🛠️ %{customdata[5]}<extra></extra>"
                        ),
                        showlegend=False
                    ))
                    fig_mapa.update_layout(
                        map=dict(
                            style="carto-darkmatter" if st.session_state["tema_escuro"] else "open-street-map",
                            center=dict(lat=centro_lat, lon=centro_lon),
                            zoom=zoom_mapa
                        ),
                        height=390,
                        margin=dict(l=0, r=0, t=4, b=4),
                        paper_bgcolor=COR_PLOT_BG,
                        clickmode="event+select"
                    )
                    ev_mapa = st.plotly_chart(fig_mapa, use_container_width=True, on_select="rerun", selection_mode="points", key=f"mapa_aut_{sig_aut_charts}")
                    if ev_mapa and ev_mapa.selection.points:
                        pt_m = ev_mapa.selection.points[0]
                        emp_clicada = None
                        cdata = pt_m.get("customdata")
                        if cdata and len(cdata) > 0:
                            emp_clicada = str(cdata[0]).strip()
                        elif "point_index" in pt_m and pt_m["point_index"] < len(df_mapa):
                            emp_clicada = str(df_mapa.iloc[pt_m["point_index"]]["Nome"]).strip()

                        if emp_clicada and emp_clicada != st.session_state.get("_last_val_mapa_autorizadas_br"):
                            st.session_state["_last_val_mapa_autorizadas_br"] = emp_clicada
                            st.session_state["aut_empresa_selecionada"] = (
                                "Todas as empresas" if st.session_state["aut_empresa_selecionada"] == emp_clicada else emp_clicada
                            )
                            st.rerun()
                else:
                    st.info("Sem coordenadas disponíveis para o filtro selecionado.")

                st.markdown('<div class="section-title">🌎 POR REGIÃO (CLIQUE PARA FILTRAR)</div>', unsafe_allow_html=True)
                df_g_reg = filtrar_aut_exceto("aut_filtro_reg", incluir_empresa=True)
                s_reg_a = df_g_reg["_regiao"][df_g_reg["_regiao"] != ""]
                cont_reg_a = s_reg_a.value_counts().reset_index()
                cont_reg_a.columns = ["Região", "Quantidade"]
                cont_reg_a = cont_reg_a.sort_values("Quantidade", ascending=True)
                if len(cont_reg_a) > 0:
                    cores_reg_a = [COR_BARRA_SELECIONADA if v == st.session_state["aut_filtro_reg"] else COR_BARRA_PADRAO for v in cont_reg_a["Região"]]
                    txt_reg_a = [COR_TXT_DENTRO_SEL if v == st.session_state["aut_filtro_reg"] else COR_TXT_DENTRO_PADRAO for v in cont_reg_a["Região"]]
                    fig_reg_a = px.bar(cont_reg_a, x="Quantidade", y="Região", orientation="h", text="Quantidade")
                    fig_reg_a.update_traces(marker_color=cores_reg_a, textposition="auto", insidetextfont=dict(color=txt_reg_a, size=16, weight="bold"), outsidetextfont=dict(color=COR_TEXTO_GERAL, size=16, weight="bold"))
                    fig_reg_a.update_layout(height=230, margin=dict(l=0, r=30, t=5, b=5), xaxis_visible=False, yaxis_title=None, yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=16, weight="bold")), plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select")
                    ev_reg_a = st.plotly_chart(fig_reg_a, use_container_width=True, on_select="rerun", selection_mode="points", key=f"chart_aut_reg_{sig_aut_charts}")
                    processar_clique_grafico(
                        ev_reg_a, "chart_aut_reg", "aut_filtro_reg", lambda p: p["y"],
                        on_change_cb=lambda _: st.session_state.update({"aut_empresa_selecionada": "Todas as empresas"})
                    )

            with col_m2:
                st.markdown('<div class="section-title">🛠️ TIPO DE ATENDIMENTO (CLIQUE PARA FILTRAR)</div>', unsafe_allow_html=True)
                df_g_tipo = filtrar_aut_exceto("aut_filtro_tipo", incluir_empresa=True)
                s_tipo = df_g_tipo["_tipo"][df_g_tipo["_tipo"] != ""]
                if len(s_tipo) > 0:
                    cont_tipo = s_tipo.value_counts().reset_index()
                    cont_tipo.columns = ["Tipo", "Quantidade"]
                    cores_tp = [COR_BARRA_SELECIONADA if v == st.session_state["aut_filtro_tipo"] else COR_BARRA_PADRAO for v in cont_tipo["Tipo"]]
                    y_max_tp = cont_tipo["Quantidade"].max() * 1.25
                    fig_tp = px.bar(cont_tipo, x="Tipo", y="Quantidade", text="Quantidade")
                    fig_tp.update_traces(marker_color=cores_tp, textposition="outside", outsidetextfont=dict(color=COR_TEXTO_GERAL, size=17, weight="bold"))
                    fig_tp.update_layout(height=360, margin=dict(l=5, r=5, t=15, b=10), yaxis=dict(visible=False, range=[0, y_max_tp]), xaxis_title=None, xaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=14, weight="bold")), plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select")
                    ev_tp = st.plotly_chart(fig_tp, use_container_width=True, on_select="rerun", selection_mode="points", key=f"chart_aut_tipo_{sig_aut_charts}")
                    processar_clique_grafico(
                        ev_tp, "chart_aut_tipo", "aut_filtro_tipo", lambda p: p["x"],
                        on_change_cb=lambda _: st.session_state.update({"aut_empresa_selecionada": "Todas as empresas"})
                    )
                else:
                    st.info("Coluna de Tipo de Atendimento não encontrada.")

                if col_classe_aut:
                    st.markdown('<div class="section-title">🏷️ CLASSE (CLIQUE PARA FILTRAR)</div>', unsafe_allow_html=True)
                    df_g_cls = filtrar_aut_exceto("aut_filtro_classe", incluir_empresa=True)
                    s_cls = df_g_cls["_classe"][df_g_cls["_classe"] != ""]
                    if len(s_cls) > 0:
                        cont_cls = s_cls.value_counts().reset_index()
                        cont_cls.columns = ["Classe", "Quantidade"]
                        cont_cls = cont_cls.sort_values("Quantidade", ascending=True)
                        cores_cl = [COR_BARRA_SELECIONADA if v == st.session_state["aut_filtro_classe"] else COR_BARRA_PADRAO for v in cont_cls["Classe"]]
                        txt_cl = [COR_TXT_DENTRO_SEL if v == st.session_state["aut_filtro_classe"] else COR_TXT_DENTRO_PADRAO for v in cont_cls["Classe"]]
                        fig_cl = px.bar(cont_cls, x="Quantidade", y="Classe", orientation="h", text="Quantidade")
                        fig_cl.update_traces(marker_color=cores_cl, textposition="auto", insidetextfont=dict(color=txt_cl, size=16, weight="bold"), outsidetextfont=dict(color=COR_TEXTO_GERAL, size=16, weight="bold"))
                        fig_cl.update_layout(height=230, margin=dict(l=0, r=35, t=5, b=5), xaxis_visible=False, yaxis_title=None, yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=16, weight="bold")), plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select")
                        ev_cl = st.plotly_chart(fig_cl, use_container_width=True, on_select="rerun", selection_mode="points", key=f"chart_aut_cls_{sig_aut_charts}")
                        processar_clique_grafico(
                            ev_cl, "chart_aut_classe", "aut_filtro_classe", lambda p: p["y"],
                            on_change_cb=lambda _: st.session_state.update({"aut_empresa_selecionada": "Todas as empresas"})
                        )

            with col_m3:
                st.markdown('<div class="section-title">🗺️ POR ESTADO (CLIQUE PARA FILTRAR)</div>', unsafe_allow_html=True)
                df_g_uf = filtrar_aut_exceto("aut_filtro_uf", incluir_empresa=True)
                s_uf_p = df_g_uf["_uf"][df_g_uf["_uf"] != ""]
                if len(s_uf_p) > 0:
                    cont_uf_p = s_uf_p.value_counts().head(10).reset_index()
                    cont_uf_p.columns = ["UF", "Quantidade"]
                    cores_uf_pie = [
                        "#F5B800" if u == st.session_state["aut_filtro_uf"] else PALETA_AZUL_ESCURO[i % len(PALETA_AZUL_ESCURO)]
                        for i, u in enumerate(cont_uf_p["UF"])
                    ]
                    fig_uf_pie = px.pie(cont_uf_p, values="Quantidade", names="UF", hole=0.35)
                    fig_uf_pie.update_traces(
                        marker=dict(colors=cores_uf_pie, line=dict(color="#FFFFFF", width=1.5)),
                        textinfo="value",
                        textfont=dict(color="#FFFFFF", size=16, weight="bold")
                    )
                    fig_uf_pie.update_layout(
                        height=300, margin=dict(l=0, r=0, t=5, b=5),
                        plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG,
                        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.0, font=dict(color=COR_TEXTO_GERAL, size=14, weight="bold")),
                        clickmode="event+select"
                    )
                    ev_uf_p = st.plotly_chart(fig_uf_pie, use_container_width=True, on_select="rerun", selection_mode="points", key=f"chart_aut_uf_{sig_aut_charts}")
                    processar_clique_grafico(
                        ev_uf_p, "chart_aut_uf_pie", "aut_filtro_uf", lambda p: p["label"],
                        on_change_cb=lambda _: st.session_state.update({"aut_empresa_selecionada": "Todas as empresas"})
                    )

                st.markdown('<div class="section-title">📍 POR CIDADE (CLIQUE P/ ZOOM NO MAPA)</div>', unsafe_allow_html=True)
                df_g_cid = filtrar_aut_exceto("aut_filtro_cid", incluir_empresa=True)
                s_cid_p = df_g_cid["_cidade"][df_g_cid["_cidade"] != ""]
                if len(s_cid_p) > 0:
                    cont_cid_p = s_cid_p.value_counts().head(10).reset_index()
                    cont_cid_p.columns = ["Cidade", "Quantidade"]
                    cores_cid_pie = [
                        "#030A26" if c == st.session_state["aut_filtro_cid"] else PALETA_DOURADO_QUENTE[i % len(PALETA_DOURADO_QUENTE)]
                        for i, c in enumerate(cont_cid_p["Cidade"])
                    ]
                    fig_cid_pie = px.pie(cont_cid_p, values="Quantidade", names="Cidade", hole=0.35)
                    fig_cid_pie.update_traces(
                        marker=dict(colors=cores_cid_pie, line=dict(color="#FFFFFF", width=1.5)),
                        textinfo="value",
                        textfont=dict(color="#030A26", size=16, weight="bold")
                    )
                    fig_cid_pie.update_layout(
                        height=300, margin=dict(l=0, r=0, t=5, b=5),
                        plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG,
                        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.0, font=dict(color=COR_TEXTO_GERAL, size=13, weight="bold")),
                        clickmode="event+select"
                    )
                    ev_cid_p = st.plotly_chart(fig_cid_pie, use_container_width=True, on_select="rerun", selection_mode="points", key=f"chart_aut_cid_{sig_aut_charts}")
                    processar_clique_grafico(
                        ev_cid_p, "chart_aut_cid_pie", "aut_filtro_cid", lambda p: p["label"],
                        on_change_cb=lambda _: st.session_state.update({"aut_empresa_selecionada": "Todas as empresas"})
                    )

            st.markdown(f"<hr style='margin: 10px 0 10px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
            st.markdown('<div class="section-title">RELAÇÃO GERAL DE AUTORIZADAS (CLIQUE EM UMA LINHA PARA LOCALIZAR NO MAPA)</div>', unsafe_allow_html=True)

            df_tab_aut = pd.DataFrame({
                "NOME USUAL / PARCEIRO": df_aut_exibicao["_nome"],
                "REGIÃO": df_aut_exibicao["_regiao"],
                "UF": df_aut_exibicao["_uf"],
                "CIDADE": df_aut_exibicao["_cidade"],
                "ENDEREÇO": df_aut_exibicao["_endereco"],
                "TELEFONE": df_aut_exibicao["_telefone"],
                "TIPO ATENDIMENTO": df_aut_exibicao["_tipo"],
                "CLASSE": df_aut_exibicao["_classe"],
            }).reset_index(drop=True)

            def estilizar_linhas_aut(row):
                nome_r = row["NOME USUAL / PARCEIRO"]
                if st.session_state["aut_empresa_selecionada"] != "Todas as empresas" and nome_r == st.session_state["aut_empresa_selecionada"]:
                    return ["background-color: #F5B800; color: #030A26; font-weight: bold; font-size: 16.5px;"] * len(row)
                bg_linha = "#030A26" if row.name % 2 == 0 else "#0A153A"
                return [f"background-color: {bg_linha}; color: #FFFFFF; font-size: 16.5px;"] * len(row)

            styler_aut = (
                df_tab_aut.style
                .apply(estilizar_linhas_aut, axis=1)
                .set_table_styles([
                    {"selector": "th", "props": [("background-color", "#030A26"), ("color", "#F5B800"), ("font-weight", "bold"), ("font-size", "16.5px")]}
                ])
            )

            ev_tab_aut = st.dataframe(
                styler_aut,
                height=390,
                use_container_width=True,
                hide_index=True,
                on_select="rerun",
                selection_mode="single-row",
                key=f"tabela_aut_{sig_aut_charts}"
            )
            if ev_tab_aut:
                rows_sel_a = ev_tab_aut.selection.rows
                if rows_sel_a:
                    emp_tab_clicada = str(df_tab_aut.loc[rows_sel_a[0], "NOME USUAL / PARCEIRO"]).strip()
                    if emp_tab_clicada and emp_tab_clicada != st.session_state.get("_last_val_tabela_autorizadas_interativa"):
                        st.session_state["_last_val_tabela_autorizadas_interativa"] = emp_tab_clicada
                        st.session_state["aut_empresa_selecionada"] = (
                            "Todas as empresas" if st.session_state["aut_empresa_selecionada"] == emp_tab_clicada else emp_tab_clicada
                        )
                        st.rerun()

    except Exception as e:
        st.error(f"Erro ao carregar a aba AUTORIZADAS: {e}")

# ==========================================
# PÁGINA AUTORIZADAS (CARREGAMENTO RÁPIDO + INTERATIVIDADE + AUTO-ZOOM)
# ==========================================
elif pagina == "Autorizadas":
    for k_aut in ["aut_filtro_reg", "aut_filtro_uf", "aut_filtro_cid", "aut_filtro_tipo", "aut_filtro_classe"]:
        if k_aut not in st.session_state:
            st.session_state[k_aut] = None
    if "aut_empresa_selecionada" not in st.session_state:
        st.session_state["aut_empresa_selecionada"] = "Todas as empresas"

    def limpar_filtros_aut():
        for k_aut in ["aut_filtro_reg", "aut_filtro_uf", "aut_filtro_cid", "aut_filtro_tipo", "aut_filtro_classe"]:
            st.session_state[k_aut] = None
        st.session_state["aut_empresa_selecionada"] = "Todas as empresas"
        for ck in ["chart_aut_reg", "chart_aut_uf_pie", "chart_aut_cid_pie", "chart_aut_tipo", "chart_aut_classe", "mapa_autorizadas_br", "tabela_autorizadas_interativa"]:
            st.session_state.pop(f"_last_val_{ck}", None)

    try:
        df_aut = carregar_aba("AUTORIZADAS")
        df_aut = df_aut.dropna(how="all").copy()

        if len(df_aut) == 0:
            st.warning("Nenhum parceiro encontrado na aba 'AUTORIZADAS'.")
        else:
            col_nome_aut = encontrar_coluna(df_aut, ["NOME USUAL", "RAZÃO SOCIAL", "RAZAO SOCIAL", "NOME", "AUTORIZADA", "PARCEIRO", "ASSISTÊNCIA", "ASSISTENCIA", "CLIENTE"])
            col_reg_aut = encontrar_coluna(df_aut, ["REGIÃO", "REGIAO"])
            col_uf_aut = encontrar_coluna(df_aut, ["UF", "ESTADO", "SIGLA"])
            col_cid_aut = encontrar_coluna(df_aut, ["CIDADE", "MUNICÍPIO", "MUNICIPIO"])
            col_end_aut = encontrar_coluna(df_aut, ["ENDEREÇO", "ENDERECO", "LOGRADOURO", "RUA"])
            col_cep_aut = encontrar_coluna(df_aut, ["CEP"])
            col_lat_aut = encontrar_coluna(df_aut, ["LATITUDE", "LAT"])
            col_lon_aut = encontrar_coluna(df_aut, ["LONGITUDE", "LON", "LNG"])
            col_tel_aut = encontrar_coluna(df_aut, ["TELEFONE PRINCIPAL", "TELEFONE", "FONE", "CONTATO", "CELULAR", "WHATSAPP"])
            col_tipo_aut = encontrar_coluna(df_aut, ["TIPO DE ATENDIMENTO PRESTADO", "TIPO DE ATENDIMENTO", "ATENDIMENTO", "MODALIDADE"])
            col_classe_aut = encontrar_coluna(df_aut, ["CLASSE", "CLASSIFICAÇÃO", "CLASSIFICACAO", "CATEGORIA"])

            if not col_nome_aut:
                col_nome_aut = df_aut.columns[0]

            df_aut["_nome"] = df_aut[col_nome_aut].apply(limpar_celula_texto)
            df_aut = df_aut[df_aut["_nome"] != ""].copy()

            df_aut["_cidade"] = df_aut[col_cid_aut].apply(limpar_celula_texto) if col_cid_aut else ""
            df_aut["_endereco"] = df_aut[col_end_aut].apply(limpar_celula_texto) if col_end_aut else ""
            df_aut["_cep"] = df_aut[col_cep_aut].apply(limpar_celula_texto) if col_cep_aut else ""
            df_aut["_telefone"] = df_aut[col_tel_aut].apply(limpar_celula_texto) if col_tel_aut else ""
            df_aut["_tipo"] = df_aut[col_tipo_aut].apply(limpar_celula_texto) if col_tipo_aut else ""
            df_aut["_classe"] = df_aut[col_classe_aut].apply(limpar_celula_texto) if col_classe_aut else ""

            df_aut["_uf"] = df_aut.apply(
                lambda r: extrair_uf_oficial(
                    r[col_uf_aut] if col_uf_aut else "",
                    r["_endereco"],
                    r["_nome"],
                    r["_cidade"]
                ),
                axis=1
            )

            def _resolver_regiao(r):
                if col_reg_aut:
                    reg_plan = limpar_celula_texto(r[col_reg_aut])
                    if reg_plan and normalizar_texto_sem_acento(reg_plan) in ["NORTE", "NORDESTE", "CENTRO-OESTE", "CENTRO OESTE", "SUDESTE", "SUL"]:
                        return "Centro-Oeste" if "CENTRO" in normalizar_texto_sem_acento(reg_plan) else reg_plan.title()
                uf_c = r["_uf"]
                if uf_c in SIGLAS_UF_OFICIAIS:
                    return SIGLAS_UF_OFICIAIS[uf_c][1]
                return "Não informada"

            df_aut["_regiao"] = df_aut.apply(_resolver_regiao, axis=1)

            def _on_change_reg():
                val = st.session_state["aut_sel_reg"]
                st.session_state["aut_filtro_reg"] = None if val == "Todas as Regiões" else val
                st.session_state["aut_empresa_selecionada"] = "Todas as empresas"

            def _on_change_uf():
                val = st.session_state["aut_sel_uf"]
                st.session_state["aut_filtro_uf"] = None if val == "Todos os Estados" else val
                st.session_state["aut_empresa_selecionada"] = "Todas as empresas"

            def _on_change_cid():
                val = st.session_state["aut_sel_cid"]
                st.session_state["aut_filtro_cid"] = None if val == "Todas as Cidades" else val
                st.session_state["aut_empresa_selecionada"] = "Todas as empresas"

            def _on_change_tipo():
                val = st.session_state["aut_sel_tipo"]
                st.session_state["aut_filtro_tipo"] = None if val == "Todos Atendimentos" else val
                st.session_state["aut_empresa_selecionada"] = "Todas as empresas"

            def _on_change_emp():
                st.session_state["aut_empresa_selecionada"] = st.session_state["aut_sel_empresa"]

            op_reg_aut = ["Todas as Regiões"] + sorted([x for x in df_aut["_regiao"].unique() if x and x != "Não informada"])
            idx_reg_a = op_reg_aut.index(st.session_state["aut_filtro_reg"]) if st.session_state["aut_filtro_reg"] in op_reg_aut else 0

            df_temp_uf = df_aut if not st.session_state["aut_filtro_reg"] else df_aut[df_aut["_regiao"] == st.session_state["aut_filtro_reg"]]
            op_uf_aut = ["Todos os Estados"] + sorted([x for x in df_temp_uf["_uf"].unique() if x])
            idx_uf_a = op_uf_aut.index(st.session_state["aut_filtro_uf"]) if st.session_state["aut_filtro_uf"] in op_uf_aut else 0

            df_temp_cid = df_temp_uf if not st.session_state["aut_filtro_uf"] else df_temp_uf[df_temp_uf["_uf"] == st.session_state["aut_filtro_uf"]]
            op_cid_aut = ["Todas as Cidades"] + sorted([x for x in df_temp_cid["_cidade"].unique() if x])
            idx_cid_a = op_cid_aut.index(st.session_state["aut_filtro_cid"]) if st.session_state["aut_filtro_cid"] in op_cid_aut else 0

            op_tipo_aut = ["Todos Atendimentos"] + sorted([x for x in df_aut["_tipo"].unique() if x])
            idx_tp_a = op_tipo_aut.index(st.session_state["aut_filtro_tipo"]) if st.session_state["aut_filtro_tipo"] in op_tipo_aut else 0

            def filtrar_aut_exceto(excluir_chave=None, incluir_empresa=True):
                df_t = df_aut.copy()
                if excluir_chave != "aut_filtro_reg" and st.session_state["aut_filtro_reg"]:
                    df_t = df_t[df_t["_regiao"] == st.session_state["aut_filtro_reg"]]
                if excluir_chave != "aut_filtro_uf" and st.session_state["aut_filtro_uf"]:
                    df_t = df_t[df_t["_uf"] == st.session_state["aut_filtro_uf"]]
                if excluir_chave != "aut_filtro_cid" and st.session_state["aut_filtro_cid"]:
                    df_t = df_t[df_t["_cidade"] == st.session_state["aut_filtro_cid"]]
                if excluir_chave != "aut_filtro_tipo" and st.session_state["aut_filtro_tipo"]:
                    df_t = df_t[df_t["_tipo"] == st.session_state["aut_filtro_tipo"]]
                if excluir_chave != "aut_filtro_classe" and st.session_state["aut_filtro_classe"]:
                    df_t = df_t[df_t["_classe"] == st.session_state["aut_filtro_classe"]]
                if incluir_empresa and excluir_chave != "aut_empresa_selecionada" and st.session_state["aut_empresa_selecionada"] != "Todas as empresas":
                    df_t = df_t[df_t["_nome"] == st.session_state["aut_empresa_selecionada"]]
                return df_t

            df_aut_sem_emp = filtrar_aut_exceto(excluir_chave="aut_empresa_selecionada", incluir_empresa=False).reset_index(drop=True)
            op_empresas = ["Todas as empresas"] + sorted(df_aut_sem_emp["_nome"].unique().tolist())
            if st.session_state["aut_empresa_selecionada"] not in op_empresas:
                st.session_state["aut_empresa_selecionada"] = "Todas as empresas"
            idx_emp_a = op_empresas.index(st.session_state["aut_empresa_selecionada"])

            fa1, fa2, fa3, fa4, fa5, fa6 = st.columns([0.95, 0.8, 1.0, 1.15, 1.35, 0.55])
            with fa1:
                st.selectbox("Região", options=op_reg_aut, index=idx_reg_a, label_visibility="collapsed", key="aut_sel_reg", on_change=_on_change_reg)
            with fa2:
                st.selectbox("Estado (UF)", options=op_uf_aut, index=idx_uf_a, label_visibility="collapsed", key="aut_sel_uf", on_change=_on_change_uf)
            with fa3:
                st.selectbox("Cidade", options=op_cid_aut, index=idx_cid_a, label_visibility="collapsed", key="aut_sel_cid", on_change=_on_change_cid)
            with fa4:
                st.selectbox("Tipo Atendimento", options=op_tipo_aut, index=idx_tp_a, label_visibility="collapsed", key="aut_sel_tipo", on_change=_on_change_tipo)
            with fa5:
                st.selectbox("Selecionar Empresa", options=op_empresas, index=idx_emp_a, label_visibility="collapsed", key="aut_sel_empresa", on_change=_on_change_emp)
            with fa6:
                filtros_aut_ativos = [v for v in [
                    st.session_state["aut_filtro_reg"], st.session_state["aut_filtro_uf"],
                    st.session_state["aut_filtro_cid"], st.session_state["aut_filtro_tipo"],
                    st.session_state["aut_filtro_classe"],
                    None if st.session_state["aut_empresa_selecionada"] == "Todas as empresas" else st.session_state["aut_empresa_selecionada"]
                ] if v is not None]
                if filtros_aut_ativos:
                    st.button("🔄 Limpar", on_click=limpar_filtros_aut, type="primary", use_container_width=True)

            if filtros_aut_ativos:
                st.markdown(
                    f"<span style='color:{COR_TEXTO_GERAL}; font-weight:900; font-size:16px;'>🔍 Filtros ativos: {' | '.join(filtros_aut_ativos)}</span>",
                    unsafe_allow_html=True
                )

            df_aut_exibicao = filtrar_aut_exceto(excluir_chave=None, incluir_empresa=True).reset_index(drop=True)

            if len(df_aut_exibicao) == 1:
                emp_row = df_aut_exibicao.iloc[0]
                q_gmaps = urllib.parse.urlencode({"api": "1", "query": f"{emp_row['_nome']}, {emp_row['_endereco']}, {emp_row['_cidade']} - {emp_row['_uf']}"})
                url_gmaps = f"https://www.google.com/maps/search/?{q_gmaps}"
                st.markdown(f"""
                    <div class="nota-meta-banner">
                        <span style="color:#F5B800; font-weight:900; font-size:22px;">🏢 {html.escape(emp_row['_nome'])}</span>
                        &nbsp;&nbsp;<span class="w3-badge-interno">{html.escape(emp_row['_cidade'])} - {html.escape(emp_row['_uf'])} ({html.escape(emp_row['_regiao'])})</span>
                        <br><span style="font-size:17px;">📞 <b>Telefone:</b> {html.escape(emp_row['_telefone'] or '-')} &nbsp;|&nbsp; 🛠️ <b>Atendimento:</b> {html.escape(emp_row['_tipo'] or '-')}</span>
                        <br><span style="font-size:16.5px;">📍 <b>Endereço:</b> {html.escape(emp_row['_endereco'] or '-')} &nbsp;—&nbsp; <a class="aut-gmaps-link" href="{url_gmaps}" target="_blank" rel="noopener noreferrer">🗺️ Abrir localização exata no Google Maps</a></span>
                    </div>
                """, unsafe_allow_html=True)

            ak1, ak2, ak3, ak4 = st.columns(4) if not is_mobile else (st.container(), st.container(), st.container(), st.container())
            with ak1:
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">🏢 AUTORIZADAS</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO};">{len(df_aut_exibicao)}</div>
                        <div class="kpi-sub">Total Rede: <b>{len(df_aut)}</b></div>
                    </div>
                """, unsafe_allow_html=True)
            with ak2:
                qtd_regs = df_aut_exibicao["_regiao"][df_aut_exibicao["_regiao"] != ""].nunique()
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">🌎 REGIÕES</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO};">{qtd_regs}</div>
                        <div class="kpi-sub">Cobertura regional</div>
                    </div>
                """, unsafe_allow_html=True)
            with ak3:
                qtd_ufs = df_aut_exibicao["_uf"][df_aut_exibicao["_uf"] != ""].nunique()
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">🗺️ ESTADOS (UFs)</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO};">{qtd_ufs}</div>
                        <div class="kpi-sub">Unidades Federativas</div>
                    </div>
                """, unsafe_allow_html=True)
            with ak4:
                qtd_cids = df_aut_exibicao["_cidade"][df_aut_exibicao["_cidade"] != ""].nunique()
                st.markdown(f"""
                    <div class="kpi-card">
                        <div class="kpi-title">📍 CIDADES</div>
                        <div class="kpi-value" style="font-size: {FONT_KPI_MEDIO};">{qtd_cids}</div>
                        <div class="kpi-sub">Municípios atendidos</div>
                    </div>
                """, unsafe_allow_html=True)

            col_m1, col_m2, col_m3 = st.columns([1.25, 1.15, 1.15]) if not is_mobile else (st.container(), st.container(), st.container())

            with col_m1:
                st.markdown('<div class="section-title">🗺️ MAPA INTERATIVO (CLIQUE NO PINO PARA FILTRAR)</div>', unsafe_allow_html=True)

                # Evita travamento por excesso de requisições HTTP:
                # usa coordenadas da planilha; só geocodifica rua/CEP via API quando o filtro reduz para <= 25 parceiros.
                usar_api_geo = len(df_aut_exibicao) <= 25
                dados_mapa = []
                for idx_m, r_p in df_aut_exibicao.iterrows():
                    lat_p = converter_numero_pt(r_p[col_lat_aut]) if col_lat_aut else None
                    lon_p = converter_numero_pt(r_p[col_lon_aut]) if col_lon_aut else None
                    exato = (lat_p is not None and lon_p is not None and -35 <= lat_p <= 6 and -75 <= lon_p <= -32)

                    if not exato:
                        if usar_api_geo:
                            lat_p, lon_p, exato = geocodificar_endereco_br(r_p["_endereco"], r_p["_cidade"], r_p["_uf"], r_p["_cep"])
                        elif r_p["_uf"] in SIGLAS_UF_OFICIAIS:
                            _, _, lat_u, lon_u = SIGLAS_UF_OFICIAIS[r_p["_uf"]]
                            ang = idx_m * 2.39996
                            raio = 0.08 * np.sqrt((idx_m % 15) + 1)
                            lat_p = lat_u + raio * np.sin(ang)
                            lon_p = lon_u + raio * np.cos(ang)

                    if lat_p is not None and lon_p is not None:
                        dados_mapa.append({
                            "Nome": r_p["_nome"],
                            "Telefone": r_p["_telefone"] or "-",
                            "Cidade": r_p["_cidade"] or "-",
                            "UF": r_p["_uf"],
                            "Endereço": r_p["_endereco"] or "-",
                            "Atendimento": r_p["_tipo"] or "-",
                            "Lat": lat_p,
                            "Lon": lon_p,
                        })

                if dados_mapa:
                    df_mapa = pd.DataFrame(dados_mapa)

                    if len(df_mapa) == 1:
                        centro_lat = float(df_mapa["Lat"].iloc[0])
                        centro_lon = float(df_mapa["Lon"].iloc[0])
                        zoom_mapa = 15.0
                    else:
                        centro_lat = float(df_mapa["Lat"].mean())
                        centro_lon = float(df_mapa["Lon"].mean())
                        max_span = max(
                            float(df_mapa["Lat"].max() - df_mapa["Lat"].min()),
                            float(df_mapa["Lon"].max() - df_mapa["Lon"].min())
                        )
                        if max_span < 0.05:
                            zoom_mapa = 12.2
                        elif max_span < 0.25:
                            zoom_mapa = 10.5
                        elif max_span < 1.5:
                            zoom_mapa = 7.5
                        elif max_span < 6.0:
                            zoom_mapa = 5.4
                        else:
                            zoom_mapa = 3.2

                    fig_mapa = go.Figure(go.Scattermap(
                        lat=df_mapa["Lat"],
                        lon=df_mapa["Lon"],
                        mode="markers",
                        marker=dict(size=16, color="#030A26", opacity=0.92),
                        customdata=df_mapa[["Nome", "Telefone", "Cidade", "UF", "Endereço", "Atendimento"]].values,
                        hovertemplate=(
                            "<b>📍 %{customdata[0]}</b><br>"
                            "📞 Tel: %{customdata[1]}<br>"
                            "🏙️ %{customdata[2]} - %{customdata[3]}<br>"
                            "🏠 %{customdata[4]}<br>"
                            "🛠️ %{customdata[5]}<extra></extra>"
                        )
                    ))
                    fig_mapa.update_layout(
                        map=dict(
                            style="carto-darkmatter" if st.session_state["tema_escuro"] else "open-street-map",
                            center=dict(lat=centro_lat, lon=centro_lon),
                            zoom=zoom_mapa
                        ),
                        height=390,
                        margin=dict(l=0, r=0, t=4, b=4),
                        paper_bgcolor=COR_PLOT_BG,
                        clickmode="event+select"
                    )
                    ev_mapa = st.plotly_chart(fig_mapa, use_container_width=True, on_select="rerun", selection_mode="points", key="mapa_autorizadas_br")
                    if ev_mapa and ev_mapa.selection.points:
                        pt_m = ev_mapa.selection.points[0]
                        emp_clicada = None
                        cdata = pt_m.get("customdata")
                        if cdata and len(cdata) > 0:
                            emp_clicada = str(cdata[0]).strip()
                        elif "point_index" in pt_m and pt_m["point_index"] < len(df_mapa):
                            emp_clicada = str(df_mapa.iloc[pt_m["point_index"]]["Nome"]).strip()

                        if emp_clicada and emp_clicada != st.session_state.get("_last_val_mapa_autorizadas_br"):
                            st.session_state["_last_val_mapa_autorizadas_br"] = emp_clicada
                            st.session_state["aut_empresa_selecionada"] = (
                                "Todas as empresas" if st.session_state["aut_empresa_selecionada"] == emp_clicada else emp_clicada
                            )
                            st.rerun()

                    if not usar_api_geo:
                        st.caption("ℹ️ Exibindo visão geral por estado. Filtre uma **Cidade** ou **Estado** para carregar a localização exata de rua/CEP.")
                else:
                    st.info("Sem coordenadas disponíveis para o filtro selecionado.")

                st.markdown('<div class="section-title">🌎 POR REGIÃO (CLIQUE PARA FILTRAR)</div>', unsafe_allow_html=True)
                df_g_reg = filtrar_aut_exceto("aut_filtro_reg", incluir_empresa=True)
                s_reg_a = df_g_reg["_regiao"][df_g_reg["_regiao"] != ""]
                cont_reg_a = s_reg_a.value_counts().reset_index()
                cont_reg_a.columns = ["Região", "Quantidade"]
                cont_reg_a = cont_reg_a.sort_values("Quantidade", ascending=True)
                if len(cont_reg_a) > 0:
                    cores_reg_a = [COR_BARRA_SELECIONADA if v == st.session_state["aut_filtro_reg"] else COR_BARRA_PADRAO for v in cont_reg_a["Região"]]
                    txt_reg_a = [COR_TXT_DENTRO_SEL if v == st.session_state["aut_filtro_reg"] else COR_TXT_DENTRO_PADRAO for v in cont_reg_a["Região"]]
                    fig_reg_a = px.bar(cont_reg_a, x="Quantidade", y="Região", orientation="h", text="Quantidade")
                    fig_reg_a.update_traces(marker_color=cores_reg_a, textposition="auto", insidetextfont=dict(color=txt_reg_a, size=16, weight="bold"), outsidetextfont=dict(color=COR_TEXTO_GERAL, size=16, weight="bold"))
                    fig_reg_a.update_layout(height=230, margin=dict(l=0, r=30, t=5, b=5), xaxis_visible=False, yaxis_title=None, yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=16, weight="bold")), plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select")
                    ev_reg_a = st.plotly_chart(fig_reg_a, use_container_width=True, on_select="rerun", selection_mode="points", key="chart_aut_reg")
                    processar_clique_grafico(
                        ev_reg_a, "chart_aut_reg", "aut_filtro_reg", lambda p: p["y"],
                        on_change_cb=lambda _: st.session_state.update({"aut_empresa_selecionada": "Todas as empresas"})
                    )

            with col_m2:
                st.markdown('<div class="section-title">🛠️ TIPO DE ATENDIMENTO (CLIQUE PARA FILTRAR)</div>', unsafe_allow_html=True)
                df_g_tipo = filtrar_aut_exceto("aut_filtro_tipo", incluir_empresa=True)
                s_tipo = df_g_tipo["_tipo"][df_g_tipo["_tipo"] != ""]
                if len(s_tipo) > 0:
                    cont_tipo = s_tipo.value_counts().reset_index()
                    cont_tipo.columns = ["Tipo", "Quantidade"]
                    cores_tp = [COR_BARRA_SELECIONADA if v == st.session_state["aut_filtro_tipo"] else COR_BARRA_PADRAO for v in cont_tipo["Tipo"]]
                    y_max_tp = cont_tipo["Quantidade"].max() * 1.25
                    fig_tp = px.bar(cont_tipo, x="Tipo", y="Quantidade", text="Quantidade")
                    fig_tp.update_traces(marker_color=cores_tp, textposition="outside", outsidetextfont=dict(color=COR_TEXTO_GERAL, size=17, weight="bold"))
                    fig_tp.update_layout(height=360, margin=dict(l=5, r=5, t=15, b=10), yaxis=dict(visible=False, range=[0, y_max_tp]), xaxis_title=None, xaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=14, weight="bold")), plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select")
                    ev_tp = st.plotly_chart(fig_tp, use_container_width=True, on_select="rerun", selection_mode="points", key="chart_aut_tipo")
                    processar_clique_grafico(
                        ev_tp, "chart_aut_tipo", "aut_filtro_tipo", lambda p: p["x"],
                        on_change_cb=lambda _: st.session_state.update({"aut_empresa_selecionada": "Todas as empresas"})
                    )
                else:
                    st.info("Coluna de Tipo de Atendimento não encontrada.")

                if col_classe_aut:
                    st.markdown('<div class="section-title">🏷️ CLASSE (CLIQUE PARA FILTRAR)</div>', unsafe_allow_html=True)
                    df_g_cls = filtrar_aut_exceto("aut_filtro_classe", incluir_empresa=True)
                    s_cls = df_g_cls["_classe"][df_g_cls["_classe"] != ""]
                    if len(s_cls) > 0:
                        cont_cls = s_cls.value_counts().reset_index()
                        cont_cls.columns = ["Classe", "Quantidade"]
                        cont_cls = cont_cls.sort_values("Quantidade", ascending=True)
                        cores_cl = [COR_BARRA_SELECIONADA if v == st.session_state["aut_filtro_classe"] else COR_BARRA_PADRAO for v in cont_cls["Classe"]]
                        txt_cl = [COR_TXT_DENTRO_SEL if v == st.session_state["aut_filtro_classe"] else COR_TXT_DENTRO_PADRAO for v in cont_cls["Classe"]]
                        fig_cl = px.bar(cont_cls, x="Quantidade", y="Classe", orientation="h", text="Quantidade")
                        fig_cl.update_traces(marker_color=cores_cl, textposition="auto", insidetextfont=dict(color=txt_cl, size=16, weight="bold"), outsidetextfont=dict(color=COR_TEXTO_GERAL, size=16, weight="bold"))
                        fig_cl.update_layout(height=230, margin=dict(l=0, r=35, t=5, b=5), xaxis_visible=False, yaxis_title=None, yaxis=dict(tickfont=dict(color=COR_TEXTO_GERAL, size=16, weight="bold")), plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG, clickmode="event+select")
                        ev_cl = st.plotly_chart(fig_cl, use_container_width=True, on_select="rerun", selection_mode="points", key="chart_aut_classe")
                        processar_clique_grafico(
                            ev_cl, "chart_aut_classe", "aut_filtro_classe", lambda p: p["y"],
                            on_change_cb=lambda _: st.session_state.update({"aut_empresa_selecionada": "Todas as empresas"})
                        )

            with col_m3:
                st.markdown('<div class="section-title">🗺️ POR ESTADO (CLIQUE PARA FILTRAR)</div>', unsafe_allow_html=True)
                df_g_uf = filtrar_aut_exceto("aut_filtro_uf", incluir_empresa=True)
                s_uf_p = df_g_uf["_uf"][df_g_uf["_uf"] != ""]
                if len(s_uf_p) > 0:
                    cont_uf_p = s_uf_p.value_counts().head(10).reset_index()
                    cont_uf_p.columns = ["UF", "Quantidade"]
                    cores_uf_pie = [
                        "#F5B800" if u == st.session_state["aut_filtro_uf"] else PALETA_AZUL_ESCURO[i % len(PALETA_AZUL_ESCURO)]
                        for i, u in enumerate(cont_uf_p["UF"])
                    ]
                    fig_uf_pie = px.pie(cont_uf_p, values="Quantidade", names="UF", hole=0.35)
                    fig_uf_pie.update_traces(
                        marker=dict(colors=cores_uf_pie, line=dict(color="#FFFFFF", width=1.5)),
                        textinfo="value",
                        textfont=dict(color="#FFFFFF", size=16, weight="bold")
                    )
                    fig_uf_pie.update_layout(
                        height=300, margin=dict(l=0, r=0, t=5, b=5),
                        plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG,
                        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.0, font=dict(color=COR_TEXTO_GERAL, size=14, weight="bold")),
                        clickmode="event+select"
                    )
                    ev_uf_p = st.plotly_chart(fig_uf_pie, use_container_width=True, on_select="rerun", selection_mode="points", key="chart_aut_uf_pie")
                    processar_clique_grafico(
                        ev_uf_p, "chart_aut_uf_pie", "aut_filtro_uf", lambda p: p["label"],
                        on_change_cb=lambda _: st.session_state.update({"aut_empresa_selecionada": "Todas as empresas"})
                    )

                st.markdown('<div class="section-title">📍 POR CIDADE (CLIQUE P/ ZOOM NO MAPA)</div>', unsafe_allow_html=True)
                df_g_cid = filtrar_aut_exceto("aut_filtro_cid", incluir_empresa=True)
                s_cid_p = df_g_cid["_cidade"][df_g_cid["_cidade"] != ""]
                if len(s_cid_p) > 0:
                    cont_cid_p = s_cid_p.value_counts().head(10).reset_index()
                    cont_cid_p.columns = ["Cidade", "Quantidade"]
                    cores_cid_pie = [
                        "#030A26" if c == st.session_state["aut_filtro_cid"] else PALETA_DOURADO_QUENTE[i % len(PALETA_DOURADO_QUENTE)]
                        for i, c in enumerate(cont_cid_p["Cidade"])
                    ]
                    fig_cid_pie = px.pie(cont_cid_p, values="Quantidade", names="Cidade", hole=0.35)
                    fig_cid_pie.update_traces(
                        marker=dict(colors=cores_cid_pie, line=dict(color="#FFFFFF", width=1.5)),
                        textinfo="value",
                        textfont=dict(color="#030A26", size=16, weight="bold")
                    )
                    fig_cid_pie.update_layout(
                        height=300, margin=dict(l=0, r=0, t=5, b=5),
                        plot_bgcolor=COR_PLOT_BG, paper_bgcolor=COR_PLOT_BG,
                        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.0, font=dict(color=COR_TEXTO_GERAL, size=13, weight="bold")),
                        clickmode="event+select"
                    )
                    ev_cid_p = st.plotly_chart(fig_cid_pie, use_container_width=True, on_select="rerun", selection_mode="points", key="chart_aut_cid_pie")
                    processar_clique_grafico(
                        ev_cid_p, "chart_aut_cid_pie", "aut_filtro_cid", lambda p: p["label"],
                        on_change_cb=lambda _: st.session_state.update({"aut_empresa_selecionada": "Todas as empresas"})
                    )

            st.markdown(f"<hr style='margin: 10px 0 10px 0; border-color: {COR_CARD_BORDA};'>", unsafe_allow_html=True)
            st.markdown('<div class="section-title">RELAÇÃO GERAL DE AUTORIZADAS (CLIQUE EM UMA LINHA PARA LOCALIZAR NO MAPA)</div>', unsafe_allow_html=True)

            df_tab_aut = pd.DataFrame({
                "NOME USUAL / PARCEIRO": df_aut_exibicao["_nome"],
                "REGIÃO": df_aut_exibicao["_regiao"],
                "UF": df_aut_exibicao["_uf"],
                "CIDADE": df_aut_exibicao["_cidade"],
                "ENDEREÇO": df_aut_exibicao["_endereco"],
                "TELEFONE": df_aut_exibicao["_telefone"],
                "TIPO ATENDIMENTO": df_aut_exibicao["_tipo"],
                "CLASSE": df_aut_exibicao["_classe"],
            }).reset_index(drop=True)

            def estilizar_linhas_aut(row):
                nome_r = row["NOME USUAL / PARCEIRO"]
                if st.session_state["aut_empresa_selecionada"] != "Todas as empresas" and nome_r == st.session_state["aut_empresa_selecionada"]:
                    return ["background-color: #F5B800; color: #030A26; font-weight: bold; font-size: 16.5px;"] * len(row)
                bg_linha = "#030A26" if row.name % 2 == 0 else "#0A153A"
                return [f"background-color: {bg_linha}; color: #FFFFFF; font-size: 16.5px;"] * len(row)

            styler_aut = (
                df_tab_aut.style
                .apply(estilizar_linhas_aut, axis=1)
                .set_table_styles([
                    {"selector": "th", "props": [("background-color", "#030A26"), ("color", "#F5B800"), ("font-weight", "bold"), ("font-size", "16.5px")]}
                ])
            )

            ev_tab_aut = st.dataframe(
                styler_aut,
                height=390,
                use_container_width=True,
                hide_index=True,
                on_select="rerun",
                selection_mode="single-row",
                key="tabela_autorizadas_interativa"
            )
            if ev_tab_aut:
                rows_sel_a = ev_tab_aut.selection.rows
                if rows_sel_a:
                    emp_tab_clicada = str(df_tab_aut.loc[rows_sel_a[0], "NOME USUAL / PARCEIRO"]).strip()
                    if emp_tab_clicada and emp_tab_clicada != st.session_state.get("_last_val_tabela_autorizadas_interativa"):
                        st.session_state["_last_val_tabela_autorizadas_interativa"] = emp_tab_clicada
                        st.session_state["aut_empresa_selecionada"] = (
                            "Todas as empresas" if st.session_state["aut_empresa_selecionada"] == emp_tab_clicada else emp_tab_clicada
                        )
                        st.rerun()

    except Exception as e:
        st.error(f"Erro ao carregar a aba AUTORIZADAS: {e}")
