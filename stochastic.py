import numpy as np
import talib
import config
import json
from log import logger
from yandex_gpt import ask_yandexgpt

def _get_stochastic_signal(high, low, close, lookback=50, prompt: str):
    min_required = max(14, lookback)
    if len(close) < min_required:
        return None

    slowk, slowd = talib.STOCH(
        high, low, close,
        fastk_period=config.FASTK,
        slowk_period=config.SLOWK,
        slowd_period=config.SLOWD
    )

    current_k = slowk[-1]
    current_d = slowd[-1]

    if np.isnan(current_k) or np.isnan(current_d):
        return None

    k_slice = slowk[-lookback:]
    d_slice = slowd[-lookback:]

    analysis_data = {
        'k_values': k_slice.tolist(),
        'd_values': d_slice.tolist(),
        'current_k': float(current_k),
        'current_d': float(current_d),
        'k_above_d_count': int(np.sum(k_slice > d_slice)),
        'oversold_count': int(np.sum(k_slice < 20)),
        'overbought_count': int(np.sum(k_slice > 80)),
        'k_trend': float(np.mean(np.diff(k_slice[-10:]))) if len(k_slice) > 10 else 0.0
    }
    # === Формируем промпт для YandexGPT ===
    prompt = f"""
    Ты — опытный биржевой аналитик, специализирующийся на криптовалюте Bitcoin (BTC). 
    У тебя большой опыт в техническом анализе и торговле по индикаторам.   
    Проанализируй предоставленные данные Stochastic Oscillator и прими торговое решение.   
    Верни ответ **только** в формате JSON:   
    {{
      "signal": "bullish" | "bearish" | "hold",
      "confidence": 0-100,
      "reason": "краткое объяснение решения (1-2 предложения)"
    }}
    Где:
    - bullish — сигнал к покупке
    - bearish — сигнал к продаже
    - hold — в остальных случаях когда в сделку лучше не входить
    - confidence — степень уверенности в торговом решении (0-100)
    - reason — краткое объяснение решения (1-2 предложения)    
    Текущие данные:
    {analysis_data}
    Верни только JSON, без дополнительных комментариев.
    """

    # === Вызываем YandexGPT ===
    gpt_answer = ask_yandexgpt(prompt, temperature=0.1, max_tokens=300)

    try:
        data = json.loads(gpt_answer)
        signal = data.get("signal")
        if signal in ["bullish", "bearish", "hold"]:
            return signal
    except:
        logger.warning(f"Не удалось распознать ответ YandexGPT: {gpt_answer}")
        return 'hold'