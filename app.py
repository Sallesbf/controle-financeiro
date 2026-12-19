
import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
from datetime import date
import os

# CONFIGURAÇÃO
st.set_page_config(
    page_title="Controle Financeiro Familiar",
    page_icon="💰",
    layout="wide"
)

DB_PATH = os.getenv("DB_PATH", "financeiro.db")


# BANCO DE DADOS
def conectar():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def iniciar_banco():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movimentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            descricao TEXT NOT NULL,
            tipo TEXT NOT NULL,
            categoria TEXT,
            valor REAL NOT NULL
        )
    """)

    cursor.execute("""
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

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS investimentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            tipo TEXT,
            valor REAL NOT NULL,
            data TEXT
        )
    """)

    conn.commit()
    conn.close()


def consultar(sql, params=()):
    conn = conectar()
    df = pd.read_sql_query(sql, conn, params=params)
    conn.close()
    return df


def executar(sql, params=()):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(sql, params)
    conn.commit()
    conn.close()


def dinheiro(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


iniciar_banco()


# CABEÇALHO
st.title("💰 Controle Financeiro Familiar")
st.caption("Organização financeira compartilhada da família")

# MENU
pagina = st.sidebar.radio(
    "Navegação",
    [
        "Dashboard",
        "Lançamentos",
        "Contas a pagar",
        "Investimentos",
        "Histórico"
    ]
)


# DASHBOARD
if pagina == "Dashboard":

    movimentos = consultar("SELECT * FROM movimentos")

    if not movimentos.empty:
        receitas = movimentos[movimentos["tipo"] == "Receita"]["valor"].sum()
        despesas = movimentos[movimentos["tipo"] == "Despesa"]["valor"].sum()
    else:
        receitas = 0
        despesas = 0

    saldo = receitas - despesas

    pendentes = consultar(
        "SELECT SUM(valor) as total FROM contas WHERE pago = 0"
    ).iloc[0]["total"]

    investido = consultar(
        "SELECT SUM(valor) as total FROM investimentos"
    ).iloc[0]["total"]

    pendentes = pendentes or 0
    investido = investido or 0

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Saldo disponível", dinheiro(saldo))
    col2.metric("Receitas", dinheiro(receitas))
    col3.metric("Despesas", dinheiro(despesas))
    col4.metric("Investimentos", dinheiro(investido))

    st.subheader("Resumo financeiro")

    if not movimentos.empty:
        resumo = movimentos.groupby("tipo")["valor"].sum().reset_index()

        grafico = px.pie(
            resumo,
            names="tipo",
            values="valor",
            title="Receitas x Despesas",
            color="tipo",
            color_discrete_map={
                "Receita": "#16A34A",
                "Despesa": "#DC2626"
            }
        )

        st.plotly_chart(grafico, use_container_width=True)

        st.subheader("Últimas movimentações")
        st.dataframe(
            movimentos.sort_values("data", ascending=False).head(10),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Ainda não existem movimentações cadastradas.")

    st.subheader("Contas pendentes")
    st.metric("Total a pagar", dinheiro(pendentes))


# LANÇAMENTOS
elif pagina == "Lançamentos":

    st.header("Adicionar movimentação")

    with st.form("form_movimento"):
        descricao = st.text_input("Descrição")
        tipo = st.selectbox("Tipo", ["Receita", "Despesa"])
        categoria = st.selectbox(
            "Categoria",
            [
                "Salário",
                "Moradia",
                "Alimentação",
                "Transporte",
                "Saúde",
                "Educação",
                "Lazer",
                "Investimentos",
                "Outros"
            ]
        )
        valor = st.number_input(
            "Valor (R$)",
            min_value=0.01,
            step=10.0
        )
        data_movimento = st.date_input("Data", value=date.today())

        salvar = st.form_submit_button("Salvar movimentação")

        if salvar:
            if descricao.strip():
                executar(
                    """
                    INSERT INTO movimentos
                    (data, descricao, tipo, categoria, valor)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        data_movimento.isoformat(),
                        descricao.strip(),
                        tipo,
                        categoria,
                        valor
                    )
                )
                st.success("Movimentação cadastrada!")
                st.rerun()
            else:
                st.error("Digite uma descrição.")


