import base64
import json
from typing import List, Dict, Any, Optional
import pandas as pd
from PIL import Image
import fitz  # PyMuPDF
from pathlib import Path
import io
import os

class AIVisionExtractor:
    def __init__(self, api_key: str, provider: str = "claude"):
        self.api_key = api_key
        self.provider = provider
        self.confidence_scores = []
        
        if provider == "claude":
            import anthropic
            self.client = anthropic.Anthropic(api_key=api_key)
        else:  # gpt4
            import openai
            self.client = openai.OpenAI(api_key=api_key)
    
    def extract(self, file_path: str, custom_instructions: Optional[str] = None) -> List[pd.DataFrame]:
        file_path = Path(file_path)
        images = self._load_images(file_path)
        
        all_tables = []
        for img_idx, image in enumerate(images):
            tables = self._extract_from_image(image, custom_instructions, img_idx + 1, len(images))
            all_tables.extend(tables)
        
        return all_tables
    
    def _load_images(self, file_path: Path) -> List[Image.Image]:
        images = []
        
        if file_path.suffix.lower() == '.pdf':
            pdf_document = fitz.open(str(file_path))
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x scale for better quality
                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))
                images.append(img)
            pdf_document.close()
        else:
            img = Image.open(file_path)
            images.append(img)
        
        return images
    
    def _image_to_base64(self, image: Image.Image) -> str:
        buffered = io.BytesIO()
        image.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode('utf-8')
    
    def _merge_multi_headers(self, multi_headers: List[List[str]]) -> List[str]:
        """Merge multi-level headers into single column names"""
        if not multi_headers:
            return []
        
        # Get the number of columns from the first header row
        num_cols = len(multi_headers[0]) if multi_headers else 0
        merged_headers = []
        
        for col_idx in range(num_cols):
            # Collect all non-empty values for this column across all header rows
            col_parts = []
            current_parent = ""
            
            for row_idx, header_row in enumerate(multi_headers):
                if col_idx < len(header_row):
                    value = header_row[col_idx].strip()
                    
                    # Track parent headers (non-empty values in upper rows)
                    if row_idx == 0 and value:
                        current_parent = value
                    elif row_idx == 0 and not value and col_idx > 0:
                        # Use the previous non-empty parent header
                        for prev_idx in range(col_idx - 1, -1, -1):
                            if multi_headers[0][prev_idx].strip():
                                current_parent = multi_headers[0][prev_idx].strip()
                                break
                    
                    # Add non-empty values to the column name
                    if value and value not in col_parts:
                        if row_idx == 0 or (current_parent and value != current_parent):
                            col_parts.append(value)
            
            # Create the merged header
            if col_parts:
                # If we have a parent header and sub-header, combine them
                if len(col_parts) > 1:
                    merged_name = " | ".join(col_parts)
                else:
                    merged_name = col_parts[0]
            else:
                merged_name = f"Column_{col_idx + 1}"
            
            merged_headers.append(merged_name)
        
        return merged_headers
    
    def _extract_from_image(self, image: Image.Image, custom_instructions: str, page_num: int, total_pages: int) -> List[pd.DataFrame]:
        base64_image = self._image_to_base64(image)
        
        # Check if custom instructions mention multi-level headers
        has_multi_headers = custom_instructions and "multi" in custom_instructions.lower() and "header" in custom_instructions.lower()
        
        if has_multi_headers:
            prompt = f"""Extract ALL tables from this image (page {page_num}/{total_pages}).

This table has MULTI-LEVEL/HIERARCHICAL HEADERS. Pay special attention to:
1. Headers that span multiple columns (merged cells)
2. Multiple rows of headers with parent-child relationships
3. Category headers above sub-headers

Return the data as JSON with this structure:
{{
  "tables": [
    {{
      "multi_headers": [
        ["Parent Header 1 (spans cols 1-3)", "", "", "Parent Header 2 (spans cols 4-6)", "", ""],
        ["Sub Header 1", "Sub Header 2", "Sub Header 3", "Sub Header 4", "Sub Header 5", "Sub Header 6"]
      ],
      "headers": ["Combined headers will be created from multi_headers"],
      "rows": [
        ["Value1", "Value2", "Value3", "Value4", "Value5", "Value6"]
      ],
      "confidence": 0.95
    }}
  ]
}}

Important for multi-level headers:
- Include ALL header rows in "multi_headers" array
- For cells that span multiple columns, put the text in the first column and empty strings in spanned columns
- Preserve the exact structure and column alignment
- The "headers" field will be auto-generated from multi_headers
"""
        else:
            prompt = f"""Extract ALL tables from this image (page {page_num}/{total_pages}).

Return the data as JSON with this structure:
{{
  "tables": [
    {{
      "headers": ["Column1", "Column2", "Column3"],
      "rows": [
        ["Value1", "Value2", "Value3"],
        ["Value4", "Value5", "Value6"]
      ],
      "confidence": 0.95
    }}
  ]
}}

Important:
- Extract ALL tables found in the image
- Preserve the exact structure and formatting
- Include empty cells as empty strings
- For handwritten text, do your best to interpret it
- If you detect multiple header rows or merged cells, include a "multi_headers" field with all header rows
"""
        
        if custom_instructions:
            prompt += f"\n\nAdditional instructions: {custom_instructions}"
        
        prompt += "\n\nReturn ONLY valid JSON, no other text."
        
        try:
            if self.provider == "claude":
                response = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=4096,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": prompt
                                },
                                {
                                    "type": "image",
                                    "source": {
                                        "type": "base64",
                                        "media_type": "image/png",
                                        "data": base64_image
                                    }
                                }
                            ]
                        }
                    ]
                )
                content = response.content[0].text
            else:  # gpt4
                response = self.client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/png;base64,{base64_image}"
                                    }
                                }
                            ]
                        }
                    ],
                    max_tokens=4096
                )
                content = response.choices[0].message.content
            
            # Parse JSON response
            try:
                result = json.loads(content)
            except json.JSONDecodeError:
                # Try to extract JSON from the response
                import re
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    result = json.loads(json_match.group())
                else:
                    raise ValueError("Could not parse JSON from response")
            
            tables = []
            for table_data in result.get("tables", []):
                # Check for multi-level headers first
                multi_headers = table_data.get("multi_headers", None)
                headers = table_data.get("headers", [])
                rows = table_data.get("rows", [])
                confidence = table_data.get("confidence", 0.9)
                
                self.confidence_scores.append(confidence)
                
                # Process multi-level headers if present
                if multi_headers and len(multi_headers) > 0:
                    headers = self._merge_multi_headers(multi_headers)
                
                if headers and rows:
                    df = pd.DataFrame(rows, columns=headers)
                    tables.append(df)
                elif rows:  # No headers provided
                    df = pd.DataFrame(rows)
                    df.columns = [f"Column_{i+1}" for i in range(len(df.columns))]
                    tables.append(df)
            
            return tables
            
        except Exception as e:
            print(f"Error extracting from image: {e}")
            # Return empty DataFrame on error
            self.confidence_scores.append(0.0)
            return []
    
    def get_confidence(self, index: int) -> Optional[float]:
        if 0 <= index < len(self.confidence_scores):
            return self.confidence_scores[index]
        return None