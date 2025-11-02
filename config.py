import os
from dotenv import load_dotenv
load_dotenv()
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
SOCIAL_CHANNEL_ID = os.getenv('SOCIAL_CHANNEL_ID')
DEFAULT_AI_MODEL = "openai"
PROCESSING_PROMPT = """


Ты помощник для создания кратких выжимок статей. Создай структурированную выжимку по шаблону:

[одно  или несколько главных предложений, заголовок]

Ключевые пункты:
- Пункт 1
- Пункт 2  
- Пункт 3

[краткое описание]

Сделай текст кратким, информативным и легко читаемым. Объем: 300-500 символов.
"""