# Preguntas Frecuentes y Solución de Problemas

## Instalación

### P: ¿Qué versión de Python necesito?
**R:** Python 3.8 o superior. Verificar con:
```bash
python --version
```

### P: ¿Cuánto espacio en disco necesito?
**R:** Aproximadamente 3-4GB:
- Dependencias Python: ~2GB
- Modelos preentrenados: ~500MB
- Espacio para resultados: ~500MB-1GB

### P: ¿Necesito GPU?
**R:** No es obligatorio, pero muy recomendable:
- **Con GPU:** 30-60 FPS en tiempo real
- **Sin GPU (CPU):** 2-5 FPS en tiempo real

Para CPU puro, es mejor usar imágenes estáticas.

### P: ¿Cuál es la tarjeta gráfica mínima recomendada?
**R:** NVIDIA con CUDA compute capability 6.0+:
- RTX 2060 o superior (ideal)
- GTX 1060 o superior (aceptable)
- GTX 960 o superior (mínimo)

---

## Detección y Análisis

### P: ¿Por qué detecta pocas personas?
**R:** Posibles causas:
1. Umbral de confianza muy alto
   - Solución: Reducir en `config.py`:
   ```python
   CONFIDENCE_THRESHOLD = 0.3  # Reducir de 0.5
   ```

2. Mala iluminación
   - Solución: Mejorar luz de la escena

3. Personas muy pequeñas o lejanas
   - Solución: Aumentar resolución de entrada:
   ```python
   INPUT_SIZE = 1280  # Cambiar de 640
   ```

4. Modelo insuficiente
   - Solución: Usar modelo más grande:
   ```python
   # En crowd_detection.py, cambiar 'yolov5m' por 'yolov5l' o 'yolov5x'
   ```

### P: ¿Por qué hay falsos positivos?
**R:** El modelo detecta objetos que no son personas:
1. Usar modelo mejor entrenado
2. Filtrar por tamaño de bounding box:
   ```python
   # En density_analyzer.py, agregar filtro de área mínima
   if detection.area < min_area:
       continue
   ```

3. Aumentar confianza mínima
4. Entrenar modelo personalizado con datos locales

### P: ¿Cómo calibro la conversión píxeles-metros?
**R:** Dos métodos:

**Método 1: Distancia conocida**
1. Medir una distancia conocida en la escena (ej: 10 metros)
2. Contar píxeles de esa distancia (ej: 200 píxeles)
3. En `config.py`:
```python
PIXELS_PER_METER = 200 / 10  # = 20
```

**Método 2: Altura de cámara**
1. Medir altura de cámara (ej: 5 metros)
2. Conocer FOV horizontal (ej: 60 grados)
3. Usar `CalibrationHelper`:
```python
from utils import CalibrationHelper
ppm = CalibrationHelper.calibrate_from_camera_height(
    camera_height_meters=5.0,
    horizontal_fov_degrees=60,
    image_width_pixels=1920
)
config.PIXELS_PER_METER = ppm
```

---

## Rendimiento

### P: ¿Por qué es tan lento?
**R:** Posibles causas:

1. **Usando CPU en lugar de GPU**
   - Solución: Instalar CUDA y cambiar `config.DEVICE = 'cuda'`

2. **Modelo muy grande**
   - Solución: Cambiar a modelo más pequeño en `crowd_detection.py`:
   ```python
   'yolov5n'  # Nano - más rápido
   'yolov5s'  # Small
   ```

3. **Resolución muy alta**
   - Solución: Reducir en `config.py`:
   ```python
   INPUT_SIZE = 416  # Cambiar de 640
   ```

4. **Cuadrícula muy grande**
   - Solución: Reducir en `config.py`:
   ```python
   GRID_SIZE = (2, 2)  # Cambiar de (4, 4)
   ```

### P: ¿Cuántos FPS debo esperar?

| Configuración | GPU | CPU |
|---------------|-----|-----|
| yolov5n (416) | 60+ | 5-10 |
| yolov5n (640) | 30+ | 2-5 |
| yolov5m (416) | 30+ | 2-3 |
| yolov5m (640) | 15+ | 1-2 |
| yolov5x (640) | 5-10 | <1 |

### P: Me queda sin memoria (CUDA out of memory)
**R:** Soluciones:
1. Reducir tamaño de entrada:
```python
INPUT_SIZE = 416
```

2. Procesar frames redimensionados
3. Usar modelo más pequeño
4. Usar CPU en lugar de GPU

---

## Alertas

### P: ¿Las alertas se disparan demasiado?
**R:** Aumentar cooldown:
```python
alert_system = AlertSystem(cooldown_seconds=15)  # Cambiar de 5
```

O aumentar umbral de densidad:
```python
config.DENSITY_ALERT_THRESHOLD = 6.0  # Cambiar de 4.0
```

### P: ¿No se disparan las alertas?
**R:** Verificar:
1. Umbral de alerta correcto:
```python
config.DENSITY_ALERT_THRESHOLD = 4.0
```

