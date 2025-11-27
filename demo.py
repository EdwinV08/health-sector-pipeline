"""
Script de demostración para prueba técnica
Muestra capacidades del pipeline con datos de ejemplo
"""

import json
from datetime import datetime, timedelta
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent / 'src'))

from analyzer import HealthNewsAnalyzer
from report_generator import HealthReportGenerator


def create_sample_data():
    """Crea datos de ejemplo para demostración"""
    
    sample_news = {
        "scraped_at": datetime.now().isoformat(),
        "count": 8,
        "news": [
            {
                "title": "ADRES giró $22.5 billones al sistema de salud en abril, cifra récord histórica",
                "url": "https://consultorsalud.com/adres-giro-record-abril-2025",
                "date": (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'),
                "summary": "La ADRES reportó un giro histórico de $22.5 billones en abril 2025, superando en 18% el promedio mensual de 2024. Este desembolso incluye $15 billones para régimen contributivo y $7.5 billones para subsidiado.",
                "source": "Consultor Salud",
                "category": "flujo_recursos"
            },
            {
                "title": "SIC sanciona a tres empresas distribuidoras por incrementar hasta 7000% precio de medicamentos",
                "url": "https://www.sic.gov.co/noticias/sancion-sobreprecios-medicamentos",
                "date": (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'),
                "summary": "La Superintendencia de Industria y Comercio impuso multas por $850 millones a tres distribuidoras por exceder los precios máximos regulados. Se detectaron incrementos de hasta 7000% en medicamentos oncológicos.",
                "source": "SIC",
                "category": "regulacion_precios"
            },
            {
                "title": "INVIMA aprueba registro sanitario de 15 nuevos medicamentos biotecnológicos",
                "url": "https://www.invima.gov.co/noticias/aprobacion-biologicos-2025",
                "date": (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'),
                "summary": "El INVIMA aprobó 15 registros sanitarios de medicamentos biotecnológicos para tratamiento de cáncer, diabetes y artritis reumatoide. Se espera que entren al mercado en el segundo semestre de 2025.",
                "source": "INVIMA",
                "category": "acceso_terapias"
            },
            {
                "title": "MinSalud actualiza PBS 2025: incluye 45 nuevas tecnologías y excluye 12",
                "url": "https://www.minsalud.gov.co/pbs-actualizacion-2025",
                "date": (datetime.now() - timedelta(days=4)).strftime('%Y-%m-%d'),
                "summary": "Mediante Resolución 2718, MinSalud incluyó 45 nuevas tecnologías en el PBS para 2025, incluyendo terapias génicas y biológicos. Se excluyeron 12 procedimientos por falta de evidencia de efectividad.",
                "source": "MinSalud",
                "category": "acceso_terapias"
            },
            {
                "title": "Reforma a la salud avanza a cuarto debate en Senado con modificaciones clave",
                "url": "https://www.eltiempo.com/reforma-salud-senado-2025",
                "date": (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'),
                "summary": "La plenaria del Senado aprobó en tercer debate la reforma a la salud con 52 votos a favor. Se mantiene estructura de EPS pero con mayor regulación y control sobre giros.",
                "source": "El Tiempo",
                "category": "general"
            },
            {
                "title": "Déficit de EPS llega a $4.5 billones en primer trimestre 2025",
                "url": "https://www.larepublica.co/deficit-eps-q1-2025",
                "date": (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d'),
                "summary": "Las EPS reportan un déficit acumulado de $4.5 billones en el primer trimestre de 2025, principalmente por mora en giros de ADRES y aumento en costos de medicamentos de alto costo.",
                "source": "La República",
                "category": "flujo_recursos"
            },
            {
                "title": "IETS recomienda inclusión de inmunoterapias para cáncer de pulmón en PBS",
                "url": "https://www.iets.org.co/recomendacion-inmunoterapia-2025",
                "date": (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'),
                "summary": "El Instituto de Evaluación Tecnológica en Salud recomendó la inclusión de tres inmunoterapias para cáncer de pulmón avanzado, con evidencia de mejora en sobrevida de 12 meses.",
                "source": "IETS",
                "category": "acceso_terapias"
            },
            {
                "title": "Circular MinSalud regula márgenes de comercialización de dispositivos médicos",
                "url": "https://www.minsalud.gov.co/circular-dispositivos-2025",
                "date": (datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d'),
                "summary": "Nueva circular establece margen máximo de 40% para distribuidores de dispositivos médicos. Busca controlar incrementos desmedidos en precios de implantes y prótesis.",
                "source": "MinSalud",
                "category": "regulacion_precios"
            }
        ]
    }
    
    return sample_news


def run_demo():
    """Ejecuta demostración completa del pipeline"""
    
    print("\n" + "=" * 70)
    print("🎬 DEMOSTRACIÓN DE PIPELINE - ANÁLISIS SECTOR SALUD COLOMBIA")
    print("=" * 70)
    
    # Crear directorios
    Path("data/raw").mkdir(parents=True, exist_ok=True)
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    Path("output/reports").mkdir(parents=True, exist_ok=True)
    
    # Paso 1: Datos de ejemplo
    print("\n📋 PASO 1: Cargando datos de ejemplo...")
    sample_data = create_sample_data()
    
    # Guardar datos
    demo_news_file = "data/raw/demo_news.json"
    with open(demo_news_file, 'w', encoding='utf-8') as f:
        json.dump(sample_data, f, ensure_ascii=False, indent=2)
    
    print(f"   ✓ {sample_data['count']} noticias de ejemplo creadas")
    print(f"   ✓ Archivo: {demo_news_file}")
    
    # Mostrar ejemplos
    print("\n📰 Ejemplos de noticias:")
    for i, news in enumerate(sample_data['news'][:3], 1):
        print(f"\n   {i}. {news['title'][:80]}...")
        print(f"      Fuente: {news['source']} | Fecha: {news['date']}")
    
    input("\n⏸️  Presiona Enter para continuar al análisis...")
    
    # Paso 2: Análisis
    print("\n🔍 PASO 2: Analizando noticias por ejes...")
    analyzer = HealthNewsAnalyzer()
    analysis = analyzer.analyze_all(demo_news_file)
    
    demo_analysis_file = "data/processed/demo_analysis.json"
    analyzer.save_analysis(analysis, demo_analysis_file)
    
    print(f"\n   ✓ Análisis completado")
    print(f"   ✓ Total noticias: {analysis['statistics']['total']}")
    print(f"   ✓ Alta prioridad: {len(analysis['statistics']['high_priority'])}")
    
    # Mostrar distribución por eje
    print("\n📊 Distribución por eje:")
    for axis, count in analysis['statistics']['by_axis'].items():
        print(f"   • {axis.replace('_', ' ').title()}: {count}")
    
    # Mostrar noticias de alta prioridad
    print("\n🚨 Noticias de ALTA PRIORIDAD:")
    for item in analysis['statistics']['high_priority']:
        impact_emoji = "🔴" if "negativo" in item['impact'] else "🟢"
        print(f"\n   {impact_emoji} {item['title'][:70]}...")
        print(f"      Impacto: {item['impact']} | Ejes: {', '.join(item['axes'])}")
    
    input("\n⏸️  Presiona Enter para generar el reporte PDF...")
    
    # Paso 3: Generar PDF
    print("\n📄 PASO 3: Generando reporte PDF...")
    generator = HealthReportGenerator()
    pdf_file = generator.generate_report(
        demo_analysis_file,
        "output/reports/demo_reporte_ejecutivo.pdf"
    )
    
    print(f"\n   ✓ PDF generado exitosamente")
    print(f"   ✓ Ubicación: {pdf_file}")
    
    # Resumen final
    print("\n" + "=" * 70)
    print("✅ DEMOSTRACIÓN COMPLETADA")
    print("=" * 70)
    print("\n📂 Archivos generados:")
    print(f"   1. Datos: {demo_news_file}")
    print(f"   2. Análisis: {demo_analysis_file}")
    print(f"   3. Reporte PDF: {pdf_file}")
    
    print("\n💡 Próximos pasos:")
    print("   • Abre el PDF para ver el resumen ejecutivo completo")
    print("   • Revisa demo_analysis.json para ver la clasificación automática")
    print("   • Ejecuta 'python main.py' para procesar noticias reales")
    
    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    try:
        run_demo()
    except KeyboardInterrupt:
        print("\n\n👋 Demostración cancelada por el usuario")
    except Exception as e:
        print(f"\n❌ Error en demostración: {e}")
        import traceback
        traceback.print_exc()