# 1. Importa bibliotecas e funções auxiliares do projeto
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import streamlit as st
from utils.dados import exibir_saudacao, obter_dados, renderizar_sidebar

# 2. Configura a página
st.set_page_config(
    page_title="DataMelos | Gráficos",
    layout="wide",
)

# 3. Renderiza a barra lateral (nome na sessão + importação do arquivo)
##renderizar_sidebar()

# 4. Saudação no topo da página secundária
exibir_saudacao()

# 5. Título e introdução da página
st.title("Análise de Churn e Comportamento")
st.markdown("Visualizações geradas a partir da base carregada (telco.csv).")

# 6. Obtém a base de dados (local ou da sessão)
df = obter_dados()

if df is None:
    st.warning("Nenhuma base disponível no momento. Verifique o arquivo `telco.csv`.")
    st.stop()

df_base = df.copy()

# Garante coluna numérica 'Churn Value' (usa se existir; senão deriva de 'Churn Label')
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
# GRÁFICO 1: Volume de Clientes por Status de Churn (Plotly)
# ------------------------------------------------------------------------------
st.subheader("1. Distribuição de Cancelamento (Churn)")

if "Churn Label" in df_base.columns:
    df_status = (
        df_base["Churn Label"]
        .fillna("Não informado")
        .value_counts()
        .reset_index()
    )
    df_status.columns = ["Churn Label", "Clientes"]

    fig_status = px.bar(
        df_status,
        x="Churn Label",
        y="Clientes",
        text="Clientes",
        title="Quantidade de Clientes por Status de Churn",
    )
    fig_status.update_traces(textposition="outside")
    fig_status.update_layout(xaxis_title="Churn Label", yaxis_title="Quantidade de Clientes")
    st.plotly_chart(fig_status, use_container_width=True)
else:
    st.info("Coluna `Churn Label` não encontrada para este gráfico.")

# ------------------------------------------------------------------------------
# GRÁFICO 2: Principais Categorias de Motivo de Cancelamento (Plotly)
# ------------------------------------------------------------------------------
st.subheader("2. Cancelamentos por Categoria de Motivo")

if "Churn Category" in df_base.columns and "Churn Value" in df_base.columns:
    df_motivos = (
        df_base[df_base["Churn Value"] == 1]["Churn Category"]
        .fillna("Não informado")
        .value_counts()
        .reset_index()
    )
    df_motivos.columns = ["Churn Category", "Cancelamentos"]
    df_motivos = df_motivos.sort_values("Cancelamentos", ascending=True)

    fig_motivos = px.bar(
        df_motivos,
        x="Cancelamentos",
        y="Churn Category",
        orientation="h",
        text="Cancelamentos",
        title="Total de Cancelamentos por Categoria (Churn Category)",
    )
    fig_motivos.update_traces(textposition="outside")
    fig_motivos.update_layout(xaxis_title="Quantidade de Cancelamentos", yaxis_title="Categoria")
    st.plotly_chart(fig_motivos, use_container_width=True)
else:
    st.info("Colunas `Churn Category` ou `Churn Value` não encontradas para este gráfico.")

# ------------------------------------------------------------------------------
# GRÁFICO 3: Taxa de Churn (%) por Tipo de Contrato (Plotly)
# ------------------------------------------------------------------------------
st.subheader("3. Taxa de Churn por Tipo de Contrato")

if "Contract" in df_base.columns and "Churn Value" in df_base.columns:
    df_contrato = (
        df_base.groupby("Contract", dropna=False)["Churn Value"]
        .mean()
        .mul(100)
        .round(2)
        .reset_index(name="Taxa de Churn")
        .sort_values("Taxa de Churn", ascending=False)
    )

    fig_contrato = px.bar(
        df_contrato,
        x="Contract",
        y="Taxa de Churn",
        text="Taxa de Churn",
        title="Taxa de Cancelamento (%) por Tipo de Contrato",
    )
    fig_contrato.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig_contrato.update_layout(xaxis_title="Tipo de Contrato", yaxis_title="Taxa de Churn (%)")
    st.plotly_chart(fig_contrato, use_container_width=True)
else:
    st.info("Colunas `Contract` ou `Churn Value` não encontradas para este gráfico.")


## CÓDIGO ORIGINAL BACKUP (DESCOMENTAR SE PRECISAR VOLTAR AO ORIGINAL)
# ------------------------------------------------------------------------------
# GRÁFICO 4: Tempo de Casa (Tenure in Months) por Churn (Matplotlib)
# ------------------------------------------------------------------------------
# st.subheader("4. Tempo de Permanência (Meses) por Status de Churn")

