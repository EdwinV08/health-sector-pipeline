"""
Generador de reportes PDF con análisis del sector salud
"""
from typing import Dict, List, Any
import json
from datetime import datetime, timedelta
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HealthReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._create_custom_styles()
        
    def _create_custom_styles(self):
        """Crea estilos personalizados"""
        # Título principal
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a5490'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtítulos
        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c5f8d'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Texto normal
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=12
        ))
        
        # Highlights
        self.styles.add(ParagraphStyle(
            name='Highlight',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#d9534f'),
            leftIndent=20,
            spaceAfter=8
        ))
    
    def _get_traffic_light(self, impact: str) -> str:
        """Retorna emoji de semáforo según impacto"""
        mapping = {
            'alto_positivo': '🟢',
            'moderado': '🟡',
            'alto_negativo': '🔴',
            'bajo': '⚪'
        }
        return mapping.get(impact, '⚪')
    
    def _create_header(self, analysis_data: Dict) -> list:
        """Crea encabezado del reporte"""
        elements = []
        
        # Título
        title = Paragraph(
            "RESUMEN EJECUTIVO<br/>SECTOR SALUD COLOMBIA",
            self.styles['CustomTitle']
        )
        elements.append(title)
        
        # Período
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        period = Paragraph(
            f"<b>Período:</b> {start_date.strftime('%d/%m/%Y')} - {end_date.strftime('%d/%m/%Y')}",
            self.styles['CustomBody']
        )
        elements.append(period)
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _create_highlights(self, analysis_data: Dict) -> list:
        """Crea sección de highlights ejecutivos"""
        elements = []
        
        elements.append(Paragraph("HIGHLIGHTS EJECUTIVOS", self.styles['CustomHeading']))
        
        high_priority = analysis_data['statistics']['high_priority'][:5]
        
        if high_priority:
            for i, item in enumerate(high_priority, 1):
                light = self._get_traffic_light(item['impact'])
                text = f"{light} <b>{item['title'][:100]}...</b>"
                elements.append(Paragraph(text, self.styles['Highlight']))
        else:
            elements.append(Paragraph(
                "No se identificaron noticias de alto impacto en el período.",
                self.styles['CustomBody']
            ))
        
        elements.append(Spacer(1, 0.3*inch))
        return elements
    
    def _create_axis_analysis(self, axis_name: str, news_items: list) -> list:
        """Crea análisis por eje"""
        elements = []
        
        axis_titles = {
            'flujo_recursos': 'EJE 1: Flujo de Recursos Financieros',
            'acceso_terapias': 'EJE 2: Acceso a Nuevas Terapias',
            'regulacion_precios': 'EJE 3: Regulación de Precios'
        }
        
        title = axis_titles.get(axis_name, axis_name.upper())
        elements.append(Paragraph(title, self.styles['CustomHeading']))
        
        if not news_items:
            elements.append(Paragraph(
                "No se registraron novedades significativas en este eje durante el período.",
                self.styles['CustomBody']
            ))
            elements.append(Spacer(1, 0.2*inch))
            return elements
        
        # Desarrollos clave
        elements.append(Paragraph("<b>Desarrollos clave:</b>", self.styles['CustomBody']))
        
        for item in news_items[:3]:  # Top 3 por eje
            light = self._get_traffic_light(item['impact_level'])
            bullet = f"• {light} <b>{item['title']}</b> ({item['source']})"
            elements.append(Paragraph(bullet, self.styles['CustomBody']))
            
            if item.get('key_numbers'):
                numbers = ', '.join(item['key_numbers'][:2])
                elements.append(Paragraph(f"  <i>Cifras destacadas: {numbers}</i>", self.styles['CustomBody']))
        
        # Impacto general
        impacts = [item['impact_level'] for item in news_items]
        dominant_impact = max(set(impacts), key=impacts.count)
        impact_light = self._get_traffic_light(dominant_impact)
        
        elements.append(Paragraph(
            f"<b>Impacto general del eje:</b> {impact_light}",
            self.styles['CustomBody']
        ))
        
        # Recomendaciones
        elements.append(Paragraph("<b>Recomendaciones:</b>", self.styles['CustomBody']))
        
        recommendations = self._get_recommendations(axis_name, dominant_impact)
        for rec in recommendations:
            elements.append(Paragraph(f"  {rec}", self.styles['CustomBody']))
        
        elements.append(Spacer(1, 0.3*inch))
        return elements
    
    def _get_recommendations(self, axis: str, impact: str) -> list:
        """Genera recomendaciones según eje e impacto"""
        recommendations = {
            'flujo_recursos': {
                'alto_positivo': [
                    "1. Revisar cuentas por cobrar y agilizar facturación aprovechando mejora en liquidez.",
                    "2. Evaluar inversiones en expansión de portafolio o infraestructura."
                ],
                'alto_negativo': [
                    "1. Reforzar gestión de cartera y provisiones por posible deterioro.",
                    "2. Reducir exposición crediticia con actores de alto riesgo."
                ],
                'moderado': [
                    "1. Mantener monitoreo semanal de giros de ADRES.",
                    "2. Ajustar proyecciones de flujo de caja según nueva información."
                ]
            },
            'acceso_terapias': {
                'alto_positivo': [
                    "1. Acelerar trámites de nuevas inclusiones PBS si aplica.",
                    "2. Preparar estrategia comercial para tecnologías recién aprobadas."
                ],
                'alto_negativo': [
                    "1. Revisar portafolio afectado por restricciones o exclusiones.",
                    "2. Buscar alternativas terapéuticas o canales de acceso complementarios."
                ],
                'moderado': [
                    "1. Actualizar matriz de cobertura PBS/UPC.",
                    "2. Capacitar equipos comerciales en cambios regulatorios."
                ]
            },
            'regulacion_precios': {
                'alto_positivo': [
                    "1. Aprovechar flexibilización para ajustar márgenes donde sea posible.",
                    "2. Revisar estrategia de pricing con nuevo marco regulatorio."
                ],
                'alto_negativo': [
                    "1. Verificar cumplimiento total de precios máximos para evitar sanciones.",
                    "2. Ajustar estructura de costos ante reducción de márgenes."
                ],
                'moderado': [
                    "1. Actualizar base de datos SISMED y reportes regulatorios.",
                    "2. Monitorear sanciones a competidores para evitar errores similares."
                ]
            }
        }
        
        return recommendations.get(axis, {}).get(impact, [
            "1. Mantener vigilancia del desarrollo de este eje.",
            "2. Consultar con áreas legal y regulatoria para evaluación detallada."
        ])
    
    def _create_statistics_table(self, stats: Dict) -> list:
        """Crea tabla de estadísticas"""
        elements = []
        
        elements.append(Paragraph("ESTADÍSTICAS DEL PERÍODO", self.styles['CustomHeading']))
        
        data = [
            ['Categoría', 'Cantidad'],
            ['Total noticias analizadas', str(stats['total'])],
            ['Flujo de recursos', str(stats['by_axis'].get('flujo_recursos', 0))],
            ['Acceso a terapias', str(stats['by_axis'].get('acceso_terapias', 0))],
            ['Regulación de precios', str(stats['by_axis'].get('regulacion_precios', 0))],
            ['Alto impacto', str(stats['by_impact'].get('alto_positivo', 0) + stats['by_impact'].get('alto_negativo', 0))]
        ]
        
        table = Table(data, colWidths=[4*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5f8d')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def generate_report(self, analysis_file: str = "data/processed/analysis.json",
                       output_file: str = None) -> str:
        """Genera reporte PDF completo"""
        logger.info("📄 Generando reporte PDF...")
        
        # Cargar análisis
        with open(analysis_file, 'r', encoding='utf-8') as f:
            analysis_data = json.load(f)
        
        # Nombre del archivo de salida
        if not output_file:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = f"output/reports/resumen_ejecutivo_{timestamp}.pdf"
        
        # Crear documento
        doc = SimpleDocTemplate(output_file, pagesize=letter,
                               rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=18)
        
        # Construir contenido
        story = []
        
        # Header
        story.extend(self._create_header(analysis_data))
        
        # Highlights
        story.extend(self._create_highlights(analysis_data))
        
        # Análisis por eje
        for axis in ['flujo_recursos', 'acceso_terapias', 'regulacion_precios']:
            axis_news = [n for n in analysis_data['news'] if axis in n['axes']]
            story.extend(self._create_axis_analysis(axis, axis_news))
        
        # Estadísticas
        story.extend(self._create_statistics_table(analysis_data['statistics']))
        
        # Conclusiones
        story.append(Paragraph("CONCLUSIONES Y OUTLOOK", self.styles['CustomHeading']))
        story.append(Paragraph(
            "El sector salud colombiano continúa en un proceso de transformación regulatoria y financiera. "
            "Los principales riesgos identificados en este período requieren monitoreo cercano, mientras que "
            "las oportunidades emergentes deben capitalizarse con agilidad. Se recomienda mantener vigilancia "
            "activa de las fuentes oficiales y ajustar estrategias operativas según evolución de los tres ejes.",
            self.styles['CustomBody']
        ))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Fuentes
        story.append(Paragraph("FUENTES CONSULTADAS", self.styles['CustomHeading']))
        sources = set([n['source'] for n in analysis_data['news']])
        for source in sorted(sources):
            story.append(Paragraph(f"• {source}", self.styles['CustomBody']))
        
        # Generar PDF
        doc.build(story)
        
        logger.info(f"✅ Reporte generado: {output_file}")
        return output_file


if __name__ == "__main__":
    generator = HealthReportGenerator()
    pdf_path = generator.generate_report()
    print(f"Reporte generado en: {pdf_path}")