"""Configuration and environment variables"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Sarvam AI API
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")
SARVAM_STT_ENDPOINT = "https://api.sarvam.ai/speech-to-text"

# Twilio Configuration
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER", "")

# AWS Configuration
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "")
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "")
DYNAMODB_TABLE_NAME = os.getenv("DYNAMODB_TABLE_NAME", "metro_bookings")

# Audio settings
SAMPLE_RATE = 16000
CHANNELS = 1
RECORDING_DURATION = 8  # seconds

# Local fallback paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
QR_DIR = BASE_DIR / "qr_codes"
TEMP_DIR = BASE_DIR / "temp"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
QR_DIR.mkdir(exist_ok=True)
TEMP_DIR.mkdir(exist_ok=True)

BOOKINGS_FILE = DATA_DIR / "bookings.json"
