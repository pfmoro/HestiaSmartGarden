

# Héstia -🌿 Smart Garden


O Smart Garden é um sistema de monitoramento ambiental inteligente que utiliza dados de sensores (temperatura, umidade, luz) para gerar alertas personalizados. Ele integra-se com LLMs para criar mensagens contextuais e envia as notificações diretamente para o seu WhatsApp, garantindo que suas plantas e seu bem-estar estejam sempre em foco.

-----

### ✨ Funcionalidades Principais

  * **Coleta de Dados Flexível**: Obtém dados ambientais de duas fontes: uma API (ThingSpeak) ou um arquivo local em rede.
  * **Alertas Inteligentes**: Gera alertas detalhados sobre as condições das plantas (luz, umidade do solo, temperatura, umidade do ar) com base em configurações específicas.
  * **Mensagens Personalizadas com LLM**: Utiliza modelos de linguagem (Gemini ou Ollama) para criar alertas unificados e personalizados, adaptados às preferências de cada usuário.
  * **Suporte a Múltiplos Usuários**: Gerencia alertas e mensagens para diferentes usuários, cada um com suas próprias preferências e chaves de API.
  * **Agendamento Automatizado**: Scripts de agendamento para Windows e Linux permitem que o bot seja executado em intervalos regulares, de forma autônoma.
  * **Configuração Desacoplada**: A lógica de negócio é separada das configurações, que são gerenciadas por arquivos `.env`, `.csv` e `.txt` para maior flexibilidade.

### 📁 Estrutura do Projeto

A nova estrutura de pastas centraliza a maior parte da lógica na pasta `app/`, mantendo os arquivos de controle e agendamento na raiz do projeto.

```
/
├── app/
│   ├── main.py                    # Orquestrador principal do projeto
│   ├── alerts.py                  # Lógica para gerar todos os tipos de alertas
│   ├── data_collector.py          # Lógica para obter dados dos sensores
│   ├── utils.py                   # Funções utilitárias (envio de mensagem, etc.)
│   ├── llm_personalizer.py        # Módulo para interagir com os LLMs
│   ├── prompt_template.txt        # Prompt de sistema e humano para o LLM
│   ├── config_plantas.csv         # Configurações de espécies de plantas
│   ├── config_users.csv           # Configurações de usuários e chaves de API
│   ├── lembretes.csv              # Lembretes agendados para envio
│   ├── dados_completos.json       # (Opcional) Arquivo de dados de exemplo ou de rede
│
├── .env                           # Variáveis de ambiente e segredos
├── .gitignore                     # Arquivos e pastas a serem ignorados pelo Git
│
├── schedule_linux.sh              # Script para agendar a tarefa no Crontab (Linux)
├── schedule_windows.bat           # Script para agendar a tarefa no Agendador de Tarefas (Windows)
├── unschedule_linux.sh            # Script para remover o agendamento (Linux)
├── unschedule_windows.bat         # Script para remover o agendamento (Windows)
├── stop_ollama.sh                 # Script para forçar o desligamento do Ollama (Linux)
├── stop_ollama.bat                # Script para forçar o desligamento do Ollama (Windows)
│
└── README.md
```

### ⚙️ Pré-requisitos

  * **Python 3.10+**
  * **Ollama**: Servidor de LLMs rodando localmente (veja [https://ollama.com](https://ollama.com)).
  * **Google Gemini API Key**: Para usar o modelo Gemini.
  * **Callmebot WhatsApp API Keys**: Uma chave de API por usuário, obtida em [https://www.callmebot.com](https://www.callmebot.com).

### 🚀 Instalação e Configuração

1.  **Clone o repositório:**

    ```bash
    git clone [URL_DO_SEU_REPOSITORIO]
    cd [pasta_do_projeto]
    ```

2.  **Recomendação: Usando um Ambiente Virtual (Virtual Environment)**
    É altamente recomendado criar um ambiente virtual para isolar as dependências do projeto e evitar conflitos.

      * **Crie o ambiente virtual:**
        ```bash
        python -m venv venv
        ```
      * **Ative-o:**
          * No **Windows**:
            ```bash
            .\venv\Scripts\activate
            ```
          * No **Linux/macOS**:
            ```bash
            source venv/bin/activate
            ```

3.  **Instale as dependências:**

    ```bash
    pip install -r requirements.txt
    ```

4.  **Configure o ambiente:**
    Crie um arquivo `.env` na raiz do projeto com base no modelo abaixo. Preencha as variáveis com suas chaves de API e configurações.

    **.env**

    ```ini
    # MODO_EXECUCAO: 'loop' para execução única, 'scheduled' para uso com agendador
    MODO_EXECUCAO=loop

    # --- Configurações da Fonte de Dados Ambientais ---
    # Opções: 'thingspeak' ou 'network'
    DADOS_AMBIENTE_SOURCE=thingspeak
    # Caminho para o arquivo se a opção for 'network' (exemplo: 'Z:/sensores/dados.json')
    DADOS_AMBIENTE_PATH=

    # --- Configurações do ThingSpeak ---
    THINGSPEAK_CHANNEL_ID=
    THINGSPEAK_READ_API_KEY=
    FIELD_LUMINOSIDADE=
    LIMITE_INF_SOLPLENO=

    # --- Configurações dos LLMs ---
    # Chave para o modelo Gemini
    GEMINI_API_KEY=
    #Snapshot do modelo Gemini que será chamado, gemini-2.0-flash é o padrão
    GEMINI_MODEL=
    # Nome do modelo Ollama a ser usado (ex: 'llama3', 'mistral').
    # 'llama3' é o padrão se não for especificado.
    OLLAMA_MODEL=

    # --- Configurações de Lembretes ---
    # Tempo em minutos para verificar os lembretes
    DELTA_MINUTOS=15
    # Caminho para o arquivo de lembretes
    ARQUIVO_LEMBRETES=app/lembretes.csv
    ```

5.  **Configure os dados de usuários e plantas:**
    Preencha os arquivos `app/config_users.csv` e `app/config_plantas.csv` com as informações de acordo com o formato de cada um. Certifique-se de adicionar a coluna `Callmebot_API_Key` ao `config_users.csv`.

6.  **Configure o Ollama:**
    Inicie o servidor Ollama e baixe o modelo desejado (por exemplo, `llama3`):

    ```bash
    ollama run llama3
    ```

### 💻 Uso

  * **Execução Manual (Modo `loop`)**:
    Execute o `main.py` diretamente para uma verificação única.

    ```bash
    python app/main.py
    ```

  * **Execução Agendada (Modo `scheduled`)**:
    Use os scripts de agendamento para que a tarefa seja executada automaticamente em segundo plano.

      - **Windows**: `schedule_windows.bat`
      - **Linux**: `schedule_linux.sh`
      - Para desativar: use `unschedule_windows.bat` ou `unschedule_linux.sh`.

  * **Controle do Ollama**:

      - Para forçar o desligamento do servidor Ollama, use:
          - **Windows**: `stop_ollama.bat`
          - **Linux**: `stop_ollama.sh`

### 📝 Arquivos de Configuração

  * **`config_plantas.csv`**: Define as condições ideais para cada espécie de planta.
  * **`config_users.csv`**: Mapeia usuários, suas preferências de temperatura e suas chaves de API do Callmebot.
  * **`prompt_template.txt`**: Permite a personalização completa do prompt do LLM, incluindo o prompt de sistema e a estrutura do prompt humano. É um arquivo essencial para ajustar o "tom" e a "personalidade" do bot.