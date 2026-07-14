import os

os.environ.setdefault("STREAMLIT_SERVER_ENABLE_CORS", "false")
os.environ.setdefault("STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION", "false")
os.environ.setdefault("STREAMLIT_SERVER_HEADLESS", "true")

import html
import tempfile
import streamlit as st
from groq import Groq
from dotenv import load_dotenv
from deep_translator import GoogleTranslator

st.set_page_config(
    page_title="SpeechBridge",
    page_icon="🎤",
    layout="wide"
)

st.markdown(
    """
    <style>
        :root {
            --surface: #ffffff;
            --surface-soft: #f6f7fb;
            --ink: #18202f;
            --muted: #647084;
            --line: #dde3ee;
            --accent: #0f766e;
            --accent-dark: #115e59;
            --warm: #f59e0b;
        }

        .stApp {
            background:
                radial-gradient(circle at 15% 0%, rgba(15, 118, 110, 0.12), transparent 28rem),
                linear-gradient(180deg, #f8fafc 0%, #eef3f8 100%);
            color: var(--ink);
        }

        [data-testid="stHeader"],
        [data-testid="stToolbar"],
        footer {
            visibility: hidden;
        }

        .block-container {
            max-width: 1180px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .app-header {
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            gap: 1.5rem;
            padding: 1.25rem 0 1rem;
            border-bottom: 1px solid rgba(100, 112, 132, 0.22);
            margin-bottom: 1.25rem;
        }

        .app-header h1 {
            margin: 0.1rem 0 0;
            font-size: clamp(2rem, 4vw, 3.2rem);
            line-height: 1.02;
            letter-spacing: 0;
            color: var(--ink);
        }

        .eyebrow {
            margin: 0;
            color: var(--accent-dark);
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            font-size: 0.78rem;
        }

        .header-badge {
            flex: 0 0 auto;
            border: 1px solid rgba(15, 118, 110, 0.22);
            background: rgba(255, 255, 255, 0.76);
            color: var(--accent-dark);
            padding: 0.55rem 0.8rem;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.9rem;
            margin-bottom: 0.25rem;
        }

        .section-title {
            margin: 0.5rem 0 0.25rem;
            font-size: 1.35rem;
            font-weight: 800;
            color: var(--ink);
        }

        .section-copy {
            margin: 0 0 1rem;
            color: var(--muted);
            font-size: 1rem;
        }

        [data-testid="stTabs"] [role="tablist"] {
            gap: 0.4rem;
            border-bottom: 1px solid var(--line);
        }

        [data-testid="stTabs"] [role="tab"] {
            border-radius: 8px 8px 0 0;
            padding: 0.65rem 1rem;
            color: var(--muted);
            font-weight: 700;
        }

        [data-testid="stTabs"] [aria-selected="true"] {
            color: var(--accent-dark);
            background: rgba(15, 118, 110, 0.08);
        }

        [data-testid="stFileUploader"],
        [data-testid="stTextArea"] textarea,
        [data-testid="stSelectbox"],
        [data-testid="stRadio"] {
            border-radius: 8px;
        }

        div.stButton > button,
        div.stDownloadButton > button {
            border-radius: 8px;
            border: 1px solid rgba(15, 118, 110, 0.28);
            background: var(--accent);
            color: white;
            font-weight: 800;
            min-height: 2.75rem;
        }

        div.stButton > button:hover,
        div.stDownloadButton > button:hover {
            border-color: var(--accent-dark);
            background: var(--accent-dark);
            color: white;
        }

        div.stButton > button:disabled {
            background: #cbd5e1;
            color: #64748b;
            border-color: #cbd5e1;
        }

        .result-box {
            border: 1px solid rgba(15, 118, 110, 0.18);
            background: rgba(255, 255, 255, 0.78);
            border-radius: 8px;
            padding: 1rem 1.1rem;
            margin-top: 1rem;
            box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06);
        }

        .result-label {
            margin: 0 0 0.5rem;
            color: var(--accent-dark);
            font-weight: 800;
            font-size: 0.95rem;
        }

        .result-text {
            margin: 0;
            color: var(--ink);
            line-height: 1.55;
            white-space: pre-wrap;
        }

        .hint {
            color: var(--muted);
            font-size: 0.92rem;
            margin-top: 0.25rem;
        }

        @media (max-width: 700px) {
            .app-header {
                align-items: flex-start;
                flex-direction: column;
            }

            .header-badge {
                margin-bottom: 0;
            }
        }
    </style>
    """,
    unsafe_allow_html=True
)

