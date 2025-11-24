"""
Simple script to record audio from microphone and send to API for transcription
"""
import speech_recognition as sr
import requests
import sys

API_URL = "http://localhost:8000/transcribe"


def record_audio(duration=5):
    """
    Record audio from microphone
    
    Args:
        duration: Maximum duration to listen (in seconds)
    """
    recognizer = sr.Recognizer()
    
    try:
        with sr.Microphone() as source:
            print("🎤 Adjusting for ambient noise... Please wait.")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            
            print(f"🔴 Recording... Speak now! (max {duration} seconds)")
            audio = recognizer.listen(source, timeout=duration, phrase_time_limit=duration)
            print("✅ Recording complete!")
            
            return audio
    except sr.WaitTimeoutError:
        print("❌ No speech detected within the timeout period")
        return None
    except Exception as e:
        print(f"❌ Error recording audio: {e}")
        return None


def save_audio_to_file(audio, filename="recorded_audio.wav"):
    """Save audio to WAV file"""
    try:
        with open(filename, "wb") as f:
            f.write(audio.get_wav_data())
        print(f"💾 Audio saved to {filename}")
        return filename
    except Exception as e:
        print(f"❌ Error saving audio: {e}")
        return None


def transcribe_audio_file(filename):
    """Send audio file to API for transcription"""
    try:
        with open(filename, "rb") as f:
            files = {"file": (filename, f, "audio/wav")}
            response = requests.post(API_URL, files=files)
            
            if response.status_code == 200:
                data = response.json()
                return data
            else:
                print(f"❌ API Error: {response.status_code}")
                print(response.text)
                return None
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure the server is running at", API_URL)
        return None
    except Exception as e:
        print(f"❌ Error transcribing audio: {e}")
        return None


def main():
    print("\n" + "="*60)
    print("🎙️  Audio to Text - Microphone Recorder")
    print("="*60 + "\n")
    
    # Check if API is running
    try:
        health_response = requests.get("http://localhost:8000/health")
        if health_response.status_code != 200:
            print("⚠️  Warning: API health check failed")
    except:
        print("❌ API is not running. Please start the server first:")
        print("   python app.py")
        sys.exit(1)
    
    # Record audio
    audio = record_audio(duration=10)
    if not audio:
        print("Failed to record audio")
        sys.exit(1)
    
    # Save audio to file
    filename = save_audio_to_file(audio)
    if not filename:
        sys.exit(1)
    
    # Transcribe audio
    print("\n📝 Transcribing audio...")
    result = transcribe_audio_file(filename)
    
    if result:
        print("\n" + "="*60)
        if result.get("success"):
            print("✅ Transcription successful!")
            print(f"📄 Text: {result.get('text', '')}")
        else:
            print("⚠️  Transcription failed")
            print(f"Message: {result.get('message', '')}")
        print("="*60 + "\n")
    else:
        print("Failed to get transcription")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user")
        sys.exit(0)
