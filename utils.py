from typing import Optional
"""
Funciones utilitarias para el sistema de estimación de afluencia
"""

import cv2
import numpy as np
import os
from datetime import datetime
from pathlib import Path
from loguru import logger

import config


class VideoProcessor:
    """Procesa videos para detección de multitudes"""
    
    def __init__(self, output_dir: str = None):
        """
        Inicializa el procesador de video
        
        Args:
            output_dir: Directorio para guardar resultados
        """
        self.output_dir = output_dir or config.OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)
    
    def open_video(self, video_path: str) -> tuple[cv2.VideoCapture, dict]:
        """
        Abre un archivo de video
        
        Args:
            video_path: Ruta del video
        
        Returns:
            Tupla (VideoCapture, diccionario de propiedades)
        """
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"No se pudo abrir video: {video_path}")
        
        properties = {
            'fps': cap.get(cv2.CAP_PROP_FPS),
            'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'duration': cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
        }
        
        logger.info(f"Video abierto: {video_path}")
        logger.info(f"  Resolución: {properties['width']}x{properties['height']}")
        logger.info(f"  FPS: {properties['fps']}")
        logger.info(f"  Duración: {properties['duration']:.2f}s")
        
        return cap, properties
    
    def create_video_writer(self, 
                           output_path: str,
                           fps: int,
                           size: tuple[int, int],
                           codec: str = 'mp4v') -> cv2.VideoWriter:
        """
        Crea un escritor de video
        
        Args:
            output_path: Ruta del video de salida
            fps: Fotogramas por segundo
            size: Tamaño del video (width, height)
            codec: Codec de video
        
        Returns:
            VideoWriter de OpenCV
        """
        fourcc = cv2.VideoWriter_fourcc(*codec)
        writer = cv2.VideoWriter(output_path, fourcc, fps, size)
        
        if not writer.isOpened():
            raise ValueError(f"No se pudo crear video: {output_path}")
        
        logger.info(f"Video writer creado: {output_path}")
        return writer
    
    def get_frame_by_index(self,
                          cap: cv2.VideoCapture,
                          frame_index: int) -> Optional[np.ndarray]:
        """
        Obtiene un fotograma específico
        
        Args:
            cap: VideoCapture abierto
            frame_index: Índice del fotograma
        
        Returns:
            Frame como array de NumPy
        """
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, frame = cap.read()
        return frame if ret else None
    
    def resize_frame(self,
                    frame: np.ndarray,
                    size: tuple[int, int]) -> np.ndarray:
        """
        Redimensiona un fotograma
        
        Args:
            frame: Fotograma original
            size: Tamaño destino (width, height)
        
        Returns:
            Fotograma redimensionado
        """
        return cv2.resize(frame, size, interpolation=cv2.INTER_LINEAR)


class ImageUtils:
    """Utilidades para procesamiento de imágenes"""
    
    @staticmethod
    def load_image(image_path: str) -> Optional[np.ndarray]:
        """Carga una imagen"""
        img = cv2.imread(image_path)
        if img is None:
            logger.error(f"No se pudo cargar imagen: {image_path}")
            return None
        return img
    
    @staticmethod
    def save_image(image: np.ndarray, output_path: str):
        """Guarda una imagen"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        cv2.imwrite(output_path, image)
        logger.info(f"Imagen guardada: {output_path}")
    
    @staticmethod
    def draw_text(image: np.ndarray,
                 text: str,
                 position: tuple[int, int],
                 font_size: float = 1.0,
                 color: tuple[int, int, int] = (0, 255, 0),
                 thickness: int = 2) -> np.ndarray:
        """Dibuja texto en una imagen"""
        cv2.putText(image, text, position, cv2.FONT_HERSHEY_SIMPLEX,
                   font_size, color, thickness)
        return image
    
    @staticmethod
    def draw_box(image: np.ndarray,
                x1: int, y1: int, x2: int, y2: int,
                color: tuple[int, int, int] = (0, 255, 0),
                thickness: int = 2) -> np.ndarray:
        """Dibuja un rectángulo en una imagen"""
        cv2.rectangle(image, (x1, y1), (x2, y2), color, thickness)
        return image
    
    @staticmethod
    def create_blank_image(width: int, height: int,
                          color: tuple[int, int, int] = (0, 0, 0)) -> np.ndarray:
        """Crea una imagen en blanco"""
        return np.full((height, width, 3), color, dtype=np.uint8)
    
    @staticmethod
    def overlay_alpha(foreground: np.ndarray,
                     background: np.ndarray,
                     alpha: float) -> np.ndarray:
        """Superpone dos imágenes con transparencia"""
        return cv2.addWeighted(foreground, alpha, background, 1-alpha, 0)


class ReportGenerator:
    """Genera reportes de análisis"""
    
    @staticmethod
    def generate_text_report(data: dict, output_path: str):
        """Genera un reporte en texto"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("REPORTE DE ANÁLISIS DE AFLUENCIA MASIVA\n")
            f.write("=" * 70 + "\n\n")
            
            f.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # Resumen
            f.write("RESUMEN:\n")
            f.write("-" * 70 + "\n")
            for key, value in data.items():
                if not isinstance(value, (dict, list)):
                    f.write(f"{key}: {value}\n")
            
            f.write("\n")
        
        logger.info(f"Reporte guardado: {output_path}")
    
    @staticmethod
    def generate_json_report(data: dict, output_path: str):
        """Genera un reporte en JSON"""
        import json
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"Reporte JSON guardado: {output_path}")
    
    @staticmethod
    def generate_csv_report(detections: list, output_path: str):
        """Genera un reporte en CSV"""
        import csv
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        if not detections:
            logger.warning("No hay datos para generar CSV")
            return
        
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Encabezados
            if isinstance(detections[0], dict):
                writer.writerow(detections[0].keys())
                for det in detections:
                    writer.writerow(det.values())
            else:
                # Asumir objetos con método to_dict()
                writer.writerow(detections[0].to_dict().keys())
                for det in detections:
                    writer.writerow(det.to_dict().values())
        
        logger.info(f"Reporte CSV guardado: {output_path}")