# CONTAS A PAGAR
elif pagina == "Contas a pagar":

    st.header("Contas a pagar")

    with st.form("form_conta"):
        descricao = st.text_input("Nome da conta")
        vencimento = st.date_input("Vencimento", value=date.today())
        categoria = st.selectbox(
            "Categoria da conta",
            ["Moradia", "Água", "Energia", "Internet", "Cartão", "Outros"]
        )
        valor = st.number_input(
            "Valor da conta (R$)",
            min_value=0.01,
            step=10.0
        )

        salvar = st.form_submit_button("Adicionar conta")

        if salvar:
            if descricao.strip():
                executar(
                    """
                    INSERT INTO contas
                    (descricao, vencimento, categoria, valor)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        descricao.strip(),
                        vencimento.isoformat(),
                        categoria,
                        valor
                    )
                )
                st.success("Conta adicionada!")
                st.rerun()
            else:
                st.error("Digite o nome da conta.")

    st.divider()
    st.subheader("Lista de contas")

    contas = consultar("SELECT * FROM contas ORDER BY vencimento")

    if contas.empty:
        st.info("Nenhuma conta cadastrada.")
    else:
        for _, conta in contas.iterrows():
            col1, col2, col3, col4 = st.columns([3, 2, 2, 2])

            col1.write(f"**{conta['descricao']}**")
            col2.write(dinheiro(conta["valor"]))
            col3.write(conta["vencimento"])

            if conta["pago"]:
                col4.success("Paga")
                if col4.button("Desfazer", key=f"desfazer_{conta['id']}"):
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
            else:
                if col4.button("Marcar paga", key=f"pagar_{conta['id']}"):
                    conn = conectar()
                    cursor = conn.cursor()
                    cursor.execute(
                        """
                        INSERT INTO movimentos
                        (data, descricao, tipo, categoria, valor)
                        VALUES (?, ?, 'Despesa', ?, ?)
                        """,
                        (
                            date.today().isoformat(),
                            conta["descricao"],
                            conta["categoria"],
                            conta["valor"]
                        )
                    )
                    movimento_id = cursor.lastrowid
                    cursor.execute(
                        """
                        UPDATE contas
                        SET pago = 1, movimento_id = ?
                        WHERE id = ?
                        """,
                        (movimento_id, int(conta["id"]))
                    )
                    conn.commit()
                    conn.close()
                    st.success("Conta marcada como paga!")
                    st.rerun()


# INVESTIMENTOS
elif pagina == "Investimentos":

    st.header("Controle de investimentos")

    with st.form("form_investimento"):
        nome = st.text_input("Nome do investimento")
        tipo = st.selectbox(
            "Tipo",
            ["Poupança", "CDB", "Tesouro Direto", "Ações", "Fundos", "Criptomoedas", "Outros"]
        )
        valor = st.number_input(
            "Valor investido (R$)",
            min_value=0.01,
            step=100.0
        )
        data_investimento = st.date_input(
            "Data do investimento",
            value=date.today()
        )

        salvar = st.form_submit_button("Adicionar investimento")

        if salvar:
            if nome.strip():
                executar(
                    """
                    INSERT INTO investimentos
                    (nome, tipo, valor, data)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        nome.strip(),
                        tipo,
                        valor,
                        data_investimento.isoformat()
                    )
                )
                st.success("Investimento cadastrado!")
                st.rerun()
            else:
                st.error("Digite o nome do investimento.")

    st.divider()

    investimentos = consultar("SELECT * FROM investimentos")

    if not investimentos.empty:
        total = investimentos["valor"].sum()
        st.metric("Total investido", dinheiro(total))
        st.dataframe(
            investimentos,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Nenhum investimento cadastrado.")


# HISTÓRICO
elif pagina == "Histórico":

    st.header("Histórico de movimentações")

    movimentos = consultar(
        "SELECT * FROM movimentos ORDER BY data DESC"
    )

    if movimentos.empty:
        st.info("Nenhuma movimentação registrada.")
    else:
        st.dataframe(
            movimentos,
            use_container_width=True,
            hide_index=True
        )

        csv = movimentos.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            "Baixar histórico em CSV",
            data=csv,
            file_name="historico_financeiro.csv",
            mime="text/csv"
        )
