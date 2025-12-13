import os
import io
import logging
import tempfile
import sys

# Add the current directory to sys.path to access src modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import pandas as pd

# Import new pipeline
from src.pipeline import ChartExtractionPipeline

# Configuration
app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# Initialize pipeline once
pipeline = ChartExtractionPipeline()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "DePlot Chart Backend"})

@app.route('/api/convert', methods=['POST'])
def convert_chart():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
            
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
            
        if not allowed_file(file.filename):
            return jsonify({"error": "Invalid file type"}), 400

        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
            file.save(tmp.name)
            tmp_path = tmp.name

        try:
            # 1. Run Pipeline
            logger.info(f"Processing file: {tmp_path}")
            
            # The pipeline saves results to 'outputs', but we also get the return dict
            # We can specify a temp output dir or just use default
            result = pipeline.process_image(tmp_path, output_dir="temp_outputs")
            
            # Parse the raw text or read the saved CSV/JSON?
            # The pipeline returns: {"chart_id": ..., "raw_text": ..., "validation": ...}
            # But we need the DataFrame. The pipeline saves it.
            # Let's modify the pipeline to return the DF or read it back.
            # Actually, `process_image` calls `postprocessor.process_output` which returns DF, 
            # but `process_image` doesn't return the DF itself.
            # I should probably update pipeline.py to return the DF, or just re-parse here.
            # Re-parsing is redundant.
            # Let's read the saved JSON for simplicity and consistency.
            
            chart_id = result['chart_id']
            json_path = os.path.join("temp_outputs", chart_id, "table.json")
            
            if os.path.exists(json_path):
                df = pd.read_json(json_path)
            else:
                # Fallback if something went wrong
                df = pd.DataFrame()
            
            validation = result['validation']
            confidence = validation.get('confidence', 0.0)
            
            # 2. Prepare Response
            response_data = {
                "success": True,
                "data": df.to_dict(orient='records'),
                "columns": df.columns.tolist(),
                "chart_type": "detected_chart", # DePlot doesn't explicitly classify yet, or we can add that
                "method": "DePlot + OCR",
                "accuracy": {
                    "score": confidence, # Use our confidence score
                    "ssim": 0, # Not calculating SSIM anymore
                    "note": "Confidence score based on OCR reconciliation and data consistency."
                },
                "warnings": validation.get('warnings', [])
            }
            
            return jsonify(response_data)

        finally:
            # Cleanup temp file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
                
    except Exception as e:
        logger.error(f"Error in convert_chart: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500

@app.route('/api/convert/csv', methods=['POST'])
def convert_chart_csv():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
            
        file = request.files['file']
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
            file.save(tmp.name)
            tmp_path = tmp.name

        try:
            result = pipeline.process_image(tmp_path, output_dir="temp_outputs")
            chart_id = result['chart_id']
            csv_path = os.path.join("temp_outputs", chart_id, "table.csv")
            
            if os.path.exists(csv_path):
                return send_file(
                    csv_path,
                    mimetype='text/csv',
                    as_attachment=True,
                    download_name='extracted_data.csv'
                )
            else:
                return jsonify({"error": "Failed to generate CSV"}), 500

        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
                
    except Exception as e:
        logger.error(f"Error in convert_chart_csv: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
