# llm_personalizer.py
import os
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.chat_models import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END

# Definir o caminho base para resolver paths relativos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Carrega as variáveis de ambiente do arquivo .env (na pasta pai)
load_dotenv(dotenv_path=os.path.join(BASE_DIR, '..', '.env'))

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL","gemini-2.0-flash")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

# Prompt padrão para o sistema, usado como fallback
DEFAULT_SYSTEM_PROMPT = "Você é um assistente para cuidados com o jardim. Gere alertas de temperatura e plantas."

def load_prompt_template(file_path="prompt_template.txt"):
    """
    Lê o prompt do sistema e do usuário de um arquivo de texto.
    O arquivo deve usar marcadores '---SYSTEM---' e '---HUMAN---'.
    """
    if not os.path.exists(file_path):
        print(f"Aviso: Arquivo de prompt '{file_path}' não encontrado. Usando prompt padrão.")
        return DEFAULT_SYSTEM_PROMPT, ("Dados do usuário:\n{nome}\n{temperatura_atual}\n{temp_ideal}\n{temp_calor}\n{temp_frio}\n\nAlertas de plantas:\n{alertas_plantas_json}")
    
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    system_part, human_part = content.split("---HUMAN---")
    
    return system_part.replace("---SYSTEM---", "").strip(), human_part.strip()

system_prompt, human_prompt = load_prompt_template()

prompt_template = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", human_prompt)
])

def call_gemini(state):
    """Nó do LangGraph para chamar o Gemini como modelo primário."""

    try:
        model = ChatGoogleGenerativeAI(model=GEMINI_MODEL, google_api_key=GEMINI_API_KEY)
        chain = prompt_template | model
        response = chain.invoke(state)
        return {"response": response.content, "used_llm": "Gemini"}
    except Exception as e:
        print(f"Erro na chamada do Gemini: {e}. Usando o modelo de fallback...")
        return {"response": None, "used_llm": "Gemini_failed"}

def call_ollama(state):
    """Nó do LangGraph para chamar o Ollama como modelo de fallback."""
    try:
        model = ChatOllama(model=OLLAMA_MODEL)
        chain = prompt_template | model
        response = chain.invoke(state)
        return {"response": response.content, "used_llm": "Ollama"}
    except Exception as e:
        return {"response": f"Erro no modelo local. {e}", "used_llm": "Ollama_failed"}

def decide_next_step(state):
    """Decide se continua com Gemini ou usa o fallback do Ollama."""
    if state["used_llm"] == "Gemini":
        return "end"
    else:
        return "ollama"

# Criação do grafo LangGraph
workflow = StateGraph("response")
workflow.add_node("gemini", call_gemini)
workflow.add_node("ollama", call_ollama)

workflow.add_edge("ollama", END)
workflow.add_conditional_edges(
    "gemini",
    decide_next_step,
    {
        "end": END,
        "ollama": "ollama",
    }
)

workflow.set_entry_point("gemini")
app = workflow.compile()

def generate_unified_message(temperatura_atual, pessoa_config, alertas_plantas_json):
    """
    Gera uma mensagem de alerta unificada usando a cadeia de LLMs.
    """
    try:
        inputs = {
            "nome": pessoa_config['Nome'],
            "temperatura_atual": temperatura_atual,
            "temp_ideal": pessoa_config['Temperatura_Ideal'],
            "temp_calor": pessoa_config['Temperatura_Calor'],
            "temp_frio": pessoa_config['Temperatura_Frio'],
            "alertas_plantas_json": alertas_plantas_json
        }
        result = app.invoke(inputs)
        return result['response']
    except Exception as e:
        return f"Não foi possível gerar um alerta unificado. Erro: {e}"