import os
import logging
from .input_handler import load_image
from .preprocessor import Preprocessor
from .detector import ChartDetector
from .deplot_model import DePlotModel
from .postprocessor import Postprocessor
from .validator import Validator
from .ocr_engine import OCREngine

logger = logging.getLogger(__name__)

class ChartExtractionPipeline:
    def __init__(self):
        self.preprocessor = Preprocessor()
        self.detector = ChartDetector()
        self.model = DePlotModel()
        self.postprocessor = Postprocessor()
        self.validator = Validator()
        self.ocr = OCREngine()

    def process_image(self, image_path, output_dir="outputs"):
        """
        Runs the full pipeline on a single image.
        """
        chart_id = os.path.splitext(os.path.basename(image_path))[0]
        logger.info(f"Processing chart: {chart_id}")

        # 1. Load
        image = load_image(image_path)

        # 2. Preprocess
        processed_image = self.preprocessor.preprocess(image)
        
        # 3. Detect (Simplified)
        chart_crop = self.detector.detect_chart(processed_image)
        
        # 4. DePlot Inference
        raw_text = self.model.generate_linearized_text(chart_crop)
        logger.info(f"DePlot Output: {raw_text}")

        # 5. Postprocess
        df = self.postprocessor.process_output(raw_text)
        
        # 6. OCR Extraction (New Step)
        ocr_results = self.ocr.extract_text(processed_image)
        ocr_ticks = self.ocr.get_axis_ticks(ocr_results)
        logger.info(f"OCR found {len(ocr_ticks)} potential ticks.")

        # 7. Validate
        # Update validator signature to accept ocr_ticks
        # We need to update validator.py signature first? No, python is dynamic, but let's check validator.py
        # Wait, I updated validator.py logic but not the signature in the previous tool call.
        # I need to update the validate method signature in validator.py as well.
        # Let's assume I will fix validator.py signature in a separate call or this one if I can.
        # Actually, I can't edit two files in one replace_file_content.
        # I will update the call here to pass ocr_ticks, and then fix validator.py signature in next step.
        validation_report = self.validator.validate(df, ocr_ticks)
        logger.info(f"Validation Report: {validation_report}")

        # 8. Save
        self.postprocessor.save_results(df, output_dir, chart_id)
        
        return {
            "chart_id": chart_id,
            "raw_text": raw_text,
            "validation": validation_report
        }