class CalibrationHelper:
    """Ayuda con calibración de conversión píxeles a metros"""
    
    @staticmethod
    def calibrate_from_known_distance(reference_width_pixels: int,
                                     reference_width_meters: float) -> float:
        """
        Calcula el factor de conversión de píxeles a metros
        
        Args:
            reference_width_pixels: Ancho conocido en píxeles
            reference_width_meters: Ancho conocido en metros reales
        
        Returns:
            Factor de conversión (píxeles por metro)
        """
        pixels_per_meter = reference_width_pixels / reference_width_meters
        logger.info(f"Calibración: {pixels_per_meter:.2f} píxeles/metro")
        return pixels_per_meter
    
    @staticmethod
    def calibrate_from_camera_height(camera_height_meters: float,
                                    horizontal_fov_degrees: float,
                                    image_width_pixels: int) -> float:
        """
        Calcula el factor de conversión usando altura de cámara y FOV
        
        Args:
            camera_height_meters: Altura de la cámara en metros
            horizontal_fov_degrees: Campo de vista horizontal en grados
            image_width_pixels: Ancho de imagen en píxeles
        
        Returns:
            Factor de conversión (píxeles por metro)
        """
        import math
        
        # Convertir FOV a radianes
        fov_rad = math.radians(horizontal_fov_degrees)
        
        # Calcular ancho real del área capturada
        real_width = 2 * camera_height_meters * math.tan(fov_rad / 2)
        
        # Calcular factor de conversión
        pixels_per_meter = image_width_pixels / real_width
        
        logger.info(f"Calibración (cámara): {pixels_per_meter:.2f} píxeles/metro")
        logger.info(f"Área capturada: {real_width:.2f} metros de ancho")
        
        return pixels_per_meter


class PerformanceMonitor:
    """Monitorea el rendimiento del sistema"""
    
    def __init__(self):
        self.frame_times = []
        self.detection_times = []
        self.analysis_times = []
    
    def log_frame_time(self, time_ms: float):
        """Registra tiempo de procesamiento de fotograma"""
        self.frame_times.append(time_ms)
    
    def log_detection_time(self, time_ms: float):
        """Registra tiempo de detección"""
        self.detection_times.append(time_ms)
    
    def log_analysis_time(self, time_ms: float):
        """Registra tiempo de análisis"""
        self.analysis_times.append(time_ms)
    
    def get_statistics(self) -> dict:
        """Obtiene estadísticas de rendimiento"""
        return {
            'avg_frame_time': np.mean(self.frame_times) if self.frame_times else 0,
            'avg_detection_time': np.mean(self.detection_times) if self.detection_times else 0,
            'avg_analysis_time': np.mean(self.analysis_times) if self.analysis_times else 0,
            'avg_fps': 1000 / np.mean(self.frame_times) if self.frame_times else 0,
            'total_frames': len(self.frame_times)
        }
    
    def print_report(self):
        """Imprime reporte de rendimiento"""
        stats = self.get_statistics()
        print("\n=== REPORTE DE RENDIMIENTO ===")
        print(f"Fotogramas procesados: {stats['total_frames']}")
        print(f"FPS promedio: {stats['avg_fps']:.1f}")
        print(f"Tiempo promedio por fotograma: {stats['avg_frame_time']:.2f}ms")
        print(f"Tiempo promedio detección: {stats['avg_detection_time']:.2f}ms")
        print(f"Tiempo promedio análisis: {stats['avg_analysis_time']:.2f}ms")


if __name__ == '__main__':
    logger.info("Probando módulo de utilidades...")
    print("Módulo de utilidades cargado correctamente")
