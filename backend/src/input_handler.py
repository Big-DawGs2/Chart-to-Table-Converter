import os
from PIL import Image
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_image(image_path):
    """
    Loads an image from the specified path.
    
    Args:
        image_path (str): Path to the image file.
        
    Returns:
        PIL.Image.Image: Loaded image object.
        
    Raises:
        FileNotFoundError: If the file does not exist.
        IOError: If the file cannot be opened.
    """
    if not os.path.exists(image_path):
        logger.error(f"File not found: {image_path}")
        raise FileNotFoundError(f"File not found: {image_path}")
    
    try:
        image = Image.open(image_path).convert("RGB")
        logger.info(f"Successfully loaded image: {image_path}")
        return image
    except Exception as e:
        logger.error(f"Failed to load image {image_path}: {e}")
        raise IOError(f"Failed to load image {image_path}: {e}")
