#!/bin/bash

# Caminho absoluto do projeto
PROJECT_DIR=$(dirname "$(realpath "$0")")
PYTHON_CMD="python3 $PROJECT_DIR/app/main.py"

# Força modo agendado no .env
sed -i 's/^MODO_EXECUCAO=.*/MODO_EXECUCAO=scheduled/' "$PROJECT_DIR/.env"

# Adiciona ao crontab para rodar a cada DELTA_MINUTOS do .env
DELTA_MINUTOS=$(grep "^DELTA_MINUTOS=" "$PROJECT_DIR/.env" | cut -d'=' -f2)
(crontab -l 2>/dev/null; echo "*/$DELTA_MINUTOS * * * * $PYTHON_CMD >> $PROJECT_DIR/app/app.log 2>&1") | crontab -

echo "✅ Tarefa agendada no Linux para rodar a cada $DELTA_MINUTOS minutos (modo scheduled)."