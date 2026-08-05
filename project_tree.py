"""
Visualización de la estructura completa del proyecto
Genera un árbol visual de archivos y directorios
"""

import os
from pathlib import Path


def create_tree(directory, prefix="", is_last=True):
    """
    Crea una visualización en árbol de la estructura de directorios
    
    Args:
        directory: Ruta a visualizar
        prefix: Prefijo para indentación
        is_last: Es el último elemento
    """
    path = Path(directory)
    
    # Símbolo de la rama actual
    if is_last:
        current = "└── "
        extension = "    "
    else:
        current = "├── "
        extension = "│   "
    
    # Ignorar directorios
    ignore_dirs = {'.git', '__pycache__', '.venv', 'venv', 'env', '.pytest_cache'}
    ignore_files = {'.gitignore'}
    
    try:
        items = sorted(path.iterdir(), key=lambda x: (x.is_file(), x.name))
        dirs = [x for x in items if x.is_dir() and x.name not in ignore_dirs]
        files = [x for x in items if x.is_file() and x.name not in ignore_files]
        
        all_items = dirs + files
        
        for i, item in enumerate(all_items):
            is_last_item = (i == len(all_items) - 1)
            
            # Información del archivo/directorio
            if item.is_dir():
                size = len(list(item.iterdir()))
                print(f"{prefix}{current}{item.name}/ ({size} items)")
                new_prefix = prefix + (extension if not is_last else "    ")
                create_tree(item, new_prefix, is_last_item)
            else:
                # Tamaño del archivo
                size = item.stat().st_size
                if size < 1024:
                    size_str = f"{size}B"
                elif size < 1024*1024:
                    size_str = f"{size/1024:.1f}KB"
                else:
                    size_str = f"{size/(1024*1024):.1f}MB"
                print(f"{prefix}{current}{item.name} ({size_str})")
    
    except PermissionError:
        print(f"{prefix}{current}[Acceso denegado]")


