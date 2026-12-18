# 1. Importa as bibliotecas e funções auxiliares do projeto
import pandas as pd
import streamlit as st
from utils.dados import exibir_saudacao, obter_dados, renderizar_sidebar

# 2. Configura a página
st.set_page_config(
    page_title="DataMelos | Tabelas Estáticas",
    layout="wide",
)

# 3. Renderiza a barra lateral (nome na sessão + importação do arquivo)
##renderizar_sidebar()

# 4. Saudação obrigatória no início das páginas secundárias (após a página inicial)
exibir_saudacao()

# 5. Título e introdução da página
##st.title("Tabelas Estáticas — Churn e Análise da Base")
st.title("Churn e Análise da Base")
st.markdown(
    "Todas as tabelas desta página são exibidas no **modo estático**."
)

# 6. Obtém a base de dados (local ou da sessão)
df = obter_dados()

if df is None:
    st.warning("Nenhuma base disponível no momento. Verifique o arquivo `telco.csv`.")
    st.stop()  # Interrompe a execução desta página com segurança se não houver dados

# Cria uma cópia para não alterar o DataFrame original por acidente
df_base = df.copy()

# Garante a coluna numérica 'Churn Value' (usa se existir; senão cria a partir de 'Churn Label')
if "Churn Value" in df_base.columns:
    df_base["Churn Value"] = pd.to_numeric(df_base["Churn Value"], errors="coerce")
