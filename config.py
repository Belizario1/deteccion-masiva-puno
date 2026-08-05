"""
Configuración global para el sistema de estimación de afluencia masiva
"""

import os
from typing import Tuple, Dict

# ==================== CONFIGURACIÓN DE DETECCIÓN ====================

# Modelo a utilizar para detección de personas
# Opciones: 'yolov5', 'yolov4', 'faster_rcnn', 'efficientdet'
DETECTION_MODEL = 'hog'

# Tamaño de entrada del modelo
INPUT_SIZE = 640

# Confianza mínima para aceptar una detección
CONFIDENCE_THRESHOLD = 0.1

# IoU (Intersection over Union) para supresión de duplicados
IOU_THRESHOLD = 0.45

# Dispositivo a usar: 'cuda' para GPU o 'cpu'
DEVICE = 'cpu'

# ==================== CONFIGURACIÓN DE DENSIDAD ====================

# Tamaño de la cuadrícula para análisis de densidad
# Dividirá la imagen en GRID_SIZE[0] x GRID_SIZE[1] cuadrículas
GRID_SIZE: Tuple[int, int] = 6, 6)

# Radio en píxeles para considerar personas cercanas (para suavizado)
KERNEL_RADIUS = 20

# Tipo de kernel para suavizado: 'gaussian', 'uniform', 'exponential'
KERNEL_TYPE = 'gaussian'

# ==================== UMBRALES DE ALERTA ====================

# Densidad máxima segura (personas por metro cuadrado)
# Basado en estudios de seguridad en eventos masivos:
# - Normal: < 2 personas/m²
# - Precaución: 2-4 personas/m²
# - Peligro: 4-6 personas/m²
# - Emergencia: > 6 personas/m²

DENSITY_LEVELS = {
    'normal': (0, 2),
    'precaution': (2, 4),
    'danger': (4, 6),
    'emergency': (6, float('inf'))
}

# Umbral de densidad para disparo de alertas
DENSITY_ALERT_THRESHOLD = 4.0  # personas/m²

# Umbral de densidad crítica (máxima emergencia)
CRITICAL_DENSITY_THRESHOLD = 6.0

# Número mínimo de personas para activar alertas
MIN_PEOPLE_FOR_ALERT = 10

# ==================== ALERTAS ====================

# Habilitar sistema de alertas
ENABLE_ALERTS = True

# Tipos de alertas: 'visual', 'audio', 'both'
ALERT_TYPE = 'both'

# Duración mínima de alerta antes de permitir otra (en segundos)
ALERT_COOLDOWN = 5

# ==================== VISUALIZACIÓN ====================

# Mostrar imagen con detecciones
SHOW_DETECTIONS = True

# Mostrar mapa de calor de densidad
SHOW_HEATMAP = True

# Mostrar estadísticas en tiempo real
SHOW_STATS = True

# Mapa de colores para visualización
# Opciones: 'jet', 'hot', 'viridis', 'plasma'
COLORMAP = 'jet'

# Escala de transparencia del mapa de calor (0-1)
HEATMAP_ALPHA = 0.5

# ==================== ENTRADA/SALIDA ====================

# Rutas de directorios
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
MODELS_DIR = os.path.join(PROJECT_ROOT, 'models')
OUTPUT_DIR = os.path.join(PROJECT_ROOT, 'output')
LOGS_DIR = os.path.join(PROJECT_ROOT, 'logs')

# Crear directorios si no existen
for directory in [DATA_DIR, MODELS_DIR, OUTPUT_DIR, LOGS_DIR]:
    os.makedirs(directory, exist_ok=True)

# Guardar resultados
SAVE_RESULTS = True
RESULT_FORMAT = 'video'  # 'video' o 'frames'

# ==================== PARÁMETROS DE VIDEO ====================

# FPS para video de salida
OUTPUT_FPS = 30

# Codec de video
VIDEO_CODEC = 'mp4v'

# Tamaño de salida del video
OUTPUT_VIDEO_SIZE = (1280, 720)

# ==================== ESTIMACIÓN DE TAMAÑO REAL ====================

# Calibración para convertir píxeles a metros cuadrados
# Se necesita medir en el campo la distancia de referencia

# Método 1: Usar resolución conocida del evento
# Especificar el ancho real en metros del área de detección
REAL_WIDTH_METERS = 50.0  # Ancho real en metros

# Método 2: Factor de conversión píxeles a metros
# Píxeles por metro (ajustar según la altura de la cámara)
PIXELS_PER_METER = 20.0

# ==================== LOGGING ====================

# Nivel de logging: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL = 'INFO'

# Formato de logs
LOG_FORMAT = '{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}'

# Archivo de log
LOG_FILE = os.path.join(LOGS_DIR, 'crowd_detection.log')

# ==================== FUNCIONES AUXILIARES ====================

def get_alert_level(density: float) -> str:
    """
    Obtiene el nivel de alerta basado en la densidad.
    
    Args:
        density: Densidad de personas (personas/m²)
    
    Returns:
        Nivel de alerta: 'normal', 'precaution', 'danger' o 'emergency'
    """
    for level, (min_d, max_d) in DENSITY_LEVELS.items():
        if min_d <= density < max_d:
            return level
    return 'emergency'


def get_alert_color(density: float) -> Tuple[int, int, int]:
    """
    Obtiene el color RGB para visualización según densidad.
    
    Args:
        density: Densidad de personas (personas/m²)
    
    Returns:
        Tupla RGB (B, G, R) en formato OpenCV
    """
    colors = {
        'normal': (0, 255, 0),      # Verde
        'precaution': (0, 255, 255),  # Amarillo
        'danger': (0, 165, 255),     # Naranja
        'emergency': (0, 0, 255)     # Rojo
    }
    level = get_alert_level(density)
    return colors.get(level, (0, 0, 0))


if __name__ == '__main__':
    # Prueba de configuración
    print("=== Configuración del Sistema ===")
    print(f"Modelo de detección: {DETECTION_MODEL}")
    print(f"Tamaño de cuadrícula: {GRID_SIZE}")
    print(f"Umbral de alerta: {DENSITY_ALERT_THRESHOLD} personas/m²")
    print(f"Directorio de datos: {DATA_DIR}")
    print(f"Directorio de salida: {OUTPUT_DIR}")
    
    # Prueba de niveles de alerta
    print("\n=== Niveles de Densidad ===")
    for density in [1, 3, 5, 7]:
        level = get_alert_level(density)
        print(f"Densidad {density} personas/m² -> Nivel: {level}")
