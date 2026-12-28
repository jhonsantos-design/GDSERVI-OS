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
