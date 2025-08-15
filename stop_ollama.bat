@echo off

:: Comando para encerrar o processo do Ollama.exe
:: /IM especifica a imagem (o nome do executável)
:: /F força o encerramento do processo
taskkill /IM ollama.exe /F

if %errorlevel% equ 0 (
    echo ✅ Ollama foi desligado com sucesso.
) else (
    echo ⚠️ Ollama nao estava em execucao ou nao foi possivel encerra-lo.
)

pause