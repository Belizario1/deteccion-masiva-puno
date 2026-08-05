# Guía de Instalación y Uso - Sistema de Estimación de Afluencia Masiva

## Requisitos del Sistema

- **Python:** 3.8 o superior
- **RAM:** Mínimo 4GB (recomendado 8GB+)
- **Almacenamiento:** 2-3GB para modelos y dependencias
- **GPU (opcional):** NVIDIA CUDA compatible para mejor rendimiento
  - Sin GPU: funcionará en CPU, pero más lento
  - Con GPU: rendimiento 5-10x mejor

## Instalación Paso a Paso

### 1. Instalar Python y Git

**Windows:**
- Descargar desde https://www.python.org/downloads/
- Asegurarse de marcar "Add Python to PATH" durante la instalación

**Linux/Mac:**
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install python3 python3-pip python3-venv git

# macOS (con Homebrew)
brew install python@3.10 git
```

### 2. Crear Entorno Virtual

```bash
# Navegar al directorio del proyecto
cd "5"

# Crear entorno virtual
python -m venv venv

# Activar entorno
# En Windows:
venv\Scripts\activate

# En Linux/Mac:
source venv/bin/activate
```

Debería ver `(venv)` al inicio del prompt en la terminal.

### 3. Instalar Dependencias

```bash
# Actualizar pip
pip install --upgrade pip

# Instalar dependencias del proyecto
pip install -r requirements.txt
```

**Nota:** La primera instalación puede tomar 10-15 minutos por la descarga de modelos.

### 4. Verificar Instalación

```bash
# Verificar que todo está instalado correctamente
python quick_start.py

# Debería ver un mensaje de confirmación
```

## Primeros Pasos

### Opción A: Detección con Cámara Web

```bash
python examples/realtime_detection.py --source 0
```

**Controles:**
- `q` = Salir
- `p` = Pausar
- `s` = Guardar fotograma actual
- `ESC` = Salir rápidamente

### Opción B: Analizar una Imagen

```bash
# Con una imagen específica
python examples/image_analysis.py --single-image "ruta/imagen.jpg"

# Ejemplo:
python examples/image_analysis.py --single-image "mi_foto_evento.jpg"
```

Esto generará:
- `mi_foto_evento_detecciones.jpg` - Imagen con personas detectadas
- `mi_foto_evento_mapa_calor.jpg` - Mapa de calor de densidad
- `mi_foto_evento_cuadricula.jpg` - Análisis por cuadrículas
- `mi_foto_evento_RESULTADO_FINAL.jpg` - Visualización completa
- `mi_foto_evento_reporte.json` - Datos en formato JSON

### Opción C: Analizar Múltiples Imágenes

```bash
# Procesar todas las imágenes en un directorio
python examples/image_analysis.py --batch "ruta/a/carpeta/imagenes"

# Ejemplo:
python examples/image_analysis.py --batch "./mis_fotos_evento"
```

## Uso con Videos

### Procesar Video Guardado

```bash
# Procesar video completo
python examples/realtime_detection.py --source "video.mp4" --output "video_analizado.mp4"

# Ejemplo:
python examples/realtime_detection.py --source "evento_candelaria.mp4" --output "resultado.mp4"
```

### Procesar en Tiempo Real (Cámara)

```bash
# Cámara predeterminada
python examples/realtime_detection.py --source 0

# Cámara USB específica (si tiene varias)
python examples/realtime_detection.py --source 1

# Guardar video mientras procesa
python examples/realtime_detection.py --source 0 --output "evento_grabado.mp4"
```

## Configuración Personalizada

### Editar Parámetros Principales

Abrir archivo `config.py` y modificar:

```python
# Modelo a usar (más opciones en models/model_info.md)
DETECTION_MODEL = 'yolov5'

# Dispositivo: 'cuda' (GPU) o 'cpu'
DEVICE = 'cuda'  # Cambiar a 'cpu' si no tiene GPU

# Tamaño de la cuadrícula de análisis
GRID_SIZE = (4, 4)  # Más celdas = más detalle, más lento

# Umbral para disparo de alertas (personas por m²)
DENSITY_ALERT_THRESHOLD = 4.0

