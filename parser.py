import requests
from bs4 import BeautifulSoup
import re

class ArticleParser:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def parse_article(self, url: str) -> dict:
        """Парсит статью по URL"""
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            if response.status_code != 200:
                return {'success': False, 'error': f'HTTP {response.status_code}'}
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            
            title = self._extract_title(soup)
            description = self._extract_description(soup)
            
            
            content = self._extract_content(soup)
            
            return {
                'title': title,
                'description': description,
                'content': content,
                'url': url,
                'success': True,
                'content_length': len(content)
            }
                    
        except requests.Timeout:
            return {'success': False, 'error': 'Timeout'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _extract_title(self, soup):
        """Извлекает заголовок статьи"""
        title_selectors = [
            'h1',
            '.article-title',
            '.post-title',
            '.entry-title',
            '[class*="title"]',
            'title'
        ]
        
        for selector in title_selectors:
            elements = soup.select(selector) if '.' in selector or '[' in selector else [soup.find(selector)]
            for element in elements:
                if element and element.get_text().strip():
                    text = element.get_text().strip()
                    if len(text) > 10 and len(text) < 200:
                        return text
        
        
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.get_text().strip()
        
        return "Без заголовка"
    
    def _extract_description(self, soup):
        """Извлекает описание статьи"""
        meta_description = soup.find('meta', attrs={'name': 'description'})
        if meta_description and meta_description.get('content'):
            return meta_description.get('content').strip()
        
        meta_og = soup.find('meta', attrs={'property': 'og:description'})
        if meta_og and meta_og.get('content'):
            return meta_og.get('content').strip()
        
        return ""
    
    def _extract_content(self, soup):
        """Извлекает основной контент статьи"""
        
        for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
            element.decompose()
        
        
        content_selectors = [
            'article',
            '.article-content',
            '.post-content',
            '.entry-content',
            '.content',
            'main',
            '.post',
            '.article',
            '[class*="content"]',
            '[class*="article"]',
            '[class*="post"]'
        ]
        
        for selector in content_selectors:
            elements = soup.select(selector)
            for element in elements:
                if element:
                    text = element.get_text()
                    if len(text) > 200:  
                        return self._clean_text(text)
        
        
        body = soup.find('body')
        if body:
            return self._clean_text(body.get_text())
        
        return self._clean_text(soup.get_text())
    
    def _clean_text(self, text: str) -> str:
        """Очищает текст от лишних пробелов и символов"""
        
        text = re.sub(r'\s+', ' ', text)
        
        text = re.sub(r'[^\w\s\.\,\!\?\:\-\(\)]', '', text)
        return text.strip()