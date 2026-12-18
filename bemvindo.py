# Importa o Streamlit e a função de leitura de dados criada em utils/dados.py
import streamlit as st
from utils.dados import obter_dados

# Conteúdo da Página Inicial (sem saudação no topo)
st.title("DataMelos — Inteligência e Visualização de Dados")
st.subheader("Relatório de Cancelamento de Clientes (Churn) e Performance da Base")

st.markdown(
    """
    A **DataMelos** é uma iniciativa de análise e visualização de dados focada em transformar
    bases operacionais em decisões claras. Neste portal, você pode explorar o comportamento
    dos clientes, entender os principais fatores ligados ao **churn** (cancelamento) e acompanhar
    indicadores relevantes para o negócio.
    """
)

# Lembrete para o usuário preencher o nome e importar o arquivo na barra lateral
st.info(
    "**Como começar:** utilize a **barra lateral esquerda** para digitar o seu **nome** "
    "(ele será exibido nas próximas páginas) e realizar ou conferir a **importação da base `telco.csv`**."
)

# Carrega os dados via obter_dados() (respeitando o bloco ativo em utils/dados.py)
try:
    df = obter_dados()
    if df is not None:
        st.success(
            f"Base `telco.csv` carregada com sucesso! Total de registros: **{len(df)}** | Colunas: **{len(df.columns)}**."
        )
    else:
        st.warning(
            "Nenhuma base carregada no momento. Acesse a página de carregamento na barra lateral "
            "ou verifique o arquivo `telco.csv`."
        )
except FileNotFoundError:
    st.error("Não encontrei o arquivo `telco.csv` na pasta raiz do projeto. Verifique o nome e o caminho.")
except Exception as erro:
    st.error(f"Ocorreu um erro ao ler o `telco.csv`: {erro}")