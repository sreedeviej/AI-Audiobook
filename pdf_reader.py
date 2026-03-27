import fitz  # PyMuPDF
import io
from PIL import Image
import numpy as np

# Initialize EasyOCR readers once (lazy loading)
_readers = {}

def get_ocr_reader(lang='en'):
    """Get or create EasyOCR reader instance for specified language"""
    global _readers
    if lang not in _readers:
        try:
            import easyocr
            print(f"Initializing EasyOCR reader for {lang}...")
            _readers[lang] = easyocr.Reader([lang], gpu=False)
        except Exception as e:
            print(f"Failed to initialize EasyOCR for {lang}: {str(e)}")
            _readers[lang] = None
    return _readers[lang]

def preprocess_image(img):
    """Enhance image for better OCR"""
    # Convert to numpy array
    img_array = np.array(img)
    
    # Increase contrast using PIL enhancement
    from PIL import ImageEnhance
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(2)
    
    enhancer = ImageEnhance.Sharpness(img)
    img = enhancer.enhance(2)
    
    return img

def read_pdf(file_path, max_pages=2):
    """Read PDF file - supports both text-based and scanned (image) PDFs"""
    text = ""
    try:
        doc = fitz.open(file_path)
    except Exception as e:
        print(f"Failed to open PDF: {str(e)}")
        return ""
    
    # Only read first N pages to avoid slow processing
    pages_to_read = min(max_pages, len(doc))
    
    for page_num in range(pages_to_read):
        try:
            page = doc[page_num]
            
            # First, try to extract text directly
            page_text = page.get_text()
            
            # If no text found, this might be a scanned PDF
            if not page_text or len(page_text.strip()) < 10:
                print(f"Page {page_num + 1}: Scanned PDF detected, attempting OCR...")
                try:
                    # Convert PDF page to image for OCR
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom for better OCR
                    img_data = pix.tobytes("ppm")
                    img = Image.open(io.BytesIO(img_data))
                    
                    # Preprocess image
                    img = preprocess_image(img)
                    
                    # Try English OCR (most reliable)
                    reader = get_ocr_reader('en')
                    if reader is not None:
                        try:
                            results = reader.readtext(img)
                            page_text = "\n".join([result[1] for result in results if result[1].strip()])
                            print(f"Page {page_num + 1}: OCR extracted {len(page_text)} chars")
                        except Exception as ocr_error:
                            print(f"Page {page_num + 1}: OCR failed - {str(ocr_error)}")
                            page_text = ""
                    else:
                        print(f"Page {page_num + 1}: OCR reader not available")
                        
                except Exception as ocr_error:
                    print(f"Page {page_num + 1}: OCR processing failed - {str(ocr_error)}")
                    page_text = ""
            else:
                print(f"Page {page_num + 1}: Direct text extraction found {len(page_text)} chars")
            
            if page_text and len(page_text.strip()) > 0:
                text += page_text + " "
        
        except Exception as page_error:
            print(f"Error processing page {page_num + 1}: {str(page_error)}")
            continue
    
    doc.close()
    return text.strip()
