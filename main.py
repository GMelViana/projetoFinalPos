# 1. Importa o Streamlit e as funções criadas em utils/dados.py
import streamlit as st
from utils.dados import inicializar_sessao, obter_dados

# 2. Configura o título da aba do navegador e o layout da página
st.set_page_config(
    page_title="DataMelos | Análise de Churn",
    # page_icon="",     #Criar um icone para a aba
    layout="wide",
)

# 3. Garante que 'nome_usuario' e 'df_telco' existam no st.session_state
inicializar_sessao()

# 4. Campo na sidebar para o usuário digitar seu nome e salvar automaticamente na sessão
with st.sidebar:
    st.header("Identificação")
    st.text_input(
        "Digite seu nome:",
        key="nome_usuario",
        placeholder="Ex.: Gustavo Viana",  # Nome ex. da caixa de texto
    )

# 5. Conteúdo da Página Inicial (sem saudação no topo, conforme diretriz do projeto)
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

# 6. Carrega os dados via obter_dados() (respeitando o bloco ativo em utils/dados.py)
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