elif "Churn Label" in df_base.columns:
    df_base["Churn Value"] = (
        df_base["Churn Label"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map({"yes": 1, "sim": 1, "no": 0, "não": 0, "nao": 0})
    )

# ------------------------------------------------------------------------------
# TABELA 1: Resumo de Churn (Quantidade e % de cancelamento)
# ------------------------------------------------------------------------------
st.subheader("1. Resumo Geral de Cancelamento (Churn)")

# Verifica se 'Churn Label' existe; se não, deriva de 'Churn Value' (1 = Sim, 0 = Não)
##'Churn Value' não existe na base disponibilizada
if "Churn Label" in df_base.columns:
    coluna_churn = "Churn Label"
elif "Churn Value" in df_base.columns:
    df_base["Status Churn"] = df_base["Churn Value"].map({1: "Yes", 0: "No"})
    coluna_churn = "Status Churn"
else:
    coluna_churn = None

if coluna_churn is not None:
    total_clientes = len(df_base)
    tem_mensalidade = "Monthly Charge" in df_base.columns
    tem_tempo = "Tenure in Months" in df_base.columns

    resumo_churn = (
        df_base.groupby(coluna_churn, dropna=False)
        .agg(
            Clientes=("Customer ID", "count") if "Customer ID" in df_base.columns else ("CustomerID", "count") if "CustomerID" in df_base.columns else (coluna_churn, "size"),
            Mensalidade_Media=("Monthly Charge", "mean") if tem_mensalidade else (coluna_churn, "size"),
            Tempo_Casa_Medio=("Tenure in Months", "mean") if tem_tempo else (coluna_churn, "size"),
        )
        .reset_index()
    )

    # Calcula o percentual de cada grupo em relação ao total com 2 casas decimais
    resumo_churn["Percentual (%)"] = ((resumo_churn["Clientes"] / total_clientes) * 100).map(
        lambda v: f"{v:.2f}"
    )

    # Formata médias numéricas com 2 casas decimais para leitura limpa
    if tem_mensalidade:
        resumo_churn["Mensalidade_Media"] = resumo_churn["Mensalidade_Media"].map(lambda v: f"{v:.2f}")
    else:
        resumo_churn.drop(columns=["Mensalidade_Media"], inplace=True)

    if tem_tempo:
        resumo_churn["Tempo_Casa_Medio"] = resumo_churn["Tempo_Casa_Medio"].map(lambda v: f"{v:.2f}")
    else:
        resumo_churn.drop(columns=["Tempo_Casa_Medio"], inplace=True)

    # Inicia o índice em 1
    resumo_churn.index = range(1, len(resumo_churn) + 1)

    # Exibe no modo estático
    st.table(resumo_churn)
else:
    st.info("Colunas de churn (`Churn Label` ou `Churn Value`) não encontradas nesta base.")

# ------------------------------------------------------------------------------
# TABELA 2: Motivos de Cancelamento (Categoria e Motivo Específico)
# ------------------------------------------------------------------------------
st.subheader("2. Principais Motivos de Cancelamento")

# Filtra apenas os clientes que cancelaram, quando possível
if "Churn Value" in df_base.columns and df_base["Churn Value"].notna().any():
    df_churn = df_base[df_base["Churn Value"] == 1].copy()
elif "Churn Label" in df_base.columns:
    df_churn = df_base[df_base["Churn Label"].astype(str).str.lower().isin(["sim", "yes", "1", "true"])].copy()
else:
    df_churn = df_base.copy()

cols_motivo = [c for c in ["Churn Category", "Churn Reason"] if c in df_churn.columns]

if cols_motivo and len(df_churn) > 0:
    tabela_motivos = (
        df_churn.fillna({"Churn Category": "Não informado", "Churn Reason": "Não informado"})
        .groupby(cols_motivo)
        .size()
        .reset_index(name="Qtd_Cancelamentos")
        .sort_values("Qtd_Cancelamentos", ascending=False)
        .head(15)  # Limita às 15 combinações principais para manter a tabela estática enxuta
        .reset_index(drop=True)
    )
    # Inicia o índice em 1 após ordenar
    tabela_motivos.index = range(1, len(tabela_motivos) + 1)

    st.table(tabela_motivos)
else:
    st.info("Não há dados de motivos de cancelamento (`Churn Category` / `Churn Reason`) para exibir.")

# ------------------------------------------------------------------------------
# TABELA 3: Outra análise relevante para o negócio (Churn por Tipo de Contrato)
# ------------------------------------------------------------------------------
st.subheader("3. Análise de Negócio: Cancelamento por Tipo de Contrato")

if "Contract" in df_base.columns and "Churn Value" in df_base.columns and df_base["Churn Value"].notna().any():
    tabela_contrato = (
        df_base.groupby("Contract", dropna=False)
        .agg(
            Total_Clientes=("Churn Value", "count"),
            Cancelamentos=("Churn Value", "sum"),
            Taxa_Churn_Pct=("Churn Value", lambda s: s.mean() * 100),
        )
        .reset_index()
        .sort_values("Cancelamentos", ascending=False)
        .reset_index(drop=True)
    )
    tabela_contrato["Cancelamentos"] = tabela_contrato["Cancelamentos"].astype(int)
    tabela_contrato["Taxa_Churn_Pct"] = tabela_contrato["Taxa_Churn_Pct"].map(lambda v: f"{v:.2f}")
    tabela_contrato.index = range(1, len(tabela_contrato) + 1)

    st.table(tabela_contrato)
else:
    st.info("Colunas `Contract` e `Churn Value` não encontradas para esta tabela.")

# ------------------------------------------------------------------------------
# TABELA 4: Amostra estática filtrada de registros (até 15 linhas)
# ------------------------------------------------------------------------------
st.subheader("4. Amostra Detalhada de Registros")

colunas_cruciais = [
    "Customer ID",
    "Contract",
    "Tenure in Months",
    "Monthly Charge",
    "Satisfaction Score",
    "Churn Label",
    "Churn Category",
    "Churn Reason",
    "CLTV",
]
colunas_disponiveis = [c for c in colunas_cruciais if c in df_base.columns]

if coluna_churn is not None and colunas_disponiveis:
    opcoes_filtro = ["Todos"] + sorted(df_base[coluna_churn].dropna().astype(str).unique().tolist())
    filtro_escolhido = st.selectbox("Filtrar amostra por status de Churn:", options=opcoes_filtro)

    if filtro_escolhido != "Todos":
        df_amostra = df_base[df_base[coluna_churn].astype(str) == filtro_escolhido][colunas_disponiveis]
    else:
        df_amostra = df_base[colunas_disponiveis]

    df_amostra = df_amostra.head(15).reset_index(drop=True)
    df_amostra.index = range(1, len(df_amostra) + 1)

    # Exibe no máximo 15 linhas no modo estático para manter a página rápida e legível
    st.table(df_amostra)