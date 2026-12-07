import streamlit as st
import pandas as pd
import numpy as np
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

if "tema_escuro" not in st.session_state:
    st.session_state["tema_escuro"] = False
if "modo_celular" not in st.session_state:
    st.session_state["modo_celular"] = False

# ==========================================
# PALETA DE CORES CALIBRADA (ALTO CONTRASTE)
# ==========================================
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
    COR_TABELA_ATRASO_BG = "#7F1D1D"
    COR_TABELA_ATRASO_TXT = "#FFFFFF"
    COR_CONTROLE_BG = "#1E293B"
    COR_CONTROLE_BORDA = "#475569"
else:
    COR_FUNDO_APP = "#F8FAFC"
    COR_TEXTO_GERAL = "#0F172A"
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
    COR_CUSTO_TXT_FORA = "#0F172A"
    COR_ATRASO_BG = "#FEF2F2"
    COR_ATRASO_BORDA = "#FECACA"
    COR_ATRASO_TITULO = "#B91C1C"
    COR_ATRASO_TEXTO = "#7F1D1D"
    COR_TABELA_ATRASO_BG = "#FEE2E2"
    COR_TABELA_ATRASO_TXT = "#7F1D1D"
    COR_CONTROLE_BG = "#FFFFFF"
    COR_CONTROLE_BORDA = "#CBD5E1"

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

def calcular_dias_uteis(serie_datas, data_ref):
    """Calcula a diferença em dias úteis (segunda a sexta), ignorando sábados e domingos."""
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
opcoes_menu = ["Início", "Laboratório", "Suporte Técnico", "Custos", "Apontamentos", "3W"]

