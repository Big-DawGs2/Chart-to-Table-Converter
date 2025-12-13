import argparse
import os
import logging
from src.pipeline import ChartExtractionPipeline

def main():
    parser = argparse.ArgumentParser(description="DePlot Chart Extraction System")
    parser.add_argument("--input", type=str, required=True, help="Path to input image or directory")
    parser.add_argument("--output", type=str, default="outputs", help="Output directory")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO)
    
    pipeline = ChartExtractionPipeline()
    
    if os.path.isdir(args.input):
        for filename in os.listdir(args.input):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                pipeline.process_image(os.path.join(args.input, filename), args.output)
    else:
        pipeline.process_image(args.input, args.output)

if __name__ == "__main__":
    main()
