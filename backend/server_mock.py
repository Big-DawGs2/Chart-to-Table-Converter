from flask import Flask, request, jsonify
from flask_cors import CORS
import logging

# Simple mock backend for quick testing without heavy ML models
app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "service": "Mock Chart Backend"})

@app.route('/api/convert', methods=['POST'])
def convert_chart():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
            
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400

        logger.info(f"Processing file: {file.filename}")
        
        # Return mock data
        response_data = {
            "success": True,
            "data": [
                {"Category": "A", "Value": 23},
                {"Category": "B", "Value": 45},
                {"Category": "C", "Value": 67},
                {"Category": "D", "Value": 12},
                {"Category": "E", "Value": 89}
            ],
            "columns": ["Category", "Value"],
            "chart_type": "bar_chart",
            "method": "Mock Data (Backend Running)",
            "accuracy": {
                "score": 0.85,
                "ssim": 0,
                "note": "Mock extraction for testing purposes."
            },
            "warnings": ["This is mock data - real extraction requires the full backend with ML models"]
        }
        
        logger.info(f"Returning mock data for: {file.filename}")
        return jsonify(response_data)

    except Exception as e:
        logger.error(f"Error in convert_chart: {e}", exc_info=True)
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("="*60)
    print("🚀 MOCK BACKEND SERVER STARTING...")
    print("="*60)
    print("Server will run on: http://0.0.0.0:5000")
    print("Health check: http://localhost:5000/health")
    print("This is a LIGHTWEIGHT mock server for quick testing")
    print("="*60)
    app.run(host='0.0.0.0', port=5000, debug=False)
