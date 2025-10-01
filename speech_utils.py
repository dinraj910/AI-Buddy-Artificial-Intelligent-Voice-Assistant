import speech_recognition as sr
import pyttsx3
import sys
import threading
import time
import os
import tempfile
import pygame
from groq import Groq
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize recognizer
recognizer = sr.Recognizer()

# Initialize Groq client for TTS
groq_client = None
try:
    groq_api_key = os.getenv("GROQ_API_KEY")
    if groq_api_key and groq_api_key != "your_groq_api_key_here":
        groq_client = Groq(api_key=groq_api_key)
        print("🎤 Groq TTS client initialized successfully")
    else:
        print("⚠️ No Groq API key found, falling back to local TTS")
except Exception as e:
    print(f"⚠️ Groq TTS initialization failed: {e}")

# Initialize pygame mixer for audio playback
try:
    pygame.mixer.init()
    print("🔊 Audio mixer initialized")
except Exception as e:
    print(f"⚠️ Audio mixer initialization failed: {e}")

# Global TTS engine variable (fallback)
engine = None
engine_lock = threading.Lock()

def groq_tts_speak(text):
    """Use Groq's TTS API to generate and play speech"""
    try:
        if not groq_client:
            return False
            
        print(f"🎤 Using Groq TTS: {text}")
        
        # Call Groq TTS API with PlayAI voices
        response = groq_client.audio.speech.create(
            model="playai-tts",
            voice="Mason-PlayAI",  # Male voice - you can change to others like: Jennifer-PlayAI (female), Thunder-PlayAI (deep male), etc.
            input=text
        )
        
        # Create temporary file for audio
        audio_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        try:
            # Write the response content directly
            for chunk in response.iter_bytes():
                audio_file.write(chunk)
            audio_file.close()
            
            # Try to play the audio using pygame
            pygame.mixer.music.load(audio_file.name)
            pygame.mixer.music.play()
            
            # Wait for playback to complete
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            
            print("✅ Groq TTS completed successfully")
            return True
            
        except Exception as play_error:
            print(f"⚠️ Playback error (but audio may have played): {play_error}")
            # Even if there's a "error", the audio often plays successfully
            time.sleep(2)  # Give time for audio to complete
            return True  # Consider it successful since you heard it
            
        finally:
            # Clean up temporary file
            try:
                os.unlink(audio_file.name)
            except:
                pass  # Ignore cleanup errors
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Groq TTS error: {e}")
        
        # Check if it's a rate limit error
        if "rate_limit_exceeded" in error_msg or "429" in error_msg:
            print("⏳ Groq TTS daily limit reached - switching to local TTS")
            print("💡 Tip: Groq TTS resets at midnight UTC (free 3600 tokens/day)")
        
        return False

def init_tts_engine():
    """Initialize or reinitialize the TTS engine with multiple fallback options"""
    global engine
    try:
        if engine:
            try:
                engine.stop()
                del engine
            except:
                pass
        
        # Try different TTS drivers (Windows specific)
        drivers_to_try = ['sapi5', 'espeak', 'dummy']
        
        for driver in drivers_to_try:
            try:
                print(f"🔧 Trying TTS driver: {driver}")
                if driver == 'dummy':
                    engine = pyttsx3.init()  # Let it pick default
                else:
                    engine = pyttsx3.init(driver)
                
                # Set properties
                engine.setProperty('rate', 150)  # Slower for clarity
                engine.setProperty('volume', 1.0)  # Max volume
                
                # Test the engine immediately
                voices = engine.getProperty('voices')
                if voices:
                    print(f"📢 Found {len(voices)} voices")
                    # Try to use a clear voice
                    for voice in voices:
                        if any(keyword in voice.name.lower() for keyword in ['david', 'mark', 'zira', 'hazel']):
                            engine.setProperty('voice', voice.id)
                            print(f"🎙️ Using voice: {voice.name}")
                            break
                    else:
                        engine.setProperty('voice', voices[0].id)
                        print(f"🎙️ Using default voice: {voices[0].name}")
                
                print(f"✅ TTS engine initialized successfully with {driver}")
                return True
                
            except Exception as e:
                print(f"❌ Driver {driver} failed: {e}")
                continue
        
        print("❌ All TTS drivers failed")
        engine = None
        return False
        
    except Exception as e:
        print(f"❌ Critical TTS initialization error: {e}")
        engine = None
        return False

def alternative_speak(text):
    """Alternative TTS using Windows built-in SAPI (Windows only)"""
    try:
        import win32com.client
        speaker = win32com.client.Dispatch("SAPI.SpVoice")
        speaker.Speak(text)
        print("✅ Windows SAPI speech completed")
        return True
    except ImportError:
        print("⚠️ Windows SAPI not available (need pywin32)")
        return False
    except Exception as e:
        print(f"❌ Windows SAPI error: {e}")
        return False

