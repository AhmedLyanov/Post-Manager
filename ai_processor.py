import logging
from config import PROCESSING_PROMPT, OPENROUTER_API_KEY
from ai_clients.openrouter_client import OpenRouterClient
from ai_clients.models import AI_MODELS, DEFAULT_MODEL

class AIProcessor:
    def __init__(self):
        self.client = OpenRouterClient(api_key=OPENROUTER_API_KEY)
        self.models = list(AI_MODELS.values())
        self.default_model = AI_MODELS.get(DEFAULT_MODEL)

    def process_article_sync(self, article_data: dict) -> str:
        """Синхронная обработка статьи с fallback между моделями"""
        try:
            messages = self._prepare_messages(article_data)
            for model in self.models:
                logging.info(f"🔄 Пробуем модель: {model}")
                response = self.client.query(messages, model=model)
                if response:
                    logging.info(f"✅ Успешно обработано моделью {model}")
                    return response
            return "❌ Все модели не смогли обработать статью."
        except Exception as e:
            logging.error(f"AI processing error: {e}")
            return f"❌ Ошибка обработки: {str(e)}"

    def _prepare_messages(self, article_data: dict):
        """Формирует сообщения для OpenRouter"""
        title = article_data.get('title', 'Без заголовка')
        content = article_data.get('content', '')[:3000]

        system_message = {"role": "system", "content": PROCESSING_PROMPT}
        user_message = {
            "role": "user",
            "content": f"""
Создай краткую выжимку из этой статьи:
<b>{title}</b>\n

Текст:
{content}

Выведи в формате:
<b>[одно предложение]</b>
[основное описание]
[прочее описание]

Объем: 300-500 символов.
"""
        }
        return [system_message, user_message]

    def get_available_models(self):
        """Возвращает список моделей"""
        return list(AI_MODELS.keys())
