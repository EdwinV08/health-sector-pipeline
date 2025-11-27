"""
Scraper de noticias del sector salud colombiano
Sin API keys - usa web scraping público
"""

import requests
from bs4 import BeautifulSoup
import feedparser
from datetime import datetime, timedelta
import json
import time
from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HealthNewsScraper:
    def __init__(self, sources_file: str = "data/sources.json"):
        with open(sources_file, 'r', encoding='utf-8') as f:
            self.sources = json.load(f)
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
    def scrape_consultor_salud(self) -> List[Dict]:
        """Scrape de ConsultorSalud.com mediante RSS"""
        news = []
        try:
            feed = feedparser.parse('https://consultorsalud.com/feed/')
            cutoff_date = datetime.now() - timedelta(days=7)
            
            for entry in feed.entries[:20]:  # Últimas 20 noticias
                pub_date = datetime(*entry.published_parsed[:6])
                if pub_date >= cutoff_date:
                    news.append({
                        'title': entry.title,
                        'url': entry.link,
                        'date': pub_date.strftime('%Y-%m-%d'),
                        'summary': entry.summary[:300] if hasattr(entry, 'summary') else '',
                        'source': 'Consultor Salud',
                        'category': 'general'
                    })
            logger.info(f"✓ Consultor Salud: {len(news)} noticias")
        except Exception as e:
            logger.error(f"Error en Consultor Salud: {e}")
        return news
    
    def scrape_adres(self) -> List[Dict]:
        """Scrape página de noticias ADRES"""
        news = []
        try:
            url = "https://www.adres.gov.co/sala-de-prensa/noticias"
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Adaptable según estructura de ADRES
            articles = soup.find_all('article', limit=10) or soup.find_all('div', class_='noticia', limit=10)
            
            for article in articles:
                title_tag = article.find('h2') or article.find('h3') or article.find('a')
                if title_tag:
                    title = title_tag.get_text(strip=True)
                    link = article.find('a')
                    url_article = link['href'] if link and 'href' in link.attrs else ''
                    if url_article and not url_article.startswith('http'):
                        url_article = 'https://www.adres.gov.co' + url_article
                    
                    news.append({
                        'title': title,
                        'url': url_article,
                        'date': datetime.now().strftime('%Y-%m-%d'),
                        'summary': '',
                        'source': 'ADRES',
                        'category': 'flujo_recursos'
                    })
            logger.info(f"✓ ADRES: {len(news)} noticias")
        except Exception as e:
            logger.error(f"Error en ADRES: {e}")
        return news
    
    def scrape_minsalud(self) -> List[Dict]:
        """Scrape noticias MinSalud"""
        news = []
        try:
            url = "https://www.minsalud.gov.co/Paginas/Inicio.aspx"
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Buscar enlaces a noticias
            news_links = soup.find_all('a', href=True, limit=15)
            
            for link in news_links:
                href = link['href']
                text = link.get_text(strip=True)
                if len(text) > 30 and ('salud' in text.lower() or 'reforma' in text.lower()):
                    news.append({
                        'title': text[:200],
                        'url': href if href.startswith('http') else f"https://www.minsalud.gov.co{href}",
                        'date': datetime.now().strftime('%Y-%m-%d'),
                        'summary': '',
                        'source': 'MinSalud',
                        'category': 'regulacion'
                    })
            logger.info(f"✓ MinSalud: {len(news)} noticias")
        except Exception as e:
            logger.error(f"Error en MinSalud: {e}")
        return news
    
    def scrape_all(self) -> List[Dict]:
        """Ejecuta todos los scrapers"""
        all_news = []
        
        logger.info("🔄 Iniciando scraping de fuentes...")
        
        all_news.extend(self.scrape_consultor_salud())
        time.sleep(2)  # Rate limiting
        
        all_news.extend(self.scrape_adres())
        time.sleep(2)
        
        all_news.extend(self.scrape_minsalud())
        
        # Eliminar duplicados por título
        seen_titles = set()
        unique_news = []
        for news_item in all_news:
            if news_item['title'] not in seen_titles:
                seen_titles.add(news_item['title'])
                unique_news.append(news_item)
        
        logger.info(f"✅ Total noticias únicas: {len(unique_news)}")
        return unique_news
    
    def save_news(self, news: List[Dict], filename: str = "data/raw/news.json"):
        """Guarda noticias en JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump({
                'scraped_at': datetime.now().isoformat(),
                'count': len(news),
                'news': news
            }, f, ensure_ascii=False, indent=2)
        logger.info(f"💾 Noticias guardadas en {filename}")


if __name__ == "__main__":
    scraper = HealthNewsScraper()
    news = scraper.scrape_all()
    scraper.save_news(news)