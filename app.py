import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
import os
from PyPDF2 import PdfReader

# Carrega as variáveis do arquivo .env
load_dotenv()

# Configuração da página
st.set_page_config(page_title="Prof. Knowledge AI", page_icon="🎓", layout="wide")

# Inicializa o cliente OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# --- BARRA LATERAL PARA UPLOAD ---
st.sidebar.title("📚 Materiais de Apoio")
uploaded_file = st.sidebar.file_uploader("Envie um PDF para o professor ler", type="pdf")

contexto_extra = ""
if uploaded_file is not None:
    # Lendo o PDF
    pdf_reader = PdfReader(uploaded_file)
    texto_pdf = ""
    for page in pdf_reader.pages:
        texto_pdf += page.extract_text()
    contexto_extra = f"\n\nCONTEXTO ADICIONAL DO ARQUIVO:\n{texto_pdf}"
    st.sidebar.success("Arquivo lido com sucesso!")

# --- TÍTULO PRINCIPAL ---
st.title("🎓 Prof. Knowledge - Assistente Universitário")
st.markdown("Envie um PDF ou digite um tema para começarmos.")

# Sistema de Prompt (A "Personalidade")
SYSTEM_PROMPT = f"""Você é um professor universitário experiente. 
Sua tarefa é ajudar o aluno. Se houver um contexto adicional abaixo, use-o para responder.
{contexto_extra}
Sempre forneça: 1. Resumo, 2. Mapa Mental, 3. Questões, 4. Glossário."""

# Inicializa o histórico de chat
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "assistant", "content": "Olá! Sou o Prof. Knowledge. Você pode me perguntar algo sobre o arquivo que enviou ou sobre qualquer outro tema!"}
    ]

# Exibe o histórico de chat
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Área de input do usuário
if prompt := st.chat_input("Pergunte ao professor..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # Atualiza o prompt do sistema com o contexto do arquivo antes de enviar
        st.session_state.messages[0]["content"] = SYSTEM_PROMPT
        
        stream = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": m["role"], "content": m["content"]} for m in st.session_state.messages],
            stream=True,
        )
        response = st.write_stream(stream)
    
    st.session_state.messages.append({"role": "assistant", "content": response})