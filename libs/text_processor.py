"""
Text Processing Module
Handles text post-processing, punctuation restoration, and formatting
"""

import re
from .advanced_text_formatter import semantic_paragraph_formatting, enhance_readability, get_formatting_stats

def post_process_text_with_punctuator(text, progress_callback=None):
    """
    Post-process text using enhanced rule-based punctuation restoration
    """
    if not text or not text.strip():
        return text, "No text to process"
    
    try:
        if progress_callback:
            progress_callback(95, "Starting enhanced text post-processing...")
        
        # Clean up the input text first
        processed_text = ' '.join(text.split())  # Remove excessive spaces and newlines
        processed_text = processed_text.lower()  # Convert to lowercase for processing
        
        if progress_callback:
            progress_callback(95.2, "Applying intelligent punctuation rules...")
        
        # More careful punctuation restoration
        processed_text = _add_sentence_breaks(processed_text)
        processed_text = _add_question_marks(processed_text)
        processed_text = _fix_common_speech_patterns(processed_text)
        
        if progress_callback:
            progress_callback(95.5, "Processing sentence structure...")
        
        # Apply additional processing steps
        processed_text = _apply_number_list_formatting(processed_text)
        processed_text = _clean_excessive_punctuation(processed_text)
        final_text = _format_sentences(processed_text)
        final_text = _apply_final_cleanup(final_text)
        final_text = semantic_paragraph_formatting(final_text, progress_callback)

        if progress_callback:
            progress_callback(95.8, "Enhanced text processing complete!")
        
        return final_text, None
        
    except Exception as e:
        print(f"Warning: Enhanced text processing failed - {str(e)}")
        # Fallback to basic processing if enhanced processing fails
        try:
            return post_process_text_basic(text, progress_callback)
        except:
            # Return original text if all processing fails
            return text, f"Post-processing error: {str(e)}"

def _add_sentence_breaks(text):
    """Add sentence breaks at appropriate locations"""
    # Pattern for sentence starters that should have a period before them
    sentence_break_patterns = [
        # Transition words
        r'(\w)\s+(however|therefore|furthermore|moreover|additionally|consequently|thus|hence)\s+',
        r'(\w)\s+(first|second|third|finally|lastly|in conclusion|to summarize)\s+',
        r'(\w)\s+(for example|for instance|such as|including|namely)\s+',
        r'(\w)\s+(in fact|indeed|actually|specifically|particularly|especially)\s+',
        r'(\w)\s+(meanwhile|afterwards|subsequently|previously|earlier)\s+',
        r'(\w)\s+(on the other hand|in contrast|conversely|alternatively)\s+',
        r'(\w)\s+(as a result|because of this|due to this|this means)\s+',
        # Common speech patterns
        r'(\w)\s+(let me|let us|we should|you should|one should)\s+',
        r'(\w)\s+(this is|that is|these are|those are)\s+',
        r'(\w)\s+(what we|what you|what they|what this)\s+',
        r'(\w)\s+(the main|the key|the important|the critical)\s+',
        # Common pause indicators
        r'(\w)\s+(but|well|now|so)\s+(?=(?:that|the|this|we|you|they|it|everyone|everything|someone|something))',
        r'(\w)\s+(and then|after that|next|later)\s+',
        r'(\w)\s+(heck|wow|oh|ah|yeah|yes|no)\s+',
    ]
    
    for pattern in sentence_break_patterns:
        text = re.sub(pattern, r'\1. \2 ', text, flags=re.IGNORECASE)
    
    return text


def _add_question_marks(text):
    """Add question marks to questions"""
    # Simple question patterns - be very conservative
    question_patterns = [
        r'(\bwhat\s+(?:is|are|was|were|do|does|did)\s+[^.?]*?)(\s+(?:so|well|now|then|and|but))',
        r'(\bwhy\s+(?:is|are|was|were|do|does|did)\s+[^.?]*?)(\s+(?:so|well|now|then|and|but))',
        r'(\bhow\s+(?:is|are|was|were|do|does|did)\s+[^.?]*?)(\s+(?:so|well|now|then|and|but))',
        r'(\b(?:is|are|was|were)\s+(?:this|that|it|he|she|they)\s+[^.?]*?)(\s+(?:so|well|now|then|and|but))',
    ]
    
    for pattern in question_patterns:
        text = re.sub(pattern, r'\1?\2', text, flags=re.IGNORECASE)
    
    return text


def _fix_common_speech_patterns(text):
    """Fix common speech recognition errors and patterns"""
    # Fix common speech-to-text artifacts - these happen when words get concatenated
    fixes = {
        # Common concatenated words from speech recognition
        r'\bisthen\b': 'is then',
        r'\bdothe\b': 'do the', 
        r'\bdothen\b': 'do then',
        r'\bisten\b': 'is ten',
        r'\bwereand\b': 'were and',
        r'\btheythe\b': 'they the',
        r'\bwethe\b': 'we the',
        r'\byouthe\b': 'you the',
        r'\bisthe\b': 'is the',
        r'\bdoand\b': 'do and',
        r'\bwasthe\b': 'was the',
        r'\bhadthe\b': 'had the',
        r'\bwillthe\b': 'will the',
        r'\bcanthe\b': 'can the',
        r'\bmaythe\b': 'may the',
        r'\bmustthe\b': 'must the',
        # Question word concatenations
        r'\bwhatthe\b': 'what the',
        r'\bwhythe\b': 'why the',
        r'\bhowthe\b': 'how the',
        r'\bwhenthe\b': 'when the',
        r'\bwherethe\b': 'where the',
        r'\bwhothe\b': 'who the',
        r'\bwhichthe\b': 'which the',
    }
    
    for pattern, replacement in fixes.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    
    return text


