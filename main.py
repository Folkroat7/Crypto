import requests
import json
import sys
import os

def load_config():
    config_path = 'config.json'
    if not os.path.exists(config_path):
        print('Файл конфиг не найден')
        sys.exit

    with open(config_path, 'r') as f:
        return json.load(f)
    
def fetch_data(config):
    params = {
        "ids": config["coins"],
        "vs_currencies": config["currency"],
        "include_24hr_change": 'true'
    }

    try:
        response = requests.get(config["api_url"], params = params, timeout = config["timeout"])
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f'Ошибка обращения к API: {e}')
        return None
    
def data_processing(data):
    if not data:
        return []
    
    processed_data = []
    for coin_id, value in data.items():
        price = value.get('usd', 0)
        changed_in_24h = value.get('usd_24h_change', 0)

        processed_data.append({
            "coin": coin_id.capitalize(),
            "price_usd": price,
            "change_24h": round(changed_in_24h, 2),
            "status": "Up" if changed_in_24h > 0 else "Down"
        })

    processed_data.sort(key=lambda x: x["price_usd"], reverse=True)
    return processed_data

def main():
    config = load_config()
    print(f'Получение данных с API: {config["api_url"]}')

    raw_data = fetch_data(config)
    if not raw_data:
        print("Не удалось получить данные")
        sys.exit(1)
    result = data_processing(raw_data)

    with open(config['output_file'], "w") as f:
        json.dump(result, f, indent=4)
        print("Завершено успешно")

if __name__ == "__main__":
    main()
