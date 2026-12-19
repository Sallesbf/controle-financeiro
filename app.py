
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
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');
:root{--bg:#07111f;--panel:#101d2d;--panel2:#142438;--line:rgba(128,165,190,.17);--text:#edf7f6;--muted:#8ca3b5;--green:#20e0a0;--green2:#00b982;--red:#ff657d;--cyan:#50d9e8;--shadow:0 18px 55px rgba(0,0,0,.28)}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:radial-gradient(ellipse at 78% 0%,rgba(0,190,150,.12),transparent 32%),radial-gradient(ellipse at 5% 35%,rgba(35,105,170,.12),transparent 34%),var(--bg);color:var(--text)}
[data-testid="stHeader"]{background:rgba(7,17,31,.82);backdrop-filter:blur(16px)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0c1929,#091321);border-right:1px solid var(--line)}
[data-testid="stSidebar"] *{color:var(--text)}
.block-container{padding-top:1.7rem;padding-bottom:3rem;max-width:1540px}
h1,h2,h3{font-family:'Manrope',sans-serif!important;color:var(--text)!important;letter-spacing:-.6px}
h1{font-size:2.15rem!important;font-weight:800!important}
h2,h3{font-weight:750!important}
p, label, .stMarkdown, [data-testid="stCaptionContainer"]{color:inherit}
div[data-testid="stMetric"]{background:linear-gradient(145deg,rgba(22,43,62,.96),rgba(13,29,45,.96));border:1px solid var(--line);border-radius:20px;padding:18px 20px;box-shadow:var(--shadow);transition:transform .25s ease,border-color .25s ease}
div[data-testid="stMetric"]:hover{transform:translateY(-4px);border-color:rgba(32,224,160,.5)}
div[data-testid="stMetricLabel"]{color:var(--muted)!important}
div[data-testid="stMetricValue"]{color:#f2fffc!important;font-family:'Manrope';font-weight:800}
div[data-testid="stMetricDelta"]{font-weight:700}
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button{border-radius:12px;border:1px solid rgba(116,166,185,.25);background:linear-gradient(135deg,#152b40,#102235);color:#eaf8f5;font-weight:750;min-height:2.7rem;transition:all .22s ease;box-shadow:0 5px 18px rgba(0,0,0,.15)}
.stButton>button:hover,.stDownloadButton>button:hover,.stFormSubmitButton>button:hover{border-color:var(--green);color:var(--green);transform:translateY(-2px);box-shadow:0 8px 24px rgba(0,210,150,.13)}
.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"]{background:linear-gradient(120deg,#00a979,#20dfa0);color:#031a17;border:0}
.stTextInput input,.stNumberInput input,.stDateInput input,.stSelectbox div[data-baseweb="select"],.stMultiSelect div[data-baseweb="select"],.stTextArea textarea{background:#0d1b2b!important;color:#edf7f6!important;border:1px solid rgba(128,165,190,.24)!important;border-radius:11px!important}
[data-baseweb="popover"],[data-baseweb="menu"]{background:#122337!important;color:#edf7f6!important}
[data-testid="stDataFrame"],[data-testid="stTable"]{border:1px solid var(--line);border-radius:15px;overflow:hidden;background:#0e1b2a}
[data-testid="stTabs"] button{color:#91a8b8!important;font-weight:700}
[data-testid="stTabs"] button[aria-selected="true"]{color:var(--green)!important;border-bottom-color:var(--green)!important}
[data-testid="stExpander"]{background:rgba(16,31,48,.82);border:1px solid var(--line);border-radius:15px}
[data-testid="stAlert"]{background:rgba(18,43,58,.92);border:1px solid var(--line);border-radius:14px;color:var(--text)}
[data-testid="stRadio"] label,[data-testid="stCheckbox"] label{font-weight:650;color:var(--text)}
[data-testid="stFileUploader"]{background:rgba(16,31,48,.7);border:1px dashed rgba(32,224,160,.35);border-radius:16px;padding:12px}
hr{border-color:var(--line)}
.orion-brand{display:flex;align-items:center;gap:12px;padding:8px 0 24px}
.orion-mark{width:46px;height:46px;border-radius:15px;background:radial-gradient(circle at 30% 20%,#6effd0,#00a879 55%,#075d69);color:#031b18;display:flex;align-items:center;justify-content:center;font-size:29px;font-weight:900;box-shadow:0 0 26px rgba(32,224,160,.35);animation:orionPulse 3.4s ease-in-out infinite}
.orion-name{font-family:'Manrope';font-weight:800;font-size:23px;letter-spacing:2.5px;color:#f0fffb}
.orion-sub,.kicker{color:#7e9bad;font-size:10px;letter-spacing:1.5px;text-transform:uppercase}
.hero{position:relative;overflow:hidden;background:radial-gradient(circle at 84% 15%,rgba(32,224,160,.2),transparent 28%),linear-gradient(120deg,#142b40,#0b1b2b 72%);border:1px solid rgba(32,224,160,.25);border-radius:24px;padding:27px 30px;box-shadow:0 20px 65px rgba(0,0,0,.3);animation:riseIn .7s ease both}
.hero:after{content:'$';position:absolute;right:7%;top:-48px;font-family:'Manrope';font-size:190px;font-weight:800;color:rgba(64,255,190,.055);line-height:1;animation:dollarFloat 6s ease-in-out infinite;pointer-events:none}
.hero-label{color:#9bb4c2;font-size:11px;letter-spacing:1.7px;text-transform:uppercase;font-weight:750}
.hero-value{position:relative;z-index:1;color:#f1fffb;font-family:'Manrope';font-size:clamp(30px,3vw,43px);font-weight:800;letter-spacing:-1.5px;margin:7px 0;text-shadow:0 0 24px rgba(32,224,160,.13)}
.hero-foot{color:var(--green);font-size:13px;font-weight:750}
.panel{background:linear-gradient(145deg,rgba(20,39,58,.96),rgba(12,27,43,.96));border:1px solid var(--line);border-radius:19px;padding:19px 21px;box-shadow:var(--shadow)}
.kicker{margin-bottom:8px;color:var(--green)!important}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:8px 10px;border-radius:10px;transition:background .2s ease}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:rgba(32,224,160,.09)}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:rgba(32,224,160,.13)}
[data-testid="stPlotlyChart"]{background:linear-gradient(145deg,rgba(17,34,51,.72),rgba(10,24,39,.55));border:1px solid var(--line);border-radius:18px;padding:8px}

.orion-welcome{display:flex;align-items:center;justify-content:space-between;gap:18px;margin:0 0 22px;padding:5px 2px}
.welcome-title{font:800 clamp(26px,3vw,38px) 'Manrope',sans-serif;letter-spacing:-1.2px;color:#f2fffb}
.welcome-dollar{display:inline-block;color:#20e0a0;text-shadow:0 0 22px rgba(32,224,160,.7);animation:orionPulse 3s ease-in-out infinite}
.welcome-copy{color:#8ca3b5;font-size:14px;margin-top:3px}
.welcome-date,.hero-chip{font-size:11px;letter-spacing:1px;color:#a9c6cf;background:rgba(80,217,232,.08);border:1px solid rgba(80,217,232,.18);border-radius:999px;padding:9px 13px;white-space:nowrap}
.hero-premium{padding:25px 28px;background:radial-gradient(ellipse at 88% 18%,rgba(32,224,160,.24),transparent 34%),linear-gradient(120deg,#17364a,#0b1c2d 75%);border-color:rgba(32,224,160,.32)}
.hero-topline{display:flex;align-items:center;justify-content:space-between;gap:12px}
.hero-note{position:relative;z-index:1;color:#8199a9;font-size:11px;max-width:850px;margin-top:12px;line-height:1.5}
.orion-metric{height:100%;min-height:118px;border-radius:19px;padding:17px 18px;background:linear-gradient(145deg,rgba(22,43,62,.97),rgba(11,27,43,.97));border:1px solid var(--line);box-shadow:var(--shadow);transition:transform .2s,border-color .2s}
.orion-metric:hover{transform:translateY(-3px);border-color:rgba(32,224,160,.42)}
.metric-head{display:flex;align-items:center;gap:9px;color:#8fa9b8;font-size:12px}.metric-head span{font-size:19px;color:#20e0a0}
.metric-value{font:800 clamp(17px,1.6vw,23px) 'Manrope',sans-serif;color:#f1fffb;margin-top:13px;overflow-wrap:anywhere}
.metric-foot{font-size:10px;color:#71899a;margin-top:5px}
.metric-expense .metric-head span,.metric-expense .metric-value{color:#ff7188}.metric-invest .metric-head span,.metric-invest .metric-value{color:#50d9e8}.metric-negative .metric-head span,.metric-negative .metric-value{color:#ff7188}.metric-income .metric-head span,.metric-income .metric-value,.metric-positive .metric-head span,.metric-positive .metric-value{color:#20e0a0}
.goal-card{display:flex;align-items:center;gap:18px;padding:18px;border:1px solid var(--line);border-radius:18px;background:linear-gradient(145deg,#142c40,#0c1d2e)}
.goal-ring{--progress:0%;width:104px;height:104px;flex:0 0 104px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(#20e0a0 var(--progress),rgba(105,140,160,.17) 0);box-shadow:0 0 25px rgba(32,224,160,.14)}
.goal-ring-inner{width:80px;height:80px;border-radius:50%;display:grid;place-items:center;background:#102438;color:#eafff8;font:800 22px 'Manrope'}
.goal-values{display:flex;flex-direction:column;gap:5px;min-width:0}.goal-values small{font-size:9px;letter-spacing:1px;color:#82a0b0}.goal-values strong{font:800 21px 'Manrope';color:#f1fffb}.goal-values span{font-size:12px;color:#8ca3b5}
.goal-track,.card-track,.category-track{height:7px;border-radius:99px;background:rgba(130,160,180,.16);overflow:hidden;margin-top:13px}.goal-track span,.card-track span,.category-track span{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#00a879,#55f0bc);box-shadow:0 0 12px rgba(32,224,160,.3)}
.card-line{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:14px 16px;margin:8px 0;border:1px solid var(--line);border-radius:15px;background:linear-gradient(145deg,#142b40,#0d1e30)}.card-line>div{flex:1;min-width:0}.card-line b{display:block;color:#eaf8f5}.card-line small{display:block;color:#8ca3b5;font-size:11px;margin-top:4px}.card-line>strong{color:#20e0a0;white-space:nowrap;font-size:14px}.card-track{margin-top:9px;height:5px}
.category-card{padding:15px;border-radius:16px;background:linear-gradient(145deg,#142b40,#0c1c2c);border:1px solid var(--line);min-height:142px;margin-bottom:10px}.category-icon{color:#20e0a0;font-size:18px;margin-bottom:8px}.category-card b,.category-card strong{display:block;color:#edf7f6}.category-card strong{font-size:16px;margin-top:8px}.category-card small{font-size:10px;color:#8ca3b5}
.transaction-row{display:flex;align-items:center;gap:13px;padding:12px 15px;margin:7px 0;border-radius:14px;border:1px solid var(--line);background:linear-gradient(145deg,rgba(20,39,58,.96),rgba(12,27,43,.96));box-shadow:var(--shadow)}.transaction-icon{width:36px;height:36px;flex:0 0 36px;border-radius:11px;display:grid;place-items:center;font-size:19px;font-weight:800}.transaction-icon.income{color:#20e0a0;background:rgba(32,224,160,.12)}.transaction-icon.expense{color:#ff7188;background:rgba(255,101,125,.12)}.transaction-info{flex:1;min-width:0}.transaction-info b{display:block;color:#edf7f6;font-size:13px}.transaction-info small{display:block;color:#8ca3b5;font-size:11px;margin-top:3px}.transaction-row>strong{font-size:13px;white-space:nowrap}
.section-inline{display:flex;justify-content:space-between;align-items:center;gap:12px;margin:18px 0 7px;padding:15px 17px;border-radius:15px;background:linear-gradient(145deg,#142b40,#0c1c2c);border:1px solid var(--line)}.section-inline b{color:#edf7f6}.section-inline span{color:#20e0a0;font-weight:750;font-size:13px}
@media(max-width:700px){.orion-welcome{align-items:flex-start;flex-direction:column}.welcome-date{align-self:flex-start}.hero-premium{padding:20px}.hero-value{font-size:30px}.transaction-row{gap:9px;padding:10px}.transaction-row>strong{font-size:11px}.goal-ring{width:84px;height:84px;flex-basis:84px}.goal-ring-inner{width:66px;height:66px;font-size:18px}.card-line{align-items:flex-start;flex-direction:column}}

@keyframes orionPulse{0%,100%{box-shadow:0 0 18px rgba(32,224,160,.25)}50%{box-shadow:0 0 34px rgba(32,224,160,.55)}}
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

        # Estruturas complementares opcionais. Não alteram nem removem dados existentes.
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS orion_settings (
            setting_key TEXT PRIMARY KEY,
            setting_value TEXT
        )
        """)
        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS credit_cards (
            id {id_col},
            name TEXT NOT NULL,
            card_limit REAL NOT NULL DEFAULT 0,
            used_amount REAL NOT NULL DEFAULT 0,
            notes TEXT
        )
        """)

        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS card_invoice_payments (
            id {id_col},
            card_name TEXT NOT NULL,
            invoice_month TEXT NOT NULL,
            amount REAL NOT NULL,
            paid_at TEXT NOT NULL,
            UNIQUE(card_name, invoice_month)
        )
        """)
        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS card_installments (
            id {id_col},
            plan_id INTEGER NOT NULL,
            card_name TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            due_date TEXT NOT NULL,
            installment_number INTEGER NOT NULL,
            installment_total INTEGER NOT NULL,
            responsible TEXT,
            status TEXT DEFAULT 'Pendente',
            transaction_id INTEGER
        )
        """)
        _garantir_colunas(cursor, "transactions", {
            "description": "TEXT",
            "account": "TEXT",
            "payment_method": "TEXT",
            "card_name": "TEXT",
            "responsible": "TEXT",
            "entry_mode": "TEXT DEFAULT 'individual'"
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


def configurar_grafico(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="DM Sans",
            color="#d6e7e8"
        ),
        margin=dict(l=10, r=10, t=25, b=10),
        legend=dict(
            font=dict(color="#c4d8dc"),
            orientation="h",
            y=1.12,
            x=0
        ),
        xaxis=dict(showgrid=False),
        yaxis=dict(
            gridcolor="rgba(140,175,190,.16)",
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

    pagina_menu = st.radio(
        "NAVEGAÇÃO PRINCIPAL",
        [
            "⌂  Visão geral",
            "⇄  Movimentações",
            "▣  Contas a pagar",
            "◈  Investimentos",
            "▤  Relatórios",
            "⇧  Importar dados"
        ],
        label_visibility="visible"
    )
    pagina = st.session_state.pop("orion_nav_target", pagina_menu.split("  ", 1)[1])

    st.divider()

    demonstracao = st.toggle(
        "Visualizar dados demonstrativos",
        value=False,
        help="Exemplos fictícios para visualizar o sistema. Não são gravados."
    )

    st.caption("Uma visão financeira compartilhada.")
    st.caption("ORION • Gestão Financeira Inteligente")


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

st.markdown(
    f"""
    <div class="kicker">ORION / FINANÇAS FAMILIARES</div>
    <h1>{titulos[pagina][0]}</h1>
    <p style="color:#91a0b8;margin-top:-8px">
    {titulos[pagina][1]}
    </p>
    """,
    unsafe_allow_html=True
)

if demonstracao:
    st.info(
        "Modo demonstração ativo: exemplos fictícios. "
        "Desative na barra lateral para visualizar apenas seus registros."
    )


# =====================================================
# VISÃO GERAL — DASHBOARD ORION
# =====================================================

if pagina == "Visão geral":
    hoje = date.today()
    base = movimentos_tela.copy()
    inv_base = investimentos_tela.copy()
    bills_base = contas_tela.copy()

    if not base.empty:
        base["date"] = pd.to_datetime(base["date"], errors="coerce")
        base["amount"] = pd.to_numeric(base["amount"], errors="coerce").fillna(0)
        base = base.dropna(subset=["date"])
        data_ini = base["date"].min().date()
        data_fim = base["date"].max().date()
    else:
        data_ini, data_fim = hoje.replace(day=1), hoje

    st.markdown(f"""
    <div class="orion-welcome">
      <div><div class="kicker">ORION / CENTRAL FINANCEIRA</div>
      <div class="welcome-title">Olá, família <span class="welcome-dollar">$</span></div>
      <div class="welcome-copy">Aqui está o panorama financeiro consolidado dos seus registros.</div></div>
      <div class="welcome-date">{hoje.strftime('%d/%m/%Y')}</div>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("#### Personalize seu painel")
        f1, f2 = st.columns([1, 1.5])
        with f1:
            periodo = st.date_input("Período de análise", value=(data_ini, data_fim), key="visao_periodo")
        topicos = ["Patrimônio", "Indicadores", "Evolução patrimonial", "Despesas por categoria", "Meta de economia", "Cartões", "Categorias", "Atividades recentes", "Contas a pagar", "Investimentos"]
        with f2:
            escolhidos = st.multiselect("Blocos visíveis", topicos, default=topicos, key="visao_topicos")

    if isinstance(periodo, (tuple, list)) and len(periodo) == 2:
        inicio_filtro, fim_filtro = periodo
    else:
        inicio_filtro, fim_filtro = data_ini, data_fim
    if inicio_filtro > fim_filtro:
        st.warning("A data inicial precisa ser anterior à data final.")
        st.stop()

    filtrados = base[(base["date"].dt.date >= inicio_filtro) & (base["date"].dt.date <= fim_filtro)].copy() if not base.empty else base.copy()
    receitas = float(filtrados.loc[filtrados["type"] == "Receita", "amount"].sum()) if not filtrados.empty else 0.0
    despesas = float(filtrados.loc[filtrados["type"] == "Despesa", "amount"].sum()) if not filtrados.empty else 0.0
    saldo_periodo = receitas - despesas
    total_investido = float(pd.to_numeric(inv_base.get("amount", pd.Series(dtype=float)), errors="coerce").fillna(0).sum()) if not inv_base.empty else 0.0
    saldo_historico = float(base.loc[base["type"] == "Receita", "amount"].sum() - base.loc[base["type"] == "Despesa", "amount"].sum()) if not base.empty else 0.0
    # Patrimônio líquido não é inferido: a base atual não armazena saldos iniciais/atuais
    # de contas, transferências identificadas nem o conjunto de ativos e passivos.

    if "Patrimônio" in escolhidos:
        st.markdown(f"""
        <div class="hero hero-premium">
          <div class="hero-topline"><span class="hero-label">PATRIMÔNIO REGISTRADO · ESTIMATIVA</span><span class="hero-chip">VISÃO FAMILIAR</span></div>
          <div class="hero-value">Em consolidação</div>
          <div class="hero-foot">Investimentos registrados: {dinheiro(total_investido)} · Resultado líquido histórico: {dinheiro(saldo_historico)}</div>
          <div class="hero-note">O patrimônio líquido familiar não pode ser calculado com segurança apenas com movimentações e aportes: faltam saldos iniciais/atuais das contas, identificação de transferências e demais ativos e passivos. Os indicadores abaixo permanecem separados para evitar dupla contagem.</div>
        </div>
        """, unsafe_allow_html=True)

    if "Indicadores" in escolhidos:
        st.markdown("### Resumo do período")
        c1,c2,c3,c4 = st.columns(4)
        metrics = [
            (c1,"↙","Receitas",dinheiro(receitas),"metric-income"),
            (c2,"↗","Despesas",dinheiro(despesas),"metric-expense"),
            (c3,"◈","Investimentos",dinheiro(total_investido),"metric-invest"),
            (c4,"＝","Saldo do período",dinheiro(saldo_periodo),"metric-positive" if saldo_periodo>=0 else "metric-negative")]
        for col,ico,label,value,cls in metrics:
            col.markdown(f'<div class="orion-metric {cls}"><div class="metric-head"><span>{ico}</span><small>{label}</small></div><div class="metric-value">{value}</div><div class="metric-foot">Período selecionado</div></div>',unsafe_allow_html=True)

    # Evolução acumulada demonstrativa do saldo transacional: sem saldo de abertura.
    if "Evolução patrimonial" in escolhidos:
        st.markdown("### Evolução do patrimônio registrado")
        st.caption("Linha de saldo líquido acumulado das movimentações registradas, sem saldo inicial. Investimentos são exibidos separadamente para evitar dupla contagem de aportes.")
        if not base.empty:
            serie = base.copy().sort_values("date")
            serie["impacto"] = serie.apply(lambda r: float(r["amount"]) if r["type"] == "Receita" else -float(r["amount"]) if r["type"] == "Despesa" else 0.0, axis=1)
            serie["Saldo líquido acumulado"] = serie["impacto"].cumsum()
            serie["Data"] = serie["date"]
            serie = serie[(serie["Data"].dt.date >= inicio_filtro) & (serie["Data"].dt.date <= fim_filtro)]
            if not serie.empty:
                fig = px.area(serie, x="Data", y="Saldo líquido acumulado", markers=True)
                fig.update_traces(line=dict(color="#20e0a0",width=3), fillcolor="rgba(32,224,160,.16)", marker=dict(size=5,color="#70f5c4"), hovertemplate="%{x|%d/%m/%Y}<br>Saldo acumulado: R$ %{y:,.2f}<extra></extra>")
                fig.update_layout(showlegend=False,xaxis_title="",yaxis_title="Saldo registrado (R$)",hovermode="x unified")
                st.plotly_chart(configurar_grafico(fig),width="stretch",config={"displayModeBar":False,"responsive":True})
            else:
                vazio("Não há movimentações dentro do período selecionado.")
        else:
            vazio("Cadastre movimentações para visualizar a evolução registrada.")

    left,right = st.columns([1.15,1])
    if "Despesas por categoria" in escolhidos:
        with left:
            st.markdown("### Despesas por categoria")
            gastos = filtrados[filtrados["type"] == "Despesa"] if not filtrados.empty else pd.DataFrame()
            if not gastos.empty:
                cats = gastos.groupby("category",as_index=False)["amount"].sum().sort_values("amount",ascending=False)
                fig = px.treemap(cats,path=["category"],values="amount",color="amount",color_continuous_scale=[[0,"#145b58"],[.5,"#13a987"],[1,"#70f0c4"]])
                fig.update_traces(texttemplate="<b>%{label}</b><br>R$ %{value:,.2f}<br>%{percentRoot:.1%}",hovertemplate="%{label}<br>Valor: R$ %{value:,.2f}<br>Participação: %{percentRoot:.1%}<extra></extra>",marker=dict(line=dict(color="#0b1a2a",width=3)))
                fig.update_layout(margin=dict(l=4,r=4,t=8,b=4),coloraxis_showscale=False)
                st.plotly_chart(fig,width="stretch",config={"displayModeBar":False,"responsive":True})
            else:
                vazio("Não há despesas no período selecionado.")

    if "Meta de economia" in escolhidos:
        with right:
            st.markdown("### Meta de economia")
            cfg = consultar("SELECT setting_value FROM orion_settings WHERE setting_key=?",("savings_goal",))
            meta_atual = float(cfg.iloc[0]["setting_value"]) if not cfg.empty and cfg.iloc[0]["setting_value"] else 0.0
            acumulado_meta = max(0.0,saldo_historico)
            with st.form("form_meta_economia"):
                nova_meta = st.number_input("Defina sua meta (R$)",min_value=0.0,value=meta_atual,step=500.0,key="goal_input")
                salvar_meta = st.form_submit_button("Salvar meta",type="primary",width="stretch")
                if salvar_meta:
                    existe = consultar("SELECT setting_key FROM orion_settings WHERE setting_key=?",("savings_goal",))
                    if existe.empty:
                        executar("INSERT INTO orion_settings (setting_key,setting_value) VALUES (?,?)",("savings_goal",str(nova_meta)))
                    else:
                        executar("UPDATE orion_settings SET setting_value=? WHERE setting_key=?",(str(nova_meta),"savings_goal"))
                    st.success("Meta atualizada.")
                    st.rerun()
            percentual = min(100.0,(acumulado_meta/meta_atual*100)) if meta_atual>0 else 0.0
            st.markdown(f"""<div class="goal-card"><div class="goal-ring" style="--progress:{percentual:.2f}%"><div class="goal-ring-inner">{percentual:.0f}%</div></div><div class="goal-values"><small>ECONOMIA LÍQUIDA REGISTRADA</small><strong>{dinheiro(acumulado_meta)}</strong><span>Meta: {dinheiro(meta_atual)}</span></div></div><div class="goal-track"><span style="width:{percentual:.2f}%"></span></div>""",unsafe_allow_html=True)
            st.caption("Acumulado calculado pelo saldo líquido histórico de receitas menos despesas. Não representa uma conta poupança separada.")

    if "Cartões" in escolhidos:
        st.markdown("### Cartões e disponibilidade")
        cartoes = consultar("SELECT * FROM credit_cards ORDER BY id DESC")
        with st.expander("＋ Cadastrar cartão / atualizar disponibilidade"):
            with st.form("form_cartao"):
                nome_cartao = st.text_input("Identificação do cartão")
                limite_cartao = st.number_input("Limite total (R$)",min_value=0.0,value=0.0,step=100.0)
                usado_cartao = st.number_input("Valor utilizado (R$)",min_value=0.0,value=0.0,step=100.0)
                nota_cartao = st.text_input("Observações")
                salvar_cartao = st.form_submit_button("Salvar cartão",type="primary")
                if salvar_cartao:
                    if not nome_cartao.strip():
                        st.error("Informe a identificação do cartão.")
                    elif usado_cartao > limite_cartao:
                        st.error("O valor utilizado não pode superar o limite informado.")
                    else:
                        executar("INSERT INTO credit_cards (name,card_limit,used_amount,notes) VALUES (?,?,?,?)",(nome_cartao.strip(),float(limite_cartao),float(usado_cartao),nota_cartao))
                        st.success("Cartão cadastrado.")
                        st.rerun()
        if not cartoes.empty:
            for _,card in cartoes.iterrows():
                limite=float(card["card_limit"] or 0); usado=float(card["used_amount"] or 0); disponivel=max(0,limite-usado); uso=min(100,usado/limite*100) if limite else 0
                st.markdown(f"""<div class="card-line"><div><b>{card['name']}</b><small>Limite {dinheiro(limite)} · Utilizado {dinheiro(usado)}</small><div class="card-track"><span style="width:{uso:.1f}%"></span></div></div><strong>{dinheiro(disponivel)}<small> disponível</small></strong></div>""",unsafe_allow_html=True)
            with st.expander("Remover cartão cadastrado"):
                opcoes={f"{int(r['id'])} · {r['name']}":int(r['id']) for _,r in cartoes.iterrows()}
                escolha=st.selectbox("Cartão",list(opcoes),key="card_delete_select")
                if st.button("Excluir cartão",key="card_delete_btn"):
                    executar("DELETE FROM credit_cards WHERE id=?",(opcoes[escolha],))
                    st.rerun()
        else:
            vazio("Nenhum cartão cadastrado. Cadastre um cartão para acompanhar limite e disponibilidade.")

    if "Categorias" in escolhidos:
        st.markdown("### Categorias de despesas")
        if not filtrados.empty:
            categorias = filtrados[filtrados["type"]=="Despesa"].groupby("category",as_index=False)["amount"].sum().sort_values("amount",ascending=False)
        else:
            categorias = pd.DataFrame()
        if not categorias.empty:
            cols=st.columns(min(4,len(categorias)))
            max_cat=float(categorias["amount"].max()) or 1
            for i,(_,cat) in enumerate(categorias.iterrows()):
                with cols[i%len(cols)]:
                    pct=float(cat["amount"])/despesas*100 if despesas else 0
                    st.markdown(f"""<div class="category-card"><div class="category-icon">◈</div><b>{cat['category']}</b><strong>{dinheiro(cat['amount'])}</strong><div class="category-track"><span style="width:{float(cat['amount'])/max_cat*100:.1f}%"></span></div><small>{pct:.1f}% das despesas</small></div>""",unsafe_allow_html=True)
        else:
            vazio("As categorias aparecerão aqui quando houver despesas registradas.")

    if "Contas a pagar" in escolhidos:
        pendentes_df = bills_base[bills_base["status"].fillna("Pendente")=="Pendente"] if not bills_base.empty else pd.DataFrame()
        total_pendente=float(pendentes_df["amount"].sum()) if not pendentes_df.empty else 0.0
        st.markdown(f'<div class="section-inline"><b>Contas a pagar</b><span>{dinheiro(total_pendente)} pendentes</span></div>',unsafe_allow_html=True)
        if not pendentes_df.empty:
            vencimentos=pd.to_datetime(pendentes_df["due_date"],errors="coerce")
            atrasadas=pendentes_df[vencimentos.dt.date < hoje]
            st.caption(f"{len(atrasadas)} conta(s) vencida(s) · {len(pendentes_df)} pendente(s) no total")
        else:
            st.caption("Nenhuma conta pendente cadastrada.")

    if "Investimentos" in escolhidos:
        st.markdown(f'<div class="section-inline"><b>Carteira de investimentos</b><span>{dinheiro(total_investido)} cadastrados</span></div>',unsafe_allow_html=True)

    if "Atividades recentes" in escolhidos:
        st.markdown("### Movimentações recentes")
        if not filtrados.empty:
            recentes=filtrados.sort_values(["date","id"],ascending=[False,False]).head(10)
            for _,item in recentes.iterrows():
                entrada=item["type"]=="Receita"; cor="#20e0a0" if entrada else "#ff657d"; sinal="+" if entrada else "−"
                data_txt=item["date"].strftime("%d/%m/%Y"); desc=str(item.get("description") or "Movimentação"); cat=str(item.get("category") or "Sem categoria")
                st.markdown(f"""<div class="transaction-row"><div class="transaction-icon {'income' if entrada else 'expense'}">{'↙' if entrada else '↗'}</div><div class="transaction-info"><b>{desc}</b><small>{cat} · {data_txt}</small></div><strong style="color:{cor}">{sinal} {dinheiro(item['amount'])}</strong></div>""",unsafe_allow_html=True)
            if st.button("Ver todas as movimentações →",key="dashboard_all_tx"):
                st.session_state["orion_nav_target"]="Movimentações"
                st.rerun()
        else:
            vazio("Ainda não há movimentações no período selecionado.")


# =====================================================
# MOVIMENTAÇÕES
# =====================================================

elif pagina == "Movimentações":

    mov_total_receitas = float(movimentos.loc[movimentos["type"] == "Receita", "amount"].sum()) if not movimentos.empty else 0.0
    mov_total_despesas = float(movimentos.loc[movimentos["type"] == "Despesa", "amount"].sum()) if not movimentos.empty else 0.0
    mov_saldo = mov_total_receitas - mov_total_despesas
    st.markdown("### Panorama das movimentações")
    mx1, mx2, mx3 = st.columns(3)
    mx1.metric("Receitas registradas", dinheiro(mov_total_receitas))
    mx2.metric("Despesas registradas", dinheiro(mov_total_despesas))
    mx3.metric("Resultado histórico", dinheiro(mov_saldo), delta="Positivo" if mov_saldo >= 0 else "Negativo")

    aba1, aba2, aba3 = st.tabs([
        "＋ Novo lançamento",
        "Histórico",
        "Parcelas e faturas"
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
            x, y = st.columns(2)
            responsavel = x.selectbox("Responsável", ["Titular", "Cônjuge", "Familiar", "Compartilhado"])
            forma_pagamento = y.selectbox("Forma de pagamento", ["Dinheiro", "Débito", "Crédito", "Transferência", "Pix", "Outro"])
            cartao = ""
            if forma_pagamento == "Crédito":
                cartoes_cadastrados = consultar("SELECT name FROM credit_cards ORDER BY name")
                opcoes_cartoes = cartoes_cadastrados["name"].tolist() if not cartoes_cadastrados.empty else []
                cartao = st.text_input("Nome do cartão", placeholder="Ex.: Nubank, Inter...") if not opcoes_cartoes else st.selectbox("Cartão", opcoes_cartoes + ["＋ Cadastrar outro"])
                if cartao == "＋ Cadastrar outro":
                    cartao = st.text_input("Nome do novo cartão", key="novo_cartao_mov")

            salvar = st.form_submit_button(
                "Salvar lançamento",
                type="primary",
                width="stretch"
            )

            if salvar:

                executar(
                    """
                    INSERT INTO transactions
                    (date,type,category,description,account,amount,payment_method,card_name,responsible,entry_mode)
                    VALUES (?,?,?,?,?,?,?,?,?,?)
                    """,
                    (
                        data.isoformat(),
                        tipo,
                        categoria,
                        descricao,
                        (cartao if forma_pagamento == "Crédito" and cartao else conta),
                        float(valor),
                        forma_pagamento,
                        (cartao if forma_pagamento == "Crédito" else ""),
                        responsavel,
                        "individual"
                    )
                )

                if forma_pagamento == "Crédito" and cartao:
                    existente_cartao = consultar("SELECT id FROM credit_cards WHERE lower(name)=lower(?)", (cartao,))
                    if existente_cartao.empty:
                        executar("INSERT INTO credit_cards (name,card_limit,used_amount,notes) VALUES (?,?,?,?)", (cartao, 0, 0, ""))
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


    with aba3:
        st.markdown("#### Cadastrar compra parcelada")
        st.caption("As parcelas ficam programadas. Ao quitar a fatura, o ORION registra cada parcela como despesa uma única vez; o pagamento da fatura não cria outra despesa.")
        with st.form("form_plano_parcelado", clear_on_submit=True):
            c1, c2 = st.columns(2)
            desc_parcela = c1.text_input("Descrição da compra", placeholder="Ex.: celular")
            cartao_parcela = c2.text_input("Cartão", placeholder="Ex.: Nubank")
            c1, c2, c3 = st.columns(3)
            categoria_parcela = c1.selectbox("Categoria da despesa", CATEGORIAS_MOVIMENTO)
            valor_parcela = c2.number_input("Valor de cada parcela (R$)", min_value=0.01, value=100.0, step=10.0)
            qtd_parcelas = c3.number_input("Quantidade de parcelas", min_value=1, max_value=120, value=10, step=1)
            c1, c2 = st.columns(2)
            primeira_data = c1.date_input("Vencimento da 1ª parcela", date.today())
            responsavel_parcela = c2.selectbox("Responsável", ["Titular", "Cônjuge", "Familiar", "Compartilhado"], key="resp_parcela")
            criar_plano = st.form_submit_button("Programar todas as parcelas", type="primary")
            if criar_plano:
                if not desc_parcela.strip() or not cartao_parcela.strip():
                    st.error("Informe a descrição e o cartão.")
                else:
                    plano = executar("INSERT INTO credit_cards (name,card_limit,used_amount,notes) SELECT ?,0,0,'' WHERE NOT EXISTS (SELECT 1 FROM credit_cards WHERE lower(name)=lower(?))", (cartao_parcela.strip(), cartao_parcela.strip()))
                    with conectar() as banco:
                        cur = banco.cursor()
                        cur.execute(_sql("SELECT COALESCE(MAX(plan_id),0)+1 FROM card_installments"))
                        plan_id = int(cur.fetchone()[0])
                        for n in range(int(qtd_parcelas)):
                            mes = primeira_data.month - 1 + n
                            ano = primeira_data.year + mes // 12
                            mes = mes % 12 + 1
                            import calendar
                            dia = min(primeira_data.day, calendar.monthrange(ano, mes)[1])
                            venc = date(ano, mes, dia).isoformat()
                            cur.execute(_sql("INSERT INTO card_installments (plan_id,card_name,description,category,amount,due_date,installment_number,installment_total,responsible,status) VALUES (?,?,?,?,?,?,?,?,?,?)"), (plan_id, cartao_parcela.strip(), desc_parcela.strip(), categoria_parcela, float(valor_parcela), venc, n+1, int(qtd_parcelas), responsavel_parcela, "Pendente"))
                        banco.commit()
                    st.success(f"{int(qtd_parcelas)} parcelas programadas para {cartao_parcela}.")
                    st.rerun()

        st.divider()
        st.markdown("#### Faturas do cartão — quitar sem duplicar despesas")
        cartoes_agenda = consultar("SELECT DISTINCT card_name FROM card_installments WHERE status='Pendente' UNION SELECT DISTINCT card_name FROM transactions WHERE COALESCE(card_name,'')<>'' ORDER BY card_name")
        nomes_cartoes = cartoes_agenda["card_name"].dropna().tolist() if not cartoes_agenda.empty else []
        if nomes_cartoes:
            cartao_fatura = st.selectbox("Cartão da fatura", nomes_cartoes, key="cartao_quitacao")
            pendentes_cartao = consultar("SELECT * FROM card_installments WHERE card_name=? AND status='Pendente' ORDER BY due_date", (cartao_fatura,))
            compras_cartao_todas = consultar("SELECT date FROM transactions WHERE card_name=? AND type='Despesa'", (cartao_fatura,))
            meses = {str(x)[:7] for x in pendentes_cartao["due_date"].tolist()} if not pendentes_cartao.empty else set()
            if not compras_cartao_todas.empty:
                meses.update(str(x)[:7] for x in compras_cartao_todas["date"].tolist() if x)
            if meses:
                mes_fatura = st.selectbox("Mês de referência", sorted(meses), key="mes_fatura")
                itens_fatura = pendentes_cartao[pendentes_cartao["due_date"].astype(str).str.startswith(mes_fatura)] if not pendentes_cartao.empty else pd.DataFrame(columns=["amount","description","category","due_date","installment_number","installment_total","id","responsible"])
                compras_mes = consultar("SELECT date,description,category,amount,entry_mode FROM transactions WHERE card_name=? AND type='Despesa' AND date LIKE ?", (cartao_fatura, f"{mes_fatura}%"))
                compras_individuais = compras_mes[compras_mes["entry_mode"].fillna("individual") != "parcela_cartao"] if not compras_mes.empty else pd.DataFrame()
                total_parcelas = float(itens_fatura["amount"].sum())
                total_compras = float(compras_individuais["amount"].sum()) if not compras_individuais.empty else 0.0
                total_fatura = total_parcelas + total_compras
                st.metric("Total identificado para esta fatura", dinheiro(total_fatura))
                if not itens_fatura.empty:
                    st.caption("Parcelas programadas ainda pendentes")
                    st.dataframe(itens_fatura[["description","category","amount","due_date","installment_number","installment_total"]], hide_index=True, use_container_width=True)
                if not compras_individuais.empty:
                    st.caption("Compras individuais já registradas como despesas (não serão lançadas novamente)")
                    st.dataframe(compras_individuais[["date","description","category","amount"]], hide_index=True, use_container_width=True)
                pagamento_existente = consultar("SELECT id,amount,paid_at FROM card_invoice_payments WHERE card_name=? AND invoice_month=?", (cartao_fatura, mes_fatura))
                if not pagamento_existente.empty:
                    st.success(f"Fatura marcada como paga em {pagamento_existente.iloc[0]['paid_at']}. Valor confirmado: {dinheiro(pagamento_existente.iloc[0]['amount'])}.")
                else:
                    confirma_fatura = st.checkbox("Confirmo que paguei a fatura deste cartão. Compras individuais já estão contabilizadas e só as parcelas pendentes serão lançadas agora.", key=f"confirma_fatura_{cartao_fatura}_{mes_fatura}")
                    if st.button("Confirmar pagamento da fatura", type="primary", disabled=not confirma_fatura):
                        with conectar() as banco:
                            cur = banco.cursor()
                            for _, item in itens_fatura.iterrows():
                                cur.execute(_sql("INSERT INTO transactions (date,type,category,description,account,amount,payment_method,card_name,responsible,entry_mode) VALUES (?,?,?,?,?,?,?,?,?,?)"), (str(item["due_date"]), "Despesa", str(item["category"]), f"{item['description']} — parcela {int(item['installment_number'])}/{int(item['installment_total'])}", cartao_fatura, float(item["amount"]), "Crédito", cartao_fatura, str(item.get("responsible") or ""), "parcela_cartao"))
                                cur.execute(_sql("UPDATE card_installments SET status='Paga' WHERE id=? AND status='Pendente'"), (int(item["id"]),))
                            cur.execute(_sql("INSERT INTO card_invoice_payments (card_name,invoice_month,amount,paid_at) VALUES (?,?,?,?)"), (cartao_fatura, mes_fatura, total_fatura, date.today().isoformat()))
                            banco.commit()
                        st.success("Fatura quitada. Nenhuma segunda despesa foi criada para as compras individuais.")
                        st.rerun()
            else:
                st.info("Não há despesas ou parcelas registradas para este cartão.")
        else:
            st.info("Cadastre uma compra parcelada ou uma movimentação no crédito para começar.")
        agenda = consultar("SELECT * FROM card_installments ORDER BY due_date")
        if not agenda.empty:
            st.markdown("#### Agenda completa de parcelas")
            st.dataframe(agenda[["card_name","description","category","amount","due_date","installment_number","installment_total","status"]], hide_index=True, use_container_width=True)


# =====================================================
# CONTAS A PAGAR
# =====================================================

elif pagina == "Contas a pagar":

    hoje_contas = date.today()
    datas_resumo = pd.to_datetime(contas["due_date"], errors="coerce") if not contas.empty else pd.Series(dtype="datetime64[ns]")
    pendentes_resumo = contas[contas["status"].fillna("Pendente") == "Pendente"] if not contas.empty else pd.DataFrame()
    pagas_resumo = contas[contas["status"] == "Paga"] if not contas.empty else pd.DataFrame()
    vencidas_resumo = pendentes_resumo[pd.to_datetime(pendentes_resumo["due_date"], errors="coerce").dt.date < hoje_contas] if not pendentes_resumo.empty else pd.DataFrame()
    bx1, bx2, bx3, bx4 = st.columns(4)
    bx1.metric("Total pendente", dinheiro(pendentes_resumo["amount"].sum()) if not pendentes_resumo.empty else dinheiro(0))
    bx2.metric("Contas vencidas", str(len(vencidas_resumo)))
    bx3.metric("Próximos vencimentos", str(len(pendentes_resumo) - len(vencidas_resumo)))
    bx4.metric("Contas quitadas", str(len(pagas_resumo)))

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

            fig = px.treemap(
                distribuicao,
                path=["kind"],
                values="amount",
                color="amount",
                color_continuous_scale=[[0, "#145b58"], [0.5, "#13a987"], [1, "#70f0c4"]]
            )
            fig.update_traces(
                texttemplate="<b>%{label}</b><br>R$ %{value:,.2f}",
                hovertemplate="%{label}<br>Valor aplicado: R$ %{value:,.2f}<extra></extra>"
            )
            fig.update_layout(margin=dict(l=4, r=4, t=8, b=4), coloraxis_showscale=False)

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

            if arquivo.name.lower().endswith(".csv"):

                conteudo = arquivo.getvalue()

                try:
                    df = pd.read_csv(io.BytesIO(conteudo))
                except UnicodeDecodeError:
                    df = pd.read_csv(
                        io.BytesIO(conteudo),
                        encoding="latin-1"
                    )

            else:

                df = pd.read_excel(arquivo)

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
