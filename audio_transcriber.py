import speech_recognition as sr
import os
from pydub import AudioSegment

def transcribe_audio(audio_path):
    """
    Transcribes audio file to text using Google Web Speech API.
    Handles WAV conversion if necessary.
    """
    if not audio_path:
        return ""

    recognizer = sr.Recognizer()

    # Convert to wav if needed (SpeechRecognition prefers wav)
    if not audio_path.endswith(".wav"):
        try:
            sound = AudioSegment.from_file(audio_path)
            # Create a temporary wav file
            wav_path = audio_path + ".wav"
            sound.export(wav_path, format="wav")
            audio_source = wav_path
        except Exception as e:
            return f"Error converting audio: {str(e)}"
    else:
        audio_source = audio_path

    try:
        with sr.AudioFile(audio_source) as source:
            audio_data = recognizer.record(source)
            # Use Google Web Speech API (default key is built-in for testing)
            # Setting language to Spanish
            text = recognizer.recognize_google(audio_data, language="es-ES")
            return text
    except sr.UnknownValueError:
        return "No pude entender el audio."
    except sr.RequestError as e:
        return f"Error en el servicio de reconocimiento: {e}"
    except Exception as e:
        return f"Error procesando el audio: {e}"
    finally:
        # Cleanup temporary wav file if created
        if audio_path != audio_source and os.path.exists(audio_source):
            try:
                os.remove(audio_source)
            except:
                pass
