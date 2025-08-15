# alerts.py
import json
import csv
import os
import requests
from dotenv import load_dotenv
from datetime import datetime
import llm_personalizer

# Definir o caminho base para resolver paths relativos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Carrega as variáveis de ambiente do arquivo .env (na pasta pai)
load_dotenv(dotenv_path=os.path.join(BASE_DIR, '..', '.env'))
# --- Configurações das APIs e Modelos ---
THINGSPEAK_CHANNEL_ID = os.getenv("THINGSPEAK_CHANNEL_ID")
THINGSPEAK_READ_API_KEY = os.getenv("THINGSPEAK_READ_API_KEY")
FIELD_LUMINOSIDADE = os.getenv("FIELD_LUMINOSIDADE")
LIMITE_INF_SOLPLENO = float(os.getenv("LIMITE_INF_SOLPLENO"))

def get_horas_sol_thingspeak():
    """
    Busca os dados de luminosidade das últimas 24 horas no ThingSpeak,
    calcula o número de horas de sol pleno.

    Returns:
        float: horas_sol ou 0 em caso de erro.
    """
    if not all([THINGSPEAK_CHANNEL_ID, THINGSPEAK_READ_API_KEY, FIELD_LUMINOSIDADE]):
        print("Erro: Variáveis de ambiente do ThingSpeak não configuradas.")
        return 0, 0

    url = (
        f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/fields/{FIELD_LUMINOSIDADE}.json?"
        f"api_key={THINGSPEAK_READ_API_KEY}&results=8000"
    )

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        print(f"Erro ao acessar a API do ThingSpeak: {e}")
        return 0, 0
    except json.JSONDecodeError:
        print("Erro: Resposta da API não é um JSON válido.")
        return 0, 0

    feeds = data.get('feeds', [])
    if not feeds:
        print("Aviso: Nenhuma leitura encontrada nas últimas 24 horas.")
        return 0, 0

    count_sol_pleno = 0
    primeira_data = datetime.strptime(feeds[0]['created_at'], '%Y-%m-%dT%H:%M:%SZ')
    ultima_data = datetime.strptime(feeds[-1]['created_at'], '%Y-%m-%dT%H:%M:%SZ')

    for feed in feeds:
        try:
            luminosidade = float(feed[f'field{FIELD_LUMINOSIDADE}'])
            if luminosidade >= LIMITE_INF_SOLPLENO:
                count_sol_pleno += 1
        except (ValueError, KeyError) as e:
            print(f"Aviso: Dado de luminosidade inválido. Detalhes: {e}")
            continue

    delta_tempo = ultima_data - primeira_data
    if len(feeds) > 1:
        intervalo_medio_segundos = delta_tempo.total_seconds() / (len(feeds) - 1)
        intervalo_medio_minutos = intervalo_medio_segundos / 60
    else:
        intervalo_medio_minutos = 0

    horas_sol = (count_sol_pleno * intervalo_medio_minutos) / 60

    return horas_sol, intervalo_medio_minutos

