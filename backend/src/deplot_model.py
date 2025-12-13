from transformers import Pix2StructProcessor, Pix2StructForConditionalGeneration
import torch
import logging

logger = logging.getLogger(__name__)

class DePlotModel:
    def __init__(self, model_name="google/deplot"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Loading DePlot model on {self.device}...")
        try:
            self.processor = Pix2StructProcessor.from_pretrained(model_name)
            self.model = Pix2StructForConditionalGeneration.from_pretrained(model_name).to(self.device)
            logger.info("DePlot model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load DePlot model: {e}")
            raise

    def generate_linearized_text(self, image, prompt="Generate underlying data table of the figure below:"):
        """
        Generates the linearized table text from the chart image.
        
        Args:
            image (PIL.Image.Image): Input chart image.
            prompt (str): Prompt for the model.
            
        Returns:
            str: Linearized table text.
        """
        inputs = self.processor(images=image, text=prompt, return_tensors="pt").to(self.device)
        # Use beam search for better quality
        predictions = self.model.generate(**inputs, max_new_tokens=512, num_beams=4, early_stopping=True)
        return self.processor.decode(predictions[0], skip_special_tokens=True)

    def parse_to_csv(self, text):
        """
        Parses the linearized text (Entity | Val <0x0A> A | 10) to CSV format.
        """
        # DePlot usually outputs: "Column1 | Column2 <0x0A> Val1 | Val2 <0x0A> ..."
        # We need to replace <0x0A> with newlines and | with commas (or keep as separator).
        
        # Basic cleanup
        clean_text = text.replace("<0x0A>", "\n").replace(" | ", ",")
        return clean_text
