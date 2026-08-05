"""
Sistema de detección de multitudes en tiempo real
Procesa video en vivo desde cámara web o archivo
"""

import cv2
import argparse
import time
from pathlib import Path
import sys

# Agregar ruta del proyecto
sys.path.insert(0, str(Path(__file__).parent.parent))

from crowd_detection import CrowdDetector
from density_analyzer import DensityAnalyzer
from alert_system import AlertSystem, AlertVisualizer
from utils import VideoProcessor, ImageUtils, PerformanceMonitor
import config
from loguru import logger


def setup_logger(output_dir: str = 'logs'):
    """Configura el sistema de logging"""
    logger.add(
        f"{output_dir}/realtime_detection_{time.strftime('%Y%m%d_%H%M%S')}.log",
        format=config.LOG_FORMAT,
        level=config.LOG_LEVEL
    )


def main(args):
    """Función principal de detección en tiempo real"""
    
    # Configurar logging
    setup_logger()
    logger.info("Iniciando sistema de detección en tiempo real")
    
    # Inicializar componentes
    logger.info("Inicializando componentes...")
    detector = CrowdDetector(model=config.DETECTION_MODEL, device=config.DEVICE)
    analyzer = DensityAnalyzer(grid_size=config.GRID_SIZE)
    alert_system = AlertSystem(density_threshold=config.DENSITY_ALERT_THRESHOLD)
    video_processor = VideoProcessor()
    monitor = PerformanceMonitor()
    
    # Abrir fuente de video
    source = args.source if args.source else 0  # 0 = cámara predeterminada
    cap = cv2.VideoCapture(source)
    
    if not cap.isOpened():
        logger.error(f"No se pudo abrir fuente: {source}")
        return False
    
    # Obtener propiedades de video
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    logger.info(f"Fuente: {source}")
    logger.info(f"Resolución: {width}x{height}, FPS: {fps}")
    
    # Crear video writer si se solicita guardar
    writer = None
    if args.output:
        output_path = args.output
        writer = video_processor.create_video_writer(
            output_path, 
            fps, 
            (width, height),
            codec='mp4v'
        )
    
    # Loop de procesamiento
    frame_count = 0
    
    try:
        while True:
            frame_start = time.time()
            ret, frame = cap.read()
            
            if not ret:
                logger.info("Fin del video o error de lectura")
                break
            
            frame_count += 1
            
            # Redimensionar si es muy grande
            if width > 1280 or height > 720:
                scale = min(1280/width, 720/height)
                new_width = int(width * scale)
                new_height = int(height * scale)
                frame = cv2.resize(frame, (new_width, new_height))
            
            # Detección de personas
            detection_start = time.time()
            detections = detector.detect(frame)
            detection_time = (time.time() - detection_start) * 1000
            
            # Análisis de densidad
            analysis_start = time.time()
            density_map = analyzer.create_density_map(
                detections, 
                (frame.shape[0], frame.shape[1])
            )
            grid_stats = analyzer.analyze_grid(detections, (frame.shape[0], frame.shape[1]))
            analysis_time = (time.time() - analysis_start) * 1000
            
            # Verificar alertas
            alerts = alert_system.check_density(grid_stats)
            
            # Visualización
            result = frame.copy()
            
            # Dibujar detecciones
            if config.SHOW_DETECTIONS:
                result = detector.draw_detections(result, detections)
            
            # Dibujar mapa de calor
            if config.SHOW_HEATMAP:
                heatmap = analyzer.visualize_density_map(
                    density_map, 
                    colormap=config.COLORMAP,
                    alpha=config.HEATMAP_ALPHA
                )
                result = cv2.addWeighted(result, 0.7, heatmap, 0.3, 0)
            
            # Dibujar cuadrícula
            if config.SHOW_STATS:
                result = analyzer.draw_grid(result, grid_stats, 
                                          alert_threshold=config.DENSITY_ALERT_THRESHOLD)
            
            # Dibujar alertas
            if alerts:
                cell_bbox = {(i, j): stats['bbox'] for (i, j), stats in grid_stats.items()}
                result = AlertVisualizer.draw_alerts(result, alerts, cell_bbox)
            
            # Información en pantalla
            report = alert_system.generate_alert_report()
            result = AlertVisualizer.draw_alert_panel(result, report)
            
            # Información de rendimiento
            frame_time = (time.time() - frame_start) * 1000
            monitor.log_frame_time(frame_time)
            monitor.log_detection_time(detection_time)
            monitor.log_analysis_time(analysis_time)
            
            # Mostrar FPS
            fps_text = f"FPS: {1000/frame_time:.1f} | Personas: {len(detections)}"
            cv2.putText(result, fps_text, (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Mostrar frame
            cv2.imshow('Sistema de Detección de Multitudes - UNA Puno', result)
            
            # Guardar frame si se solicita
            if writer:
                writer.write(result)
            
            # Procesar entrada
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                logger.info("Usuario presionó 'q', saliendo...")
                break
            elif key == ord('p'):
                logger.info("Pausado")
                cv2.waitKey(0)
            elif key == ord('s'):
                output_file = f"frame_{frame_count:06d}.jpg"
                cv2.imwrite(output_file, result)
                logger.info(f"Frame guardado: {output_file}")
            
            # Log cada 30 frames
            if frame_count % 30 == 0:
                logger.info(f"Procesados {frame_count} fotogramas | "
                          f"Personas: {len(detections)} | "
                          f"Alertas activas: {report['active_alerts']}")
    
    except KeyboardInterrupt:
        logger.info("Interrupción del usuario")
    
    finally:
        # Limpiar
        logger.info("Limpiando recursos...")
        cap.release()
        if writer:
            writer.release()
        cv2.destroyAllWindows()
        
        # Reporte final
        monitor.print_report()
        logger.info(f"Total fotogramas procesados: {frame_count}")
        logger.info("Detección en tiempo real completada")
    
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='Detección de multitudes en tiempo real'
    )
    parser.add_argument('--source', type=str, default='0',
                       help='Fuente: 0 (cámara), ruta del video, o URL')
    parser.add_argument('--output', type=str, default=None,
                       help='Ruta para guardar video de salida')
    parser.add_argument('--device', type=str, default='cuda',
                       help='Dispositivo: cuda o cpu')
    parser.add_argument('--confidence', type=float, default=0.5,
                       help='Umbral de confianza de detección')
    
    args = parser.parse_args()
    
    # Convertir source a int si es cámara
    try:
        args.source = int(args.source)
    except ValueError:
        pass
    
    success = main(args)
    exit(0 if success else 1)
