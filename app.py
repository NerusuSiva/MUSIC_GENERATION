import streamlit as st
import time
import requests
from io import BytesIO
import numpy as np
import pandas as pd
from audio_gen import generate_music_bytes

def init_session_state():
    """Initialize session state variables"""
    if 'is_playing' not in st.session_state:
        st.session_state.is_playing = False
    if 'generated_music' not in st.session_state:
        st.session_state.generated_music = False
    if 'generation_progress' not in st.session_state:
        st.session_state.generation_progress = 0
    if 'generated_audio_bytes' not in st.session_state:
        st.session_state.generated_audio_bytes = None

def toggle_play():
    st.session_state.is_playing = not st.session_state.is_playing

def start_playing():
    st.session_state.is_playing = True

def get_rotating_disc_html(is_playing):
    return f"""
        <div class="vinyl-player" style="width: 300px; height: 300px; margin: 0 auto; position: relative;">
            <style>
                @keyframes rotate {{
                    from {{ transform: rotate(0deg); }}
                    to {{ transform: rotate(360deg); }}
                }}
                .vinyl-disc {{
                    width: 100%;
                    height: 100%;
                    background: #1a1a1a;
                    border-radius: 50%;
                    position: relative;
                    box-shadow: 0 0 10px rgba(0,0,0,0.5);
                    {'animation: rotate 3s linear infinite;' if is_playing else ''}
                }}
                .vinyl-label {{
                    width: 40%;
                    height: 40%;
                    background: #4a5568;
                    border-radius: 50%;
                    position: absolute;
                    top: 30%;
                    left: 30%;
                    border: 2px solid #2d3748;
                }}
                .vinyl-hole {{
                    width: 10%;
                    height: 10%;
                    background: #1a1a1a;
                    border-radius: 50%;
                    position: absolute;
                    top: 45%;
                    left: 45%;
                    border: 1px solid #333;
                }}
                .vinyl-grooves {{
                    position: absolute;
                    top: 0;
                    left: 0;
                    width: 100%;
                    height: 100%;
                    background: repeating-radial-gradient(
                        circle at 50% 50%,
                        transparent 0,
                        transparent 2px,
                        rgba(51, 51, 51, 0.3) 3px,
                        transparent 4px
                    );
                    border-radius: 50%;
                }}
                .spiral {{
                    position: absolute;
                    top: 0;
                    left: 0;
                    width: 100%;
                    height: 100%;
                    background: conic-gradient(
                        from 0deg,
                        transparent 0deg,
                        rgba(51, 51, 51, 0.2) 90deg,
                        transparent 180deg,
                        rgba(51, 51, 51, 0.2) 270deg,
                        transparent 360deg
                    );
                    border-radius: 50%;
                }}
                .arm {{
                    width: 100px;
                    height: 8px;
                    background: #666;
                    position: absolute;
                    top: 20%;
                    right: -20px;
                    transform: rotate(-20deg);
                    transform-origin: right center;
                    border-radius: 4px;
                }}
                .needle {{
                    width: 4px;
                    height: 15px;
                    background: #444;
                    position: absolute;
                    bottom: -15px;
                    right: 0;
                    border-radius: 2px;
                }}
                .play-status {{
                    position: absolute;
                    top: -30px;
                    left: 50%;
                    transform: translateX(-50%);
                    color: #4CAF50;
                    font-weight: bold;
                    font-family: Arial, sans-serif;
                }}
            </style>
            <div class="play-status">{("♫ Now Playing" if is_playing else "● Paused")}</div>
            <div class="vinyl-disc">
                <div class="vinyl-grooves"></div>
                <div class="spiral"></div>
                <div class="vinyl-label"></div>
                <div class="vinyl-hole"></div>
            </div>
            <div class="arm">
                <div class="needle"></div>
            </div>
        </div>
    """

