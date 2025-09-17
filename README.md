# � YouTube & Audio to Text Converter

A powerful application that converts YouTube videos and uploaded audio files to text documents with ## 🔧 Technical Details

### Processing Pipeline

1. **YouTube URL Validation**: Ensures valid YouTube video URLs
2. **Video Information Extraction**: Gets title, duration, and metadata
3. **Audio Download**: Downloads highest quality audio stream
4. **Audio Chunking**: Splits long audio into 300-second chunks for optimal processing
5. **Speech Recognition**: Transcribes each chunk using Google Speech API
6. **Advanced Text Processing**: 
   - Smart punctuation restoration using rule-based algorithms
   - Semantic paragraph formatting with spaCy NLP models
   - Intelligent sentence structure enhancement
   - Graceful fallback when ML models aren't available
7. **Translation**: Converts English text to Traditional Chinese
8. **File Organization**: Creates structured project folders
9. **Archive Creation**: Generates ZIP files for download

### Enhanced Text Processing Features

- **🧠 Semantic Analysis**: Uses spaCy NLP models for intelligent text segmentation
- **📝 Smart Punctuation**: Context-aware punctuation restoration
- **📄 Paragraph Formatting**: Automatic paragraph breaks at logical points
- **🔄 Graceful Fallbacks**: Rule-based processing when ML models unavailable
- **📊 Text Statistics**: Detailed readability and formatting metrics
- **⚡ Performance Optimized**: Model caching and efficient processing

### Real-time Progress Tracking

- **📊 Granular Updates**: Progress tracking for each processing stage
- **🎯 Accurate Percentages**: Smooth 0-100% progress indication
- **💬 Status Messages**: Detailed information about current operations
- **🔄 Background Processing**: Non-blocking UI with threaded workers
- **⚠️ Error Handling**: Comprehensive error reporting and recoverynscription, advanced text formatting, and Traditional Chinese translation.

## ✨ Features

- 🎯 **YouTube Video Processing**: Download and process any YouTube video
- 🎵 **Audio File Upload**: Upload your own audio files (MP3, WAV, MP4, M4A, FLAC, AAC, OGG, WMA)
- 🔄 **Intelligent Audio Chunking**: Process long files in 300-second chunks for better accuracy
- 🗣️ **Advanced Speech Recognition**: High-quality transcription using Google Speech Recognition API
- 📝 **Smart Text Formatting**: AI-powered text enhancement with semantic paragraph formatting
- 🧠 **Intelligent Text Processing**: spaCy-based semantic analysis with rule-based fallbacks
- 🌏 **Traditional Chinese Translation**: Automatic translation using deep-translator
- 📁 **Organized Output**: Structured project folders with audio files, transcripts, and translations
- 📦 **ZIP Downloads**: Complete project archives for easy sharing
- 📊 **Real-time Progress Tracking**: Smooth progress updates with detailed status messages
- 🗂️ **Cache Management**: Browse and re-download previously processed files
- 🧹 **Smart Cleanup**: Easy management of temporary and cached files
- 📱 **Modern UI**: Clean, responsive Streamlit interface with dual input options

## 🚀 Quick Start

### Web Application

1. **Clone or download the project**
```bash
git clone <repository-url>
cd yt-to-txt
```

2. **Create virtual environment (recommended)**
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Install spaCy language model (for advanced text formatting)**
```bash
python -m spacy download en_core_web_sm
```

5. **Run the application**
```bash
# Using the provided script
chmod +x run.sh
./run.sh

# Or directly with Streamlit
streamlit run app.py
```

6. **Open your browser** and navigate to `http://localhost:8501`

### MCP Server (TODO)

For AI assistants and MCP clients:

1. **Setup the MCP server**
```bash
./setup_mcp.sh
```

2. **Configure your MCP client** (e.g., Claude Desktop):
```json
{
  "mcpServers": {
    "youtube-to-text": {
      "command": "python3",
      "args": ["/path/to/yt-to-txt/mcp_server.py"]
    }
  }
}
```

3. **Use the tools** in your AI assistant:
   - `transcribe_youtube_video`: Basic transcription
   - `transcribe_youtube_organized`: Full project output
   - `list_processed_videos`: View processing history

See [MCP_README.md](MCP_README.md) for detailed MCP server documentation.

## 📖 Usage

### YouTube Videos
1. **Enter YouTube URL**: Paste any YouTube video URL into the input field
2. **Configure options**: Choose translation settings
3. **Click Convert**: Start the conversion process with real-time progress tracking
4. **Download results**: Choose from multiple download formats

### Audio File Upload
1. **Upload Audio File**: Use the file uploader to select your audio file
2. **File Support**: MP3, WAV, MP4, M4A, FLAC, AAC, OGG, WMA formats
3. **Auto-chunking**: Large files are automatically split into 300-second chunks
4. **Process**: Click "Process Audio" to start transcription
5. **Download**: Get organized results with transcripts and translations

### Download Options
- 📄 **English transcript only**
- 🇹🇼 **Traditional Chinese translation only** 
- 📦 **Complete ZIP archive** with all files and organized folder structure
- 🧹 **Clean cache** to remove temporary files when needed

