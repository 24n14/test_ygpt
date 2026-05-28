import requests
import config
from log import logger


def ask_yandexgpt(temperature: float = 0.3, max_tokens: int = 800) -> str | None:
    """
    Отправляет запрос в YandexGPT и возвращает текст ответа.
    """
    url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

    headers = {
        "Authorization": f"Api-Key {config.YANDEX_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "modelUri": f"gpt://{config.YANDEX_FOLDER_ID}/{config.YANDEX_MODEL}",
        "completionOptions": {
            "stream": False,
            "temperature": temperature,
            "maxTokens": max_tokens
        },
        "messages": [
            {
                "role": "user",
                "text": prompt
            }
        ]
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=60)
        response.raise_for_status()

        result = response.json()
        return result["result"]["alternatives"][0]["message"]["text"].strip()

    except requests.exceptions.RequestException as e:
        logger.error(f"YandexGPT request error: {e}")
        return None
    except (KeyError, IndexError) as e:
        logger.error(f"YandexGPT response parsing error: {e}")
        return None