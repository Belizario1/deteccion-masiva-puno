# Modelos Disponibles para Detección y Conteo de Multitudes

## Modelos para Detección de Personas

### 1. YOLOv5 (Recomendado - Predeterminado)

**Características:**
- Muy rápido: 30-100+ FPS en GPU
- Preciso: mAP50 de ~50 en COCO
- Ligero: disponible en variantes n, s, m, l, x
- Fácil de usar: API de PyTorch Hub
- Ampliamente utilizado en producción

**Variantes disponibles:**
```python
# En orden de tamaño y velocidad
'yolov5n' - Nano (más rápido, menos preciso)
'yolov5s' - Pequeño
'yolov5m' - Mediano (recomendado equilibrio)
'yolov5l' - Large
'yolov5x' - Extra Large (más preciso, más lento)
```

**Pros:**
- Excelente balance velocidad/precisión
- Ideal para aplicaciones en tiempo real
- Fácil de entrenar con datos personalizados
- Buena comunidad y documentación

**Contras:**
- Requiere más VRAM para variantes grandes
- No está optimizado específicamente para multitudes

**Configuración:**
```python
from crowd_detection import CrowdDetector

detector = CrowdDetector(model='yolov5', device='cuda')
# Para CPU: device='cpu'
# Para variante específica, modificar en crowd_detection.py
```

**Referencia:** https://github.com/ultralytics/yolov5

---

### 2. YOLOv8

**Características:**
- Versión más nueva de YOLO
- Mejora de ~3-5% en precisión sobre v5
- Más eficiente en memoria
- API mejorada

**Instalación:**
```bash
pip install ultralytics
```

**Pros:**
- Mejor precisión que v5
- API más limpia y moderna
- Arquitectura optimizada
- Entrenamiento más rápido

**Contras:**
- Más reciente, menos datos en campo
- Comunidad más pequeña

---

### 3. Faster R-CNN

**Características:**
- Muy preciso pero más lento (10-20 FPS en GPU)
- mAP50 de ~52 en COCO
- Bueno para análisis estático
- Backbone ResNet predeterminado

**Pros:**
- Máxima precisión
- Disponible en torchvision
- Bueno para análisis detallado

**Contras:**
- Lento para tiempo real
- Mayor consumo de VRAM
- Más complejo de configurar

**Código de ejemplo:**
```python
import torchvision.models as models
import torch

# Cargar modelo preentrenado
model = models.detection.fasterrcnn_resnet50_fpn(pretrained=True)
model.eval()
```

---

### 4. EfficientDet

**Características:**
- Buen balance entre velocidad y precisión
- Escalable a diferentes tamaños
- Más eficiente en memoria que Faster R-CNN
- Benchmark: 52.2 mAP a 38 FPS

**Pros:**
- Excelente eficiencia
- Disponible en múltiples escalas
- Buen balance velocidad/precisión
- Bajo consumo de VRAM

**Contras:**
- Menos popular que YOLO
- Comunidad más pequeña
- Documentación menos extensa

---

### 5. MobileNet SSD

**Características:**
- Ultra rápido: 100+ FPS incluso en CPU
- Ligero: ~27MB de modelo
- Especialmente bueno para dispositivos móviles/embedded
- mAP: ~25 (menos preciso pero muy rápido)

**Pros:**
- Funciona en CPU potente
- Muy bajo consumo de RAM
- Ideal para dispositivos IoT/Raspberry Pi
- Bajo latencia

**Contras:**
- Menos precisión que otros modelos
- Puede tener falsos positivos
- No ideal para multitudes densas

---

## Modelos Especializados en Conteo de Multitudes

### 1. CSRNet (Convolutional Spatial Regression Network)

**Características:**
- Especializado en conteo de densidad
- Regresión directa de mapas de densidad
- Muy preciso para eventos masivos
- Entrenado en datasets de multitudes reales

**Ventajas:**
- Diseñado específicamente para multitudes
- Mayor precisión en áreas congestionadas
- Proporciona mapa de densidad, no solo conteo
- Mejor que detección para aglomeraciones extremas

**Desventajas:**
- Requiere reentrenamiento con datos locales
- Menor velocidad que YOLO
- Menos código disponible en código abierto

**Artículo:** CSRNet: Dilated Convolutional Neural Networks for Understanding the Highly Congested Scenes
https://arxiv.org/abs/1807.10624

**Implementación:**
```python
# Repositorio: https://github.com/leeyeehoo/CSRNet-pytorch

# Instalación desde repositorio
git clone https://github.com/leeyeehoo/CSRNet-pytorch.git
cd CSRNet-pytorch
pip install -r requirements.txt
```

---

### 2. SASNet (Scene-Aware Saliency Network)

**Características:**
- Basado en atención espacial
- Entiende el contexto de la escena
- Mejor adaptación a diferentes ambientes
- Precisión de ±3.1% en ShanghaiTech

**Ventajas:**
- Awareness del contexto
- Bueno para eventos variados
- Menor reentrenamiento requerido

**Desventajas:**
- Más complejo de implementar
- Documentación limitada

---

### 3. BL+SFCN (Bayesian Learner + Spatial Full Convolutional)

**Características:**
- Combinación de características locales y globales
- Incluye incertidumbre bayesiana
- Conteo con información de confianza
- Muy preciso en multitudes variables

**Ventajas:**
- Proporciona intervalos de confianza
- Robusto a variaciones
- Mejor generalización

**Desventajas:**
- Complejo de entrenar
- Mayor tiempo computacional

---

## Datasets Disponibles

### 1. ShanghaiTech (Recomendado)