load_dotenv()

# Get API key from environment variables
groq_api_key = os.getenv("GROQ_API_KEY")

# Check if API key is available
if not groq_api_key:
    st.error("GROQ API Key not found. Please add it to your environment variables or Hugging Face Secrets.")
    st.stop()

# Initialize the Groq client
client = Groq(api_key=groq_api_key)

# Language options
LANGUAGE_OPTIONS = {
    "Auto-detect": "auto",
    "English": "en",
    "Spanish": "es",
    "French": "fr",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Russian": "ru",
    "Japanese": "ja",
    "Chinese": "zh",
    "Korean": "ko",
    "Arabic": "ar",
    "Hindi": "hi",
    "Turkish": "tr",
    "Dutch": "nl",
    "Polish": "pl",
    "Swedish": "sv",
    "Urdu": "ur"
}

# TTS voice options
TTS_VOICES = {
    "Autumn": "autumn",
    "Diana": "diana",
    "Hannah": "hannah",
    "Austin": "austin",
    "Daniel": "daniel",
    "Troy": "troy"
}

# Note: The actual Whisper API might have limitations on target languages
# This list represents languages we'll try to support
TARGET_LANGUAGE_NAMES = list(LANGUAGE_OPTIONS.keys())[1:]  # Skip "Auto-detect"
TARGET_LANGUAGE_CODES = list(LANGUAGE_OPTIONS.values())[1:]  # Skip "auto"

def save_audio_to_temp_file(audio_file):
    """Save uploaded audio with its original extension when available."""
    suffix = os.path.splitext(getattr(audio_file, "name", ""))[1] or ".wav"

    with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temp_file:
        temp_file.write(audio_file.getvalue())
        return temp_file.name

def rerun_app():
    if hasattr(st, "rerun"):
        st.rerun()
    else:
        st.experimental_rerun()

def render_result(title, text):
    safe_title = html.escape(title)
    safe_text = html.escape(text or "")
    st.markdown(
        f"""
        <div class="result-box">
            <p class="result-label">{safe_title}</p>
            <p class="result-text">{safe_text}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

def transcribe_audio(audio_file, source_language="auto"):
    """Transcribe an audio file using Groq's Whisper model"""
    if not audio_file or audio_file.size == 0:
        return ""
        
    temp_filename = save_audio_to_temp_file(audio_file)
    
    try:
        # Open the audio file
        with open(temp_filename, "rb") as file:
            # Create a transcription of the audio file
            transcription = client.audio.transcriptions.create(
                file=file,
                model="whisper-large-v3-turbo",
                response_format="text",
                language=None if source_language == "auto" else source_language,
                temperature=0.0
            )
            
            # Handle different response formats
            if hasattr(transcription, 'text'):
                return transcription.text
            elif isinstance(transcription, str):
                return transcription
            else:
                return str(transcription)
    except Exception as e:
        st.error(f"Error processing audio: {str(e)}")
        return f"Error: {str(e)}"
    finally:
        # Clean up temporary file
        if os.path.exists(temp_filename):
            os.remove(temp_filename)
                
def translate_audio(audio_file, source_language="auto", target_language="en"):
    """Translate an audio file to the target language"""
    if not audio_file or audio_file.size == 0:
        return ""
    
    temp_filename = save_audio_to_temp_file(audio_file)
    
    try:
        # First, transcribe the audio in the source language
        with open(temp_filename, "rb") as file:
            transcription = client.audio.transcriptions.create(
                file=file,
                model="whisper-large-v3-turbo",
                response_format="text",
                language=None if source_language == "auto" else source_language,
                temperature=0.0
            )
            
            # Get the original text
            original_text = ""
            if hasattr(transcription, 'text'):
                original_text = transcription.text
            elif isinstance(transcription, str):
                original_text = transcription
            else:
                original_text = str(transcription)
                
            # Skip translation if no speech was detected
            if not original_text.strip():
                return ""
            
            # If target language is English and using auto-detect or a non-English source,
            # we can use Whisper's direct translation capability
            if target_language == "en" and (source_language == "auto" or source_language != "en"):
                # Reopen the file for translation
                file.seek(0)
                try:
                    translation = client.audio.translations.create(
                        file=file,
                        model="whisper-large-v3",
                        response_format="text",
                        temperature=0.0
                    )
                    
                    if hasattr(translation, 'text'):
                        return translation.text
                    elif isinstance(translation, str):
                        return translation
                    else:
                        return str(translation)
                except Exception as e:
                    st.warning(f"Direct translation failed, falling back to two-step process: {str(e)}")
                    # Fall back to using transcription + text translation
            
            # For all other cases, use deep-translator to translate the transcribed text
            try:
                # Use Google Translator from deep-translator
                translated_text = GoogleTranslator(source='auto', target=target_language).translate(original_text)
                return translated_text
            except Exception as e:
                st.error(f"Text translation error: {str(e)}")
                return original_text + f" [Translation error: {str(e)}]"
                
    except Exception as e:
        st.error(f"Translation error: {str(e)}")
        return f"Error: {str(e)}"
    finally:
        # Clean up temporary file
        if os.path.exists(temp_filename):
            os.remove(temp_filename)

def text_to_speech(text, voice="troy"):
    """Convert English text to speech using Groq Orpheus TTS."""
    if not text or not text.strip():
        st.error("Please enter some text.")
        return None

    # Orpheus currently allows a maximum of 200 characters per request.
    if len(text) > 200:
        st.error(
            "Groq Orpheus currently supports a maximum of "
            "200 characters per TTS request."
        )
        return None

    output_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False
        ) as temp_file:
            output_path = temp_file.name

        response = client.audio.speech.create(
            model="canopylabs/orpheus-v1-english",
            voice=voice,
            input=text.strip(),
            response_format="wav"
        )

        response.write_to_file(output_path)
        return output_path

    except Exception as e:
        if output_path and os.path.exists(output_path):
            os.remove(output_path)

        st.error(f"Text-to-speech error: {str(e)}")
        return None

