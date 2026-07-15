import os
import re
import csv
import pytesseract
from pdf2image import convert_from_path
from PIL import ImageEnhance

# ==========================
# ตั้งค่า
# ==========================
FOLDER = r"Y:\Scan\1IP-6812"
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\Program Files\poppler-26.02.0\Library\bin"

LOG_FILE = os.path.join(FOLDER, "rename_report.csv")

# ==========================

files = [f for f in os.listdir(FOLDER) if f.lower().endswith(".pdf")]
print(f"พบไฟล์ทั้งหมด {len(files)} ไฟล์ในโฟลเดอร์\n")

# เปิดไฟล์ CSV แบบ 'a' (append) เพื่อเขียนต่อจากของเก่า หรือสร้างใหม่
file_exists = os.path.exists(LOG_FILE)
with open(LOG_FILE, mode='a', newline='', encoding='utf-8-sig') as file:
    writer = csv.writer(file)
    if not file_exists:
        writer.writerow(['ชื่อไฟล์ต้นฉบับ', 'สถานะ', 'ชื่อไฟล์ใหม่', 'ข้อความที่ OCR อ่านได้'])

    for filename in files:
        # --- กองคัดแยกไฟล์ ---
        # ถ้าชื่อไฟล์ขึ้นต้นด้วย 1IP- แล้ว ให้ข้ามไปเลย
        if filename.startswith("1IP-"):
            print(f"--> [ข้าม] ไฟล์ {filename} ถูกเปลี่ยนชื่อไปแล้ว")
            continue
        
        if filename == "rename_report.csv":
            continue

        pdf_path = os.path.join(FOLDER, filename)
        print("=" * 60)
        print(f"กำลังประมวลผลไฟล์ : {filename}")

        try:
            image = convert_from_path(
                pdf_path, dpi=300, first_page=1, last_page=1, poppler_path=POPPLER_PATH
            )[0]

            width, height = image.size
            # โฟกัสเฉพาะมุมขวาบน
            crop = image.crop((int(width * 0.65), int(height * 0.02), width, int(height * 0.18)))

            gray = crop.convert('L')
            enhancer = ImageEnhance.Contrast(gray)
            high_contrast_img = enhancer.enhance(2.5)

            custom_config = r'--oem 3 --psm 6'
            text = pytesseract.image_to_string(high_contrast_img, lang='eng', config=custom_config).strip()

            # หาเฉพาะเลข xxxx-xxx
            match = re.search(r'(\d{4}-\d{3})\b', text)

            if match:
                number_part = match.group(1) 
                new_name = f"1IP-{number_part}.pdf"
                new_path = os.path.join(FOLDER, new_name)
                
                if not os.path.exists(new_path):
                    os.rename(pdf_path, new_path)
                    print(f"--> [สำเร็จ] เปลี่ยนเป็น : {new_name}")
                    writer.writerow([filename, 'สำเร็จ', new_name, text])
                else:
                    print(f"--> [ข้าม] มีไฟล์ {new_name} อยู่แล้ว")
                    writer.writerow([filename, 'ข้าม (มีไฟล์ชื่อนี้อยู่แล้ว)', new_name, text])

            else:
                print("--> [ล้มเหลว] ไม่พบรูปแบบเลข 4หลัก-3หลัก")
                writer.writerow([filename, 'ล้มเหลว (หาไม่เจอ)', '-', text])

        except Exception as e:
            print(f"--> [ERROR] : {e}")
            writer.writerow([filename, 'ERROR', '-', str(e)])

print("\n" + "=" * 60)
print(f"ประมวลผลเสร็จสิ้น! สามารถดูรายงานสรุปได้ที่: {LOG_FILE}")