### Cache Management
1. **Browse Cache**: View all previously processed files in the cache section
2. **File Preview**: See file details, processing date, and content statistics
3. **Re-download**: Easily download any cached project without reprocessing
4. **Smart Cleanup**: Remove individual items or clear entire cache

## 🧪 Testing Advanced Features

### Text Formatter Testing
Test the advanced text processing capabilities:

```bash
# Test the semantic text formatter
python test_formatter.py
```

This will demonstrate:
- **Dependency checking** for ML libraries (spaCy, transformers)
- **Before/after text comparison** showing formatting improvements
- **Statistical analysis** of text readability and structure
- **Fallback behavior** when advanced models aren't available

### Expected Output
- ✅ **Intelligent paragraph breaks** at transition words
- ✅ **Enhanced punctuation** with proper comma placement
- ✅ **Semantic analysis** using spaCy NLP models
- ✅ **Readability improvements** with sentence structure optimization
- ✅ **Graceful fallbacks** when ML dependencies are missing

## 🏗️ Project Structure

```
yt-to-txt/
├── app.py                          # Main Streamlit web interface
├── requirements.txt                # Python dependencies
├── run.sh                         # Quick start script
├── test_formatter.py              # Advanced text formatter testing script
├── ADVANCED_TEXT_FORMATTER.md     # Documentation for text formatting library
├── downloads/                     # Output directory for processed files
├── components/                    # Streamlit UI components
│   ├── __init__.py
│   ├── audio_upload.py            # Audio file upload interface
│   ├── cache_manager.py           # Cache management and re-download interface
│   ├── progress.py                # Real-time progress tracking
│   ├── results.py                 # Results display and download
│   ├── session_manager.py         # Session state management
│   ├── sidebar.py                 # Application sidebar
│   ├── video_upload.py            # Video file upload interface
│   ├── workers.py                 # Background processing workers
│   └── youtube_input.py           # YouTube URL input interface
├── use_cases/
│   ├── youtube_to_text_module.py  # YouTube processing module
│   └── audio_upload_processor.py  # Audio upload processing module
└── libs/                          # Organized library modules
    ├── __init__.py
    ├── youtube_downloader.py       # YouTube video downloading
    ├── media_converter.py          # Audio format conversion & chunking
    ├── speech_transcriber.py       # Speech recognition & transcription
    ├── text_processor.py           # Text post-processing & punctuation
    ├── advanced_text_formatter.py  # AI-powered semantic text formatting
    ├── distil_bert_punctuator.py   # BERT-based punctuation restoration
    ├── speech_recognition.py       # Enhanced speech recognition wrapper
    ├── translator.py               # Text translation services
    └── file_manager.py             # File organization & ZIP creation
```

## � Technical Details

### Processing Pipeline

1. **YouTube URL Validation**: Ensures valid YouTube video URLs
2. **Video Information Extraction**: Gets title, duration, and metadata
3. **Audio Download**: Downloads highest quality audio stream
4. **Audio Chunking**: Splits long audio into 300-second chunks for optimal processing
5. **Speech Recognition**: Transcribes each chunk using Google Speech API
6. **Text Post-processing**: Enhances punctuation and formatting
7. **Translation**: Converts English text to Traditional Chinese
8. **File Organization**: Creates structured project folders
9. **Archive Creation**: Generates ZIP files for download

### Output Structure

Each processed video creates a organized project folder:

```
VideoTitle_YYYYMMDD_HHMMSS/
├── audio/
│   ├── original_audio.wav         # Full audio file
│   ├── chunk_001.wav              # Audio chunks
│   ├── chunk_002.wav
│   └── ...
├── transcripts/
│   ├── english_transcript.txt     # English transcription
│   └── chinese_transcript.txt     # Traditional Chinese translation
└── VideoTitle_YYYYMMDD_HHMMSS.zip # Complete archive
```

## 📚 Library Modules

### Core Components

- **🎬 YouTube Downloader**: Robust video/audio downloading with fallback strategies
- **🎵 Media Converter**: Audio optimization and intelligent chunking
- **🗣️ Speech Transcriber**: Multi-chunk transcription with error handling
- **📝 Text Processor**: Enhanced punctuation and formatting with semantic analysis
- **🧠 Advanced Text Formatter**: AI-powered semantic paragraph formatting and readability enhancement
- **� DistilBERT Punctuator**: BERT-based punctuation restoration for natural text flow
- **�🌏 Translator**: Context-aware Traditional Chinese translation
- **📁 File Manager**: Project organization and archive creation

### UI Components

- **📱 Session Manager**: Centralized state management with robust progress tracking
- **⚡ Workers**: Background processing with real-time progress updates
- **📊 Progress Tracker**: Smooth progress visualization with detailed status
- **🗂️ Cache Manager**: Browse and manage previously processed files
- **🎵 Audio Upload**: Drag-and-drop audio file processing
- **🎬 YouTube Input**: Smart YouTube URL validation and processing

### Enhanced Features

