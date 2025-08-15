# utils.py
import csv
import json
import datetime
import requests
import os
from dotenv import load_dotenv

# Definir o caminho base para resolver paths relativos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Carrega as variáveis de ambiente do arquivo .env (na pasta pai)
load_dotenv(dotenv_path=os.path.join(BASE_DIR, '..', '.env'))

ARQUIVO_LEMBRETES = os.getenv("ARQUIVO_LEMBRETES")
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

def deve_enviar(data_str, hora_str):
    agora = datetime.datetime.now()
    evento = datetime.datetime.strptime(f"{data_str} {hora_str}", "%Y-%m-%d %H:%M")
    diferenca = (evento - agora).total_seconds() / 60
    return 0 <= diferenca <= DELTA_MINUTOS

def processar_lembretes(user_configs):
    """
    Processa lembretes do arquivo CSV e envia mensagens para os usuários.
    Recebe as configurações de usuário como um argumento.
    """
    lembretes_enviados = []
    
    with open(ARQUIVO_LEMBRETES, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter="|")
        for linha in reader:
            data = linha["data"]
            hora = linha["hora"]
            nome_dest = linha["destinatario"]
            mensagem_lembrete = linha["mensagem"]

            if deve_enviar(data, hora):
                user = next((item for item in user_configs if item["Nome"] == nome_dest), None)
                if user:
                    print(f"🕒 Lembrete agendado para {nome_dest}: {mensagem_lembrete}")
                    send_whatsapp_message(user['Telefone_Celular'], mensagem_lembrete, user['Callmebot_API_Key'])
                    lembretes_enviados.append(f"Lembrete para {nome_dest} em {data} {hora}")
                else:
                    print(f"⚠️ Aviso: Destinatário '{nome_dest}' não encontrado na configuração de usuários.")
    
    return lembretes_enviados