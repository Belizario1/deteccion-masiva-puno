"""
Sistema de alertas para detección de densidades peligrosas
Dispara alertas visuales y sonoras cuando se detectan situaciones de riesgo
"""

import numpy as np
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
import time
from loguru import logger

import config


class Alert:
    """Representa una alerta individual"""
    
    def __init__(self, 
                 alert_id: int,
                 level: str,
                 location: Tuple[int, int],
                 density: float,
                 affected_area: float,
                 timestamp: datetime = None):
        """
        Args:
            alert_id: ID único de la alerta
            level: Nivel de alerta (normal, precaution, danger, emergency)
            location: Ubicación en la cuadrícula (i, j)
            density: Densidad de personas (personas/m²)
            affected_area: Área afectada en m²
            timestamp: Fecha/hora de la alerta
        """
        self.alert_id = alert_id
        self.level = level
        self.location = location
        self.density = density
        self.affected_area = affected_area
        self.timestamp = timestamp or datetime.now()
        self.active = True
    
    def to_dict(self) -> Dict:
        """Convierte la alerta a diccionario"""
        return {
            'id': self.alert_id,
            'level': self.level,
            'location': self.location,
            'density': self.density,
            'affected_area': self.affected_area,
            'timestamp': self.timestamp.isoformat(),
            'active': self.active
        }


class AlertSystem:
    """
    Sistema de gestión de alertas para eventos masivos
    Genera, dispara y registra alertas de densidad
    """
    
    def __init__(self,
                 density_threshold: float = None,
                 cooldown_seconds: int = 5,
                 alert_type: str = 'both',
                 enable_logging: bool = True):
        """
        Inicializa el sistema de alertas
        
        Args:
            density_threshold: Umbral de densidad para activar alertas (personas/m²)
            cooldown_seconds: Segundos mínimos entre alertas del mismo tipo
            alert_type: 'visual', 'audio', o 'both'
            enable_logging: Registrar alertas en archivo de log
        """
        self.density_threshold = density_threshold or config.DENSITY_ALERT_THRESHOLD
        self.cooldown_seconds = cooldown_seconds
        self.alert_type = alert_type
        self.enable_logging = enable_logging
        
        self.alerts = {}  # ID -> Alert
        self.next_alert_id = 0
        self.last_alert_time = {}  # Nivel -> datetime
        self.active_alerts = []  # Alertas activas
        
        logger.info(f"Sistema de alertas inicializado")
        logger.info(f"Umbral de densidad: {self.density_threshold} personas/m²")
    
    def check_density(self,
                      grid_stats: Dict[Tuple[int, int], Dict],
                      image_size: Tuple[int, int] = None) -> List[Alert]:
        """
        Verifica la densidad en la cuadrícula y genera alertas
        
        Args:
            grid_stats: Estadísticas de densidad por celda
            image_size: Tamaño de la imagen (opcional)
        
        Returns:
            Lista de nuevas alertas generadas
        """
        new_alerts = []
        current_time = datetime.now()
        
        for (i, j), stats in grid_stats.items():
            density = stats['density']
            alert_level = config.get_alert_level(density)
            
            # Verificar si debe generar alerta
            if density >= self.density_threshold:
                # Verificar cooldown
                level_key = f"{alert_level}_{i}_{j}"
                
                if (level_key not in self.last_alert_time or
                    (current_time - self.last_alert_time[level_key]).total_seconds() > self.cooldown_seconds):
                    
                    # Generar nueva alerta
                    alert = Alert(
                        alert_id=self.next_alert_id,
                        level=alert_level,
                        location=(i, j),
                        density=density,
                        affected_area=stats['area_meters'],
                        timestamp=current_time
                    )
                    
                    self.alerts[self.next_alert_id] = alert
                    self.next_alert_id += 1
                    new_alerts.append(alert)
                    
                    # Actualizar último tiempo de alerta
                    self.last_alert_time[level_key] = current_time
                    
                    # Disparar alerta
                    self._trigger_alert(alert)
        
        # Actualizar alertas activas
        self.active_alerts = new_alerts
        
        return new_alerts
    
    def _trigger_alert(self, alert: Alert):
        """
        Dispara una alerta (visual y/o sonora)
        
        Args:
            alert: Objeto Alert a disparar
        """
        alert_messages = {
            'normal': '✓ Nivel Normal',
            'precaution': '⚠ Precaución - Monitoreo Intensivo',
            'danger': '⛔ Peligro - Evacuación Recomendada',
            'emergency': '🚨 EMERGENCIA - Evacuación Inmediata'
        }
        
        message = alert_messages.get(alert.level, 'Alerta')
        location_msg = f"Zona: ({alert.location[0]}, {alert.location[1]})"
        density_msg = f"Densidad: {alert.density:.2f} personas/m²"
        
        # Log de alerta
        if self.enable_logging:
            logger.warning(f"{message} - {location_msg} - {density_msg}")
        
        # Alerta visual
        if self.alert_type in ['visual', 'both']:
            self._visual_alert(alert, message)
        
        # Alerta sonora
        if self.alert_type in ['audio', 'both']:
            self._audio_alert(alert)
    
    def _visual_alert(self, alert: Alert, message: str):
        """Muestra alerta visual en consola"""
        alert_colors = {
            'normal': '\033[92m',      # Verde
            'precaution': '\033[93m',  # Amarillo
            'danger': '\033[91m',      # Rojo
            'emergency': '\033[41m'    # Fondo rojo
        }
        reset_color = '\033[0m'
        
        color = alert_colors.get(alert.level, '')
        print(f"\n{color}{message}{reset_color}")
        print(f"  Ubicación: Zona ({alert.location[0]}, {alert.location[1]})")
        print(f"  Densidad: {alert.density:.2f} personas/m²")
        print(f"  Área afectada: {alert.affected_area:.2f} m²")
    
    def _audio_alert(self, alert: Alert):
        """Genera alerta sonora (requiere paquete adicional)"""
        try:
            import winsound
            # Diferentes tonos según nivel de alerta
            frequencies = {
                'normal': 800,
                'precaution': 1000,
                'danger': 1200,
                'emergency': 1500
            }
            durations = {
                'normal': 200,
                'precaution': 300,
                'danger': 500,
                'emergency': 1000
            }
            
            freq = frequencies.get(alert.level, 1000)
            duration = durations.get(alert.level, 500)
            
            winsound.Beep(freq, duration)
        except ImportError:
            try:
                # Alternativa para Linux
                import os
                os.system('beep')
            except:
                logger.debug("Sistema de sonido no disponible")
    
    def generate_alert_report(self) -> Dict:
        """
        Genera un reporte de todas las alertas
        
        Returns:
            Diccionario con reporte de alertas
        """
        alert_counts = {
            'normal': 0,
            'precaution': 0,
            'danger': 0,
            'emergency': 0
        }
        
        for alert in self.alerts.values():
            if alert.level in alert_counts:
                alert_counts[alert.level] += 1
        
        report = {
            'total_alerts': len(self.alerts),
            'active_alerts': len(self.active_alerts),
            'alert_counts': alert_counts,
            'latest_alerts': [a.to_dict() for a in sorted(
                self.alerts.values(),
                key=lambda x: x.timestamp,
                reverse=True
            )[:10]]
        }
        
        return report
    
    def get_emergency_zones(self) -> List[Dict]:
        """
        Obtiene las zonas en emergencia
        
        Returns:
            Lista de zonas críticas actuales
        """
        emergency_zones = [a for a in self.active_alerts if a.level == 'emergency']
        return [a.to_dict() for a in emergency_zones]
    
    def clear_inactive_alerts(self, max_age_seconds: int = 300):
        """
        Limpia alertas inactivas más antiguas que max_age_seconds
        
        Args:
            max_age_seconds: Edad máxima en segundos
        """
        current_time = datetime.now()
        alerts_to_remove = []
        
        for alert_id, alert in self.alerts.items():
            age = (current_time - alert.timestamp).total_seconds()
            if age > max_age_seconds:
                alerts_to_remove.append(alert_id)
        
        for alert_id in alerts_to_remove:
            del self.alerts[alert_id]
        
        if alerts_to_remove:
            logger.debug(f"Se limpiaron {len(alerts_to_remove)} alertas inactivas")