def post_process_text_basic(text, progress_callback=None):
    """
    Basic post-processing as fallback if enhanced processing fails
    """
    if not text or not text.strip():
        return text, "No text to process"
    
    try:
        if progress_callback:
            progress_callback(95.5, "Applying basic text post-processing...")
        
        # Clean up the input text first
        processed_text = ' '.join(text.split())  # Remove excessive spaces and newlines
        
        # Add periods after common sentence endings if missing
        sentence_endings = [
            r'\b(however|therefore|furthermore|moreover|additionally|consequently|thus|hence)\s+',
            r'\b(first|second|third|finally|lastly|in conclusion)\s+',
            r'\b(for example|for instance|such as|including)\s+',
            r'\b(in fact|indeed|actually|specifically|particularly)\s+',
        ]
        
        # Insert periods before these patterns if they don't already have punctuation
        for pattern in sentence_endings:
            processed_text = re.sub(
                r'([a-zA-Z0-9])\s+(' + pattern.replace(r'\b', '').replace(r'\s+', '') + r')',
                r'\1. \2',
                processed_text,
                flags=re.IGNORECASE
            )
        
        # Apply basic formatting
        processed_text = _clean_excessive_punctuation(processed_text)
        final_text = _format_sentences(processed_text)
        final_text = _apply_final_cleanup(final_text)
        
        if progress_callback:
            progress_callback(95.8, "Basic text processing complete!")
        
        return final_text, None
        
    except Exception as e:
        return text, f"Basic post-processing error: {str(e)}"


def _apply_number_list_formatting(text):
    """Apply formatting for number-based lists"""
    return re.sub(
        r'([a-zA-Z0-9])\s+(first|second|third|fourth|fifth|next|finally)\s+',
        r'\1. \2 ',
        text,
        flags=re.IGNORECASE
    )


def _clean_excessive_punctuation(text):
    """Clean up excessive punctuation marks"""
    text = re.sub(r'\.+', '.', text)  # Multiple periods to single
    text = re.sub(r'\?\+', '?', text)  # Multiple question marks
    text = re.sub(r'\s*\.\s*\.', '.', text)  # Fix double periods
    return text


def _format_sentences(text):
    """Format sentences with proper capitalization and spacing"""
    # Split by periods and process each sentence
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    cleaned_sentences = []
    for sentence in sentences:
        sentence = sentence.strip()
        if sentence:
            # Capitalize first letter of each sentence
            sentence = sentence[0].upper() + sentence[1:] if len(sentence) > 1 else sentence.upper()
            
            # Fix common capitalization issues
            sentence = re.sub(r'\b(i)\b', 'I', sentence)  # Capitalize 'i'
            sentence = re.sub(r'\b(i\'m|i\'ll|i\'ve|i\'d|i\'re)\b', lambda m: m.group(0).capitalize(), sentence, flags=re.IGNORECASE)
            
            # Clean up spacing around punctuation
            sentence = re.sub(r'\s+([,.!?;:])', r'\1', sentence)
            sentence = re.sub(r'([,.!?;:])([a-zA-Z])', r'\1 \2', sentence)
            
            # Fix common contractions
            sentence = _fix_common_contractions(sentence)
            
            cleaned_sentences.append(sentence)
    
    return ' '.join(cleaned_sentences)


def _fix_common_contractions(text):
    """Fix common contractions that might be broken by speech recognition"""
    contractions = {
        r'\bdont\b': "don't",
        r'\bcant\b': "can't", 
        r'\bwont\b': "won't",
        r'\bisnt\b': "isn't",
        r'\barent\b': "aren't",
        r'\bwasnt\b': "wasn't",
        r'\bwerent\b': "weren't",
        r'\bhasnt\b': "hasn't",
        r'\bhavent\b': "haven't",
        r'\bdidnt\b': "didn't",
        r'\bdoesnt\b': "doesn't"
    }
    
    for pattern, replacement in contractions.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    
    return text


def _apply_final_cleanup(text):
    """Apply final cleanup and formatting"""
    # Remove multiple spaces
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    # Ensure the text ends with proper punctuation
    if text and not text.endswith(('.', '!', '?')):
        text += '.'
    
    return text


def clean_text_for_translation(text):
    """
    Clean and prepare text for translation
    """
    if not text:
        return text
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Fix common issues that might affect translation
    text = re.sub(r'\s+([,.!?;:])', r'\1', text)  # Remove spaces before punctuation
    text = re.sub(r'([,.!?;:])([a-zA-Z])', r'\1 \2', text)  # Add space after punctuation
    
    return text.strip()


def format_text_for_display(text, max_line_length=80):
    """
    Format text for better display with line breaks
    """
    if not text:
        return text
    
    words = text.split()
    lines = []
    current_line = []
    current_length = 0
    
    for word in words:
        if current_length + len(word) + 1 <= max_line_length:
            current_line.append(word)
            current_length += len(word) + 1
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
            current_length = len(word)
    
    if current_line:
        lines.append(' '.join(current_line))
    
    return '\n'.join(lines)


def enhance_text_formatting(text, progress_callback=None):
    """
    Apply advanced text formatting using the new text formatter library
    
    Args:
        text: Input text to format
        progress_callback: Optional progress callback
        
    Returns:
        Enhanced and formatted text
    """
    return enhance_readability(text, progress_callback)


def get_text_stats(text):
    """
    Get detailed statistics about the text formatting
    
    Args:
        text: Input text
        
    Returns:
        Dictionary with text statistics and dependency information
    """
    return get_formatting_stats(text)
