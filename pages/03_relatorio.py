# 1. Importa bibliotecas e funções auxiliares do projeto
from datetime import datetime
import pandas as pd
import streamlit as st
from utils.dados import exibir_saudacao, obter_dados, renderizar_sidebar

# 2. Configura a página
st.set_page_config(
    page_title="DataMelos | Relatório Executivo",
    layout="wide",
)

# 3. Renderiza a barra lateral (nome na sessão + importação do arquivo)
renderizar_sidebar()

# 4. Saudação no topo da página secundária
exibir_saudacao()

# 5. Título e introdução da página
st.title("Resumo e Recomendações")
st.markdown(
    "Síntese dos principais indicadores de cancelamento (**Churn**) extraídos da base carregada, "
    "com diagnóstico de negócio e exportação em arquivo texto (`.txt`)."
)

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

if "Churn Value" not in df_base.columns or df_base["Churn Value"].isna().all():
    st.error("Não foi possível identificar a coluna de Churn (`Churn Label` ou `Churn Value`) na base.")
    st.stop()

# ------------------------------------------------------------------------------
# CÁLCULOS PRINCIPAIS PARA O RELATÓRIO
# ------------------------------------------------------------------------------
total_clientes = len(df_base)
df_cancelados = df_base[df_base["Churn Value"] == 1].copy()
df_retidos = df_base[df_base["Churn Value"] == 0].copy()

total_cancelados = len(df_cancelados)
total_retidos = len(df_retidos)
taxa_churn_geral = (total_cancelados / total_clientes * 100) if total_clientes > 0 else 0.0

# Médias comparativas (com verificação defensiva de colunas)
tempo_cancelados = (
    df_cancelados["Tenure in Months"].mean() if "Tenure in Months" in df_base.columns else None
)
tempo_retidos = (
    df_retidos["Tenure in Months"].mean() if "Tenure in Months" in df_base.columns else None
)

mensalidade_cancelados = (
    df_cancelados["Monthly Charge"].mean() if "Monthly Charge" in df_base.columns else None
)
mensalidade_retidos = (
    df_retidos["Monthly Charge"].mean() if "Monthly Charge" in df_base.columns else None
)

satisfacao_cancelados = (
    df_cancelados["Satisfaction Score"].mean() if "Satisfaction Score" in df_base.columns else None
)
satisfacao_retidos = (
    df_retidos["Satisfaction Score"].mean() if "Satisfaction Score" in df_base.columns else None
)

# Principal categoria e motivo específico de cancelamento (desconsiderando 'Don't know')
top_categoria = "Não informado"
qtd_top_categoria = 0
if "Churn Category" in df_cancelados.columns and not df_cancelados["Churn Category"].dropna().empty:
    contagem_cat = df_cancelados["Churn Category"].dropna().value_counts()
    top_categoria = contagem_cat.index[0]
    qtd_top_categoria = int(contagem_cat.iloc[0])

top_motivo = "Não informado"
qtd_top_motivo = 0
if "Churn Reason" in df_cancelados.columns:
    motivos_validos = df_cancelados["Churn Reason"].dropna()
    motivos_validos = motivos_validos[
        ~motivos_validos.astype(str).str.strip().str.lower().isin(["don't know", "não informado"])
    ]
    if not motivos_validos.empty:
        contagem_mot = motivos_validos.value_counts()
        top_motivo = contagem_mot.index[0]
        qtd_top_motivo = int(contagem_mot.iloc[0])

# Resumo por contrato
resumo_contratos_texto = []
contrato_critico = "Não identificado"
taxa_contrato_critico = 0.0

