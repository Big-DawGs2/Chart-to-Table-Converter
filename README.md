# Chart-to-Table Extraction System

A web application that extracts data from chart images and converts them into structured tables.

## Prerequisites
- Python 3.8+
- Node.js & npm

## 1. Start the Backend

1. Open a terminal and navigate to the backend directory:
   ```powershell
   cd backend
   ```

2. Install Python dependencies (first time only):
   ```powershell
   pip install -r requirements.txt
   ```

3. Run the backend server:
   ```powershell
   python server.py
   ```
   *The server will start on `http://127.0.0.1:5000`.*

## 2. Start the Frontend

1. Open a **new** terminal and navigate to the frontend directory:
   ```powershell
   cd frontend
   ```

2. Install dependencies (first time only):
   ```powershell
   npm install
   ```

3. Start the development server:
   ```powershell
   npm run dev
   ```
   *The frontend will typically start on `http://localhost:5173`.*

## 3. Use the App
1. Open your browser and go to `http://localhost:5173`
2. Upload a chart image
3. The system will process it and display the extracted table data