- **🔍 Dependency Detection**: Automatic ML library availability checking
- **🛡️ Error Recovery**: Multiple fallback levels for robust processing
- **📈 Performance Monitoring**: Detailed statistics and processing metrics
- **🧹 Smart Cleanup**: Intelligent cache management and file organization

## 🛠️ Dependencies

**Core Libraries:**
- `streamlit` - Web interface framework
- `pytube` - YouTube video downloading
- `yt-dlp` - Fallback YouTube downloader
- `pydub` - Audio processing and manipulation
- `SpeechRecognition` - Speech-to-text conversion
- `deep-translator` - Translation services

**Advanced Text Processing:**
- `spacy` - Natural language processing and semantic analysis
- `transformers` - BERT-based punctuation restoration (optional)
- `torch` - PyTorch backend for transformers (optional)

**Audio Processing:**
- `ffmpeg-python` - Audio format conversion
- `wave` - WAV file handling

**File Handling:**
- `zipfile` - Archive creation
- `tempfile` - Temporary file management
- `pathlib` - Cross-platform file paths

## 🚨 Troubleshooting

### Common Issues

**1. FFmpeg Not Found**
```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt update && sudo apt install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

**2. spaCy Language Model Missing**
```bash
# Install English language model for advanced text formatting
python -m spacy download en_core_web_sm

# Alternative models (larger but more accurate)
python -m spacy download en_core_web_md
python -m spacy download en_core_web_lg
```

**3. Speech Recognition Errors**
- Ensure stable internet connection
- Check if the video has clear audio
- Try shorter video clips for testing

**4. YouTube Download Failures**
- Video might be private or restricted
- Try a different video URL
- Check if yt-dlp needs updating

**5. Translation Issues**
- Verify internet connection
- Check if the text contains special characters
- Try processing shorter text segments

**6. Text Formatting Issues**
- Advanced formatting requires spaCy models (see issue #2)
- The system will fallback to rule-based formatting automatically
- Check the console output for dependency status

### Performance Tips

- **Shorter Videos**: Process videos under 30 minutes for faster results
- **Clear Audio**: Videos with clear speech produce better transcriptions
- **Stable Internet**: Ensure good connectivity for downloads and API calls
- **Local Processing**: Consider using local speech recognition for sensitive content

## 🔒 Privacy & Security

- **No Data Storage**: Processed files are stored locally only
- **Temporary Cleanup**: Automatic cleanup of temporary files
- **API Usage**: Uses Google's public speech recognition API
- **Local Processing**: All file operations happen on your machine

## � Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## � Requirements

### System Requirements
- **OS**: Windows 10+, macOS 10.14+, or Linux
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum (8GB recommended for long videos)
- **Storage**: 1GB free space for temporary files
- **Internet**: Required for YouTube downloads and speech recognition

### Python Packages
See `requirements.txt` for complete list:
```txt
# Core Dependencies
streamlit>=1.28.0
pytube>=15.0.0
yt-dlp>=2023.7.6
pydub>=0.25.1
SpeechRecognition>=3.10.0
deep-translator>=1.11.4
ffmpeg-python>=0.2.0
requests>=2.31.0

# Advanced Text Processing (Optional)
spacy>=3.4.0
transformers>=4.21.0
torch>=1.12.0

# For spaCy language models (run after installing spacy)
# python -m spacy download en_core_web_sm
```

## 🆕 Recent Improvements

### Version 2.0 Features
- **🧠 Advanced Text Formatter Library**: Complete rewrite of text processing with semantic analysis
- **📊 Enhanced Progress Tracking**: Smooth, accurate progress bars with detailed status messages
- **🗂️ Cache Management System**: Browse and re-download previously processed files
- **🔧 Robust Error Handling**: Multiple fallback levels for reliable processing
- **⚡ Performance Optimization**: Model caching and efficient background processing
- **🎯 Smart Dependency Detection**: Automatic detection of available ML libraries

### Text Processing Enhancements
- **Semantic Paragraph Formatting**: Intelligent paragraph breaks using spaCy NLP
- **Context-Aware Punctuation**: Smart punctuation restoration with rule-based fallbacks
- **Readability Optimization**: Enhanced sentence structure and flow
- **Statistical Analysis**: Detailed text metrics and readability scoring
- **Graceful Degradation**: Works with or without advanced ML dependencies

### UI/UX Improvements
- **Real-time Progress**: Smooth progress visualization with background workers
- **Cache Browser**: Easy access to previously processed content
- **Modular Components**: Clean, maintainable Streamlit component architecture
- **Enhanced Error Messages**: Clear, actionable error reporting
- **Performance Monitoring**: Built-in processing statistics and timing

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## � Acknowledgments

- **Streamlit** - For the amazing web framework
- **Google Speech API** - For reliable speech recognition
- **pytube & yt-dlp** - For YouTube video access
- **deep-translator** - For translation capabilities
- **pydub** - For audio processing tools

## 📞 Support

If you encounter any issues or have questions:

1. Check the troubleshooting section above
2. Search existing issues in the repository
3. Create a new issue with detailed information
4. Include error messages and system information

---

**Made with ❤️ for converting YouTube videos to text documents**
