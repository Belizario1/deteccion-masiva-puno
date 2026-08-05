"""
Módulo de análisis de densidad en multitudes
Genera mapas de calor y análisis por cuadrículas
"""

import cv2
import numpy as np
from typing import List, Tuple, Dict, Optional
from scipy.ndimage import gaussian_filter
from loguru import logger

from crowd_detection import Detection
import config


class DensityAnalyzer:
    """
    Analiza la densidad de personas en diferentes áreas
    Genera mapas de calor y estadísticas por zona
    """
    
    def __init__(self, 
                 grid_size: Tuple[int, int] = (4, 4),
                 kernel_type: str = 'gaussian',
                 kernel_radius: int = 20):
        """
        Inicializa el analizador de densidad
        
        Args:
            grid_size: Tamaño de la cuadrícula (filas, columnas)
            kernel_type: Tipo de kernel para suavizado
            kernel_radius: Radio del kernel
        """
        self.grid_size = grid_size
        self.kernel_type = kernel_type
        self.kernel_radius = kernel_radius
        
        logger.info(f"Analizador de densidad inicializado con cuadrícula {grid_size}")
    
    def create_density_map(self,
                           detections: List[Detection],
                           image_size: Tuple[int, int],
                           smooth: bool = True,
                           sigma: float = 1.0) -> np.ndarray:
        """
        Crea un mapa de densidad a partir de las detecciones
        
        Args:
            detections: Lista de personas detectadas
            image_size: Tamaño de la imagen (height, width)
            smooth: Aplicar suavizado Gaussiano
            sigma: Desviación estándar del kernel Gaussiano
        
        Returns:
            Array de densidad normalizado (0-1)
        """
        height, width = image_size
        density_map = np.zeros((height, width), dtype=np.float32)
        
        # Colocar puntos en las posiciones de las detecciones
        for det in detections:
            cy, cx = det.center[1], det.center[0]
            
            # Crear un kernel gaussiano alrededor del centro
            y_min = max(0, cy - self.kernel_radius)
            y_max = min(height, cy + self.kernel_radius)
            x_min = max(0, cx - self.kernel_radius)
            x_max = min(width, cx + self.kernel_radius)
            
            # Crear gaussiana local
            local_height = y_max - y_min
            local_width = x_max - x_min
            
            if local_height > 0 and local_width > 0:
                yy, xx = np.ogrid[-local_height//2:local_height//2,
                                  -local_width//2:local_width//2]
                gaussian_kernel = np.exp(-(xx**2 + yy**2) / (2 * sigma**2))
                
                # Normalizar kernel
                gaussian_kernel = gaussian_kernel / np.max(gaussian_kernel)
                
                # Agregar al mapa
                density_map[y_min:y_max, x_min:x_max] += gaussian_kernel[:local_height, :local_width]
        
        # Suavizado adicional si se solicita
        if smooth:
            density_map = gaussian_filter(density_map, sigma=sigma)
        
        # Normalizar a rango 0-1
        if density_map.max() > 0:
            density_map = density_map / density_map.max()
        
        return density_map
    
    def analyze_grid(self,
                     detections: List[Detection],
                     image_size: Tuple[int, int]) -> Dict[Tuple[int, int], Dict]:
        """
        Analiza la densidad por cuadrículas
        
        Args:
            detections: Lista de personas detectadas
            image_size: Tamaño de la imagen (height, width)
        
        Returns:
            Diccionario con estadísticas por celda de la cuadrícula
        """
        height, width = image_size
        cell_height = height // self.grid_size[0]
        cell_width = width // self.grid_size[1]
        
        grid_stats = {}
        
        # Contar personas en cada celda
        for i in range(self.grid_size[0]):
            for j in range(self.grid_size[1]):
                y1 = i * cell_height
                y2 = (i + 1) * cell_height
                x1 = j * cell_width
                x2 = (j + 1) * cell_width
                
                # Contar detecciones en esta celda
                count = sum(1 for det in detections
                           if x1 <= det.center[0] < x2 and y1 <= det.center[1] < y2)
                
                # Calcular densidad (personas/m²)
                cell_area_pixels = cell_height * cell_width
                cell_area_meters = cell_area_pixels / (config.PIXELS_PER_METER ** 2)
                density = count / max(cell_area_meters, 0.1)  # Evitar división por cero
                
                grid_stats[(i, j)] = {
                    'count': count,
                    'density': density,
                    'bbox': (x1, y1, x2, y2),
                    'area_pixels': cell_area_pixels,
                    'area_meters': cell_area_meters
                }
        
        return grid_stats
    
    def get_high_density_zones(self,
                               grid_stats: Dict[Tuple[int, int], Dict],
                               threshold: float = None) -> List[Dict]:
        """
        Identifica zonas de alta densidad
        
        Args:
            grid_stats: Estadísticas de la cuadrícula
            threshold: Umbral de densidad (usa config si es None)
        
        Returns:
            Lista de zonas con alta densidad
        """
        if threshold is None:
            threshold = config.DENSITY_ALERT_THRESHOLD
        
        high_density_zones = []
        
        for (i, j), stats in grid_stats.items():
            if stats['density'] >= threshold:
                high_density_zones.append({
                    'grid_pos': (i, j),
                    'density': stats['density'],
                    'count': stats['count'],
                    'bbox': stats['bbox'],
                    'alert_level': config.get_alert_level(stats['density'])
                })
        
        # Ordenar por densidad descendente
        high_density_zones.sort(key=lambda x: x['density'], reverse=True)
        
        return high_density_zones
    
    def visualize_density_map(self,
                             density_map: np.ndarray,
                             image: Optional[np.ndarray] = None,
                             colormap: str = 'jet',
                             alpha: float = 0.5) -> np.ndarray:
        """
        Visualiza el mapa de densidad como un mapa de calor
        
        Args:
            density_map: Mapa de densidad
            image: Imagen base para sobreponerlo (opcional)
            colormap: Mapa de colores de OpenCV
            alpha: Transparencia del mapa (0-1)
        
        Returns:
            Imagen con visualización del mapa de densidad
        """
        # Normalizar y convertir a escala 0-255
        density_normalized = (density_map * 255).astype(np.uint8)
        
        # Aplicar colormap
        colormap_int = getattr(cv2, f'COLORMAP_{colormap.upper()}')
        heatmap = cv2.applyColorMap(density_normalized, colormap_int)
        
        # Si hay imagen base, superponer
        if image is not None:
            result = cv2.addWeighted(image, 1 - alpha, heatmap, alpha, 0)
        else:
            result = heatmap
        
        return result
    
    def draw_grid(self,
                  image: np.ndarray,
                  grid_stats: Dict[Tuple[int, int], Dict],
                  show_density: bool = True,
                  show_count: bool = True,
                  alert_threshold: float = None) -> np.ndarray:
        """
        Dibuja la cuadrícula y sus estadísticas en la imagen
        
        Args:
            image: Imagen base
            grid_stats: Estadísticas de la cuadrícula
            show_density: Mostrar valores de densidad
            show_count: Mostrar conteo de personas
            alert_threshold: Umbral para alertas
        
        Returns:
            Imagen con cuadrícula dibujada
        """
        if alert_threshold is None:
            alert_threshold = config.DENSITY_ALERT_THRESHOLD
        
        result = image.copy()
        height, width = result.shape[:2]
        cell_height = height // self.grid_size[0]
        cell_width = width // self.grid_size[1]
        
        for (i, j), stats in grid_stats.items():
            x1, y1, x2, y2 = stats['bbox']
            
            # Seleccionar color según densidad
            if stats['density'] >= alert_threshold:
                color = config.get_alert_color(stats['density'])
                thickness = 3
            else:
                color = (100, 100, 100)  # Gris
                thickness = 1
            
            # Dibujar rectángulo de la celda
            cv2.rectangle(result, (x1, y1), (x2, y2), color, thickness)
            
            # Mostrar información
            text_lines = []
            if show_count:
                text_lines.append(f"P: {stats['count']}")
            if show_density:
                text_lines.append(f"D: {stats['density']:.1f}")
            
            # Dibujar texto
            for k, text in enumerate(text_lines):
                y_offset = y1 + 20 * (k + 1)
                cv2.putText(result, text,
                           (x1 + 5, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX,
                           0.5, color, 1)
        
        return result
    
    def generate_report(self,
                       detections: List[Detection],
                       image_size: Tuple[int, int],
                       alert_threshold: float = None) -> Dict:
        """
        Genera un reporte completo de densidad
        
        Args:
            detections: Lista de detecciones
            image_size: Tamaño de la imagen
            alert_threshold: Umbral de alerta
        
        Returns:
            Diccionario con reporte completo
        """
        if alert_threshold is None:
            alert_threshold = config.DENSITY_ALERT_THRESHOLD
        
        grid_stats = self.analyze_grid(detections, image_size)
        high_density_zones = self.get_high_density_zones(grid_stats, alert_threshold)
        
        # Calcular densidades
        densities = [stats['density'] for stats in grid_stats.values()]
        
        report = {
            'total_people': len(detections),
            'grid_size': self.grid_size,
            'grid_stats': grid_stats,
            'high_density_zones': high_density_zones,
            'avg_density': np.mean(densities) if densities else 0,
            'max_density': np.max(densities) if densities else 0,
            'min_density': np.min(densities) if densities else 0,
            'critical_cells': len(high_density_zones),
            'alert_level': config.get_alert_level(np.max(densities)) if densities else 'normal'
        }
        
        return report


class DensityTracker:
    """Realiza seguimiento de cambios de densidad a lo largo del tiempo"""
    
    def __init__(self, window_size: int = 30):
        """
        Inicializa el rastreador de densidad
        
        Args:
            window_size: Número de fotogramas para mantener histórico
        """
        self.window_size = window_size
        self.density_history = []
        self.alert_history = []
    
    def update(self, density: float, alert_level: str):
        """
        Actualiza el histórico de densidad
        
        Args:
            density: Densidad máxima actual
            alert_level: Nivel de alerta actual
        """
        self.density_history.append(density)
        self.alert_history.append(alert_level)
        
        # Mantener solo los últimos N fotogramas
        if len(self.density_history) > self.window_size:
            self.density_history.pop(0)
            self.alert_history.pop(0)
    
    def get_trend(self) -> str:
        """Obtiene la tendencia de densidad"""
        if len(self.density_history) < 2:
            return 'stable'
        
        recent = np.mean(self.density_history[-5:])
        older = np.mean(self.density_history[:-5])
        
        if recent > older * 1.1:
            return 'increasing'
        elif recent < older * 0.9:
            return 'decreasing'
        else:
            return 'stable'


if __name__ == '__main__':
    logger.info("Probando módulo de análisis de densidad...")
    
    analyzer = DensityAnalyzer(grid_size=(4, 4))
    print(f"Analizador inicializado con cuadrícula: {analyzer.grid_size}")
