# 🏥 Pipeline de Análisis - Sector Salud Colombia

Pipeline automatizado para recolección, análisis y generación de reportes ejecutivos sobre el sector salud colombiano, enfocado en tres ejes: flujo de recursos financieros, acceso a terapias y regulación de precios.

## 🎯 Características

- ✅ **Sin API Keys**: Scraping de fuentes públicas sin requerir autenticación
- 📊 **Análisis automático**: Clasificación por ejes y nivel de impacto
- 📄 **Reportes PDF profesionales**: Generación automática de resúmenes ejecutivos
- 🔄 **Actualización automática**: Programable para ejecución diaria
- 🎨 **Semáforo de impacto**: Visualización clara de prioridades (🔴🟡🟢)

## 📁 Estructura del Proyecto

```
health-sector-pipeline/
├── data/
│   ├── raw/                    # Noticias sin procesar (JSON)
│   ├── processed/              # Análisis procesados (JSON)
│   └── sources.json            # Fuentes recomendadas
├── src/
│   ├── scraper.py             # Recolección de noticias
│   ├── analyzer.py            # Análisis por 3 ejes
│   ├── report_generator.py    # Generación de PDF
│   └── utils.py               # Funciones auxiliares
├── prompts/
│   └── master_prompt.md       # Prompt maestro para análisis
├── output/
│   └── reports/               # PDFs generados
├── config/
│   └── settings.yaml          # Configuración del pipeline
├── requirements.txt           # Dependencias Python
├── README.md                  # Este archivo
└── main.py                    # Orquestador principal
```

## 🚀 Instalación y Configuración

### Requisitos Previos

- Python 3.8 o superior
- Visual Studio Code (recomendado)
- Git (opcional)

### Paso 1: Clonar o Descargar el Proyecto

```bash
# Si usas Git
git clone <url-del-repositorio>
cd health-sector-pipeline

# O simplemente descomprime el ZIP en tu carpeta de trabajo
```

### Paso 2: Crear Entorno Virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

**Contenido de requirements.txt:**
```
beautifulsoup4==4.12.2
requests==2.31.0
pandas==2.1.4
reportlab==4.0.7
PyYAML==6.0.1
schedule==1.2.0
feedparser==6.0.10
newspaper3k==0.2.8
lxml==4.9.3
python-dateutil==2.8.2
```

### Paso 4: Verificar Estructura de Directorios

El script creará automáticamente las carpetas necesarias, pero puedes crearlas manualmente:

```bash
mkdir -p data/raw data/processed output/reports prompts config
```

## 📖 Uso del Pipeline

### Opción 1: Ejecución Completa 

```bash
python main.py
# Selecciona opción 1 en el menú
```

Esto ejecutará:
1. ✅ Scraping de noticias de la última semana
2. ✅ Análisis por los 3 ejes + clasificación de impacto
3. ✅ Generación de PDF con resumen ejecutivo

**Tiempo estimado**: 1-3 minutos

### Opción 2: Ejecución Modular

```bash
# Solo scraping
python main.py  # Opción 2

# Solo análisis (requiere datos previos)
python main.py  # Opción 3

# Solo generar PDF (requiere análisis previo)
python main.py  # Opción 4
```

### Opción 3: Ejecución Programada Automática

```bash
python main.py  # Opción 5
# Ingresa hora (ej: 08:00)
# El pipeline se ejecutará diariamente a esa hora
```

## 📊 Ejes de Análisis

### 1️⃣ Flujo de Recursos Financieros
- Giros de ADRES
- Presupuesto UPC
- Liquidez del sistema
- Déficit/superávit

**Palabras clave monitoreadas**: ADRES, giro, billones, UPC, presupuesto, EPS, IPS, déficit, liquidez

### 2️⃣ Acceso a Nuevas Terapias
- Aprobaciones INVIMA
- Actualizaciones PBS/UPC
- Evaluaciones IETS
- Cambios MIPRES

**Palabras clave monitoreadas**: INVIMA, PBS, medicamentos, registro sanitario, IETS, MIPRES, tecnologías

### 3️⃣ Regulación de Precios
- Decisiones CNPMDM
- Reportes SISMED
- Sanciones SIC
- Circulares de precios

**Palabras clave monitoreadas**: precios, CNPMDM, SISMED, SIC, sanción, sobreprecio, techo, multa

## 🚦 Semáforo de Impacto