if "pagina_atual" not in st.session_state:
    st.session_state["pagina_atual"] = "Laboratório"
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
# PÁGINA 1: INÍCIO
# ==========================================
if pagina == "Início":
    st.subheader("Gestão à Vista - Diretrizes Estratégicas")
    col1, col2 = st.columns(2)
    with col1:
        st.info("**Propósito do GD de Serviços:** Assegurar a estabilidade e o ritmo do fluxo de reparos e trocas em garantia, eliminando gargalos no Gemba para garantir a disponibilidade de equipamentos reparados e o cumprimento dos prazos prometidos aos clientes.")
        st.success("**Conexão Estratégica A3E#1 VALOR (Hoshin Kanri):** Reduzir o tempo médio de resolução (TMR) para os equipamentos em garantia no laboratório e casos de falha em produtos com menos de 7 dias de uso (DOA).")
    with col2:
        st.warning("""
        **Variáveis e Metrificação SMART:**
        * Atingir o resultado em um TMR combinado (DOA+Laboratório) de **6 dias** em dez/26.
        * Ter uma redução do tempo médio de resolução do DOA de **12 dias para 10 dias** até dez/26.
        * Ter uma redução do tempo médio de consertos no laboratório de **3 para 2 dias** até dez/26.
        """)
        st.error("**Mecanismo de Reação:** Contenção imediata de desvios via apontamentos, 3W e abertura de A3 para falhas reincidentes, acionando a Cadeia de Ajuda em caso de bloqueio.")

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

    try:
        df_base = carregar_aba("OS")
        
        col_num = encontrar_coluna(df_base, ["Número", "Numero", "NÚMERO", "OS"])
        col_situacao = encontrar_coluna(df_base, ["Situação", "Situacao", "SITUAÇÃO", "SITUACAO", "Status"])
        col_custo = encontrar_coluna(df_base, ["Tipo de custo", "Tipo de Custo", "TIPO DE CUSTO", "Custo"])
        col_modelo = encontrar_coluna(df_base, ["Desc. modelo base", "Modelo", "Produto", "DESC. MODELO BASE"])
        col_cliente = encontrar_coluna(df_base, ["Cliente", "CLIENTE", "Razão Social"])
        col_emissao = encontrar_coluna(df_base, ["Emissão", "Emissao", "EMISSÃO", "Data", "Data Emissão"])

        # Calcula dias ÚTEIS (ignorando sábados e domingos)
        hoje = pd.Timestamp.now().normalize()
        if col_emissao:
            datas_dt = df_base[col_emissao].apply(converter_data_pt)
            df_base["Dias Úteis"] = calcular_dias_uteis(datas_dt, hoje)
        else:
            df_base["Dias Úteis"] = 0

        def verificar_atraso(row):
            if not col_situacao or pd.isna(row.get("Dias Úteis")):
                return False
            sit = str(row[col_situacao]).strip().lower()
            custo = str(row[col_custo]).strip().lower() if col_custo and pd.notna(row.get(col_custo)) else ""
            dias = row["Dias Úteis"]
            
            # Regras baseadas em dias úteis (segunda a sexta)
            if sit in ["aguardando_manu", "orcamento"] and dias >= 2:
                return True
            if sit == "manutencao" and custo == "garantia" and dias >= 2:
                return True
            if sit == "aguardando_aprov" and dias > 30:
                return True
            if sit in ["liberado", "liberada"] and dias > 60:
                return True
            if sit == "aberta" and dias > 90:
                return True
            return False

        df_base["_atrasada"] = df_base.apply(verificar_atraso, axis=1)

        # Barra de controles e filtro da lista de itens fora do prazo
        bar_c1, bar_c2, bar_c3, bar_c4 = st.columns([1.6, 0.9, 1.0, 0.7])
        
        with bar_c2:
            so_atrasadas = st.toggle("🚨 Apenas fora do prazo", value=False)
            
        with bar_c3:
            # Filtro específico para escolher qual status atrasado visualizar
            if col_situacao:
                status_atrasados_disponiveis = sorted(
                    df_base[df_base["_atrasada"]][col_situacao].dropna().unique().tolist()
                )
                opcoes_atraso = ["Filtrar atrasos: Todos"] + status_atrasados_disponiveis
                sel_atraso_status = st.selectbox(
                    "Filtro de atrasados",
                    options=opcoes_atraso,
                    label_visibility="collapsed",
                    disabled=len(status_atrasados_disponiveis) == 0
                )
            else:
                sel_atraso_status = "Filtrar atrasos: Todos"

        # Aplica o filtro de fora do prazo se o toggle estiver ativo OU se um status específico atrasado foi escolhido
        if sel_atraso_status != "Filtrar atrasos: Todos" and col_situacao:
            df_base = df_base[df_base["_atrasada"] & (df_base[col_situacao] == sel_atraso_status)]
        elif so_atrasadas:
            df_base = df_base[df_base["_atrasada"]]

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

        with bar_c4:
            if filtros_ativos:
                st.button("🔄 Limpar", on_click=limpar_filtros, type="primary", use_container_width=True)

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

        # Funções de renderização reutilizáveis
        def render_kpi():
            total_os = len(df_filtrado)
            df_atrasadas = df_filtrado[df_filtrado["_atrasada"]]
            total_atrasadas = len(df_atrasadas)
            
            if total_atrasadas > 0 and col_situacao:
                cont_atraso = df_atrasadas[col_situacao].value_counts()
                itens = "".join([
                    f'<div class="atraso-item"><span>{st_nome}:</span><b>{qtd}</b></div>'
                    for st_nome, qtd in cont_atraso.items()
                ])
                detalhe_html = f"""
                <div class="atraso-box">
                    <div class="atraso-header">🚨 {total_atrasadas} fora do prazo (úteis)</div>
                    {itens}
                </div>
                """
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
            if is_mobile:
                cols_desejadas = [col_num, "Dias Úteis", col_situacao, col_custo, col_modelo]
            else:
                cols_desejadas = [col_num, col_emissao, "Dias Úteis", col_situacao, col_custo, col_modelo, "Problemas", "Liberação"]
            cols_existentes = [c for c in cols_desejadas if c and c in df_filtrado.columns]
            
            df_exibir = df_filtrado[cols_existentes].copy().reset_index(drop=True)
            atrasos_idx = df_filtrado["_atrasada"].reset_index(drop=True)

            def destacar_linhas(row):
                if atrasos_idx.loc[row.name]:
                    return [f"background-color: {COR_TABELA_ATRASO_BG}; color: {COR_TABELA_ATRASO_TXT}; font-weight: bold;"] * len(row)
                return [""] * len(row)

            evento_tabela = st.dataframe(
                df_exibir.style.apply(destacar_linhas, axis=1),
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

                paleta_rosca = px.colors.sequential.Tealgrn_r if st.session_state["tema_escuro"] else px.colors.sequential.Blues_r
                fig_cli = px.pie(
                    cont_cli, values="Quantidade", names="Cliente", hole=0.45,
                    color_discrete_sequence=paleta_rosca
                )
                fig_cli.update_traces(textinfo="value", textfont_size=13, textfont_weight="bold")
                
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

        # ==========================================
        # DISTRIBUIÇÃO DE LAYOUT: CELULAR VS TV/DESKTOP
        # ==========================================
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
