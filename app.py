from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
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


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Audio to Text API",
        "endpoints": {
            "/transcribe": "POST - Upload audio file to transcribe",
            "/health": "GET - Check API health status"
        }
    }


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
