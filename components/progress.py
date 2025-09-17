"""
Progress Component
Handles progress display and status updates during processing
"""

import streamlit as st
import time
import queue


def render_progress_section():
    """Render the progress tracking section"""
    if getattr(st.session_state, 'processing', False):
        st.subheader("⏳ Processing Status")
        
        # Check for updates first
        _check_processing_results()
        
        # Get progress values with defaults
        progress_value = getattr(st.session_state, 'progress', 0.0)
        progress_text = getattr(st.session_state, 'progress_text', "Initializing...")
        
        # Ensure progress is within bounds
        progress_value = max(0.0, min(1.0, progress_value))
        
        # Progress bar
        progress_bar = st.progress(progress_value)
        status_text = st.empty()
        
        # Current status
        status_text.text(f"{progress_text} ({progress_value*100:.1f}%)")
        
        # Debug info (temporary)
        if hasattr(st.session_state, 'result_queue'):
            queue_size = st.session_state.result_queue.qsize()
            st.text(f"Debug: Queue size: {queue_size}, Progress: {progress_value*100:.1f}%")
        
        # Processing details
        _render_processing_details()
        
        # Also check if processing should be stopped due to timeout or completion
        _check_processing_timeout()
        
        # Force refresh if still processing and progress hasn't updated in a while
        if hasattr(st.session_state, 'last_progress_time'):
            import time
            if time.time() - st.session_state.last_progress_time > 2:  # 2 seconds without update
                st.rerun()
        
        # Set last seen time
        import time
        st.session_state.last_progress_time = time.time()


def _render_processing_details():
    """Render detailed processing information"""
    if hasattr(st.session_state, 'current_source'):
        source_type = st.session_state.current_source
        
        if source_type == 'youtube':
            _render_youtube_processing_details()
        elif source_type == 'audio':
            _render_audio_processing_details()
        elif source_type == 'video':
            _render_video_processing_details()


def _render_youtube_processing_details():
    """Render YouTube processing details"""
    st.info("""
    **🔄 YouTube Processing Steps:**
    1. 📥 Downloading video from YouTube
    2. 🎵 Extracting audio track
    3. ✂️ Splitting into 5-minute chunks
    4. 🎤 Transcribing each chunk
    5. 📝 Combining transcriptions
    6. ✨ Enhancing text with punctuation
    7. 🌐 Translating to Traditional Chinese
    8. 📁 Organizing output files
    """)


def _render_audio_processing_details():
    """Render audio processing details"""
    st.info("""
    **🔄 Audio Processing Steps:**
    1. 📁 Processing uploaded audio file
    2. 🔍 Analyzing audio format and duration
    3. ✂️ Splitting into 5-minute chunks (if needed)
    4. 🎤 Transcribing each chunk
    5. 📝 Combining transcriptions
    6. ✨ Enhancing text with punctuation
    7. 🌐 Translating to Traditional Chinese
    8. 📁 Organizing output files
    """)


def _render_video_processing_details():
    """Render video processing details"""
    st.info("""
    **🔄 Video Processing Steps:**
    1. 📁 Processing uploaded video file
    2. 🎬 Converting video to audio format
    3. 🔍 Analyzing audio format and duration
    4. ✂️ Splitting into 5-minute chunks (if needed)
    5. 🎤 Transcribing each chunk
    6. 📝 Combining transcriptions
    7. ✨ Enhancing text with punctuation
    8. 🌐 Translating to Traditional Chinese
    9. 📁 Organizing output files
    """)


def _check_processing_results():
    """Check for processing results from background thread"""
    if hasattr(st.session_state, 'result_queue'):
        messages_processed = 0
        max_messages_per_cycle = 20  # Increased to handle more messages per cycle
        
        try:
            while messages_processed < max_messages_per_cycle:
                try:
                    # Non-blocking check for results
                    result = st.session_state.result_queue.get_nowait()
                    messages_processed += 1
                    
                    print(f"Queue result received: {result}")  # Debug logging
                    
                    if isinstance(result, dict):
                        if result.get('type') == 'progress':
                            # Handle progress update
                            _handle_progress_update(result)
                        elif result.get('type') == 'result':
                            # Handle final result
                            if result.get('status') == 'success':
                                _handle_success_result(result)
                                break  # Stop processing after final result
                            elif result.get('status') == 'error':
                                _handle_error_result(result)
                                break  # Stop processing after final result
                    else:
                        # Handle legacy tuple format for backward compatibility
                        _handle_legacy_result(result)
                        
                except queue.Empty:
                    # No more results, exit loop
                    break
            
            # Trigger rerun if we processed any messages
            if messages_processed > 0:
                print(f"Processed {messages_processed} queue messages, triggering rerun")
                st.rerun()
                
        except Exception as e:
            print(f"Error processing queue results: {e}")
            # Try to continue processing despite errors


