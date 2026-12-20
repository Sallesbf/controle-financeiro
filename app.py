
import os
import sqlite3
import io
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

# =====================================================
# ORION - CONTROLE FINANCEIRO FAMILIAR
# =====================================================

st.set_page_config(
    page_title="ORION | Gestão Financeira Inteligente",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = os.getenv("DB_PATH", "nexo_financeiro.db")


# =====================================================
# IDENTIDADE VISUAL
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200&display=swap');
:root{--bg:#060b14;--panel:#0d1622;--panel2:#111d2b;--line:rgba(148,163,184,.14);--text:#e8eef7;--muted:#8b9bab;--green:#34d399;--green2:#10b981;--red:#fb7185;--cyan:#67e8f9;--shadow:0 18px 55px rgba(0,0,0,.32)}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:radial-gradient(ellipse at 78% 0%,rgba(0,190,150,.12),transparent 32%),radial-gradient(ellipse at 5% 35%,rgba(35,105,170,.12),transparent 34%),var(--bg);color:var(--text)}
[data-testid="stHeader"]{background:rgba(7,17,31,.82);backdrop-filter:blur(16px)}
[data-testid="stSidebar"][data-collapsed="false"]{width:240px!important;min-width:240px!important}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0a1322,#080f1a)!important;border-right:1px solid rgba(148,163,184,.14)!important}
[data-testid="stSidebar"] *{color:var(--text)}
[data-testid="stSidebarContent"]{padding:0 14px 18px!important}
[data-testid="stSidebarUserContent"]{padding-top:0!important;min-height:100%}
[data-testid="stSidebarUserContent"] [data-testid="stVerticalBlock"]{display:flex;flex-direction:column;min-height:calc(100vh - 120px)}
[data-testid="stSidebar"] [data-testid="stRadio"]{padding-bottom:12px;border-bottom:1px solid rgba(148,163,184,.12);margin-bottom:8px}
.st-key-demo_dados{margin-top:auto!important;padding-top:12px;border-top:1px solid rgba(148,163,184,.12)}
[data-testid="stSidebarHeader"]{min-height:0!important;padding:0!important}
.block-container{padding-top:1.7rem;padding-bottom:3rem;max-width:1540px}
h1,h2,h3{font-family:'Manrope',sans-serif!important;color:var(--text)!important;letter-spacing:-.6px}
h1{font-size:2.15rem!important;font-weight:800!important}
h2,h3{font-weight:750!important}
p, label, .stMarkdown, [data-testid="stCaptionContainer"]{color:inherit}
div[data-testid="stMetric"]{background:linear-gradient(145deg,rgba(17,30,46,.96),rgba(10,20,33,.96));border:1px solid var(--line);border-radius:18px;padding:18px 20px;box-shadow:var(--shadow);transition:transform .25s ease,border-color .25s ease}
div[data-testid="stMetric"]:hover{transform:translateY(-3px);border-color:rgba(52,211,153,.4)}
div[data-testid="stMetricLabel"]{color:var(--muted)!important}
div[data-testid="stMetricValue"]{color:#f8fafc!important;font-family:'Manrope';font-weight:800}
div[data-testid="stMetricDelta"]{font-weight:700}
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button,.stPopoverButton>button{border-radius:12px;border:1px solid rgba(148,163,184,.18);background:linear-gradient(135deg,#111d2b,#0b1524);color:#e8eef7;font-weight:750;min-height:2.7rem;transition:all .22s ease;box-shadow:0 5px 18px rgba(0,0,0,.15)}
.stButton>button:hover,.stDownloadButton>button:hover,.stFormSubmitButton>button:hover,.stPopoverButton>button:hover{border-color:var(--green);color:var(--green);transform:translateY(-2px);box-shadow:0 8px 24px rgba(16,185,129,.12)}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"]{background:linear-gradient(120deg,#059669,#34d399);color:#031b18;border:0}
.stTextInput input,.stNumberInput input,.stDateInput input,.stSelectbox div[data-baseweb="select"],.stMultiSelect div[data-baseweb="select"],.stTextArea textarea{background:#0b1524!important;color:#e8eef7!important;border:1px solid rgba(148,163,184,.22)!important;border-radius:11px!important}
[data-baseweb="popover"],[data-baseweb="menu"]{background:#101a2a!important;color:#e8eef7!important}
[data-testid="stDataFrame"],[data-testid="stTable"]{border:1px solid var(--line);border-radius:15px;overflow:hidden;background:#0b1524}
[data-testid="stTabs"] button{color:#8b9bab!important;font-weight:700}
[data-testid="stTabs"] button[aria-selected="true"]{color:var(--green)!important;border-bottom-color:var(--green)!important}
[data-testid="stExpander"]{background:rgba(13,22,34,.82);border:1px solid var(--line);border-radius:15px}
[data-testid="stAlert"]{background:rgba(13,22,34,.92);border:1px solid var(--line);border-radius:14px;color:var(--text)}
[data-testid="stRadio"] label,[data-testid="stCheckbox"] label{font-weight:650;color:var(--text)}
[data-testid="stFileUploader"]{background:rgba(13,22,34,.7);border:1px dashed rgba(52,211,153,.3);border-radius:16px;padding:12px}
hr{border-color:var(--line)}
.orion-brand{display:flex;align-items:center;gap:11px;padding:16px 2px 15px;border-bottom:1px solid rgba(148,163,184,.12);margin-bottom:14px}
.orion-mark{width:38px;height:38px;border-radius:12px;background:linear-gradient(135deg,#6ee7b7,#10b981 55%,#065f46);color:#031b18;display:flex;align-items:center;justify-content:center;font-size:21px;font-weight:900;box-shadow:0 0 22px rgba(52,211,153,.22);animation:orionPulse 3.4s ease-in-out infinite}
.orion-name{font-family:'Manrope';font-weight:800;font-size:19px;letter-spacing:2.2px;color:#f0fffb}
.orion-sub,.kicker{color:#7e9bad;font-size:10px;letter-spacing:1.5px;text-transform:uppercase}
.orion-eyebrow{color:#67e8f9;font-size:10px;letter-spacing:1.8px;text-transform:uppercase;font-weight:800;margin-bottom:7px}
.orion-title{font-family:'Manrope';font-size:clamp(24px,2.1vw,32px);font-weight:800;letter-spacing:-.8px;color:#f8fafc;line-height:1.08}
.orion-subtitle{color:#8b9bab;font-size:14px;margin-top:6px;max-width:52ch}
.filter-label{color:#7d8ea3;font-size:10px;letter-spacing:.12em;text-transform:uppercase;font-weight:800;margin:0 0 7px}
.demo-badge{display:inline-flex;align-items:center;gap:7px;margin-top:12px;padding:6px 10px;border:1px solid rgba(251,191,36,.28);border-radius:999px;background:rgba(251,191,36,.09);color:#fcd34d;font-size:11px;font-weight:750;letter-spacing:.02em}
.filter-popover-title{color:#cbd5e1;font-size:11px;letter-spacing:.1em;text-transform:uppercase;font-weight:800;margin:2px 0 10px}
.filter-popover-note{color:#718096;font-size:12px;margin:-4px 0 12px}
.st-key-visao_periodo_popover [data-testid="stPopoverButton"],.st-key-visao_sec_popover [data-testid="stPopoverButton"]{width:100%!important;min-height:42px!important;justify-content:space-between!important;border-radius:12px!important;border:1px solid rgba(148,163,184,.16)!important;background:rgba(13,22,34,.78)!important;color:#dbe7f3!important;font-weight:650!important;transition:border-color .2s ease,box-shadow .2s ease,transform .2s ease}
.st-key-visao_periodo_popover [data-testid="stPopoverButton"]:hover,.st-key-visao_sec_popover [data-testid="stPopoverButton"]:hover{border-color:rgba(52,211,153,.45)!important;box-shadow:0 8px 24px rgba(0,0,0,.18)!important}
.st-key-visao_periodo_popover [data-testid="stPopoverButton"][aria-expanded="true"],.st-key-visao_sec_popover [data-testid="stPopoverButton"][aria-expanded="true"]{border-color:rgba(52,211,153,.55)!important;box-shadow:0 0 0 1px rgba(52,211,153,.16),0 8px 24px rgba(0,0,0,.18)!important}
[data-testid="stPopoverBody"]{background:rgba(10,18,30,.98)!important;border:1px solid rgba(148,163,184,.16)!important;border-radius:14px!important;box-shadow:0 24px 70px rgba(0,0,0,.45)!important;color:#e8eef7!important}
[data-testid="stSidebar"] [data-testid="stRadio"]{margin:0}
[data-testid="stSidebar"] [data-testid="stRadioGroup"]{gap:4px!important;min-height:0!important}
[data-testid="stSidebar"] [data-testid="stRadioOption"]{display:block;padding:8px 10px 8px 12px;border-radius:10px;border-left:2px solid transparent;color:#8b9bab!important;font-weight:650;transition:background .18s ease,border-color .18s ease,color .18s ease}
[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover{background:rgba(148,163,184,.08);color:#e8eef7!important}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"],[data-testid="stSidebar"] [data-testid="stRadioGroup"]>div[data-selected="true"] [data-testid="stRadioOption"]{background:rgba(16,185,129,.10);border-left-color:#34d399;color:#d1fae5!important}
[data-testid="stSidebar"] [data-testid="stRadioOption"] input[type="radio"]{position:absolute!important;opacity:0!important;width:1px!important;height:1px!important;margin:0!important}
[data-testid="stSidebar"] [data-testid="stRadioOption"]>div>div:first-child{display:none!important}
[data-testid="stSidebar"] [data-testid="stRadioOption"] [role="img"]{font-size:18px!important;line-height:1!important;vertical-align:-3px!important;margin-right:2px}
.hero{position:relative;overflow:hidden;background:radial-gradient(circle at 84% 15%,rgba(52,211,153,.16),transparent 28%),linear-gradient(120deg,#0f1f33,#0a1424 72%);border:1px solid rgba(52,211,153,.22);border-radius:20px;padding:24px 26px;box-shadow:0 20px 60px rgba(0,0,0,.3);animation:riseIn .7s ease both}
.hero:after{content:'$';position:absolute;right:7%;top:-48px;font-family:'Manrope';font-size:190px;font-weight:800;color:rgba(110,231,183,.05);line-height:1;animation:dollarFloat 6s ease-in-out infinite;pointer-events:none}
.hero-label{color:#9bb4c2;font-size:11px;letter-spacing:1.7px;text-transform:uppercase;font-weight:750}
.hero-value{position:relative;z-index:1;color:#f8fafc;font-family:'Manrope';font-size:clamp(30px,3vw,42px);font-weight:800;letter-spacing:-1.5px;margin:7px 0;text-shadow:0 0 24px rgba(52,211,153,.12)}
.hero-foot{color:var(--green);font-size:13px;font-weight:750}
.panel{background:linear-gradient(145deg,rgba(17,30,46,.96),rgba(10,20,33,.96));border:1px solid var(--line);border-radius:18px;padding:18px 20px;box-shadow:var(--shadow)}
.activity-item{display:flex;align-items:center;gap:14px;background:rgba(13,22,34,.72);border:1px solid rgba(148,163,184,.12);border-radius:14px;padding:12px 14px;margin:8px 0;transition:border-color .2s ease,transform .2s ease}
.activity-item:hover{border-color:rgba(52,211,153,.28);transform:translateY(-1px)}
.activity-icon{width:38px;height:38px;flex:0 0 38px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:800}
.activity-copy{flex:1;min-width:0}
.activity-title{font-weight:750;color:#edf7f6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.activity-meta{font-size:12px;color:#8b9bab;margin-top:2px}
.activity-value{font-weight:800;white-space:nowrap}
.kicker{margin-bottom:8px;color:var(--green)!important}
[data-testid="stPlotlyChart"]{background:linear-gradient(145deg,rgba(15,27,43,.72),rgba(8,17,29,.55));border:1px solid var(--line);border-radius:16px;padding:8px}
@keyframes orionPulse{0%,100%{box-shadow:0 0 18px rgba(52,211,153,.22)}50%{box-shadow:0 0 32px rgba(52,211,153,.4)}}
@keyframes dollarFloat{0%,100%{transform:translateY(0) rotate(-7deg)}50%{transform:translateY(13px) rotate(5deg)}}
@keyframes riseIn{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}}
footer{visibility:hidden}
</style>
""", unsafe_allow_html=True)


# =====================================================
# BANCO DE DADOS
# =====================================================
# Se DATABASE_URL estiver configurada (ex.: Supabase/Postgres),
# os dados ficam persistidos na nuvem. Sem ela, usa SQLite local.

try:
    DATABASE_URL = st.secrets["DATABASE_URL"]
except Exception:
    DATABASE_URL = os.getenv("DATABASE_URL", "")

USAR_POSTGRES = bool(DATABASE_URL)

if USAR_POSTGRES and "sslmode" not in DATABASE_URL:
    separador = "&" if "?" in DATABASE_URL else "?"
    DATABASE_URL += separador + "sslmode=require"


def _conectar_postgres():
    import psycopg2
    try:
        return psycopg2.connect(DATABASE_URL)
    except Exception as erro:
        st.error(
            "Não foi possível conectar ao banco de dados (Supabase). "
            "Verifique a DATABASE_URL nos secrets. Detalhes: "
            f"{type(erro).__name__}: {erro}"
        )
        st.stop()


def conectar():
    if USAR_POSTGRES:
        return _conectar_postgres()

    banco = sqlite3.connect(
        DB_PATH,
        check_same_thread=False,
        timeout=15
    )
    banco.row_factory = sqlite3.Row
    banco.execute("PRAGMA journal_mode=WAL")
    banco.execute("PRAGMA foreign_keys=ON")
    return banco


def _sql(sql):
    if USAR_POSTGRES:
        return sql.replace("?", "%s")
    return sql


def iniciar_banco():
    if USAR_POSTGRES:
        id_col = "INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY"
    else:
        id_col = "INTEGER PRIMARY KEY AUTOINCREMENT"

    with conectar() as banco:
        cursor = banco.cursor()

        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS transactions (
            id {id_col},
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            account TEXT,
            amount REAL NOT NULL
        )
        """)

        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS bills (
            id {id_col},
            due_date TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT,
            amount REAL NOT NULL,
            status TEXT DEFAULT 'Pendente',
            paid_date TEXT,
            notes TEXT
        )
        """)

        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS investments (
            id {id_col},
            date TEXT NOT NULL,
            name TEXT NOT NULL,
            kind TEXT,
            institution TEXT,
            amount REAL NOT NULL,
            notes TEXT
        )
        """)

        _garantir_colunas(cursor, "transactions", {
            "description": "TEXT",
            "account": "TEXT"
        })
        _garantir_colunas(cursor, "bills", {
            "category": "TEXT",
            "status": "TEXT DEFAULT 'Pendente'",
            "paid_date": "TEXT",
            "notes": "TEXT"
        })
        _garantir_colunas(cursor, "investments", {
            "kind": "TEXT",
            "institution": "TEXT",
            "notes": "TEXT"
        })

        banco.commit()


def _garantir_colunas(cursor, tabela, colunas):
    if USAR_POSTGRES:
        cursor.execute(
            """
            SELECT column_name FROM information_schema.columns
            WHERE table_name = %s
            """,
            (tabela,)
        )
        existentes = {linha[0] for linha in cursor.fetchall()}
    else:
        existentes = {
            linha[1]
            for linha in cursor.execute(f"PRAGMA table_info({tabela})")
        }

    for nome, definicao in colunas.items():
        if nome not in existentes:
            cursor.execute(
                f"ALTER TABLE {tabela} ADD COLUMN {nome} {definicao}"
            )


def consultar(sql, parametros=()):
    with conectar() as banco:
        return pd.read_sql_query(
            _sql(sql), banco, params=parametros
        )


def executar(sql, parametros=()):
    with conectar() as banco:
        cursor = banco.cursor()
        cursor.execute(_sql(sql), parametros)
        banco.commit()
        return getattr(cursor, "lastrowid", None)


iniciar_banco()


# =====================================================
# FUNÇÕES AUXILIARES
# =====================================================

CATEGORIAS_MOVIMENTO = [
    "Moradia", "Alimentação", "Transporte",
    "Saúde", "Educação", "Lazer",
    "Salário", "Renda extra", "Outros"
]

CATEGORIAS_CONTAS = [
    "Casa", "Serviços", "Cartão",
    "Educação", "Saúde", "Impostos", "Outros"
]

CONTAS = [
    "Conta principal",
    "Conta conjunta",
    "Cartão de crédito",
    "Dinheiro",
    "Outro"
]

CLASSES_INVESTIMENTO = [
    "Renda fixa", "CDB", "Tesouro Direto",
    "Ações", "ETF", "Fundo imobiliário",
    "Fundos", "Criptoativos", "Outro"
]


def dinheiro(valor):
    valor = float(valor or 0)
    sinal = "-" if valor < 0 else ""
    return (
        sinal + "R$ " + f"{abs(valor):,.2f}"
    ).replace(",", "X").replace(".", ",").replace("X", ".")


def _data_br(valor):
    if valor is None:
        return ""
    if hasattr(valor, "strftime"):
        return valor.strftime("%d/%m/%Y")
    return str(valor)


def _rotulo_periodo(periodo):
    try:
        if isinstance(periodo, (tuple, list)) and len(periodo) == 2:
            return f"{_data_br(periodo[0])} – {_data_br(periodo[1])}"
    except Exception:
        pass
    return "Selecionar período"


def marcar_periodo_personalizado():
    st.session_state["visao_periodo_preset"] = "Personalizado"


def parse_valor(texto):
    if texto is None:
        raise ValueError("Valor vazio")
    if isinstance(texto, (int, float)):
        return float(texto)
    bruto = str(texto).strip()
    if not bruto:
        raise ValueError("Valor vazio")
    if "," in bruto:
        bruto = bruto.replace(".", "").replace(",", ".")
    limpo = (
        bruto.replace("R$", "")
        .replace("r$", "")
        .replace(" ", "")
    )
    return float(limpo)


MESES_PT = {
    "JANEIRO": 1, "FEVEREIRO": 2, "MARÇO": 3, "MARCO": 3,
    "ABRIL": 4, "MAIO": 5, "JUNHO": 6, "JULHO": 7,
    "AGOSTO": 8, "SETEMBRO": 9, "OUTUBRO": 10,
    "NOVEMBRO": 11, "DEZEMBRO": 12
}


def _ler_csv_bruto(conteudo):
    amostra = conteudo[:4096].decode("latin-1", errors="ignore")
    primeira = amostra.splitlines()[0] if amostra else ""

    if "\t" in primeira and primeira.count("\t") > primeira.count(";"):
        delim = "\t"
    elif primeira.count(",") > primeira.count(";"):
        delim = ","
    else:
        delim = ";"

    try:
        return pd.read_csv(
            io.BytesIO(conteudo),
            sep=delim, header=None, dtype=str
        )
    except UnicodeDecodeError:
        return pd.read_csv(
            io.BytesIO(conteudo),
            sep=delim, header=None, dtype=str,
            encoding="latin-1"
        )


def _ler_resumo_mensal(bruto):
    celulas = []
    itens = []
    vistos = set()
    secao = None
    mapa_meses = {}

    for _, row in bruto.iterrows():
        valores = [
            "" if pd.isna(v) else str(v)
            for v in row
        ]

        idx_rotulo = next(
            (i for i, v in enumerate(valores) if v.strip()),
            None
        )
        if idx_rotulo is None:
            continue

        rotulo = valores[idx_rotulo].strip()
        up = rotulo.upper()

        if up in ("RECEITAS", "DESPESAS"):
            secao = "Receita" if up == "RECEITAS" else "Despesa"
            mapa_meses = {}
            for j in range(idx_rotulo + 1, len(valores)):
                mes = MESES_PT.get(
                    valores[j].strip().upper()
                )
                if mes:
                    mapa_meses[j] = mes
            continue

        if up == "RESULTADO":
            secao = None
            continue

        if up in ("TOTAL", "TOTAIS") or secao is None:
            continue

        chave = (secao, rotulo)
        if chave not in vistos:
            vistos.add(chave)
            itens.append(chave)

        for j, mes in mapa_meses.items():
            if j >= len(valores):
                continue
            valor_str = valores[j].strip()
            if not any(c.isdigit() for c in valor_str):
                continue
            celulas.append((secao, rotulo, mes, valor_str))

    return celulas, itens


def _categoria_por_descricao(tipo, descricao):
    d = descricao.lower()

    if tipo == "Receita":
        if "sal" in d:
            return "Salário"
        if any(p in d for p in ("extra", "renda", "hora")):
            return "Renda extra"
        return "Outros"

    regras = [
        (("aluguel", "água", "agua", "energia", "net",
          "internet", "luz", "condom", "iptu", "gás", "gas"),
         "Moradia"),
        (("mercado", "supermercado", "alimenta", "restaurante",
          "lanche", "ifood"), "Alimentação"),
        (("transporte", "combust", "carro", "seguro", "parcela",
          "ipva", "detran", "pedágio", "pedagio", "uber",
          "gasolina"), "Transporte"),
        (("saúde", "saude", "farmácia", "farmacia", "médico",
          "medico", "hospital", "dentista"), "Saúde"),
        (("educação", "educacao", "escola", "curso",
          "faculdade", "livro"), "Educação"),
        (("lazer", "viagem", "cinema", "streaming", "netflix",
          "spotify", "festa"), "Lazer"),
    ]

    for palavras, categoria in regras:
        if any(p in d for p in palavras):
            return categoria

    return "Outros"


def configurar_grafico(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="DM Sans",
            color="#cbd5e1"
        ),
        margin=dict(l=10, r=10, t=25, b=10),
        legend=dict(
            font=dict(color="#94a3b8"),
            orientation="h",
            y=1.12,
            x=0
        ),
        xaxis=dict(showgrid=False),
        yaxis=dict(
            gridcolor="rgba(148,163,184,.16)",
            tickprefix="R$ "
        )
    )
    return fig


def vazio(mensagem="Nenhum registro encontrado."):
    st.markdown(
        f"""
        <div class="panel"
        style="color:#91a0b8;padding:30px;text-align:center">
        {mensagem}
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# CARREGAR DADOS
# =====================================================

movimentos = consultar(
    "SELECT * FROM transactions ORDER BY date DESC, id DESC"
)

contas = consultar(
    "SELECT * FROM bills ORDER BY due_date"
)

investimentos = consultar(
    "SELECT * FROM investments ORDER BY date DESC"
)


# =====================================================
# MENU LATERAL
# =====================================================

with st.sidebar:

    st.markdown("""
    <div class="orion-brand">
        <div class="orion-mark">$</div>
        <div>
            <div class="orion-name">ORION</div>
            <div class="orion-sub">FINANÇAS EM FAMÍLIA</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    opcoes_menu = [
        ":material/home: Visão geral",
        ":material/sync_alt: Movimentações",
        ":material/credit_card: Contas a pagar",
        ":material/trending_up: Investimentos",
        ":material/bar_chart: Relatórios",
        ":material/upload: Importar dados"
    ]
    paginas_menu = [
        "Visão geral",
        "Movimentações",
        "Contas a pagar",
        "Investimentos",
        "Relatórios",
        "Importar dados"
    ]

    pagina_menu = st.radio(
        "Navegação principal",
        opcoes_menu,
        index=0,
        key="menu_principal",
        label_visibility="collapsed"
    )
    pagina = paginas_menu[opcoes_menu.index(pagina_menu)]

    demonstracao = st.toggle(
        "Visualizar dados demonstrativos",
        value=False,
        key="demo_dados",
        help="Exemplos fictícios para visualizar o sistema. Não são gravados.",
        width="stretch"
    )

    st.caption("Uma visão financeira compartilhada.")


# =====================================================
# DADOS DEMONSTRATIVOS
# =====================================================

if demonstracao:

    hoje = date.today()

    exemplos_movimentos = pd.DataFrame([
        [0, (hoje-timedelta(days=2)).isoformat(),
         "Receita", "Salário", "Renda mensal",
         "Conta principal", 12500.00],

        [0, (hoje-timedelta(days=4)).isoformat(),
         "Despesa", "Moradia", "Aluguel e condomínio",
         "Conta principal", 2450.00],

        [0, (hoje-timedelta(days=6)).isoformat(),
         "Despesa", "Alimentação", "Supermercado",
         "Cartão", 1280.50],

        [0, (hoje-timedelta(days=9)).isoformat(),
         "Despesa", "Transporte", "Combustível",
         "Cartão", 420.00],

        [0, (hoje-timedelta(days=12)).isoformat(),
         "Receita", "Renda extra", "Projeto adicional",
         "Conta principal", 1850.00],

        [0, (hoje-timedelta(days=15)).isoformat(),
         "Despesa", "Lazer", "Restaurante e passeio",
         "Cartão", 360.00],

        [0, (hoje-timedelta(days=19)).isoformat(),
         "Despesa", "Saúde", "Farmácia",
         "Cartão", 185.90]
    ], columns=[
        "id", "date", "type", "category",
        "description", "account", "amount"
    ])
    exemplos_movimentos["id"] = range(-1, -len(exemplos_movimentos) - 1, -1)

    movimentos_tela = pd.concat(
        [movimentos, exemplos_movimentos],
        ignore_index=True
    )

    exemplos_contas = pd.DataFrame([
        [0, (hoje+timedelta(days=2)).isoformat(),
         "Energia elétrica", "Casa", 238.40,
         "Pendente", None, ""],

        [0, (hoje+timedelta(days=5)).isoformat(),
         "Internet", "Serviços", 119.90,
         "Pendente", None, ""],

        [0, (hoje-timedelta(days=1)).isoformat(),
         "Cartão de crédito", "Cartão", 1850.00,
         "Pendente", None, ""]
    ], columns=[
        "id", "due_date", "description", "category",
        "amount", "status", "paid_date", "notes"
    ])
    exemplos_contas["id"] = range(-101, -101 - len(exemplos_contas), -1)

    contas_tela = pd.concat(
        [contas, exemplos_contas],
        ignore_index=True
    )

    exemplos_investimentos = pd.DataFrame([
        [0, (hoje-timedelta(days=90)).isoformat(),
         "Tesouro Selic", "Renda fixa",
         "Tesouro Direto", 32000.00, ""],

        [0, (hoje-timedelta(days=65)).isoformat(),
         "CDB liquidez diária", "CDB",
         "Banco", 24500.00, ""],

        [0, (hoje-timedelta(days=40)).isoformat(),
         "ETF de índice", "ETF",
         "Corretora", 15800.00, ""]
    ], columns=[
        "id", "date", "name", "kind",
        "institution", "amount", "notes"
    ])
    exemplos_investimentos["id"] = range(-201, -201 - len(exemplos_investimentos), -1)

    investimentos_tela = pd.concat(
        [investimentos, exemplos_investimentos],
        ignore_index=True
    )

else:

    movimentos_tela = movimentos.copy()
    contas_tela = contas.copy()
    investimentos_tela = investimentos.copy()


# =====================================================
# CABEÇALHO DAS PÁGINAS
# =====================================================

titulos = {
    "Visão geral": (
        "Visão geral",
        "Uma leitura clara de tudo o que entra, sai e permanece."
    ),
    "Movimentações": (
        "Movimentações",
        "Registre e acompanhe cada entrada e saída da família."
    ),
    "Contas a pagar": (
        "Contas a pagar",
        "Organize vencimentos e acompanhe o que já foi pago."
    ),
    "Investimentos": (
        "Investimentos",
        "Acompanhe sua carteira e a evolução do patrimônio."
    ),
    "Relatórios": (
        "Relatórios",
        "Entenda para onde o dinheiro está indo."
    ),
    "Importar dados": (
        "Importar dados",
        "Traga seus extratos e planilhas para o ORION."
    )
}

if pagina != "Visão geral":
    st.markdown(
        f"""
        <div class="kicker">ORION / FINANÇAS FAMILIARES</div>
        <h1>{titulos[pagina][0]}</h1>
        <p style="color:#8b9bab;margin-top:-8px">
        {titulos[pagina][1]}
        </p>
        """,
        unsafe_allow_html=True
    )

if demonstracao and pagina != "Visão geral":
    st.info(
        "Modo demonstração ativo: exemplos fictícios. "
        "Desative na barra lateral para visualizar apenas seus registros."
    )


# =====================================================
# VISÃO GERAL
# =====================================================

if pagina == "Visão geral":

    hoje = date.today()
    base = movimentos_tela.copy()
    if not base.empty:
        base["date"] = pd.to_datetime(base["date"], errors="coerce")
        base["amount"] = pd.to_numeric(base["amount"], errors="coerce").fillna(0)
        base = base.dropna(subset=["date"])
        data_ini = base["date"].min().date()
        data_fim = base["date"].max().date()
    else:
        data_ini = hoje.replace(day=1)
        data_fim = hoje

    topicos = ["Patrimônio", "Resumo do período", "Contas a pagar", "Investimentos", "Fluxo financeiro", "Despesas por categoria", "Atividades recentes"]
    chave_base = (data_ini, data_fim)

    if st.session_state.get("visao_periodo_base") != chave_base:
        if st.session_state.get("visao_periodo_preset") in (None, "Todo o período"):
            st.session_state["visao_periodo"] = chave_base
            st.session_state["visao_periodo_preset"] = "Todo o período"
        st.session_state["visao_periodo_base"] = chave_base

    if "visao_periodo" not in st.session_state:
        st.session_state["visao_periodo"] = chave_base
        st.session_state["visao_periodo_preset"] = "Todo o período"

    periodo_atual = st.session_state.get("visao_periodo", chave_base)
    if not (isinstance(periodo_atual, (tuple, list)) and len(periodo_atual) == 2):
        periodo_atual = chave_base

    total_secoes = len(st.session_state.get("visao_topicos", topicos))
    rotulo_secoes = f"Exibindo {total_secoes} seção" if total_secoes == 1 else f"Exibindo {total_secoes} seções"

    cabecalho_1, cabecalho_2 = st.columns([1.05, 1.95], gap="large", vertical_alignment="bottom")
    with cabecalho_1:
        st.markdown("""
        <div class="orion-eyebrow">Painel financeiro</div>
        <div class="orion-title">Visão geral</div>
        <div class="orion-subtitle">Uma leitura clara de tudo o que entra, sai e permanece.</div>
        """, unsafe_allow_html=True)
        if demonstracao:
            st.markdown('<div class="demo-badge">Modo demonstração ativo</div>', unsafe_allow_html=True)

    periodo_widget = None

    with cabecalho_2:
        filtro_periodo, filtro_secao = st.columns([1, 1.35], gap="medium", vertical_alignment="bottom")
        with filtro_periodo:
            st.markdown('<div class="filter-label">Período de análise</div>', unsafe_allow_html=True)
            with st.popover(
                _rotulo_periodo(periodo_atual),
                key="visao_periodo_popover",
                width="stretch",
                type="secondary",
                icon=":material/date_range:"
            ):
                st.markdown('<div class="filter-popover-title">Atalhos rápidos</div>', unsafe_allow_html=True)
                mes_atual = pd.Timestamp(hoje).to_period("M")
                atalhos = [
                    ("Este mês", mes_atual.start_time.date(), mes_atual.end_time.date()),
                    ("Últimos 3 meses", (mes_atual - 2).start_time.date(), mes_atual.end_time.date()),
                    ("Este ano", date(hoje.year, 1, 1), date(hoje.year, 12, 31)),
                    ("Todo o período", data_ini, data_fim)
                ]
                colunas_atalhos = st.columns(2)
                for indice, (nome_preset, inicio_preset, fim_preset) in enumerate(atalhos):
                    with colunas_atalhos[indice % 2]:
                        if st.button(nome_preset, key=f"visao_preset_{indice}", width="stretch"):
                            st.session_state["visao_periodo"] = (inicio_preset, fim_preset)
                            st.session_state["visao_periodo_preset"] = nome_preset
                            st.rerun()
                if st.button("Personalizado", key="visao_preset_custom", width="stretch", type="tertiary"):
                    st.session_state["visao_periodo_preset"] = "Personalizado"
                    st.rerun()
                st.markdown('<div class="filter-popover-title" style="margin-top:14px">Personalizado</div><div class="filter-popover-note">Ajuste o intervalo para um período específico.</div>', unsafe_allow_html=True)
                periodo_widget = st.date_input(
                    "Período personalizado",
                    format="DD/MM/YYYY",
                    key="visao_periodo",
                    on_change=marcar_periodo_personalizado
                )

        with filtro_secao:
            st.markdown('<div class="filter-label">O que deseja visualizar?</div>', unsafe_allow_html=True)
            escolhidos = st.session_state.get("visao_topicos", list(topicos))
            with st.popover(
                rotulo_secoes,
                key="visao_sec_popover",
                width="stretch",
                type="secondary",
                icon=":material/tune:"
            ):
                st.markdown('<div class="filter-popover-title">Seções da visão geral</div><div class="filter-popover-note">Ative ou desative os blocos exibidos abaixo.</div>', unsafe_allow_html=True)
                escolhidos = list(st.pills(
                    "O que deseja visualizar?",
                    topicos,
                    selection_mode="multi",
                    default=topicos,
                    key="visao_topicos",
                    label_visibility="collapsed"
                ) or [])

    periodo = periodo_widget if isinstance(periodo_widget, (tuple, list)) and len(periodo_widget) == 2 else st.session_state.get("visao_periodo", chave_base)

    if isinstance(periodo, (tuple, list)) and len(periodo) == 2:
        inicio_filtro, fim_filtro = periodo
    else:
        inicio_filtro, fim_filtro = data_ini, data_fim

    filtrados = base[(base["date"].dt.date >= inicio_filtro) & (base["date"].dt.date <= fim_filtro)].copy() if not base.empty else base
    receitas = filtrados.loc[filtrados["type"] == "Receita", "amount"].sum() if not filtrados.empty else 0
    despesas = filtrados.loc[filtrados["type"] == "Despesa", "amount"].sum() if not filtrados.empty else 0
    saldo_periodo = receitas - despesas
    saldo_acumulado = (base.loc[base["type"] == "Receita", "amount"].sum() - base.loc[base["type"] == "Despesa", "amount"].sum()) if not base.empty else 0
    total_investido = investimentos_tela["amount"].sum() if not investimentos_tela.empty else 0
    pendente = contas_tela.loc[contas_tela["status"] == "Pendente", "amount"].sum() if not contas_tela.empty else 0
    datas_contas = pd.to_datetime(contas_tela["due_date"], errors="coerce") if not contas_tela.empty else pd.Series(dtype="datetime64[ns]")
    vencido = contas_tela[(contas_tela["status"] == "Pendente") & (datas_contas.dt.date < hoje)]["amount"].sum() if not contas_tela.empty else 0

    if not escolhidos:
        vazio("Selecione ao menos uma seção para visualizar.")

    if "Patrimônio" in escolhidos:
        st.markdown(f'''<div class="hero"><div class="hero-label">Patrimônio acompanhado</div><div class="hero-value">{dinheiro(saldo_acumulado + total_investido)}</div><div class="hero-foot">Visão consolidada da família</div><div style="color:#718096;font-size:12px;margin-top:14px">Saldo acumulado estimado + investimentos cadastrados</div></div>''', unsafe_allow_html=True)

    if "Resumo do período" in escolhidos:
        st.markdown("### Resumo do período")
        c1, c2, c3 = st.columns(3, gap="medium")
        c1.metric("Receitas", dinheiro(receitas), border=True, height="stretch")
        c2.metric("Despesas", dinheiro(-despesas), border=True, height="stretch")
        c3.metric("Resultado", dinheiro(saldo_periodo), border=True, height="stretch")

    blocos = []
    if "Contas a pagar" in escolhidos: blocos.append(("Contas pendentes", dinheiro(pendente)))
    if "Investimentos" in escolhidos: blocos.append(("Investimentos", dinheiro(total_investido)))
    if blocos:
        cols = st.columns(len(blocos), gap="medium")
        for col, (rotulo, valor) in zip(cols, blocos):
            col.metric(rotulo, valor, border=True, height="stretch")
        if "Contas a pagar" in escolhidos and vencido > 0:
            st.warning(f"Existem {dinheiro(vencido)} em contas vencidas.")

    def render_fluxo():
        st.markdown("**Fluxo financeiro**")
        st.caption("Receitas e despesas por mês no período selecionado.")
        if not filtrados.empty:
            graf = filtrados.copy()
            graf["Mês"] = graf["date"].dt.to_period("M").astype(str)
            mensal = graf.groupby(["Mês", "type"], as_index=False)["amount"].sum()
            fig = px.bar(mensal, x="Mês", y="amount", color="type", barmode="group", color_discrete_map={"Receita":"#34d399", "Despesa":"#fb7185"})
            fig.update_layout(xaxis_title="", yaxis_title="", legend_title="")
            st.plotly_chart(configurar_grafico(fig), width="stretch")
        else:
            vazio("Não há movimentações no período selecionado.")

    def render_despesas():
        st.markdown("**Despesas por categoria**")
        st.caption("Distribuição dos gastos no período selecionado.")
        gastos = filtrados[filtrados["type"] == "Despesa"] if not filtrados.empty else pd.DataFrame()
        if not gastos.empty:
            cats = gastos.groupby("category", as_index=False)["amount"].sum()
            fig = px.pie(cats, names="category", values="amount", hole=.68, color_discrete_sequence=["#34d399", "#67e8f9", "#fbbf24", "#fb7185", "#a78bfa", "#60a5fa"])
            fig.update_layout(margin=dict(l=0,r=0,t=10,b=0), legend_title="")
            st.plotly_chart(fig, width="stretch")
        else:
            vazio("Não há despesas no período selecionado.")

    tem_fluxo = "Fluxo financeiro" in escolhidos
    tem_despesas = "Despesas por categoria" in escolhidos
    if tem_fluxo and tem_despesas:
        left, right = st.columns([1.35, 1], gap="large")
        with left:
            with st.container(border=True):
                render_fluxo()
        with right:
            with st.container(border=True):
                render_despesas()
    else:
        if tem_fluxo:
            with st.container(border=True):
                render_fluxo()
        if tem_despesas:
            with st.container(border=True):
                render_despesas()

    if "Atividades recentes" in escolhidos:
        with st.container(border=True):
            st.markdown("**Atividades recentes**")
            st.caption("Últimos lançamentos no período selecionado.")
            if not filtrados.empty:
                recentes = filtrados.sort_values("date", ascending=False).head(10)
                for _, item in recentes.iterrows():
                    entrada = item["type"] == "Receita"
                    cor = "#10b981" if entrada else "#fb7185"
                    sinal = "+" if entrada else "−"
                    data_txt = item["date"].strftime("%d/%m/%Y")
                    desc = str(item.get("description") or "Movimentação")
                    cat = str(item.get("category") or "Sem categoria")
                    st.markdown(f'''<div class="activity-item"><div class="activity-icon" style="background:{'#0f3d2e' if entrada else '#471d26'};color:{cor}">{'↙' if entrada else '↗'}</div><div class="activity-copy"><div class="activity-title">{desc}</div><div class="activity-meta">{cat} · {data_txt}</div></div><div class="activity-value" style="color:{cor}">{sinal} {dinheiro(item['amount'])}</div></div>''', unsafe_allow_html=True)
            else:
                vazio("Ainda não há movimentações neste período.")


# =====================================================
# MOVIMENTAÇÕES
# =====================================================

elif pagina == "Movimentações":

    aba1, aba2 = st.tabs([
        "＋ Novo lançamento",
        "Histórico"
    ])

    with aba1:

        with st.form("form_movimento", clear_on_submit=True):

            x, y, z = st.columns(3)

            data = x.date_input("Data", date.today())

            tipo = y.selectbox(
                "Tipo",
                ["Despesa", "Receita"]
            )

            valor = z.number_input(
                "Valor (R$)",
                min_value=0.01,
                value=100.0,
                step=10.0
            )

            x, y = st.columns(2)

            categoria = x.selectbox(
                "Categoria",
                CATEGORIAS_MOVIMENTO
            )

            conta = y.selectbox(
                "Conta / meio",
                CONTAS
            )

            descricao = st.text_input(
                "Descrição",
                placeholder="Ex.: supermercado, salário, energia..."
            )

            salvar = st.form_submit_button(
                "Salvar lançamento",
                type="primary",
                width="stretch"
            )

            if salvar:

                executar(
                    """
                    INSERT INTO transactions
                    (date,type,category,description,account,amount)
                    VALUES (?,?,?,?,?,?)
                    """,
                    (
                        data.isoformat(),
                        tipo,
                        categoria,
                        descricao,
                        conta,
                        float(valor)
                    )
                )

                st.success("Lançamento salvo.")
                st.rerun()

    with aba2:

        if not movimentos.empty:

            tabela = movimentos.copy()

            tabela["Data"] = pd.to_datetime(
                tabela.date,
                errors="coerce"
            ).dt.strftime("%d/%m/%Y")

            tabela["Valor"] = tabela.amount.map(dinheiro)

            st.dataframe(
                tabela[
                    [
                        "id", "Data", "type", "category",
                        "description", "account", "Valor"
                    ]
                ].rename(
                    columns={
                        "id": "ID",
                        "type": "Tipo",
                        "category": "Categoria",
                        "description": "Descrição",
                        "account": "Conta"
                    }
                ),
                width="stretch",
                hide_index=True
            )

            csv = tabela[
                ["Data", "type", "category",
                 "description", "account", "Valor"]
            ].rename(
                columns={
                    "type": "Tipo",
                    "category": "Categoria",
                    "description": "Descrição",
                    "account": "Conta"
                }
            ).to_csv(index=False).encode("utf-8-sig")

            st.download_button(
                "Baixar histórico (CSV)",
                data=csv,
                file_name="ORION_movimentacoes.csv",
                mime="text/csv"
            )

            with st.expander("Editar lançamento"):

                id_editar = st.number_input(
                    "ID do lançamento",
                    min_value=1,
                    step=1,
                    key="edit_tx_id"
                )

                if st.button("Carregar lançamento", key="edit_tx_load"):

                    registro = consultar(
                        "SELECT * FROM transactions WHERE id=?",
                        (int(id_editar),)
                    )

                    if registro.empty:
                        st.error("Lançamento não encontrado.")
                        st.session_state.pop("edit_tx", None)
                    else:
                        st.session_state["edit_tx"] = (
                            registro.iloc[0].to_dict()
                        )
                        st.rerun()

                edit_tx = st.session_state.get("edit_tx")

                if edit_tx:

                    with st.form("form_editar_tx"):

                        ex, ey = st.columns(2)

                        data_e = ex.date_input(
                            "Data",
                            value=pd.to_datetime(edit_tx["date"]).date(),
                            key="edit_tx_data"
                        )

                        tipo_e = ey.selectbox(
                            "Tipo",
                            ["Despesa", "Receita"],
                            index=0 if edit_tx["type"] == "Despesa" else 1,
                            key="edit_tx_tipo"
                        )

                        ex, ey = st.columns(2)

                        valor_e = ex.number_input(
                            "Valor (R$)",
                            min_value=0.01,
                            value=float(edit_tx["amount"] or 0),
                            step=10.0,
                            key="edit_tx_valor"
                        )

                        categoria_e = ey.selectbox(
                            "Categoria",
                            CATEGORIAS_MOVIMENTO,
                            index=(
                                CATEGORIAS_MOVIMENTO.index(edit_tx["category"])
                                if edit_tx.get("category") in CATEGORIAS_MOVIMENTO
                                else len(CATEGORIAS_MOVIMENTO) - 1
                            ),
                            key="edit_tx_categoria"
                        )

                        conta_e = st.selectbox(
                            "Conta / meio",
                            CONTAS,
                            index=(
                                CONTAS.index(edit_tx["account"])
                                if edit_tx.get("account") in CONTAS
                                else len(CONTAS) - 1
                            ),
                            key="edit_tx_conta"
                        )

                        descricao_e = st.text_input(
                            "Descrição",
                            value=str(edit_tx.get("description") or ""),
                            key="edit_tx_descricao"
                        )

                        salvar_e = st.form_submit_button(
                            "Salvar alterações",
                            type="primary",
                            width="stretch"
                        )

                        if salvar_e:

                            executar(
                                """
                                UPDATE transactions
                                SET date=?, type=?, category=?,
                                    description=?, account=?, amount=?
                                WHERE id=?
                                """,
                                (
                                    data_e.isoformat(),
                                    tipo_e,
                                    categoria_e,
                                    descricao_e,
                                    conta_e,
                                    float(valor_e),
                                    int(edit_tx["id"])
                                )
                            )

                            st.session_state.pop("edit_tx", None)
                            st.success("Lançamento atualizado.")
                            st.rerun()

            with st.expander("Excluir lançamento"):

                identificador = st.number_input(
                    "ID do lançamento",
                    min_value=1,
                    step=1,
                    key="del_tx_id"
                )

                if st.button("Excluir lançamento", key="del_tx_btn"):

                    executar(
                        "DELETE FROM transactions WHERE id=?",
                        (int(identificador),)
                    )

                    st.rerun()

        else:
            vazio("Nenhum lançamento salvo ainda.")


# =====================================================
# CONTAS A PAGAR
# =====================================================

elif pagina == "Contas a pagar":

    aba1, aba2 = st.tabs([
        "＋ Nova conta",
        "Agenda de pagamentos"
    ])

    with aba1:

        with st.form("form_conta", clear_on_submit=True):

            x, y = st.columns(2)

            descricao = x.text_input(
                "Nome da conta",
                placeholder="Ex.: Energia elétrica"
            )

            vencimento = y.date_input(
                "Vencimento",
                date.today() + timedelta(days=5)
            )

            x, y = st.columns(2)

            valor = x.number_input(
                "Valor (R$)",
                min_value=0.01,
                value=150.0,
                step=10.0
            )

            categoria = y.selectbox(
                "Categoria",
                CATEGORIAS_CONTAS
            )

            observacoes = st.text_input("Observações (opcional)")

            salvar = st.form_submit_button(
                "Cadastrar conta",
                type="primary",
                width="stretch"
            )

            if salvar:

                if not descricao.strip():

                    st.error("Informe o nome da conta.")

                else:

                    executar(
                        """
                        INSERT INTO bills
                        (due_date,description,category,amount,status,notes)
                        VALUES (?,?,?,?,?,?)
                        """,
                        (
                            vencimento.isoformat(),
                            descricao.strip(),
                            categoria,
                            float(valor),
                            "Pendente",
                            observacoes
                        )
                    )

                    st.success("Conta cadastrada.")
                    st.rerun()

    with aba2:

        if not contas.empty:

            tabela = contas.copy()

            datas = pd.to_datetime(
                tabela.due_date,
                errors="coerce"
            )

            tabela["Vencimento"] = datas.dt.strftime("%d/%m/%Y")
            tabela["Valor"] = tabela.amount.map(dinheiro)

            tabela["Situação"] = tabela["status"]
            vencidas = (
                (tabela["status"] == "Pendente")
                & datas.notna()
                & (datas.dt.date < date.today())
            )
            tabela.loc[vencidas, "Situação"] = "Vencida"

            st.dataframe(
                tabela[
                    [
                        "id", "Vencimento", "description",
                        "category", "Valor", "Situação"
                    ]
                ].rename(
                    columns={
                        "id": "ID",
                        "description": "Conta",
                        "category": "Categoria"
                    }
                ),
                width="stretch",
                hide_index=True
            )

            csv = tabela[
                ["Vencimento", "description", "category",
                 "Valor", "Situação"]
            ].rename(
                columns={
                    "description": "Conta",
                    "category": "Categoria"
                }
            ).to_csv(index=False).encode("utf-8-sig")

            st.download_button(
                "Baixar agenda (CSV)",
                data=csv,
                file_name="ORION_contas_a_pagar.csv",
                mime="text/csv"
            )

            st.markdown("#### Atualizar situação")

            with st.form("atualizar_conta"):

                identificador = st.number_input(
                    "ID da conta",
                    min_value=1,
                    step=1,
                    key="upd_bill_id"
                )

                acao = st.radio(
                    "Ação",
                    [
                        "Marcar como paga",
                        "Voltar para pendente"
                    ],
                    horizontal=True
                )

                data_pagamento = st.date_input(
                    "Data do pagamento",
                    date.today()
                )

                gerar_lancamento = st.checkbox(
                    "Gerar despesa nas movimentações ao marcar como paga",
                    value=True
                )

                conta_pagamento = st.selectbox(
                    "Conta utilizada no pagamento",
                    CONTAS,
                    key="bill_pay_account"
                )

                atualizar = st.form_submit_button(
                    "Atualizar conta",
                    type="primary"
                )

                if atualizar:

                    if acao == "Marcar como paga":

                        executar(
                            """
                            UPDATE bills
                            SET status='Paga', paid_date=?
                            WHERE id=?
                            """,
                            (
                                data_pagamento.isoformat(),
                                int(identificador)
                            )
                        )

                        if gerar_lancamento:

                            conta_info = consultar(
                                "SELECT description, category, amount "
                                "FROM bills WHERE id=?",
                                (int(identificador),)
                            )

                            if not conta_info.empty:

                                linha = conta_info.iloc[0]

                                executar(
                                    """
                                    INSERT INTO transactions
                                    (date,type,category,description,account,amount)
                                    VALUES (?,?,?,?,?,?)
                                    """,
                                    (
                                        data_pagamento.isoformat(),
                                        "Despesa",
                                        linha["category"] or "Outros",
                                        linha["description"],
                                        conta_pagamento,
                                        float(linha["amount"])
                                    )
                                )

                    else:

                        executar(
                            """
                            UPDATE bills
                            SET status='Pendente', paid_date=NULL
                            WHERE id=?
                            """,
                            (int(identificador),)
                        )

                    st.success("Atualização processada.")
                    st.rerun()

            with st.expander("Editar conta"):

                id_conta = st.number_input(
                    "ID da conta",
                    min_value=1,
                    step=1,
                    key="edit_bill_id"
                )

                if st.button("Carregar conta", key="edit_bill_load"):

                    registro = consultar(
                        "SELECT * FROM bills WHERE id=?",
                        (int(id_conta),)
                    )

                    if registro.empty:
                        st.error("Conta não encontrada.")
                        st.session_state.pop("edit_bill", None)
                    else:
                        st.session_state["edit_bill"] = (
                            registro.iloc[0].to_dict()
                        )
                        st.rerun()

                edit_bill = st.session_state.get("edit_bill")

                if edit_bill:

                    with st.form("form_editar_bill"):

                        ex, ey = st.columns(2)

                        desc_e = ex.text_input(
                            "Nome da conta",
                            value=str(edit_bill.get("description") or ""),
                            key="edit_bill_desc"
                        )

                        venc_e = ey.date_input(
                            "Vencimento",
                            value=pd.to_datetime(edit_bill["due_date"]).date(),
                            key="edit_bill_venc"
                        )

                        ex, ey = st.columns(2)

                        valor_e = ex.number_input(
                            "Valor (R$)",
                            min_value=0.01,
                            value=float(edit_bill["amount"] or 0),
                            step=10.0,
                            key="edit_bill_valor"
                        )

                        cat_e = ey.selectbox(
                            "Categoria",
                            CATEGORIAS_CONTAS,
                            index=(
                                CATEGORIAS_CONTAS.index(edit_bill["category"])
                                if edit_bill.get("category") in CATEGORIAS_CONTAS
                                else len(CATEGORIAS_CONTAS) - 1
                            ),
                            key="edit_bill_cat"
                        )

                        obs_e = st.text_input(
                            "Observações (opcional)",
                            value=str(edit_bill.get("notes") or ""),
                            key="edit_bill_obs"
                        )

                        salvar_e = st.form_submit_button(
                            "Salvar alterações",
                            type="primary",
                            width="stretch"
                        )

                        if salvar_e:

                            executar(
                                """
                                UPDATE bills
                                SET due_date=?, description=?, category=?,
                                    amount=?, notes=?
                                WHERE id=?
                                """,
                                (
                                    venc_e.isoformat(),
                                    desc_e.strip(),
                                    cat_e,
                                    float(valor_e),
                                    obs_e,
                                    int(edit_bill["id"])
                                )
                            )

                            st.session_state.pop("edit_bill", None)
                            st.success("Conta atualizada.")
                            st.rerun()

            with st.expander("Excluir conta"):

                identificador = st.number_input(
                    "ID para exclusão",
                    min_value=1,
                    step=1,
                    key="excluir_conta"
                )

                if st.button("Excluir conta", key="del_bill_btn"):

                    executar(
                        "DELETE FROM bills WHERE id=?",
                        (int(identificador),)
                    )

                    st.rerun()

        else:
            vazio("Suas contas cadastradas aparecerão nesta agenda.")


# =====================================================
# INVESTIMENTOS
# =====================================================

elif pagina == "Investimentos":

    aba1, aba2 = st.tabs([
        "＋ Cadastrar investimento",
        "Carteira"
    ])

    with aba1:

        with st.form("form_investimento", clear_on_submit=True):

            x, y = st.columns(2)

            nome = x.text_input(
                "Ativo / investimento",
                placeholder="Ex.: Tesouro Selic"
            )

            classe = y.selectbox(
                "Classe",
                CLASSES_INVESTIMENTO
            )

            x, y = st.columns(2)

            instituicao = x.text_input("Instituição")

            valor = y.number_input(
                "Valor aplicado (R$)",
                min_value=0.01,
                value=1000.0,
                step=100.0
            )

            data = st.date_input(
                "Data do aporte",
                date.today()
            )

            observacoes = st.text_input("Observações")

            salvar = st.form_submit_button(
                "Adicionar à carteira",
                type="primary",
                width="stretch"
            )

            if salvar:

                if not nome.strip():

                    st.error("Informe o nome do investimento.")

                else:

                    executar(
                        """
                        INSERT INTO investments
                        (date,name,kind,institution,amount,notes)
                        VALUES (?,?,?,?,?,?)
                        """,
                        (
                            data.isoformat(),
                            nome.strip(),
                            classe,
                            instituicao,
                            float(valor),
                            observacoes
                        )
                    )

                    st.success("Investimento cadastrado.")
                    st.rerun()

    with aba2:

        if not investimentos.empty:

            st.metric(
                "Total cadastrado na carteira",
                dinheiro(investimentos.amount.sum())
            )

            distribuicao = investimentos.groupby(
                "kind",
                as_index=False
            )["amount"].sum()

            fig = px.pie(
                distribuicao,
                names="kind",
                values="amount",
                hole=.65,
                color_discrete_sequence=[
                    "#20e0a0", "#50d9e8", "#e8b65c",
                    "#ff657d", "#9d8bff"
                ]
            )

            st.plotly_chart(
                configurar_grafico(fig),
                width="stretch"
            )

            tabela = investimentos.copy()

            tabela["Data"] = pd.to_datetime(
                tabela.date,
                errors="coerce"
            ).dt.strftime("%d/%m/%Y")

            tabela["Valor aplicado"] = tabela.amount.map(dinheiro)

            st.dataframe(
                tabela[
                    [
                        "id", "Data", "name",
                        "kind", "institution", "Valor aplicado"
                    ]
                ].rename(
                    columns={
                        "id": "ID",
                        "name": "Ativo",
                        "kind": "Classe",
                        "institution": "Instituição"
                    }
                ),
                width="stretch",
                hide_index=True
            )

            csv = tabela[
                ["Data", "name", "kind",
                 "institution", "Valor aplicado"]
            ].rename(
                columns={
                    "name": "Ativo",
                    "kind": "Classe",
                    "institution": "Instituição"
                }
            ).to_csv(index=False).encode("utf-8-sig")

            st.download_button(
                "Baixar carteira (CSV)",
                data=csv,
                file_name="ORION_investimentos.csv",
                mime="text/csv"
            )

            st.caption(
                "O valor cadastrado representa o valor informado no aporte. "
                "Atualize-o periodicamente para acompanhar o valor de mercado."
            )

            with st.expander("Editar investimento"):

                id_inv = st.number_input(
                    "ID do investimento",
                    min_value=1,
                    step=1,
                    key="edit_inv_id"
                )

                if st.button("Carregar investimento", key="edit_inv_load"):

                    registro = consultar(
                        "SELECT * FROM investments WHERE id=?",
                        (int(id_inv),)
                    )

                    if registro.empty:
                        st.error("Investimento não encontrado.")
                        st.session_state.pop("edit_inv", None)
                    else:
                        st.session_state["edit_inv"] = (
                            registro.iloc[0].to_dict()
                        )
                        st.rerun()

                edit_inv = st.session_state.get("edit_inv")

                if edit_inv:

                    with st.form("form_editar_inv"):

                        ex, ey = st.columns(2)

                        nome_e = ex.text_input(
                            "Ativo / investimento",
                            value=str(edit_inv.get("name") or ""),
                            key="edit_inv_nome"
                        )

                        classe_e = ey.selectbox(
                            "Classe",
                            CLASSES_INVESTIMENTO,
                            index=(
                                CLASSES_INVESTIMENTO.index(edit_inv["kind"])
                                if edit_inv.get("kind") in CLASSES_INVESTIMENTO
                                else len(CLASSES_INVESTIMENTO) - 1
                            ),
                            key="edit_inv_classe"
                        )

                        ex, ey = st.columns(2)

                        inst_e = ex.text_input(
                            "Instituição",
                            value=str(edit_inv.get("institution") or ""),
                            key="edit_inv_inst"
                        )

                        valor_e = ey.number_input(
                            "Valor aplicado (R$)",
                            min_value=0.01,
                            value=float(edit_inv["amount"] or 0),
                            step=100.0,
                            key="edit_inv_valor"
                        )

                        data_e = st.date_input(
                            "Data do aporte",
                            value=pd.to_datetime(edit_inv["date"]).date(),
                            key="edit_inv_data"
                        )

                        obs_e = st.text_input(
                            "Observações",
                            value=str(edit_inv.get("notes") or ""),
                            key="edit_inv_obs"
                        )

                        salvar_e = st.form_submit_button(
                            "Salvar alterações",
                            type="primary",
                            width="stretch"
                        )

                        if salvar_e:

                            if not nome_e.strip():
                                st.error("Informe o nome do investimento.")
                            else:
                                executar(
                                    """
                                    UPDATE investments
                                    SET date=?, name=?, kind=?,
                                        institution=?, amount=?, notes=?
                                    WHERE id=?
                                    """,
                                    (
                                        data_e.isoformat(),
                                        nome_e.strip(),
                                        classe_e,
                                        inst_e,
                                        float(valor_e),
                                        obs_e,
                                        int(edit_inv["id"])
                                    )
                                )

                                st.session_state.pop("edit_inv", None)
                                st.success("Investimento atualizado.")
                                st.rerun()

            with st.expander("Excluir investimento"):

                identificador = st.number_input(
                    "ID do investimento",
                    min_value=1,
                    step=1,
                    key="del_inv_id"
                )

                if st.button("Excluir investimento", key="del_inv_btn"):

                    executar(
                        "DELETE FROM investments WHERE id=?",
                        (int(identificador),)
                    )

                    st.rerun()

        else:
            vazio("Sua carteira aparecerá aqui quando você cadastrar investimentos.")


# =====================================================
# RELATÓRIOS
# =====================================================

elif pagina == "Relatórios":

    from xml.sax.saxutils import escape

    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        PageBreak,
        KeepTogether
    )

    if not movimentos.empty:

        dados = movimentos.copy()

        dados["date"] = pd.to_datetime(
            dados["date"],
            errors="coerce"
        )

        dados["amount"] = pd.to_numeric(
            dados["amount"],
            errors="coerce"
        ).fillna(0)

        dados = dados.dropna(subset=["date"])

        if not dados.empty:

            data_minima = dados["date"].min().date()
            data_maxima = dados["date"].max().date()

            x, y = st.columns(2)

            inicio = x.date_input(
                "De",
                data_minima,
                key="relatorio_inicio"
            )

            fim = y.date_input(
                "Até",
                data_maxima,
                key="relatorio_fim"
            )

            if inicio > fim:
                st.error("A data inicial não pode ser posterior à data final.")

            else:

                filtrado = dados[
                    (dados["date"].dt.date >= inicio)
                    & (dados["date"].dt.date <= fim)
                ].copy()

                receitas = filtrado.loc[
                    filtrado["type"] == "Receita",
                    "amount"
                ].sum()

                despesas = filtrado.loc[
                    filtrado["type"] == "Despesa",
                    "amount"
                ].sum()

                resultado = receitas - despesas

                quantidade = len(filtrado)

                st.markdown("### Resumo do período")

                a, b, c = st.columns(3)

                a.metric("Receitas", dinheiro(receitas))
                b.metric("Despesas", dinheiro(despesas))
                c.metric("Resultado", dinheiro(resultado))

                if not filtrado.empty:

                    csv_rel = filtrado[
                        ["date", "type", "category",
                         "description", "account", "amount"]
                    ].rename(
                        columns={
                            "date": "Data",
                            "type": "Tipo",
                            "category": "Categoria",
                            "description": "Descrição",
                            "account": "Conta",
                            "amount": "Valor"
                        }
                    ).to_csv(index=False).encode("utf-8-sig")

                    st.download_button(
                        "Baixar dados do período (CSV)",
                        data=csv_rel,
                        file_name=(
                            "ORION_movimentacoes_"
                            + inicio.strftime("%Y%m%d")
                            + "_"
                            + fim.strftime("%Y%m%d")
                            + ".csv"
                        ),
                        mime="text/csv"
                    )

                if not filtrado.empty:

                    categorias = filtrado[
                        filtrado["type"] == "Despesa"
                    ].groupby(
                        "category",
                        as_index=False
                    )["amount"].sum().sort_values(
                        "amount",
                        ascending=False
                    )

                    if not categorias.empty:

                        st.markdown("### Despesas por categoria")

                        fig = px.bar(
                            categorias,
                            x="amount",
                            y="category",
                            orientation="h",
                            color="amount",
                            color_continuous_scale=[
                                "#285b58",
                                "#20c997"
                            ]
                        )

                        fig.update_layout(
                            xaxis_title="",
                            yaxis_title="",
                            coloraxis_showscale=False
                        )

                        st.plotly_chart(
                            configurar_grafico(fig),
                            width="stretch"
                        )

                    # =====================================================
                    # GERAÇÃO DO PDF PROFISSIONAL
                    # =====================================================

                    def gerar_relatorio_pdf():

                        buffer = io.BytesIO()

                        largura, altura = landscape(A4)

                        documento = SimpleDocTemplate(
                            buffer,
                            pagesize=landscape(A4),
                            rightMargin=16 * mm,
                            leftMargin=16 * mm,
                            topMargin=25 * mm,
                            bottomMargin=20 * mm,
                            title="Relatório Financeiro ORION",
                            author="ORION - Controle Financeiro",
                            subject="Relatório financeiro familiar"
                        )

                        # Paleta visual ORION
                        NAVY = colors.HexColor("#101D2B")
                        NAVY_CLARO = colors.HexColor("#1C3042")
                        VERDE = colors.HexColor("#20C997")
                        CINZA = colors.HexColor("#64748B")
                        CINZA_CLARO = colors.HexColor("#F1F5F9")
                        BRANCO = colors.white
                        TEXTO = colors.HexColor("#243447")
                        VERMELHO = colors.HexColor("#DC6262")

                        estilos = getSampleStyleSheet()

                        estilos.add(ParagraphStyle(
                            name="CapaTituloNexo",
                            parent=estilos["Title"],
                            fontName="Helvetica-Bold",
                            fontSize=27,
                            leading=33,
                            textColor=NAVY,
                            alignment=TA_LEFT,
                            spaceAfter=8
                        ))

                        estilos.add(ParagraphStyle(
                            name="SubtituloNexo",
                            parent=estilos["Normal"],
                            fontName="Helvetica",
                            fontSize=11,
                            leading=16,
                            textColor=CINZA,
                            spaceAfter=15
                        ))

                        estilos.add(ParagraphStyle(
                            name="SecaoNexo",
                            parent=estilos["Heading2"],
                            fontName="Helvetica-Bold",
                            fontSize=14,
                            leading=19,
                            textColor=NAVY,
                            spaceBefore=12,
                            spaceAfter=9
                        ))

                        estilos.add(ParagraphStyle(
                            name="TextoNexo",
                            parent=estilos["Normal"],
                            fontName="Helvetica",
                            fontSize=9,
                            leading=13,
                            textColor=TEXTO
                        ))

                        estilos.add(ParagraphStyle(
                            name="TextoPequenoNexo",
                            parent=estilos["Normal"],
                            fontName="Helvetica",
                            fontSize=7.5,
                            leading=10,
                            textColor=CINZA
                        ))

                        estilos.add(ParagraphStyle(
                            name="TabelaNexo",
                            parent=estilos["Normal"],
                            fontName="Helvetica",
                            fontSize=8,
                            leading=10,
                            textColor=TEXTO
                        ))

                        estilos.add(ParagraphStyle(
                            name="TabelaDireitaNexo",
                            parent=estilos["Normal"],
                            fontName="Helvetica",
                            fontSize=8,
                            leading=10,
                            textColor=TEXTO,
                            alignment=TA_RIGHT
                        ))

                        elementos = []

                        def texto_seguro(valor):
                            if pd.isna(valor):
                                return "-"
                            return escape(str(valor))

                        def paragrafo(valor, estilo="TabelaNexo"):
                            return Paragraph(
                                texto_seguro(valor),
                                estilos[estilo]
                            )

                        def criar_tabela(cabecalho, linhas, larguras):

                            dados_tabela = [cabecalho] + linhas

                            tabela = Table(
                                dados_tabela,
                                colWidths=larguras,
                                repeatRows=1,
                                hAlign="LEFT"
                            )

                            tabela.setStyle(TableStyle([
                                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                                ("TEXTCOLOR", (0, 0), (-1, 0), BRANCO),
                                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                                ("FONTSIZE", (0, 0), (-1, 0), 8),
                                ("TOPPADDING", (0, 0), (-1, -1), 8),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                ("LINEBELOW", (0, 0), (-1, 0), 1, VERDE),
                                ("LINEBELOW", (0, 1), (-1, -1), 0.4, colors.HexColor("#DCE4EC")),
                                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                                    BRANCO,
                                    CINZA_CLARO
                                ])
                            ]))

                            return tabela

                        # Cabeçalho e rodapé de todas as páginas

                        def desenhar_pagina(canvas, doc):

                            canvas.saveState()

                            # Faixa superior
                            canvas.setFillColor(NAVY)
                            canvas.rect(
                                0,
                                altura - 15 * mm,
                                largura,
                                15 * mm,
                                fill=1,
                                stroke=0
                            )

                            canvas.setFillColor(VERDE)
                            canvas.rect(
                                0,
                                altura - 15 * mm,
                                5 * mm,
                                15 * mm,
                                fill=1,
                                stroke=0
                            )

                            canvas.setFillColor(BRANCO)
                            canvas.setFont("Helvetica-Bold", 10)
                            canvas.drawString(
                                16 * mm,
                                altura - 9.5 * mm,
                                "ORION"
                            )

                            canvas.setFont("Helvetica", 8)
                            canvas.drawRightString(
                                largura - 16 * mm,
                                altura - 9.5 * mm,
                                "RELATÓRIO FINANCEIRO"
                            )

                            # Rodapé
                            canvas.setStrokeColor(
                                colors.HexColor("#DCE4EC")
                            )
                            canvas.line(
                                16 * mm,
                                14 * mm,
                                largura - 16 * mm,
                                14 * mm
                            )

                            canvas.setFillColor(CINZA)
                            canvas.setFont("Helvetica", 7)

                            canvas.drawString(
                                16 * mm,
                                9 * mm,
                                "ORION | Controle Financeiro Familiar"
                            )

                            canvas.drawRightString(
                                largura - 16 * mm,
                                9 * mm,
                                f"Página {doc.page}"
                            )

                            canvas.restoreState()

                        # =================================================
                        # CAPA E RESUMO EXECUTIVO
                        # =================================================

                        elementos.append(Spacer(1, 10 * mm))

                        elementos.append(
                            Paragraph(
                                "RELATÓRIO FINANCEIRO",
                                estilos["CapaTituloNexo"]
                            )
                        )

                        elementos.append(
                            Paragraph(
                                "Análise consolidada das movimentações financeiras",
                                estilos["SubtituloNexo"]
                            )
                        )

                        periodo = (
                            inicio.strftime("%d/%m/%Y")
                            + " até "
                            + fim.strftime("%d/%m/%Y")
                        )

                        informacoes = [
                            [
                                Paragraph(
                                    "<b>PERÍODO ANALISADO</b>",
                                    estilos["TextoPequenoNexo"]
                                ),
                                Paragraph(
                                    "<b>EMITIDO EM</b>",
                                    estilos["TextoPequenoNexo"]
                                ),
                                Paragraph(
                                    "<b>MOVIMENTAÇÕES</b>",
                                    estilos["TextoPequenoNexo"]
                                )
                            ],
                            [
                                Paragraph(
                                    periodo,
                                    estilos["TextoNexo"]
                                ),
                                Paragraph(
                                    pd.Timestamp.now().strftime("%d/%m/%Y"),
                                    estilos["TextoNexo"]
                                ),
                                Paragraph(
                                    str(quantidade),
                                    estilos["TextoNexo"]
                                )
                            ]
                        ]

                        tabela_info = Table(
                            informacoes,
                            colWidths=[
                                90 * mm,
                                75 * mm,
                                75 * mm
                            ]
                        )

                        tabela_info.setStyle(TableStyle([
                            ("BACKGROUND", (0, 0), (-1, -1), CINZA_CLARO),
                            ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#DCE4EC")),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("TOPPADDING", (0, 0), (-1, -1), 9),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
                            ("LEFTPADDING", (0, 0), (-1, -1), 10)
                        ]))

                        elementos.append(tabela_info)
                        elementos.append(Spacer(1, 10 * mm))

                        elementos.append(
                            Paragraph(
                                "01 | RESUMO EXECUTIVO",
                                estilos["SecaoNexo"]
                            )
                        )

                        indicadores = [
                            [
                                "RECEITAS",
                                "DESPESAS",
                                "RESULTADO DO PERÍODO"
                            ],
                            [
                                dinheiro(receitas),
                                dinheiro(despesas),
                                dinheiro(resultado)
                            ]
                        ]

                        tabela_indicadores = Table(
                            indicadores,
                            colWidths=[80 * mm, 80 * mm, 80 * mm]
                        )

                        tabela_indicadores.setStyle(TableStyle([
                            ("BACKGROUND", (0, 0), (-1, 0), NAVY_CLARO),
                            ("TEXTCOLOR", (0, 0), (-1, 0), BRANCO),
                            ("BACKGROUND", (0, 1), (-1, 1), CINZA_CLARO),
                            ("TEXTCOLOR", (0, 1), (-1, 1), NAVY),
                            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                            ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
                            ("FONTSIZE", (0, 0), (-1, 0), 8),
                            ("FONTSIZE", (0, 1), (-1, 1), 15),
                            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                            ("TOPPADDING", (0, 0), (-1, -1), 13),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 13),
                            ("BOX", (0, 0), (-1, -1), 0.5, BRANCO),
                            ("LINEBELOW", (0, 0), (-1, 0), 2, VERDE)
                        ]))

                        elementos.append(tabela_indicadores)
                        elementos.append(Spacer(1, 7 * mm))

                        # Indicadores adicionais

                        if receitas > 0:
                            percentual_despesas = (
                                despesas / receitas
                            ) * 100
                        else:
                            percentual_despesas = 0

                        percentual_resultado = (
                            (resultado / receitas) * 100
                            if receitas else 0
                        )

                        indicadores_secundarios = [
                            [
                                "Quantidade de lançamentos",
                                str(quantidade)
                            ],
                            [
                                "Despesas em relação às receitas",
                                f"{percentual_despesas:.1f}%"
                            ],
                            [
                                "Margem do resultado",
                                f"{percentual_resultado:.1f}%"
                            ]
                        ]

                        elementos.append(
                            criar_tabela(
                                ["INDICADOR", "VALOR"],
                                indicadores_secundarios,
                                [170 * mm, 70 * mm]
                            )
                        )

                        # =================================================
                        # ANÁLISE MENSAL
                        # =================================================

                        elementos.append(
                            Paragraph(
                                "02 | EVOLUÇÃO MENSAL",
                                estilos["SecaoNexo"]
                            )
                        )

                        mensal = filtrado.copy()

                        mensal["Mês"] = mensal["date"].dt.strftime("%m/%Y")

                        resumo_mensal = mensal.pivot_table(
                            index="Mês",
                            columns="type",
                            values="amount",
                            aggfunc="sum",
                            fill_value=0
                        )

                        linhas_mensais = []

                        for mes, linha in resumo_mensal.iterrows():

                            valor_receita = linha.get("Receita", 0)
                            valor_despesa = linha.get("Despesa", 0)

                            linhas_mensais.append([
                                mes,
                                dinheiro(valor_receita),
                                dinheiro(valor_despesa),
                                dinheiro(valor_receita - valor_despesa)
                            ])

                        if linhas_mensais:

                            elementos.append(
                                criar_tabela(
                                    [
                                        "MÊS",
                                        "RECEITAS",
                                        "DESPESAS",
                                        "RESULTADO"
                                    ],
                                    linhas_mensais,
                                    [
                                        48 * mm,
                                        64 * mm,
                                        64 * mm,
                                        64 * mm
                                    ]
                                )
                            )

                        # =================================================
                        # DESPESAS POR CATEGORIA
                        # =================================================

                        elementos.append(
                            Paragraph(
                                "03 | COMPOSIÇÃO DAS DESPESAS",
                                estilos["SecaoNexo"]
                            )
                        )

                        despesas_categoria = filtrado[
                            filtrado["type"] == "Despesa"
                        ].groupby(
                            "category",
                            as_index=False
                        )["amount"].sum().sort_values(
                            "amount",
                            ascending=False
                        )

                        linhas_categoria = []

                        for _, linha in despesas_categoria.iterrows():

                            categoria = texto_seguro(linha["category"])
                            valor = linha["amount"]

                            participacao = (
                                valor / despesas * 100
                            ) if despesas else 0

                            linhas_categoria.append([
                                Paragraph(categoria, estilos["TabelaNexo"]),
                                dinheiro(valor),
                                f"{participacao:.1f}%"
                            ])

                        if linhas_categoria:

                            elementos.append(
                                criar_tabela(
                                    [
                                        "CATEGORIA",
                                        "VALOR",
                                        "PARTICIPAÇÃO"
                                    ],
                                    linhas_categoria,
                                    [
                                        120 * mm,
                                        60 * mm,
                                        60 * mm
                                    ]
                                )
                            )

                        else:

                            elementos.append(
                                Paragraph(
                                    "Não foram registradas despesas no período.",
                                    estilos["TextoNexo"]
                                )
                            )

                        # =================================================
                        # DETALHAMENTO DAS MOVIMENTAÇÕES
                        # =================================================

                        elementos.append(PageBreak())

                        elementos.append(
                            Paragraph(
                                "04 | DETALHAMENTO DAS MOVIMENTAÇÕES",
                                estilos["SecaoNexo"]
                            )
                        )

                        elementos.append(
                            Paragraph(
                                "Relação completa dos lançamentos registrados no período selecionado.",
                                estilos["TextoPequenoNexo"]
                            )
                        )

                        elementos.append(Spacer(1, 5 * mm))

                        ordem = filtrado.sort_values(
                            "date",
                            ascending=True
                        )

                        linhas_movimentos = []

                        for _, linha in ordem.iterrows():

                            data_formatada = linha["date"].strftime("%d/%m/%Y")

                            descricao = texto_seguro(
                                linha.get("description", "-")
                            )

                            categoria = texto_seguro(
                                linha.get("category", "-")
                            )

                            tipo = texto_seguro(
                                linha.get("type", "-")
                            )

                            valor = dinheiro(
                                float(linha["amount"])
                            )

                            linhas_movimentos.append([
                                data_formatada,
                                Paragraph(descricao, estilos["TabelaNexo"]),
                                Paragraph(categoria, estilos["TabelaNexo"]),
                                tipo,
                                valor
                            ])

                        if linhas_movimentos:

                            elementos.append(
                                criar_tabela(
                                    [
                                        "DATA",
                                        "DESCRIÇÃO",
                                        "CATEGORIA",
                                        "TIPO",
                                        "VALOR"
                                    ],
                                    linhas_movimentos,
                                    [
                                        27 * mm,
                                        82 * mm,
                                        48 * mm,
                                        35 * mm,
                                        48 * mm
                                    ]
                                )
                            )

                        elementos.append(Spacer(1, 8 * mm))

                        # =================================================
                        # OBSERVAÇÕES E ENCERRAMENTO
                        # =================================================

                        elementos.append(
                            Paragraph(
                                "05 | OBSERVAÇÕES",
                                estilos["SecaoNexo"]
                            )
                        )

                        observacoes = (
                            "Este documento apresenta uma consolidação das "
                            "movimentações cadastradas no ORION para o período "
                            "selecionado. Os valores refletem os registros "
                            "disponíveis no sistema na data de emissão. "
                            "Recomenda-se conferir os lançamentos com os "
                            "respectivos comprovantes e extratos financeiros."
                        )

                        elementos.append(
                            Paragraph(
                                observacoes,
                                estilos["TextoNexo"]
                            )
                        )

                        elementos.append(Spacer(1, 10 * mm))

                        assinatura = Table(
                            [[
                                Paragraph(
                                    "<b>ORION</b><br/>"
                                    "CONTROLE FINANCEIRO FAMILIAR",
                                    estilos["TextoNexo"]
                                ),
                                Paragraph(
                                    "Relatório gerado digitalmente.<br/>"
                                    "Documento para consulta, controle e compartilhamento.",
                                    estilos["TextoPequenoNexo"]
                                )
                            ]],
                            colWidths=[100 * mm, 140 * mm]
                        )

                        assinatura.setStyle(TableStyle([
                            ("BACKGROUND", (0, 0), (-1, -1), CINZA_CLARO),
                            ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#DCE4EC")),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("TOPPADDING", (0, 0), (-1, -1), 12),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
                            ("LEFTPADDING", (0, 0), (-1, -1), 12)
                        ]))

                        elementos.append(assinatura)

                        documento.build(
                            elementos,
                            onFirstPage=desenhar_pagina,
                            onLaterPages=desenhar_pagina
                        )

                        buffer.seek(0)

                        return buffer.getvalue()

                    # =====================================================
                    # BOTÃO DE DOWNLOAD
                    # =====================================================

                    try:

                        pdf = gerar_relatorio_pdf()

                        st.download_button(
                            label="📄 Baixar relatório profissional em PDF",
                            data=pdf,
                            file_name=(
                                "ORION_Relatorio_Financeiro_"
                                + inicio.strftime("%Y%m%d")
                                + "_"
                                + fim.strftime("%Y%m%d")
                                + ".pdf"
                            ),
                            mime="application/pdf",
                            width="stretch"
                        )

                        st.caption(
                            "Documento PDF pronto para salvar, imprimir ou compartilhar."
                        )

                    except Exception as erro:

                        st.error(
                            f"Não foi possível gerar o PDF: {erro}"
                        )

                else:

                    vazio("Não existem movimentações neste intervalo.")

        else:

            vazio("Não existem movimentações com datas válidas.")

    else:

        vazio("Cadastre movimentações para gerar relatórios.")



# =====================================================
# IMPORTAÇÃO DE PLANILHAS
# =====================================================

elif pagina == "Importar dados":

    st.markdown("### Importar extrato ou planilha")

    st.write(
        "Envie um arquivo CSV ou Excel e relacione "
        "as colunas antes de importar."
    )

    arquivo = st.file_uploader(
        "Selecionar arquivo",
        type=["csv", "xlsx", "xls"]
    )

    if arquivo:

        try:

            conteudo = arquivo.getvalue()
            eh_csv = arquivo.name.lower().endswith(".csv")

            formato_padrao = 0
            if eh_csv:
                amostra = conteudo[:20000].decode(
                    "latin-1", errors="ignore"
                ).upper()
                if "RECEITAS" in amostra and "DESPESAS" in amostra:
                    formato_padrao = 1

            formato = st.radio(
                "Formato da planilha",
                [
                    "Extrato (uma linha por lançamento)",
                    "Resumo mensal (categorias por mês)"
                ],
                index=formato_padrao,
                horizontal=True
            )

            if formato == "Resumo mensal (categorias por mês)":

                if eh_csv:

                    bruto = _ler_csv_bruto(conteudo)

                else:

                    bruto = pd.read_excel(
                        io.BytesIO(conteudo),
                        header=None, dtype=str
                    )

                celulas, itens = _ler_resumo_mensal(bruto)

                if not celulas:

                    st.warning(
                        "Não encontrei seções RECEITAS/DESPESAS "
                        "com valores neste arquivo."
                    )

                else:

                    st.markdown("#### Revise nomes e categorias")

                    editor = pd.DataFrame([
                        {
                            "Chave": f"{tipo}|{desc}",
                            "Tipo": tipo,
                            "Descrição": desc,
                            "Categoria": _categoria_por_descricao(
                                tipo, desc
                            )
                        }
                        for tipo, desc in itens
                    ])

                    editado = st.data_editor(
                        editor,
                        hide_index=True,
                        width="stretch",
                        key="editor_resumo_mensal",
                        column_config={
                            "Chave": st.column_config.TextColumn(
                                disabled=True
                            ),
                            "Tipo": st.column_config.TextColumn(
                                disabled=True
                            ),
                            "Descrição": st.column_config.TextColumn(),
                            "Categoria": (
                                st.column_config.SelectboxColumn(
                                    options=CATEGORIAS_MOVIMENTO
                                )
                            )
                        }
                    )

                    ano_sugerido = date.today().year
                    for palavra in (
                        arquivo.name.replace(".", " ")
                        .replace("_", " ").split()
                    ):
                        if palavra.isdigit() and len(palavra) == 4:
                            ano_sugerido = int(palavra)
                            break

                    with st.form("form_resumo_mensal"):

                        ano = st.number_input(
                            "Ano dos lançamentos",
                            min_value=2000,
                            max_value=2100,
                            value=ano_sugerido
                        )

                        conta = st.selectbox(
                            "Conta / meio",
                            CONTAS
                        )

                        ignorar_duplicados = st.checkbox(
                            "Ignorar lançamentos duplicados "
                            "(mesma data, valor e descrição)",
                            value=True
                        )

                        importar = st.form_submit_button(
                            "Importar lançamentos",
                            type="primary"
                        )

                        if importar:

                            mapa = {
                                str(linha["Chave"]): (
                                    str(linha["Descrição"]),
                                    str(linha["Categoria"])
                                )
                                for _, linha in editado.iterrows()
                            }

                            quantidade = 0
                            erros = 0

                            for tipo, rotulo, mes, valor_str in celulas:

                                try:

                                    valor = parse_valor(valor_str)

                                    if valor == 0:
                                        continue

                                    descricao, categoria = mapa.get(
                                        f"{tipo}|{rotulo}",
                                        (rotulo, "Outros")
                                    )

                                    data = f"{int(ano)}-{mes:02d}-01"

                                    if ignorar_duplicados:

                                        existente = consultar(
                                            """
                                            SELECT COUNT(*) AS total
                                            FROM transactions
                                            WHERE date=? AND type=? AND amount=?
                                              AND COALESCE(description,'')=?
                                            """,
                                            (
                                                data, tipo,
                                                abs(valor), descricao
                                            )
                                        )

                                        if int(
                                            existente.iloc[0]["total"]
                                        ) > 0:
                                            continue

                                    executar(
                                        """
                                        INSERT INTO transactions
                                        (date,type,category,description,account,amount)
                                        VALUES (?,?,?,?,?,?)
                                        """,
                                        (
                                            data,
                                            tipo,
                                            categoria,
                                            descricao,
                                            conta,
                                            abs(valor)
                                        )
                                    )

                                    quantidade += 1

                                except Exception:
                                    erros += 1

                            st.success(
                                f"{quantidade} lançamento(s) importado(s)."
                            )

                            if erros:
                                st.warning(
                                    f"{erros} célula(s) não puderam ser "
                                    "importadas."
                                )

                            if ignorar_duplicados:
                                st.caption(
                                    "Duplicados foram ignorados "
                                    "automaticamente conforme a opção "
                                    "selecionada."
                                )

                            st.rerun()

            else:

                if eh_csv:

                    try:
                        df = pd.read_csv(io.BytesIO(conteudo))
                    except UnicodeDecodeError:
                        df = pd.read_csv(
                            io.BytesIO(conteudo),
                            encoding="latin-1"
                        )

                else:

                    df = pd.read_excel(io.BytesIO(conteudo))

                st.markdown("#### Prévia do arquivo")

                st.dataframe(
                    df.head(10),
                    width="stretch",
                    hide_index=True
                )

                colunas = list(df.columns)

                with st.form("form_importacao"):
                    x, y = st.columns(2)

                    coluna_data = x.selectbox(
                        "Coluna de data",
                        colunas
                    )

                    coluna_valor = y.selectbox(
                        "Coluna de valor",
                        colunas
                    )

                    x, y = st.columns(2)

                    coluna_descricao = x.selectbox(
                        "Coluna de descrição",
                        ["(Sem descrição)"] + colunas
                    )

                    coluna_tipo = y.selectbox(
                        "Coluna de tipo",
                        ["(Definir manualmente)"] + colunas
                    )

                    tipo_padrao = st.selectbox(
                        "Tipo padrão",
                        ["Despesa", "Receita"]
                    )

                    categoria = st.selectbox(
                        "Categoria padrão",
                        CATEGORIAS_MOVIMENTO
                    )

                    conta = st.selectbox(
                        "Conta / meio",
                        CONTAS
                    )

                    ignorar_duplicados = st.checkbox(
                        "Ignorar lançamentos duplicados "
                        "(mesma data, valor e descrição)",
                        value=True
                    )

                    importar = st.form_submit_button(
                        "Importar lançamentos",
                        type="primary"
                    )

                    if importar:

                        quantidade = 0
                        erros = 0

                        for _, linha in df.iterrows():

                            try:

                                if pd.isna(linha[coluna_data]) or pd.isna(
                                    linha[coluna_valor]
                                ):
                                    continue

                                data = pd.to_datetime(
                                    linha[coluna_data],
                                    dayfirst=True,
                                    errors="raise"
                                ).date().isoformat()

                                valor = parse_valor(linha[coluna_valor])

                                if valor == 0:
                                    continue

                                tipo = tipo_padrao

                                if coluna_tipo != "(Definir manualmente)":

                                    tipo_original = str(
                                        linha[coluna_tipo]
                                    ).lower()

                                    tipo = (
                                        "Receita"
                                        if any(
                                            palavra in tipo_original
                                            for palavra in [
                                                "receita",
                                                "credito",
                                                "crédito",
                                                "entrada",
                                                "income"
                                            ]
                                        )
                                        else "Despesa"
                                    )

                                descricao = (
                                    ""
                                    if coluna_descricao == "(Sem descrição)"
                                    else str(linha[coluna_descricao])
                                )

                                if descricao.lower() == "nan":
                                    descricao = ""

                                if ignorar_duplicados:

                                    existente = consultar(
                                        """
                                        SELECT COUNT(*) AS total
                                        FROM transactions
                                        WHERE date=? AND type=? AND amount=?
                                          AND COALESCE(description,'')=?
                                        """,
                                        (
                                            data, tipo, abs(valor), descricao
                                        )
                                    )

                                    if int(existente.iloc[0]["total"]) > 0:
                                        continue

                                executar(
                                    """
                                    INSERT INTO transactions
                                    (date,type,category,description,account,amount)
                                    VALUES (?,?,?,?,?,?)
                                    """,
                                    (
                                        data,
                                        tipo,
                                        categoria,
                                        descricao,
                                        conta,
                                        abs(valor)
                                    )
                                )

                                quantidade += 1

                            except Exception:
                                erros += 1

                        st.success(
                            f"{quantidade} lançamento(s) importado(s)."
                        )

                        if erros:
                            st.warning(
                                f"{erros} linha(s) não puderam ser importadas."
                            )

                        if ignorar_duplicados:
                            st.caption(
                                "Duplicados foram ignorados automaticamente "
                                "conforme a opção selecionada."
                            )

                        st.rerun()

        except Exception as erro:

            st.error(
                f"Não foi possível ler o arquivo: {erro}"
            )


# =====================================================
# RODAPÉ
# =====================================================

st.divider()

st.caption(
    "ORION • Organização financeira familiar. "
    "Confira os lançamentos importados e mantenha cópias de segurança."
)
