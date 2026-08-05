"""
Script de prueba para verificar instalación del sistema
Valida que todos los módulos están correctamente instalados
"""

import sys
import importlib
from pathlib import Path


def check_module(module_name: str, display_name: str = None) -> bool:
    """Verifica si un módulo está instalado"""
    if display_name is None:
        display_name = module_name
    
    try:
        __import__(module_name)
        print(f"  ✓ {display_name:20} - Instalado")
        return True
    except ImportError:
        print(f"  ✗ {display_name:20} - NO INSTALADO")
        return False


def check_project_files() -> bool:
    """Verifica que los archivos del proyecto existen"""
    print("\n" + "="*70)
    print("VERIFICAR ARCHIVOS DEL PROYECTO")
    print("="*70)
    
    required_files = [
        'config.py',
        'crowd_detection.py',
        'density_analyzer.py',
        'alert_system.py',
        'utils.py',
        'quick_start.py',
        'requirements.txt',
        'README.md',
        'INSTALACION.md',
        'examples/realtime_detection.py',
        'examples/image_analysis.py',
        'models/model_info.md'
    ]
    
    all_exist = True
    for file_path in required_files:
        full_path = Path(__file__).parent / file_path
        if full_path.exists():
            print(f"  ✓ {file_path}")
        else:
            print(f"  ✗ {file_path} - NO ENCONTRADO")
            all_exist = False
    
    return all_exist


def check_dependencies() -> bool:
    """Verifica las dependencias principales"""
    print("\n" + "="*70)
    print("VERIFICAR DEPENDENCIAS")
    print("="*70)
    
    dependencies = {
        'numpy': 'NumPy',
        'cv2': 'OpenCV',
        'torch': 'PyTorch',
        'torchvision': 'TorchVision',
        'scipy': 'SciPy',
        'loguru': 'Loguru',
        'PIL': 'Pillow',
        'matplotlib': 'Matplotlib',
        'sklearn': 'Scikit-learn'
    }
    
    all_ok = True
    for module, display in dependencies.items():
        if not check_module(module, display):
            all_ok = False
    
    return all_ok


def check_project_modules() -> bool:
    """Verifica los módulos del proyecto"""
    print("\n" + "="*70)
    print("VERIFICAR MÓDULOS DEL PROYECTO")
    print("="*70)
    
    modules = {
        'config': 'Configuración',
        'crowd_detection': 'Detección de Multitudes',
        'density_analyzer': 'Análisis de Densidad',
        'alert_system': 'Sistema de Alertas',
        'utils': 'Utilidades'
    }
    
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))
    
    all_ok = True
    for module, display in modules.items():
        try:
            __import__(module)
            print(f"  ✓ {display:30} - OK")
        except Exception as e:
            print(f"  ✗ {display:30} - ERROR: {e}")
            all_ok = False
    
    return all_ok


def check_gpu_availability() -> bool:
    """Verifica disponibilidad de GPU"""
    print("\n" + "="*70)
    print("VERIFICAR GPU")
    print("="*70)
    
    try:
        import torch
        if torch.cuda.is_available():
            print(f"  ✓ CUDA disponible")
            print(f"    Device: {torch.cuda.get_device_name(0)}")
            print(f"    VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f}GB")
            return True
        else:
            print(f"  ⚠ CUDA no disponible - Se usará CPU")
            print(f"    Nota: El sistema funcionará pero será más lento")
            return False
    except Exception as e:
        print(f"  ⚠ Error verificando GPU: {e}")
        return False


def check_opencv_backends() -> bool:
    """Verifica backends disponibles en OpenCV"""
    print("\n" + "="*70)
    print("VERIFICAR BACKENDS DE OPENCV")
    print("="*70)
    
    try:
        import cv2
        print(f"  ✓ OpenCV versión: {cv2.__version__}")
        
        # Verificar disponibilidad de codecs
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        print(f"  ✓ Codec mp4v disponible")
        
        return True
    except Exception as e:
        print(f"  ✗ Error con OpenCV: {e}")
        return False


