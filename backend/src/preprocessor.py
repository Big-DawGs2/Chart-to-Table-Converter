import cv2
import numpy as np
from PIL import Image
import logging

logger = logging.getLogger(__name__)

class Preprocessor:
    def __init__(self, target_size=1024):
        self.target_size = target_size

    def preprocess(self, image: Image.Image) -> Image.Image:
        """
        Applies a sequence of preprocessing steps:
        1. Resize
        2. Denoise
        3. Contrast Enhancement
        
        Args:
            image (PIL.Image.Image): Input image.
            
        Returns:
            PIL.Image.Image: Preprocessed image.
        """
        # Convert to OpenCV format
        img_cv = np.array(image)
        img_cv = cv2.cvtColor(img_cv, cv2.COLOR_RGB2BGR)
        
        # 1. Resize (High-resolution resizing)
        img_cv = self._resize_image(img_cv)
        
        # 2. Denoise (Light denoising)
        img_cv = cv2.fastNlMeansDenoisingColored(img_cv, None, 3, 3, 7, 21)
        
        # 3. Contrast Enhancement (CLAHE)
        img_cv = self._enhance_contrast(img_cv)
        
        # Convert back to PIL
        img_rgb = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
        return Image.fromarray(img_rgb)

    def _resize_image(self, img):
        h, w = img.shape[:2]
        scale = self.target_size / max(h, w)
        if scale > 1: # Only upscale if smaller, or always resize to target? 
            # Requirement says "High-resolution resizing (target 800–1600 px)"
            # So we should resize even if it's already close, to standardize.
            pass
            
        new_w = int(w * scale)
        new_h = int(h * scale)
        return cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_CUBIC)

    def _enhance_contrast(self, img):
        # Convert to LAB color space
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE to L-channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        cl = clahe.apply(l)
        
        # Merge and convert back
        limg = cv2.merge((cl, a, b))
        return cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)

    # Deskewing can be added here if needed, but often complex for charts with rotated text labels.
    # For now, we'll skip explicit deskewing unless we detect significant rotation.
