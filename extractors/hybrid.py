import pandas as pd
from pathlib import Path
from typing import List, Optional, Dict, Any
import pdfplumber
import fitz  # PyMuPDF
from PIL import Image
import io
import numpy as np

from .ai_vision import AIVisionExtractor
from .ocr_traditional import TraditionalOCRExtractor

class HybridExtractor:
    def __init__(self, api_key: Optional[str] = None, use_ai_fallback: bool = True):
        self.api_key = api_key
        self.use_ai_fallback = use_ai_fallback and api_key
        self.confidence_scores = []
        self.extraction_methods = []  # Track which method was used for each table
        
        # Initialize OCR extractor
        self.ocr_extractor = TraditionalOCRExtractor()
        
        # Initialize AI extractor if API key provided
        if self.use_ai_fallback:
            self.ai_extractor = AIVisionExtractor(api_key=api_key, provider="claude")
    
    def extract(self, file_path: str, custom_instructions: Optional[str] = None) -> List[pd.DataFrame]:
        file_path = Path(file_path)
        all_tables = []
        self.extraction_methods = []  # Reset for new extraction
        
        # First, try to extract from digital PDF if applicable
        if file_path.suffix.lower() == '.pdf':
            digital_tables = self._try_digital_extraction(file_path)
            if digital_tables:
                all_tables.extend(digital_tables)
                self.extraction_methods.extend(['Digital PDF'] * len(digital_tables))
                # If we got good results from digital extraction, return them
                if self._assess_extraction_quality(digital_tables):
                    return all_tables
        
        # If digital extraction failed or quality is poor, try OCR
        ocr_tables = self.ocr_extractor.extract(str(file_path), custom_instructions)
        
        # Assess OCR quality
        if ocr_tables:
            ocr_quality = self._assess_extraction_quality(ocr_tables)
            
            if ocr_quality or not self.use_ai_fallback:
                # OCR results are good enough or we don't have AI fallback
                all_tables.extend(ocr_tables)
                self.confidence_scores.extend(self.ocr_extractor.confidence_scores)
                self.extraction_methods.extend(['OCR'] * len(ocr_tables))
            else:
                # OCR quality is poor and we have AI fallback
                print("OCR quality low, falling back to AI Vision...")
                ai_tables = self.ai_extractor.extract(str(file_path), custom_instructions)
                all_tables.extend(ai_tables)
                self.confidence_scores.extend(self.ai_extractor.confidence_scores)
                self.extraction_methods.extend(['AI Vision'] * len(ai_tables))
        elif self.use_ai_fallback:
            # No OCR results and we have AI fallback
            print("No OCR results, using AI Vision...")
            ai_tables = self.ai_extractor.extract(str(file_path), custom_instructions)
            all_tables.extend(ai_tables)
            self.confidence_scores.extend(self.ai_extractor.confidence_scores)
            self.extraction_methods.extend(['AI Vision'] * len(ai_tables))
        
        return all_tables
    
    def _try_digital_extraction(self, file_path: Path) -> List[pd.DataFrame]:
        """Try to extract tables from a digital PDF (not scanned)"""
        tables = []
        
        try:
            with pdfplumber.open(str(file_path)) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    # Try to extract tables
                    page_tables = page.extract_tables()
                    
                    for table_data in page_tables:
                        if table_data and len(table_data) > 1:
                            # Clean the table data
                            cleaned_data = []
                            for row in table_data:
                                if row:  # Skip None/empty rows
                                    cleaned_row = [cell if cell else "" for cell in row]
                                    cleaned_data.append(cleaned_row)
                            
                            if cleaned_data:
                                # Create DataFrame
                                df = pd.DataFrame(cleaned_data[1:], columns=cleaned_data[0])
                                
                                # Remove completely empty columns
                                df = df.loc[:, (df != "").any(axis=0)]
                                
                                if not df.empty:
                                    tables.append(df)
                                    self.confidence_scores.append(0.95)  # High confidence for digital extraction
                    
                    # Also try to find tables using text extraction with structure
                    if not page_tables:
                        text = page.extract_text()
                        if text:
                            # Try to parse structured text as table
                            structured_table = self._parse_structured_text(text)
                            if structured_table is not None:
                                tables.append(structured_table)
                                self.confidence_scores.append(0.85)
        
        except Exception as e:
            print(f"Digital extraction failed: {e}")
        
        return tables
    
    def _parse_structured_text(self, text: str) -> Optional[pd.DataFrame]:
        """Try to parse structured text that might be a table"""
        lines = text.strip().split('\n')
        if len(lines) < 2:
            return None
        
        # Look for consistent delimiter patterns (tabs, multiple spaces, pipes)
        rows = []
        delimiter = None
        
        for line in lines:
            if not line.strip():
                continue
            
            # Try different delimiters
            if '\t' in line:
                cells = line.split('\t')
                delimiter = '\t'
            elif '|' in line:
                cells = [c.strip() for c in line.split('|') if c.strip()]
                delimiter = '|'
            elif '  ' in line:  # Multiple spaces
                import re
                cells = re.split(r'\s{2,}', line.strip())
                delimiter = '  '
            else:
                continue
            
            if cells and len(cells) > 1:
                rows.append(cells)
        
        if len(rows) > 1:
            # Check if rows have consistent column count
            col_counts = [len(row) for row in rows]
            most_common_count = max(set(col_counts), key=col_counts.count)
            
            # Filter rows with the most common column count
            filtered_rows = [row for row in rows if len(row) == most_common_count]
            
            if len(filtered_rows) > 1:
                df = pd.DataFrame(filtered_rows[1:], columns=filtered_rows[0])
                return df
        
        return None
    
    def _assess_extraction_quality(self, tables: List[pd.DataFrame]) -> bool:
        """Assess if extraction quality is good enough"""
        if not tables:
            return False
        
        for table in tables:
            if table.empty:
                continue
            
            # Check if table has reasonable structure
            if len(table.columns) < 2 or len(table) < 1:
                continue
            
            # Check if most cells have content
            non_empty = (table != "").sum().sum()
            total_cells = table.size
            
            if total_cells > 0 and non_empty / total_cells > 0.3:
                return True
        
        return False
    
    def get_confidence(self, index: int) -> Optional[float]:
        if 0 <= index < len(self.confidence_scores):
            return self.confidence_scores[index]
        return None
    
    def get_extraction_method(self, index: int) -> Optional[str]:
        """Get the extraction method used for a specific table"""
        if 0 <= index < len(self.extraction_methods):
            return self.extraction_methods[index]
        return None