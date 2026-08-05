# Estructura del Proyecto

## Descripción General

**Sistema de Estimación de Afluencia Masiva para Prevención de Desastres**

Un sistema completo basado en visión por computadora para detectar, analizar y alertar sobre concentraciones peligrosas de personas en eventos masivos, específicamente diseñado para prevenir estampidas y desastres en eventos como la Candelaria y Aniversario de Puno.

## Estructura de Carpetas

```
5/
├── README.md                          # Documentación principal del proyecto
├── INSTALACION.md                     # Guía de instalación paso a paso
├── ESTRUCTURA.md                      # Este archivo
├── requirements.txt                   # Dependencias del proyecto
├── config.py                          # Configuración global del sistema
├── quick_start.py                     # Guía interactiva de inicio
├── test_installation.py               # Script para verificar instalación
├── .gitignore                         # Archivos a ignorar en git
│
├── crowd_detection.py                 # Módulo de detección de personas
│   ├── Detection                      # Clase para detecciones individuales
│   ├── CrowdDetector                  # Detector principal (YOLOv5, etc.)
│   └── PersonTracker                  # Rastreador opcional de personas
│
├── density_analyzer.py                # Módulo de análisis de densidad
│   ├── DensityAnalyzer                # Análisis de densidad y mapas de calor
│   └── DensityTracker                 # Seguimiento de tendencias de densidad
│
├── alert_system.py                    # Sistema de alertas inteligente
│   ├── Alert                          # Clase de alertas individuales
│   ├── AlertSystem                    # Gestor central de alertas
│   └── AlertVisualizer                # Visualización de alertas
│
├── utils.py                           # Funciones utilitarias
│   ├── VideoProcessor                 # Procesamiento de videos
│   ├── ImageUtils                     # Utilidades de imagen
│   ├── ReportGenerator                # Generación de reportes
│   ├── CalibrationHelper              # Ayuda con calibración
│   └── PerformanceMonitor             # Monitoreo de rendimiento
│
├── examples/                          # Scripts de ejemplo
│   ├── realtime_detection.py          # Detección en tiempo real
│   └── image_analysis.py              # Análisis de imágenes estáticas
│
├── models/                            # Información sobre modelos
│   └── model_info.md                  # Guía detallada de modelos disponibles
│
├── data/                              # Directorio para datos (creado automáticamente)
│   ├── input/                         # Imágenes/videos de entrada
│   └── datasets/                      # Datasets de entrenamiento (opcional)
│
├── output/                            # Resultados del análisis
│   ├── images/                        # Imágenes de salida
│   ├── videos/                        # Videos procesados
│   └── reports/                       # Reportes en JSON/CSV
│
└── logs/                              # Archivos de registro
    └── *.log                          # Logs del sistema
```

## Módulos Principales

### 1. `config.py`
**Propósito:** Configuración centralizada del sistema

**Componentes principales:**
- Configuración de modelo de detección
- Parámetros de densidad y alertas
- Umbrales de seguridad
- Opciones de visualización
- Rutas de directorios
- Funciones de utilidad para niveles de alerta

**Uso:**
```python
import config
threshold = config.DENSITY_ALERT_THRESHOLD
level = config.get_alert_level(density_value)
```

### 2. `crowd_detection.py`
**Propósito:** Detección de personas en imágenes/videos

**Clases principales:**
- `Detection` - Representa una detección individual
- `CrowdDetector` - Detector basado en YOLOv5 (extensible)
- `PersonTracker` - Rastreador simple de personas

**Funcionalidades:**
- Carga de modelos preentrenados
- Detección en imágenes y videos
- Procesamiento por lotes
- Visualización de detecciones
- Estadísticas de detección

**Ejemplo:**
```python
detector = CrowdDetector(model='yolov5', device='cuda')
detections = detector.detect('imagen.jpg')
result = detector.draw_detections(image, detections)
```

### 3. `density_analyzer.py`
**Propósito:** Análisis de densidad de multitudes

**Clases principales:**
- `DensityAnalyzer` - Análisis de densidad y mapas de calor
- `DensityTracker` - Seguimiento de cambios de densidad

**Funcionalidades:**
- Creación de mapas de densidad
- Análisis por cuadrículas
- Identificación de zonas críticas
- Visualización de mapas de calor
- Generación de reportes

**Ejemplo:**
```python
analyzer = DensityAnalyzer(grid_size=(4, 4))
density_map = analyzer.create_density_map(detections, image_size)
grid_stats = analyzer.analyze_grid(detections, image_size)
report = analyzer.generate_report(detections, image_size)
```

### 4. `alert_system.py`
**Propósito:** Sistema de gestión de alertas

**Clases principales:**
- `Alert` - Representa una alerta individual
- `AlertSystem` - Gestor central de alertas
- `AlertVisualizer` - Visualización de alertas

**Funcionalidades:**
- Detección de densidades peligrosas
- Generación de alertas
- Sistema de cooldown
- Alertas visuales y sonoras
- Generación de reportes de alertas

**Ejemplo:**
```python
alerts = AlertSystem(density_threshold=4.0)
new_alerts = alerts.check_density(grid_stats)
report = alerts.generate_alert_report()
```

### 5. `utils.py`
**Propósito:** Funciones utilitarias compartidas