st.markdown(
    """
    <div class="app-header">
        <div>
            <p class="eyebrow">SpeechBridge</p>
            <h1>Transcribe, translate, and speak with one focused workspace.</h1>
        </div>
        <div class="header-badge">Groq powered</div>
    </div>
    """,
    unsafe_allow_html=True
)

tab1, tab2 = st.tabs(["Transcribe & Translate", "Text to Speech"])

with tab1:
    st.markdown('<p class="section-title">Speech input</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-copy">Upload a file or record directly, then choose whether to keep the transcript or translate it.</p>',
        unsafe_allow_html=True
    )
    
    # Initialize session state
    if 'full_transcript' not in st.session_state:
        st.session_state.full_transcript = ""
        
    if 'mode' not in st.session_state:
        st.session_state.mode = "transcribe"
        
    if 'source_language' not in st.session_state:
        st.session_state.source_language = "auto"
        
    if 'target_language' not in st.session_state:
        st.session_state.target_language = "en"
    
    if 'tts_input_text' not in st.session_state:
        st.session_state.tts_input_text = ""
    
    # Create a placeholder for transcriptions
    transcription_placeholder = st.empty()
    
    # Settings container
    with st.container():
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            mode = st.radio(
                "Select Mode:",
                ["Transcribe (Speech to Text)", "Translate"],
                index=0,
                key="mode_radio",
                horizontal=True
            )
            st.session_state.mode = "transcribe" if mode == "Transcribe (Speech to Text)" else "translate"
            
        with col2:
            language_name = st.selectbox(
                "Source Language:",
                options=list(LANGUAGE_OPTIONS.keys()),
                index=0,
                key="source_language_select"
            )
            st.session_state.source_language = LANGUAGE_OPTIONS[language_name]
            
        # Only show target language selection for translation mode
        with col3:
            if st.session_state.mode == "translate":
                target_language_name = st.selectbox(
                    "Target Language:",
                    options=TARGET_LANGUAGE_NAMES,
                    index=0,  # Default to English
                    key="target_language_select"
                )
                target_index = TARGET_LANGUAGE_NAMES.index(target_language_name)
                st.session_state.target_language = TARGET_LANGUAGE_CODES[target_index]
            else:
                st.empty()  # Placeholder when not in translation mode
    
    # Audio input methods
    st.markdown('<p class="section-title">Audio source</p>', unsafe_allow_html=True)
    audio_source = st.radio(
        "Choose audio source:",
        ["Upload audio file", "Record from microphone"],
        horizontal=True
    )
    
    audio_data = None
    
    if audio_source == "Upload audio file":
        uploaded_file = st.file_uploader("Upload an audio file (WAV, MP3, etc.)", type=["wav", "mp3", "ogg", "m4a"])
        if uploaded_file is not None:
            audio_data = uploaded_file
            st.audio(uploaded_file)
    else:
        st.write("Click the microphone button and speak into your microphone")
        if hasattr(st, "audio_input"):
            audio_data = st.audio_input("Record audio")
            if audio_data is not None:
                st.audio(audio_data)
        else:
            st.warning("Audio recording is not supported by this Streamlit version. Please upload an audio file instead.")
    
    # Process button
    process_btn = st.button("Process Audio", disabled=audio_data is None)
    
    if process_btn and audio_data is not None:
        with st.spinner("Processing audio..."):
            if st.session_state.mode == "transcribe":
                st.session_state.full_transcript = transcribe_audio(
                    audio_data, 
                    source_language=st.session_state.source_language
                )
            else:  # translate mode
                st.session_state.full_transcript = translate_audio(
                    audio_data,
                    source_language=st.session_state.source_language,
                    target_language=st.session_state.target_language
                )
    if st.session_state.full_transcript:
        with transcription_placeholder.container():
            if st.session_state.mode == "translate":
                source_lang = next((name for name, code in LANGUAGE_OPTIONS.items() if code == st.session_state.source_language), "detected language")
                target_lang = next((name for name, code in LANGUAGE_OPTIONS.items() if code == st.session_state.target_language), "target language")
                result_title = f"Complete Translation ({source_lang} -> {target_lang})"
            else:
                result_title = "Complete Transcription"

            render_result(result_title, st.session_state.full_transcript)

            col1, col2 = st.columns(2)
            output_type = "translation" if st.session_state.mode == "translate" else "transcript"
            col1.download_button(
                label=f"Download {output_type}",
                data=st.session_state.full_transcript,
                file_name=f"{output_type}.txt",
                mime="text/plain"
            )

            if col2.button("Convert to speech"):
                st.session_state.tts_input_text = st.session_state.full_transcript
                rerun_app()

