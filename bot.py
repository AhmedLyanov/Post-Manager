import logging
import re
import threading
import telebot
from telebot.types import Message

from config import TELEGRAM_TOKEN
from parser import ArticleParser
from ai_processor import AIProcessor
from social_poster import SocialPoster


logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

class ArticleBot:
    def __init__(self):
        self.bot = telebot.TeleBot(TELEGRAM_TOKEN)
        self.parser = ArticleParser()
        self.ai_processor = AIProcessor()
        self.social_poster = SocialPoster()
        
        
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Настраивает обработчики команд"""
        
        @self.bot.message_handler(commands=['start'])
        def start_command(message: Message):
            self.start_command(message)
        
        @self.bot.message_handler(commands=['help'])
        def help_command(message: Message):
            self.help_command(message)
        
        @self.bot.message_handler(commands=['models'])
        def models_command(message: Message):
            self.models_command(message)
        
        @self.bot.message_handler(commands=['test'])
        def test_command(message: Message):
            self.test_command(message)
        
        @self.bot.message_handler(func=lambda message: True)
        def handle_message(message: Message):
            self.handle_message(message)
    
    def start_command(self, message: Message):
        """Обработчик команды /start"""
        welcome_text = """
🤖 **Бот для создания выжимок статей**

Я помогу вам создать краткие и информативные выжимки из статей!

**Как использовать:**
1. Отправьте мне ссылку на статью
2. Я прочту и проанализирую её
3. Создам структурированную выжимку
4. Опубликую результат

**Доступные команды:**
/start - начать работу
/help - помощь
/models - список доступных AI моделей
/test - тест работы AI

Просто отправьте ссылку на статью!
        """
        self.bot.reply_to(message, welcome_text, parse_mode='Markdown')
    
    def help_command(self, message: Message):
        """Обработчик команды /help"""
        help_text = """
📖 **Инструкция по использованию:**

1. **Отправка ссылки:**
   Просто скопируйте и отправьте ссылку на статью
   Пример: `https://example.com/interesting-article`

2. **Поддерживаемые сайты:**
   - Блоги и новостные сайты
   - Статьи на Medium, Habr и подобных
   - Любые сайты с текстовым контентом

3. **Ограничения:**
   - Статья должна быть доступна без регистрации
   - Размер статьи: до 4000 символов
   - Время обработки: 1-2 минуты

