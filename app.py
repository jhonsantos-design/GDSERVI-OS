@st.cache_data(ttl=180)
def carregar_indicadores_a3():
    """Lê a aba INDICADORES (A1:E45) e separa os 3 blocos de TMR mesmo sem linhas vazias entre eles."""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    aba_encoded = urllib.parse.quote("INDICADORES")
    range_encoded = urllib.parse.quote("A1:E45")
    url = f"https://docs.google.com/spreadsheets/d/{SHEET_ID_A3}/gviz/tq?tqx=out:csv&sheet={aba_encoded}&range={range_encoded}"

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
            # Se recomeçar em "jan" ou já tiver 12 meses acumulados, fecha o gráfico anterior e inicia o próximo
            if bloco_atual and (col_a.lower().startswith("jan") or len(bloco_atual) >= 12):
                blocos.append(pd.DataFrame(bloco_atual))
                bloco_atual = []

            bloco_atual.append({
                "mes": col_a,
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
