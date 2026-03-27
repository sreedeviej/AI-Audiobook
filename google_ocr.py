"""
Google OCR module using ocr.space API (free, supports 50+ languages including Malayalam)
"""
import requests
import io
import fitz  # PyMuPDF
from PIL import Image

OCR_SPACE_API_URL = "https://api.ocr.space/parse/image"
FREE_API_KEY = "K87898142372222"  # Free tier API key for ocr.space

def extract_text_from_image(image_obj, lang='mal'):
    """
    Extract text from image using OCR.space API (free Google OCR)
    Supports Malayalam and 50+ other languages
    """
    try:
        # Convert image to bytes
        img_bytes = io.BytesIO()
        image_obj.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        # Call OCR.space API
        payload = {
            'apikey': FREE_API_KEY,
            'language': lang,  # 'mal' for Malayalam, 'eng' for English
        }
        
        print(f"Calling OCR.space API with language={lang}...")
        r = requests.post(
            OCR_SPACE_API_URL,
            files={'filename': img_bytes},
            data=payload,
            timeout=60
        )
        
        result = r.json()
        
        if result.get('IsErroredOnProcessing'):
            print(f"OCR Error: {result.get('ErrorMessage', 'Unknown error')}")
            return ""
        
        text = result.get('ParsedText', '')
        print(f"OCR.space extracted {len(text)} characters")
        return text.strip()
        
    except requests.exceptions.ConnectionError:
        print("OCR.space API connection failed. Check internet connection.")
        return ""
    except Exception as e:
        print(f"OCR API error: {str(e)}")
        return ""

def read_scanned_pdf_with_google_ocr(file_path, lang='mal', max_pages=2):
    """
    Read scanned PDF using Google OCR API (ocr.space)
    Automatically detects and extracts text while preserving formatting
    """
    try:
        print(f"Converting PDF to images and applying Google OCR...")
        
        # Open PDF with PyMuPDF
        doc = fitz.open(file_path)
        pages_to_read = min(max_pages, len(doc))
        
        all_text = ""
        for page_num in range(pages_to_read):
            try:
                print(f"OCR processing page {page_num + 1}/{pages_to_read}...")
                page = doc[page_num]
                
                # Render page to image
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better OCR
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                
                # Extract text using OCR.space
                text = extract_text_from_image(img, lang=lang)
                if text:
                    all_text += text + "\n"
            
            except Exception as page_error:
                print(f"Error processing page {page_num + 1}: {str(page_error)}")
                continue
        
        doc.close()
        return all_text.strip()
        
    except Exception as e:
        print(f"Error reading PDF with Google OCR: {str(e)}")
        return ""

