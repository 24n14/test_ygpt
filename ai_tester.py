import requests
import pandas as pd
import json
import config
from log import logger
from datetime import datetime
from strategy.stochastic import _get_stochastic_signal
from yandex_gpt import ask_yandexgpt

# ===================== НАСТРОЙКИ =====================
YANDEX_API_KEY = config.YANDEX_API_KEY
FOLDER_ID = config.YANDEX_FOLDER_ID
MODEL_URI = "gpt://b1g01e2qjvv4dahk565j/yandexgpt-lite"  # или yandexgpt/latest


# ===================== ФУНКЦИЯ ЗАГРУЗКИ СВЕЧЕЙ =====================
def get_candles(symbol, interval, limit, category="linear"):
    url = "https://api.bybit.com/v5/market/kline"
    params = {
        "symbol": symbol,
        "interval": interval,
        "limit": limit,
        "category": category
    }
    response = requests.get(url, params=params)
    data = response.json()

    try:
        response = requests.get(url, params=params)
        data = response.json()

        if data['retCode'] == 0:
            klines = data['result']['list']
            df = pd.DataFrame(klines, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', 'turnover'])
            df['timestamp'] = pd.to_datetime(df['timestamp'].astype(float), unit='ms')
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype(float)
            df = df.sort_values('timestamp')
            return df
        else:
            logger.warning(f"Ошибка API: {data}")
            return None
    except Exception as e:
        logger.warning(f"Ошибка запроса: {e}")
        return None


    # ===================== ОТПРАВКА В YANDEX GPT =====================
    #  вызываем фунцию sk_yandexgpt и функцию _get_stochastic_signal(prompt: str)
    _get_stochastic_signal(prompt: str) ->str | None
    ask_yandexgpt(temperature: float = 0.3, max_tokens: int = 800) -> str | None



# ===================== ГЛАВНЫЙ ТЕСТ =====================
if __name__ == "__main__":
    try:
        candles = get_candles(limit=50)
        logger.info("Загружаем свечи...")

        analysis_data = _get_stochastic_signal(candles)
        logger.info("Загружаем свечи...")("Считаем Stochastic...")

        result = ask_yandex_gpt(analysis_data)
        logger.info("Загружаем свечи...")("Считаем Stochastic...")("Отправляем в YandexGPT...")

    try:
        answer = result["result"]["alternatives"][0]["message"]["text"]
        print("\nОтвет YandexGPT:")
        print(answer)
    except Exception as e:
        print("Ошибка:", result)