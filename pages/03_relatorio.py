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
##renderizar_sidebar()

# 4. Saudação no topo da página secundária
exibir_saudacao()

# 5. Título e introdução da página
st.title("Resumo e Recomendações")
st.markdown(
    "Síntese dos principais indicadores de cancelamento (**Churn**) extraídos da base carregada, "
    "com diagnóstico de negócio e exportação em arquivo texto (.txt)."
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
taxa_retencao_geral = (100 - taxa_churn_geral) if total_clientes > 0 else 0.0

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

# Cálculos específicos para o motivo 'Don't know' por contrato
qtd_dk = 0
pct_dk_sobre_churn = 0.0
pct_dk_sobre_base = 0.0
contrato_dk_lider = "Não informado"
qtd_dk_lider = 0
pct_dk_contrato = 0.0
resumo_dk_contratos_texto = []

if "Churn Reason" in df_cancelados.columns:
    df_dk = df_cancelados[
        df_cancelados["Churn Reason"].astype(str).str.strip().str.lower() == "don't know"
    ].copy()
    qtd_dk = len(df_dk)
    pct_dk_sobre_churn = (qtd_dk / total_cancelados * 100) if total_cancelados > 0 else 0.0
    pct_dk_sobre_base = (qtd_dk / total_clientes * 100) if total_clientes > 0 else 0.0

    if "Contract" in df_dk.columns and not df_dk["Contract"].dropna().empty:
        contagem_dk_cont = df_dk["Contract"].dropna().value_counts()
        contrato_dk_lider = str(contagem_dk_cont.index[0])
        qtd_dk_lider = int(contagem_dk_cont.iloc[0])
        pct_dk_contrato = (qtd_dk_lider / qtd_dk * 100) if qtd_dk > 0 else 0.0

        for contrato, qtd in contagem_dk_cont.items():
            pct_item = (int(qtd) / qtd_dk * 100) if qtd_dk > 0 else 0.0
            resumo_dk_contratos_texto.append(
                f"- {contrato}: {int(qtd)} cancelamentos ({pct_item:.2f}% dos casos 'Don't know')"
            )

analista_exibicao = "DATAMELOS.co"
data_geracao = datetime.now().strftime("%d/%m/%Y %H:%M")

# ------------------------------------------------------------------------------
# BLOCO 1: Cartões de Indicadores (KPIs)
# ------------------------------------------------------------------------------
st.subheader("1. Indicadores Gerais da Base")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total de Clientes", f"{total_clientes:,}".replace(",", "."))
col2.metric("Cancelamentos (Churn)", f"{total_cancelados:,}".replace(",", "."))
col3.metric("Taxa Geral de Churn", f"{taxa_churn_geral:.2f}%")
col4.metric("Contrato Mais Crítico", contrato_critico, f"{taxa_contrato_critico:.2f}% de churn")

st.caption(f"Analista responsável: **{analista_exibicao}** | Data/Hora de geração: **{data_geracao}**")

st.divider()

# ------------------------------------------------------------------------------
# BLOCO 2: Diagnóstico Analítico Completo
# ------------------------------------------------------------------------------
st.subheader("2. Resumo Geral e Cancelamento por Tipo de Contrato")

st.markdown(
    f"""
- **Total de clientes analisados:** **{total_clientes}**
- **Clientes retidos (No):** **{total_retidos}** (**{taxa_retencao_geral:.2f}%**)
- **Clientes que cancelaram (Yes):** **{total_cancelados}** (**{taxa_churn_geral:.2f}%**)
"""
)

if resumo_contratos_texto:
    st.markdown("**Cancelamento por tipo de contrato:**")
    st.markdown("\n".join(resumo_contratos_texto))
else:
    st.markdown("- Coluna `Contract` não disponível.")

st.subheader("3. Indicadores Comparativos (Cancelados vs. Retidos)")

comparativos_site = []
if tempo_cancelados is not None and tempo_retidos is not None:
    comparativos_site.append(
        f"- **Tempo médio de casa:** **{tempo_cancelados:.2f} meses** (Churn) vs. **{tempo_retidos:.2f} meses** (Ativos)"
    )
if mensalidade_cancelados is not None and mensalidade_retidos is not None:
    comparativos_site.append(
        f"- **Mensalidade média:** **{mensalidade_cancelados:.2f}** (Churn) vs. **{mensalidade_retidos:.2f}** (Ativos)"
    )
if satisfacao_cancelados is not None and satisfacao_retidos is not None:
    comparativos_site.append(
        f"- **Satisfação média:** **{satisfacao_cancelados:.2f}** (Churn) vs. **{satisfacao_retidos:.2f}** (Ativos)"
    )

if comparativos_site:
    st.markdown("\n".join(comparativos_site))
else:
    st.info("Colunas comparativas não disponíveis na base.")

st.subheader("4. Principais Motivos de Cancelamento")

st.markdown(
    f"""
- **Categoria líder:** **{top_categoria}** (**{qtd_top_categoria}** ocorrências)
- **Motivo específico mais frequente:** **{top_motivo}** (**{qtd_top_motivo}** ocorrências)
"""
)

# ------------------------------------------------------------------------------
# BLOCO 3: Análise Específica — Motivo "Don't know" por Tipo de Contrato
# ------------------------------------------------------------------------------
st.subheader("5. Motivo 'Don't know' por Tipo de Contrato")

if "Churn Reason" in df_cancelados.columns:
    st.markdown(
        f"""
- **Total com motivo 'Don't know':** **{qtd_dk}** (**{pct_dk_sobre_churn:.2f}%** dos cancelamentos | **{pct_dk_sobre_base:.2f}%** da base)
- **Contrato com maior concentração:** **{contrato_dk_lider}** (**{qtd_dk_lider}** ocorrências / **{pct_dk_contrato:.2f}%**)
"""
    )
    if resumo_dk_contratos_texto:
        st.markdown("\n".join(resumo_dk_contratos_texto))
    st.markdown(
        "- **Direcionamento:** **Não vale gastar energia pesada de aquisição** nesse recorte; focar em retenção de contratos mensais e melhoria do registro do motivo de saída."
    )
else:
    st.info("Coluna `Churn Reason` não encontrada na base para análise do motivo 'Don't know'.")

st.divider()

# ------------------------------------------------------------------------------
# BLOCO 4: Recomendações Práticas de Retenção
# ------------------------------------------------------------------------------
st.subheader("6. Recomendações de Negócio")

st.markdown(
    """
- Incentivar a migração de clientes Month-to-Month para planos anuais ou bienais.
- Reforçar ações de onboarding e retenção nos primeiros 18 meses de relacionamento.
- Revisar ofertas comerciais e benefícios frente aos concorrentes para clientes de maior mensalidade.
- Criar gatilho de retenção preventiva para clientes com Satisfaction Score <= 2.
"""
)

st.divider()

# ------------------------------------------------------------------------------
# BLOCO 5: Geração e Download do Relatório em Texto (.txt)
# ------------------------------------------------------------------------------
st.subheader("7. Exportar Relatório em Texto (.txt)")

analista = st.session_state.get("nome_salvo", "").strip() or "Não informado"
data_geracao = datetime.now().strftime("%d/%m/%Y %H:%M")

linhas_relatorio = [
    "======================================================================",
    "DATAMELOS — RELATÓRIO EXECUTIVO DE ANÁLISE DE CHURN",
    "======================================================================",
    f"Analista responsável: DATAMELOS.co",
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
        "5. MOTIVO 'DON'T KNOW' POR TIPO DE CONTRATO",
        f"- Total com motivo 'Don't know': {qtd_dk} ({pct_dk_sobre_churn:.2f}% dos cancelamentos | {pct_dk_sobre_base:.2f}% da base)",
        f"- Contrato com maior concentração: {contrato_dk_lider} ({qtd_dk_lider} ocorrências / {pct_dk_contrato:.2f}%)",
        *(resumo_dk_contratos_texto if resumo_dk_contratos_texto else []),
        "- Direcionamento: Baixa prioridade para esforço pesado de aquisição nesse recorte; focar em retenção de contratos mensais e melhoria do registro do motivo de saída.",
        "",
        "6. RECOMENDAÇÕES DE NEGÓCIO",
        "- Incentivar a migração de clientes Month-to-Month para planos anuais ou bienais.",
        "- Reforçar ações de onboarding e retenção nos primeiros 18 meses de relacionamento.",
        "- Revisar ofertas comerciais e benefícios frente aos concorrentes para clientes de maior mensalidade.",
        "- Criar gatilho de retenção preventiva para clientes com Satisfaction Score <= 2.",
        "======================================================================",
    ]
)

conteudo_txt = "\n".join(linhas_relatorio)

##como o relatorio do site e o baixado é o mesmo, não faz-se necessário pré-exibir
# with st.expander("Pré-visualizar conteúdo do arquivo .txt"):
#     st.code(conteudo_txt, language="text")

st.download_button(
    label="Baixar Relatório Executivo (.txt)",
    data=conteudo_txt.encode("utf-8"),
    file_name="relatorio_churn_datamelos.txt",
    mime="text/plain",
)