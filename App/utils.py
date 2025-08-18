# utils.py
import csv
import datetime
import requests
import os
from dotenv import load_dotenv

# -*- coding: latin-1 -*-

# Definir o caminho base para resolver paths relativos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Carregar variáveis do .env (na pasta pai)
load_dotenv(dotenv_path=os.path.join(BASE_DIR, '..', '.env'))

ARQUIVO_SENT_ALERTS = os.path.join(BASE_DIR, "sent_alerts.csv")
DELTA_MINUTOS = int(os.getenv("DELTA_MINUTOS"))

def send_whatsapp_message(phone_number, message, api_key):
    try:
        url = f"https://api.callmebot.com/whatsapp.php?phone={phone_number}&text={message}&apikey={api_key}"
        response = requests.get(url)
        if response.status_code == 200:
            print(f"✅ Mensagem enviada para {phone_number}")
        else:
            print(f"❌ Erro ao enviar para {phone_number}: {response.text}")
    except Exception as e:
        print(f"⚠️ Exceção: {e}")

def deve_enviar_agora(horario_alerta_str):
    """
    Verifica se o horário de alerta está dentro do delta de tempo atual.
    Retorna True se sim, False caso contrário.
    """
    agora = datetime.datetime.now()
    horario_agora = agora.strftime("%H:%M")

    # Calcula a diferença em minutos
    hora_evento = datetime.datetime.strptime(horario_alerta_str, "%H:%M")
    hora_agora = datetime.datetime.strptime(horario_agora, "%H:%M")
    
    diferenca = (hora_agora - hora_evento).total_seconds() / 60
    
    return 0 <= diferenca <= DELTA_MINUTOS

def ja_foi_enviado_hoje(destinatario, horario_alerta_str):
    """
    Verifica se o alerta para o destinatário e horário já foi enviado hoje.
    """
    if not os.path.exists(ARQUIVO_SENT_ALERTS):
        return False
        
    agora_str = datetime.datetime.now().strftime("%Y-%m-%d")

    # Use encoding 'latin-1' para ler o arquivo
    with open(ARQUIVO_SENT_ALERTS, 'r', newline='', encoding='latin-1') as f:
        reader = csv.DictReader(f, delimiter='|')
        for linha in reader:
            if linha['data'] == agora_str and \
               linha['hora'] == horario_alerta_str and \
               linha['destinatario'] == destinatario:
                return True
    return False

def log_alerta_enviado(destinatario, horario_alerta_str):
    """
    Registra o envio de um alerta no arquivo de log.
    """
    agora = datetime.datetime.now()
    data_str = agora.strftime("%Y-%m-%d")
    
    header_exists = os.path.exists(ARQUIVO_SENT_ALERTS) and os.path.getsize(ARQUIVO_SENT_ALERTS) > 0
    # Use encoding 'latin-1' para escrever no arquivo
    with open(ARQUIVO_SENT_ALERTS, 'a', newline='', encoding='latin-1') as f:
        writer = csv.writer(f, delimiter='|')
        if not header_exists:
            writer.writerow(['data', 'hora', 'destinatario'])
        writer.writerow([data_str, horario_alerta_str, destinatario])