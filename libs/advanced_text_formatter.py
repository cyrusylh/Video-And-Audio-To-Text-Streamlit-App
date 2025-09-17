"""
Advanced Text Formatter Library
Handles sophisticated text formatting, paragraph segmentation, and semantic analysis
"""

import re
import logging
from typing import Optional, List, Dict, Any

# Global variables for caching loaded models
_spacy_nlp = None
_transformers_available = False
_transformers_model = None

def check_dependencies() -> Dict[str, bool]:
    """Check which dependencies are available for text processing"""
    dependencies = {
        'spacy': False,
        'spacy_model': False,
        'transformers': False,
        'torch': False
    }
    
    # Check spaCy
    try:
        import spacy
        dependencies['spacy'] = True
        
        # Check if English model is available
        try:
            nlp = spacy.load("en_core_web_sm")
            dependencies['spacy_model'] = True
        except OSError:
            try:
                nlp = spacy.load("en_core_web_md")
                dependencies['spacy_model'] = True
            except OSError:
                try:
                    nlp = spacy.load("en_core_web_lg")
                    dependencies['spacy_model'] = True
                except OSError:
                    pass
    except ImportError:
        pass
    
    # Check transformers
    try:
        import transformers
        dependencies['transformers'] = True
    except ImportError:
        pass
    
    # Check torch
    try:
        import torch
        dependencies['torch'] = True
    except ImportError:
        pass
    
    return dependencies

def _load_spacy_model():
    """Load and cache spaCy model"""
    global _spacy_nlp
    
    if _spacy_nlp is not None:
        return _spacy_nlp
    
    try:
        import spacy
        
        # Try different model sizes
        models_to_try = ["en_core_web_sm", "en_core_web_md", "en_core_web_lg"]
        
        for model_name in models_to_try:
            try:
                _spacy_nlp = spacy.load(model_name)
                logging.info(f"Loaded spaCy model: {model_name}")
                return _spacy_nlp
            except OSError:
                continue
        
        raise Exception("No spaCy English models found")
        
    except Exception as e:
        logging.warning(f"Failed to load spaCy model: {e}")
        return None

def semantic_paragraph_formatting(text: str, progress_callback=None) -> str:
    """
    Advanced paragraph formatting using semantic analysis
    
    Args:
        text: Input text to format
        progress_callback: Optional callback for progress updates
        
    Returns:
        Formatted text with semantic paragraph breaks
    """
    if not text or not text.strip():
        return text
    
    if progress_callback:
        progress_callback(96, "Starting semantic paragraph formatting...")
    
    # Try advanced formatting first
    try:
        formatted_text = _semantic_paragraph_spacy(text)
        if formatted_text:
            if progress_callback:
                progress_callback(97, "Semantic paragraph formatting complete!")
            return formatted_text
    except Exception as e:
        logging.warning(f"spaCy formatting failed: {e}")
    
    # Fallback to rule-based formatting
    if progress_callback:
        progress_callback(96.5, "Using rule-based paragraph formatting...")
    
    formatted_text = _semantic_paragraph_fallback(text)
    
    if progress_callback:
        progress_callback(97, "Rule-based paragraph formatting complete!")
    
    return formatted_text

def _semantic_paragraph_spacy(text: str) -> Optional[str]:
    """
    Use spaCy for semantic paragraph formatting
    
    Args:
        text: Input text
        
    Returns:
        Formatted text or None if spaCy fails
    """
    nlp = _load_spacy_model()
    if nlp is None:
        return None
    
    try:
        # Process text with spaCy
        doc = nlp(text)
        
        sentences = []
        current_paragraph = []
        
        for sent in doc.sents:
            sentence_text = sent.text.strip()
            if not sentence_text:
                continue
            
            # Check if this sentence should start a new paragraph
            should_break = _should_create_paragraph_break(sentence_text, current_paragraph)
            
            if should_break and current_paragraph:
                # Join current paragraph and add to sentences
                sentences.append(' '.join(current_paragraph))
                current_paragraph = [sentence_text]
            else:
                current_paragraph.append(sentence_text)
        
        # Add remaining paragraph
        if current_paragraph:
            sentences.append(' '.join(current_paragraph))
        
        # Join paragraphs with double newlines
        return '\n\n'.join(sentences)
        
    except Exception as e:
        logging.error(f"spaCy semantic formatting error: {e}")
        return None

def _should_create_paragraph_break(sentence: str, current_paragraph: List[str]) -> bool:
    """
    Determine if a sentence should start a new paragraph
    
    Args:
        sentence: Current sentence
        current_paragraph: List of sentences in current paragraph
        
    Returns:
        True if should break paragraph
    """
    if not current_paragraph:
        return False
    
    # Transition words that often start new paragraphs
    paragraph_starters = [
        'however', 'furthermore', 'moreover', 'additionally', 'consequently',
        'therefore', 'thus', 'hence', 'meanwhile', 'on the other hand',
        'in contrast', 'conversely', 'alternatively', 'for example',
        'for instance', 'specifically', 'particularly', 'in fact',
        'indeed', 'first', 'second', 'third', 'finally', 'lastly',
        'in conclusion', 'to summarize', 'as a result', 'because of this'
    ]
    
    sentence_lower = sentence.lower().strip()
    
    # Check if sentence starts with transition words
    for starter in paragraph_starters:
        if sentence_lower.startswith(starter):
            return True
    
    # Check paragraph length (break after 3-5 sentences)
    if len(current_paragraph) >= 4:
        return True
    
    # Check if previous sentence ended with strong punctuation
    if current_paragraph:
        last_sentence = current_paragraph[-1].strip()
        if last_sentence.endswith(('.', '!', '?')) and len(current_paragraph) >= 2:
            # Additional checks for natural breaks
            if any(word in sentence_lower for word in ['now', 'next', 'then', 'after']):
                return True
    
    return False

