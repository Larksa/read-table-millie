import cv2
import numpy as np
import pytesseract
import pandas as pd
from PIL import Image
import fitz  # PyMuPDF
from pathlib import Path
import io
from typing import List, Dict, Any, Optional
import re

class TraditionalOCRExtractor:
    def __init__(self, preprocess: Optional[Dict[str, bool]] = None):
        self.preprocess = preprocess or {
            "denoise": True,
            "deskew": True,
            "enhance_contrast": True
        }
        self.confidence_scores = []
    
    def extract(self, file_path: str, custom_instructions: Optional[str] = None) -> List[pd.DataFrame]:
        file_path = Path(file_path)
        images = self._load_images(file_path)
        
        all_tables = []
        for image in images:
            tables = self._extract_from_image(image)
            all_tables.extend(tables)
        
        return all_tables
    
    def _load_images(self, file_path: Path) -> List[np.ndarray]:
        images = []
        
        if file_path.suffix.lower() == '.pdf':
            pdf_document = fitz.open(str(file_path))
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x scale
                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))
                img_array = np.array(img)
                images.append(img_array)
            pdf_document.close()
        else:
            img = Image.open(file_path)
            img_array = np.array(img)
            images.append(img_array)
        
        return images
    
    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image.copy()
        
        # Apply preprocessing based on settings
        if self.preprocess.get("denoise", True):
            gray = cv2.fastNlMeansDenoising(gray, h=10)
        
        if self.preprocess.get("enhance_contrast", True):
            gray = cv2.equalizeHist(gray)
        
        # Binarization
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        if self.preprocess.get("deskew", True):
            binary = self._deskew(binary)
        
        return binary
    
    def _deskew(self, image: np.ndarray) -> np.ndarray:
        coords = np.column_stack(np.where(image > 0))
        if len(coords) > 0:
            angle = cv2.minAreaRect(coords)[-1]
            if angle < -45:
                angle = 90 + angle
            if abs(angle) > 0.5:
                (h, w) = image.shape[:2]
                center = (w // 2, h // 2)
                M = cv2.getRotationMatrix2D(center, angle, 1.0)
                rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                return rotated
        return image
    
    def _detect_table_structure(self, image: np.ndarray) -> List[Dict[str, Any]]:
        # Detect horizontal and vertical lines
        horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (40, 1))
        vertical_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 40))
        
        horizontal_lines = cv2.morphologyEx(image, cv2.MORPH_OPEN, horizontal_kernel)
        vertical_lines = cv2.morphologyEx(image, cv2.MORPH_OPEN, vertical_kernel)
        
        # Combine lines to find table structure
        table_mask = cv2.add(horizontal_lines, vertical_lines)
        
        # Find contours (potential tables)
        contours, _ = cv2.findContours(table_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        tables = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            if w > 50 and h > 50:  # Filter small regions
                tables.append({
                    "x": x,
                    "y": y,
                    "width": w,
                    "height": h,
                    "region": image[y:y+h, x:x+w]
                })
        
        # If no tables detected, treat entire image as one table
        if not tables:
            h, w = image.shape[:2]
            tables.append({
                "x": 0,
                "y": 0,
                "width": w,
                "height": h,
                "region": image
            })
        
        return tables
    
    def _extract_text_from_region(self, region: np.ndarray) -> str:
        # Use Tesseract to extract text
        custom_config = r'--oem 3 --psm 6'
        try:
            text = pytesseract.image_to_string(region, config=custom_config)
            return text
        except Exception as e:
            print(f"OCR error: {e}")
            return ""
    
    def _parse_table_from_text(self, text: str) -> pd.DataFrame:
        lines = text.strip().split('\n')
        if not lines:
            return pd.DataFrame()
        
        # Try to detect table structure from text
        rows = []
        for line in lines:
            if line.strip():
                # Split by multiple spaces or tabs
                cells = re.split(r'\s{2,}|\t+', line.strip())
                if cells:
                    rows.append(cells)
        
        if not rows:
            return pd.DataFrame()
        
        # Find the maximum number of columns
        max_cols = max(len(row) for row in rows)
        
        # Pad rows to have equal columns
        for row in rows:
            while len(row) < max_cols:
                row.append("")
        
        # Create DataFrame
        df = pd.DataFrame(rows)
        
        # Try to detect header row (first row with mostly text)
        if len(df) > 1:
            first_row = df.iloc[0]
            if all(isinstance(val, str) and val.strip() for val in first_row):
                df.columns = first_row
                df = df[1:].reset_index(drop=True)
            else:
                df.columns = [f"Column_{i+1}" for i in range(len(df.columns))]
        else:
            df.columns = [f"Column_{i+1}" for i in range(len(df.columns))]
        
        # Calculate confidence based on how well-structured the table is
        non_empty_cells = df.notna().sum().sum()
        total_cells = df.size
        confidence = non_empty_cells / total_cells if total_cells > 0 else 0
        self.confidence_scores.append(confidence)
        
        return df
    
    def _extract_from_image(self, image: np.ndarray) -> List[pd.DataFrame]:
        # Preprocess image
        processed = self._preprocess_image(image)
        
        # Detect table regions
        table_regions = self._detect_table_structure(processed)
        
        tables = []
        for table_info in table_regions:
            # Extract text from table region
            text = self._extract_text_from_region(table_info["region"])
            
            # Parse table from text
            if text.strip():
                df = self._parse_table_from_text(text)
                if not df.empty:
                    tables.append(df)
        
        return tables
    
    def get_confidence(self, index: int) -> Optional[float]:
        if 0 <= index < len(self.confidence_scores):
            return self.confidence_scores[index]
        return None