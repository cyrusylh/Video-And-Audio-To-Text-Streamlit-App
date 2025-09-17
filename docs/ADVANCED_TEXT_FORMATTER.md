# Advanced Text Formatter Library

## Overview

The `advanced_text_formatter.py` library replaces the simple `_semantic_paragraph_spacy` function with a comprehensive text formatting solution that provides:

## Key Features

### 🧠 Intelligent Semantic Analysis
- **spaCy Integration**: Uses spaCy NLP models for advanced sentence detection and semantic analysis
- **Graceful Fallback**: Automatically falls back to rule-based processing when ML models aren't available
- **Model Caching**: Loads and caches spaCy models for efficient processing

### 📝 Advanced Paragraph Formatting
- **Semantic Breaks**: Creates logical paragraph breaks based on content flow
- **Transition Detection**: Recognizes transition words that indicate new topics or ideas
- **Sentence Flow**: Maintains natural reading flow with appropriate paragraph lengths

### ✨ Enhanced Readability
- **Punctuation Enhancement**: Adds proper commas after transition words
- **Spacing Fixes**: Corrects spacing issues around punctuation and quotes
- **Sentence Structure**: Improves overall sentence flow and coherence

### 🛡️ Robust Error Handling
- **Dependency Checking**: Automatically detects available ML libraries
- **Fallback Mechanisms**: Multiple levels of fallback for different scenarios
- **Error Recovery**: Graceful handling of processing failures

## Functions

### Core Functions
- `semantic_paragraph_formatting()` - Main paragraph formatting with semantic analysis
- `enhance_readability()` - Comprehensive text enhancement
- `check_dependencies()` - Check available ML dependencies

### Utility Functions
- `get_formatting_stats()` - Get detailed text statistics
- `_semantic_paragraph_spacy()` - spaCy-based semantic processing
- `_semantic_paragraph_fallback()` - Rule-based fallback processing

## Integration

### In text_processor.py
```python
from .advanced_text_formatter import semantic_paragraph_formatting, enhance_readability, get_formatting_stats

# Replace the old _semantic_paragraph_spacy call
final_text = semantic_paragraph_formatting(final_text, progress_callback)

# New functions available
enhanced_text = enhance_text_formatting(text, progress_callback)
stats = get_text_stats(text)
```

## Benefits Over Previous Implementation

### Before
```python
def _semantic_paragraph_spacy(text):
    # Load spaCy English model (make sure you have downloaded it)
    nlp = spacy.load("en_core_web_sm")  # ❌ Loads model every time
    doc = nlp(text)                      # ❌ No error handling
    # Split into sentences and join with newlines
    article = "\n".join(sent.text.strip() for sent in doc.sents)  # ❌ Basic processing
    return article
```

### After
```python
# ✅ Model caching, error handling, advanced processing
formatted_text = semantic_paragraph_formatting(text, progress_callback)
```

## Key Improvements

1. **Performance**: Model caching prevents repeated loading
2. **Reliability**: Comprehensive error handling and fallbacks
3. **Flexibility**: Works with or without ML dependencies
4. **Intelligence**: Advanced semantic analysis for better paragraph breaks
5. **Maintainability**: Modular design with clear separation of concerns
6. **Monitoring**: Progress callbacks and detailed statistics
7. **Debugging**: Extensive logging and dependency reporting

## Dependencies

### Required
- Python 3.7+
- `re` (built-in)
- `logging` (built-in)

### Optional (for enhanced features)
- `spacy` - For advanced semantic analysis
- `en_core_web_sm` - English language model for spaCy
- `transformers` - For future ML enhancements
- `torch` - Backend for transformers

## Usage Examples

### Basic Usage
```python
from libs.advanced_text_formatter import semantic_paragraph_formatting

# Format text with semantic paragraph breaks
formatted_text = semantic_paragraph_formatting(raw_text)
```

### With Progress Callback
```python
def progress_callback(percent, message):
    print(f"{percent}% - {message}")

formatted_text = semantic_paragraph_formatting(raw_text, progress_callback)
```

### Get Text Statistics
```python
from libs.advanced_text_formatter import get_formatting_stats

stats = get_formatting_stats(text)
print(f"Readability: {stats['readability_score']}")
print(f"Paragraphs: {stats['paragraphs']}")
```

### Check Dependencies
```python
from libs.advanced_text_formatter import check_dependencies

deps = check_dependencies()
if deps['spacy_model']:
    print("Advanced semantic analysis available")
else:
    print("Using rule-based formatting")
```

## Testing

Run the test script to see the formatter in action:
```bash
python test_formatter.py
```

This will demonstrate:
- Dependency checking
- Before/after text comparison
- Statistical analysis
- Performance with/without ML models

## Future Enhancements

- Integration with punctuation restoration models
- Custom paragraph break rules
- Multi-language support
- Advanced readability scoring
- Integration with transformer models for context-aware formatting
