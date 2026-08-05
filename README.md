# Sistema de Estimación de Afluencia Masiva para Prevención de Desastres

## Descripción del Proyecto

Sistema de conteo de personas en multitudes para eventos masivos (Candelaria, Aniversario de Puno, etc.) que utiliza técnicas de inteligencia artificial para detectar y alertar sobre concentraciones peligrosas que podrían derivar en desastres o estampidas.

## Características

- **Detección de Personas**: Utiliza modelos preentrenados (YOLO, MobileNet) para detectar personas en imágenes y videos
- **Análisis de Densidad**: Divide el área en cuadrículas y analiza la densidad de personas por zona
- **Sistema de Alertas**: Dispara alertas cuando la densidad supera umbrales peligrosos
- **Visualización en Tiempo Real**: Muestra mapas de calor y estadísticas en vivo
- **Configuración Flexible**: Parámetros ajustables según el evento y el lugar

## Requisitos del Sistema

- Python 3.8+
- OpenCV 4.5+
- TensorFlow o PyTorch (según el modelo)
- Numpy, SciPy

## Instalación

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

## Estructura del Proyecto

```
.
├── README.md                    # Este archivo
├── requirements.txt             # Dependencias del proyecto
├── config.py                    # Configuración global
├── crowd_detection.py           # Módulo de detección de personas
├── density_analyzer.py          # Análisis de densidad y mapas de calor
├── alert_system.py              # Sistema de alertas inteligente
├── utils.py                     # Funciones utilitarias
├── examples/
│   ├── realtime_detection.py    # Ejemplo: detección en tiempo real (cámara/video)
│   └── image_analysis.py        # Ejemplo: análisis de imágenes estáticas
└── models/
    └── model_info.md            # Información sobre modelos disponibles
```

## Uso Rápido

### Análisis de una Imagen

```python
from crowd_detection import CrowdDetector
from density_analyzer import DensityAnalyzer
from alert_system import AlertSystem

# Inicializar componentes
detector = CrowdDetector(model='yolov3')
analyzer = DensityAnalyzer(grid_size=(4, 4))
alerts = AlertSystem(density_threshold=0.3)

# Procesar imagen
detections = detector.detect('imagen_evento.jpg')
density_map, stats = analyzer.analyze(detections, image_size=(1920, 1080))

# Verificar alertas
warnings = alerts.check_density(density_map, stats)
```

### Detección en Tiempo Real

```python
python examples/realtime_detection.py --source 0  # Cámara web
python examples/realtime_detection.py --source video.mp4  # Archivo de video
```

## Modelos Disponibles

### Para Detección de Personas

- **YOLOv3/v4/v5**: Rápido, preciso, ideal para tiempo real
- **Faster R-CNN**: Mayor precisión, más lento
- **EfficientDet**: Balance entre velocidad y precisión
- **MobileNet SSD**: Muy ligero, ideal para dispositivos embedded

### Para Conteo de Densidad (Alternativa)

- **CSRNet**: Especializado en conteo de multitudes
- **SASNet**: Basado en atención espacial
- **BL+SFCN**: Combinación de características locales

## Configuración de Alertas

Las alertas se basan en la densidad de personas por unidad de área:

| Nivel de Densidad | Personas/m² | Estado | Acción |
|------------------|-----------|--------|--------|
| Bajo | < 2 | Normal | Sin alertas |
| Medio | 2-4 | Precaución | Monitoreo intensivo |
| Alto | 4-6 | Peligro | Alertas visuales |
| Crítico | > 6 | Emergencia | Alertas sonoras + evacuación |

## Dataset

Se utiliza el dataset de Pedestrian Detection de Kaggle:
https://www.kaggle.com/datasets/constantinwerner/pedestrian-detection

Para descargar:
```bash
pip install kaggle
kaggle datasets download -d constantinwerner/pedestrian-detection
```

## Referencias y Recursos

- [Awesome Crowd Counting](https://github.com/gjy3035/Awesome-Crowd-Counting)
- [CSRNet: Dilated Convolutional Neural Networks for Understanding the Highly Congested Scenes](https://arxiv.org/abs/1807.10624)
- [OpenCV Documentation](https://docs.opencv.org/)
- [YOLO: Real-time Object Detection](https://github.com/ultralytics/yolov5)

## Contribución y Mejoras Futuras

- [ ] Integración con bases de datos para almacenar históricos
- [ ] Análisis predictivo de flujos de multitudes
- [ ] Integración con sistemas de seguridad y emergencia
- [ ] Dashboard web de monitoreo en tiempo real
- [ ] Modelos personalizados entrenados con eventos peruanos

## Licencia

Este proyecto se desarrolla con propósitos educativos y de prevención de desastres.

## Autor

Desarrollado para el proyecto de Prevención de Desastres en Eventos Masivos - Puno, Perú