def _semantic_paragraph_fallback(text: str) -> str:
    """
    Rule-based paragraph formatting fallback
    
    Args:
        text: Input text
        
    Returns:
        Formatted text with paragraph breaks
    """
    if not text or not text.strip():
        return text
    
    # Split into sentences using basic punctuation
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    
    if len(sentences) <= 1:
        return text
    
    paragraphs = []
    current_paragraph = []
    
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        
        # Rules for paragraph breaks
        should_break = False
        
        # Check for transition words at start of sentence
        transition_patterns = [
            r'^(however|furthermore|moreover|additionally|consequently)',
            r'^(therefore|thus|hence|meanwhile|on the other hand)',
            r'^(in contrast|conversely|alternatively|for example)',
            r'^(for instance|specifically|particularly|in fact)',
            r'^(indeed|first|second|third|finally|lastly)',
            r'^(in conclusion|to summarize|as a result)'
        ]
        
        for pattern in transition_patterns:
            if re.match(pattern, sentence.lower()):
                should_break = True
                break
        
        # Check paragraph length
        if len(current_paragraph) >= 4:
            should_break = True
        
        # Topic shift indicators
        topic_shift_patterns = [
            r'^(now|next|then|after that|later)',
            r'^(another|other|different)',
            r'^(but|yet|still|although)'
        ]
        
        if len(current_paragraph) >= 2:
            for pattern in topic_shift_patterns:
                if re.match(pattern, sentence.lower()):
                    should_break = True
                    break
        
        if should_break and current_paragraph:
            paragraphs.append(' '.join(current_paragraph))
            current_paragraph = [sentence]
        else:
            current_paragraph.append(sentence)
    
    # Add remaining paragraph
    if current_paragraph:
        paragraphs.append(' '.join(current_paragraph))
    
    return '\n\n'.join(paragraphs)

def enhance_readability(text: str, progress_callback=None) -> str:
    """
    Enhance text readability with advanced formatting
    
    Args:
        text: Input text
        progress_callback: Optional progress callback
        
    Returns:
        Enhanced text with better readability
    """
    if not text or not text.strip():
        return text
    
    if progress_callback:
        progress_callback(95.5, "Enhancing text readability...")
    
    # Apply multiple enhancement steps
    enhanced_text = text
    
    # Fix spacing issues
    enhanced_text = _fix_spacing_issues(enhanced_text)
    
    # Improve sentence flow
    enhanced_text = _improve_sentence_flow(enhanced_text)
    
    # Apply semantic paragraph formatting
    enhanced_text = semantic_paragraph_formatting(enhanced_text, progress_callback)
    
    # Final cleanup
    enhanced_text = _final_readability_cleanup(enhanced_text)
    
    if progress_callback:
        progress_callback(98, "Text readability enhancement complete!")
    
    return enhanced_text

def _fix_spacing_issues(text: str) -> str:
    """Fix common spacing and formatting issues"""
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Fix spacing around punctuation
    text = re.sub(r'\s+([,.!?;:])', r'\1', text)
    text = re.sub(r'([,.!?;:])([a-zA-Z])', r'\1 \2', text)
    
    # Fix quotes and parentheses
    text = re.sub(r'\s+(["\')])', r'\1', text)
    text = re.sub(r'(["\(])\s+', r'\1', text)
    
    return text.strip()

def _improve_sentence_flow(text: str) -> str:
    """Improve sentence flow and transitions"""
    # Add appropriate pauses after transition words
    transition_words = [
        'however', 'furthermore', 'moreover', 'additionally',
        'therefore', 'consequently', 'thus', 'hence',
        'meanwhile', 'nevertheless', 'nonetheless'
    ]
    
    for word in transition_words:
        # Ensure comma after transition word if not present
        pattern = rf'\b{word}\s+(?!,)([a-z])'
        replacement = rf'{word}, \1'
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    
    return text

def _final_readability_cleanup(text: str) -> str:
    """Final cleanup for readability"""
    # Ensure proper paragraph spacing
    text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
    
    # Remove trailing whitespace from lines
    lines = text.split('\n')
    cleaned_lines = [line.rstrip() for line in lines]
    
    return '\n'.join(cleaned_lines).strip()

def get_formatting_stats(text: str) -> Dict[str, Any]:
    """
    Get statistics about text formatting
    
    Args:
        text: Input text
        
    Returns:
        Dictionary with formatting statistics
    """
    if not text:
        return {}
    
    # Count basic elements
    sentence_count = len(re.findall(r'[.!?]+', text))
    paragraph_count = len([p for p in text.split('\n\n') if p.strip()])
    word_count = len(text.split())
    
    # Average sentence length
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences) if sentences else 0
    
    # Check dependency availability
    deps = check_dependencies()
    
    return {
        'sentences': sentence_count,
        'paragraphs': paragraph_count,
        'words': word_count,
        'avg_sentence_length': round(avg_sentence_length, 1),
        'dependencies_available': deps,
        'readability_score': _calculate_simple_readability(text)
    }

def _calculate_simple_readability(text: str) -> str:
    """Calculate a simple readability assessment"""
    if not text:
        return "N/A"
    
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if not sentences:
        return "N/A"
    
    # Simple metrics
    avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
    
    if avg_sentence_length < 10:
        return "Very Easy"
    elif avg_sentence_length < 15:
        return "Easy"
    elif avg_sentence_length < 20:
        return "Moderate"
    elif avg_sentence_length < 25:
        return "Difficult"
    else:
        return "Very Difficult"
