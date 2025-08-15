# main.py
import json
import os
import csv
from dotenv import load_dotenv
import alerts
import data_collector
import utils
import llm_personalizer

# Definir o caminho base para resolver paths relativos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Carrega as variáveis de ambiente do arquivo .env (na pasta pai)
load_dotenv(dotenv_path=os.path.join(BASE_DIR, '..', '.env'))

def main():
    """
    Função principal que orquestra todo o fluxo do sistema.
    """
    print("Iniciando a verificação de alertas...")

    # Obtém os dados ambientais da fonte configurada (ThingSpeak ou rede)
    dados_ambientais = data_collector.obter_dados_ambiente()

    if not dados_ambientais:
        print("Não foi possível obter os dados ambientais. Encerrando.")
        return

    # Lê os arquivos de configuração
    try:
        with open("config_plantas.csv", "r") as f:
            config_plantas_csv = f.read()
        
        with open("config_users.csv", "r") as f:
            config_users_csv = f.read()

    except FileNotFoundError as e:
        print(f"Erro: Arquivo de configuração não encontrado. {e}")
        return

    # Gera alertas das plantas
    print("\n--- Gerando alertas para as plantas ---")
    alertas_plantas_json = alerts.generate_alerts_plantas(json.dumps(dados_ambientais), config_plantas_csv)
    print("Alertas brutos das plantas gerados.")
    
    # Gera e envia alertas unificados para cada usuário
    print("\n--- Gerando e enviando alertas unificados ---")
    
    # Lê a configuração de usuários
    user_configs_list = []
    csv_reader = csv.reader(config_users_csv.strip().splitlines(), delimiter='|')
    next(csv_reader, None)
    for row in csv_reader:
        if len(row) == 6:
            user_configs_list.append({
                'Nome': row[0],
                'Temperatura_Ideal': float(row[1]),
                'Temperatura_Calor': float(row[2]),
                'Temperatura_Frio': float(row[3]),
                'Telefone_Celular': row[4],
                'Callmebot_API_Key': row[5]
            })

    temperatura_atual = dados_ambientais['temperatura']
    for user_config in user_configs_list:
        print(f"Gerando alerta unificado para {user_config['Nome']}...")
        mensagem_unificada = llm_personalizer.generate_unified_message(temperatura_atual, user_config, alertas_plantas_json)
        
        print(f"Enviando mensagem para {user_config['Nome']}...")
        utils.send_whatsapp_message(user_config['Telefone_Celular'], mensagem_unificada, user_config['Callmebot_API_Key'])
    
    # Processa e envia lembretes agendados
    print("\n--- Processando lembretes agendados ---")
    utils.processar_lembretes(user_configs_list)


if __name__ == "__main__":
    MODO_EXECUCAO = os.getenv("MODO_EXECUCAO", "loop")
    
    if MODO_EXECUCAO == "loop":
        main()
    elif MODO_EXECUCAO == "scheduled":
        main()