if "Contract" in df_base.columns:
    df_cont = (
        df_base.groupby("Contract", dropna=False)
        .agg(
            Total=("Churn Value", "count"),
            Cancelados=("Churn Value", "sum"),
            Taxa=("Churn Value", lambda s: s.mean() * 100),
        )
        .reset_index()
        .sort_values("Taxa", ascending=False)
    )
    if not df_cont.empty:
        contrato_critico = str(df_cont.iloc[0]["Contract"])
        taxa_contrato_critico = float(df_cont.iloc[0]["Taxa"])

    for _, row in df_cont.iterrows():
        resumo_contratos_texto.append(
            f"- {row['Contract']}: {int(row['Cancelados'])} cancelamentos de "
            f"{int(row['Total'])} clientes ({row['Taxa']:.2f}%)"
        )

# ------------------------------------------------------------------------------
# BLOCO 1: Cartões de Indicadores (KPIs)
# ------------------------------------------------------------------------------
st.subheader("1. Indicadores Gerais da Base")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de Clientes", f"{total_clientes:,}".replace(",", "."))
col2.metric("Cancelamentos (Churn)", f"{total_cancelados:,}".replace(",", "."))
col3.metric("Taxa Geral de Churn", f"{taxa_churn_geral:.2f}%")
col4.metric("Contrato Mais Crítico", contrato_critico, f"{taxa_contrato_critico:.2f}% de churn")

st.divider()

# ------------------------------------------------------------------------------
# BLOCO 2: Diagnóstico Analítico
# ------------------------------------------------------------------------------
st.subheader("2. Diagnóstico dos Principais Achados")

st.markdown(
    f"""
* **Taxa de Evasão Geral:** De **{total_clientes}** clientes analisados, **{total_cancelados}** cancelaram o serviço (**{taxa_churn_geral:.2f}%**) e **{total_retidos}** permaneceram ativos (**{100 - taxa_churn_geral:.2f}%**).
* **Concentração por Tipo de Contrato:** O modelo **{contrato_critico}** concentra o maior risco de evasão, registrando **{taxa_contrato_critico:.2f}%** de cancelamento.
* **Principal Categoria de Saída:** **{top_categoria}** lidera as perdas com **{qtd_top_categoria}** registros, tendo como motivo específico mais frequente **{top_motivo}** (**{qtd_top_motivo}** ocorrências).
"""
)

if tempo_cancelados is not None and tempo_retidos is not None:
    st.markdown(
        f"* **Tempo de Permanência (`Tenure in Months`):** Clientes que cancelaram permaneceram em média **{tempo_cancelados:.2f} meses**, enquanto os retidos têm média de **{tempo_retidos:.2f} meses** — indicando maior vulnerabilidade nos primeiros meses de relacionamento."
    )

if mensalidade_cancelados is not None and mensalidade_retidos is not None:
    st.markdown(
        f"* **Impacto da Cobrança Mensal (`Monthly Charge`):** A mensalidade média entre quem saiu é de **{mensalidade_cancelados:.2f}**, superior à média de **{mensalidade_retidos:.2f}** observada entre quem permaneceu."
    )

if satisfacao_cancelados is not None and satisfacao_retidos is not None:
    st.markdown(
        f"* **Índice de Satisfação (`Satisfaction Score`):** A nota média cai de **{satisfacao_retidos:.2f}** (clientes ativos) para **{satisfacao_cancelados:.2f}** entre os clientes que cancelaram."
    )

# ------------------------------------------------------------------------------
# BLOCO 3: Recomendações Práticas de Retenção
# ------------------------------------------------------------------------------
st.subheader("3. Recomendações Estratégicas de Retenção")

st.markdown(
    f"""
1. **Migração de Contratos Mensais ({contrato_critico}):** Criar incentivos de fidelização (descontos progressivos, bônus de dados ou benefícios na migração para planos de **One Year** e **Two Year**), atacando diretamente o segmento onde ocorre a maior taxa de evasão (**{taxa_contrato_critico:.2f}%**).
2. **Acompanhamento nos Primeiros Meses (Onboarding):** Estruturar régua de relacionamento ativa nos primeiros **12 a 18 meses** de contrato, período crítico evidenciado pela diferença no tempo médio de casa.
3. **Combate à Concorrência e Revisão de Ofertas:** Como **{top_categoria}** (*{top_motivo}*) lidera os cancelamentos, monitorar ofertas e condições de aparelhos/planos da concorrência para clientes de ticket mensal mais elevado.
4. **Alerta Preventivo por Satisfação:** Acionar atendimento proativo de retenção sempre que a avaliação do cliente (`Satisfaction Score`) ficar abaixo de **3**, evitando que a insatisfação evolua para o cancelamento.
"""
)

