import streamlit as st
import pandas as pd
from PIL import Image
import io
import os
from pathlib import Path
import tempfile
from typing import List, Dict, Any, Optional
import json
import base64

from extractors.ai_vision import AIVisionExtractor
from extractors.ocr_traditional import TraditionalOCRExtractor
from extractors.hybrid import HybridExtractor

st.set_page_config(
    page_title="Table Extractor - Millie",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📊 Table Data Extractor")
st.markdown("Extract tables from images and PDFs to CSV format")

with st.sidebar:
    st.header("⚙️ Settings")
    
    extraction_method = st.selectbox(
        "Extraction Method",
        [
            "AI Vision (Best for handwriting)",
            "Traditional OCR (Best for printed)",
            "Hybrid (Auto-select best method)"
        ],
        help="Choose the extraction method based on your document type"
    )
    
    st.divider()
    
    if extraction_method == "AI Vision (Best for handwriting)":
        st.subheader("AI Settings")
        ai_provider = st.selectbox(
            "AI Provider",
            ["Claude (Anthropic)", "GPT-4 Vision (OpenAI)"]
        )
        
        api_key = st.text_input(
            f"{'Anthropic' if 'Claude' in ai_provider else 'OpenAI'} API Key",
            type="password",
            help="Your API key for the selected provider"
        )
        
        # Multi-level header support
        st.divider()
        st.subheader("🔤 Table Structure")
        
        has_multi_headers = st.checkbox(
            "Table has multi-level headers",
            value=False,
            help="Check this if your table has headers that span multiple columns or multiple rows of headers"
        )
        
        if has_multi_headers:
            num_header_rows = st.number_input(
                "Number of header rows",
                min_value=2,
                max_value=5,
                value=2,
                help="How many rows make up the table headers"
            )
            
            st.info("💡 The AI will detect spanning cells and merge headers like 'Category | Subcategory'")
        
        custom_prompt = st.text_area(
            "Custom Instructions (Optional)",
            placeholder="e.g., The first column contains product codes, the second column has quantities...",
            help="Add specific instructions about your table structure"
        )
        
        # Add multi-header info to custom prompt if checked
        if has_multi_headers:
            multi_header_text = f"\nThis table has multi-level headers with {num_header_rows} header rows. Headers may span multiple columns."
            if custom_prompt:
                custom_prompt = custom_prompt + multi_header_text
            else:
                custom_prompt = multi_header_text
    
    elif extraction_method == "Traditional OCR (Best for printed)":
        st.subheader("OCR Settings")
        
        preprocess = st.checkbox("Apply image preprocessing", value=True)
        if preprocess:
            denoise = st.checkbox("Denoise image", value=True)
            deskew = st.checkbox("Deskew image", value=True)
            enhance_contrast = st.checkbox("Enhance contrast", value=True)
    
    else:  # Hybrid
        st.subheader("Hybrid Settings")
        st.info("Automatically selects the best method for each page")
        fallback_to_ai = st.checkbox(
            "Use AI for difficult pages",
            value=True,
            help="Falls back to AI Vision when OCR confidence is low"
        )
        if fallback_to_ai:
            api_key = st.text_input(
                "API Key (for fallback)",
                type="password",
                help="Claude or OpenAI API key for difficult pages"
            )
        
        # Multi-level header support for Hybrid
        st.divider()
        st.subheader("🔤 Table Structure")
        
        has_multi_headers = st.checkbox(
            "Table has multi-level headers",
            value=False,
            help="Check this if your table has headers that span multiple columns or multiple rows of headers",
            key="hybrid_multi_headers"
        )
        
        if has_multi_headers:
            st.info("💡 When AI Vision is used, it will detect and merge multi-level headers")
            custom_prompt = "This table has multi-level headers with headers that may span multiple columns."
        else:
            custom_prompt = None

st.divider()

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📤 Upload Document")
    
    uploaded_file = st.file_uploader(
        "Choose an image or PDF file",
        type=['png', 'jpg', 'jpeg', 'pdf', 'tiff', 'bmp'],
        help="Upload a document containing tables"
    )
    
    if uploaded_file:
        file_details = {
            "Filename": uploaded_file.name,
            "FileType": uploaded_file.type,
            "FileSize": f"{uploaded_file.size / 1024:.2f} KB"
        }
        st.json(file_details)
        
        if uploaded_file.type == "application/pdf":
            st.info("📄 PDF detected - will process all pages")
        else:
            st.success("🖼️ Image file ready for processing")

with col2:
    st.subheader("👁️ Preview")
    
    if uploaded_file:
        if uploaded_file.type == "application/pdf":
            st.warning("PDF preview will be shown after processing")
        else:
            image = Image.open(uploaded_file)
            st.image(image, caption="Uploaded Image", use_container_width=True)

if uploaded_file and st.button("🚀 Extract Tables", type="primary", use_container_width=True):
    
    with st.spinner("Processing document..."):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            extractor = None
            
            if extraction_method == "AI Vision (Best for handwriting)":
                if not api_key:
                    st.error("Please provide an API key in the sidebar")
                    st.stop()
                
                status_text.text("Initializing AI Vision extractor...")
                progress_bar.progress(20)
                
                provider = "claude" if "Claude" in ai_provider else "gpt4"
                extractor = AIVisionExtractor(api_key=api_key, provider=provider)
                
            elif extraction_method == "Traditional OCR (Best for printed)":
                status_text.text("Initializing OCR extractor...")
                progress_bar.progress(20)
                
                preprocess_options = {
                    "denoise": denoise if 'denoise' in locals() else True,
                    "deskew": deskew if 'deskew' in locals() else True,
                    "enhance_contrast": enhance_contrast if 'enhance_contrast' in locals() else True
                }
                extractor = TraditionalOCRExtractor(preprocess=preprocess_options if 'preprocess' in locals() and preprocess else None)
                
            else:  # Hybrid
                status_text.text("Initializing hybrid extractor...")
                progress_bar.progress(20)
                
                extractor = HybridExtractor(
                    api_key=api_key if 'api_key' in locals() else None,
                    use_ai_fallback=fallback_to_ai if 'fallback_to_ai' in locals() else True
                )
            
            status_text.text("Extracting tables from document...")
            progress_bar.progress(50)
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_path = tmp_file.name
            
            results = extractor.extract(
                tmp_path,
                custom_instructions=custom_prompt if 'custom_prompt' in locals() and custom_prompt else None
            )
            
            progress_bar.progress(80)
            
            os.unlink(tmp_path)
            
            progress_bar.progress(100)
            status_text.text("✅ Extraction complete!")
            
            st.success(f"Found {len(results)} table(s) in the document")
            
            for idx, table_data in enumerate(results):
                st.divider()
                st.subheader(f"Table {idx + 1}")
                
                col_a, col_b = st.columns([3, 1])
                
                with col_a:
                    if isinstance(table_data, pd.DataFrame):
                        df = table_data
                    else:
                        df = pd.DataFrame(table_data)
                    
                    # Fix duplicate column names
                    columns = list(df.columns)
                    new_columns = []
                    col_counts = {}
                    
                    for col in columns:
                        # Handle empty column names
                        if pd.isna(col) or col == '' or col is None:
                            col = 'Column'
                        
                        # Make column name unique if duplicate
                        col_str = str(col)
                        if col_str in col_counts:
                            col_counts[col_str] += 1
                            new_columns.append(f"{col_str}_{col_counts[col_str]}")
                        else:
                            col_counts[col_str] = 0
                            new_columns.append(col_str)
                    
                    df.columns = new_columns
                    
                    st.dataframe(df, use_container_width=True)
                    
                    csv = df.to_csv(index=False)
                    st.download_button(
                        label=f"💾 Download Table {idx + 1} as CSV",
                        data=csv,
                        file_name=f"table_{idx + 1}_{Path(uploaded_file.name).stem}.csv",
                        mime="text/csv"
                    )
                
                with col_b:
                    # Show extraction method used
                    if extraction_method.startswith("Hybrid") and hasattr(extractor, 'get_extraction_method'):
                        specific_method = extractor.get_extraction_method(idx)
                        if specific_method:
                            st.info(f"**Method:** Hybrid→{specific_method}")
                        else:
                            st.info(f"**Method:** Hybrid")
                    else:
                        method_name = extraction_method.split(" (")[0]
                        st.info(f"**Method:** {method_name}")
                    
                    st.metric("Rows", len(df))
                    st.metric("Columns", len(df.columns))
                    
                    if hasattr(extractor, 'get_confidence'):
                        confidence = extractor.get_confidence(idx)
                        if confidence:
                            st.metric("Confidence", f"{confidence:.1%}")
            
            if len(results) > 1:
                st.divider()
                st.subheader("📦 Download All Tables")
                
                all_tables_csv = ""
                for idx, table_data in enumerate(results):
                    if isinstance(table_data, pd.DataFrame):
                        df = table_data
                    else:
                        df = pd.DataFrame(table_data)
                    
                    # Fix duplicate column names (same logic as above)
                    columns = list(df.columns)
                    new_columns = []
                    col_counts = {}
                    
                    for col in columns:
                        if pd.isna(col) or col == '' or col is None:
                            col = 'Column'
                        col_str = str(col)
                        if col_str in col_counts:
                            col_counts[col_str] += 1
                            new_columns.append(f"{col_str}_{col_counts[col_str]}")
                        else:
                            col_counts[col_str] = 0
                            new_columns.append(col_str)
                    
                    df.columns = new_columns
                    
                    all_tables_csv += f"=== Table {idx + 1} ===\n"
                    all_tables_csv += df.to_csv(index=False)
                    all_tables_csv += "\n\n"
                
                st.download_button(
                    label="💾 Download All Tables (Combined CSV)",
                    data=all_tables_csv,
                    file_name=f"all_tables_{Path(uploaded_file.name).stem}.csv",
                    mime="text/csv",
                    type="primary",
                    use_container_width=True
                )
                
        except Exception as e:
            st.error(f"Error during extraction: {str(e)}")
            st.exception(e)

with st.expander("ℹ️ How to use"):
    st.markdown("""
    ### Quick Start:
    1. **Choose extraction method** in the sidebar based on your document type
    2. **Upload your document** (image or PDF)
    3. **Configure settings** if needed (API keys for AI methods)
    4. **Click Extract Tables** to process
    5. **Download results** as CSV files
    
    ### Method Guide:
    - **AI Vision**: Best for handwritten tables, complex layouts, or poor quality scans
    - **Traditional OCR**: Fast and free for clean, printed documents
    - **Hybrid**: Automatically chooses the best method per page
    
    ### 🆕 Multi-Level Headers:
    For tables with headers that span multiple columns or multiple header rows:
    1. Check **"Table has multi-level headers"** in the sidebar
    2. Specify the number of header rows (if using AI Vision)
    3. The system will merge headers like: "Category | Subcategory"
    
    **Example:** A table with "White spindles-cryo" spanning 3 columns above "Tab 1", "Tab 2", "Tab 3" 
    will create columns named: "White spindles-cryo | Tab 1", etc.
    
    ### Tips:
    - For handwritten data, use AI Vision with Claude or GPT-4
    - For printed invoices/forms, Traditional OCR works well
    - Hybrid mode balances accuracy and cost
    - Add custom instructions for better results with specific table structures
    """)

with st.expander("🔧 Troubleshooting"):
    st.markdown("""
    ### Common Issues:
    
    **No tables detected:**
    - Try a different extraction method
    - Ensure the image is clear and well-lit
    - For AI methods, add custom instructions describing the table
    
    **Poor accuracy:**
    - Use AI Vision for handwritten content
    - Enable preprocessing for Traditional OCR
    - Ensure good image quality (300+ DPI recommended)
    
    **API errors:**
    - Check your API key is valid
    - Ensure you have credits/quota remaining
    - Try the other AI provider if one fails
    """)