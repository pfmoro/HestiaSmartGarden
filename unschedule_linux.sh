#!/bin/bash

PROJECT_DIR=$(dirname "$(realpath "$0")")
PYTHON_CMD="python3 $PROJECT_DIR/main.py"

# Remove linhas contendo o comando do main.py
crontab -l | grep -v "$PYTHON_CMD" | crontab -

# Restaura modo loop no .env
sed -i 's/^MODO_EXECUCAO=.*/MODO_EXECUCAO=loop/' "$PROJECT_DIR/.env"

echo "🗑️ Agendamento removido e MODO_EXECUCAO restaurado para loop."
