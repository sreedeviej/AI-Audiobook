from textblob import TextBlob
from nltk.tokenize import sent_tokenize
import nltk

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

def detect_emotion(sentence):
    """Detect emotion from a sentence using sentiment analysis"""
    if not sentence or not sentence.strip():
        return "neutral"
    
    analysis = TextBlob(sentence)
    polarity = analysis.sentiment.polarity

    if polarity > 0.1:
        return "happy"
    elif polarity < -0.1:
        return "sad"
    else:
        return "neutral"

def process_story(text):
    """Process text into sentences with emotions (optimized)"""
    if not text or not text.strip():
        return []
    
    # Tokenize into sentences
    sentences = sent_tokenize(text)
    
    # Filter out very short sentences
    sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 5]
    
    # Take first 3 sentences max for speed
    sentences = sentences[:3]
    
    result = []
    for sentence in sentences:
        emotion = detect_emotion(sentence)
        result.append((sentence, emotion))

    return result