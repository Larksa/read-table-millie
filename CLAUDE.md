# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Table extraction application that converts tables from images and PDFs to CSV format using three methods: AI Vision (Claude/GPT-4), Traditional OCR (Tesseract), and Hybrid (auto-selects best method). Includes multi-level header support and duplicate column handling.

## Development Commands

```bash
# Setup and run
source venv/bin/activate         # Activate virtual environment
pip install -r requirements.txt  # Install dependencies
streamlit run app.py             # Start application (default port 8501)
streamlit run app.py --server.port 8502  # Custom port

# Kill running Streamlit
pkill -f streamlit

# Test extraction methods with samples
# datasheet-examples/ contains 8 test PDFs for various scenarios
```

## Architecture

### Three-Method Extraction System

**1. AI Vision Extractor** (`extractors/ai_vision.py`)
- APIs: Claude 3.5 Sonnet (`claude-3-5-sonnet-20241022`) or GPT-4 Vision (`gpt-4o`)
- Process: Image → Base64 → AI API → JSON → DataFrame
- Best for: Handwritten text, complex layouts, poor quality scans
- Returns: List[pd.DataFrame] with confidence scores

**2. Traditional OCR** (`extractors/ocr_traditional.py`)
- Engine: Tesseract OCR + OpenCV preprocessing
- Process: Image → Preprocess → OCR → Table detection → DataFrame
- Preprocessing: Denoise, deskew, contrast enhancement, binary threshold
- Best for: Clean printed documents, fast local processing

**3. Hybrid Extractor** (`extractors/hybrid.py`)
- Smart cascade: pdfplumber (digital) → OCR → AI Vision (fallback)
- Quality assessment: `_assess_extraction_quality()` determines if fallback needed
- Best for: Mixed content, unknown document types

### Core Interfaces

All extractors implement:
```python
def extract(file_path: str, custom_instructions: Optional[str] = None) -> List[pd.DataFrame]
def get_confidence(index: int) -> Optional[float]
```

### Processing Pipeline

**PDF Handling**:
- PyMuPDF (fitz) converts pages to images at 2x scale
- Each page processed independently
- Results aggregated as List[pd.DataFrame]

**Image Processing (OCR)**:
1. Grayscale conversion
2. Denoising (cv2.fastNlMeansDenoising)
3. Contrast enhancement (histogram equalization)
4. Binary thresholding (OTSU)
5. Optional deskew
6. Table detection via morphological operations

**Streamlit UI** (`app.py`):
- Sidebar: Method selection, API keys, processing options
- Main: File upload, extraction trigger, results display
- Downloads: Individual or combined CSV export
- Tempfile handling for uploaded files

## Configuration

### Environment Setup (.env)
```bash
ANTHROPIC_API_KEY=sk-ant-...  # Claude API
OPENAI_API_KEY=sk-...         # OpenAI API
AI_PROVIDER=claude            # Default: claude or openai
```

### System Requirements
- **Tesseract OCR**: Required for Traditional/Hybrid methods
  ```bash
  brew install tesseract        # macOS
  sudo apt-get install tesseract-ocr  # Linux
  ```

## Key Implementation Details

### Column Name Handling
- **Duplicate columns**: Automatically renamed with _1, _2 suffixes (app.py:193-212)
- **Empty columns**: Converted to "Column", "Column_1", etc.
- **Multi-level headers**: Merged with " | " separator via `_merge_multi_headers()`

### Extraction Flow
1. File upload → tempfile creation (app.py:209-211)
2. Extractor instantiation based on method selection
3. Extract returns List[pd.DataFrame] - one per table found
4. Each DataFrame gets duplicate column handling before display
5. Cleanup tempfile after extraction (app.py:220)

### Multi-Level Header Support
- Triggered by "multi" and "header" in custom instructions
- AI Vision uses special prompt for hierarchical tables (ai_vision.py:64-94)
- Returns `multi_headers` array in JSON response
- `_merge_multi_headers()` combines parent-child relationships

### Hybrid Method Cascade
1. Try `_try_digital_extraction()` with pdfplumber (fastest)
2. Fall back to OCR if digital fails or quality low
3. Use AI Vision if OCR confidence < threshold and API key available
4. Track method used in `self.extraction_methods` list

### Error Recovery
- All extractors return empty list on failure (confidence=0.0)
- Invalid JSON parsing attempts regex extraction (ai_vision.py:177-182)
- OCR preprocessing failures handled gracefully
- API errors logged but don't crash app

## Performance Characteristics

| Method | Speed | Cost | Accuracy | Use When |
|--------|-------|------|----------|----------|
| AI Vision | 5-10s/page | API costs | Excellent | Complex/handwritten |
| OCR | <1s/page | Free | Good | Clean printed text |
| Hybrid | Variable | Variable | Best | Unknown content |

## Common Modifications

### Add New Extraction Method
1. Create new class in `extractors/` implementing base interface
2. Add UI options in app.py sidebar section
3. Add instantiation logic in extraction method selection (app.py:170-204)

### Modify Multi-Header Behavior
- Adjust prompt in `ai_vision.py:64-94` for different header structures
- Modify `_merge_multi_headers()` for different separator or logic

### Add Export Format
- Current exports: CSV (individual and combined)
- Add new format in results display loop (app.py:227-276)