# Mostrar visualizaciones
SHOW_DETECTIONS = True
SHOW_HEATMAP = True
SHOW_STATS = True
```

### Calibración Importante

Para obtener densidades precisas, debe calibrar la conversión de píxeles a metros:

```python
# Opción 1: Si conoce el ancho real del área en metros
REAL_WIDTH_METERS = 50.0  # Ancho del área capturada en metros

# Opción 2: Factor de conversión directo
# Midiendo distancia conocida en píxeles y metros
PIXELS_PER_METER = 20.0  # Ajustar según su cámara
```

## Interpretación de Resultados

### Niveles de Densidad

| Densidad | Personas/m² | Estado | Acción Recomendada |
|----------|-----------|--------|------------------|
| Normal | < 2 | ✓ Seguro | Monitoreo rutinario |
| Precaución | 2-4 | ⚠ Precaución | Aumentar vigilancia |
| Peligro | 4-6 | ⛔ Peligro | Inicio de evacuación |
| Emergencia | > 6 | 🚨 Crítico | Evacuación inmediata |

### Colores en Visualización

- **Verde:** Baja densidad (normal)
- **Amarillo:** Densidad media (precaución)
- **Naranja:** Alta densidad (peligro)
- **Rojo:** Densidad crítica (emergencia)

### Archivos Generados

Después del análisis, encontrará en la carpeta `output/`:

- **Imágenes:** Visualizaciones con detecciones, mapas de calor, etc.
- **JSON:** Datos estructurados con todas las mediciones
- **Logs:** Archivos de registro en `logs/`

## Solución de Problemas

### Problema: "ModuleNotFoundError: No module named 'torch'"

**Solución:**
```bash
# Asegúrese de que el entorno virtual está activado
# Reinstalar dependencias
pip install --upgrade torch torchvision
```

### Problema: "CUDA out of memory"

**Soluciones:**
1. Reducir tamaño de entrada en `config.py`:
   ```python
   INPUT_SIZE = 416  # Cambiar de 640 a 416
   ```

2. Usar CPU en lugar de GPU:
   ```python
   DEVICE = 'cpu'
   ```

3. Procesar frames más pequeños

### Problema: Muy lento (FPS bajo)

**Soluciones:**
1. Usar GPU: `DEVICE = 'cuda'`
2. Usar modelo más rápido:
   ```python
   # En crowd_detection.py, cambiar
   'yolov5n'  # Nano - más rápido
   ```
3. Reducir resolución o tamaño de cuadrícula

### Problema: Pocas detecciones

**Soluciones:**
1. Aumentar confianza mínima en `config.py`:
   ```python
   CONFIDENCE_THRESHOLD = 0.3  # Menos estricto
   ```

2. Mejorar iluminación en la escena

3. Usar GPU para mejor rendimiento del modelo

## Uso Avanzado

### Personalizar Visualización

Ver `utils.py` para funciones de dibujo y `alert_system.py` para personalizar alertas.

### Guardar Reportes

```bash
# Los reportes se guardan automáticamente en output/
# Formato: JSON, imagenes y logs

# Para ver reportes generados:
ls output/
```

### Integración con Otros Sistemas

Puede modificar `alert_system.py` para:
- Enviar notificaciones por email/SMS
- Comunicarse con sistemas de emergencia
- Guardar datos en base de datos
- Enviar alertas a una API remota

## Mejores Prácticas

1. **Calibración:** Siempre calibrar la conversión píxeles-metros para su cámara específica

2. **Pruebas:** Probar con videos de prueba antes de usar en eventos reales

3. **GPU:** Usar GPU si es posible para mejor rendimiento

4. **Almacenamiento:** Dejar espacio suficiente para guardar videos y reportes

5. **Documentación:** Mantener registro de cambios en `config.py`

## Recursos Adicionales

- **README.md** - Descripción general del proyecto
- **models/model_info.md** - Información detallada sobre modelos disponibles
- **examples/** - Scripts de ejemplo para diferentes casos
- **config.py** - Todas las opciones de configuración disponibles

## Soporte

Si encuentra problemas:

1. Verificar que cumple los requisitos mínimos del sistema
2. Revisar los archivos de log en `logs/`
3. Consultar `models/model_info.md` para información de modelos
4. Probar con la configuración predeterminada primero
5. Reducir gradualmente la complejidad (tamaño, modelos, etc.)

---

**¡Listo para usar!** Comience con `python quick_start.py` para una guía interactiva.
