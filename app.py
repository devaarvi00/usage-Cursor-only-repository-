from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import speech_recognition as sr
import tempfile
import os
from pydantic import BaseModel
from typing import Optional

app = FastAPI(
    title="Audio to Text API",
    description="API for converting audio files to text using speech recognition",
    version="1.0.0"
)

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize speech recognizer
recognizer = sr.Recognizer()


class TranscriptionResponse(BaseModel):
    text: str
    success: bool
    message: Optional[str] = None


# HTML Frontend embedded in Python
HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Audio to Text Converter</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
        }

        .container {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            padding: 40px;
            max-width: 600px;
            width: 100%;
        }

        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 10px;
            font-size: 2em;
        }

        .subtitle {
            text-align: center;
            color: #666;
            margin-bottom: 30px;
        }

        .upload-section, .record-section {
            background: #f8f9fa;
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 20px;
        }

        h2 {
            color: #667eea;
            font-size: 1.3em;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
        }

        h2::before {
            content: '';
            width: 4px;
            height: 24px;
            background: #667eea;
            margin-right: 10px;
            border-radius: 2px;
        }

        .file-input-wrapper {
            position: relative;
            margin-bottom: 15px;
        }

        input[type="file"] {
            display: none;
        }

        .file-label {
            display: block;
            padding: 15px 20px;
            background: white;
            border: 2px dashed #667eea;
            border-radius: 10px;
            cursor: pointer;
            text-align: center;
            transition: all 0.3s;
        }

        .file-label:hover {
            background: #f0f4ff;
            border-color: #764ba2;
        }

        .file-name {
            margin-top: 10px;
            color: #666;
            font-size: 0.9em;
            text-align: center;
        }

        button {
            width: 100%;
            padding: 15px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 1.1em;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }

        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
        }

        button:active {
            transform: translateY(0);
        }

        button:disabled {
            background: #ccc;
            cursor: not-allowed;
            transform: none;
        }

        .record-button {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }

        .record-button.recording {
            background: #e74c3c;
            animation: pulse 1.5s infinite;
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
        }

        #result {
            margin-top: 30px;
            padding: 25px;
            background: #f8f9fa;
            border-radius: 15px;
            display: none;
        }

        #result.show {
            display: block;
            animation: slideIn 0.3s ease-out;
        }

        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(-10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        #result h3 {
            color: #667eea;
            margin-bottom: 15px;
        }

        #result p {
            color: #333;
            line-height: 1.6;
            font-size: 1.1em;
        }

        .error {
            color: #e74c3c;
        }

        .success {
            color: #27ae60;
        }

        .loading {
            text-align: center;
            padding: 20px;
            display: none;
        }

        .loading.show {
            display: block;
        }

        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .info-box {
            background: #e8f4ff;
            border-left: 4px solid #667eea;
            padding: 15px;
            margin-top: 20px;
            border-radius: 5px;
        }

        .info-box p {
            color: #555;
            font-size: 0.9em;
            margin: 5px 0;
        }

        .api-info {
            text-align: center;
            margin-top: 20px;
            padding: 15px;
            background: #fff3cd;
            border-radius: 10px;
        }

        .api-info a {
            color: #667eea;
            text-decoration: none;
            font-weight: 600;
        }

        .api-info a:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎤 Audio to Text</h1>
        <p class="subtitle">Convert your audio to text instantly</p>

        <div class="upload-section">
            <h2>📁 Upload Audio File</h2>
            <div class="file-input-wrapper">
                <input type="file" id="audioFile" accept="audio/*">
                <label for="audioFile" class="file-label">
                    📎 Choose an audio file<br>
                    <small>(WAV, MP3, FLAC, OGG, M4A, WEBM)</small>
                </label>
                <div class="file-name" id="fileName"></div>
            </div>
            <button onclick="uploadAudio()">🚀 Transcribe Audio</button>
        </div>

        <div class="record-section">
            <h2>🎙️ Record from Microphone</h2>
            <p style="margin-bottom: 15px; color: #666; text-align: center;">
                Click to start recording (browser support required)
            </p>
            <button class="record-button" id="recordButton" onclick="toggleRecording()">
                ⏺️ Start Recording
            </button>
        </div>

        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p style="margin-top: 10px; color: #666;">Processing audio...</p>
        </div>

        <div id="result"></div>

        <div class="info-box">
            <p><strong>📌 Tips:</strong></p>
            <p>• Ensure your audio is clear and has minimal background noise</p>
            <p>• Supported formats: WAV, MP3, FLAC, OGG, M4A, WEBM</p>
            <p>• Speak clearly for best results</p>
        </div>

        <div class="api-info">
            📚 <a href="/docs" target="_blank">API Documentation</a> | 
            🔍 <a href="/redoc" target="_blank">API Reference</a>
        </div>
    </div>

    <script>
        const API_URL = window.location.origin + '/transcribe';
        let mediaRecorder;
        let audioChunks = [];
        let isRecording = false;

        // Update file name display
        document.getElementById('audioFile').addEventListener('change', function(e) {
            const fileName = e.target.files[0]?.name || '';
            document.getElementById('fileName').textContent = fileName ? `Selected: ${fileName}` : '';
        });

        // Upload and transcribe audio file
        async function uploadAudio() {
            const fileInput = document.getElementById('audioFile');
            const file = fileInput.files[0];
            
            if (!file) {
                showResult('Please select an audio file first', false);
                return;
            }
            
            const formData = new FormData();
            formData.append('file', file);
            
            showLoading(true);
            hideResult();
            
            try {
                const response = await fetch(API_URL, {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                showLoading(false);
                
                if (response.ok && data.success) {
                    showResult(data.text, true);
                } else {
                    showResult(data.message || 'Failed to transcribe audio', false);
                }
            } catch (error) {
                showLoading(false);
                console.error('Error:', error);
                showResult('Error: Could not connect to API. ' + error.message, false);
            }
        }

        // Toggle recording
        async function toggleRecording() {
            if (!isRecording) {
                await startRecording();
            } else {
                stopRecording();
            }
        }

        // Start recording from microphone
        async function startRecording() {
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                mediaRecorder = new MediaRecorder(stream);
                audioChunks = [];
                
                mediaRecorder.ondataavailable = (event) => {
                    audioChunks.push(event.data);
                };
                
                mediaRecorder.onstop = async () => {
                    const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
                    await transcribeRecording(audioBlob);
                    
                    // Stop all tracks
                    stream.getTracks().forEach(track => track.stop());
                };
                
                mediaRecorder.start();
                isRecording = true;
                
                const button = document.getElementById('recordButton');
                button.textContent = '⏹️ Stop Recording';
                button.classList.add('recording');
                
            } catch (error) {
                console.error('Error accessing microphone:', error);
                showResult('Error: Could not access microphone. Please check permissions.', false);
            }
        }

        // Stop recording
        function stopRecording() {
            if (mediaRecorder && isRecording) {
                mediaRecorder.stop();
                isRecording = false;
                
                const button = document.getElementById('recordButton');
                button.textContent = '⏺️ Start Recording';
                button.classList.remove('recording');
            }
        }

        // Transcribe recorded audio
        async function transcribeRecording(audioBlob) {
            const formData = new FormData();
            formData.append('file', audioBlob, 'recording.wav');
            
            showLoading(true);
            hideResult();
            
            try {
                const response = await fetch(API_URL, {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                showLoading(false);
                
                if (response.ok && data.success) {
                    showResult(data.text, true);
                } else {
                    showResult(data.message || 'Failed to transcribe audio', false);
                }
            } catch (error) {
                showLoading(false);
                console.error('Error:', error);
                showResult('Error: Could not connect to API. ' + error.message, false);
            }
        }

        // Show result
        function showResult(text, isSuccess) {
            const resultDiv = document.getElementById('result');
            const className = isSuccess ? 'success' : 'error';
            const icon = isSuccess ? '✅' : '❌';
            
            resultDiv.innerHTML = `
                <h3>${icon} ${isSuccess ? 'Transcription Result' : 'Error'}</h3>
                <p class="${className}">${text}</p>
            `;
            resultDiv.classList.add('show');
        }

        // Hide result
        function hideResult() {
            const resultDiv = document.getElementById('result');
            resultDiv.classList.remove('show');
        }

        // Show/hide loading
        function showLoading(show) {
            const loadingDiv = document.getElementById('loading');
            if (show) {
                loadingDiv.classList.add('show');
            } else {
                loadingDiv.classList.remove('show');
            }
        }
    </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the web interface"""
    return HTML_CONTENT


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "audio-to-text-api"}


@app.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio(
    file: UploadFile = File(..., description="Audio file (WAV, MP3, FLAC, OGG, etc.)")
):
    """
    Transcribe audio file to text
    
    Accepts audio files in various formats (WAV, MP3, FLAC, OGG, etc.)
    Returns the transcribed text
    """
    
    # Validate file type
    allowed_extensions = ['.wav', '.mp3', '.flac', '.ogg', '.m4a', '.webm']
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"
        )
    
    # Create temporary file to store uploaded audio
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
            # Write uploaded file to temporary file
            contents = await file.read()
            temp_file.write(contents)
            temp_file_path = temp_file.name
        
        # Convert audio to WAV if needed and transcribe
        try:
            # Load audio file
            with sr.AudioFile(temp_file_path) as source:
                # Adjust for ambient noise
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                # Record the audio
                audio_data = recognizer.record(source)
            
            # Perform speech recognition using Google Speech Recognition
            try:
                text = recognizer.recognize_google(audio_data)
                return TranscriptionResponse(
                    text=text,
                    success=True,
                    message="Audio transcribed successfully"
                )
            except sr.UnknownValueError:
                return TranscriptionResponse(
                    text="",
                    success=False,
                    message="Could not understand audio. Please ensure the audio is clear and contains speech."
                )
            except sr.RequestError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Speech recognition service error: {str(e)}"
                )
        
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing audio file: {str(e)}"
        )


@app.post("/transcribe-with-options", response_model=TranscriptionResponse)
async def transcribe_audio_with_options(
    file: UploadFile = File(...),
    language: str = "en-US"
):
    """
    Transcribe audio file to text with language options
    
    Args:
        file: Audio file to transcribe
        language: Language code (e.g., 'en-US', 'es-ES', 'fr-FR')
    """
    
    allowed_extensions = ['.wav', '.mp3', '.flac', '.ogg', '.m4a', '.webm']
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed types: {', '.join(allowed_extensions)}"
        )
    
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
            contents = await file.read()
            temp_file.write(contents)
            temp_file_path = temp_file.name
        
        try:
            with sr.AudioFile(temp_file_path) as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio_data = recognizer.record(source)
            
            try:
                text = recognizer.recognize_google(audio_data, language=language)
                return TranscriptionResponse(
                    text=text,
                    success=True,
                    message=f"Audio transcribed successfully in {language}"
                )
            except sr.UnknownValueError:
                return TranscriptionResponse(
                    text="",
                    success=False,
                    message="Could not understand audio"
                )
            except sr.RequestError as e:
                raise HTTPException(
                    status_code=503,
                    detail=f"Speech recognition service error: {str(e)}"
                )
        
        finally:
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing audio file: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
