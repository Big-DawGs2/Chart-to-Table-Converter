# VeriChart: Robust Chart De-rendering

**VeriChart** is a standalone framework for extracting data tables from charts. Unlike standard OCR-based approaches or open-loop models like DePlot, VeriChart utilizes **Multi-Task Instruction Tuning** and a novel **Cycle-Consistency Verification** loop to detect and prevent hallucinations.

## Key Innovations
1. **Multi-Task Training:** The model is trained simultaneously on De-rendering, Title Extraction, and Visual QA to ensure semantic understanding.
2. **Self-Verification:** Includes a post-processing module that re-plots the extracted data and compares it structurally to the original image (SSIM) to flag errors.
3. **Efficiency:** Achieves competitive accuracy using <1% of the training data of state-of-the-art models.

## Installation
```bash
pip install -r requirements.txt