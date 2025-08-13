# 📊 Table Data Extractor - Complete User Guide

## Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Getting Started](#getting-started)
- [Extraction Methods](#extraction-methods)
- [User Interface Guide](#user-interface-guide)
- [Advanced Features](#advanced-features)
- [Use Cases & Examples](#use-cases--examples)
- [Tips & Best Practices](#tips--best-practices)
- [Troubleshooting](#troubleshooting)
- [Deployment](#deployment)

## Overview

Table Data Extractor is a powerful web application that converts tables from images and PDFs into CSV format. Whether you're dealing with handwritten forms, scanned documents, or digital PDFs, this tool can accurately extract tabular data and make it ready for analysis.

### What It Does

- **Extracts tables** from various document formats (PDF, PNG, JPG, JPEG, TIFF, BMP)
- **Handles multiple tables** per document/page
- **Processes multi-page PDFs** automatically
- **Converts to CSV** for easy import into Excel, Google Sheets, or databases
- **Preserves table structure** including complex multi-level headers
- **Provides confidence scores** for extraction accuracy

### Key Capabilities

- ✅ Handwritten table recognition
- ✅ Multi-level/hierarchical headers
- ✅ Merged cells and spanning headers
- ✅ Poor quality scan enhancement
- ✅ Batch processing of multiple pages
- ✅ Automatic method selection (Hybrid mode)

## Features

### 🎯 Three Extraction Methods

1. **AI Vision** - Powered by Claude 3.5 or GPT-4 Vision
2. **Traditional OCR** - Using Tesseract OCR engine
3. **Hybrid** - Intelligent automatic method selection

### 🔤 Multi-Level Header Support

- Detects headers that span multiple columns
- Handles multiple rows of headers
- Merges hierarchical headers intelligently
- Creates meaningful column names like "Category | Subcategory"

### 📥 Flexible Export Options

- Download individual tables as separate CSV files
- Combine all tables into a single CSV
- Preserve original column structure
- Handle duplicate column names automatically

### 📊 Real-Time Feedback

- Shows extraction method used for each table
- Displays confidence scores
- Provides row and column counts
- Shows processing progress

## Getting Started

### Quick Start (Web Interface)

1. **Open the application** in your browser
2. **Select an extraction method** from the sidebar
3. **Upload your document** (drag & drop or click to browse)
4. **Configure settings** if needed
5. **Click "Extract Tables"** button
6. **Review results** and download CSV files

### System Requirements

- Modern web browser (Chrome, Firefox, Safari, Edge)
- For local installation: Python 3.8+
- For OCR method: Tesseract installed on system
- For AI methods: Valid API key (Claude or OpenAI)

## Extraction Methods

### 🤖 AI Vision (Best for Handwriting)

**When to Use:**
- Handwritten tables or forms
- Complex layouts with irregular structures
- Poor quality scans or photos
- Tables with merged cells
- Multi-level headers

**Configuration:**
1. **AI Provider**: Choose between Claude (Anthropic) or GPT-4 Vision (OpenAI)
2. **API Key**: Enter your provider's API key
3. **Multi-level Headers**: Check if table has hierarchical headers
4. **Header Rows**: Specify number of header rows (2-5)
5. **Custom Instructions**: Add specific guidance for extraction

**Pros:**
- Highest accuracy for difficult documents
- Handles any layout complexity
- Best handwriting recognition
- Understands context and structure

**Cons:**
- Requires API key (paid service)
- Slower processing (5-10 seconds per page)
- Internet connection required

### 🔍 Traditional OCR (Best for Printed)

**When to Use:**
- Clean, printed documents
- Standard table layouts
- High-quality scans
- When offline processing is needed
- Budget-conscious projects

**Configuration:**
1. **Image Preprocessing**: Enable/disable enhancement
2. **Denoise**: Remove image noise
3. **Deskew**: Correct tilted scans
4. **Enhance Contrast**: Improve text clarity

**Pros:**
- Completely free
- Fast processing (<1 second per page)
- Works offline
- No API limits

**Cons:**
- Lower accuracy on handwriting
- Struggles with complex layouts
- Requires good scan quality

### 🎯 Hybrid (Auto-Select Best Method)

**When to Use:**
- Mixed document types
- Unknown document quality
- Large batches with varying formats
- When you want optimal results automatically

**Configuration:**
1. **AI Fallback**: Enable to use AI when OCR fails
2. **API Key**: Provide for AI fallback option
3. **Multi-level Headers**: Check if applicable

**How It Works:**
1. First tries digital PDF extraction (if applicable)
2. Falls back to OCR for scanned content
3. Uses AI Vision when OCR confidence is low
4. Shows which method was used for each table

**Pros:**
- Best overall accuracy
- Automatic optimization
- Cost-effective (uses free methods when possible)
- Handles diverse document types

**Cons:**
- May require API key for best results
- Processing time varies by method

## User Interface Guide

### 📱 Sidebar Controls

#### Method Selection
- Dropdown menu with three extraction methods
- Each method shows best use case in parentheses

#### AI Vision Settings
- **AI Provider**: Claude or GPT-4 Vision selection
- **API Key**: Secure password field for API credentials
- **Table Structure**: Multi-level header configuration
  - Checkbox for multi-level headers
  - Number input for header row count
  - Info box explaining the feature
- **Custom Instructions**: Text area for specific requirements

#### OCR Settings
- **Preprocessing Toggle**: Master on/off switch
- **Enhancement Options**:
  - Denoise: Reduces image noise
  - Deskew: Corrects rotation
  - Enhance Contrast: Improves text visibility

#### Hybrid Settings
- **AI Fallback**: Toggle for using AI when needed
- **API Key**: For fallback scenarios
- **Table Structure**: Same as AI Vision

### 📊 Main Interface

#### Upload Section
- **File Uploader**: Drag & drop or click to browse
- **Supported Formats**: PNG, JPG, JPEG, PDF, TIFF, BMP
- **File Details**: Shows filename, type, and size

#### Extract Button
- Large, prominent button
- Disabled until file is uploaded
- Shows processing status when clicked

#### Progress Indicators
- Progress bar showing extraction stages
- Status text with current operation
- Completion message when finished

#### Results Display
For each extracted table:
- **Table Number**: Sequential identifier
- **Data Preview**: Interactive table view
  - Scrollable
  - Sortable columns
  - Search functionality
- **Metadata Panel**:
  - Extraction method used
  - Row count
  - Column count
  - Confidence score (when available)
- **Download Button**: Individual CSV export

#### Bulk Download
- Appears when multiple tables detected
- Combines all tables into single file
- Preserves table separation with markers

### 📋 Information Panel

Expandable help section with:
- Quick start guide
- Method selection tips
- Multi-level header instructions
- Usage examples

## Advanced Features

### 🔀 Multi-Level Header Processing

**What Are Multi-Level Headers?**
Tables where headers span multiple columns or have parent-child relationships.

**Example:**
```
|     White spindles-cryo      |     Black spindles-control    |
| Tab 1 | Tab 2 | Tab 3 | Link | Tab 1 | Tab 2 | Tab 3 | Nat   |
```

**How It Works:**
1. Enable "Table has multi-level headers" checkbox
2. Specify number of header rows (2 in example above)
3. System detects spanning cells
4. Creates merged column names: "White spindles-cryo | Tab 1"

**Supported Patterns:**
- Merged cells spanning columns
- Hierarchical headers (category/subcategory)
- Mixed single and multi-level headers
- Empty cells in header rows

### 📝 Custom Instructions

Add specific guidance for extraction:
- Column descriptions
- Data type hints
- Special formatting rules
- Domain-specific terminology

**Examples:**
```
"The first column contains patient IDs in format XXX-YYYY"
"Monetary values may use European notation (comma for decimals)"
"Some cells contain chemical formulas with subscripts"
```

### 🔍 Confidence Scoring

- Each extraction includes confidence metric (0-100%)
- Higher scores indicate more reliable extraction
- Useful for quality assurance
- Helps identify tables needing review

### 🔧 Duplicate Column Handling

Automatically renames duplicate columns:
- First occurrence: "Column Name"
- Second occurrence: "Column Name_1"
- Third occurrence: "Column Name_2"
- Empty columns become: "Column", "Column_1", etc.

## Use Cases & Examples

### 📊 Financial Documents

**Invoices & Receipts**
- Method: Hybrid
- Enable: Multi-level headers (if applicable)
- Result: Structured line items with totals

**Bank Statements**
- Method: Traditional OCR (for digital) or AI Vision (for scanned)
- Enable: Custom instructions for date formats
- Result: Transaction data ready for accounting software

### 🏥 Medical Records

**Lab Results**
- Method: AI Vision
- Enable: Multi-level headers for test categories
- Custom: "Preserve units of measurement"
- Result: Structured test data with ranges

**Patient Forms**
- Method: AI Vision (for handwritten)
- Enable: Enhanced preprocessing
- Result: Digitized patient information

### 📚 Academic Data

**Research Tables**
- Method: AI Vision
- Enable: Multi-level headers
- Custom: "Preserve scientific notation"
- Result: Analysis-ready datasets

**Survey Results**
- Method: Hybrid
- Enable: Multi-level headers for question groups
- Result: Structured response data

### 🏢 Business Reports

**Sales Reports**
- Method: Traditional OCR or Hybrid
- Enable: Standard settings
- Result: Sales data for BI tools

**Inventory Lists**
- Method: Depends on format
- Custom: "SKU codes in first column"
- Result: Import-ready inventory data

## Tips & Best Practices

### 📸 Document Preparation

**For Best Results:**
1. **Scan Quality**: Use 300 DPI or higher
2. **Alignment**: Ensure documents are straight
3. **Lighting**: Avoid shadows for photos
4. **Contrast**: Ensure good text/background contrast
5. **Complete Tables**: Include all borders if possible

### 🎯 Method Selection Guide

| Document Type | Recommended Method | Why |
|--------------|-------------------|-----|
| Handwritten forms | AI Vision | Best handwriting recognition |
| Digital PDFs | Hybrid | Tries digital extraction first |
| Clean printouts | Traditional OCR | Fast and free |
| Mixed quality batch | Hybrid | Adapts to each page |
| Complex headers | AI Vision | Understands structure |
| Historical documents | AI Vision | Handles degradation |

### ⚡ Performance Optimization

**Speed Tips:**
- Use Traditional OCR for clean documents
- Process similar documents in batches
- Enable preprocessing only when needed
- Use Hybrid for mixed batches

**Accuracy Tips:**
- Provide custom instructions for complex tables
- Enable multi-level headers when applicable
- Use AI Vision for critical data
- Review confidence scores

### 💰 Cost Management

**API Usage:**
- Traditional OCR is always free
- Hybrid minimizes API calls
- Batch similar documents together
- Use custom instructions to reduce retries

## Troubleshooting

### Common Issues & Solutions

#### "No tables detected"
- **Cause**: Poor image quality or unusual layout
- **Solution**: 
  - Try AI Vision method
  - Enable image preprocessing
  - Add custom instructions
  - Ensure table has visible borders

#### "Duplicate column names error"
- **Cause**: Multiple columns with same header
- **Solution**: 
  - Already handled automatically in latest version
  - Columns renamed with _1, _2 suffixes

#### "API key invalid"
- **Cause**: Incorrect or expired API key
- **Solution**:
  - Verify key from provider dashboard
  - Check for extra spaces
  - Ensure correct provider selected

#### "OCR not working"
- **Cause**: Tesseract not installed
- **Solution**:
  ```bash
  # macOS
  brew install tesseract
  
  # Ubuntu/Debian
  sudo apt-get install tesseract-ocr
  
  # Windows
  Download from GitHub: UB-Mannheim/tesseract
  ```

#### "Extraction timeout"
- **Cause**: Large file or slow connection
- **Solution**:
  - Split large PDFs into smaller chunks
  - Use Traditional OCR for faster processing
  - Check internet connection for AI methods

#### "Poor extraction quality"
- **Cause**: Various factors
- **Solutions**:
  - Enable preprocessing for OCR
  - Switch to AI Vision method
  - Provide custom instructions
  - Improve scan quality

### Error Messages

| Error | Meaning | Action |
|-------|---------|--------|
| "File too large" | Exceeds size limit | Split file or compress |
| "Unsupported format" | Wrong file type | Convert to supported format |
| "Connection failed" | API unreachable | Check internet/firewall |
| "Rate limit exceeded" | Too many API calls | Wait or upgrade plan |
| "Invalid JSON response" | API parsing error | Retry or contact support |

## Deployment

### 🚀 Streamlit Cloud Deployment

**Prerequisites:**
- GitHub account
- Streamlit Cloud account (free tier available)
- Repository with the application

**Steps:**

1. **Prepare Repository**
   ```
   read-table-millie/
   ├── app.py
   ├── requirements.txt
   ├── extractors/
   ├── README.md
   ├── USER_GUIDE.md
   └── .gitignore
   ```

2. **Create .gitignore**
   ```
   venv/
   *.pyc
   __pycache__/
   .env
   .DS_Store
   ```

3. **Configure Secrets** (in Streamlit Cloud):
   ```toml
   # .streamlit/secrets.toml (local)
   # or Streamlit Cloud dashboard
   ANTHROPIC_API_KEY = "sk-ant-..."
   OPENAI_API_KEY = "sk-..."
   AI_PROVIDER = "claude"
   ```

4. **Deploy on Streamlit Cloud**:
   - Go to share.streamlit.io
   - Click "New app"
   - Connect GitHub repository
   - Select branch and main file (app.py)
   - Add secrets in Advanced settings
   - Click "Deploy"

5. **Custom Domain** (optional):
   - Available with Streamlit Cloud paid plans
   - Configure in app settings

### 🐳 Docker Deployment

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### 🖥️ Local Installation

**Requirements:**
- Python 3.8 or higher
- pip package manager
- Tesseract (for OCR)

**Installation Steps:**

1. **Clone Repository**
   ```bash
   git clone https://github.com/yourusername/read-table-millie.git
   cd read-table-millie
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install Tesseract**
   ```bash
   # macOS
   brew install tesseract
   
   # Ubuntu/Debian
   sudo apt-get install tesseract-ocr
   
   # Windows
   # Download installer from GitHub
   ```

5. **Configure Environment**
   ```bash
   # Create .env file
   echo "ANTHROPIC_API_KEY=your_key_here" >> .env
   echo "OPENAI_API_KEY=your_key_here" >> .env
   ```

6. **Run Application**
   ```bash
   streamlit run app.py
   ```

### 🔒 Security Considerations

**API Keys:**
- Never commit API keys to repository
- Use environment variables or secrets management
- Rotate keys regularly
- Set usage limits on provider dashboard

**File Uploads:**
- Consider file size limits
- Scan for malicious content if public-facing
- Clear temporary files after processing
- Implement user authentication if needed

**Data Privacy:**
- Process sensitive data locally (use OCR method)
- Review API provider's data policies
- Implement data retention policies
- Consider GDPR/HIPAA compliance if applicable

## Support & Resources

### 📚 Additional Resources

- **Streamlit Documentation**: docs.streamlit.io
- **Tesseract OCR**: github.com/tesseract-ocr
- **Claude API**: anthropic.com/api
- **OpenAI API**: platform.openai.com

### 🐛 Reporting Issues

When reporting issues, please include:
1. Extraction method used
2. Error message (if any)
3. Document type (PDF/image)
4. Table complexity (simple/multi-header)
5. Screenshot of the issue

### 📧 Contact

- **GitHub Issues**: github.com/yourusername/read-table-millie/issues
- **Email**: your-email@example.com

## License

MIT License - See LICENSE file for details

---

*Last Updated: January 2025*
*Version: 1.0.0*