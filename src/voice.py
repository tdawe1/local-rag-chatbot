import sys

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    pyttsx3 = None

try:
    import speech_recognition as sr
    STT_AVAILABLE = True
except ImportError:
    STT_AVAILABLE = False
    sr = None

class VoiceInterface:
    def __init__(self):
        self.tts_engine = None
        self.recognizer = None
        
        if TTS_AVAILABLE:
            try:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150)
                self.tts_engine.setProperty('volume', 0.9)
            except Exception as e:
                print(f"Warning: Could not initialize TTS engine: {e}")
                self.tts_engine = None
        
        if STT_AVAILABLE:
            self.recognizer = sr.Recognizer()
    
    def speak(self, text: str) -> bool:
        if not self.tts_engine:
            print(f"TTS not available. Text to speak: {text}")
            return False
        
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
            return True
        except Exception as e:
            print(f"Error speaking: {e}")
            return False
    
    def listen(self, timeout: int = 5, phrase_time_limit: int = 10) -> str:
        if not self.recognizer:
            return "Error: Speech recognition not available"
        
        try:
            with sr.Microphone() as source:
                print("Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
                
                print("Processing...")
                text = self.recognizer.recognize_google(audio)
                return text
        
        except sr.WaitTimeoutError:
            return "Error: Listening timeout"
        except sr.UnknownValueError:
            return "Error: Could not understand audio"
        except sr.RequestError as e:
            return f"Error: Could not request results; {e}"
        except Exception as e:
            return f"Error: {str(e)}"
    
    def is_available(self) -> dict:
        return {
            'tts': self.tts_engine is not None,
            'stt': self.recognizer is not None
        }

def check_voice_availability() -> dict:
    return {
        'tts_installed': TTS_AVAILABLE,
        'stt_installed': STT_AVAILABLE
    }
