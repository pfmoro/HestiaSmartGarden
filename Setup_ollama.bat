@echo off
setlocal

echo --- Script de Configuração do Ollama ---

REM 1. Carregar as variáveis de ambiente do arquivo .env
if exist .env (
    for /f "tokens=*" %%a in (.env) do (
        set "%%a"
    )
    echo Variáveis de ambiente carregadas do .env.
) else (
    echo Erro: Arquivo .env não encontrado. Certifique-se de que ele está no diretório raiz.
    exit /b 1
)

REM OLLAMA_MODEL pode ter espaços em branco. O trim abaixo é para evitar isso.
set "OLLAMA_MODEL_TRIMMED=%OLLAMA_MODEL: =%"
if "%OLLAMA_MODEL_TRIMMED%"=="" (
    echo Erro: OLLAMA_MODEL não está definido no arquivo .env.
    exit /b 1
)

echo Modelo Ollama configurado no .env: %OLLAMA_MODEL%

REM 2. Verificar se o comando 'ollama' está instalado
where ollama >nul 2>nul
if %errorlevel% neq 0 (
    echo Erro: O comando 'ollama' não foi encontrado.
    echo Por favor, instale o Ollama em https://ollama.ai/download
    exit /b 1
)

REM 3. Verificar se o modelo desejado já está disponível localmente
ollama list | findstr /c:"%OLLAMA_MODEL%" >nul 2>nul
if %errorlevel% equ 0 (
    echo O modelo '%OLLAMA_MODEL%' já está disponível localmente.
) else (
    echo O modelo '%OLLAMA_MODEL%' não foi encontrado.
    set /p resposta="Deseja fazer o download do modelo agora? (s/n) "
    if /i "%resposta%"=="s" (
        echo Iniciando o download do modelo '%OLLAMA_MODEL%'...
        ollama pull "%OLLAMA_MODEL%"
    ) else (
        echo Download cancelado. O fallback para o modelo Ollama não funcionará.
        exit /b 0
    )
)

REM 4. Iniciar o servidor Ollama em segundo plano
echo Iniciando o servidor Ollama em segundo plano...
REM O 'start "" /b' inicia o comando em um novo processo em segundo plano,
REM sem abrir uma nova janela do console, permitindo que o script termine.
start "" /b ollama serve > ollama.log 2>&1

echo Servidor Ollama iniciado. Verifique o log em 'ollama.log'.
echo Setup concluído com sucesso.

endlocal

