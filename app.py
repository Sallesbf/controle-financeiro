
import os
import sqlite3
from datetime import date, datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# =========================================================
# CONFIGURAÇÃO
# =========================================================

st.set_page_config(
    page_title="NEXO | Gestão Financeira",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = os.getenv("DB_PATH", "financeiro.db")

# Paleta visual
BG = "#0B1120"
PANEL = "#111B2E"
CARD = "#152238"
GREEN = "#19C37D"
RED = "#F06A75"
BLUE = "#6EA8FE"
MUTED = "#91A0B7"
WHITE = "#F4F7FC"


# =========================================================
# ESTILO PROFISSIONAL
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #0B1120;
    --panel: #111B2E;
    --card: #152238;
    --green: #19C37D;
    --text: #F4F7FC;
    --muted: #91A0B7;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: var(--bg);
    color: var(--text);
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #0E1728;
    border-right: 1px solid #22314A;
}

[data-testid="stSidebar"] * {
    color: #E8EEF8;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

h1, h2, h3, h4 {
    color: #F4F7FC !important;
    letter-spacing: -0.5px;
}

p, label, .stMarkdown {
    color: #C5D0E0;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #182740, #111D31);
    border: 1px solid #263752;
    padding: 20px 22px;
    border-radius: 17px;
    min-height: 125px;
}

[data-testid="stMetricLabel"] {
    color: #91A0B7 !important;
    font-size: 13px;
}

[data-testid="stMetricValue"] {
    color: #F4F7FC !important;
    font-size: 27px;
    font-weight: 800;
}

[data-testid="stMetricDelta"] {
    font-size: 12px;
}

div[data-testid="stForm"],
div[data-testid="stDataFrame"],
div[data-testid="stFileUploader"] {
    background: #111B2E;
    border: 1px solid #263752;
    border-radius: 15px;
    padding: 14px;
}

.stButton > button,
.stFormSubmitButton > button {
    background: #19C37D;
    color: #06140E;
    border: none;
    border-radius: 10px;
    font-weight: 800;
    min-height: 42px;
    transition: .2s;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #35D995;
    color: #06140E;
    border: none;
    transform: translateY(-1px);
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stSelectbox div[data-baseweb="select"] {
    background: #17253B;
    color: white;
    border-radius: 9px;
}

hr {
    border-color: #263752;
}

[data-testid="stTabs"] button {
    color: #B8C5D8;
}

[data-testid="stAlert"] {
    border-radius: 12px;
}

.brand {
    font-size: 25px;
    font-weight: 800;
    letter-spacing: 2px;
    color: #F4F7FC;
}

.brand span {
    color: #19C37D;
}

.brand-sub {
    color: #91A0B7;
    font-size: 11px;
    letter-spacing: 2px;
    margin-top: -5px;
}

.page-kicker {
    color: #19C37D;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-bottom: 5px;
}

.page-title {
    font-size: 31px;
    color: #F4F7FC;
    font-weight: 800;
    letter-spacing: -1px;
    margin-bottom: 2px;
}

.page-subtitle {
    color: #91A0B7;
    font-size: 13px;
    margin-bottom: 24px;
}

.section-title {
    font-size: 17px;
    font-weight: 700;
    color: #F4F7FC;
    margin: 12px 0;
}

.small-muted {
    color: #91A0B7;
    font-size: 12px;
}

div[data-testid="stRadio"] label {
    padding: 7px 9px;
    border-radius: 9px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# BANCO DE DADOS
# =========================================================

def conectar():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def iniciar_banco():
    conn = conectar()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS movimentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            descricao TEXT NOT NULL,
            tipo TEXT NOT NULL,
            categoria TEXT,
            valor REAL NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS contas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT NOT NULL,
            vencimento TEXT,
            categoria TEXT,
            valor REAL NOT NULL,
            pago INTEGER DEFAULT 0,
            movimento_id INTEGER
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS investimentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            tipo TEXT,
            valor REAL NOT NULL,
            data TEXT
        )
    """)

    # Compatibilidade com o banco criado pela versão anterior
    cur.execute("PRAGMA table_info(contas)")
    colunas = [c[1] for c in cur.fetchall()]
    if "movimento_id" not in colunas:
        cur.execute("ALTER TABLE contas ADD COLUMN movimento_id INTEGER")

    conn.commit()
    conn.close()


def consultar(sql, params=()):
    conn = conectar()
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df


def executar(sql, params=()):
    conn = conectar()
    cur = conn.cursor()
    cur.execute(sql, params)
    conn.commit()
    novo_id = cur.lastrowid
    conn.close()
    return novo_id


iniciar_banco()


# =========================================================
# FUNÇÕES AUXILIARES
# =========================================================

def moeda(valor):
    valor = float(valor or 0)
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def titulo(secao, nome, descricao):
    st.markdown(
        f"""
        <div class="page-kicker">{secao}</div>
        <div class="page-title">{nome}</div>
        <div class="page-subtitle">{descricao}</div>
        """,
        unsafe_allow_html=True
    )


def carregar_movimentos():
    df = consultar("SELECT * FROM movimentos ORDER BY data DESC, id DESC")
    if not df.empty:
        df["data"] = pd.to_datetime(df["data"], errors="coerce")
        df["valor"] = pd.to_numeric(df["valor"], errors="coerce").fillna(0)
    return df


def carregar_contas():
    return consultar("SELECT * FROM contas ORDER BY vencimento ASC, id DESC")


def carregar_investimentos():
    df = consultar("SELECT * FROM investimentos ORDER BY data DESC, id DESC")
    if not df.empty:
        df["valor"] = pd.to_numeric(df["valor"], errors="coerce").fillna(0)
    return df


def registrar_movimento(data_mov, descricao, tipo, categoria, valor):
    executar(
        """
        INSERT INTO movimentos (data, descricao, tipo, categoria, valor)
        VALUES (?, ?, ?, ?, ?)
        """,
        (str(data_mov), descricao, tipo, categoria, float(valor))
    )


def grafico_layout(fig, altura=310):
    fig.update_layout(
        height=altura,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#C5D0E0", family="DM Sans"),
        margin=dict(l=10, r=10, t=35, b=10),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#263752", zeroline=False)
    return fig


# =========================================================
# MENU LATERAL
# =========================================================

with st.sidebar:
    st.markdown("""
        <div style="padding:12px 5px 25px 5px">
            <div class="brand">NEXO<span>.</span></div>
            <div class="brand-sub">GESTÃO FINANCEIRA FAMILIAR</div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown(
        "<div class='small-muted' style='margin-bottom:8px'>MENU PRINCIPAL</div>",
        unsafe_allow_html=True
    )

    pagina = st.radio(
        "Navegação",
        [
            "Visão geral",
            "Movimentações",
            "Contas a pagar",
            "Investimentos",
            "Relatórios",
            "Importar dados"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown(
        "<div class='small-muted'>CONTA COMPARTILHADA</div>",
        unsafe_allow_html=True
    )
    st.markdown("**Família**")
    st.caption("Finanças unificadas")

    st.divider()
    st.caption("NEXO Financeiro • Versão 2.0")


# =========================================================
# DADOS GERAIS
# =========================================================

mov = carregar_movimentos()
contas = carregar_contas()
invest = carregar_investimentos()

receitas = (
    mov.loc[mov["tipo"] == "Receita", "valor"].sum()
    if not mov.empty else 0
)
despesas = (
    mov.loc[mov["tipo"] == "Despesa", "valor"].sum()
    if not mov.empty else 0
)

saldo = receitas - despesas
total_investido = invest["valor"].sum() if not invest.empty else 0

pendentes_df = contas[contas["pago"] == 0] if not contas.empty else contas
total_pendente = pendentes_df["valor"].sum() if not pendentes_df.empty else 0

patrimonio = saldo + total_investido


# =========================================================
# 1. VISÃO GERAL
# =========================================================

if pagina == "Visão geral":

    titulo(
        "PAINEL EXECUTIVO",
        "Visão geral",
        "Acompanhe a saúde financeira da sua família em um só lugar."
    )

    agora = datetime.now().strftime("%d/%m/%Y")
    st.markdown(
        f"<div class='small-muted'>Atualizado em {agora}</div>",
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "SALDO DISPONÍVEL",
        moeda(saldo),
        help="Receitas menos despesas registradas."
    )
    c2.metric("RECEITAS", moeda(receitas))
    c3.metric("DESPESAS", moeda(despesas))
    c4.metric("PATRIMÔNIO TOTAL", moeda(patrimonio))

    st.markdown("<br>", unsafe_allow_html=True)

    esquerda, direita = st.columns([1.55, 1])

    with esquerda:
        st.markdown("<div class='section-title'>Evolução financeira</div>", unsafe_allow_html=True)

        if not mov.empty:
            mensal = mov.copy()
            mensal["mes"] = mensal["data"].dt.to_period("M").astype(str)
            mensal = mensal.groupby(["mes", "tipo"])["valor"].sum().reset_index()

            fig = px.bar(
                mensal,
                x="mes",
                y="valor",
                color="tipo",
                barmode="group",
                color_discrete_map={
                    "Receita": GREEN,
                    "Despesa": RED
                },
                labels={"mes": "Mês", "valor": "Valor", "tipo": "Movimento"}
            )
            fig = grafico_layout(fig, 330)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Cadastre receitas e despesas para visualizar sua evolução.")

    with direita:
        st.markdown("<div class='section-title'>Distribuição financeira</div>", unsafe_allow_html=True)

        if receitas > 0 or despesas > 0:
            resumo = pd.DataFrame({
                "Tipo": ["Receitas", "Despesas"],
                "Valor": [receitas, despesas]
            })

            fig = px.pie(
                resumo,
                names="Tipo",
                values="Valor",
                hole=0.72,
                color="Tipo",
                color_discrete_map={
                    "Receitas": GREEN,
                    "Despesas": RED
                }
            )
            fig.update_traces(
                textposition="inside",
                textinfo="percent",
                marker=dict(line=dict(color=BG, width=3))
            )
            fig = grafico_layout(fig, 330)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("O gráfico aparecerá quando houver movimentações.")

    st.markdown("<div class='section-title'>Indicadores e compromissos</div>", unsafe_allow_html=True)

    a, b, c = st.columns(3)
    a.metric("Total em investimentos", moeda(total_investido))
    b.metric("Contas pendentes", moeda(total_pendente))
    c.metric("Quantidade de lançamentos", str(len(mov)))

    st.markdown("<div class='section-title'>Movimentações recentes</div>", unsafe_allow_html=True)

    if not mov.empty:
        recentes = mov.head(8).copy()
        recentes["data"] = recentes["data"].dt.strftime("%d/%m/%Y")
        recentes["valor"] = recentes["valor"].apply(moeda)
        recentes = recentes.rename(columns={
            "data": "Data",
            "descricao": "Descrição",
            "tipo": "Tipo",
            "categoria": "Categoria",
            "valor": "Valor"
        })
        st.dataframe(
            recentes[["Data", "Descrição", "Tipo", "Categoria", "Valor"]],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Nenhuma movimentação registrada ainda.")


# =========================================================
# 2. MOVIMENTAÇÕES
# =========================================================

elif pagina == "Movimentações":

    titulo(
        "GESTÃO FINANCEIRA",
        "Movimentações",
        "Registre e acompanhe todas as entradas e saídas da família."
    )

    tab1, tab2 = st.tabs(["＋ Novo lançamento", "Histórico"])

    with tab1:
        with st.form("novo_movimento", clear_on_submit=True):
            col1, col2 = st.columns(2)

            descricao = col1.text_input("Descrição", placeholder="Ex.: Salário, supermercado...")
            tipo = col2.selectbox("Tipo", ["Despesa", "Receita", "Transferência"])

            col3, col4, col5 = st.columns(3)

            categoria = col3.selectbox(
                "Categoria",
                [
                    "Moradia", "Alimentação", "Transporte", "Saúde",
                    "Educação", "Lazer", "Salário", "Freelance",
                    "Contas", "Compras", "Outros"
                ]
            )
            valor = col4.number_input("Valor (R$)", min_value=0.01, step=10.0)
            data_mov = col5.date_input("Data", value=date.today())

            salvar = st.form_submit_button("Salvar lançamento", use_container_width=True)

            if salvar:
                if not descricao.strip():
                    st.error("Informe uma descrição.")
                else:
                    if tipo == "Transferência":
                        st.warning(
                            "Transferências entre contas não alteram o saldo nesta versão. "
                            "Registre entradas e saídas como receitas e despesas."
                        )
                    else:
                        registrar_movimento(
                            data_mov, descricao.strip(), tipo, categoria, valor
                        )
                        st.success("Lançamento salvo com sucesso.")
                        st.rerun()

    with tab2:
        if not mov.empty:
            filtro_tipo = st.selectbox(
                "Filtrar por tipo",
                ["Todos", "Receita", "Despesa"]
            )

            exibicao = mov.copy()
            if filtro_tipo != "Todos":
                exibicao = exibicao[exibicao["tipo"] == filtro_tipo]

            exibicao["data"] = exibicao["data"].dt.strftime("%d/%m/%Y")
            exibicao["valor"] = exibicao["valor"].apply(moeda)

            st.dataframe(
                exibicao[["id", "data", "descricao", "tipo", "categoria", "valor"]]
                .rename(columns={
                    "id": "ID",
                    "data": "Data",
                    "descricao": "Descrição",
                    "tipo": "Tipo",
                    "categoria": "Categoria",
                    "valor": "Valor"
                }),
                use_container_width=True,
                hide_index=True
            )

            st.markdown("**Excluir lançamento**")
            ids = mov["id"].astype(int).tolist()
            id_excluir = st.selectbox("Selecione o ID", ids)

            if st.button("Excluir lançamento selecionado"):
                executar("DELETE FROM movimentos WHERE id = ?", (int(id_excluir),))
                st.success("Lançamento excluído.")
                st.rerun()
        else:
            st.info("Seu histórico ainda está vazio.")


# =========================================================
# 3. CONTAS A PAGAR
# =========================================================

elif pagina == "Contas a pagar":

    titulo(
        "PLANEJAMENTO",
        "Contas a pagar",
        "Organize vencimentos, acompanhe pendências e registre pagamentos."
    )

    with st.expander("＋ Adicionar nova conta", expanded=True):
        with st.form("nova_conta", clear_on_submit=True):
            col1, col2 = st.columns(2)

            descricao = col1.text_input("Nome da conta", placeholder="Ex.: Energia elétrica")
            vencimento = col2.date_input("Vencimento", value=date.today())

            col3, col4 = st.columns(2)
            categoria = col3.selectbox(
                "Categoria",
                ["Moradia", "Água", "Energia", "Internet", "Cartão", "Saúde", "Educação", "Outros"]
            )
            valor = col4.number_input("Valor (R$)", min_value=0.01, step=10.0)

            salvar = st.form_submit_button("Adicionar conta", use_container_width=True)

            if salvar:
                if descricao.strip():
                    executar(
                        """
                        INSERT INTO contas (descricao, vencimento, categoria, valor, pago)
                        VALUES (?, ?, ?, ?, 0)
                        """,
                        (descricao.strip(), str(vencimento), categoria, valor)
                    )
                    st.success("Conta adicionada.")
                    st.rerun()
                else:
                    st.error("Informe o nome da conta.")

    contas = carregar_contas()

    if not contas.empty:
        pend = contas[contas["pago"] == 0]
        pagas = contas[contas["pago"] == 1]

        x1, x2, x3 = st.columns(3)
        x1.metric("Em aberto", moeda(pend["valor"].sum() if not pend.empty else 0))
        x2.metric("Contas pagas", str(len(pagas)))
        x3.metric("Contas pendentes", str(len(pend)))

        st.markdown("<div class='section-title'>Contas cadastradas</div>", unsafe_allow_html=True)

        for _, conta in contas.iterrows():
            venc = str(conta["vencimento"] or "")
            atrasada = False
            try:
                atrasada = int(conta["pago"]) == 0 and date.fromisoformat(venc) < date.today()
            except Exception:
                pass

            with st.container(border=True):
                c1, c2, c3, c4 = st.columns([3, 1.3, 1.4, 1.5])

                c1.markdown(f"**{conta['descricao']}**")
                c1.caption(f"{conta['categoria']} • Vencimento: {venc}")
                c2.markdown(f"**{moeda(conta['valor'])}**")

                if int(conta["pago"]) == 1:
                    c3.success("PAGA")
                elif atrasada:
                    c3.error("ATRASADA")
                else:
                    c3.warning("PENDENTE")

                if int(conta["pago"]) == 0:
                    if c4.button("Marcar paga", key=f"pagar_{conta['id']}"):
                        mov_id = registrar_movimento(
                            date.today(),
                            conta["descricao"],
                            "Despesa",
                            conta["categoria"],
                            conta["valor"]
                        )
                        executar(
                            "UPDATE contas SET pago = 1, movimento_id = ? WHERE id = ?",
                            (mov_id, int(conta["id"]))
                        )
                        st.success("Pagamento registrado.")
                        st.rerun()
                else:
                    if c4.button("Desfazer pagamento", key=f"desfazer_{conta['id']}"):
                        if conta["movimento_id"]:
                            executar(
                                "DELETE FROM movimentos WHERE id = ?",
                                (int(conta["movimento_id"]),)
                            )
                        executar(
                            "UPDATE contas SET pago = 0, movimento_id = NULL WHERE id = ?",
                            (int(conta["id"]),)
                        )
                        st.rerun()

        st.markdown("**Excluir conta**")
        conta_id = st.selectbox(
            "Escolha a conta para excluir",
            contas["id"].astype(int).tolist(),
            key="excluir_conta"
        )
        if st.button("Excluir conta selecionada"):
            executar("DELETE FROM contas WHERE id = ?", (int(conta_id),))
            st.rerun()
    else:
        st.info("Nenhuma conta cadastrada.")


# =========================================================
# 4. INVESTIMENTOS
# =========================================================

elif pagina == "Investimentos":

    titulo(
        "PATRIMÔNIO",
        "Investimentos",
        "Acompanhe os valores registrados na carteira familiar."
    )

    with st.expander("＋ Cadastrar investimento", expanded=True):
        with st.form("novo_investimento", clear_on_submit=True):
            col1, col2 = st.columns(2)
            nome = col1.text_input("Nome do ativo", placeholder="Ex.: CDB Banco X")
            tipo = col2.selectbox(
                "Classe",
                ["Renda fixa", "Tesouro Direto", "Ações", "Fundos imobiliários", "Fundos", "Poupança", "Criptoativos", "Outros"]
            )

            col3, col4 = st.columns(2)
            valor = col3.number_input("Valor atual/investido (R$)", min_value=0.01, step=100.0)
            data_inv = col4.date_input("Data", value=date.today())

            salvar = st.form_submit_button("Adicionar à carteira", use_container_width=True)

            if salvar:
                if nome.strip():
                    executar(
                        """
                        INSERT INTO investimentos (nome, tipo, valor, data)
                        VALUES (?, ?, ?, ?)
                        """,
                        (nome.strip(), tipo, valor, str(data_inv))
                    )
                    st.success("Investimento cadastrado.")
                    st.rerun()
                else:
                    st.error("Informe o nome do investimento.")

    invest = carregar_investimentos()

    if not invest.empty:
        total = invest["valor"].sum()
        st.metric("Total registrado na carteira", moeda(total))

        por_tipo = invest.groupby("tipo")["valor"].sum().reset_index()
        fig = px.pie(
            por_tipo,
            names="tipo",
            values="valor",
            hole=0.65,
            color_discrete_sequence=[GREEN, BLUE, "#A78BFA", "#F5B95F", "#F06A75"]
        )
        fig = grafico_layout(fig, 300)

        c1, c2 = st.columns([1, 1.4])
        with c1:
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            st.markdown("<div class='section-title'>Carteira de investimentos</div>", unsafe_allow_html=True)
            tabela = invest.copy()
            tabela["valor"] = tabela["valor"].apply(moeda)
            st.dataframe(
                tabela[["nome", "tipo", "data", "valor"]].rename(columns={
                    "nome": "Ativo",
                    "tipo": "Classe",
                    "data": "Data",
                    "valor": "Valor"
                }),
                use_container_width=True,
                hide_index=True
            )

        st.markdown("**Excluir investimento**")
        inv_id = st.selectbox("Selecione o ID do investimento", invest["id"].astype(int).tolist())
        if st.button("Excluir investimento selecionado"):
            executar("DELETE FROM investimentos WHERE id = ?", (int(inv_id),))
            st.rerun()
    else:
        st.info("Cadastre seus investimentos para acompanhar sua carteira.")


# =========================================================
# 5. RELATÓRIOS
# =========================================================

elif pagina == "Relatórios":

    titulo(
        "ANÁLISE E DESEMPENHO",
        "Relatórios",
        "Entenda para onde seu dinheiro está indo e como sua família evolui."
    )

    if not mov.empty:
        rel = mov.copy()
        rel["mes"] = rel["data"].dt.strftime("%Y-%m")

        meses = sorted(rel["mes"].dropna().unique().tolist(), reverse=True)
        mes_escolhido = st.selectbox("Período", meses)

        periodo = rel[rel["mes"] == mes_escolhido]

        rec_mes = periodo.loc[periodo["tipo"] == "Receita", "valor"].sum()
        desp_mes = periodo.loc[periodo["tipo"] == "Despesa", "valor"].sum()
        resultado = rec_mes - desp_mes

        a, b, c = st.columns(3)
        a.metric("Receitas no período", moeda(rec_mes))
        b.metric("Despesas no período", moeda(desp_mes))
        c.metric("Resultado do período", moeda(resultado))

        st.markdown("<div class='section-title'>Despesas por categoria</div>", unsafe_allow_html=True)

        gastos = periodo[periodo["tipo"] == "Despesa"]
        if not gastos.empty:
            cat = gastos.groupby("categoria")["valor"].sum().reset_index()
            fig = px.bar(
                cat.sort_values("valor"),
                x="valor",
                y="categoria",
                orientation="h",
                color="valor",
                color_continuous_scale=["#245A50", GREEN],
                labels={"valor": "Valor", "categoria": "Categoria"}
            )
            fig = grafico_layout(fig, 350)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Não há despesas neste período.")

        st.markdown("<div class='section-title'>Dados do período</div>", unsafe_allow_html=True)
        tabela = periodo.copy()
        tabela["data"] = tabela["data"].dt.strftime("%d/%m/%Y")
        tabela["valor"] = tabela["valor"].apply(moeda)
        st.dataframe(
            tabela[["data", "descricao", "tipo", "categoria", "valor"]].rename(columns={
                "data": "Data",
                "descricao": "Descrição",
                "tipo": "Tipo",
                "categoria": "Categoria",
                "valor": "Valor"
            }),
            use_container_width=True,
            hide_index=True
        )

        csv = periodo.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "⬇ Baixar relatório CSV",
            data=csv,
            file_name=f"relatorio_{mes_escolhido}.csv",
            mime="text/csv"
        )
    else:
        st.info("Cadastre movimentações para gerar relatórios.")


# =========================================================
# 6. IMPORTAR DADOS
# =========================================================

elif pagina == "Importar dados":

    titulo(
        "CENTRAL DE DADOS",
        "Importar movimentações",
        "Traga seus registros de planilhas Excel ou arquivos CSV."
    )

    st.info(
        "A planilha precisa ter colunas de descrição, valor, data e tipo. "
        "O tipo deve ser Receita ou Despesa. Valores negativos são interpretados como despesas."
    )

    arquivo = st.file_uploader(
        "Selecione sua planilha",
        type=["csv", "xlsx", "xls"]
    )

    if arquivo is not None:
        try:
            if arquivo.name.lower().endswith(".csv"):
                try:
                    planilha = pd.read_csv(arquivo, sep=None, engine="python")
                except Exception:
                    arquivo.seek(0)
                    planilha = pd.read_csv(arquivo, encoding="latin1")
            else:
                planilha = pd.read_excel(arquivo)

            st.markdown("**Prévia dos dados**")
            st.dataframe(planilha.head(20), use_container_width=True)

            colunas = list(planilha.columns)

            c1, c2 = st.columns(2)
            col_desc = c1.selectbox("Coluna da descrição", colunas)
            col_valor = c2.selectbox("Coluna do valor", colunas)

            c3, c4 = st.columns(2)
            col_data = c3.selectbox("Coluna da data", colunas)
            opcao_tipo = ["Identificar pelo sinal do valor"] + colunas
            col_tipo = c4.selectbox("Coluna do tipo (opcional)", opcao_tipo)

            if st.button("Importar movimentações", use_container_width=True):
                importadas = 0
                erros = 0

                for _, linha in planilha.iterrows():
                    try:
                        descricao = str(linha[col_desc]).strip()
                        valor_bruto = linha[col_valor]

                        if pd.isna(valor_bruto) or not descricao or descricao == "nan":
                            erros += 1
                            continue

                        if isinstance(valor_bruto, str):
                            valor_limpo = (
                                valor_bruto.replace("R$", "")
                                .replace(" ", "")
                                .replace(".", "")
                                .replace(",", ".")
                            )
                            valor_num = float(valor_limpo)
                        else:
                            valor_num = float(valor_bruto)

                        if col_tipo == "Identificar pelo sinal do valor":
                            tipo_mov = "Despesa" if valor_num < 0 else "Receita"
                        else:
                            tipo_original = str(linha[col_tipo]).strip().lower()
                            tipo_mov = "Despesa" if "desp" in tipo_original else "Receita"

                        valor_num = abs(valor_num)
                        data_linha = pd.to_datetime(linha[col_data], dayfirst=True, errors="coerce")

                        if pd.isna(data_linha):
                            erros += 1
                            continue

                        registrar_movimento(
                            data_linha.date(),
                            descricao,
                            tipo_mov,
                            "Importado",
                            valor_num
                        )
                        importadas += 1

                    except Exception:
                        erros += 1

                st.success(f"{importadas} movimentações importadas.")
                if erros:
                    st.warning(f"{erros} linhas não puderam ser importadas.")
                st.rerun()

        except Exception as erro:
            st.error(f"Não foi possível ler o arquivo: {erro}")


# =========================================================
# RODAPÉ
# =========================================================

st.markdown("<br><hr>", unsafe_allow_html=True)
st.markdown(
    "<div style='text-align:center;color:#71819A;font-size:11px'>"
    "NEXO FINANCEIRO • GESTÃO FAMILIAR • SEUS DADOS, SUA VISÃO"
    "</div>",
    unsafe_allow_html=True
)
