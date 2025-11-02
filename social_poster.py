import requests
from config import SOCIAL_CHANNEL_ID, TELEGRAM_TOKEN

class SocialPoster:
    def __init__(self):
        self.channel_id = SOCIAL_CHANNEL_ID
        self.bot_token = TELEGRAM_TOKEN
    
    async def post_to_channel(self, content: str, original_url: str = None):
        """Асинхронная публикация в канал"""
        try:
            message = self._format_message(content, original_url)
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            data = {
                'chat_id': self.channel_id,
                'text': message,
                'parse_mode': 'HTML',
                'disable_web_page_preview': False
            }
            response = requests.post(url, data=data)
            return response.status_code == 200
        except Exception as e:
            print(f"Error posting to channel: {e}")
            return False
    
    def post_to_channel_sync(self, content: str, original_url: str = None) -> bool:
        """Синхронная версия публикации в канал"""
        try:
            message = self._format_message(content, original_url)
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            data = {
                'chat_id': self.channel_id,
                'text': message,
                'parse_mode': 'HTML',
                'disable_web_page_preview': False
            }
            response = requests.post(url, data=data)
            return response.status_code == 200
        except Exception as e:
            print(f"Error posting to channel: {e}")
            return False
    
    def _format_message(self, content: str, original_url: str = None) -> str:
        """Форматирует сообщение для публикации"""
        message = f"<b>📚 Выжимка статьи</b>\n\n"
        message += f"{content}\n\n"
        
        if original_url:
            message += f"🔗 <a href='{original_url}'>Читать оригинал</a>"
        
        return message