class AlertVisualizer:
    """Visualiza alertas en imágenes"""
    
    @staticmethod
    def draw_alerts(image: np.ndarray,
                   alerts: List[Alert],
                   cell_bbox: Dict) -> np.ndarray:
        """
        Dibuja alertas en la imagen
        
        Args:
            image: Imagen base
            alerts: Lista de alertas
            cell_bbox: Diccionario con bounding boxes de celdas
        
        Returns:
            Imagen con alertas dibujadas
        """
        import cv2
        
        result = image.copy()
        
        for alert in alerts:
            if alert.location in cell_bbox:
                x1, y1, x2, y2 = cell_bbox[alert.location]
                color = config.get_alert_color(alert.density)
                
                # Dibujar rectángulo grueso
                cv2.rectangle(result, (x1, y1), (x2, y2), color, 4)
                
                # Dibujar símbolo de alerta
                symbol = '⛔' if alert.level == 'danger' else '🚨' if alert.level == 'emergency' else '⚠'
                cv2.putText(result, f"{alert.level.upper()}",
                           (x1 + 10, y1 + 30),
                           cv2.FONT_HERSHEY_SIMPLEX,
                           0.8, color, 2)
        
        return result
    
    @staticmethod
    def draw_alert_panel(image: np.ndarray,
                        report: Dict) -> np.ndarray:
        """
        Dibuja un panel con resumen de alertas
        
        Args:
            image: Imagen base
            report: Reporte de alertas
        
        Returns:
            Imagen con panel de alertas
        """
        import cv2
        
        result = image.copy()
        height, width = result.shape[:2]
        
        # Panel background
        panel_height = 120
        panel = np.ones((panel_height, 300, 3), dtype=np.uint8) * 30
        
        # Textos
        texts = [
            f"Total Alertas: {report['total_alerts']}",
            f"Activas: {report['active_alerts']}",
            f"Emergencias: {report['alert_counts']['emergency']}"
        ]
        
        for i, text in enumerate(texts):
            cv2.putText(panel, text,
                       (10, 30 + i * 30),
                       cv2.FONT_HERSHEY_SIMPLEX,
                       0.6, (0, 255, 0), 1)
        
        # Copiar panel a imagen
        result[height-panel_height:height, 0:300] = panel
        
        return result


if __name__ == '__main__':
    logger.info("Probando sistema de alertas...")
    
    alert_system = AlertSystem(density_threshold=4.0)
    print(f"Sistema de alertas inicializado")
    print(f"Umbral: {alert_system.density_threshold} personas/m²")