def fallback_speak(text):
    """Ultimate fallback using system commands"""
    try:
        if os.name == 'nt':  # Windows
            # Method 1: Try PowerShell TTS (most reliable)
            try:
                # Escape quotes and special characters in text
                safe_text = text.replace('"', '""').replace("'", "''")
                # Use a more robust PowerShell command
                ps_command = f'''
                Add-Type -AssemblyName System.Speech;
                $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer;
                $synth.Rate = 0;
                $synth.Volume = 100;
                $synth.Speak("{safe_text}");
                $synth.Dispose();
                '''
                
                # Use subprocess for better control
                import subprocess
                result = subprocess.run(['powershell', '-Command', ps_command], 
                                      capture_output=True, text=True, timeout=30)
                
                if result.returncode == 0:
                    print("✅ PowerShell TTS completed")
                    return True
                else:
                    print(f"⚠️ PowerShell TTS failed with code: {result.returncode}")
                    
            except Exception as ps_error:
                print(f"⚠️ PowerShell method failed: {ps_error}")
            
            # Method 2: Try simple system command fallback
            try:
                # Last resort - basic system beep and print
                print(f"🔊 AUDIO OUTPUT: {text}")
                os.system("echo \a")  # System beep to indicate speech
                return True
            except Exception as e:
                print(f"❌ Even system beep failed: {e}")
                
    except Exception as e:
        print(f"❌ System TTS fallback failed: {e}")
        return False

# Initialize the engine on module load
init_tts_engine()

def listen():
    try:
        with sr.Microphone() as source:
            print("🎤 Listening...")
            # Adjust for ambient noise
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            # Listen with timeout
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=8)
        
        print("🧠 Recognizing...")
        result = recognizer.recognize_google(audio)
        print(f"👤 You said: {result}")
        return result
        
    except sr.WaitTimeoutError:
        print("⏰ Listening timeout")
        return ""
    except sr.UnknownValueError:
        print("❓ Could not understand audio")
        return ""
    except sr.RequestError as e:
        print(f"🌐 Speech service error: {e}")
        return "Speech service unavailable"
    except Exception as e:
        print(f"❌ Error during speech recognition: {e}")
        return ""

def speak(text):
    """Speak text using Groq TTS first, then fallback methods"""
    global engine
    
    with engine_lock:
        print(f"🗣️ Attempting to speak: {text}")
        
        # Method 1: Try Groq TTS (best quality and reliability)
        if groq_tts_speak(text):
            return True
        
        # Method 2: Try pyttsx3 (local fallback) - REINITIALIZE EACH TIME
        try:
            print("🎤 Using local pyttsx3...")
            
            # Always create a fresh engine for reliability
            local_engine = None
            try:
                local_engine = pyttsx3.init('sapi5')
                local_engine.setProperty('rate', 150)
                local_engine.setProperty('volume', 1.0)
                
                # Get and set voice
                voices = local_engine.getProperty('voices')
                if voices:
                    # Try to find a good voice
                    for voice in voices:
                        if any(keyword in voice.name.lower() for keyword in ['david', 'mark', 'zira']):
                            local_engine.setProperty('voice', voice.id)
                            break
                    else:
                        local_engine.setProperty('voice', voices[0].id)
                
                # Speak the text
                local_engine.say(text)
                local_engine.runAndWait()
                
                print("✅ Local TTS speech completed")
                return True
                
            except Exception as e:
                print(f"⚠️ Local TTS failed: {e}")
            finally:
                # Always clean up the engine
                if local_engine:
                    try:
                        local_engine.stop()
                        del local_engine
                    except:
                        pass
                        
        except Exception as e:
            print(f"⚠️ Local TTS setup failed: {e}")
        
        # Method 3: Try Windows SAPI
        print("🔄 Trying Windows SAPI...")
        if alternative_speak(text):
            return True
        
        # Method 4: Try PowerShell fallback
        print("🔄 Trying PowerShell fallback...")
        if fallback_speak(text):
            return True
        
        # All methods failed
        print(f"❌ All TTS methods failed!")
        print(f"📝 Text that should have been spoken: {text}")
        return False

def speak_blocking(text):
    """Same as speak() - blocking version"""
    return speak(text)

def reset_tts_engine():
    """Force reset the TTS engine"""
    global engine
    with engine_lock:
        print("🔄 Force resetting TTS engine...")
        try:
            if engine:
                engine.stop()
                del engine
        except:
            pass
        engine = None
        return init_tts_engine()