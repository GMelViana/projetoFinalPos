#   Importa o Streamlit e as funções criadas em utils/dados.py
import streamlit as st
from utils.dados import renderizar_sidebar

# Configura o título da aba do navegador e o layout da página
st.set_page_config(
    page_title="DataMelos | Análise de Churn",
    # page_icon="",     #Criar um icone para a aba
    layout="wide",
)

# Renderiza a sidebar (nome na sessão + área de importação logo abaixo)
renderizar_sidebar()

# Define as páginas e os títulos exibidos na barra lateral
pg_bem_vindo = st.Page("bemvindo.py", title="Bem-Vindo", default=True)
pg_tabelas = st.Page("pages/01_tabelas.py", title="Tabelas")
pg_graficos = st.Page("pages/02_graficos.py", title="Gráficos")
pg_relatorio = st.Page("pages/03_relatorio.py", title="Relatório Executivo")

# Configura e executa a navegação entre as páginas
navegacao = st.navigation(
    {
        "Navegação": [pg_bem_vindo, pg_tabelas, pg_graficos, pg_relatorio]
    }
)
navegacao.run()