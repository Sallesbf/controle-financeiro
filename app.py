
import os
import sqlite3
import io
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

# =====================================================
# NEXO - CONTROLE FINANCEIRO FAMILIAR
# =====================================================

st.set_page_config(
    page_title="NEXO | Finanças da Família",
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

:root {
    --bg: #0b1120;
    --panel: #111b2e;
    --line: #25344d;
    --text: #edf3fb;
    --muted: #91a0b8;
    --green: #20c997;
    --red: #ff6b78;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: var(--bg);
    color: var(--text);
}

[data-testid="stHeader"] {
    background: rgba(11,17,32,.92);
}

[data-testid="stSidebar"] {
    background: #0e1728;
    border-right: 1px solid var(--line);
}

[data-testid="stSidebar"] * {
    color: var(--text);
}

.block-container {
    padding-top: 1.7rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif !important;
    color: var(--text);
    letter-spacing: -.5px;
}

h1 {
    font-size: 2rem !important;
    font-weight: 800 !important;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg,#14223a,#101a2c);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 16px 18px;
}

div[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
}

div[data-testid="stMetricValue"] {
    color: var(--text) !important;
    font-family: 'Manrope';
}

.stButton > button,
.stDownloadButton > button {
    border-radius: 10px;
    border: 1px solid #2c405e;
    background: #172740;
    color: #edf3fb;
    font-weight: 650;
    min-height: 2.55rem;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    border-color: var(--green);
    color: var(--green);
}

.stButton > button[kind="primary"] {
    background: var(--green);
    color: #071711;
    border: 0;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stSelectbox div[data-baseweb="select"],
.stTextArea textarea {
    background: #101b2e !important;
    color: var(--text) !important;
    border-color: #2a3a54 !important;
    border-radius: 9px !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 12px;
    overflow: hidden;
}

hr {
    border-color: var(--line);
}

.nexo-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 6px 0 20px;
}

.nexo-mark {
    width: 38px;
    height: 38px;
    border-radius: 12px;
    background: linear-gradient(135deg,#20c997,#75e2bd);
    color: #062016;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 23px;
    font-weight: 900;
}

.nexo-name {
    font-family: 'Manrope';
    font-weight: 800;
    font-size: 22px;
    letter-spacing: 1.5px;
    color: #f4f8ff;
}

.nexo-sub, .kicker {
    color: #91a0b8;
    font-size: 11px;
    letter-spacing: 1.3px;
    text-transform: uppercase;
}

.hero {
    background:
        radial-gradient(circle at 85% 10%,rgba(32,201,151,.18),transparent 30%),
        linear-gradient(135deg,#172942,#101a2c);
    border: 1px solid #2a4059;
    border-radius: 20px;
    padding: 24px 26px;
}

.hero-label {
    color: #a9b8cc;
    font-size: 11px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    font-weight: 700;
}

.hero-value {
    color: #f5f8ff;
    font-family: 'Manrope';
    font-size: 35px;
    font-weight: 800;
    letter-spacing: -1px;
    margin: 6px 0;
}

.hero-foot {
    color: #20c997;
    font-size: 13px;
    font-weight: 650;
}

.panel {
    background: #111b2e;
    border: 1px solid #25344d;
    border-radius: 16px;
    padding: 18px 20px;
}

div[data-testid="stTabs"] button {
    color: #9eacc0;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #20c997;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# BANCO DE DADOS
# =====================================================

def conectar():
    banco = sqlite3.connect(DB_PATH, check_same_thread=False)
    banco.row_factory = sqlite3.Row
    return banco


def iniciar_banco():
    with conectar() as banco:

        banco.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            account TEXT,
            amount REAL NOT NULL
        )
        """)

        banco.execute("""
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            due_date TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT,
            amount REAL NOT NULL,
            status TEXT DEFAULT 'Pendente',
            paid_date TEXT,
            notes TEXT
        )
        """)

        banco.execute("""
        CREATE TABLE IF NOT EXISTS investments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            name TEXT NOT NULL,
            kind TEXT,
            institution TEXT,
            amount REAL NOT NULL,
            notes TEXT
        )
        """)

        banco.commit()


def consultar(sql):
    with conectar() as banco:
        return pd.read_sql_query(sql, banco)


def executar(sql, parametros=()):
    with conectar() as banco:
        cursor = banco.execute(sql, parametros)
        banco.commit()
        return cursor.lastrowid


iniciar_banco()


# =====================================================
# FUNÇÕES AUXILIARES
# =====================================================

def dinheiro(valor):
    valor = float(valor or 0)
    return (
        "R$ " + f"{valor:,.2f}"
    ).replace(",", "X").replace(".", ",").replace("X", ".")


def configurar_grafico(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="DM Sans",
            color="#dce6f3"
        ),
        margin=dict(l=10, r=10, t=25, b=10),
        legend=dict(
            orientation="h",
            y=1.12,
            x=0
        ),
        xaxis=dict(showgrid=False),
        yaxis=dict(
            gridcolor="#26364e",
            tickprefix="R$ "
        )
    )
    return fig


def vazio(mensagem):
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
    <div class="nexo-brand">
        <div class="nexo-mark">◈</div>
        <div>
            <div class="nexo-name">NEXO</div>
            <div class="nexo-sub">FINANÇAS EM FAMÍLIA</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    pagina = st.radio(
        "MENU PRINCIPAL",
        [
            "Visão geral",
            "Movimentações",
            "Contas a pagar",
            "Investimentos",
            "Relatórios",
            "Importar dados"
        ]
    )

    st.divider()

    demonstracao = st.toggle(
        "Visualizar dados demonstrativos",
        value=True,
        help="Exemplos fictícios para visualizar o sistema. Não são gravados."
    )

    st.caption("Uma visão financeira compartilhada.")
    st.caption("NEXO • Versão 2.0")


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
        "Traga seus extratos e planilhas para o NEXO."
    )
}

st.markdown(
    f"""
    <div class="kicker">NEXO / FINANÇAS FAMILIARES</div>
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
# VISÃO GERAL
# =====================================================

if pagina == "Visão geral":

    hoje = date.today()
    inicio_mes = hoje.replace(day=1).isoformat()

    if not movimentos_tela.empty:

        movimentos_tela["date"] = pd.to_datetime(
            movimentos_tela["date"],
            errors="coerce"
        )

        mes = movimentos_tela[
            movimentos_tela["date"] >= pd.Timestamp(inicio_mes)
        ]

        receitas = mes.loc[
            mes.type == "Receita", "amount"
        ].sum()

        despesas = mes.loc[
            mes.type == "Despesa", "amount"
        ].sum()

        saldo = (
            movimentos_tela.loc[
                movimentos_tela.type == "Receita", "amount"
            ].sum()
            -
            movimentos_tela.loc[
                movimentos_tela.type == "Despesa", "amount"
            ].sum()
        )

    else:
        receitas = despesas = saldo = 0

    total_investido = (
        investimentos_tela.amount.sum()
        if not investimentos_tela.empty else 0
    )

    pendente = (
        contas_tela.loc[
            contas_tela.status == "Pendente", "amount"
        ].sum()
        if not contas_tela.empty else 0
    )

    vencido = 0

    if not contas_tela.empty:
        datas = pd.to_datetime(
            contas_tela.due_date,
            errors="coerce"
        )

        vencido = contas_tela[
            (contas_tela.status == "Pendente")
            & (datas.dt.date < hoje)
        ]["amount"].sum()

    col1, col2 = st.columns([1.55, 1])

    with col1:

        st.markdown(
            f"""
            <div class="hero">
                <div class="hero-label">
                    Patrimônio acompanhado
                </div>
                <div class="hero-value">
                    {dinheiro(saldo + total_investido)}
                </div>
                <div class="hero-foot">
                    Visão consolidada da família
                </div>
                <div style="color:#91a0b8;font-size:12px;margin-top:14px">
                    Saldo acumulado estimado + investimentos cadastrados
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            '<div class="panel">',
            unsafe_allow_html=True
        )

        st.markdown("**Resumo do mês**")
        st.metric("Receitas", dinheiro(receitas))
        st.metric("Despesas", dinheiro(despesas))

        st.markdown("</div>", unsafe_allow_html=True)

    a, b, c, d = st.columns(4)

    a.metric("Saldo acumulado", dinheiro(saldo))
    b.metric("Investimentos", dinheiro(total_investido))
    c.metric("Contas pendentes", dinheiro(pendente))
    d.metric(
        "Contas vencidas",
        dinheiro(vencido),
        delta="Atenção" if vencido else "Em dia",
        delta_color="inverse" if vencido else "normal"
    )

    esquerda, direita = st.columns([1.4, 1])

    with esquerda:

        st.markdown("### Fluxo financeiro")

        if not movimentos_tela.empty:

            dados = movimentos_tela.copy()
            dados["date"] = pd.to_datetime(
                dados["date"],
                errors="coerce"
            )
            dados = dados.dropna(subset=["date"])
            dados["Mês"] = dados.date.dt.to_period("M").astype(str)

            mensal = dados.groupby(
                ["Mês", "type"],
                as_index=False
            )["amount"].sum()

            fig = px.bar(
                mensal,
                x="Mês",
                y="amount",
                color="type",
                barmode="group",
                color_discrete_map={
                    "Receita": "#20c997",
                    "Despesa": "#ff6b78"
                }
            )

            fig.update_layout(
                xaxis_title="",
                yaxis_title="",
                legend_title=""
            )

            st.plotly_chart(
                configurar_grafico(fig),
                use_container_width=True
            )

        else:
            vazio()

    with direita:

        st.markdown("### Despesas por categoria")

        despesas_df = movimentos_tela[
            movimentos_tela.type == "Despesa"
        ] if not movimentos_tela.empty else pd.DataFrame()

        if not despesas_df.empty:

            categorias = despesas_df.groupby(
                "category",
                as_index=False
            )["amount"].sum()

            fig = px.pie(
                categorias,
                names="category",
                values="amount",
                hole=.68,
                color_discrete_sequence=[
                    "#20c997", "#6ea8fe", "#f5c46a",
                    "#ff6b78", "#9b8afb", "#4dd0e1"
                ]
            )

            fig.update_layout(
                margin=dict(l=0, r=0, t=10, b=0),
                legend_title=""
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:
            vazio()

    st.markdown("### Atividade recente")

    if not movimentos_tela.empty:

        recentes = movimentos_tela.copy()

        recentes["Data"] = pd.to_datetime(
            recentes.date,
            errors="coerce"
        ).dt.strftime("%d/%m/%Y")

        recentes["Valor"] = recentes.apply(
            lambda x: (
                "+" if x.type == "Receita" else "−"
            ) + dinheiro(x.amount),
            axis=1
        )

        st.dataframe(
            recentes[
                ["Data", "description", "category", "type", "Valor"]
            ].head(8).rename(
                columns={
                    "description": "Descrição",
                    "category": "Categoria",
                    "type": "Tipo"
                }
            ),
            use_container_width=True,
            hide_index=True
        )

    else:
        vazio("Ainda não há movimentações cadastradas.")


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
                [
                    "Moradia", "Alimentação", "Transporte",
                    "Saúde", "Educação", "Lazer",
                    "Salário", "Renda extra", "Outros"
                ]
            )

            conta = y.selectbox(
                "Conta / meio",
                [
                    "Conta principal",
                    "Conta conjunta",
                    "Cartão de crédito",
                    "Dinheiro",
                    "Outro"
                ]
            )

            descricao = st.text_input(
                "Descrição",
                placeholder="Ex.: supermercado, salário, energia..."
            )

            salvar = st.form_submit_button(
                "Salvar lançamento",
                type="primary",
                use_container_width=True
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
                use_container_width=True,
                hide_index=True
            )

            with st.expander("Excluir lançamento"):

                identificador = st.number_input(
                    "ID do lançamento",
                    min_value=1,
                    step=1
                )

                if st.button("Excluir lançamento"):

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
                [
                    "Casa", "Serviços", "Cartão",
                    "Educação", "Saúde", "Impostos", "Outros"
                ]
            )

            observacoes = st.text_input("Observações (opcional)")

            salvar = st.form_submit_button(
                "Cadastrar conta",
                type="primary",
                use_container_width=True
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

            tabela["Situação"] = tabela.apply(
                lambda r: (
                    "Vencida"
                    if r.status == "Pendente"
                    and pd.notna(pd.to_datetime(r.due_date, errors="coerce"))
                    and pd.to_datetime(r.due_date).date() < date.today()
                    else r.status
                ),
                axis=1
            )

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
                use_container_width=True,
                hide_index=True
            )

            st.markdown("#### Atualizar situação")

            with st.form("atualizar_conta"):

                identificador = st.number_input(
                    "ID da conta",
                    min_value=1,
                    step=1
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

            with st.expander("Excluir conta"):

                identificador = st.number_input(
                    "ID para exclusão",
                    min_value=1,
                    step=1,
                    key="excluir_conta"
                )

                if st.button("Excluir conta"):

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
                [
                    "Renda fixa", "CDB", "Tesouro Direto",
                    "Ações", "ETF", "Fundo imobiliário",
                    "Fundos", "Criptoativos", "Outro"
                ]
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
                use_container_width=True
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
                    "#20c997", "#6ea8fe", "#f5c46a",
                    "#ff6b78", "#9b8afb"
                ]
            )

            st.plotly_chart(
                configurar_grafico(fig),
                use_container_width=True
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
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "O valor cadastrado representa o valor informado no aporte. "
                "Atualize-o periodicamente para acompanhar o valor de mercado."
            )

            with st.expander("Excluir investimento"):

                identificador = st.number_input(
                    "ID do investimento",
                    min_value=1,
                    step=1
                )

                if st.button("Excluir investimento"):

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

    if not movimentos.empty:

        dados = movimentos.copy()

        dados["date"] = pd.to_datetime(
            dados.date,
            errors="coerce"
        )

        data_minima = dados.date.min().date()
        data_maxima = dados.date.max().date()

        x, y = st.columns(2)

        inicio = x.date_input("De", data_minima)
        fim = y.date_input("Até", data_maxima)

        filtrado = dados[
            (dados.date.dt.date >= inicio)
            & (dados.date.dt.date <= fim)
        ]

        receitas = filtrado.loc[
            filtrado.type == "Receita", "amount"
        ].sum()

        despesas = filtrado.loc[
            filtrado.type == "Despesa", "amount"
        ].sum()

        a, b, c = st.columns(3)

        a.metric("Receitas", dinheiro(receitas))
        b.metric("Despesas", dinheiro(despesas))
        c.metric("Resultado", dinheiro(receitas - despesas))

        if not filtrado.empty:

            categorias = filtrado[
                filtrado.type == "Despesa"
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
                    use_container_width=True
                )

            st.download_button(
                "Baixar relatório CSV",
                filtrado.to_csv(index=False).encode("utf-8-sig"),
                "relatorio_nexo.csv",
                "text/csv"
            )

        else:
            vazio("Não existem movimentações neste intervalo.")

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
                use_container_width=True,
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
                    [
                        "Outros", "Moradia", "Alimentação",
                        "Transporte", "Saúde", "Educação",
                        "Lazer", "Salário", "Renda extra"
                    ]
                )

                conta = st.selectbox(
                    "Conta / meio",
                    [
                        "Conta principal",
                        "Conta conjunta",
                        "Cartão de crédito",
                        "Dinheiro",
                        "Outro"
                    ]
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

                            data = pd.to_datetime(
                                linha[coluna_data],
                                dayfirst=True,
                                errors="raise"
                            ).date().isoformat()

                            valor_original = linha[coluna_valor]

                            if isinstance(valor_original, str):

                                valor = float(
                                    valor_original
                                    .replace("R$", "")
                                    .replace(".", "")
                                    .replace(",", ".")
                                    .strip()
                                )

                            else:

                                valor = float(valor_original)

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

                    st.warning(
                        "A importação não detecta duplicidades automaticamente. "
                        "Confira o arquivo para evitar registros repetidos."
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
    "NEXO • Organização financeira familiar. "
    "Confira os lançamentos importados e mantenha cópias de segurança."
)
