import urllib.request
import urllib.parse
import ssl
import io

# Mapa centralizado das abas (facilita atualizar em um único lugar se mudarem de nome)
NOMES_ABAS = {
    "OS": "3 - OS",
    "RECLAMACOES": "1 - RECLAMAÇÕES",  # Ajuste caso esta aba também tenha ganhado número
}

# Opcional: se quiser travar pelo GID (número após #gid= na URL da planilha), preencha abaixo.
# O GID nunca muda mesmo se alguém renomear a aba no Google Sheets.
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