def _handle_progress_update(result):
    """Handle progress update from worker"""
    from .session_manager import update_progress
    
    try:
        progress = result.get('progress', 0)
        text = result.get('text', 'Processing...')
        
        # Debug logging
        print(f"UI Progress update: {progress}% - {text}")
        
        # Don't allow progress to go backwards
        current_progress = getattr(st.session_state, 'current_progress', 0)
        if progress < current_progress:
            print(f"WARNING: Progress going backwards! Current: {current_progress}%, New: {progress}%")
            progress = current_progress
        
        update_progress(progress, text)
    except Exception as e:
        print(f"Error handling progress update: {e}")
        print(f"Result: {result}")


def _handle_legacy_result(result):
    """Handle legacy tuple result format"""
    if isinstance(result, tuple) and len(result) >= 2:
        if result[0] == 'progress':
            # Progress update
            from .session_manager import update_progress
            progress = result[1] if len(result) > 1 else 0
            text = result[2] if len(result) > 2 else 'Processing...'
            update_progress(progress, text)
        elif result[0] == 'result':
            # Final result - convert to new format
            if len(result) >= 6:
                english_file, chinese_file, zip_file, project_dir, error = result[1:6]
                if error:
                    _handle_error_result({'status': 'error', 'error': error})
                else:
                    success_result = {
                        'status': 'success',
                        'english_file': english_file,
                        'chinese_file': chinese_file,
                        'zip_file': zip_file,
                        'project_folder': project_dir,
                        'processing_time': 0,
                        'stats': {
                            'chunks_processed': 0,
                            'total_duration': 0,
                            'words_transcribed': 0,
                            'translation_included': True
                        }
                    }
                    _handle_success_result(success_result)


def _handle_success_result(result):
    """Handle successful processing result"""
    from .session_manager import set_processing, update_progress
    
    # Update session state
    set_processing(False)
    update_progress(100, "✅ Processing completed successfully!")
    
    # Store results for display
    st.session_state.processing_result = result
    st.session_state.show_results = True
    
    # Success message
    st.success("🎉 Processing completed successfully!")


def _handle_error_result(result):
    """Handle error result"""
    from .session_manager import set_processing, update_progress
    
    # Update session state
    set_processing(False)
    update_progress(0, "❌ Processing failed")
    
    # Store error for display
    st.session_state.processing_error = result.get('error', 'Unknown error occurred')
    
    # Error message
    st.error(f"❌ Processing failed: {result.get('error', 'Unknown error')}")


def render_processing_controls():
    """Render processing control buttons"""
    if st.session_state.processing:
        col_ctrl1, col_ctrl2 = st.columns(2)
        
        with col_ctrl1:
            if st.button("⏸️ Pause", use_container_width=True):
                st.warning("⏸️ Processing paused. Note: Current chunk will complete.")
                st.session_state.processing_paused = True
        
        with col_ctrl2:
            if st.button("🛑 Stop", use_container_width=True, type="secondary"):
                _handle_stop_processing()


def _handle_stop_processing():
    """Handle stop processing request"""
    from .session_manager import set_processing, update_progress
    
    st.warning("🛑 Processing stopped by user")
    set_processing(False)
    update_progress(0, "🛑 Processing stopped")
    
    # Clean up session state
    if hasattr(st.session_state, 'result_queue'):
        delattr(st.session_state, 'result_queue')
    
    st.rerun()


def update_progress_from_worker(progress, message):
    """Update progress from worker thread"""
    st.session_state.progress = progress / 100.0  # Convert to 0-1 range
    st.session_state.progress_text = message


def render_progress_history():
    """Render processing history if available"""
    if hasattr(st.session_state, 'processing_history'):
        with st.expander("📊 Processing History"):
            for entry in st.session_state.processing_history[-5:]:  # Show last 5
                st.text(f"{entry['time']}: {entry['message']}")


def add_progress_history(message):
    """Add entry to processing history"""
    if not hasattr(st.session_state, 'processing_history'):
        st.session_state.processing_history = []
    
    st.session_state.processing_history.append({
        'time': time.strftime("%H:%M:%S"),
        'message': message
    })
    
    # Keep only last 20 entries
    if len(st.session_state.processing_history) > 20:
        st.session_state.processing_history = st.session_state.processing_history[-20:]


def _check_processing_timeout():
    """Check if processing has been running too long without updates"""
    if not hasattr(st.session_state, 'processing_start_time'):
        st.session_state.processing_start_time = time.time()
    
    # If processing has been running for more than 10 minutes without updates, show warning
    elapsed_time = time.time() - st.session_state.processing_start_time
    if elapsed_time > 600:  # 10 minutes
        st.warning("⚠️ Processing is taking longer than expected. Check the downloads folder for results.")
        
        # Add button to manually stop processing
        if st.button("🛑 Stop Processing"):
            from .session_manager import set_processing
            set_processing(False)
            st.rerun()
