"""
Analizador de noticias del sector salud
Clasifica por eje y asigna nivel de impacto
"""

import json
import re
from typing import List, Dict
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HealthNewsAnalyzer:
    def __init__(self, master_prompt_file: str = "prompts/master_prompt.md"):
        # Palabras clave por eje
        self.keywords = {
            'flujo_recursos': [
                'adres', 'giro', 'billones', 'upc', 'presupuesto', 'recursos',
                'financiamiento', 'déficit', 'superávit', 'liquidez', 'pagos',
                'eps', 'ips', 'deuda', 'mora', 'contributivo', 'subsidiado'
            ],
            'acceso_terapias': [
                'invima', 'pbs', 'medicamentos', 'terapias', 'registro sanitario',
                'iets', 'mipres', 'tecnologías', 'evaluación', 'inclusión',
                'autorización', 'cobertura', 'tratamiento', 'fármaco'
            ],
            'regulacion_precios': [
                'precios', 'cnpmdm', 'sismed', 'sic', 'sanción', 'sobreprecio',
                'margen', 'techo', 'regulación', 'control', 'multa',
                'precio máximo', 'comercialización', 'mayorista'
            ]
        }
        
        # Palabras de impacto
        self.impact_keywords = {
            'high_positive': ['récord', 'histórico', 'aumentó', 'mejoró', 'incremento'],
            'high_negative': ['crisis', 'déficit', 'sanción', 'multa', 'recorte', 'reducción'],
            'moderate': ['ajuste', 'modificación', 'actualización', 'cambio']
        }
    
    def classify_by_axis(self, news_item: Dict) -> List[str]:
        """Clasifica una noticia en uno o más ejes"""
        text = f"{news_item.get('title', '')} {news_item.get('summary', '')}".lower()
        axes = []
        
        for axis, keywords in self.keywords.items():
            matches = sum(1 for keyword in keywords if keyword in text)
            if matches >= 2:  # Al menos 2 palabras clave
                axes.append(axis)
        
        # Si no coincide con ninguno, clasificar como general
        if not axes:
            axes.append('general')
        
        return axes
    
    def assess_impact(self, news_item: Dict) -> str:
        """Asigna nivel de impacto: alto_positivo, alto_negativo, moderado, bajo"""
        text = f"{news_item.get('title', '')} {news_item.get('summary', '')}".lower()
        
        # Buscar palabras de alto impacto negativo
        for keyword in self.impact_keywords['high_negative']:
            if keyword in text:
                return 'alto_negativo'
        
        # Buscar palabras de alto impacto positivo
        for keyword in self.impact_keywords['high_positive']:
            if keyword in text:
                return 'alto_positivo'
        
        # Buscar palabras de impacto moderado
        for keyword in self.impact_keywords['moderate']:
            if keyword in text:
                return 'moderado'
        
        return 'bajo'
    
    def extract_numbers(self, text: str) -> List[str]:
        """Extrae cifras relevantes del texto"""
        # Buscar billones, millones, porcentajes
        patterns = [
            r'\$?\d+[.,]?\d*\s*(billones?|millones?|mil millones)',
            r'\d+[.,]?\d*\s*%',
            r'\$\d+[.,]?\d*'
        ]
        
        numbers = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            numbers.extend(matches)
        
        return numbers[:5]  # Máximo 5 cifras
    
    def generate_insight(self, news_item: Dict) -> str:
        """Genera insight básico para la noticia"""
        impact = news_item.get('impact_level', 'bajo')
        axes = news_item.get('axes', [])
        
        insights_templates = {
            'alto_positivo': "Esta noticia representa una mejora significativa en {eje}. Se recomienda monitorear continuidad de esta tendencia.",
            'alto_negativo': "Alerta: Esta noticia indica un deterioro importante en {eje}. Requiere acción inmediata.",
            'moderado': "Cambio moderado en {eje} que requiere seguimiento y posibles ajustes operativos.",
            'bajo': "Información de contexto sobre {eje} sin impacto material inmediato."
        }
        
        template = insights_templates.get(impact, insights_templates['bajo'])
        main_axis = axes[0] if axes else 'el sector'
        
        return template.format(eje=main_axis.replace('_', ' '))
    
    def analyze_all(self, news_file: str = "data/raw/news.json") -> Dict:
        """Analiza todas las noticias"""
        logger.info("🔍 Iniciando análisis de noticias...")
        
        with open(news_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        news_list = data.get('news', [])
        analyzed_news = []
        
        for news_item in news_list:
            axes = self.classify_by_axis(news_item)
            impact = self.assess_impact(news_item)
            numbers = self.extract_numbers(f"{news_item.get('title', '')} {news_item.get('summary', '')}")
            
            analyzed_item = {
                **news_item,
                'axes': axes,
                'impact_level': impact,
                'key_numbers': numbers,
                'insight': self.generate_insight({'axes': axes, 'impact_level': impact})
            }
            analyzed_news.append(analyzed_item)
        
        # Estadísticas por eje
        stats = {
            'total': len(analyzed_news),
            'by_axis': {},
            'by_impact': {},
            'high_priority': []
        }
        
        for item in analyzed_news:
            # Contar por eje
            for axis in item['axes']:
                stats['by_axis'][axis] = stats['by_axis'].get(axis, 0) + 1
            
            # Contar por impacto
            impact = item['impact_level']
            stats['by_impact'][impact] = stats['by_impact'].get(impact, 0) + 1
            
            # Alta prioridad (impacto alto)
            if 'alto' in impact:
                stats['high_priority'].append({
                    'title': item['title'],
                    'source': item['source'],
                    'impact': impact,
                    'axes': item['axes']
                })
        
        result = {
            'analyzed_at': datetime.now().isoformat(),
            'statistics': stats,
            'news': analyzed_news
        }
        
        logger.info(f"✅ Análisis completado:")
        logger.info(f"   Total noticias: {stats['total']}")
        logger.info(f"   Alta prioridad: {len(stats['high_priority'])}")
        logger.info(f"   Por eje: {stats['by_axis']}")
        
        return result
    
    def save_analysis(self, analysis: Dict, filename: str = "data/processed/analysis.json"):
        """Guarda análisis en JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, ensure_ascii=False, indent=2)
        logger.info(f"💾 Análisis guardado en {filename}")


if __name__ == "__main__":
    analyzer = HealthNewsAnalyzer()
    analysis = analyzer.analyze_all()
    analyzer.save_analysis(analysis)