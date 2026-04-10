import os
import tempfile
from typing import Optional, Callable

class VoiceEngine:
    def __init__(self, config, state_callback: Optional[Callable] = None):
        self.config = config
        self.state_callback = state_callback
        self.microphone = None
        self.recognizer = None
        self.whisper_model = None
        self.elevenlabs_client = None
        self.engine = None
        self.has_voice_input = False
        self.has_voice_output = False
        
        # Initialize Speech Recognition (optional)
        self._init_speech_recognition()
        
        # Initialize TTS (ElevenLabs or Local)
        self._init_tts()
        
    def _init_speech_recognition(self):
        """Initialize Whisper and PyAudio (optional)"""
        try:
            import speech_recognition as sr
            import whisper
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            print("Loading Whisper model...")
            self.whisper_model = whisper.load_model("base")
            self.has_voice_input = True
            print("✓ Voice recognition ready")
        except AttributeError as e:
            print(f"⚠ Voice input disabled (PyAudio not installed)")
            print("  To enable: pip install pyaudio")
            print("  Or use text input instead")
        except ImportError as e:
            print(f"⚠ Voice input disabled (missing dependency: {e})")
            
    def _init_tts(self):
        """Initialize Text-to-Speech"""
        # Try ElevenLabs first if API key exists
        if self.config.OPENAI_API_KEY and self.config.ELEVENLABS_API_KEY:
            try:
                # New ElevenLabs API (v1.0+)
                from elevenlabs.client import ElevenLabs
                self.elevenlabs_client = ElevenLabs(api_key=self.config.ELEVENLABS_API_KEY)
                self.has_voice_output = True
                print("✓ ElevenLabs TTS ready")
                return
            except ImportError as e:
                print(f"⚠ ElevenLabs import error: {e}")
            except Exception as e:
                print(f"⚠ ElevenLabs init failed: {e}")
        
        # Fallback to local TTS
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', 175)
            self.engine.setProperty('volume', 0.9)
            
            # Try to set female voice
            voices = self.engine.getProperty('voices')
            for voice in voices:
                if any(x in voice.name.lower() for x in ['zira', 'female', 'samantha', 'anna']):
                    self.engine.setProperty('voice', voice.id)
                    break
                    
            self.has_voice_output = True
            print("✓ Local TTS ready")
        except Exception as e:
            print(f"⚠ No TTS available: {e}")
            print("  Donna will work in silent mode (text only)")
            
    def listen(self, duration: int = 5) -> Optional[str]:
        """Listen for voice input"""
        if not self.has_voice_input:
            print("Voice input not available. Type your message instead.")
            import time
            time.sleep(1)
            return None
            
        if self.state_callback:
            self.state_callback("listening")
            
        try:
            import speech_recognition as sr
            with self.microphone as source:
                print("🎤 Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=duration, phrase_time_limit=duration)
                
                # Save temp file
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
                    temp_file.write(audio.get_wav_data())
                    temp_path = temp_file.name
                
                # Transcribe with Whisper
                result = self.whisper_model.transcribe(temp_path)
                text = result["text"].strip()
                
                os.unlink(temp_path)
                
                if text:
                    print(f"Heard: {text}")
                    return text
                return None
                
        except Exception as e:
            print(f"Listening error: {e}")
            return None
            
    def speak(self, text: str):
        """Speak text aloud"""
        if not text or not self.has_voice_output:
            print(f"Donna: {text}")
            return
            
        if self.state_callback:
            self.state_callback("speaking")
            
        # Use ElevenLabs if available
        if self.elevenlabs_client:
            self._speak_elevenlabs(text)
        # Use local TTS
        elif self.engine:
            self._speak_local(text)
        else:
            print(f"Donna: {text}")
            
    def _speak_elevenlabs(self, text: str):
        """Speak using ElevenLabs API (new SDK)"""
        try:
            from elevenlabs import play
            from elevenlabs.types import VoiceSettings
            
            # Generate audio using new client API
            audio_generator = self.elevenlabs_client.generate(
                text=text,
                voice=self.config.VOICE_ID,
                model="eleven_turbo_v2",
                voice_settings=VoiceSettings(
                    stability=0.5,
                    similarity_boost=0.75
                )
            )
            
            # Play audio
            play(audio_generator)
            
        except Exception as e:
            print(f"ElevenLabs error: {e}")
            print("Falling back to local voice...")
            self._speak_local(text)
            
    def _speak_local(self, text: str):
        """Speak using local TTS"""
        try:
            if self.engine:
                self.engine.say(text)
                self.engine.runAndWait()
        except Exception as e:
            print(f"TTS Error: {e}")
            print(f"Donna: {text}")