def print_project_summary():
    """Imprime un resumen del proyecto"""
    
    print("""
╔════════════════════════════════════════════════════════════════════════╗
║                                                                        ║
║  ESTRUCTURA COMPLETA - SISTEMA DE ESTIMACIÓN DE AFLUENCIA MASIVA      ║
║                                                                        ║
║  Proyecto: Prevención de Desastres en Eventos Masivos                ║
║  Ubicación: /home/ArchLoq/Desktop/tareas random/5                   ║
║                                                                        ║
╚════════════════════════════════════════════════════════════════════════╝
    """)
    
    print("ÁRBOL DE DIRECTORIOS:")
    print("=" * 76)
    print()
    
    project_root = Path("/home/ArchLoq/Desktop/tareas random/5")
    
    # Mostrar estructura
    print("5/")
    create_tree(project_root, "", True)
    
    print()
    print("=" * 76)
    
    # Estadísticas
    print("\nESTADÍSTICAS DEL PROYECTO:")
    print("-" * 76)
    
    # Contar archivos
    py_files = list(project_root.rglob("*.py"))
    md_files = list(project_root.rglob("*.md"))
    txt_files = list(project_root.rglob("*.txt"))
    all_files = list(project_root.rglob("*"))
    all_files = [f for f in all_files if f.is_file() and not f.name.startswith('.')]
    
    # Contar líneas de código
    total_lines = 0
    for py_file in py_files:
        try:
            with open(py_file, 'r', encoding='utf-8', errors='ignore') as f:
                total_lines += len(f.readlines())
        except:
            pass
    
    print(f"Archivos Python (.py):          {len(py_files):3d}")
    print(f"Archivos Markdown (.md):        {len(md_files):3d}")
    print(f"Archivos de Texto (.txt):       {len(txt_files):3d}")
    print(f"Total de archivos:              {len(all_files):3d}")
    print(f"Líneas de código Python:        {total_lines:3d}")
    
    # Tamaño total
    total_size = sum(f.stat().st_size for f in all_files if f.is_file())
    print(f"Tamaño total:                   {total_size/1024:.1f}KB")
    
    print()
    print("=" * 76)
    
    # Descripción de directorios principales
    print("\nDESCRIPCIÓN DE DIRECTORIOS:")
    print("-" * 76)
    
    descriptions = {
        "examples/": {
            "realtime_detection.py": "Detección en tiempo real con cámara/video",
            "image_analysis.py": "Análisis de imágenes estáticas"
        },
        "models/": {
            "model_info.md": "Información detallada de modelos disponibles"
        }
    }
    
    for dir_name, files in descriptions.items():
        print(f"\n📁 {dir_name}")
        for file_name, desc in files.items():
            print(f"   └─ {file_name:30} {desc}")
    
    print()
    print("=" * 76)
    
    # Módulos principales
    print("\nMÓDULOS PRINCIPALES (Raíz):")
    print("-" * 76)
    
    modules = {
        "config.py": "Configuración centralizada del sistema",
        "crowd_detection.py": "Detección de personas con YOLOv5",
        "density_analyzer.py": "Análisis de densidad y mapas de calor",
        "alert_system.py": "Sistema de alertas automático",
        "utils.py": "Funciones auxiliares y utilidades",
    }
    
    for filename, desc in modules.items():
        print(f"  {filename:25} {desc}")
    
    print()
    print("=" * 76)
    
    # Documentación
    print("\nDOCUMENTACIÓN INCLUIDA:")
    print("-" * 76)
    
    docs = {
        "README.md": "Documentación principal y guía rápida",
        "INSTALACION.md": "Guía paso a paso de instalación",
        "ESTRUCTURA.md": "Explicación de arquitectura del proyecto",
        "FAQ.md": "Preguntas frecuentes y solución de problemas",
        "RESUMEN_ENTREGA.md": "Resumen completo de lo entregado",
    }
    
    for filename, desc in docs.items():
        print(f"  {filename:25} {desc}")
    
    print()
    print("=" * 76)
    
    # Scripts auxiliares
    print("\nSCRIPTS AUXILIARES:")
    print("-" * 76)
    
    scripts = {
        "quick_start.py": "Guía interactiva de inicio rápido",
        "test_installation.py": "Verificar instalación del sistema",
    }
    
    for filename, desc in scripts.items():
        print(f"  {filename:25} {desc}")
    
    print()
    print("=" * 76)
    
    # Información de inicio
    print("\n🚀 PARA COMENZAR:")
    print("-" * 76)
    
    steps = [
        "1. Instalar dependencias:          pip install -r requirements.txt",
        "2. Verificar instalación:          python test_installation.py",
        "3. Guía interactiva:               python quick_start.py",
        "4. Uso en tiempo real:             python examples/realtime_detection.py --source 0",
        "5. Análisis de imágenes:           python examples/image_analysis.py --single-image imagen.jpg",
    ]
    
    for step in steps:
        print(f"  {step}")
    
    print()
    print("=" * 76)
    
    # Documentación recomendada
    print("\n📚 LECTURA RECOMENDADA (en orden):")
    print("-" * 76)
    
    reading_order = [
        "1. README.md                      - Inicio rápido y descripción general",
        "2. INSTALACION.md                 - Guía de instalación",
        "3. FAQ.md                         - Preguntas frecuentes",
        "4. ESTRUCTURA.md                  - Arquitectura del proyecto",
        "5. models/model_info.md           - Información detallada de modelos",
        "6. config.py                      - Revisar configuración disponible",
    ]
    
    for item in reading_order:
        print(f"  {item}")
    
    print()
    print("=" * 76)
    
    # Conclusión
    print("""
✅ PROYECTO COMPLETADO

Se ha creado un sistema profesional, modular y producción-ready para:
  • Detección de personas en multitudes
  • Análisis de densidad en tiempo real
  • Sistema de alertas automático
  • Generación de reportes detallados
  • Visualización en tiempo real

Totalmente documentado y listo para usar.

¡Listo para prevenir desastres en eventos masivos!

    """)
    
    print("=" * 76)


if __name__ == '__main__':
    print_project_summary()
