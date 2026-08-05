"""
Análisis de imágenes estáticas para estimación de afluencia
Detecta personas y genera alertas basadas en densidad
"""

import cv2
import argparse
import json
from pathlib import Path
import sys
import time

# Agregar ruta del proyecto
sys.path.insert(0, str(Path(__file__).parent.parent))

from crowd_detection import CrowdDetector
from density_analyzer import DensityAnalyzer
from alert_system import AlertSystem, AlertVisualizer
from utils import ImageUtils, ReportGenerator, CalibrationHelper
import config
from loguru import logger


def setup_logger():
    """Configura el sistema de logging"""
    logger.add(
        f"{config.LOGS_DIR}/image_analysis_{time.strftime('%Y%m%d_%H%M%S')}.log",
        format=config.LOG_FORMAT,
        level=config.LOG_LEVEL
    )


def analyze_single_image(image_path: str, 
                        output_dir: str = None,
                        save_visualizations: bool = True) -> dict:
    """
    Analiza una imagen individual
    
    Args:
        image_path: Ruta de la imagen
        output_dir: Directorio para guardar resultados
        save_visualizations: Guardar imágenes de visualización
    
    Returns:
        Diccionario con resultados del análisis
    """
    
    logger.info(f"Analizando imagen: {image_path}")
    
    # Crear directorio de salida
    if output_dir is None:
        output_dir = config.OUTPUT_DIR
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Cargar imagen
    image = ImageUtils.load_image(image_path)
    if image is None:
        return None
    
    image_name = Path(image_path).stem
    height, width = image.shape[:2]
    logger.info(f"Imagen: {width}x{height} píxeles")
    
    # Inicializar componentes
    detector = CrowdDetector(model=config.DETECTION_MODEL, device=config.DEVICE)
    analyzer = DensityAnalyzer(grid_size=config.GRID_SIZE)
    alert_system = AlertSystem(density_threshold=config.DENSITY_ALERT_THRESHOLD)
    
    # Detección
    logger.info("Ejecutando detección de personas...")
    detections = detector.detect(image)
    logger.info(f"Detectadas {len(detections)} personas")
    
    # Obtener estadísticas de detección
    detection_stats = detector.get_statistics(detections)
    
    # Análisis de densidad
    logger.info("Analizando densidad...")
    density_map = analyzer.create_density_map(detections, (height, width))
    grid_stats = analyzer.analyze_grid(detections, (height, width))
    report = analyzer.generate_report(detections, (height, width))
    
    # Alertas
    logger.info("Verificando alertas...")
    alerts = alert_system.check_density(grid_stats)
    alert_report = alert_system.generate_alert_report()
    
    # Crear imágenes de salida
    if save_visualizations:
        logger.info("Generando visualizaciones...")
        
        # 1. Imagen con detecciones
        img_detections = image.copy()
        img_detections = detector.draw_detections(img_detections, detections)
        detection_path = Path(output_dir) / f"{image_name}_detecciones.jpg"
        ImageUtils.save_image(img_detections, str(detection_path))
        
        # 2. Mapa de calor
        img_heatmap = analyzer.visualize_density_map(density_map, colormap=config.COLORMAP)
        heatmap_path = Path(output_dir) / f"{image_name}_mapa_calor.jpg"
        ImageUtils.save_image(img_heatmap, str(heatmap_path))
        
        # 3. Imagen con cuadrícula y densidad
        img_grid = image.copy()
        img_grid = analyzer.draw_grid(img_grid, grid_stats, 
                                      alert_threshold=config.DENSITY_ALERT_THRESHOLD)
        grid_path = Path(output_dir) / f"{image_name}_cuadricula.jpg"
        ImageUtils.save_image(img_grid, str(grid_path))
        
        # 4. Imagen con alertas
        if alerts:
            img_alerts = image.copy()
            cell_bbox = {(i, j): stats['bbox'] for (i, j), stats in grid_stats.items()}
            img_alerts = AlertVisualizer.draw_alerts(img_alerts, alerts, cell_bbox)
            alerts_path = Path(output_dir) / f"{image_name}_alertas.jpg"
            ImageUtils.save_image(img_alerts, str(alerts_path))
        
        # 5. Imagen combinada final
        result = image.copy()
        result = detector.draw_detections(result, detections, color=(0, 255, 0), thickness=1)
        result = analyzer.draw_grid(result, grid_stats, 
                                   alert_threshold=config.DENSITY_ALERT_THRESHOLD)
        
        # Superponer heatmap
        heatmap = analyzer.visualize_density_map(density_map, colormap=config.COLORMAP)
        result = cv2.addWeighted(result, 0.7, heatmap, 0.3, 0)
        
        # Dibujar alertas
        if alerts:
            cell_bbox = {(i, j): stats['bbox'] for (i, j), stats in grid_stats.items()}
            result = AlertVisualizer.draw_alerts(result, alerts, cell_bbox)
            result = AlertVisualizer.draw_alert_panel(result, alert_report)
        
        final_path = Path(output_dir) / f"{image_name}_RESULTADO_FINAL.jpg"
        ImageUtils.save_image(result, str(final_path))
    
    # Preparar resultados
    results = {
        'image_info': {
            'path': image_path,
            'width': width,
            'height': height,
            'area_pixels': width * height
        },
        'detection_stats': detection_stats,
        'density_analysis': {
            'total_people': report['total_people'],
            'avg_density': report['avg_density'],
            'max_density': report['max_density'],
            'min_density': report['min_density'],
            'critical_cells': report['critical_cells'],
            'alert_level': report['alert_level']
        },
        'alerts': {
            'total_alerts': alert_report['total_alerts'],
            'active_alerts': alert_report['active_alerts'],
            'alert_distribution': alert_report['alert_counts'],
            'high_density_zones': report['high_density_zones']
        },
        'recommendations': generate_recommendations(report)
    }
    
    return results


