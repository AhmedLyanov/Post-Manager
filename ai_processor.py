from akgpt import AKGPT
from config import PROCESSING_PROMPT, DEFAULT_AI_MODEL
import asyncio

class AIProcessor:
    def __init__(self):
        self.client = AKGPT()
        self.default_model = DEFAULT_AI_MODEL
    
    async def process_article(self, article_data: dict) -> str:
        """Асинхронная обработка статьи с помощью AI"""
        try:
            content = self._prepare_content(article_data)
            summary = await self._call_akgpt(content)
            return summary
        except Exception as e:
            print(f"Error processing article with AI: {e}")
            return f"❌ Ошибка обработки: {str(e)}"
    
    def process_article_sync(self, article_data: dict) -> str:
        """Синхронная версия обработки статьи"""
        try:
            content = self._prepare_content(article_data)
            
            
            models_to_try = ["openai", "mistral", "gemini", "nova-fast"]
            
            for model in models_to_try:
                try:
                    print(f"Пробуем модель: {model}")
                    result = self.client.query(
                        prompt=content,
                        model=model,
                        system=PROCESSING_PROMPT,
                        max_tokens=600,
                        temperature=0.7
                    )
                    
                    if result and 'choices' in result:
                        return result['choices'][0]['message']['content']
                    elif result and 'text' in result:
                        return result['text']
                        
                except Exception as e:
                    print(f"Модель {model} не сработала: {e}")
                    continue
            
            return "❌ Все модели вернули ошибку. Попробуйте позже."
                
        except Exception as e:
            return f"❌ Ошибка обработки: {str(e)}"
    
    def _prepare_content(self, article_data: dict) -> str:
        """Подготавливает контент для AI"""
        title = article_data.get('title', 'Без заголовка')
        content = article_data.get('content', '')[:3000]  
        
        
        prompt = f"""
        Создай краткую выжимку из этой статьи.

        Заголовок: {title}

        Текст статьи:
        {content}

        Сделай структурированную выжимку по шаблону:
          <b>[одно предложение]</b>
          [основное описание]
          [прочее описание]

        Объем: 300-500 символов.
        """
        
        return prompt
    
    async def _call_akgpt(self, content: str) -> str:
        """Асинхронный вызов AI"""
        try:
            result = await asyncio.get_event_loop().run_in_executor(
                None, 
                lambda: self.client.query(
                    prompt=content,
                    model="openai",
                    system=PROCESSING_PROMPT,
                    max_tokens=500,
                    temperature=0.7
                )
            )
            
            if result and 'choices' in result:
                return result['choices'][0]['message']['content']
            elif result and 'text' in result:
                return result['text']
            else:
                return "❌ Не удалось обработать статью"
                
        except Exception as e:
            print(f"AKGPT error: {e}")
            return f"❌ Ошибка AI: {str(e)}"
    
    def get_available_models(self):
        """Возвращает список доступных моделей"""
        try:
            return self.client.get_available_models()
        except:
            return ["openai", "mistral", "gemini", "nova-fast"]