**Clases principales:**
- `VideoProcessor` - Procesamiento de videos
- `ImageUtils` - Operaciones con imágenes
- `ReportGenerator` - Generación de reportes
- `CalibrationHelper` - Calibración píxeles-metros
- `PerformanceMonitor` - Monitoreo de rendimiento

**Funcionalidades:**
- Lectura y escritura de videos
- Operaciones de imagen
- Generación de reportes (JSON, CSV, TXT)
- Calibración de conversiones
- Análisis de rendimiento

## Scripts de Ejemplo

### `examples/realtime_detection.py`
**Propósito:** Detección en tiempo real con cámara/video

**Características:**
- Procesamiento de video en vivo
- Visualización en tiempo real
- Grabación de resultados
- Controles interactivos
- Monitoreo de FPS

**Uso:**
```bash
# Cámara web
python examples/realtime_detection.py --source 0

# Video guardado
python examples/realtime_detection.py --source video.mp4 --output resultado.mp4
```

**Controles:**
- `q` - Salir
- `p` - Pausar
- `s` - Guardar fotograma

### `examples/image_analysis.py`
**Propósito:** Análisis de imágenes estáticas

**Características:**
- Análisis detallado de imágenes
- Generación de múltiples visualizaciones
- Reportes JSON
- Análisis por lotes

**Uso:**
```bash
# Imagen única
python examples/image_analysis.py --single-image imagen.jpg

# Directorio completo
python examples/image_analysis.py --batch /ruta/imagenes
```

## Flujo de Ejecución Típico

```
┌─────────────────────────────────┐
│  Entrada: Imagen/Video          │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  1. DETECCIÓN                   │
│  CrowdDetector.detect()         │
│  → Lista de detecciones         │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  2. ANÁLISIS DE DENSIDAD        │
│  DensityAnalyzer.analyze_grid() │
│  → Estadísticas por celda       │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  3. VERIFICACIÓN DE ALERTAS     │
│  AlertSystem.check_density()    │
│  → Lista de alertas             │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  4. VISUALIZACIÓN               │
│  draw_detections()              │
│  draw_grid()                    │
│  draw_alerts()                  │
└──────────────┬──────────────────┘
               │
               ▼
┌─────────────────────────────────┐
│  Salida: Imagen/Video anotado   │
│         Reportes                │
│         Logs                    │
└─────────────────────────────────┘
```

## Configuración Recomendada

### Para Eventos en Vivo (Tiempo Real)
```python
DETECTION_MODEL = 'yolov5'
DEVICE = 'cuda'
GRID_SIZE = (4, 4)
SHOW_DETECTIONS = True
SHOW_HEATMAP = True
```

### Para Análisis Post-Evento
```python
DETECTION_MODEL = 'yolov5'
DEVICE = 'cuda'
GRID_SIZE = (8, 8)  # Más detalle
SHOW_DETECTIONS = True
SHOW_HEATMAP = True
SHOW_STATS = True
```

### Para Rendimiento Máximo (CPU)
```python
DETECTION_MODEL = 'yolov5'
DEVICE = 'cpu'
GRID_SIZE = (2, 2)
INPUT_SIZE = 416
SHOW_DETECTIONS = True
```

## Datos de Salida

### Imágenes Generadas
- `*_detecciones.jpg` - Imagen con bounding boxes
- `*_mapa_calor.jpg` - Mapa de densidad
- `*_cuadricula.jpg` - Análisis por celdas
- `*_alertas.jpg` - Zonas en alerta
- `*_RESULTADO_FINAL.jpg` - Visualización completa

### Reportes JSON
```json
{
  "image_info": {...},
  "detection_stats": {...},
  "density_analysis": {...},
  "alerts": {...},
  "recommendations": [...]
}
```

### Logs
- `realtime_detection_*.log` - Log de detección en tiempo real
- `image_analysis_*.log` - Log de análisis de imágenes
- Sistema de logging con formato completo

## Extensiones Posibles

1. **Integración con bases de datos**
   - Guardar históricos de eventos
   - Análisis temporal

2. **APIs REST**
   - Exposer funcionalidad como servicio web
   - Integración con sistemas externos

3. **Dashboard web**
   - Visualización en tiempo real
   - Monitoreo remoto

4. **Notificaciones**
   - Email/SMS de alertas
   - Push notifications

5. **Entrenamiento personalizado**
   - Ajuste de modelos para escenas locales
   - Mejora de precisión

## Requisitos de Sistema

- **Python:** 3.8+
- **RAM:** 4GB mínimo (8GB recomendado)
- **Almacenamiento:** 2-3GB para modelos
- **GPU (opcional):** NVIDIA CUDA compatible

## Dependencias Principales

- OpenCV: Procesamiento de imágenes/videos
- PyTorch: Modelos de deep learning
- NumPy/SciPy: Computación numérica
- Loguru: Sistema de logging
- Pillow: Manipulación de imágenes

## Próximos Pasos

1. Ejecutar `python test_installation.py` para verificar instalación
2. Ejecutar `python quick_start.py` para guía interactiva
3. Consultar `INSTALACION.md` para instalación completa
4. Ver `models/model_info.md` para información de modelos
5. Explorar ejemplos en `examples/`

---

**Versión:** 1.0
**Última actualización:** 2024
**Propósito:** Prevención de desastres en eventos masivos - Puno, Perú
