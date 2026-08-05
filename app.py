from flask import Flask, request, jsonify, send_from_directory
import cv2
import numpy as np
import base64
import os

app = Flask(__name__, static_folder='.')

# HOG detector
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

def preprocess_image(img):
    """Mejora contraste con CLAHE"""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    return cv2.cvtColor(cv2.merge([l, a, b]), cv2.COLOR_LAB2BGR)

def detect_people(img, fast=False):
    """Detecta personas en una imagen. fast=True para cámara en tiempo real."""
    processed = preprocess_image(img)
    all_boxes = []
    all_weights = []

    if fast:
        # Una sola pasada rápida para cámara
        boxes, weights = hog.detectMultiScale(
            processed,
            winStride=(8, 8),
            padding=(4, 4),
            scale=1.05
        )
        if len(boxes) > 0:
            weights_arr = np.array(weights).flatten()
            all_boxes.extend(boxes.tolist())
            all_weights.extend(weights_arr.tolist())
    else:
        # 3 pasadas para imágenes estáticas (más preciso)
        configs = [
            {'winStride': (4, 4), 'padding': (8, 8), 'scale': 1.03},
            {'winStride': (6, 6), 'padding': (4, 4), 'scale': 1.05},
        ]
        for cfg in configs:
            boxes, weights = hog.detectMultiScale(processed, **cfg)
            if len(boxes) > 0:
                weights_arr = np.array(weights).flatten()
                all_boxes.extend(boxes.tolist())
                all_weights.extend(weights_arr.tolist())

        # Pasada extra a 150% de escala
        h, w = img.shape[:2]
        img_large = cv2.resize(processed, (int(w * 1.5), int(h * 1.5)))
        boxes2, weights2 = hog.detectMultiScale(
            img_large, winStride=(6, 6), padding=(4, 4), scale=1.05
        )
        if len(boxes2) > 0:
            for box in boxes2:
                x, y, bw, bh = box
                all_boxes.append([int(x/1.5), int(y/1.5), int(bw/1.5), int(bh/1.5)])
            all_weights.extend(np.array(weights2).flatten().tolist())

    if not all_boxes:
        return img, [], []

    boxes_arr = np.array(all_boxes)
    weights_arr = np.array(all_weights)

    # NMS
    x1 = boxes_arr[:, 0]
    y1 = boxes_arr[:, 1]
    x2 = boxes_arr[:, 0] + boxes_arr[:, 2]
    y2 = boxes_arr[:, 1] + boxes_arr[:, 3]
    rects = np.stack([x1, y1, x2, y2], axis=1).astype(float)
    indices = cv2.dnn.NMSBoxes(
        boxes_arr.tolist(),
        weights_arr.tolist(),
        score_threshold=0.3,
        nms_threshold=0.35
    )

    final_boxes = []
    final_weights = []
    if len(indices) > 0:
        indices = indices.flatten()
        for i in indices:
            final_boxes.append(boxes_arr[i].tolist())
            final_weights.append(float(weights_arr[i]))

    return img, final_boxes, final_weights

def build_grid(boxes, img_w, img_h, grid_size=4):
    """Construye grilla 4x4 de densidad"""
    grid = [[0]*grid_size for _ in range(grid_size)]
    cell_w = img_w / grid_size
    cell_h = img_h / grid_size
    for box in boxes:
        x, y, w, h = box
        cx = x + w // 2
        cy = y + h // 2
        col = min(int(cx / cell_w), grid_size - 1)
        row = min(int(cy / cell_h), grid_size - 1)
        grid[row][col] += 1
    return grid

def draw_detections(img, boxes, weights, grid_size=4):
    """Dibuja cajas con color por densidad"""
    h, w = img.shape[:2]
    grid = build_grid(boxes, w, h, grid_size)
    cell_w = w / grid_size
    cell_h = h / grid_size

    for i, (box, weight) in enumerate(zip(boxes, weights)):
        x, y, bw, bh = [int(v) for v in box]
        cx = x + bw // 2
        cy = y + bh // 2
        col = min(int(cx / cell_w), grid_size - 1)
        row = min(int(cy / cell_h), grid_size - 1)
        density = grid[row][col]

        if density <= 1:
            color = (0, 255, 128)    # verde
        elif density <= 2:
            color = (0, 220, 255)    # amarillo
        elif density <= 4:
            color = (0, 128, 255)    # naranja
        else:
            color = (0, 0, 255)      # rojo

        cv2.rectangle(img, (x, y), (x+bw, y+bh), color, 2)
        label = f"#{i+1} {weight:.2f}"
        cv2.putText(img, label, (x, y-5), cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1)

    return img

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('.', filename)