def generate_recommendations(report: dict) -> list:
    """
    Genera recomendaciones basadas en el análisis
    
    Args:
        report: Reporte de análisis
    
    Returns:
        Lista de recomendaciones
    """
    recommendations = []
    
    max_density = report['max_density']
    alert_level = report['alert_level']
    
    if alert_level == 'normal':
        recommendations.append("✓ Situación bajo control")
        recommendations.append("- Mantener monitoreo rutinario")
    
    elif alert_level == 'precaution':
        recommendations.append("⚠ PRECAUCIÓN RECOMENDADA")
        recommendations.append(f"- Densidad máxima: {max_density:.2f} personas/m²")
        recommendations.append("- Aumentar vigilancia de seguridad")
        recommendations.append("- Tener personal de emergencia en alerta")
        recommendations.append("- Preparar rutas de evacuación")
    
    elif alert_level == 'danger':
        recommendations.append("⛔ PELIGRO - ACCIÓN INMEDIATA REQUERIDA")
        recommendations.append(f"- Densidad máxima: {max_density:.2f} personas/m²")
        recommendations.append("- Activar plan de evacuación parcial")
        recommendations.append("- Redirigir flujos de personas")
        recommendations.append("- Aumentar personal de seguridad en zonas críticas")
    
    elif alert_level == 'emergency':
        recommendations.append("🚨 EMERGENCIA - EVACUACIÓN INMEDIATA")
        recommendations.append(f"- Densidad máxima: {max_density:.2f} personas/m²")
        recommendations.append("- INICIAR EVACUACIÓN TOTAL")
        recommendations.append("- Contactar autoridades de emergencia")
        recommendations.append("- Desplegar todos los recursos de seguridad")
    
    if report['critical_cells'] > 0:
        recommendations.append(f"- {report['critical_cells']} zona(s) en estado crítico requieren atención inmediata")
    
    return recommendations


def batch_analyze_images(directory: str, output_dir: str = None) -> list:
    """
    Analiza todas las imágenes en un directorio
    
    Args:
        directory: Directorio con imágenes
        output_dir: Directorio para resultados
    
    Returns:
        Lista con resultados de todos los análisis
    """
    logger.info(f"Analizando imágenes en: {directory}")
    
    results = []
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
    
    image_paths = [p for p in Path(directory).rglob('*') 
                  if p.suffix.lower() in image_extensions]
    
    logger.info(f"Encontradas {len(image_paths)} imágenes")
    
    for i, image_path in enumerate(image_paths, 1):
        logger.info(f"[{i}/{len(image_paths)}] Procesando: {image_path.name}")
        
        try:
            result = analyze_single_image(str(image_path), output_dir)
            if result:
                results.append(result)
        except Exception as e:
            logger.error(f"Error procesando {image_path}: {e}")
    
    return results


