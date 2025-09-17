"""
Translation Module
Handles text translation using deep-translator library
"""

from deep_translator import GoogleTranslator


def translate_to_traditional_chinese(text, progress_callback=None, chunk_size=5000):
    """
    Translate English text to Traditional Chinese using deep-translator
    chunk_size: Maximum characters per translation request (Google Translate has limits)
    """
    if not text or not text.strip():
        return None, "No text to translate"
    
    try:
        if progress_callback:
            progress_callback(96, "Translating to Traditional Chinese...")
        
        # Initialize translator for Traditional Chinese
        translator = GoogleTranslator(source='en', target='zh-TW')
        
        # Split text into chunks if it's too long
        text_chunks = _split_text_into_chunks(text, chunk_size)
        
        # Translate each chunk
        translated_chunks = []
        total_chunks = len(text_chunks)
        
        for i, chunk in enumerate(text_chunks):
            try:
                if progress_callback:
                    translation_progress = 96 + (3 * (i / total_chunks))
                    progress_callback(translation_progress, f"Translating chunk {i+1}/{total_chunks}...")
                
                translated_chunk = translator.translate(chunk)
                if translated_chunk:
                    translated_chunks.append(translated_chunk)
                
            except Exception as e:
                print(f"Warning: Failed to translate chunk {i+1}: {str(e)}")
                # Continue with other chunks
                continue
        
        if not translated_chunks:
            return None, "Failed to translate any part of the text"
        
        # Combine all translated chunks
        full_translation = " ".join(translated_chunks)
        
        if progress_callback:
            progress_callback(99, "Translation complete!")
        
        return full_translation, None
        
    except Exception as e:
        return None, f"Translation error: {str(e)}"


def translate_text(text, source_lang='en', target_lang='zh-TW', chunk_size=5000):
    """
    Generic translation function for any language pair
    """
    if not text or not text.strip():
        return None, "No text to translate"
    
    try:
        translator = GoogleTranslator(source=source_lang, target=target_lang)
        
        # Split into chunks if necessary
        text_chunks = _split_text_into_chunks(text, chunk_size)
        
        translated_chunks = []
        for chunk in text_chunks:
            try:
                translated_chunk = translator.translate(chunk)
                if translated_chunk:
                    translated_chunks.append(translated_chunk)
            except Exception as e:
                print(f"Warning: Translation chunk failed: {str(e)}")
                continue
        
        if not translated_chunks:
            return None, "Translation failed for all chunks"
        
        return " ".join(translated_chunks), None
        
    except Exception as e:
        return None, f"Translation error: {str(e)}"


def _split_text_into_chunks(text, chunk_size):
    """
    Split text into chunks while preserving sentence boundaries
    """
    text_chunks = []
    
    if len(text) > chunk_size:
        # Split by sentences to maintain context
        sentences = text.split('. ')
        current_chunk = ""
        
        for sentence in sentences:
            # If adding this sentence would exceed chunk size, save current chunk
            if len(current_chunk) + len(sentence) + 2 > chunk_size and current_chunk:
                text_chunks.append(current_chunk.strip())
                current_chunk = sentence + ". "
            else:
                current_chunk += sentence + ". "
        
        # Add the last chunk
        if current_chunk.strip():
            text_chunks.append(current_chunk.strip())
    else:
        text_chunks = [text]
    
    return text_chunks


def get_supported_languages():
    """
    Get list of supported language codes for translation
    """
    # Common language codes supported by Google Translate
    return {
        'en': 'English',
        'zh-TW': 'Traditional Chinese',
        'zh-CN': 'Simplified Chinese',
        'ja': 'Japanese',
        'ko': 'Korean',
        'es': 'Spanish',
        'fr': 'French',
        'de': 'German',
        'it': 'Italian',
        'pt': 'Portuguese',
        'ru': 'Russian',
        'ar': 'Arabic',
        'hi': 'Hindi',
        'th': 'Thai',
        'vi': 'Vietnamese'
    }


def detect_language(text):
    """
    Detect the language of the input text
    """
    try:
        from deep_translator import GoogleTranslator
        detected = GoogleTranslator().detect(text)
        return detected, None
    except Exception as e:
        return None, f"Language detection error: {str(e)}"


def translate_batch(texts, source_lang='en', target_lang='zh-TW'):
    """
    Translate multiple texts in batch
    """
    results = []
    translator = GoogleTranslator(source=source_lang, target=target_lang)
    
    for i, text in enumerate(texts):
        try:
            if text and text.strip():
                translated = translator.translate(text)
                results.append({
                    'index': i,
                    'original': text,
                    'translated': translated,
                    'success': True
                })
            else:
                results.append({
                    'index': i,
                    'original': text,
                    'translated': '',
                    'success': False,
                    'error': 'Empty text'
                })
        except Exception as e:
            results.append({
                'index': i,
                'original': text,
                'translated': '',
                'success': False,
                'error': str(e)
            })
    
    return results
