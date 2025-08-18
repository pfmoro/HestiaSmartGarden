# main.py
import json
import os
import csv
import time
from dotenv import load_dotenv
import alerts
import data_collector
import utils
import llm_personalizer
from datetime import datetime

# Definir o caminho base para resolver paths relativos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Carrega as variáveis de ambiente do arquivo .env (na pasta pai)
load_dotenv(dotenv_path=os.path.join(BASE_DIR, '..', '.env'))

# Lê a nova variável de ambiente para o modo loop
LOOP_SLEEP_SECONDS = int(os.getenv("LOOP_SLEEP_SECONDS", 60))

def main():
    """
    Função principal que orquestra todo o fluxo do sistema.
    """
    print("Iniciando a verificação de alertas...")

    # Obtém os dados ambientais da fonte configurada
    dados_ambientais = data_collector.obter_dados_ambiente()

    if not dados_ambientais:
        print("Não foi possível obter os dados ambientais. Encerrando.")
        return

    # Lê os arquivos de configuração com encoding 'latin-1'
    try:
        with open(os.path.join(BASE_DIR, "config_plantas.csv"), "r", encoding='latin-1') as f:
            config_plantas_csv = f.read()
        
        with open(os.path.join(BASE_DIR, "config_users.csv"), "r", encoding='latin-1') as f:
            config_users_csv = f.read()

    except FileNotFoundError as e:
        print(f"Erro: Arquivo de configuração não encontrado. {e}")
        return

    # Gera alertas das plantas
    print("\n--- Gerando alertas para as plantas ---")
    alertas_plantas_json = alerts.generate_alerts_plantas(json.dumps(dados_ambientais), config_plantas_csv)
    print("Alertas brutos das plantas gerados.")

    # Lê a configuração de usuários
    user_configs_list = []
    csv_reader = csv.reader(config_users_csv.strip().splitlines(), delimiter='|')
    next(csv_reader, None)
    for row in csv_reader:
        if len(row) == 7:
            user_configs_list.append({
                'Nome': row[0],
                'Temperatura_Ideal': float(row[1]),
                'Temperatura_Calor': float(row[2]),
                'Temperatura_Frio': float(row[3]),
                'Horarios_Alerta': [h.strip() for h in row[4].split(',')],
                'Telefone_Celular': row[5],
                'Callmebot_API_Key': row[6]
            })

    temperatura_atual = dados_ambientais['temperatura']
    for user_config in user_configs_list:
        nome_usuario = user_config['Nome']
        for horario_alerta in user_config['Horarios_Alerta']:
            if utils.deve_enviar_agora(horario_alerta) and not utils.ja_foi_enviado_hoje(nome_usuario, horario_alerta):
                print(f"Gerando alerta unificado para {nome_usuario} (horário agendado: {horario_alerta})...")
                mensagem_unificada = llm_personalizer.generate_unified_message(temperatura_atual, user_config, alertas_plantas_json)
                
                print(f"Enviando mensagem para {nome_usuario}...")
                utils.send_whatsapp_message(user_config['Telefone_Celular'], mensagem_unificada, user_config['Callmebot_API_Key'])
                utils.log_alerta_enviado(nome_usuario, horario_alerta)
                
            else:
                print(f"Condição de envio para {nome_usuario} em {horario_alerta} não atendida. Pulando envio.")

if __name__ == "__main__":
    MODO_EXECUCAO = os.getenv("MODO_EXECUCAO", "loop")
    if MODO_EXECUCAO == "loop":
        print(f"Executando em modo de loop contínuo. Verificando a cada {LOOP_SLEEP_SECONDS} segundos...")
        while True:
            main()
            time.sleep(LOOP_SLEEP_SECONDS)
    elif MODO_EXECUCAO == "scheduled":
        print("Executando em modo agendado. O script rodará uma vez e irá encerrar.")
        main()