# if "Tenure in Months" in df_base.columns and "Churn Label" in df_base.columns:
#     grupos = ["No", "Yes"]
#     dados_box = [
#         df_base[df_base["Churn Label"] == g]["Tenure in Months"].dropna()
#         for g in grupos
#         if g in df_base["Churn Label"].unique()
#     ]
#     rotulos_box = [g for g in grupos if g in df_base["Churn Label"].unique()]

#     fig_box, ax = plt.subplots(figsize=(8, 4))
#     ax.boxplot(dados_box, patch_artist=True)
#     ax.set_xticks(range(1, len(rotulos_box) + 1))
#     ax.set_xticklabels(rotulos_box)
#     ax.set_title("Distribuição do Tempo de Casa (Tenure in Months) por Churn")
#     ax.set_xlabel("Churn Label")
#     ax.set_ylabel("Tempo de Casa (Meses)")
#     ax.grid(axis="y", linestyle="--", alpha=0.4)

#     st.pyplot(fig_box)
# else:
#     st.info("Colunas `Tenure in Months` ou `Churn Label` não encontradas para este gráfico.")

## CÓDIGO ORIGINAL BACKUP (DESCOMENTAR SE PRECISAR VOLTAR AO ORIGINAL)
# ------------------------------------------------------------------------------

## Teste de gráfico alternativo (ficar estilo Plotly)
# ------------------------------------------------------------------------------
# GRÁFICO 4: Tempo de Casa (Tenure in Months) por Churn (Matplotlib)
# ------------------------------------------------------------------------------
st.subheader("4. Tempo de Permanência (Meses) por Status de Churn")

if "Tenure in Months" in df_base.columns and "Churn Label" in df_base.columns:
    grupos = ["No", "Yes"]
    dados_box = [
        df_base[df_base["Churn Label"] == g]["Tenure in Months"].dropna()
        for g in grupos
        if g in df_base["Churn Label"].unique()
    ]
    rotulos_box = [g for g in grupos if g in df_base["Churn Label"].unique()]

    # Cores alinhadas ao tema escuro e ao estilo dos gráficos anteriores
    cor_fundo = "#131517"
    cor_area_plot = "#181a1d"
    cor_texto = "#f0f2f6"
    cor_grade = "#2c3035"
    cor_caixa = "#7cc4ff"
    cor_mediana = "#ff9f43"
    cor_borda_caixa = "#d8dee9"

    fig_box, ax = plt.subplots(figsize=(8, 4))
    fig_box.patch.set_facecolor(cor_fundo)
    ax.set_facecolor(cor_area_plot)

    ax.boxplot(
        dados_box,
        patch_artist=True,
        boxprops=dict(facecolor=cor_caixa, color=cor_borda_caixa, linewidth=1.2),
        whiskerprops=dict(color=cor_borda_caixa, linewidth=1.1),
        capprops=dict(color=cor_borda_caixa, linewidth=1.1),
        medianprops=dict(color=cor_mediana, linewidth=2.0),
        flierprops=dict(
            marker="o",
            markersize=5,
            markerfacecolor="none",
            markeredgecolor=cor_caixa,
            alpha=0.8,
        ),
    )

    ax.set_xticks(range(1, len(rotulos_box) + 1))
    ax.set_xticklabels(rotulos_box, color=cor_texto)
    ax.tick_params(axis="y", colors=cor_texto)
    ax.tick_params(axis="x", colors=cor_texto)

    ax.set_title(
        "Distribuição do Tempo de Casa (Tenure in Months) por Churn",
        color=cor_texto,
        pad=12,
        fontsize=12,
    )
    ax.set_xlabel("Churn Label", color=cor_texto, labelpad=8)
    ax.set_ylabel("Tempo de Casa (Meses)", color=cor_texto, labelpad=8)

    for spine in ax.spines.values():
        spine.set_color(cor_grade)

    ax.grid(axis="y", linestyle="--", alpha=0.5, color=cor_grade)
    ax.set_axisbelow(True)

    plt.tight_layout()
    st.pyplot(fig_box, use_container_width=True)
else:
    st.info("Colunas `Tenure in Months` ou `Churn Label` não encontradas para este gráfico.")

# ------------------------------------------------------------------------------
# GRÁFICO 5: Top Motivos Específicos de Cancelamento (Plotly)
# ------------------------------------------------------------------------------
st.subheader("5. Top 10 Motivos Específicos de Cancelamento")