def main():
    st.set_page_config(page_title="AI Music Generator", page_icon="🎵", layout="wide")
    
    # Initialize session state
    init_session_state()
    
    # Main header
    st.title("🎵 AI Music Generator")
    st.markdown("Create unique music pieces powered by AI")
    st.info("Open http://localhost:8501 in your browser to view the app. If Streamlit is not on your PATH, run the streamlit binary from your Python user bin (shown in the terminal).")
    
    # Create three columns for main content
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        # Main input section
        st.header("Music Parameters")
        # Auto-generate toggle
        if 'auto_generate' not in st.session_state:
            st.session_state.auto_generate = False
        st.session_state.auto_generate = st.checkbox('Auto-generate on parameter change', value=st.session_state.auto_generate)
        
        # Genre selection
        genre = st.multiselect(
            "Select Genre(s)",
            ["Classical", "Jazz", "Rock", "Electronic", "Folk", "Pop"],
            default=["Classical"]
        )
        
        # Mood selection
        mood = st.select_slider(
            "Select Mood",
            options=["Very Calm", "Calm", "Neutral", "Energetic", "Very Energetic"],
            value="Neutral"
        )
        
        # Instrument selection
        instruments = st.multiselect(
            "Select Instruments",
            ["Piano", "Violin", "Guitar", "Drums"],
            default=["Piano"]
        )
        tempo = st.slider("Tempo(bpm)", 10, 120, 60)
        # Duration
        duration = st.slider("Duration (seconds)", 30, 300, 60)
        
        # Generate button
        def do_generate():
            with st.spinner("Generating your music..."):
                progress_bar = st.progress(0)
                status_text = st.empty()
                for i in range(0, 60, 10):
                    time.sleep(0.05)
                    progress_bar.progress(i + 1)
                    status_text.text(f"Preparing... {i + 1}%")

                try:
                    audio_bytes = generate_music_bytes(genre, mood, tempo, instruments, duration)
                except Exception as e:
                    st.error(f"Audio generation failed: {e}")
                    audio_bytes = None

                progress_bar.progress(100)
                status_text.text("Finalizing... 100%")
                time.sleep(0.1)

                if audio_bytes:
                    # save to session and to disk for convenient access
                    st.session_state.generated_music = True
                    st.session_state.is_playing = True
                    st.session_state.generated_audio_bytes = audio_bytes
                    filename = f"generated_{int(time.time())}.wav"
                    try:
                        with open(filename, 'wb') as f:
                            f.write(audio_bytes)
                        st.session_state.generated_filename = filename
                    except Exception:
                        st.session_state.generated_filename = None
                    st.success("Music generation complete!")
                else:
                    st.session_state.generated_music = False
                    st.session_state.generated_audio_bytes = None

        if st.button("Generate Music", type="primary"):
            do_generate()

        # auto-generate when parameters change
        prev = st.session_state.get('prev_params', None)
        cur = {'genre': genre, 'mood': mood, 'instruments': instruments, 'tempo': tempo, 'duration': duration}
        if prev != cur:
            st.session_state.prev_params = cur
            if st.session_state.auto_generate:
                do_generate()


    
    with col2:
        # Vinyl player visualization
        st.header("Mp3 player")
        
        # Demo controls
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("▶ Play" if not st.session_state.is_playing else "⏸ Pause", on_click=toggle_play):
                st.rerun()
        
        
        # Vinyl visualization
        st.components.v1.html(
            get_rotating_disc_html(st.session_state.is_playing),
            height=350
        )
    
    with col3:
        # Preview section
        st.header("Controls")
        if st.session_state.generated_music:
            if st.session_state.get('generated_filename'):
                st.success(f"Saved generated file: {st.session_state.generated_filename}")
            if st.session_state.generated_audio_bytes:
                st.audio(BytesIO(st.session_state.generated_audio_bytes), format='audio/wav')

                st.download_button(
                    label="Download WAV",
                    data=st.session_state.generated_audio_bytes,
                    file_name=st.session_state.get('generated_filename','generated_music.wav'),
                    mime="audio/wav"
                )

            # Keep MIDI/MP3 placeholders for future model outputs
            st.download_button(
                label="Download MIDI",
                data=b"placeholder",
                file_name="generated_music.mid",
                mime="audio/midi"
            )

            st.download_button(
                label="Download MP3",
                data=b"placeholder",
                file_name="generated_music.mp3",
                mime="audio/mpeg"
            )

if __name__ == "__main__":
    main()