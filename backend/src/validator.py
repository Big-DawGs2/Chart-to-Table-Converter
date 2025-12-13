import logging
import pandas as pd

logger = logging.getLogger(__name__)

class Validator:
    def __init__(self):
        pass

    def validate(self, df: pd.DataFrame, ocr_ticks=None) -> dict:
        """
        Validates the extracted data.
        
        Args:
            df (pd.DataFrame): Extracted data.
            ocr_ticks (list): List of ticks found by OCR.
            
        Returns:
            dict: Validation report with confidence score and warnings.
        """
        report = {
            "confidence": 1.0,
            "warnings": [],
            "is_valid": True
        }
        
        if df.empty:
            report["confidence"] = 0.0
            report["warnings"].append("Empty dataframe extracted.")
            report["is_valid"] = False
            return report

        # Check for missing values
        if df.isnull().values.any():
            report["warnings"].append("Data contains missing values.")
            report["confidence"] -= 0.1

        # Check for numeric consistency (heuristic)
        # If a column is object type but looks numeric, it might be a parsing issue
        for col in df.columns:
            if df[col].dtype == 'object':
                # Check if it should be numeric
                try:
                    pd.to_numeric(df[col])
                except:
                    # It's genuinely text, which is fine for labels
                    pass
            
        # OCR-based consistency check
        if ocr_ticks:
            try:
                # 1. Get max numeric value from DePlot output
                # Flatten all numeric values from the dataframe
                numeric_values = []
                for col in df.columns:
                    # Try to convert column to numeric, ignoring errors
                    nums = pd.to_numeric(df[col], errors='coerce').dropna()
                    numeric_values.extend(nums.tolist())
                
                if numeric_values:
                    deplot_max = max(numeric_values)
                    
                    # 2. Get max tick value from OCR
                    ocr_values = [t['value'] for t in ocr_ticks]
                    if ocr_values:
                        ocr_max = max(ocr_values)
                        
                        # 3. Compare
                        # If DePlot max is significantly larger/smaller than OCR max (e.g., > 2x difference), flag it.
                        # Note: This is a loose check because DePlot might output 1000 for '1k', while OCR sees '1'.
                        # So we also check for order of magnitude matches.
                        
                        ratio = deplot_max / ocr_max if ocr_max != 0 else 0
                        
                        if 0.5 <= ratio <= 2.0:
                            report["confidence"] += 0.1 # Boost confidence if they match well
                        elif ratio > 10 or ratio < 0.1:
                            # Check for "k" or "M" suffix scaling issues
                            if 900 <= ratio <= 1100: # Likely 'k' issue
                                report["warnings"].append(f"Possible unit mismatch: DePlot max ({deplot_max}) vs OCR max ({ocr_max}).")
                            else:
                                report["warnings"].append(f"Significant discrepancy between DePlot values and OCR ticks. DePlot Max: {deplot_max}, OCR Max: {ocr_max}")
                                report["confidence"] -= 0.3
            except Exception as e:
                logger.warning(f"OCR validation failed: {e}")

        return report