if "Churn Reason" in df_base.columns and "Churn Value" in df_base.columns:
    df_top_motivos = (
        df_base[df_base["Churn Value"] == 1]["Churn Reason"]
        .dropna()
        .value_counts()
        .head(10)
        .reset_index()
    )
    df_top_motivos.columns = ["Churn Reason", "Cancelamentos"]
    # Ordena de forma crescente para o maior ficar no topo do gráfico horizontal
    df_top_motivos = df_top_motivos.sort_values("Cancelamentos", ascending=True)

    fig_top_motivos = px.bar(
        df_top_motivos,
        x="Cancelamentos",
        y="Churn Reason",
        orientation="h",
        text="Cancelamentos",
        title="Top 10 Motivos de Cancelamento (Churn Reason)",
    )
    fig_top_motivos.update_traces(textposition="outside")
    fig_top_motivos.update_layout(
        xaxis_title="Quantidade de Cancelamentos",
        yaxis_title="Motivo Específico",
        height=450,
    )
    st.plotly_chart(fig_top_motivos, use_container_width=True)
else:
    st.info("Colunas `Churn Reason` ou `Churn Value` não encontradas para este gráfico.")

# # ------------------------------------------------------------------------------
# GRÁFICO 6: Principais Motivos de Cancelamento por Tipo de Contrato (Plotly)
# ------------------------------------------------------------------------------
st.subheader("6. Principais Motivos de Cancelamento por Tipo de Contrato")

if (
    "Churn Reason" in df_base.columns
    and "Contract" in df_base.columns
    and "Churn Value" in df_base.columns
):
    # Filtra cancelamentos e exclui 'Don't know' para focar em motivos identificados
    df_cancelados = df_base[df_base["Churn Value"] == 1].dropna(subset=["Churn Reason", "Contract"]).copy()
    df_cancelados = df_cancelados[
        ~df_cancelados["Churn Reason"].astype(str).str.strip().str.lower().isin(["don't know", "não informado"])
    ]

    # Seleciona os 5 motivos mais frequentes já ordenados do maior para o menor
    top5_motivos = df_cancelados["Churn Reason"].value_counts().head(5).index.tolist()

    df_motivo_contrato = (
        df_cancelados[df_cancelados["Churn Reason"].isin(top5_motivos)]
        .groupby(["Churn Reason", "Contract"])
        .size()
        .reset_index(name="Cancelamentos")
    )

    # Inverte a lista para que o maior motivo apareça no topo do eixo horizontal
    ##ordem_topo_para_base = list(reversed(top5_motivos))       ##deveria inverte, mas deixa crescente e não decrescente

    fig_motivo_contrato = px.bar(
        df_motivo_contrato,
        x="Cancelamentos",
        y="Churn Reason",
        color="Contract",
        barmode="group",
        orientation="h",
        ##category_orders={"Churn Reason": ordem_topo_para_base},
        category_orders={"Churn Reason": top5_motivos},     ## Categoriza de forma decrescente.
        title="Top 5 Motivos de Cancelamento por Tipo de Contrato",
    )
    fig_motivo_contrato.update_layout(
        xaxis_title="Quantidade de Cancelamentos",
        yaxis_title="Motivo Específico",
        legend_title="Tipo de Contrato",
        height=460,
    )
    st.plotly_chart(fig_motivo_contrato, use_container_width=True)
else:
    st.info("Colunas `Churn Reason`, `Contract` ou `Churn Value` não encontradas para este gráfico.")


# ------------------------------------------------------------------------------
# GRÁFICO 7: Motivo "Don't know" por Tipo de Contrato em Barras Verticais (Plotly)
# ------------------------------------------------------------------------------
##st.subheader("7. Cancelamentos por Motivo 'Don't know' por Tipo de Contrato")

if (
    "Churn Reason" in df_base.columns
    and "Contract" in df_base.columns
    and "Churn Value" in df_base.columns
):
    # Filtra apenas clientes que cancelaram e cujo motivo é 'Don't know'
    df_dk = df_base[
        (df_base["Churn Value"] == 1)
        & (df_base["Churn Reason"].astype(str).str.strip().str.lower() == "don't know")
    ].dropna(subset=["Contract"])

    # Ordena do maior para o menor da esquerda para a direita nas barras verticais
    df_dk_contrato = (
        df_dk.groupby("Contract")
        .size()
        .reset_index(name="Cancelamentos")
        .sort_values("Cancelamentos", ascending=False)
    )

    ordem_contratos = df_dk_contrato["Contract"].tolist()

    fig_dk_contrato = px.bar(
        df_dk_contrato,
        x="Contract",
        y="Cancelamentos",
        color="Contract",
        text="Cancelamentos",
        category_orders={"Contract": ordem_contratos},
        title="Cancelamentos com Motivo 'Don't know' por Tipo de Contrato",
    )
    fig_dk_contrato.update_traces(textposition="outside")
    fig_dk_contrato.update_layout(
        xaxis_title="Tipo de Contrato",
        yaxis_title="Quantidade de Cancelamentos",
        legend_title="Tipo de Contrato",
        height=400,
    )
    st.plotly_chart(fig_dk_contrato, use_container_width=True)
else:
    st.info("Colunas `Churn Reason`, `Contract` ou `Churn Value` não encontradas para este gráfico.")