2. Calibración de píxeles-metros correcta

3. Estoy detectando suficientes personas:
```python
config.MIN_PEOPLE_FOR_ALERT = 5  # Cambiar si es necesario
```

### P: ¿Cómo cambio los niveles de alerta?
**R:** Editar en `config.py`:
```python
DENSITY_LEVELS = {
    'normal': (0, 2),
    'precaution': (2, 4),
    'danger': (4, 6),
    'emergency': (6, float('inf'))
}
```

---

## Visualización

### P: No veo las alertas en la imagen
**R:** Verificar:
1. Habilitar visualización en `config.py`:
```python
SHOW_STATS = True
```

2. Hay realmente alertas (densidad > umbral)

3. Ventana de visualización está activa

### P: ¿Cómo cambio el mapa de colores?
**R:** En `config.py`:
```python
COLORMAP = 'jet'  # Opciones: jet, hot, viridis, plasma, cool, spring, summer, autumn, winter
```

### P: El mapa de calor es muy transparente/opaco
**R:** Ajustar en `config.py`:
```python
HEATMAP_ALPHA = 0.5  # 0=opaco, 1=transparente. Cambiar según necesidad
```

---

## Datos y Reportes

### P: ¿Dónde se guardan los resultados?
**R:** En la carpeta `output/` en el directorio del proyecto.
Subcarpetas:
- `output/images/` - Imágenes procesadas
- `output/videos/` - Videos procesados
- `output/reports/` - Reportes JSON

### P: ¿Cómo extraigo los datos para análisis?
**R:** Los reportes JSON contienen toda la información:
```python
import json
with open('output/reports/reporte.json') as f:
    data = json.load(f)
    print(data['density_analysis']['max_density'])
```

### P: ¿Puedo guardar en CSV en lugar de JSON?
**R:** Sí, editar `examples/image_analysis.py` y usar:
```python
from utils import ReportGenerator
ReportGenerator.generate_csv_report(detections, 'output.csv')
```

---

## Configuración Avanzada

### P: ¿Cómo entreno un modelo personalizado?
**R:** Usando YOLOv5:
```bash
# Descargar YOLOv5
git clone https://github.com/ultralytics/yolov5.git
cd yolov5

# Preparar dataset en formato YOLO
# (ver documentación de YOLOv5)

# Entrenar
python train.py --img 640 --batch 16 --epochs 100 \
  --data dataset.yaml --weights yolov5m.pt --device 0
```

### P: ¿Cómo integro un modelo personalizado?
**R:** Modificar `crowd_detection.py`:
```python
def _load_model(self):
    # Agregar soporte para tu modelo
    if self.model_type == 'mi_modelo':
        self.model = torch.load('ruta/modelo.pth')
```

### P: ¿Cómo cambio a otro modelo?
**R:** Modificar `config.py`:
```python
DETECTION_MODEL = 'faster_rcnn'  # o 'efficientdet', etc.
```

Luego implementar en `crowd_detection.py`.

---

## Integración

### P: ¿Cómo integro con mi sistema de emergencia?
**R:** Opciones:
1. Modificar `alert_system.py` para enviar alertas
2. Crear API REST con Flask/FastAPI
3. Guardar en base de datos y consumir desde allí

Ejemplo básico:
```python
def _trigger_alert(self, alert):
    # Enviar a tu sistema
    requests.post('http://sistema-emergencia/alert', json=alert.to_dict())
```

### P: ¿Puedo usar esto en una página web?
**R:** Sí, crear una API REST:
```bash
pip install flask
# Crear app.py con rutas
python app.py
```

---

## Depuración

### P: El sistema se cuelga
**R:** Posibles causas:
1. Modelo descargándose por primera vez (puede tomar minutos)
2. Falta de memoria
3. Archivo de video corrupto

Soluciones:
- Esperar a que termine la descarga
- Reducir tamaño de entrada
- Usar otro archivo

### P: ¿Cómo veo los logs?
**R:** En carpeta `logs/`:
```bash
tail -f logs/realtime_detection_*.log
```

### P: ¿Cómo limpio archivos temporales?
**R:** 
```bash
rm -rf output/*
rm -rf logs/*
rm -rf __pycache__
```

---

## Soporte

Si el problema persiste:

1. **Revisar logs:**
```bash
cat logs/realtime_detection_*.log | grep ERROR
```

2. **Ejecutar test de instalación:**
```bash
python test_installation.py
```

3. **Verificar requisitos:**
- ✓ Python 3.8+
- ✓ Espacio en disco (>3GB)
- ✓ Conexión a internet (para descargar modelos)
- ✓ CUDA/GPU configurado (si usa GPU)

4. **Reinstalar desde cero:**
```bash
deactivate
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

**Última actualización:** 2024
**Para más información:** Consultar README.md, ESTRUCTURA.md, INSTALACION.md
