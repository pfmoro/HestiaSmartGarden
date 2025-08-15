#!/bin/bash

# Encerra o processo do Ollama pelo nome
pkill ollama

# Verifica o código de retorno do comando pkill
if [ $? -eq 0 ]; then
  echo "✅ Ollama foi desligado com sucesso."
else
  echo "⚠️ Ollama nao estava em execucao ou nao foi possivel encerra-lo."
fi