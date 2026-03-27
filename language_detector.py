from langdetect import detect, DetectorFactory
import logging

# Set seed for consistent detection
DetectorFactory.seed = 0

# Suppress logging from langdetect
logging.getLogger("langdetect").setLevel(logging.CRITICAL)

# Map language codes to full names
LANGUAGE_NAMES = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "pt": "Portuguese",
    "ru": "Russian",
    "ja": "Japanese",
    "ko": "Korean",
    "zh-cn": "Chinese (Simplified)",
    "zh-tw": "Chinese (Traditional)",
    "ar": "Arabic",
    "hi": "Hindi",
    "ml": "Malayalam",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "gu": "Gujarati",
    "mr": "Marathi",
    "pa": "Punjabi",
    "ur": "Urdu",
    "tr": "Turkish",
    "pl": "Polish",
    "nl": "Dutch",
    "sv": "Swedish",
    "fi": "Finnish",
    "da": "Danish",
    "no": "Norwegian",
}

def detect_language(text):
    """Detect language of the text"""
    if not text or len(text.strip()) < 3:
        return "en"  # Default to English
    
    try:
        lang_code = detect(text)
        # Handle Chinese variants
        if lang_code == "zh-cn" or lang_code == "zh-tw":
            return lang_code
        # gTTS uses simpler codes, so just get the first part
        return lang_code if "-" not in lang_code else lang_code.split("-")[0]
    except Exception as e:
        print(f"Language detection error: {e}")
        return "en"  # Default to English on error

def get_language_name(lang_code):
    """Get full language name from code"""
    return LANGUAGE_NAMES.get(lang_code, "Unknown")

# Supported languages for gTTS
SUPPORTED_LANGUAGES = {
    "af", "ar", "hy", "bg", "ca", "zh-cn", "zh-tw", "cs", 
    "cy", "da", "nl", "en", "fi", "fr", "de", "el", "gu", "hi", 
    "hu", "is", "id", "it", "ja", "kn", "ko", "la", "lv", "lt", 
    "mk", "ml", "mr", "ne", "no", "pa", "pl", "pt", "ro", "ru", 
    "sr", "sk", "sl", "es", "sw", "sv", "ta", "te", "th", "tr", 
    "uk", "ur", "vi"
}

def is_language_supported(lang_code):
    """Check if language is supported by gTTS"""
    return lang_code in SUPPORTED_LANGUAGES
