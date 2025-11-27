"""
Orquestador principal del pipeline de análisis del sector salud
Ejecuta todo el flujo: scraping -> análisis -> reporte
"""

import os
import sys
from pathlib import Path
import logging
from datetime import datetime
import schedule
import time

# Agregar src al path
sys.path.append(str(Path(__file__).parent / 'src'))

from scraper import HealthNewsScraper
from analyzer import HealthNewsAnalyzer
from report_generator import HealthReportGenerator

# Configuración de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class HealthSectorPipeline:
    """Pipeline completo de análisis del sector salud"""
    
    def __init__(self):
        self.scraper = HealthNewsScraper()
        self.analyzer = HealthNewsAnalyzer()
        self.report_gen = HealthReportGenerator()
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Crea directorios necesarios si no existen"""
        directories = [
            'data/raw',
            'data/processed',
            'output/reports',
            'prompts'
        ]
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def run_pipeline(self, generate_pdf: bool = True) -> dict:
        """
        Ejecuta el pipeline completo
        
        Args:
            generate_pdf: Si True, genera reporte PDF
            
        Returns:
            dict con rutas de archivos generados
        """
        logger.info("=" * 60)
        logger.info("🚀 INICIANDO PIPELINE DE ANÁLISIS SECTOR SALUD")
        logger.info("=" * 60)
        
        start_time = datetime.now()
        results = {}
        
        try:
            # PASO 1: Scraping
            logger.info("\n📡 PASO 1: Recolección de noticias")
            news = self.scraper.scrape_all()
            news_file = f"data/raw/news_{datetime.now().strftime('%Y%m%d')}.json"
            self.scraper.save_news(news, news_file)
            results['news_file'] = news_file
            results['news_count'] = len(news)
            
            if not news:
                logger.warning("⚠️  No se recolectaron noticias. Finalizando pipeline.")
                return results
            
            # PASO 2: Análisis
            logger.info("\n🔍 PASO 2: Análisis de noticias")
            analysis = self.analyzer.analyze_all(news_file)
            analysis_file = f"data/processed/analysis_{datetime.now().strftime('%Y%m%d')}.json"
            self.analyzer.save_analysis(analysis, analysis_file)
            results['analysis_file'] = analysis_file
            results['high_priority_count'] = len(analysis['statistics']['high_priority'])
            
            # PASO 3: Generación de reporte PDF
            if generate_pdf:
                logger.info("\n📄 PASO 3: Generación de reporte PDF")
                pdf_file = self.report_gen.generate_report(analysis_file)
                results['pdf_file'] = pdf_file
            
            # Resumen final
            end_time = datetime.now()
            duration = (end_time - start_time).seconds
            
            logger.info("\n" + "=" * 60)
            logger.info("✅ PIPELINE COMPLETADO EXITOSAMENTE")
            logger.info("=" * 60)
            logger.info(f"⏱️  Duración: {duration} segundos")
            logger.info(f"📰 Noticias procesadas: {results['news_count']}")
            logger.info(f"🔴 Noticias alta prioridad: {results['high_priority_count']}")
            if 'pdf_file' in results:
                logger.info(f"📄 Reporte PDF: {results['pdf_file']}")
            logger.info("=" * 60 + "\n")
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Error en pipeline: {e}", exc_info=True)
            return {'error': str(e)}
    
    def schedule_daily_run(self, hour: str = "08:00"):
        """
        Programa ejecución diaria del pipeline
        
        Args:
            hour: Hora de ejecución en formato "HH:MM"
        """
        logger.info(f"⏰ Pipeline programado para ejecutarse diariamente a las {hour}")
        
        schedule.every().day.at(hour).do(self.run_pipeline)
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Revisar cada minuto


def main():
    """Función principal"""
    pipeline = HealthSectorPipeline()
    
    # Menú interactivo
    print("\n" + "=" * 60)
    print("🏥 PIPELINE ANÁLISIS SECTOR SALUD COLOMBIA")
    print("=" * 60)
    print("\nOpciones:")
    print("1. Ejecutar pipeline completo (scraping + análisis + PDF)")
    print("2. Solo scraping de noticias")
    print("3. Solo análisis (requiere datos previos)")
    print("4. Solo generación de PDF (requiere análisis previo)")
    print("5. Programar ejecución diaria automática")
    print("6. Salir")
    print("=" * 60)
    
    choice = input("\nSeleccione una opción (1-6): ").strip()
    
    if choice == "1":
        results = pipeline.run_pipeline(generate_pdf=True)
        if 'pdf_file' in results:
            print(f"\n✅ Proceso completado. PDF generado en: {results['pdf_file']}")
    
    elif choice == "2":
        logger.info("Ejecutando solo scraping...")
        news = pipeline.scraper.scrape_all()
        news_file = f"data/raw/news_{datetime.now().strftime('%Y%m%d')}.json"
        pipeline.scraper.save_news(news, news_file)
        print(f"\n✅ Scraping completado. Archivo: {news_file}")
    
    elif choice == "3":
        logger.info("Ejecutando solo análisis...")
        # Buscar archivo de noticias más reciente
        news_files = sorted(Path('data/raw').glob('news_*.json'), reverse=True)
        if news_files:
            analysis = pipeline.analyzer.analyze_all(str(news_files[0]))
            analysis_file = f"data/processed/analysis_{datetime.now().strftime('%Y%m%d')}.json"
            pipeline.analyzer.save_analysis(analysis, analysis_file)
            print(f"\n✅ Análisis completado. Archivo: {analysis_file}")
        else:
            print("❌ No se encontraron archivos de noticias. Ejecute primero el scraping.")
    
    elif choice == "4":
        logger.info("Generando PDF...")
        # Buscar archivo de análisis más reciente
        analysis_files = sorted(Path('data/processed').glob('analysis_*.json'), reverse=True)
        if analysis_files:
            pdf_file = pipeline.report_gen.generate_report(str(analysis_files[0]))
            print(f"\n✅ PDF generado: {pdf_file}")
        else:
            print("❌ No se encontraron archivos de análisis. Ejecute primero el análisis.")
    
    elif choice == "5":
        hour = input("Ingrese hora de ejecución diaria (formato HH:MM, ej: 08:00): ").strip()
        try:
            # Validar formato
            datetime.strptime(hour, "%H:%M")
            pipeline.schedule_daily_run(hour)
        except ValueError:
            print("❌ Formato de hora inválido. Use HH:MM (ej: 08:00)")
    
    elif choice == "6":
        print("👋 Hasta luego!")
        sys.exit(0)
    
    else:
        print("❌ Opción inválida")


if __name__ == "__main__":
    main()