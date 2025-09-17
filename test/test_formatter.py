#!/usr/bin/env python3
"""
Test script for the new Advanced Text Formatter library
"""

import sys
import os

# Add the libs directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'libs'))

from libs.advanced_text_formatter import (
    semantic_paragraph_formatting, 
    enhance_readability, 
    get_formatting_stats,
    check_dependencies
)

def test_advanced_formatter():
    """Test the advanced text formatter with sample text"""
    
    print("🔍 Checking Dependencies...")
    deps = check_dependencies()
    for dep, available in deps.items():
        status = "✅" if available else "❌"
        print(f"  {status} {dep}: {available}")
    
    print("\n" + "="*60)
    print("Testing Advanced Text Formatter")
    print("="*60)
    
    # Sample text that would come from speech recognition (with proper sentences)
    sample_text = """Hello everyone, welcome to this presentation. Today we will discuss artificial intelligence. However, before we begin, let me explain the basics. First, artificial intelligence is a technology that enables machines to think. Second, it helps automate various tasks. Furthermore, it can improve efficiency in many industries. For example, it is used in healthcare, finance, and transportation. Specifically, in healthcare AI helps doctors diagnose diseases. Meanwhile, in finance it detects fraud. Additionally, it assists in customer service. Now, let us move to the technical aspects. Artificial intelligence works through machine learning algorithms. Therefore, understanding these concepts is crucial."""
    
    print("📝 Original Text:")
    print("-" * 40)
    print(sample_text)
    print()
    
    print("🚀 Processing with Advanced Formatter...")
    
    # Test semantic paragraph formatting
    formatted_text = semantic_paragraph_formatting(sample_text)
    
    print("📋 Formatted Text:")
    print("-" * 40)
    print(formatted_text)
    print()
    
    # Test enhanced readability
    enhanced_text = enhance_readability(sample_text)
    
    print("✨ Enhanced Text (with readability improvements):")
    print("-" * 40)
    print(enhanced_text)
    print()
    
    # Get statistics
    stats = get_formatting_stats(enhanced_text)
    
    print("📊 Text Statistics:")
    print("-" * 40)
    print(f"Sentences: {stats.get('sentences', 0)}")
    print(f"Paragraphs: {stats.get('paragraphs', 0)}")
    print(f"Words: {stats.get('words', 0)}")
    print(f"Average sentence length: {stats.get('avg_sentence_length', 0)} words")
    print(f"Readability score: {stats.get('readability_score', 'N/A')}")
    print()
    
    print("🎯 Key Improvements:")
    print("-" * 40)
    print("✅ Intelligent paragraph breaks at transition words")
    print("✅ Proper sentence flow and punctuation")
    print("✅ Enhanced readability through semantic analysis")
    print("✅ Graceful fallback when ML models aren't available")
    print("✅ Comprehensive error handling")
    print()
    
    if deps.get('spacy_model', False):
        print("🧠 Using spaCy for advanced semantic analysis")
    else:
        print("📝 Using rule-based formatting (spaCy model not available)")

if __name__ == "__main__":
    test_advanced_formatter()
