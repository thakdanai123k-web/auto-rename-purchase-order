import streamlit as st
import os
import re
import pytesseract
from pdf2image import convert_from_path
from PIL import ImageEnhance
from datetime import datetime

# --- Configuration ---
# โค้ดดั้งเดิมที่เข้าถึง Folder ในเครื่อง/Network Drive
TARGET_FOLDER = r"Y:\Scan\1IP-6812"
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\Program Files\poppler-26.02.0\Library\bin"

pytesseract.pytesseract.tesseract_cmd = TESSERACT_PATH

st.set_page_config(page_title="PDF Automation System", layout="centered")

# --- Custom CSS for Styling ---
st.markdown("""
    <style>
    .title-green { color: #2E8B57; text-align: center; font-weight: bold; }
    .stApp { text-align: center; }
    .stButton > button { width: 60%; margin: 0 auto; }
    </style>
""", unsafe_allow_html=True)

# --- UI Layout ---
col1, col2, col3 = st.columns([1, 8, 1])

with col2:
    st.markdown("<h1 class='title-green'>PDF Management and Renaming System</h1>", unsafe_allow_html=True)
    st.markdown("---")
    st.info(f"**Current folder path:** `{TARGET_FOLDER}`")
    
    with st.expander("Check files before processing"):
        if os.path.exists(TARGET_FOLDER):
            files = [f for f in os.listdir(TARGET_FOLDER) if f.lower().endswith(".pdf")]
            st.write(f"Total files pending: **{len(files)} files**")
            if files:
                st.table(files[:5])
        else:
            st.error("Source folder not found.")
            
    if st.button("Start Processing", use_container_width=True):
        if not os.path.exists(TARGET_FOLDER):
            st.error("Unable to access the folder.")
        else:
            files = [f for f in os.listdir(TARGET_FOLDER) if f.lower().endswith(".pdf")]
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i, filename in enumerate(files):
                if filename.startswith("1IP-"): continue
                
                status_text.text(f"Processing: {filename}...")
                
                try:
                    image = convert_from_path(os.path.join(TARGET_FOLDER, filename), dpi=300, 
                                              first_page=1, last_page=1, poppler_path=POPPLER_PATH)[0]
                    crop = image.crop((int(image.width * 0.65), int(image.height * 0.02), image.width, int(image.height * 0.18)))
                    text = pytesseract.image_to_string(ImageEnhance.Contrast(crop.convert('L')).enhance(2.5), 
                                                       lang='eng', config='--oem 3 --psm 6').strip()
                    
                    match = re.search(r'(\d{4}-\d{3})\b', text)
                    if match:
                        new_name = f"1IP-{match.group(1)}.pdf"
                        new_path = os.path.join(TARGET_FOLDER, new_name)
                        
                        if not os.path.exists(new_path):
                            os.rename(os.path.join(TARGET_FOLDER, filename), new_path)
                            st.success(f" Success: {filename} → {new_name}")
                        else:
                            st.warning(f" {new_name} already exists.")
                    else:
                        st.warning(f" Code not found in: {filename}")
                        
                except Exception as e:
                    st.error(f"❌ Error processing {filename}: {e}")
                
                progress_bar.progress((i + 1) / len(files))
                
            status_text.text("Mission Accomplished!")
            st.balloons()