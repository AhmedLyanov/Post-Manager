import requests
import json
import logging
from typing import List, Dict, Optional

class OpenRouterClient:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.api_url = "https://openrouter.ai/api/v1/chat/completions"
        self.session = requests.Session()
        self.session.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    def query(self, messages: List[Dict[str, str]], model: str, max_tokens: int = 700, temperature: float = 0.7) -> Optional[str]:
        try:
            response = self.session.post(
                self.api_url,
                data=json.dumps({
                    "model": model,
                    "messages": messages,
                    "max_tokens": max_tokens,
                    "temperature": temperature
                }),
                timeout=60
            )
            response.raise_for_status()
            data = response.json()
            return data['choices'][0]['message']['content']
        except Exception as e:
            logging.error(f"[OpenRouter] Ошибка запроса к {model}: {e}")
            return None
