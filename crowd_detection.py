"""
Módulo de detección de personas en multitudes
Soporta múltiples modelos: YOLOv5, YOLOv4, Faster R-CNN, etc.
"""

import cv2
import numpy as np
from typing import List, Tuple, Dict, Optional
import warnings
from loguru import logger

import config

warnings.filterwarnings('ignore')


class Detection:
    """Representa una detección individual de persona"""
    
    def __init__(self, x1: int, y1: int, x2: int, y2: int, confidence: float):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2
        self.confidence = confidence
    
    @property
    def center(self) -> Tuple[int, int]:
        """Retorna el centro del bounding box"""
        return ((self.x1 + self.x2) // 2, (self.y1 + self.y2) // 2)
    
    @property
    def width(self) -> int:
        """Ancho del bounding box"""
        return self.x2 - self.x1
    
    @property
    def height(self) -> int:
        """Altura del bounding box"""
        return self.y2 - self.y1
    
    @property
    def area(self) -> int:
        """Área del bounding box"""
        return self.width * self.height
    
    def to_dict(self) -> Dict:
        """Convierte la detección a diccionario"""
        return {
            'x1': self.x1, 'y1': self.y1,
            'x2': self.x2, 'y2': self.y2,
            'confidence': self.confidence,
            'center': self.center,
            'width': self.width,
            'height': self.height,
            'area': self.area
        }


class CrowdDetector:
    """
    Detector de personas basado en modelos de visión por computadora
    Soporta YOLOv5, YOLOv4, Faster R-CNN y otros modelos
    """
    
    def __init__(self, model: str = 'yolov5', device: str = 'cuda'):
        """
        Inicializa el detector de multitudes
        
        Args:
            model: Tipo de modelo ('yolov5', 'yolov4', etc.)
            device: Dispositivo ('cuda' o 'cpu')
        """
        self.model_type = model
        self.device = device
        self.model = None
        self.class_names = ['person']  # COCO class index 0
        
        logger.info(f"Inicializando detector con modelo: {model} en {device}")
        self._load_model()
    
    def _load_model(self):
        """Carga el modelo seleccionado"""
        try:
            if self.model_type == 'yolov5':
                import torch
                self.model = torch.hub.load(
                    'ultralytics/yolov5',
                    'yolov5m',
                    pretrained=True,
                    force_reload=False,
                    trust_repo=True,
                    _verbose=False
                )
                self.model.to('cpu')
                self.model.conf = config.CONFIDENCE_THRESHOLD
                self.model.iou = config.IOU_THRESHOLD
                logger.info("Modelo YOLOv5 cargado exitosamente")
            
            elif self.model_type == 'yolov4':
                # Alternativa: descargar weights de darknet
                logger.warning("YOLOv4 requiere configuración manual de pesos")
                # Implementar si es necesario
                pass
            
            elif self.model_type == 'hog':
                self.model = cv2.HOGDescriptor()
                self.model.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
                logger.info("Modelo HOG cargado")
            else:
                raise ValueError(f"Modelo no soportado: {self.model_type}")
        
        except Exception as e:
            logger.error(f"Error cargando modelo: {e}")
            raise
    
    def detect(self, 
               source: str | np.ndarray,
               confidence_threshold: Optional[float] = None) -> List[Detection]:
        """
        Detecta personas en una imagen
        
        Args:
            source: Ruta de imagen o array de NumPy
            confidence_threshold: Umbral de confianza (usa config si es None)
        
        Returns:
            Lista de objetos Detection
        """
        if confidence_threshold is None:
            confidence_threshold = config.CONFIDENCE_THRESHOLD
        
        try:
            # Cargar imagen si es necesario
            if isinstance(source, str):
                image = cv2.imread(source)
                if image is None:
                    raise ValueError(f"No se pudo cargar imagen: {source}")
            else:
                image = source
            
            # Realizar inferencia
            results = self.model(image)
            
            # Procesar resultados
            detections = []
            
            # YOLOv5 retorna resultados en formato específico
            for *xyxy, conf, cls in results.xyxy[0]:
                # Solo detectar personas (clase 0 en COCO)
                if int(cls) == 0 and conf >= confidence_threshold:
                    x1, y1, x2, y2 = map(int, xyxy)
                    detections.append(Detection(x1, y1, x2, y2, float(conf)))
            
            logger.debug(f"Detectadas {len(detections)} personas")
            return detections
        
        except Exception as e:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
            boxes, weights = self.model.detectMultiScale(gray, winStride=(4,4), padding=(8,8), scale=1.02)
            results = []
            for idx, (x, y, w, h) in enumerate(boxes):
                conf = float(weights[idx]) if idx < len(weights) else 0.8
                if conf >= confidence_threshold:
                    results.append(Detection(x, y, x+w, y+h, conf))
            return []
    
    def detect_batch(self, 
                     images: List[np.ndarray],
                     confidence_threshold: Optional[float] = None) -> List[List[Detection]]:
        """
        Detecta personas en múltiples imágenes
        
        Args:
            images: Lista de arrays de imágenes
            confidence_threshold: Umbral de confianza
        
        Returns:
            Lista de listas con detecciones por imagen
        """
        return [self.detect(img, confidence_threshold) for img in images]
    
    def draw_detections(self,
                       image: np.ndarray,
                       detections: List[Detection],
                       show_confidence: bool = True,
                       color: Tuple[int, int, int] = (0, 255, 0),
                       thickness: int = 2) -> np.ndarray:
        """
        Dibuja los bounding boxes en la imagen
        
        Args:
            image: Imagen original
            detections: Lista de detecciones
            show_confidence: Mostrar puntuación de confianza
            color: Color BGR del bounding box
            thickness: Grosor de la línea
        
        Returns:
            Imagen con detecciones dibujadas
        """
        result = image.copy()
        
        for det in detections:
            # Dibujar bounding box
            cv2.rectangle(result, (det.x1, det.y1), (det.x2, det.y2), color, thickness)
            
            # Dibujar punto central
            cv2.circle(result, det.center, 3, color, -1)
            
            # Mostrar confianza si se solicita
            if show_confidence:
                text = f"{det.confidence:.2f}"
                cv2.putText(result, text,
                           (det.x1, det.y1 - 5),
                           cv2.FONT_HERSHEY_SIMPLEX,
                           0.5, color, 1)
        
        # Mostrar total de personas
        total_text = f"Personas detectadas: {len(detections)}"
        cv2.putText(result, total_text,
                   (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX,
                   1.0, (0, 255, 0), 2)
        
        return result
    
    def get_statistics(self, detections: List[Detection]) -> Dict:
        """
        Calcula estadísticas de las detecciones
        
        Args:
            detections: Lista de detecciones
        
        Returns:
            Diccionario con estadísticas
        """
        if not detections:
            return {
                'total_people': 0,
                'avg_confidence': 0,
                'min_confidence': 0,
                'max_confidence': 0,
                'avg_bbox_area': 0
            }
        
        confidences = [d.confidence for d in detections]
        areas = [d.area for d in detections]
        
        return {
            'total_people': len(detections),
            'avg_confidence': np.mean(confidences),
            'min_confidence': np.min(confidences),
            'max_confidence': np.max(confidences),
            'std_confidence': np.std(confidences),
            'avg_bbox_area': np.mean(areas),
            'min_bbox_area': np.min(areas),
            'max_bbox_area': np.max(areas)
        }


class PersonTracker:
    """Rastreador simple de personas entre fotogramas (opcional)"""
    
    def __init__(self, max_distance: int = 50):
        """
        Inicializa el rastreador
        
        Args:
            max_distance: Distancia máxima para considerar la misma persona
        """
        self.max_distance = max_distance
        self.tracks = {}  # ID -> posición última conocida
        self.next_id = 0
    
    def update(self, detections: List[Detection]) -> Dict[int, Detection]:
        """
        Actualiza el rastreador con nuevas detecciones
        
        Args:
            detections: Lista de detecciones actuales
        
        Returns:
            Diccionario ID -> Detection
        """
        # Implementación simple de rastreamiento
        matched_detections = {}
        unmatched_detections = list(range(len(detections)))
        
        # Intentar emparejar con tracks existentes
        for track_id, last_pos in list(self.tracks.items()):
            best_match = None
            best_distance = float('inf')
            
            for idx, det in enumerate(detections):
                distance = np.sqrt(
                    (det.center[0] - last_pos[0])**2 +
                    (det.center[1] - last_pos[1])**2
                )
                
                if distance < best_distance and distance < self.max_distance:
                    best_distance = distance
                    best_match = idx
            
            if best_match is not None:
                matched_detections[track_id] = detections[best_match]
                self.tracks[track_id] = detections[best_match].center
                unmatched_detections.remove(best_match)
            else:
                del self.tracks[track_id]
        
        # Crear nuevos tracks para detecciones no emparejadas
        for idx in unmatched_detections:
            det = detections[idx]
            self.tracks[self.next_id] = det.center
            matched_detections[self.next_id] = det
            self.next_id += 1
        
        return matched_detections


if __name__ == '__main__':
    # Prueba del detector
    logger.info("Probando módulo de detección...")
    
    # Crear detector
    detector = CrowdDetector(model='yolov5', device='cpu')
    
    # Crear imagen de prueba
    test_image = np.zeros((480, 640, 3), dtype=np.uint8)
    
    print("Detector cargado correctamente")
    print(f"Modelo: {detector.model_type}")

