"""Speech-to-Text using Sarvam AI API"""
import requests
import logging
from pathlib import Path
from config import SARVAM_API_KEY, SARVAM_STT_ENDPOINT

logger = logging.getLogger(__name__)


def transcribe_audio(audio_file_path):
    """Send audio to Sarvam AI for transcription"""
    if not SARVAM_API_KEY:
        logger.error("SARVAM_API_KEY not configured")
        return None, "SARVAM_API_KEY not configured"
    
    try:
        logger.info(f"Transcribing audio file: {audio_file_path}")
        with open(audio_file_path, 'rb') as audio_file:
            files = {
                'file': ('audio.wav', audio_file, 'audio/wav')
            }
            headers = {
                'api-subscription-key': SARVAM_API_KEY
            }
            data = {
                'language_code': 'ta-IN',  # Tamil
                'model': 'saaras:v3',
                'with_timestamps': 'false',
                'mode': 'codemix'  # For Tamil-English code-mixed speech
            }
            
            response = requests.post(
                SARVAM_STT_ENDPOINT,
                headers=headers,
                files=files,
                data=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                transcript = result.get('transcript', '')
                logger.info(f"Transcription successful: {transcript}")
                return transcript, None
            else:
                error_msg = f"API Error: {response.status_code} - {response.text}"
                logger.error(error_msg)
                return None, error_msg
    
    except Exception as e:
        error_msg = f"Transcription error: {str(e)}"
        logger.exception(error_msg)
        return None, error_msg


if __name__ == "__main__":
    # Test the STT module with a sample audio file
    import sys
    if len(sys.argv) > 1:
        audio_file = sys.argv[1]
        print(f"Testing STT module with: {audio_file}")
        transcript, error = transcribe_audio(audio_file)
        if error:
            print(f"Error: {error}")
        else:
            print(f"Transcript: {transcript}")
    else:
        print("Usage: python stt.py <audio_file_path>")