@app.route('/detect', methods=['POST'])
def detect():
    """Detección en imagen subida (calidad alta)"""
    data = request.get_json()
    img_data = data['image'].split(',')[1]
    img_bytes = base64.b64decode(img_data)
    img_array = np.frombuffer(img_bytes, dtype=np.uint8)
    img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

    if img is None:
        return jsonify({'error': 'No se pudo decodificar la imagen'}), 400

    # Redimensionar si es muy grande
    h, w = img.shape[:2]
    max_dim = 800
    if max(h, w) > max_dim:
        scale = max_dim / max(h, w)
        img = cv2.resize(img, (int(w*scale), int(h*scale)))

    img_out, boxes, weights = detect_people(img, fast=False)
    img_out = draw_detections(img_out, boxes, weights)

    h, w = img_out.shape[:2]
    grid = build_grid(boxes, w, h)

    _, buffer = cv2.imencode('.jpg', img_out, [cv2.IMWRITE_JPEG_QUALITY, 90])
    result_b64 = base64.b64encode(buffer).decode('utf-8')

    detections = []
    cell_w = w / 4
    cell_h = h / 4
    for i, (box, weight) in enumerate(zip(boxes, weights)):
        x, y, bw, bh = [int(v) for v in box]
        col = min(int((x+bw//2) / cell_w), 3)
        row = min(int((y+bh//2) / cell_h), 3)
        detections.append({
            'id': i+1,
            'x': x, 'y': y, 'w': bw, 'h': bh,
            'confidence': round(weight, 3),
            'zone': f'{chr(65+row)}{col+1}'
        })

    return jsonify({
        'image': f'data:image/jpeg;base64,{result_b64}',
        'count': len(boxes),
        'detections': detections,
        'grid': grid,
        'width': w,
        'height': h
    })

@app.route('/detect_frame', methods=['POST'])
def detect_frame():
    """Detección rápida para frames de cámara"""
    data = request.get_json()
    img_data = data['frame'].split(',')[1]
    img_bytes = base64.b64decode(img_data)
    img_array = np.frombuffer(img_bytes, dtype=np.uint8)
    img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)

    if img is None:
        return jsonify({'error': 'Frame inválido'}), 400

    # Reducir tamaño para mayor velocidad
    h, w = img.shape[:2]
    scale = 480 / max(h, w)
    if scale < 1:
        img = cv2.resize(img, (int(w*scale), int(h*scale)))

    img_out, boxes, weights = detect_people(img, fast=True)
    img_out = draw_detections(img_out, boxes, weights)

    h, w = img_out.shape[:2]
    grid = build_grid(boxes, w, h)

    _, buffer = cv2.imencode('.jpg', img_out, [cv2.IMWRITE_JPEG_QUALITY, 75])
    result_b64 = base64.b64encode(buffer).decode('utf-8')

    detections = []
    cell_w = w / 4
    cell_h = h / 4
    for i, (box, weight) in enumerate(zip(boxes, weights)):
        x, y, bw, bh = [int(v) for v in box]
        col = min(int((x+bw//2) / cell_w), 3)
        row = min(int((y+bh//2) / cell_h), 3)
        detections.append({
            'id': i+1,
            'x': x, 'y': y, 'w': bw, 'h': bh,
            'confidence': round(weight, 3),
            'zone': f'{chr(65+row)}{col+1}'
        })

    return jsonify({
        'image': f'data:image/jpeg;base64,{result_b64}',
        'count': len(boxes),
        'detections': detections,
        'grid': grid
    })

if __name__ == '__main__':
    print("🚀 Servidor iniciado en http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
