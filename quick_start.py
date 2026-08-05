#!/usr/bin/env python3
"""
Guía de inicio rápido - Sistema de Estimación de Afluencia Masiva
Ejemplo completo paso a paso
"""

import os
import sys
from pathlib import Path

# Agregar ruta del proyecto
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from crowd_detection import CrowdDetector
from density_analyzer import DensityAnalyzer
from alert_system import AlertSystem
from utils import ImageUtils, ReportGenerator
import config
from loguru import logger


def ejemplo_1_deteccion_basica():
    """Ejemplo 1: Detección básica de personas en una imagen"""
    print("\n" + "="*70)
    print("EJEMPLO 1: Detección Básica de Personas")
    print("="*70)
    
    # Crear imagen de prueba (puedes usar una real)
    # image_path = "tu_imagen.jpg"
    # Si no tienes imagen, usar una URL de prueba
    
    print("Inicializando detector...")
    detector = CrowdDetector(model='yolov5', device='cpu')  # Usar 'cpu' para prueba rápida
    
    # Para ejemplo, usar una imagen de prueba
    # En caso real: image = detector.detect('ruta/imagen.jpg')
    
    print("✓ Detector inicializado correctamente")
    print("\nNota: Para usar con imágenes reales:")
    print("  detector = CrowdDetector(model='yolov5', device='cuda')")
    print("  detections = detector.detect('imagen_evento.jpg')")


def ejemplo_2_analisis_densidad():
    """Ejemplo 2: Análisis de densidad en cuadrículas"""
    print("\n" + "="*70)
    print("EJEMPLO 2: Análisis de Densidad")
    print("="*70)
    
    print("Inicializando analizador de densidad...")
    analyzer = DensityAnalyzer(grid_size=(4, 4))
    
    print(f"✓ Analizador creado con cuadrícula: {analyzer.grid_size}")
    print("\nEl analizador proporciona:")
    print("  - Mapa de calor de densidad")
    print("  - Estadísticas por celda de cuadrícula")
    print("  - Identificación de zonas críticas")
    print("  - Cálculo de densidad en personas/m²")


def ejemplo_3_sistema_alertas():
    """Ejemplo 3: Sistema de alertas inteligente"""
    print("\n" + "="*70)
    print("EJEMPLO 3: Sistema de Alertas")
    print("="*70)
    
    print("Inicializando sistema de alertas...")
    alert_system = AlertSystem(
        density_threshold=config.DENSITY_ALERT_THRESHOLD,
        cooldown_seconds=5,
        alert_type='both'
    )
    
    print(f"✓ Sistema de alertas configurado")
    print(f"\nParámetros:")
    print(f"  - Umbral de densidad: {config.DENSITY_ALERT_THRESHOLD} personas/m²")
    print(f"  - Tipo de alerta: {alert_system.alert_type}")
    print(f"  - Cooldown entre alertas: {alert_system.cooldown_seconds}s")
    
    print("\nNiveles de alerta:")
    for level, (min_d, max_d) in config.DENSITY_LEVELS.items():
        print(f"  {level:12} : {min_d:3.1f} - {max_d:3.1f} personas/m²")


def ejemplo_4_flujo_completo():
    """Ejemplo 4: Flujo completo de procesamiento"""
    print("\n" + "="*70)
    print("EJEMPLO 4: Flujo Completo de Análisis")
    print("="*70)
    
    print("""
El flujo completo de procesamiento es:

1. DETECCIÓN DE PERSONAS
   ↓
   • Cargar imagen/video
   • Detectar personas usando modelo preentrenado
   • Obtener confianza de detección
   
2. ANÁLISIS DE DENSIDAD
   ↓
   • Dividir imagen en cuadrícula
   • Contar personas por celda
   • Calcular densidad (personas/m²)
   • Generar mapa de calor
   
3. VERIFICACIÓN DE ALERTAS
   ↓
   • Comparar densidad con umbral
   • Clasificar nivel de alerta
   • Disparar alertas si es necesario
   
4. VISUALIZACIÓN Y REPORTES
   ↓
   • Dibujar cuadrícula y detecciones
   • Mostrar alertas
   • Guardar imágenes/reportes
   • Generar estadísticas

Ver ejemplos en:
  - examples/realtime_detection.py (para video en tiempo real)
  - examples/image_analysis.py (para imágenes estáticas)
    """)


def ejemplo_5_configuracion_personalizada():
    """Ejemplo 5: Personalizar configuración"""
    print("\n" + "="*70)
    print("EJEMPLO 5: Configuración Personalizada")
    print("="*70)
    
    print("""
Para personalizar el sistema, editar config.py:

1. MODELO DE DETECCIÓN
   DETECTION_MODEL = 'yolov5'  # Opciones: yolov5, yolov4, etc.
   DEVICE = 'cuda'  # o 'cpu'

2. TAMAÑO DE CUADRÍCULA
   GRID_SIZE = (4, 4)  # Más celdas = más detalles, más lento

3. UMBRALES DE ALERTA
   DENSITY_ALERT_THRESHOLD = 4.0  # personas/m²
   CRITICAL_DENSITY_THRESHOLD = 6.0

4. VISUALIZACIÓN
   SHOW_DETECTIONS = True
   SHOW_HEATMAP = True
   SHOW_STATS = True
   COLORMAP = 'jet'

5. CALIBRACIÓN (importante para precisión)
   REAL_WIDTH_METERS = 50.0  # Ancho real del área
   PIXELS_PER_METER = 20.0  # Conversión píxeles a metros

Ver archivo config.py para todas las opciones disponibles.
    """)