def generate_alerts_plantas(dados_json, config_plantas_csv):
    """
    Gera alertas sobre as condições ambientais para as plantas com base nos dados e configurações fornecidas.
    """
    try:
        dados_ambientais = json.loads(dados_json)
    except json.JSONDecodeError:
        return json.dumps({"erro": "Erro ao decodificar o JSON de dados ambientais."})

    alertas = {}

    config_plantas = []
    csv_reader = csv.reader(config_plantas_csv.strip().splitlines(), delimiter='|')
    next(csv_reader, None)
    for row in csv_reader:
        if len(row) == 11:
            config_plantas.append({
                'Nome_popular': row[0],
                'Temperatura_Minima': float(row[4]),
                'Temperatura_Maxima': float(row[5]),
                'Umidade_Ar_Minima': float(row[8]),
                'Umidade_Ar_Maxima': float(row[9]),
                'Aridez_Solo_Min': float(row[2]),
                'Aridez_Solo_Max': float(row[3]),
                'Luz_Ideal_Min': float(row[6]),
                'Luz_Ideal_Max': float(row[7])
            })
    
    horas_sol_pleno, _ = get_horas_sol_thingspeak()

    for planta in config_plantas:
        nome_planta = planta['Nome_popular']
        alertas[nome_planta] = {}

        temp_atual = dados_ambientais['temperatura']
        temp_min = planta['Temperatura_Minima']
        temp_max = planta['Temperatura_Maxima']
        if temp_atual < temp_min:
            alerta_temp = f"Temperatura baixa. Ideal: entre {temp_min}°C e {temp_max}°C. Atual: {temp_atual}°C."
        elif temp_atual > temp_max:
            alerta_temp = f"Temperatura alta. Ideal: entre {temp_min}°C e {temp_max}°C. Atual: {temp_atual}°C."
        else:
            alerta_temp = "Temperatura ideal."
        alertas[nome_planta]['temperatura'] = alerta_temp

        umidade_ar_atual = dados_ambientais['umidade']
        umidade_ar_min = planta['Umidade_Ar_Minima']
        umidade_ar_max = planta['Umidade_Ar_Maxima']
        if umidade_ar_atual < umidade_ar_min:
            alerta_umidade_ar = f"Umidade do ar baixa. Ideal: entre {umidade_ar_min}% e {umidade_ar_max}%. Atual: {umidade_ar_atual}%."
        elif umidade_ar_atual > umidade_ar_max:
            alerta_umidade_ar = f"Umidade do ar alta. Ideal: entre {umidade_ar_min}% e {umidade_ar_max}%. Atual: {umidade_ar_atual}%."
        else:
            alerta_umidade_ar = "Umidade do ar ideal."
        alertas[nome_planta]['umidade_ar'] = alerta_umidade_ar

        aridez_solo_atual = dados_ambientais['umidade_solo']
        aridez_solo_min = planta['Aridez_Solo_Min']
        aridez_solo_max = planta['Aridez_Solo_Max']
        if aridez_solo_atual < aridez_solo_min:
            alerta_umidade_solo = f"Umidade do solo alta. (Aridez baixa). Ideal: entre {aridez_solo_min} e {aridez_solo_max}. Atual: {aridez_solo_atual}."
        elif aridez_solo_atual > aridez_solo_max:
            alerta_umidade_solo = f"Umidade do solo baixa. (Aridez alta). Ideal: entre {aridez_solo_min} e {aridez_solo_max}. Atual: {aridez_solo_atual}."
        else:
            alerta_umidade_solo = "Umidade do solo ideal."
        alertas[nome_planta]['umidade_solo'] = alerta_umidade_solo

        if horas_sol_pleno == 0:
            alerta_luminosidade = "Não foi possível calcular as horas de sol. Verifique a conexão ou os dados do ThingSpeak."
        else:
            luz_min = planta['Luz_Ideal_Min']
            luz_max = planta['Luz_Ideal_Max']
            if horas_sol_pleno < luz_min:
                alerta_luminosidade = f"Exposição ao sol baixa. A planta recebeu {horas_sol_pleno:.2f} horas de sol nas últimas 24h. Ideal: entre {luz_min}h e {luz_max}h."
            elif horas_sol_pleno > luz_max:
                alerta_luminosidade = f"Exposição ao sol alta. A planta recebeu {horas_sol_pleno:.2f} horas de sol nas últimas 24h. Ideal: entre {luz_min}h e {luz_max}h."
            else:
                alerta_luminosidade = f"Exposição ao sol ideal. A planta recebeu {horas_sol_pleno:.2f} horas de sol nas últimas 24h."
        alertas[nome_planta]['luminosidade'] = alerta_luminosidade
    
    return json.dumps(alertas, indent=4, ensure_ascii=False)


def generate_personal_alerts(temperatura_atual, config_users_csv):
    """
    Gera alertas pessoais de temperatura usando a lógica de personalização com LLMs.
    """
    alertas_pessoais = {}
    
    config_users = []
    csv_reader = csv.reader(config_users_csv.strip().splitlines(), delimiter='|')
    next(csv_reader, None)
    for row in csv_reader:
        if len(row) == 6:
            config_users.append({
                'Nome': row[0],
                'Temperatura_Ideal': float(row[1]),
                'Temperatura_Calor': float(row[2]),
                'Temperatura_Frio': float(row[3]),
                'Telefone_Celular': row[4],
                'Callmebot_API_Key': row[5]
            })

    for user in config_users:
        mensagem_personalizada = llm_personalizer.generate_personalized_message(temperatura_atual, user)
        
        alertas_pessoais[user['Nome']] = {
            "alerta": mensagem_personalizada,
            "telefone": user['Telefone_Celular'],
            "api_key": user['Callmebot_API_Key']
        }
        
    return json.dumps(alertas_pessoais, indent=4, ensure_ascii=False)