#importando bibliotecas necessárias
from pathlib import Path  
import pandas as pd      
import streamlit as st   

# Descobre a pasta raiz do projeto (onde está a pasta 'utils')
PASTA_PROJETO = Path(__file__).resolve().parent.parent

# Caminho completo até o arquivo telco.csv dentro da pasta do projeto
CAMINHO_CSV = PASTA_PROJETO / "telco.csv"

# Garante que nome e o arquivo estejam preenchidos
def inicializar_sessao() -> None:
    if "nome_usuario" not in st.session_state:
        st.session_state["nome_usuario"] = ""
    if "df_telco" not in st.session_state:
        st.session_state["df_telco"] = None

# Cria a Saudação
def exibir_saudacao() -> None:
    """Exibe saudação com o nome salvo na sessão"""
    nome = st.session_state.get("nome_usuario", "").strip()
    if nome:
        st.markdown(f"### Olá, **{nome}**! Seja bem-vindo(a) à **DataMelos**.")
    else:
        st.info("Dica: digite seu **nome** na barra lateral esquerda.")


@st.cache_data  # Mantém a tabela na memória para não reler o CSV
def carregar_dados(caminho: Path = CAMINHO_CSV) -> pd.DataFrame:
    """Lê o arquivo telco.csv e retorna um DataFrame do pandas."""
    return pd.read_csv(caminho)


# ==============================================================================
# USA O ARQUIVO telco.csv LOCAL
# ==============================================================================
def obter_dados(arquivo_upload=None) -> pd.DataFrame | None:
    """Retorna os dados do telco.csv a partir do arquivo local ou do upload."""
    inicializar_sessao()

    # --- INÍCIO DO BLOCO LOCAL ---
    if CAMINHO_CSV.exists():
        df = carregar_dados(CAMINHO_CSV)
        st.session_state["df_telco"] = df
        return df

    st.error(f"Arquivo local não encontrado em: {CAMINHO_CSV}")
    return None

# ==========================================================================
# USA ARQUIVO UPADO PELO USUÁRIO
# ==========================================================================
#  if arquivo_upload is not None:
## Lê o CSV enviado pelo usuário no navegador e salva na sessão
#      df_upado = pd.read_csv(arquivo_upload)
#      st.session_state["df_telco"] = df_upado
#      return df_upado
    
## Se o usuário já havia upado o arquivo antes e trocou de página, recupera da sessão
#  if st.session_state.get("df_telco") is not None:
#      return st.session_state["df_telco"]
    
## Caso ainda não tenha upado nada nesta sessão
#  return None
    