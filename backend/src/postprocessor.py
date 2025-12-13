import pandas as pd
import io
import logging
import re

logger = logging.getLogger(__name__)

class Postprocessor:
    def __init__(self):
        pass

    def process_output(self, raw_text):
        """
        Converts raw DePlot text output into a structured Pandas DataFrame.
        
        Args:
            raw_text (str): Linearized text from DePlot.
            
        Returns:
            pd.DataFrame: Structured data.
        """
        try:
            # DePlot output format: "Col1 | Col2 <0x0A> Val1 | Val2"
            # Sometimes it might use different separators.
            
            # 1. Replace the newline token
            text = raw_text.replace("<0x0A>", "\n")
            
            # 2. Handle the separator " | "
            # We'll try to read it as a pipe-separated CSV first
            try:
                df = pd.read_csv(io.StringIO(text), sep="|", engine='python')
            except:
                # Fallback: try comma if pipe fails (though DePlot usually uses pipe)
                df = pd.read_csv(io.StringIO(text), sep=",")
            
            # 3. Clean column names and values
            df.columns = [c.strip() for c in df.columns]
            df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)
            
            # 4. Numeric conversion
            for col in df.columns:
                df[col] = df[col].apply(self._normalize_number)
                
            return df
        except Exception as e:
            logger.error(f"Failed to parse DePlot output: {e}")
            # Return empty DF or raise
            return pd.DataFrame()

    def _normalize_number(self, val):
        """
        Tries to convert a string to a number, handling common formats.
        """
        if not isinstance(val, str):
            return val
            
        # Remove currency symbols, commas
        clean_val = val.replace("$", "").replace(",", "").replace("%", "")
        
        try:
            return float(clean_val)
        except ValueError:
            return val # Return original string if not a number

    def save_results(self, df, output_dir, chart_id):
        """
        Saves the DataFrame to CSV and JSON.
        """
        os.makedirs(os.path.join(output_dir, chart_id), exist_ok=True)
        
        csv_path = os.path.join(output_dir, chart_id, "table.csv")
        json_path = os.path.join(output_dir, chart_id, "table.json")
        
        df.to_csv(csv_path, index=False)
        df.to_json(json_path, orient="records", indent=4)
        
        logger.info(f"Saved results to {output_dir}/{chart_id}")
        return csv_path, json_path
import os
