#!/usr/bin/env python3
"""
Script de instalación automática con resolución de conflictos
Compatible con Python 3.8+ incluyendo Python 3.14
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(cmd, description="Ejecutando comando"):
    """Ejecuta comando y muestra resultado"""
    print(f"\n{'='*70}")
    print(f"📦 {description}")
    print(f"{'='*70}")
    print(f"$ {cmd}\n")
    
    result = os.system(cmd)
    return result == 0


def print_header():
    """Imprime encabezado"""
    print("""
╔══════════════════════════════════════════════════════════════════════╗
║  INSTALACIÓN - SISTEMA DE ESTIMACIÓN DE AFLUENCIA MASIVA            ║
║  Compatible con Python 3.8+                                         ║
╚══════════════════════════════════════════════════════════════════════╝
    """)


def check_python_version():
    """Verifica versión de Python"""
    version = sys.version_info
    print(f"\n✓ Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("✗ Se requiere Python 3.8 o superior")
        return False
    
    if version.major > 3 or (version.major == 3 and version.minor >= 13):
        print("  ⚠ Python 3.13+ detectado - Algunos paquetes pueden tener limitaciones")
    
    return True


def install_dependencies():
    """Instala dependencias principales"""
    
    print(f"\n{'='*70}")
    print("PASO 1: INSTALAR DEPENDENCIAS PRINCIPALES")
    print(f"{'='*70}\n")
    
    # Actualizar pip
    print("Actualizando pip...")
    run_command(
        f"{sys.executable} -m pip install --upgrade pip",
        "Actualizar pip"
    )
    
    # Instalar dependencias
    print("\nInstalando dependencias...")
    run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        "Instalar dependencias de requirements.txt"
    )


def verify_installation():
    """Verifica la instalación"""
    print(f"\n{'='*70}")
    print("PASO 2: VERIFICAR INSTALACIÓN")
    print(f"{'='*70}\n")
    
    required_modules = {
        'numpy': 'NumPy',
        'cv2': 'OpenCV',
        'torch': 'PyTorch',
        'torchvision': 'TorchVision',
        'scipy': 'SciPy',
        'loguru': 'Loguru'
    }
    
    all_ok = True
    for module_name, display_name in required_modules.items():
        try:
            __import__(module_name)
            print(f"  ✓ {display_name:20} - Instalado")
        except ImportError:
            print(f"  ✗ {display_name:20} - NO INSTALADO")
            all_ok = False
    
    return all_ok


def test_project():
    """Prueba el proyecto"""
    print(f"\n{'='*70}")
    print("PASO 3: PROBAR PROYECTO")
    print(f"{'='*70}\n")
    
    project_root = Path(__file__).parent
    
    # Verificar que el proyecto carga correctamente
    sys.path.insert(0, str(project_root))
    
    try:
        import config
        print("  ✓ Configuración cargada correctamente")
        
        from crowd_detection import CrowdDetector
        print("  ✓ Módulo de detección importado")
        
        from density_analyzer import DensityAnalyzer
        print("  ✓ Módulo de análisis importado")
        
        from alert_system import AlertSystem
        print("  ✓ Sistema de alertas importado")
        
        from utils import VideoProcessor
        print("  ✓ Utilidades importadas")
        
        return True
    except Exception as e:
        print(f"  ✗ Error importando módulos: {e}")
        return False


def print_next_steps():
    """Imprime próximos pasos"""
    print(f"\n{'='*70}")
    print("✅ INSTALACIÓN COMPLETADA")
    print(f"{'='*70}\n")
    
    print("🚀 PRÓXIMOS PASOS:\n")
    print("  1. Guía interactiva:")
    print("     python quick_start.py\n")
    
    print("  2. Verificar instalación completa:")
    print("     python test_installation.py\n")
    
    print("  3. Usar con cámara web:")
    print("     python examples/realtime_detection.py --source 0\n")
    
    print("  4. Analizar imagen:")
    print("     python examples/image_analysis.py --single-image imagen.jpg\n")
    
    print("📚 DOCUMENTACIÓN:\n")
    print("  - README.md              - Descripción general")
    print("  - INSTALACION.md         - Guía de instalación")
    print("  - FAQ.md                 - Preguntas frecuentes")
    print("  - ESTRUCTURA.md          - Arquitectura del proyecto")
    print("  - models/model_info.md   - Información de modelos\n")


def main():
    """Función principal"""
    
    print_header()
    
    # Verificar Python
    if not check_python_version():
        print("\n✗ Instalación cancelada")
        return False
    
    # Instalar dependencias
    install_dependencies()
    
    # Verificar
    if not verify_installation():
        print("\n⚠ Algunos paquetes no se instalaron correctamente")
        print("  Intente ejecutar nuevamente o consulte FAQ.md")
        return False
    
    # Probar proyecto
    if not test_project():
        print("\n⚠ Error al cargar módulos del proyecto")
        print("  Consulte FAQ.md para solución de problemas")
        return False
    
    # Éxito
    print_next_steps()
    
    print(f"{'='*70}\n")
    return True


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
