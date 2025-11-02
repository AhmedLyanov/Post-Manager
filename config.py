import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
SOCIAL_CHANNEL_ID = os.getenv('SOCIAL_CHANNEL_ID')
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')

PROCESSING_PROMPT = """
Ты помощник для создания кратких выжимок статей.
Создай структурированную выжимку в формате:

<b>[главное предложение]</b>\n
[ключевые пункты в виде 2–3 предложений]
[краткое описание]

Объем: 300–500 символов. Язык: русский.
"""
