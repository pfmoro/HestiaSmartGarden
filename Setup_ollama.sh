#!/bin/bash

# Define que o script deve parar a execução se um comando falhar
set -e

echo "--- Script de Configuração do Ollama ---"

# 1. Carregar as variáveis de ambiente do arquivo .env
# O 'source' lê e executa o conteúdo do arquivo, tornando as variáveis disponíveis.
if [ -f .env ]; then
    source .env
    echo "Variáveis de ambiente carregadas do .env."
else
    echo "Erro: Arquivo .env não encontrado. Certifique-se de que ele está no diretório raiz."
    exit 1
fi

# 2. Verificar se o comando 'ollama' está instalado
if ! command -v ollama &> /dev/null; then
    echo "Erro: O comando 'ollama' não foi encontrado."
    echo "Por favor, instale o Ollama em https://ollama.ai/download"
    exit 1
fi

# 3. Verificar se a variável OLLAMA_MODEL está definida
if [ -z "$OLLAMA_MODEL" ]; then
    echo "Erro: OLLAMA_MODEL não está definido no arquivo .env."
    exit 1
fi

echo "Modelo Ollama configurado no .env: $OLLAMA_MODEL"

# 4. Verificar se o modelo desejado já está disponível localmente
if ollama list | grep -q "$OLLAMA_MODEL"; then
    echo "O modelo '$OLLAMA_MODEL' já está disponível localmente."
else
    echo "O modelo '$OLLAMA_MODEL' não foi encontrado."
    read -p "Deseja fazer o download do modelo agora? (y/n) " -n 1 -r
    echo    # Move para uma nova linha
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Iniciando o download do modelo '$OLLAMA_MODEL'..."
        ollama pull "$OLLAMA_MODEL"
    else
        echo "Download cancelado. O fallback para o modelo Ollama não funcionará."
        exit 0
    fi
fi

# 5. Iniciar o servidor Ollama
echo "Iniciando o servidor Ollama em background..."
# O comando 'ollama serve' é um processo de longa duração.
# O 'nohup' e '&' permitem que ele rode em segundo plano,
# para que o script possa ser concluído. O output é redirecionado
# para um arquivo 'ollama.log'.
nohup ollama serve > ollama.log 2>&1 &
echo "Servidor Ollama iniciado. Verifique o log em 'ollama.log'."
echo "Setup concluído com sucesso."


