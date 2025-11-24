# Audio to Text API 🎤

A single-file FastAPI application that converts audio files to text using speech recognition. Upload audio files or record from your microphone and get instant transcription!

## Features

- 🎤 Upload audio files and get transcribed text
- 🎙️ Record directly from microphone (browser-based)
- 🌍 Support for multiple audio formats (WAV, MP3, FLAC, OGG, M4A, WEBM)
- 🗣️ Multi-language support
- 🎨 Beautiful web interface included
- 🚀 Fast and easy-to-use REST API
- 📝 Automatic audio processing and noise reduction

## Quick Start (3 Steps Only!)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

### 3. Open Your Browser

Go to **http://localhost:8000** and start using it immediately!

That's it! The entire project runs from a single Python file (`app.py`).

## What You Get

When you open http://localhost:8000 in your browser, you'll see:
- 📁 **Upload Audio File** - Upload any audio file (WAV, MP3, etc.)
- 🎙️ **Record from Microphone** - Record directly from your browser
- ✅ **Instant Results** - Get transcribed text immediately

## API Documentation

Once the server is running, visit:
- **Interactive API docs (Swagger UI):** http://localhost:8000/docs
- **Alternative API docs (ReDoc):** http://localhost:8000/redoc

## API Endpoints

### 1. Root Endpoint
```
GET /
```
Returns API information and available endpoints.

### 2. Health Check
```
GET /health
```
Check if the API is running properly.

### 3. Transcribe Audio (Simple)
```
POST /transcribe
```
Upload an audio file and get the transcribed text.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: `file` (audio file)

**Supported formats:** WAV, MP3, FLAC, OGG, M4A, WEBM

**Response:**
```json
{
  "text": "transcribed text here",
  "success": true,
  "message": "Audio transcribed successfully"
}
```

### 4. Transcribe Audio with Language Options
```
POST /transcribe-with-options
```
Upload an audio file with language specification.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Body: 
  - `file` (audio file)
  - `language` (optional, default: "en-US")

**Language codes:**
- English (US): `en-US`
- English (UK): `en-GB`
- Spanish: `es-ES`
- French: `fr-FR`
- German: `de-DE`
- And many more...

## Usage Examples

### Using cURL

**Basic transcription:**
```bash
curl -X POST "http://localhost:8000/transcribe" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/your/audio.wav"
```

**With language option:**
```bash
curl -X POST "http://localhost:8000/transcribe-with-options?language=es-ES" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/your/audio.mp3"
```

### Using Python

```python
import requests

# Upload and transcribe audio file
url = "http://localhost:8000/transcribe"
files = {"file": open("audio.wav", "rb")}
response = requests.post(url, files=files)

print(response.json())
# Output: {"text": "transcribed text", "success": true, "message": "..."}
```

### Using JavaScript/Fetch

```javascript
const formData = new FormData();
formData.append('file', audioFile);

fetch('http://localhost:8000/transcribe', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data.text))
.catch(error => console.error('Error:', error));
```

## Recording Audio with Microphone

To record audio from your microphone and send it to the API, you can use this Python script:

```python
import speech_recognition as sr
import requests

# Initialize recognizer
recognizer = sr.Recognizer()

# Record audio from microphone
with sr.Microphone() as source:
    print("Speak now...")
    recognizer.adjust_for_ambient_noise(source)
    audio = recognizer.listen(source)
    
    # Save to file
    with open("recorded_audio.wav", "wb") as f:
        f.write(audio.get_wav_data())

# Send to API
with open("recorded_audio.wav", "rb") as f:
    response = requests.post(
        "http://localhost:8000/transcribe",
        files={"file": f}
    )
    
print(response.json())
```

## HTML Frontend Example

Create an `index.html` file for a simple web interface:

```html
<!DOCTYPE html>
<html>
<head>
    <title>Audio to Text</title>
</head>
<body>
    <h1>Audio to Text Converter</h1>
    
    <div>
        <h2>Upload Audio File</h2>
        <input type="file" id="audioFile" accept="audio/*">
        <button onclick="uploadAudio()">Transcribe</button>
    </div>
    
    <div id="result"></div>

    <script>
        async function uploadAudio() {
            const fileInput = document.getElementById('audioFile');
            const file = fileInput.files[0];
            
            if (!file) {
                alert('Please select a file');
                return;
            }
            
            const formData = new FormData();
            formData.append('file', file);
            
            try {
                const response = await fetch('http://localhost:8000/transcribe', {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                
                if (data.success) {
                    document.getElementById('result').innerHTML = 
                        `<h3>Transcription:</h3><p>${data.text}</p>`;
                } else {
                    document.getElementById('result').innerHTML = 
                        `<p style="color: red;">${data.message}</p>`;
                }
            } catch (error) {
                console.error('Error:', error);
                document.getElementById('result').innerHTML = 
                    `<p style="color: red;">Error: ${error.message}</p>`;
            }
        }
    </script>
</body>
</html>
```

## Troubleshooting

### Port Already in Use
If port 8000 is already in use, change it:
```bash
uvicorn app:app --host 0.0.0.0 --port 8080
```

### PyAudio Installation Issues
On Linux:
```bash
sudo apt-get install portaudio19-dev python3-pyaudio
pip install pyaudio
```

On macOS:
```bash
brew install portaudio
pip install pyaudio
```

### Speech Recognition Errors
- Ensure you have an active internet connection
- Check that the audio file contains clear speech
- Try different audio formats

## Notes

- The API uses Google's Speech Recognition service (free tier)
- Audio files are temporarily stored during processing and automatically deleted
- For production use, consider implementing authentication and rate limiting
- Large audio files may take longer to process

## License

MIT License - Feel free to use this project for personal or commercial purposes.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
