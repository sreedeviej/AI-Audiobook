from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
import os
import shutil
from pdf_reader import read_pdf
from ocr_reader import image_to_text
from tts_engine import normal_tts, story_tts
from story_mode import process_story
from language_detector import detect_language, get_language_name, is_language_supported
from google_ocr import read_scanned_pdf_with_google_ocr

# 🚀 Initialize FastAPI app
app = FastAPI()

# ✅ Enable CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 📁 Create folders if they don't exist
UPLOAD_FOLDER = "uploads"
AUDIO_FOLDER = "audio_output"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(AUDIO_FOLDER, exist_ok=True)

# 🎵 Serve static audio files
app.mount("/audio", StaticFiles(directory=AUDIO_FOLDER), name="audio")


@app.get("/")
async def root():
    """Serve the web frontend"""
    try:
        with open("index.html", "r") as f:
            return HTMLResponse(f.read())
    except FileNotFoundError:
        return {
            "message": "Sheedhu's AI Audiobook API is running!",
            "endpoints": ["/upload/", "/play/{filename}", "/docs"]
        }


@app.post("/upload/")
async def upload_file(file: UploadFile = File(...), mode: str = "normal"):
    """Upload a file and convert to audio"""
    try:
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)

        # Save uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        print(f"File saved: {file_path}")
        print(f"File size: {os.path.getsize(file_path)} bytes")

        # Extract text from file
        text = None
        if file.filename.endswith(".pdf"):
            try:
                text = read_pdf(file_path)
                print(f"PDF extraction - text length: {len(text) if text else 0}")
                
                # If no text extracted, try Google OCR for scanned PDFs
                if not text or len(text.strip()) < 50:
                    print("No text found. Attempting Google OCR for scanned PDFs...")
                    # Detect likely language for OCR
                    ocr_lang = 'mal' if 'mal' in str(file.filename).lower() else 'eng'
                    google_text = read_scanned_pdf_with_google_ocr(file_path, lang=ocr_lang, max_pages=2)
                    if google_text and len(google_text.strip()) > 50:
                        text = google_text
                        print(f"Google OCR extracted - text length: {len(text)}")
            except Exception as pdf_error:
                print(f"PDF reading error: {str(pdf_error)}")
                return {"error": f"PDF reading failed: {str(pdf_error)}", "filename": file.filename}
        elif file.filename.endswith(".txt"):
            # Try multiple encodings for text files
            encodings = ["utf-8", "utf-16", "latin-1", "cp1252", "ascii"]
            for enc in encodings:
                try:
                    with open(file_path, "r", encoding=enc) as f:
                        text = f.read()
                    if text and text.strip():
                        print(f"Text decoded with {enc} - length: {len(text)}")
                        break
                except Exception as e:
                    print(f"Failed {enc}: {str(e)}")
                    continue
            if not text:
                return {"error": "Could not decode text file with any encoding. Try UTF-8 formatted files.", "filename": file.filename}
        else:
            text = image_to_text(file_path)
            print(f"Image OCR - text length: {len(text) if text else 0}")

        # 🔧 Clean text - preserve meaningful spaces
        text = text.strip() if text else ""
        
        # Additional cleaning for newlines and multiple spaces
        if text:
            text = " ".join(text.split())
        
        print(f"After cleaning - text length: {len(text)}")
        
        if not text:
            return {"error": f"No text extracted from file '{file.filename}'. File may be empty, corrupt, or in unsupported format.", "suggestion": "If it's a scanned PDF, try converting it to images (JPG) and uploading those instead. For Malayalam files, ensure they are in text format (TXT), not scanned images."}

        # Detect language
        detected_lang = detect_language(text)
        lang_name = get_language_name(detected_lang)
        
        print(f"Detected language: {detected_lang} ({lang_name})")
        
        # Check if language is supported
        if not is_language_supported(detected_lang):
            return {
                "error": f"Language '{lang_name}' is not supported for audio conversion",
                "detected_language": detected_lang,
                "language_name": lang_name
            }

        if mode == "normal":
            # Determine character limit based on file type (text files can be larger)
            if file.filename.endswith(".txt"):
                char_limit = 3000  # Text files: read more content (faster, no OCR needed)
            else:
                char_limit = 500   # PDFs/images: limited for performance with OCR
            
            text_to_read = text[:char_limit] if len(text) > char_limit else text
            audio_file = normal_tts(text_to_read, lang=detected_lang, output_dir=AUDIO_FOLDER)
            return {
                "mode": "normal",
                "audio_url": f"/audio/{audio_file}",
                "audio_file": audio_file,
                "text": text_to_read[:300],
                "total_chars": len(text),
                "processed_chars": len(text_to_read),
                "detected_language": detected_lang,
                "language_name": lang_name,
                "note": f"Preview of {len(text_to_read)} characters from {len(text)} total"
            }
        else:
            # Story mode: limit based on file type
            if file.filename.endswith(".txt"):
                char_limit = 1500  # Text files: more content for story mode
            else:
                char_limit = 250   # PDFs/images: limited for performance
            
            text_to_process = text[:char_limit] if len(text) > char_limit else text
            processed = process_story(text_to_process)
            
            if not processed:
                return {"error": "Could not process text into sentences. Text too short or invalid."}
            
            audio_files = story_tts(processed, lang=detected_lang, output_dir=AUDIO_FOLDER)
            
            if not audio_files:
                return {"error": "No audio files were generated"}
            
            audio_urls = [f"/audio/{f}" for f in audio_files]
            emotions = [emotion for _, emotion in processed]
            
            return {
                "mode": "story",
                "audio_parts": audio_files,
                "audio_urls": audio_urls,
                "emotions": emotions,
                "sentence_count": len(processed),
                "total_chars": len(text),
                "processed_chars": len(text_to_process),
                "detected_language": detected_lang,
                "language_name": lang_name,
                "note": f"Preview of {len(processed)} sentences from {len(text)} total"
            }

    except Exception as e:
        return {"error": str(e)}


@app.get("/play/{filename}")
async def play_audio(filename: str):
    """Stream audio file"""
    file_path = os.path.join(AUDIO_FOLDER, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="audio/mpeg")
    return {"error": "File not found"}


@app.get("/api/info")
async def api_info():
    """Get API information"""
    return {
        "name": "Sheedhu's AI Audiobook API",
        "version": "1.0",
        "description": "Convert PDFs and images to audio using TTS"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")