st.divider()

# ------------------------------------------------------------------------------
# BLOCO 4: Geração e Download do Relatório em Texto (.txt)
# ------------------------------------------------------------------------------
st.subheader("4. Exportar Relatório em Texto (`.txt`)")

analista = st.session_state.get("nome_salvo", "").strip() or "Não informado"
data_geracao = datetime.now().strftime("%d/%m/%Y %H:%M")

linhas_relatorio = [
    "======================================================================",
    "DATAMELOS — RELATÓRIO EXECUTIVO DE ANÁLISE DE CHURN",
    "======================================================================",
    f"Analista responsável: {analista}",
    f"Data/Hora de geração: {data_geracao}",
    "",
    "1. RESUMO GERAL DA BASE",
    f"- Total de clientes analisados: {total_clientes}",
    f"- Clientes retidos (No): {total_retidos} ({100 - taxa_churn_geral:.2f}%)",
    f"- Clientes que cancelaram (Yes): {total_cancelados} ({taxa_churn_geral:.2f}%)",
    "",
    "2. CANCELAMENTO POR TIPO DE CONTRATO",
    *(resumo_contratos_texto if resumo_contratos_texto else ["- Coluna Contract não disponível."]),
    "",
    "3. INDICADORES COMPARATIVOS (CANCELADOS VS. RETIDOS)",
]

if tempo_cancelados is not None and tempo_retidos is not None:
    linhas_relatorio.append(
        f"- Tempo médio de casa: {tempo_cancelados:.2f} meses (Churn) vs. {tempo_retidos:.2f} meses (Ativos)"
    )
if mensalidade_cancelados is not None and mensalidade_retidos is not None:
    linhas_relatorio.append(
        f"- Mensalidade média: {mensalidade_cancelados:.2f} (Churn) vs. {mensalidade_retidos:.2f} (Ativos)"
    )
if satisfacao_cancelados is not None and satisfacao_retidos is not None:
    linhas_relatorio.append(
        f"- Satisfação média: {satisfacao_cancelados:.2f} (Churn) vs. {satisfacao_retidos:.2f} (Ativos)"
    )

linhas_relatorio.extend(
    [
        "",
        "4. PRINCIPAIS MOTIVOS DE CANCELAMENTO",
        f"- Categoria líder: {top_categoria} ({qtd_top_categoria} ocorrências)",
        f"- Motivo específico mais frequente: {top_motivo} ({qtd_top_motivo} ocorrências)",
        "",
        "5. RECOMENDAÇÕES DE NEGÓCIO",
        "- Incentivar a migração de clientes Month-to-Month para planos anuais ou bienais.",
        "- Reforçar ações de onboarding e retenção nos primeiros 18 meses de relacionamento.",
        "- Revisar ofertas comerciais e benefícios frente aos concorrentes para clientes de maior mensalidade.",
        "- Criar gatilho de retenção preventiva para clientes com Satisfaction Score <= 2.",
        "======================================================================",
    ]
)

conteudo_txt = "\n".join(linhas_relatorio)

with st.expander("Pré-visualizar conteúdo do arquivo .txt"):
    st.code(conteudo_txt, language="text")

st.download_button(
    label="Baixar Relatório Executivo (.txt)",
    data=conteudo_txt.encode("utf-8"),
    file_name="relatorio_churn_datamelos.txt",
    mime="text/plain",
)