def main(args):
    """Función principal"""
    
    setup_logger()
    logger.info("=== Sistema de Análisis de Afluencia Masiva ===")
    logger.info(f"Configuración:")
    logger.info(f"  Modelo: {config.DETECTION_MODEL}")
    logger.info(f"  Dispositivo: {config.DEVICE}")
    logger.info(f"  Umbral de alerta: {config.DENSITY_ALERT_THRESHOLD} personas/m²")
    
    output_dir = args.output or config.OUTPUT_DIR
    
    # Análisis por tipo de entrada
    if args.single_image:
        # Análisis de imagen única
        logger.info(f"Analizando imagen: {args.single_image}")
        result = analyze_single_image(args.single_image, output_dir, 
                                     save_visualizations=not args.no_viz)
        
        if result:
            # Mostrar resultados en consola
            print("\n" + "="*70)
            print("RESULTADO DEL ANÁLISIS")
            print("="*70)
            print(f"\nImagen: {result['image_info']['path']}")
            print(f"Resolución: {result['image_info']['width']}x{result['image_info']['height']}")
            print(f"\nDetecciones:")
            print(f"  Total de personas: {result['detection_stats']['total_people']}")
            print(f"  Confianza promedio: {result['detection_stats']['avg_confidence']:.2f}")
            
            print(f"\nAnálisis de Densidad:")
            density = result['density_analysis']
            print(f"  Densidad promedio: {density['avg_density']:.2f} personas/m²")
            print(f"  Densidad máxima: {density['max_density']:.2f} personas/m²")
            print(f"  Nivel de alerta: {density['alert_level'].upper()}")
            print(f"  Zonas críticas: {density['critical_cells']}")
            
            print(f"\nAlertas:")
            alerts = result['alerts']
            print(f"  Total: {alerts['total_alerts']}")
            print(f"  Activas: {alerts['active_alerts']}")
            
            print(f"\nRecomendaciones:")
            for rec in result['recommendations']:
                print(f"  {rec}")
            
            # Guardar reporte JSON
            if not args.no_json:
                json_path = Path(output_dir) / f"{Path(args.single_image).stem}_reporte.json"
                ReportGenerator.generate_json_report(result, str(json_path))
                logger.info(f"Reporte JSON guardado: {json_path}")
            
            print("\n" + "="*70)
            print("Archivos guardados en:", output_dir)
            print("="*70)
    
    elif args.batch:
        # Análisis por lotes
        logger.info(f"Análisis por lotes: {args.batch}")
        results = batch_analyze_images(args.batch, output_dir)
        
        # Guardar reporte combinado
        if results:
            combined_report = {
                'total_images': len(results),
                'images_analyzed': [r['image_info']['path'] for r in results],
                'summary': {
                    'avg_max_density': sum(r['density_analysis']['max_density'] for r in results) / len(results),
                    'images_with_alerts': sum(1 for r in results if r['alerts']['total_alerts'] > 0),
                    'emergency_detected': any(r['density_analysis']['alert_level'] == 'emergency' for r in results)
                }
            }
            
            report_path = Path(output_dir) / f"reporte_lote_{time.strftime('%Y%m%d_%H%M%S')}.json"
            ReportGenerator.generate_json_report(combined_report, str(report_path))
            logger.info(f"Reporte de lote guardado: {report_path}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Análisis de imágenes para estimación de afluencia masiva'
    )
    parser.add_argument('--single-image', type=str, default=None,
                       help='Ruta de imagen única para analizar')
    parser.add_argument('--batch', type=str, default=None,
                       help='Directorio con imágenes para análisis por lotes')
    parser.add_argument('--output', type=str, default=None,
                       help='Directorio de salida para resultados')
    parser.add_argument('--device', type=str, default='cuda',
                       help='Dispositivo: cuda o cpu')
    parser.add_argument('--no-viz', action='store_true',
                       help='No guardar imágenes de visualización')
    parser.add_argument('--no-json', action='store_true',
                       help='No guardar reportes JSON')
    
    args = parser.parse_args()
    
    if not args.single_image and not args.batch:
        parser.print_help()
        print("\nEjemplos:")
        print("  python image_analysis.py --single-image foto_evento.jpg")
        print("  python image_analysis.py --batch /ruta/a/imagenes")
    else:
        main(args)
