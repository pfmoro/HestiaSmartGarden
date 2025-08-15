# Importações atualizadas para LangChain v0.2.x
from langchain_community.chat_models import ChatOllama
#from langchain_community.tools.python.tool import PythonREPL
#from langchain.tools.python.tool import PythonREPL  # 
from langchain_experimental.tools.python.tool import PythonREPL  # 
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import Tool
import subprocess
import os
# --- Configuração do Ambiente ---
nome_do_bat ="Ollama_serve_qwen2_1.5b.bat"
caminho_completo_bat = os.path.join(os.getcwd(), nome_do_bat)

subprocess.Popen(f'start cmd /k call "{caminho_completo_bat}"', shell=True)

# --- Configuração do LLM (ChatOllama é preferível para agentes) ---
# Certifique-se de que o nome do modelo está correto ('qwen2:1.5b' ou 'qwen-2:1.5b')
llm = ChatOllama(base_url="http://localhost:8080", model="qwen2:1.5b") # OU model="qwen2:1.5b"

# --- Ferramenta Python REPL ---
python_repl_tool = Tool(
    name="Python REPL",
    func=PythonREPL().run,
    description="Executar código Python em um REPL. Use esta ferramenta para calcular ou processar dados."
)

# --- Configuração do Agente (usando a nova abordagem com create_react_agent) ---
tools = [python_repl_tool]

# Definir um prompt template para o agente
# Este prompt é um exemplo básico e pode precisar de ajustes
prompt_template_str = """
Você é um assistente útil.
Você tem acesso às seguintes ferramentas:

{tools}

Use o formato de ReAct para responder às perguntas:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought: {agent_scratchpad}
"""
prompt = PromptTemplate.from_template(prompt_template_str)

# Criar o agente ReAct
agent_runnable = create_react_agent(llm, tools, prompt)

# Criar o AgentExecutor
agent_executor = AgentExecutor(agent=agent_runnable, tools=tools, verbose=True)

# --- Executar o Agente ---
print("Executando o agente...")
result = agent_executor.invoke({"input": "Qual é a capital da França?"})

# A saída dos novos agentes é um dicionário, o resultado está em 'output'
print("\nResultado:")
print(result['output'])