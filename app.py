# ==========================================
# PÁGINA 7: NOTAS DE ACOMPANHAMENTO (ABRE SEMPRE NO DIA ATUAL + FILTRO DE DATA)
# ==========================================
elif pagina == "Notas":
    try:
        reunioes_notas = carregar_notas_acompanhamento()

        if not reunioes_notas:
            st.warning("Nenhuma anotação encontrada no documento 'Notas - GD de Serviços'.")
        else:
            hoje_dt = pd.Timestamp.now().normalize()
            hoje_str_br = hoje_dt.strftime("%d/%m/%Y")

            # Localiza o índice correspondente ao dia atual (ou o mais recente no índice 0)
            idx_hoje = 0
            for idx_r, r_item in enumerate(reunioes_notas):
                if (pd.notna(r_item["dt_obj"]) and r_item["dt_obj"].normalize() == hoje_dt) or r_item["data"] == hoje_str_br:
                    idx_hoje = idx_r
                    break

            # Garante que ao entrar na página (ou trocar de dia) abra sempre nas anotações do dia
            if st.session_state.get("nota_dia_ref") != hoje_str_br or "nota_reuniao_idx" not in st.session_state:
                st.session_state["nota_dia_ref"] = hoje_str_br
                st.session_state["nota_reuniao_idx"] = idx_hoje

            if st.session_state["nota_reuniao_idx"] >= len(reunioes_notas):
                st.session_state["nota_reuniao_idx"] = idx_hoje

            opcoes_datas_notas = []
            for r_item in reunioes_notas:
                eh_hoje_item = (pd.notna(r_item["dt_obj"]) and r_item["dt_obj"].normalize() == hoje_dt) or r_item["data"] == hoje_str_br
                opcoes_datas_notas.append(f"{r_item['data']} (Hoje)" if eh_hoje_item else r_item["data"])

            # Barra de controle superior: navegação por teclado + filtro de dia
            nb1, nb2, nb3, nb4, nb5 = st.columns([0.95, 1.25, 0.95, 1.25, 0.7])

            with nb1:
                if st.button("⬅ MAIS RECENTE", key="btn_nota_prev", disabled=(st.session_state["nota_reuniao_idx"] == 0), use_container_width=True):
                    st.session_state["nota_reuniao_idx"] = max(0, st.session_state["nota_reuniao_idx"] - 1)
                    st.rerun()

            with nb2:
                data_escolhida_lbl = st.selectbox(
                    "Escolher o dia",
                    options=opcoes_datas_notas,
                    index=st.session_state["nota_reuniao_idx"],
                    label_visibility="collapsed",
                    key="sel_data_nota"
                )
                novo_idx = opcoes_datas_notas.index(data_escolhida_lbl)
                if novo_idx != st.session_state["nota_reuniao_idx"]:
                    st.session_state["nota_reuniao_idx"] = novo_idx
                    st.rerun()

            with nb3:
                if st.button("MAIS ANTIGA ➡", key="btn_nota_next", disabled=(st.session_state["nota_reuniao_idx"] >= len(reunioes_notas) - 1), use_container_width=True):
                    st.session_state["nota_reuniao_idx"] = min(len(reunioes_notas) - 1, st.session_state["nota_reuniao_idx"] + 1)
                    st.rerun()

            with nb4:
                busca_nota = st.text_input(
                    "Buscar nota",
                    placeholder="🔎 Buscar RC, cliente ou assunto...",
                    label_visibility="collapsed"
                )

            with nb5:
                if st.button("🔄 Hoje / Atualizar", key="btn_nota_refresh", use_container_width=True):
                    carregar_notas_acompanhamento.clear()
                    st.session_state.pop("nota_dia_ref", None)
                    st.rerun()

            reuniao_sel = reunioes_notas[st.session_state["nota_reuniao_idx"]]
            eh_nota_hoje = (pd.notna(reuniao_sel["dt_obj"]) and reuniao_sel["dt_obj"].normalize() == hoje_dt) or reuniao_sel["data"] == hoje_str_br
            badge_dia_html = (
                '<span style="background-color:#14532D; color:#4ADE80; border:1.5px solid #22C55E; padding:3px 10px; border-radius:6px; font-size:15px; font-weight:900; margin-left:10px;">🟢 ANOTAÇÕES DE HOJE</span>'
                if eh_nota_hoje else
                '<span style="background-color:#1E293B; color:#CBD5E1; border:1px solid #475569; padding:3px 10px; border-radius:6px; font-size:15px; font-weight:800; margin-left:10px;">📁 HISTÓRICO</span>'
            )

            sub_txt = f" • {html.escape(reuniao_sel['subtitulo'])}" if reuniao_sel["subtitulo"] else ""
            part_txt = f"<br><span style='color:#E2E8F0; font-size:16px;'>👥 {html.escape(reuniao_sel['participantes'])}</span>" if reuniao_sel["participantes"] else ""
            st.markdown(
                f'<div class="nota-meta-banner">'
                f'<span style="color:#F5B800; font-weight:900; font-size:24px;">📅 DIA: {html.escape(reuniao_sel["data"])}</span>'
                f'{badge_dia_html}'
                f'<span style="color:#CBD5E1; font-weight:700;">{sub_txt} &nbsp;({st.session_state["nota_reuniao_idx"] + 1} de {len(reunioes_notas)})</span>'
                f'{part_txt}'
                f'</div>',
                unsafe_allow_html=True
            )

            termo_nota = normalizar_texto_sem_acento(busca_nota) if busca_nota.strip() else ""
            secoes_para_exibir = []
            for sec_nome in reuniao_sel["ordem_secoes"]:
                itens_sec = reuniao_sel["secoes"].get(sec_nome, [])
                if termo_nota:
                    itens_sec = [
                        it for it in itens_sec
                        if termo_nota in normalizar_texto_sem_acento(it["texto"])
                        or termo_nota in normalizar_texto_sem_acento(sec_nome)
                    ]
                if itens_sec:
                    secoes_para_exibir.append((sec_nome, itens_sec))

            if not secoes_para_exibir:
                st.info("Nenhum apontamento encontrado para o filtro digitado neste dia.")
            else:
                for i in range(0, len(secoes_para_exibir), 2):
                    cols_n = st.columns(2) if not is_mobile else [st.container(), st.container()]
                    for j in range(2):
                        if i + j >= len(secoes_para_exibir):
                            break
                        sec_titulo, itens_lista = secoes_para_exibir[i + j]
                        tem_destaque_sec = any(it["destaque"] for it in itens_lista)
                        classe_hdr = "radar-header-3w" if tem_destaque_sec else "radar-header-nota"

                        blocos_itens = []
                        for it in itens_lista:
                            cls_it = "radar-item-3w" if it["destaque"] else "radar-item-acomp"
                            blocos_itens.append(
                                f'<div class="radar-item {cls_it}">'
                                f'<div>{it["html"]}</div>'
                                f'</div>'
                            )

                        with cols_n[j]:
                            st.markdown(
                                f'<div class="radar-col-card">'
                                f'<div class="{classe_hdr}"><span>📌 {html.escape(sec_titulo)}</span><span>{len(itens_lista)}</span></div>'
                                f'{"".join(blocos_itens)}'
                                f'</div>',
                                unsafe_allow_html=True
                            )

    except Exception as e:
        st.error(f"Erro ao carregar o documento de Notas de Acompanhamento: {e}")
