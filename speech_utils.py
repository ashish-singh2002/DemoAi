import speech_recognition as sr
import pyttsx3
import time

# Text-to-speech init
engine = pyttsx3.init()
engine.setProperty('rate', 170)

def speak(text):
    if not text:
        return
    engine.say(text)
    engine.runAndWait()

def listen_speech(timeout=5, phrase_time_limit=7):
    """
    Listens from the default microphone and returns recognized text using Google Web Speech.
    timeout: seconds to wait for phrase to start
    phrase_time_limit: max length of phrase
    """
    r = sr.Recognizer()
    # optional: adjust ambient noise for 1 second
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=0.7)
        print("Listening... (speak now)")
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except sr.WaitTimeoutError:
            print("No speech detected (timeout).")
            return ""
    try:
        text = r.recognize_google(audio)
        print(f"You said: {text}")
        return text
    except sr.UnknownValueError:
        print("Sorry, could not understand audio.")
        return ""
    except sr.RequestError as e:
        print(f"Speech recognition service error: {e}")
        return ""
    except Exception as e:
        print(f"Unexpected error during recognition: {e}")
        return ""
