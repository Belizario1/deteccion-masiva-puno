with open('crowd_detection.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start = None
end = None
for i, line in enumerate(lines):
    if 'def _load_model(self)' in line:
        start = i
    if start and i > start and line.strip().startswith('def ') and '_load_model' not in line:
        end = i
        break

new_method = [
'    def _load_model(self):\n',
'        try:\n',
'            import cv2\n',
'            self.model = cv2.HOGDescriptor()\n',
'            self.model.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())\n',
'            self.model_type = "hog"\n',
'            logger.info("Modelo HOG cargado sin internet")\n',
'        except Exception as e:\n',
'            logger.error(f"Error: {e}")\n',
'            raise\n',
'\n',
]

new_lines = lines[:start] + new_method + lines[end:]

with open('crowd_detection.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print('Listo - corregido desde linea', start+1)