def ejemplo_6_casos_uso():
    """Ejemplo 6: Casos de uso principales"""
    print("\n" + "="*70)
    print("EJEMPLO 6: Casos de Uso Principales")
    print("="*70)
    
    print("""
1. DETECCIÓN EN TIEMPO REAL (Eventos Masivos)
   
   python examples/realtime_detection.py --source 0  # Cámara web
   python examples/realtime_detection.py --source video.mp4  # Video
   
   Características:
   • Monitoreo continuo de multitudes
   • Alertas inmediatas ante densidades peligrosas
   • Visualización en vivo
   • Grabación de video con anotaciones

2. ANÁLISIS POST-EVENTO (Evaluación)
   
   python examples/image_analysis.py --single-image foto_evento.jpg
   
   Características:
   • Análisis detallado de fotos
   • Generación de reportes
   • Mapas de densidad
   • Recomendaciones de seguridad

3. ANÁLISIS POR LOTES (Múltiples Eventos)
   
   python examples/image_analysis.py --batch /ruta/imagenes
   
   Características:
   • Procesamiento de múltiples imágenes
   • Reportes comparativos
   • Estadísticas agregadas

4. INTEGRACIÓN CON SISTEMAS DE EMERGENCIA
   
   • Conexión con base de datos
   • APIs REST para consultas
   • Notificaciones automáticas
   • Dashboard web en tiempo real

Ver ejemplos/ para código específico de cada caso.
    """)


def ejemplo_7_recursos():
    """Ejemplo 7: Recursos y referencias"""
    print("\n" + "="*70)
    print("EJEMPLO 7: Recursos y Referencias")
    print("="*70)
    
    print("""
DOCUMENTACIÓN IMPORTANTE:

1. Modelos de Detección:
   • YOLOv5: https://github.com/ultralytics/yolov5
   • Faster R-CNN: https://pytorch.org/vision/stable/models.html
   
2. Conteo de Multitudes:
   • CSRNet: https://arxiv.org/abs/1807.10624
   • Awesome Crowd Counting: https://github.com/gjy3035/Awesome-Crowd-Counting
   
3. Datasets:
   • Pedestrian Detection: https://www.kaggle.com/datasets/constantinwerner/pedestrian-detection
   • ShanghaiTech: https://github.com/gjy3035/Awesome-Crowd-Counting
   
4. OpenCV:
   • Documentación: https://docs.opencv.org/
   • Tutoriales: https://opencv-python-tutroals.readthedocs.io/

ARCHIVOS IMPORTANTES:

• README.md - Descripción general del proyecto
• config.py - Configuración del sistema
• models/model_info.md - Información detallada de modelos
• crowd_detection.py - Módulo de detección
• density_analyzer.py - Análisis de densidad
• alert_system.py - Sistema de alertas
• utils.py - Funciones auxiliares
• examples/ - Scripts de ejemplo
    """)


def main():
    """Ejecuta los ejemplos"""
    
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║  GUÍA DE INICIO RÁPIDO                                              ║
║  Sistema de Estimación de Afluencia Masiva para Prevención de       ║
║  Desastres                                                           ║
║                                                                      ║
║  Puno, Perú                                                          ║
╚══════════════════════════════════════════════════════════════════════╝
    """)
    
    # Ejecutar ejemplos
    ejemplo_1_deteccion_basica()
    ejemplo_2_analisis_densidad()
    ejemplo_3_sistema_alertas()
    ejemplo_4_flujo_completo()
    ejemplo_5_configuracion_personalizada()
    ejemplo_6_casos_uso()
    ejemplo_7_recursos()
    
    # Información de instalación
    print("\n" + "="*70)
    print("INSTALACIÓN Y PRIMEROS PASOS")
    print("="*70)
    
    print("""
1. INSTALAR DEPENDENCIAS:
   
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\\Scripts\\activate
   pip install -r requirements.txt

2. PROBAR LA INSTALACIÓN:
   
   python quick_start.py
   python -c "import config; print('OK')"

3. USAR CON VIDEO EN TIEMPO REAL:
   
   python examples/realtime_detection.py --source 0
   
   Controles:
   • 'q' = Salir
   • 'p' = Pausar
   • 's' = Guardar fotograma

4. USAR CON IMÁGENES:
   
   python examples/image_analysis.py --single-image imagen.jpg
   python examples/image_analysis.py --batch /ruta/imagenes

SIGUIENTE:
   Lee README.md para información más detallada
   Consulta models/model_info.md para elegir mejor modelo
   Ver ejemplos en examples/ para casos específicos
    """)
    
    print("\n✓ Guía completada. ¡Listo para usar!")


if __name__ == '__main__':
    main()