**Características:**
- 1,198 imágenes (482 de prueba)
- Rango: 33-3,139 personas por imagen
- Dos partes: outdoor e indoor
- Anotaciones de densidad

**Descarga:**
```bash
# Requiere registro
# https://www.cv-foundation.org/openaccess/content_cvpr_2016/papers/Zhang_Single-Image_Crowd_Counting_CVPR_2016_paper.pdf
```

### 2. Pedestrian Detection (Kaggle)

**Características:**
- URL: https://www.kaggle.com/datasets/constantinwerner/pedestrian-detection
- Bounding boxes de personas
- Variedad de entornos
- Anotaciones de calidad

**Descarga:**
```bash
pip install kaggle
kaggle datasets download -d constantinwerner/pedestrian-detection
```

### 3. Mall Dataset

**Características:**
- Video de centro comercial
- 2,000 fotogramas
- Densidad: 13-61 personas
- Anotaciones de ground truth

### 4. UCF_CC_50

**Características:**
- 50 imágenes
- Rango: 94-4,633 personas
- Dataset pequeño pero desafiante
- Bueno para validación

### 5. WorldExpo'10

**Características:**
- 1,133 fotogramas de video
- 5 escenas diferentes
- Densidad: 1-2,000+ personas
- Anotaciones de conteo

---

## Recomendaciones por Caso de Uso

### Para Tiempo Real (Procesamiento en Vivo)
**Recomendación:** YOLOv5m + GPU
- FPS: 30-60
- Precisión: Buena
- Latencia: < 50ms

```python
detector = CrowdDetector(model='yolov5', device='cuda')
```

### Para Análisis Estático (Fotos de Eventos)
**Recomendación:** Faster R-CNN o YOLOv5x
- Mayor precisión
- Latencia no es crítica
- Mejor detalle

### Para Dispositivos Embedded (Raspberry Pi, etc.)
**Recomendación:** MobileNet SSD + CPU
- Muy rápido en CPU
- Bajo consumo de energía
- Instalación simple

### Para Máxima Precisión
**Recomendación:** CSRNet reentrenado localmente
- Mejor para el contexto específico
- Mapas de densidad precisos
- Requiere datos de entrenamiento

### Para Multitudes Extremadamente Densas
**Recomendación:** CSRNet o SASNet
- Diseñados para este caso
- Mejor que detección individual
- Más robustos a oclusiones

---

## Instalación de Dependencias por Modelo

### YOLOv5 (Recomendado - Predeterminado)
```bash
pip install torch torchvision yolov5
```

### Faster R-CNN (PyTorch)
```bash
pip install torch torchvision
```

### CSRNet
```bash
git clone https://github.com/leeyeehoo/CSRNet-pytorch.git
cd CSRNet-pytorch
pip install -r requirements.txt
# Descargar pesos preentrenados
wget https://github.com/leeyeehoo/CSRNet-pytorch/releases/download/1.0/model_bests.pth
```

### EfficientDet
```bash
pip install pytorch-lightning
pip install effdet
```

---

## Comparación de Rendimiento

| Modelo | Velocidad | Precisión | VRAM | CPU Capable | Especializado |
|--------|-----------|-----------|------|-------------|--------------|
| YOLOv5n | ★★★★★ | ★★★☆☆ | Muy bajo | Sí | No |
| YOLOv5m | ★★★★☆ | ★★★★☆ | Medio | Parcial | No |
| YOLOv5x | ★★★☆☆ | ★★★★★ | Alto | No | No |
| Faster R-CNN | ★★★☆☆ | ★★★★★ | Alto | No | No |
| EfficientDet | ★★★★☆ | ★★★★☆ | Medio | Parcial | No |
| MobileNet | ★★★★★ | ★★☆☆☆ | Muy bajo | Sí | No |
| CSRNet | ★★★☆☆ | ★★★★★ | Medio | No | Sí |
| SASNet | ★★★☆☆ | ★★★★★ | Medio | No | Sí |

**Leyenda:** ★★★★★ = Excelente, ★☆☆☆☆ = Pobre

---

## Configuración Recomendada para Puno

Para eventos locales como la Candelaria o Aniversario:

### Opción 1: Balanceada (Recomendada)
```python
# config.py
DETECTION_MODEL = 'yolov5'
DEVICE = 'cuda'  # Si disponible, 'cpu' si no
INPUT_SIZE = 640
GRID_SIZE = (4, 4)
```

### Opción 2: Máxima Precisión
```python
# Si se cuenta con GPU potente
DETECTION_MODEL = 'yolov5'  # Cambiar a 'x' en crowd_detection.py
DEVICE = 'cuda'
INPUT_SIZE = 1280
```

### Opción 3: Para CPU sin GPU
```python
DETECTION_MODEL = 'yolov5'
DEVICE = 'cpu'
INPUT_SIZE = 416  # Reducir para velocidad
```

---

## Entrenamiento Personalizado

Para mejorar precisión en eventos locales:

```bash
# Descargar YOLOv5
git clone https://github.com/ultralytics/yolov5.git
cd yolov5

# Preparar dataset en formato YOLO
# Entrenar
python train.py --img 640 --batch 16 --epochs 100 \
  --data pedestrian.yaml --weights yolov5m.pt

# Usar modelo personalizado
python detect.py --weights runs/train/exp/weights/best.pt --source video.mp4
```

---

## Referencias

- YOLO: https://github.com/ultralytics/yolov5
- CSRNet: https://github.com/gjy3035/Awesome-Crowd-Counting
- Crowd Counting Survey: https://arxiv.org/abs/2006.02427
- PyTorch Models: https://pytorch.org/vision/stable/models.html
