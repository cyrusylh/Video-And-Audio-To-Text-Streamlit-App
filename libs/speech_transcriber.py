"""
Speech Recognition Module
Handles audio transcription using Google Speech Recognition API
"""

import speech_recognition as sr


def transcribe_single_audio(wav_file, chunk_index=None, progress_callback=None):
    """
    Transcribe a single audio file using Google Speech Recognition
    """
    recognizer = sr.Recognizer()
    
    try:
        with sr.AudioFile(wav_file) as source:
            # Adjust for ambient noise
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.record(source)
        
        # Try recognition
        try:
            text = recognizer.recognize_google(audio)
            return text, None
        except sr.RequestError as e:
            return None, f"Could not request results from Google Speech Recognition service; {e}"
        except sr.UnknownValueError:
            return None, "Sorry, I could not understand the audio in this segment."
        
    except Exception as e:
        return None, f"Transcription error: {str(e)}"


def transcribe_audio_chunks(wav_files, progress_callback=None):
    """
    Transcribe multiple audio files and combine the results
    """
    transcriptions = []
    total_chunks = len(wav_files)
    
    if progress_callback:
        progress_callback(70, f"Transcribing {total_chunks} audio chunks...")
    
    for i, wav_file in enumerate(wav_files):
        # Update progress - map chunk processing to 70-95% range
        chunk_progress = 70 + (25 * (i / total_chunks))
        if progress_callback:
            progress_callback(chunk_progress, f"Processing chunk {i+1}/{total_chunks}...")
        
        # Transcribe this chunk
        chunk_text, error = transcribe_single_audio(wav_file, i, progress_callback)
        
        if error:
            # Log the error but continue with other chunks
            print(f"Warning: Chunk {i+1} failed - {error}")
        elif chunk_text and chunk_text.strip():
            transcriptions.append(chunk_text.strip())
    
    if progress_callback:
        progress_callback(95, "Combining all transcriptions...")
    
    # Combine all transcriptions
    if not transcriptions:
        return None, "No understandable speech found in any audio segment."
    
    # Join with periods for better readability
    full_transcription = ". ".join(transcriptions)
    
    # Clean up the text a bit
    full_transcription = full_transcription.replace(".. ", ". ")
    full_transcription = full_transcription.replace("..", ".")
    
    return full_transcription, None


def configure_recognizer(energy_threshold=300, dynamic_energy=True, pause_threshold=0.8):
    """
    Configure speech recognition settings for optimal performance
    """
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = energy_threshold
    recognizer.dynamic_energy_threshold = dynamic_energy
    recognizer.pause_threshold = pause_threshold
    return recognizer


def transcribe_with_alternative_apis(wav_file, apis=['google', 'sphinx']):
    """
    Try multiple speech recognition APIs as fallbacks
    """
    recognizer = sr.Recognizer()
    
    try:
        with sr.AudioFile(wav_file) as source:
            recognizer.adjust_for_ambient_noise(source)
            audio = recognizer.record(source)
        
        # Try each API in order
        for api in apis:
            try:
                if api == 'google':
                    return recognizer.recognize_google(audio), None
                elif api == 'sphinx':
                    return recognizer.recognize_sphinx(audio), None
                # Add more APIs here as needed
                
            except Exception as e:
                print(f"API {api} failed: {str(e)}")
                continue
        
        return None, "All speech recognition APIs failed"
        
    except Exception as e:
        return None, f"Audio processing error: {str(e)}"
