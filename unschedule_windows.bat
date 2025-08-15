@echo off
set SCRIPT_DIR=%~dp0

:: Remove a tarefa agendada
schtasks /Delete /TN "LembretesWhatsApp" /F

:: Restaura modo loop no .env
powershell -Command "(Get-Content '%SCRIPT_DIR%.env') -replace '^MODO_EXECUCAO=.*','MODO_EXECUCAO=loop' | Set-Content '%SCRIPT_DIR%.env'"

echo 🗑️ Agendamento removido e MODO_EXECUCAO restaurado para loop.
pause
