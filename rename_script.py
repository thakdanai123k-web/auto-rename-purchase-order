import os
import pytesseract
from pdf2image import convert_from_path
import re

folder_path = r"Y:\Scan\1IP-6812"

def process_files():
    for filename in os.listdir(folder_path):
        if filename.endswith(".pdf"):
            # [แก้จุดนี้] ถ้ามีชื่อไฟล์ขึ้นต้นด้วย '1IP-' ให้ข้ามไฟล์นั้นไปทันที
            if filename.startswith("1IP-"):
                continue
            
            print(f"กำลังประมวลผล: {filename}")
            file_path = os.path.join(folder_path, filename)
            
            try:
                images = convert_from_path(file_path, first_page=1, last_page=1)
                image = images[0]
                
                # ทำ OCR (ปรับค่าตามเดิม)
                text = pytesseract.image_to_string(image.crop((int(image.width * 0.65), int(image.height * 0.02), image.width, int(image.height * 0.18))), config='--psm 6').strip()
                
                match = re.search(r'(\d{4}-\d{3})', text)
                if match:
                    new_name = f"1IP-{match.group(1)}.pdf"
                    new_path = os.path.join(folder_path, new_name)
                    os.rename(file_path, new_path)
                    print(f"สำเร็จ: {filename} -> {new_name}")
            except Exception as e:
                print(f"เกิดข้อผิดพลาดกับไฟล์ {filename}: {e}")

if __name__ == "__main__":
    process_files()