def test_config_loading():
    """Prueba cargar la configuración"""
    print("\n" + "="*70)
    print("PRUEBA CARGAR CONFIGURACIÓN")
    print("="*70)
    
    try:
        import config
        
        print(f"  ✓ Configuración cargada correctamente")
        print(f"\n  Parámetros principales:")
        print(f"    - Modelo de detección: {config.DETECTION_MODEL}")
        print(f"    - Dispositivo: {config.DEVICE}")
        print(f"    - Tamaño de cuadrícula: {config.GRID_SIZE}")
        print(f"    - Umbral de alerta: {config.DENSITY_ALERT_THRESHOLD} personas/m²")
        print(f"    - Tamaño de entrada: {config.INPUT_SIZE}x{config.INPUT_SIZE}")
        
        return True
    except Exception as e:
        print(f"  ✗ Error cargando configuración: {e}")
        return False


def print_system_info():
    """Imprime información del sistema"""
    print("\n" + "="*70)
    print("INFORMACIÓN DEL SISTEMA")
    print("="*70)
    
    import platform
    import os
    
    print(f"  Sistema operativo: {platform.system()} {platform.release()}")
    print(f"  Arquitectura: {platform.machine()}")
    print(f"  Procesador: {platform.processor()}")
    print(f"  Python: {platform.python_version()}")
    print(f"  Directorio: {Path(__file__).parent}")
    print(f"  Espacio disponible: {get_disk_space()}")


def get_disk_space():
    """Obtiene espacio disponible"""
    try:
        import shutil
        path = Path(__file__).parent
        total, used, free = shutil.disk_usage(path)
        return f"{free / (1024**3):.2f}GB"
    except:
        return "N/A"


def print_recommendations(results: dict):
    """Imprime recomendaciones basadas en los resultados"""
    print("\n" + "="*70)
    print("RECOMENDACIONES")
    print("="*70)
    
    all_ok = all(results.values())
    
    if all_ok:
        print("""
  ✓ SISTEMA LISTO PARA USAR
  
  Próximos pasos:
  1. python quick_start.py          - Guía interactiva
  2. python examples/realtime_detection.py --source 0  - Prueba con cámara
  3. python examples/image_analysis.py --single-image imagen.jpg  - Analizar imagen
  
  Documentación:
  - README.md - Descripción general
  - INSTALACION.md - Guía de instalación
  - models/model_info.md - Información de modelos
        """)
    else:
        print("""
  ⚠ ALGUNAS VERIFICACIONES FALLARON
  
  Soluciones:
  1. Verificar que está en el entorno virtual correcto
  2. Reinstalar dependencias: pip install -r requirements.txt
  3. Actualizar pip: pip install --upgrade pip
  4. Verificar conexión a internet
  
  Si persisten los problemas:
  1. Eliminar carpeta venv
  2. Crear nuevo entorno virtual
  3. Instalar dependencias desde cero
        """)
    
    if not results.get('gpu', False):
        print("""
  ℹ GPU NO DISPONIBLE
  
  El sistema funcionará con CPU, pero será más lento.
  Para usar GPU:
  1. Instalar NVIDIA CUDA: https://developer.nvidia.com/cuda-downloads
  2. Instalar cuDNN: https://developer.nvidia.com/cudnn
  3. Reinstalar PyTorch con soporte CUDA
  
  O cambiar en config.py:
    DEVICE = 'cpu'
        """)


def main():
    """Ejecuta todas las verificaciones"""
    
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║  VERIFICACIÓN DE INSTALACIÓN - SISTEMA DE AFLUENCIA MASIVA          ║
╚══════════════════════════════════════════════════════════════════════╝
    """)
    
    results = {}
    
    # Ejecutar verificaciones
    print_system_info()
    results['files'] = check_project_files()
    results['dependencies'] = check_dependencies()
    results['modules'] = check_project_modules()
    results['gpu'] = check_gpu_availability()
    results['opencv'] = check_opencv_backends()
    results['config'] = test_config_loading()
    
    # Resumen
    print("\n" + "="*70)
    print("RESUMEN")
    print("="*70)
    
    status = "✓ LISTO" if all(results.values()) else "⚠ ADVERTENCIAS"
    print(f"\nEstado general: {status}")
    
    for check, result in results.items():
        symbol = "✓" if result else "✗"
        print(f"  {symbol} {check.replace('_', ' ').title():30} {'OK' if result else 'FALLA'}")
    
    # Imprimir recomendaciones
    print_recommendations(results)
    
    print("\n" + "="*70)
    
    return 0 if all(results.values()) else 1


if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