El pipeline asigna automáticamente un nivel de impacto a cada noticia:

- 🔴 **ROJO**: Alto impacto negativo → Requiere acción inmediata
- 🟡 **AMARILLO**: Impacto moderado → Requiere seguimiento
- 🟢 **VERDE**: Impacto positivo/neutro → Información contextual
- ⚪ **BLANCO**: Bajo impacto → Sin afectación material

## 📄 Estructura del Reporte PDF

1. **Highlights Ejecutivos** (Top 5 noticias críticas)
2. **Análisis por Eje**:
   - Desarrollos clave
   - Cifras destacadas
   - Impacto general (semáforo)
   - Recomendaciones accionables
3. **Estadísticas del Período**
4. **Conclusiones y Outlook**
5. **Fuentes Consultadas**

## 🔧 Personalización

### Modificar Fuentes de Noticias

Edita `data/sources.json`:

```json
{
  "official_sources": [
    {
      "name": "Nueva Fuente",
      "url": "https://ejemplo.com",
      "category": "flujo_recursos",
      "priority": "alta"
    }
  ]
}
```

### Ajustar Parámetros de Análisis

Edita `config/settings.yaml`:

```yaml
analysis:
  min_keywords_per_axis: 2  # Sensibilidad de clasificación
  impact_weights:
    alto_negativo: 1.0
    moderado: 0.5
```

### Personalizar el Prompt de Análisis

Edita `prompts/master_prompt.md` para ajustar:
- Criterios de clasificación
- Recomendaciones específicas
- Formato de insights

## 🛠️ Solución de Problemas

### Error: "No se encontraron noticias"

**Causa**: Bloqueo por scraping o cambio en estructura web

**Solución**:
1. Verifica conexión a internet
2. Revisa `pipeline.log` para detalles
3. Ajusta selectores en `src/scraper.py` si la web cambió

### Error: "Module not found"

**Causa**: Dependencias no instaladas

**Solución**:
```bash
pip install -r requirements.txt --upgrade
```

### PDF no se genera

**Causa**: Falta análisis previo o permisos de escritura

**Solución**:
1. Ejecuta primero el análisis (opción 3)
2. Verifica permisos de la carpeta `output/reports/`

## 📈 Extensiones Futuras

Ideas para mejorar el pipeline:

1. **Integración con APIs oficiales** (si disponibles):
   - API SISMED
   - API SISPRO/MIPRES

2. **Análisis de sentimiento**:
   - Clasificación positivo/negativo/neutro con NLP

3. **Dashboard interactivo**:
   - Visualización web con Streamlit o Dash

4. **Alertas automatizadas**:
   - Emails con noticias críticas (🔴)

5. **Base de datos histórica**:
   - SQLite para tracking temporal

## 📞 Soporte

Para preguntas o issues:
- Revisa `pipeline.log` para diagnóstico
- Consulta documentación de dependencias
- Ajusta configuración en `config/settings.yaml`

## 📝 Notas para Prueba Técnica

### ✅ Ventajas de este Pipeline

1. **Reproducible**: Sin API keys, funciona en cualquier máquina
2. **Modular**: Cada componente es independiente y testeable
3. **Configurable**: YAML + JSON para ajustes sin tocar código
4. **Profesional**: PDFs con formato ejecutivo estándar
5. **Escalable**: Fácil agregar nuevas fuentes o ejes

### 🎯 Demostración Recomendada

1. Mostrar ejecución completa (opción 1)
2. Abrir PDF generado y explicar secciones
3. Mostrar `analysis.json` con clasificación automática
4. Explicar prompt maestro y criterios de análisis
5. Opcional: Modificar `sources.json` y re-ejecutar

### ⏱️ Tiempo de Ejecución

- Scraping: 30-60 segundos
- Análisis: 5-10 segundos
- PDF: 5-10 segundos
- **Total**: ~1-2 minutos

---

## 📜 Licencia

Este proyecto es de código abierto y puede ser modificado libremente.

## 🙏 Créditos

Fuentes de información:
- ADRES - Administradora de los Recursos del Sistema General de Seguridad Social en Salud
- MinSalud - Ministerio de Salud y Protección Social
- INVIMA - Instituto Nacional de Vigilancia de Medicamentos y Alimentos
- Consultor Salud - Portal especializado sector salud
- SIC - Superintendencia de Industria y Comercio