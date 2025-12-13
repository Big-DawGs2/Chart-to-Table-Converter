import pytesseract
from PIL import Image
import logging
import re

logger = logging.getLogger(__name__)

class OCREngine:
    def __init__(self):
        # Set tesseract cmd if needed, usually it's in PATH
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        pass

    def extract_text(self, image: Image.Image):
        """
        Extracts text from the image with bounding boxes.
        
        Args:
            image (PIL.Image.Image): Input image.
            
        Returns:
            list: List of dicts {'text': str, 'conf': float, 'bbox': (x, y, w, h)}
        """
        try:
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            results = []
            width, height = image.size
            
            for i in range(len(data['text'])):
                text = data['text'][i].strip()
                conf = int(data['conf'][i])
                
                if text and conf > 0:
                    x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
                    results.append({
                        'text': text,
                        'conf': conf,
                        'bbox': (x, y, w, h),
                        'normalized_bbox': (x/width, y/height, w/width, h/height)
                    })
            return results
        except Exception as e:
            logger.warning(f"OCR failed (Tesseract might not be installed): {e}")
            return []

    def get_axis_ticks(self, ocr_results):
        """
        Heuristically identifies potential numeric ticks on axes.
        """
        ticks = []
        for item in ocr_results:
            text = item['text']
            # Simple check for numbers (including decimals, negatives, currency)
            if re.match(r'^-?[\d,.]+%?$', text):
                try:
                    # Clean and convert
                    val = float(text.replace(',', '').replace('%', ''))
                    ticks.append({
                        'value': val,
                        'bbox': item['bbox'],
                        'normalized_bbox': item['normalized_bbox']
                    })
                except ValueError:
                    pass
        return ticks
