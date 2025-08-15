@echo off
set SCRIPT_DIR=%~dp0
set APP_DIR=%SCRIPT_DIR%app
set PYTHON_CMD=python "%APP_DIR%\main.py"

:: Força modo scheduled no .env
powershell -Command "(Get-Content '%SCRIPT_DIR%.env') -replace '^MODO_EXECUCAO=.*','MODO_EXECUCAO=scheduled' | Set-Content '%SCRIPT_DIR%.env'"

:: Lê DELTA_MINUTOS do .env
for /f "tokens=2 delims==" %%a in ('findstr /B "DELTA_MINUTOS=" "%SCRIPT_DIR%.env"') do set DELTA=%%a

:: Cria a tarefa para rodar a cada DELTA minutos
schtasks /Create /SC MINUTE /MO %DELTA% /TN "LembretesJardineiroBot" /TR "%PYTHON_CMD%" /F

echo ✅ Tarefa agendada no Windows para rodar a cada %DELTA% minutos (modo scheduled).
pause