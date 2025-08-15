# data_collector.py

import os
import json
import requests
import shutil
from dotenv import load_dotenv

# Definir o caminho base para resolver paths relativos
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Carrega as variáveis de ambiente do arquivo .env (na pasta pai)
load_dotenv(dotenv_path=os.path.join(BASE_DIR, '..', '.env'))

def obter_dados_ambiente():
    """
    Obtém os dados ambientais da fonte configurada no .env.

    Retorna:
        dict: Dicionário com os dados ambientais ou None em caso de erro.
    """
    fonte = os.getenv("DADOS_AMBIENTE_SOURCE")
    caminho_local = "dados_completos.json" # Caminho onde o arquivo será salvo/lido

    if fonte == "thingspeak":
        print("Obtendo dados do ThingSpeak...")
        try:
            channel_id = os.getenv("THINGSPEAK_CHANNEL_ID")
            api_key = os.getenv("THINGSPEAK_READ_API_KEY")

            # URL da API para a última leitura de múltiplos campos
            url = f"https://api.thingspeak.com/channels/{channel_id}/feeds/last.json?api_key={api_key}"
            
            response = requests.get(url)
            response.raise_for_status()
            data = response.json()

            # Extrair os dados relevantes e criar o dicionário no formato esperado
            dados_ambientais = {
                "temperatura": float(data.get("field1", 0)),
                "umidade": float(data.get("field2", 0)),
                "umidade_solo": float(data.get("field3", 0))
            }

            print("Dados obtidos do ThingSpeak com sucesso.")
            # Salva o resultado no arquivo local para consistência
            with open(caminho_local, "w") as f:
                json.dump(dados_ambientais, f)

            return dados_ambientais

        except Exception as e:
            print(f"Erro ao obter dados do ThingSpeak: {e}")
            return None

    elif fonte == "network":
        print("Copiando arquivo da rede...")
        try:
            caminho_rede = os.getenv("DADOS_AMBIENTE_PATH")
            shutil.copy(caminho_rede, caminho_local)
            
            with open(caminho_local, "r") as f:
                dados_ambientais = json.load(f)

            print("Arquivo copiado da rede com sucesso.")
            return dados_ambientais
            
        except FileNotFoundError:
            print(f"Erro: O arquivo de rede em '{caminho_rede}' não foi encontrado.")
            return None
        except Exception as e:
            print(f"Erro ao copiar arquivo da rede: {e}")
            return None

    else:
        print("Fonte de dados inválida. Por favor, configure DADOS_AMBIENTE_SOURCE no .env para 'thingspeak' ou 'network'.")
        return None

# main.py (Exemplo de como usar)
# import data_collector
# ...
# dados_ambientais = data_collector.obter_dados_ambiente()
# if dados_ambientais:
#    # Continue a lógica do programa
# else:
#    print("Não foi possível obter os dados ambientais. Encerrando.")