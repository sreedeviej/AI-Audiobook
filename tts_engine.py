import os
from gtts import gTTS

def normal_tts(text, lang="en", output_dir="audio_output"):
    """Convert text to audio in specified language - optimized for speed"""
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")
    
    os.makedirs(output_dir, exist_ok=True)
    filename = "output.mp3"
    file_path = os.path.join(output_dir, filename)
    
    try:
        # Direct conversion for speed (no chunking)
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(file_path)
        return filename
    except Exception as e:
        raise Exception(f"TTS Error: {str(e)}")


def story_tts(processed_data, lang="en", output_dir="audio_output"):
    """Convert processed data (sentences with emotions) to audio in specified language"""
    if not processed_data:
        raise ValueError("No data to process")
    
    os.makedirs(output_dir, exist_ok=True)
    files = []

    for i, item in enumerate(processed_data):
        try:
            sentence, emotion = item
            if not sentence or not sentence.strip():
                continue
            
            filename = f"part_{i}.mp3"
            file_path = os.path.join(output_dir, filename)

            tts = gTTS(text=sentence, lang=lang, slow=False)
            tts.save(file_path)

            files.append(filename)
        except Exception as e:
            print(f"Error processing sentence {i}: {str(e)}")
            continue

    if not files:
        raise Exception("No audio files were generated")
    
    return files