**Проблемы?**
Если бот не работает с каким-то сайтом - сообщите об этом!
        """
        self.bot.reply_to(message, help_text, parse_mode='Markdown')
    
    def models_command(self, message: Message):
        """Показывает доступные AI модели"""
        try:
            models = self.ai_processor.get_available_models()
            models_text = "🤖 **Доступные AI модели:**\n\n"
            
            for i, model in enumerate(models[:15], 1):
                models_text += f"{i}. `{model}`\n"
            
            models_text += f"\nВсего моделей: {len(models)}"
            models_text += "\n\nИспользуется модель по умолчанию: `openai`"
            
            self.bot.reply_to(message, models_text, parse_mode='Markdown')
            
        except Exception as e:
            self.bot.reply_to(message, f"❌ Ошибка получения списка моделей: {str(e)}")
    
    def test_command(self, message: Message):
        """Тестирует работу AI"""
        processing_msg = self.bot.reply_to(message, "🧪 Тестируем AI...")
        
        try:
            
            test_prompt = "Напиши короткое приветствие (2-3 предложения)"
            result = self.ai_processor.client.query(
                prompt=test_prompt,
                model="gpt-5-nano",
                max_tokens=100
            )
            
            if result and 'choices' in result:
                response = result['choices'][0]['message']['content']
                self.bot.edit_message_text(
                    f"✅ **Тест пройден!**\n\nAI ответил:\n{response}",
                    chat_id=processing_msg.chat.id,
                    message_id=processing_msg.message_id,
                    parse_mode='Markdown'
                )
            else:
                self.bot.edit_message_text(
                    "❌ Тест не пройден: AI не ответил",
                    chat_id=processing_msg.chat.id,
                    message_id=processing_msg.message_id
                )
                
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ Ошибка теста: {str(e)}",
                chat_id=processing_msg.chat.id,
                message_id=processing_msg.message_id
            )
    
    def handle_message(self, message: Message):
        """Обрабатывает текстовые сообщения со ссылками"""
        message_text = message.text.strip()
        
        
        if not self._is_url(message_text):
            self.bot.reply_to(
                message,
                "❌ Это не похоже на ссылку.\n\n"
                "Отправьте мне ссылку на статью в формате:\n"
                "`https://example.com/article`",
                parse_mode='Markdown'
            )
            return
        
        
        processing_msg = self.bot.reply_to(message, "🔄 **Начинаю обработку...**", parse_mode='Markdown')
        
        try:
            
            self.bot.edit_message_text(
                "📖 **Читаю статью...**",
                chat_id=processing_msg.chat.id,
                message_id=processing_msg.message_id,
                parse_mode='Markdown'
            )
            article_data = self.parser.parse_article(message_text)
            
            if not article_data or not article_data.get('success'):
                error_msg = article_data.get('error', 'Неизвестная ошибка')
                self.bot.edit_message_text(
                    f"❌ **Не удалось прочитать статью**\n\n"
                    f"Ошибка: `{error_msg}`\n\n"
                    f"Проверьте:\n"
                    f"- Доступность сайта\n"
                    f"- Корректность ссылки\n"
                    f"- Отсутствие требований регистрации",
                    chat_id=processing_msg.chat.id,
                    message_id=processing_msg.message_id,
                    parse_mode='Markdown'
                )
                return
            
            
            self.bot.edit_message_text(
                "🧠 **Анализирую содержание...**",
                chat_id=processing_msg.chat.id,
                message_id=processing_msg.message_id,
                parse_mode='Markdown'
            )
            
            def process_article():
                try:
                    summary = self.ai_processor.process_article_sync(article_data)
                    self._finish_processing(processing_msg, article_data, summary, message_text)
                except Exception as e:
                    self.bot.edit_message_text(
                        f"❌ **Ошибка анализа**\n\n{str(e)}",
                        chat_id=processing_msg.chat.id,
                        message_id=processing_msg.message_id
                    )
            
            thread = threading.Thread(target=process_article)
            thread.start()
                
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ **Критическая ошибка**\n\n`{str(e)}`",
                chat_id=processing_msg.chat.id,
                message_id=processing_msg.message_id,
                parse_mode='Markdown'
            )
    
    def _finish_processing(self, processing_msg, article_data, summary, original_url):
        """Завершает обработку и публикует результат"""
        try:
            if summary.startswith('❌'):
                self.bot.edit_message_text(
                    f"❌ **Ошибка анализа**\n\n{summary}",
                    chat_id=processing_msg.chat.id,
                    message_id=processing_msg.message_id
                )
                return
            
            
            self.bot.edit_message_text(
                "📢 **Публикую результат...**",
                chat_id=processing_msg.chat.id,
                message_id=processing_msg.message_id,
                parse_mode='Markdown'
            )
            
            success = self.social_poster.post_to_channel_sync(summary, original_url)
            
            if success:
                
                preview = summary[:300] + "..." if len(summary) > 300 else summary
                self.bot.edit_message_text(
                    f"✅ **Статья успешно обработана!**\n\n"
                    f"**Заголовок:** {article_data['title']}\n"
                    f"**Длина статьи:** {article_data['content_length']} символов\n\n"
                    f"**Превью выжимки:**\n{preview}\n\n"
                    f"📢 Опубликовано в канале!",
                    chat_id=processing_msg.chat.id,
                    message_id=processing_msg.message_id,
                    parse_mode='Markdown'
                )
            else:
                self.bot.edit_message_text(
                    "❌ **Ошибка при публикации в канал.**",
                    chat_id=processing_msg.chat.id,
                    message_id=processing_msg.message_id
                )
                
        except Exception as e:
            self.bot.edit_message_text(
                f"❌ **Ошибка завершения**\n\n`{str(e)}`",
                chat_id=processing_msg.chat.id,
                message_id=processing_msg.message_id,
                parse_mode='Markdown'
            )
    
    def _is_url(self, text: str) -> bool:
        """Проверяет, является ли текст URL"""
        url_pattern = re.compile(
            r'^https?://'  
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  
            r'localhost|'  
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  
            r'(?::\d+)?'  
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        return url_pattern.match(text) is not None
    
    def run(self):
        """Запускает бота"""
        print("🤖 Бот запущен...")
        print("Доступные команды: /start, /help, /models, /test")
        self.bot.infinity_polling()

if __name__ == '__main__':
    bot = ArticleBot()
    bot.run()