# Text to Speech tab
with tab2:
    st.markdown('<p class="section-title">Voice output</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-copy">Paste short English text, choose a voice, and generate downloadable audio.</p>',
        unsafe_allow_html=True
    )
    
    # Initialize TTS session state
    if 'tts_input_text' not in st.session_state:
        st.session_state.tts_input_text = ""
        
    if 'tts_audio_file' not in st.session_state:
        st.session_state.tts_audio_file = None
    
    # Text input area
    input_text = st.text_area(
        "Enter text to convert to speech:",
        value=st.session_state.tts_input_text,
        height=150,
        placeholder="Type up to 200 characters..."
    )
    st.markdown(f'<p class="hint">{len(input_text)} / 200 characters</p>', unsafe_allow_html=True)
    
    # Voice selection
    col1, col2 = st.columns(2)
    with col1:
        selected_voice_name = st.selectbox(
            "Select Voice:",
            options=list(TTS_VOICES.keys()),
            index=0
        )
        selected_voice = TTS_VOICES[selected_voice_name]
    
    # Generate speech button
    with col2:
        if st.button("Generate Speech", disabled=not input_text.strip()):
            with st.spinner("Generating speech..."):
                audio_file = text_to_speech(input_text, voice=selected_voice)
                if audio_file:
                    st.session_state.tts_audio_file = audio_file
                    rerun_app()
    
    # Audio player
    if st.session_state.tts_audio_file and os.path.exists(st.session_state.tts_audio_file):
        st.audio(st.session_state.tts_audio_file)
        
        # Allow downloading the audio file
        with open(st.session_state.tts_audio_file, "rb") as file:
            audio_bytes = file.read()
            
        st.download_button(
            label="Download audio file",
            data=audio_bytes,
            file_name="generated_speech.wav",
            mime="audio/wav"
        )

# Show instructions at the bottom
with st.expander("Instructions"):
    st.write("""
    ### Speech Recognition & Translation Tab:
    1. Select either 'Transcribe' or 'Translate' mode
    2. Choose a source language (or leave as Auto-detect)
    3. If translating, select a target language
    4. Choose to upload an audio file or record directly with your microphone
    5. For recording, click the microphone button, speak, and click it again to stop
    6. Click 'Process Audio' to transcribe or translate the audio
    7. The results will be displayed with options to download or convert to speech
    
    ### Text to Speech Tab:
    1. Enter or paste text in the text area
    2. Select a voice from the dropdown menu
    3. Click 'Generate Speech' to convert the text to audio
    4. Use the audio player to listen to the generated speech
    5. Download the audio file if desired
    """)

# Cleanup when the app is closed
def cleanup():
    if 'tts_audio_file' in st.session_state and st.session_state.tts_audio_file:
        try:
            os.remove(st.session_state.tts_audio_file)
        except:
            pass

# Register the cleanup handler
import atexit
atexit.register(cleanup) 
